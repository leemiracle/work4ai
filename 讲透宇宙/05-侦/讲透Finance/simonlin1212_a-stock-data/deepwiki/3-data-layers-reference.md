<!-- source: DeepWiki mcp.deepwiki.com · repo simonlin1212/a-stock-data · page 3 Data Layers Reference · fetched 2026-11-12 -->

# Data Layers Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This page provides a high-level overview of the 7-layer data architecture and the 28 specific endpoints integrated into the `a-stock-data` toolkit. The system is designed with a "zero-third-party-wrapper" philosophy, preferring direct HTTP API calls or raw TCP protocols to ensure stability and transparency.

The toolkit consolidates data from 13 distinct providers into a unified interface suitable for AI assistants like Claude Code, Codex, and OpenClaw [README.md:1-13]().

### 7-Layer Architecture Overview

The architecture is structured to provide a full-stack view of the A-share market, ranging from millisecond-level price action to long-term fundamental filings.

| Layer | Primary Providers | Key Data Types |
|:---|:---|:---|
| **1. Market Data** | mootdx, Tencent, Baidu | K-lines, L2 Quotes, PE/PB, Market Cap |
| **2. Research Reports** | Eastmoney, THS, iwencai | Analyst Ratings, EPS Forecasts, PDF Reports |
| **3. Signals** | THS, Baidu, Eastmoney | Hot Stocks, Northbound Flow, Concept Blocks |
| **4. Capital & Ownership** | Eastmoney Datacenter | Margin Trading, Block Trades, Shareholder Counts |
| **5. News** | Eastmoney, CLS | Stock News, Flash Telegrams, Global News |
| **6. Fundamentals** | mootdx, Sina, Eastmoney | Financial Statements, F10 Profiles, EPS/ROE |
| **7. Filings** | cninfo, mootdx | Official Announcements, PDF Filings |

**Sources:** [README.md:19-30](), [SKILL.md:22-64]()

---

### Data Entity Relationship Diagram
The following diagram illustrates how natural language concepts map to specific code entities and data providers within the system.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Is this stock cheap?'"]
        B["'What are the hot themes?'"]
        C["'Show me the money flow'"]
    end

    subgraph "Code Entity Space (SKILL.md)"
        A -->|Valuation Workflow| F1["full_valuation()"]
        F1 -->|Provider: Tencent| E1["tencent_quote()"]
        F1 -->|Provider: THS| E2["ths_consensus_eps()"]

        B -->|Signal Layer| F2["ths_hot_reason()"]
        F2 -->|Provider: THS| E3["'http://search.10jqka.com.cn'"]

        C -->|Capital Layer| F3["eastmoney_fund_flow_minute()"]
        F3 -->|Provider: Eastmoney| E4["'push2.eastmoney.com'"]
    end

    E1 -.->|File| S1["SKILL.md:204-250"]
    E2 -.->|File| S2["SKILL.md:320-350"]
    E3 -.->|File| S3["SKILL.md:370-390"]
    E4 -.->|File| S4["SKILL.md:445-470"]
```
**Sources:** [SKILL.md:204-250](), [SKILL.md:320-350](), [SKILL.md:370-390](), [SKILL.md:445-470]()

---

### Layer Summaries

#### [Layer 1: Market Data (行情层)](#3.1)
This layer handles high-frequency and real-time data. It utilizes `mootdx` for TCP-based price and volume data [SKILL.md:175-200]() and Tencent Finance for valuation metrics like PE (TTM) and PB [SKILL.md:204-250]().
*   **Key Function:** `tencent_quote()`, `client.bars()`.
*   **Details:** See [Layer 1: Market Data (行情层)](#3.1).

#### [Layer 2: Research Reports (研报层)](#3.2)
Focuses on institutional perspectives. It includes PDF downloads with `Referer` spoofing for Eastmoney [SKILL.md:280-315]() and natural language semantic search via the `iwencai` API [SKILL.md:355-365]().
*   **Key Function:** `eastmoney_report_list()`, `iwencai_search()`.
*   **Details:** See [Layer 2: Research Reports (研报层)](#3.2).

#### [Layer 3: Signals (信号层)](#3.3)
Captures market sentiment and momentum. It tracks "Hot Stocks" from THS [SKILL.md:370-390]() and real-time Northbound (HSGT) flows [SKILL.md:395-430]().
*   **Key Function:** `ths_hot_reason()`, `hsgt_realtime()`.
*   **Details:** See [Layer 3: Signals (信号层)](#3.3).

#### [Layer 4: Capital Flow and Ownership (资金面/筹码层)](#3.4)
New in V3.0, this layer tracks professional money movement. It utilizes a unified `eastmoney_datacenter()` helper [SKILL.md:154-169]() to fetch margin trading and shareholder concentration data [SKILL.md:545-620]().
*   **Key Function:** `margin_trading()`, `holder_num_change()`.
*   **Details:** See [Layer 4: Capital Flow and Ownership (资金面/筹码层)](#3.4).

#### [Layer 5: News (新闻层)](#3.5)
Provides textual context for price moves. It includes real-time flash news from CLS [SKILL.md:650-670]() and global financial news from Eastmoney [SKILL.md:675-695]().
*   **Key Function:** `cls_flash_news()`, `eastmoney_global_news()`.
*   **Details:** See [Layer 5: News (新闻层)](#3.5).

#### [Layer 6 & 7: Fundamentals and Filings (基础数据 + 公告层)](#3.6)
Covers static company data and regulatory filings. It retrieves financial "Triple Tables" (Balance, Income, Cash Flow) from Sina [SKILL.md:730-760]() and official announcements from Cninfo [SKILL.md:765-795]().
*   **Key Function:** `sina_financial_statements()`, `cninfo_announcements()`.
*   **Details:** See [Layer 6 & 7: Fundamentals and Filings (基础数据 + 公告层)](#3.6).

---

### Data Provider Interaction Map
This diagram shows how the core `SKILL.md` script interacts with various external endpoints.

**Protocol and Provider Map**
```mermaid
graph LR
    subgraph "a-stock-data Skill"
        Core["SKILL.md"]
    end

    subgraph "TCP Layer (Port 7709)"
        Moot["mootdx.Quotes"]
    end

    subgraph "HTTP/JSON Layer"
        EM["Eastmoney Datacenter"]
        THS["THS/iwencai"]
        Ten["Tencent Finance"]
    end

    Core -->|client.quotes| Moot
    Core -->|eastmoney_datacenter()| EM
    Core -->|iwencai_search()| THS
    Core -->|tencent_quote()| Ten

    style Moot stroke-dasharray: 5 5
```
**Sources:** [SKILL.md:154-169](), [SKILL.md:180-182](), [SKILL.md:204-230](), [SKILL.md:355-365]()

---

