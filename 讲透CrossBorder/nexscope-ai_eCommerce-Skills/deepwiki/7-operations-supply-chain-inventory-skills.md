<!-- source: DeepWiki mcp.deepwiki.com · repo nexscope-ai/eCommerce-Skills · page 7 Operations, Supply Chain & Inventory Skills · fetched 2026-11-17 -->

# Operations, Supply Chain & Inventory Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [banner.png](banner.png)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)
- [warehouse-optimization/SKILL.md](warehouse-optimization/SKILL.md)
- [warehouse-optimization/evals/evals.json](warehouse-optimization/evals/evals.json)

</details>



The Operations, Supply Chain & Inventory skills provide a technical framework for managing the physical lifecycle of products. This domain covers everything from warehouse efficiency and inventory health to international supply chain logistics and fulfillment SLAs across major platforms like Amazon, Shopify, TikTok Shop, and Walmart.

## Core Operational Architecture

The system utilizes a structured diagnostic approach to identify bottlenecks in the fulfillment chain. By combining statistical formulas (such as Safety Stock calculations) with platform-specific constraints (like Amazon's IPI or TikTok Shop's shipping SLAs), these skills allow agents to act as operational consultants.

### Natural Language to Operational Logic Mapping

The following diagram illustrates how natural language queries are routed to specific code-defined workflows and calculation engines.

**Operational Routing Diagram**
```mermaid
graph TD
    User["User Prompt"] --> Router["Skill Router"]
    
    subgraph "Logic Engines"
        Audit["Audit Workflow"]
        ABC["ABC Analysis Engine"]
        Safety["Safety Stock Engine"]
        Cost["Cost Benchmark Tool"]
    end

    Router -- "Stockouts / Overstock" --> Audit
    Router -- "Prioritization" --> ABC
    Router -- "Reorder Logic" --> Safety
    Router -- "3PL vs FBA" --> Cost

    Audit --> W_OPT["warehouse-optimization/SKILL.md"]
    ABC --> W_OPT
    Safety --> W_OPT
    Cost --> SC_OPT["supply-chain-optimization skills"]
```
Sources: [warehouse-optimization/SKILL.md:98-160](), [warehouse-optimization/SKILL.md:17-30]()

## Operational Domains

### 1. Warehouse & Inventory Management
This domain focuses on the internal efficiency of storage and picking operations. It utilizes the `warehouse-optimization` skill to perform deep audits of inventory health using metrics like **Inventory Turnover Rate** and **Days of Inventory (DOI)**.

*   **ABC Analysis:** Automatically classifies SKUs into A (High Priority), B (Standard), and C (Low Priority) tiers to optimize warehouse placement and replenishment frequency.
*   **Safety Stock Engine:** Implements the statistical formula $Z \times \sigma d \times \sqrt{L}$ to calculate buffer stock based on lead time variability and desired service levels.
*   **Fulfillment Models:** Supports specialized logic for Self-Fulfillment, FBA, WFS, 3PL, and Hybrid setups.

For details, see [Warehouse Optimization & Inventory Management Skills](#7.1).

Sources: [warehouse-optimization/SKILL.md:114-144](), [warehouse-optimization/SKILL.md:145-160](), [warehouse-optimization/SKILL.md:162-180]()

### 2. Supply Chain Optimization
Supply chain skills are platform-specific, addressing the unique fee structures and logistics requirements of different marketplaces.

| Skill Name | Primary Focus | Key Metrics |
|:---|:---|:---|
| `supply-chain-optimization-amazon` | FBA Efficiency | IPI Score, Aged Inventory, Storage Fees |
| `supply-chain-optimization-shopify` | DTC Logistics | Cash Flow, 3PL Contract Terms, Shipping Zones |
| `supply-chain-optimization-tiktok` | Social Commerce | Viral Growth Scaling, Affiliate Payouts, SLAs |
| `supply-chain-optimization-walmart` | WFS Integration | Pro Seller Status, WFS Storage Limits |

For details, see [Supply Chain Optimization Skills](#7.2).

Sources: [README.md:102-108](), [warehouse-optimization/SKILL.md:198-206]()

### 3. Shipping, Returns & Fulfillment
This domain covers the "Last Mile" and "Reverse Logistics" aspects of e-commerce. It includes skills for optimizing shipping rates across carriers (UPS, FedEx, USPS, DHL) and managing the financial impact of returns.

*   **Returns Management:** Analyzes root causes of returns to reduce logistics overhead.
*   **Feed Management:** Handles the technical syndication of product data across multiple sales channels.
*   **Checkout Optimization:** Focuses on reducing friction during the fulfillment selection process at checkout.

For details, see [Shipping, Returns & Feed Management Skills](#7.3).

Sources: [README.md:123-130](), [warehouse-optimization/SKILL.md:205-206]()

## System Integration Diagram

This diagram bridges the gap between high-level operational concepts and the specific file entities that execute them within the library.

**Code Entity Space Bridge**
```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["'Calculate my reorder point'"]
        P2["'Why is my IPI score low?'"]
        P3["'Compare 3PL vs FBA'"]
    end

    subgraph "Code Entity Space"
        ROP["Reorder Point Formula"]
        IPI["IPI Diagnostic Logic"]
        Bench["Cost Benchmarks"]
        
        SKILL_W["warehouse-optimization/SKILL.md"]
        EVALS["warehouse-optimization/evals/evals.json"]
    end

    P1 --> ROP
    P2 --> IPI
    P3 --> Bench

    ROP --> SKILL_W
    IPI --> SKILL_W
    Bench --> SKILL_W
    
    SKILL_W -. "Validated by" .-> EVALS
```
Sources: [warehouse-optimization/SKILL.md:177-194](), [warehouse-optimization/evals/evals.json:6-9](), [warehouse-optimization/evals/evals.json:11-15]()

---

