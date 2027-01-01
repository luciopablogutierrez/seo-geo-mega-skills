---
name: docs
license: MIT
metadata:
  upstream_repo: "AgriciDaniel/claude-seo"
  upstream_path: "extensions/firecrawl/docs/FIRECRAWL-SETUP.md"
  upstream_commit: "16d479239eaa83f1e2da6a2c8ad088f673c7a280"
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
# Firecrawl Setup Guide

## 1. Get Your API Key

1. Go to [firecrawl.dev/app/sign-up](https://www.firecrawl.dev/signup)
2. Create a free account (500 credits/month included)
3. Navigate to **API Keys** in the dashboard
4. Copy your API key (starts with `fc-`)

## 2. Run the Installer

The installer handles everything automatically:

```bash
./extensions/firecrawl/install.sh
```

It will prompt for your API key and configure the MCP server.

## 3. Manual MCP Configuration

If the installer fails, add this to `~/.agents.json` manually (keep the exact version pin matching `extensions/firecrawl/install.sh`):

```json
{
  "mcpServers": {
    "firecrawl-mcp": {
      "command": "npx",
      "args": ["-y", "firecrawl-mcp@3.11.0"],
      "env": {
        "FIRECRAWL_API_KEY": "fc-your-api-key-here"
      }
    }
  }
}
```

## 4. Verify Installation

Start the agent runtime and try:

```
/seo firecrawl map https://example.com
```

You should see a list of discovered URLs. If you get a "tool not available" error, restart the agent runtime to reload MCP servers.

## 5. Understanding Credits

| Operation | Credits Used |
|-----------|-------------|
| `crawl` | 1 per page crawled |
| `scrape` | 1 per page |
| `map` | 0.5 per URL discovered |
| `search` | 1 per result returned |

**Free tier**: 500 credits/month resets on your billing date.

**Tip**: Use `map` first (cheap) to see how many pages a site has, then decide how many to `crawl` (more expensive).
