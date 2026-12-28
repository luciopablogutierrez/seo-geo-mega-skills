"""Cross-repo conflict analysis with CJK detection."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Iterable

# CJK Unified Ideographs, Extension A, Hiragana, Katakana, Hangul, CJK punctuation.
CJK_RE = re.compile(
    "[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff"
    "\u3040-\u309f\u30a0-\u30ff\uac00-\ud7af"
    "\u3000-\u303f\uff00-\uffef]"
)


def count_cjk_characters(text: str) -> int:
    if not text:
        return 0
    return len(CJK_RE.findall(text))


def has_cjk_characters(text: str, minimum: int = 1) -> bool:
    return count_cjk_characters(text) >= minimum


def detect_cjk_in_file(path: str | Path) -> dict[str, Any]:
    p = Path(path)
    try:
        content = p.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return {"path": str(p), "cjk_chars": 0, "has_cjk": False}
    count = count_cjk_characters(content)
    return {"path": str(p), "cjk_chars": count, "has_cjk": count > 0}


def _normalize_content(sat_content: Any) -> dict[str, str]:
    """Accept dict[path -> text], or iterable of paths, or None."""
    if not sat_content:
        return {}
    if isinstance(sat_content, dict):
        return {str(k): str(v) for k, v in sat_content.items()}
    result: dict[str, str] = {}
    for item in sat_content:
        detected = detect_cjk_in_file(item)
        if detected["has_cjk"]:
            content = Path(item).read_text(encoding="utf-8", errors="ignore")
            result[str(item)] = content
    return result


def analyze_conflict_severity(
    hub_files: Iterable[str] | set[str],
    sat_files: Iterable[str] | set[str],
    sat_content: dict[str, str] | None = None,
) -> dict[str, Any]:
    hub = {str(f).replace("\\", "/").lstrip("./") for f in (hub_files or set())}
    sat = {str(f).replace("\\", "/").lstrip("./") for f in (sat_files or set())}
    overlap = sorted(hub & sat)
    content = _normalize_content(sat_content)

    cjk_files: list[dict[str, Any]] = []
    total_cjk = 0
    for path, text in content.items():
        count = count_cjk_characters(text)
        if count:
            total_cjk += count
            cjk_files.append({"path": path, "cjk_chars": count})

    if not overlap:
        risk_level = "ninguno"
    else:
        ratio = len(overlap) / max(1, len(sat))
        if ratio >= 0.5:
            risk_level = "alto"
        elif ratio >= 0.2:
            risk_level = "medio"
        else:
            risk_level = "bajo"
        if cjk_files:
            risk_level = "alto" if risk_level == "alto" else "medio"

    return {
        "overlap_count": len(overlap),
        "overlapping_files": overlap,
        "risk_level": risk_level,
        "cjk_files": cjk_files,
        "cjk_files_count": len(cjk_files),
        "total_cjk_chars": total_cjk,
    }


def compute_conflict_score(
    hub_files: Iterable[str] | set[str],
    sat_files: Iterable[str] | set[str],
    sat_content: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Deterministic 0-100 conflict score.

    - Overlap ratio contributes up to 70 points.
    - CJK content (mixed-language noise) contributes up to 30 points.
    """
    result = analyze_conflict_severity(hub_files, sat_files, sat_content)
    sat_count = max(1, len(set(sat_files or [])))
    overlap_ratio = result["overlap_count"] / sat_count
    score = overlap_ratio * 70
    if result["total_cjk_chars"]:
        score += min(30, 10 + result["total_cjk_chars"] / 10)
    result["conflict_score"] = int(round(min(100, max(0, score))))
    return result
