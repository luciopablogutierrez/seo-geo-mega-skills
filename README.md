<div align="center">
  <img src="assets/logo.svg" alt="seo-geo-mega-skills logo" width="150" height="150">

  # seo-geo-mega-skills

  **100% model-agnostic SEO + GEO auditing in a single CLI and agent skill.**

  [![Version](https://img.shields.io/badge/version-3.1.0-6366f1?style=flat-square)](VERSIONS.md)
  [![Python](https://img.shields.io/badge/python-3.10%2B-22d3ee?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
  [![License](https://img.shields.io/badge/license-MIT-22c55e?style=flat-square)](LICENSE)
  [![Tests](https://img.shields.io/badge/tests-36%20passed-22c55e?style=flat-square)](#tests)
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
- [Satellite → hub workflow](#-satellite--hub-workflow)
- [Agent integration](#-agent-integration)
- [Tests](#-tests)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [Inspired by](#-inspired-by)
- [License](#-license)

---

## 🎯 What is it?

`seo-geo-mega-skills` brings together in one place capabilities that are usually scattered across several SEO/GEO tools:

1. **A real audit engine** (`audit.py`) that analyzes a site over live HTTP — no credentials or external services required.
2. **A model-agnostic decision layer** (`decision.py`) that classifies each LLM into a *tier*, applies tier-specific thresholds, and emits an `adopt` / `adapt` / `discard` verdict.
3. **Per-family model adapters** (`adapters/`) that normalize noisy LLM responses (`<thinking>` blocks, Markdown fences, role prefixes, JSON embedded in prose).
4. **A cross-repo conflict analyzer** (`conflict.py`) with CJK character detection for the *satellite → hub* workflow.
5. **An agent skill** (`skills/seo-audit/SKILL.md`) in standard `SKILL.md` format, reusable by any agent that reads skills.

---

## 🏆 Why this project?

| Capability | Typical tools | **seo-geo-mega-skills** |
|---|---|---|
| Model agnosticism | Tied to a single vendor | **13 models · 5 tiers · 7 adapters** |
| Live SEO auditing | Require accounts/APIs or third-party data | **Live HTTP, no API keys** |
| GEO / AI search | Separate module or missing | **Integrated in the same report** |
| CJK detection | ❌ | **✅ in conflict analysis** |
| Tier-based decisions | ❌ | **✅ differentiated thresholds** |
| Reports | One format | **Markdown + JSON** |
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
```

Sample `audit` output:

```text
🔍 Auditoría SEO+GEO de https://identidadpm.com.ar con modelo deepseek-v4.1-flash (chinese)
📊 SEO: 77/100 | GEO: 64/100 | Global: 72/100 | Veredicto: adaptar
   Checks: ✅ 17  ⚠️ 11  ❌ 2
📄 Markdown: reports/identidadpm/report.md
🧾 JSON: reports/identidadpm/report.json
```

---

## 🛠 CLI reference

### `seo-geo-audit audit <URL>`

| Flag | Default | Description |
|---|---|---|
| `--model` | `deepseek-v4.1-flash` | Model that labels the audit (aliases accepted) |
| `--output` | — | `.md`/`.json` path or directory (writes `report.md` + `report.json`) |
| `--md` / `--json` | — | Explicit per-format paths |
| `--timeout` | `15` | Per-request timeout in seconds |
| `--no-links` | off | Skip internal link and sitemap URL verification |
| `--data-source` | `live-http` | Informational (source declared in the report) |

### `seo-geo-audit list-models [--model <name>]`

Lists the 13 models grouped by tier with their decision thresholds, or inspects a single model.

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

The Markdown report includes: summary, failures, warnings, passes, collected facts, and a prioritized action plan. The JSON report includes every check, collected facts, HTTP headers, and the status of each verified URL.

---

## 🏗 Architecture

```mermaid
flowchart LR
    CLI["seo-geo-audit CLI"] --> AUDIT["audit.py\nLive SEO + GEO"]
    CLI --> CONFLICT["conflict.py\nOverlap + CJK"]
    CLI --> DECISION["decision.py\nTiers and thresholds"]
    CLI --> ADAPTERS["adapters/\n7 LLM normalizers"]
    AUDIT --> MD["report.md"]
    AUDIT --> JSON["report.json"]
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
│   └── cli.py                 # `seo-geo-audit` entry point
├── skills/seo-audit/SKILL.md  # agent skill (standard format)
├── .github/workflows/         # ci.yml (pytest) + watch-upstreams.yml
├── scripts/watch_upstreams.py # upstream watcher (4 source repos)
├── assets/                    # logo SVG/PNG
├── tests/                     # pytest suite (36 tests)
├── reports/                   # local audit output (git-ignored)
├── pyproject.toml
├── VERSIONS.md
└── LICENSE
```

---

## 👀 Watching upstream projects

`.github/workflows/watch-upstreams.yml` runs every 12 hours (and on demand) and checks the default branch of the four source repositories:

- `AgriciDaniel/claude-seo`
- `coreyhaines31/marketingskills`
- `Ryze-AI-Adgent/open-seo-mcp-claude-skills`
- `zubair-trabzada/geo-seo-claude`

When a new commit is detected it opens an **issue labeled `upstream-update`** with the SHA diff, changed files, overlap with this hub and a suggested `adopt` / `adapt` / `discard` verdict. The baseline SHAs live in `.github/upstream-state.json`; nothing is merged automatically. Run locally with:

```bash
python3 scripts/watch_upstreams.py --state-file .github/upstream-state.json \
  --hub-files <(git ls-files) --dry-run
```

---

## 🔁 Satellite → hub workflow

Designed to let a hub repository receive contributions from multiple satellites without auto-merging:

1. A satellite repo opens an **idempotent Issue** keyed by the commit SHA.
2. The hub runs `analyze-conflict` against the satellite and computes the **conflict score** (file overlap + CJK content).
3. `verdict` decides `adopt` / `adapt` / `discard` based on the model tier.
4. A **Draft PR** is opened with the verdict and details. **Merging is never automatic.**

---

## 🧩 Agent integration

The skill lives in `skills/seo-audit/SKILL.md` with declarative metadata: compatible models, data sources, GEO features, token limits, and integrations (`autoplan`, `careful`, `freeze`, `unfreeze`, `plan-eng-review`, `plan-ceo-review`, `gstack-ship`).

Typical agent prompt:

```text
Use the seo-audit skill to audit https://example.com with the deepseek-v4.1-flash model
and save the report to reports/example/.
```

---

## 🧪 Tests

```bash
python3 -m pytest -q
# 36 passed
```

Current coverage: model tiers and aliases, verdict thresholds, CJK detection and counting, conflict scoring, adapters for 7 families (including `<thinking>` blocks, Markdown fences, and heuristic fallback), and HTML/JSON-LD/robots/sitemap parsing.

---

## 🗺 Roadmap

- [x] Live SEO + GEO engine with zero dependencies
- [x] 13 models / 5 tiers / 7 adapters
- [x] CJK detection and cross-repo conflict score
- [x] CLI + agent skill
- [x] GitHub Actions CI (pytest on Python 3.10–3.13)
- [x] Upstream watcher: opens an issue when any of the 4 source repos changes (every 12 h)
- [ ] Optional Google Search Console / GA4 integration
- [ ] PDF export with charts
- [ ] Ready-to-use GitHub Actions workflow for the satellite → hub flow
- [ ] More checks: Core Web Vitals via Lighthouse, hreflang, per-page structured data

---

## 🤝 Contributing

1. Open an issue describing the check, model, or improvement.
2. Create a branch and add tests for your change.
3. Make sure `python3 -m pytest -q` passes.
4. Open the PR explaining the what and the why.

To add a model: add it to `seo_geo_mega_skills/decision.py` (`MODELS` + aliases if needed), set its tier/threshold, and add a test in `tests/test_models.py`. For a new family, create an adapter in `adapters/` and register it in `adapters/__init__.py`.

---

## 🙏 Inspired by

This project draws ideas and approaches from:

- [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) — SEO checks framework and reports.
- [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) — `SKILL.md` format and skill catalog.
- [Ryze-AI-Adgent/open-seo-mcp-claude-skills](https://github.com/Ryze-AI-Adgent/open-seo-mcp-claude-skills) — SEO with real data and MCP.
- [zubair-trabzada/geo-seo-claude](https://github.com/zubair-trabzada/geo-seo-claude) — GEO / AI search (citability, crawlers, brand mentions).

Thanks to their authors and communities.

---

## 📄 License

[MIT](LICENSE) © 2026 Cuádruple-Fecta SEO Collective.

> **Note:** the audit relies on live public HTTP signals. It does not replace Search Console/GA4 data or a manual review of UX, real performance (Core Web Vitals), or accessibility.
