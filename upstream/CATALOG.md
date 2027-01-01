# Fused skill catalog

Adapted, model-agnostic copies of every upstream skill. Open each row's file to use it with any runtime.
Licenses and provenance: see [ATTRIBUTION.md](ATTRIBUTION.md) and `MANIFEST.json`.

**Total: 106 skills from 4 upstream repositories.**

## claude-seo — SEO checks, agents, scripts, extensions and reporting framework (30 skills)

Source: [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) · commit `63e1a5905c`

| Skill | Description | Path |
|---|---|---|
| `seo` | Comprehensive SEO analysis for any website or business type. Full site audits, single-page analysis, technical SEO (crawlability, indexab... | `claude-seo/skills/seo/SKILL.md` |
| `seo-agentic` | Audit and fix agent readiness: the Lighthouse Agentic Browsing fraction, accessibility tree for agents, robots.txt and Content-Signal for... | `claude-seo/skills/seo-agentic/SKILL.md` |
| `seo-audit` | Run a full-site SEO audit and return a scored, prioritized report. Use only for site-wide checks; use seo-page for one URL or seo-technic... | `claude-seo/skills/seo-audit/SKILL.md` |
| `seo-backlinks` | Analyze a site's backlink profile, anchors, toxic signals, competitors, gaps, and disavow candidates. Use only when links or referring do... | `claude-seo/skills/seo-backlinks/SKILL.md` |
| `seo-bing` | Bing Webmaster Tools + IndexNow extension. Microsoft Copilot citations are fed by the Bing index; this skill makes Bing visibility, link... | `claude-seo/skills/seo-bing/SKILL.md` |
| `seo-cluster` | Cluster keywords by SERP overlap and design hub-and-spoke content architecture with internal links. Use for planning; `/seo cluster execu... | `claude-seo/skills/seo-cluster/SKILL.md` |
| `seo-competitor-pages` | Generate SEO-optimized competitor comparison and alternatives pages. Covers "X vs Y" layouts, "alternatives to X" pages, feature matrices... | `claude-seo/skills/seo-competitor-pages/SKILL.md` |
| `seo-content` | Evaluate page content for usefulness, E-E-A-T, readability, thinness, and AI citation readiness, plus last-mile draft cleanup (AI-typical... | `claude-seo/skills/seo-content/SKILL.md` |
| `seo-content-brief` | Generate competitive SEO content briefs with per-section word counts, competitor scoring, keyword placement guidance, and page-type templ... | `claude-seo/skills/seo-content-brief/SKILL.md` |
| `seo-dataforseo` | Live SEO data via DataForSEO MCP server: SERP analysis, keyword research (volume, difficulty, intent, trends), backlink profiles, on-page... | `claude-seo/skills/seo-dataforseo/SKILL.md` |
| `seo-drift` | SEO drift monitoring: capture baselines of SEO-critical elements, detect changes, and track regressions over time. Git for SEO: baseline,... | `claude-seo/skills/seo-drift/SKILL.md` |
| `seo-ecommerce` | Analyze ecommerce SEO across product pages, product schema, Shopping visibility, marketplace signals, and keyword gaps. Use only for stor... | `claude-seo/skills/seo-ecommerce/SKILL.md` |
| `seo-flow` | FLOW framework integration: evidence-led SEO using the Find → Leverage → Optimize → Win loop. Surfaces stage-specific AI prompts from the... | `claude-seo/skills/seo-flow/SKILL.md` |
| `seo-geo` | Audit and improve content for AI Overviews and answer engines, including citability, entity clarity, crawler access, brand signals, and p... | `claude-seo/skills/seo-geo/SKILL.md` |
| `seo-google` | Google SEO APIs: Search Console (Search Analytics, URL Inspection, Sitemaps), PageSpeed Insights v5, CrUX field data with 25-week history... | `claude-seo/skills/seo-google/SKILL.md` |
| `seo-hreflang` | Hreflang and international SEO audit, validation, and generation. Detects common mistakes, validates language/region codes, and generates... | `claude-seo/skills/seo-hreflang/SKILL.md` |
| `seo-image-gen` | AI image generation for SEO assets: OG/social preview images, blog hero images, schema images, product photography, infographics. Powered... | `claude-seo/skills/seo-image-gen/SKILL.md` |
| `seo-images` | Image optimization analysis for SEO and performance. Checks alt text, file sizes, formats, responsive images, lazy loading, CLS preventio... | `claude-seo/skills/seo-images/SKILL.md` |
| `seo-local` | Audit local SEO, including Google Business Profile, NAP consistency, citations, reviews, local schema, location pages, and multi-location... | `claude-seo/skills/seo-local/SKILL.md` |
| `seo-maps` | Maps intelligence for local SEO: geo-grid rank tracking, GBP profile auditing via API, review intelligence across Google/Tripadvisor/Trus... | `claude-seo/skills/seo-maps/SKILL.md` |
| `seo-page` | Analyze one supplied URL across on-page, content, technical metadata, schema, images, and performance. Use only for a single-page review. | `claude-seo/skills/seo-page/SKILL.md` |
| `seo-plan` | Strategic SEO planning for new or existing websites. Industry-specific templates, competitive analysis, content strategy, and implementat... | `claude-seo/skills/seo-plan/SKILL.md` |
| `seo-posthog` | PostHog MCP extension. PostHog analytics as a GA4 alternative or complement. Organic traffic, landing pages, device / country breakdowns,... | `claude-seo/skills/seo-posthog/SKILL.md` |
| `seo-programmatic` | Programmatic SEO planning and analysis for pages generated at scale from data sources. Covers template engines, URL patterns, internal li... | `claude-seo/skills/seo-programmatic/SKILL.md` |
| `seo-publish` | Last step for a blog article that already exists as a Markdown or MDX file: run this plugin's pre-publish SEO and MDX checks, place the f... | `claude-seo/skills/seo-publish/SKILL.md` |
| `seo-schema` | Detect, validate, or generate Schema.org JSON-LD for a supplied page or entity. Use only when structured data or rich-result markup is re... | `claude-seo/skills/seo-schema/SKILL.md` |
| `seo-shopify` | Uncapped, sitemap-complete crawl of a Shopify storefront using the merchant's Crawler Access signature from a project-local .shopify-env,... | `claude-seo/skills/seo-shopify/SKILL.md` |
| `seo-sitemap` | Analyze existing XML sitemaps or generate new ones with industry templates. Validates format, URLs, and structure. Use when user says "si... | `claude-seo/skills/seo-sitemap/SKILL.md` |
| `seo-sxo` | Diagnose search-experience and intent mismatches using SERP page types, user stories, and persona scoring. Use when ranking problems appe... | `claude-seo/skills/seo-sxo/SKILL.md` |
| `seo-technical` | Audit technical SEO across crawlability, indexability, security, URLs, mobile, Core Web Vitals, rendering, structured data, and IndexNow.... | `claude-seo/skills/seo-technical/SKILL.md` |

## geo-seo-claude — GEO / AI search audit skills, agents, scripts and scoring methodology (15 skills)

Source: [zubair-trabzada/geo-seo-claude](https://github.com/zubair-trabzada/geo-seo-claude) · commit `989cae01e8`

| Skill | Description | Path |
|---|---|---|
| `geo-audit` | Full website GEO+SEO audit with parallel subagent delegation. Orchestrates a comprehensive Generative Engine Optimization audit across AI... | `geo-seo-claude/skills/geo-audit/SKILL.md` |
| `geo-brand-mentions` | Brand mention and authority scanner for AI visibility. Analyzes brand presence across platforms that AI models rely on for entity recogni... | `geo-seo-claude/skills/geo-brand-mentions/SKILL.md` |
| `geo-citability` | AI citability scoring and optimization. Analyzes web page content to determine how likely AI systems (ChatGPT, Claude, Perplexity, Gemini... | `geo-seo-claude/skills/geo-citability/SKILL.md` |
| `geo-compare` | Monthly delta tracking and progress reporting for GEO clients. Compares two GEO audits (baseline vs. current), calculates score improveme... | `geo-seo-claude/skills/geo-compare/SKILL.md` |
| `geo-content` | Content quality and E-E-A-T assessment for AI citability — evaluate experience, expertise, authoritativeness, trustworthiness, and conten... | `geo-seo-claude/skills/geo-content/SKILL.md` |
| `geo-crawlers` | AI crawler access analysis. Checks robots.txt, meta tags, and HTTP headers to determine which AI crawlers can access the site. Provides a... | `geo-seo-claude/skills/geo-crawlers/SKILL.md` |
| `geo-llmstxt` | Analyzes and generates llms.txt files -- the emerging standard for helping AI systems understand website structure and content. Can valid... | `geo-seo-claude/skills/geo-llmstxt/SKILL.md` |
| `geo-platform-optimizer` | Platform-specific AI search optimization — audit and optimize for Google AI Overviews, ChatGPT, Perplexity, Gemini, and Bing Copilot indi... | `geo-seo-claude/skills/geo-platform-optimizer/SKILL.md` |
| `geo-proposal` | Auto-generate a professional, client-ready GEO service proposal from audit data. Creates a full proposal in markdown and PDF including ex... | `geo-seo-claude/skills/geo-proposal/SKILL.md` |
| `geo-prospect` | CRM-lite for managing GEO agency prospects and clients. Track leads through the full sales pipeline: Lead → Qualified → Proposal Sent → W... | `geo-seo-claude/skills/geo-prospect/SKILL.md` |
| `geo-report` | Generate a professional, client-facing GEO report combining all audit results into a single deliverable with scores, findings, and priori... | `geo-seo-claude/skills/geo-report/SKILL.md` |
| `geo-report-pdf` | Generate a professional PDF report from a GEO audit using pandoc + Chrome headless. Converts GEO-AUDIT-REPORT.md into a styled, client-re... | `geo-seo-claude/skills/geo-report-pdf/SKILL.md` |
| `geo-schema` | Schema.org structured data audit and generation optimized for AI discoverability — detect, validate, and generate JSON-LD markup | `geo-seo-claude/skills/geo-schema/SKILL.md` |
| `geo-technical` | Technical SEO audit with GEO-specific checks — crawlability, indexability, security, performance, SSR, and AI crawler access | `geo-seo-claude/skills/geo-technical/SKILL.md` |
| `geo-update` | Pull the latest GEO-SEO skill updates from the upstream repository. Compares installed files against the latest release, shows what chang... | `geo-seo-claude/skills/geo-update/SKILL.md` |

## marketingskills — Marketing skill catalog (SKILL.md format) (53 skills)

Source: [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) · commit `47035bbd89`

| Skill | Description | Path |
|---|---|---|
| `ab-testing` | When the user wants to plan, run, or read A/B tests, or asks a judgement call on one: is the result real, can we stop, which version won,... | `marketingskills/skills/ab-testing/SKILL.md` |
| `ad-creative` | When the user wants to write or judge ad creative, or asks which ad, hook, or angle to run or kill: headlines, primary text, and variatio... | `marketingskills/skills/ad-creative/SKILL.md` |
| `ads` | When the user wants to plan, run, or fix paid ads on Google, Meta, and LinkedIn, or asks a judgement call on them: are ads worth it, whic... | `marketingskills/skills/ads/SKILL.md` |
| `ai-seo` | When the user wants to get cited and recommended in AI answers (ChatGPT, Perplexity, AI Overviews), or asks why AI cites a competitor, wh... | `marketingskills/skills/ai-seo/SKILL.md` |
| `analytics` | When the user wants to set up or audit analytics, or asks whether a metric or number is calculated right, what to track, or how to name e... | `marketingskills/skills/analytics/SKILL.md` |
| `aso` | When the user wants to audit or optimize an App Store or Google Play listing, or asks which title, keywords, or screenshots to pick or wh... | `marketingskills/skills/aso/SKILL.md` |
| `attribution` | When the user wants to work out which marketing drives revenue, or asks whether a channel is really working, which numbers to trust, or h... | `marketingskills/skills/attribution/SKILL.md` |
| `churn-prevention` | When the user wants to reduce churn, or asks why customers cancel, whether to offer a discount or pause: cancellation flows, exit surveys... | `marketingskills/skills/churn-prevention/SKILL.md` |
| `co-marketing` | When the user wants co-marketing partners or joint campaigns, or asks whether a partner fits, a size mismatch matters, or how to split wo... | `marketingskills/skills/co-marketing/SKILL.md` |
| `cold-email` | When the user wants to write or run B2B cold outbound, or asks whether an opener, reason to reach out, or email works or why nobody repli... | `marketingskills/skills/cold-email/SKILL.md` |
| `community-marketing` | When the user wants to build or grow an online community, or asks whether a community is worth it, where to host it, or why members stay... | `marketingskills/skills/community-marketing/SKILL.md` |
| `competitor-profiling` | When the user wants to research competitors into dated profiles, or asks what a rival charges, claims, or is doing, or whether a conclusi... | `marketingskills/skills/competitor-profiling/SKILL.md` |
| `competitors` | When the user wants to create or audit comparison and alternative pages ('X vs Y', 'X alternative', 'best X alternatives'), or asks what... | `marketingskills/skills/competitors/SKILL.md` |
| `content-strategy` | When the user wants to plan content, or asks which topic or piece to prioritize, what to write about, or why posts bring no customers: to... | `marketingskills/skills/content-strategy/SKILL.md` |
| `conversion-tracking` | When the user wants to set up, audit, or fix conversion tracking to Google Ads, Meta, GA4, LinkedIn, and TikTok, or asks why conversions... | `marketingskills/skills/conversion-tracking/SKILL.md` |
| `copy-editing` | When the user wants to edit, tighten, proofread, or refresh existing copy, or asks whether to keep, cut, or change a line in it, without... | `marketingskills/skills/copy-editing/SKILL.md` |
| `copywriting` | When the user wants to write or rewrite page copy (homepage, landing, pricing, feature), or asks which headline, promise, or message to l... | `marketingskills/skills/copywriting/SKILL.md` |
| `cro` | When the user wants more conversions from a page or form, or asks why a page isn't converting, what to change first, or whether to add or... | `marketingskills/skills/cro/SKILL.md` |
| `customer-research` | When the user wants to run or synthesize customer research, or asks what customer quotes, reviews, or feedback really mean, what is safe... | `marketingskills/skills/customer-research/SKILL.md` |
| `directory-submissions` | When the user wants to list a product in startup, SaaS, AI, MCP, and review directories, or asks which directories are worth it or whethe... | `marketingskills/skills/directory-submissions/SKILL.md` |
| `emails` | When the user wants to create or improve automated email sequences, or asks what to send, when, or whether an email or flow is working: w... | `marketingskills/skills/emails/SKILL.md` |
| `events` | When the user wants to plan, run, sponsor, or speak at events, or asks whether an event or booth is worth the money: webinars, conference... | `marketingskills/skills/events/SKILL.md` |
| `free-tools` | When the user wants to plan or build a free tool as marketing, or asks whether a tool idea is worth building or which one to pick: calcul... | `marketingskills/skills/free-tools/SKILL.md` |
| `image` | When the user wants to create, generate, edit, or optimize marketing images, or asks which approach to take (generate, design, or photogr... | `marketingskills/skills/image/SKILL.md` |
| `influencer-marketing` | When the user wants creator, influencer, or ambassador partnerships, or asks which creators fit, what to pay, which rights to buy, or whe... | `marketingskills/skills/influencer-marketing/SKILL.md` |
| `launch` | When the user wants to plan a product or feature launch, or asks whether it's ready, when to announce, or how to get noticed: Product Hun... | `marketingskills/skills/launch/SKILL.md` |
| `lead-magnets` | When the user wants to plan or improve a lead magnet, or asks what to give away for emails or how much to ask in return (gating, form fie... | `marketingskills/skills/lead-magnets/SKILL.md` |
| `link-building` | When the user wants backlinks and mentions that lift rankings and AI citations, or asks how to get sites to link, whether a link tactic i... | `marketingskills/skills/link-building/SKILL.md` |
| `marketing-council` | When the user wants several expert takes on a marketing decision, or asks what a famous marketer would say about it: a simulated board (S... | `marketingskills/skills/marketing-council/SKILL.md` |
| `marketing-ideas` | When the user wants marketing ideas or growth tactics for a software product, or asks what to try to get attention or the next customers... | `marketingskills/skills/marketing-ideas/SKILL.md` |
| `marketing-loops` | When the user wants a recurring marketing job an AI agent runs on a cadence or trigger, or asks what a weekly or daily automated check sh... | `marketingskills/skills/marketing-loops/SKILL.md` |
| `marketing-plan` | When the user wants a full marketing or go-to-market plan for a client, an advised company, or their own product, or asks how to sequence... | `marketingskills/skills/marketing-plan/SKILL.md` |
| `marketing-psychology` | When the user wants to apply psychology to marketing, or asks why buyers behave or value things as they do, or whether a persuasion tacti... | `marketingskills/skills/marketing-psychology/SKILL.md` |
| `offers` | When the user wants to design or improve the offer itself, or asks why it isn't selling or how to add urgency honestly: value stacking, b... | `marketingskills/skills/offers/SKILL.md` |
| `onboarding` | When the user wants better onboarding and activation, or asks why new users don't stick or what the first session should do: first-run ex... | `marketingskills/skills/onboarding/SKILL.md` |
| `paywalls` | When the user wants to create or improve in-app paywalls and upgrade moments, or asks when or how hard to ask free users to pay (after th... | `marketingskills/skills/paywalls/SKILL.md` |
| `popups` | When the user wants to create or improve popups, modals, slide-ins, sticky bars, and banners, or asks whether one will help or annoy and... | `marketingskills/skills/popups/SKILL.md` |
| `pricing` | When the user wants to set pricing and packaging, or asks what to charge, whether to raise prices, or how to move existing customers: tie... | `marketingskills/skills/pricing/SKILL.md` |
| `product-marketing` | When the user wants to create or update the product marketing context doc (.agents/product-marketing.md), or asks what belongs in it or w... | `marketingskills/skills/product-marketing/SKILL.md` |
| `programmatic-seo` | When the user wants SEO pages at scale from templates and data, or asks whether a page set will rank or look thin: location, integration,... | `marketingskills/skills/programmatic-seo/SKILL.md` |
| `prospecting` | When the user wants to find and qualify prospects for outbound, or asks who to target first, which signal to prioritize, or where to spot... | `marketingskills/skills/prospecting/SKILL.md` |
| `public-relations` | When the user wants press and media coverage, or asks what to say to a reporter, whether a story is newsworthy, or how to handle a crisis... | `marketingskills/skills/public-relations/SKILL.md` |
| `referrals` | When the user wants referral and affiliate programs or word of mouth, or asks what to reward, how much to pay, or which loop to start wit... | `marketingskills/skills/referrals/SKILL.md` |
| `reverse-engineer-marketing` | When the user wants to know how another company grew and what to copy, or asks what a competitor did and when: a dated log of their moves... | `marketingskills/skills/reverse-engineer-marketing/SKILL.md` |
| `revops` | When the user wants to design revenue operations, or asks when a lead is ready for sales or why sales and marketing disagree on lead qual... | `marketingskills/skills/revops/SKILL.md` |
| `sales-enablement` | When the user wants sales collateral, or asks what to give a champion or rep, or how to answer an objection or make the case: decks, one-... | `marketingskills/skills/sales-enablement/SKILL.md` |
| `schema` | When the user wants to add, fix, or validate schema markup (JSON-LD), or asks which type fits a page or whether some markup is allowed: p... | `marketingskills/skills/schema/SKILL.md` |
| `seo-audit` | When the user wants to audit or diagnose SEO, or asks why traffic dropped, a page won't rank, or whether a setup like canonicals, hreflan... | `marketingskills/skills/seo-audit/SKILL.md` |
| `signup` | When the user wants better signup, registration, and trial start flows, or asks which fields or steps to cut or whether to require a card... | `marketingskills/skills/signup/SKILL.md` |
| `site-architecture` | When the user wants to plan or restructure a website, or asks which pages they need or where something belongs: hierarchy, navigation, UR... | `marketingskills/skills/site-architecture/SKILL.md` |
| `sms` | When the user wants SMS, MMS, or WhatsApp marketing, or asks whether texting is worth it or a message is allowed: abandoned cart, win-bac... | `marketingskills/skills/sms/SKILL.md` |
| `social` | When the user wants organic social content for LinkedIn, X, Instagram, TikTok, or Facebook, or asks what to post, which format to favor,... | `marketingskills/skills/social/SKILL.md` |
| `video` | When the user wants to create video with AI tools or code, or asks which approach to use (screen recording, AI avatar, generated, or temp... | `marketingskills/skills/video/SKILL.md` |

## open-seo-mcp-claude-skills — GSC/GA4 SEO skills and MCP workflows (8 skills)

Source: [Ryze-AI-Adgent/open-seo-mcp-claude-skills](https://github.com/Ryze-AI-Adgent/open-seo-mcp-claude-skills) · commit `27c5c4909c`

| Skill | Description | Path |
|---|---|---|
| `ai-visibility` | Measure real AI-engine visibility - traffic from ChatGPT, Perplexity, Claude, Gemini and which pages they cite - from actual GA4 referral... | `open-seo-mcp-claude-skills/skills/ai-visibility/SKILL.md` |
| `backlink-check` | Backlink profile for any domain - referring domains, authority, anchors, new/lost links, and a side-by-side vs a competitor. Use when ask... | `open-seo-mcp-claude-skills/skills/backlink-check/SKILL.md` |
| `competitor-gap` | Find keywords a competitor ranks for that the user's site doesn't - the content gap, prioritized by volume and winnability. Use when aske... | `open-seo-mcp-claude-skills/skills/competitor-gap/SKILL.md` |
| `content-brief` | SERP-driven content brief for a target keyword - what ranks, what to cover, headings, questions, internal links from your own data. Use w... | `open-seo-mcp-claude-skills/skills/content-brief/SKILL.md` |
| `keyword-research` | Keyword research from a seed topic - ideas, real Google volume/CPC, intent, difficulty, clustered into a plan. Use when asked to "find ke... | `open-seo-mcp-claude-skills/skills/keyword-research/SKILL.md` |
| `rank-tracking` | Rank tracking without a tracker subscription - position movers between any two periods from real Search Console data. Use when asked "how... | `open-seo-mcp-claude-skills/skills/rank-tracking/SKILL.md` |
| `seo-audit` | Full SEO audit of a site from its real Search Console + GA4 data - indexation health, CTR anomalies, decaying pages, striking-distance ke... | `open-seo-mcp-claude-skills/skills/seo-audit/SKILL.md` |
| `seo-vs-ads` | Find money leaking between search ads and SEO - queries you pay for while already ranking organically, and paid queries with no organic c... | `open-seo-mcp-claude-skills/skills/seo-vs-ads/SKILL.md` |
