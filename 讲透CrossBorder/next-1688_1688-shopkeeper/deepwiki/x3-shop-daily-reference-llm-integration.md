<!-- source: DeepWiki mcp.deepwiki.com · repo next-1688/1688-shopkeeper · extra page Shop Daily Reference & LLM Integration · fetched 2026-11-17 -->

# Shop Daily Reference & LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/capabilities/shop_daily.md](references/capabilities/shop_daily.md)

</details>



The `shop_daily` capability provides a comprehensive business intelligence report by synthesizing shop sales data, main product matrices, and market opportunities. This page documents the integration logic between raw data retrieval and the LLM-driven analyst persona used to generate professional e-commerce reports.

## Overview and Purpose

The `shop_daily` command is a read-only capability that does not require additional parameters [references/capabilities/shop_daily.md:3-11](). It orchestrates a "Fetch-Analyze-Format" pipeline to transform raw API responses into a structured Markdown report suitable for business owners.

### Key Objectives
*   **Data Synthesis**: Combines internal shop performance with external market trends [references/capabilities/shop_daily.md:40-40]().
*   **Persona-Driven Analysis**: Uses a "Senior E-commerce Data Analyst" persona to interpret data [references/capabilities/shop_daily.md:58-66]().
*   **Resilient Reporting**: Automatically switches to an `opportunities_fallback` mode if shop data is unavailable [references/capabilities/shop_daily.md:34-34]().

## Data Flow & System Integration

The integration relies on the `/1688claw/skill/workflow` endpoint with a fixed body `{"code": "shop_daily"}` [references/capabilities/shop_daily.md:11-11]().

### Integration Logic Diagram
This diagram illustrates how the `shop_daily` command interacts with the LLM via the analysis payload and handles data fallback paths.

**Shop Daily Data Processing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt: 'Show my daily report'"] --> B["LLM Agent"]
        B --> C["CLI: python3 cli.py shop_daily"]
    end

    subgraph "Code Entity Space (scripts/capabilities/shop_daily/)"
        C --> D["service.py: fetch_shop_daily_data()"]
        D --> E{"Success?"}
        E -- "Yes (200 OK)" --> F["Primary Data Path"]
        E -- "No (500/Empty)" --> G["opportunities_fallback Mode"]
        
        F --> H["Format analysis_payload"]
        G --> H
        
        H --> I["Apply Analyst Persona Template"]
    end

    subgraph "Output Generation"
        I --> J["Markdown: 店铺经营状态 (Shop Status)"]
        I --> K["Markdown: 精选商机深度洞察 (Opportunity Insights)"]
        J & K --> L["Final User Response"]
    end
```
Sources: [references/capabilities/shop_daily.md:23-34](), [references/capabilities/shop_daily.md:53-56]()

## LLM Integration: The Analyst Persona

The system uses a specific prompt template to transform the `analysis_payload` into a professional report. The persona is defined as a senior analyst with 8+ years of experience [references/capabilities/shop_daily.md:58-63]().

### Input Variables
The template requires two primary inputs mapped from the service layer:
*   `${input}`: Mapped from `data.analysis_payload.input_text` [references/capabilities/shop_daily.md:53-55]().
*   `${oppo}`: Mapped from `data.analysis_payload.oppo_text` [references/capabilities/shop_daily.md:53-55]().

### Three-Stage Output Structure
The LLM is instructed to generate the report in three distinct phases:

| Stage | Focus | Requirements |
| :--- | :--- | :--- |
| **Stage 1: Data Presentation** | Tabular Data | Must include "Shop Product Analysis Table" and "High Potential Query Recommendations" [references/capabilities/shop_daily.md:102-110](). |
| **Stage 2: Business Analysis** | Strategic Insights | Analysis of product consistency, opportunity matching, and channel suggestions [references/capabilities/shop_daily.md:111-117](). |
| **Stage 3: Sourcing Strategy** | Actionable Steps | Specific "Channel-Product Matching" and execution suggestions for short/medium term [references/capabilities/shop_daily.md:118-141](). |

Sources: [references/capabilities/shop_daily.md:102-141]()

## Constraints and Formatting Rules

To ensure professional quality and compliance with platform terminology, several constraints are enforced during the LLM generation process.

### Prohibited Terms
The output must **never** contain the following time-specific or internal platform metrics [references/capabilities/shop_daily.md:51-51](), [references/capabilities/shop_daily.md:148-148]():
*   `今日` (Today) / `昨日` (Yesterday)
*   `近7日` (Last 7 days) / `本周` (This week)
*   `GMV`

### Formatting Requirements
*   **Tables**: All product matrices and query lists must use Markdown table format [references/capabilities/shop_daily.md:144-144]().
*   **Visual Cues**: Key insights must be prefixed with the `【🔍 洞察】` tag [references/capabilities/shop_daily.md:145-145]().
*   **Main Product Matrix**: Must contain exactly three columns: `品类` (Category), `市场评估` (Market Evaluation), and `用户建议` (User Suggestions) [references/capabilities/shop_daily.md:47-47]().

## Fallback Mechanism: `opportunities_fallback`

When the primary shop data is unavailable (e.g., new shops or API errors), the system enters a fallback mode.

**Fallback Execution Logic**
```mermaid
graph LR
    subgraph "Error Handling"
        ERR["API 500 / Empty {}"] --> MODE["Set analysis_payload.mode = 'opportunities_fallback'"]
    end

    subgraph "LLM Behavior Change"
        MODE --> R1["Prohibit 'No Data' descriptions"]
        MODE --> R2["Focus on Sourcing Strategy Report"]
        MODE --> R3["Generate Channel-Strategy Match Table"]
    end
    
    R1 & R2 & R3 --> OUT["Output: Strategy Summary (P0 Queries)"]
```
Sources: [references/capabilities/shop_daily.md:34-34](), [references/capabilities/shop_daily.md:75-80](), [references/capabilities/shop_daily.md:107-110]()

### Fallback Behavior Rules
1.  **Silent Recovery**: Do not mention "fallback mode" or "data fetch failure" to the user [references/capabilities/shop_daily.md:76-76]().
2.  **Encouragement**: If sales are zero, output a natural, encouraging phrase instead of an empty table [references/capabilities/shop_daily.md:45-46]().
3.  **Strategy Focus**: Shift focus to "What to sell" and "Which channel to test first" [references/capabilities/shop_daily.md:79-79]().

Sources: [references/capabilities/shop_daily.md:34-141]()

---

