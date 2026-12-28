---
name: references
license: MIT
metadata:
  upstream_repo: "AgriciDaniel/claude-seo"
  upstream_path: "extensions/banana/references/cost-tracking.md"
  upstream_commit: "63e1a5905c709e2149f0143d6c29b67892baa140"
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
# Cost Tracking Reference

> Load this on-demand when the user asks about costs or before batch operations.

## Pricing Source

Pricing is not hard-coded. Check current Google pricing before estimating:
https://ai.google.dev/gemini-api/docs/pricing

Store dated pricing in `~/.banana/pricing.json` before using cost commands:

```json
{
  "source": "https://ai.google.dev/gemini-api/docs/pricing",
  "checked_date": "YYYY-MM-DD",
  "models": {
    "MODEL_ID": {
      "1K": null
    }
  }
}
```

Replace `null` with the checked USD cost before running estimates.
Treat all estimates as approximate.

## Free Tier Limits

Verify current limits in Google AI Studio before batch operations.

## Cost Tracker Commands

```bash
# Log a generation
cost_tracker.py log --model "$NANOBANANA_MODEL" --resolution 1K --prompt "coffee shop hero"

# View summary (total + last 7 days)
cost_tracker.py summary

# Today's usage
cost_tracker.py today

# Estimate before batch
cost_tracker.py estimate --model "$NANOBANANA_MODEL" --resolution 1K --count 10

# Reset ledger
cost_tracker.py reset --confirm
```

## Storage

Ledger stored at `~/.banana/costs.json`. Created automatically on first use.
