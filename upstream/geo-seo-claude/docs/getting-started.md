---
name: docs
license: MIT
metadata:
  upstream_repo: "zubair-trabzada/geo-seo-claude"
  upstream_path: "docs/getting-started.md"
  upstream_commit: "989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c"
  model_compatibility:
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
---
# Getting Started

## Prerequisites

| Requirement | Why it's needed |
|---|---|
| Python 3.10+ | Runs the utility scripts (page fetching, citability scoring, PDF generation, etc.) |
| the agent runtime CLI | The skills and agents are loaded and invoked through the agent runtime |
| Git | Used by the installer to clone the repository |
| Playwright (optional) | Enables screenshot capture; install separately after the main install |

Install the agent runtime if you haven't already:

```bash
npm install -g @anthropic-ai/claude-code
```

---

## Installation

### macOS / Linux — one-liner

```bash
curl -fsSL https://raw.githubusercontent.com/zubair-trabzada/geo-seo-claude/main/install.sh | bash
```

### macOS / Linux — manual

```bash
git clone https://github.com/zubair-trabzada/geo-seo-claude.git
cd geo-seo-claude
./install.sh
```

### Windows — Git Bash

PowerShell and Command Prompt are not supported. You must use [Git Bash](https://git-scm.com/downloads) (included with Git for Windows).

```bash
# One-liner (run from Git Bash)
curl -fsSL https://raw.githubusercontent.com/zubair-trabzada/geo-seo-claude/main/install-win.sh | bash

# Manual
git clone https://github.com/zubair-trabzada/geo-seo-claude.git
cd geo-seo-claude
./install-win.sh
```

Right-click the cloned folder and choose "Open Git Bash here", or navigate to it inside an existing Git Bash session.

### What the installer does

- Copies the `geo` orchestrator skill to `~/.agents/skills/geo/`
- Copies 13 sub-skills to `~/.agents/skills/geo-*/`
- Copies 5 subagent definitions to `~/.agents/agents/`
- Installs Python dependencies via `pip install --user`
- Optionally installs the Playwright Chromium browser for screenshots

---

## Verify the Install

After installation, open the agent runtime in any project directory and run:

```
/geo quick https://example.com
```

If the skill is wired up correctly, the agent runtime will start a 60-second GEO visibility snapshot. If you see "unknown command" or nothing happens, restart the agent runtime — it reads skills and agents at startup.

To confirm the files landed in the right place:

```bash
ls ~/.agents/skills/geo/
ls ~/.agents/skills/ | grep geo
ls ~/.agents/agents/ | grep geo
```

---

## Your First Audit

### Quick path — 60-second snapshot

```
/geo quick https://yoursite.com
```

Returns a high-level GEO visibility score and the top issues. Good for a first look or a fast client check.

### Full path — complete audit

```
/geo audit https://yoursite.com
```

Launches 5 parallel subagents covering AI visibility, platform optimization, technical SEO, content quality, and structured data. Produces a prioritized action plan with a composite GEO score (0–100).

The full audit takes several minutes depending on the site. See [scoring-methodology.md](scoring-methodology.md) for how the score is calculated and [commands-reference.md](commands-reference.md) for all available commands.

---

## Troubleshooting

**Python not found during install**
- Symptom: installer exits with `Python 3.10+ is required but not found`
- Cause: Python is not installed or not on `PATH`
- Fix: install from [python.org](https://www.python.org/downloads/); on Windows check "Add Python to PATH" during setup; then reopen your terminal

**the agent runtime CLI not found**
- Symptom: installer warns `the agent runtime CLI not found in PATH`
- Cause: `claude` is not installed or not on `PATH`
- Fix: `npm install -g @anthropic-ai/claude-code`; confirm with `claude --version`

**Skills not showing up in the agent runtime**
- Symptom: `/geo quick` produces "unknown command" or no response
- Cause: the agent runtime reads skills at startup; it won't see files added after launch
- Fix: fully quit and reopen the agent runtime

**Permission denied on `./install.sh`**
- Symptom: `bash: ./install.sh: Permission denied`
- Cause: execute bit not set
- Fix: `chmod +x install.sh && ./install.sh`

**Wrong shell on Windows**
- Symptom: `curl` not recognized, or script syntax errors
- Cause: running `install-win.sh` in PowerShell or Command Prompt
- Fix: use Git Bash only — right-click the folder, "Open Git Bash here"

**Playwright not available / screenshots missing**
- Symptom: screenshot-related steps silently skip or error
- Cause: Playwright was skipped during install (non-interactive or answered no)
- Fix: install it manually:
  ```bash
  python3 -m playwright install chromium
  ```

**Python dependencies failed during install**
- Symptom: installer prints `Some Python dependencies failed to install`
- Cause: pip error (network, permissions, or virtualenv conflict)
- Fix: run manually from the cloned repo or from `~/.agents/skills/geo/`:
  ```bash
  python3 -m pip install --user -r requirements.txt
  ```

---

## Uninstall

### Scripted

Run from the cloned repository directory:

```bash
./uninstall.sh
```

This removes `~/.agents/skills/geo/`, all `~/.agents/skills/geo-*/` sub-skills, and all `~/.agents/agents/geo-*.md` agent files. Python packages are not removed.

### Manual

```bash
rm -rf ~/.agents/skills/geo ~/.agents/skills/geo-* ~/.agents/agents/geo-*.md
```

### Runtime data

The directory `~/.geo-prospects/` (used by `/geo prospect`, `/geo proposal`, and `/geo compare`) is **not** removed by the uninstaller. Delete it manually if you no longer need the data:

```bash
rm -rf ~/.geo-prospects
```

---

See also: [architecture.md](architecture.md) | [commands-reference.md](commands-reference.md) | [scoring-methodology.md](scoring-methodology.md) | [skills-and-agents.md](skills-and-agents.md)
