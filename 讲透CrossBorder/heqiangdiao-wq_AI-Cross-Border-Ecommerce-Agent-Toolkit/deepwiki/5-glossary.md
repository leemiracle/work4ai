<!-- source: DeepWiki mcp.deepwiki.com · repo heqiangdiao-wq/AI-Cross-Border-Ecommerce-Agent-Toolkit · page 5 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/01_Market_Research_Agent/prompts/00_system.md](Agents/01_Market_Research_Agent/prompts/00_system.md)
- [README.md](README.md)
- [Templates/product_brief_template.md](Templates/product_brief_template.md)
- [docs/03_Compliance_Guard.md](docs/03_Compliance_Guard.md)
- [docs/电商运营SOP总框架.pdf](docs/电商运营SOP总框架.pdf)

</details>



This page provides definitions for key domain-specific terms and abbreviations used throughout the AI Cross-Border Ecommerce Agent Toolkit codebase. Each definition includes an explanation of its meaning within the context of cross-border e-commerce operations and pointers to relevant code implementations or documentation.

## SOP (Standard Operating Procedure)

**Definition**: A detailed, step-by-step set of instructions compiled by an organization to help workers carry out routine operations. In this toolkit, the SOP refers to the 38-page internal operational manual for Shopee Brazil, which serves as the foundational knowledge base for all AI agents. The toolkit aims to translate these human-written SOPs into reproducible AI Agent workflows.

**Implementation Context**: The entire toolkit is built upon decomposing this SOP manual into modular AI agents. The `docs/00_Architecture_SOP_to_Agent.md` document details the mapping between SOP chapters and agent modules. The original SOP document is provided as `docs/电商运营SOP总框架.pdf`().

**Code Pointers**:
*   `README.md:3-3`() - Mentions "Turn cross-border ecommerce SOPs into reusable AI Agent workflows."
*   `README.md:13-13`() - Explains the purpose: "把**跨境运营 SOP 里沉淀的经验**，翻译成**可复制的 AI Agent 工作流**" (Translate the experience accumulated in cross-border operations SOPs into reproducible AI Agent workflows).
*   `README.md:30-30`() - Links to the original SOP document: `docs/电商运营SOP总框架.pdf`.
*   `docs/00_Architecture_SOP_to_Agent.md` - Details the SOP chapter to Agent module mapping.

Sources:
*   `README.md`
*   `docs/电商运营SOP总框架.pdf`

## CR3/CR10

**Definition**: Concentration Ratios. `CR-n` refers to the market share (sales volume or revenue) held by the top `n` entities (e.g., brands or sellers) in a given market or category.
*   `CR3`: The combined market share of the top 3 entities.
*   `CR10`: The combined market share of the top 10 entities.
These metrics are used to assess market concentration and competition. A high CR value indicates a concentrated market dominated by a few players, making it harder for new entrants.

**Implementation Context**: These metrics are calculated by the `01_Market_Research_Agent` using deterministic scripts and then interpreted by the LLM. The system prompt for the market research agent provides specific thresholds and considerations for using CR values. For instance, if the number of entities is less than or equal to 10, CR10 is always 100% and becomes meaningless, in which case CR3 and HHI are used instead.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:25-27`() - Defines `CR-n` as "前 n 个主体的占比（销售额或销量）" (proportion of the top n entities by sales or volume).
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:22-23`() - Specifies the rule: "⚠️ 主体数 ≤ 10 时 CR10 恒为 100%，无意义 → 改用 CR3 与 HHI" (If number of entities ≤ 10, CR10 is always 100%, meaningless → use CR3 and HHI instead).
*   `Agents/01_Market_Research_Agent/scripts/market_metrics.py` - This script is responsible for calculating these metrics from raw category data.

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## HHI (Herfindahl-Hirschman Index)

**Definition**: A measure of market concentration. It is calculated by squaring the market share of each firm in the market and then summing the results, often multiplied by 10,000. A higher HHI indicates a more concentrated market (less competition), while a lower HHI indicates a more competitive market.

**Implementation Context**: Used in conjunction with CR3/CR10 by the `01_Market_Research_Agent` to assess seller concentration, especially when CR10 becomes unreliable due to a small number of sellers.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:28-28`() - Defines `HHI` as "赫芬达尔指数，各主体份额平方和 ×10000。越高越集中" (Herfindahl Index, sum of squares of each entity's share × 10000. Higher means more concentrated).
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:23-23`() - Mentions using HHI when CR10 is meaningless.
*   `Agents/01_Market_Research_Agent/scripts/market_metrics.py` - This script calculates the HHI.

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## Price Band/Valley

**Definition**:
*   **Price Band**: A specific range of prices within a product category. The market research agent identifies optimal price bands for new product entry.
*   **Price Valley**: A low point in sales volume or average sales within a price distribution graph. The SOP suggests defining price bands "from valley to valley" to capture a relatively complete and distinct segment of the market. This helps in identifying segments with less intense competition or specific customer needs.

**Implementation Context**: The `01_Market_Research_Agent` analyzes market data to identify price bands. The system prompt explicitly instructs the agent to avoid the "highest peak" and instead look for price bands that have high sales, high average sales, profitability for the company, and less intense competition.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:29-29`() - Defines `价格带` (price band) as "由波谷切分出的价格区间，一个"相对完整的价格段"" (price interval cut by valleys, a "relatively complete price segment").
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:20-21`() - Describes the price band selection method: "从波谷到波谷划分一个相对完整的价格带" (divide a relatively complete price band from valley to valley).
*   `Agents/01_Market_Research_Agent/scripts/market_metrics.py` - This script likely contains logic to identify price distributions, peaks, and valleys.

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## Implied Average Price

**Definition**: The average price calculated by dividing the total sales revenue by the total sales volume for a given product or category segment. This differs from a simple arithmetic average of listed prices as it accounts for the actual quantity sold at each price point, providing a more realistic view of the market's true transaction price.

**Implementation Context**: Used by the `01_Market_Research_Agent` to understand the actual market pricing dynamics, which is more indicative than just looking at listed prices.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:31-31`() - Defines `隐含均价` (implied average price) as "总销售额 ÷ 总销量（比算术均价更能反映真实成交价）" (Total sales revenue ÷ Total sales volume (reflects actual transaction price better than arithmetic average)).

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## Single-Item Efficiency

**Definition**: A metric representing the average sales volume per product listing for a specific configuration or product type within a category. It is calculated as the total sales volume of that configuration divided by the number of listings offering that configuration. High single-item efficiency indicates that products with this configuration tend to sell well individually, suggesting strong market demand or effective product-market fit.

**Implementation Context**: Used by the `01_Market_Research_Agent` when analyzing configuration combinations. It helps identify configurations that, despite potentially having lower overall sales volume, achieve high sales per listing, indicating an opportunity.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:30-30`() - Defines `单品效率` (single-item efficiency) as "该配置的平均销量（总销量 ÷ 商品数）" (average sales of this configuration (total sales ÷ number of products)).
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:34-34`() - Mentions "平均销量高 → 单品效率高" (high average sales → high single-item efficiency) as a factor in configuration judgment.

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## Category Precheck

**Definition**: An initial gatekeeping step performed by the `01_Market_Research_Agent` to determine if a product category is viable for entry based on high-level criteria. This precheck considers factors like company capabilities, cost structure, target market, platform specifics, and potential risks (e.g., high return rates, complex after-sales, intellectual property issues). If the precheck fails, further detailed market analysis is halted.

**Implementation Context**: This is the first task prompt (`01_category_precheck`) within the `01_Market_Research_Agent`. It acts as a crucial filter to prevent investing resources in unsuitable categories. The system prompt for this agent emphasizes "先问'能不能做'，再问'值不值得做'" (first ask "can it be done," then "is it worth doing").

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:6-6`() - "先问"能不能做"，再问"值不值得做"" (First ask "can it be done," then "is it worth doing").
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:135-135`() - Self-check item: "前置判断未通过时已**停止**，未继续做下游分析" (If pre-check failed, it has **stopped** and not proceeded with downstream analysis).
*   `Agents/01_Market_Research_Agent/prompts/01_category_precheck.md` - This prompt file would contain the specific logic for the category precheck.

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## Risk-After Net Margin

**Definition**: The net profit margin of a product after accounting for all costs, including potential risks such as high return rates, after-sales service costs, penalties, and inventory write-offs. This concept emphasizes that for high-risk categories (e.g., electronics with high failure rates, fragile items), a higher gross margin is required to absorb these additional costs and still yield a positive net margin.

**Implementation Context**: The `01_Market_Research_Agent` considers this during the category precheck. The system prompt explicitly states that "高风险类目需要高利润承载" (high-risk categories require high profit to bear).

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:9-9`() - "高风险类目需要高利润承载" (High-risk categories require high profit to bear).
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:56-56`() - "**高风险类目需要高利润才能承载。**" (**High-risk categories require high profit to bear.**).

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## Cost Floor Price

**Definition**: The minimum selling price for a product that covers all direct costs (e.g., product cost, shipping, platform fees, advertising) and potentially a minimum desired profit margin, ensuring that each sale does not result in a loss. This is a critical input for pricing strategies.

**Implementation Context**: The `02_Product_Strategy_Agent` uses cost structure information to determine pricing models and SKU roles. The `cost_structure` is an input to the `01_Market_Research_Agent` to assess profitability, and subsequently informs the `02_Product_Strategy_Agent`.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:110-110`() - `cost_structure` is a business layer input for the market research agent, used to determine "有没有利润空间" (whether there is profit margin).
*   `Templates/cost_pricing_template.md` - This template likely provides a structure for calculating the cost floor price and other pricing components.

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`
*   `Templates/cost_pricing_template.md`

## Opportunity Config

**Definition**: A product configuration (e.g., specific features, colors, sizes) that shows high potential for market entry. This is typically identified by the `01_Market_Research_Agent` as a configuration with a combination of:
*   High total sales volume (indicating market demand).
*   High average sales per item (high single-item efficiency).
*   Relatively low number of listings (less direct competition).
*   Profitability for the company and manageable after-sales.
Such configurations represent underserved niches or areas where existing competitors are not fully capitalizing.

**Implementation Context**: The `01_Market_Research_Agent` performs a "四维交叉" (four-dimensional cross-analysis) to identify these opportunities.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:33-38`() - Describes the configuration combination judgment: "数量少均销高 → 可能是机会配置（需再查是否被头部占据）" (low quantity, high average sales → potentially an opportunity configuration (needs further check if dominated by top players)).
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:39-39`() - The ultimate goal is "总销量高 + 平均销量高 + 公司能做 + 利润可接受 + 售后可控" (high total sales + high average sales + company capability + acceptable profit + controllable after-sales).

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## Shaduola

**Definition**: A term likely referring to a specific data source or a tool used for extracting raw market data from e-commerce platforms. The `shaduola_parser.py` script suggests it's a source of raw, potentially unstructured or inconsistent, data that needs parsing and normalization before further analysis.

**Implementation Context**: The `shaduola_parser.py` script is part of the `01_Market_Research_Agent`'s data pipeline. Its role is to clean and normalize the raw data obtained from this source, making it suitable for the `market_metrics.py` script to calculate key market indicators.

**Code Pointers**:
*   `README.md:133-133`() - Mentions `shaduola_parser` within the `01_Market_Research_Agent/scripts/` directory.
*   `Agents/01_Market_Research_Agent/scripts/shaduola_parser.py` - This file contains the implementation for parsing and normalizing data from the "shaduola" source.

Sources:
*   `README.md`

## Nine-Grid (九宫格)

**Definition**: A common e-commerce product image strategy, particularly for main product images or detailed image sets. It refers to a structured layout of 9 images (or 9 distinct sections within a single image) designed to convey key product information, features, benefits, and usage scenarios at a glance. Each "grid" typically focuses on a specific aspect (e.g., product front, back, detail, feature highlight, size chart, lifestyle shot, packaging, certifications).

**Implementation Context**: The `04_Product_Image_Agent` is responsible for planning the "nine-grid" image strategy. It takes the product brief as input and generates image prompts based on this structured plan.

**Code Pointers**:
*   `README.md:53-53`() - "9 图规划 → 出图 Prompt → 合规自检" (9-grid planning → image prompt generation → compliance self-check).
*   `Agents/04_Product_Image_Agent/prompts/01_image_plan_9grid.md` - This prompt file would contain the logic for generating the nine-grid plan.

Sources:
*   `README.md`

## Funnel Diagnosis

**Definition**: A systematic analysis of the customer journey through an advertising or sales funnel to identify bottlenecks and areas for improvement. In e-commerce advertising, this typically involves analyzing metrics at different stages:
1.  **Impression to Click (CTR)**: How many see the ad vs. click it.
2.  **Click to Product Page View**: How many clicks lead to a page view.
3.  **Product Page View to Add to Cart**: How many viewers add to cart.
4.  **Add to Cart to Purchase (Conversion Rate)**: How many add-to-carts convert to sales.
The "four-type funnel diagnosis" implies a structured approach to pinpointing which stage is underperforming.

**Implementation Context**: The `06_Advertising_Optimization_Agent` performs this diagnosis. It takes advertising data as input and outputs an action plan based on the identified funnel issues.

**Code Pointers**:
*   `README.md:55-55`() - "四类漏斗诊断 + 盈亏线核算 + 预算/ROI 模型" (Four-type funnel diagnosis + breakeven calculation + budget/ROI model).
*   `Agents/06_Advertising_Optimization_Agent/prompts/01_funnel_diagnosis.md` - This prompt file would contain the logic for performing the funnel diagnosis.

Sources:
*   `README.md`

## Breakeven ROAS (Return On Ad Spend)

**Definition**: The minimum ROAS required for an advertising campaign to cover its costs (including product cost, shipping, platform fees, and ad spend) without incurring a loss. If the actual ROAS is below the breakeven ROAS, the campaign is losing money. It's a critical metric for evaluating ad campaign profitability.

**Implementation Context**: The `06_Advertising_Optimization_Agent` calculates the breakeven ROAS as part of its budget and ROI modeling. This helps in setting realistic advertising goals and optimizing spend.

**Code Pointers**:
*   `README.md:55-55`() - "盈亏线核算" (breakeven calculation) is part of the `06_Advertising_Optimization_Agent`'s responsibilities.
*   `Agents/06_Advertising_Optimization_Agent/prompts/02_budget_roi_model.md` - This prompt file likely includes the logic for calculating breakeven ROAS.

Sources:
*   `README.md`

## Misunderstanding Detection

**Definition**: A process within review analysis to identify customer reviews that stem from a misunderstanding of the product's features, usage, or limitations, rather than actual product defects or quality issues. Examples include customers complaining about a feature the product doesn't claim to have, or incorrect usage leading to perceived failure.

**Implementation Context**: The `07_Review_Analysis_Agent` is designed to perform this. By detecting misunderstandings, the agent can suggest specific revisions to product detail pages (e.g., adding clearer instructions, disclaimers, or visual guides) to proactively address these issues for future customers, feeding back into creative agents.

**Code Pointers**:
*   `README.md:56-56`() - "八类归因 + 误解型识别 → 详情页修补建议" (Eight-type attribution + misunderstanding detection → detail page revision suggestions).
*   `Agents/07_Review_Analysis_Agent/prompts/02_misunderstanding_detector.md` - This prompt file would contain the logic for identifying misunderstanding-based reviews.

Sources:
*   `README.md`

## M1–M5 Compliance

**Definition**: A set of five mandatory compliance rules (M1 to M5) enforced at the prompt level for the `01_Market_Research_Agent`. These rules are "hard constraints" designed to prevent the AI from generating misleading, unethical, or unhelpful outputs. They cover:
*   **M1**: No fabrication of market data.
*   **M2**: No exaggeration of market opportunities.
*   **M3**: No replacement of human decision-making.
*   **M4**: No suggestion to circumvent platform rules.
*   **M5**: No speculation on competitor data authenticity.

**Implementation Context**: These compliance guards are embedded directly into the system prompt of the `01_Market_Research_Agent` and are prioritized above all other instructions. The agent is required to explicitly report compliance scan results at the end of its output.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:143-165`() - Details the `COMPLIANCE GUARD` section with rules M1 through M5, including forbidden actions and required corrective actions.
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:167-167`() - "输出末尾必须附「分析合规扫描」区块" (Output must include an "Analysis Compliance Scan" block at the end).

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## [INPUT_MISSING]

**Definition**: A standardized error message format used by agents when required input fields are missing. This is a critical part of the input contract for each agent, ensuring that agents do not proceed with incomplete information or hallucinate data.

**Implementation Context**: When an agent detects that a mandatory field in its input contract is absent, it must stop processing and output this specific message format, detailing which fields are missing and the impact of their absence. This is defined in the `INPUT CONTRACT` section of the system prompts.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:98-102`() - Defines the exact format for `[INPUT_MISSING]` output:
    ```
    [INPUT_MISSING]
    缺失字段：<字段名列表>
    影响：<无法完成哪部分输出>
    请补充后重新提交。
    ```
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:95-97`() - "必需字段缺失时，必须停止并输出" (When required fields are missing, must stop and output).

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## pending_confirmations

**Definition**: This term is not explicitly defined in the provided code snippets. However, based on common LLM interaction patterns and the `【待确认】` tag used in the `01_Market_Research_Agent`'s output contract, it likely refers to information or decisions that the AI agent cannot make autonomously and requires human input or confirmation. These are typically business-level details (e.g., specific company capabilities, risk appetite, final cost structures) that are outside the scope of the AI's data or reasoning.

**Implementation Context**: The `01_Market_Research_Agent` uses the `【待确认】` tag to flag such items in its output, indicating that human intervention is needed before proceeding. This ensures the AI does not overstep its bounds or make assumptions about critical business factors.

**Code Pointers**:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:137-137`() - Self-check item: "已区分 `【数据】` / `【判断】` / `【待确认】`" (Distinguished `【数据】` / `【判断】` / `【待确认】`).
*   `Agents/01_Market_Research_Agent/prompts/00_system.md:136-136`() - Defines `【待确认】` as "需要人补充的业务信息（供应链、成本、风险偏好）" (Business information requiring human input (supply chain, cost, risk preference)).

Sources:
*   `Agents/01_Market_Research_Agent/prompts/00_system.md`

## Product Brief Contract

**Definition**: A standardized YAML-based data structure (`product_brief_template.md`) that serves as the inter-module communication contract between the `03_Listing_Creative_Agent`, `04_Product_Image_Agent`, and `05_Product_Video_Agent`. It defines the essential product information, core selling points, specifications, compliance rules, and creative guidelines that must be consistently shared across these creative agents.

**Implementation Context**: The `03_Listing_Creative_Agent` produces this `product_brief`, and the `04_Product_Image_Agent` and `05_Product_Video_Agent` consume it. It includes mandatory fields (e.g., `core_selling_point`, `spec_table`) that, if missing, will cause downstream agents to refuse execution, preventing inconsistencies and ensuring a unified product message.

**Code Pointers**:
*   `Templates/product_brief_template.md:3-3`() - "这是三个模块之间的通信契约。" (This is the communication contract between three modules.)
*   `Templates/product_brief_template.md:4-4`() - "03 产出它，04 和 05 消费它。" (03 produces it, 04 and 05 consume it.)
*   `Templates/product_brief_template.md:47-47`() - "加粗的六个字段为空时，04/05 必须拒绝执行。" (When the six bolded fields are empty, 04/05 must refuse to execute.)
*   `Templates/product_brief_template.md:63-111`() - Provides the YAML structure of the `product_brief`.

### Product Brief Contract Data Flow

```mermaid
graph TD
    subgraph "Agent 03: Listing Creative"
        A[Input: Product Strategy Output] --> B(Generate Listing Content)
        B --> C{Compliance Guard}
        C --> D(Output: Product Brief Contract)
    end

    subgraph "Product Brief Contract (Templates/product_brief_template.md)"
        D -- "YAML Data Structure" --> E{core_selling_point*}
        D -- "YAML Data Structure" --> F{secondary_points*}
        D -- "YAML Data Structure" --> G{spec_table*}
        D -- "YAML Data Structure" --> H{forbidden_words*}
        D -- "YAML Data Structure" --> I{usage_scope_confirmed*}
        D -- "YAML Data Structure" --> J{package_content*}
        D -- "YAML Data Structure" --> K{warranty*}
        D -- "YAML Data Structure" --> L{...other fields}
    end

    subgraph "Agent 04: Product Image"
        M(Input: Product Brief Contract) --> N{Dependency Check}
        N -- "Missing Mandatory Fields" --> O[Error: UPSTREAM_MISSING]
        N -- "All Fields Present" --> P(Plan 9-Grid Images)
        P --> Q(Generate Image Prompts)
        Q --> R[Output: Image Prompt Pack]
    end

    subgraph "Agent 05: Product Video"
        S(Input: Product Brief Contract) --> T{Dependency Check}
        T -- "Missing Mandatory Fields" --> U[Error: UPSTREAM_MISSING]
        T -- "All Fields Present" --> V(Generate Video Script & Storyboard)
        V --> W(Generate AI Video/Voice Prompts)
        W --> X[Output: Video Pack]
    end

    D --> M
    D --> S
```
Sources:
*   `Templates/product_brief_template.md`