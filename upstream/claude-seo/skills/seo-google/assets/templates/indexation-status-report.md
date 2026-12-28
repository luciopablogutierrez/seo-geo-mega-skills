---
name: templates
license: MIT
metadata:
  upstream_repo: "AgriciDaniel/claude-seo"
  upstream_path: "skills/seo-google/assets/templates/indexation-status-report.md"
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
# URL Indexation Status Report

**Property:** {property}
**URLs Inspected:** {total_urls}

## Summary

| Status | Count | Percentage |
|--------|-------|-----------|
| Indexed (PASS) | {pass_count} | {pass_pct}% |
| Not Indexed (FAIL) | {fail_count} | {fail_pct}% |
| Neutral | {neutral_count} | {neutral_pct}% |
| Errors | {error_count} | {error_pct}% |

## Detailed Results

| URL | Verdict | Coverage State | Fetch State | Google Canonical | Last Crawl |
|-----|---------|---------------|-------------|-----------------|------------|
{results_table}

## Canonical Mismatches

URLs where Google selected a different canonical than declared:

| URL | User Canonical | Google Canonical |
|-----|---------------|-----------------|
{canonical_mismatches_table}

## Common Issues

| Issue | Count | Priority | Action |
|-------|-------|----------|--------|
{issues_table}

## Rich Results Detected

| URL | Rich Result Type | Status |
|-----|-----------------|--------|
{rich_results_table}

---
*URL Inspection API: 2,000 inspections/day per site, 600/min.*
*Generated {timestamp} via Google Search Console URL Inspection API.*
