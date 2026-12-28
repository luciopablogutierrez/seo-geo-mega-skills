from seo_geo_mega_skills.audit import extract_jsonld_types, parse_html, parse_robots, robots_blocks_all, sitemap_locs

SAMPLE_HTML = """<!doctype html>
<html lang="es">
<head>
  <title>Estudio Contable en Buenos Aires | Identidad PM</title>
  <meta name="description" content="Servicios contables e impositivos para PyMEs y profesionales. Asesoramiento personalizado en Buenos Aires.">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="canonical" href="https://example.com/">
  <meta property="og:title" content="Identidad PM">
  <script type="application/ld+json">{"@context":"https://schema.org","@type":"LocalBusiness","name":"Identidad PM","sameAs":["https://instagram.com/x"]}</script>
</head>
<body>
  <h1>Asesoramiento contable</h1>
  <h2>Servicios</h2>
  <ul><li>Uno</li><li>Dos</li></ul>
  <img src="a.png" alt="Equipo">
  <a href="/servicios">Servicios</a>
</body>
</html>"""


def test_parse_html_basic():
    p = parse_html(SAMPLE_HTML)
    assert p.lang == "es"
    assert p.title.startswith("Estudio Contable")
    assert p.meta["description"]
    assert p.meta["viewport"]
    assert len([t for t in p.headings if t[0] == "h1"]) == 1
    assert p.images[0]["alt"] == "Equipo"
    assert any(l["rel"] == "canonical" for l in p.links)
    assert p.jsonld


def test_extract_jsonld_types():
    types, objects, errors = extract_jsonld_types(['{"@type": "LocalBusiness", "name": "X"}'])
    assert "LocalBusiness" in types
    assert objects[0]["name"] == "X"
    assert errors == []


def test_extract_jsonld_invalid():
    types, _, errors = extract_jsonld_types(["{broken"])
    assert types == []
    assert errors


def test_robots_parsing_and_blocking():
    groups = parse_robots("User-agent: *\nDisallow: /admin\n\nUser-agent: GPTBot\nDisallow: /\n")
    assert not robots_blocks_all(groups, "*")
    assert robots_blocks_all(groups, "GPTBot")


def test_robots_blanket_block():
    groups = parse_robots("User-agent: *\nDisallow: /\n")
    assert robots_blocks_all(groups, "*")
    assert robots_blocks_all(groups, "GPTBot")


def test_sitemap_locs():
    xml = """<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
    <url><loc>https://example.com/</loc></url><url><loc>https://example.com/a</loc></url></urlset>"""
    assert sitemap_locs(xml) == ["https://example.com/", "https://example.com/a"]
    assert sitemap_locs("not xml") == []
