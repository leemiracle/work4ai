# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



`a-stock-data` is a full-stack data toolkit designed specifically for AI programming assistants (such as Claude Code, Codex, and OpenClaw). It provides a unified interface to A-share market data by consolidating 28 endpoints across 13 distinct data sources into a single, self-contained Skill file.

The project follows a **zero-third-party-wrapper philosophy**. While many tools rely on intermediate libraries like `akshare`, `a-stock-data` connects directly to underlying HTTP APIs and TCP streams. This eliminates middle-layer bugs, improves performance, and gives AI assistants full visibility into the raw data structures.

## Target Audience
- **Quant Researchers & Traders**: Who need low-latency access to K-lines, Level-2 quotes, and capital flow data without IP bans.
- **AI Developers**: Who want to empower LLMs with real-time financial context, valuation frameworks, and research capabilities.
- **Financial Analysts**: Who require automated report retrieval (PDFs), consensus EPS tracking, and shareholder concentration analysis.

## How it Works as an AI Skill
The core of the project is the `SKILL.md` file. This file is a structured Markdown document containing embedded Python logic. When placed in an AI assistant's skill directory, the assistant reads the documentation and gains the "capability" to execute the Python snippets to fetch financial data.

- **Activation**: Triggered by natural language queries like "Evaluate 600519" or "Show me today's Northbound capital flow" [SKILL.md:66-88]().
- **Execution**: The assistant runs the embedded code using local dependencies (`mootdx`, `requests`, `pandas`, `stockstats`) [SKILL.md:93-102]().
- **Intelligence**: Built-in workflows allow the AI to chain multiple endpoints (e.g., fetching a price from Tencent, then consensus EPS from THS to calculate a forward PEG ratio) [README.md:146-153]().

Sources: [README.md:1-13](), [SKILL.md:1-20]()

---

## 7-Layer Architecture
The toolkit is organized into seven functional layers, ensuring that every aspect of market analysis—from raw ticks to fundamental filings—is covered.

| Layer | Primary Sources | Key Data Points |
| :--- | :--- | :--- |
| **1. Market (行情)** | `mootdx`, Tencent, Baidu | K-lines, L2 Quotes, PE/PB, Market Cap |
| **2. Research (研报)** | Eastmoney, THS, iwencai | Analyst Reports, PDF Downloads, Consensus EPS |
| **3. Signals (信号)** | THS, Baidu, Eastmoney | Hot Stocks, Northbound Flow, Concept Blocks |
| **4. Capital (资金)** | Eastmoney Datacenter | Margin Trading, Block Trades, Shareholder Changes |
| **5. News (新闻)** | Eastmoney, CLS | Stock News, 24/7 Flash Bulletins, Global News |
| **6. Fundamentals (基础)** | `mootdx`, Sina, Eastmoney | Financial Statements (3 Sheets), F10 Profiles |
| **7. Filings (公告)** | cninfo (巨潮), `mootdx` | Full-text Corporate Announcements |

### System Mapping: Natural Language to Code Entities

The following diagram bridges the gap between user intent (Natural Language) and the specific code entities defined in `SKILL.md`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Evaluate Stock 600519'"]
        UserIntent2["'Find Research Reports'"]
    end

    subgraph "Code Entity Space (SKILL.md)"
        direction LR
        FuncVal["full_valuation()"]
        FuncEM["eastmoney_datacenter()"]
        FuncTen["tencent_quote()"]
        FuncMoot["Quotes.factory()"]
        
        subgraph "Internal Helpers"
            Helper1["get_prefix()"]
            Helper2["ticker_normalization"]
        end
    end

    UserIntent -->|Triggers| FuncVal
    FuncVal -->|Uses| FuncTen
    FuncVal -->|Uses| FuncMoot
    UserIntent2 -->|Triggers| FuncEM
    FuncEM -->|Requires| Helper1
```
Sources: [README.md:17-30](), [SKILL.md:22-64](), [SKILL.md:122-130](), [SKILL.md:154-169]()

---

## Data Source Priority and Connectivity
Reliability is managed through a tiered priority system. `mootdx` (TCP) is the primary source for price data due to its low IP-ban risk, while HTTP sources are used for specialized metadata.

```mermaid
graph TD
    subgraph "High Priority (TCP/Binary)"
        MootDX["mootdx (Port 7709)"]
    end

    subgraph "Medium Priority (HTTP/JSON)"
        Tencent["Tencent Finance (GBK)"]
        EM["Eastmoney push2/datacenter"]
        IWC["iwencai (OpenAPI + X-Claw)"]
    end

    subgraph "Low Priority (Scraping/HTML)"
        THS["THS basic.10jqka"]
        Sina["Sina quotes.sina.cn"]
    end

    MootDX ---|Primary: K-lines/Ticks| DataFlow[("Integrated Data Set")]
    Tencent ---|Primary: Valuation/Caps| DataFlow
    EM ---|Primary: Capital/Signals| DataFlow
```
Sources: [README.md:169-185](), [SKILL.md:104-105]()

---

## Child Pages

For detailed implementation and history, refer to the following sub-pages:

*   **[Getting Started](#1.1)**: Step-by-step setup guide for `mootdx`, `pandas`, and environment variables like `IWENCAI_API_KEY`.
*   **[Version History and Migration Guide](#1.2)**: Details on the transition to V3.1, including the removal of `akshare` and the replacement of broken Baidu PAE endpoints with Eastmoney `push2`.

---
*Author: Simon Lin (Simon林)*
*Last Verified: 2026-05-19* [README.md:7](), [SKILL.md:14]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



The **a-stock-data** toolkit is a self-contained skill designed for AI programming assistants (such as Claude Code, Codex, and OpenClaw). It provides a 7-layer architecture covering 28 data endpoints across 13 distinct data sources, prioritizing direct HTTP API connections to eliminate middle-layer dependencies like `akshare` [README.md:1-13]().

This page provides a comprehensive guide to setting up the environment, installing dependencies, and activating the skill within your AI workflow.

## Environment Setup

The toolkit requires Python and several key libraries for data fetching, processing, and technical analysis.

### 1. Install Dependencies
V3.0 and later versions have removed the `akshare` dependency to reduce points of failure and version conflicts [README.md:9-10](). Install the required packages via pip:

```bash
pip install mootdx requests pandas stockstats
```

| Dependency | Purpose |
| :--- | :--- |
| `mootdx` | Provides TCP connectivity (Port 7709) for real-time market quotes and K-line data [SKILL.md:99-99](). |
| `requests` | Handles all direct HTTP API calls to sources like Eastmoney, Tencent, and Sina [SKILL.md:100-100](). |
| `pandas` | Used for data manipulation and parsing HTML tables (e.g., Sina financial statements) [SKILL.md:101-101](). |
| `stockstats` | Calculates technical indicators such as RSI, MACD, and Bollinger Bands [SKILL.md:102-102](). |

Sources: [README.md:46-48](), [SKILL.md:93-102]()

### 2. Configure iwencai API Key
While 12 of the 13 data sources are free and require no authentication, the **iwencai NL search** endpoint (used for semantic research report retrieval) requires an API Key [README.md:117-119]().

1. Apply for a key at [iwencai SkillHub](https://www.iwencai.com/skillhub).
2. Set the following environment variables:

```bash
export IWENCAI_API_KEY="your_key_here"
export IWENCAI_BASE_URL="https://openapi.iwencai.com"
```

Sources: [SKILL.md:106-115]()

## Installation and Activation

The toolkit is delivered as a single `SKILL.md` file that contains both structured documentation and embedded Python logic.

### For Claude Code Users
Claude Code automatically detects skills located in specific directories.

1. **Create the skill directory:**
   ```bash
   mkdir -p ~/.claude/skills/a-stock-data
   ```
2. **Download the SKILL.md file:**
   ```bash
   curl -o ~/.claude/skills/a-stock-data/SKILL.md \
     https://raw.githubusercontent.com/simonlin1212/a-stock-data/main/SKILL.md
   ```
3. **Activation:** Launch Claude Code and use a natural language prompt such as "Check the valuation for 600519." The assistant will recognize the intent and execute the embedded Python code [README.md:38-50]().

### For Codex / OpenClaw Users
Since these tools may not use the `~/.claude/skills` directory structure, you can paste the contents of `SKILL.md` directly into your system prompt or project context file. The embedded Python blocks are designed to be extracted and executed by the LLM's runtime environment [README.md:52-52]().

Sources: [README.md:34-52](), [SKILL.md:20-20]()

## System Data Flow

The following diagram illustrates how a natural language request from a user is transformed into a code execution flow within the `a-stock-data` ecosystem.

### Natural Language to Code Entity Mapping
Title: Request Resolution and Entity Execution
```mermaid
graph TD
    User["User Prompt (e.g., '688017 Valuation')"] -- "Trigger" --> AI["AI Assistant (Claude/Codex)"]
    AI -- "Identify Intent" --> SkillFile["SKILL.md Context"]
    
    subgraph "Code Entity Space"
        SkillFile -- "Call" --> TQ["tencent_quote()"]
        SkillFile -- "Call" --> EDC["eastmoney_datacenter()"]
        SkillFile -- "Call" --> MDX["mootdx.quotes.Quotes"]
    end
    
    TQ -- "HTTP GET (GBK)" --> Tencent["Tencent Finance API"]
    EDC -- "HTTP GET" --> EM["Eastmoney Datacenter"]
    MDX -- "TCP 7709" --> TDX["TongDaXin Server"]

    Tencent -- "PE/PB/Mcap" --> Result["Aggregated Data Result"]
    EM -- "Margin/Dividend" --> Result
    TDX -- "K-Lines/Quotes" --> Result
    
    Result -- "Response" --> User
```
Sources: [SKILL.md:175-200](), [SKILL.md:204-232](), [SKILL.md:154-169]()

## Core Implementation Logic

The toolkit relies on several helper functions to ensure data consistency across different providers.

### Ticker Normalization
Most endpoints require a 6-digit code, but some require market prefixes (`sh`, `sz`, `bj`). The `get_prefix()` function handles this derivation [SKILL.md:122-130]().

| Input Format | Normalized Code | Prefix Used |
| :--- | :--- | :--- |
| `688017.SH` | `688017` | `sh` |
| `SZ000001` | `000001` | `sz` |
| `832000` | `832000` | `bj` |

### Unified Data Fetching
The `eastmoney_datacenter()` function is a critical utility that abstracts the complexity of Eastmoney's web APIs for Dragon Tiger lists, lockup releases, and margin trading [SKILL.md:154-169]().

Title: Eastmoney Datacenter Data Flow
```mermaid
sequenceDiagram
    participant S as SKILL.md (Logic)
    participant H as eastmoney_datacenter()
    participant E as datacenter-web.eastmoney.com
    
    S->>H: report_name="FD_CHIP_STATISTICS", filter="600519"
    H->>E: GET /api/data/v1/get?reportName=...&filter=...
    E-->>H: JSON Response (result.data)
    H-->>S: List of Dicts (Normalized)
```
Sources: [SKILL.md:144-169](), [SKILL.md:132-143]()

---

# Page: Version History and Migration Guide

# Version History and Migration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



This page documents the iterative evolution of the `a-stock-data` toolkit. It tracks the architectural shifts from a 5-layer internal tool to the current 7-layer full-stack data solution, highlighting the "zero-third-party-wrapper" philosophy and providing specific migration paths for breaking changes.

## Version Evolution Summary

The project has transitioned from relying on aggregate libraries to direct HTTP/TCP communication with primary data providers to ensure stability and reduce token overhead for AI assistants.

| Version | Layers | Endpoints | Major Theme | Key Changes |
| :--- | :--- | :--- | :--- | :--- |
| **v1.0** | 5 | 13 | Initial Prototype | Basic Market/Report/News/Fundamentals/Announcements. [CHANGELOG.md:93-99]() |
| **v2.0/2.1**| 6 | 20 | Signal Integration | Added THS Hot Stocks, Northbound Capital, and Local Caching. [CHANGELOG.md:52-81]() |
| **v3.0** | 7 | 28 | **Breaking Change** | Removed `akshare`; added Capital Flow/Ownership Layer. [CHANGELOG.md:22-35]() |
| **v3.1** | 7 | 28 | Maintenance/Fixes | Replaced 4 broken endpoints; fixed Global News & Cninfo. [CHANGELOG.md:3-10]() |

Sources: [CHANGELOG.md:1-99](), [README.md:19-30]()

---

## v3.1: Maintenance and Endpoint Replacement

Released on 2026-05-19, this version focuses on repairing broken upstream APIs and unifying data sources.

### Key Fixes and Replacements
*   **Capital Flow Unification**: The Baidu PAE `fundflow` and `fundsortlist` endpoints were deprecated by the provider. They have been replaced by the Eastmoney `push2` minute-level flow API via `eastmoney_fund_flow_minute()`. [CHANGELOG.md:6]()
*   **Report Name Updates**: Internal report IDs for Block Trades and Dragon Tiger Board were updated in the Eastmoney Datacenter. [CHANGELOG.md:7-8]()
*   **Authentication Requirements**:
    *   **Eastmoney Global News**: Now requires a `req_trace` (UUID) parameter to prevent 403 errors. [CHANGELOG.md:9]()
    *   **Cninfo (巨潮)**: The `stock` parameter format changed from `{code},{plate}` to `{code},{orgId}` (e.g., `600519,gssh0600519`). [CHANGELOG.md:10]()

### Implementation Mapping: v3.1 Logic Flow
The following diagram illustrates how the system handles the new authentication and data source requirements.

**Diagram: v3.1 Data Acquisition Logic**
```mermaid
graph TD
    subgraph "Request Layer"
        A["AI Assistant Call"] -- "Ticker (e.g. 600519)" --> B["get_prefix(ticker)"]
        B -- "SH/SZ/BJ" --> C["Endpoint Dispatcher"]
    end

    subgraph "Provider Logic (v3.1 Updates)"
        C -- "Global News" --> D["np-weblist API"]
        D -- "Inject UUID" --> E["req_trace Parameter"]
        
        C -- "Announcements" --> F["Cninfo API"]
        F -- "Map Code to orgId" --> G["{code},{orgId} Format"]
        
        C -- "Fund Flow" --> H["Eastmoney push2"]
        H -- "Minute-level" --> I["eastmoney_fund_flow_minute()"]
    end

    subgraph "Output"
        E --> J["JSON Response"]
        G --> J
        I --> J
    end
```
Sources: [CHANGELOG.md:3-19](), [README.md:157-165]()

---

## v3.0: The "Zero-Wrapper" Breaking Change

The most significant architectural shift occurred in v3.0 (2026-05-17), where the `akshare` dependency was completely removed.

### Why Remove Akshare?
1.  **Stability**: Direct HTTP calls avoid intermediate bugs and version conflicts (e.g., Pandas 3.0 ArrowInvalid errors). [README.md:202-203]()
2.  **Performance**: Reduced overhead and faster execution for AI environments. [CHANGELOG.md:25-26]()
3.  **Control**: Direct access to raw JSON/Protobuf allows for better error handling of provider-specific quirks (like Baidu's `ResultCode` instability). [README.md:214-215]()

### New Layer: Capital Flow & Ownership (Layer 4)
v3.0 introduced a dedicated layer for "Smart Money" tracking using the `eastmoney_datacenter()` helper function. [CHANGELOG.md:29-34]()

| Function | Data Points | Provider |
| :--- | :--- | :--- |
| `margin_trading()` | Margin balance, buying, and repayment. | Eastmoney Datacenter |
| `block_trade()` | Large-lot transactions and premiums. | Eastmoney Datacenter |
| `holder_num_change()` | Quarterly shareholder counts (Chip concentration). | Eastmoney Datacenter |
| `dividend_history()` | Historical payouts and stock splits. | Eastmoney Datacenter |
| `stock_fund_flow_120d()` | 120-day historical net inflow. | Eastmoney Datacenter |

### Migration Steps for v2.x Users
1.  **Dependency Cleanup**: Run `pip uninstall akshare`. [CHANGELOG.md:26]()
2.  **Update Imports**: If you were calling `akshare` functions directly in your scripts, replace them with the corresponding `SKILL.md` functions.
3.  **Industry Data**: Switch from THS industry summary to Eastmoney `push2` industry ranking (which is zero-auth). [README.md:205-207]()

Sources: [CHANGELOG.md:22-49](), [README.md:89-98]()

---

## v2.0 to v2.1: Signal and Cache Layer

These versions introduced the "Signal Layer" and implemented local caching for data that providers no longer offer historically.

### Signal Layer Additions
*   **THS Hot Reason**: Real-time stock strength归因 (reason tags). [CHANGELOG.md:78]()
*   **Baidu Concept Blocks**: Mapping stocks to industry/concept/region tags. [CHANGELOG.md:58]()
*   **Dragon Tiger Board**: Aggregated institution and branch office movement. [CHANGELOG.md:55]()

### The Northbound Caching Pattern
Since Eastmoney stopped providing historical Northbound (HSGT) data in mid-2024, v2.1 introduced a local CSV caching mechanism.

**Diagram: Northbound Data Flow**
```mermaid
graph LR
    subgraph "Code Entities"
        H["hsgt_realtime()"]
        C["Local CSV File"]
        T["THS hsgtApi"]
    end

    H -->|"Check Cache"| C
    H -->|"Fetch Minute Data"| T
    T -->|"Update & Append"| C
    C -->|"Return Combined Series"| H
```
Sources: [CHANGELOG.md:52-81](), [README.md:217-219]()

---

## Migration Guide: Feature Mapping

If you are upgrading from v1.x or v2.x, use this table to find the replacement for legacy functions.

| Legacy Source / Method | v3.1 Replacement Entity | File Reference |
| :--- | :--- | :--- |
| `akshare.stock_zh_a_hist` | `baidu_kline()` | [CHANGELOG.md:37]() |
| `akshare.stock_margin_detail_szhk` | `margin_trading()` | [CHANGELOG.md:30]() |
| `ths_industry_summary` (401 Error) | `industry_ranking()` (Eastmoney push2) | [README.md:205-207]() |
| `baidu_pae_fundflow` (Deprecated) | `eastmoney_fund_flow_minute()` | [CHANGELOG.md:6]() |
| `cninfo_announcements` (Old Param) | `get_announcements()` (New `orgId` logic) | [CHANGELOG.md:10]() |

Sources: [CHANGELOG.md:1-99](), [README.md:56-116]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This page provides a high-level overview of the `a-stock-data` system design. The project is built on a **7-layer data architecture** designed for resilience, speed, and zero-dependency reliability. It follows a "zero-third-party-wrapper" philosophy, interacting directly with raw HTTP/TCP endpoints to avoid the maintenance overhead and breaking changes common in aggregate libraries.

## 7-Layer Data Architecture

The system organizes 28 distinct data endpoints into seven logical layers. This separation ensures that failures in one domain (e.g., a news API change) do not affect core market data functionality.

```mermaid
graph TD
    subgraph "A-Stock-Data System"
        L1["Layer 1: Market Data (行情层)"]
        L2["Layer 2: Research Reports (研报层)"]
        L3["Layer 3: Signals (信号层)"]
        L4["Layer 4: Capital & Ownership (资金面/筹码层)"]
        L5["Layer 5: News (新闻层)"]
        L6["Layer 6: Fundamentals (基础数据层)"]
        L7["Layer 7: Filings (公告层)"]
    end

    L1 --> |"TCP/HTTP"| S1["mootdx / Tencent / Baidu"]
    L2 --> |"HTTP/NL"| S2["Eastmoney / THS / iwencai"]
    L3 --> |"HTTP"| S3["THS / Baidu / Eastmoney"]
    L4 --> |"HTTP (datacenter)"| S4["Eastmoney datacenter/push2"]
    L5 --> |"HTTP"| S5["Eastmoney / CLS"]
    L6 --> |"TCP/HTTP"| S6["mootdx / Sina / Eastmoney"]
    L7 --> |"HTTP/TCP"| S7["cninfo / mootdx F10"]
```

Sources: [README.md:17-30](), [SKILL.md:22-64]()

## Zero-Third-Party-Wrapper Philosophy

Unlike traditional libraries that wrap other Python packages, `a-stock-data` connects directly to the underlying data providers.

*   **Direct HTTP/TCP:** By bypassing wrappers like `akshare`, the system avoids "ArrowInvalid" or version-mismatch bugs [README.md:202-203]().
*   **Raw Parameter Exposure:** Every endpoint's URL and parameters are exposed within the `SKILL.md` file for transparency and easy debugging [SKILL.md:104]().
*   **Self-Contained:** The entire logic resides in a single `SKILL.md` file, making it portable for AI assistants like Claude Code or OpenClaw [SKILL.md:18-20]().

## Data Source Priority and Protocol Selection

The system prioritizes data sources based on IP-ban risk, latency, and reliability. 

| Priority | Source | Protocol | Key Advantage |
| :--- | :--- | :--- | :--- |
| 1 | `mootdx` | TCP (7709) | Lowest IP-ban risk; direct trade server access [README.md:173](). |
| 2 | Tencent Finance | HTTP | High-speed GBK API for valuation metrics [README.md:174](). |
| 3-4 | Eastmoney | HTTP | Comprehensive coverage for capital flow and signals [README.md:175-176](). |
| 5 | `iwencai` | OpenAPI | Natural language semantic search (requires API Key) [README.md:177](). |

For a full ranking of all 13 sources, see [Data Source Priority and Protocol Selection](#2.3).

## Shared Helper Utilities

To maintain the 7-layer architecture, the codebase utilizes several shared utilities that normalize data across different providers:

*   **`get_prefix(code)`**: Standardizes 6-digit tickers into market-specific prefixes (e.g., `sh`, `sz`, `bj`) [SKILL.md:122-130]().
*   **`eastmoney_datacenter()`**: A unified function that handles parameters for Dragon Tiger boards, margin trading, shareholder counts, and more [SKILL.md:154-169]().
*   **Ticker Normalization**: Logic to strip suffixes like `.SH` or `.SZ` into clean 6-digit integers [SKILL.md:132-142]().

For implementation details, see [Core Utilities and Shared Helpers](#2.1).

## Security and Authentication

While most endpoints are "zero-auth" (publicly accessible), specific patterns are implemented to bypass anti-crawling measures:
*   **Referer Spoofing**: Required for Eastmoney PDF downloads [README.md:71]().
*   **X-Claw Headers**: Mandatory for `iwencai` OpenAPI requests [README.md:208-209]().
*   **UUID Tracking**: The `req_trace` parameter is required for Eastmoney global news to avoid 403 errors [README.md:162]().

For more information, see [Authentication and Anti-Crawling Patterns](#2.2).

## Code-to-Entity Mapping

The following diagram maps high-level architectural layers to the specific Python functions and data entities defined in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["'Valuation'" ]
        N2["'Market Flow'"]
        N3["'Research'"]
    end

    subgraph "Code Entity Space (SKILL.md)"
        F1["tencent_quote()"]
        F2["eastmoney_datacenter()"]
        F3["iwencai_search()"]
        F4["get_prefix()"]
        F5["client.bars()"]
    end

    subgraph "Data Source Space"
        D1["qt.gtimg.cn"]
        D2["datacenter-web.eastmoney.com"]
        D3["openapi.iwencai.com"]
    end

    N1 --> F1
    N2 --> F2
    N3 --> F3
    F1 --> D1
    F2 --> D2
    F3 --> D3
    F1 -.-> F4
```

Sources: [SKILL.md:122-130](), [SKILL.md:154-169](), [SKILL.md:211-218]()

---

# Page: Core Utilities and Shared Helpers

# Core Utilities and Shared Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This section documents the cross-cutting utilities and shared logic that underpin all seven layers of the `a-stock-data` architecture. These utilities ensure consistency in data addressing, provide unified access to major data providers, and manage common HTTP overhead such as User-Agent spoofing and content deduplication.

## Ticker Normalization and Market Derivation

The toolkit operates on a "6-digit pure numeric" standard for internal ticker representation. To bridge the gap between various data sources (some requiring market prefixes like `sh688017`, others requiring suffixes like `688017.SH`), the system employs a normalization strategy.

### Market Prefix Derivation (`get_prefix`)
The `get_prefix()` function is the primary logic for determining the exchange (Shanghai, Shenzhen, or Beijing) based on the first digit of the stock code.

| Code Start | Exchange | Prefix |
| :--- | :--- | :--- |
| `6` or `9` | Shanghai Stock Exchange (SH) | `sh` |
| `8` | Beijing Stock Exchange (BJ) | `bj` |
| Others (e.g., `0`, `3`) | Shenzhen Stock Exchange (SZ) | `sz` |

### Normalization Rules
All endpoints are designed to accept multiple input formats and strip them down to the 6-digit core before processing.

*   **Input `688017`** → Output `688017`
*   **Input `SH688017` / `sh688017`** → Output `688017`
*   **Input `688017.SH` / `688017.sh`** → Output `688017`
*   **Input `SZ000001`** → Output `000001`
*   **Input `BJ832000`** → Output `832000`

Sources: `[SKILL.md:121-143]()`

## Unified Eastmoney Datacenter Helper

The `eastmoney_datacenter()` function serves as a centralized gateway for the "Capital Flow" and "Signals" layers. Instead of writing unique HTTP request logic for every endpoint, this helper abstracts the `datacenter-web.eastmoney.com` API.

### Function Signature
`eastmoney_datacenter(report_name, columns="ALL", filter_str="", page_size=50, sort_columns="", sort_types="-1")`

### Data Flow Diagram: Unified API Access
The following diagram illustrates how multiple logical endpoints utilize the shared `eastmoney_datacenter` helper to interact with the Eastmoney infrastructure.

"Entity Mapping: Endpoints to Shared Helper"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Show me Dragon Tiger Board'"]
        B["'Check lockup expiry'"]
        C["'Margin trading trends'"]
    end

    subgraph "Code Entity Space (SKILL.md)"
        direction TB
        LHB["dragon_tiger_board()"]
        JS["lockup_expiry()"]
        RY["margin_trading()"]
        
        EM_DC["eastmoney_datacenter()"]
        BASE_URL["DATACENTER_URL = '.../api/data/v1/get'"]
    end

    A --> LHB
    B --> JS
    C --> RY

    LHB -- "reportName='RPT_LHB_BOARD_DET'" --> EM_DC
    JS -- "reportName='RPT_AL_FREE_DET'" --> EM_DC
    RY -- "reportName='RPT_A_MARGIN_DET'" --> EM_DC
    
    EM_DC --> BASE_URL
```
Sources: `[SKILL.md:144-169]()`, `[README.md:89-98]()`

## HTTP Constants and Anti-Crawling

To maintain high availability and low IP-ban risk, the toolkit defines standard constants used across all `requests`-based calls.

### User-Agent Strategy
The system uses a hardcoded `UA` constant to mimic a modern macOS browser. This is critical for sources like Eastmoney and THS, which reject empty headers.
*   **Constant:** `UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"` [SKILL.md:151-151]()

### Global News Deduplication (`dedup_articles`)
For news-related endpoints (Layer 5), the toolkit provides a `dedup_articles()` utility. This function ensures that when merging streams from multiple sources (e.g., CLS and Eastmoney Global News), the AI assistant is not overwhelmed by redundant entries.

*   **Logic:** Uses a combination of `Title` and `Source` as a unique key.
*   **Application:** Primarily used in the `news_flow()` and `global_news()` workflows to clean the final DataFrame before presentation.

Sources: `[README.md:100-106]()`, `[SKILL.md:50-54]()`

## Component Interaction Overview

The relationship between these utilities and the higher data layers is defined by a "Shared-First" approach.

"System Interaction: Utility Layer to Data Layers"
```mermaid
graph LR
    subgraph "Utilities & Helpers"
        GP["get_prefix()"]
        EMH["eastmoney_datacenter()"]
        UAC["UA Constant"]
    end

    subgraph "Layer 1: Market"
        TQ["tencent_quote()"]
    end

    subgraph "Layer 3: Signals"
        LHB["dragon_tiger_board()"]
    end

    subgraph "Layer 4: Capital Flow"
        MT["margin_trading()"]
        GD["holder_num_change()"]
    end

    GP --> TQ
    UAC --> TQ
    
    EMH --> LHB
    EMH --> MT
    EMH --> GD
    UAC --> EMH
```
Sources: `[README.md:17-30]()`, `[SKILL.md:122-169]()`

---

# Page: Authentication and Anti-Crawling Patterns

# Authentication and Anti-Crawling Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This page documents the specific authentication mechanisms, header requirements, and data-encoding strategies used across various financial data providers. As the codebase adheres to a zero-third-party-wrapper philosophy, it directly implements these patterns to ensure reliable access to 28 different endpoints across 13 data sources.

## Overview of Provider Requirements

The toolkit handles a variety of anti-crawling measures ranging from simple `Referer` spoofing to complex semantic search headers and encoding workarounds.

| Provider | Mechanism | Implementation Detail |
| :--- | :--- | :--- |
| **Eastmoney (PDF)** | `Referer` Spoofing | Required to prevent 403 on direct report downloads. |
| **Eastmoney (News)** | `req_trace` UUID | Mandatory parameter for global news list consistency. |
| **iwencai** | `X-Claw` Headers | Required for Semantic Search API via SkillHub. |
| **Tencent / THS** | GBK Encoding | Historical legacy encoding required for data decoding. |
| **Baidu** | Type Instability | Workaround for `ResultCode` switching between `int` and `str`. |

Sources: [README.md:169-188](), [SKILL.md:104-117]()

## Semantic Search Authentication (iwencai)

The `iwencai` endpoint is the only data source requiring an API Key. It utilizes the **SkillHub 2.0** protocol, which mandates specific `X-Claw` headers for authentication.

### Data Flow for iwencai Requests

The system retrieves the API Key from environment variables and constructs the necessary headers before dispatching the request to the OpenAPI endpoint.

Title: iwencai Authentication and Request Flow
```mermaid
graph TD
    subgraph "Environment Space"
        ENV["os.environ"]
        KEY["IWENCAI_API_KEY"]
        URL["IWENCAI_BASE_URL"]
    end

    subgraph "Code Entity Space"
        FUNC["iwencai_search()"]
        HEAD["Headers Construction"]
    end

    subgraph "External Provider"
        API["openapi.iwencai.com"]
    end

    ENV -->|get| KEY
    ENV -->|get| URL
    KEY --> FUNC
    URL --> FUNC
    FUNC --> HEAD
    HEAD -->|"X-Claw-Auth: KEY"| API
    HEAD -->|"X-Claw-User-Agent"| API
    API -->|"JSON Response"| FUNC
```
Sources: [SKILL.md:106-115](), [SKILL.md:468-477]()

## Referer Spoofing for Research Reports

Eastmoney's research report PDF server validates the `Referer` header to ensure requests originate from their own domain. Without this, the server returns a 403 Forbidden error.

### Implementation Detail
When downloading PDFs via `download_report_pdf()`, the system injects a static `Referer` pointing to `https://data.eastmoney.com/`.

*   **Target URL:** `https://pdf.dfcfw.com/pdf/H3_...` [SKILL.md:448-448]()
*   **Spoofed Header:** `{"Referer": "https://data.eastmoney.com/"}` [SKILL.md:452-452]()

Sources: [README.md:71-71](), [SKILL.md:445-455]()

## Global News Traceability (req_trace)

A V3.1 update addressed a breaking change in Eastmoney's Global News endpoint (`np-weblist`). The API now requires a unique `req_trace` parameter (a UUID v4) to validate the session.

### Technical Implementation
The `eastmoney_global_news()` function generates a new UUID for every request to bypass 403 blocks.

```python
import uuid
# ...
trace_id = str(uuid.uuid4())
params = {
    # ... other params
    "req_trace": trace_id 
}
```
Sources: [README.md:162-162](), [SKILL.md:1020-1025]()

## Encoding and Type Stability Workarounds

### GBK Encoding (Tencent & THS)
Financial data in China often relies on the legacy `GBK` (or `cp936`) encoding. The toolkit manually decodes these streams to prevent character corruption.
*   **Tencent Quote:** Uses `resp.read().decode("gbk")` for the 88-field data stream. [SKILL.md:232-232]()
*   **THS Consensus:** Uses `requests.get().content.decode('gbk')` when scraping institutional estimates. [SKILL.md:417-417]()

### Baidu ResultCode Instability
The Baidu API exhibits inconsistent behavior where the `ResultCode` field fluctuates between an integer `0` and a string `"0"`. The codebase implements a "string-normalization" pattern to handle this.

Title: Baidu API Type Normalization
```mermaid
graph LR
    subgraph "Code Entity Space"
        BAIDU["baidu_kline()"]
        NORM["str(ResultCode) == '0'"]
    end

    subgraph "Natural Language Space"
        INT["Integer 0"]
        STR["String '0'"]
    end

    INT -->|Raw Data| BAIDU
    STR -->|Raw Data| BAIDU
    BAIDU --> NORM
    NORM -->|"True (Success)"| PROCESS["Process Data"]
```
Sources: [README.md:214-216](), [SKILL.md:368-369]()

## Shared Authentication Infrastructure

The `eastmoney_datacenter()` helper function serves as the unified gateway for the **Capital Flow**, **Signals**, and **Ownership** layers. It standardizes the User-Agent and query parameters across multiple sub-endpoints.

| Function Name | `report_name` (Internal Identifier) | Layer |
| :--- | :--- | :--- |
| `margin_trading()` | `RPT_A_MARGIN_DET` | Capital Flow |
| `block_trade()` | `RPT_CHG_PRICE_DET` | Capital Flow |
| `holder_num_change()` | `RPT_HOLDER_NUMBER_DET` | Ownership |
| `dragon_tiger_board()` | `RPT_DAILYBILLBOARD_DETAILSNEW` | Signals |

Sources: [SKILL.md:154-169](), [SKILL.md:738-740](), [SKILL.md:763-765](), [SKILL.md:787-789]()

---

# Page: Data Source Priority and Protocol Selection

# Data Source Priority and Protocol Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



This page details the technical implementation and strategic selection of the 13 data sources used in the `a-stock-data` toolkit. The system is designed with a "zero-third-party-wrapper" philosophy, preferring direct HTTP or TCP connections to original data providers to minimize points of failure and maximize reliability [README.md:187-188]().

## Purpose and Strategy

The core architecture ranks data sources based on three primary metrics: **IP-ban risk**, **protocol efficiency**, and **data granularity**. By prioritizing low-risk, high-speed protocols like TCP (mootdx) and high-concurrency HTTP endpoints (Tencent/Eastmoney), the system ensures high availability for AI agents like Claude Code or Codex [README.md:169-185]().

### Data Source Priority Table

The following table defines the hierarchy of data acquisition [README.md:171-185]():

| Priority | Source | Protocol | IP-Ban Risk | Primary Use Case |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **mootdx** | TCP (7709) | Extremely Low | Real-time K-lines, Level-2 quotes, Ticks |
| 2 | **Tencent Finance** | HTTP | Low | Valuation (PE/PB), Market Cap, Index data |
| 3 | **Eastmoney Datacenter** | HTTP | Low | Margin trading, Block trades, Dividends |
| 4 | **Eastmoney push2** | HTTP | Low | Fund flow, Industry rankings, Stock info |
| 5 | **iwencai** | OpenAPI | Low (Requires Key) | Semantic search, NL thematic research |
| 6 | **Eastmoney reportapi** | HTTP | Low | Analyst ratings, EPS forecasts, PDF reports |
| 7 | **THS Hot Stocks** | HTTP | Extremely Low | Hot stocks, Reason tags (Manual annotation) |
| 8 | **THS Northbound** | HTTP | Extremely Low | Real-time HSGT flows (Minute-level) |
| 9 | **Baidu Gushitong** | HTTP | Extremely Low | Concept blocks, Pre-calculated MA K-lines |
| 10 | **Sina Finance** | HTTP | Low | Financial statements (Three Tables) |
| 11 | **THS Consensus** | HTTP | Low (Requires UA) | Institutional EPS consensus |
| 12 | **CLS (财联社)** | HTTP | Low | Real-time flash telegrams |
| 13 | **cninfo (巨潮)** | HTTP | Low | Official filings and announcements |

Sources: [README.md:169-185](), [CHANGELOG.md:13-14]()

## Protocol Implementation and Data Flow

The system bridges high-performance binary protocols (TCP) with flexible web APIs (HTTP).

### TCP Protocol: mootdx (Priority 1)
The `mootdx` library is used to interface directly with TongDaxin (Tdx) nodes via the TCP/7709 port. This is the most robust connection method as it bypasses traditional HTTP anti-crawling mechanisms [README.md:173](). It is the primary source for Layer 1 Market Data including `client.bars`, `client.quotes`, and `client.transaction` [README.md:62]().

### HTTP Protocol: Unified Helpers
For HTTP-based sources, the system utilizes direct `requests` calls to internal APIs, often spoofing headers like `Referer` or `User-Agent` to maintain access [README.md:187](). A key optimization in V3.0 was the introduction of `eastmoney_datacenter()`, a unified helper function that handles multiple endpoints for Layer 4 Capital Flow data [CHANGELOG.md:43]().

### Data Flow Architecture
The following diagram illustrates how different protocols are mapped to specific code entities and data layers.

**Data Flow and Protocol Mapping**
```mermaid
graph TD
    subgraph "Transport_Layer"
        TCP["TCP/7709 (Binary)"]
        HTTP["HTTP/HTTPS (JSON/GBK)"]
    end

    subgraph "Priority_1_2_Sources"
        MOOTDX["mootdx_client"]
        TENCENT["tencent_api"]
    end

    subgraph "Priority_3_4_Sources"
        EM_DC["eastmoney_datacenter()"]
        EM_P2["eastmoney_push2"]
    end

    subgraph "Data_Layers"
        L1["Layer 1: Market Data"]
        L4["Layer 4: Capital Flow"]
        L6["Layer 6: Fundamentals"]
    end

    TCP --> MOOTDX
    HTTP --> TENCENT
    HTTP --> EM_DC
    HTTP --> EM_P2

    MOOTDX -->|"client.bars / client.quotes"| L1
    TENCENT -->|"PE/PB/MarketCap"| L1
    EM_DC -->|"margin_trading / block_trade"| L4
    EM_P2 -->|"fund_flow / industry_ranking"| L4
    MOOTDX -->|"F10 / Quarterly Snapshot"| L6
```
Sources: [README.md:22-30](), [README.md:62-63](), [CHANGELOG.md:29-35](), [CHANGELOG.md:43]()

## Source Selection Logic

The choice of data source depends on the specific requirement of the AI agent's prompt.

### 1. Market Data: mootdx vs. Tencent
While both provide price data, they are complementary:
*   **Use `mootdx`** for high-frequency data: K-lines, Level-2 order books, and tick-by-tick transactions [README.md:62]().
*   **Use Tencent Finance** for valuation metrics: It provides an 88-field response including PE (TTM), PB, and Market Capitalization which are not easily available via raw TCP price feeds [README.md:63](), [README.md:193-194]().

### 2. Capital Flow: Baidu vs. Eastmoney (V3.1 Update)
In V3.1, the system migrated capital flow data from Baidu PAE to Eastmoney `push2` [CHANGELOG.md:6-7]().
*   **Eastmoney `push2`** is now the primary source for minute-level fund flows (`eastmoney_fund_flow_minute`) and 120-day historical flows [CHANGELOG.md:13-14]().
*   **Baidu** is retained specifically for its pre-calculated Moving Averages (MA5/10/20) in `baidu_kline()`, which reduces the computational load on the AI assistant [README.md:64](), [CHANGELOG.md:37]().

### 3. News and Filings: CLS vs. cninfo
*   **CLS (财联社)** is preferred for macro and market-wide "flash" news [README.md:104]().
*   **cninfo (巨潮)** is the authoritative source for company-specific regulatory filings. V3.1 updated the `stock` parameter format to `{code},{orgId}` to maintain compatibility with the provider's API changes [CHANGELOG.md:10]().

**Entity Association Diagram**
```mermaid
graph LR
    subgraph "Natural Language Space"
        VAL["'Evaluate 600519'"]
        FLOW["'Fund flow for 000858'"]
        NEWS["'Latest news for 300476'"]
    end

    subgraph "Code Entity Space"
        FUNC_VAL["full_valuation()"]
        FUNC_FLOW["eastmoney_fund_flow_minute()"]
        FUNC_NEWS["get_stock_news()"]
        
        SRC_MOOTDX["mootdx.client"]
        SRC_TENCENT["Tencent HTTP API"]
        SRC_EM_P2["Eastmoney push2"]
        SRC_EM_NEWS["search-api-web"]
    end

    VAL --> FUNC_VAL
    FUNC_VAL --> SRC_MOOTDX
    FUNC_VAL --> SRC_TENCENT

    FLOW --> FUNC_FLOW
    FUNC_FLOW --> SRC_EM_P2

    NEWS --> FUNC_NEWS
    FUNC_NEWS --> SRC_EM_NEWS
```
Sources: [README.md:129-143](), [CHANGELOG.md:6-7](), [README.md:103]()

## Reliability and Anti-Crawling Workarounds

The system implements several specific workarounds to ensure high priority sources remain accessible:

*   **Eastmoney Global News**: Requires a `req_trace` UUID parameter to avoid 403 errors [CHANGELOG.md:9]().
*   **Baidu Gushitong**: Handles `ResultCode` instability where the API inconsistently returns integers or strings by forcing string comparison [README.md:214-215]().
*   **iwencai**: Implements mandatory `X-Claw` headers for its SkillHub 2.0 OpenAPI [README.md:208-209]().
*   **THS Northbound**: Since the 2024-08 data cutoff, the system uses a local CSV self-caching mechanism (`hsgt_realtime`) to build historical data incrementally [README.md:81](), [CHANGELOG.md:63]().

Sources: [README.md:208-215](), [CHANGELOG.md:9](), [CHANGELOG.md:63]()

---

# Page: Data Layers Reference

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

# Page: Layer 1: Market Data (行情层)

# Layer 1: Market Data (行情层)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



Layer 1 provides the foundational real-time and historical price data for the A-share market. It is designed to be highly resilient by utilizing three distinct protocols and data providers: **mootdx** (TCP/Binary), **Tencent Finance** (HTTP/GBK), and **Baidu** (HTTP/JSON). This multi-source approach ensures that critical fields missing from one provider (e.g., mootdx lacks valuation metrics) are supplemented by another (e.g., Tencent provides PE/PB).

### 1.1 Implementation Overview

The market data layer is optimized for speed and reliability, prioritizing data sources that do not impose IP bans.

*   **mootdx**: Acts as the primary engine for high-frequency data, including 5-level order books and tick-by-tick transactions. It bypasses HTTP overhead by connecting directly to Tdx (通达信) nodes via TCP port 7709 [README.md:171-173]().
*   **Tencent Finance**: Serves as the source for valuation and market-level statistics (PE, PB, Market Cap, and limit prices) which are not available via standard Tdx bars [SKILL.md:202-204]().
*   **Baidu Finance**: Provides K-line data with pre-calculated Moving Averages (MA5/10/20), reducing the computational load on the AI assistant [README.md:63-64]().

#### Data Flow: Natural Language to Code Entity
The following diagram illustrates how a user request for "market data" is routed to specific code entities within the `SKILL.md` framework.

**Market Data Entity Mapping**
```mermaid
graph TD
    User["User Prompt: 'Show me 600519 price'"] --> Logic["Skill Activation Logic"]
    
    subgraph "Code Entity Space"
        Logic --> mootdx_client["mootdx.quotes.Quotes.factory"]
        Logic --> tencent_func["tencent_quote(codes)"]
        Logic --> baidu_func["baidu_kline(code)"]
    end

    subgraph "Protocol / Source"
        mootdx_client -- "TCP 7709" --> TDX["Tdx Nodes"]
        tencent_func -- "HTTP GET (GBK)" --> Tencent["qt.gtimg.cn"]
        baidu_func -- "HTTP GET (JSON)" --> Baidu["finance.baidu.com"]
    end

    mootdx_client -.-> Bars["client.bars (K-Lines)"]
    mootdx_client -.-> Quotes["client.quotes (L2 Book)"]
    mootdx_client -.-> Trans["client.transaction (Ticks)"]
```
Sources: [SKILL.md:175-200](), [SKILL.md:204-232](), [README.md:171-181]()

---

### 1.2 mootdx TCP Client

The `mootdx` library is used to establish a direct TCP connection. It is the only non-HTTP dependency in the toolkit [SKILL.md:104-105]().

*   **K-Lines (`client.bars`)**: Supports multiple timeframes including daily, weekly, and minute-level intervals [SKILL.md:184-188]().
*   **Level-2 Quotes (`client.quotes`)**: Returns 46 fields, including the 5-level bid/ask stack (bid1-bid5, ask1-ask5) [SKILL.md:190-196]().
*   **Tick Data (`client.transaction`)**: Provides time, price, and volume for every trade, including a `buyorsell` indicator (0: Buy, 1: Sell, 2: Neutral) [SKILL.md:197-200]().

**mootdx Data Structure**
```mermaid
classDiagram
    class Quotes {
        +factory(market='std')
        +bars(symbol, category, offset)
        +quotes(symbol_list)
        +transaction(symbol, date)
    }
    class BarData {
        +open, close
        +high, low
        +vol, amount
        +datetime
    }
    class QuoteData {
        +price, last_close
        +bid1_5, ask1_5
        +bid_vol1_5, ask_vol1_5
        +servertime
    }
    Quotes ..> BarData : returns
    Quotes ..> QuoteData : returns
```
Sources: [SKILL.md:179-200]()

---

### 1.3 Tencent Finance HTTP API

The function `tencent_quote(codes)` handles the batch retrieval of market data via `https://qt.gtimg.cn/q=` [SKILL.md:211-232](). This endpoint is critical for the **Valuation Framework** because it provides the real-time `price` and `mcap` (Market Cap) used to calculate Forward PE and PEG [README.md:148-150]().

**Key Field Index Reference:**
The response is a `~` delimited string. While many online tutorials are outdated, the following indices are verified for V3.1 [README.md:199-201]():

| Index | Field | Description |
| :--- | :--- | :--- |
| 1 | Name | Stock Name (GBK) |
| 3 | Price | Current market price |
| 39 | PE (TTM) | Trailing Twelve Months PE |
| 43 | Amplitude | Percentage price swing |
| 45 | Market Cap | Total market capitalization |
| 46 | PB | Price-to-Book ratio |
| 47 | Limit Up | Maximum allowed price for the day |
| 48 | Limit Down | Minimum allowed price for the day |

Sources: [SKILL.md:204-232](), [README.md:199-201]()

---

### 1.4 Baidu K-Line with Technical Indicators

The Baidu endpoint is utilized specifically for its pre-calculated technical overlays. Unlike raw K-line sources, Baidu returns the MA5, MA10, and MA20 values directly in the JSON response [README.md:63-64]().

*   **Purpose**: Simplifies technical analysis for the AI by providing moving averages without requiring local `pandas` rolling window calculations.
*   **Data Stability**: Uses `str()` conversion for the `ResultCode` field to handle Baidu's inconsistent return types (int vs. string) [README.md:214-215]().

**Market Data Layer Integration**
```mermaid
graph LR
    subgraph "Layer 1: Market Data"
        M["mootdx"] -- "TCP/7709" --> P["Price/Orderbook"]
        T["Tencent"] -- "HTTP/GBK" --> V["Valuation/Stats"]
        B["Baidu"] -- "HTTP/JSON" --> K["K-Line/MA"]
    end
    
    P --> Out["Unified Market Snapshot"]
    V --> Out
    K --> Out
    
    Out --> Research["4.1 Research Workflows"]
```
Sources: [README.md:22-26](), [SKILL.md:173-200]()

---

# Page: Layer 2: Research Reports (研报层)

# Layer 2: Research Reports (研报层)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This layer provides access to institutional intelligence, including analyst research reports, PDF downloads, earnings forecasts, and natural language semantic search. It bridges the gap between raw market data and institutional sentiment.

## Overview of Endpoints

The Research Report layer consists of four primary endpoints, utilizing three distinct data providers:

| Endpoint | Provider | Protocol | Authentication | Data Content |
| :--- | :--- | :--- | :--- | :--- |
| **Report List** | Eastmoney | HTTP | None | Metadata, ratings, 3-year EPS forecasts |
| **PDF Download** | Eastmoney | HTTP | Referer Spoofing | Full-text institutional PDF reports |
| **Consensus EPS** | THS | HTTP | UA Spoofing | Scraped institutional consensus forecasts |
| **NL Search** | iwencai | HTTP | X-Claw / API Key | Semantic search for cross-thematic reports |

Sources: [README.md:66-73](), [SKILL.md:28-31]()

## 1. Eastmoney Report API (Metadata & Forecasts)

This endpoint provides a list of recent research reports for a specific ticker. It is unique for providing embedded 3-year EPS (Earnings Per Share) forecasts directly within the JSON response metadata.

### Implementation Details
The implementation uses a GET request to the Eastmoney `reportapi`. It requires a 6-digit ticker and returns a list of report objects.

- **Key Function**: `get_research_reports(code)` [SKILL.md:278-305]()
- **Data Flow**:
    1. Ticker is normalized to 6 digits.
    2. A request is sent to `reportapi.eastmoney.com`.
    3. The JSON response is parsed to extract report titles, analyst names, and forecast data.

### Forecast Data Mapping
The API provides forward-looking estimates which are critical for valuation workflows:
- `E2024_EPS`: EPS forecast for the current/upcoming fiscal year.
- `E2025_EPS`: EPS forecast for Year+1.
- `E2026_EPS`: EPS forecast for Year+2.

Sources: [SKILL.md:278-305](), [SKILL.md:295-300]()

## 2. Eastmoney PDF Download (Referer Auth)

To retrieve the full text of a report, the system downloads the PDF hosted on Eastmoney's servers. This endpoint implements a specific anti-crawling bypass.

### Authentication Pattern
Eastmoney validates the `Referer` header for PDF requests. If the header is missing or incorrect, the server returns a 403 Forbidden error. The codebase spoofs this header to mimic a browser session originating from the Eastmoney report index.

- **Required Header**: `Referer: https://data.eastmoney.com/report/stock.jshtml` [SKILL.md:313-313]()
- **Implementation**: `download_report_pdf(info_code)` [SKILL.md:307-320]()

Sources: [SKILL.md:307-320](), [README.md:71-71]()

## 3. THS Consensus EPS (HTML Scraping)

While Eastmoney provides individual report forecasts, Tonghuashun (THS) provides a "Consensus" (一致预期) view, which is an average of all institutional estimates.

### Technical Implementation
This endpoint does not use a JSON API; instead, it scrapes the `basic.10jqka.com.cn` HTML page.

- **URL Pattern**: `https://basic.10jqka.com.cn/{code}/worth.html` [SKILL.md:327-327]()
- **Parsing Logic**: It utilizes `pandas.read_html` to extract the "Consensus Profit Forecast" table.
- **Key Function**: `get_ths_consensus(code)` [SKILL.md:322-337]()

Sources: [SKILL.md:322-337](), [README.md:72-72]()

## 4. iwencai NL Semantic Search

The iwencai endpoint provides advanced natural language (NL) processing capabilities, allowing users to search for reports across themes (e.g., "Humanoid robot screw and reducer reports").

### Authentication and Setup
This is the only endpoint in the codebase requiring an API Key. It uses the `X-Claw` authentication protocol.

- **Authentication Headers**:
    - `X-Claw-Auth-Type: v2` [SKILL.md:349-349]()
    - `Authorization: {IWENCAI_API_KEY}` [SKILL.md:350-350]()
- **Environment Variables**: `IWENCAI_API_KEY` and `IWENCAI_BASE_URL` must be configured. [SKILL.md:108-115]()

### Implementation
- **Function**: `iwencai_search(query)` [SKILL.md:339-357]()
- **Logic**: Sends a POST request with the semantic query to the iwencai OpenAPI gateway.

Sources: [SKILL.md:339-357](), [SKILL.md:106-115]()

## Architecture Diagrams

### Research Data Flow: Natural Language to Code Entities
This diagram illustrates how a user's natural language request is routed to specific code functions and external providers within Layer 2.

**Diagram: Research Layer Routing**
```mermaid
graph TD
    User["User Query (e.g. 'Show me 600519 reports')"] --> Logic{"Logic Controller"}
    
    subgraph "Code Entity Space (SKILL.md)"
        Logic --> FN_REPORTS["get_research_reports(code)"]
        Logic --> FN_PDF["download_report_pdf(info_code)"]
        Logic --> FN_THS["get_ths_consensus(code)"]
        Logic --> FN_IWEN["iwencai_search(query)"]
    end
    
    subgraph "External Provider Space"
        FN_REPORTS --> EM_API["Eastmoney reportapi"]
        FN_PDF --> EM_PDF["Eastmoney PDF Server (Referer Auth)"]
        FN_THS --> THS_HTML["THS basic.10jqka.com.cn (HTML)"]
        FN_IWEN --> IWEN_API["iwencai OpenAPI (X-Claw)"]
    end
```
Sources: [SKILL.md:278-357](), [README.md:66-73]()

### Authentication and Protocol Mapping
This diagram bridges the system's security requirements with the specific code constants and functions that handle them.

**Diagram: Layer 2 Auth & Protocol Bridge**
```mermaid
graph LR
    subgraph "Security Requirements"
        REF["Referer Validation"]
        XCLAW["X-Claw v2 Signature"]
        UAS["User-Agent Spoofing"]
    end

    subgraph "Code Implementation (SKILL.md)"
        UA_CONST["UA Constant"] -- "Used by" --> FN_THS2["get_ths_consensus"]
        REF_HEAD["'Referer': 'https://data.eastmoney.com/...'"] -- "Injected in" --> FN_PDF2["download_report_pdf"]
        IW_KEY["IWENCAI_API_KEY"] -- "Header: Authorization" --> FN_IWEN2["iwencai_search"]
    end

    FN_THS2 --> THS_EP["THS worth.html"]
    FN_PDF2 --> EM_PDF_EP["Eastmoney PDF"]
    FN_IWEN2 --> IW_EP["iwencai API"]
```
Sources: [SKILL.md:151-151](), [SKILL.md:313-313](), [SKILL.md:348-350]()

---

# Page: Layer 3: Signals (信号层)

# Layer 3: Signals (信号层)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



The Signals layer provides high-frequency and sentiment-driven data points used to identify market trends, thematic rotations, and institutional movements. Unlike the Market Data layer (Layer 1) which focuses on raw price action, the Signals layer interprets market behavior through thematic attribution, capital flow tracking (Northbound/Main Force), and regulatory triggers (Dragon Tiger Board/Lockup Expiry).

## Architecture and Data Flow

The Signals layer consolidates data from four primary providers: **THS (Tonghuashun)**, **Baidu**, **Eastmoney**, and **Cninfo**. 

### Code Entity Mapping

The following diagram maps the logical signal types to their specific implementation functions and data sources.

**Signal-to-Code Mapping**
```mermaid
graph TD
    subgraph "Signal Types"
        S1["Thematic Hotspots"]
        S2["Northbound Capital"]
        S3["Concept Attribution"]
        S4["Real-time Fund Flow"]
        S5["Institutional Activity"]
        S6["Regulatory Events"]
        S7["Industry Ranking"]
    end

    subgraph "Code Entities (SKILL.md)"
        F1["ths_hot_reason()"]
        F2["hsgt_realtime()"]
        F3["baidu_concept_blocks()"]
        F4["eastmoney_fund_flow_minute()"]
        F5["dragon_tiger_board()"]
        F6["get_lockup_expiry()"]
        F7["get_industry_ranking()"]
    end

    subgraph "Data Sources"
        DS1["ths.com.cn"]
        DS2["baidu.com (PAE)"]
        DS3["eastmoney (push2)"]
        DS4["eastmoney (datacenter)"]
    end

    S1 --> F1 --> DS1
    S2 --> F2 --> DS1
    S3 --> F3 --> DS2
    S4 --> F4 --> DS3
    S5 --> F5 --> DS4
    S6 --> F6 --> DS4
    S7 --> F7 --> DS3
```
Sources: [README.md:75-87](), [SKILL.md:33-41]()

## Endpoint Specifications

### 1. THS Hot Stocks & Reasons (`ths_hot_reason`)
Retrieves the daily "Hot Stocks" list with human-annotated "Reason Tags." This is the primary endpoint for thematic attribution (题材归因).

*   **Logic**: Scrapes `http://data.10jqka.com.cn/dataapi/limit_up/limit_up_pool`.
*   **Key Field**: `reason_type` (e.g., "Huawei Mate 70", "Lithium Battery").
*   **Behavior**: Data is typically updated after 15:30 CST for the current trading day [README.md:210-213]().

### 2. Northbound Real-time & Historical (`hsgt_realtime`)
Tracks the minute-level flow of "Smart Money" (HK->Mainland).

*   **Implementation**: 
    *   **Real-time**: Fetches 262 data points (representing the trading day) from THS [README.md:80-80]().
    *   **Historical**: Uses a local CSV self-caching mechanism (`hsgt_history.csv`) because historical Northbound data APIs are often restricted [README.md:217-218]().
*   **Function**: `hsgt_realtime()` in `SKILL.md`.

### 3. Baidu Concept Blocks (`baidu_concept_blocks`)
Maps a single stock to its Industry, Concept, and Regional classifications.

*   **Implementation**: Calls Baidu's PAE API [SKILL.md:36-36]().
*   **Stability Note**: The `ResultCode` in the response can fluctuate between an integer `0` and a string `"0"`; the implementation uses `str()` normalization [README.md:214-215]().

### 4. Eastmoney Fund Flow Minute-level (`eastmoney_fund_flow_minute`)
Provides minute-by-minute tracking of Main Force (主力), Large Order (大单), and Retail (小单) flows.

*   **V3.1 Update**: This endpoint replaced the deprecated Baidu PAE fund flow interface [CHANGELOG.md:6-6]().
*   **Protocol**: Direct HTTP connection to Eastmoney `push2` servers [README.md:164-165]().

### 5. Dragon Tiger Board (DTB)
Documents stocks with extreme volatility or high institutional turnover.

*   **Single Stock (`dragon_tiger_board`)**: Aggregates the last 5 appearances, showing the Top 5 Buy/Sell departments [SKILL.md:38-38]().
*   **Full Market (`get_all_dragon_tiger`)**: Lists all stocks appearing on the DTB for the current day, ranked by net buy amount [SKILL.md:39-39]().
*   **Implementation**: Uses the `eastmoney_datacenter()` helper with `reportName="RPT_LHB_BOARDLINE"` [SKILL.md:154-169]().

### 6. Lockup Expiry Calendar (`get_lockup_expiry`)
Predicts selling pressure by tracking when restricted shares become tradable.

*   **Scope**: Covers historical expiries and a 90-day forward-looking window [README.md:86-86]().
*   **Source**: Eastmoney Datacenter API.

### 7. Industry Ranking (`get_industry_ranking`)
Provides a macro view of sector performance.

*   **V3.0 Update**: Switched from THS to Eastmoney `push2` (m:90+t:2) to avoid 401 Authentication errors [README.md:205-207]().
*   **Data**: Includes price change %, number of rising/falling stocks, and leading stock (领涨股) per industry [SKILL.md:41-41]().

## Implementation Detail: The Datacenter Helper

Most Signal layer endpoints (Dragon Tiger, Lockup, Margin Trading) utilize a unified helper function to interface with Eastmoney's structured data API.

**Data Flow: eastmoney_datacenter**
```mermaid
sequenceDiagram
    participant User as "User/Workflow"
    participant Helper as "eastmoney_datacenter()"
    participant EM as "datacenter-web.eastmoney.com"

    User->>Helper: report_name, filter_str, sort_columns
    Helper->>EM: GET /api/data/v1/get?reportName=...&filter=...
    Note over EM: Validates Source=WEB & Client=WEB
    EM-->>Helper: JSON {result: {data: [...]}}
    Helper-->>User: List[Dict] (Normalized Data)
```
Sources: [SKILL.md:144-169](), [CHANGELOG.md:43-43]()

## Key Functions Reference

| Function Name | Source | Purpose |
| :--- | :--- | :--- |
| `ths_hot_reason()` | THS | Identifies stocks with specific thematic catalysts. |
| `hsgt_realtime()` | THS | Returns `hgt_flow` and `sgt_flow` for Northbound tracking. |
| `baidu_concept_blocks(code)` | Baidu | Returns `industry`, `concept`, and `area` tags. |
| `eastmoney_fund_flow_minute(code)` | EM Push2 | Minute-level net inflow for Main Force vs Retail. |
| `dragon_tiger_board(code)` | EM DC | Detail on Top 5 Buy/Sell departments. |
| `get_lockup_expiry(code)` | EM DC | Future 90-day restricted share release dates. |
| `get_industry_ranking()` | EM Push2 | Full market sector rotation data. |

Sources: [SKILL.md:33-41](), [README.md:75-87]()

---

# Page: Layer 4: Capital Flow and Ownership (资金面/筹码层)

# Layer 4: Capital Flow and Ownership (资金面/筹码层)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [SKILL.md](SKILL.md)

</details>



This layer focuses on the movement of "smart money" and the concentration of shares. It provides deep visibility into institutional behavior through margin trading, block transactions, and quarterly changes in shareholder counts. Added in V3.0, this layer represents a transition from raw price action to behavioral analysis of market participants.

Sources: [SKILL.md:43-49](), [CHANGELOG.md:29-35]()

## Architectural Pattern: The Unified Datacenter Helper

All endpoints in Layer 4 (with the exception of 120-day fund flow) utilize the `eastmoney_datacenter()` helper function. This design pattern centralizes request logic, header management (User-Agent spoofing), and error handling for Eastmoney's web-based data APIs.

### Data Flow Diagram: Datacenter Integration

Title: Eastmoney Datacenter Request Flow
```mermaid
graph TD
    subgraph "Layer 4 Endpoints"
        MT["margin_trading()"]
        BT["block_trade()"]
        HNC["holder_num_change()"]
        DH["dividend_history()"]
    end

    subgraph "Core Utility"
        EDC["eastmoney_datacenter(report_name, filter_str, ...)"]
    end

    subgraph "External API"
        EM_API["https://datacenter-web.eastmoney.com/api/data/v1/get"]
    end

    MT -- "RPTA_WEB_RZRYSZ_DET" --> EDC
    BT -- "RPT_DATA_BLOCKTRADE" --> EDC
    HNC -- "RPT_HOLDER_NUMBER_DETAILS" --> EDC
    DH -- "RPT_SHARE_DIVIDEND_DET" --> EDC

    EDC -- "HTTP GET + UA Header" --> EM_API
    EM_API -- "JSON Response" --> EDC
    EDC -- "List[Dict]" --> MT
    EDC -- "List[Dict]" --> BT
    EDC -- "List[Dict]" --> HNC
    EDC -- "List[Dict]" --> DH
```
Sources: [SKILL.md:144-169](), [CHANGELOG.md:43-43]()

## Endpoint Specifications

### 1. Margin Trading (融资融券明细)
The `margin_trading()` function tracks leverage-based buying and selling. It retrieves daily balances for both margin buying (financing) and securities lending (shorting).

*   **Internal Report Name:** `RPTA_WEB_RZRYSZ_DET`
*   **Key Fields:** 
    *   `RZYE`: Margin Balance (融资余额)
    *   `RZJME`: Net Margin Buy (融资净买额)
    *   `RQYE`: Securities Lending Balance (融券余额)

Sources: [SKILL.md:44-44](), [SKILL.md:79-79]()

### 2. Block Trade (大宗交易)
The `block_trade()` function monitors large-lot transactions that occur outside the centralized bidding system. This is a critical indicator for institutional entries or exits.

*   **Internal Report Name:** `RPT_DATA_BLOCKTRADE` (Updated in V3.1)
*   **Implementation Detail:** Filters by stock code to return transaction prices, volumes, and the specific business departments (营业部) involved in the buy/sell sides.
*   **Significance:** Often used to detect "discounted" transfers between institutions.

Sources: [SKILL.md:45-45](), [CHANGELOG.md:7-7]()

### 3. Shareholder Count Changes (股东户数变化)
The `holder_num_change()` function serves as a proxy for "chip concentration" (筹码集中度). 

*   **Logic:** A decreasing shareholder count typically indicates that retail investors are selling to larger, more concentrated hands (institutions), which is often viewed as a bullish signal.
*   **Data Frequency:** Quarterly, based on official financial reports and voluntary disclosures.
*   **Internal Report Name:** `RPT_HOLDER_NUMBER_DETAILS`

Sources: [SKILL.md:46-46](), [SKILL.md:81-81]()

### 4. Dividend History (分红送转)
The `dividend_history()` function provides the track record of shareholder returns.

*   **Internal Report Name:** `RPT_SHARE_DIVIDEND_DET`
*   **Fields:** Includes cash dividends per share (派息), bonus shares (送股), and capital reserve capitalization (转增). It also tracks the progress status (e.g., "Implementation" vs "Proposal").

Sources: [SKILL.md:47-47](), [SKILL.md:82-82]()

### 5. 120-Day Fund Flow (个股资金流120日)
Unlike the other endpoints in this layer, `stock_fund_flow_120d()` uses the `push2his` API to retrieve historical daily net inflows.

*   **Categorization:** Segregates flow into Super Large (主力/超大单), Large (大单), Medium (中单), and Small (小单) orders.
*   **Time Horizon:** Provides a rolling 120-day window to analyze medium-term capital trends.

Sources: [SKILL.md:48-48](), [CHANGELOG.md:34-34]()

## Implementation Details

The following table maps the natural language financial concepts to the specific code entities and report names used in the implementation.

| Financial Concept | Function Name | Eastmoney Report Name / Source | File Reference |
| :--- | :--- | :--- | :--- |
| Margin & Shorting | `margin_trading()` | `RPTA_WEB_RZRYSZ_DET` | [SKILL.md:44]() |
| Large-lot Transactions | `block_trade()` | `RPT_DATA_BLOCKTRADE` | [CHANGELOG.md:7]() |
| Chip Concentration | `holder_num_change()` | `RPT_HOLDER_NUMBER_DETAILS` | [SKILL.md:46]() |
| Dividend History | `dividend_history()` | `RPT_SHARE_DIVIDEND_DET` | [SKILL.md:47]() |
| 120-day Capital Trend | `stock_fund_flow_120d()` | `push2his` API | [SKILL.md:48]() |

### Code Entity Association Diagram

Title: Code Entity to Data Source Mapping
```mermaid
graph LR
    subgraph "Application Logic"
        User["User Prompt"] --> Skill["SKILL.md Functions"]
    end

    subgraph "Code Entities (Functions)"
        Skill --> f1["margin_trading()"]
        Skill --> f2["block_trade()"]
        Skill --> f3["holder_num_change()"]
        Skill --> f4["stock_fund_flow_120d()"]
    end

    subgraph "Internal Constants / Parameters"
        f1 --> p1["reportName: RPTA_WEB_RZRYSZ_DET"]
        f2 --> p2["reportName: RPT_DATA_BLOCKTRADE"]
        f3 --> p3["reportName: RPT_HOLDER_NUMBER_DETAILS"]
        f4 --> p4["API: push2his"]
    end

    subgraph "Network Layer"
        p1 & p2 & p3 --> EDC["eastmoney_datacenter()"]
        EDC --> HTTP["Requests (HTTP GET)"]
        p4 --> HTTP
    end
```
Sources: [SKILL.md:144-169](), [CHANGELOG.md:7-10](), [SKILL.md:43-49]()

---

# Page: Layer 5: News (新闻层)

# Layer 5: News (新闻层)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



The News Layer provides real-time and historical textual information to supplement quantitative market data. It consists of three distinct endpoints targeting different granularities of information: stock-specific news, minute-level market telegrams, and global macroeconomic updates.

## Overview and Implementation

Layer 5 focuses on direct HTTP connectivity to Eastmoney and CLS (Caixin) to bypass the latency and reliability issues associated with third-party wrappers. The implementation leverages standard `requests` calls with specific header spoofing and parameter generation to ensure continuous access.

### Data Flow Diagram
This diagram illustrates the transition from Natural Language requests to the specific Python functions and HTTP endpoints within the News Layer.

**News Layer Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Show news for 600519'"]
        B["'What are the latest flash news?'"]
        C["'Global financial updates'"]
    end

    subgraph "Code Entity Space (SKILL.md)"
        direction TB
        F1["get_stock_news(code)"]
        F2["get_cls_flash()"]
        F3["get_global_news()"]
        
        subgraph "Network Layer"
            H1["search-api-web.eastmoney.com"]
            H2["cls.cn/nodeapi/telegraphs"]
            H3["np-weblist.eastmoney.com"]
        end
    end

    A --> F1
    B --> F2
    C --> F3
    
    F1 -->|"JSONP / HTTP GET"| H1
    F2 -->|"JSON / HTTP GET"| H2
    F3 -->|"JSON / HTTP GET + req_trace"| H3
```
Sources: [SKILL.md:50-54](), [SKILL.md:1120-1168]()

---

## 5.1 Eastmoney Per-Stock News

This endpoint fetches news articles specifically tagged for a given stock ticker. It utilizes the Eastmoney Search API, which returns data in a JSONP-style format.

### Implementation Details
The function `get_stock_news()` normalizes the ticker, determines the market prefix, and constructs a query to `search-api-web.eastmoney.com`. To prevent duplicate content, the system uses the `dedup_articles()` utility.

| Feature | Specification |
| :--- | :--- |
| **Endpoint** | `https://search-api-web.eastmoney.com/search/jsonp` |
| **Protocol** | HTTP GET (JSONP) |
| **Key Parameters** | `type: 8192` (News), `pageIndex`, `pageSize` |
| **Deduplication** | Based on `Title` and `ShowTime` |

**Sequence Diagram: Stock News Retrieval**
```mermaid
sequenceDiagram
    participant User
    participant SKILL as "get_stock_news()"
    participant EM as "Eastmoney Search API"
    participant Utils as "dedup_articles()"

    User->>SKILL: Request news for "688017"
    SKILL->>EM: GET /search/jsonp?keyword=688017&type=8192
    EM-->>SKILL: Return JSONP string
    SKILL->>SKILL: Clean JSONP to standard JSON
    SKILL->>Utils: Pass list of articles
    Utils-->>SKILL: Return unique articles
    SKILL-->>User: Display News List (Title, Source, Time)
```
Sources: [SKILL.md:1120-1135](), [SKILL.md:1137-1145]()

---

## 5.2 CLS Flash Telegrams (财联社快讯)

The CLS Flash endpoint provides minute-level telegrams (telegraphs) covering the entire A-share market. This is the primary source for identifying sudden price catalysts or policy shifts.

### Technical Specification
The implementation directly hits the `cls.cn` node API. It does not require a ticker as it is a market-wide stream.

*   **URL**: `https://www.cls.cn/nodeapi/telegraphs` [SKILL.md:1152]()
*   **Method**: `GET`
*   **Parameters**: `refresh_type: 1`, `rn: 20` (result count).
*   **Output**: A list containing `content` (the telegram text) and `ctime` (creation timestamp). [SKILL.md:1155-1157]()

Sources: [SKILL.md:1147-1158]()

---

## 5.3 Eastmoney Global News (全球资讯)

The Global News endpoint provides 7x24 macro-financial updates. Following an API update in V3.1, this endpoint requires a specific anti-crawling parameter.

### Anti-Crawling: The `req_trace` Parameter
As of V3.1, requests to the `np-weblist` endpoint will return a **403 Forbidden** error unless a `req_trace` parameter is provided. The codebase generates a unique UUID for every request to satisfy this requirement.

```python
# Implementation Logic in V3.1
import uuid
req_trace = str(uuid.uuid4())
params = {
    "req_trace": req_trace,
    "client": "web",
    # ... other params
}
```
[SKILL.md:1165-1167]()

### Summary Table: News Endpoints

| Endpoint Name | Function Name | Data Source | Auth/Special Req |
| :--- | :--- | :--- | :--- |
| **Stock News** | `get_stock_news` | Eastmoney Search | JSONP parsing |
| **CLS Flash** | `get_cls_flash` | CLS.cn | None |
| **Global News** | `get_global_news` | Eastmoney WebList | `req_trace` (UUID) |

Sources: [README.md:162-163](), [SKILL.md:50-54](), [SKILL.md:1120-1168]()

---

# Page: Layer 6 & 7: Fundamentals and Filings (基础数据 + 公告层)

# Layer 6 & 7: Fundamentals and Filings (基础数据 + 公告层)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This section documents the layers responsible for retrieving the structural and historical data of listed companies. Layer 6 (Fundamentals) focuses on financial health, company profiles, and accounting statements. Layer 7 (Filings) provides access to regulatory disclosures and official announcements.

## Fundamentals Architecture (Layer 6)

The fundamentals layer utilizes three primary sources to provide a comprehensive view of a company's financial state: `mootdx` for high-speed snapshots and F10 text, Eastmoney `push2` for basic profile data, and Sina Finance for detailed accounting statements.

### Quarterly Snapshots and F10 Profiles
The system leverages the `mootdx` library's access to TDX (通达信) servers via the TCP protocol. This provides 37 fields of financial data per quarter and 9 categories of F10 company information.

**Data Flow: Fundamentals Retrieval**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Check 600519's ROE and company profile'"]
    end

    subgraph "Code Entity Space"
        MootdxFinance["mootdx.financial.financial_reader()"]
        MootdxF10["mootdx.quotes.Quotes.f10()"]
        SinaScraper["get_sina_statements()"]
        EastmoneyPush["eastmoney_stock_info()"]
    end

    UserQuery --> MootdxFinance
    UserQuery --> MootdxF10
    UserQuery --> SinaScraper
    UserQuery --> EastmoneyPush

    MootdxFinance -- "37 fields" --> Output["Financial Snapshot"]
    MootdxF10 -- "Truncated Text" --> Output
    SinaScraper -- "HTML Tables" --> Output
    EastmoneyPush -- "Basic Info" --> Output
```
Sources: [README.md:107-114](), [SKILL.md:55-59]()

### Sina Financial Statements
Detailed financial statements (Balance Sheet, Income Statement, Cash Flow) are scraped directly from Sina Finance's mobile portal. This bypasses complex desktop-site anti-crawling and returns structured data for deep accounting analysis.

| Statement Type | Source URL | Implementation Detail |
| :--- | :--- | :--- |
| Balance Sheet | `quotes.sina.cn/hs/company/quotes/view/zcfzb` | HTML Table parsing via Pandas |
| Income Statement | `quotes.sina.cn/hs/company/quotes/view/lrb` | Quarterly/Annual data selection |
| Cash Flow | `quotes.sina.cn/hs/company/quotes/view/xjllb` | Direct HTTP GET (No Key) |

Sources: [SKILL.md:59](), [README.md:114]()

### Token Optimization in F10 Data
Company F10 data often contains extensive boilerplate text. To remain within AI context window limits, the system implements a truncation strategy:
1. **Categorization**: Data is split into 9 categories (e.g., Business Scope, Major Events).
2. **Truncation**: Text is truncated by approximately 70% to preserve only critical information while saving tokens.

Sources: [README.md:112](), [SKILL.md:57]()

---

## Filings and Announcements (Layer 7)

Layer 7 provides the official regulatory paper trail. It connects to **cninfo (巨潮资讯)**, the official designated disclosure platform for China's stock exchanges, and provides summary views via `mootdx`.

### CNINFO Full Filings
The `cninfo` implementation handles the complexity of the platform's specific parameter requirements, specifically the `orgId` mapping.

**Implementation Logic: CNINFO Query**
- **Parameter Mapping**: Unlike other APIs that only use the 6-digit code, CNINFO requires an `orgId` (e.g., `600519` becomes `gssh0600519`).
- **Endpoint**: `http://www.cninfo.com.cn/new/disclosure/stock`
- **Search Capabilities**: Supports full-text search across announcements for Shanghai, Shenzhen, and Beijing exchanges.

**Announcement Data Flow**

```mermaid
sequenceDiagram
    participant U as User/AI Assistant
    participant H as Helper: get_prefix()
    participant C as CNINFO API
    participant M as mootdx (F10)

    U->>H: Request filings for '600519'
    H-->>U: Return 'sh688017' (market context)
    U->>C: POST /new/disclosure/stock (code, orgId)
    C-->>U: Return PDF links & metadata
    U->>M: client.f10(symbol, category='announcement')
    M-->>U: Return text-based summaries
```
Sources: [README.md:115-116](), [SKILL.md:61-63](), [SKILL.md:122-130](), [README.md:163]()

### Summary of Key Functions

| Function Name | Source | Purpose |
| :--- | :--- | :--- |
| `mootdx.financial.financial_reader` | `mootdx` | Reads local or remote TDX financial files for 37 key metrics. |
| `client.f10()` | `mootdx.quotes` | Retrieves company profiles and announcement lists in text format. |
| `eastmoney_stock_info()` | `push2` | Fetches industry, total capital, and circulating shares via HTTP. |
| `get_sina_statements()` | `quotes.sina.cn` | Scrapes the "Three Tables" (Balance, Income, Cash Flow). |
| `cninfo_query()` | `cninfo.com.cn` | Official regulatory filing search and PDF retrieval. |

Sources: [SKILL.md:55-63](), [README.md:107-116]()

### V3.1 Fixes for Filings
In version 3.1, the CNINFO parameter format was updated to reflect backend changes on the official site. The `stock` parameter now strictly requires the `code,orgId` format to prevent 404 or empty results.
- **Old format**: `code,plate`
- **New format**: `code,orgId` (e.g., `600519,gssh0600519`)

Sources: [README.md:7](), [README.md:163]()

---

# Page: Built-in Research Workflows

# Built-in Research Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This section outlines the orchestrated multi-endpoint pipelines and the underlying valuation framework that transform raw A-share data into actionable investment research. These workflows are designed to be activated by natural language prompts, chaining together multiple data layers—from real-time market quotes to consensus analyst forecasts—to provide comprehensive analysis in seconds.

## Overview of Research Pipelines

The system provides four primary high-level workflows that automate the manual steps typically performed by a research analyst. These pipelines handle data normalization, cross-referencing between providers (e.g., matching Eastmoney reports with Tencent market data), and metric computation.

| Workflow | Objective | Key Endpoints Involved | Est. Latency |
|:---|:---|:---|:---|
| **Single Stock Valuation** | Instant fundamental health check | `tencent_quote`, `ths_consensus_eps`, `full_valuation` | 30s |
| **Batch Comparison** | Side-by-side relative valuation | `tencent_quote` (batch mode), `ths_consensus_eps` | 60s |
| **Thematic Research** | Deep dive into specific sectors/themes | `iwencai_search`, `eastmoney_report_list`, `download_report_pdf` | 120s |
| **New Target Research** | Full-spectrum 360° due diligence | `tencent_quote`, `baidu_concept_blocks`, `dragon_tiger_board`, `margin_trading` | 60s |

For detailed implementation and example prompts, see **[Research Workflow Pipelines](#4.1)**.

### Sources:
- [README.md:146-154]()
- [SKILL.md:66-87]()

---

## The Valuation Framework

The core of the research capability is a quantitative valuation framework that bridges "Natural Language Space" (e.g., "Is this stock cheap?") to "Code Entity Space" through calculated metrics.

### Key Metrics Calculation Logic
1.  **Forward PE (前向市盈率):** Calculated using the real-time price from `tencent_quote` divided by the consensus EPS from `ths_consensus_eps` or `eastmoney_report_list`.
2.  **PEG Ratio:** Computed as `Forward PE / (CAGR * 100)`. Values < 1.0 are flagged as undervalued, while > 1.5 are flagged as potentially overvalued.
3.  **PE Digestion (PE消化年数):** A proprietary calculation estimating how many years of forecasted growth are required to bring the current PE down to a benchmark of 30x.

For the mathematical formulas and the `full_valuation()` function logic, see **[Valuation Framework](#4.2)**.

### Sources:
- [README.md:129-129]()
- [SKILL.md:68-68]()

---

## System Workflow Architecture

The following diagram illustrates how natural language intents are mapped to specific code entities and data flows within the research pipelines.

### Research Intent Mapping
```mermaid
graph TD
    UserIntent["Natural Language Intent (e.g. 'Evaluate 600519')"] -- "Triggers" --> WorkflowManager["Research Workflow Orchestrator"]

    subgraph "Code Entity Space"
        WorkflowManager --> ValFunc["full_valuation() in SKILL.md"]
        WorkflowManager --> SearchFunc["iwencai_search() in SKILL.md"]
        
        ValFunc --> TenAPI["tencent_quote()"]
        ValFunc --> THSAPI["ths_consensus_eps()"]
        
        SearchFunc --> IWC["iwencai OpenAPI"]
        SearchFunc --> PDF["download_report_pdf()"]
    end

    subgraph "Data Sources"
        TenAPI -.-> T["Tencent Finance (HTTP/GBK)"]
        THSAPI -.-> H["THS Basic (HTML Scraping)"]
        IWC -.-> IW["iwencai (X-Claw Auth)"]
        PDF -.-> EM["Eastmoney PDF (Referer Auth)"]
    end

    style ValFunc stroke-width:2px
    style SearchFunc stroke-width:2px
```

### Sources:
- [SKILL.md:204-232]() (Tencent Quote logic)
- [SKILL.md:286-310]() (THS Consensus logic)
- [SKILL.md:144-169]() (Eastmoney Datacenter logic)

---

## Data Integration Flow

This diagram demonstrates the technical bridging between disparate data providers to form a unified research output.

### Multi-Source Data Convergence
```mermaid
sequenceDiagram
    participant U as AI Assistant / User
    participant P as Pipeline (Python/SKILL.md)
    participant T as Tencent Finance
    participant E as Eastmoney/THS
    participant B as Baidu/Signals

    U->>P: "Compare 688017 and 300476"
    P->>T: tencent_quote(['688017', '300476'])
    T-->>P: Returns PE(TTM), Price, Market Cap
    P->>E: ths_consensus_eps(code)
    E-->>P: Returns Analyst Forecasted EPS (Year N+1, N+2)
    P->>B: baidu_concept_blocks(code)
    B-->>P: Returns Industry/Concept Tags
    P->>P: Calculate PEG & PE Digestion
    P-->>U: Unified Comparison Table (Price + Valuation + Concepts)
```

### Sources:
- [SKILL.md:204-211]() (Tencent API call)
- [SKILL.md:286-290]() (THS Consensus call)
- [SKILL.md:435-440]() (Baidu Concept call)
- [README.md:144-144]() (Batch Comparison scenario)

---

## Child Pages

*   **[Research Workflow Pipelines](#4.1)**: Detailed walkthrough of the four main pipelines, including step-by-step code execution order and prompt templates.
*   **[Valuation Framework](#4.2)**: Deep dive into the `full_valuation` function, CAGR estimation logic, and the financial theory behind the PE/PEG/Digestion metrics.

---

# Page: Research Workflow Pipelines

# Research Workflow Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This page details the four built-in orchestrated multi-endpoint pipelines provided by the `a-stock-data` skill. These workflows chain together data from various layers (Market, Research, Signals, Capital Flow) to provide a comprehensive analysis of A-share targets.

## Workflow 1: Single Stock Valuation

The Single Stock Valuation workflow provides a quantitative assessment of a stock's current price relative to its earnings potential. It follows a specific data flow: Live Price → Consensus EPS → Forward PE/PEG.

### Implementation and Data Flow
The core of this workflow is the `full_valuation()` aggregate logic. It integrates real-time market data with institutional forecasts to derive advanced metrics like "PE Digestion" (years required to reach a 30x PE at current growth rates).

1.  **Price Discovery**: Fetches real-time price, PE (TTM), and market cap via the Tencent Finance HTTP API [SKILL.md:204-218]().
2.  **Forecast Acquisition**: Retrieves the 3-year institutional consensus EPS from the THS (Tonghuashun) Consensus endpoint [SKILL.md:434-453]().
3.  **Metric Computation**:
    *   **Forward PE**: Calculated as `Price / Forecast_EPS_Year_N`.
    *   **PEG Ratio**: Calculated as `Forward_PE / Forecast_CAGR`.
    *   **PE Digestion (PE 消化)**: Estimation of how many years of forecasted growth are needed to normalize the valuation [SKILL.md:150-150]().

### Example Prompt
> "帮我估一下 688017，给我 PE / PEG / 消化时间" (Help me value 688017, give me PE / PEG / digestion time)

### Technical Diagram: Valuation Data Flow
The following diagram illustrates how natural language requests are mapped to specific code entities to produce a valuation report.

```mermaid
graph TD
    User["User Prompt: 'Valuation of 688017'"] --> NLP["AI Assistant (Claude/Codex)"]
    NLP --> T_Quote["tencent_quote(['688017'])"]
    NLP --> T_Consensus["ths_consensus_eps('688017')"]
    
    subgraph "Code Entity Space: Layer 1 & 2"
        T_Quote -- "Returns: price, pe_ttm, mcap" --> Logic["Valuation Logic"]
        T_Consensus -- "Returns: next_3y_eps" --> Logic
    end
    
    Logic --> Output["Final Metrics: Forward PE, PEG, PE Digestion"]
    
    style T_Quote stroke-dasharray: 5 5
    style T_Consensus stroke-dasharray: 5 5
```
**Sources:** [SKILL.md:211-233](), [SKILL.md:434-453](), [README.md:129-129]()

---

## Workflow 2: Batch Comparison

Batch Comparison allows for side-by-side horizontal analysis of multiple tickers. This is primarily used for industry peer comparisons or portfolio health checks.

### Implementation
The workflow utilizes the vectorized nature of the `tencent_quote` function, which accepts a list of codes and returns a dictionary of data [SKILL.md:211-218](). The AI assistant then formats this into a comparison table.

1.  **Normalization**: All input tickers are normalized to 6-digit codes and assigned market prefixes (sh/sz/bj) using `get_prefix()` [SKILL.md:122-130]().
2.  **Bulk Fetch**: A single HTTP request is sent to `qt.gtimg.cn` to retrieve data for up to 50 stocks simultaneously [SKILL.md:228-232]().
3.  **Aggregation**: Data points such as turnover rate, market cap, and daily price change are extracted for the comparison matrix.

### Example Prompt
> "帮我对比这 5 只半导体股的估值" (Help me compare the valuations of these 5 semiconductor stocks)

**Sources:** [SKILL.md:122-130](), [SKILL.md:211-233](), [README.md:144-144]()

---

## Workflow 3: Thematic Research

This workflow bridges Natural Language (NL) semantic search with hard data from research reports. It is designed for "top-down" research.

### Implementation
The pipeline combines `iwencai` for discovery and `eastmoney` for deep-dive document retrieval.

1.  **Semantic Search**: Uses the `iwencai_search` function with the `report-search` skill to find relevant stocks or themes based on NL queries [SKILL.md:468-479]().
2.  **Report Listing**: Fetches a list of recent research reports for the identified targets using `eastmoney_report_list()` [SKILL.md:387-402]().
3.  **PDF Retrieval**: Downloads the full PDF text using `eastmoney_pdf_download()`, which handles the mandatory `Referer` header to bypass anti-crawling [SKILL.md:415-425]().

### Example Prompt
> "人形机器人产业链最近的研报，特别是丝杠和减速器" (Recent research reports on the humanoid robot industry chain, especially lead screws and reducers)

**Sources:** [SKILL.md:387-425](), [SKILL.md:468-479](), [README.md:131-131]()

---

## Workflow 4: New Target Research (Comprehensive)

This is the most complex workflow, intended for a "deep dive" into a new investment target. It executes a multi-step sequence to build a 360-degree view of the stock.

### Pipeline Sequence
The workflow chains endpoints across five different layers:

| Step | Analysis Dimension | Code Entity / Function |
| :--- | :--- | :--- |
| 1 | **Coverage** | `eastmoney_report_list` [SKILL.md:387]() |
| 2 | **Valuation** | `tencent_quote` + `ths_consensus_eps` [SKILL.md:211, 434]() |
| 3 | **Concepts** | `baidu_concept_blocks` [SKILL.md:529]() |
| 4 | **Fund Flow** | `eastmoney_fund_flow_minute` [SKILL.md:545]() |
| 5 | **Dragon Tiger** | `dragon_tiger_board` [SKILL.md:562]() |
| 6 | **Lockup** | `lockup_expiry_calendar` [SKILL.md:604]() |
| 7 | **Margin** | `margin_trading` [SKILL.md:632]() |

### Technical Diagram: Comprehensive Research Pipeline
This diagram shows the execution flow from a single user intent to multiple system-level function calls.

```mermaid
graph LR
    Start["User: 'Research 600519'"] --> Orchestrator["AI Skill Orchestrator"]
    
    subgraph "Execution Pipeline"
        Orchestrator --> F1["eastmoney_report_list()"]
        Orchestrator --> F2["full_valuation()"]
        Orchestrator --> F3["baidu_concept_blocks()"]
        Orchestrator --> F4["eastmoney_fund_flow_minute()"]
        Orchestrator --> F5["dragon_tiger_board()"]
    end
    
    F1 --> Res["Comprehensive Research Report"]
    F2 --> Res
    F3 --> Res
    F4 --> Res
    F5 --> Res
    
    style Orchestrator stroke-width:2px
```

### Example Prompt
> "对 600519 进行深度调研，包括估值、题材、资金流、龙虎榜和两融情况" (Conduct deep research on 600519, including valuation, themes, fund flow, Dragon Tiger, and margin trading)

**Sources:** [SKILL.md:38-48](), [SKILL.md:153-153](), [README.md:153-153]()

---

# Page: Valuation Framework

# Valuation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



The Valuation Framework (section 4.2) provides a standardized methodology for assessing the relative "cheapness" or "expensiveness" of A-share stocks. It integrates real-time market pricing with institutional consensus forecasts to derive forward-looking metrics such as Forward PE, PEG, and PE Digestion time.

## 1. Valuation Calculation Methodology

The framework relies on the orchestration of multiple data points to compute valuation metrics that are not directly available from raw API responses.

### 1.1 Forward PE Computation
While trailing PE (PE TTM) is provided by the Tencent Finance API, the framework prioritizes **Forward PE** based on institutional consensus.
*   **Formula**: `Forward PE = Current Price / Consensus EPS (Current Year)`
*   **Data Flow**: The `current_price` is fetched from the Tencent `qt.gtimg.cn` endpoint, and `consensus_eps` is scraped from THS (Tonghuashun).

### 1.2 PEG Ratio
The Price/Earnings-to-Growth (PEG) ratio is used to normalize PE against the expected growth rate (CAGR).
*   **Thresholds**:
    *   **Cheap**: `< 1.0`
    *   **Fair**: `1.0 - 1.5`
    *   **Expensive**: `> 1.5`
*   **CAGR Estimation**: Calculated as the compound annual growth rate between the current year's consensus EPS and the forecast EPS for two years out.

### 1.3 PE Digestion (PE 消化)
This metric calculates how many years it would take for the stock's PE to drop to a "reasonable" level (defined as 30x) assuming the projected CAGR holds true.
*   **Formula**: `Years = log(Current PE / 30) / log(1 + CAGR)`
*   **Significance**: Helps identify if a high-growth stock's valuation is justified by its growth velocity.

Sources: [SKILL.md:146-153](), [SKILL.md:129-129](), [README.md:146-154]()

## 2. System Architecture: Valuation Logic

The following diagram illustrates how natural language requests for valuation are translated into technical execution across different data layers.

### Diagram: From Prompt to Valuation Metrics
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Evaluate 688017 valuation'"]
    end

    subgraph "Code Entity Space"
        direction TB
        MainFunction["full_valuation(code)"]
        
        subgraph "Data Layer 1: Market"
            TencentAPI["tencent_quote(codes)"]
            Price["Field 3: Price"]
            PETTM["Field 39: PE(TTM)"]
        end
        
        subgraph "Data Layer 2: Research"
            THSScraper["ths_consensus_eps(code)"]
            EPS_Y0["Current Year EPS"]
            EPS_Y2["Year+2 EPS"]
        end

        subgraph "Computation Engine"
            CalcForwardPE["Forward PE = Price / EPS_Y0"]
            CalcCAGR["CAGR = (EPS_Y2 / EPS_Y0)^(1/2) - 1"]
            CalcPEG["PEG = Forward PE / (CAGR * 100)"]
            CalcDigestion["PE Digestion Years"]
        end
    end

    UserPrompt --> MainFunction
    MainFunction --> TencentAPI
    MainFunction --> THSScraper
    TencentAPI --> Price
    TencentAPI --> PETTM
    THSScraper --> EPS_Y0
    THSScraper --> EPS_Y2
    Price & EPS_Y0 --> CalcForwardPE
    EPS_Y0 & EPS_Y2 --> CalcCAGR
    CalcForwardPE & CalcCAGR --> CalcPEG
    CalcForwardPE & CalcCAGR --> CalcDigestion
```
Sources: [SKILL.md:204-232](), [SKILL.md:293-315](), [SKILL.md:147-150]()

## 3. Key Functions and Implementation

The framework is primarily implemented through the `full_valuation()` aggregate function, which chains multiple lower-level endpoints.

### 3.1 `tencent_quote(codes)`
Fetches real-time price and basic valuation ratios (PE/PB) from Tencent.
*   **Protocol**: HTTP GET (GBK Encoding).
*   **Field Mapping**: Field 39 is PE (TTM), Field 46 is PB.
*   **Implementation**: Uses `urllib.request` to avoid heavy dependencies.

### 3.2 `ths_consensus_eps(code)`
Scrapes the institutional consensus EPS for the next three years from `basic.10jqka.com.cn`.
*   **Data Source**: THS (Tonghuashun).
*   **Role**: Provides the denominator for Forward PE and the growth basis for PEG.

### 3.3 `full_valuation(code)` (Aggregate Function)
This function serves as the primary entry point for the "Single Stock Valuation" workflow. It performs the following steps:
1.  Calls `tencent_quote` to get the current market price.
2.  Calls `ths_consensus_eps` to get forecast earnings.
3.  Computes `Forward PE`, `CAGR`, `PEG`, and `PE Digestion`.
4.  Returns a consolidated dictionary/table for AI consumption.

### Data Flow for full_valuation()
```mermaid
sequenceDiagram
    participant AI as AI Assistant
    participant FV as full_valuation()
    participant TQ as tencent_quote()
    participant THS as ths_consensus_eps()
    participant CALC as Local Metrics Engine

    AI->>FV: Invoke with stock code (e.g., 688017)
    FV->>TQ: Get Price, PE(TTM), PB
    TQ-->>FV: Returns dict {price, pe_ttm, pb}
    FV->>THS: Get Consensus EPS (Y0, Y1, Y2)
    THS-->>FV: Returns list [eps_y0, eps_y1, eps_y2]
    FV->>CALC: Calculate Forward PE, CAGR, PEG
    CALC-->>FV: Final Metrics
    FV-->>AI: Consolidated Valuation Report
```

Sources: [SKILL.md:204-232](), [SKILL.md:293-315](), [README.md:146-154](), [README.md:199-201]()

## 4. Technical Constants and Field Reference

The following table defines the specific indices used in the Tencent API response during the valuation process:

| Index | Name | Code Variable | Logic |
| :--- | :--- | :--- | :--- |
| 3 | Current Price | `price` | Numerator for all ratios |
| 39 | PE (TTM) | `pe_ttm` | Trailing 12-month valuation |
| 46 | PB | `pb` | Price-to-Book ratio |
| 45 | Market Cap | `mcap` | Total market valuation |

Sources: [SKILL.md:235-240](), [README.md:199-201]()

---

# Page: Project Infrastructure

# Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [LICENSE](LICENSE)
- [assets/.gitkeep](assets/.gitkeep)
- [assets/bmc-sponsor.png](assets/bmc-sponsor.png)
- [assets/wechat-sponsor.jpg](assets/wechat-sponsor.jpg)

</details>



This section provides an overview of the non-code components of the `a-stock-data` repository. These assets support the project's legal standing, financial sustainability, and visual identity within the ecosystem of AI-driven financial tools.

## Infrastructure Overview

The project infrastructure consists of licensing documentation, community sponsorship configurations, and visual assets. These files ensure that the project remains open-source under standardized terms while providing a mechanism for users to support ongoing development.

### Code-to-Asset Relationship
The following diagram illustrates how non-code entities and infrastructure files relate to the project's identity and funding model.

**Project Infrastructure Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Open Source Licensing"]
        B["Community Funding"]
        C["Visual Identity"]
    end

    subgraph "Code Entity Space"
        D["LICENSE"]
        E[".github/FUNDING.yml"]
        F["assets/bmc-sponsor.png"]
        G["assets/wechat-sponsor.jpg"]
    end

    A --- D
    B --- E
    C --- F
    C --- G
```
Sources: [LICENSE:1-130](), [.github/FUNDING.yml:1-4](), [assets/bmc-sponsor.png:1-10](), [assets/wechat-sponsor.jpg:1-10]()

## License and Legal
The project is licensed under the **Apache License 2.0**. This choice provides a permissive framework that allows for commercial use, modification, and redistribution, which is critical for a tool intended to be integrated into various AI assistants and financial workflows.

Key legal aspects include:
*   **Patent Grant:** Contributors provide a perpetual, worldwide patent license to users [LICENSE:73-87]().
*   **Liability:** The software is provided on an "AS IS" BASIS, without warranties or conditions of any kind [LICENSE:150-160](). This is particularly relevant given the volatile nature of financial data provided by the skill.
*   **Redistribution:** Requirements for including the license and prominent notices of changes in derivative works [LICENSE:89-121]().

For details, see [License and Legal](#5.1).

Sources: [LICENSE:1-130]()

## Sponsorship and Community
To maintain the high-frequency updates required by shifting financial APIs (such as the V3.0 and V3.1 migrations), the project utilizes a multi-channel sponsorship model.

### Funding Channels
The project supports several platforms for community contributions, coordinated via the GitHub Funding configuration:
*   **Global:** Buy Me a Coffee (`simonlin1212`) [.github/FUNDING.yml:1]().
*   **Domestic (China):** Afdian/Ifdian (`simonlin`) [.github/FUNDING.yml:3]().
*   **Direct:** WeChat sponsorship via the `wechat-sponsor.jpg` asset.

### Sponsorship Assets
| Asset Path | Description |
| :--- | :--- |
| `assets/bmc-sponsor.png` | Badge used in documentation for Buy Me a Coffee [assets/bmc-sponsor.png:1-10](). |
| `assets/wechat-sponsor.jpg` | QR code for direct WeChat contributions [assets/wechat-sponsor.jpg:1-10](). |

For details, see [Sponsorship and Community](#5.2).

**Funding Workflow**
```mermaid
graph LR
    subgraph "Funding Sources"
        BMC["Buy Me a Coffee"]
        IFD["Ifdian/Afdian"]
        WXP["WeChat Pay"]
    end

    subgraph "Configuration"
        CFG[".github/FUNDING.yml"]
        IMG["assets/"]
    end

    BMC --> CFG
    IFD --> CFG
    WXP --> IMG
```
Sources: [.github/FUNDING.yml:1-4](), [assets/bmc-sponsor.png:1-10](), [assets/wechat-sponsor.jpg:1-10]()

## Project Assets
The `assets/` directory serves as the repository for static files used in the README and Wiki.
*   **`.gitkeep`**: Ensures the directory structure is maintained in the version control system even if it were otherwise empty [assets/.gitkeep:1]().
*   **Visual Badges**: Used to signal project status and support options to users visiting the repository.

Sources: [assets/.gitkeep:1](), [assets/bmc-sponsor.png:1-10]()

---

# Page: License and Legal

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the legal framework governing the `a-stock-data` codebase. The project is licensed under the **Apache License 2.0**, a permissive free software license that provides a clear set of terms for use, modification, and redistribution. Given that this tool interfaces with financial data providers and performs automated data retrieval, understanding the "AS IS" nature of the software and the associated liability disclaimers is critical for technical integrators.

## 1. Licensing Terms and Definitions

The software, referred to as the "Work" [LICENSE:35-38](), includes the source code, documentation, and configuration files. Users ("You") [LICENSE:23-24]() are granted specific permissions to use and modify the code, provided they adhere to the redistribution requirements.

### Key Definitions in the Context of a-stock-data
| Term | Technical Application |
| :--- | :--- |
| **Source Form** | The Python scripts and `SKILL.md` file [LICENSE:26-28](). |
| **Derivative Works** | Any modifications to the data scraping logic or the 7-layer architecture [LICENSE:40-43](). |
| **Contribution** | Any bug fixes or new data endpoint implementations submitted to the repository [LICENSE:48-51](). |

**Sources:** [LICENSE:7-64]()

## 2. Grant of Rights

The Apache License 2.0 provides two primary grants to users of the `a-stock-data` skill:

### 2.1 Copyright License
Each contributor grants a perpetual, worldwide, non-exclusive, no-charge, royalty-free, and irrevocable copyright license [LICENSE:66-71](). This allows developers to:
* Reproduce the code for local AI assistant environments.
* Prepare derivative works (e.g., adding a custom 8th layer for private data).
* Publicly display or distribute the tool.

### 2.2 Patent License
Contributors grant a patent license to users for any patent claims necessarily infringed by their contributions [LICENSE:73-81](). This protects users from patent litigation related to the specific implementation of the data retrieval logic. However, this grant terminates if the user institutes patent litigation against any contributor alleging that the Work constitutes patent infringement [LICENSE:81-87]().

**Sources:** [LICENSE:66-88]()

## 3. Redistribution Requirements

If you redistribute the `a-stock-data` skill or your own modifications of it, you must comply with the following technical requirements:

1.  **License Inclusion:** You must provide a copy of the Apache 2.0 License to any recipients [LICENSE:94-95]().
2.  **Change Tracking:** Any modified files must carry prominent notices stating that the files were changed [LICENSE:97-98]().
3.  **Attribution Retention:** You must retain all copyright, patent, and trademark notices in the Source form of the derivative works [LICENSE:100-104]().
4.  **Notice File Compliance:** If the original work includes a `NOTICE` file, its contents must be preserved in at least one of the specified locations (Source form, documentation, or display) [LICENSE:106-116]().

### Workflow: Redistribution and Modification Logic
Title: License Compliance Flow for Redistribution
```mermaid
graph TD
    node_start["Start: Distribute Derivative Work"] --> node_check_mod["Modified Files?"]
    node_check_mod -- "Yes" --> node_add_notice["Add Prominent Change Notices"]
    node_check_mod -- "No" --> node_retain_attr["Retain All Original Attributions"]
    
    node_add_notice --> node_retain_attr
    node_retain_attr --> node_include_lic["Include Apache 2.0 License Copy"]
    
    node_include_lic --> node_check_notice["Does 'NOTICE' file exist?"]
    node_check_notice -- "Yes" --> node_copy_notice["Include NOTICE text in documentation/source"]
    node_check_notice -- "No" --> node_end["End: Distribution Compliant"]
    node_copy_notice --> node_end
```
**Sources:** [LICENSE:89-122]()

## 4. Contributions and Submission

Unless explicitly stated otherwise, any contribution submitted for inclusion in the `a-stock-data` repository is governed by the terms of the Apache 2.0 License [LICENSE:130-131](). This ensures that the project remains open-source and that all enhancements to the 7-layer architecture are available to the community under the same permissive terms.

**Sources:** [LICENSE:130-131]()

## 5. Disclaimers and Liability

This section is particularly relevant for financial tools that rely on third-party APIs (e.g., Eastmoney, Tencent, Sina).

### 5.1 Warranty Disclaimer
The software is provided on an **"AS IS" BASIS**, without warranties or conditions of any kind, either express or implied [LICENSE:131](). This includes, but is not limited to, warranties of:
*   **Merchantability:** Fitness for a particular purpose.
*   **Non-infringement:** Guarantee that the scraping methods do not violate third-party terms.

### 5.2 Limitation of Liability
In no event and under no legal theory shall any contributor be liable for damages, including any direct, indirect, special, incidental, or consequential damages arising out of the use or inability to use the tool [LICENSE:131](). This covers:
*   Loss of goodwill.
*   Work stoppage or computer failure.
*   **Financial losses** resulting from data inaccuracies or API changes.

### Entity Relationship: Legal Safeguards
Title: Liability and Warranty Boundary
```mermaid
classDiagram
    class "User_Legal_Entity" {
        +exercises_permissions()
        +assumes_all_risk()
    }
    class "Work_a_stock_data" {
        +Source_Code
        +Documentation
    }
    class "Apache_License_2_0" {
        +Grant_of_Copyright()
        +Grant_of_Patent()
        +Disclaimer_of_Warranty()
        +Limitation_of_Liability()
    }
    
    "User_Legal_Entity" --> "Work_a_stock_data" : Uses "AS IS"
    "Work_a_stock_data" ..> "Apache_License_2_0" : Governed by
    "Apache_License_2_0" --|> "User_Legal_Entity" : Protects Contributor from Liability
```

**Sources:** [LICENSE:1-131]()

---

# Page: Sponsorship and Community

# Sponsorship and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [assets/.gitkeep](assets/.gitkeep)
- [assets/bmc-sponsor.png](assets/bmc-sponsor.png)
- [assets/wechat-sponsor.jpg](assets/wechat-sponsor.jpg)

</details>



This page documents the project's funding model, community support channels, and the technical implementation of sponsorship integration within the repository. It covers the configuration of the GitHub funding infrastructure, asset management for donation interfaces, and the policy for prioritizing technical issues based on sponsor status.

## Funding Model and Configuration

The project utilizes the standard GitHub funding mechanism to facilitate community support. This is managed via the `FUNDING.yml` configuration file located in the `.github` directory. The configuration directs potential sponsors to two primary platforms: **Buy Me a Coffee** (international) and **Afdian/Ifdian** (domestic China).

### Implementation Details
The `FUNDING.yml` file defines the following endpoints:
*   **Buy Me a Coffee**: Linked to the username `simonlin1212` [.github/FUNDING.yml:1-1]().
*   **Afdian (Ifdian)**: A custom URL pointing to the user profile `simonlin` [.github/FUNDING.yml:2-3]().

### Sponsorship Flow Diagram
The following diagram illustrates the relationship between the repository configuration and the external funding platforms.

**Sponsorship Integration Architecture**
```mermaid
graph TD
    subgraph "GitHub_Environment"
        A[".github/FUNDING.yml"]
        B["Sponsor Button"]
    end

    subgraph "External_Platforms"
        C["Buy Me a Coffee (simonlin1212)"]
        D["Afdian (simonlin)"]
    end

    A -->|"Defines"| B
    B -->|"Redirects"| C
    B -->|"Redirects"| D
```

**Sources:**
* [.github/FUNDING.yml:1-3]()

---

## Visual Assets and Branding

The project maintains specific visual assets to support the sponsorship ecosystem. These are stored within the `assets/` directory and are used across the `README.md` and other documentation interfaces to provide a seamless donation experience.

### Asset Inventory

| File Path | Description | Usage |
| :--- | :--- | :--- |
| `assets/wechat-sponsor.jpg` | WeChat Pay QR Code | Displayed for direct mobile donations within China [assets/wechat-sponsor.jpg:1-53](). |
| `assets/bmc-sponsor.png` | Buy Me a Coffee Badge | A stylized button/badge used to link to the BMC platform [assets/bmc-sponsor.png:1-15](). |
| `assets/.gitkeep` | Directory placeholder | Ensures the `assets` directory is tracked by Git even if empty [.github/FUNDING.yml:1-1]() |

### Code Entity Association
This diagram bridges the visual assets to their functional roles in the documentation.

**Documentation Asset Mapping**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        S1["WeChat Donation"]
        S2["International Support"]
    end

    subgraph "Code_Entity_Space"
        F1["assets/wechat-sponsor.jpg"]
        F2["assets/bmc-sponsor.png"]
        F3[".github/FUNDING.yml"]
    end

    S1 --- F1
    S2 --- F2
    S2 --- F3
```

**Sources:**
* [assets/wechat-sponsor.jpg:1-53]()
* [assets/bmc-sponsor.png:1-15]()
* [.github/FUNDING.yml:1-3]()

---

## Issue Prioritization Policy

To sustain the long-term development of the `a-stock-data` skill and manage the maintainer's bandwidth, the project implements a tiered issue prioritization policy. While the project remains open-source under the Apache License 2.0, technical support and feature requests are triaged based on community contribution and sponsorship status.

### Priority Levels

1.  **Critical Bugs (All Users)**: Regressions or broken endpoints that affect the core functionality of the 7-layer architecture (e.g., protocol failures in `mootdx` or auth changes in `iwencai`).
2.  **Sponsor Requests**: Feature requests, new endpoint integrations (e.g., adding more `eastmoney_datacenter` fields), and specific workflow optimizations requested by sponsors.
3.  **General Enhancements**: Community-suggested features and non-critical refactors.

### Support Channels
*   **GitHub Issues**: The primary technical channel for bug reports and feature tracking.
*   **Buy Me a Coffee / Afdian Messages**: Direct communication for sponsors regarding specific requirements or priority fixes.

**Sources:**
* [.github/FUNDING.yml:1-4]()
* [assets/wechat-sponsor.jpg:1-53]()

---

# Page: Glossary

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