<!-- source: DeepWiki mcp.deepwiki.com · repo fleixweb/superleads · page 3 Research Routes · fetched 2026-11-17 -->

# Research Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/advanced_gate_tests.py](evals/advanced_gate_tests.py)
- [evals/cases/customer_background_research_cases.json](evals/cases/customer_background_research_cases.json)
- [evals/cases/product_market_analysis_cases.json](evals/cases/product_market_analysis_cases.json)
- [evals/run_customer_background_research_evals.py](evals/run_customer_background_research_evals.py)
- [scripts/background_report.py](scripts/background_report.py)
- [scripts/export_product_market_workbook.py](scripts/export_product_market_workbook.py)
- [scripts/validate_product_market_analysis.py](scripts/validate_product_market_analysis.py)
- [shared/references/batch-discovery-execution.md](shared/references/batch-discovery-execution.md)
- [shared/references/using-superleads-formal-delivery.md](shared/references/using-superleads-formal-delivery.md)
- [shared/schemas/product-market-analysis.schema.json](shared/schemas/product-market-analysis.schema.json)
- [tests/test_superleads_skill_exposure.py](tests/test_superleads_skill_exposure.py)

</details>



## Purpose and Scope

The Superleads skill suite classifies natural-language foreign-trade inquiries into three core business routes. Each route governs a specific operational scope, evidence rigor, and output schema, ranging from multi-entity prospect discovery to single-entity due diligence and product-market compliance analysis. 

This page serves as a high-level overview of the three research routes. For granular implementation details, execution budgets, and validation rules, refer to the respective child pages:
- [Bulk Customer Development](#3.1)
- [Customer Background Research](#3.2)
- [Product Outbound Market Analysis](#3.3)

```mermaid
graph TD
    classDef default stroke:#000,fill:none,stroke-width:2px;
    
    Intake["User Intake Intent"] --> RouteMap["route_superleads_intake.py classify()"]
    
    RouteMap -->|Bulk Prospect Query| Bulk["Bulk Customer Development (L1/L2)"]
    RouteMap -->|Single Company Due Diligence| Background["Customer Background Research"]
    RouteMap -->|Trade / Tariff / Market Query| Market["Product Outbound Market Analysis"]

    Bulk --> R1["shared/references/batch-discovery-execution.md"]
    Background --> R2["evals/cases/customer_background_research_cases.json"]
    Market --> R3["scripts/validate_product_market_analysis.py"]

    class Intake,RouteMap,Bulk,Background,Market,R1,R2,R3 default;
```
*Sources: [shared/references/batch-discovery-execution.md:1-56](), [evals/cases/customer_background_research_cases.json:1-35](), [scripts/validate_product_market_analysis.py:1-40]() *

---

## 3.1 Bulk Customer Development

The Bulk Customer Development route handles multi-entity prospect discovery by product, keyword, and market scope. It operates across two primary tiers: an L1 fast candidate pool and an L2 standard development list [shared/references/batch-discovery-execution.md:57-125](). 

L1 delivers a lightweight candidate pool with bounded search operations, recording `business_relevance_status` and basic public links without performing exhaustive contact attribution [shared/references/batch-discovery-execution.md:57-71](). When upgraded to L2 (`深度核验` / `标准开发名单`), the engine enforces full-list contact intelligence collection, `UnassignedContactLead` tracking for ambiguous attribution, and interim batch delivery [shared/references/batch-discovery-execution.md:108-125]().

For detailed mechanics on candidate pool thresholds, interim batch budgets, L1/L2 templates, and execution state management, see [Bulk Customer Development](#3.1).

Sources: [shared/references/batch-discovery-execution.md:1-125]()

---

## 3.2 Customer Background Research

The Customer Background Research route executes single-entity due diligence, isolating investigations to a target company, brand, or domain without leaking unrelated bulk prospects [evals/cases/customer_background_research_cases.json:1-70](). 

The route organizes evidence around coverage groups (A through F) and the strict evidence skeleton (`Source`, `Observation`, `Claim`, `Entity`, `ContactPoint`) implemented in `scripts/background_report.py` [scripts/background_report.py:23-30](). It handles `suspected_trade_records` as conditional third-party data tables that require manual confirmation rather than raw factual claims [evals/cases/customer_background_research_cases.json:100-130]().

For detailed coverage group breakdowns, evidence skeleton rules, and evaluation test cases, see [Customer Background Research](#3.2).

```mermaid
graph TD
    classDef default stroke:#000,fill:none,stroke-width:2px;

    Target["Single-Entity Target"] --> Script["scripts/background_report.py"]
    Script --> Evidence["Evidence Skeleton (Source/Observation/Claim/Entity)"]
    Evidence --> Sheets["Background Sheets (客户一眼看懂, 关联方, 来源)"]
    Sheets --> Trade["suspected_trade_records (Conditional)"]

    class Target,Script,Evidence,Sheets,Trade default;
```
*Sources: [scripts/background_report.py:1-30](), [evals/cases/customer_background_research_cases.json:100-130]() *

Sources: [scripts/background_report.py:1-35](), [evals/cases/customer_background_research_cases.json:1-131]()

---

## 3.3 Product Outbound Market Analysis

The Product Outbound Market Analysis route evaluates cross-border trade premises, tariff schedules, certification requirements, and logistics constraints via `ProductMarketAnalysisGraph` [shared/schemas/product-market-analysis.schema.json:1-22](). 

The route utilizes `TradePremise` geopolitical roles, structured matrix sheets, and boundary validation scripts (`scripts/validate_product_market_analysis.py`) to block unauthorized evidence upgrades or value judgments [scripts/validate_product_market_analysis.py:1-10](). Workbook export is handled by `scripts/export_product_market_workbook.py` [scripts/export_product_market_workbook.py:1-10]().

For detailed source planning, evidence boundary rules (corroboration, freshness, authority, origin proof), matrix sheet specifications, and validation fixtures, see [Product Outbound Market Analysis](#3.3).

Sources: [shared/schemas/product-market-analysis.schema.json:1-22](), [scripts/validate_product_market_analysis.py:1-15](), [scripts/export_product_market_workbook.py:1-15]()

---

