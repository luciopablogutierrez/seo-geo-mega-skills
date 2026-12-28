<div align="center">
  <img src="assets/logo.svg" alt="seo-geo-mega-skills logo" width="150" height="150">

  # seo-geo-mega-skills

  **Real fusion of 4 upstream SEO/GEO skill repositories — model-agnostic, in one CLI + skill catalog.**

  [![Version](https://img.shields.io/badge/version-4.2.0-6366f1?style=flat-square)](VERSIONS.md)
  [![Python](https://img.shields.io/badge/python-3.10%2B-22d3ee?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
  [![License](https://img.shields.io/badge/license-MIT-22c55e?style=flat-square)](LICENSE)
  [![Tests](https://img.shields.io/badge/tests-55%20passed-22c55e?style=flat-square)](#tests)
  [![Fused skills](https://img.shields.io/badge/fused%20skills-106%20%C2%B7%204%20repos-6366f1?style=flat-square)](upstream/CATALOG.md)
  [![Models](https://img.shields.io/badge/LLM%20models-13%20%C2%B7%205%20tiers-c084fc?style=flat-square)](#supported-models)
  [![Model agnostic](https://img.shields.io/badge/LLM-agnostic-f59e0b?style=flat-square)](#supported-models)

  *No Claude Code dependency · No API keys · No vendor lock-in.*
</div>

---

## Table of contents

- [What is it?](#-what-is-it)
- [Why this project?](#-why-this-project)
- [Supported models](#-supported-models)
- [Installation](#-installation)
- [Quick start](#-quick-start)
- [CLI reference](#-cli-reference)
- [What it audits](#-what-it-audits)
- [Output and scoring](#-output-and-scoring)
- [Architecture](#-architecture)
- [Fused skill catalog](#-fused-skill-catalog)
- [Watching and syncing upstream projects](#-watching-and-syncing-upstream-projects)
- [Satellite → hub workflow](#-satellite--hub-workflow)
- [Agent integration](#-agent-integration)
- [Tests](#-tests)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [Fusion sources](#-fusion-sources)
- [License](#-license)

---

## 🎯 What is it?

`seo-geo-mega-skills` brings together in one place capabilities that are usually scattered across several SEO/GEO tools:

1. **A real audit engine** (`audit.py`) that analyzes a site over live HTTP — no credentials or external services required.
2. **A model-agnostic decision layer** (`decision.py`) that classifies each LLM into a *tier*, applies tier-specific thresholds, and emits an `adopt` / `adapt` / `discard` verdict.
3. **Per-family model adapters** (`adapters/`) that normalize noisy LLM responses (`<thinking>` blocks, Markdown fences, role prefixes, JSON embedded in prose).
4. **A cross-repo conflict analyzer** (`conflict.py`) with CJK character detection for the *satellite → hub* workflow.
5. **A real fused skill catalog:** **106 skills** plus their Python helper scripts, agents, docs, schemas, templates and extensions vendored and adapted from 4 MIT-licensed upstream repositories under `upstream/` (30 skills from `claude-seo`, 53 from `marketingskills`, 8 from `open-seo-mcp-claude-skills`, 15 from `geo-seo-claude`). Every adapted Markdown file carries its source repo, path, commit, license, and model-compatibility metadata in frontmatter.
6. **An engine skill** (`skills/seo-geo-audit/SKILL.md`) in standard `SKILL.md` format, reusable by any agent that reads skills.
7. **Optional Google data enrichment** (`integrations.py`): Search Console and GA4 totals, top queries and top pages via service-account JWT or OAuth2 token — strictly opt-in, fails soft when no credentials are present.
8. **PDF export with vector charts** (`pdf.py`, zero dependencies): score cards, score bars, pass/warn/fail stacked bars, key facts, Google integration tables and a prioritized action plan.
9. **A ready-to-use satellite → hub workflow** (`templates/github-actions/satellite-hub.yml`): conflict check, artifact, job summary and a review issue on `descartar` — never auto-merges.

---

## 🏆 Why this project?

| Capability | Typical tools | **seo-geo-mega-skills** |
|---|---|---|
| Model agnosticism | Tied to a single vendor | **13 models · 5 tiers · 7 adapters** |
| Live SEO auditing | Require accounts/APIs or third-party data | **Live HTTP, no API keys** |
| Google data (optional) | Separate tool/pipeline | **GSC + GA4 enrichment, soft-fail** |
| GEO / AI search | Separate module or missing | **Integrated in the same report** |
| CJK detection | ❌ | **✅ in conflict analysis** |
| Tier-based decisions | ❌ | **✅ differentiated thresholds** |
| Fused skill catalog | ❌ | **106 skills from 4 upstream repos, adapted & attributed** |
| Reports | One format | **Markdown + JSON + PDF with charts** |
| Runtime | Heavy dependencies | **Python stdlib, zero dependencies** |
| License | Mixed | **MIT** |

**Key differentiators:**

- **Genuine model independence, not nominal:** it classifies the model, selects an adapter, and applies different verdict thresholds based on its tier.
- **One report for two worlds:** traditional SEO and GEO (citation in AI search) share scoring and a prioritized action plan.
- **Built for automation:** stable JSON output, stateless CLI, and a deterministic *satellite → hub* verdict flow (never auto-merge).

---

## 🤖 Supported models

| Tier | Models | Adopt | Discard | Adapter |
|---|---|:---:|:---:|---|
| 🥇 `western_flagship` | `gpt-4o`, `claude-3-5-sonnet` | ≤ 25 | ≥ 70 | OpenAI / Claude |
| 🥈 `western_premium` | `grok-2`, `gemini-1.5-pro`, `mixtral-8x22b` | ≤ 25 | ≥ 70 | OpenAI / Gemini / Mixtral |
| 🥉 `chinese` | `qwen3`, `deepseek-v3`, `deepseek-v4.1-flash`, `doubao-1.5-pro`, `glm-5` | ≤ 30 | ≥ 75 | Qwen / DeepSeek / GLM |
| 💎 `open_source` | `llama3.1-70b`, `nemotron` | ≤ 20 | ≥ 65 | Qwen |
| 🎯 `rag_specialized` | `command-r-plus` | ≤ 25 | ≥ 70 | Gemini |

**Bundled aliases:** `deepseek-v4.1-flash-free`, `deepseek-v4.1`, `deepseek`, `claude-3.5-sonnet`, `gemini-1.5`, `gpt4o`, `mixtral`, `llama3`, `doubao`, `glm5`, and more.

> Between the *adopt* and *discard* thresholds, the verdict is **`adapt`**.

---

## 📦 Installation

Requirements: **Python 3.10+**. The audit engine uses only the standard library.

```bash
# From GitHub
pip install git+https://github.com/luciopablogutierrez/seo-geo-mega-skills.git

# Or in development mode
git clone https://github.com/luciopablogutierrez/seo-geo-mega-skills.git
cd seo-geo-mega-skills
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
```

Verify:

```bash
seo-geo-audit --version
seo-geo-audit list-models
```

---

## 🚀 Quick start

```bash
# 1) List supported models and their tiers
seo-geo-audit list-models

# 2) Audit a site with DeepSeek V4.1 Flash
seo-geo-audit audit https://identidadpm.com.ar \
  --model deepseek-v4.1-flash-free \
  --output reports/identidadpm

# 3) Generate a verdict from a conflict score
seo-geo-audit verdict --score 25 \
  --model deepseek-v4.1-flash \
  --output verdict.json

# 4) Analyze a conflict between repositories (with CJK detection)
seo-geo-audit analyze-conflict \
  --hub-repo /path/to/hub \
  --sat-repo /path/to/satellite \
  --sat-sha abc1234 \
  --model deepseek-v4.1-flash \
  --output conflict.json

# 5) Browse the 106 fused skills from the 4 upstream repositories
seo-geo-audit list-skills
seo-geo-audit list-skills --source geo-seo-claude
seo-geo-audit list-skills --search llms

# 6) Re-sync and adapt upstream content (provenance -> upstream/MANIFEST.json)
python3 scripts/sync_upstreams.py

# 7) Convert an existing JSON report to PDF, or enrich with Google data
seo-geo-audit export-pdf reports/identidadpm/report.json
seo-geo-audit audit https://identidadpm.com.ar \
  --gsc-site sc-domain:identidadpm.com.ar \
  --ga4-property 123456789 \
  --google-credentials ~/.config/gcloud/seo-service-account.json \
  --output reports/identidadpm
```

Sample `audit` output:

```text
🔍 Auditoría SEO+GEO de https://identidadpm.com.ar con modelo deepseek-v4.1-flash (chinese)
📊 SEO: 77/100 | GEO: 64/100 | Global: 72/100 | Veredicto: adaptar
   Checks: ✅ 17  ⚠️ 11  ❌ 2
📄 Markdown: reports/identidadpm/report.md
🧾 JSON: reports/identidadpm/report.json
📕 PDF: reports/identidadpm/report.pdf
```

---

## 🛠 CLI reference

### `seo-geo-audit audit <URL>`

| Flag | Default | Description |
|---|---|---|
| `--model` | `deepseek-v4.1-flash` | Model that labels the audit (aliases accepted) |
| `--output` | — | `.md`/`.json`/`.pdf` path or directory (directory writes `report.md` + `report.json` + `report.pdf`) |
| `--md` / `--json` / `--pdf` | — | Explicit per-format paths |
| `--timeout` | `15` | Per-request timeout in seconds |
| `--no-links` | off | Skip internal link and sitemap URL verification |
| `--data-source` | `live-http` | Informational (source declared in the report) |
| `--gsc-site` | env `GSC_SITE_URL` | Optional Search Console property (`sc-domain:example.com` or URL-prefix) |
| `--ga4-property` | env `GA4_PROPERTY_ID` | Optional GA4 property ID (`123456789` or `properties/123456789`) |
| `--google-credentials` | env `GOOGLE_APPLICATION_CREDENTIALS` | Google service-account JSON path |
| `--gsc-token` / `--ga4-token` | env `GSC_ACCESS_TOKEN` / `GA4_ACCESS_TOKEN` | Optional pre-fetched OAuth2 access tokens |
| `--integration-days` | `28` | Lookback window for GSC/GA4 |

The optional Google integrations use read-only scopes (`webmasters.readonly`, `analytics.readonly`) and sign the service-account JWT with RS256 using only the Python standard library. If credentials or permissions are missing, the integration reports `ok: false` with the error and the audit finishes normally.

### `seo-geo-audit export-pdf <report.json> [-o report.pdf]`

Renders an existing audit JSON into a PDF with vector charts. `scripts/generate_pdf_report.py` is a standalone equivalent (accepts stdin and minimal GEO score JSON), and closes the upstream `geo-report-pdf` gap for `generate_pdf_report.py`.

### `seo-geo-audit list-models [--model <name>]`

Lists the 13 models grouped by tier with their decision thresholds, or inspects a single model.

### `seo-geo-audit list-skills [--source <repo>] [--search <text>] [--json]`

Lists the fused skills catalog (106 skills from the 4 upstream repositories) read from `upstream/MANIFEST.json`, optionally filtered by source folder or text.

### `seo-geo-audit verdict --score <0-100> --model <name>`

Computes `adopt` / `adapt` / `discard` based on the model's tier. Optional: `--overlap-count`, `--cjk-files`, `--output`.

### `seo-geo-audit analyze-conflict`

Compares files from a hub repo and a satellite repo (`--hub-repo`, `--sat-repo`, or file lists via `--hub-files`/`--sat-files`), detects CJK content, and outputs a conflict score + verdict. Optional: `--sat-sha`, `--model`, `--output`.

---

## 🔍 What it audits

### Technical and on-page SEO
- HTTPS and HSTS header
- Homepage status and response time (TTFB)
- `robots.txt`: crawl allowed, no `noindex` on the homepage, sitemap reference
- `sitemap.xml`: presence, valid XML, URLs returning 200
- Sitemap ↔ canonical ↔ indexability consistency (flags sitemap URLs with `noindex` or a different canonical)
- Pages linked from the homepage that are missing from the sitemap
- Title (ideal range 50-60) and meta description (ideal range 120-160)
- Single H1 and H2/H3 hierarchy
- Self-referencing canonical, `lang`, viewport meta
- Image alt text (tracking pixels excluded)
- Broken internal links (status ≠ 200)
- Open Graph (`og:title`, `og:description`, `og:image`)
- Valid JSON-LD and detected types
- Content volume, compression (gzip/brotli)

### GEO / AI search
- `/llms.txt`
- AI crawler access: `GPTBot`, `OAI-SearchBot`, `ChatGPT-User`, `ClaudeBot`, `Claude-SearchBot`, `PerplexityBot`, `Google-Extended`, `CCBot`, `Bytespider`
- `FAQPage`, `BreadcrumbList`, and entity schema (`LocalBusiness` / `Organization` / `ProfessionalService`)
- Citable structure: headings, lists, tables, self-contained blocks
- E-E-A-T signals: `sameAs`, team/about and contact pages
- Freshness signals: `dateModified`, `datePublished`, `foundingDate`

---

## 📊 Output and scoring

Every check has a `status` (`pass` / `warn` / `fail`), `category` (`seo` / `geo`), `weight`, `detail`, and `recommendation`.

- **SEO score:** weighted SEO checks.
- **GEO score:** weighted GEO checks.
- **Overall:** `60% SEO + 40% GEO`.
- **Verdict:** derived from the overall score and the model tier.

The Markdown report includes: summary, failures, warnings, passes, collected facts, an optional Google Search Console / GA4 section, and a prioritized action plan. The JSON report includes every check, collected facts, HTTP headers, the status of each verified URL, and optional `integrations` data. The PDF report adds score cards, score bars, pass/warn/fail stacked bars, key facts, Google integration rows, and the prioritized plan as vector graphics.

---

## 🏗 Architecture

```mermaid
flowchart LR
    CLI["seo-geo-audit CLI"] --> AUDIT["audit.py\nLive SEO + GEO"]
    CLI --> CONFLICT["conflict.py\nOverlap + CJK"]
    CLI --> DECISION["decision.py\nTiers and thresholds"]
    CLI --> ADAPTERS["adapters/\n7 LLM normalizers"]
    CLI --> CATALOG["catalog.py\n106 fused skills"]
    CLI --> INTEGRATIONS["integrations.py\nGSC + GA4 (optional)"]
    CLI --> PDF["pdf.py\nPDF with charts"]
    CATALOG --> UPSTREAM["upstream/\n4 MIT repositories"]
    SYNC["scripts/sync_upstreams.py"] --> UPSTREAM
    SYNC --> CATALOG
    AUDIT --> MD["report.md"]
    AUDIT --> JSON["report.json"]
    AUDIT --> PDF
    CONFLICT --> DECISION
    DECISION --> VERDICT["adopt / adapt / discard"]
    ADAPTERS --> DECISION
```

```text
seo-geo-mega-skills/
├── adapters/                  # per-family model normalizers
│   ├── base.py                # robust JSON extraction + heuristic fallback
│   ├── openai_adapter.py
│   ├── claude_adapter.py
│   ├── deepseek_adapter.py
│   ├── qwen3_adapter.py
│   ├── gemini_adapter.py
│   ├── mixtral_adapter.py
│   └── glm5_adapter.py
├── seo_geo_mega_skills/
│   ├── decision.py            # tiers, aliases, thresholds, verdicts
│   ├── conflict.py            # hub/satellite overlap + CJK detection
│   ├── audit.py               # live SEO + GEO engine
│   ├── integrations.py        # optional GSC + GA4 (stdlib JWT/OAuth2)
│   ├── pdf.py                 # zero-dependency PDF + vector charts
│   ├── catalog.py             # fused skills catalog reader
│   └── cli.py                 # `seo-geo-audit` entry point
├── upstream/                  # fused content (~900 files, 4 MIT repos)
│   ├── MANIFEST.json          # repo + commit SHA + license per source
│   ├── ATTRIBUTION.md         # licenses and modifications notice
│   ├── CATALOG.md             # generated catalog of all 106 skills
│   ├── claude-seo/            # 30 skills + 20 agents + scripts/ + extensions/ + hooks/
│   ├── marketingskills/       # 53 skills
│   ├── open-seo-mcp-claude-skills/  # 8 skills
│   └── geo-seo-claude/        # 15 GEO skills + 5 agents + scripts/
├── skills/seo-geo-audit/SKILL.md    # engine skill (standard format)
├── templates/github-actions/  # ready-to-use satellite -> hub workflow
├── .github/workflows/         # ci.yml + watch-upstreams.yml + sync-upstreams.yml
├── scripts/sync_upstreams.py  # downloads + adapts upstream repos
├── scripts/watch_upstreams.py # upstream watcher (4 source repos)
├── scripts/generate_pdf_report.py  # standalone PDF export (fills upstream gap)
├── assets/                    # logo SVG/PNG
├── tests/                     # pytest suite (55 tests)
├── reports/                   # local audit output (git-ignored)
├── pyproject.toml
├── VERSIONS.md
└── LICENSE
```

---

## 🧬 Fused skill catalog

This repository **actually vendors and fuses** the content of four MIT-licensed projects under `upstream/`:

| Source folder | Upstream repo | Skills | What it contributes |
|---|---|---:|---|
| `claude-seo/` | [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | 30 | Deep SEO checks, 20 specialist agents, schema, technical, local, e-commerce, sitemaps, E-E-A-T |
| `marketingskills/` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | 53 | Marketing skill catalog: content, CRO, pricing, ads, analytics, copywriting, SEO, social… |
| `open-seo-mcp-claude-skills/` | [Ryze-AI-Adgent/open-seo-mcp-claude-skills](https://github.com/Ryze-AI-Adgent/open-seo-mcp-claude-skills) | 8 | Search Console / GA4 workflows: keyword research, rank tracking, backlinks, AI visibility |
| `geo-seo-claude/` | [zubair-trabzada/geo-seo-claude](https://github.com/zubair-trabzada/geo-seo-claude) | 15 | GEO / AI-search: citability, crawlers, llms.txt, platform optimizer, scoring methodology |

**Total: 106 skills** plus agents, docs, schemas, templates and the helper toolchain (`scripts/`, `extensions/`, `hooks/`, `requirements.txt`) that those skills invoke — about 900 files in total. See [`upstream/CATALOG.md`](upstream/CATALOG.md) for the full list and [`upstream/ATTRIBUTION.md`](upstream/ATTRIBUTION.md) for licenses.

What "fused" means concretely (done by `scripts/sync_upstreams.py`):

- Downloads each repo's default-branch tarball and keeps the useful content (`.md`, `.json`, `.yml`, `.yaml`, `.txt`, `.csv`, `.py`, `.sh`, `.ps1`, `.js`, `.cjs`, `.mjs`, `.html`) within the configured directories, plus `LICENSE`, `README.md` and `requirements.txt`.
- Rewrites runtime-specific references in Markdown to be model-agnostic: `${CLAUDE_PLUGIN_ROOT}` → `{SKILL_ROOT}`, `Claude Code` → `the agent runtime`, `WebFetch` → `web-fetch`, `WebSearch` → `web-search`, `CLAUDE_DIR` → `AGENT_DIR`, `.claude/` → `.agents/`, etc.
- Rebuilds every Markdown frontmatter with `name`, `description`, `license`, `upstream_repo`, `upstream_path`, `upstream_commit`, and the full `model_compatibility` list (13 models).
- Vendors the upstream helper scripts too (e.g. `claude-seo/scripts/claude-seo`, `geo-seo-claude/scripts/citability_scorer.py`) so skill instructions that call them resolve locally; no code is modified, and each upstream `LICENSE` is preserved.
- Records provenance in `upstream/MANIFEST.json`.

> **Runtime note:** the bundled upstream Python/shell scripts are plain Python 3/Node utilities and run from any shell; their own internal env-var defaults (for example `CLAUDE_SEO_*`) and the optional `hooks/` are upstream conventions — hooks are only loaded by runtimes that support that hook format, and nothing in the fused catalog requires Claude Code. One upstream doc (`geo-report-pdf`) references a `generate_pdf_report.py` that the upstream repo itself does not ship; this hub now ships a compatible `scripts/generate_pdf_report.py` (stdlib only) so those instructions resolve.

---

## 👀 Watching and syncing upstream projects

- **`watch-upstreams.yml`** (every 12 h + on demand) checks the four source repositories. When a new commit is detected it opens an **issue labeled `upstream-update`** with the SHA diff, changed files, overlap with this hub, and a suggested `adopt` / `adapt` / `discard` verdict. Baselines live in `.github/upstream-state.json`.
  - **Automatic resolution:** a `resolve` job then runs in the same workflow (so it is not blocked by `GITHUB_TOKEN` event suppression). It re-syncs `upstream/`, runs the tests and:
    - **no vendored content changed** → comments and closes the issue automatically (`completed`);
    - **tests fail** → comments with the failed run link and leaves the issue open;
    - **tests pass** → pushes branch `upstream-sync/issue-<N>`, opens a **Draft PR** whose body contains `Closes #<N>`, and comments the PR link on the issue. Merging stays manual; the issue closes automatically when the PR is merged.
  - Auto-resolution is idempotent (skips if an open Draft PR already exists for that branch) and never auto-merges.
- **`sync-upstreams.yml`** (weekly + on demand) runs `scripts/sync_upstreams.py`, runs the tests, and if `upstream/` changed it opens a **Draft PR** with the refreshed/synced fusion. **Merging is never automatic.**

Run locally:

```bash
# Watch only (dry run)
python3 scripts/watch_upstreams.py --state-file .github/upstream-state.json \
  --hub-files <(git ls-files) --dry-run

# Re-sync + adapt + rebuild catalog
python3 scripts/sync_upstreams.py
```

---

## 🔁 Satellite → hub workflow

Designed to let a hub repository receive contributions from multiple satellites without auto-merging:

1. A satellite repo opens an **idempotent Issue** keyed by the commit SHA.
2. The hub runs `analyze-conflict` against the satellite and computes the **conflict score** (file overlap + CJK content).
3. `verdict` decides `adopt` / `adapt` / `discard` based on the model tier.
4. A **Draft PR** is opened with the verdict and details. **Merging is never automatic.**

**Ready-to-use satellite workflow:** copy `templates/github-actions/satellite-hub.yml` into a satellite repo's `.github/workflows/`. Configure repository variable `HUB_REPOSITORY` (for example `luciopablogutierrez/seo-geo-mega-skills`), optionally `SEO_GEO_MODEL`, and secret `HUB_TOKEN` only if the hub repo is private. On every push/PR the satellite checks out both repos, runs `seo-geo-audit analyze-conflict`, publishes the conflict score/verdict to the job summary, uploads `conflict.json` as an artifact, and opens a review issue only when the verdict is `descartar` (`action: close`). It never merges or pushes.

---

## 🧩 Agent integration

The engine skill lives in `skills/seo-geo-audit/SKILL.md` with declarative metadata: compatible models, data sources, GEO features, token limits, and integrations (`autoplan`, `careful`, `freeze`, `unfreeze`, `plan-eng-review`, `plan-ceo-review`, `gstack-ship`). The 106 fused skills live under `upstream/<repo>/skills/` and can be pointed to by any agent that reads `SKILL.md` files.

Typical agent prompts:

```text
Use the seo-geo-audit skill to audit https://example.com with the deepseek-v4.1-flash model
and save the report to reports/example/.

Use the fused geo-citability skill from upstream/geo-seo-claude to improve my page.
```

---

## 🧪 Tests

```bash
python3 -m pytest -q
# 55 passed
```

Current coverage: model tiers and aliases, verdict thresholds, CJK detection and counting, conflict scoring, adapters for 7 families (including `<thinking>` blocks, Markdown fences, and heuristic fallback), HTML/JSON-LD/robots/sitemap parsing, upstream tarball sync/normalization, catalog generation, RS256 service-account JWT signing and GSC/GA4 API mapping with mocked transport, PDF validity and Unicode handling, standalone PDF script, workflow YAML validity, and safety checks for the satellite and upstream auto-resolution workflows.

---

## 🗺 Roadmap

- [x] Live SEO + GEO engine with zero dependencies
- [x] 13 models / 5 tiers / 7 adapters
- [x] CJK detection and cross-repo conflict score
- [x] CLI + agent skill
- [x] GitHub Actions CI (pytest on Python 3.10–3.13)
- [x] Upstream watcher: opens an issue when any of the 4 source repos changes (every 12 h)
- [x] Safe auto-resolution of `upstream-update` issues: sync + tests + linked Draft PR, or automatic close when no vendored content changed
- [x] Real upstream fusion: 106 skills vendored/adapted from 4 MIT repos with attribution
- [x] Weekly sync workflow that opens a Draft PR when upstream content changes
- [x] Optional Google Search Console / GA4 integration
- [x] PDF export with charts
- [x] Ready-to-use GitHub Actions workflow for the satellite → hub flow
- [ ] More checks: Core Web Vitals via Lighthouse, hreflang, per-page structured data

---

## 🤝 Contributing (and licensing note)

1. Open an issue describing the check, model, or improvement.
2. Create a branch and add tests for your change.
3. Make sure `python3 -m pytest -q` passes.
4. Open the PR explaining the what and the why.

To add a model: add it to `seo_geo_mega_skills/decision.py` (`MODELS` + aliases if needed), set its tier/threshold, and add a test in `tests/test_models.py`. For a new family, create an adapter in `adapters/` and register it in `adapters/__init__.py`.

---

## 🙏 Fusion sources

This project vendors and adapts MIT-licensed content from:

- [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) — SEO checks framework and reports.
- [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) — `SKILL.md` format and skill catalog.
- [Ryze-AI-Adgent/open-seo-mcp-claude-skills](https://github.com/Ryze-AI-Adgent/open-seo-mcp-claude-skills) — SEO with real data and MCP.
- [zubair-trabzada/geo-seo-claude](https://github.com/zubair-trabzada/geo-seo-claude) — GEO / AI search (citability, crawlers, brand mentions).

Thanks to their authors and communities.

---

## 📄 License

[MIT](LICENSE) © 2026 Cuádruple-Fecta SEO Collective.

> **Note:** the core audit relies on live public HTTP signals with no credentials. Search Console / GA4 data is optional enrichment, and neither replaces a manual review of UX, real performance (Core Web Vitals), or accessibility.
