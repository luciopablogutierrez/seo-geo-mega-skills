"""Real SEO + GEO audit engine (stdlib only, no external API keys required)."""

from __future__ import annotations

import json
import re
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from typing import Any

USER_AGENT = "Mozilla/5.0 (compatible; seo-geo-mega-skills/3.1; +https://github.com/cuadruple-focta/seo-geo-mega-skills)"
AI_CRAWLERS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot", "Google-Extended", "CCBot", "Bytespider"]
ASSET_EXTENSIONS = (
    ".css", ".js", ".mjs", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".ico",
    ".woff", ".woff2", ".ttf", ".eot", ".mp4", ".webm", ".mp3", ".zip", ".pdf",
)


# ---------------------------------------------------------------------------
# Networking
# ---------------------------------------------------------------------------
def fetch(url: str, timeout: float = 15.0, method: str = "GET") -> dict[str, Any]:
    start = time.perf_counter()
    req = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            body_bytes = b"" if method == "HEAD" else resp.read()
            elapsed = time.perf_counter() - start
            charset = resp.headers.get_content_charset() or "utf-8"
            try:
                body = body_bytes.decode(charset, errors="replace")
            except LookupError:
                body = body_bytes.decode("utf-8", errors="replace")
            return {
                "ok": 200 <= resp.status < 300,
                "status": resp.status,
                "url": resp.geturl(),
                "headers": {k.lower(): v for k, v in resp.headers.items()},
                "body": body,
                "elapsed": elapsed,
                "error": None,
            }
    except urllib.error.HTTPError as exc:
        elapsed = time.perf_counter() - start
        headers = {k.lower(): v for k, v in (exc.headers.items() if exc.headers else [])}
        try:
            body = exc.read().decode("utf-8", errors="replace")
        except Exception:
            body = ""
        return {"ok": False, "status": exc.code, "url": url, "headers": headers, "body": body, "elapsed": elapsed, "error": f"HTTP {exc.code}"}
    except Exception as exc:  # noqa: BLE001
        elapsed = time.perf_counter() - start
        return {"ok": False, "status": 0, "url": url, "headers": {}, "body": "", "elapsed": elapsed, "error": str(exc)}


# ---------------------------------------------------------------------------
# HTML parsing
# ---------------------------------------------------------------------------
class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.meta: dict[str, str] = {}
        self.meta_property: dict[str, str] = {}
        self.meta_http: dict[str, str] = {}
        self.links: list[dict[str, str]] = []
        self.anchors: list[dict[str, str]] = []
        self.images: list[dict[str, str]] = []
        self.headings: list[tuple[str, str]] = []
        self.jsonld: list[str] = []
        self.scripts: list[str] = []
        self.lang = ""
        self._in_title = False
        self._in_jsonld = False
        self._in_script = False
        self._heading_tag: str | None = None
        self._heading_buf: list[str] = []
        self._buf: list[str] = []
        self._list_items = 0
        self._tables = 0
        self._in_style = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = {k.lower(): (v or "") for k, v in attrs}
        tag = tag.lower()
        if tag == "html":
            self.lang = attr.get("lang", "")
        elif tag == "title":
            self._in_title = True
            self._buf = []
        elif tag == "meta":
            name = attr.get("name", "").lower()
            prop = attr.get("property", "").lower()
            if name:
                self.meta[name] = attr.get("content", "")
            if prop:
                self.meta_property[prop] = attr.get("content", "")
            if attr.get("http-equiv"):
                self.meta_http[attr["http-equiv"].lower()] = attr.get("content", "")
        elif tag == "link":
            self.links.append({"rel": attr.get("rel", "").lower(), "href": attr.get("href", ""), "hreflang": attr.get("hreflang", ""), "type": attr.get("type", "")})
        elif tag == "a":
            self.anchors.append({"href": attr.get("href", ""), "rel": attr.get("rel", ""), "text": "", "aria": attr.get("aria-label", "")})
        elif tag == "img":
            self.images.append({"src": attr.get("src", ""), "alt": attr.get("alt"), "loading": attr.get("loading", "")})
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._heading_tag = tag
            self._heading_buf = []
        elif tag == "script":
            stype = attr.get("type", "").lower()
            if "ld+json" in stype:
                self._in_jsonld = True
                self._buf = []
            else:
                self._in_script = True
                if attr.get("src"):
                    self.scripts.append(attr["src"])
        elif tag in ("ul", "ol"):
            self._list_items += 1
        elif tag == "table":
            self._tables += 1
        elif tag == "style":
            self._in_style = True

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "title":
            self._in_title = False
            self.title = "".join(self._buf).strip()
        elif tag == "script":
            if self._in_jsonld:
                self.jsonld.append("".join(self._buf).strip())
                self._in_jsonld = False
            self._in_script = False
            self._buf = []
        elif tag and self._heading_tag == tag:
            text = " ".join("".join(self._heading_buf).split())
            if text:
                self.headings.append((tag, text))
            self._heading_tag = None
            self._heading_buf = []
        elif tag == "style":
            self._in_style = False

    def handle_data(self, data: str) -> None:
        if self._in_title or self._in_jsonld or self._heading_tag or self._in_style or self._in_script:
            if self._in_style:
                return
            self._buf.append(data)
            if self._heading_tag:
                self._heading_buf.append(data)


def parse_html(html: str) -> PageParser:
    parser = PageParser()
    try:
        parser.feed(html or "")
    except Exception:  # noqa: BLE001
        pass
    return parser


def extract_jsonld_types(blocks: list[str]) -> tuple[list[str], list[dict[str, Any]], list[str]]:
    types: list[str] = []
    objects: list[dict[str, Any]] = []
    errors: list[str] = []

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            t = node.get("@type")
            if isinstance(t, str):
                types.append(t)
            elif isinstance(t, list):
                types.extend(str(x) for x in t)
            if "@type" in node:
                objects.append(node)
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    for block in blocks:
        if not block.strip():
            continue
        try:
            data = json.loads(block)
        except json.JSONDecodeError as exc:
            errors.append(str(exc))
            continue
        walk(data)
    # de-duplicate, preserve order
    seen: set[str] = set()
    unique = [t for t in types if not (t in seen or seen.add(t))]
    return unique, objects, errors


# ---------------------------------------------------------------------------
# robots.txt / sitemap helpers
# ---------------------------------------------------------------------------
def parse_robots(text: str) -> dict[str, list[tuple[str, str]]]:
    groups: dict[str, list[tuple[str, str]]] = {}
    current: list[str] = []
    last_was_agent = False
    for raw in (text or "").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, _, value = line.partition(":")
        key = key.strip().lower()
        value = value.strip()
        if key == "user-agent":
            if not last_was_agent:
                current = []
            current.append(value)
            groups.setdefault(value, [])
            last_was_agent = True
        elif key in ("disallow", "allow", "sitemap", "crawl-delay"):
            last_was_agent = False
            if key == "sitemap":
                groups.setdefault("__sitemaps__", []).append((key, value))
            for agent in current or ["*"]:
                groups.setdefault(agent, []).append((key, value))
    return groups


def robots_blocks_all(groups: dict[str, list[tuple[str, str]]], agent: str) -> bool:
    rules = groups.get(agent) or groups.get("*") or []
    disallows = [v for k, v in rules if k == "disallow"]
    allows = [v for k, v in rules if k == "allow"]
    if "/" in allows:
        return False
    return "/" in disallows


def sitemap_locs(xml_text: str) -> list[str]:
    try:
        root = ET.fromstring(xml_text.encode("utf-8"))
    except ET.ParseError:
        return []
    locs: list[str] = []
    for elem in root.iter():
        tag = elem.tag.rsplit("}", 1)[-1].lower()
        if tag == "loc" and elem.text:
            locs.append(elem.text.strip())
    return locs


def is_same_host(a: str, b: str) -> bool:
    ha = urllib.parse.urlparse(a).netloc.lower().removeprefix("www.")
    hb = urllib.parse.urlparse(b).netloc.lower().removeprefix("www.")
    return ha == hb


def normalize_url(url: str) -> str:
    p = urllib.parse.urlparse(url)
    path = p.path or "/"
    if len(path) > 1 and path.endswith("/"):
        path = path.rstrip("/")
    return urllib.parse.urlunparse((p.scheme, p.netloc.lower(), path, "", p.query, ""))


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------
class Checks:
    def __init__(self) -> None:
        self.items: list[dict[str, Any]] = []

    def add(self, check_id: str, category: str, title: str, status: str, detail: str, recommendation: str = "", weight: float = 1.0) -> None:
        self.items.append({
            "id": check_id,
            "category": category,
            "title": title,
            "status": status,
            "detail": detail,
            "recommendation": recommendation if status != "pass" else "",
            "weight": weight,
        })


def _word_count(html: str) -> int:
    text = re.sub(r"<script.*?</script>|<style.*?</style>|<!--.*?-->", " ", html or "", flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"&[a-zA-Z#0-9]+;", " ", text)
    return len(re.findall(r"[\wÁÉÍÓÚáéíóúÑñÜü]+", text))


def run_audit(url: str, model: str = "deepseek-v4.1-flash", timeout: float = 15.0, check_links: bool = True) -> dict[str, Any]:
    from seo_geo_mega_skills import __version__
    from seo_geo_mega_skills.decision import MODELS, get_model_family, get_model_tier, resolve_model

    if "://" not in url:
        url = "https://" + url
    parsed = urllib.parse.urlparse(url)
    base = f"{parsed.scheme}://{parsed.netloc}"
    canonical_model = resolve_model(model)
    model_info = MODELS.get(canonical_model, {"tier": "unknown", "family": "unknown", "token_limit": 0})

    home = fetch(url, timeout)
    if not home["ok"] and home["status"] == 0:
        raise RuntimeError(f"No se pudo acceder a {url}: {home['error']}")

    parser = parse_html(home["body"])
    checks = Checks()
    meta = parser.meta
    props = parser.meta_property

    # ---- Fetch auxiliary resources ----------------------------------------
    robots_url = base + "/robots.txt"
    robots = fetch(robots_url, timeout)
    robots_groups = parse_robots(robots["body"]) if robots["status"] == 200 else {}

    sitemap_url = base + "/sitemap.xml"
    sm_declared = [v for k, v in robots_groups.get("__sitemaps__", []) if k == "sitemap"]
    if sm_declared and not any("sitemap.xml" in u for u in sm_declared):
        sitemap_url = sm_declared[0]
    sitemap = fetch(sitemap_url, timeout)
    sitemap_urls = sitemap_locs(sitemap["body"]) if sitemap["status"] == 200 else []

    llms = fetch(base + "/llms.txt", timeout)

    # ---- Internal links / sitemap URL health -------------------------------
    internal_pages: list[str] = []
    seen_links: set[str] = set()
    for a in parser.anchors:
        href = (a.get("href") or "").strip()
        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:", "whatsapp:")):
            continue
        absolute = urllib.parse.urljoin(home["url"] or url, href)
        if not absolute.startswith(("http://", "https://")):
            continue
        if not is_same_host(absolute, url):
            continue
        path = urllib.parse.urlparse(absolute).path.lower()
        if path.endswith(ASSET_EXTENSIONS):
            continue
        clean = normalize_url(absolute)
        if clean not in seen_links:
            seen_links.add(clean)
            internal_pages.append(clean)

    link_statuses: dict[str, int] = {}
    if check_links:
        for link in internal_pages[:20]:
            if normalize_url(link) == normalize_url(url):
                link_statuses[link] = home["status"]
                continue
            r = fetch(link, timeout, method="GET")
            link_statuses[link] = r["status"]
    broken_links = {u: s for u, s in link_statuses.items() if s != 200}

    sitemap_statuses: dict[str, int] = {}
    sitemap_bodies: dict[str, str] = {}
    if check_links:
        for u in sitemap_urls[:20]:
            if normalize_url(u) == normalize_url(url):
                sitemap_statuses[u] = home["status"]
                sitemap_bodies[u] = home["body"]
            else:
                r = fetch(u, timeout, method="GET")
                sitemap_statuses[u] = r["status"]
                if r["ok"]:
                    sitemap_bodies[u] = r["body"]
    broken_sitemap = {u: s for u, s in sitemap_statuses.items() if s != 200}

    # ---- SEO checks ---------------------------------------------------------
    scheme = parsed.scheme.lower()
    checks.add("https", "seo", "HTTPS", "pass" if scheme == "https" else "fail",
               f"Esquema: {scheme}", "Servir el sitio por HTTPS.", weight=2)

    hsts = home["headers"].get("strict-transport-security", "")
    checks.add("hsts", "seo", "HSTS (Strict-Transport-Security)", "pass" if hsts else "warn",
               f"Header HSTS: {hsts or 'ausente'}", "Agregar Strict-Transport-Security con max-age >= 15552000.", weight=1)

    home_status = home["status"]
    checks.add("http_status", "seo", "Respuesta HTTP del home", "pass" if home_status == 200 else "fail",
               f"Status {home_status}", "Corregir el status del home.", weight=2)

    # robots
    if robots["status"] == 200:
        blocked_all = robots_blocks_all(robots_groups, "*")
        noindex_meta = "noindex" in meta.get("robots", "").lower() or "noindex" in home["headers"].get("x-robots-tag", "").lower()
        if blocked_all:
            checks.add("robots_txt", "seo", "robots.txt", "fail", "robots.txt bloquea el crawl con 'Disallow: /'", "Permitir el crawl general (dejar solo reglas específicas).", weight=2)
        elif noindex_meta:
            checks.add("robots_txt", "seo", "robots.txt / indexabilidad", "fail", "El home tiene meta robots noindex o header X-Robots-Tag noindex", "Quitar noindex del home.", weight=2)
        else:
            checks.add("robots_txt", "seo", "robots.txt", "pass", f"Presente y permite el crawl. Referencia sitemap: {'sí' if 'sitemap' in robots['body'].lower() else 'no'}", "", weight=2)
    else:
        checks.add("robots_txt", "seo", "robots.txt", "fail", f"No existe o no responde (status {robots['status']})", "Publicar robots.txt con referencia al sitemap.", weight=2)

    # sitemap
    if sitemap["status"] == 200 and sitemap_urls:
        checks.add("sitemap", "seo", "sitemap.xml", "pass", f"Presente con {len(sitemap_urls)} URLs declaradas", "", weight=2)
    elif sitemap["status"] == 200:
        checks.add("sitemap", "seo", "sitemap.xml", "warn", "Responde 200 pero no se pudieron leer URLs (<loc>)", "Verificar XML del sitemap.", weight=1)
    else:
        checks.add("sitemap", "seo", "sitemap.xml", "fail", f"No disponible (status {sitemap['status']})", "Crear y declarar sitemap.xml en robots.txt.", weight=2)

    # title
    title = parser.title.strip()
    tlen = len(title)
    if not title:
        checks.add("title", "seo", "Title tag", "fail", "Ausente", "Agregar title único de 50-60 caracteres.", weight=3)
    elif 50 <= tlen <= 60:
        checks.add("title", "seo", "Title tag", "pass", f"'{title}' ({tlen} chars)", "", weight=3)
    elif 30 <= tlen <= 70:
        checks.add("title", "seo", "Title tag", "warn", f"'{title}' ({tlen} chars) — fuera del rango ideal 50-60", "Ajustar a 50-60 caracteres.", weight=3)
    else:
        checks.add("title", "seo", "Title tag", "fail", f"'{title}' ({tlen} chars) — longitud inadecuada", "Reescribir a 50-60 caracteres.", weight=3)

    # meta description
    desc = meta.get("description", "").strip()
    dlen = len(desc)
    if not desc:
        checks.add("meta_description", "seo", "Meta description", "fail", "Ausente", "Agregar meta description de 120-160 caracteres.", weight=2.5)
    elif 120 <= dlen <= 160:
        checks.add("meta_description", "seo", "Meta description", "pass", f"{dlen} chars", "", weight=2.5)
    elif 70 <= dlen <= 180:
        checks.add("meta_description", "seo", "Meta description", "warn", f"{dlen} chars — fuera del rango ideal 120-160", "Ajustar a 120-160 caracteres.", weight=2.5)
    else:
        checks.add("meta_description", "seo", "Meta description", "fail", f"{dlen} chars — longitud inadecuada", "Reescribir a 120-160 caracteres.", weight=2.5)

    # H1 & headings
    h1s = [t for tag, t in parser.headings if tag == "h1"]
    if len(h1s) == 1:
        checks.add("h1", "seo", "H1 único", "pass", f"1 H1: '{h1s[0][:80]}'", "", weight=2)
    elif not h1s:
        checks.add("h1", "seo", "H1 único", "fail", "No hay H1", "Agregar un H1 descriptivo con la keyword principal.", weight=2)
    else:
        checks.add("h1", "seo", "H1 único", "warn", f"{len(h1s)} H1 detectados: {h1s[:3]}", "Dejar un solo H1 por página.", weight=2)

    h2s = [t for tag, t in parser.headings if tag == "h2"]
    h3s = [t for tag, t in parser.headings if tag == "h3"]
    if h2s:
        checks.add("heading_hierarchy", "seo", "Jerarquía de encabezados", "pass", f"H2: {len(h2s)} | H3: {len(h3s)}", "", weight=1)
    else:
        checks.add("heading_hierarchy", "seo", "Jerarquía de encabezados", "warn", "No se detectaron H2", "Estructurar el contenido con H2/H3 descriptivos.", weight=1)

    # canonical
    canonicals = [l["href"] for l in parser.links if "canonical" in l["rel"].split()]
    if len(canonicals) == 1:
        is_self = normalize_url(canonicals[0]) == normalize_url(home["url"] or url)
        checks.add("canonical", "seo", "Canonical", "pass" if is_self else "warn",
                   f"Canonical: {canonicals[0]} ({'autorreferencial' if is_self else 'apunta a otra URL'})",
                   "" if is_self else "Verificar que el canonical apunte a la URL correcta.", weight=2)
    elif not canonicals:
        checks.add("canonical", "seo", "Canonical", "warn", "Ausente", "Agregar <link rel='canonical'> autorreferencial.", weight=2)
    else:
        checks.add("canonical", "seo", "Canonical", "fail", f"{len(canonicals)} canonical tags detectados", "Dejar un único canonical por página.", weight=2)

    # lang
    checks.add("lang", "seo", "Atributo lang", "pass" if parser.lang else "warn",
               f"lang='{parser.lang or ''}'", "Declarar <html lang='...'>.", weight=1)

    # viewport
    checks.add("viewport", "seo", "Meta viewport (mobile)", "pass" if meta.get("viewport") else "fail",
               meta.get("viewport", "ausente"), "Agregar <meta name='viewport' content='width=device-width, initial-scale=1'>.", weight=1.5)

    # images alt (ignore tracking pixels)
    def _is_tracking_pixel(src: str) -> bool:
        s = (src or "").lower()
        return any(tok in s for tok in ("facebook.com/tr", "google-analytics.com", "googletagmanager.com", "doubleclick.net", "bat.bing.com", "analytics.tiktok.com"))

    all_imgs = parser.images
    imgs = [i for i in all_imgs if not _is_tracking_pixel(i.get("src", ""))]
    missing_alt = [i["src"] for i in imgs if i.get("alt") is None or not str(i.get("alt", "")).strip()]
    if not imgs:
        checks.add("image_alt", "seo", "Alt text en imágenes", "pass", "Sin imágenes <img> en el home", "", weight=1.5)
    elif not missing_alt:
        checks.add("image_alt", "seo", "Alt text en imágenes", "pass", f"{len(imgs)} imágenes, todas con alt", "", weight=1.5)
    else:
        checks.add("image_alt", "seo", "Alt text en imágenes", "warn" if len(missing_alt) < len(imgs) else "fail",
                   f"{len(missing_alt)}/{len(imgs)} imágenes sin alt: {missing_alt[:5]}", "Agregar alt descriptivo a cada imagen.", weight=1.5)

    # internal links health
    if check_links:
        if not internal_pages:
            checks.add("internal_links", "seo", "Links internos", "warn", "No se detectaron links internos", "Agregar navegación interna.", weight=2)
        elif broken_links:
            checks.add("internal_links", "seo", "Links internos (200)", "fail",
                       f"{len(broken_links)}/{len(link_statuses)} links internos rotos: " + ", ".join(f"{u} ({s})" for u, s in broken_links.items()),
                       "Corregir o eliminar los links internos rotos.", weight=3)
        else:
            checks.add("internal_links", "seo", "Links internos (200)", "pass", f"{len(link_statuses)} links internos revisados, todos 200", "", weight=2)
        if sitemap_urls:
            if broken_sitemap:
                checks.add("sitemap_urls", "seo", "URLs del sitemap (200)", "fail",
                           f"{len(broken_sitemap)}/{len(sitemap_statuses)} URLs del sitemap no responden 200: " + ", ".join(f"{u} ({s})" for u, s in broken_sitemap.items()),
                           "Quitar del sitemap las URLs rotas o publicarlas.", weight=3)
            else:
                checks.add("sitemap_urls", "seo", "URLs del sitemap (200)", "pass", f"{len(sitemap_statuses)} URLs del sitemap responden 200", "", weight=2)

            # Sitemap entries must be indexable and self-canonical.
            noncanonical: list[str] = []
            missing_canonical: list[str] = []
            noindex_urls: list[str] = []
            for u, body in sitemap_bodies.items():
                sp = parse_html(body)
                hrefs = [l["href"] for l in sp.links if "canonical" in l["rel"].split()]
                robots_meta = sp.meta.get("robots", "").lower()
                if "noindex" in robots_meta:
                    noindex_urls.append(u)
                if not hrefs:
                    missing_canonical.append(u)
                elif normalize_url(hrefs[0]) != normalize_url(u):
                    noncanonical.append(f"{u} -> {hrefs[0]}")
            if noindex_urls:
                checks.add("sitemap_canonical", "seo", "Sitemap vs canonical/indexabilidad", "fail",
                           f"URLs del sitemap con noindex: {', '.join(noindex_urls)}",
                           "Quitar del sitemap las URLs con noindex o quitar el noindex.", weight=2)
            elif noncanonical or missing_canonical:
                detail = []
                if noncanonical:
                    detail.append("canonical distinto: " + ", ".join(noncanonical))
                if missing_canonical:
                    detail.append("sin canonical: " + ", ".join(missing_canonical))
                checks.add("sitemap_canonical", "seo", "Sitemap vs canonical/indexabilidad", "warn",
                           " | ".join(detail),
                           "Cada URL del sitemap debería ser autorreferencial; si una URL canonicaliza a otra, sacarla del sitemap.", weight=2)
            else:
                checks.add("sitemap_canonical", "seo", "Sitemap vs canonical/indexabilidad", "pass",
                           "Todas las URLs del sitemap son autorreferenciales y sin noindex", "", weight=2)

            # Pages linked from the home that are missing from the sitemap.
            sm_norm = {normalize_url(u) for u in sitemap_urls}
            linked_not_in_sitemap = [p for p in internal_pages if normalize_url(p) not in sm_norm and normalize_url(p) != normalize_url(home["url"] or url)]
            if sitemap_urls and linked_not_in_sitemap:
                checks.add("linked_not_in_sitemap", "seo", "Páginas enlazadas incluidas en el sitemap", "warn",
                           f"Enlazadas desde el home pero fuera del sitemap: {', '.join(linked_not_in_sitemap)}",
                           "Agregar al sitemap las páginas internas enlazadas (o quitar el enlace si no deben indexarse).", weight=1.5)
            elif sitemap_urls:
                checks.add("linked_not_in_sitemap", "seo", "Páginas enlazadas incluidas en el sitemap", "pass",
                           "Todas las páginas internas enlazadas desde el home están en el sitemap", "", weight=1.5)
    else:
        checks.add("internal_links", "seo", "Links internos", "warn", "Revisión de links omitida (--no-links)", "", weight=0)

    # Open Graph
    og_keys = ["og:title", "og:description", "og:image"]
    missing_og = [k for k in og_keys if not props.get(k)]
    if not missing_og:
        checks.add("open_graph", "seo", "Open Graph", "pass", "og:title, og:description y og:image presentes", "", weight=1)
    else:
        checks.add("open_graph", "seo", "Open Graph", "warn", f"Faltan: {', '.join(missing_og)}", "Completar tags Open Graph para compartidos sociales.", weight=1)

    # structured data
    ld_types, ld_objects, ld_errors = extract_jsonld_types(parser.jsonld)
    if parser.jsonld and ld_types:
        checks.add("structured_data", "seo", "Datos estructurados (JSON-LD)", "pass",
                   f"{len(parser.jsonld)} bloque(s) JSON-LD, tipos: {', '.join(ld_types)}" + (f" | errores JSON: {len(ld_errors)}" if ld_errors else ""), "", weight=2)
    elif parser.jsonld:
        checks.add("structured_data", "seo", "Datos estructurados (JSON-LD)", "fail", f"JSON-LD presente pero no parseable ({len(ld_errors)} errores)", "Validar el JSON-LD (Rich Results Test).", weight=2)
    else:
        checks.add("structured_data", "seo", "Datos estructurados (JSON-LD)", "fail", "Sin JSON-LD", "Agregar schema.org (LocalBusiness/Organization + WebSite).", weight=2)

    # content length
    words = _word_count(home["body"])
    if words >= 500:
        checks.add("content_length", "seo", "Volumen de contenido (home)", "pass", f"~{words} palabras", "", weight=1)
    elif words >= 250:
        checks.add("content_length", "seo", "Volumen de contenido (home)", "warn", f"~{words} palabras (moderado)", "Ampliar contenido útil en el home o páginas de servicio.", weight=1)
    else:
        checks.add("content_length", "seo", "Volumen de contenido (home)", "warn", f"~{words} palabras (escaso)", "Agregar contenido sustantivo y único.", weight=1)

    # performance (TTFB)
    elapsed = home["elapsed"]
    if elapsed <= 1.0:
        checks.add("ttfb", "seo", "Tiempo de respuesta (TTFB)", "pass", f"{elapsed:.2f}s", "", weight=1.5)
    elif elapsed <= 2.5:
        checks.add("ttfb", "seo", "Tiempo de respuesta (TTFB)", "warn", f"{elapsed:.2f}s (mejorable)", "Optimizar hosting/caché/compresión para TTFB < 1s.", weight=1.5)
    else:
        checks.add("ttfb", "seo", "Tiempo de respuesta (TTFB)", "fail", f"{elapsed:.2f}s (lento)", "Mejorar servidor, caché y CDN.", weight=1.5)

    # compression
    enc = home["headers"].get("content-encoding", "")
    checks.add("compression", "seo", "Compresión de respuesta", "pass" if enc else "warn",
               f"Content-Encoding: {enc or 'ausente'}", "Habilitar gzip/brotli.", weight=0.5)

    # ---- GEO checks ---------------------------------------------------------
    if llms["status"] == 200 and llms["body"].strip():
        checks.add("llms_txt", "geo", "llms.txt", "pass", "Presente", "", weight=1.5)
    else:
        checks.add("llms_txt", "geo", "llms.txt", "warn",
                   f"Ausente (status {llms['status'] if llms['status'] else 'error'})",
                   "Publicar /llms.txt con resumen del sitio y secciones para crawlers de IA.", weight=1.5)

    if robots["status"] == 200:
        blocked = [bot for bot in AI_CRAWLERS if robots_blocks_all(robots_groups, bot)]
        explicit = [bot for bot in AI_CRAWLERS if bot in robots_groups]
        if blocked:
            checks.add("ai_crawlers", "geo", "Acceso de crawlers de IA", "fail",
                       f"Bloqueados: {', '.join(blocked)}. Con reglas explícitas: {', '.join(explicit) or 'ninguno'}",
                       "Permitir explícitamente los bots de IA que se quieran recibir (GPTBot, ClaudeBot, PerplexityBot, Google-Extended, CCBot).", weight=2)
        elif explicit:
            checks.add("ai_crawlers", "geo", "Acceso de crawlers de IA", "pass",
                       f"Permitidos. Reglas explícitas para: {', '.join(explicit)}", "", weight=2)
        else:
            checks.add("ai_crawlers", "geo", "Acceso de crawlers de IA", "warn",
                       "No hay reglas explícitas para crawlers de IA (el grupo * no los bloquea, pero no se declaran)",
                       "Agregar grupos Allow para GPTBot, ClaudeBot, PerplexityBot, Google-Extended y CCBot.", weight=2)
    else:
        checks.add("ai_crawlers", "geo", "Acceso de crawlers de IA", "warn", "Sin robots.txt", "Publicar robots.txt con reglas para bots de IA.", weight=1)

    # FAQ & Breadcrumb schema
    has_faq = any(t.lower() == "faqpage" for t in ld_types)
    has_breadcrumb = any(t.lower() == "breadcrumblist" for t in ld_types)
    has_localbusiness = any(t.lower() in ("localbusiness", "organization", "professionalservice", "educationalorganization") for t in ld_types)
    checks.add("faq_schema", "geo", "Schema FAQPage", "pass" if has_faq else "warn",
               "FAQPage presente" if has_faq else "Sin FAQPage en JSON-LD",
               "Agregar FAQPage con preguntas frecuentes reales (alto valor para AI Overviews y ChatGPT).", weight=2)
    checks.add("breadcrumb_schema", "geo", "Schema BreadcrumbList", "pass" if has_breadcrumb else "warn",
               "BreadcrumbList presente" if has_breadcrumb else "Sin BreadcrumbList en JSON-LD",
               "Agregar BreadcrumbList para reforzar la estructura de navegación.", weight=1)
    checks.add("entity_schema", "geo", "Schema de entidad (LocalBusiness/Organization)", "pass" if has_localbusiness else "warn",
               f"Tipos entidad detectados: {', '.join(t for t in ld_types if t.lower() in ('localbusiness','organization','professionalservice','educationalorganization')) or 'ninguno'}",
               "Agregar JSON-LD de entidad con mismoAs, dirección y datos de contacto.", weight=1.5)

    # citability heuristics
    lists = parser._list_items
    tables = parser._tables
    if (h2s or h3s) and (lists >= 2 or tables >= 1):
        checks.add("citability", "geo", "Estructura citable para IA", "pass",
                   f"H2/H3: {len(h2s)}/{len(h3s)}, listas: {lists}, tablas: {tables}", "", weight=2)
    elif h2s or h3s:
        checks.add("citability", "geo", "Estructura citable para IA", "warn",
                   f"H2/H3: {len(h2s)}/{len(h3s)}, listas: {lists}, tablas: {tables} — agregar bloques autocontenidos y listas",
                   "Usar párrafos autocontenidos de 134-167 palabras, listas y tablas comparativas para facilitar la citación.", weight=2)
    else:
        checks.add("citability", "geo", "Estructura citable para IA", "fail", "Sin estructura de encabezados/lists/tablas", "Reestructurar el contenido en secciones citables.", weight=2)

    # E-E-A-T / entity signals
    same_as = []
    for obj in ld_objects:
        val = obj.get("sameAs")
        if isinstance(val, str):
            same_as.append(val)
        elif isinstance(val, list):
            same_as.extend(str(x) for x in val if isinstance(x, str))
    has_about = any("/about" in u or "/nosotros" in u or "/quienes" in u or "/equipo" in u for u in internal_pages)
    has_contact = any("/contact" in u or "/contacto" in u for u in internal_pages)
    signals = sum([bool(same_as), has_about, has_contact])
    if signals >= 2:
        checks.add("eeat_signals", "geo", "Señales E-E-A-T / entidad", "pass",
                   f"sameAs: {len(same_as)} URLs | about: {'sí' if has_about else 'no'} | contacto: {'sí' if has_contact else 'no'}", "", weight=1.5)
    else:
        checks.add("eeat_signals", "geo", "Señales E-E-A-T / entidad", "warn",
                   f"sameAs: {len(same_as)} URLs | about: {'sí' if has_about else 'no'} | contacto: {'sí' if has_contact else 'no'}",
                   "Reforzar perfiles sociales (sameAs), página de equipo/sobre nosotros y datos de contacto verificables.", weight=1.5)

    # freshness signals
    dates = []
    for obj in ld_objects:
        for key in ("dateModified", "datePublished", "foundingDate"):
            if obj.get(key):
                dates.append(str(obj[key]))
    modified_meta = props.get("article:modified_time", "") or meta.get("last-modified", "")
    if dates or modified_meta:
        checks.add("freshness", "geo", "Señales de actualización de contenido", "pass",
                   f"Fechas detectadas: {', '.join((dates + ([modified_meta] if modified_meta else []))[:4])}", "", weight=1)
    else:
        checks.add("freshness", "geo", "Señales de actualización de contenido", "warn",
                   "Sin fechas visibles ni dateModified en JSON-LD",
                   "Mostrar fechas de actualización y mantener contenido fresco (pensado para AI Overviews y ChatGPT).", weight=1)

    # ---- Scores -------------------------------------------------------------
    def score(category: str) -> tuple[int, dict[str, int]]:
        items = [c for c in checks.items if c["category"] == category and c["weight"] > 0]
        total = sum(c["weight"] for c in items)
        earned = sum(c["weight"] * {"pass": 1.0, "warn": 0.5, "fail": 0.0}[c["status"]] for c in items)
        counts = {"pass": sum(1 for c in items if c["status"] == "pass"),
                  "warn": sum(1 for c in items if c["status"] == "warn"),
                  "fail": sum(1 for c in items if c["status"] == "fail")}
        return (int(round(100 * earned / total)) if total else 0), counts

    seo_score, seo_counts = score("seo")
    geo_score, geo_counts = score("geo")
    overall = int(round(0.6 * seo_score + 0.4 * geo_score))

    # health of linked pages summary
    pages = {}
    for link in internal_pages:
        pages[link] = link_statuses.get(link, "not-checked")
    for su in sitemap_urls:
        pages.setdefault(su, sitemap_statuses.get(su, "not-checked"))

    return {
        "target": url,
        "final_url": home["url"],
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "engine": "seo-geo-mega-skills",
        "engine_version": __version__,
        "model": canonical_model,
        "model_input": model,
        "model_tier": model_info.get("tier", "unknown"),
        "model_family": model_info.get("family", "unknown"),
        "data_source": "live-http",
        "scores": {
            "seo": seo_score,
            "geo": geo_score,
            "overall": overall,
        },
        "counts": {
            "seo": seo_counts,
            "geo": geo_counts,
            "total_pass": seo_counts["pass"] + geo_counts["pass"],
            "total_warn": seo_counts["warn"] + geo_counts["warn"],
            "total_fail": seo_counts["fail"] + geo_counts["fail"],
        },
        "verdict": "adoptar" if overall >= 80 else ("adaptar" if overall >= 60 else "descartar"),
        "checks": checks.items,
        "facts": {
            "title": title,
            "title_length": tlen,
            "meta_description": desc,
            "meta_description_length": dlen,
            "h1": h1s,
            "h2_count": len(h2s),
            "h3_count": len(h3s),
            "lang": parser.lang,
            "canonical": canonicals,
            "jsonld_types": ld_types,
            "jsonld_errors": ld_errors,
            "images": len(imgs),
            "images_missing_alt": len(missing_alt),
            "word_count": words,
            "ttfb_seconds": round(elapsed, 3),
            "headers": {k: home["headers"].get(k) for k in ("server", "content-type", "content-encoding", "strict-transport-security", "cache-control", "content-security-policy", "x-content-type-options") if home["headers"].get(k)},
            "robots": {"status": robots["status"], "url": robots_url, "sitemaps": sm_declared},
            "sitemap": {"status": sitemap["status"], "url": sitemap_url, "url_count": len(sitemap_urls), "urls": sitemap_urls},
            "llms_txt": {"status": llms["status"]},
            "ai_crawlers_blocked": [bot for bot in AI_CRAWLERS if robots_groups and robots_blocks_all(robots_groups, bot)],
            "ai_crawlers_explicit": [bot for bot in AI_CRAWLERS if bot in robots_groups],
            "internal_links_checked": link_statuses,
            "sitemap_urls_checked": sitemap_statuses,
            "pages": pages,
            "broken_links": broken_links,
            "broken_sitemap_urls": broken_sitemap,
        },
    }


def render_markdown(report: dict[str, Any]) -> str:
    s = report["scores"]
    c = report["counts"]
    f = report["facts"]
    lines: list[str] = []
    lines.append(f"# SEO + GEO Audit Report: {report['target']}")
    lines.append("")
    lines.append(f"**Modelo:** {report['model']} (tier: {report['model_tier']}, familia: {report['model_family']})")
    lines.append(f"**Motor:** {report['engine']} v{report['engine_version']}  ")
    lines.append(f"**Fuente de datos:** {report['data_source']}  ")
    lines.append(f"**Fecha:** {report['generated_at']}  ")
    lines.append(f"**Puntuación SEO:** {s['seo']}/100  ")
    lines.append(f"**Puntuación GEO:** {s['geo']}/100  ")
    lines.append(f"**Puntuación global:** {s['overall']}/100  ")
    lines.append(f"**Veredicto (tier-based):** {report['verdict']}")
    lines.append("")
    lines.append(f"Resumen de checks: ✅ {c['total_pass']} pass · ⚠️ {c['total_warn']} warn · ❌ {c['total_fail']} fail")
    lines.append("")

    # Fails
    fails = [ch for ch in report["checks"] if ch["status"] == "fail"]
    warns = [ch for ch in report["checks"] if ch["status"] == "warn"]
    passes = [ch for ch in report["checks"] if ch["status"] == "pass"]

    def emit(title: str, items: list[dict[str, Any]]) -> None:
        lines.append(f"## {title} ({len(items)})")
        if not items:
            lines.append("_Ninguno._")
            lines.append("")
            return
        for i, ch in enumerate(items, 1):
            cat = "SEO" if ch["category"] == "seo" else "GEO"
            lines.append(f"{i}. **[{cat}] {ch['title']}** — {ch['detail']}")
            if ch.get("recommendation"):
                lines.append(f"   - Recomendación: {ch['recommendation']}")
        lines.append("")

    emit("🔴 Fallas / Críticos", fails)
    emit("🟠 Advertencias / Mejoras", warns)
    emit("🟢 Aprobados", passes)

    lines.append("## 🧾 Datos relevados")
    lines.append(f"- Title: `{f['title']}` ({f['title_length']} chars)")
    lines.append(f"- Meta description: {f['meta_description_length']} chars")
    lines.append(f"- H1: {', '.join(f['h1']) or 'ninguno'} | H2: {f['h2_count']} | H3: {f['h3_count']}")
    lines.append(f"- Canonical: {', '.join(f['canonical']) or 'ninguno'}")
    lines.append(f"- JSON-LD: {', '.join(f['jsonld_types']) or 'ninguno'}")
    lines.append(f"- Imágenes: {f['images']} (sin alt: {f['images_missing_alt']})")
    lines.append(f"- Palabras aprox. en home: {f['word_count']}")
    lines.append(f"- TTFB: {f['ttfb_seconds']}s")
    lines.append(f"- robots.txt: status {f['robots']['status']} | sitemap: status {f['sitemap']['status']} con {f['sitemap']['url_count']} URLs | llms.txt: status {f['llms_txt']['status']}")
    if f["ai_crawlers_blocked"]:
        lines.append(f"- Crawlers de IA bloqueados: {', '.join(f['ai_crawlers_blocked'])}")
    if f["ai_crawlers_explicit"]:
        lines.append(f"- Crawlers de IA con regla explícita: {', '.join(f['ai_crawlers_explicit'])}")
    if f["broken_links"]:
        lines.append("- Links internos rotos: " + ", ".join(f"{u} ({st})" for u, st in f["broken_links"].items()))
    if f["broken_sitemap_urls"]:
        lines.append("- URLs del sitemap rotas: " + ", ".join(f"{u} ({st})" for u, st in f["broken_sitemap_urls"].items()))
    lines.append("")
    integrations = report.get("integrations") or {}
    if integrations:
        lines.append("## 📈 Google Search Console / GA4")
        for label, key in (("Search Console", "gsc"), ("GA4", "ga4")):
            block = integrations.get(key)
            if not block:
                continue
            if block.get("ok") is False:
                lines.append(f"- **{label}:** no disponible ({block.get('error', 'error desconocido')})")
                continue
            period = block.get("period", {})
            totals = block.get("totals", {})
            summary = ", ".join(f"{k}: {v}" for k, v in totals.items())
            lines.append(f"- **{label}** ({period.get('start', '?')} → {period.get('end', '?')}): {summary}")
            rows = block.get("top_queries") or block.get("top_pages") or []
            if rows:
                lines.append("")
                lines.append(f"### {label} — {'Top queries' if block.get('top_queries') else 'Top pages'}")
                lines.append("")
                for row in rows[:10]:
                    name = row.get("query") or row.get("page") or row.get("path") or ""
                    metrics = " · ".join(
                        f"{k}={row[k]}"
                        for k in ("clicks", "impressions", "ctr", "position", "sessions", "users", "views")
                        if k in row
                    )
                    lines.append(f"- `{name}` — {metrics}")
        lines.append("")
    lines.append("## ✅ Plan de acción priorizado")
    priority = fails + warns
    if not priority:
        lines.append("Sin acciones pendientes: todos los checks pasan.")
    else:
        for i, ch in enumerate(priority[:15], 1):
            cat = "SEO" if ch["category"] == "seo" else "GEO"
            lines.append(f"{i}. **[{cat}] {ch['title']}**: {ch['recommendation'] or ch['detail']}")
    lines.append("")
    lines.append("---")
    lines.append(f"_Generado por {report['engine']} v{report['engine_version']} usando el modelo {report['model']} ({report['model_tier']}). Auditoría basada en señales HTTP en vivo; no reemplaza datos de Search Console/GA4._")
    lines.append("")
    return "\n".join(lines)
