<!-- source: DeepWiki mcp.deepwiki.com · repo nexscope-ai/eCommerce-Skills · page 6 Pricing, Profitability & Competitor Intelligence Skills · fetched 2026-11-17 -->

# Pricing, Profitability & Competitor Intelligence Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [banner.png](banner.png)
- [competitive-pricing-strategy/SKILL.md](competitive-pricing-strategy/SKILL.md)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)

</details>



This section covers the specialized skills used to manage the financial health and competitive positioning of an e-commerce business. These tools bridge the gap between raw market data and actionable pricing decisions by calculating platform-specific margins, monitoring competitor movements, and optimizing for both profitability and market share.

## System Architecture: Financial & Competitive Intelligence

The intelligence layer operates by ingesting product data (COGS, dimensions, platform) and competitive signals (competitor URLs, review clusters) to output financial roadmaps and pricing adjustments.

### Logic Flow: From Data to Decision
The following diagram illustrates how the skills process natural language inputs into structured financial and competitive outputs.

**Data Flow: Financial & Competitive Engine**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Prompt: 'My product costs $8, I sell for $34 on Shopify...'"]
        CompInput["User Prompt: 'Check these Amazon competitor URLs...'"]
    end

    subgraph "Code Entity Space: Pricing & Profit"
        P_Calc["profit-margin-calculator-*"]
        D_Price["dynamic-pricing-ecommerce"]
        MAP["minimum-advertised-price"]
        
        Input --> P_Calc
        P_Calc -->|"Calculates"| BreakEven["Break-even ROAS & Max CPA"]
        BreakEven --> D_Price
    end

    subgraph "Code Entity Space: Intelligence"
        R_Check["review-checker-suite"]
        C_Price["competitor-price-analysis"]
        Diff["product-differentiation-*"]

        CompInput --> R_Check
        CompInput --> C_Price
        R_Check -->|"L1-L4 Analysis"| Authenticity["Authenticity Score"]
        C_Price -->|"Price Mapping"| Elasticity["Elasticity Signals"]
    end

    D_Price & Authenticity & Elasticity --> Final["Actionable Pricing Strategy"]
```
**Sources:** [README.md:85-108](), [ecommerce-ppc-strategy-planner/SKILL.md:26-34](), [competitive-pricing-strategy/SKILL.md:7-14]()

---

## [6.1] Profit Margin Calculator Skills
The profit margin calculators provide high-precision financial modeling tailored to the specific fee structures of major e-commerce platforms. These skills move beyond simple "Price - Cost" math by accounting for fulfillment overhead, platform-specific referral fees, and advertising limits.

*   **Platform Specifics:** Includes `profit-margin-calculator-amazon` for FBA/Referral fees, `profit-margin-calculator-shopify` for CAC/LTV analysis, `profit-margin-calculator-tiktok` for affiliate commissions, and `profit-margin-calculator-walmart` for WFS fees.
*   **Key Metrics:** Automatically calculates **Break-even ROAS** (1 / Profit Margin) and **Max CPA** (AOV × Profit Margin).

For details, see [Profit Margin Calculator Skills](#6.1).

**Sources:** [README.md:102-105](), [ecommerce-ppc-strategy-planner/SKILL.md:126-151]()

---

## [6.2] Pricing Strategy & Optimization Skills
These skills manage the "active" side of pricing—how to position products against the market and how to change prices dynamically based on demand and compliance.

*   **Strategic Positioning:** `competitive-pricing-strategy` handles price mapping (Premium vs. Value) and psychological techniques like charm pricing or anchoring.
*   **Compliance & Monitoring:** `minimum-advertised-price` (MAP) ensures brand integrity across multi-channel distributors, while `competitor-price-tracker` monitors for shifts in the competitive landscape.
*   **Optimization:** `price-optimization-tool` utilizes A/B testing and margin modeling to find the "sweet spot" for conversion versus profit.

For details, see [Pricing Strategy & Optimization Skills](#6.2).

**Sources:** [README.md:106-108](), [competitive-pricing-strategy/SKILL.md:1-14]()

---

## [6.3] Competitor Analysis & Review Intelligence Skills
Intelligence skills focus on "mining" the market for gaps and validating the competitive landscape. This includes the `review-checker` suite, which uses progressive levels of analysis (L1–L4) to detect fake feedback and suspicious time-clustering of reviews.

### Competitor Intelligence Mapping
This diagram shows how the `review-checker` and `differentiation` skills interact with web data to produce competitive reports.

**Logic Flow: Competitor Analysis Engine**
```mermaid
graph LR
    subgraph "Extraction"
        WF["web_fetch"]
        WS["web_search"]
    end

    subgraph "Code Entities"
        RC["amazon-review-checker"]
        PA["product-review-analysis"]
        PD["product-differentiation-amazon"]
    end

    WF --> RC
    WS --> PA
    RC -->|"Identifies"| Clusters["Time-Clustering Patterns"]
    PA -->|"Extracts"| PainPoints["Customer Pain Points"]
    PainPoints --> PD
    PD -->|"Generates"| USP["Unique Selling Propositions"]
```

*   **Review Integrity:** `amazon-review-checker`, `ebay-review-checker`, and `walmart-review-checker` assess authenticity and verified purchase validation.
*   **Market Gap Analysis:** `product-review-analysis` mines 1-star and 3-star reviews to identify common customer frustrations that can be solved by your product.
*   **Differentiation:** `product-differentiation` (available for Amazon, eBay, Shopify, TikTok) helps define USPs by comparing your specs against the top 5 competitors.

For details, see [Competitor Analysis & Review Intelligence Skills](#6.3).

**Sources:** [README.md:89-94](), [README.md:123-126](), [product-description-generator/SKILL.md:157-175](), [ecommerce-content-marketing/SKILL.md:143-176]()

---

