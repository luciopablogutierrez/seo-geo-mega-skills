<div align="center">
  <img src="assets/logo.svg" alt="seo-geo-mega-skills logo" width="150" height="150">

  # seo-geo-mega-skills

  **Auditoría SEO + GEO 100 % agnóstica de modelo, en una sola CLI y skill para agentes.**

  [![Version](https://img.shields.io/badge/version-3.1.0-6366f1?style=flat-square)](VERSIONS.md)
  [![Python](https://img.shields.io/badge/python-3.10%2B-22d3ee?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
  [![License](https://img.shields.io/badge/license-MIT-22c55e?style=flat-square)](LICENSE)
  [![Tests](https://img.shields.io/badge/tests-32%20passed-22c55e?style=flat-square)](#tests)
  [![Models](https://img.shields.io/badge/LLM%20models-13%20%C2%B7%205%20tiers-c084fc?style=flat-square)](#modelos-soportados)
  [![Model agnostic](https://img.shields.io/badge/LLM-agnostic-f59e0b?style=flat-square)](#modelos-soportados)

  *Sin dependencias de Claude Code · Sin API keys · Sin lock-in de proveedor.*
</div>

---

## 🇬🇧 English TL;DR

**seo-geo-mega-skills** is a model-agnostic SEO + GEO audit engine and agent skill. It runs live HTTP checks (technical SEO, on-page, internal links, sitemap health) plus GEO/AI-search checks (llms.txt, AI crawler access, citable structure, entity/E-E-A-T signals, freshness). It supports **13 LLM models across 5 tiers** — western, Chinese, open-source and RAG-specialized — with per-family output adapters and tier-based verdicts. Zero runtime dependencies, MIT licensed.

```bash
pip install git+https://github.com/luciopablogutierrez/seo-geo-mega-skills.git
seo-geo-audit audit https://example.com --model deepseek-v4.1-flash
```

---

## 📑 Tabla de contenidos

- [¿Qué es?](#-qué-es)
- [¿Por qué este proyecto?](#-por-qué-este-proyecto)
- [Modelos soportados](#-modelos-soportados)
- [Instalación](#-instalación)
- [Inicio rápido](#-inicio-rápido)
- [Referencia CLI](#-referencia-cli)
- [Qué audita](#-qué-audita)
- [Salida y puntuaciones](#-salida-y-puntuaciones)
- [Arquitectura](#-arquitectura)
- [Flujo satellite → hub](#-flujo-satellite--hub)
- [Integración con agentes](#-integración-con-agentes)
- [Tests](#-tests)
- [Roadmap](#-roadmap)
- [Contribuir](#-contribuir)
- [Proyectos de inspiración](#-proyectos-de-inspiración)
- [Licencia](#-licencia)

---

## 🎯 ¿Qué es?

`seo-geo-mega-skills` reúne en un solo lugar las capacidades que normalmente están repartidas entre varias herramientas de SEO/GEO:

1. **Un motor de auditoría real** (`audit.py`) que analiza un sitio por HTTP en vivo: no requiere credenciales ni servicios externos.
2. **Una capa de decisión model-agnostic** (`decision.py`) que clasifica cada LLM en un *tier*, aplica umbrales propios y emite un veredicto `adoptar` / `adaptar` / `descartar`.
3. **Adaptadores por familia de modelo** (`adapters/`) que normalizan respuestas ruidosas (bloques `<thinking>`, fences Markdown, prefijos de rol, JSON embebido en prosa).
4. **Un analizador de conflictos cross-repo** (`conflict.py`) con detección de caracteres CJK para el flujo *satellite → hub*.
5. **Una skill para agentes** (`skills/seo-audit/SKILL.md`) con formato estándar `SKILL.md`, reutilizable por cualquier agente que lea skills.

---

## 🏆 ¿Por qué este proyecto?

| Capacidad | Herramientas típicas | **seo-geo-mega-skills** |
|---|---|---|
| Agnosticismo de modelo | Atadas a un solo vendor | **13 modelos · 5 tiers · 7 adapters** |
| Auditoría SEO en vivo | Requieren cuenta/API o datos de terceros | **HTTP en vivo, sin API keys** |
| GEO / AI search | Módulo aparte o inexistente | **Integrado en el mismo reporte** |
| Detección CJK | ❌ | **✅ en análisis de conflicto** |
| Decisión por tier | ❌ | **✅ umbrales diferenciados** |
| Reportes | Un formato | **Markdown + JSON** |
| Runtime | Dependencias pesadas | **Python stdlib, cero dependencias** |
| Licencia | Mixta | **MIT** |

**Diferenciadores clave:**

- **Independencia de modelo real, no nominal:** clasifica el modelo, elige adapter y aplica umbrales de veredicto distintos según su tier.
- **Un solo reporte para dos mundos:** SEO tradicional y GEO (citabilidad en buscadores con IA) comparten scoring y plan de acción priorizado.
- **Diseñado para automatización:** salida JSON estable, CLI sin estado y flujo *satellite → hub* con veredicto determinístico (nunca merge automático).

---

## 🤖 Modelos soportados

| Tier | Modelos | Adoptar | Descartar | Adapter |
|---|---|:---:|:---:|---|
| 🥇 `western_flagship` | `gpt-4o`, `claude-3-5-sonnet` | ≤ 25 | ≥ 70 | OpenAI / Claude |
| 🥈 `western_premium` | `grok-2`, `gemini-1.5-pro`, `mixtral-8x22b` | ≤ 25 | ≥ 70 | OpenAI / Gemini / Mixtral |
| 🥉 `chinese` | `qwen3`, `deepseek-v3`, `deepseek-v4.1-flash`, `doubao-1.5-pro`, `glm-5` | ≤ 30 | ≥ 75 | Qwen / DeepSeek / GLM |
| 💎 `open_source` | `llama3.1-70b`, `nemotron` | ≤ 20 | ≥ 65 | Qwen |
| 🎯 `rag_specialized` | `command-r-plus` | ≤ 25 | ≥ 70 | Gemini |

**Alias incluidos:** `deepseek-v4.1-flash-free`, `deepseek-v4.1`, `deepseek`, `claude-3.5-sonnet`, `gemini-1.5`, `gpt4o`, `mixtral`, `llama3`, `doubao`, `glm5`, entre otros.

> Entre el umbral de *adoptar* y el de *descartar* el veredicto es **`adaptar`**.

---

## 📦 Instalación

Requisitos: **Python 3.10+**. El motor de auditoría usa solo la librería estándar.

```bash
# Desde GitHub
pip install git+https://github.com/luciopablogutierrez/seo-geo-mega-skills.git

# O en modo desarrollo
git clone https://github.com/luciopablogutierrez/seo-geo-mega-skills.git
cd seo-geo-mega-skills
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
```

Verificar:

```bash
seo-geo-audit --version
seo-geo-audit list-models
```

---

## 🚀 Inicio rápido

```bash
# 1) Listar modelos soportados y sus tiers
seo-geo-audit list-models

# 2) Auditar un sitio con DeepSeek V4.1 Flash
seo-geo-audit audit https://identidadpm.com.ar \
  --model deepseek-v4.1-flash-free \
  --output reports/identidadpm

# 3) Generar un veredicto a partir de un conflict score
seo-geo-audit verdict --score 25 \
  --model deepseek-v4.1-flash \
  --output verdict.json

# 4) Analizar conflicto entre repositorios (con detección CJK)
seo-geo-audit analyze-conflict \
  --hub-repo /ruta/hub \
  --sat-repo /ruta/satelite \
  --sat-sha abc1234 \
  --model deepseek-v4.1-flash \
  --output conflict.json
```

Ejemplo de salida de `audit`:

```text
🔍 Auditoría SEO+GEO de https://identidadpm.com.ar con modelo deepseek-v4.1-flash (chinese)
📊 SEO: 77/100 | GEO: 64/100 | Global: 72/100 | Veredicto: adaptar
   Checks: ✅ 17  ⚠️ 11  ❌ 2
📄 Markdown: reports/identidadpm/report.md
🧾 JSON: reports/identidadpm/report.json
```

---

## 🛠 Referencia CLI

### `seo-geo-audit audit <URL>`

| Flag | Default | Descripción |
|---|---|---|
| `--model` | `deepseek-v4.1-flash` | Modelo que etiqueta la auditoría (acepta alias) |
| `--output` | — | Ruta `.md`/`.json` o directorio (genera `report.md` + `report.json`) |
| `--md` / `--json` | — | Rutas explícitas por formato |
| `--timeout` | `15` | Timeout por request en segundos |
| `--no-links` | off | Omite la verificación de links internos y URLs del sitemap |
| `--data-source` | `live-http` | Informativo (fuente declarada en el reporte) |

### `seo-geo-audit list-models [--model <nombre>]`

Lista los 13 modelos agrupados por tier y sus umbrales de decisión, o inspecciona un modelo puntual.

### `seo-geo-audit verdict --score <0-100> --model <nombre>`

Calcula `adoptar` / `adaptar` / `descartar` según el tier del modelo. Opcional: `--overlap-count`, `--cjk-files`, `--output`.

### `seo-geo-audit analyze-conflict`

Compara archivos de un repositorio hub y uno satélite (`--hub-repo`, `--sat-repo`, o listas con `--hub-files`/`--sat-files`), detecta contenido CJK y emite conflict score + veredicto. Opcional: `--sat-sha`, `--model`, `--output`.

---

## 🔍 Qué audita

### SEO técnico y on-page
- HTTPS y header HSTS
- Status del home y tiempo de respuesta (TTFB)
- `robots.txt`: crawl permitido, sin `noindex` en el home, referencia al sitemap
- `sitemap.xml`: presencia, XML válido, URLs que responden 200
- Consistencia sitemap ↔ canonical ↔ indexabilidad (detecta URLs del sitemap con `noindex` o canonical distinto)
- Páginas enlazadas desde el home que faltan en el sitemap
- Title (rango ideal 50-60) y meta description (rango ideal 120-160)
- H1 único y jerarquía H2/H3
- Canonical autorreferencial, `lang`, meta viewport
- Alt text en imágenes (excluye píxeles de tracking)
- Links internos rotos (status ≠ 200)
- Open Graph (`og:title`, `og:description`, `og:image`)
- JSON-LD válido y tipos detectados
- Volumen de contenido, compresión (gzip/brotli)

### GEO / AI search
- `/llms.txt`
- Acceso de crawlers de IA: `GPTBot`, `OAI-SearchBot`, `ChatGPT-User`, `ClaudeBot`, `Claude-SearchBot`, `PerplexityBot`, `Google-Extended`, `CCBot`, `Bytespider`
- Schema `FAQPage`, `BreadcrumbList` y entidad (`LocalBusiness` / `Organization` / `ProfessionalService`)
- Estructura citable: encabezados, listas, tablas, bloques autocontenidos
- Señales E-E-A-T: `sameAs`, páginas de equipo/sobre nosotros y contacto
- Señales de actualización: `dateModified`, `datePublished`, `foundingDate`

---

## 📊 Salida y puntuaciones

Cada check tiene `status` (`pass` / `warn` / `fail`), `category` (`seo` / `geo`), `weight`, `detail` y `recommendation`.

- **SEO score:** checks SEO ponderados.
- **GEO score:** checks GEO ponderados.
- **Global:** `60 % SEO + 40 % GEO`.
- **Veredicto:** derivado del score global y del tier del modelo.

El reporte Markdown incluye: resumen, fallas, advertencias, aprobados, datos relevados y plan de acción priorizado. El JSON incluye todos los checks, hechos relevados, headers HTTP y estados de cada URL verificada.

---

## 🏗 Arquitectura

```mermaid
flowchart LR
    CLI["seo-geo-audit CLI"] --> AUDIT["audit.py\nSEO + GEO en vivo"]
    CLI --> CONFLICT["conflict.py\nOverlap + CJK"]
    CLI --> DECISION["decision.py\nTiers y umbrales"]
    CLI --> ADAPTERS["adapters/\n7 normalizadores LLM"]
    AUDIT --> MD["report.md"]
    AUDIT --> JSON["report.json"]
    CONFLICT --> DECISION
    DECISION --> VERDICT["adoptar / adaptar / descartar"]
    ADAPTERS --> DECISION
```

```text
seo-geo-mega-skills/
├── adapters/                  # normalizadores por familia de modelo
│   ├── base.py                # extracción JSON robusta + fallback heurístico
│   ├── openai_adapter.py
│   ├── claude_adapter.py
│   ├── deepseek_adapter.py
│   ├── qwen3_adapter.py
│   ├── gemini_adapter.py
│   ├── mixtral_adapter.py
│   └── glm5_adapter.py
├── seo_geo_mega_skills/
│   ├── decision.py            # tiers, alias, umbrales, veredictos
│   ├── conflict.py            # overlap hub/satélite + detección CJK
│   ├── audit.py               # motor SEO + GEO en vivo
│   └── cli.py                 # entry point `seo-geo-audit`
├── skills/seo-audit/SKILL.md  # skill para agentes (formato estándar)
├── assets/                    # logo SVG/PNG
├── tests/                     # suite pytest (32 tests)
├── reports/                   # salida local de auditorías (ignorada por git)
├── .github/                   # CI / automatizaciones (pendiente de scope `workflow`)
├── pyproject.toml
├── VERSIONS.md
└── LICENSE
```

---

## 🔁 Flujo satellite → hub

Diseñado para mantener un repositorio hub con contribuciones de múltiples satélites sin merge automático:

1. Un repo satélite abre un **Issue idempotente** identificado por el SHA del commit.
2. El hub ejecuta `analyze-conflict` contra el satélite y calcula el **conflict score** (overlap de archivos + contenido CJK).
3. `verdict` decide `adoptar` / `adaptar` / `descartar` según el tier del modelo.
4. Se abre un **Draft PR** con el veredicto y el detalle. **Nunca hay merge automático.**

---

## 🧩 Integración con agentes

La skill vive en `skills/seo-audit/SKILL.md` con metadata declarativa: modelos compatibles, fuentes de datos, features GEO, límites de tokens e integraciones (`autoplan`, `careful`, `freeze`, `unfreeze`, `plan-eng-review`, `plan-ceo-review`, `gstack-ship`).

Uso típico desde un agente:

```text
Usá la skill seo-audit para auditar https://mi-sitio.com con el modelo deepseek-v4.1-flash
y guardá el reporte en reports/mi-sitio/.
```

---

## 🧪 Tests

```bash
python3 -m pytest -q
# 32 passed
```

Cobertura actual: tiers y alias de modelos, umbrales de veredicto, detección y conteo CJK, conflict score, adapters de 7 familias (incluyendo bloques `<thinking>`, fences Markdown y fallback heurístico), parseo HTML/JSON-LD/robots/sitemap.

---

## 🗺 Roadmap

- [x] Motor SEO + GEO en vivo sin dependencias
- [x] 13 modelos / 5 tiers / 7 adapters
- [x] Detección CJK y conflict score cross-repo
- [x] CLI + skill para agentes
- [ ] CI con GitHub Actions (requiere token con scope `workflow`)
- [ ] Integración opcional con Google Search Console / GA4
- [ ] Exportación a PDF con gráficos
- [ ] Workflow GitHub Actions listo para usar del flujo satellite → hub
- [ ] Más checks: Core Web Vitals vía Lighthouse, hreflang, datos estructurados por página

---

## 🤝 Contribuir

1. Abrí un issue describiendo el check, modelo o mejora.
2. Creá una rama y sumá tests para tu cambio.
3. Asegurate de que `python3 -m pytest -q` pase.
4. Abrí el PR explicando el qué y el porqué.

Para agregar un modelo: sumalo en `seo_geo_mega_skills/decision.py` (`MODELS` + alias si aplica), agregá su tier/umbral y un test en `tests/test_models.py`. Para una nueva familia, creá un adapter en `adapters/` y registralo en `adapters/__init__.py`.

---

## 🙏 Proyectos de inspiración

Este proyecto toma ideas y enfoques de:

- [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) — framework de checks SEO y reportes.
- [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) — formato `SKILL.md` y catálogo de skills.
- [Ryze-AI-Adgent/open-seo-mcp-claude-skills](https://github.com/Ryze-AI-Adgent/open-seo-mcp-claude-skills) — SEO con datos reales y MCP.
- [zubair-trabzada/geo-seo-claude](https://github.com/zubair-trabzada/geo-seo-claude) — GEO / AI search (citabilidad, crawlers, brand mentions).

Gracias a sus autores y comunidades.

---

## 📄 Licencia

[MIT](LICENSE) © 2026 Cuádruple-Fecta SEO Collective.

> **Nota:** la auditoría se basa en señales HTTP públicas en vivo. No reemplaza datos de Search Console/GA4 ni una revisión manual de UX, rendimiento real (Core Web Vitals) o accesibilidad.
