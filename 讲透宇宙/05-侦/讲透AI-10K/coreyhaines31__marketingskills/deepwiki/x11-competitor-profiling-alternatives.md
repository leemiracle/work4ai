<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Competitor Profiling & Alternatives · fetched 2026-11-19 -->

# Competitor Profiling & Alternatives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/competitor-profiling/SKILL.md](skills/competitor-profiling/SKILL.md)
- [skills/competitor-profiling/references/templates.md](skills/competitor-profiling/references/templates.md)
- [skills/competitor-profiling/references/tool-reference.md](skills/competitor-profiling/references/tool-reference.md)
- [skills/marketing-ideas/SKILL.md](skills/marketing-ideas/SKILL.md)
- [skills/social/SKILL.md](skills/social/SKILL.md)
- [skills/social/references/listening-sources-template.md](skills/social/references/listening-sources-template.md)
- [skills/social/references/listening.md](skills/social/references/listening.md)

</details>



The `competitor-profiling` skill (v2.1.5) is a specialized knowledge module designed for deep-dive research and competitive intelligence [skills/competitor-profiling/SKILL.md:2-5](). It automates the process of researching competitors by combining live website scraping (via Firecrawl) with quantitative SEO and market data (via DataForSEO).

The skill transforms raw competitor URLs into structured, comparable dossiers that inform product positioning, pricing strategy, and sales enablement.

## Purpose and Scope

The primary goal is to provide a factual, data-driven foundation for competitive strategy [skills/competitor-profiling/SKILL.md:10-10]().

*   **In-Scope**: Automated site mapping, feature extraction, pricing analysis, SEO authority metrics, keyword overlap, and customer sentiment from review sites [skills/competitor-profiling/SKILL.md:102-200]().
*   **Out-of-Scope**: Public-facing comparison pages (handled by `competitors` skill) and internal sales battle cards (handled by `sales-enablement` skill) [skills/competitor-profiling/SKILL.md:3-3]().

## System Architecture and Data Flow

The skill follows a three-phase execution model: Discovery, Data Acquisition, and Synthesis.

### Research Pipeline
The research process is tiered based on the requested depth level: **Quick Scan** (speed-optimized) vs. **Deep Profile** (comprehensive) [skills/competitor-profiling/SKILL.md:21-21]().

1.  **Phase 1: Discovery**: Uses `firecrawl_map` to identify high-value URLs like `/pricing`, `/features`, and `/changelog` [skills/competitor-profiling/references/tool-reference.md:15-19]().
2.  **Phase 2: Acquisition**: Parallel execution of site scraping and SEO API calls [skills/competitor-profiling/references/tool-reference.md:121-167]().
3.  **Phase 3: Synthesis**: Mapping raw data to structured templates [skills/competitor-profiling/references/templates.md:1-3]().

### Technical Data Flow
The following diagram illustrates how natural language requests translate into MCP tool calls and structured file outputs.

**Data Flow: URL to Profile**
```mermaid
graph TD
    User["User Request (URLs)"] --> Agent["AI Agent (competitor-profiling)"]
    Agent --> ContextCheck["Read .agents/product-marketing.md"]
    
    subgraph Discovery ["Phase 1: Site Mapping"]
        Agent --> FC_Map["firecrawl_map (Discover URLs)"]
    end

    subgraph Acquisition ["Phase 2: Data Acquisition"]
        FC_Map --> FC_Scrape["firecrawl_scrape (Home, Pricing, Features, About)"]
        FC_Map --> DFS_DomainRank["dataforseo_labs_google_domain_rank_overview"]
        FC_Map --> DFS_Backlinks["backlinks_summary"]
        FC_Map --> DFS_Keywords["dataforseo_labs_google_ranked_keywords"]
        FC_Map --> DFS_Tech["domain_analytics_technologies_domain_technologies"]
    end

    subgraph Storage ["File Persistence"]
        FC_Scrape --> RawMD["competitor-profiles/raw/<slug>/<date>/scrapes/*.md"]
        DFS_DomainRank --> RawJSON_SEO["competitor-profiles/raw/<slug>/<date>/seo/*.json"]
        DFS_Backlinks --> RawJSON_SEO
        DFS_Keywords --> RawJSON_SEO
        DFS_Tech --> RawJSON_SEO
    end

    subgraph Synthesis ["Phase 3: Profile Generation"]
        RawMD --> FinalProfile["competitor-profiles/<competitor-slug>.md"]
        RawJSON_SEO --> FinalProfile
        FinalProfile --> Summary["competitor-profiles/_summary.md (Comparison Table)"]
    end
```
Sources: [skills/competitor-profiling/SKILL.md:44-98](), [skills/competitor-profiling/references/tool-reference.md:119-167]()

## Implementation Details

### Directory Structure and Persistence
To ensure auditability and reduce API costs, the skill enforces a strict directory layout for raw data [skills/competitor-profiling/SKILL.md:44-47]().

| Path | Description |
|:---|:---|
| `competitor-profiles/raw/<slug>/<date>/scrapes/` | Markdown files from Firecrawl [skills/competitor-profiling/SKILL.md:55-55]() |
| `competitor-profiles/raw/<slug>/<date>/seo/` | JSON responses from DataForSEO [skills/competitor-profiling/SKILL.md:56-56]() |
| `competitor-profiles/raw/<slug>/<date>/reviews/` | Scraped review data (G2, Capterra) [skills/competitor-profiling/SKILL.md:57-57]() |
| `competitor-profiles/<competitor-slug>.md` | The final synthesized markdown profile [skills/competitor-profiling/SKILL.md:58-58]() |
| `competitor-profiles/_summary.md` | Cross-competitor summary [skills/competitor-profiling/SKILL.md:59-59]() |

### Tool Integration (MCP)
The skill utilizes specific Model Context Protocol (MCP) tools to gather intelligence. The `competitor-profiling` skill supports two data source stacks: a **Primary** stack using Firecrawl and DataForSEO, and an **Alternative** stack using WebFetch and other available SEO tools if the primary ones are unavailable [skills/competitor-profiling/SKILL.md:31-36]().

**Code Entity Mapping: Skill to MCP Tools**
```mermaid
graph LR
    subgraph SkillEntities ["Skill Logic (SKILL.md)"]
        direction TB
        S1["Site Mapping"]
        S2["Content Extraction"]
        S3["Domain Authority Scoring"]
        S4["Keyword Research"]
        S5["Technology Detection"]
        S6["Web Search (Reviews)"]
    end

    subgraph MCPTools ["MCP Tool Calls"]
        direction TB
        T1["firecrawl_map"]
        T2["firecrawl_scrape"]
        T3["backlinks_summary"]
        T4["dataforseo_labs_google_ranked_keywords"]
        T5["domain_analytics_technologies_domain_technologies"]
        T6["firecrawl_search"]
        T7["WebFetch (Alternative Scraper)"]
    end

    S1 --> T1
    S2 --> T2
    S2 --> T7
    S3 --> T3
    S4 --> T4
    S5 --> T5
    S6 --> T6
```
Sources: [skills/competitor-profiling/references/tool-reference.md:13-117](), [skills/competitor-profiling/SKILL.md:31-36]()

### Core Components

#### 1. Site Scraping (Firecrawl or WebFetch)
*   **Map**: Uses `firecrawl_map` to discover the competitor's site structure and identify key pages like homepage, pricing, features, about, blog, customers, integrations, and changelog [skills/competitor-profiling/SKILL.md:108-125]().
*   **Scrape**: Uses `firecrawl_scrape` to extract content from individual pages as clean markdown. It can also extract structured data using a defined schema [skills/competitor-profiling/references/tool-reference.md:21-31]().
*   **Search**: Uses `firecrawl_search` to find review pages, press coverage, or mentions not on the competitor's own site [skills/competitor-profiling/references/tool-reference.md:33-39]().
*   **Alternative Stack**: If Firecrawl is unavailable, `WebFetch` is used for scraping, probing common page paths manually [skills/competitor-profiling/SKILL.md:104-107]().

#### 2. SEO Intelligence (DataForSEO)
*   **Domain-Level Intelligence**: Tools like `backlinks_summary`, `dataforseo_labs_google_domain_rank_overview`, and `dataforseo_labs_google_ranked_keywords` provide insights into domain authority, estimated organic traffic, and top-ranking keywords [skills/competitor-profiling/references/tool-reference.md:49-71]().
*   **Competitive Analysis**: `dataforseo_labs_google_competitors_domain` identifies closest organic competitors, and `dataforseo_labs_google_domain_intersection` finds keywords where two domains both rank [skills/competitor-profiling/references/tool-reference.md:77-90]().
*   **Technology Detection**: `domain_analytics_technologies_domain_technologies` detects the technology stack used by a domain [skills/competitor-profiling/references/tool-reference.md:98-102]().

#### 3. Structured Output Templates
The skill utilizes predefined templates in `references/templates.md` to ensure consistency:
*   **Quick Scan Template**: An abbreviated profile focusing on key facts like tagline, target audience, pricing, and basic SEO metrics [skills/competitor-profiling/references/templates.md:18-53]().
*   **Summary Comparison Table**: A side-by-side matrix for comparing multiple competitors across various dimensions, used for the `_summary.md` file [skills/competitor-profiling/references/templates.md:61-83]().
*   **Positioning Map**: A visual representation (text-based) of where competitors sit along two key dimensions, helping identify market whitespace [skills/competitor-profiling/references/templates.md:99-122]().
*   **Competitive SWOT**: A per-competitor analysis of Strengths, Weaknesses, Opportunities, and Threats relative to the user's product [skills/competitor-profiling/references/templates.md:128-148]().
*   **Profile Update Changelog**: Appended to profiles to track changes over time [skills/competitor-profiling/references/templates.md:158-167]().

## Skill Relationships

*   **Input Dependency**: Requires `.agents/product-marketing.md` (or legacy `product-marketing-context.md`) to avoid redundant questions about the user's own product [skills/competitor-profiling/SKILL.md:14-15]().
*   **Downstream: `competitors` skill**: The `competitors` skill uses the generated profiles to build public-facing `/vs/` comparison pages [skills/competitor-profiling/SKILL.md:3-3]().
*   **Downstream: `sales-enablement` skill**: Feeds technical and pricing data into internal battle cards and objection handling scripts [skills/competitor-profiling/SKILL.md:3-3]().
*   **Downstream: `reverse-engineer-marketing` skill**: For understanding how a competitor grew over time and identifying plays to copy [skills/competitor-profiling/SKILL.md:3-3]().
*   **Downstream: `marketing-ideas` skill**: Can inform ideas like "Comparison pages" (#11) and "Marketing jiu-jitsu" (#13) [skills/marketing-ideas/SKILL.md:30-30]().

Sources: [skills/competitor-profiling/SKILL.md:1-73](), [skills/competitor-profiling/references/templates.md:1-167](), [skills/competitor-profiling/references/tool-reference.md:1-180](), [skills/marketing-ideas/SKILL.md:30-30]()

---

