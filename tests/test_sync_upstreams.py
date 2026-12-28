import io
import json
import tarfile
from pathlib import Path

from scripts.sync_upstreams import (
    normalize_markdown,
    sync_all,
    sync_from_tarball,
)
from seo_geo_mega_skills.catalog import build_catalog_markdown, list_skills


def _make_tarball(files: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
        for name, content in files.items():
            info = tarfile.TarInfo(name=f"repo-abc123/{name}")
            info.size = len(content)
            archive.addfile(info, io.BytesIO(content))
    return buffer.getvalue()


def test_normalize_markdown_rewrites_runtime_specifics():
    source = (
        "---\n"
        "name: seo-sample\n"
        "description: >\n"
        "  Sample skill that runs in Claude Code\n"
        "  and uses ${CLAUDE_PLUGIN_ROOT}.\n"
        "allowed-tools:\n"
        "  - WebFetch\n"
        "---\n\n"
        "# Sample\n\n"
        "Run claude mcp add and read .claude/settings.json with WebFetch.\n"
    )
    output = normalize_markdown(
        source,
        repo="owner/repo",
        relative_path="skills/seo-sample/SKILL.md",
        sha="deadbeef",
        default_name="seo-sample",
    )
    assert "${CLAUDE_PLUGIN_ROOT}" not in output
    assert "Claude Code" not in output
    assert "claude mcp add" not in output
    assert "WebFetch" not in output
    assert ".claude/" not in output
    assert "WebSearch" not in normalize_markdown(
        "Use WebSearch and .claude/settings.json\n",
        repo="owner/repo",
        relative_path="skills/x/SKILL.md",
        sha="deadbeef",
    )
    update_md = normalize_markdown(
        'CLAUDE_DIR="${HOME}/.claude"\ncp -r "$CLAUDE_DIR/x" ~/.claude/skills/x\n',
        repo="owner/repo",
        relative_path="skills/geo-update/SKILL.md",
        sha="deadbeef",
    )
    assert "CLAUDE_DIR" not in update_md
    assert ".claude" not in update_md
    assert 'AGENT_DIR="${HOME}/.agents"' in update_md
    assert "{SKILL_ROOT}" in output
    assert "mcp add" in output
    assert "upstream_repo: \"owner/repo\"" in output
    assert "upstream_commit: \"deadbeef\"" in output
    assert "deepseek-v4.1-flash" in output
    assert "allowed-tools" not in output
    assert "name: seo-sample" in output
    assert "Sample skill that runs in" in output


def test_sync_from_tarball_filters_and_normalizes(tmp_path: Path):
    payload = _make_tarball({
        "LICENSE": b"MIT License\n",
        "README.md": b"# Upstream\n",
        "skills/my-skill/SKILL.md": b"---\nname: my-skill\ndescription: \"Useful skill\"\n---\n# Body Claude Code\n",
        "skills/my-skill/references/guide.md": b"# Guide\n",
        "skills/my-skill/logo.png": b"\x89PNG",
        "scripts/check.py": b"print('x')\n",
        "scripts/claude-seo": b"#!/usr/bin/env bash\n",
        "requirements.txt": b"requests>=2\n",
        "tools/ignored.py": b"print('ignored')\n",
    })
    record = sync_from_tarball("claude-seo", payload, sha="abc123", upstream_dir=tmp_path)
    dest = tmp_path / "claude-seo"
    assert record["file_count"] == 7
    assert (dest / "LICENSE").read_text() == "MIT License\n"
    assert (dest / "README.md").read_text() == "# Upstream\n"
    assert not (dest / "skills/my-skill/logo.png").exists()
    assert (dest / "scripts/check.py").exists()
    assert (dest / "scripts/claude-seo").exists()
    assert (dest / "requirements.txt").exists()
    assert not (dest / "tools/ignored.py").exists()
    skill_text = (dest / "skills/my-skill/SKILL.md").read_text()
    assert "name: my-skill" in skill_text
    assert "description: \"Useful skill\"" in skill_text
    assert "upstream_commit: \"abc123\"" in skill_text
    assert "Claude Code" not in skill_text
    assert "the agent runtime" in skill_text
    assert (dest / "skills/my-skill/references/guide.md").exists()


def test_sync_all_and_catalog_roundtrip(tmp_path: Path):
    tarballs = {
        "AgriciDaniel/claude-seo": _make_tarball({
            "LICENSE": b"MIT\n",
            "skills/seo-audit/SKILL.md": b"---\nname: seo-audit\ndescription: Site audit\n---\n# Audit\n",
        }),
        "coreyhaines31/marketingskills": _make_tarball({
            "LICENSE": b"MIT\n",
            "skills/seo-audit/SKILL.md": b"---\nname: seo-audit\ndescription: Marketing audit\n---\n# Audit\n",
            "skills/copywriting/SKILL.md": b"---\nname: copywriting\ndescription: Write copy\n---\n# Copy\n",
        }),
        "Ryze-AI-Adgent/open-seo-mcp-claude-skills": _make_tarball({
            "LICENSE": b"MIT\n",
            "skills/rank-tracking/SKILL.md": b"---\nname: rank-tracking\ndescription: Rankings\n---\n# Rank\n",
        }),
        "zubair-trabzada/geo-seo-claude": _make_tarball({
            "LICENSE": b"MIT\n",
            "skills/geo-audit/SKILL.md": b"---\nname: geo-audit\ndescription: GEO audit\n---\n# GEO\n",
        }),
    }

    def fake_resolve(repo: str, token: str | None) -> str:
        return f"sha-{repo.split('/')[1]}"

    def fake_download(repo: str, ref: str, token: str | None) -> bytes:
        return tarballs[repo]

    result = sync_all(upstream_dir=tmp_path, resolve_sha=fake_resolve, download=fake_download)
    assert result["errors"] == []
    assert len(result["synced"]) == 4
    assert result["manifest_changed"] is True

    manifest = json.loads((tmp_path / "MANIFEST.json").read_text())
    assert set(manifest["repos"]) == {
        "claude-seo",
        "marketingskills",
        "open-seo-mcp-claude-skills",
        "geo-seo-claude",
    }
    assert (tmp_path / "ATTRIBUTION.md").exists()
    assert (tmp_path / "claude-seo" / "UPSTREAM.json").exists()

    skills = list_skills(tmp_path)
    assert len(skills) == 5
    names = {s["name"] for s in skills}
    assert {"seo-audit", "copywriting", "rank-tracking", "geo-audit"} <= names
    assert len(list_skills(tmp_path, source="marketingskills")) == 2
    assert [s["name"] for s in list_skills(tmp_path, search="geo")] == ["geo-audit"]
    assert list_skills(tmp_path, search="zzz-nothing") == []

    catalog = build_catalog_markdown(tmp_path)
    assert "**Total: 5 skills from 4 upstream repositories.**" in catalog
    assert "`marketingskills/skills/copywriting/SKILL.md`" in catalog
    assert "`geo-seo-claude/skills/geo-audit/SKILL.md`" in catalog

    # A second sync with identical SHAs is stable for the repos map.
    result2 = sync_all(upstream_dir=tmp_path, resolve_sha=fake_resolve, download=fake_download)
    assert result2["manifest_changed"] is False
