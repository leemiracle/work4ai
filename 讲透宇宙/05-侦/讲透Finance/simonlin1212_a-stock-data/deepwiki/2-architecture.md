<!-- source: DeepWiki mcp.deepwiki.com · repo simonlin1212/a-stock-data · page 2 Architecture · fetched 2026-11-12 -->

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

