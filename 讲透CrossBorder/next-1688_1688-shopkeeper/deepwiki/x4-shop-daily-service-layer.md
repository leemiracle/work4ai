<!-- source: DeepWiki mcp.deepwiki.com · repo next-1688/1688-shopkeeper · extra page Shop Daily Service Layer · fetched 2026-11-17 -->

# Shop Daily Service Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/capabilities/shop_daily/service.py](scripts/capabilities/shop_daily/service.py)

</details>



The Shop Daily Service Layer, implemented in `scripts/capabilities/shop_daily/service.py`, provides the logic for the "Shop Daily Report" capability. It serves as a sophisticated data orchestration engine that fetches, normalizes, and analyzes performance metrics across multiple e-commerce channels (Douyin, Pinduoduo, Taobao, Xiaohongshu) to generate both structured JSON payloads and human-readable Markdown reports.

Sources: [scripts/capabilities/shop_daily/service.py:1-7]()

## Data Normalization Pipeline

The service layer manages the variability of upstream data through a robust normalization pipeline. Since shop data can originate from different user inputs or API responses, the system uses a fuzzy key-matching strategy to extract core metrics.

### Key Extraction Strategy
The system defines sets of potential keys for various metrics to ensure compatibility with diverse data schemas:
*   **GMV (Gross Merchandise Volume):** Uses `GMV_DAY_KEYS`, `GMV_7D_KEYS`, and generic `GMV_KEYS` (e.g., `gmv_1`, `yesterday_gmv`, `pay_gmv`) [scripts/capabilities/shop_daily/service.py:42-44]().
*   **Quantity (QTY):** Uses `QTY_DAY_KEYS` and `QTY_7D_KEYS` to track active item counts [scripts/capabilities/shop_daily/service.py:45-46]().
*   **Growth (DoD/WoW):** Uses `DOD_KEYS` (Day-on-Day) and `WOW_KEYS` (Week-on-Week) to identify growth percentages [scripts/capabilities/shop_daily/service.py:47-62]().

### Normalization Logic
The function `_normalize_channel_record` serves as the primary entry point for processing raw data objects. It performs the following:
1.  **Channel Resolution:** Maps various string inputs (e.g., "pdd", "淘宝") to a canonical channel ID using `CHANNEL_ALIASES` [scripts/capabilities/shop_daily/service.py:27-39]().
2.  **Numeric Cleaning:** `_safe_float` strips currency symbols ("元"), percentage signs ("%"), and handles Chinese punctuation [scripts/capabilities/shop_daily/service.py:140-155]().
3.  **Percentage Standardization:** `_normalize_percent` ensures that growth rates are represented as percentages (e.g., converting `0.05` to `5.0`) [scripts/capabilities/shop_daily/service.py:158-170]().

Sources: [scripts/capabilities/shop_daily/service.py:129-239]()

## Channel Profiling & Scoring Engine

The service provides strategic context to the raw data by applying channel-specific profiles and a "Platform Bonus" scoring system.

### Profiling Engine
The `CHANNEL_PROFILES` dictionary provides qualitative descriptions of each platform's characteristics, which are used to enrich the final report:
*   **Pinduoduo:** Price-sensitive, high-cost performance [scripts/capabilities/shop_daily/service.py:99]().
*   **Xiaohongshu:** Lifestyle-driven, high aesthetic value [scripts/capabilities/shop_daily/service.py:102]().

### Platform Bonus Logic
The `PLATFORM_BONUS` matrix defines the synergy between the source platform (where an opportunity is found) and the target channel (where the user's shop is located).
*   **Logic:** If a user is selling on **Pinduoduo**, opportunities sourced from **1688** receive a high bonus (+6), while **Taobao** sources receive a lower bonus (+2) [scripts/capabilities/shop_daily/service.py:119]().
*   **Purpose:** This weighting helps prioritize product recommendations that best fit the specific "vibe" and consumer base of the target shop.

Sources: [scripts/capabilities/shop_daily/service.py:98-123]()

## Opportunity Enrichment & Fallback

A core feature of the Shop Daily service is its ability to link a shop's underperforming categories to current market opportunities.

### Fuzzy Matching & Enrichment
When the system identifies a `low_sales_category` [scripts/capabilities/shop_daily/service.py:64-72](), it attempts to enrich this with market data:
1.  **Trend Integration:** Calls `fetch_trend` to get search heat and competition levels [scripts/capabilities/shop_daily/service.py:17]().
2.  **Opportunity Matching:** Uses `SequenceMatcher` [scripts/capabilities/shop_daily/service.py:7]() to perform fuzzy matching between the shop's categories and the hotlist fetched via `fetch_opportunities` [scripts/capabilities/shop_daily/service.py:14]().

### Local Search Fallback
If no active opportunities are found via the API, the system implements a fallback handler that scans `SEARCH_DATA_DIR` [scripts/capabilities/shop_daily/service.py:11](). It looks for local search snapshots to provide the user with "recent search history" as a proxy for market interest.

### Entity Relationship Diagram
The following diagram illustrates how the `shop_daily` service orchestrates data from other system capabilities.

**Shop Daily Data Flow**
```mermaid
graph TD
    SD_SERVICE["scripts/capabilities/shop_daily/service.py"]
    
    subgraph External_Capabilities ["External Capabilities"]
        OPP_S["capabilities.opportunities.service:fetch_opportunities"]
        TRD_S["capabilities.trend.service:fetch_trend"]
        SHP_S["capabilities.shops.service:check_shop_status"]
    end
    
    subgraph Data_Normalization ["Normalization Pipeline"]
        NORM_CH["_normalize_channel_record"]
        SAFE_F["_safe_float"]
        NORM_P["_normalize_percent"]
    end
    
    SD_SERVICE --> SHP_S
    SD_SERVICE --> OPP_S
    SD_SERVICE --> TRD_S
    
    OPP_S --> NORM_CH
    TRD_S --> NORM_CH
    
    NORM_CH --> SAFE_F
    NORM_CH --> NORM_P
    
    SD_SERVICE --> FB["Local Search Fallback (SEARCH_DATA_DIR)"]
```
Sources: [scripts/capabilities/shop_daily/service.py:11-17](), [scripts/capabilities/shop_daily/service.py:211-239]()

## Health Score Calculation

The service calculates a "Health Score" for each shop channel to provide an at-a-glance status.

| Component | Logic | Weighting / Factors |
| :--- | :--- | :--- |
| **Data Completeness** | `_score` in `_normalize_channel_record` | Count of non-null metrics (GMV, QTY, DoD, WoW) [scripts/capabilities/shop_daily/service.py:237](). |
| **Growth Bonus** | Positive DoD/WoW | Adds to the perceived health if growth is > 0 [scripts/capabilities/shop_daily/service.py:219-220](). |
| **Opportunity Match** | Category alignment | Higher scores for shops with categories matching high-heat trends [scripts/capabilities/shop_daily/service.py:82-88](). |

Sources: [scripts/capabilities/shop_daily/service.py:211-239](), [scripts/capabilities/shop_daily/service.py:82-88]()

## Output Generation

The service produces two distinct outputs: a structured Analysis Payload and a formatted Markdown Report.

### Markdown Generation
The report is structured into three sections:
1.  **Performance Overview:** A Markdown table displaying GMV, QTY, and growth rates for all active channels.
2.  **Channel Analysis:** Detailed breakdown using `CHANNEL_PROFILES` to explain platform-specific performance.
3.  **Opportunity Recommendations:** A list of "Actionable Insights" based on fuzzy-matched trends and price-band opportunities [scripts/capabilities/shop_daily/service.py:90-96]().

### Code-to-Entity Mapping
This diagram maps the logical report sections to the internal Python constants and functions responsible for their data.

**Report Component Mapping**
```mermaid
graph LR
    subgraph UI_Sections ["Markdown Report Sections"]
        S1["Performance Table"]
        S2["Channel Strategy"]
        S3["Market Opportunities"]
    end

    subgraph Code_Entities ["Service Layer Entities"]
        C1["GMV_KEYS / QTY_KEYS"]
        C2["CHANNEL_PROFILES"]
        C3["QUERY_HINTS / PLATFORM_BONUS"]
        F1["_fmt_currency / _fmt_percent"]
    end

    C1 --> S1
    F1 --> S1
    C2 --> S2
    C3 --> S3
```
Sources: [scripts/capabilities/shop_daily/service.py:41-62](), [scripts/capabilities/shop_daily/service.py:98-123](), [scripts/capabilities/shop_daily/service.py:172-183]()

---

