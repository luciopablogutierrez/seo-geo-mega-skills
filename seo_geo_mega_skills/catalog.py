"""Fused skill catalog helpers (read the vendored ``upstream/`` tree)."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_UPSTREAM_DIR = PACKAGE_ROOT / "upstream"


def upstream_dir(path: str | Path | None = None) -> Path:
    """Resolve the upstream content directory."""
    if path:
        return Path(path)
    env = os.environ.get("SEO_GEO_UPSTREAM_DIR")
    if env:
        return Path(env)
    return DEFAULT_UPSTREAM_DIR


def extract_frontmatter(text: str) -> tuple[str, str]:
    """Return (frontmatter_body, rest) for a leading YAML frontmatter block."""
    if not text.startswith("---"):
        return "", text
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return "", text
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            return "".join(lines[1:idx]), "".join(lines[idx + 1:])
    return "", text


def frontmatter_value(frontmatter: str, key: str) -> str:
    """Read a scalar (single-line, quoted, or block) value from frontmatter."""
    lines = frontmatter.splitlines()
    pattern = re.compile(rf"^{re.escape(key)}:\s*(.*)$")
    for idx, line in enumerate(lines):
        match = pattern.match(line)
        if not match:
            continue
        raw = match.group(1).strip()
        if raw in ("", ">", ">-", ">+", "|", "|-", "|+"):
            block: list[str] = []
            j = idx + 1
            while j < len(lines):
                nxt = lines[j]
                if nxt.strip() == "" or nxt[:1] in (" ", "\t"):
                    block.append(nxt.strip())
                    j += 1
                else:
                    break
            if raw.startswith("|"):
                return "\n".join(block).strip()
            return " ".join(part for part in block if part).strip()
        if raw[:1] in ("\"", "'"):
            quote = raw[0]
            pieces = [raw]
            j = idx
            while not (len(" ".join(p.strip() for p in pieces)) >= 2 and " ".join(p.strip() for p in pieces).endswith(quote)):
                j += 1
                if j >= len(lines):
                    break
                pieces.append(lines[j].strip())
            joined = " ".join(piece.strip() for piece in pieces)
            body = joined[1:]
            closing = body.rfind(quote)
            if closing != -1:
                body = body[:closing]
            return body.replace("\\\"", "\"").replace("\\'", "'")
        return raw
    return ""


def read_manifest(base: Path | None = None) -> dict[str, Any]:
    directory = base or upstream_dir()
    manifest_path = directory / "MANIFEST.json"
    if not manifest_path.exists():
        return {"repos": {}}
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"repos": {}}
    return data if isinstance(data, dict) else {"repos": {}}


def list_skills(
    base: Path | None = None,
    *,
    source: str | None = None,
    search: str | None = None,
) -> list[dict[str, str]]:
    """Return flat metadata for every fused skill present on disk."""
    directory = base or upstream_dir()
    manifest = read_manifest(directory)
    skills: list[dict[str, str]] = []
    for name, record in sorted(manifest.get("repos", {}).items()):
        if source and source != name:
            continue
        skills_dir = directory / name / "skills"
        if not skills_dir.exists():
            continue
        for skill_file in sorted(skills_dir.glob("*/SKILL.md")):
            text = skill_file.read_text(encoding="utf-8", errors="replace")
            frontmatter, _ = extract_frontmatter(text)
            skill_name = frontmatter_value(frontmatter, "name") or skill_file.parent.name
            description = re.sub(r"\s+", " ", frontmatter_value(frontmatter, "description")).strip()
            item = {
                "source": name,
                "repo": str(record.get("repo", "")),
                "sha": str(record.get("sha", "")),
                "license": str(record.get("license", "MIT")),
                "name": skill_name,
                "description": description,
                "path": skill_file.relative_to(directory).as_posix(),
            }
            if search:
                needle = search.lower()
                if needle not in item["name"].lower() and needle not in item["description"].lower():
                    continue
            skills.append(item)
    return skills


def build_catalog_markdown(base: Path | None = None) -> str:
    """Render ``upstream/CATALOG.md`` from the synced files."""
    directory = base or upstream_dir()
    manifest = read_manifest(directory)
    by_source: dict[str, list[dict[str, str]]] = {}
    for skill in list_skills(directory):
        by_source.setdefault(skill["source"], []).append(skill)

    lines = [
        "# Fused skill catalog",
        "",
        "Adapted, model-agnostic copies of every upstream skill. Open each row's file to use it with any runtime.",
        "Licenses and provenance: see [ATTRIBUTION.md](ATTRIBUTION.md) and `MANIFEST.json`.",
        "",
    ]
    total = sum(len(v) for v in by_source.values())
    lines.append(f"**Total: {total} skills from {len(manifest.get('repos', {}))} upstream repositories.**")
    lines.append("")
    for name, record in sorted(manifest.get("repos", {}).items()):
        skills = by_source.get(name, [])
        lines.append(f"## {name} — {record.get('description', '')} ({len(skills)} skills)")
        lines.append("")
        lines.append(
            f"Source: [{record['repo']}](https://github.com/{record['repo']}) · "
            f"commit `{str(record.get('sha', ''))[:10]}`"
        )
        lines.append("")
        lines.append("| Skill | Description | Path |")
        lines.append("|---|---|---|")
        for skill in skills:
            description = skill["description"].replace("|", "\\|")
            if len(description) > 140:
                description = description[:137].rstrip() + "..."
            lines.append(f"| `{skill['name']}` | {description} | `{skill['path']}` |")
        lines.append("")
    return "\n".join(lines)
