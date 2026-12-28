#!/usr/bin/env python3
"""Sync and fuse the upstream SEO/GEO skill repositories into this project.

Downloads the current default-branch tarball of each MIT-licensed upstream
repository, vendors the useful Markdown/JSON content under ``upstream/<name>/``
and rewrites runtime-specific references so the content works with any LLM
runtime (Claude Code, Codex, OpenCode, DeepSeek, Qwen, local models, ...).

Only the Python standard library is used.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import shutil
import sys
import tarfile
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from seo_geo_mega_skills.catalog import (  # noqa: E402
    build_catalog_markdown,
    extract_frontmatter,
    frontmatter_value,
)
from seo_geo_mega_skills.decision import MODELS  # noqa: E402

UPSTREAM_DIR = ROOT / "upstream"
SUPPORTED_MODELS = list(MODELS.keys())
ALLOWED_EXTENSIONS = {
    ".md",
    ".json",
    ".yml",
    ".yaml",
    ".txt",
    ".csv",
    ".py",
    ".sh",
    ".ps1",
    ".js",
    ".cjs",
    ".mjs",
    ".html",
}

UPSTREAMS: dict[str, dict[str, Any]] = {
    "claude-seo": {
        "repo": "AgriciDaniel/claude-seo",
        "license": "MIT",
        "include_prefixes": [
            "skills/",
            "agents/",
            "docs/",
            "schema/",
            "scripts/",
            "extensions/",
            "hooks/",
            "data/",
        ],
        "include_files": ["LICENSE", "README.md", "requirements.txt", "scripts/claude-seo"],
        "description": "SEO checks, agents, scripts, extensions and reporting framework",
    },
    "marketingskills": {
        "repo": "coreyhaines31/marketingskills",
        "license": "MIT",
        "include_prefixes": ["skills/"],
        "include_files": ["LICENSE", "README.md"],
        "description": "Marketing skill catalog (SKILL.md format)",
    },
    "open-seo-mcp-claude-skills": {
        "repo": "Ryze-AI-Adgent/open-seo-mcp-claude-skills",
        "license": "MIT",
        "include_prefixes": ["skills/"],
        "include_files": ["LICENSE", "README.md"],
        "description": "GSC/GA4 SEO skills and MCP workflows",
    },
    "geo-seo-claude": {
        "repo": "zubair-trabzada/geo-seo-claude",
        "license": "MIT",
        "include_prefixes": [
            "skills/",
            "agents/",
            "geo/",
            "docs/",
            "schema/",
            "templates/",
            "examples/",
            "scripts/",
        ],
        "include_files": ["LICENSE", "README.md", "requirements.txt"],
        "description": "GEO / AI search audit skills, agents, scripts and scoring methodology",
    },
}

# Runtime-specific strings rewritten to be model/runtime agnostic.
REPLACEMENTS: list[tuple[str, str]] = [
    ("${CLAUDE_PLUGIN_ROOT}", "{SKILL_ROOT}"),
    ("CLAUDE_PLUGIN_ROOT", "SKILL_ROOT"),
    ("CLAUDE_PLUGIN_DATA", "SKILL_DATA"),
    ("Claude Code", "the agent runtime"),
    ("Claude Desktop", "the desktop agent"),
    ("claude mcp add", "mcp add"),
    ("WebSearch", "web-search"),
    ("`WebFetch`", "`web-fetch`"),
    ("WebFetch", "web-fetch"),
    ("CLAUDE_DIR", "AGENT_DIR"),
    (".claude-plugin/", ".agents-plugin/"),
    (".claude/", ".agents/"),
    ('"${HOME}/.claude"', '"${HOME}/.agents"'),
    (".claude", ".agents"),
]


def _quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace("\"", "\\\"")
    return f"\"{escaped}\""


def normalize_markdown(
    text: str,
    *,
    repo: str,
    relative_path: str,
    sha: str,
    license_name: str = "MIT",
    default_name: str = "",
    models: list[str] | None = None,
) -> str:
    """Normalize one Markdown document into a model-agnostic form."""
    frontmatter, body = extract_frontmatter(text)
    name = frontmatter_value(frontmatter, "name") or default_name or Path(relative_path).stem
    description = frontmatter_value(frontmatter, "description")

    for old, new in REPLACEMENTS:
        body = body.replace(old, new)
        description = description.replace(old, new)

    header: list[str] = ["---", f"name: {name}"]
    if description:
        header.append(f"description: {_quote(description)}")
    header.extend([
        f"license: {license_name}",
        "metadata:",
        f"  upstream_repo: {_quote(repo)}",
        f"  upstream_path: {_quote(relative_path)}",
        f"  upstream_commit: {_quote(sha)}",
        "  model_compatibility:",
    ])
    for model in (models or SUPPORTED_MODELS):
        header.append(f"    - {model}")
    header.append("---")
    return "\n".join(header) + "\n" + body.lstrip("\n")


def _should_include(relative_path: str, prefixes: list[str], files: list[str]) -> bool:
    if relative_path in files:
        return True
    return any(relative_path.startswith(prefix) for prefix in prefixes)


def resolve_default_sha(repo: str, token: str | None = None) -> str:
    """Return the default-branch commit SHA, or an empty string if unavailable."""
    request = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/commits?per_page=1",
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "seo-geo-mega-skills-sync",
        },
    )
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
        if isinstance(payload, list) and payload:
            return str(payload[0].get("sha", ""))
    except (urllib.error.URLError, json.JSONDecodeError, KeyError, TimeoutError):
        pass
    return ""


def download_tarball(repo: str, ref: str = "HEAD", token: str | None = None) -> bytes:
    """Download the repository tarball for ``ref``."""
    url = f"https://codeload.github.com/{repo}/tar.gz/{ref}"
    request = urllib.request.Request(url, headers={"User-Agent": "seo-geo-mega-skills-sync"})
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def _strip_top_dir(name: str) -> str:
    parts = name.split("/", 1)
    return parts[1] if len(parts) > 1 else ""


def sync_from_tarball(
    name: str,
    payload: bytes,
    *,
    sha: str = "",
    upstream_dir: Path | None = None,
) -> dict[str, Any]:
    """Extract allowed content from a tarball into ``upstream/<name>/``."""
    config = UPSTREAMS[name]
    repo = config["repo"]
    dest_root = (upstream_dir or UPSTREAM_DIR) / name
    if dest_root.exists():
        shutil.rmtree(dest_root)
    dest_root.mkdir(parents=True, exist_ok=True)

    extracted: list[str] = []
    skipped = 0
    with tarfile.open(fileobj=io.BytesIO(payload), mode="r:gz") as archive:
        for member in archive.getmembers():
            if not member.isfile():
                continue
            relative = _strip_top_dir(member.name)
            if not relative:
                continue
            if not _should_include(relative, config["include_prefixes"], config["include_files"]):
                skipped += 1
                continue
            is_explicit_file = relative in config["include_files"]
            suffix = Path(relative).suffix.lower()
            if not is_explicit_file and suffix not in ALLOWED_EXTENSIONS:
                skipped += 1
                continue
            file_bytes = archive.extractfile(member).read()
            target = dest_root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                text = file_bytes.decode("utf-8")
            except UnicodeDecodeError:
                continue
            is_license = relative == "LICENSE" or relative.endswith("/LICENSE")
            is_readme = relative.lower().endswith("readme.md")
            if is_license:
                pass
            elif is_readme:
                # Keep upstream README prose, but drop runtime-specific references.
                for old, new in REPLACEMENTS:
                    text = text.replace(old, new)
            elif relative.lower().endswith(".md"):
                text = normalize_markdown(
                    text,
                    repo=repo,
                    relative_path=relative,
                    sha=sha,
                    license_name=config["license"],
                    default_name=Path(relative).parent.name,
                )
            target.write_text(text, encoding="utf-8")
            if member.mode & 0o111:
                target.chmod(target.stat().st_mode | 0o111)
            extracted.append(relative)
    return {
        "name": name,
        "repo": repo,
        "sha": sha,
        "license": config["license"],
        "description": config["description"],
        "file_count": len(extracted),
        "skipped_count": skipped,
        "files": sorted(extracted),
    }


def _read_existing_manifest(manifest_path: Path) -> dict[str, Any]:
    if not manifest_path.exists():
        return {"repos": {}}
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("repos"), dict):
            return data
    except json.JSONDecodeError:
        pass
    return {"repos": {}}


def _write_attribution(target_dir: Path, manifest: dict[str, Any]) -> None:
    lines = [
        "# Upstream attribution and licenses",
        "",
        "All content under `upstream/` comes from the following MIT-licensed projects.",
        "Each adapted Markdown document records its source repository, path and commit in frontmatter,",
        "and keeps the original license notice in the upstream root.",
        "",
        "| Local folder | Repository | License | Commit | Files |",
        "|---|---|---|---|---|",
    ]
    for name, record in sorted(manifest.get("repos", {}).items()):
        short = str(record.get("sha", ""))[:10]
        lines.append(
            f"| `{name}/` | [{record['repo']}](https://github.com/{record['repo']}) | "
            f"{record.get('license', 'MIT')} | `{short}` | {record.get('file_count', 0)} |"
        )
    lines.extend([
        "",
        "Modifications: runtime-specific references are rewritten for model/runtime agnosticism",
        "(see `scripts/sync_upstreams.py`). All other text and structure remain from upstream.",
        "",
    ])
    (target_dir / "ATTRIBUTION.md").write_text("\n".join(lines), encoding="utf-8")


def sync_all(
    *,
    token: str | None = None,
    only: list[str] | None = None,
    upstream_dir: Path | None = None,
    resolve_sha: Callable[[str, str | None], str] = resolve_default_sha,
    download: Callable[[str, str, str | None], bytes] = download_tarball,
) -> dict[str, Any]:
    """Sync all configured upstreams and update the manifest + attribution."""
    target_dir = upstream_dir or UPSTREAM_DIR
    manifest_path = target_dir / "MANIFEST.json"
    manifest = _read_existing_manifest(manifest_path)
    repos = dict(manifest.get("repos", {}))
    synced: list[str] = []
    errors: list[str] = []

    selected = only or list(UPSTREAMS.keys())
    for name in selected:
        if name not in UPSTREAMS:
            errors.append(f"{name}: unknown upstream")
            continue
        config = UPSTREAMS[name]
        repo = config["repo"]
        try:
            sha = resolve_sha(repo, token) or "HEAD"
            payload = download(repo, sha, token)
            record = sync_from_tarball(name, payload, sha=sha, upstream_dir=target_dir)
            repos[name] = {
                "name": name,
                "repo": repo,
                "sha": sha,
                "license": config["license"],
                "description": config["description"],
                "file_count": record["file_count"],
            }
            (target_dir / name / "UPSTREAM.json").write_text(
                json.dumps(repos[name], indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            synced.append(name)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{name}: {exc}")

    new_manifest = {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "repos": dict(sorted(repos.items())),
    }
    target_dir.mkdir(parents=True, exist_ok=True)
    manifest_changed = new_manifest.get("repos") != manifest.get("repos")
    if not manifest_changed and manifest.get("updated_at"):
        new_manifest["updated_at"] = manifest["updated_at"]
    if synced:
        manifest_path.write_text(json.dumps(new_manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        _write_attribution(target_dir, new_manifest)
    return {
        "synced": synced,
        "errors": errors,
        "repos": new_manifest["repos"],
        "manifest_changed": manifest_changed,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sync and fuse upstream SEO/GEO skill repositories")
    parser.add_argument("--only", help="Comma-separated upstream folder names to sync")
    parser.add_argument("--token", help="GitHub token (defaults to GITHUB_TOKEN / GH_TOKEN env)")
    parser.add_argument("--upstream-dir", help="Destination directory (defaults to ./upstream)")
    parser.add_argument("--catalog-only", action="store_true", help="Only regenerate CATALOG.md")
    args = parser.parse_args(argv)

    token = args.token or os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or None
    target_dir = Path(args.upstream_dir) if args.upstream_dir else UPSTREAM_DIR

    if args.catalog_only:
        (target_dir / "CATALOG.md").write_text(build_catalog_markdown(target_dir), encoding="utf-8")
        print(json.dumps({"catalog": str(target_dir / "CATALOG.md")}, indent=2))
        return 0

    only = [item.strip() for item in args.only.split(",") if item.strip()] if args.only else None
    result = sync_all(token=token, only=only, upstream_dir=target_dir)
    (target_dir / "CATALOG.md").write_text(build_catalog_markdown(target_dir), encoding="utf-8")
    print(json.dumps({
        "synced": result["synced"],
        "errors": result["errors"],
        "manifest_changed": result["manifest_changed"],
        "repos": {k: {"sha": v.get("sha", "")[:10], "files": v.get("file_count", 0)} for k, v in result["repos"].items()},
    }, indent=2, ensure_ascii=False))
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
