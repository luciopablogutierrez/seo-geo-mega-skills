# Versiones y trazabilidad

| Versión | Fecha | Cambios |
|---|---|---|
| 4.2.0 | 2026-12-28 | **Auto-resolución segura de issues upstream:** `watch-upstreams.yml` ahora tiene un job `resolve` (en el mismo workflow, para evitar la supresión de eventos de `GITHUB_TOKEN`). Al detectar un cambio upstream y abrir el issue `upstream-update`, re-sincroniza con `sync_upstreams.py`, corre los tests y: si `upstream/` no cambió, comenta y cierra el issue automáticamente; si los tests fallan, comenta el link del run y deja el issue abierto; si pasan, pushea la rama `upstream-sync/issue-<N>` y abre un **Draft PR** con `Closes #<N>` + comentario con el link. Idempotente (chequea PR abierto existente) y **nunca auto-mergea**. Texto del issue actualizado para explicar el flujo. Tests: 55 (nuevos checks de workflow y validez YAML). |
| 4.1.0 | 2026-12-28 | **Extras opcionales implementados:** (1) integración opcional GSC/GA4 (`seo_geo_mega_skills/integrations.py`, stdlib puro: JWT RS256 para service account + OAuth2 token, top queries/pages, totales, soft-fail sin credenciales; flags `--gsc-site`, `--ga4-property`, `--google-credentials`, `--gsc-token`, `--ga4-token`, `--integration-days` y variables de entorno). (2) Export PDF con gráficos vectoriales sin dependencias (`seo_geo_mega_skills/pdf.py`), `--pdf`, `export-pdf`, `scripts/generate_pdf_report.py` (cierra el gap upstream de `geo-report-pdf`). (3) Workflow listo para usar satélite → hub (`templates/github-actions/satellite-hub.yml`): análisis, artifact, job summary, issue solo si `descartar`; nunca auto-merge. Tests: 53. |
| 4.0.0 | 2026-12-28 | **Fusión real** de los 4 repos MIT upstream en `upstream/`: 106 skills (claude-seo 30, marketingskills 53, open-seo-mcp 8, geo-seo-claude 15) + agentes, docs, schemas y el toolchain que las skills invocan (`scripts/`, `extensions/`, `hooks/`, `requirements.txt`) — ~900 archivos. `scripts/sync_upstreams.py` descarga, filtra, adapta a model-agnostic (referencias Claude/runtime, frontmatter normalizado con procedencia/licencia/model_compatibility, permisos ejecutables preservados) y genera `MANIFEST.json`, `ATTRIBUTION.md`, `CATALOG.md`. Nuevo CLI `list-skills` (`seo_geo_mega_skills/catalog.py`). Skill propia renombrada a `skills/seo-geo-audit/`. Workflow semanal `sync-upstreams.yml` que abre Draft PR al detectar cambios upstream. Tests: 39. |
| 3.1.0 | 2026-12-27 | Implementación real en disco: motor de auditoría SEO+GEO en vivo (`audit.py`), CLI completa, 7 adapters por familia, decisión por tiers, detección CJK, suite de tests. Agregado `deepseek-v4.1-flash` y alias `deepseek-v4.1-flash-free` (tier `chinese`). Primera auditoría: `identidadpm.com.ar`. |
| 3.0.0 | 2026-12-26 | Diseño de la Cuádruple-Fecta (solo documentación/planificación). |

## Repos de origen

- `AgriciDaniel/claude-seo` — framework de checks SEO y reportes.
- `coreyhaines31/marketingskills` — formato SKILL.md y catálogo de skills.
- `Ryze-AI-Adgent/open-seo-mcp-claude-skills` — SEO con datos reales y MCP.
- `zubair-trabzada/geo-seo-claude` — GEO/AI search (citabilidad, crawlers, brand mentions).
