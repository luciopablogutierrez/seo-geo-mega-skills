import json
import subprocess
import sys
from pathlib import Path

from tests.test_pdf import SAMPLE_REPORT

ROOT = Path(__file__).resolve().parent.parent


def test_generate_pdf_report_script(tmp_path):
    source = tmp_path / "report.json"
    source.write_text(json.dumps(SAMPLE_REPORT), encoding="utf-8")
    output = tmp_path / "out" / "report.pdf"
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "generate_pdf_report.py"), str(source), "-o", str(output)],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "PDF report written" in result.stdout
    data = output.read_bytes()
    assert data.startswith(b"%PDF-1.4")
    assert b"%%EOF" in data


def test_generate_pdf_report_script_accepts_minimal_geo_json(tmp_path):
    payload = {"url": "https://example.com", "geo_score": 71, "checks": []}
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "generate_pdf_report.py")],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        cwd=tmp_path,
        check=True,
    )
    assert "PDF report written" in result.stdout
    assert (tmp_path / "report.pdf").read_bytes().startswith(b"%PDF-1.4")


def test_watch_workflow_auto_resolves_upstream_issue():
    text = (ROOT / ".github" / "workflows" / "watch-upstreams.yml").read_text(encoding="utf-8")
    assert "pull-requests: write" in text
    assert "resolve:" in text
    assert "needs.watch.outputs.issue_number" in text
    assert "scripts/sync_upstreams.py" in text
    assert "python -m pytest -q" in text
    assert "gh issue close" in text
    assert "Closes #${ISSUE_NUMBER}" in text
    # Auto-merge is intentional (owner-requested): PRs are merged automatically after tests pass.
    assert "--draft" not in text
    assert "gh pr merge" in text
    assert "--auto" in text
    # Safety guardrails must remain.
    assert "MAX_CHANGED_FILES" in text
    assert "Diff guardrail" in text


def test_workflows_are_valid_yaml():
    yaml = __import__("pytest").importorskip("yaml")
    for path in [
        ROOT / ".github" / "workflows" / "watch-upstreams.yml",
        ROOT / ".github" / "workflows" / "ci.yml",
        ROOT / ".github" / "workflows" / "sync-upstreams.yml",
        ROOT / "templates" / "github-actions" / "satellite-hub.yml",
    ]:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert isinstance(data, dict)
        assert "jobs" in data


def test_satellite_hub_workflow_template_is_safe():
    text = (ROOT / "templates" / "github-actions" / "satellite-hub.yml").read_text(encoding="utf-8")
    assert "seo-geo-audit analyze-conflict" in text
    assert "actions/upload-artifact@v4" in text
    assert "action == 'close'" in text
    # Never auto-merge or push from the satellite workflow.
    assert "pulls" not in text
    assert "git merge" not in text
    assert "git push" not in text
