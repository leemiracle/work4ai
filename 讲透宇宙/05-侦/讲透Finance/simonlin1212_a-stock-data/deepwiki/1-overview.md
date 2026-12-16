<!-- source: DeepWiki mcp.deepwiki.com · repo simonlin1212/a-stock-data · page 1 Overview · fetched 2026-11-12 -->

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

