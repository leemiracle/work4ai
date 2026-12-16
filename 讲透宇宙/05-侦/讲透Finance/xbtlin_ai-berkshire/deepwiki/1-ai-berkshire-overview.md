<!-- source: DeepWiki mcp.deepwiki.com · repo xbtlin/ai-berkshire · page 1 AI Berkshire Overview · fetched 2026-11-12 -->

# AI Berkshire Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [ai_CLAUDE.md](ai_CLAUDE.md)
- [assets/2024-returns.jpg](assets/2024-returns.jpg)
- [assets/2025-returns.jpg](assets/2025-returns.jpg)
- [assets/architecture.mmd](assets/architecture.mmd)
- [assets/architecture.png](assets/architecture.png)
- [logs/.gitignore](logs/.gitignore)
- [tools/log-command.sh](tools/log-command.sh)

</details>



**AI Berkshire** is a systematic investment research framework built on [Claude Code](https://claude.ai/code). It is designed to transform the qualitative wisdom of four value investing masters—Warren Buffett, Charlie Munger, Duan Yongping, and Li Lu—into a rigorous, code-driven research pipeline [README.md:7-9]().

The project exists to solve the "fence-sitting" problem of standard LLM analysis by forcing concrete verdicts, applying structured anti-bias mechanisms, and ensuring financial data precision through Python-based verification tools [README.md:51-108]().

## Real-World Track Record

This framework is not theoretical; it is backed by a live, audited portfolio with a documented history of outperforming global indices:

| Metric | 2024 Full Year | 2025 Year-to-Date |
| :--- | :--- | :--- |
| **AI Berkshire Live Portfolio** | **+69.29%** | **+66.38%** |
| S&P 500 | +23.31% | +16.39% |
| Hang Seng Index | +17.67% | +27.77% |
| NASDAQ Composite | +28.64% | +20.36% |

*Cumulative live returns exceed ¥1.46 million over two years [README.md:17-41]().*

## System Architecture

The system follows a three-layer design philosophy that bridges high-level investment intent with low-level data rigor.

### Conceptual Architecture
This diagram illustrates the flow from user intent to the final research report.

```mermaid
graph TB
    User(["👤 User + Claude Code"]) --> Skills["🎯 Skill Layer (Entry Points)"]
    
    subgraph Skills ["Skill Layer"]
        direction LR
        S1["/investment-research"]
        S2["/investment-team"]
        S3["/earnings-review"]
    end

    Skills --> Core["🧠 Agent Layer (The Four Masters)"]

    subgraph Core ["Agent Layer"]
        direction TB
        Lead{{"Team Lead (Synthesis)"}}
        Lead --> A1["Duan Yongping (Business Model)"]
        Lead --> A2["Buffett (Valuation)"]
        Lead --> A3["Munger (Inversion/Moat)"]
        Lead --> A4["Li Lu (Management/Certainty)"]
    end

    Core --> Tools["🔧 Tool & Data Layer"]

    subgraph Tools ["Tool Layer"]
        direction LR
        T1["financial_rigor.py"]
        T2["stock_screener.py"]
        T3["report_audit.py"]
    end

    Tools --> Output(["📄 Structured Reports (reports/)"])
```
Sources: [README.md:154-166](), [assets/architecture.mmd:1-40]()

### Code Entity Mapping
This diagram maps the functional layers to specific files and directories in the repository.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Command["/investment-team"]
        Master1["Buffett Perspective"]
        Master2["Munger Perspective"]
    end

    subgraph "Code Entity Space"
        SkillFile["skills/investment-team.md"]
        Logic["CLAUDE.md (Core Principles)"]
        PythonTool["tools/financial_rigor.py"]
        DataStore["data/watchlist.json"]
        ReportDir["reports/{Company}/"]
    end

    Command -.-> SkillFile
    SkillFile --> Logic
    Logic --> PythonTool
    PythonTool --> DataStore
    Logic --> ReportDir
```
Sources: [CLAUDE.md:8-15](), [CLAUDE.md:42-55](), [README.md:169-211]()

## Major Subsystems

### 1. The Skill System
The framework provides 16+ specialized "Skills" (defined in `skills/*.md`) that serve as entry points for different research scenarios [README.md:169-170]().
*   **Deep Research**: Skills like `/investment-team` launch four parallel agents to conduct a dialectic analysis of a company [README.md:131-143]().
*   **Earnings & Screening**: Skills like `/earnings-review` focus on primary source data (annual reports) rather than secondary commentary [README.md:185]().
*   **Portfolio Management**: Tools for tracking investment theses (`/thesis-tracker`) and optimizing position sizing [README.md:201-203]().

For details, see [Skills Reference](#2).

### 2. The Four Masters Framework
Every major research task is viewed through four distinct lenses to create internal tension and prevent blind spots [README.md:71-81]():
*   **Duan Yongping**: Focuses on business models and the "Right Thing, Right Way" philosophy.
*   **Warren Buffett**: Focuses on "Cash Cow" characteristics and conservative valuation.
*   **Charlie Munger**: Applies "Inversion" (how will this fail?) and "Lollapalooza" effects.
*   **Li Lu**: Focuses on long-term structural trends and management integrity.

For details, see [System Architecture & Design Philosophy](#1.2).

### 3. Financial Rigor & Tools
To prevent LLM "hallucinations" in financial data, the system utilizes Python scripts in the `tools/` directory [README.md:93-106]().
*   **`financial_rigor.py`**: Uses `decimal.Decimal` for exact arithmetic to verify market caps, P/E ratios, and ROE [README.md:101-106](), [CLAUDE.md:110]().
*   **`report_audit.py`**: Performs random sampling of report data to ensure accuracy [CLAUDE.md:110]().

For details, see [Tools & Data Layer](#3).

## Project Structure & Setup

The repository is organized to facilitate rapid deployment within the Claude Code environment:
*   `skills/`: Markdown definitions of research commands [CLAUDE.md:11]().
*   `tools/`: Python utilities for calculation and data fetching [CLAUDE.md:12]().
*   `reports/`: The library of generated research (1,900+ files) [CLAUDE.md:13]().
*   `data/`: Configuration files and watchlists [README.md:162-166]().

For details, see [Getting Started & Project Setup](#1.1).

## Navigation

*   [Getting Started & Project Setup](#1.1) — Installation and workflow conventions.
*   [System Architecture & Design Philosophy](#1.2) — The "Four Masters" dialectic and anti-bias logic.
*   [Skills Reference](#2) — Detailed guide to all 18+ research commands.
*   [Tools & Data Layer](#3) — Technical reference for Python utilities and data schemas.
*   [Bottleneck Map System](#4) — Supply chain arbitrage and trend tracking.
*   [Research Reports Library](#5) — Guide to the 1,900+ research documents.
*   [**Screening Pools & Live Trading**](#6) — Connection between research and real-money execution.

---

