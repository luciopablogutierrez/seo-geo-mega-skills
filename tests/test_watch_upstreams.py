from scripts.watch_upstreams import (
    build_issue_body,
    build_issue_title,
    check_upstreams,
    merge_state,
)


def test_merge_state_preserves_order_and_old_repos():
    old = {"repos": {"b/repo": {"sha": "2"}, "a/repo": {"sha": "1"}}}
    merged = merge_state(old, {"c/repo": {"sha": "3", "default_branch": "main"}})
    assert list(merged["repos"].keys()) == ["a/repo", "b/repo", "c/repo"]
    assert merged["repos"]["c/repo"]["sha"] == "3"
    assert "updated_at" in merged


def test_build_issue_title():
    assert build_issue_title([{"repo": "a/b"}]) == "Upstream update: a/b"
    assert "2 repos" in build_issue_title([{"repo": "a/b"}, {"repo": "c/d"}])


def test_build_issue_body_includes_verdict_and_files():
    changes = [{
        "repo": "a/b",
        "old_sha": "1111111" + "0" * 33,
        "new_sha": "2222222" + "0" * 33,
        "default_branch": "main",
        "compare_url": "https://github.com/a/b/compare/1111111...2222222",
        "changed_files": ["skills/seo-audit/SKILL.md", "README.md"],
        "analysis": {
            "overlap_count": 1,
            "conflict_score": 10,
            "risk_level": "bajo",
            "overlapping_files": ["README.md"],
        },
        "verdict": {"verdict": "adoptar", "action": "create-pr"},
    }]
    body = build_issue_body(changes, model="deepseek-v4.1-flash-free")
    assert "a/b" in body
    assert "`deepseek-v4.1-flash`" in body
    assert "chinese" in body
    assert "skills/seo-audit/SKILL.md" in body
    assert "**adoptar**" in body
    assert "10/100" in body


def test_check_upstreams_baselines_and_changes(monkeypatch):
    snapshots = {
        "a/b": {"default_branch": "main", "sha": "newsha", "release": "v2", "release_url": "u"},
        "c/d": {"default_branch": "main", "sha": "same", "release": "", "release_url": ""},
        "e/f": {"default_branch": "main", "sha": "first", "release": "", "release_url": ""},
    }
    monkeypatch.setattr("scripts.watch_upstreams.fetch_repo_snapshot", lambda repo, token=None: snapshots[repo])
    monkeypatch.setattr("scripts.watch_upstreams.fetch_changed_files", lambda repo, old, new, token=None: ["x.md"])
    monkeypatch.setattr("scripts.watch_upstreams.fetch_tree_paths", lambda repo, sha, token=None: {"x.md", "y.md"})

    state = {"repos": {"a/b": {"sha": "oldsha"}, "c/d": {"sha": "same"}}}
    changes, baselines, snaps, errors = check_upstreams(
        ["a/b", "c/d", "e/f"], state, hub_files={"x.md"})
    assert [c["repo"] for c in changes] == ["a/b"]
    assert baselines == ["e/f"]
    assert set(snaps) == {"a/b", "c/d", "e/f"}
    assert errors == []
    change = changes[0]
    assert change["old_sha"] == "oldsha"
    assert change["changed_files"] == ["x.md"]
    assert change["analysis"]["overlap_count"] == 1
    assert change["verdict"]["verdict"] in ("adoptar", "adaptar", "descartar")
