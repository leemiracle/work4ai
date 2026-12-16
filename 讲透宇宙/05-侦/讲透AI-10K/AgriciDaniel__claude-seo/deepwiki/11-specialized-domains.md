<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-seo · page 11 Specialized Domains · fetched 2026-11-19 -->

# Specialized Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/seo-audit/SKILL.md](skills/seo-audit/SKILL.md)
- [skills/seo-backlinks/SKILL.md](skills/seo-backlinks/SKILL.md)
- [skills/seo-content/SKILL.md](skills/seo-content/SKILL.md)
- [skills/seo-ecommerce/SKILL.md](skills/seo-ecommerce/SKILL.md)
- [skills/seo-geo/SKILL.md](skills/seo-geo/SKILL.md)
- [skills/seo-local/SKILL.md](skills/seo-local/SKILL.md)
- [skills/seo-technical/SKILL.md](skills/seo-technical/SKILL.md)
- [skills/seo/SKILL.md](skills/seo/SKILL.md)

</details>



This page provides a high-level overview of specialized analysis modules within the `claude-seo` codebase, focusing on vertical-specific SEO challenges and opportunities. These modules extend the core SEO auditing capabilities to address unique requirements in areas such as local search, e-commerce, backlink analysis, and the emerging field of AI-agent readiness. Each section below introduces a specialized domain and links to a dedicated child page for in-depth technical details.

## Local SEO and Maps Intelligence

The `seo-local` and `seo-maps` skills are designed to analyze and optimize a website's presence in local search results and mapping platforms. This includes evaluating Google Business Profile (GBP) signals, ensuring Name, Address, Phone (NAP) consistency across the web, assessing citation quality, analyzing customer reviews, and validating local schema markup. The system also identifies potential doorway page risks and calculates Share of Local Voice (SoLV) using geo-grid analysis. A key component is `gbp_deprecation_lint.py`, which helps identify and address deprecated GBP features.

For details, see [Local SEO and Maps Intelligence](#11.1).
Sources: [skills/seo-local/SKILL.md:1-15](), [skills/seo/SKILL.md:49](), [skills/seo/SKILL.md:88]()

## E-commerce SEO and UCP

The `seo-ecommerce` skill focuses on the unique SEO requirements of online stores. It performs detailed product page analysis, validates `Product` and `Offer` schema against policy guidelines, and leverages DataForSEO Merchant and Shopping data for competitive intelligence. The module incorporates cost guardrails to manage API usage and includes checks for the Universal Commerce Protocol (UCP) to ensure optimal product visibility and conversion.

For details, see [E-commerce SEO and UCP](#11.2).
Sources: [skills/seo-ecommerce/SKILL.md:1-15](), [skills/seo/SKILL.md:59](), [skills/seo/SKILL.md:92]()

## Backlink Intelligence

The `seo-backlinks` skill provides comprehensive analysis of a website's backlink profile. It integrates data from multiple sources, including DataForSEO, Moz, Bing Webmaster Tools, Keywords Everywhere, and Common Crawl, applying confidence weighting to combine these diverse datasets. The system includes a data-sufficiency gate to ensure reliable analysis, detects toxic links that could harm SEO, and uses `validate_backlink_report.py` for report validation.

For details, see [Backlink Intelligence](#11.3).
Sources: [skills/seo-backlinks/SKILL.md:1-12](), [skills/seo/SKILL.md:53](), [skills/seo/SKILL.md:89]()

## Agentic Web Readiness

The `seo-agentic` skill assesses a website's preparedness for interaction with AI agents and agentic browsing. This involves evaluating the Lighthouse agentic browsing category score, checking for compliance with RFC 9309 AI agent robots groups, analyzing `llms.txt` files, and verifying WebMCP markup. The module also performs agent user experience (UX) checks and offers remediation suggestions through `agentic_fix.py`.

For details, see [Agentic Web Readiness](#11.4).
Sources: [skills/seo/SKILL.md:45]()

## Drift Tracking and Reporting

The `seo-drift` skill enables the tracking and reporting of SEO performance changes over time. It establishes baselines, compares current performance against these baselines, and generates reports to highlight significant shifts. The `consistency_check.py` script ensures data integrity, and `google_report.py` is used for generating professional PDF and enterprise-level reports.

For details, see [Drift Tracking and Reporting](#11.5).
Sources: [skills/seo/SKILL.md:56](), [skills/seo/SKILL.md:57](), [skills/seo/SKILL.md:58](), [skills/seo/SKILL.md:93]()

### Specialized Domain Modules Overview

```mermaid
graph TD
    A[Specialized Domains] --> B(Local SEO and Maps Intelligence)
    A --> C(E-commerce SEO and UCP)
    A --> D(Backlink Intelligence)
    A --> E(Agentic Web Readiness)
    A --> F(Drift Tracking and Reporting)

    B --> B1["seo-local skill"]
    B --> B2["seo-maps skill"]
    B --> B3["gbp_deprecation_lint.py"]
    C --> C1["seo-ecommerce skill"]
    C --> C2["DataForSEO Merchant/Shopping"]
    D --> D1["seo-backlinks skill"]
    D --> D2["DataForSEO, Moz, Bing Webmaster, Keywords Everywhere, Common Crawl"]
    D --> D3["validate_backlink_report.py"]
    E --> E1["seo-agentic skill"]
    E --> E2["Lighthouse Agentic Browsing"]
    E --> E3["RFC 9309 AI agent robots groups"]
    E --> E4["llms.txt, WebMCP markup"]
    E --> E5["agentic_fix.py"]
    F --> F1["seo-drift skill"]
    F --> F2["consistency_check.py"]
    F --> F3["google_report.py"]

    subgraph Local
        B1
        B2
        B3
    end

    subgraph E-commerce
        C1
        C2
    end

    subgraph Backlinks
        D1
        D2
        D3
    end

    subgraph Agentic
        E1
        E2
        E3
        E4
        E5
    end

    subgraph Drift
        F1
        F2
        F3
    end
```
Sources: [skills/seo-local/SKILL.md:1-15](), [skills/seo-ecommerce/SKILL.md:1-15](), [skills/seo-backlinks/SKILL.md:1-12](), [skills/seo/SKILL.md:45](), [skills/seo/SKILL.md:56-58]()

### Integration with the Main SEO Audit Flow

These specialized modules are integrated into the main `/seo audit` command, allowing for a comprehensive and tailored analysis based on the detected business type and available integrations. For instance, if a local business is detected, the `seo-local` and `seo-maps` agents are spawned. Similarly, e-commerce businesses trigger the `seo-ecommerce` agent.

```mermaid
graph TD
    A[User Invokes "/seo audit <url>"] --> B{Detect Business Type}
    B -- "Local Business" --> C[Spawn seo-local agent]
    B -- "Local Business & DataForSEO MCP" --> D[Spawn seo-maps agent]
    B -- "E-commerce Business" --> E[Spawn seo-ecommerce agent]
    B -- "Always" --> F[Spawn seo-backlinks agent (Common Crawl)]
    B -- "Moz/Bing API Credentials" --> G[Enhance seo-backlinks with Moz/Bing data]
    B -- "Always" --> H[Spawn seo-agentic agent]
    B -- "Drift Baseline Exists" --> I[Spawn seo-drift agent]

    C --> J[Local SEO Analysis]
    D --> K[Maps Intelligence]
    E --> L[E-commerce Analysis]
    F --> M[Backlink Profile Analysis]
    G --> M
    H --> N[Agentic Web Readiness Check]
    I --> O[Drift Tracking]

    J & K & L & M & N & O --> P[Collect Results & Generate Unified Report]
```
Sources: [skills/seo/SKILL.md:83-93](), [skills/seo-audit/SKILL.md:28-37]()

---

