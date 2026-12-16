<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-seo · page 5 Technical SEO Analysis · fetched 2026-11-19 -->

# Technical SEO Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/seo-content/SKILL.md](skills/seo-content/SKILL.md)
- [skills/seo-geo/SKILL.md](skills/seo-geo/SKILL.md)
- [skills/seo-local/SKILL.md](skills/seo-local/SKILL.md)
- [skills/seo-technical/SKILL.md](skills/seo-technical/SKILL.md)

</details>



## Purpose and Scope

This document describes the technical SEO analysis system implemented in the `seo-technical` sub-skill. Technical SEO analysis evaluates website infrastructure, crawlability, security, mobile optimization, performance metrics, and rendering capabilities across nine distinct categories.

The technical analysis can be invoked directly via `/seo technical <url>` or as part of the full `/seo audit` command, where it runs as one of several parallel subagents [skills/seo-technical/SKILL.md:1-7](). For content quality analysis, see [Content Quality & E-E-A-T](#6). For performance-specific deep dives, see [Performance Analysis](#8). For schema markup validation, see [Schema Markup Management](#7).

**Sources:** [skills/seo-technical/SKILL.md:1-15]()

## System Architecture

The technical SEO system operates as both a standalone sub-skill and a parallel subagent within the audit workflow. It utilizes `render_page.py` for content acquisition, which features a hybrid `auto` mode to minimize overhead while ensuring SPA (Single Page Application) content is captured.

```mermaid
graph TB
    subgraph "Entry Points"
        DirectCmd["/seo technical <url>"]
        AuditCmd["/seo audit <url>"]
    end
    
    subgraph "Skill Layer"
        TechSkill["seo-technical skill<br/>skills/seo-technical/SKILL.md"]
        MainSkill["Main seo skill<br/>skills/seo/SKILL.md"]
    end
    
    subgraph "Agent Layer"
        TechAgent["seo-technical agent"]
    end
    
    subgraph "Execution Layer"
        Render["render_page.py<br/>(Playwright + auto-mode)"]
        Safety["url_safety.py<br/>(SSRF/DNS-rebinding protection)"]
    end
    
    subgraph "Analysis Categories"
        Cat1["1. Crawlability<br/>robots.txt, sitemap, noindex"]
        Cat2["2. Indexability<br/>canonical, duplicates, thin content"]
        Cat3["3. Security<br/>HTTPS, headers, HSTS"]
        Cat4["4. URL Structure<br/>clean URLs, redirects, hierarchy"]
        Cat5["5. Mobile Optimization<br/>responsive, touch targets, viewport"]
        Cat6["6. Core Web Vitals<br/>LCP, INP, CLS"]
        Cat7["7. Structured Data<br/>JSON-LD, Microdata, RDFa"]
        Cat8["8. JavaScript Rendering<br/>CSR vs SSR, indexing"]
        Cat9["9. IndexNow Protocol<br/>Bing/Yandex/Naver"]
    end
    
    DirectCmd --> TechSkill
    AuditCmd --> MainSkill
    MainSkill -->|"Spawn parallel subagent"| TechAgent
    
    TechSkill --> Render
    TechAgent --> Render
    Render --> Safety
    
    Render --> Cat1
    Render --> Cat2
    Render --> Cat3
    Render --> Cat4
    Render --> Cat5
    Render --> Cat6
    Render --> Cat7
    Render --> Cat8
    Render --> Cat9
```

**Technical SEO Analysis Architecture**

The system enforces strict security via `scripts/url_safety.py` to prevent SSRF and DNS-rebinding attacks when fetching user-supplied URLs. The `render_page.py` script provides the primary data interface, exposing `raw_content` (pre-JS) and `content` (post-JS) to detect rendering discrepancies.

**Sources:** [skills/seo-technical/SKILL.md:1-15]()

## Analysis Categories

### 1. Crawlability and Indexability

Crawlability analysis evaluates whether search engines can discover and access site content, while indexability identifies factors preventing page inclusion in search results. The system uses `sitemap_discovery.py` to validate XML sitemaps [skills/seo-technical/SKILL.md:23-25]().

For detailed documentation on AI crawler management and sitemap protocols, see [Crawlability and Indexability](#5.1).

**AI Crawler Management**

The system evaluates `robots.txt` directives for AI crawlers. As of 2025-2026, the system distinguishes between training crawlers (e.g., `GPTBot`, `Google-Extended`) and browsing crawlers (e.g., `ChatGPT-User`) [skills/seo-technical/SKILL.md:34-49]().

| Crawler | Company | `robots.txt` Token | Purpose | Block Impact |
|---------|---------|-------------------|---------|--------------|
| `GPTBot` | OpenAI | `GPTBot` | Model training (NOT ChatGPT Search) | Prevents training, NOT browsing citations |
| `OAI-SearchBot` | OpenAI | `OAI-SearchBot` | ChatGPT Search citability | Prevents citations in ChatGPT Search |
| `ChatGPT-User` | OpenAI | `ChatGPT-User` | Real-time browsing (user-triggered) | May not apply per OpenAI (user-triggered) |
| `ClaudeBot` | Anthropic | `ClaudeBot` | Model training (NOT Claude search features) | Prevents training data collection |
| `Claude-SearchBot` | Anthropic | `Claude-SearchBot` | Claude/Claude.ai search-result citability | Prevents citations in Claude search features |
| `PerplexityBot` | Perplexity | `PerplexityBot` | Perplexity search index (not model training) | Prevents inclusion in Perplexity search |
| `Bytespider` | ByteDance | `Bytespider` | Model training | Prevents training data collection |
| `Google-Extended` | Google | `Google-Extended` | Gemini training and grounding, and training of the models behind Search gen-AI features | Prevents Gemini training, NOT search or AI Overviews |
| `Applebot-Extended` | Apple | `Applebot-Extended` | Apple Intelligence training opt-out | Prevents Apple Intelligence training, NOT Siri/Spotlight/Safari |
| `CCBot` | Common Crawl | `CCBot` | Open dataset | Prevents inclusion in Common Crawl dataset |

**Sources:** [skills/seo-technical/SKILL.md:21-93](), [skills/seo-geo/SKILL.md:153-162]()

### 2. Security and URL Structure

Security analysis evaluates HTTPS implementation and HTTP security headers (CSP, HSTS, X-Frame-Options) [skills/seo-technical/SKILL.md:107-114](). The system specifically flags **Back-button hijacking** as a critical spam-policy violation since June 2026. For detailed implementation details on SSRF protection and DNS-rebinding mitigation, see [Security and URL Structure](#5.2).

**Sources:** [skills/seo-technical/SKILL.md:107-114]()

### 3. Mobile Optimization

Mobile optimization analysis validates mobile-first indexing compliance. As of 2024, Googlebot Smartphone is the primary crawler. The system checks for mobile/desktop content parity, touch target sizing (48x48px), and intrusive interstitials. For responsive design validation, see [Mobile Optimization](#5.3).

**Sources:** [skills/seo-technical/SKILL.md:116-125]()

### 4. Core Web Vitals

The system measures user experience metrics against official 2026 thresholds. Evaluation uses the **75th percentile** of page visits.

| Metric | Threshold | Measurement |
|--------|-----------|-------------|
| **LCP** | ≤ 2.5s | Largest Contentful Paint |
| **INP** | ≤ 200ms | Interaction to Next Paint |
| **CLS** | ≤ 0.1 | Cumulative Layout Shift |

**Critical Update:** INP replaced FID on **March 12, 2024**. FID was fully removed from all Chrome tools on **September 9, 2024**. The system never references FID. For performance optimization strategies, see [Performance Analysis](#8).

**Sources:** [skills/seo-technical/SKILL.md:127-139]()

### 5. JavaScript Rendering

JavaScript rendering analysis identifies client-side vs server-side rendering patterns. The `seo-technical` skill uses `render_page.py --mode auto` to detect if an SPA shell is present and requires Playwright execution. For detailed CSR vs SSR detection, see [JavaScript Rendering](#5.4).

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["'Is my React site indexable?'"]
        AuditRequest["'Check JS rendering'"]
    end

    subgraph "Code Entity Space"
        RenderPage["render_page.py<br/>--mode auto"]
        SPA_Check["SPA detection logic"]
        RawContent["raw_content<br/>(Server-side HTML)"]
        FullContent["content<br/>(Client-side rendered DOM)"]
    end

    UserQuery --> RenderPage
    AuditRequest --> RenderPage
    RenderPage --> SPA_Check
    SPA_Check -->|"Discrepancy detected"| RawContent
    SPA_Check -->|"Discrepancy detected"| FullContent
```

**Sources:** [skills/seo-technical/SKILL.md:28]()

### 6. Structured Data

Structured data detection identifies JSON-LD (preferred), Microdata, and RDFa markup. Full validation is delegated to the `seo-schema` agent, which checks against Google's rich result requirements. For type status and generation templates, see [Schema Markup Management](#7).

**Sources:** [skills/seo-technical/SKILL.md:141-146]()

### 7. IndexNow Protocol

The system checks for IndexNow implementation, enabling instant indexing notifications to Bing, Yandex, and Naver [skills/seo-technical/SKILL.md:148-150]().

**Sources:** [skills/seo-technical/SKILL.md:148-150]()

## Analysis Execution Flow

```mermaid
flowchart TB
    subgraph "Execution Pipeline"
        URL["Target URL"] --> Safety["url_safety.py"]
        Safety --> Render["render_page.py"]
        Render --> TechSkill["seo-technical skill"]
    end
    
    subgraph "Category Scoring"
        TechSkill --> C1["Crawlability"]
        TechSkill --> C2["Indexability"]
        TechSkill --> C3["Security"]
        TechSkill --> C4["Core Web Vitals"]
    end
    
    subgraph "Report Generation"
        C1 --> Report["technical.md"]
        C2 --> Report
        C3 --> Report
        C4 --> Report
    end
```

**Sources:** [skills/seo-technical/SKILL.md:1-7]()

## Output Format

The technical SEO analysis outputs a standardized report containing:
- **Pass/Fail Status:** Per category (Crawlability, Security, etc.).
- **Technical Score:** 0-100 overall rating.
- **Prioritized Issues:** Ranked from Critical to Low.
- **Recommendations:** Specific implementation details for remediation.

Findings are persisted to `output_dir/findings/technical.md` and `audit-data.json` when part of a full audit.

**Sources:** [skills/seo-technical/SKILL.md:1-7]()

---

