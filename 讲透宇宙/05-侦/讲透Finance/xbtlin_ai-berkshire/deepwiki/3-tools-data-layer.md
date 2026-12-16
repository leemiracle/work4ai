<!-- source: DeepWiki mcp.deepwiki.com · repo xbtlin/ai-berkshire · page 3 Tools & Data Layer · fetched 2026-11-12 -->

# Tools & Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [logs/.gitignore](logs/.gitignore)
- [skills/earnings-review.md](skills/earnings-review.md)
- [skills/earnings-team.md](skills/earnings-team.md)
- [skills/financial-data.md](skills/financial-data.md)
- [skills/industry-funnel.md](skills/industry-funnel.md)
- [skills/industry-research.md](skills/industry-research.md)
- [skills/investment-checklist.md](skills/investment-checklist.md)
- [skills/investment-research.md](skills/investment-research.md)
- [skills/investment-team.md](skills/investment-team.md)
- [skills/management-deep-dive.md](skills/management-deep-dive.md)
- [skills/portfolio-review.md](skills/portfolio-review.md)
- [skills/private-company-research.md](skills/private-company-research.md)
- [skills/thesis-tracker.md](skills/thesis-tracker.md)
- [tools/financial_rigor.py](tools/financial_rigor.py)
- [tools/log-command.sh](tools/log-command.sh)
- [tools/xueqiu_scraper.py](tools/xueqiu_scraper.py)

</details>



The **Tools & Data Layer** provides the computational engine and structured information storage for the AI Berkshire framework. While [Skills Reference](#2) define the high-level research workflows, the Python utilities in `tools/` and the JSON/CSV files in `data/` ensure that every report is grounded in precise arithmetic and verified facts.

## System Integration Overview

The following diagram illustrates how Natural Language Skills interface with the Code Entity Space to perform rigorous financial analysis.

### Tool Invocation & Data Flow
Title: Skill-to-Tool Interaction Map
```mermaid
graph TD
    subgraph "Natural Language Space (Skills)"
        A["/investment-research"] 
        B["/earnings-review"]
        C["/investment-checklist"]
    end

    subgraph "Code Entity Space (Tools & Data)"
        D["tools/financial_rigor.py"]
        E["tools/report_audit.py"]
        F["tools/stock_screener.py"]
        G["data/watchlist.json"]
        H["data/fundamentals.json"]
    end

    A -->|Calls| D
    B -->|Calls| D
    C -->|Calls| D
    
    A -.->|Final Audit| E
    B -.->|Final Audit| E
    
    F -->|Reads| G
    F -->|Writes| H
```
Sources: [skills/investment-research.md:55-85](), [skills/earnings-review.md:78-92](), [skills/investment-checklist.md:69-74]()

---

## 3.1 Financial Rigor & Audit Tools

To eliminate the "LLM math" problem, AI Berkshire mandates the use of specialized Python utilities for all numerical operations. These tools use a high-precision `Decimal` engine to avoid floating-point drift common in financial calculations.

### Core Utilities
*   **`tools/financial_rigor.py`**: The primary engine for valuation. It provides CLI commands like `verify-market-cap` to cross-check Price × Shares against reported figures, and `three-scenario` for calculating Bear/Base/Bull cases [tools/financial_rigor.py:1-16]().
*   **`tools/report_audit.py`**: Implements the "Pass/Reject" (准出/打回) verdict system. Before any report is finalized, this tool extracts a 15% random sample of data points for manual verification against primary sources [skills/investment-research.md:211-236]().

For details, see [Financial Rigor & Audit Tools](#3.1).

Sources: [tools/financial_rigor.py:28-38](), [skills/investment-research.md:66-85]()

---

## 3.2 Data Acquisition & Screening Tools

These tools automate the "top-of-funnel" research process, moving from thousands of tickers to a handful of high-probability candidates.

### Tool Categories
| Tool | Purpose | Key Functionality |
| :--- | :--- | :--- |
| `stock_screener.py` | Multi-dimensional screening | Filters by 6-dimension scoring (Momentum + Value) |
| `ashare_data.py` | A-Share API integration | Fetches data from Tencent/Eastmoney APIs |
| `xueqiu_scraper.py` | Sentiment & Social data | Uses Playwright to scrape specific user timelines (e.g., Duan Yongping) [tools/xueqiu_scraper.py:1-23]() |
| `morningstar_fair_value.py` | Valuation Anchoring | Batch fetches Morningstar's proprietary quantitative fair value [3.2]() |

For details, see [Data Acquisition & Screening Tools](#3.2).

Sources: [tools/xueqiu_scraper.py:1-29](), [Wiki Table of Contents:3.2]()

---

## 3.3 Data Files & Watchlist Configuration

The `data/` directory serves as the system's "long-term memory," storing ticker metadata and historical financial performance.

### Structured Data Entities
Title: Data Layer Entity Relationship
```mermaid
erDiagram
    WATCHLIST_JSON {
        string ticker
        string category "us_ai_chip | hk_internet | a_share"
        string sector
    }
    FUNDAMENTALS_JSON {
        string ticker
        float revenue_history
        float net_income_history
        float fcf_yield
    }
    MORNINGSTAR_CSV {
        string ticker
        float fair_value
        int star_rating
    }
    
    WATCHLIST_JSON ||--o{ FUNDAMENTALS_JSON : "tracks"
    WATCHLIST_JSON ||--o| MORNINGSTAR_CSV : "references"
```

*   **`data/watchlist.json`**: Categorizes companies into strategic buckets such as `us_ai_infra` or `hk_internet` to guide the `/industry-funnel` skill.
*   **`data/fundamentals.json`**: Stores quarterly earnings history used for trend analysis in `earnings-review`.

For details, see [Data Files & Watchlist Configuration](#3.3).

Sources: [Wiki Table of Contents:3.3](), [skills/industry-research.md:102-109]()

---

