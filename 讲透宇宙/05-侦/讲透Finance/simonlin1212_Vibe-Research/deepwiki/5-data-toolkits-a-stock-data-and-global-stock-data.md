<!-- source: DeepWiki mcp.deepwiki.com · repo simonlin1212/Vibe-Research · page 5 Data Toolkits: a-stock-data and global-stock-data · fetched 2026-11-12 -->

# Data Toolkits: a-stock-data and global-stock-data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [a-stock-data/CHANGELOG.md](a-stock-data/CHANGELOG.md)
- [global-stock-data/CHANGELOG.md](global-stock-data/CHANGELOG.md)

</details>



Vibe-Research is powered by two specialized data toolkits that serve as the backend's data acquisition layer. These toolkits are "vendored" into the repository, meaning they are included as standalone, self-contained directories (`a-stock-data/` and `global-stock-data/`) that provide both the logic for data retrieval and the documentation (via `SKILL.md`) for AI agents to understand how to use them.

## Overview of the Data Layer

The system bridges "Natural Language Space" (user queries) to "Code Entity Space" (specific API calls) by mapping AI tools to functions defined in these toolkits. The backend modules `backend/astock.py` and `backend/gstock.py` act as consumers of these toolkits, providing a unified interface for the rest of the application.

### Toolkit Consumption Architecture

The following diagram illustrates how the backend consumes these toolkits to serve data to the AI tools and the frontend.

**Data Flow: From Toolkit to AI Tool**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Query: 'Show me AAPL valuation'"]
        AI["AI Agent (chat.py)"]
    end

    subgraph "Backend Integration (Code Entity Space)"
        Tools["backend/tools.py: get_stock_data"]
        GStock["backend/gstock.py: get_stock_financials"]
    end

    subgraph "Data Toolkits (Vendored)"
        GToolkit["global-stock-data/SKILL.md"]
        EM_Get["a-stock-data/SKILL.md: em_get()"]
    end

    User --> AI
    AI --> Tools
    Tools --> GStock
    GStock --> GToolkit
    GToolkit --> EM_Get
```
**Sources:** [README.md:106-126](), [backend/tools.py:1-20](), [backend/astock.py:1-30]()

---

## The "Skill File" Concept

Both toolkits revolve around a `SKILL.md` file. This is a technical specification designed for both humans and Large Language Models (LLMs).

*   **Self-Contained Code**: Each section contains copy-pasteable Python snippets that use only standard libraries (like `requests`) or a few specific dependencies (`pandas`, `mootdx`).
*   **Layered Architecture**: Data is organized into layers (e.g., Quote Layer, Financial Layer, Capital Flow Layer) to help agents navigate the breadth of available data.
*   **Discovery**: The `SKILL.md` file includes a "Router Table" that allows an agent to quickly find the correct function for a specific data requirement without reading the entire 50KB+ file.

**Sources:** [a-stock-data/CHANGELOG.md:85-88](), [a-stock-data/CHANGELOG.md:101-106]()

---

## Compliance and Data Sourcing

Vibe-Research adheres to a strict compliance-first data sourcing policy. Data sources are categorized into tiers to ensure reliability and legal safety.

| Tier | Description | Sources Examples |
| :--- | :--- | :--- |
| **S-Tier** | Official, Public, Redistributable | SEC EDGAR, US Treasury, CFTC |
| **B-Tier** | Professional/Self-Regulatory, Commercial use requires check | FINRA |
| **C-Tier** | Commercial Web APIs, usage subject to ToS | EastMoney, Yahoo Finance, Sina, Tencent |

**System Compliance Mapping**
```mermaid
graph LR
    subgraph "Compliance Tiers"
        S["S-Tier (Official)"]
        B["B-Tier (SRO)"]
        C["C-Tier (Web)"]
    end

    subgraph "Code Entities"
        SEC["global-stock-data: official_get"]
        FINRA["global-stock-data: short_volume_all"]
        EM["a-stock-data: em_get"]
    end

    S --- SEC
    B --- FINRA
    C --- EM
```
**Sources:** [global-stock-data/CHANGELOG.md:131-140](), [README.md:104-105]()

---

## a-stock-data: A-Share Data Skill

The `a-stock-data` toolkit (v3.5.1) is the primary engine for China A-share data. It features a 10-layer architecture and 44 distinct endpoints. Key highlights include:

*   **Anti-Ban Strategy**: Implements the `em_get` wrapper with intelligent throttling to prevent IP blocks from EastMoney.
*   **Ticker Normalization**: The `get_prefix` function handles the "000001 collision" (Ping An Bank vs. SSE Index) and ensures correct routing for SH/SZ/BJ markets.
*   **Advanced Data**: Includes specialized layers for "Limit-up Pools" (打板层), Dragon-Tiger boards, and Northbound capital flows.

For a deep dive into the A-share toolkit, see **[a-stock-data: A-Share Data Skill](#5.1)**.

**Sources:** [README.md:84-90](), [a-stock-data/CHANGELOG.md:3-33]()

---

## global-stock-data: US/HK Market Data Skill

The `global-stock-data` toolkit (v2.0.3) provides coverage for US and Hong Kong markets, as well as global indices. It features a 13-layer architecture and 30+ endpoints. Key highlights include:

*   **Official Data Priority**: Prioritizes SEC EDGAR for financials and CBOE for options over third-party scrapers.
*   **SEC Pipeline**: Converts tickers to CIKs to fetch XBRL facts and market-wide frames (e.g., "Show me all companies with Net Income > $1B").
*   **Options & Flow**: Provides CBOE options chains with full Greeks and 0DTE (Zero Days to Expiration) flow detection.

For a deep dive into the Global market toolkit, see **[global-stock-data: US/HK Market Data Skill](#5.2)**.

**Sources:** [README.md:92-97](), [global-stock-data/CHANGELOG.md:117-130]()

---

