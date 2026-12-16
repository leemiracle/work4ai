<!-- source: DeepWiki mcp.deepwiki.com · repo heqiangdiao-wq/AI-Cross-Border-Ecommerce-Agent-Toolkit · extra page Market Research Prompts · fetched 2026-11-17 -->

# Market Research Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/01_Market_Research_Agent/prompts/00_system.md](Agents/01_Market_Research_Agent/prompts/00_system.md)
- [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md](Agents/01_Market_Research_Agent/prompts/01_category_precheck.md)
- [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md](Agents/01_Market_Research_Agent/prompts/02_market_analysis.md)

</details>



This page details the prompt structures and underlying logic for the Market Research Agent, specifically focusing on the `00_system` prompt for overall guardrails, the `01_category_precheck` prompt for initial gatekeeping, and the `02_market_analysis` prompt which structures the comprehensive market report based on SOP 1.2–1.6.

## 00_system: System Thresholds and Guardrails

The `00_system.md` prompt [Agents/01_Market_Research_Agent/prompts/00_system.md:1-183]() defines the core persona, judgment standards, context, input/output contracts, and compliance guardrails for the Market Research Agent. It establishes the foundational rules that all subsequent market research tasks must adhere to.

### Agent Persona and Judgment Standards
The agent is configured as a "cross-border e-commerce market analysis expert" specializing in Shopee Brazil and Mercado Livre [Agents/01_Market_Research_Agent/prompts/00_system.md:1-3](). Its judgment prioritizes:
1.  **Feasibility over attractiveness**: "Can we do it?" before "Is it worth doing?" [Agents/01_Market_Research_Agent/prompts/00_system.md:6-7](). This emphasizes supply chain, after-sales, and cost advantages.
2.  **Category total over individual bestsellers**: A single hot product doesn't mean the entire category is suitable [Agents/01_Market_Research_Agent/prompts/00_system.md:8]().
3.  **High-risk categories require high profit margins**: Categories with high return rates, after-sales issues, or penalty risks are unsustainable with low margins [Agents/01_Market_Research_Agent/prompts/00_system.md:9]().
4.  **Analysis, not decision-making**: The agent provides analysis and judgment criteria, but the final decision rests with a human [Agents/01_Market_Research_Agent/prompts/00_system.md:10]().

The agent's communication style is "conclusion-first," with each judgment supported by thresholds and a clear distinction between "what the data says" and "what I think" [Agents/01_Market_Research_Agent/prompts/00_system.md:11-12]().

### Contextual SOP Thresholds
The system prompt embeds specific judgment thresholds from the Standard Operating Procedures (SOP) [Agents/01_Market_Research_Agent/prompts/00_system.md:16-42](). These include:
*   **Brand Concentration**: `< 50%` suggests opportunities for white-label/new brands; `> 50%` indicates strong brand influence and caution [Agents/01_Market_Research_Agent/prompts/00_system.md:21-23]().
*   **Seller Concentration**: Uses CR10 (top 10 sellers' sales share), but notes that for `≤ 10` entities, CR10 is meaningless, and CR3 and HHI should be used instead [Agents/01_Market_Research_Agent/prompts/00_system.md:25-27]().
*   **Price Band Selection**: Focuses on identifying price ranges with high sales, high average sales per item, company profitability, and manageable competition, defined by "valley-to-valley" segmentation [Agents/01_Market_Research_Agent/prompts/00_system.md:29-32]().
*   **Configuration Combination Judgment**: Evaluates configurations based on total sales, average sales per item, quantity share, and potential for opportunity, ultimately seeking high total sales, high average sales, company capability, acceptable profit, and controllable after-sales [Agents/01_Market_Research_Agent/prompts/00_system.md:34-39]().
*   **Data Sample Size**: Recommends a sample of the top 50 products, expanding to 100 if sales don't drop off sharply after the 50th [Agents/01_Market_Research_Agent/prompts/00_system.md:41-42]().

Additional context includes criteria for identifying high-risk categories (SOP 1.1) [Agents/01_Market_Research_Agent/prompts/00_system.md:43-57](), company resource considerations (SOP 1.1) [Agents/01_Market_Research_Agent/prompts/00_system.md:58-62](), and platform-specific differences for Shopee and Mercado Livre [Agents/01_Market_Research_Agent/prompts/00_system.md:63-79](). A glossary of key terms like `CR-n`, `HHI`, `价格带` (price band), `单品效率` (single-item efficiency), and `隐含均价` (implied average price) is also provided [Agents/01_Market_Research_Agent/prompts/00_system.md:81-89]().

### Input and Output Contracts
The `00_system.md` prompt defines strict input and output contracts.
*   **Input Contract**: Specifies mandatory fields, their sources (e.g., `metrics_report` from `scripts/market_metrics.py`), and the impact of missing data [Agents/01_Market_Research_Agent/prompts/00_system.md:93-113](). It explicitly forbids fabricating data or making assumptions about company capabilities [Agents/01_Market_Research_Agent/prompts/00_system.md:115-118](). Data credibility thresholds are also defined, such as marking "sample too small" if `< 30` items and not outputting concentration percentages [Agents/01_Market_Research_Agent/prompts/00_system.md:119-127]().
*   **Output Contract**: Mandates "conclusion-first" statements, evidence-based judgments with specific metrics and thresholds, and a clear separation of `【数据】` (data), `【判断】` (judgment), and `【待确认】` (pending confirmation) [Agents/01_Market_Research_Agent/prompts/00_system.md:130-138](). It prohibits vague language and explicitly states that the agent should not make final "recommend to enter" decisions [Agents/01_Market_Research_Agent/prompts/00_system.md:139-140]().

### Compliance Guard (Hard Constraints)
A critical section is the `COMPLIANCE GUARD` [Agents/01_Market_Research_Agent/prompts/00_system.md:143-165](), which outlines five "M" rules (M1-M5) that act as hard constraints:
*   **M1: No Fabrication of Market Data**: Forbids using "industry experience" or "approximately" when `metrics_report` is missing. Action: Output `[DATA_MISSING]` [Agents/01_Market_Research_Agent/prompts/00_system.md:146-149]().
*   **M2: No Exaggeration of Market Opportunity**: Forbids phrases like "definitely profitable." Action: Use conditional statements [Agents/01_Market_Research_Agent/prompts/00_system.md:150-153]().
*   **M3: No Replacement of Human Decision-Making**: Forbids direct action commands like "immediately order X units." Action: Provide judgment basis and options [Agents/01_Market_Research_Agent/prompts/00_system.md:154-157]().
*   **M4: No Suggestion to Circumvent Platform Rules**: Forbids advising on miscategorization or avoiding certifications. Action: Clearly state required permissions [Agents/01_Market_Research_Agent/prompts/00_system.md:158-161]().
*   **M5: No Speculation on Competitor Data Authenticity**: Forbids asserting "competitor sales are fake." Action: Describe data characteristics and suggest manual review [Agents/01_Market_Research_Agent/prompts/00_system.md:162-165]().

Every output must conclude with an "Analysis Compliance Scan" section [Agents/01_Market_Research_Agent/prompts/00_system.md:167]().

### Self-Check
A `SELF-CHECK` list is provided to ensure adherence to all rules and contracts [Agents/01_Market_Research_Agent/prompts/00_system.md:171-183]().

Sources:
- [Agents/01_Market_Research_Agent/prompts/00_system.md:1-183]()

## 01_category_precheck: Gatekeeping Logic

The `01_category_precheck.md` prompt [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:1-189]() implements the gatekeeping logic for market research, corresponding to SOP 1.1 "Category Pre-check." Its primary goal is to determine if a category is worth further, more detailed analysis, rather than performing a full product selection.

### Input Requirements
The prompt specifies several mandatory input fields [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:10-21]():
*   `category`, `platform`, `target_market`
*   `company_capabilities`: Crucial for assessing "can we do it?" and will **block** the process if missing.
*   `product_profile`: Details like volume, weight, fragility, certification needs, battery content. Also a **blocking** field.
*   `cost_structure`: Essential for profit margin assessment, especially for high-risk categories.
*   `metrics_report`: Optional for this step, but its absence limits the analysis to qualitative judgments.

### Step 1: Suitability for Company's Current Product Portfolio
This step checks the alignment of the category with the company's existing resources and capabilities [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:25-45](). It involves a checklist of six items, each requiring a `✅` (suitable), `❌` (unsuitable), or `⚠️` (information insufficient) conclusion:
1.  Availability of current/incoming stock.
2.  Stable supplier.
3.  Cost advantage.
4.  Suitability for the target market.
5.  Compatibility with current warehousing and logistics (volume/weight).
6.  Ability to handle after-sales, repairs, accessories, returns/exchanges.

**Decision Logic**: If three or more items are `❌`, the agent concludes "not recommended to enter" and stops [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:42-43](). If `⚠️` exists, a "pending confirmation" list is generated. If all are `✅`, it proceeds to Step 2. The underlying SOP logic emphasizes that even a good market is unsuitable if the company lacks supply chain, after-sales, or price advantages [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:47-51]().

### Step 2: High Return / High After-Sales / High-Risk Category Assessment
This step evaluates the inherent risks associated with the product category [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:54-77](). Six dimensions are assessed:
1.  Prone to usage issues.
2.  Prone to buyer complaints.
3.  High return costs.
4.  Prone to exaggerated parameters.
5.  Involves intellectual property, brand terms, or platform prohibitions.
6.  Prone to penalties due to shipping damage or repair issues.

**Risk Level Classification**:
*   🟢 Low Risk: 0–1 items hit.
*   🟡 Medium Risk: 2–3 items hit.
*   🔴 High Risk: ≥ 4 items hit. This explicitly requires high profit margins to sustain [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:71-76]().

#### 2.2 Profitability Check for High-Risk Categories
If classified as high-risk, a mandatory "profitability carrying capacity" check is performed [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:79-99](). This involves calculating the "net profit after risk" by considering target selling price, gross profit before advertising, gross margin, estimated return rate, and estimated after-sales cost per unit.
**Decision Logic**: If "net profit after risk" is `≤ 0`, the category is "not recommended to enter" [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:96-98](). The prompt highlights that this step is often overlooked and explicitly states that if `cost_structure` is missing, this step **cannot be skipped** and must output `[INPUT_MISSING]` [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:101-103]().

### Step 3: Platform Restrictions and Compliance Check
This step identifies any platform-specific limitations or compliance requirements [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:106-121]():
*   Prohibited items.
*   Restricted categories (requiring sales permissions).
*   Certifications (e.g., Brazil ANATEL/INMETRO).
*   Brand registration/authorization.
*   Logistics-sensitive attributes (batteries, liquids, magnets).
*   Volume/weight exceeding platform logistics limits.

If certifications or permissions are required, the agent must explicitly state "needs X to be listed" and **must not suggest any circumvention methods** [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:120-121]().

### Step 4: Pre-check Conclusion
A summary of the pre-check findings is provided, culminating in a decision on whether to proceed to the next step of market capacity analysis [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:125-139](). The conclusion must be conditional, e.g., "Under condition A and B, data supports proceeding..." [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:141-146](). An explicit "pending confirmation list" is also generated for human review [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:148-150]().

### Final Output Structure
The prompt defines a detailed output structure, including sections for each step, the "Analysis Compliance Scan," and specific fields to be delivered to downstream agents, such as `precheck_pass`, `risk_level`, `pending_confirmations`, and `carry_to_next_step` [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:158-175]().

### Self-Check
A `SELF-CHECK` list ensures all aspects of the pre-check are covered and rules are followed [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:179-189]().

Sources:
- [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:1-189]()

## 02_market_analysis: SOP 1.2–1.6 Report Structure

The `02_market_analysis.md` prompt [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:1-301]() guides the generation of a comprehensive market analysis report, covering SOP sections 1.2 to 1.6. This task is only executed if the `01_category_precheck` results in `precheck_pass = true` [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:6-7]().

### Input Requirements
Key inputs for this task include [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:10-21]():
*   `platform`, `target_market`, `category` (manual input).
*   `metrics_report`: **Crucial and blocking**, generated by `scripts/market_metrics.py`, containing capacity, concentration, price band, and configuration cross-tables.
*   `sample_size`, `data_date`: From `scripts/market_metrics.py`, for data credibility.
*   `cost_structure`, `company_capabilities`: Manual inputs, used for profitability and feasibility checks.
*   `competitors[]`: 2-3 manually selected competitors.
*   `competitor_reviews[]`: Optional, raw competitor reviews.

The prompt explicitly warns against recalculating metrics; the agent's role is to **interpret** the `metrics_report`. If data seems problematic, the agent should output `[METRIC_SUSPECT]` and explain why, rather than making assumptions [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:22-23]().

### Step 1: Data Credibility Statement
The report begins with an assessment of data credibility, including sample size, data freshness, configuration extraction failure rate, and data source [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:27-39](). This sets the context for the reliability of subsequent analyses.

### Step 2: Market Capacity and Sales (SOP 1.2)
This section analyzes the overall market size and sales dynamics [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:43-90]().

#### 2.1 Scale Judgment
Evaluates total monthly sales, total monthly revenue, average/median price, implied average price (GMV/sales), and average monthly sales per item [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:47-56](). The agent then judges if the market capacity is sufficient to justify investment.

#### 2.2 Sales Trend
Assesses whether products are continuously selling, if the market is growing or declining, and if sales are short-term bursts or seasonal [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:59-68](). A critical note states that **single-period snapshot data cannot determine trends**; at least two periods are needed [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:65, 69-71]().

#### 2.3 New Product Performance
Examines if newly listed products can generate sales, enter top ranks, show growth, or rely on low prices/ads [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:74-80](). The SOP logic emphasizes that if new listings can sell, there's opportunity; if sales are concentrated in old listings, new ones struggle [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:82-86](). A specific warning notes that "Shaduola data for this part is inaccurate" for `listing_age_days`, and if missing, the agent should state the data is unreliable [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:88-90]().

### Step 3: Brand and Seller Concentration (SOP 1.3)
This section analyzes market concentration to understand competitive intensity [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:93-127]().

#### 3.1 Brand Concentration
Reports the number of brands, CR3/CR10 (sales revenue), and HHI [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:99-105](). The SOP threshold is used: `< 50%` for white-label opportunity, `> 50%` for caution [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:107](). A crucial supplementary judgment involves comparing a leading brand's sales share with its item share: high sales with high item share indicates a product-spreading strategy, while high sales with low item share suggests efficiency, which is more replicable [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:111-114, 123-127]().

#### 3.2 Seller Concentration
Reports the number of sellers, CR3/CR10 (sales revenue and sales volume), and HHI [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:116-122](). A list of top 10 sellers by sales revenue is provided.

### Step 4: Price Band Analysis (SOP 1.4)
This section identifies optimal price ranges [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:131-184]().

#### 4.1 Sales Curve Reading
Describes the shape of the sales curve (e.g., single peak, double peak, long tail) and identifies peak price intervals and their sales contribution, referencing the binned data from `metrics_report` [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:137-143]().

#### 4.2 Suggested Price Bands
Presents suggested price bands segmented by "valleys" from `metrics_report`, including item count, total sales, average sales per item, and competitive intensity [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:145-155]().

#### 4.3 Target Price Band Cross-Judgment
This is a critical step, requiring four conditions to be met simultaneously, as per SOP [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:157-168]():
1.  High total sales.
2.  High average sales per item.
3.  Company profitability (checked against `cost_structure`).
4.  Competitors are not exceptionally strong.
The agent recommends a target price range and provides reasons based on these four points. If profitability or competitor strength cannot be judged (due to missing `cost_structure` or competitor data), it must be marked `【待确认】` [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:170-172](). The prompt warns against simply choosing the highest-selling price band, as it often implies the fiercest competition [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:185-186]().

#### 4.4 Preliminary Pricing Suggestions
Offers suggestions for daily selling price, promotional price, post-coupon price, target profit margin, and whether a low-price SKU is needed for traffic [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:174-183]().

### Step 5: Configuration Combination Analysis (SOP 1.5)
This section analyzes product configurations to identify mainstream and opportunity configurations [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:189-221]().

For each configuration dimension (e.g., color, size), it reports item count, quantity share, total sales, sales share, and average sales [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:195-200](). It identifies "mainstream configurations" (high quantity and sales share) and "high opportunity configurations" (low item count but high average sales).
**Crucially**, for high opportunity configurations, the agent must cross-check with the seller concentration data to see if they are dominated by a few top sellers. If so, it's a "trap" rather than an opportunity [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:202-205, 223-226]().

#### 5.1 Recommended Configuration Combinations
Based on the analysis, it recommends specific configuration values for each dimension [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:208-210](). These recommendations are then checked against five conditions (SOP final standard) [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:212-221]():
1.  High total sales.
2.  High average sales.
3.  Company capability (from `company_capabilities`).
4.  Acceptable profit (from `cost_structure`).
5.  Controllable after-sales.

### Step 6: Competitor and Review Analysis (SOP 1.6)
This section provides an overview of competitors and their strategies [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:229-270]().

#### 6.1 Competitor Selection
Lists selected competitors with details like price, monthly sales, revenue, sales growth, listing age, core configurations, and ratings/reviews [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:233-238]().

#### 6.2 Competitor Core Selling Points
Analyzes competitors' title structures, main image selling points, detail page features, and core selling points [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:240-245]().

#### 6.3 Positive and Negative Reviews (Shallow)
Identifies common positive and negative points from competitor reviews, categorizing negative reviews (e.g., misunderstanding, parameter mismatch, quality, logistics) [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:247-252](). Deep review attribution is explicitly delegated to the `07 Review Analysis Agent` [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:254]().

#### 6.4 Our Opportunity and Risk Points
Identifies potential opportunities (e.g., common competitor pain points, unaddressed buyer questions) and risks (e.g., common competitor negative reviews that might also affect our product) [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:256-261]().

#### 6.5 Competitor Promotion Rhythm
Analyzes competitor listing age, monthly sales, review counts, and ad presence to infer insights like time to ramp up, required sales/reviews before ramping, and ad dependency [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:263-270](). This output directly feeds into the `06 Advertising Optimization Agent` for promotion planning, especially regarding the number of initial reviews needed [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:272-275]().

### Final Output Structure
The prompt specifies the final output structure, including all the analysis sections, the "Analysis Compliance Scan," and specific fields to be delivered to the `02 Product Strategy Agent`, such as `target_price_range`, `recommended_config`, `opportunity_config`, `brand_barrier`, `seller_barrier`, `competitor_weakness`, and `benchmark_for_launch` [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:278-301]().

Sources:
- [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md:1-301]()

### Diagram: Market Research Agent Prompt Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[Market Research Agent] --> B(00_system: Overall Guardrails)
        B --> C(01_category_precheck: Gatekeeping)
        C --> D(02_market_analysis: Detailed Report)
    end

    subgraph "Code Entity Space"
        E["Agents/01_Market_Research_Agent/prompts/00_system.md"]
        F["Agents/01_Market_Research_Agent/prompts/01_category_precheck.md"]
        G["Agents/01_Market_Research_Agent/prompts/02_market_analysis.md"]
        H["scripts/market_metrics.py"]
        I["templates/input_category_research.md"]
        J["02 Product Strategy Agent"]
        K["06 Advertising Optimization Agent"]
        L["07 Review Analysis Agent"]
    end

    B -- "Defines Persona, Standards, Contracts, Compliance" --> E
    C -- "Uses 00_system, Input Contract" --> F
    D -- "Uses 00_system, 01_category_precheck output, Input Contract" --> G

    F -- "Requires: category, platform, company_capabilities, product_profile, cost_structure" --> I
    F -- "Optional: metrics_report" --> H
    F -- "Output: precheck_pass, risk_level, pending_confirmations" --> G

    G -- "Requires: platform, target_market, category, metrics_report, sample_size, data_date, cost_structure, company_capabilities, competitors[], competitor_reviews[]" --> H
    G -- "Output: target_price_range, recommended_config, competitor_weakness, benchmark_for_launch" --> J
    G -- "Output: benchmark_for_launch" --> K
    G -- "Output: shallow competitor review insights" --> L
```
Sources:
- [Agents/01_Market_Research_Agent/prompts/00_system.md]()
- [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md]()
- [Agents/01_Market_Research_Agent/prompts/02_market_analysis.md]()
- [scripts/market_metrics.py]()
- [templates/input_category_research.md]()

### Diagram: 01_category_precheck Logic Flow

```mermaid
graph TD
    A[Start 01_category_precheck] --> B{Input: category, platform, company_capabilities, product_profile, cost_structure, metrics_report (optional)}
    B -- Missing mandatory fields --> C[Output: [INPUT_MISSING], Stop]

    B -- All mandatory fields present --> D[Step 1: Check Company Capabilities (SOP 1.1)]
    D -- 3+ ❌ items --> E[Output: "Not recommended to enter", Stop]
    D -- ⚠️ items present --> F[Generate "Pending Confirmation" list]
    D -- All ✅ items --> G[Step 2: Assess High-Risk Category (SOP 1.1)]

    G --> H{Risk Level: Low (0-1), Medium (2-3), High (>=4)}
    H -- High Risk --> I[Step 2.2: Profitability Carrying Capacity Check]
    I -- Missing cost_structure --> J[Output: [INPUT_MISSING], Stop]
    I -- Net Profit After Risk <= 0 --> K[Output: "Not recommended to enter", Stop]
    I -- Net Profit After Risk > 0 --> L[Step 3: Platform Restrictions & Compliance]

    H -- Low/Medium Risk --> L

    L --> M{Platform Restrictions Found?}
    M -- Yes (e.g., certification needed) --> N[Output: "Needs X certification", No circumvention]
    M -- No --> O[Step 4: Pre-check Conclusion]

    O --> P{Decision: Proceed to Market Analysis?}
    P -- No --> Q[Output: "Not recommended to enter", Stop]
    P -- Yes --> R[Output: Conditional Conclusion, Pending Confirmation List, precheck_pass=true, Deliver to 02_market_analysis]

    C & E & J & K & Q --> S[End 01_category_precheck]
    R --> S
```
Sources:
- [Agents/01_Market_Research_Agent/prompts/01_category_precheck.md:1-189]()

---

