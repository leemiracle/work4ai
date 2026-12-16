<!-- source: DeepWiki mcp.deepwiki.com · repo nexscope-ai/eCommerce-Skills · page 4 Listing Optimization & SEO Skills · fetched 2026-11-17 -->

# Listing Optimization & SEO Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [banner.png](banner.png)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [etsy-seo/SKILL.md](etsy-seo/SKILL.md)
- [etsy-seo/scripts/analyzer.py](etsy-seo/scripts/analyzer.py)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)

</details>



This section provides an overview of the skills designed to maximize product visibility and conversion rates across major e-commerce platforms. These tools bridge the gap between creative copywriting and algorithmic requirements (such as Amazon's Cosmo or eBay's Cassini).

## High-Level Overview

The Listing Optimization & SEO suite is divided into three primary functional areas:
1.  **Content Generation**: AI-driven creation of titles, bullet points, and descriptions using frameworks like FABE (Features, Advantages, Benefits, Evidence).
2.  **Technical SEO Auditing**: Programmatic analysis of existing listings to identify keyword gaps and scoring against platform-specific benchmarks.
3.  **Platform-Specific Optimization**: Tailoring content to the unique character limits, tag requirements, and metadata structures of platforms like Etsy, TikTok Shop, and Walmart.

### System Architecture: Content to Code

The following diagram illustrates how natural language product specifications are processed through the library's SEO engines into platform-ready entities.

**Diagram: Listing Optimization Pipeline**
```mermaid
graph TD
    User["User Prompt (Product Specs)"] -- "Mode A: Create" --> PDG["product-description-generator"]
    User -- "Mode B: Optimize" --> SEO_Audit["SEO Audit Skills"]

    subgraph "Natural Language Space"
        PDG -- "Extraction" --> Keywords["Keyword Tiers (Primary/Secondary/Tertiary)"]
        Keywords -- "Synthesis" --> FABE["FABE Copywriting Framework"]
    end

    subgraph "Code Entity Space"
        FABE -- "Format" --> Amazon["Amazon: Title ≤200, Backend ≤250 bytes"]
        FABE -- "Format" --> Etsy["Etsy: Title ≤140, 13 Tags ≤20 chars"]
        FABE -- "Format" --> TikTok["TikTok: Conversational Hook/Tone"]
        
        SEO_Audit -- "analyzer.py" --> Score["SEOScore (0-100)"]
        Score -- "Data Structure" --> Report["SEOReport / ListingInfo"]
    end

    Report -.-> |"Prioritized Action Plan"| User
```
**Sources:** [product-description-generator/SKILL.md:167-175](), [etsy-seo/scripts/analyzer.py:102-187](), [product-description-generator/SKILL.md:33-43]()

---

## Core Skill Domains

### [Product Description & Title Optimization Skills](#4.1)
The `product-description-generator` serves as the primary engine for creating high-converting copy. It supports a multi-tier keyword prioritization system:
*   **Primary (7-9 pts)**: Reserved for Titles.
*   **Secondary (4-6 pts)**: Used in Bullet Points and Features.
*   **Tertiary (2-3 pts)**: Integrated into Descriptions.
*   **Backend (1 pt)**: Mapped to hidden search terms and tags.

For details, see [Product Description & Title Optimization Skills](#4.1).
**Sources:** [product-description-generator/SKILL.md:1-43](), [product-description-generator/SKILL.md:157-174]()

### [Etsy SEO Analyzer & Listing Tools](#4.2)
The `etsy-seo` skill features a specialized Python engine, `analyzer.py`, which provides a 5-dimension scoring system to audit Etsy listings. It utilizes the `ETSY_KEYWORDS` library to validate relevance and suggests long-tail variations using `LONG_TAIL_TEMPLATES`.

| Dimension | Weight | Code Entity |
| :--- | :--- | :--- |
| Title | 30% | `TitleAnalysis` |
| Tags | 25% | `TagsAnalysis` |
| Description | 20% | `DescriptionAnalysis` |
| Attributes | 15% | `ListingInfo.attributes` |
| Images | 10% | `ListingInfo.images` |

For details, see [Etsy SEO Analyzer & Listing Tools](#4.2).
**Sources:** [etsy-seo/SKILL.md:29-38](), [etsy-seo/scripts/analyzer.py:41-95](), [etsy-seo/scripts/analyzer.py:138-173]()

### [Platform-Specific SEO Skills (Shopify, eBay, WooCommerce, Walmart)](#4.3)
Beyond Etsy and Amazon, the library provides targeted optimization for:
*   **Shopify/DTC**: Focuses on Meta Descriptions (≤160 chars) and SEO Titles (≤60 chars).
*   **eBay**: Optimizes for the Cassini algorithm and HTML descriptions.
*   **Walmart**: Manages the 10-feature limit and Content Quality Scores.
*   **TikTok Shop**: Emphasizes conversational tones and short-form video hooks.

For details, see [Platform-Specific SEO Skills (Shopify, eBay, WooCommerce, Walmart)](#4.3).
**Sources:** [product-description-generator/SKILL.md:33-43](), [README.md:123-130]()

---

## Technical Workflow: Extraction to Synthesis

All SEO skills follow a standardized four-step execution lifecycle to ensure data-driven outputs.

**Diagram: SEO Skill Execution Lifecycle**
```mermaid
sequenceDiagram
    participant U as User Prompt
    participant E as Extraction (Step 1)
    participant G as Gap Identification (Step 2)
    participant R as Research (Step 3)
    participant S as Synthesis (Step 4)

    U->>E: Provide URL or Specs
    E->>G: Parse Brand, Category, Features
    G->>R: Identify Missing Competitor Keywords
    R->>R: web_search (Reddit/Amazon/Forums)
    R->>S: Compile Keyword Tiers
    S->>U: Platform-Optimized Listing + Action Plan
```
**Sources:** [product-description-generator/SKILL.md:97-180](), [ecommerce-content-marketing/SKILL.md:139-177](), [ecommerce-ppc-strategy-planner/SKILL.md:64-118]()

---

## Related Skills
*   **PPC Strategy**: Once listings are optimized, use `ecommerce-ppc-strategy-planner` to drive traffic. [ecommerce-ppc-strategy-planner/SKILL.md:1-35]()
*   **Content Marketing**: Use `ecommerce-content-marketing` to build external SEO value through blogs and social media. [ecommerce-content-marketing/SKILL.md:24-35]()
*   **Email Marketing**: Convert SEO traffic using `ecommerce-email-marketing-builder`. [ecommerce-email-marketing-builder/SKILL.md:43-53]()

---

