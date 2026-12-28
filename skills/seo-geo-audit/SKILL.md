---
name: seo-geo-audit
description: "Auditoría SEO + GEO model-agnostic en vivo con puntuación, veredicto por tier, reportes Markdown/JSON/PDF con gráficos y enriquecimiento opcional con GSC/GA4."
metadata:
  version: 4.2.0
  author: "Cuádruple-Fecta SEO Collective"
  model-compatibility:
    - gpt-4o
    - claude-3-5-sonnet
    - grok-2
    - gemini-1.5-pro
    - mixtral-8x22b
    - qwen3
    - deepseek-v3
    - deepseek-v4.1-flash
    - doubao-1.5-pro
    - glm-5
    - llama3.1-70b
    - nemotron
    - command-r-plus
  data-sources: ["live-http", "gsc", "ga4", "configurable"]
  legacy-projects: ["claude-seo", "open-seo-mcp", "agoristic-seo", "geo-seo-claude"]
  geo-features: ["citability", "ai-crawlers", "llms-txt", "entity-schema", "eeat", "freshness"]
  integration:
    - autoplan
    - careful
    - freeze
    - unfreeze
    - plan-eng-review
    - plan-ceo-review
    - gstack-ship
  token-limits:
    gpt-4o: 128000
    claude-3-5-sonnet: 200000
    grok-2: 131072
    gemini-1.5-pro: 1000000
    mixtral-8x22b: 65536
    qwen3: 131072
    deepseek-v3: 131072
    deepseek-v4.1-flash: 131072
    doubao-1.5-pro: 131072
    glm-5: 131072
    llama3.1-70b: 128000
    nemotron: 131072
    command-r-plus: 128000
---

# SEO + GEO Audit Skill

## Cuándo usarla

Cuando se pida auditar un sitio (SEO técnico, on-page, GEO/AI search) o validar la integración de un repo satélite.

## Procedimiento

1. Ejecutar `seo-geo-audit audit <URL> --model <modelo> --output reports/<slug>` (genera `report.md`, `report.json` y `report.pdf`).
2. Opcional: sumar datos de Search Console/GA4 con `--gsc-site`, `--ga4-property` y `--google-credentials` (o las variables `GSC_SITE_URL`, `GA4_PROPERTY_ID`, `GOOGLE_APPLICATION_CREDENTIALS`). Sin credenciales sigue funcionando.
3. Leer `report.md`, `report.json` y `report.pdf`; priorizar checks `fail` y luego `warn`.
4. Para cross-repo: `seo-geo-audit analyze-conflict --hub-repo ... --sat-repo ... --model <modelo>` o copiar `templates/github-actions/satellite-hub.yml` en el repo satélite.
5. Aplicar veredicto tier-based (`adoptar` / `adaptar` / `descartar`); nunca merge automático.

## Checks

### SEO
- HTTPS y HSTS
- `robots.txt` (crawl permitido, sin noindex) y `sitemap.xml` (XML válido, URLs 200)
- Title (50-60 chars) y meta description (120-160 chars)
- H1 único y jerarquía H2/H3
- Canonical autorreferencial, `lang`, viewport
- Alt text en imágenes
- Links internos 200 (detecta páginas rotas)
- Open Graph
- JSON-LD válido y tipos detectados
- Volumen de contenido, TTFB, compresión

### GEO / AI Search
- `/llms.txt`
- Acceso de crawlers de IA (`GPTBot`, `OAI-SearchBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`, `CCBot`, `Bytespider`)
- Schema `FAQPage`, `BreadcrumbList` y entidad (`LocalBusiness`/`Organization`)
- Estructura citable (encabezados, listas, tablas, párrafos autocontenidos)
- Señales E-E-A-T (`sameAs`, about/equipo, contacto)
- Fechas de actualización (`dateModified`/`datePublished`)

## Reglas de decisión por tier

| Tier | Adoptar | Descartar |
|---|---|---|
| western_flagship | ≤ 25 | ≥ 70 |
| western_premium | ≤ 25 | ≥ 70 |
| chinese | ≤ 30 | ≥ 75 |
| open_source | ≤ 20 | ≥ 65 |
| rag_specialized | ≤ 25 | ≥ 70 |

Entre ambos umbrales → `adaptar`.

## Salida

- `report.md`: legible, con secciones de fallas, advertencias, aprobados, integraciones opcionales y plan de acción priorizado.
- `report.json`: completo, apto para automatización/GitHub Actions.
- `report.pdf`: tarjetas de puntaje, gráficos vectoriales de barras, hechos clave, integraciones y plan priorizado (`seo-geo-audit export-pdf report.json` para convertir uno existente).
- Todo resultado debe registrarse en el vault de Obsidian (`~/Documents/PINCEN/obsidian/`).
