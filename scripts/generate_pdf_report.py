#!/usr/bin/env python3
"""Generate a PDF report from an audit JSON file (stdlib only).

Fills the gap left by upstream geo-seo-claude, whose docs reference
``scripts/generate_pdf_report.py`` without shipping it. Works with any
seo-geo-mega-skills ``report.json`` (and with simple GEO score JSON files).

Usage:
    python3 scripts/generate_pdf_report.py report.json -o report.pdf
    cat report.json | python3 scripts/generate_pdf_report.py
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from seo_geo_mega_skills.pdf import render_pdf  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a PDF report from audit JSON")
    parser.add_argument("input", nargs="?", help="Path to audit JSON (defaults to stdin)")
    parser.add_argument("-o", "--output", help="Output PDF path")
    args = parser.parse_args(argv)

    if args.input:
        source = Path(args.input)
        text = source.read_text(encoding="utf-8")
        default_output = str(source.with_suffix(".pdf"))
    else:
        text = sys.stdin.read()
        default_output = "report.pdf"

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        print(f"Invalid JSON: {exc}", file=sys.stderr)
        return 1
    if not isinstance(data, dict):
        print("JSON input must be an object", file=sys.stderr)
        return 1

    # Accept minimal GEO style JSON by mapping common keys into a report shape.
    if "scores" not in data:
        score = data.get("geo_score", data.get("score", data.get("overall_score", 0)))
        numeric = int(score) if isinstance(score, (int, float)) or str(score).isdigit() else 0
        data = {
            "target": data.get("url") or data.get("site") or data.get("target") or "GEO report",
            "generated_at": data.get("generated_at") or data.get("date") or "",
            "engine": "seo-geo-mega-skills",
            "engine_version": data.get("engine_version", ""),
            "model": data.get("model", "unspecified"),
            "model_tier": data.get("model_tier", "unknown"),
            "scores": {"seo": numeric, "geo": numeric, "overall": numeric},
            "counts": {"total_pass": 0, "total_warn": 0, "total_fail": 0},
            "verdict": data.get("verdict", "n/a"),
            "checks": data.get("checks", []),
            "facts": data.get("facts", {}),
            "integrations": data.get("integrations", {}),
        }

    output = args.output or default_output
    target = Path(output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(render_pdf(data))
    print(f"PDF report written to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
