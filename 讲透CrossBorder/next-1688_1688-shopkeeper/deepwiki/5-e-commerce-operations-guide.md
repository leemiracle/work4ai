<!-- source: DeepWiki mcp.deepwiki.com · repo next-1688/1688-shopkeeper · page 5 E-commerce Operations Guide · fetched 2026-11-17 -->

# E-commerce Operations Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/faq/base.md](references/faq/base.md)
- [references/faq/platform-selection.md](references/faq/platform-selection.md)
- [references/faq/product-selection.md](references/faq/product-selection.md)

</details>



This guide provides a high-level overview of the operational knowledge base required to effectively use the `1688-shopkeeper` system for cross-platform e-commerce. It bridges the gap between technical tool execution and the strategic decisions required for successful store management.

The operational logic is stored within the `references/faq/` directory, which serves as the primary knowledge source for the AI agent when advising users on platform selection, product sourcing, and compliance.

## Operational Lifecycle Overview

The following diagram illustrates the relationship between the operational knowledge base and the system's core capabilities.

### Operations to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Operations)"
        A["Platform Selection"]
        B["Product Sourcing"]
        C["Pricing Strategy"]
        D["Compliance/After-sales"]
    end

    subgraph "Code Entity Space (System)"
        E["shops capability"]
        F["search capability"]
        G["publish capability"]
        H["shop_daily capability"]
    end

    A -->|Configures| E
    B -->|Filters| F
    C -->|Input to| G
    D -->|Monitors via| H

    subgraph "Data Storage"
        I[("references/faq/*.md")]
    end

    I -.-> A
    I -.-> B
    I -.-> C
    I -.-> D
```
**Sources:** [references/faq/platform-selection.md:1-23](), [references/faq/product-selection.md:1-48]()

---

## 5.1 Platform Selection & New Store Setup
Choosing the right downstream platform is the first step in the operational workflow. The system supports **Douyin (抖店)**, **Pinduoduo (拼多多)**, **Taobao (淘宝)**, and **Xiaohongshu (小红书)**.

*   **Douyin:** Recommended for beginners due to low entry barriers and friendly dropshipping (代发) support [references/faq/platform-selection.md:13-13]().
*   **Pinduoduo:** High volume but requires strict price control and manual adjustments [references/faq/platform-selection.md:14-14]().
*   **Xiaohongshu:** Highly dependent on content creation; suitable for visually appealing products [references/faq/platform-selection.md:12-12]().

For detailed comparison and setup milestones (such as the 30-order break-even target), see **[Platform Selection & New Store Setup](#5.1)**.

**Sources:** [references/faq/platform-selection.md:3-19](), [references/faq/base.md:21-23]()

---

## 5.2 Product Selection Strategy
The `search` capability [scripts/capabilities/search/service.py:1-20]() should be guided by specific risk-mitigation and seasonal strategies.

*   **Risk Mitigation:** Avoid high-expectation, low-price items (e.g., 10 RMB kettles) that lead to "Refund Only" disputes [references/faq/product-selection.md:7-12]().
*   **Category Focus:** Prioritize "Broad Categories" with low operational complexity like stationery and home storage, while avoiding food or apparel [references/faq/product-selection.md:44-48]().
*   **Timing:** Products should be listed 7–14 days before a holiday or seasonal node [references/faq/product-selection.md:14-16]().

For the full sourcing calendar and quality filtering criteria, see **[Product Selection Strategy](#5.2)**.

**Sources:** [references/faq/product-selection.md:1-48]()

---

## 5.3 Listing Templates & Pricing
Before using the `publish` capability [scripts/capabilities/publish/cmd.py:1-45](), users must define pricing and logistics templates to ensure profitability.

*   **Pricing Logic:** Different multipliers are applied based on the platform (e.g., higher margins for Douyin to cover ad costs vs. aggressive pricing for Pinduoduo) [references/faq/platform-selection.md:13-14]().
*   **Logistics:** Critical to verify "Distributor Free Shipping" (分销包邮) to avoid unexpected shipping losses [references/faq/product-selection.md:29-31]().

For freight template configuration and attribute setting details, see **[Listing Templates & Pricing](#5.3)**.

**Sources:** [references/faq/product-selection.md:29-31](), [references/faq/platform-selection.md:5-5]()

---

## 5.4 Fulfillment, After-Sales & Compliance
Maintaining store health requires monitoring via the `shop_daily` capability and adhering to platform rules.

*   **Fulfillment:** Standardizing on 48-hour shipping and encrypted waybills (密文面单) is required for most platforms [references/faq/product-selection.md:33-35]().
*   **After-Sales:** Tracking the "Quality Refund Rate" (品质退款率) to identify and delist problematic SKUs [references/faq/product-selection.md:37-42]().
*   **Compliance:** Ensuring content follows white-background image requirements and title optimization rules to avoid platform penalties.

For detailed procedures on handling refunds and logistics exceptions, see **[Fulfillment, After-Sales & Content Compliance](#5.4)**.

**Sources:** [references/faq/product-selection.md:33-42](), [references/faq/base.md:15-20]()

---

