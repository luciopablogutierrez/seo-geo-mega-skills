from seo_geo_mega_skills.conflict import (
    analyze_conflict_severity,
    compute_conflict_score,
    count_cjk_characters,
    detect_cjk_in_file,
    has_cjk_characters,
)


def test_cjk_count():
    assert count_cjk_characters("Tecnología 中文 テスト 한국") >= 6
    assert count_cjk_characters("Hola Mundo - Hello World") == 0


def test_cjk_detection():
    assert has_cjk_characters("上海办公室")
    assert not has_cjk_characters("Hello World")


def test_detect_cjk_in_file(tmp_path):
    f = tmp_path / "doc.md"
    f.write_text("Contenido en 中文 con mezcla", encoding="utf-8")
    assert detect_cjk_in_file(f)["has_cjk"] is True
    f2 = tmp_path / "en.md"
    f2.write_text("Only English content", encoding="utf-8")
    assert detect_cjk_in_file(f2)["has_cjk"] is False


def test_no_overlap():
    result = analyze_conflict_severity({"a.md", "b.md"}, {"c.md", "d.md"}, {"c.md": "hola"})
    assert result["overlap_count"] == 0
    assert result["risk_level"] == "ninguno"
    assert result["cjk_files_count"] == 0


def test_overlap_and_cjk():
    result = analyze_conflict_severity(
        {"a.md", "b.md"},
        {"a.md", "c.md", "d.md"},
        {"a.md": "中文 contenido", "c.md": "texto normal"},
    )
    assert result["overlap_count"] == 1
    assert result["cjk_files_count"] == 1
    assert result["total_cjk_chars"] == 2


def test_conflict_score_bounds():
    low = compute_conflict_score({"a.md"}, {"b.md"}, {"b.md": "plain"})
    high = compute_conflict_score({"a.md", "b.md"}, {"a.md", "b.md"}, {"a.md": "中文" * 20, "b.md": "日本語" * 20})
    assert low["conflict_score"] == 0
    assert high["conflict_score"] > low["conflict_score"]
    assert 0 <= high["conflict_score"] <= 100
