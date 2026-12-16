<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-seo · page 15 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CITATION.cff](CITATION.cff)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [scripts/url_safety.py](scripts/url_safety.py)
- [skills/seo-content/SKILL.md](skills/seo-content/SKILL.md)
- [skills/seo-geo/SKILL.md](skills/seo-geo/SKILL.md)
- [skills/seo-local/SKILL.md](skills/seo-local/SKILL.md)
- [skills/seo-technical/SKILL.md](skills/seo-technical/SKILL.md)
- [tests/test_url_safety.py](tests/test_url_safety.py)

</details>



This glossary defines the technical terms, SEO domain concepts, and architectural jargon used within the **Claude SEO** codebase. It is intended to help onboarding engineers navigate the 3-layer agent system and understand the specific implementation details of the 26 sub-skills.

## System Architecture Terms

### 3-Layer Architecture
The structural design pattern used by Claude SEO to separate concerns between user intent, task management, and tool execution.
*   **Directive Layer:** The top-level user prompt or command (e.g., `/seo audit`).
*   **Orchestration Layer:** The `seo` skill that interprets the command and delegates to subagents. [skills/seo/SKILL.md:1-28]()
*   **Execution Layer:** The individual scripts (Python) and sub-skills that perform the actual data fetching and analysis.
*   **Code Pointers:** [CLAUDE.md:5-15](), [skills/seo/SKILL.md:1-28]().

### Sub-Skill
A modular unit of functionality defined by a `SKILL.md` file. There are 26 sub-skills in the system, including core SEO functions and extension mirrors. [CLAUDE.md:7-8]()
*   **Code Pointers:** [CLAUDE.md:26-70](), [.claude-plugin/plugin.json:4-4]().

### Subagent
A specialized agent persona defined in `agents/*.md`. These agents are spawned by the orchestrator to handle specific domains (e.g., `seo-technical`, `seo-content`). In a full audit, up to 17 subagents may run in parallel. [README.md:50]()
*   **Code Pointers:** [CLAUDE.md:71-90](), [README.md:20-21](), [README.md:78-98]().

### Quality Gate
Automated validation checks enforced by the system to ensure recommendations are high-quality and data-backed. This includes the `hooks/validate-schema.py` validator and content minimums. [hooks/hooks.json:1-5]()
*   **Code Pointers:** [CLAUDE.md:91-93](), [skills/seo-content/SKILL.md:67-78](), [hooks/hooks.json:1-5]().

### DNS Pinning
A security technique used in `scripts/url_safety.py` to prevent **DNS Rebinding** attacks. The system resolves a hostname once, validates the IP, and then forces the HTTP client to use that specific IP for the duration of the request. [scripts/url_safety.py:27-32]()
*   **Code Pointers:** [scripts/url_safety.py:27-32](), [CHANGELOG.md:113-114]().

### Natural Language to Code Entity Mapping (Architecture)

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        A["/seo audit"] -- "Triggers" --> B["Orchestrator"]
        C["'Check my E-E-A-T'"] -- "Routes to" --> D["Content Agent"]
    end

    subgraph "Code-Entity-Space"
        B --> B1["skills/seo/SKILL.md"]
        B1 -- "Spawns" --> B2["agents/seo-technical.md"]
        B1 -- "Spawns" --> B3["agents/seo-content.md"]
        
        D --> D1["skills/seo-content/SKILL.md"]
        D1 -- "Calls" --> D2["scripts/fetch_page.py"]
        D2 -- "Secures via" --> D3["scripts/url_safety.py"]
    end
```
**Sources:** [CLAUDE.md:16-116](), [README.md:131-135](), [scripts/url_safety.py:1-67]().

---

## SEO Domain Terms

### E-E-A-T
**Experience, Expertise, Authoritativeness, and Trustworthiness.** A framework from Google's Quality Rater Guidelines (QRG) used to evaluate content quality.
*   **Implementation:** Evaluated by the `seo-content` agent using the "Who/How/Why" heuristic. [skills/seo-content/SKILL.md:18-35]()
*   **Code Pointers:** [skills/seo-content/SKILL.md:16-64](), [CLAUDE.md:73-73]().

### GEO (Generative Engine Optimization)
The practice of optimizing content for AI-powered search engines like ChatGPT, Perplexity, and Google AI Overviews.
*   **Implementation:** Focuses on "Citability Score" (25% weight) and "Passage-level optimization" (130-170 words). [skills/seo-geo/SKILL.md:70-75]()
*   **Code Pointers:** [skills/seo-geo/SKILL.md:1-20](), [CLAUDE.md:78-78]().

### Core Web Vitals (CWV)
A set of three metrics that measure the user experience of a page: **LCP** (Largest Contentful Paint), **INP** (Interaction to Next Paint), and **CLS** (Cumulative Layout Shift).
*   **Note:** INP replaced FID in March 2024.
*   **Code Pointers:** [skills/seo-technical/SKILL.md:101-108](), [CLAUDE.md:76-76]().

### SoLV (Share of Local Voice)
A metric used in local SEO, particularly by the `seo-maps` skill, to assess a business's visibility and ranking within a specific geographic area compared to competitors. It often involves geo-grid rank tracking.
*   **Code Pointers:** [skills/seo-maps/SKILL.md:1-10](), [CLAUDE.md:80-80]().

### UCP (Universal Commerce Protocol)
A concept related to e-commerce SEO, likely referring to a standardized approach or set of best practices for product data, schema, and overall e-commerce site structure to ensure broad compatibility and optimal performance across various platforms and search engines.
*   **Code Pointers:** [skills/seo-ecommerce/SKILL.md:1-10](), [CLAUDE.md:64-64]().

### SSRF (Server-Side Request Forgery)
A vulnerability where an attacker forces the server to make requests to internal resources. Claude SEO mitigates this via a "Hardened Safety Layer" in `url_safety.py`. [scripts/url_safety.py:1-6]()
*   **Code Pointers:** [scripts/url_safety.py:119-143](), [CHANGELOG.md:113-114]().

### SPA (Single Page Application)
Websites built with frameworks like React or Vue that render content in the browser via JavaScript.
*   **Implementation:** Handled by `scripts/render_page.py` using Playwright to ensure content is visible to the audit agents.
*   **Code Pointers:** [scripts/render_page.py:1-30](), [CHANGELOG.md:110-114]().

### Semantic Topic Clustering
Grouping keywords by actual Google SERP overlap (shared top-10 results) rather than text similarity to design hub-and-spoke content architectures. [skills/seo-cluster/SKILL.md:23-26]()
*   **Implementation:** Managed by the `seo-cluster` skill and `skills/seo-cluster/templates/cluster-map.html` visualization.
*   **Code Pointers:** [skills/seo-cluster/SKILL.md:1-19](), [CLAUDE.md:50-53]().

### Capability Tiers
A classification system for Claude Code skills, indicating their level of complexity, integration, and access to system resources. Claude SEO is a Tier 4 skill, signifying comprehensive analysis across all industries. [CLAUDE.md:5-6]()
*   **Code Pointers:** [CLAUDE.md:5-6]().

### Natural Language to Code Entity Mapping (SEO Concepts)

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        A["E-E-A-T Evaluation"] -- "Implemented by" --> B["Content Quality Analysis"]
        C["AI Search Visibility"] -- "Optimized via" --> D["GEO Optimization"]
        E["Page Performance"] -- "Measured by" --> F["Core Web Vitals"]
    end

    subgraph "Code-Entity-Space"
        B --> B1["skills/seo-content/SKILL.md"]
        B1 -- "Uses Heuristic" --> B2["'Who/How/Why' Test"]
        B1 -- "References" --> B3["skills/seo/references/eeat-framework.md"]

        D --> D1["skills/seo-geo/SKILL.md"]
        D1 -- "Checks" --> D2["Citability Score"]
        D1 -- "Analyzes" --> D3["AI Crawler Access (robots.txt)"]

        F --> F1["scripts/pagespeed_check.py"]
        F1 -- "Fetches Data" --> F2["Google PageSpeed Insights API"]
        F1 -- "Fetches Data" --> F3["CrUX API"]
    end
```
**Sources:** [skills/seo-content/SKILL.md:16-64](), [skills/seo-geo/SKILL.md:1-20](), [scripts/pagespeed_check.py:1-50](), [CLAUDE.md:73-78]().

---

## API & Integration Terminology

### MCP (Model Context Protocol)
A protocol used to extend Claude's capabilities with external data sources. Claude SEO supports 9+ optional MCP extensions for live SEO data. [README.md:62-63]()
*   **Supported Servers:** DataForSEO, Ahrefs, SE Ranking, Bing Webmaster, Unlighthouse, Matomo, etc. [CLAUDE.md:61-64](), [.claude-plugin/marketplace.json:10-59]()
*   **Code Pointers:** [.claude-plugin/plugin.json:4-4](), [CLAUDE.md:61-64]().

### GSC (Google Search Console)
A Google service that provides data on how a site is performing in search.
*   **Implementation:** Managed via `scripts/gsc_query.py` and `scripts/gsc_inspect.py`. [CLAUDE.md:97-98]()
*   **Code Pointers:** [scripts/google_auth.py:29-34](), [scripts/gsc_query.py:1-20]().

### CrUX (Chrome User Experience Report)
A dataset of real-user experience data for millions of websites.
*   **Implementation:** Queried via `scripts/crux_history.py` to get 25-week performance trends. [CLAUDE.md:96-96]()
*   **Code Pointers:** [scripts/google_auth.py:54-61](), [scripts/crux_history.py:1-15]().

### IndexNow
An open protocol that allows website owners to instantly notify search engines (Bing, Yandex) about recent content changes.
*   **Implementation:** Triggered via `scripts/indexing_notify.py` (for Google) or Bing extensions.
*   **Code Pointers:** [skills/seo-technical/SKILL.md:131-135](), [CLAUDE.md:99-99]().

### Technical Data Flow (API Integration)

```mermaid
graph LR
    subgraph "Claude-SEO-System"
        S1["scripts/google_auth.py"] -- "Provides Token" --> S2["scripts/gsc_query.py"]
        S1 -- "Provides API Key" --> S3["scripts/pagespeed_check.py"]
    end

    subgraph "External-Google-APIs"
        S2 -- "OAuth2" --> G1["Search Console API"]
        S3 -- "API Key" --> G2["PSI v5 API"]
        S3 -- "API Key" --> G3["CrUX API"]
    end

    subgraph "Validation-&-Output"
        G1 & G2 & G3 --> O1["scripts/google_report.py"]
        O1 --> O2["PDF / HTML Report"]
    end
```
**Sources:** [scripts/google_auth.py:28-61](), [CLAUDE.md:85-110](), [CHANGELOG.md:21-30](), [skills/seo-audit/SKILL.md:58-58]().