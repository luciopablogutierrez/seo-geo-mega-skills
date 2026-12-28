#!/usr/bin/env python3
"""Watch upstream SEO/GEO projects and report changes.

Polls the default branch of each watched GitHub repository, compares the
current commit SHA against a local state file and produces a Markdown issue
body when something changed. Optionally estimates repository overlap against
this hub using the project's conflict/verdict engine.

Only uses the standard library plus the package's own modules.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from seo_geo_mega_skills.conflict import compute_conflict_score  # noqa: E402
from seo_geo_mega_skills.decision import decide_verdict, get_model_tier, resolve_model  # noqa: E402

API = "https://api.github.com"

DEFAULT_UPSTREAMS = [
    "AgriciDaniel/claude-seo",
    "coreyhaines31/marketingskills",
    "Ryze-AI-Adgent/open-seo-mcp-claude-skills",
    "zubair-trabzada/geo-seo-claude",
]


def api_get(path: str, token: str | None = None) -> Any:
    url = path if path.startswith("http") else API + path
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "seo-geo-mega-skills-watcher",
    })
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise


def fetch_repo_snapshot(repo: str, token: str | None = None) -> dict[str, Any] | None:
    info = api_get(f"/repos/{repo}", token)
    if not info:
        return None
    branch = info.get("default_branch") or "main"
    branch_info = api_get(f"/repos/{repo}/branches/{branch}", token) or {}
    sha = (branch_info.get("commit") or {}).get("sha", "")
    if not sha:
        return None
    release = api_get(f"/repos/{repo}/releases/latest", token)
    return {
        "default_branch": branch,
        "sha": sha,
        "release": (release or {}).get("tag_name", ""),
        "release_url": (release or {}).get("html_url", ""),
    }


def fetch_changed_files(repo: str, old_sha: str, new_sha: str, token: str | None = None) -> list[str]:
    data = api_get(f"/repos/{repo}/compare/{old_sha}...{new_sha}", token) or {}
    files = []
    for item in data.get("files", []) or []:
        name = item.get("filename")
        if name:
            files.append(name)
    return files


def fetch_tree_paths(repo: str, sha: str, token: str | None = None) -> set[str]:
    data = api_get(f"/repos/{repo}/git/trees/{sha}?recursive=1", token) or {}
    return {item["path"] for item in data.get("tree", []) if item.get("type") == "blob"}


def merge_state(old_state: dict[str, Any], snapshots: dict[str, dict[str, Any]]) -> dict[str, Any]:
    repos = dict(old_state.get("repos", {}))
    repos.update(snapshots)
    return {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "repos": dict(sorted(repos.items())),
    }


def build_issue_title(changes: list[dict[str, Any]]) -> str:
    names = [c["repo"] for c in changes]
    if len(names) == 1:
        return f"Upstream update: {names[0]}"
    return f"Upstream updates detected ({len(names)} repos): {', '.join(names)}"


def build_issue_body(
    changes: list[dict[str, Any]],
    model: str = "deepseek-v4.1-flash",
    max_files: int = 30,
) -> str:
    canonical = resolve_model(model)
    try:
        tier = get_model_tier(canonical)
    except ValueError:
        tier = "unknown"
    lines = [
        "## Upstream changes detected",
        "",
        f"Checked at: `{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}`  ",
        f"Verdict model: `{canonical}` (tier `{tier}`)  ",
        f"Repositories changed: **{len(changes)}**",
        "",
        "This issue was opened automatically by the upstream watcher workflow.",
        "An automated job will try to sync the vendored content, run the test suite and open a Draft PR linked to this issue (or close it automatically when no vendored content changed). Merging is always manual.",
        "",
    ]
    for change in changes:
        repo = change["repo"]
        old_short = str(change.get("old_sha", ""))[:7]
        new_short = str(change.get("new_sha", ""))[:7]
        lines.append(f"### [{repo}](https://github.com/{repo})")
        lines.append("")
        lines.append(f"- Commit: `{old_short}` → `{new_short}` ([compare]({change.get('compare_url', '')}))")
        branch = change.get("default_branch", "main")
        lines.append(f"- Branch: `{branch}`")
        if change.get("release"):
            lines.append(f"- Latest release: `{change['release']}` ({change.get('release_url', '')})")
        files = change.get("changed_files", []) or []
        if files:
            lines.append(f"- Changed files ({len(files)}):")
            for name in files[:max_files]:
                lines.append(f"  - `{name}`")
            if len(files) > max_files:
                lines.append(f"  - … and {len(files) - max_files} more")
        analysis = change.get("analysis") or {}
        verdict = change.get("verdict") or {}
        if analysis:
            lines.append(
                f"- Overlap with hub: {analysis.get('overlap_count', 0)} files "
                f"(conflict score **{analysis.get('conflict_score', 0)}/100**, risk `{analysis.get('risk_level', 'ninguno')}`)"
            )
            overlaps = analysis.get("overlapping_files") or []
            if overlaps:
                lines.append(f"  - Overlapping: {', '.join(f'`{p}`' for p in overlaps[:10])}" + (" …" if len(overlaps) > 10 else ""))
        if verdict:
            lines.append(f"- Suggested verdict: **{verdict.get('verdict')}** (`{verdict.get('action')}`)")
        lines.append("")
    lines.append("---")
    lines.append("_Generated by `scripts/watch_upstreams.py`._")
    lines.append("")
    return "\n".join(lines)


def write_github_output(path: str | None, outputs: dict[str, str]) -> None:
    if not path:
        return
    with open(path, "a", encoding="utf-8") as fh:
        for key, value in outputs.items():
            fh.write(f"{key}={value}\n")


def check_upstreams(
    upstreams: list[str],
    state: dict[str, Any],
    token: str | None = None,
    hub_files: set[str] | None = None,
    model: str = "deepseek-v4.1-flash",
) -> tuple[list[dict[str, Any]], list[str], dict[str, dict[str, Any]], list[str]]:
    """Return (changes, baselines, snapshots, errors)."""
    old_repos = state.get("repos", {})
    changes: list[dict[str, Any]] = []
    baselines: list[str] = []
    snapshots: dict[str, dict[str, Any]] = {}
    errors: list[str] = []

    for repo in upstreams:
        try:
            snap = fetch_repo_snapshot(repo, token)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{repo}: {exc}")
            continue
        if not snap or not snap.get("sha"):
            errors.append(f"{repo}: no se pudo leer el branch por defecto")
            continue
        snapshots[repo] = snap
        old = old_repos.get(repo) or {}
        old_sha = old.get("sha", "")
        new_sha = snap["sha"]
        if not old_sha:
            baselines.append(repo)
            continue
        if old_sha == new_sha:
            continue

        try:
            changed_files = fetch_changed_files(repo, old_sha, new_sha, token)
        except Exception:  # noqa: BLE001
            changed_files = []
        analysis: dict[str, Any] = {}
        verdict: dict[str, Any] = {}
        if hub_files:
            try:
                sat_paths = fetch_tree_paths(repo, new_sha, token)
                analysis = compute_conflict_score(hub_files, sat_paths, {})
                verdict = decide_verdict(
                    analysis["conflict_score"],
                    model,
                    analysis.get("overlap_count", 0),
                    analysis.get("cjk_files_count", 0),
                )
            except Exception:  # noqa: BLE001
                analysis, verdict = {}, {}

        changes.append({
            "repo": repo,
            "old_sha": old_sha,
            "new_sha": new_sha,
            "default_branch": snap.get("default_branch", "main"),
            "release": snap.get("release", ""),
            "release_url": snap.get("release_url", ""),
            "compare_url": f"https://github.com/{repo}/compare/{old_sha}...{new_sha}",
            "changed_files": changed_files,
            "analysis": analysis,
            "verdict": verdict,
        })

    return changes, baselines, snapshots, errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Watch upstream GitHub repositories for changes")
    parser.add_argument("--state-file", default=".github/upstream-state.json")
    parser.add_argument("--hub-files", help="File with one hub file path per line (git ls-files)")
    parser.add_argument("--model", default="deepseek-v4.1-flash")
    parser.add_argument("--issue-body", help="Write the Markdown issue body to this path")
    parser.add_argument("--github-output", help="Append step outputs for GitHub Actions")
    parser.add_argument("--upstreams", help="Comma-separated owner/repo list (defaults to the 4 watched projects)")
    parser.add_argument("--dry-run", action="store_true", help="Do not write the state file")
    args = parser.parse_args(argv)

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    upstreams = [u.strip() for u in args.upstreams.split(",") if u.strip()] if args.upstreams else DEFAULT_UPSTREAMS

    state_path = Path(args.state_file)
    state: dict[str, Any] = {"repos": {}}
    if state_path.exists():
        try:
            state = json.loads(state_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            state = {"repos": {}}

    hub_files: set[str] = set()
    if args.hub_files and Path(args.hub_files).exists():
        hub_files = {line.strip() for line in Path(args.hub_files).read_text(encoding="utf-8").splitlines() if line.strip()}

    changes, baselines, snapshots, errors = check_upstreams(upstreams, state, token, hub_files, args.model)

    new_state = merge_state(state, snapshots)
    state_changed = new_state.get("repos", {}) != state.get("repos", {})
    if state_changed and not args.dry_run:
        state_path.parent.mkdir(parents=True, exist_ok=True)
        state_path.write_text(json.dumps(new_state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if changes and args.issue_body:
        Path(args.issue_body).write_text(build_issue_body(changes, args.model), encoding="utf-8")

    title = build_issue_title(changes) if changes else ""
    outputs = {
        "changed": "true" if changes else "false",
        "count": str(len(changes)),
        "title": title,
        "state_changed": "true" if state_changed else "false",
    }
    write_github_output(args.github_output, outputs)

    print(json.dumps({
        "checked": len(upstreams),
        "changes": [{"repo": c["repo"], "old_sha": c["old_sha"][:7], "new_sha": c["new_sha"][:7], "verdict": (c.get("verdict") or {}).get("verdict", "")} for c in changes],
        "baselines": baselines,
        "errors": errors,
        "state_changed": state_changed,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
