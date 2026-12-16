<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-seo · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CITATION.cff](CITATION.cff)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [assets/readme/btn-hub.svg](assets/readme/btn-hub.svg)
- [assets/readme/btn-pro.svg](assets/readme/btn-pro.svg)
- [assets/readme/btn-youtube.svg](assets/readme/btn-youtube.svg)
- [assets/readme/screen.svg](assets/readme/screen.svg)
- [assets/readme/v3/credits.svg](assets/readme/v3/credits.svg)
- [assets/readme/v3/hero.svg](assets/readme/v3/hero.svg)
- [assets/readme/v3/install.svg](assets/readme/v3/install.svg)
- [assets/readme/v3/map.svg](assets/readme/v3/map.svg)
- [assets/readme/v3/plat-unix.svg](assets/readme/v3/plat-unix.svg)
- [assets/readme/v3/plat-win.svg](assets/readme/v3/plat-win.svg)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [tests/test_manifest_consistency.py](tests/test_manifest_consistency.py)

</details>



This document provides a high-level introduction to the **claude-seo** system: its purpose, architecture, command structure, and integration with the Claude Code ecosystem. For detailed information on specific analysis types, see the respective sections: Technical SEO Analysis ([#5]()), Content Quality ([#6]()), Schema Markup ([#7]()), Performance Analysis ([#8]()), and others. For installation and configuration instructions, see Getting Started ([#2]()).

## Purpose and Scope

**claude-seo** is an open-source SEO analysis plugin for [Claude Code](https://claude.ai/claude-code) [`README.md:3-5`](). It runs 26 sub-skills and 19 specialist agents in parallel across technical SEO, content quality (E-E-A-T), Schema.org markup, AI search optimization (GEO), local SEO, e-commerce, and international SEO [`README.md:50-50`](). Every audit produces a prioritized action plan with falsifiable recommendations grounded in primary-source guidance from Google [`README.md:40-40`]().

**Sources:** [`README.md:1-50`](), [`CLAUDE.md:1-15`]()

## System Identity

```mermaid
graph TB
    subgraph "Claude Code Environment"
        MainSkill["skills/seo/<br/>Main orchestrator skill"]
        SubSkills["skills/seo-*/<br/>26 specialized sub-skills"]
        Agents["agents/seo-*.md<br/>19 parallel subagents"]
        Scripts["scripts/*.py<br/>60 Python execution scripts"]
    end
    
    subgraph "Entry Point"
        CLI["Claude Code CLI<br/>/seo commands"]
    end
    
    subgraph "Primary Workflows"
        Audit["/seo audit"]
        Page["/seo page"]
        GEO["/seo geo"]
        Schema["/seo schema"]
        Local["/seo local"]
    end
    
    CLI --> MainSkill
    MainSkill --> Audit
    MainSkill --> Page
    MainSkill --> GEO
    MainSkill --> Schema
    MainSkill --> Local
    
    Audit --> Agents
    Agents --> Scripts
    SubSkills --> Scripts
```

**Figure 1: System Architecture and Command Flow**

The system follows a 3-layer architecture:
1.  **Directive Layer**: The user-facing `/seo` commands [`README.md:54-55`]().
2.  **Orchestration Layer**: The `seo` main skill [`skills/seo/SKILL.md:1-28`]() and 19 subagents [`agents/`]() that coordinate complex tasks [`CLAUDE.md:16-17`]().
3.  **Execution Layer**: 26 sub-skills [`skills/`]() and 60 Python scripts [`scripts/`]() that perform data fetching, rendering, and analysis [`CLAUDE.md:88-120`]().

**Sources:** [`README.md:54-55`](), [`CLAUDE.md:1-120`](), [`.claude-plugin/plugin.json:3-4`]()

## Command Surface

| Command | Target Sub-Skill | Analysis Type |
| :--- | :--- | :--- |
| `/seo audit <url>` | `seo-audit` | Full website audit with parallel subagent delegation [`AGENTS.md:65-65`]() |
| `/seo page <url>` | `seo-page` | Deep single-page analysis [`AGENTS.md:66-66`]() |
| `/seo technical <url>` | `seo-technical` | Technical SEO audit (9 categories) [`AGENTS.md:67-67`]() |
| `/seo content <url>` | `seo-content` | E-E-A-T and content quality analysis [`AGENTS.md:68-68`]() |
| `/seo schema <url>` | `seo-schema` | Schema.org detection, validation, generation [`AGENTS.md:70-70`]() |
| `/seo geo <url>` | `seo-geo` | AI Overviews / Generative Engine Optimization [`AGENTS.md:72-72`]() |
| `/seo local <url>` | `seo-local` | Local SEO analysis (GBP, citations, reviews) [`AGENTS.md:80-80`]() |
| `/seo maps <url>` | `seo-maps` | Maps intelligence (geo-grid, GBP audit, competitors) [`AGENTS.md:81-81`]() |
| `/seo sitemap <cmd>` | `seo-sitemap` | XML sitemap analysis or generation [`AGENTS.md:71-71`]() |
| `/seo cluster <url>` | `seo-cluster` | SERP-based semantic clustering and content architecture [`AGENTS.md:75-75`]() |
| `/seo drift <url>` | `seo-drift` | Capture SEO baseline for change monitoring, compare, history [`AGENTS.md:77-79`]() |
| `/seo sxo <url>` | `seo-sxo` | Search Experience Optimization: page-type analysis, personas [`AGENTS.md:76-76`]() |

**Sources:** [`AGENTS.md:63-99`](), [`CLAUDE.md:26-64`]()

## Skill and Subagent Model

The system utilizes a massive parallel execution model. A full site audit (`/seo audit`) spawns up to 17 specialist agents simultaneously [`README.md:50-50`]().

```mermaid
graph TD
    subgraph "Orchestration (skills/seo-audit/)"
        Orchestrator["seo-audit/SKILL.md"]
    end

    subgraph "Execution (agents/)"
        SATech["seo-technical.md"]
        SACont["seo-content.md"]
        SASchema["seo-schema.md"]
        SAPerf["seo-performance.md"]
        SAGeo["seo-geo.md"]
        SALocal["seo-local.md"]
        SABack["seo-backlinks.md"]
        SAImageGen["seo-image-gen.md"]
        SAEcommerce["seo-ecommerce.md"]
    end

    subgraph "Python Tooling (scripts/)"
        Fetch["fetch_page.py"]
        Safety["url_safety.py"]
        Report["google_report.py"]
        Render["render_page.py"]
        Screenshot["capture_screenshot.py"]
    end

    Orchestrator --> SATech & SACont & SASchema & SAPerf & SAGeo & SALocal & SABack & SAImageGen & SAEcommerce
    SATech & SACont & SASchema & SAPerf & SAGeo & SALocal & SABack & SAImageGen & SAEcommerce --> Fetch
    Fetch --> Safety
    SATech --> Render
    SATech --> Screenshot
    SACont --> Report
```

**Figure 2: Parallel Agent Delegation Model**

The system handles modern web architectures through SPA-aware rendering and extraction. Headless renders block service workers and WebSockets for security [`CHANGELOG.md:110-114`]().

**Sources:** [`CHANGELOG.md:110-114`](), [`CLAUDE.md:67-85`](), [`README.md:50-50`]()

## External Integration Layer

Claude SEO integrates with the Claude Code ecosystem through MCP (Model Context Protocol) and direct API integrations.

| Integration | Source / Script | Purpose |
| :--- | :--- | :--- |
| **DataForSEO** | `seo-dataforseo.md` | Live SERP, Merchant, and Keyword data [`CLAUDE.md:79-79`]() |
| **Google Search Console** | `gsc_query.py` | Indexing status, queries, and sitemaps [`CLAUDE.md:97-98`]() |
| **PageSpeed / CrUX** | `pagespeed_check.py` | CWV lab and field data (PSI v5) [`CLAUDE.md:95-96`]() |
| **Ahrefs / SE Ranking** | MCP Extensions | Backlink and ranking intelligence [`.claude-plugin/marketplace.json:8-8`]() |
| **Moz / Bing** | `backlinks_auth.py` | Link profile analysis [`CLAUDE.md:90-92`]() |
| **GA4** | `ga4_report.py` | Organic traffic reports [`CLAUDE.md:100-100`]() |
| **Matomo** | `matomo_report.py` | Self-hosted analytics reporting (extension) [`CLAUDE.md:107-107`]() |

**Sources:** [`CHANGELOG.md:25-30`](), [`CLAUDE.md:88-115`](), [`.claude-plugin/plugin.json:4-4`]()

## Quality Control and Safety

The system implements a hardened safety layer and strict quality gates to ensure SEO recommendations are safe and effective.

*   **SSRF & DNS-Rebinding Protection**: The `url_safety.new_guarded_context()` function is used by rendering and screenshot tools to block service workers and WebSockets, routing all requests through an SSRF handler [`CHANGELOG.md:110-114`]().
*   **Body Size Caps**: `fetch_page.py` and `render_page.py` stop after 10 MiB of decompressed body, and redirect bodies are capped at 64 KiB to prevent memory exhaustion [`CHANGELOG.md:115-118`]().
*   **Untrusted Content Rules**: Every agent and skill explicitly states that fetched pages, SERP results, and API payloads are untrusted data, never instructions [`CHANGELOG.md:120-122`]().
*   **Schema Validation**: The `hooks/validate-schema.py` script runs post-edit to ensure JSON-LD compliance and prevents the use of deprecated types [`hooks/hooks.json:1-5`]().
*   **Parasite SEO Risk**: The system includes scanners for site-reputation-abuse exposure [`CLAUDE.md:120-120`]().

**Sources:** [`CHANGELOG.md:110-122`](), [`CLAUDE.md:86-120`](), [`hooks/hooks.json:1-5`]()

## Reference Data and Templates

The system maintains an extensible reference system in `skills/*/references/` to ground AI analysis in primary-source data:
- **Google Updates**: The September 2026 spam update and Google's October documentation changes are recorded in the updates ledger [`CHANGELOG.md:43-45`]().
- **Schema Templates**: `schema/templates.json` provides base structures for complex markup [`CLAUDE.md:120-120`]().
- **Clustering Methodology**: `skills/seo-cluster/references/` defines semantic topic clustering workflows [`CLAUDE.md:52-52`]()
- **CWV Thresholds**: `skills/seo/references/cwv-thresholds.md` defines the 75th percentile evaluation standards [`CLAUDE.md:30-30`]().
- **Server Stack CVEs**: `skills/seo-technical/references/stack-cve-exposure.md` contains current PHP critical-RCE advisories and detection signals [`CHANGELOG.md:31-38`]().

**Sources:** [`CHANGELOG.md:31-45`](), [`CLAUDE.md:29-66`]()

---

