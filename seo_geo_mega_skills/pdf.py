"""Zero-dependency PDF report renderer with vector charts (stdlib only)."""

from __future__ import annotations

import zlib
from typing import Any

PAGE_W = 595.28
PAGE_H = 841.89
MARGIN = 42.0
CONTENT_W = PAGE_W - 2 * MARGIN

# Colors (RGB 0..1)
INK = (0.12, 0.15, 0.22)
MUTED = (0.42, 0.46, 0.55)
LINE = (0.86, 0.88, 0.92)
ACCENT = (0.39, 0.40, 0.95)  # indigo
TEAL = (0.05, 0.65, 0.68)
GREEN = (0.13, 0.65, 0.36)
AMBER = (0.86, 0.55, 0.10)
RED = (0.82, 0.20, 0.24)
LIGHT = (0.95, 0.96, 0.98)
WHITE = (1.0, 1.0, 1.0)


def _escape(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace("(", "\\(")
        .replace(")", "\\)")
        .replace("\r", " ")
        .replace("\n", " ")
    )


def _encode(text: str) -> str:
    """Encode to a WinAnsi-compatible byte string safe for standard PDF fonts."""
    replacements = {
        "\u2013": "-", "\u2014": "-", "\u2018": "'", "\u2019": "'",
        "\u201c": '"', "\u201d": '"', "\u2026": "...", "\u2022": "-",
        "\u2192": "->", "\u2713": "ok", "\u2717": "x", "\u00a0": " ",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    out = []
    for ch in text:
        if ord(ch) < 32:
            out.append(" ")
            continue
        try:
            ch.encode("cp1252")
            out.append(ch)
        except UnicodeEncodeError:
            out.append("?")
    return "".join(out)


def _hex(color: tuple[float, float, float]) -> str:
    return f"{color[0]:.3f} {color[1]:.3f} {color[2]:.3f}"


def _score_color(value: int) -> tuple[float, float, float]:
    if value >= 80:
        return GREEN
    if value >= 60:
        return AMBER
    return RED


def _text_width(text: str, size: float, bold: bool = False) -> float:
    # Approximate Helvetica metrics; accurate enough for line wrapping.
    factor = 0.56 if bold else 0.52
    return len(text) * size * factor


def _wrap(text: str, size: float, max_width: float, bold: bool = False) -> list[str]:
    words = _encode(text).split()
    if not words:
        return [""]
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if not current or _text_width(candidate, size, bold) <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


class _PDF:
    def __init__(self) -> None:
        self.pages: list[list[str]] = []
        self.page_no = 0
        self.y = 0.0
        self._new_page()

    # -- low level ---------------------------------------------------------
    def _new_page(self) -> None:
        self.pages.append([])
        self.page_no += 1
        self.y = PAGE_H - MARGIN

    @property
    def ops(self) -> list[str]:
        return self.pages[-1]

    def ensure(self, height: float) -> None:
        if self.y - height < MARGIN + 24:
            self._new_page()

    def new_page(self) -> None:
        self._new_page()

    def rect(self, x: float, y: float, w: float, h: float, fill: tuple[float, float, float], stroke: tuple[float, float, float] | None = None) -> None:
        ops = [f"q {_hex(fill)} rg {x:.2f} {y:.2f} {w:.2f} {h:.2f} re f"]
        if stroke is not None:
            ops.append(f"q {_hex(stroke)} RG 0.7 w {x:.2f} {y:.2f} {w:.2f} {h:.2f} re S Q")
        ops.append("Q")
        self.ops.append(" ".join(ops))

    def line(self, x1: float, y1: float, x2: float, y2: float, color: tuple[float, float, float] = LINE, width: float = 0.6) -> None:
        self.ops.append(f"q {_hex(color)} RG {width:.2f} w {x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S Q")

    def text(self, x: float, y: float, text: str, size: float = 10.0, *, bold: bool = False, italic: bool = False, color: tuple[float, float, float] = INK) -> None:
        font = "F2" if bold else ("F3" if italic else "F1")
        encoded = _escape(_encode(text))
        self.ops.append(
            f"BT {_hex(color)} rg /{font} {size:.2f} Tf 1 0 0 1 {x:.2f} {y:.2f} Tm ({encoded}) Tj ET"
        )

    # -- layout helpers ----------------------------------------------------
    def paragraph(self, text: str, size: float = 9.5, *, bold: bool = False, italic: bool = False, color: tuple[float, float, float] = INK, x: float = MARGIN, width: float = CONTENT_W, leading: float | None = None, gap: float = 2.0) -> None:
        leading = leading or size * 1.35
        for line in _wrap(text, size, width, bold):
            self.ensure(leading + gap)
            self.text(x, self.y - size, line, size, bold=bold, italic=italic, color=color)
            self.y -= leading
        self.y -= gap

    def section_title(self, title: str) -> None:
        self.ensure(34)
        self.y -= 8
        self.rect(MARGIN, self.y - 2, CONTENT_W, 22, LIGHT)
        self.rect(MARGIN, self.y - 2, 3.5, 22, ACCENT)
        self.text(MARGIN + 10, self.y + 5, title, 11.5, bold=True, color=INK)
        self.y -= 26

    # -- render ------------------------------------------------------------
    def to_bytes(self) -> bytes:
        # Add footer with page numbers before serialising.
        for idx, ops in enumerate(self.pages, 1):
            footer_y = 24
            ops.append(
                f"q {_hex(LINE)} RG 0.5 w {MARGIN:.2f} {footer_y + 12:.2f} m {PAGE_W - MARGIN:.2f} {footer_y + 12:.2f} l S Q"
            )
            ops.append(
                f"BT {_hex(MUTED)} rg /F1 7.5 Tf 1 0 0 1 {MARGIN:.2f} {footer_y:.2f} Tm (seo-geo-mega-skills - model-agnostic SEO + GEO audit) Tj ET"
            )
            ops.append(
                f"BT {_hex(MUTED)} rg /F1 7.5 Tf 1 0 0 1 {PAGE_W - MARGIN - 46:.2f} {footer_y:.2f} Tm (Page {idx} / {len(self.pages)}) Tj ET"
            )

        page_ids: list[int] = []
        next_id = 6
        page_streams: list[tuple[int, int, bytes]] = []
        for ops in self.pages:
            raw = ("\n".join(ops)).encode("latin-1", "replace")
            page_id, content_id = next_id, next_id + 1
            next_id += 2
            page_ids.append(page_id)
            page_streams.append((page_id, content_id, raw))
        object_map: dict[int, bytes] = {
            1: b"<< /Type /Catalog /Pages 2 0 R >>",
            2: (
                f"<< /Type /Pages /Count {len(page_ids)} /Kids ["
                + " ".join(f"{pid} 0 R" for pid in page_ids)
                + "] >>"
            ).encode("latin-1"),
            3: b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
            4: b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>",
            5: b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique /Encoding /WinAnsiEncoding >>",
        }
        for page_id, content_id, raw in page_streams:
            compressed = zlib.compress(raw, 9)
            object_map[page_id] = (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {PAGE_W:.2f} {PAGE_H:.2f}] "
                f"/Resources << /Font << /F1 3 0 R /F2 4 0 R /F3 5 0 R >> >> /Contents {content_id} 0 R >>"
            ).encode("latin-1")
            object_map[content_id] = (
                f"<< /Length {len(compressed)} /Filter /FlateDecode >>\nstream\n".encode("latin-1")
                + compressed
                + b"\nendstream"
            )

        max_id = max(object_map)
        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets: dict[int, int] = {}
        for obj_id in range(1, max_id + 1):
            body = object_map.get(obj_id)
            if body is None:
                continue
            offsets[obj_id] = len(out)
            out.extend(f"{obj_id} 0 obj\n".encode("latin-1"))
            out.extend(body)
            out.extend(b"\nendobj\n")
        xref_pos = len(out)
        out.extend(f"xref\n0 {max_id + 1}\n".encode("latin-1"))
        out.extend(b"0000000000 65535 f \n")
        for obj_id in range(1, max_id + 1):
            if obj_id in offsets:
                out.extend(f"{offsets[obj_id]:010d} 00000 n \n".encode("latin-1"))
            else:
                out.extend(b"0000000000 65535 f \n")
        out.extend(
            (
                f"trailer\n<< /Size {max_id + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n"
            ).encode("latin-1")
        )
        return bytes(out)


def _score_card(pdf: _PDF, x: float, y: float, w: float, h: float, label: str, value: int) -> None:
    color = _score_color(value)
    pdf.rect(x, y, w, h, WHITE, stroke=LINE)
    pdf.rect(x, y, w, 5, color)
    pdf.text(x + 12, y + h - 20, label.upper(), 8, bold=True, color=MUTED)
    pdf.text(x + 12, y + 22, str(value), 30, bold=True, color=INK)
    pdf.text(x + 12 + _text_width(str(value), 30, True) + 4, y + 24, "/100", 10, color=MUTED)


def _bar(pdf: _PDF, x: float, y: float, w: float, h: float, value: int, color: tuple[float, float, float]) -> None:
    pdf.rect(x, y, w, h, LIGHT)
    fill_w = max(0.0, min(1.0, value / 100.0)) * w
    if fill_w > 0:
        pdf.rect(x, y, fill_w, h, color)


def _stacked_bar(pdf: _PDF, x: float, y: float, w: float, h: float, counts: dict[str, int]) -> None:
    total = sum(counts.values()) or 1
    pdf.rect(x, y, w, h, LIGHT)
    cursor = x
    for key, color in (("pass", GREEN), ("warn", AMBER), ("fail", RED)):
        part = counts.get(key, 0) / total * w
        if part > 0:
            pdf.rect(cursor, y, part, h, color)
            cursor += part


def render_pdf(report: dict[str, Any]) -> bytes:
    """Render an audit report dict into a PDF document with vector charts."""
    pdf = _PDF()
    scores = report.get("scores", {})
    counts = report.get("counts", {})
    facts = report.get("facts", {})
    checks = report.get("checks", [])
    seo = int(scores.get("seo", 0))
    geo = int(scores.get("geo", 0))
    overall = int(scores.get("overall", 0))

    # ---- Header ----------------------------------------------------------
    pdf.rect(0, PAGE_H - 112, PAGE_W, 112, INK)
    pdf.rect(0, PAGE_H - 112, PAGE_W, 4, ACCENT)
    pdf.text(MARGIN, PAGE_H - 50, "SEO + GEO Audit Report", 22, bold=True, color=WHITE)
    pdf.text(MARGIN, PAGE_H - 72, _encode(str(report.get("target", ""))), 11.5, color=(0.85, 0.87, 0.95))
    meta = (
        f"Model: {report.get('model', '?')} ({report.get('model_tier', '?')})  |  "
        f"Engine: {report.get('engine', '?')} v{report.get('engine_version', '?')}  |  "
        f"Generated: {report.get('generated_at', '?')}"
    )
    pdf.text(MARGIN, PAGE_H - 91, meta, 8.5, color=(0.72, 0.75, 0.85))
    pdf.y = PAGE_H - 136

    # ---- Score cards -----------------------------------------------------
    card_w = (CONTENT_W - 20) / 3
    card_y = pdf.y - 86
    _score_card(pdf, MARGIN, card_y, card_w, 80, "SEO", seo)
    _score_card(pdf, MARGIN + card_w + 10, card_y, card_w, 80, "GEO", geo)
    _score_card(pdf, MARGIN + 2 * (card_w + 10), card_y, card_w, 80, "Overall", overall)
    pdf.y = card_y - 18

    verdict = str(report.get("verdict", "?"))
    verdict_color = GREEN if overall >= 80 else (AMBER if overall >= 60 else RED)
    pdf.rect(MARGIN, pdf.y - 18, CONTENT_W, 22, LIGHT)
    pdf.text(MARGIN + 10, pdf.y - 11, f"Verdict: {verdict}", 10.5, bold=True, color=verdict_color)
    summary = (
        f"Checks: {counts.get('total_pass', 0)} pass  |  "
        f"{counts.get('total_warn', 0)} warn  |  {counts.get('total_fail', 0)} fail"
    )
    pdf.text(MARGIN + 200, pdf.y - 11, summary, 9.5, color=MUTED)
    pdf.y -= 30

    # ---- Score bar chart -------------------------------------------------
    pdf.section_title("Score breakdown")
    chart_top = pdf.y
    for label, value, color in (("SEO", seo, ACCENT), ("GEO", geo, TEAL), ("Overall", overall, _score_color(overall))):
        pdf.text(MARGIN, chart_top - 2, label, 9.5, bold=True, color=INK)
        _bar(pdf, MARGIN + 70, chart_top - 5, CONTENT_W - 120, 12, value, color)
        pdf.text(MARGIN + CONTENT_W - 42, chart_top - 2, f"{value}/100", 9, bold=True, color=INK)
        chart_top -= 24
    pdf.y = chart_top - 4

    # ---- Category pass/warn/fail stacked bars ----------------------------
    by_cat: dict[str, dict[str, int]] = {}
    for ch in checks:
        cat = "SEO" if ch.get("category") == "seo" else "GEO"
        bucket = by_cat.setdefault(cat, {"pass": 0, "warn": 0, "fail": 0})
        status = ch.get("status", "warn")
        if status in bucket:
            bucket[status] += 1
    if by_cat:
        pdf.section_title("Checks by category")
        pdf.text(MARGIN, pdf.y - 2, "pass", 8.5, bold=True, color=GREEN)
        pdf.text(MARGIN + 40, pdf.y - 2, "warn", 8.5, bold=True, color=AMBER)
        pdf.text(MARGIN + 82, pdf.y - 2, "fail", 8.5, bold=True, color=RED)
        pdf.y -= 16
        for cat in ("SEO", "GEO"):
            bucket = by_cat.get(cat)
            if not bucket:
                continue
            pdf.ensure(26)
            pdf.text(MARGIN, pdf.y - 4, cat, 9.5, bold=True, color=INK)
            _stacked_bar(pdf, MARGIN + 70, pdf.y - 8, CONTENT_W - 190, 14, bucket)
            pdf.text(
                MARGIN + CONTENT_W - 108,
                pdf.y - 4,
                f"{bucket['pass']} / {bucket['warn']} / {bucket['fail']}",
                9,
                color=MUTED,
            )
            pdf.y -= 24

    # ---- Facts -----------------------------------------------------------
    pdf.section_title("Key facts")
    fact_lines = [
        ("Title", f"{facts.get('title', '')} ({facts.get('title_length', 0)} chars)"),
        ("Meta description", f"{facts.get('meta_description_length', 0)} chars"),
        ("H1", ", ".join(facts.get("h1", [])) or "none"),
        ("H2 / H3", f"{facts.get('h2_count', 0)} / {facts.get('h3_count', 0)}"),
        ("Canonical", ", ".join(facts.get("canonical", [])) or "none"),
        ("JSON-LD types", ", ".join(facts.get("jsonld_types", [])) or "none"),
        ("Images", f"{facts.get('images', 0)} (missing alt: {facts.get('images_missing_alt', 0)})"),
        ("Approx. words", str(facts.get("word_count", 0))),
        ("TTFB", f"{facts.get('ttfb_seconds', 0)} s"),
        (
            "robots.txt / sitemap / llms.txt",
            f"{facts.get('robots', {}).get('status', '?')} / {facts.get('sitemap', {}).get('status', '?')} "
            f"({facts.get('sitemap', {}).get('url_count', 0)} URLs) / {facts.get('llms_txt', {}).get('status', '?')}",
        ),
    ]
    blocked = facts.get("ai_crawlers_blocked") or []
    if blocked:
        fact_lines.append(("AI crawlers blocked", ", ".join(blocked)))
    explicit = facts.get("ai_crawlers_explicit") or []
    if explicit:
        fact_lines.append(("AI crawler rules", ", ".join(explicit)))
    for label, value in fact_lines:
        pdf.ensure(17)
        pdf.text(MARGIN, pdf.y - 9, label, 9, bold=True, color=MUTED)
        for line in _wrap(str(value), 9, CONTENT_W - 150):
            pdf.ensure(14)
            pdf.text(MARGIN + 150, pdf.y - 9, line, 9, color=INK)
            pdf.y -= 13
        pdf.y -= 2

    # ---- Google integrations (optional) ----------------------------------
    integrations = report.get("integrations") or {}
    if integrations:
        pdf.new_page()
        pdf.section_title("Google integrations (GSC / GA4)")
        gsc = integrations.get("gsc") or {}
        ga4 = integrations.get("ga4") or {}
        for title, block in (("Search Console", gsc), ("GA4", ga4)):
            if not block:
                continue
            pdf.ensure(30)
            pdf.text(MARGIN, pdf.y - 8, title, 10.5, bold=True, color=INK)
            pdf.y -= 20
            if block.get("ok") is False:
                pdf.paragraph(f"Not available: {block.get('error', 'unknown error')}", 9, italic=True, color=MUTED)
                continue
            totals = block.get("totals") or {}
            if totals:
                parts = [f"{k}: {v}" for k, v in totals.items()]
                pdf.paragraph(" | ".join(parts), 9, color=INK)
            rows = block.get("top_queries") or block.get("top_pages") or []
            header = "Top queries" if block.get("top_queries") else "Top pages"
            if rows:
                pdf.ensure(18)
                pdf.text(MARGIN, pdf.y - 8, header, 8.5, bold=True, color=MUTED)
                pdf.y -= 14
                for row in rows[:10]:
                    pdf.ensure(14)
                    label = str(row.get("query") or row.get("page") or row.get("path") or "")
                    label = label[:70]
                    metric = "  ".join(
                        f"{k}={row[k]}" for k in ("clicks", "impressions", "ctr", "position", "sessions", "users", "views")
                        if k in row and row[k] is not None
                    )
                    pdf.text(MARGIN + 4, pdf.y - 8, label, 8.2, color=INK)
                    if metric:
                        pdf.text(MARGIN + 360, pdf.y - 8, metric[:70], 8.0, color=MUTED)
                    pdf.y -= 12
                pdf.y -= 6

    # ---- Priority action plan -------------------------------------------
    fails = [ch for ch in checks if ch.get("status") == "fail"]
    warns = [ch for ch in checks if ch.get("status") == "warn"]
    priority = fails + warns
    pdf.section_title(f"Priority action plan ({len(priority)})")
    if not priority:
        pdf.paragraph("No pending actions: every check passes.", 9.5, color=GREEN)
    for idx, ch in enumerate(priority[:24], 1):
        cat = "SEO" if ch.get("category") == "seo" else "GEO"
        color = RED if ch.get("status") == "fail" else AMBER
        title = f"[{cat}] {ch.get('title', '')}"
        pdf.ensure(34)
        pdf.rect(MARGIN, pdf.y - 11, 16, 14, color)
        pdf.text(MARGIN + 4, pdf.y - 7.5, str(idx), 8, bold=True, color=WHITE)
        for line in _wrap(title, 9.5, CONTENT_W - 28, bold=True):
            pdf.ensure(14)
            pdf.text(MARGIN + 24, pdf.y - 8, line, 9.5, bold=True, color=INK)
            pdf.y -= 13
        detail = ch.get("recommendation") or ch.get("detail") or ""
        if detail:
            for line in _wrap(detail, 8.8, CONTENT_W - 28):
                pdf.ensure(12)
                pdf.text(MARGIN + 24, pdf.y - 7, line, 8.8, color=MUTED)
                pdf.y -= 11.5
        pdf.y -= 5

    return pdf.to_bytes()
