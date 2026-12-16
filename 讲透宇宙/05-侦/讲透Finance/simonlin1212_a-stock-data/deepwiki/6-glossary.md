<!-- source: DeepWiki mcp.deepwiki.com · repo simonlin1212/a-stock-data · page 6 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This page provides definitions for codebase-specific terms, Chinese financial market jargon, and domain concepts used within the `a-stock-data` toolkit. It serves as a technical reference for onboarding engineers to understand the mapping between financial concepts and their programmatic implementations.

## 1. System Concepts and Architecture

### 7-Layer Architecture (七层架构)
The organizational structure of the 28 data endpoints, categorized by data type and source characteristics.
*   **Layer 1: Market Data (行情层)**: Real-time price, K-lines, and order books.
*   **Layer 2: Research Reports (研报层)**: Analyst forecasts, ratings, and PDF reports.
*   **Layer 3: Signals (信号层)**: Market sentiment, hot stocks, and capital flows.
*   **Layer 4: Capital Flow/Ownership (资金面/筹码层)**: Margin trading, block trades, and shareholder counts.
*   **Layer 5: News (新闻层)**: Real-time telegrams and stock-specific news.
*   **Layer 6: Fundamentals (基础数据)**: Financial statements and company profiles.
*   **Layer 7: Filings (公告层)**: Official exchange disclosures.
*   **Sources**: [README.md:17-30](), [SKILL.md:22-64]()

### Zero-Third-Party-Wrapper Philosophy
The design principle of avoiding intermediate libraries like `akshare` in favor of direct HTTP/TCP calls to primary data sources. This reduces points of failure and version compatibility issues (e.g., pandas 3.0 ArrowInvalid errors).
*   **Sources**: [README.md:9-9](), [README.md:202-203]()

### Market Prefix (市场前缀)
A two-letter code (`sh`, `sz`, `bj`) prepended to a 6-digit stock ticker to identify the exchange (Shanghai, Shenzhen, or Beijing).
*   **Implementation**: `get_prefix(code)` function.
*   **Sources**: [SKILL.md:121-130]()

### Ticker Normalization (代码归一化)
The process of stripping prefixes (e.g., `SH688017`) or suffixes (e.g., `000001.SZ`) to obtain a pure 6-digit numeric string for internal processing.
*   **Sources**: [SKILL.md:132-143]()

## 2. Market and Trading Jargon

### Five-Level Order Book (五档盘口)
The real-time display of the top 5 pending buy (bid) and sell (ask) prices and volumes.
*   **Implementation**: `client.quotes()` in `mootdx`.
*   **Fields**: `bid1-bid5`, `ask1-ask5`, `bid_vol1-bid_vol5`, `ask_vol1-ask_vol5`.
*   **Sources**: [SKILL.md:190-196]()

### K-Line (K线)
A candlestick chart representation of price action.
*   **Categories**: 4=Daily, 5=Weekly, 6=Monthly, 7=1min, 8=5min, 11=60min.
*   **Sources**: [SKILL.md:184-188]()

### Dragon Tiger Board (龙虎榜)
A daily report of stocks with abnormal price fluctuations, listing the top 5 buying and selling brokerage branches (營業部).
*   **Implementation**: `dragon_tiger_board()` and `eastmoney_datacenter()` with `reportName="RPT_LHB_BOARD"`.
*   **Sources**: [SKILL.md:38-39](), [CHANGELOG.md:8-8]()

### Northbound Capital (北向资金)
Capital flowing from Hong Kong into the Shanghai and Shenzhen markets (HSGT - Hong Kong-Shanghai-Shenzhen Stock Connect).
*   **Implementation**: `hsgt_realtime` (minutes) and local CSV caching for history.
*   **Sources**: [SKILL.md:35-35](), [CHANGELOG.md:63-63]()

### Margin Trading (融资融券 / 两融)
The practice of buying stocks with borrowed money (融资) or selling borrowed stocks (融券).
*   **Implementation**: `margin_trading()` via `eastmoney_datacenter()`.
*   **Sources**: [README.md:93-93](), [SKILL.md:44-44]()

## 3. Valuation and Research Terms

### Consensus EPS (一致预期)
The average Earnings Per Share forecast calculated from multiple institutional analyst reports.
*   **Implementation**: Scraped from `basic.10jqka.com.cn`.
*   **Sources**: [README.md:72-72](), [SKILL.md:30-30]()

### Forward PE (前向市盈率)
A valuation measure using the current price divided by the *estimated* future EPS (Consensus EPS).
*   **Calculation**: `Price / Consensus_EPS_CurrentYear`.
*   **Sources**: [README.md:150-150]()

### PE Digestion (PE消化)
The number of years required for a company to reach a target valuation (usually 30x PE) based on its current growth rate.
*   **Sources**: [README.md:129-129](), [CHANGELOG.md:89-89]()

### Chip Concentration (筹码集中度)
An analysis of whether a stock's shares are being concentrated among fewer holders (indicated by a decrease in `holder_num`).
*   **Implementation**: `holder_num_change()` via `eastmoney_datacenter()`.
*   **Sources**: [README.md:95-95](), [SKILL.md:46-46]()

## 4. Technical Entity Mapping

### Natural Language to Code Entity Mapping
The following diagram bridges user intent (Natural Language) to the specific Python functions and data sources defined in the codebase.

**User Intent to Code Function Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'How is the valuation?'"]
        B["'Who is buying 600519?'"]
        C["'Any new filings?'"]
        D["'What is the theme today?'"]
    end

    subgraph "Code Entity Space"
        A --> FN1["full_valuation()"]
        FN1 --> S1["tencent_quote()"]
        FN1 --> S2["ths_consensus_eps()"]

        B --> FN2["dragon_tiger_board()"]
        FN2 --> S3["eastmoney_datacenter('RPT_LHB_BOARD')"]

        C --> FN3["cninfo_filings()"]
        FN3 --> S4["cninfo.com.cn (HTTP)"]

        D --> FN4["ths_hot_reason()"]
        FN4 --> S5["10jqka.com.cn (HTTP)"]
    end
```
*   **Sources**: [README.md:127-145](), [SKILL.md:144-169](), [CHANGELOG.md:8-8]()

### Data Flow and Authentication Diagram
This diagram maps the internal data flow and the specific authentication headers required for different providers.

**Provider-Specific Protocol and Auth Map**
```mermaid
graph LR
    subgraph "System Core"
        SKILL["SKILL.md / Python Runtime"]
    end

    subgraph "External Providers"
        MOO["mootdx (TCP 7709)"]
        TEN["Tencent (HTTP GBK)"]
        EM_DC["Eastmoney Datacenter"]
        EM_PDF["Eastmoney PDF"]
        IWC["iwencai (OpenAPI)"]
    end

    SKILL -- "Quotes.factory(market='std')" --> MOO
    SKILL -- "urllib.request (No Auth)" --> TEN
    SKILL -- "eastmoney_datacenter()" --> EM_DC
    SKILL -- "Referer: 'https://data.eastmoney.com/'" --> EM_PDF
    SKILL -- "X-Claw-Auth / IWENCAI_API_KEY" --> IWC
```
*   **Sources**: [README.md:171-185](), [SKILL.md:106-115](), [SKILL.md:144-169](), [SKILL.md:175-182]()

## 5. Summary Table of Key Code Entities

| Code Symbol | Role | Source Provider | Key Parameters |
|:---|:---|:---|:---|
| `eastmoney_datacenter` | Unified helper for structured reports | Eastmoney | `reportName`, `filter` |
| `tencent_quote` | Fetches PE/PB/Cap/ChangeLimit | Tencent | `codes` (list) |
| `mootdx.quotes` | TCP client for K-lines and Ticks | 通达信 (via mootdx) | `symbol`, `category` |
| `ths_hot_reason` | Scrapes daily strong stocks + reasons | 同花顺 (THS) | None (Daily list) |
| `baidu_kline` | Daily K-line with pre-calc MAs | Baidu | `symbol`, `period` |
| `cninfo_filings` | Official exchange announcements | 巨潮 (cninfo) | `code`, `orgId` |
| `req_trace` | UUID parameter for news anti-crawl | Eastmoney | `uuid.uuid4()` |

*   **Sources**: [SKILL.md:144-169](), [SKILL.md:175-200](), [CHANGELOG.md:3-10]()