import json
import re

from seo_geo_mega_skills.audit import render_markdown
from seo_geo_mega_skills.pdf import render_pdf

SAMPLE_REPORT = {
    "target": "https://example.com/",
    "final_url": "https://example.com/",
    "generated_at": "2026-12-28T10:00:00+0000",
    "engine": "seo-geo-mega-skills",
    "engine_version": "4.1.0",
    "model": "deepseek-v4.1-flash",
    "model_tier": "chinese",
    "model_family": "deepseek",
    "data_source": "live-http",
    "scores": {"seo": 77, "geo": 64, "overall": 72},
    "counts": {
        "seo": {"pass": 12, "warn": 6, "fail": 1},
        "geo": {"pass": 5, "warn": 5, "fail": 1},
        "total_pass": 17,
        "total_warn": 11,
        "total_fail": 2,
    },
    "verdict": "adaptar",
    "checks": [
        {"id": "title", "category": "seo", "title": "Title tag", "status": "pass", "detail": "48 chars", "recommendation": "", "weight": 1.0},
        {"id": "llms", "category": "geo", "title": "llms.txt", "status": "warn", "detail": "Missing", "recommendation": "Add llms.txt with key pages and summaries.", "weight": 1.0},
        {"id": "canonical", "category": "seo", "title": "Canonical", "status": "fail", "detail": "Missing canonical", "recommendation": "Add a self-referencing canonical tag.", "weight": 1.0},
    ],
    "facts": {
        "title": "Example Domain",
        "title_length": 14,
        "meta_description": "Example description",
        "meta_description_length": 19,
        "h1": ["Example"],
        "h2_count": 2,
        "h3_count": 0,
        "lang": "en",
        "canonical": [],
        "jsonld_types": ["Organization"],
        "images": 3,
        "images_missing_alt": 1,
        "word_count": 450,
        "ttfb_seconds": 0.23,
        "robots": {"status": 200, "sitemaps": []},
        "sitemap": {"status": 200, "url_count": 12},
        "llms_txt": {"status": 404},
        "ai_crawlers_blocked": ["CCBot"],
        "ai_crawlers_explicit": ["GPTBot"],
        "broken_links": {},
        "broken_sitemap_urls": {},
    },
    "integrations": {
        "gsc": {
            "ok": True,
            "period": {"start": "2026-11-30", "end": "2026-12-26"},
            "totals": {"clicks": 15, "impressions": 150, "ctr": 0.1, "position": 5.3},
            "top_queries": [{"query": "seo barcelona", "clicks": 10, "impressions": 100, "ctr": 0.1, "position": 4.0}],
            "top_pages": [],
        },
        "ga4": {"ok": False, "error": "HTTP 403: forbidden"},
    },
}


def test_render_pdf_is_valid_multipage_pdf():
    pdf = render_pdf(SAMPLE_REPORT)
    assert pdf.startswith(b"%PDF-1.4\n")
    assert pdf.rstrip().endswith(b"%%EOF")
    assert b"/Type /Catalog" in pdf
    assert b"/BaseFont /Helvetica" in pdf
    pages = re.search(rb"/Type /Pages /Count (\d+)", pdf)
    assert pages is not None
    assert int(pages.group(1)) >= 1
    assert len(pdf) > 2500


def test_render_pdf_handles_unicode_and_missing_sections():
    report = {
        "target": "https://ejemplo.com/ñandú",
        "generated_at": "2026-12-28",
        "engine": "seo-geo-mega-skills",
        "engine_version": "4.1.0",
        "model": "qwen3",
        "model_tier": "chinese",
        "scores": {"seo": 20, "geo": 10, "overall": 16},
        "counts": {"total_pass": 0, "total_warn": 0, "total_fail": 0},
        "verdict": "descartar",
        "checks": [],
        "facts": {},
    }
    pdf = render_pdf(report)
    assert pdf.startswith(b"%PDF-1.4")
    assert b"%%EOF" in pdf


def test_markdown_renders_integrations_section():
    md = render_markdown(SAMPLE_REPORT)
    assert "## 📈 Google Search Console / GA4" in md
    assert "sc-domain" not in md
    assert "seo barcelona" in md
    assert "clicks=10" in md
    assert "GA4:** no disponible (HTTP 403: forbidden)" in md
    # JSON remians serialisable for downstream use
    json.dumps(SAMPLE_REPORT)
