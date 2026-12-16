<!-- source: DeepWiki mcp.deepwiki.com · repo nexscope-ai/eCommerce-Skills · page 2 Growth & Strategy Skills · fetched 2026-11-17 -->

# Growth & Strategy Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cross-border-ecommerce/SKILL.md](cross-border-ecommerce/SKILL.md)
- [ecommerce-growth-strategy/SKILL.md](ecommerce-growth-strategy/SKILL.md)
- [ecommerce-marketing-strategy-builder/SKILL.md](ecommerce-marketing-strategy-builder/SKILL.md)

</details>



The Growth & Strategy layer of the eCommerce-Skills library provides high-level diagnostic and planning capabilities. These skills are designed to sit above tactical execution, helping merchants and developers identify business bottlenecks, evaluate expansion opportunities, and coordinate multi-channel marketing efforts.

## Strategic Hierarchy

The library organizes strategy into three primary domains: **Diagnosis & Roadmap**, **Global Expansion**, and **Omnichannel Coordination**. These skills interact to move a business from its current state to a defined growth target using data-driven frameworks like the Ansoff Matrix and Unit Economics analysis.

### System Overview Diagram
This diagram illustrates how the strategic skills interact with each other and the external business data provided by the user.

```mermaid
graph TD
    subgraph "Strategic Layer"
        GS["ecommerce-growth-strategy"]
        CB["cross-border-ecommerce"]
        MSB["ecommerce-marketing-strategy-builder"]
    end

    subgraph "Execution Layer"
        PPC["ecommerce-ppc-strategy-planner"]
        EM["ecommerce-email-marketing-builder"]
        SEO["product-page-seo"]
    end

    User(["User Input / Business Data"]) --> GS
    GS -- "Identifies Expansion Need" --> CB
    GS -- "Identifies Marketing Gap" --> MSB
    MSB -- "Generates Briefs" --> PPC
    MSB -- "Defines Flows" --> EM
    MSB -- "Sets Keywords" --> SEO
    
    CB -- "Market Specific SEO" --> SEO
```
**Sources:** [ecommerce-growth-strategy/SKILL.md:14-18](), [ecommerce-marketing-strategy-builder/SKILL.md:28-33]()

---

## 2.1 E-Commerce Growth Strategy Skill
The `ecommerce-growth-strategy` skill acts as the primary diagnostic tool. It evaluates the health of an e-commerce business using unit economics and identifies which of the five growth levers (Traffic, Conversion, AOV, Retention, Expansion) will yield the highest ROI.

*   **Diagnosis:** Calculates LTV:CAC ratios, Contribution Margin, and Payback Periods [ecommerce-growth-strategy/SKILL.md:132-137]().
*   **Frameworks:** Utilizes an e-commerce-adapted Ansoff Matrix to categorize growth into Market Penetration, Channel Expansion, Product Expansion, or Diversification [ecommerce-growth-strategy/SKILL.md:146-150]().
*   **Output:** Generates a prioritized 90-day growth roadmap based on an Impact vs. Effort matrix [ecommerce-growth-strategy/SKILL.md:153-158]().

For details, see [E-Commerce Growth Strategy Skill](#2.1).

**Sources:** [ecommerce-growth-strategy/SKILL.md:2-3](), [ecommerce-growth-strategy/SKILL.md:49-58]()

---

## 2.2 Cross-Border E-Commerce Expansion Skill
The `cross-border-ecommerce` skill manages the complexity of international scaling. It focuses on the "6 Pillars" of expansion: Market Selection, Logistics, Compliance, Payments, Localization, and Risk Management.

*   **Market Selection Matrix:** Scores target countries across 8 weighted dimensions, including e-commerce penetration and regulatory complexity [cross-border-ecommerce/SKILL.md:167-175]().
*   **Compliance & Tax:** Provides country-specific guides for EU VAT/IOSS, UK VAT, and US Sales Tax [cross-border-ecommerce/SKILL.md:46-47]().
*   **Landed Cost Framework:** Analyzes the margin impact of duties, taxes, and international shipping [cross-border-ecommerce/SKILL.md:50-51]().

For details, see [Cross-Border E-Commerce Expansion Skill](#2.2).

**Sources:** [cross-border-ecommerce/SKILL.md:2-3](), [cross-border-ecommerce/SKILL.md:44-54]()

---

## 2.3 Marketing Strategy Builder & Omnichannel Skills
The `ecommerce-marketing-strategy-builder` is a full-stack coordinator that builds omnichannel plans. It bridges the gap between high-level growth goals and specific channel execution.

*   **Omnichannel Coordination:** Allocates budgets across Paid Ads, SEO, Email/SMS, and Influencer channels based on business stage benchmarks [ecommerce-marketing-strategy-builder/SKILL.md:144-150]().
*   **Audience Personas:** Develops target demographics and pain points to inform creative direction [ecommerce-marketing-strategy-builder/SKILL.md:22-23]().
*   **Platform Support:** Coordinates strategies across Shopify, Amazon, Etsy, and TikTok Shop [ecommerce-marketing-strategy-builder/SKILL.md:3-8]().

For details, see [Marketing Strategy Builder & Omnichannel Skills](#2.3).

**Sources:** [ecommerce-marketing-strategy-builder/SKILL.md:22-33](), [ecommerce-marketing-strategy-builder/SKILL.md:153-155]()

---

## Technical Mapping: Logic to Frameworks
This diagram maps the internal logic steps defined in the `SKILL.md` files to the strategic frameworks they employ.

```mermaid
graph LR
    subgraph "Code Execution Steps"
        S1["Step 1: Extraction"]
        S2["Step 2: Gap Identification"]
        S3["Step 3: Scoring/Diagnosis"]
        S4["Step 4: Roadmap Synthesis"]
    end

    subgraph "Strategic Entities"
        UE["Unit Economics Engine"]
        AM["Ansoff Matrix"]
        MSM["Market Selection Matrix"]
        GOM["Growth Opportunity Matrix"]
    end

    S3 -- "Calculates LTV/CAC" --> UE
    S3 -- "Categorizes Path" --> AM
    S3 -- "Weights Dimensions" --> MSM
    S4 -- "Prioritizes Tasks" --> GOM
```
**Sources:** [ecommerce-growth-strategy/SKILL.md:129-158](), [cross-border-ecommerce/SKILL.md:139-157]()

### Key Performance Benchmarks (2025-2026)
The strategy skills use the following internal benchmarks to evaluate business health:

| Metric | Healthy Benchmark | Source |
| :--- | :--- | :--- |
| **LTV:CAC Ratio** | 3:1 or higher | [ecommerce-growth-strategy/SKILL.md:135]() |
| **Email ROI** | $36-$40 per $1 spent | [ecommerce-marketing-strategy-builder/SKILL.md:134]() |
| **Marketing Budget** | 7-12% of Revenue (Growing stage) | [ecommerce-marketing-strategy-builder/SKILL.md:148]() |
| **SEO ROI** | ~$7.48 per $1 spent | [ecommerce-marketing-strategy-builder/SKILL.md:136]() |

**Sources:** [ecommerce-growth-strategy/SKILL.md:132-137](), [ecommerce-marketing-strategy-builder/SKILL.md:132-150]()

---

