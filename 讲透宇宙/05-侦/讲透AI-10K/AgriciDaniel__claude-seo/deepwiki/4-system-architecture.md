<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-seo · page 4 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/INSTALLATION.md](docs/INSTALLATION.md)
- [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)
- [requirements.txt](requirements.txt)
- [scripts/claude-seo](scripts/claude-seo)
- [scripts/runtime.py](scripts/runtime.py)
- [tests/test_manifest_consistency.py](tests/test_manifest_consistency.py)
- [tests/test_pyproject_metadata.py](tests/test_pyproject_metadata.py)
- [tests/test_runtime.py](tests/test_runtime.py)
- [tests/test_runtime_installers.py](tests/test_runtime_installers.py)

</details>



This document describes the internal architecture of the `claude-seo` system, including the orchestration layer, skill delegation model, subagent parallelization, and data flow patterns. For installation and configuration details, see [Getting Started](#2). For command-specific behavior, see [Command Reference](#3). For details on the skill and subagent models, see [Skill and Subagent Model](#4.1).

## Architectural Overview

The `claude-seo` system implements a **three-tier architecture** that separates user interaction, command orchestration, and specialized analysis:

```mermaid
graph TB
    subgraph "Tier 1: User Interface"
        CLI["Claude Code CLI<br/>/seo commands"]
    end
    
    subgraph "Tier 2: Orchestration"
        MainSkill["Main SEO Skill<br/>skills/seo/SKILL.md"]
        Router["Command Router"]
    end
    
    subgraph "Tier 3: Execution Layer"
        SubSkills["26 Sub-Skills<br/>skills/seo-*/"]
        Subagents["19 Subagents<br/>agents/seo-*.md"]
    end
    
    CLI --> MainSkill
    MainSkill --> Router
    Router --> SubSkills
    Router --> Subagents
    
    SubSkills --> Analysis["Specialized Analysis"]
    Subagents --> Parallel["Parallel Execution"]
```
**Tier 1 (User Interface)**: Users invoke commands through the Claude Code CLI using the `/seo` command prefix. All commands route through the main skill.

**Tier 2 (Orchestration)**: The main skill at `skills/seo/SKILL.md` receives commands, parses arguments, and dispatches to appropriate sub-skills or subagents. The orchestration layer handles business type detection, quality gate enforcement, and result aggregation.

**Tier 3 (Execution)**: Specialized sub-skills perform focused analysis (technical, content, schema, etc.), while subagents execute in parallel during comprehensive audits.

Sources: [AGENTS.md:56-59](), [docs/ARCHITECTURE.md:5-6]()

## File System Layout

The system distributes its components across the Claude Code skill and agent directories with a predictable naming convention. As of v2.2.4, the codebase includes 26 sub-skills and 19 sub-agents [AGENTS.md:58-59]().

```mermaid
graph TB
    subgraph "skills/"
        MainSkillDir["seo/<br/>Main orchestrator skill"]
        
        SubSkill1["seo-audit/<br/>Full site audit"]
        SubSkill2["seo-page/<br/>Single page analysis"]
        SubSkill3["seo-technical/<br/>Technical SEO"]
        SubSkill4["seo-content/<br/>E-E-A-T & content quality"]
        SubSkill5["seo-schema/<br/>Schema markup"]
        SubSkill6["seo-images/<br/>Image optimization"]
        SubSkill7["seo-geo/<br/>AI search optimization"]
        SubSkill8["seo-local/<br/>Local SEO"]
        SubSkill9["seo-maps/<br/>Maps intelligence"]
        SubSkill10["seo-ecommerce/<br/>E-commerce SEO"]
        SubSkill11["seo-google/<br/>Google APIs"]
        SubSkill12["seo-dataforseo/<br/>DataForSEO mirror"]
    end
    
    subgraph "agents/"
        Agent1["seo-technical.md<br/>Technical subagent"]
        Agent2["seo-content.md<br/>Content subagent"]
        Agent3["seo-schema.md<br/>Schema subagent"]
        Agent4["seo-performance.md<br/>Core Web Vitals"]
        Agent5["seo-visual.md<br/>Screenshots, mobile"]
        Agent6["seo-geo.md<br/>AI crawler access"]
        Agent7["seo-google.md<br/>GSC, PSI, CrUX, GA4"]
        Agent8["seo-dataforseo.md<br/>DataForSEO mirror"]
    end
    
    subgraph "scripts/"
        S1["url_safety.py<br/>SSRF protection"]
        S2["render_page.py<br/>Playwright renderer"]
        S3["content_quality.py<br/>QRG scoring"]
        S4["fetch_page.py<br/>HTTP/Playwright fetch"]
        S5["google_auth.py<br/>Google API auth"]
        S6["dataforseo_merchant.py<br/>DataForSEO API"]
    end
    
    MainSkillDir --> SubSkill1
    SubSkill1 --> Agent1
    SubSkill1 --> Agent2
    
    SubSkill3 --> S1
    SubSkill3 --> S2
    SubSkill4 --> S3
    SubSkill11 --> S5
    SubSkill12 --> S6
    
    Agent1 --> S4
    Agent2 --> S4
    Agent7 --> S5
    Agent8 --> S6
```

| Component | Path | Count | Purpose |
|-----------|------|-------|---------|
| Main Skill | `skills/seo/` | 1 | Command parsing, routing, business detection |
| Sub-skills | `skills/seo-*/` | 26 | Specialized domain analysis [docs/ARCHITECTURE.md:13-42]() |
| Sub-agents | `agents/` | 19 | Specialized workers with tool access [docs/ARCHITECTURE.md:44-63]() |
| Reference Files | `skills/*/references/` | 13+ | On-demand knowledge base files [docs/ARCHITECTURE.md:15]() |
| Core Scripts | `scripts/` | 60 | Python-based execution logic [AGENTS.md:59]() |

Sources: [AGENTS.md:58-59](), [docs/ARCHITECTURE.md:9-63](), [tests/test_manifest_consistency.py:23-38]()

## Command Routing and Dispatch

The main skill implements a command router that maps `/seo` subcommands to execution targets:

```mermaid
graph LR
    User["User Input:<br/>/seo <command> <args>"]
    
    subgraph "Main Skill: skills/seo/SKILL.md"
        Parser["Command Parser"]
        Router["Routing Logic"]
    end
    
    Parser --> Router
    
    User --> Parser
    
    Router -->|"audit"| Audit["seo-audit skill<br/>→ spawns 15+ subagents"]
    Router -->|"page"| Page["seo-page skill"]
    Router -->|"technical"| Tech["seo-technical skill"]
    Router -->|"content"| Content["seo-content skill"]
    Router -->|"local"| Local["seo-local skill"]
    Router -->|"maps"| Maps["seo-maps skill"]
    Router -->|"backlinks"| Back["seo-backlinks skill"]
    Router -->|"google"| Google["seo-google skill"]
    Router -->|"dataforseo"| DataForSEO["seo-dataforseo skill"]
```

### Command-to-Skill Mapping

| Command | Target Skill | Execution Pattern |
|---------|--------------|-------------------|
| `/seo audit` | `seo-audit/` | Parallel subagent delegation [AGENTS.md:65]() |
| `/seo page` | `seo-page/` | Deep single-page analysis [AGENTS.md:66]() |
| `/seo technical` | `seo-technical/` | Technical SEO audit (9 categories) [AGENTS.md:67]() |
| `/seo content` | `seo-content/` | E-E-A-T and content quality analysis [AGENTS.md:68]() |
| `/seo maps` | `seo-maps/` | Maps intelligence (geo-grid, GBP audit) [AGENTS.md:85]() |
| `/seo geo` | `seo-geo/` | AI Overviews / Generative Engine Optimization [AGENTS.md:73]() |
| `/seo google` | `seo-google/` | Google SEO APIs (GSC, PageSpeed, CrUX, Indexing, GA4) [AGENTS.md:87]() |
| `/seo dataforseo` | `seo-dataforseo/` | Live SEO data via DataForSEO (extension) [AGENTS.md:91]() |

The `/seo audit` command is the primary entry point for parallel execution, spawning multiple specialist agents simultaneously [AGENTS.md:65]().

Sources: [AGENTS.md:63-99](), [docs/ARCHITECTURE.md:107-165]()

## Business Type Detection

The orchestration layer identifies the business type from homepage signals to conditionally spawn relevant subagents and select appropriate SEO plan templates. For details, see [Business Type Detection](#4.2).

```mermaid
flowchart TD
    Start["/seo audit <url>"] --> FetchPage["Fetch & Render Homepage<br/>(fetch_page.py, render_page.py)"]
    FetchPage --> ExtractSignals["Extract Signals<br/>(parse_html.py, content_quality.py)"]
    
    ExtractSignals --> DetectType["Business Type Detection Logic"]
    
    DetectType -- "SaaS signals:<br/>/features, /pricing" --> SaaS["SaaS"]
    DetectType -- "Local signals:<br/>NAP, Map embed" --> Local["Local Business"]
    DetectType -- "E-commerce signals:<br/>Product schema, /cart" --> Ecommerce["E-commerce"]
    DetectType -- "Blog/News signals:<br/>Author, Date, Categories" --> Publisher["Publisher"]
    
    SaaS --> SpawnSaaS["Spawn: seo-technical, seo-content,<br/>seo-sxo, seo-geo"]
    Local --> SpawnLocal["Spawn: seo-local, seo-maps,<br/>seo-schema, seo-technical"]
    Ecommerce --> SpawnEcom["Spawn: seo-ecommerce, seo-schema,<br/>seo-performance, seo-technical"]
    Publisher --> SpawnPublisher["Spawn: seo-content, seo-schema,<br/>seo-geo, seo-technical"]
```

Sources: [docs/ARCHITECTURE.md:115-116](), [scripts/fetch_page.py](), [scripts/render_page.py](), [scripts/parse_html.py](), [scripts/content_quality.py]()

## Orchestration Workflow

The orchestration logic follows a strict hierarchy. The `seo` skill acts as the Directive layer, `seo-audit` as Orchestration, and the subagents as Execution.

1.  **Directive**: User issues command to `skills/seo/SKILL.md`.
2.  **Orchestration**: `seo-audit` analyzes the URL, detects the business type, and creates a task list.
3.  **Execution**: Specialized subagents (e.g., `agents/seo-technical.md`) run Python scripts like `scripts/render_page.py` or `scripts/fetch_page.py` [AGENTS.md:110]().
4.  **Aggregation**: Findings are collected into a unified prioritized action plan.

Sources: [docs/ARCHITECTURE.md:107-147](), [AGENTS.md:110]()

## Quality Control and Safety

The system architecture includes a mandatory safety and quality layer. For details, see [Quality Control System](#4.3).

*   **SSRF Protection**: The system uses hardened SSRF/DNS-rebinding safe fetchers via `scripts/url_safety.py` [scripts/runtime.py:53]() and `scripts/fetch_page.py` [scripts/runtime.py:43]().
*   **Validation Hooks**: The `hooks/hooks.json` file defines `PostToolUse` validation, ensuring that any file edits (like schema generation) adhere to strict standards via `hooks/validate-schema.py`.
*   **Portability**: The `scripts/portability_check.py` script ensures that `SKILL.md` frontmatter remains compatible across various agent harnesses [AGENTS.md:16-17]().

Sources: [scripts/runtime.py:43, 53](), [AGENTS.md:16-17]()

## Page Fetching and Rendering Pipeline

The system employs a robust pipeline for fetching and rendering web pages, adapting to different content types. For details, see [Page Fetching and Rendering Pipeline](#4.4).

```mermaid
graph TD
    InputURL["Input URL"] --> FetchPageScript["scripts/fetch_page.py"]
    
    FetchPageScript -- "Detects SPA?" --> IsSPA{Is SPA?}
    
    IsSPA -- "No (Static HTML)" --> RawHTTP["Raw HTTP Fetch<br/>(requests, urllib3)"]
    RawHTTP --> ContentExtraction["Content Extraction<br/>(trafilatura, htmldate)"]
    
    IsSPA -- "Yes (Dynamic JS)" --> RenderPageScript["scripts/render_page.py"]
    RenderPageScript --> PlaywrightBrowser["Playwright Headless Browser<br/>(Chromium)"]
    PlaywrightBrowser --> ContentExtraction
    
    ContentExtraction --> HTMLParsing["HTML Parsing<br/>(beautifulsoup4, lxml)"]
    HTMLParsing --> Output["_json_summary Output Contract<br/>(Content, Metadata, Screenshots)"]
```
The `scripts/fetch_page.py` module acts as the primary entry point, deciding whether to perform a raw HTTP fetch or delegate to `scripts/render_page.py` for JavaScript-rendered pages. `trafilatura` and `htmldate` are used for robust content and publication date extraction [requirements.txt:12-14]().

Sources: [scripts/fetch_page.py](), [scripts/render_page.py](), [requirements.txt:12-14]()

## Security Model

The `claude-seo` system incorporates several layers of security to protect against common web vulnerabilities and ensure safe operation. For details, see [Security Model](#4.5).

*   **SSRF and DNS-rebinding defenses**: Implemented in `scripts/url_safety.py` to prevent the agent from accessing internal network resources or spoofing DNS resolutions.
*   **Playwright Guarded Contexts**: Playwright browser instances are run in isolated contexts to prevent cross-site scripting or other browser-based attacks.
*   **`CLAUDE_SEO_LOCAL_TARGETS` allowlist**: An environment variable that explicitly permits access to specified local URLs, preventing unintended local file access.
*   **Untrusted Content Handling**: All external content is treated as untrusted and processed with sanitization and validation steps.
*   **Secret Scanning**: Integrated into CI/CD pipelines to prevent accidental exposure of API keys or credentials.

Sources: [scripts/url_safety.py](), [scripts/runtime.py:103-106]()

## Detailed Sub-Architecture Pages

- [Skill and Subagent Model](#4.1) — The sub-agents and sub-skills architecture, 3-layer hierarchy, parallel processing, persistence contracts, turn budgets, and the SKILL.md frontmatter contract.
- [Business Type Detection](#4.2) — How business type (SaaS, Local, Ecommerce, Publisher, Agency) is inferred from homepage signals and used to conditionally spawn subagents and select seo-plan templates.
- [Quality Control System](#4.3) — Quality gates, validation hooks, manifest consistency tests, portability linting, and canonical-fact tests.
- [Page Fetching and Rendering Pipeline](#4.4) — fetch_page.py and render_page.py: raw HTTP vs Playwright rendering, SPA detection, the _json_summary output contract, content extraction (trafilatura/htmldate), screenshots and HTML parsing helpers.
- [Security Model](#4.5) — SSRF and DNS-rebinding defenses in url_safety.py, Playwright guarded contexts, CLAUDE_SEO_LOCAL_TARGETS allowlist, untrusted-content handling, secret scanning, and release signing.

---

