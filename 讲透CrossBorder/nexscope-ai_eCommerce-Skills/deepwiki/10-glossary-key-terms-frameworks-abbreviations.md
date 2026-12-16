<!-- source: DeepWiki mcp.deepwiki.com · repo nexscope-ai/eCommerce-Skills · page 10 Glossary — Key Terms, Frameworks & Abbreviations · fetched 2026-11-17 -->

# Glossary — Key Terms, Frameworks & Abbreviations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [banner.png](banner.png)
- [brand-monitoring/SKILL.md](brand-monitoring/SKILL.md)
- [brand-monitoring/scripts/monitor.py](brand-monitoring/scripts/monitor.py)
- [brand-monitoring/scripts/scrapers.py](brand-monitoring/scripts/scrapers.py)
- [brand-protection/brand-protection-amazon/SKILL.md](brand-protection/brand-protection-amazon/SKILL.md)
- [brand-protection/brand-protection-amazon/scripts/detector.py](brand-protection/brand-protection-amazon/scripts/detector.py)
- [cross-border-ecommerce/SKILL.md](cross-border-ecommerce/SKILL.md)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-growth-strategy/SKILL.md](ecommerce-growth-strategy/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [etsy-seo/SKILL.md](etsy-seo/SKILL.md)
- [etsy-seo/scripts/analyzer.py](etsy-seo/scripts/analyzer.py)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)
- [warehouse-optimization/SKILL.md](warehouse-optimization/SKILL.md)
- [warehouse-optimization/evals/evals.json](warehouse-optimization/evals/evals.json)

</details>



This page provides technical definitions and implementation details for the core terminology, frameworks, and abbreviations used throughout the eCommerce-Skills library. It serves as a bridge between high-level e-commerce strategy and the specific code entities (classes, scripts, and logic) that execute these strategies.

## Core Frameworks & Strategic Terms

### 5 Growth Levers
A mathematical framework used by the `ecommerce-growth-strategy` skill to decompose revenue into five actionable variables: **Traffic, Conversion Rate (CVR), Average Order Value (AOV), Retention (Purchase Frequency), and Expansion**.
*   **Implementation:** The skill calculates which variable offers the highest ROI based on user-provided unit economics [ecommerce-growth-strategy/SKILL.md:47-58]().
*   **Revenue Formula:** $Revenue = Traffic \times CVR \times AOV \times Frequency$ [ecommerce-growth-strategy/SKILL.md:139-142]().

### Ansoff Matrix (E-commerce Adapted)
A strategic tool for evaluating growth risk. The library adapts this to e-commerce by mapping existing/new products against existing/new channels or markets [ecommerce-growth-strategy/SKILL.md:144-150]().
*   **Penetration:** Optimizing current products on current platforms.
*   **Market Expansion:** Moving existing products to new platforms (e.g., Shopify to Amazon) or countries.
*   **Product Expansion:** Launching new SKUs to the existing customer base.

### ABC Analysis
An inventory categorization technique used in the `warehouse-optimization` skill to prioritize stock management based on revenue contribution [warehouse-optimization/SKILL.md:145-159]().
*   **Class A:** Top ~20% of SKUs generating ~80% of revenue. Requires high safety stock and frequent replenishment.
*   **Class B:** Middle ~30% of SKUs generating ~15% of revenue.
*   **Class C:** Bottom ~50% of SKUs generating ~5% of revenue. Candidates for discontinuation or dropshipping.

### FABE Copywriting
A structured copywriting framework used by the `product-description-generator` to create persuasive listings [product-description-generator/SKILL.md:1-4]().
*   **F**eatures: Technical specs.
*   **A**dvantages: What the features do.
*   **B**enefits: How it improves the buyer's life.
*   **E**vidence: Social proof, certifications, or warranties.

---

## Technical & Financial Abbreviations

| Abbreviation | Full Term | Definition & Code Context |
| :--- | :--- | :--- |
| **ROAS** | Return on Ad Spend | Revenue / Ad Spend. Used as the primary KPI in `ecommerce-ppc-strategy-planner` [ecommerce-ppc-strategy-planner/SKILL.md:123-125](). |
| **IPI** | Inventory Performance Index | A metric used by Amazon to measure inventory health. Monitored in `warehouse-optimization` [warehouse-optimization/SKILL.md:22-23](). |
| **CAC** | Customer Acquisition Cost | Total Marketing Spend / New Customers. Used to calculate the LTV:CAC health ratio [ecommerce-growth-strategy/SKILL.md:132-135](). |
| **LTV** | Lifetime Value | The total projected revenue from a customer over their lifespan [ecommerce-growth-strategy/SKILL.md:134-135](). |
| **IOSS** | Import One-Stop Shop | EU VAT collection portal for sellers. Handled in `cross-border-ecommerce` [cross-border-ecommerce/SKILL.md:3-4](). |
| **DOI** | Days of Inventory | A metric calculating how long current stock will last. Target is usually 30-60 days [warehouse-optimization/SKILL.md:124-130](). |
| **WFS** | Walmart Fulfillment Services | Walmart's equivalent to Amazon FBA. Analyzed for profitability [profit-margin-calculator-walmart/SKILL.md:1-5](). |

**Sources:** [ecommerce-ppc-strategy-planner/SKILL.md:123-151](), [warehouse-optimization/SKILL.md:124-130](), [ecommerce-growth-strategy/SKILL.md:132-138]().

---

## Code Entity Space: Natural Language to Logic

The following diagrams illustrate how natural language concepts mentioned in a `SKILL.md` manifest are mapped to specific Python classes and logic within the `scripts/` directory.

### Mapping: Etsy SEO Analysis Logic
This diagram bridges the SEO requirements defined in the Etsy skill to the `analyzer.py` engine.

Title: "Etsy SEO Logic Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space (SKILL.md)"
        A["SEO Score (0-100)"]
        B["13 Tag Rules"]
        C["Title Best Practices"]
    end

    subgraph "Code Entity Space (analyzer.py)"
        A --> D["class SEOScore"]
        B --> E["class TagsAnalysis"]
        C --> F["def analyze_title()"]
        
        D --> G["SEOGrade (Enum)"]
        E --> H["ETSY_KEYWORDS (Dict)"]
        F --> I["LONG_TAIL_TEMPLATES (List)"]
    end
```
**Sources:** [etsy-seo/SKILL.md:21-48](), [etsy-seo/scripts/analyzer.py:28-112](), [etsy-seo/scripts/analyzer.py:193-210]().

### Mapping: Brand Monitoring & Crisis Detection
This diagram shows how the `brand-monitoring` skill identifies market sentiment and risks.

Title: "Brand Monitoring System Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space (SKILL.md)"
        J["Sentiment Analysis"]
        K["Crisis Detection"]
        L["Platform Monitoring"]
    end

    subgraph "Code Entity Space (monitor.py)"
        J --> M["def analyze_sentiment()"]
        K --> N["def detect_crisis()"]
        L --> O["class Platform (Enum)"]
        
        M --> P["POSITIVE_KEYWORDS"]
        M --> Q["NEGATIVE_KEYWORDS"]
        N --> R["CRISIS_KEYWORDS"]
    end
```
**Sources:** [brand-monitoring/SKILL.md:21-37](), [brand-monitoring/scripts/monitor.py:34-99](), [brand-monitoring/scripts/monitor.py:175-228]().

---

## Inventory & Logistics Formulas

The library utilizes specific statistical formulas to provide expert-level operational advice.

### Safety Stock Formula
Used in `warehouse-optimization` to prevent stockouts during lead time variability [warehouse-optimization/SKILL.md:162-170]().
$$Safety Stock = Z \times \sigma_d \times \sqrt{L}$$
*   **Z:** Service level factor (e.g., 1.65 for 95% service level).
*   **$\sigma_d$:** Standard deviation of daily demand.
*   **L:** Lead time in days.

### Break-even ROAS
Used in `ecommerce-ppc-strategy-planner` to determine the minimum advertising performance required for profitability [ecommerce-ppc-strategy-planner/SKILL.md:126-135]().
$$Break-even ROAS = \frac{1}{Profit Margin}$$
*   Example: At a 25% margin, the break-even ROAS is 4.0x.

### Landed Cost
The total price of a product or shipment once it has arrived at a buyer's doorstep, including the original price, transportation fees, customs, duties, taxes, and insurance. Calculated within the `cross-border-ecommerce` skill [cross-border-ecommerce/SKILL.md:50-51]().

**Sources:** [warehouse-optimization/SKILL.md:162-180](), [ecommerce-ppc-strategy-planner/SKILL.md:126-135](), [cross-border-ecommerce/SKILL.md:50-51]().