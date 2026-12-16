<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-seo · page 6 Content Quality & E-E-A-T · fetched 2026-11-22 -->

# Content Quality & E-E-A-T

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/content_humanize.py](scripts/content_humanize.py)
- [scripts/content_quality.py](scripts/content_quality.py)
- [scripts/content_verify.py](scripts/content_verify.py)
- [scripts/domain_history.py](scripts/domain_history.py)
- [skills/seo-content/SKILL.md](skills/seo-content/SKILL.md)
- [skills/seo-geo/SKILL.md](skills/seo-geo/SKILL.md)
- [skills/seo-local/SKILL.md](skills/seo-local/SKILL.md)
- [skills/seo-technical/SKILL.md](skills/seo-technical/SKILL.md)
- [tests/test_content_humanize.py](tests/test_content_humanize.py)

</details>



## Purpose and Scope

This page documents the content quality analysis system in `claude-seo`, specifically focused on evaluating content against Google's Experience, Expertise, Authoritativeness, and Trustworthiness (E-E-A-T) framework. The system analyzes content depth, readability, keyword optimization, AI citation readiness, and enforces quality gates to prevent thin content or scaled content abuse based on the September 2025 Quality Rater Guidelines (QRG).

For technical SEO evaluation, see [Technical SEO Analysis](#5). For schema markup validation, see [Schema Markup Management](#7). For AI search optimization workflows, see the AI Citation Readiness section below and consult the `seo-geo` skill.

**Sources:** [skills/seo-content/SKILL.md:1-14]()

---

## System Components and Code Mapping

The content quality analysis system consists of three primary components that work together to evaluate content against established quality standards.

```mermaid
graph TB
    subgraph "Code Entity: Content Analysis System"
        SubAgent["agents/seo-content.md<br/>Content Quality Subagent<br/>Parallel Execution in /seo audit"]
        Skill["skills/seo-content/SKILL.md<br/>Content Analysis Skill<br/>Direct Command: /seo content"]
        RenderPage["scripts/render_page.py<br/>SPA-Aware Fetcher"]
        SafetyScript["scripts/url_safety.py<br/>SSRF/DNS Protection"]
        ContentQualityScript["scripts/content_quality.py<br/>AI Pattern Detection"]
        ContentHumanizeScript["scripts/content_humanize.py<br/>AI Phrasing Removal"]
        ContentVerifyScript["scripts/content_verify.py<br/>Claim Verification"]
        DomainHistoryScript["scripts/domain_history.py<br/>Expired Domain Check"]
    end
    
    subgraph "Evaluation Process"
        SubAgent --> EvaluateEEAT["E-E-A-T Scoring (Weighting)"]
        SubAgent --> CheckMinimums["Word Count Validation (Floors)"]
        SubAgent --> CalculateReadability["Readability Metrics (Flesch)"]
        SubAgent --> AssessAI["AI Content Quality (Sept 2025 QRG)"]
        SubAgent --> CheckCitation["AI Citation Readiness (GEO)"]
        SubAgent --> DomainRisk["Domain History Risk (QRG §4.6.7)"]
    end
    
    subgraph "Cross-Skill Integration"
        Programmatic["skills/seo-programmatic<br/>Scaled Content Validation"]
        Competitor["skills/seo-competitor-pages<br/>Comparison Content Standards"]
        GEO["skills/seo-geo<br/>AI Search Optimization"]
        Maps["skills/seo-maps<br/>Review Intelligence"]
    end
    
    Skill --> SubAgent
    RenderPage --> SubAgent
    SafetyScript --> RenderPage
    ContentQualityScript --> AssessAI
    ContentHumanizeScript --> AssessAI
    ContentVerifyScript --> AssessAI
    DomainHistoryScript --> DomainRisk

    SubAgent -.->|"Delegates programmatic pages"| Programmatic
    SubAgent -.->|"Defers comparison standards"| Competitor
    CheckCitation -.->|"Cross-references GEO signals"| GEO
    SubAgent -.->|"Fetches Reviews via"| Maps
```

**Diagram: Content Analysis System Architecture — Code Entities**

The `agents/seo-content.md` file defines the subagent spawned during parallel analysis in `/seo audit` [skills/seo-content/SKILL.md:1-14](). The `skills/seo-content/SKILL.md` file provides the skill invoked by `/seo content <url>` for standalone content analysis [skills/seo-content/SKILL.md:1-14](). All content fetching is routed through `scripts/render_page.py` which utilizes `scripts/url_safety.py` to prevent SSRF and DNS-rebinding attacks [scripts/domain_history.py:69](). Content quality scripts like `scripts/content_quality.py` [scripts/content_quality.py:1-52](), `scripts/content_humanize.py` [scripts/content_humanize.py:1-33](), `scripts/content_verify.py` [scripts/content_verify.py:1-47](), and `scripts/domain_history.py` [scripts/domain_history.py:1-51]() are used for specific quality checks.

**Sources:** [skills/seo-content/SKILL.md:1-14](), [scripts/domain_history.py:69](), [scripts/content_quality.py:1-52](), [scripts/content_humanize.py:1-33](), [scripts/content_verify.py:1-47](), [scripts/domain_history.py:1-51]()

---

## E-E-A-T Framework

The system implements Google's September 2025 Quality Rater Guidelines (QRG) E-E-A-T framework with weighted scoring across four factors.

For a detailed breakdown of signals and scoring, see [E-E-A-T Framework](#6.1).

### Scoring Weights

The evaluation uses differential weighting to reflect Google's emphasis on trustworthiness as the foundation of content quality.

| Factor | Weight | Primary Signals |
|--------|--------|----------------|
| **Experience** | 20% | First-hand signals, case studies, original research, photos/videos from direct experience [skills/seo-content/SKILL.md:40-44]() |
| **Expertise** | 25% | Author credentials, certifications, technical depth, accurate well-sourced claims [skills/seo-content/SKILL.md:46-50]() |
| **Authoritativeness** | 25% | External citations, brand mentions, industry recognition, cited by experts [skills/seo-content/SKILL.md:52-56]() |
| **Trustworthiness** | 30% | Contact info, privacy policy, secure site (HTTPS), transparent corrections [skills/seo-content/SKILL.md:58-63]() |

### The "Who / How / Why" Test
The system applies the canonical heuristic from Google's helpful-content guide [skills/seo-content/SKILL.md:18-34]():
- **Who**: Visible byline, author bio page, professional credentials.
- **How**: Process disclosure where readers would ask, especially for AI-assisted content.
- **Why**: "To help people" rather than "to attract search clicks."

**Sources:** [skills/seo-content/SKILL.md:18-63]()

---

## AI Citation Readiness

The system evaluates content optimization for Generative Engine Optimization (GEO) including Google AI Overviews (Gemini 2.5), ChatGPT, and Perplexity.

For optimization strategies for AI-generated answers, see [AI Citation Readiness](#6.2).

```mermaid
graph LR
    subgraph "Natural Language Space"
        Content["Article Content"]
        Passage["134-167 Word Block"]
        BrandMentions["Brand Mentions (YouTube, Reddit, Wikipedia)"]
        AI_Crawler_Access["AI Crawler Access Policy (robots.txt)"]
    end

    subgraph "Code Entity Space"
        SEOGeoSkill["skills/seo-geo/SKILL.md"]
        SEOTechnicalSkill["skills/seo-technical/SKILL.md"]
        RenderPage["scripts/render_page.py"]
        Trafilatura["trafilatura (extracted_text)"]
    end

    Content -->|"Rendered via"| RenderPage
    RenderPage --> Trafilatura
    Trafilatura -->|"Boilerplate-stripped text"| SEOGeoSkill
    Passage -->|"Scored by"| SEOGeoSkill
    BrandMentions -->|"Evaluated by"| SEOGeoSkill
    AI_Crawler_Access -->|"Checked by"| SEOTechnicalSkill
    SEOGeoSkill --> CitabilityScore["Citability Score (25%)"]
    SEOGeoSkill --> AuthoritySignals["Authority & Brand Signals (20%)"]
    SEOTechnicalSkill --> TechnicalAccessibility["Technical Accessibility (20%)"]
```

**Diagram: GEO Analysis Data Flow — Code Entities**

**Key GEO Metrics:**
- **Citability Score (25%)**: Focuses on optimal passage lengths (134-170 words) and self-contained answer blocks [skills/seo-geo/SKILL.md:70-82]().
- **Brand Mentions**: Correlate 3x more strongly with AI visibility than backlinks (YouTube, Reddit, Wikipedia) [skills/seo-geo/SKILL.md:51-63]().
- **Technical Accessibility**: Many AI crawlers (e.g., `GPTBot`, `PerplexityBot`) fetch raw HTML without JavaScript execution, making Server-Side Rendering (SSR) critical [skills/seo-geo/SKILL.md:141-142](). The `seo-technical` skill provides a comprehensive list of AI crawlers and their `robots.txt` behavior [skills/seo-technical/SKILL.md:40-55]().

**Sources:** [skills/seo-geo/SKILL.md:68-146](), [skills/seo-technical/SKILL.md:40-55]()

---

## Content Minimums and Quality Gates

The system enforces quantitative thresholds and qualitative "gates" to prevent thin content and scaled content abuse, aligned with the March 2024 Core Update.

For thresholds and enforcement actions, see [Content Minimums and Quality Gates](#6.3).

### Word Count Analysis
The system compares page content against topical coverage floors [skills/seo-content/SKILL.md:67-77]():
- **Homepage**: 500 words
- **Service page**: 800 words
- **Blog post**: 1,500 words
- **Product page**: 300+ (400+ for complex products) [skills/seo-content/SKILL.md:75]()
- **Location page**: 500-600 words

### AI Content Assessment (Sept 2025 QRG)
The system flags low-quality AI markers [skills/seo-content/SKILL.md:116-132]():
- **Generic Phrasing**: Lack of specificity or original insight. The `scripts/content_quality.py` script detects "filler" and "AI-pattern" phrases [scripts/content_quality.py:64-147]().
- **Repetitive Structure**: Inconsistent structure across scaled pages.
- **Factual Inaccuracies**: Hallucinations or unverified claims. The `scripts/content_verify.py` script identifies claims lacking nearby citation markers [scripts/content_verify.py:1-47]().

The `scripts/content_humanize.py` script can be used to remove AI-typical phrasing and invisible Unicode watermarks from content drafts [scripts/content_humanize.py:1-33]().

### Local SEO Content Quality
For location-based pages, the system enforces a **60-70% unique content** minimum to avoid "doorway page" classification [skills/seo-local/SKILL.md:132-135]().

### Domain History Checks
The `scripts/domain_history.py` script checks for potential expired-domain abuse, a pattern flagged by QRG §4.6.7, by comparing registration age against current topical fingerprint [scripts/domain_history.py:1-51]().

**Sources:** [skills/seo-content/SKILL.md:67-132](), [skills/seo-local/SKILL.md:123-140](), [scripts/content_quality.py:64-147](), [scripts/content_verify.py:1-47](), [scripts/content_humanize.py:1-33](), [scripts/domain_history.py:1-51]()

---

## Content Briefs and SEO Flow

The `claude-seo` system integrates content quality considerations into its content generation and workflow tools. The `seo-content-brief` skill helps define content requirements, including keyword density, page-type templates, and excluded domains. The `seo-flow` prompt framework, with its locked prompt library and `sync_flow.py` synchronization, ensures that generated content adheres to quality standards from the outset.

For detailed information on content generation workflows, see [Content Briefs and SEO Flow](#6.4).

**Sources:** [skills/seo-content/SKILL.md:1-14]() (implied by content generation context)

---

## Google Updates and QRG Context

The system's logic is synchronized with current Google guidance:

- **March 2024 Core Update**: Merged the Helpful Content System into the core algorithm; helpfulness signals are now continuous [skills/seo-content/SKILL.md:133]().
- **September 2025 QRG Update**: Raters now assess scaled or AI-generated main content patterns rather than AI authorship itself [skills/seo-content/SKILL.md:116-118]().
- **June 2026 AI Guide**: Official guidance confirms AEO/GEO are rebranded SEO; no new AI-specific files (like `llms.txt`) are strictly required, but they are evaluated as signals [skills/seo-content/SKILL.md:135](), [skills/seo-geo/SKILL.md:22-37]().

**Sources:** [skills/seo-content/SKILL.md:133-138](), [skills/seo-geo/SKILL.md:20-37]()

---

