# Page: AI Berkshire Overview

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

# Page: Getting Started & Project Setup

# Getting Started & Project Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [ai_CLAUDE.md](ai_CLAUDE.md)
- [logs/.gitignore](logs/.gitignore)
- [tools/log-command.sh](tools/log-command.sh)
- [tools/xueqiu_scraper.py](tools/xueqiu_scraper.py)

</details>



This page provides technical instructions for installing, configuring, and running the AI Berkshire investment research framework. It covers the environment setup, the integration of Claude "Skills," the project's memory and instruction architecture, and the logging and workflow conventions required for contributing to the repository.

## Installation and Repository Setup

AI Berkshire is designed to run within the [Claude Code](https://github.com/anthropics/claude-code) environment. The project is structured to maintain a local research environment while syncing final reports to a remote GitHub repository.

### 1. Clone the Repository
The project should be cloned to a specific local path to ensure consistency with internal tool paths and script references.

```bash
cd ~
git clone https://github.com/xbtlin/ai-berkshire.git
cd ai-berkshire
```
[CLAUDE.md:89-90]()

### 2. Installing Research Skills
The core logic of AI Berkshire resides in "Skills"—specialized markdown files that define complex research workflows. These must be copied to Claude's command directory to be globally accessible.

```bash
cp skills/*.md ~/.claude/commands/
```
[CLAUDE.md:11-11]()

### 3. Tool Dependencies
The system utilizes Python-based tools for financial calculations and data acquisition. Ensure you have the necessary dependencies for tools like `playwright` (used for Xueqiu scraping).

```bash
pip install playwright
playwright install chromium
```
[tools/xueqiu_scraper.py:39-40]()

---

## Project Configuration Files

The framework uses two primary files to maintain state and provide high-level instructions to the AI agent.

### CLAUDE.md: Project Instructions
This file serves as the "System Prompt" extension. It defines the project structure, naming conventions for reports, and the **Core Investment Principles**.
*   **Highest Priority**: Objectivity and financial rigor [CLAUDE.md:68-76]().
*   **Report Structure**: Defines how directories like `reports/{Company}/` should be organized [CLAUDE.md:58-66]().
*   **Mandatory Checks**: Requires manual market cap verification (Price × Shares) and the use of `tools/financial_rigor.py` for all metrics [CLAUDE.md:106-112]().

### ai_CLAUDE.md: Memory & State
This file acts as a persistent memory layer. It records:
*   **User Persona**: Value investing style focusing on China Internet, Consumer, and AI sectors [ai_CLAUDE.md:5-9]().
*   **Historical Decisions**: Records why certain stocks were upgraded or downgraded (e.g., Meituan's moat re-evaluation) [ai_CLAUDE.md:21-30]().
*   **Skill Evolution**: Tracks the versioning of research workflows from V1 to V2 [ai_CLAUDE.md:31-39]().

---

## Logging Subsystem

AI Berkshire implements a lightweight logging system to track user interactions and maintain an audit trail of research commands.

### Implementation: tools/log-command.sh
This script is triggered by the `user_prompt_submit` hook. It captures the user's input, truncates it to 200 characters for brevity, and appends it to a JSONL file.

**Data Flow: Command Logging**

```mermaid
graph TD
    User["User Input"] --> Hook["user_prompt_submit hook"]
    Hook --> Script["tools/log-command.sh"]
    Script --> Filter{"Is Prompt Empty?"}
    Filter -- "No" --> Process["Truncate to 200 chars & Escape Quotes"]
    Process --> LogFile["logs/command-log.jsonl"]
    LogFile --> Counter["logs/.counter"]
    Counter --> Feedback{"Count % 10 == 0?"}
    Feedback -- "Yes" --> Notify["Claude UI: Suggest /command-log"]
```
Sources: [tools/log-command.sh:1-40](), [.gitignore:1-2]()

---

## Data Acquisition: Xueqiu Scraper

A key component for gathering "first-hand" investment insights (specifically from Duan Yongping) is the `tools/xueqiu_scraper.py`.

### Key Functions
*   **`interactive_login`**: Launches a headful browser for manual login (QR/SMS) and saves the session state to `xueqiu_state.json` [tools/xueqiu_scraper.py:111-151]().
*   **`browser_fetch_json`**: A dual-channel fetcher that attempts to use the page's JS context first to bypass anti-bot headers, falling back to `APIRequestContext` [tools/xueqiu_scraper.py:62-101]().
*   **`verify_login`**: Validates the session by attempting to fetch a user timeline [tools/xueqiu_scraper.py:103-109]().

**Entity Mapping: Scraper Workflow**

```mermaid
graph LR
    subgraph "Natural Language Space"
        "Search Duan Yongping's PDD comments"
    end

    subgraph "Code Entity Space"
        CLI["python3 xueqiu_scraper.py"] -- "--user-id" --> UID["1247347556"]
        CLI -- "--keywords" --> KW["拼多多,PDD"]
        CLI -- "uses" --> State["/tmp/xueqiu_state.json"]
        UID --> Fetch["browser_fetch_json()"]
        Fetch --> Output["reports/拼多多/段永平雪球发言.md"]
    end
```
Sources: [tools/xueqiu_scraper.py:18-29](), [tools/xueqiu_scraper.py:62-63](), [tools/xueqiu_scraper.py:149-150]()

---

## GitHub Workflow Conventions

The project follows a strict synchronization policy to avoid merge conflicts and ensure only high-quality reports are committed.

| Step | Action | Command |
| :--- | :--- | :--- |
| **1. Sync** | Pull latest changes from remote (Rebase is mandatory) | `git pull --rebase origin main` |
| **2. Stage** | Add only final reports (exclude intermediate logs/data) | `git add reports/company-name/report.md` |
| **3. Commit** | Use Chinese descriptions for commit messages | `git commit -m "添加xxx报告"` |
| **4. Push** | Upload to GitHub | `git push origin main` |

### Excluded Files
The `.gitignore` prevents sensitive or temporary data from being leaked:
*   `logs/command-log.jsonl`: Local command history [.gitignore:1-1]().
*   `/tmp/xueqiu_state.json`: Personal login cookies [.gitignore:7-7]().
*   `data_collection.md`: Intermediate research notes [CLAUDE.md:93-93]().

Sources: [CLAUDE.md:87-104](), [.gitignore:1-8]()

---

# Page: System Architecture & Design Philosophy

# System Architecture & Design Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [assets/2024-returns.jpg](assets/2024-returns.jpg)
- [assets/2025-returns.jpg](assets/2025-returns.jpg)
- [assets/architecture.mmd](assets/architecture.mmd)
- [assets/architecture.png](assets/architecture.png)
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

</details>



The AI Berkshire framework is engineered to transform Large Language Models (LLMs) from generic conversationalists into disciplined financial analysts. The system prioritizes **decision-making over description** and **rigor over verbosity**.

## Four-Layer Architecture

The system operates through a hierarchical structure that bridges high-level investment intent with low-level data verification.

### Data Flow & Component Diagram
This diagram illustrates how a user request flows through the specialized layers to produce a verified research report.

```mermaid
graph TD
    User["User (Claude Code CLI)"] -- "Invokes /skill" --> SkillLayer["Skill Layer (skills/*.md)"]
    
    subgraph "Logic & Orchestration"
        SkillLayer -- "Defines Task" --> AgentLayer["Agent Layer (Multi-Agent Team)"]
        AgentLayer -- "TeamLead (you)" --> A1["business-analyst (Duan Yongping)"]
        AgentLayer -- "TeamLead (you)" --> A2["financial-analyst (Buffett)"]
        AgentLayer -- "TeamLead (you)" --> A3["industry-researcher (Munger)"]
        AgentLayer -- "TeamLead (you)" --> A4["risk-assessor (Li Lu)"]
    end

    subgraph "Execution & Verification"
        A1 & A2 & A3 & A4 -- "Calls" --> ToolLayer["Tool Layer (tools/*.py)"]
        ToolLayer -- "verify-market-cap" --> Rigor["financial_rigor.py"]
        ToolLayer -- "extract/verdict" --> Audit["report_audit.py"]
    end

    subgraph "Persistence"
        AgentLayer -- "Writes" --> ReportLayer["Report Layer (reports/{Company}/)"]
        ReportLayer -- "git push" --> GitHub["GitHub Repository"]
    end

    style SkillLayer stroke-width:2px
    style AgentLayer stroke-width:2px
    style ToolLayer stroke-width:2px
    style ReportLayer stroke-width:2px
```
**Sources:** [README.md:154-167](), [CLAUDE.md:8-15](), [skills/investment-team.md:11-17]()

### Layer Definitions
1.  **Skill Layer**: Entry points defined as markdown files in `skills/`. These act as "system prompts" for specific investment workflows (e.g., `/investment-research`).
2.  **Agent Layer**: Orchestrates multiple parallel sub-agents using the `Team` and `Task` tools. This layer enforces the "Four Masters" dialectic.
3.  **Tool Layer**: Python-based utilities (`tools/`) that handle precise calculations and data auditing, bypassing the LLM's inherent math weaknesses.
4.  **Report Layer**: The structured output stored in `reports/`, organized by company and date, serving as the system's "long-term memory."

**Sources:** [README.md:162-166](), [CLAUDE.md:19-38](), [skills/investment-team.md:34-43]()

---

## The Four Masters Dialectic Framework

The core design philosophy is rooted in the "Four Masters" framework, which simulates a boardroom debate between four distinct investment philosophies to avoid confirmation bias.

| Master | Perspective | Key Code Implementation |
| :--- | :--- | :--- |
| **Duan Yongping (段永平)** | Business Essence | Focuses on "Right Business" and "Right People". Evaluates pricing power and C2M models. [skills/investment-research.md:100-110]() |
| **Warren Buffett (巴菲特)** | Financial Rigor | Focuses on "Moat" and "Margin of Safety". Prioritizes Free Cash Flow (FCF) and ROE. [skills/investment-research.md:112-122]() |
| **Charlie Munger (芒格)** | Inversion Thinking | Focuses on "Lollapalooza effects" and "Inversion". Asks: "How will this company die?" [skills/investment-research.md:128-137]() |
| **Li Lu (李录)** | Civilization Trends | Focuses on long-term structural shifts and management integrity (The "Li Lu Rule"). [skills/investment-research.md:148-157]() |

**Sources:** [README.md:69-81](), [skills/investment-team.md:11-17](), [skills/investment-research.md:7-8]()

---

## Anti-Bias & Financial Rigor Mechanisms

LLMs are prone to "hallucinations" and "fence-sitting." AI Berkshire implements structural constraints to ensure objectivity.

### Information Richness Rating (A/B/C)
Before analysis, the system assesses data availability to prevent the "illusion of certainty."
*   **A-Level**: Abundant data (e.g., Apple). Focuses on contrarian views.
*   **B-Level**: Moderate data. Flags estimated metrics with confidence scores.
*   **C-Level**: Scarce data (e.g., private startups). Switches to "First Principles" mode.

**Sources:** [skills/investment-research.md:11-33](), [skills/investment-team.md:21-32]()

### Precision Engineering with `financial_rigor.py`
To prevent floating-point errors and unit confusion (e.g., HKD vs. CNY), the system uses `decimal.Decimal` for all calculations.

```mermaid
sequenceDiagram
    participant A as Agent (LLM)
    participant T as financial_rigor.py
    participant D as Data Source (Web)

    A->>D: Fetch Price & Shares
    D-->>A: $510, 9.11B Shares
    A->>T: verify_market_cap(price=510, shares=9.11e9)
    Note over T: Uses decimal.Decimal<br/>for exact precision
    T-->>A: Calculated: 4.6461T (Deviation 0.08%)
    A->>A: Proceed with Analysis
```
**Sources:** [tools/financial_rigor.py:28-38](), [tools/financial_rigor.py:61-91](), [README.md:93-107]()

---

## Code Entity Space: Key Classes and Functions

The following table maps design principles to specific code entities within the `tools/` and `skills/` directories.

| System Concept | Code Entity | Implementation Detail |
| :--- | :--- | :--- |
| **Exact Math** | `tools/financial_rigor.py` | `exact()` function converts floats to `Decimal` strings to avoid drift. [tools/financial_rigor.py:31-37]() |
| **Valuation Check** | `verify_valuation` | Computes PE, PB, ROE, and FCF Yield using `_CTX.divide`. [tools/financial_rigor.py:98-160]() |
| **Multi-Source Audit** | `cross_validate` | Compares data from multiple sources (e.g., Macrotrends vs. Yahoo) and flags >2% deviation. [tools/financial_rigor.py:167-198]() |
| **Quality Control** | `report_audit.py` | Performs 15% random sampling of report data for human-in-the-loop verification. [skills/investment-research.md:211-236]() |
| **Dialectic Orchestration** | `TaskCreate` | Used in `skills/investment-team.md` to launch 4 parallel `general-purpose` sub-agents. [skills/investment-team.md:40-93]() |

**Sources:** [tools/financial_rigor.py:1-160](), [skills/investment-team.md:94-129](), [skills/investment-research.md:55-92]()

---

## Objectivity Principles (Highest Priority)

As defined in the project instructions, every research task must adhere to these non-negotiable standards:
1.  **Fact/Opinion Separation**: Facts must have data citations; opinions must be explicitly labeled. [CLAUDE.md:70-73]()
2.  **No Pre-set Stance**: Agents are forbidden from being "bullish" or "bearish" until data is processed. [CLAUDE.md:72]()
3.  **Mandatory Mirror Test**: If a buy/sell thesis cannot be articulated in 5 sentences, the trade is rejected. [README.md:67](), [skills/investment-checklist.md:175-186]()
4.  **Intellectual Honesty**: The system must say "I don't know" for C-level information gaps rather than speculating. [README.md:91](), [skills/investment-team.md:213]()

**Sources:** [CLAUDE.md:68-77](), [README.md:83-93]()

---

# Page: Skills Reference

# Skills Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [logs/.gitignore](logs/.gitignore)
- [reports/bottleneck-map/daily/2026-05-25-am.md](reports/bottleneck-map/daily/2026-05-25-am.md)
- [skills/bottleneck-hunter.md](skills/bottleneck-hunter.md)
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

</details>



This page provides a technical overview of the 18 specialized investment research skills available in the AI Berkshire framework. These skills are defined as Markdown instruction sets in the `skills/` directory and are designed to be executed by the Claude Code environment.

The system follows a strict hierarchical execution model where high-level **Skills** orchestrate multiple **Agents**, which in turn utilize Python-based **Tools** and multi-source **Data** to generate standardized **Reports**.

## Skill Invocation & Execution Model

Skills are invoked via the Claude Code CLI using the `/` prefix (e.g., `/investment-research`). Each skill follows a standardized execution lifecycle to ensure financial rigor and objectivity.

### The Standard Execution Lifecycle

1.  **Bias Awareness**: Assessing the "AI Researchability" of the target based on information density (A/B/C rating).
2.  **Parallel Data Acquisition**: Spawning background agents to fetch data from independent sources (e.g., Macrotrends, SEC EDGAR, Aastocks).
3.  **Programmatic Verification**: Calling `tools/financial_rigor.py` to perform exact Decimal arithmetic on market caps, valuations, and growth rates.
4.  **Framework Analysis**: Applying the "Four Masters" dialectic (Buffett, Munger, Duan Yongping, Li Lu).
5.  **Audit & Verdict**: Running `tools/report_audit.py` for a 15% random data sample check before final report release.

### System Flow Diagram

Title: AI Berkshire Skill Execution Pipeline
```mermaid
graph TD
    User["User Input"] -- "/skill-name" --> Controller["Skill Controller (skills/*.md)"]
    Controller -- "Spawn" --> Agents["Multi-Agent Team"]
    
    subgraph "Data & Rigor Layer"
        Agents -- "Fetch" --> Sources["Web Sources (Macrotrends, SEC, etc.)"]
        Agents -- "Validate" --> Rigor["tools/financial_rigor.py"]
    end
    
    Rigor -- "Exact Calculation" --> Agents
    Agents -- "Synthesize" --> Auditor["tools/report_audit.py"]
    
    Auditor -- "Pass" --> Output["reports/{Company}/report.md"]
    Auditor -- "Reject" --> Agents
```
Sources: [CLAUDE.md:11-15](), [skills/investment-research.md:7-92](), [skills/investment-team.md:5-214]()

---

## Skill Categories

The 18 skills are organized into four functional groups, each targeting a specific phase of the investment lifecycle.

### 1. Deep Research Skills
These are the core analytical engines of the system. They focus on exhaustive, bottom-up fundamental analysis of individual companies, whether public or private.

*   **`/investment-research`**: A single-agent 7-module comprehensive analysis.
*   **`/investment-team`**: A multi-agent parallel research workflow involving four specialized roles (Business, Financial, Industry, Risk).
*   **`/management-deep-dive`**: Focused assessment of CEO capital allocation and integrity.
*   **`/private-company-research`**: Specialized "detective" framework for companies without standardized filings (e.g., SpaceX, ByteDance).
*   **`/deep-company-series`**: Generates an 8-part long-form research series.

For details, see [Deep Research Skills](#2.1).

### 2. Earnings & Screening Skills
These skills handle high-frequency data events and top-down funneling to identify new investment candidates.

*   **`/earnings-review`**: Direct extraction and analysis of primary sources (10-K, 10-Q, and call transcripts).
*   **`/earnings-team`**: A collaborative pipeline that converts raw earnings data into public-facing content.
*   **`/investment-checklist`**: A 6-gate "Buffett-style" filter to quickly eliminate low-quality ideas.
*   **`/quality-screen`**: Quantitative filtering based on 7 hard financial metrics.
*   **`/industry-research`**: Full-sector panorama mapping from raw materials to end consumers.
*   **`/industry-funnel`**: Multi-stage screening that narrows 30-60 stocks down to 3 high-conviction candidates.

For details, see [Earnings & Screening Skills](#2.2).

### 3. Portfolio, Monitoring & Content Skills
These skills manage existing positions, track investment theses over time, and handle external communication.

*   **`/portfolio-review`**: Quantitative position sizing and rebalancing logic.
*   **`/thesis-tracker`**: Maintains a "Thesis Health Score" and monitors "Red Lines" for active holdings.
*   **`/news-pulse`**: Rapid attribution analysis of news events to underlying business value.
*   **`/wechat-article`**: A three-agent pipeline (Research -> Edit -> Review) for content production.
*   **`/dyp-ask`**: A persona-based skill for consulting the "Duan Yongping" mental model.

For details, see [Portfolio, Monitoring & Content Skills](#2.3).

### 4. Bottleneck Hunter Skill
A specialized alpha-generation skill that identifies investment opportunities by locating physical supply chain constraints.

*   **`/bottleneck-hunter`**: Decomposes "Super Trends" into physical layers (0-4) to find "咽喉" (throat) companies—sole-source suppliers with massive pricing power.

For details, see [Bottleneck Hunter Skill](#2.4).

---

## Technical Integration: Skills to Tools

Skills do not perform calculations themselves. They act as orchestrators that call specific Python utilities to maintain "Financial Rigor."

Title: Skill-to-Tool Mapping (Entity Association)
```mermaid
graph LR
    subgraph "Natural Language Space (Skills)"
        IR["/investment-research"]
        IT["/investment-team"]
        ER["/earnings-review"]
        BH["/bottleneck-hunter"]
    end

    subgraph "Code Entity Space (Tools)"
        VMC["verify-market-cap"]
        VV["verify-valuation"]
        CV["cross-validate"]
        TS["three-scenario"]
        RA["report_audit.py"]
    end

    IR --> VV
    IT --> VMC
    IT --> TS
    ER --> CV
    BH --> VV
    IR --> RA
```
Sources: [skills/investment-research.md:68-85](), [skills/investment-team.md:64-69](), [skills/earnings-review.md:80-92](), [tools/financial_rigor.py:1-16]()

## Financial Data Standards

All skills adhere to a strict data hierarchy to prevent LLM "hallucination" and ensure data provenance.

| Region | Primary Source | Secondary Source | Verification Tool |
| :--- | :--- | :--- | :--- |
| **US Stocks** | Macrotrends | StockAnalysis | `financial_rigor.py` |
| **HK Stocks** | Aastocks | Macrotrends (ADR) | `financial_rigor.py` |
| **A-Shares** | Eastmoney | CNINFO | `financial_rigor.py` |

Sources: [skills/financial-data.md:7-31](), [skills/investment-research.md:35-41]()

---

# Page: Deep Research Skills

# Deep Research Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [ai_CLAUDE.md](ai_CLAUDE.md)
- [assets/2024-returns.jpg](assets/2024-returns.jpg)
- [assets/2025-returns.jpg](assets/2025-returns.jpg)
- [assets/architecture.mmd](assets/architecture.mmd)
- [assets/architecture.png](assets/architecture.png)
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

</details>



This page provides a detailed technical reference for the core deep research skills within the AI Berkshire framework. These skills are designed to move beyond generic AI summaries by enforcing a 7-module execution flow, multi-agent parallelism, and rigorous financial validation.

## Core Deep Research Skills

The following skills represent the "Deep Research" tier of the system, focusing on exhaustive qualitative and quantitative analysis of single entities or entire industry chains.

| Skill | Purpose | Key File |
|-------|---------|----------|
| `/investment-research` | Comprehensive 4-master analysis for a single company. | [skills/investment-research.md:1-234]() |
| `/investment-team` | Multi-agent parallel research simulating a full analyst team. | [skills/investment-team.md:1-212]() |
| `/management-deep-dive` | Vertical research into leadership, culture, and decision-making. | [skills/management-deep-dive.md:1-50]() |
| `/private-company-research` | Specialized framework for information-scarce private entities. | [skills/private-company-research.md:1-307]() |
| `/deep-company-series` | Generates an 8-part long-form series (120k+ words). | [README.md:179-179]() |

**Sources:** [README.md:171-180](), [skills/investment-research.md:1-5]()

---

## 7-Module Execution Flow

The standard research logic follows a sequential path that integrates the philosophies of Buffett, Munger, Duan Yongping, and Li Lu.

### Data Flow Diagram: Research Execution

This diagram maps the natural language research stages to the specific logic defined in the skill files.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["/investment-research [Company]"]
        B["Business Essence"]
        C["Moat Assessment"]
        D["Inversion Thinking"]
        E["Management Audit"]
        F["Civilization Trends"]
        G["Valuation & MOS"]
    end

    subgraph "Code Entity Space"
        A --> |"Triggers"| S1["skills/investment-research.md"]
        S1 --> |"Module 1"| M1["Data Collection & Cross-Validation"]
        M1 --> |"calls"| T1["tools/financial_rigor.py"]
        S1 --> |"Module 2"| M2["Duan Yongping Framework"]
        S1 --> |"Module 3"| M3["Buffett Moat Logic"]
        S1 --> |"Module 4"| M4["Munger Inversion Check"]
        S1 --> |"Module 5"| M5["Management Evaluation"]
        S1 --> |"Module 6"| M6["Li Lu Macro Trends"]
        S1 --> |"Module 7"| M7["Financial Rigor Audit"]
    end

    M7 --> |"writes"| R["[Company]投资研究报告.md"]
```
**Sources:** [skills/investment-research.md:7-175](), [tools/financial_rigor.py:1-16]()

---

## Multi-Agent Parallelism (`/investment-team`)

The `/investment-team` skill utilizes the `Team` and `Task` tools to launch four specialized agents simultaneously. This architecture ensures that different investment perspectives challenge each other rather than converging on a single biased consensus.

### Team Structure & Roles
| Agent Name | Master Perspective | Primary Responsibility |
|------------|--------------------|------------------------|
| `business-analyst` | Duan Yongping | Moat, product-market fit, and business essence. |
| `financial-analyst` | Warren Buffett | Financial statements, ROE, and intrinsic value. |
| `industry-researcher` | Charlie Munger | Competitive landscape and industry dynamics. |
| `risk-assessor` | Li Lu | Long-term risks, management integrity, and regulation. |

### Implementation Detail: Parallel Task Invocation
The system is required to call all four tasks in a single message to ensure true parallelism [skills/investment-team.md:96-96](). Each agent must use `WebSearch` and `tools/financial_rigor.py` independently [skills/investment-team.md:114-118]().

```mermaid
sequenceDiagram
    participant TL as Team Lead (User/Skill)
    participant BA as business-analyst
    participant FA as financial-analyst
    participant IR as industry-researcher
    participant RA as risk-assessor

    TL->>BA: TaskCreate (Subject: Business Model)
    TL->>FA: TaskCreate (Subject: Financials/Valuation)
    TL->>IR: TaskCreate (Subject: Industry Landscape)
    TL->>RA: TaskCreate (Subject: Risk/Management)
    
    Note over BA,RA: Parallel Execution (WebSearch + tools/financial_rigor.py)
    
    BA-->>TL: SendMessage (Analysis Report)
    FA-->>TL: SendMessage (Analysis Report)
    IR-->>TL: SendMessage (Analysis Report)
    RA-->>TL: SendMessage (Analysis Report)
    
    TL->>TL: Synthesize Final Report
    TL->>TL: Execute report_audit.py (15% Sample)
```
**Sources:** [skills/investment-team.md:11-143](), [skills/investment-team.md:185-196]()

---

## Financial Rigor & Anti-Bias Mechanisms

To prevent "hallucinations" and "fence-sitting," the deep research skills enforce two critical technical layers:

### 1. The Decimal Engine
The system prohibits LLM "mental math." All calculations (PE, Market Cap, DCF) must be performed by `tools/financial_rigor.py` using Python’s `decimal.Decimal` to avoid floating-point errors [tools/financial_rigor.py:28-37]().
*   **Market Cap Verification**: `verify-market-cap --price {P} --shares {S} --reported {R}` [tools/financial_rigor.py:61-65]().
*   **Three-Scenario DCF**: `three-scenario --growth {G1 G2 G3} --pe {P1 P2 P3}` [skills/investment-research.md:165-168]().

### 2. Information Richness Rating (A/B/C)
Before research begins, the system must categorize the target company's data availability:
*   **A (Abundant)**: Focus on contrarian views to avoid "consensus traps."
*   **B (Moderate)**: Annotate all estimated data with confidence levels.
*   **C (Scarce)**: Switch to "First Principles" mode, focusing on customer value and unit economics rather than full reports.

**Sources:** [skills/investment-research.md:13-33](), [tools/financial_rigor.py:61-92](), [skills/financial-data.md:3-51]()

---

## The Four Masters Dialectic

The core of the deep research output is the "Four Masters" dialectic, where the final synthesis must highlight contradictions [skills/earnings-team.md:244-249]().

| Perspective | Key Question | Success Metric |
|-------------|--------------|----------------|
| **Duan Yongping** | "Is this a right business with right people?" | 5-year business essence stability. |
| **Warren Buffett** | "Is the moat widening and the price cheap?" | ROE > 15% and 30%+ Margin of Safety. |
| **Charlie Munger** | "What could kill this business?" | Successful inversion of 5 failure paths. |
| **Li Lu** | "Is this a civilization-level trend?" | 20-year survival probability. |

### Mirror Test Requirement
Every deep research report must conclude with a "Mirror Test": A 5-sentence justification for the investment. If the agent cannot articulate the logic in 5 sentences, the recommendation is a "Hard No" [skills/investment-checklist.md:179-186]().

**Sources:** [README.md:69-81](), [skills/investment-research.md:100-158](), [skills/investment-checklist.md:179-186]()

---

# Page: Earnings & Screening Skills

# Earnings & Screening Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [assets/2024-returns.jpg](assets/2024-returns.jpg)
- [assets/2025-returns.jpg](assets/2025-returns.jpg)
- [assets/architecture.mmd](assets/architecture.mmd)
- [assets/architecture.png](assets/architecture.png)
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
- [skills/quality-screen.md](skills/quality-screen.md)
- [skills/thesis-tracker.md](skills/thesis-tracker.md)
- [tools/financial_rigor.py](tools/financial_rigor.py)

</details>



This page covers the skills used for high-frequency financial monitoring and initial stock discovery. These skills prioritize **first-hand data**, utilize a **six-gate checklist**, apply a **7-metric quality screen**, and manage a **multi-stage funnel** to narrow down investment candidates from a broad universe to a high-conviction shortlist.

## Overview of Screening & Earnings Workflow

The screening and earnings subsystem is designed to solve the "analysis quality" problem by forcing concrete verdicts (Pass/Fail/Gray Zone) and ensuring financial rigor through programmatic verification.

### Key Methodologies
*   **First-Hand Data Priority**: Preference for original filings (10-K, 10-Q, Annual Reports) over third-party summaries [skills/earnings-review.md:13-20]().
*   **The Six-Gate Checklist**: A systematic filter for Circle of Competence, Business Quality, Moat, Management, Valuation, and Discipline [skills/investment-checklist.md:42-173]().
*   **7 Hard-Metric Quality Screen**: A "Quick Kill" mechanism to eliminate non-elite companies based on 10-year ROE, FCF, and debt metrics [skills/quality-screen.md:24-34]().
*   **Multi-Agent Parallelism**: Using specialized agents to research business models, financials, and risks simultaneously [skills/earnings-team.md:43-54]().

### Data Flow: From Universe to Decision
The following diagram illustrates how a broad set of stocks is filtered through the various skills described on this page.

**The Investment Screening Funnel**
```mermaid
graph TD
    subgraph "Universe (30-60 Stocks)"
        A["/industry-research"]
        B["/quality-screen"]
    end

    subgraph "Initial Filter (10-15 Stocks)"
        C["/investment-checklist"]
        D["/industry-funnel"]
    end

    subgraph "Deep Analysis (3-5 Stocks)"
        E["/earnings-review"]
        F["/earnings-team"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G["Investment Decision"]

    style G stroke-width:4px
```
Sources: [skills/industry-research.md:3-13](), [skills/quality-screen.md:1-4](), [skills/investment-checklist.md:1-3](), [skills/industry-funnel.md:1-5](), [skills/earnings-review.md:1-3]().

---

## Earnings Review Skills

### /earnings-review (Single Agent)
This skill focuses on the "First-Hand Data" principle, directly reading 10-Ks, 10-Qs, and earnings call transcripts [skills/earnings-review.md:7-10](). It implements a "Management Tone Analysis" to detect signals like "Externalizing Blame" or "Vague Promises" [skills/earnings-review.md:98-109]().

### /earnings-team (Multi-Agent)
This skill upgrades the review into a team-based pipeline with specialized roles [skills/earnings-team.md:43-54]():
1.  **Business Essence Decoder (Duan Yongping Perspective)**: Evaluates if the core business logic has changed [skills/earnings-team.md:61-93]().
2.  **Financial Quality Auditor (Buffett Perspective)**: Verifies if the earnings are "real cash" [skills/earnings-team.md:97-145]().
3.  **Competitive Landscape Decoder (Munger Perspective)**: Analyzes industry shifts and threats [skills/earnings-team.md:149-182]().
4.  **Risk Signal Hunter (Li Lu Perspective)**: Searches for hidden liabilities and management obfuscation [skills/earnings-team.md:186-216]().

**Earnings Team Data Flow & Verification**
```mermaid
sequenceDiagram
    participant TL as Team Lead (Skill)
    participant BA as Business Agent
    participant FA as Financial Agent
    participant FRT as tools/financial_rigor.py
    participant RAT as tools/report_audit.py

    TL->>BA: Analyze Business Essence
    TL->>FA: Analyze Financial Quality
    FA->>FRT: verify-market-cap
    FA->>FRT: cross-validate
    FA->>FRT: three-scenario
    BA-->>TL: Business Report
    FA-->>TL: Verified Financial Report
    TL->>TL: Synthesize Final Report
    TL->>RAT: extract (15% Sample)
    TL->>RAT: verdict (Pass/Reject)
```
Sources: [skills/earnings-team.md:13-17](), [skills/earnings-team.md:135-143](), [skills/earnings-team.md:193-208](), [tools/financial_rigor.py:11-16]().

---

## Screening & Checklist Skills

### /quality-screen
Uses 7 quantitative "Hard Metrics" to quickly eliminate companies that fail to meet elite standards [skills/quality-screen.md:24-34]().

| # | Metric | Rejection Condition |
|---|---|---|
| 1 | 10-Year Avg ROE | < 8% |
| 2 | 5-Year Cumulative FCF | Negative |
| 3 | Interest Coverage | < 2x |
| 4 | Long-term Gross Margin | < 15% |
| 5 | OCF / Net Income (5yr) | < 0.7 |
| 6 | Long-term Net Margin | < 5% |
| 7 | 5-Year Share Dilution | > 20% |

*Note: Exemptions exist for strategic investment periods (e.g., Amazon) or high-turnover models (e.g., Costco) [skills/quality-screen.md:36-63]().*

### /investment-checklist
A six-gate qualitative and quantitative filter [skills/investment-checklist.md:42-173]():
1.  **Circle of Competence**: Can I explain this business in one sentence?
2.  **Business Quality**: Is this a "good" business (ROE, FCF)?
3.  **Moat**: Are there structural competitive advantages?
4.  **Management**: Are they honest and competent capital allocators?
5.  **Valuation**: Is there a sufficient Margin of Safety?
6.  **Discipline**: Am I buying because of FOMO or logic?

---

## Industry Research & Funneling

### /industry-research
Constructs a "Logic Chain" to verify how a macro trend (e.g., AI adoption) translates into specific company demand [skills/industry-research.md:16-37](). It maps the entire value chain (Upstream, Midstream, Downstream) and identifies "Bottleneck Segments" (卡脖子环节) [skills/industry-research.md:41-60]().

### /industry-funnel
A workflow that automates the transition from a broad sector scan to deep analysis [skills/industry-funnel.md:1-5]().
1.  **Recall**: Identify 30-60 companies in the sector.
2.  **Rough Screen**: Apply `/quality-screen` and `/investment-checklist` to narrow down to 10 candidates.
3.  **Final Selection**: Select 3 candidates for full `/investment-team` deep dives.

---

## Financial Rigor Implementation

All screening and earnings skills are mandated to use `tools/financial_rigor.py` to prevent LLM calculation errors [skills/investment-research.md:55-92]().

**Financial Verification Logic**
```mermaid
graph LR
    subgraph "Skill Execution"
        A["Skill (e.g. /earnings-review)"] --> B["Data Collection"]
        B --> C{"Verification Check"}
    end

    subgraph "tools/financial_rigor.py"
        C -->|Command| D["verify-market-cap"]
        C -->|Command| E["cross-validate"]
        C -->|Command| F["three-scenario"]
        D --> G["Exact Decimal Calculation"]
        E --> G
        F --> G
    end

    G --> H["Deviation Result (%)"]
    H -->|"< 1%"| I["✅ Pass"]
    H -->|"> 5%"| J["❌ Reject/Alert"]
```
Sources: [tools/financial_rigor.py:25-37](), [tools/financial_rigor.py:61-91](), [skills/financial-data.md:42-51]().

### Verification Functions
*   **`verify_market_cap`**: Manually calculates Price × Shares and compares with reported Market Cap to catch currency unit errors (e.g., HKD vs CNY) [tools/financial_rigor.py:61-91]().
*   **`cross_validate`**: Compares data from at least two independent sources (e.g., Macrotrends vs StockAnalysis) and flags discrepancies > 1% [tools/financial_rigor.py:167-198](), [skills/financial-data.md:3-51]().
*   **`three_scenario`**: Programmatically calculates valuation ranges for Optimistic, Neutral, and Pessimistic growth cases [tools/financial_rigor.py:202-230]().

---

# Page: Portfolio, Monitoring & Content Skills

# Portfolio, Monitoring & Content Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [assets/2024-returns.jpg](assets/2024-returns.jpg)
- [assets/2025-returns.jpg](assets/2025-returns.jpg)
- [assets/architecture.mmd](assets/architecture.mmd)
- [assets/architecture.png](assets/architecture.png)
- [skills/earnings-review.md](skills/earnings-review.md)
- [skills/earnings-team.md](skills/earnings-team.md)
- [skills/financial-data.md](skills/financial-data.md)
- [skills/industry-funnel.md](skills/industry-funnel.md)
- [skills/industry-research.md](skills/industry-research.md)
- [skills/investment-checklist.md](skills/investment-checklist.md)
- [skills/investment-research.md](skills/investment-research.md)
- [skills/investment-team.md](skills/investment-team.md)
- [skills/management-deep-dive.md](skills/management-deep-dive.md)
- [skills/news-pulse.md](skills/news-pulse.md)
- [skills/portfolio-review.md](skills/portfolio-review.md)
- [skills/private-company-research.md](skills/private-company-research.md)
- [skills/thesis-tracker.md](skills/thesis-tracker.md)
- [tools/financial_rigor.py](tools/financial_rigor.py)

</details>



This section details the specialized skills within AI Berkshire designed for post-investment management, real-time news attribution, portfolio optimization, and professional content generation. These skills transition the framework from "research" to "operations," ensuring investment theses are tracked with discipline and market movements are analyzed with rigor.

## Portfolio & Thesis Monitoring

AI Berkshire provides a structured system for managing existing positions through `/portfolio-review` and `/thesis-tracker`. These skills prevent "thesis drift" by enforcing a quantitative and qualitative monitoring framework.

### Thesis Health & Red Line System
The `/thesis-tracker` skill implements a **Thesis Health Score** and a **Red Line** system. It evaluates whether the original reasons for buying a stock still hold true.

*   **Thesis Health Score**: A 1-5 rating based on current business performance vs. original expectations.
*   **Red Lines**: Hard criteria (e.g., "Management integrity issues," "Free Cash Flow negative for 3 years") that trigger an immediate "Sell" recommendation if breached.
*   **Actionable Verdicts**: Outputs are categorized as **Maintain**, **Add**, **Reduce**, or **Exit**.

### Position Sizing and Rebalancing
The `/portfolio-review` skill focuses on the mathematical and psychological aspects of portfolio management.

1.  **Concentration Check**: Analyzes the top 3 and top 5 positions to ensure they align with the user's risk tolerance.
2.  **Kelly Criterion Logic**: Uses the Kelly Formula to suggest optimal position sizing based on the estimated "Win Probability" and "Win/Loss Ratio" derived from deep research reports.
3.  **Opportunity Cost Rebalancing**: Compares current holdings against the "Watchlist" to determine if capital should be moved from a fairly valued holding to a deeply undervalued candidate.

**Sources**: [README.md:197-203](), [skills/portfolio-review.md:1-50](), [skills/thesis-tracker.md:1-45]()

---

## News Pulse: 10-Minute Attribution Workflow

The `/news-pulse` skill is designed for high-speed intelligence gathering when a stock experiences significant price volatility (typically ±5% in a day or ±10% in a week).

### Multi-Agent Intelligence Gathering
Instead of a single search, `/news-pulse` launches four specialized agents to determine the "True Cause" of a price move:

| Agent | Focus Area | Code Entity / Subject |
| :--- | :--- | :--- |
| **Company Scout** | Internal events | `company-event-scout` |
| **Regulatory Watcher** | Macro & Policy | `regulatory-watcher` |
| **Industry Analyst** | Peers & Supply Chain | `industry-peer-analyst` |
| **Sentiment Tracker** | Market mood & Big V's | `sentiment-tracker` |

### Attribution Logic Flow
The `team-lead` agent synthesizes these inputs to produce an **Event Timeline** and a **Nature Judgment**:
1.  **Value Event**: Fundamental change (e.g., Moat breach, earnings miss). Requires `/thesis-tracker` update.
2.  **Sentiment/Technical**: Market noise or Beta movement. Often a buying/selling opportunity.
3.  **Unknown**: No news found to justify the move. Flagged as "High Risk" (potential insider trading or overlooked leak).

#### News Pulse Data Flow
The following diagram illustrates the transition from a market signal to a structured attribution report.

**Title: News Pulse Attribution Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["/news-pulse PDD 'dropped 12% in 3 days'"]
    end

    subgraph "Code Entity Space (Agent Layer)"
        TL["team-lead (Skill Coordinator)"]
        A1["company-event-scout"]
        A2["regulatory-watcher"]
        A3["industry-peer-analyst"]
        A4["sentiment-tracker"]
    end

    subgraph "Tool & Data Layer"
        WS["WebSearch (Real-time)"]
        XS["tools/xueqiu_scraper.py"]
        FR["tools/financial_rigor.py"]
    end

    Input --> TL
    TL --> A1 & A2 & A3 & A4
    A1 --> WS
    A2 --> WS
    A3 --> WS
    A4 --> XS
    
    A1 & A2 & A3 & A4 -- "SendMessage" --> TL
    TL --> Report["reports/{Company}/{Company}-news-{Date}.md"]
```
**Sources**: [skills/news-pulse.md:1-110](), [skills/news-pulse.md:154-215]()

---

## Content & Persona Skills

AI Berkshire includes skills for synthesizing research into professional-grade content and querying specific investment philosophies.

### WeChat Article Pipeline (`/wechat-article` & `/earnings-team`)
The framework utilizes a three-agent pipeline to convert "Hard Research" into "Readable Content":
1.  **The Researcher**: (e.g., `financial-analyst`) Provides the data and rigorous conclusions.
2.  **The Editor**: (`editor-agent`) Rewrites for a general audience, uses analogies for financial terms, and optimizes for mobile reading (short paragraphs, bold headers).
3.  **The Reader**: (`reader-reviewer`) Acts as a "Devil's Advocate," identifying jargon that is too complex or sections that lack actionable value.

### Duan Yongping Persona (`/dyp-ask`)
This skill allows users to query a specialized persona trained on the "Benfen" (本分) philosophy.
*   **Implementation**: It prioritizes the `tools/xueqiu_scraper.py` output for user ID `1247347556` (Duan Yongping's verified account) to ensure responses are grounded in his actual historical statements rather than general AI hallucinations.
*   **Focus**: Business models, "Right Business/Right People/Right Price" (对的生意, 对的人, 对的价格), and the "Stop Doing List" (不为清单).

**Sources**: [skills/earnings-team.md:287-350](), [skills/dyp-ask.md:1-30](), [skills/news-pulse.md:99-102]()

---

## Technical Implementation: Data Rigor in Monitoring

Even in high-speed news monitoring, financial rigor is maintained. Every news summary that mentions a valuation change or a market cap movement must be verified.

### Precise Calculation in Reports
When a news event affects valuation (e.g., a stock buyback announcement), the agents call `tools/financial_rigor.py` to update the "Safety Margin" in real-time.

**Title: Financial Rigor Integration in Monitoring**
```mermaid
sequenceDiagram
    participant S as /news-pulse Skill
    participant A as financial-analyst Agent
    participant T as tools/financial_rigor.py
    participant R as News Report

    S->>A: Research Buyback Impact
    A->>T: verify-market-cap --price {P} --shares {S}
    T-->>A: Calculated Market Cap (Decimal)
    A->>T: three-scenario --growth {G1, G2, G3}
    T-->>A: Valuation Ranges
    A->>R: Write "Impact on Safety Margin" section
```

### Key Functions for Monitoring
*   `verify-market-cap`: [tools/financial_rigor.py:61-91]() - Ensures that news reports don't confuse HKD/CNY or share counts.
*   `three-scenario`: [tools/financial_rigor.py:207-240]() - Recalculates the "Bull/Base/Bear" cases immediately after a major news event or earnings release.

**Sources**: [tools/financial_rigor.py:1-16](), [skills/news-pulse.md:64-69](), [skills/investment-research.md:55-93]()

---

# Page: Bottleneck Hunter Skill

# Bottleneck Hunter Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md](reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md)
- [reports/bottleneck-map/2026-06-25/07-04-AAOI.md](reports/bottleneck-map/2026-06-25/07-04-AAOI.md)
- [reports/bottleneck-map/2026-06-25/08-05-LHX.md](reports/bottleneck-map/2026-06-25/08-05-LHX.md)
- [reports/bottleneck-map/daily/2026-05-25-am.md](reports/bottleneck-map/daily/2026-05-25-am.md)
- [reports/bottleneck-map/daily/2026-06-25-pm.md](reports/bottleneck-map/daily/2026-06-25-pm.md)
- [reports/bottleneck-map/master-map.md](reports/bottleneck-map/master-map.md)
- [reports/bottleneck-map/top-opportunities.md](reports/bottleneck-map/top-opportunities.md)
- [reports/bottleneck-map/watchlist.md](reports/bottleneck-map/watchlist.md)
- [skills/bottleneck-hunter.md](skills/bottleneck-hunter.md)

</details>



The Bottleneck Hunter skill (`/bottleneck-hunter`) is a specialized investment research framework designed to identify and capitalize on global supply chain arbitrage opportunities. Unlike traditional research that focuses on market leaders, this skill identifies "physical throat" locations in the supply chain—components or materials that, if unavailable, cause the entire industry to halt. It prioritizes Alpha in Layer 2 and Layer 3 of the supply chain, where market pricing is often inefficient [skills/bottleneck-hunter.md:5-12]().

## Core Methodology

### The Five Super Trends
The system only tracks trends meeting four criteria: Sustainability (3-5 years), Physicality (hardware/materials), Scalability (>$50B/year CAPEX), and Acceleration (Demand > Supply) [skills/bottleneck-hunter.md:17-27]().
1.  **AI Infrastructure**: Data centers, GPU clusters, and power [skills/bottleneck-hunter.md:32]().
2.  **Energy Transition**: Nuclear restart, grid upgrades, and SMRs [skills/bottleneck-hunter.md:33]().
3.  **Defense Modernization**: Western defense budget cycles and supply chain reconstruction [skills/bottleneck-hunter.md:34]().
4.  **Semiconductor Re-industrialization**: Equipment/material bottlenecks and subsidies [skills/bottleneck-hunter.md:35]().
5.  **Space Economy**: Satellite internet and launch frequency [skills/bottleneck-hunter.md:36]().

### Layer 0-4 Decomposition Framework
To find non-obvious bottlenecks, the system decomposes every trend into physical layers [skills/bottleneck-hunter.md:58-75]():

| Layer | Definition | Investment Focus |
| :--- | :--- | :--- |
| **Layer 0** | End Products/Services | Consumer-facing, low Alpha |
| **Layer 1** | Core Components | GPUs, Servers (Fully priced) |
| **Layer 2** | Sub-components/Materials | **High Alpha Zone**: Optical lasers, InP, ABF, NC |
| **Layer 3** | Upstream Equipment/Raw Materials | **High Alpha Zone**: MOCVD, HALEU, Special Gases (WF6) |
| **Layer 4** | Infrastructure | Power, Cooling, Land, Certification |

## Bottleneck Scoring & Identification

### The 6-Point S/A/B Rating System
Each node in Layer 2-3 is evaluated against six metrics: Supply Concentration (≤3 suppliers), Expansion Cycle (>2 years), Substitutability (Difficult), Capacity Utilization (>90%), Demand Growth (>50%), and Customer Validation (>1 year) [skills/bottleneck-hunter.md:118-126]().

*   **S-Level (🔴🔴🔴 ≥4 Red Flags)**: Single point of failure (e.g., WF6, HALEU, InP) [skills/bottleneck-hunter.md:128]().
*   **A-Level (🔴🔴 3 Red Flags)**: Severely constrained (e.g., EML, ABF, NC) [skills/bottleneck-hunter.md:129]().
*   **B-Level (🔴 1-2 Red Flags)**: Pressured but controllable (e.g., Liquid Cooling) [skills/bottleneck-hunter.md:130]().

### The Arbitrage Formula
The system ranks opportunities using a four-factor formula [reports/bottleneck-map/top-opportunities.md:4]():
$$\text{Opportunity Score} = \text{Signal Strength} \times \text{Valuation Safety Margin} \times \text{Catalyst} \times \text{Purity}$$

#### Valuation Hard Rules (Red Lines)
*   **Market Cap > 20% of TAM**: Signals over-valuation [skills/bottleneck-hunter.md:181]().
*   **PS > 30x and Growth < 100%**: Automatic downgrade to ★★ [skills/bottleneck-hunter.md:182]().
*   **10-Year Exit Model**: If a 10-year 25x PE exit yield is <10% CAGR, the price lacks safety margin [skills/bottleneck-hunter.md:199]().

## Implementation & Data Flow

The skill operates as a high-frequency scanner, feeding the `bottleneck-map` reports through iterative rounds of web search and financial audit.

### System Data Flow Diagram
This diagram illustrates how the `bottleneck-hunter` skill transforms raw market signals into prioritized investment reports.

```mermaid
graph TD
    A["/bottleneck-hunter command"] --> B["Super Trend Filter (skills/bottleneck-hunter.md)"]
    B --> C["Supply Chain Decomposition (Layer 0-4)"]
    C --> D["WebSearch: 'bottleneck' + 'shortage' + 'sole source'"]
    D --> E["Bottleneck Scoring (S/A/B Rating)"]
    E --> F["Ticker Screening (stock_screener.py)"]
    F --> G["Financial Rigor Audit (tools/financial_rigor.py)"]
    G --> H["Master Map Update (reports/bottleneck-map/master-map.md)"]
    H --> I["Daily Signal Scan (reports/bottleneck-map/watchlist.md)"]
    I --> J["Top Opportunities Ranking (reports/bottleneck-map/top-opportunities.md)"]
```
Sources: [skills/bottleneck-hunter.md:104-109](), [reports/bottleneck-map/watchlist.md:1-10](), [reports/bottleneck-map/top-opportunities.md:1-5]().

### Ticker Evaluation State Machine
This diagram shows the logic used to categorize tickers like `LEU`, `AII`, and `4047.T` based on their bottleneck status and valuation.

```mermaid
stateDiagram-v2
    [*] --> Identification: Ticker found in Layer 2/3
    Identification --> S_Level: 4+ Red Flags
    Identification --> A_Level: 3 Red Flags
    S_Level --> Valuation_Check: PS/PE/TAM Audit
    A_Level --> Valuation_Check
    Valuation_Check --> Top_5: High Purity + Safety Margin (e.g. AII, CHG)
    Valuation_Check --> Tracking_Zone: High Signal but Overvalued (e.g. 4047.T, AXTI)
    Valuation_Check --> Binary_Risk: Pending Catalyst (e.g. LEU Option 1b)
    Top_5 --> Exit: Bottleneck Resolved or Valuation > Red Line
    Tracking_Zone --> Top_5: Price Correction
```
Sources: [reports/bottleneck-map/top-opportunities.md:17-37](), [reports/bottleneck-map/daily/2026-06-25-pm.md:38-49](), [skills/bottleneck-hunter.md:175-201]().

## Key Bottleneck Case Studies

### 1. HALEU Nuclear Fuel (S-Level)
*   **Ticker**: `LEU` (Centrus Energy) [reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md:7]().
*   **Bottleneck**: Only commercial HALEU supplier in the US [reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md:16]().
*   **Catalyst**: DOE Option 1b renewal (T-5 day countdown) [reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md:10]().

### 2. High-Purity WF6 (S-Level)
*   **Tickers**: `4047.T` (Kanto Denka), `093370.KS` (Foosung) [reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md:73-76]().
*   **Bottleneck**: Japanese suppliers Kanto Denka and Central Glass exited ~25% of global capacity [reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md:76]().
*   **Signal**: WF6 price +232.7% YoY [reports/bottleneck-map/watchlist.md:31]().

### 3. Solid Rocket Motors (S-Level)
*   **Ticker**: `LHX` (L3Harris) [reports/bottleneck-map/2026-06-25/08-05-LHX.md:5]().
*   **Bottleneck**: 62% US market share; THAAD expansion requires 4x production [reports/bottleneck-map/2026-06-25/08-05-LHX.md:11]().
*   **Valuation**: PS ~2.0x (Green Light) [reports/bottleneck-map/2026-06-25/08-05-LHX.md:32]().

## Report Outputs
The skill generates and maintains three primary report types:
1.  **Master Map**: A global taxonomy of bottleneck levels (S/A/B) [reports/bottleneck-map/master-map.md:1-10]().
2.  **Watchlist & Signal Scans**: High-frequency updates (e.g., Round 283) tracking binary risks like "T-5 days to DOE announcement" [reports/bottleneck-map/watchlist.md:1-5]().
3.  **Top Opportunities**: A ranked list of the top 5 investment targets based on the arbitrage formula [reports/bottleneck-map/top-opportunities.md:17-25]().

Sources: [reports/bottleneck-map/watchlist.md:1-40](), [reports/bottleneck-map/master-map.md:1-50](), [reports/bottleneck-map/top-opportunities.md:1-50](), [skills/bottleneck-hunter.md:1-340](), [reports/bottleneck-map/2026-06-25/08-05-LHX.md:1-110](), [reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md:1-182]().

---

# Page: Tools & Data Layer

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

# Page: Financial Rigor & Audit Tools

# Financial Rigor & Audit Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [assets/2024-returns.jpg](assets/2024-returns.jpg)
- [assets/2025-returns.jpg](assets/2025-returns.jpg)
- [assets/architecture.mmd](assets/architecture.mmd)
- [assets/architecture.png](assets/architecture.png)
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

</details>



The AI Berkshire framework is built on the principle that investment decisions must be driven by high-quality, verifiable data rather than Large Language Model (LLM) "hallucinations" or mental math. This page details the specialized tools and workflows used to enforce mathematical precision and data integrity across all research reports.

Sources: [README.md:93-107](), [CLAUDE.md:68-76]()

## 1. Exact Arithmetic Engine

LLMs inherently struggle with precise financial calculations, often introducing floating-point errors or misplacing decimal points (e.g., confusing "billions" with "trillions"). AI Berkshire solves this by routing all critical calculations through `tools/financial_rigor.py`.

### Technical Implementation
The engine uses the Python `decimal` module rather than standard `float` types to ensure zero drift in calculations. It defines a high-precision context (`prec=28`) and uses `ROUND_HALF_EVEN` to maintain financial standard rounding.

- **Exact Conversion**: The `exact()` function converts any numeric input into an exact `Decimal` object by first casting to a string, bypassing binary float traps [tools/financial_rigor.py:31-38]().
- **Human-Readable Formatting**: The `fmt_number()` function automatically scales large numbers to Chinese (亿/万亿) or Western (B/T) units based on the provided context [tools/financial_rigor.py:40-54]().

Sources: [tools/financial_rigor.py:22-54]()

## 2. CLI Command Suite

The `financial_rigor.py` tool provides a suite of CLI commands that agents are **required** to call during the research process.

### verify-market-cap
Validates that the reported market capitalization matches the product of the current price and total shares outstanding.
- **Formula**: `Price * Shares Outstanding`
- **Thresholds**: 
    - `< 1%`: Pass (Green check)
    - `1% - 5%`: Warning (Acceptable due to price volatility)
    - `> 5%`: Failure (Red X; likely unit error or outdated share count)
- **Usage**: `python3 tools/financial_rigor.py verify-market-cap --price {price} --shares {shares} --reported {reported} --currency {currency}`

### verify-valuation
Calculates core ratios (PE, PB, ROE, FCF Yield, Dividend Yield) using the exact decimal engine.
- **Logic**: Prevents agents from guessing yields or ratios based on stale report text [tools/financial_rigor.py:98-160]().

### cross-validate
Compares a single data point (e.g., Revenue) across multiple independent sources (e.g., Yahoo Finance vs. Company Annual Report).
- **Logic**: Calculates the median of all provided values and flags any source that deviates beyond a specific tolerance (default 2%) [tools/financial_rigor.py:167-193]().

### three-scenario
Generates a 3-year valuation projection based on Optimistic, Neutral, and Pessimistic growth/PE assumptions.
- **Purpose**: Forces agents to consider the "Margin of Safety" by calculating concrete price targets for different future states [tools/financial_rigor.py:202-243]().

### benford
Performs a Benford's Law analysis on a set of financial figures to detect potential accounting irregularities or data manipulation [tools/financial_rigor.py:246-271]().

Sources: [tools/financial_rigor.py:61-271](), [skills/investment-research.md:55-93]()

## 3. The 15% Random Sampling Audit

To ensure the reliability of final reports, the framework implements a mandatory "Audit Workflow" before any report can be considered "Published" (准出).

### Data Flow: Report to Verdict
The following diagram illustrates the transition from a generated report to a verified research asset.

**Diagram: Audit Verdict Workflow**
```mermaid
graph TD
    A["Generated Report (.md)"] --> B["report_audit.py extract"]
    B --> C["JSON Template (15% Random Sample)"]
    C --> D["Manual/Agent Re-fetching (Independent Sources)"]
    D --> E["report_audit.py verdict"]
    E --> F{"Deviation <= 1%?"}
    F -- "YES" --> G["Verdict: PASS (准出)"]
    F -- "NO" --> H["Verdict: REJECT (打回)"]
    H --> I["Update Report Data"]
    I --> B
```
Sources: [skills/investment-research.md:211-236](), [skills/earnings-review.md:193-210]()

### Audit Tooling (`report_audit.py`)
1. **Extraction**: The `extract` command parses the markdown report and randomly selects 15% of the numerical data points to form a checklist.
2. **Verification**: The user (or a secondary agent) fetches fresh data for these specific points from sources defined in `skills/financial-data.md` (e.g., SEC EDGAR, HKEX News).
3. **Verdict**: The `verdict` command compares the original report values with the audit values. If any deviation exceeds 1%, the report is rejected [skills/investment-research.md:227-236]().

Sources: [skills/investment-research.md:211-236](), [skills/financial-data.md:3-32]()

## 4. Multi-Source Verification Standards

The framework enforces a strict hierarchy of data sources to minimize "Source Bias."

| Market | Primary Source (主) | Secondary Source (副) | Ultimate Truth (一手) |
| :--- | :--- | :--- | :--- |
| **US Stocks** | Macrotrends | StockAnalysis | SEC EDGAR (10-K/Q) |
| **HK Stocks** | AAStocks | Macrotrends (ADR) | HKEXnews (披露易) |
| **A Shares** | EastMoney (东方财富) | CNINFO (巨潮资讯) | Official Annual Report |

Sources: [skills/financial-data.md:7-31](), [skills/investment-research.md:37-41]()

### Conflict Resolution Logic
When sources disagree, the framework applies the following logic:
- **Deviation <= 1%**: Use the Primary source value [skills/financial-data.md:48]().
- **1% < Deviation < 5%**: Mark as "Data Discrepancy" and note both values in the report [skills/financial-data.md:49]().
- **Deviation > 5%**: Trigger a "Major Discrepancy" error; the agent must manually consult the original PDF filing [skills/financial-data.md:50]().

Sources: [skills/financial-data.md:41-52]()

## 5. System Entity Mapping

This diagram maps the natural language requirements of "Financial Rigor" to the specific code entities that implement them.

**Diagram: Financial Rigor Entity Map**
```mermaid
graph LR
    subgraph "Natural Language Requirements"
        R1["Prevent Hallucination"]
        R2["Cross-Validation"]
        R3["Audit Verdict"]
        R4["Valuation Modeling"]
    end

    subgraph "Code Entity Space (tools/)"
        E1["financial_rigor.py:exact()"]
        E2["financial_rigor.py:cross_validate()"]
        E3["report_audit.py:verdict"]
        E4["financial_rigor.py:three_scenario()"]
        E5["financial_rigor.py:verify_market_cap()"]
    end

    R1 -.-> E1
    R1 -.-> E5
    R2 -.-> E2
    R3 -.-> E3
    R4 -.-> E4
```
Sources: [tools/financial_rigor.py:31-38](), [tools/financial_rigor.py:167-170](), [tools/financial_rigor.py:202-205](), [skills/investment-research.md:227-229]()

---

# Page: Data Acquisition & Screening Tools

# Data Acquisition & Screening Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [logs/.gitignore](logs/.gitignore)
- [reports/Adobe/Adobe-research-20260607.md](reports/Adobe/Adobe-research-20260607.md)
- [tools/log-command.sh](tools/log-command.sh)
- [tools/xueqiu_scraper.py](tools/xueqiu_scraper.py)

</details>



This page provides a technical reference for the data acquisition and screening subsystem. These tools are responsible for gathering raw financial data, scraping social sentiment, and executing multi-stage screening logic to populate the "Recall Pools" (召回池) used by the higher-level research skills.

## Two-Layer Screening Framework

The system employs a two-layer screening framework that combines momentum-based technical filters with value-based fundamental scoring. This ensures that the research agents focus on companies that exhibit both price strength and financial quality.

### Layer 1: Momentum & Technical Filtering
The first layer utilizes `tools/momentum_backtest.py` to identify stocks with strong relative strength. It calculates momentum scores across multiple timeframes (typically 1-month, 3-month, and 12-month) and filters out stocks that are significantly below their 200-day moving averages.

### Layer 2: Fundamental Scoring (6-Dimension System)
The second layer, implemented in `tools/stock_screener.py`, applies a 6-dimension scoring system to the candidates:
1.  **Growth**: Revenue and EPS growth consistency.
2.  **Profitability**: ROE and Gross Margin thresholds.
3.  **Valuation**: P/E, P/S, and P/FCF relative to historical medians.
4.  **Financial Health**: Debt-to-Equity and Current Ratio.
5.  **Cash Flow**: FCF conversion and FCF yield.
6.  **Capital Allocation**: Buyback yield and dividend consistency.

**Sources:**
- [CLAUDE.md:108-110]() (Manual verification requirements)
- [tools/stock_screener.py]() (Implementation of 6-dimension scoring)
- [tools/momentum_backtest.py]() (Momentum filtering logic)

## A-Share Data Acquisition (`tools/ashare_data.py`)

The `tools/ashare_data.py` utility acts as the primary gateway for A-Share market data, interfacing with Tencent and Eastmoney APIs. It handles the normalization of ticker symbols (e.g., converting `600519` to `SH600519`) and fetches real-time quotes, historical K-lines, and basic fundamental indicators.

### Data Flow Diagram: A-Share Acquisition
"Data Flow: A-Share Acquisition"
```mermaid
graph TD
    subgraph "External APIs"
        Tencent["Tencent Finance API"]
        Eastmoney["Eastmoney Choice API"]
    end

    subgraph "Code Entities: tools/ashare_data.py"
        Fetch["fetch_quote_data()"]
        Norm["normalize_ticker()"]
        Parse["parse_financial_report()"]
    end

    Norm --> Fetch
    Fetch --> Tencent
    Fetch --> Eastmoney
    Tencent --> Parse
    Eastmoney --> Parse
    Parse --> Results["Standardized JSON/DataFrame"]
```

**Sources:**
- [tools/ashare_data.py]() (API integration and normalization logic)

## Xueqiu Scraper (`tools/xueqiu_scraper.py`)

The `tools/xueqiu_scraper.py` is a specialized tool used to extract primary source insights from specific investors (e.g., Duan Yongping). It uses Playwright to bypass anti-scraping measures and provides a "Dual-Channel Fetch" mechanism.

### Key Features
*   **State Persistence**: Uses `storage_state` to reuse login cookies, avoiding repeated manual logins [tools/xueqiu_scraper.py:7-9]().
*   **Dual-Channel Fetch**: Attempts in-page `JS fetch` first to mimic real user behavior, falling back to `context.request` if the JS bridge fails [tools/xueqiu_scraper.py:62-101]().
*   **Keyword Filtering**: The `is_match` function filters posts based on specific tickers or concepts [tools/xueqiu_scraper.py:42-44]().

### Entity Association: Social Sentiment Scraping
"Social Sentiment Entity Mapping"
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["'Scrape Duan Yongping's posts about PDD'"]
        Keywords["'PDD, Temu, Huang Zheng'"]
    end

    subgraph "Code Entity Space: tools/xueqiu_scraper.py"
        Main["main()"]
        Scraper["fetch_all_timeline()"]
        Filter["is_match()"]
        State["/tmp/xueqiu_state.json"]
    end

    User --> Main
    Keywords --> Filter
    Main --> Scraper
    Scraper --> Filter
    Scraper --> State
```

**Sources:**
- [tools/xueqiu_scraper.py:1-29]() (Tool documentation and usage)
* [tools/xueqiu_scraper.py:62-101]() (`browser_fetch_json` implementation)
* [.gitignore:7]() (Cookie state exclusion)

## Morningstar Fair Value Tool (`tools/morningstar_fair_value.py`)

This tool automates the fetching of Morningstar's "Fair Value" and "Economic Moat" ratings. It is used to identify "Deep Undervaluation" opportunities by comparing current market prices to Morningstar's quantitative or analyst-driven fair value estimates.

### Implementation Details
*   **Batch Fetching**: Processes lists of tickers from `data/watchlist.json`.
*   **Output**: Generates CSV files (e.g., `morningstar_fair_value_20260519.csv`) used by the `/quality-screen` skill to calculate the "Margin of Safety".
*   **Integration**: The output data is cited in reports to provide a "Second Opinion" against the AI's own DCF calculations [reports/Adobe/Adobe-research-20260607.md:134-140]().

**Sources:**
- [reports/Adobe/Adobe-research-20260607.md:134-140]() (Usage of Morningstar data in reports)
- [tools/morningstar_fair_value.py]() (Core logic for fetching fair value data)

## Summary of Data Sources

| Tool | Source | Purpose |
| :--- | :--- | :--- |
| `ashare_data.py` | Tencent/Eastmoney | Real-time quotes and financial statements for A-shares. |
| `xueqiu_scraper.py` | Xueqiu (Snowball) | Primary source sentiment and "Master" investor commentary. |
| `stock_screener.py` | Multiple | High-level scoring and "Recall Pool" generation. |
| `morningstar_fair_value.py` | Morningstar | External valuation benchmarks and Moat ratings. |

**Sources:**
- [CLAUDE.md:108-110]()
- [tools/xueqiu_scraper.py:18-28]()

---

# Page: Data Files & Watchlist Configuration

# Data Files & Watchlist Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [logs/.gitignore](logs/.gitignore)
- [tools/log-command.sh](tools/log-command.sh)
- [tools/xueqiu_scraper.py](tools/xueqiu_scraper.py)

</details>



The `data/` directory serves as the persistence layer for the AI Berkshire framework. It contains structured configuration for stock monitoring, historical financial records for earnings analysis, and external valuation benchmarks. These files are consumed by various Python tools in `tools/` and referenced by research skills in `skills/` to ensure data consistency across the four-layer architecture.

## 1. Directory Structure and Data Flow

The `data/` directory centralizes the "source of truth" for the system's quantitative inputs.

| File | Format | Primary Purpose |
| :--- | :--- | :--- |
| `watchlist.json` | JSON | Defines ticker categories and tracking priorities for screening tools. |
| `fundamentals.json` | JSON | Stores quarterly earnings history (Revenue, Net Income, Margins) for core companies. |
| `morningstar_fair_value_*.csv` | CSV | Batch-fetched fair value estimates from Morningstar for valuation audits. |
| `correlation/*.csv` | CSV | Cross-asset and sector correlation matrices for portfolio risk assessment. |

### Data Interaction Diagram

This diagram illustrates how data entities in the `data/` directory interact with code entities in `tools/` and `skills/`.

```mermaid
graph TD
    subgraph "Data Files (Natural Language & JSON Space)"
        W["watchlist.json"]
        F["fundamentals.json"]
        M["morningstar_fair_value_20260519.csv"]
    end

    subgraph "Code Entity Space (Python Tools)"
        S["tools/stock_screener.py"]
        R["tools/financial_rigor.py"]
        V["tools/morningstar_fair_value.py"]
    end

    subgraph "Agent Space (Skills)"
        ER["/earnings-review"]
        IT["/investment-team"]
    end

    W -->|Provides Tickers| S
    F -->|Provides Historical Data| R
    R -->|Validates| ER
    M -->|Benchmark Valuation| IT
    V -->|Updates| M
    S -->|Filters| W
```

**Sources:** [CLAUDE.md:8-15](), [CLAUDE.md:108-110]()

---

## 2. Watchlist Configuration (`watchlist.json`)

The `watchlist.json` file is the primary configuration for the `/quality-screen` and `/industry-funnel` skills. It categorizes tickers into thematic clusters to allow for targeted sector analysis.

### Ticker Categories
The framework organizes tickers into the following predefined categories:
*   **us_ai_chip**: Semiconductor and hardware providers (e.g., NVDA, TSM, ASML).
*   **us_ai_app**: Software and service providers utilizing AI (e.g., MSFT, GOOGL).
*   **us_ai_infra**: Data centers, power, and connectivity infrastructure.
*   **hk_internet**: Major Hong Kong-listed tech firms (e.g., 0700.HK, 3690.HK).
*   **a_share**: Mainland China listed companies, often filtered by the STAR Market 100 or specific sector recall pools.

### Implementation in Tools
The `tools/stock_screener.py` utility reads these categories to perform batch processing of momentum and valuation metrics.

**Sources:** [CLAUDE.md:47-48](), [CLAUDE.md:23-35]()

---

## 3. Fundamentals & Historical Data (`fundamentals.json`)

The `fundamentals.json` file stores cleaned, audited financial data for companies under active coverage. This prevents the "hallucination" of financial figures by providing a hard-coded reference for the AI agents.

### Data Schema
The file typically follows a nested structure:
1.  **Ticker/Company Name**: Primary key.
2.  **Quarterly Records**: Array of objects containing `period` (e.g., "2025Q4"), `revenue`, `net_income`, `operating_margin`, and `fcf`.
3.  **Audit Status**: A flag indicating if the data has been verified using `tools/financial_rigor.py`.

### Interaction with Financial Rigor
When the `/earnings-review` skill is invoked, it calls `tools/financial_rigor.py` to compare current earnings against the historical data in `fundamentals.json` to calculate Year-over-Year (YoY) and Quarter-over-Quarter (QoQ) growth rates.

**Sources:** [CLAUDE.md:50-51](), [CLAUDE.md:108-110]()

---

## 4. Morningstar Fair Value Benchmarks

The project maintains CSV files (e.g., `morningstar_fair_value_20260519.csv`) containing external valuation benchmarks. These files are used as a "second opinion" to the internal DCF (Discounted Cash Flow) models generated by the `巴菲特视角` (Buffett Perspective) agent.

### Key Columns:
*   **Ticker**: The stock symbol.
*   **Fair Value**: Morningstar's calculated intrinsic value.
*   **Uncertainty**: The rating of the valuation's predictability (Low, Medium, High, Extreme).
*   **Economic Moat**: Rating of the company's competitive advantage.

### Tooling: `tools/morningstar_fair_value.py`
This tool is responsible for scraping or batch-fetching these values and updating the CSV files. The `/investment-team` skill references this data to calculate the "Safety Margin" (Current Price vs. Fair Value).

**Sources:** [CLAUDE.md:59-66](), [CLAUDE.md:108-110]()

---

## 5. Cross-Asset & Correlation Data

For portfolio-level skills like `/portfolio-review`, the system utilizes CSV files in the `data/correlation/` subdirectory. These files track the price correlation between different holdings (e.g., the correlation between PDD and Tencent).

### Usage in Portfolio Construction
The `tools/financial_rigor.py` engine uses these correlations to:
1.  **Calculate Diversification Benefit**: Ensuring the portfolio is not overly concentrated in a single factor (e.g., "China E-commerce").
2.  **Stress Testing**: Simulating how the portfolio performs during sector-specific downturns.

```mermaid
sequenceDiagram
    participant Skill as /portfolio-review
    participant Tool as tools/financial_rigor.py
    participant Data as data/correlation/matrix.csv

    Skill->>Tool: Request Risk Analysis
    Tool->>Data: Load Correlation Matrix
    Data-->>Tool: Return Coefficients
    Tool->>Tool: Calculate Portfolio Variance
    Tool-->>Skill: Return Diversification Score
```

**Sources:** [CLAUDE.md:53](), [CLAUDE.md:108-110]()

---

## 6. Maintenance and Integrity

### Data Auditing
All data files are subject to the **Financial Rigor & Audit** rules. Any manual update to `fundamentals.json` or `watchlist.json` must be verified using the `verify-valuation` or `calc` commands in `tools/financial_rigor.py` to ensure decimal precision and mathematical consistency.

### Git Management
*   **JSON/CSV Files**: Tracked in Git to maintain a versioned history of valuation changes.
*   **Temporary Data**: Scraper state files (e.g., `/tmp/xueqiu_state.json`) are explicitly ignored by `.gitignore` to prevent credential leakage.

**Sources:** [CLAUDE.md:108-112](), [.gitignore:1-8]()

---

# Page: Bottleneck Map System

# Bottleneck Map System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md](reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md)
- [reports/bottleneck-map/2026-06-25/07-04-AAOI.md](reports/bottleneck-map/2026-06-25/07-04-AAOI.md)
- [reports/bottleneck-map/2026-06-25/08-05-LHX.md](reports/bottleneck-map/2026-06-25/08-05-LHX.md)
- [reports/bottleneck-map/daily/2026-05-25-am.md](reports/bottleneck-map/daily/2026-05-25-am.md)
- [reports/bottleneck-map/daily/2026-06-25-pm.md](reports/bottleneck-map/daily/2026-06-25-pm.md)
- [reports/bottleneck-map/master-map.md](reports/bottleneck-map/master-map.md)
- [reports/bottleneck-map/top-opportunities.md](reports/bottleneck-map/top-opportunities.md)
- [reports/bottleneck-map/watchlist.md](reports/bottleneck-map/watchlist.md)
- [skills/bottleneck-hunter.md](skills/bottleneck-hunter.md)

</details>



The **Bottleneck Map System** is a high-frequency investment monitoring framework designed to identify and track "choke points" in global supply chains. Rather than focusing on well-known market leaders, this system targets the physical constraints—specific materials, specialized components, or unique manufacturing equipment—that limit the growth of entire industries.

The system focuses on identifying "Alpha" in Layer 2 and Layer 3 of supply chains, where market attention is low but dependency is absolute [skills/bottleneck-hunter.md:5-13]().

### Core Monitoring Workflow

The system operates on a high-frequency scanning cadence, often exceeding 280 rounds of monitoring per cycle [reports/bottleneck-map/watchlist.md:1-5](). It systematically decomposes "Super Trends" into physical entities to find investment opportunities.

```mermaid
graph TD
    subgraph "Natural Language Space (Research & News)"
        A["Super Trends Identification"] -- "e.g., AI Infra, Defense, Energy" --> B["News Pulse & Signal Scan"]
    end

    subgraph "Code & Report Space (Monitoring System)"
        B --> C["/bottleneck-hunter Skill"]
        C --> D["reports/bottleneck-map/watchlist.md"]
        D --> E["reports/bottleneck-map/master-map.md"]
        E --> F["reports/bottleneck-map/top-opportunities.md"]
    end

    subgraph "Output & Execution"
        F --> G["/investment-team Deep Dive"]
        G --> H["reports/top5-research-20260604/"]
    end

    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```
**Sources:** [skills/bottleneck-hunter.md:1-40](), [reports/bottleneck-map/watchlist.md:1-10](), [reports/bottleneck-map/master-map.md:1-10]().

---

### System Components

The Bottleneck Map System is divided into three primary functional areas:

#### 1. Master Map & Classification
This component maintains the structural taxonomy of global bottlenecks. It classifies constraints into **S-Level** (Single Point of Failure), **A-Level** (Severely Restricted), and **B-Level** (Under Pressure) [skills/bottleneck-hunter.md:127-131](). It tracks critical materials such as High-Assay Low-Enriched Uranium (**HALEU**), Tungsten (**W**), Indium Phosphide (**InP**), and specialized chemicals like **WF6** and **PGME/PGMEA** [reports/bottleneck-map/master-map.md:1-30]().

For details on the taxonomy and material tracking, see **[Master Map & Bottleneck Classification](#4.1)**.

#### 2. High-Frequency Monitoring & Daily Reports
The system performs near-continuous scanning of global news, SEC filings (8-K/10-Q), and industry reports. It tracks binary risk events using "T-minus" countdowns—such as the **DOE Option 1b** deadline for Centrus Energy or the permanent shutdown of Japanese **WF6** plants [reports/bottleneck-map/watchlist.md:1-20](). This data is synthesized into daily AM/PM reports.

For details on the scanning rounds and report formats, see **[Watchlist, Signal Scans & Daily Reports](#4.2)**.

#### 3. Opportunity Ranking & Ticker Research
Bottlenecks are translated into actionable investment targets through a four-factor formula: **Signal Strength × Valuation Safety Margin × Catalysts × Purity** [reports/bottleneck-map/top-opportunities.md:1-5](). The system maintains a "Top 5" list and a "Tracking Zone" (ranks 6-10) for tickers like **LEU** (Centrus), **AII** (Almonty), **CHG** (Chemring), and **Nittobo** [reports/bottleneck-map/top-opportunities.md:17-38]().

For details on the ranking formula and specific ticker deep dives, see **[Top Opportunities Ranking & Ticker Research](#4.3)**.

---

### Supply Chain Decomposition Model

The system uses a 5-layer physical decomposition framework to bridge the gap between abstract investment themes and specific code-monitored entities.

**Decomposition Diagram: From Trend to Ticker**
```mermaid
graph LR
    subgraph "Layer 0-1: Market Focus"
        L0["Layer 0: End Products (e.g., AI Models)"]
        L1["Layer 1: Core Hardware (e.g., NVIDIA GPU)"]
    end

    subgraph "Layer 2-3: The Bottleneck Hunter Focus"
        L2["Layer 2: Components (e.g., EML Lasers, ABF Substrates)"]
        L3["Layer 3: Materials/Equip (e.g., InP Wafers, HALEU, WF6)"]
    end

    L1 -.-> L2
    L2 -.-> L3

    subgraph "Code Entities & Tickers"
        T1["Ticker: LEU (Centrus)"]
        T2["Ticker: 093370.KS (Foosung)"]
        T3["Ticker: 3110.T (Nittobo)"]
        T4["Ticker: IQE.L (IQE plc)"]
    end

    L3 --- T1
    L3 --- T2
    L2 --- T3
    L3 --- T4
```
**Sources:** [skills/bottleneck-hunter.md:58-100](), [reports/bottleneck-map/daily/2026-06-25-pm.md:79-92]().

### Summary Table: Key Tracked Bottlenecks (2026-06-25)

| Category | Bottleneck Entity | Status | Key Ticker(s) |
| :--- | :--- | :--- | :--- |
| **Nuclear** | HALEU Production | **S-Level** | `LEU` (Centrus) [reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md:7-12]() |
| **Semiconductor** | WF6 (Tungsten Hexafluoride) | **S-Level** | `093370.KS` (Foosung) [reports/bottleneck-map/daily/2026-06-25-pm.md:15-16]() |
| **Optics** | InP (Indium Phosphide) | **S-Level** | `IQE.L`, `AXTI` [reports/bottleneck-map/daily/2026-05-25-am.md:9-25]() |
| **Defense** | SRM (Solid Rocket Motors) | **S-Level** | `LHX` (L3Harris) [reports/bottleneck-map/2026-06-25/08-05-LHX.md:5-13]() |
| **AI Packaging** | T-Glass / ABF Substrate | **A-Level** | `3110.T` (Nittobo) [reports/bottleneck-map/top-opportunities.md:25]() |

**Sources:** [reports/bottleneck-map/watchlist.md:1-30](), [reports/bottleneck-map/master-map.md:1-50](), [reports/bottleneck-map/top-opportunities.md:17-38]().

---

# Page: Master Map & Bottleneck Classification

# Master Map & Bottleneck Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md](reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md)
- [reports/bottleneck-map/2026-06-25/07-04-AAOI.md](reports/bottleneck-map/2026-06-25/07-04-AAOI.md)
- [reports/bottleneck-map/2026-06-25/08-05-LHX.md](reports/bottleneck-map/2026-06-25/08-05-LHX.md)
- [reports/bottleneck-map/daily/2026-06-25-pm.md](reports/bottleneck-map/daily/2026-06-25-pm.md)
- [reports/bottleneck-map/master-map.md](reports/bottleneck-map/master-map.md)
- [reports/bottleneck-map/top-opportunities.md](reports/bottleneck-map/top-opportunities.md)
- [reports/bottleneck-map/watchlist.md](reports/bottleneck-map/watchlist.md)

</details>



The **Master Map** (`reports/bottleneck-map/master-map.md`) serves as the central intelligence repository for the Bottleneck Hunter system. It tracks global supply chain disruptions across five Super Trends, categorizing them by severity (S/A/B levels) and position within the industrial hierarchy (Layers 1-3). This page details the classification logic, the escalation/de-escalation framework, and the key materials currently under high-frequency monitoring.

## 1. Supply Chain Taxonomy (Layers 1-3)

The system decomposes complex supply chains into a three-layer vertical structure to identify where the "choke point" resides. This taxonomy is used in reports to differentiate between raw material scarcity and manufacturing equipment constraints.

| Layer | Description | Examples from Codebase |
| :--- | :--- | :--- |
| **Layer 1** | Raw Materials & Basic Ores | Heavy Rare Earths (Dy/Tb), Antimony (Sb), Tungsten (W) |
| **Layer 2** | Specialized Intermediates & Components | EML Lasers, SRM (Solid Rocket Motors), WF6 Gas, InP Substrates |
| **Layer 3** | Critical Infrastructure & Services | HALEU Enrichment, AP1000 Forgings, Transformer Capacity |

**Sources:** [reports/bottleneck-map/2026-06-25/08-05-LHX.md:13-13](), [reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md:12-12](), [reports/bottleneck-map/2026-06-25/07-04-AAOI.md:9-9]()

## 2. Bottleneck Classification Levels (S/A/B)

The system assigns a severity grade to each bottleneck based on six dimensions: Supply Concentration, Expansion Cycle, Substitution Difficulty, Capacity Utilization, Demand Growth, and Customer Validation Cycle.

### S-Level (Structural Crisis)
*   **Definition:** Irreplaceable supply with a >3-year expansion cycle and <10% global spare capacity.
*   **Status Indicators:** "6 Red Lights" in the classification table.
*   **Examples:** HALEU (Centrus is the sole US provider), WF6 (25% global capacity清零/zeroed out due to Japanese plant closures).

### A-Level (Acute Shortage)
*   **Definition:** Severe supply-demand gap but with potential (though difficult) substitution or medium-term (1-2 year) expansion paths.
*   **Examples:** NATO-standard Nitrocellulose (NC), T-glass for AI packaging.

### B-Level (Cyclic Tightness)
*   **Definition:** Temporary tightness due to demand spikes; expansion is underway or multiple alternative suppliers exist.
*   **Examples:** Standard copper refining, general-purpose SiSoC components.

### Escalation Logic Diagram
The following diagram illustrates how items move between levels based on real-time signal scanning.

**Title: Bottleneck Level State Machine**
```mermaid
stateDiagram-v2
    [*] --> B_Level: Initial Signal
    B_Level --> A_Level: Demand > Supply + 20% \n Expansion > 12 months
    A_Level --> S_Level: "Sole-Source" Confirmation \n Physical Inventory = 0 \n Expansion > 36 months
    S_Level --> A_Level: New Capacity Online \n Substitution Validated
    A_Level --> B_Level: Inventory Normalization
    S_Level --> Reference: Overvalued (PE > 100x) \n Market Cap > $10B
```
**Sources:** [reports/bottleneck-map/master-map.md:118-130](), [reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md:14-24](), [reports/bottleneck-map/daily/2026-06-25-pm.md:65-76]()

## 3. The Five Super Trends

The system organizes all tracked bottlenecks into five "Super Trends" that drive global industrial reallocation.

1.  **AI Infrastructure:** Tracks InP, EML lasers, T-glass, and ABF substrates.
2.  **Energy Transition (Nuclear):** Tracks HALEU, SMR (Small Modular Reactor) fuel chains, and heavy forgings.
3.  **Defense Modernization:** Tracks SRM (Solid Rocket Motors), Nitrocellulose (NC), and Antimony.
4.  **Semiconductor Re-industrialization:** Tracks WF6, Photoresists (PGME/PGMEA), and high-purity rare gases (Helium).
5.  **Space Economy:** Tracks satellite laser terminals and radiation-hardened components.

**Sources:** [reports/bottleneck-map/daily/2026-06-25-pm.md:53-61](), [reports/bottleneck-map/watchlist.md:3-3]()

## 4. Key Tracked Materials & Implementation Details

The system monitors specific "High-Alpha" materials where supply disruptions create investment opportunities.

| Material | Ticker(s) | Bottleneck Logic | Code Entity / Report Reference |
| :--- | :--- | :--- | :--- |
| **HALEU** | LEU | US sole-source enrichment. | `reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md` |
| **WF6** | 4047.T, 093370.KS | Japanese exit (Kanto Denka/Central Glass) creates 25% global gap. | `reports/bottleneck-map/master-map.md:15-15` |
| **InP / EML** | IQE.L, AAOI | NVIDIA "lock-in" of major suppliers leaves 70% gap for others. | `reports/bottleneck-map/2026-06-25/07-04-AAOI.md` |
| **SRM** | LHX | 16-day combat consumed 40% of US THAAD interceptor stock. | `reports/bottleneck-map/2026-06-25/08-05-LHX.md` |
| **PGME/PGMEA** | 4186.T (TOK) | Hormuz blockade + TOK earthquake = dual structural shortage. | `reports/bottleneck-map/master-map.md:136-140` |
| **T-glass** | 3110.T | Nittobo holds ~90% global share for AI packaging glass fiber. | `reports/bottleneck-map/top-opportunities.md:25-25` |
| **Antimony** | UAMY | US sole-source smelter; critical for military munitions. | `reports/bottleneck-map/top-opportunities.md:23-23` |

### System Data Flow: From Signal to Master Map

The diagram below shows how raw signals are processed by the `bottleneck-hunter` logic and recorded in the reports.

**Title: Bottleneck Signal Processing Flow**
```mermaid
graph TD
    subgraph "External Data"
        A["SEC EDGAR (8-K/10-Q)"]
        B["Custom Scrapers (Xueqiu/Morningstar)"]
        C["Industry News (TrendForce/Digitimes)"]
    end

    subgraph "Code Logic (tools/)"
        D["stock_screener.py"]
        E["financial_rigor.py (Valuation Check)"]
    end

    subgraph "Report Generation (reports/bottleneck-map/)"
        F["watchlist.md (Scanning Rounds)"]
        G["daily/YYYY-MM-DD-信号扫描.md"]
        H["master-map.md (Level Update)"]
    end

    A --> F
    B --> D
    C --> F
    D --> E
    E --> G
    F --> G
    G --> H
    H --> I["top-opportunities.md (Final Ranking)"]
```
**Sources:** [reports/bottleneck-map/watchlist.md:1-10](), [reports/bottleneck-map/master-map.md:1-10](), [reports/bottleneck-map/daily/2026-06-25-pm.md:25-32]()

## 5. Escalation and "Exit" Criteria

The system enforces strict exit rules to prevent holding overvalued "bottleneck" stocks:
1.  **Valuation Ceiling:** If PS > 30x and Growth < 100%, the stock is moved to the "Reference Zone" and removed from the Top 5.
2.  **TAM Limit:** If Market Cap > 20% of the total addressable market (TAM) for that specific component, it is flagged as "Overheated" (e.g., AAOI's $12B market cap vs. its component TAM).
3.  **Binary Risk:** Items like `LEU Option 1b` are tracked with a T-minus countdown. If the deadline passes without a DOE announcement, the bottleneck level is immediately reviewed for downgrade.

**Sources:** [reports/bottleneck-map/2026-06-25/07-04-AAOI.md:33-38](), [reports/bottleneck-map/daily/2026-06-25-pm.md:11-11](), [reports/bottleneck-map/top-opportunities.md:10-10]()

---

# Page: Watchlist, Signal Scans & Daily Reports

# Watchlist, Signal Scans & Daily Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md](reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md)
- [reports/bottleneck-map/2026-06-25/07-04-AAOI.md](reports/bottleneck-map/2026-06-25/07-04-AAOI.md)
- [reports/bottleneck-map/2026-06-25/08-05-LHX.md](reports/bottleneck-map/2026-06-25/08-05-LHX.md)
- [reports/bottleneck-map/daily/2026-06-20-am.md](reports/bottleneck-map/daily/2026-06-20-am.md)
- [reports/bottleneck-map/daily/2026-06-25-pm.md](reports/bottleneck-map/daily/2026-06-25-pm.md)
- [reports/bottleneck-map/master-map.md](reports/bottleneck-map/master-map.md)
- [reports/bottleneck-map/watchlist.md](reports/bottleneck-map/watchlist.md)

</details>



This page details the high-frequency monitoring workflow of the AI Berkshire system. The framework employs a continuous scanning mechanism (over 283 rounds) to track supply chain bottlenecks, binary risk events, and ticker-specific catalysts. This workflow bridges real-time news data with structured financial analysis to maintain the integrity of the **Bottleneck Map**.

### 1. The Watchlist Scanning Workflow

The monitoring process is centered around `reports/bottleneck-map/watchlist.md`, which serves as a living ledger of high-frequency scanning rounds [reports/bottleneck-map/watchlist.md:1-5](). Each round involves a comprehensive scan of five "Super Trends" across both English and Chinese sources, covering critical materials such as WF6, HALEU, InP, and heavy rare earths [reports/bottleneck-map/watchlist.md:3-5]().

#### High-Frequency Scanning Architecture
The system follows a tiered scanning cadence, often executing multiple times per day (e.g., Round 279 at 16:08, Round 280 at 17:20, Round 281 at 18:03) [reports/bottleneck-map/watchlist.md:3-22]().

| Component | Description | Code/File Reference |
| :--- | :--- | :--- |
| **Scanning Round** | Sequential numbering (e.g., Round 283) with timestamp. | `watchlist.md` |
| **Status Upgrades** | Logic for elevating a bottleneck (e.g., WF6 A-level to S-level). | [reports/bottleneck-map/watchlist.md:15-18]() |
| **Exit Warnings** | "Out-of-field" (出场) alerts when a bottleneck logic expires. | [reports/bottleneck-map/watchlist.md:23-25]() |
| **Binary Risk Tracking** | T-minus countdowns for critical regulatory or DOE decisions. | [reports/bottleneck-map/watchlist.md:3-5]() |

**Sources:** [reports/bottleneck-map/watchlist.md:1-30](), [reports/bottleneck-map/master-map.md:1-10]()

---

### 2. Signal Scan (信号扫描) Report Format

When a scanning round detects a significant state change—such as a facility explosion or a major contract award—the system generates a dedicated **Signal Scan** report [reports/bottleneck-map/watchlist.md:13-14]().

#### Report Structure
1.  **Event Identification**: Specific incident (e.g., Ras Laffan Barzan explosion) [reports/bottleneck-map/watchlist.md:10-12]().
2.  **Impact Assessment**: Re-evaluation of bottleneck levels (S/A/B) based on new data [reports/bottleneck-map/master-map.md:3-8]().
3.  **Ticker Implications**: Direct impact on tracked companies like LEU, CHG, or Foosung [reports/bottleneck-map/watchlist.md:19-22]().
4.  **Data Correction**: Auditing previous entries against official PRs (e.g., Almonty Q1 revenue correction) [reports/bottleneck-map/watchlist.md:47-49]().

**Sources:** [reports/bottleneck-map/watchlist.md:10-25](), [reports/bottleneck-map/master-map.md:1-15]()

---

### 3. Daily AM/PM Summary Reports

Daily reports (found in `reports/bottleneck-map/daily/`) synthesize scanning rounds into actionable summaries. They focus on "Cross-Verification" and "Valuation Safety Margin" checks [reports/bottleneck-map/daily/2026-06-25-pm.md:1-5]().

#### Daily Workflow Logic
The PM report follows a specific validation sequence:
1.  **Core Conclusions**: Synthesis of the day's most critical shifts (e.g., LEU risk escalation) [reports/bottleneck-map/daily/2026-06-25-pm.md:9-20]().
2.  **Cross-Verification Table**: Positive vs. Negative verification for each lead [reports/bottleneck-map/daily/2026-06-25-pm.md:25-32]().
3.  **Valuation Quick-Check**: Comparing current price to historical percentiles and "Buy Zone" criteria [reports/bottleneck-map/daily/2026-06-25-pm.md:38-49]().

#### System Entity Mapping (Daily Workflow)
Title: Daily Report Generation Logic
```mermaid
graph TD
    subgraph "Natural Language Space"
        News["News Feeds (TechTimes, Bloomberg, SEC)"]
        Trend["Super Trend Analysis"]
    end

    subgraph "Code & Report Space"
        Watchlist["watchlist.md (Scanning Rounds)"]
        SignalScan["Signal-Scan.md (Event Triggered)"]
        DailyReport["daily/YYYY-MM-DD-pm.md"]
        MasterMap["master-map.md (Bottleneck Registry)"]
    end

    News -->|"/news-pulse"| Watchlist
    Watchlist -->|Significant Event| SignalScan
    SignalScan -->|Consolidation| DailyReport
    DailyReport -->|Status Update| MasterMap
```
**Sources:** [reports/bottleneck-map/daily/2026-06-25-pm.md:1-50](), [reports/bottleneck-map/watchlist.md:1-10]()

---

### 4. T-Minus Countdown Tracking

The system tracks "Binary Risk Events" using a T-minus countdown system to manage time-sensitive exposure.

| Event Type | Example T-Minus | Critical Threshold |
| :--- | :--- | :--- |
| **Regulatory Decision** | LEU Option 1b (T=5 days) | [reports/bottleneck-map/watchlist.md:5-7]() |
| **Operational Deadline** | WF6 Factory Shutdown (T=6 days) | [reports/bottleneck-map/watchlist.md:3-4]() |
| **Index Inclusion** | ALM Russell 1000 Inclusion (T=4 days) | [reports/bottleneck-map/watchlist.md:8-9]() |
| **Corporate Action** | Nittobo 5:1 Stock Split (T=4 days) | [reports/bottleneck-map/watchlist.md:8-9]() |

**Sources:** [reports/bottleneck-map/watchlist.md:3-15](), [reports/bottleneck-map/daily/2026-06-25-pm.md:5]()

---

### 5. Ticker-Specific Deep-Dive Format

For high-priority signals, the system generates deep-dive reports (e.g., `2026-06-25/08-05-LHX.md`) using two primary analytical tables.

#### A. Bottleneck Positioning Table
This table evaluates a ticker against six red-line criteria to confirm S-level status [reports/bottleneck-map/2026-06-25/08-05-LHX.md:13-24]().
*   **Supply Concentration**: (e.g., LHX 62% market share).
*   **Expansion Cycle**: (e.g., 3-5 years for propellant facilities).
*   **Substitution Difficulty**: (e.g., Proprietary formulas).
*   **Capacity Utilization**: (e.g., Full load/backlog).

#### B. Valuation Safety Margin Check
A 10-year exit valuation model (25x PE) is used to calculate the required CAGR for a 10% annual return [reports/bottleneck-map/2026-06-25/08-05-LHX.md:47-55]().

Title: Ticker Deep-Dive Data Flow
```mermaid
graph LR
    subgraph "Analytical Models"
        S_Criteria["6-Red-Line S-Level Check"]
        Val_Model["10-Year 25x PE Exit Model"]
    end

    subgraph "Ticker Report (e.g., 08-05-LHX.md)"
        Financials["Financial Snapshot (PS, PE, Backlog)"]
        BullBear["3-Point Bull/Bear Logic"]
        Verdict["Final Rating (e.g., ★★★★)"]
    end

    S_Criteria --> Financials
    Val_Model --> Financials
    Financials --> BullBear
    BullBear --> Verdict
```

**Sources:** [reports/bottleneck-map/2026-06-25/08-05-LHX.md:13-55](), [reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md:12-53]()

---

# Page: Top Opportunities Ranking & Ticker Research

# 4.3 Top Opportunities Ranking & Ticker Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md](reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md)
- [reports/bottleneck-map/2026-06-25/07-04-AAOI.md](reports/bottleneck-map/2026-06-25/07-04-AAOI.md)
- [reports/bottleneck-map/2026-06-25/08-05-LHX.md](reports/bottleneck-map/2026-06-25/08-05-LHX.md)
- [reports/bottleneck-map/daily/2026-06-25-pm.md](reports/bottleneck-map/daily/2026-06-25-pm.md)
- [reports/bottleneck-map/master-map.md](reports/bottleneck-map/master-map.md)
- [reports/bottleneck-map/top-opportunities.md](reports/bottleneck-map/top-opportunities.md)
- [reports/bottleneck-map/top5-research-20260604/00-README.md](reports/bottleneck-map/top5-research-20260604/00-README.md)
- [reports/bottleneck-map/top5-research-20260604/01-Chemring-CHG-research.md](reports/bottleneck-map/top5-research-20260604/01-Chemring-CHG-research.md)
- [reports/bottleneck-map/top5-research-20260604/03-Almonty-AII-research.md](reports/bottleneck-map/top5-research-20260604/03-Almonty-AII-research.md)
- [reports/bottleneck-map/top5-research-20260604/04-Nittobo-3110-research.md](reports/bottleneck-map/top5-research-20260604/04-Nittobo-3110-research.md)
- [reports/bottleneck-map/watchlist.md](reports/bottleneck-map/watchlist.md)

</details>



This page details the investment ranking framework and deep-dive research for the high-priority supply chain bottlenecks identified by the **Bottleneck Hunter** system. It covers the four-factor ranking methodology, the state machine for opportunity tracking (Top 5 vs. Tracking Zone), and the 10-year valuation models used to ensure financial rigor.

## 1. Ranking Methodology: The Four-Factor Formula

The system ranks investment opportunities using a weighted formula designed to balance narrative strength with financial safety. This prevents "narrative traps" where a strong bottleneck signal exists but the stock is already overvalued [reports/bottleneck-map/top-opportunities.md:4-4]().

### Ranking Score Factors
| Factor | Description | Code/Report Indicator |
|:---|:---|:---|
| **Signal Strength** | The severity of the bottleneck (S/A/B levels) and duration of supply deficit. | `S-Grade`, `A-Grade` |
| **Safety Margin** | Distance between current price and the 10-year 25x PE exit valuation. | `Green/Yellow/Red Light` |
| **Catalysts** | Near-term binary events (earnings, contracts, regulatory deadlines). | `T-minus Countdown` |
| **Purity** | The percentage of revenue directly derived from the bottleneck product. | `Pure-Play %` |

### Valuation Guardrails (The "Red Lines")
The system implements strict exclusion rules to filter out overvalued tickers:
*   **PS Red Line:** Any ticker with a Price-to-Sales (P/S) ratio > 30x is flagged as "Red Light" unless revenue growth is > 100% YoY [reports/bottleneck-map/2026-06-25/07-04-AAOI.md:34-36]().
*   **TAM Red Line:** Market cap should not exceed 20% of the Total Addressable Market (TAM) for the specific bottleneck component [reports/bottleneck-map/2026-06-25/07-04-AAOI.md:35-38]().

Sources: [reports/bottleneck-map/top-opportunities.md:4-4](), [reports/bottleneck-map/2026-06-25/07-04-AAOI.md:31-41]().

## 2. Top 5 Investment Opportunities (June 2026)

The "Top 5" list represents the most actionable tickers where bottleneck signals align with reasonable valuations.

### Current Ranking Table
| Rank | Ticker | Bottleneck Segment | Key Catalyst | Verdict |
|:---|:---|:---|:---|:---|
| 1 | **AII.TO** | Tungsten (Sangdong Mine) | Phase 2 Shareholder Vote (June 8-9) | Focus Research [reports/bottleneck-map/top-opportunities.md:21-21]() |
| 2 | **LEU** | HALEU Nuclear Fuel | DOE Option 1b Extension (June 30) | Binary Risk [reports/bottleneck-map/top-opportunities.md:22-22]() |
| 3 | **UAMY** | Antimony Smelting | DoD $248M Contract execution | High Monitoring [reports/bottleneck-map/top-opportunities.md:23-23]() |
| 4 | **CHG.L** | NC Propellants (NATO) | Record Order Book (£1.4B) | Buy on Dips [reports/bottleneck-map/top-opportunities.md:24-24]() |
| 5 | **3110.T** | T-Glass (AI Substrates) | 5:1 Stock Split (June 29) | Wait for Pullback [reports/bottleneck-map/top-opportunities.md:25-25]() |

### The State Machine: Promotion & Demotion
Tickers move between the **Top 5** and the **Tracking Zone (6-10)** based on price action and fundamental shifts:
*   **Demotion Example:** **Kanto Denka (4047.T)** was demoted from Top 5 to Rank 6 after a 111% price surge, as the bottleneck signal was "fully priced in" [reports/bottleneck-map/top-opportunities.md:10-10]().
*   **Promotion Example:** **Centrus (LEU)** was promoted following a $900M HALEU contract award and upward guidance revision [reports/bottleneck-map/top-opportunities.md:11-11]().

Sources: [reports/bottleneck-map/top-opportunities.md:8-37](), [reports/bottleneck-map/top5-research-20260604/00-README.md:6-12]().

## 3. Deep-Dive Research & Valuation Models

The system performs rigorous 10-year projections to determine the "Intrinsic Buy Price."

### 10-Year 25x PE Exit Model
This model calculates whether a stock can deliver a 10% annual return over a decade.
1.  **Target Market Cap:** (Current Market Cap) × (1.10^10).
2.  **Required Net Profit:** (Target Market Cap) / 25.
3.  **Required Revenue:** (Required Net Profit) / (Projected Net Margin).
4.  **Implied CAGR:** The annual growth rate needed to reach that revenue from current levels.

#### Case Study: Almonty Industries (AII)
*   **Status:** S-Grade Bottleneck (40% of non-Chinese Tungsten supply) [reports/bottleneck-map/top-opportunities.md:21-21]().
*   **Catalyst:** Phase 1 production at Sangdong mine started March 2026; $234M/year Molybdenum floor price contract with SeAH [reports/bottleneck-map/top5-research-20260604/03-Almonty-AII-research.md:106-118]().
*   **Valuation:** Trailing P/S is extreme (159x), but forward P/S drops to ~10x once Sangdong reaches full capacity in 2027 [reports/bottleneck-map/top5-research-20260604/03-Almonty-AII-research.md:140-153]().

#### Case Study: Chemring Group (CHG.L)
*   **Status:** A-Grade Bottleneck (Sole-source for MCX materials used in NATO 155mm shells) [reports/bottleneck-map/top5-research-20260604/01-Chemring-CHG-research.md:125-134]().
*   **Valuation:** P/S 2.6x is considered "Green Light" [reports/bottleneck-map/top-opportunities.md:24-24](). The 10-year model shows CHG only needs a **0.6% CAGR** to meet the 10% return threshold, providing a massive safety margin [reports/bottleneck-map/2026-06-25/08-05-LHX.md:52-54]().

Sources: [reports/bottleneck-map/top5-research-20260604/03-Almonty-AII-research.md:135-165](), [reports/bottleneck-map/top5-research-20260604/01-Chemring-CHG-research.md:197-224]().

## 4. System Integration: Signal to Research Flow

The following diagrams illustrate how raw signals from the `watchlist.md` are processed into the `top-opportunities.md` ranking and subsequently into deep-dive research reports.

### Signal Processing Flow
"This diagram shows the transition from real-time monitoring to structured ranking."

```mermaid
graph TD
    subgraph "Natural Language Space (Monitoring)"
        A["watchlist.md Round 281"] -- "WF6 Upgrade A->S" --> B["Signal Scan Report"]
        C["2026-06-25-pm.md"] -- "Tower Semi $1.3B Verification" --> D["Trend Health Check"]
    end

    subgraph "Code Logic Space (Ranking)"
        B --> E["top-opportunities.md"]
        D --> E
        E -- "Factor: Signal Strength" --> F["Rank 1-5 (Top 5)"]
        E -- "Factor: Valuation Margin" --> G["Rank 6-10 (Tracking)"]
    end

    subgraph "Deep Research Space"
        F -- "Invoke Skill" --> H["/investment-research"]
        H --> I["top5-research-20260604/"]
        I --> J["01-Chemring-CHG-research.md"]
    end
```
Sources: [reports/bottleneck-map/watchlist.md:20-30](), [reports/bottleneck-map/top-opportunities.md:1-5]()

### Ticker State Machine & Code Entities
"This diagram maps system states to the specific report entities and valuation triggers."

```mermaid
stateDiagram-v2
    [*] --> Tracking_Zone : New Bottleneck Signal
    Tracking_Zone --> Top_5 : High Signal x Low Valuation
    Top_5 --> Tracking_Zone : Price Surge (Valuation Red Light)
    Top_5 --> Exit : Thesis Broken (e.g., Substitution)

    state Tracking_Zone {
        AXTI : "AXT Inc (InP)"
        FORM : "FormFactor (Probe Cards)"
        Kanto_Denka : "4047.T (WF6)"
    }

    state Top_5 {
        AII : "Almonty (Tungsten)"
        LEU : "Centrus (HALEU)"
        CHG : "Chemring (Propellants)"
    }

    note right of Top_5
        Triggers deep-dive in:
        reports/bottleneck-map/top5-research-20260604/
    end

    note left of Tracking_Zone
        Monitored in:
        reports/bottleneck-map/watchlist.md
    end
```
Sources: [reports/bottleneck-map/top-opportunities.md:17-37](), [reports/bottleneck-map/watchlist.md:1-15]()

## 5. Key Tracked Tickers & Thematic Coverage

The ranking system focuses on "pure-play" or "strategic" beneficiaries of the five Super Trends.

| Ticker | Super Trend | Role | Research Status |
|:---|:---|:---|:---|
| **LEU** | Energy Transition | US sole-source for HALEU fuel [reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md:16-16](). | ★★★★ (Binary Event Watch) |
| **AII** | Semi Re-industrialization | Non-China Tungsten/Molybdenum source [reports/bottleneck-map/top5-research-20260604/03-Almonty-AII-research.md:10-21](). | ★★★★★ (High Conviction) |
| **CHG.L** | Defense Modernization | NC/HMX sole-source for NATO shells [reports/bottleneck-map/top5-research-20260604/01-Chemring-CHG-research.md:125-134](). | ★★★★ (Value Play) |
| **3110.T** | AI Infrastructure | 90% market share of T-glass for ABF [reports/bottleneck-map/top5-research-20260604/04-Nittobo-3110-research.md:54-62](). | ★★★★ (Quality/Wait for Price) |
| **AXTI** | AI Infrastructure | InP Substrates for 800G/1.6T optics [reports/bottleneck-map/2026-06-25/07-04-AAOI.md:7-13](). | ★★ (Valuation Red Light) |
| **FORM** | Semi Re-industrialization | Advanced Probe Cards for HBM testing [reports/bottleneck-map/top-opportunities.md:35-35](). | ★★ (Overvalued) |

Sources: [reports/bottleneck-map/top-opportunities.md:17-37](), [reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md:7-24](), [reports/bottleneck-map/top5-research-20260604/04-Nittobo-3110-research.md:10-18]().

---

# Page: Research Reports Library

# Research Reports Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [ai_CLAUDE.md](ai_CLAUDE.md)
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

</details>



The `reports/` directory is the central repository for all investment research generated by the AI Berkshire system. Containing over 1924 files, it serves as the permanent record of the system's analytical output, ranging from high-frequency supply chain monitoring to multi-agent deep dives into global technology leaders.

## Directory Structure & Naming Conventions

The library follows a strict organizational hierarchy to ensure that long-form research, earnings reviews, and industry scans remain discoverable.

### Organization Logic
*   **Company-Specific Directories**: Any company with deep research (e.g., via `/investment-team` or `/earnings-team`) has its own folder. [CLAUDE.md:19-22]()
*   **Root Directory Reports**: General industry reports, screening funnels, and portfolio-wide summaries are stored in the `reports/` root. [CLAUDE.md:33-37]()
*   **Asset Management**: Static resources like diagrams and figures are stored in `assets/`, often categorized by specific research topics (e.g., `assets/opd/` for distillation studies). [CLAUDE.md:14-15]()

### File Naming Patterns
The system enforces specific naming formats based on the `skill` used to generate the report:

| Report Type | Format | Example |
| :--- | :--- | :--- |
| **Deep Research** | `{Company}-research-{YYYYMMDD}.md` | `reports/腾讯/腾讯-research-20260408.md` |
| **Checklist** | `{Company}-checklist-{YYYYMMDD}.md` | `reports/腾讯/腾讯-checklist-20260408.md` |
| **Earnings** | `{Company}-earnings-{Period}.md` | `reports/腾讯/腾讯-earnings-2025Q4.md` |
| **Industry** | `{Industry}-industry-{YYYYMMDD}.md` | `reports/核电-industry-20260409.md` |
| **Thesis** | `{Company}-thesis.md` | `reports/腾讯/腾讯-thesis.md` |

**Sources:** [CLAUDE.md:40-54](), [skills/investment-research.md:204-204](), [skills/earnings-review.md:189-191]()

---

## Report Generation Flow: From Skill to Library

The following diagram illustrates how the system's "Natural Language Space" (user intents/skills) maps to the "Code Entity Space" (Python tools and file outputs).

### Research Production Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space (Skills)"
        A["/investment-team"]
        B["/earnings-review"]
        C["/industry-funnel"]
    end

    subgraph "Logic & Validation (Code Entities)"
        T1["tools/financial_rigor.py"]
        T2["tools/report_audit.py"]
        S1["skills/financial-data.md"]
    end

    subgraph "Report Library (Filesystem)"
        D["reports/{Company}/最终报告.md"]
        E["reports/{Company}-earnings-{Q}.md"]
        F["reports/{Industry}-funnel-{Date}.md"]
    end

    A -->|Calls| T1
    B -->|Calls| T1
    C -->|Consults| S1
    
    T1 -->|Calculates| D
    T1 -->|Calculates| E
    
    D -->|Audit| T2
    E -->|Audit| T2
    F -->|Audit| T2
```
**Sources:** [skills/investment-team.md:64-69](), [skills/earnings-review.md:78-92](), [skills/financial-data.md:1-4]()

---

## Major Report Categories

The library is categorized into four main functional areas, each governed by specific analytical frameworks.

### 1. Company Deep-Dive Reports
These are the most intensive reports, often utilizing the **Four Masters Framework** (Buffett, Munger, Duan Yongping, Li Lu). The structure typically involves a `README.md` for core conclusions and separate files for business model, financial, competitive, and risk analysis.
*   **Key Coverage**: PDD (73 files), Tencent (45 files), Alibaba, Meituan, and NVDA.
*   **For details, see [Company Deep-Dive Reports](#5.1)**

### 2. Earnings Reports & Valuation Studies
Focused on first-hand data acquisition (`skills/earnings-review.md`), these reports prioritize original filings over secondary news. They include precise DCF models and "Buffett Mirror Test" results calculated via `tools/financial_rigor.py`.
*   **For details, see [Earnings Reports & Valuation Studies](#5.2)**

### 3. Industry Research & Stock Screening
Industry-wide panoramas (like the "AI Five-Layer Cake") and multi-stage screening funnels. These reports use a "Recall Pool" methodology to narrow down 30-60 candidates to 3 high-conviction targets.
*   **For details, see [Industry Research & Stock Screening Reports](#5.3)**

### 4. Special Research & Public Articles
Technical distillations of complex topics (e.g., On-Policy Distillation) and investment philosophy articles formatted for WeChat distribution using the `wechat-article` skill.
*   **For details, see [Special Research: AI Industry & Public Articles](#5.4)**

---

## Data Integrity & Audit Standards

No report enters the library without passing the "Financial Rigor" and "Report Audit" gates.

### Verification Architecture
```mermaid
graph LR
    subgraph "Data Sourcing (skills/financial-data.md)"
        DS1["Macrotrends"]
        DS2["Aastocks"]
        DS3["SEC/HKEX Filings"]
    end

    subgraph "Precision Engine (tools/financial_rigor.py)"
        V1["verify-market-cap"]
        V2["verify-valuation"]
        V3["cross-validate"]
    end

    subgraph "Quality Gate (tools/report_audit.py)"
        A1["extract (15% Sample)"]
        A2["verdict (Pass/Reject)"]
    end

    DS1 & DS2 & DS3 --> V3
    V1 & V2 & V3 -->|Generate Report| A1
    A1 --> A2
    A2 -->|Pass| Final["reports/*.md"]
```

### Audit Rules
*   **1% Error Margin**: Discrepancies between data sources (e.g., Macrotrends vs. StockAnalysis) greater than 1% must be flagged. [skills/financial-data.md:46-51]()
*   **Decimal Arithmetic**: All valuation metrics (PE, ROE, FCF Yield) must be calculated using the `Decimal` engine in `financial_rigor.py` to avoid floating-point drift. [tools/financial_rigor.py:28-37]()
*   **Random Sampling**: The `report_audit.py` tool extracts a random 15% sample of all data points for manual verification against primary sources before the report is finalized. [skills/investment-research.md:213-219]()

**Sources:** [skills/financial-data.md:1-5](), [tools/financial_rigor.py:1-16](), [skills/investment-team.md:183-196]()

---

# Page: Special Research: AI Industry & Public Articles

# 5.4 Special Research: AI Industry & Public Articles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/kelly/fig1-kelly-curve.png](assets/kelly/fig1-kelly-curve.png)
- [assets/kelly/fig2-loss-asymmetry.png](assets/kelly/fig2-loss-asymmetry.png)
- [assets/kelly/fig3-master-cases.png](assets/kelly/fig3-master-cases.png)
- [assets/opd/fig1-gkd-performance.png](assets/opd/fig1-gkd-performance.png)
- [assets/opd/fig2-kl-tradeoff.png](assets/opd/fig2-kl-tradeoff.png)
- [assets/opd/fig3-algorithm1.png](assets/opd/fig3-algorithm1.png)
- [assets/opd/fig4-gsm8k.png](assets/opd/fig4-gsm8k.png)
- [assets/opd/fig5-data-efficiency.png](assets/opd/fig5-data-efficiency.png)
- [assets/opd/fig6-mmlu-bbh.png](assets/opd/fig6-mmlu-bbh.png)

</details>



This page details the "Special Research" category of reports, focusing on AI industry analysis and public-facing articles. It covers the AI industry reports, technical articles like On-Policy Distillation (OPD), and the Kelly Formula for position sizing, along with the output format for WeChat articles.

## AI Industry Research Reports

The AI Berkshire framework generates comprehensive reports on the AI industry, including a "Five-Layer Cake" panorama and detailed screenings of GPU sub-companies. These reports provide a structured view of the AI landscape, identifying key players and market dynamics.

### AI Five-Layer Cake Panorama

This report provides a holistic view of the AI industry, segmenting it into five distinct layers. This framework helps in understanding the interconnectedness and value flow within the AI ecosystem.

### 50-Company GPU Sub-Company Screening

A specialized report that screens 50 GPU-related sub-companies. This screening identifies companies with significant potential within the GPU supply chain, crucial for AI development.

## On-Policy Distillation (OPD) Technical Article

The On-Policy Distillation (OPD) article is a technical deep-dive into a specific AI research topic. It includes detailed explanations and illustrative figures to convey complex concepts. The figures are stored in the `assets/opd/` directory.

### OPD Figures

The following figures are part of the OPD technical article:

*   **fig1-gkd-performance.png**: Illustrates the performance of GKD (Generalized Knowledge Distillation) [assets/opd/fig1-gkd-performance.png]().
*   **fig2-kl-tradeoff.png**: Shows the KL divergence tradeoff in OPD [assets/opd/fig2-kl-tradeoff.png]().
*   **fig3-algorithm1.png**: Presents Algorithm 1, likely a core algorithm of the OPD method [assets/opd/fig3-algorithm1.png]().
*   **fig4-gsm8k.png**: Displays results related to the GSM8K dataset, a common benchmark for language models [assets/opd/fig4-gsm8k.png]().
*   **fig5-data-efficiency.png**: Highlights the data efficiency aspects of OPD [assets/opd/fig5-data-efficiency.png]().
*   **fig6-mmlu-bbh.png**: Shows performance on MMLU (Massive Multitask Language Understanding) and BBH (Big-Bench Hard) benchmarks [assets/opd/fig6-mmlu-bbh.png]().

## Kelly Formula Position Sizing Article

This article explains the application of the Kelly Formula for optimal position sizing in investment. It includes figures to visually represent the concepts. The figures are located in the `assets/kelly/` directory.

### Kelly Formula Figures

The following figures are part of the Kelly Formula article:

*   **fig1-kelly-curve.png**: Illustrates the Kelly curve, showing the relationship between bet size and expected growth rate [assets/kelly/fig1-kelly-curve.png]().
*   **fig2-loss-asymmetry.png**: Demonstrates the asymmetry of losses in investment scenarios [assets/kelly/fig2-loss-asymmetry.png]().
*   **fig3-master-cases.png**: Presents various master cases or scenarios for applying the Kelly Formula [assets/kelly/fig3-master-cases.png]().

## WeChat Article Skill Output Format

The `wechat-article` skill is designed to generate content specifically formatted for publication on WeChat. This involves a structured output that is optimized for readability and engagement on the platform.

### WeChat Article Generation Workflow

The `wechat-article` skill leverages a multi-agent pipeline to produce high-quality articles. This process typically involves:

1.  **Content Generation**: An agent drafts the core content based on research inputs.
2.  **Review and Refinement**: Another agent reviews the draft for accuracy, tone, and adherence to WeChat best practices.
3.  **Formatting and Optimization**: A final agent formats the article, adds relevant images (if any), and ensures it meets the platform's technical requirements.

The output format emphasizes clear headings, concise paragraphs, and appropriate use of multimedia to enhance the reader's experience.

Sources:
[assets/opd/fig4-gsm8k.png]()
[assets/opd/fig6-mmlu-bbh.png]()
[assets/opd/fig3-algorithm1.png]()
[assets/opd/fig2-kl-tradeoff.png]()
[assets/opd/fig5-data-efficiency.png]()
[assets/opd/fig1-gkd-performance.png]()
[assets/kelly/fig1-kelly-curve.png]()
[assets/kelly/fig3-master-cases.png]()
[assets/kelly/fig2-loss-asymmetry.png]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [assets/2024-returns.jpg](assets/2024-returns.jpg)
- [assets/2025-returns.jpg](assets/2025-returns.jpg)
- [assets/architecture.mmd](assets/architecture.mmd)
- [assets/architecture.png](assets/architecture.png)
- [logs/.gitignore](logs/.gitignore)
- [reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md](reports/bottleneck-map/2026-06-25/05-05-LEU-093370.md)
- [reports/bottleneck-map/2026-06-25/07-04-AAOI.md](reports/bottleneck-map/2026-06-25/07-04-AAOI.md)
- [reports/bottleneck-map/2026-06-25/08-05-LHX.md](reports/bottleneck-map/2026-06-25/08-05-LHX.md)
- [reports/bottleneck-map/daily/2026-05-25-am.md](reports/bottleneck-map/daily/2026-05-25-am.md)
- [reports/bottleneck-map/daily/2026-06-25-pm.md](reports/bottleneck-map/daily/2026-06-25-pm.md)
- [reports/bottleneck-map/master-map.md](reports/bottleneck-map/master-map.md)
- [reports/bottleneck-map/top-opportunities.md](reports/bottleneck-map/top-opportunities.md)
- [reports/bottleneck-map/watchlist.md](reports/bottleneck-map/watchlist.md)
- [skills/bottleneck-hunter.md](skills/bottleneck-hunter.md)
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

</details>



This page provides definitions for codebase-specific terms, Chinese financial jargon, abbreviations, and domain concepts used throughout the AI Berkshire project. Each entry includes relevant code pointers to files, classes, or report sections to aid in understanding their implementation and context.

## Core Concepts & Frameworks

### AI Berkshire
The overarching investment research framework built on Claude Code, systematizing the methodologies of four value investing masters: Warren Buffett, Charlie Munger, Duan Yongping, and Li Lu. It aims to provide professional-grade investment research through AI Agents. [README.md:1-10]()

### Four Masters (四大师)
The core philosophical framework guiding AI Berkshire's investment analysis. It integrates the perspectives of:
*   **Warren Buffett**: Focus on intrinsic value, margin of safety, and understanding the business.
*   **Charlie Munger**: Emphasis on inversion, multidisciplinary thinking, and identifying risks.
*   **Duan Yongping (段永平)**: Focus on business model, "right business, right people," and long-term holding.
*   **Li Lu (李录)**: Emphasis on long-term certainty, civilization-level trends, and management quality.
This multi-perspective approach is designed to counteract biases and provide a comprehensive view. [README.md:70-79]()

### Skill
A defined set of instructions and logic for Claude Code to perform a specific investment research task. Skills are located in the `skills/` directory and are invoked via commands like `/investment-research`. [README.md:169-211]()
*   **Code Pointers**: `skills/` directory, e.g., `skills/investment-research.md` [skills/investment-research.md:1-210](), `skills/investment-team.md` [skills/investment-team.md:1-213]()

### Agent
An autonomous AI entity within the Claude Code environment that performs specific tasks, often in parallel. In AI Berkshire, multiple agents are frequently deployed to research different aspects of a company or market, with a "Team Lead" agent synthesizing their findings. [README.md:129-135]()
*   **Code Pointers**: `skills/investment-team.md` [skills/investment-team.md:10-18]()

### Tool
Python scripts or shell commands located in the `tools/` directory that provide specific functionalities, such as financial calculations or data acquisition. Skills invoke these tools to ensure accuracy and consistency.
*   **Code Pointers**: `tools/` directory, e.g., `tools/financial_rigor.py` [tools/financial_rigor.py:1-1000]()

### Report
The output generated by skills, typically Markdown files containing structured analysis, data, and conclusions. Reports are stored in the `reports/` directory and follow specific naming conventions. [CLAUDE.md:17-55]()
*   **Code Pointers**: `reports/` directory, e.g., `reports/bottleneck-map/master-map.md` [reports/bottleneck-map/master-map.md:1-144433]()

## Financial & Investment Jargon

### Alpha
The excess return of an investment relative to the return of a benchmark index. AI Berkshire aims to generate significant alpha. [README_EN.md:37-39]()

### Beta
A measure of the volatility, or systematic risk, of a security or portfolio in comparison to the market as a whole. Not explicitly calculated by AI Berkshire, but implied in risk assessments.

### DCF (Discounted Cash Flow)
A valuation method used to estimate the attractiveness of an investment opportunity. DCF analysis uses future free cash flow projections and discounts them to arrive at a present value estimate. Used in `three-scenario` valuation. [skills/investment-research.md:163-169]()
*   **Code Pointers**: `tools/financial_rigor.py` (likely `three-scenario` function)

### EPS (Earnings Per Share)
A company's profit divided by the outstanding shares of its common stock. A key metric in valuation. [skills/investment-research.md:84-85]()

### FCF (Free Cash Flow)
The cash a company generates after accounting for cash outflows to support operations and maintain its capital assets. A critical measure of financial health. [skills/investment-research.md:72-73]()

### FOMO (Fear Of Missing Out)
A psychological bias where investors make decisions based on the fear of missing out on potential gains, rather than sound analysis. AI Berkshire's `investment-checklist` skill includes checks against FOMO. [skills/investment-checklist.md:166-167]()

### GAAP (Generally Accepted Accounting Principles)
A common set of accounting principles, standards, and procedures issued by the Financial Accounting Standards Board (FASB). Used to ensure consistency in financial reporting. [skills/earnings-review.md:53-54]()

### GMV (Gross Merchandise Value)
The total value of merchandise sold over a given period through a customer-to-manufacturer (C2M) or e-commerce platform. Mentioned in the context of Pinduoduo's business model. [README.md:77]()

### HALEU (High-Assay Low-Enriched Uranium)
A specific type of uranium fuel required for advanced nuclear reactors. Identified as a critical bottleneck in the `bottleneck-hunter` skill. [reports/bottleneck-map/watchlist.md:3]()
*   **Code Pointers**: `reports/bottleneck-map/watchlist.md` [reports/bottleneck-map/watchlist.md:3]()

### InP (Indium Phosphide)
A semiconductor material used in high-speed electronics and optoelectronics, particularly in optical modules. Identified as a critical bottleneck. [reports/bottleneck-map/watchlist.md:3]()
*   **Code Pointers**: `reports/bottleneck-map/watchlist.md` [reports/bottleneck-map/watchlist.md:3]()

### IPO (Initial Public Offering)
The process of offering shares of a private corporation to the public in a new stock issuance. Relevant for `private-company-research`. [skills/private-company-research.md:13-14]()

### LTV/CAC (Lifetime Value to Customer Acquisition Cost)
A key metric in business analysis, especially for subscription or platform models. It compares the total revenue expected from a customer over their lifetime to the cost of acquiring that customer. Used in `private-company-research`. [skills/private-company-research.md:101-102]()

### MD&A (Management Discussion & Analysis)
A section of a company's financial report where management discusses the company's financial condition, changes in financial condition, and results of operations. A key focus for `earnings-review`. [skills/earnings-review.md:95-95]()

### Moat (护城河)
A sustainable competitive advantage that allows a company to protect its long-term profits and market share from competing firms. A central concept in Buffett's philosophy and AI Berkshire's analysis. [README.md:76]()
*   **Code Pointers**: `skills/investment-research.md` [skills/investment-research.md:113-126](), `skills/investment-checklist.md` [skills/investment-checklist.md:93-113]()

### Non-GAAP
Financial measures that are not prepared in accordance with Generally Accepted Accounting Principles (GAAP). Companies often use non-GAAP measures to provide a different perspective on their financial performance. [skills/earnings-review.md:53-54]()

### PE (Price-to-Earnings Ratio)
A valuation ratio that compares a company's share price to its earnings per share. Used extensively in valuation. [skills/investment-research.md:52]()

### PGME/PGMEA (Propylene Glycol Methyl Ether / Propylene Glycol Methyl Ether Acetate)
Chemicals used in semiconductor manufacturing, identified as a critical bottleneck. [reports/bottleneck-map/watchlist.md:3]()
*   **Code Pointers**: `reports/bottleneck-map/watchlist.md` [reports/bottleneck-map/watchlist.md:3]()

### PS (Price-to-Sales Ratio)
A valuation metric that compares a company's stock price to its revenue per share. Often used for companies that are not yet profitable. [skills/investment-research.md:52]()

### ROE (Return on Equity)
A measure of financial performance calculated by dividing net income by shareholders' equity. Indicates how efficiently a company is using shareholder investments to generate profits. [skills/investment-checklist.md:78-79]()

### RSU (Restricted Stock Units)
A form of equity compensation that gives an employee a right to receive shares of company stock after a vesting period. Relevant for assessing management compensation and potential dilution. [skills/earnings-review.md:134-135]()

### Safety Margin (安全边际)
The difference between the intrinsic value of a stock and its market price. A core concept in value investing, emphasizing buying assets for less than their true worth. [README.md:121]()
*   **Code Pointers**: `skills/investment-checklist.md` [skills/investment-checklist.md:136-162]()

### SEC EDGAR
The Electronic Data Gathering, Analysis, and Retrieval system, which performs automated collection, validation, indexing, acceptance, and forwarding of submissions by companies and others who are required by law to file forms with the U.S. Securities and Exchange Commission (SEC). A primary source for financial data. [skills/earnings-review.md:35-36]()

### SMR (Small Modular Reactor)
Advanced nuclear reactors that are smaller than conventional reactors and can be manufactured in a factory and transported to a site. Part of the "Energy Transition" super trend. [skills/bottleneck-hunter.md:35]()

### TAM (Total Addressable Market)
The total revenue opportunity that is available for a product or service if 100% market share were achieved. Used in industry analysis and valuation. [skills/investment-research.md:50]()

### T-glass
A type of specialized glass used in advanced packaging, often for AI chips. Identified as a critical bottleneck. [reports/bottleneck-map/watchlist.md:3]()
*   **Code Pointers**: `reports/bottleneck-map/watchlist.md` [reports/bottleneck-map/watchlist.md:3]()

### WF6 (Tungsten Hexafluoride)
A chemical compound used in semiconductor manufacturing, identified as a critical bottleneck. [reports/bottleneck-map/watchlist.md:3]()
*   **Code Pointers**: `reports/bottleneck-map/watchlist.md` [reports/bottleneck-map/watchlist.md:3]()

## Codebase-Specific Terms

### `ai-berkshire`
The root directory of the project, containing all skills, tools, reports, and assets. [CLAUDE.md:90]()

### `assets/`
Directory for images and other static resources used in reports or documentation. [CLAUDE.md:15]()
*   **Code Pointers**: `assets/architecture.mmd` [assets/architecture.mmd:1-1000]()

### `CLAUDE.md`
The main project instruction file for Claude, outlining the project's structure, naming conventions, and core principles. [CLAUDE.md:1-112]()

### `data/`
Directory for data files, such as watchlists, fundamentals, and historical fair values. (Not explicitly detailed in provided files, but mentioned in TOC).

### `reports/`
The directory where all generated investment research reports are stored. Organized by company name or report type. [CLAUDE.md:14]()
*   **Code Pointers**: `reports/` directory, e.g., `reports/bottleneck-map/master-map.md` [reports/bottleneck-map/master-map.md:1-144433]()

### `skills/`
The directory containing all skill definitions (Markdown files) for Claude Code. These define the specific research workflows. [CLAUDE.md:10]()
*   **Code Pointers**: `skills/` directory, e.g., `skills/investment-research.md` [skills/investment-research.md:1-210]()

### `tools/`
The directory containing auxiliary Python scripts and shell commands used by skills for specific tasks like financial calculations or data auditing. [CLAUDE.md:11]()
*   **Code Pointers**: `tools/` directory, e.g., `tools/financial_rigor.py` [tools/financial_rigor.py:1-1000]()

### `financial_rigor.py`
A Python tool (`tools/financial_rigor.py`) designed to perform precise financial calculations and cross-validations, ensuring data accuracy and preventing LLM "mental math" errors. It uses `decimal.Decimal` for exact arithmetic. [README.md:101-102]()
*   **Key Functions**: `verify-market-cap`, `cross-validate`, `verify-valuation`, `three-scenario`.
*   **Code Pointers**: `tools/financial_rigor.py` [tools/financial_rigor.py:1-1000](), `skills/investment-research.md` [skills/investment-research.md:68-85]()

### `report_audit.py`
A Python tool (`tools/report_audit.py`) used for auditing generated reports. It extracts a random sample of data points (15%) from a report and checks them against external sources to ensure accuracy. It issues a "Pass" (准出) or "Reject" (打回) verdict. [skills/investment-research.md:210-236]()
*   **Key Functions**: `extract`, `verdict`.
*   **Code Pointers**: `tools/report_audit.py` (not provided in full, but implied by usage), `skills/investment-research.md` [skills/investment-research.md:210-236]()

### `verify-market-cap`
A command-line function within `financial_rigor.py` that manually calculates market capitalization (price × shares outstanding) and compares it to a reported value, checking for discrepancies and unit errors. [README.md:101-102]()
*   **Code Pointers**: `skills/investment-research.md` [skills/investment-research.md:69-72]()

### `cross-validate`
A command-line function within `financial_rigor.py` that compares a specific financial field's value from multiple sources, flagging discrepancies. [skills/investment-research.md:74-78]()

### `verify-valuation`
A command-line function within `financial_rigor.py` that precisely calculates valuation metrics like PE, PB, ROE, and FCF Yield based on provided inputs. [skills/investment-research.md:81-85]()

### `three-scenario`
A command-line function within `financial_rigor.py` that performs a three-scenario (optimistic, neutral, pessimistic) valuation analysis, typically for DCF or earnings projections. [skills/investment-research.md:163-169]()

### `bottleneck-hunter`
A specific skill (`skills/bottleneck-hunter.md`) designed to identify supply chain bottlenecks by analyzing "super trends" and decomposing supply chains into layers (Layer 0-4). It uses a 6-standard scoring system to rate bottleneck severity (S/A/B). [skills/bottleneck-hunter.md:1-341]()
*   **Code Pointers**: `skills/bottleneck-hunter.md` [skills/bottleneck-hunter.md:1-341]()

### `master-map.md`
The central report (`reports/bottleneck-map/master-map.md`) that tracks all identified supply chain bottlenecks, their classification (S/A/B), and recent updates. [reports/bottleneck-map/master-map.md:1-144433]()

### `watchlist.md`
A report (`reports/bottleneck-map/watchlist.md`) that lists companies under active monitoring by the `bottleneck-hunter` skill, detailing their status, countdowns to events, and signal updates. [reports/bottleneck-map/watchlist.md:1-112464]()

### `top-opportunities.md`
A report (`reports/bottleneck-map/top-opportunities.md`) ranking the top 5 investment opportunities identified by the `bottleneck-hunter` skill, based on signal strength, valuation, catalysts, and purity. [reports/bottleneck-map/top-opportunities.md:1-51]()

### `准出/打回` (Pass/Reject)
The verdict system used by `report_audit.py`. "准出" (Pass) means the report meets accuracy standards and can be published. "打回" (Reject) means it contains errors and must be revised. [skills/investment-research.md:234-236]()

## Chinese Financial Jargon

### A股 (A-share)
Shares of mainland China-based companies that trade on Chinese stock exchanges, such as the Shanghai Stock Exchange and the Shenzhen Stock Exchange.

### 港股 (Hong Kong Stock)
Shares of companies listed on the Hong Kong Stock Exchange.

### 科创板 (STAR Market)
The Science and Technology Innovation Board, a stock exchange board in Shanghai, China, designed to support technology and innovation-oriented companies.

### 恒生指数 (Hang Seng Index)
A freefloat-adjusted market-capitalization-weighted stock market index in Hong Kong.

### 沪深300 (CSI 300)
A stock market index that tracks the performance of 300 A-share stocks listed on the Shanghai and Shenzhen stock exchanges.

### 拼多多 (Pinduoduo / PDD)
A major Chinese e-commerce platform, frequently used as an example company in AI Berkshire's reports. [README.md:73]()

### 腾讯 (Tencent)
A Chinese multinational technology and entertainment conglomerate, also frequently used as an example company. [README.md:97]()

### 美团 (Meituan)
A Chinese shopping platform for local consumer services, including food delivery, hotel bookings, and ride-hailing. [README.md:114]()

### 泡泡玛特 (Pop Mart)
A Chinese toy company known for its collectible blind box figures. [README_EN.md:89]()

### 茅台 (Kweichow Moutai)
A prominent Chinese liquor company, often cited as an example of a high-quality business with a strong moat. [README_EN.md:123]()

### 字节跳动 (ByteDance)
A Chinese multinational internet technology company, owner of TikTok. Used as an example for private company research. [CLAUDE.md:49]()

### 东方财富 (Eastmoney)
A major Chinese financial information and trading platform, used as a primary data source for A-shares. [skills/investment-research.md:39-40]()

### 巨潮资讯 (Juchao Information)
A Chinese financial information platform, used as a secondary data source for A-shares. [skills/investment-research.md:39-40]()

### 雪球 (Xueqiu)
A popular Chinese social investing platform, used for market sentiment and news. [skills/earnings-review.md:36-37]()

### 信号扫描 (Signal Scan)
A type of daily report generated by the `bottleneck-hunter` skill, summarizing new signals and status changes for tracked bottlenecks. [reports/bottleneck-map/watchlist.md:3]()

### 五大超级趋势 (Five Super Trends)
The five overarching macro trends that the `bottleneck-hunter` skill focuses on: AI infrastructure, energy transition, defense modernization, semiconductor re-industrialization, and space economy. [skills/bottleneck-hunter.md:30-37]()

### 瓶颈评级 (Bottleneck Rating)
A classification system (S/A/B) used by `bottleneck-hunter` to indicate the severity of a supply chain bottleneck.
*   **S级瓶颈 (S-level bottleneck)**: Single point of failure, highest priority. [skills/bottleneck-hunter.md:128]()
*   **A级瓶颈 (A-level bottleneck)**: Severely restricted. [skills/bottleneck-hunter.md:129]()
*   **B级瓶颈 (B-level bottleneck)**: Under pressure but controllable. [skills/bottleneck-hunter.md:130]()

### 供应链瓶颈总地图 (Supply Chain Bottleneck Master Map)
The `master-map.md` report, providing a comprehensive overview of all tracked supply chain bottlenecks. [reports/bottleneck-map/master-map.md:1-144433]()

### 瓶颈猎手观察名单 (Bottleneck Hunter Watchlist)
The `watchlist.md` report, listing specific companies and materials being actively monitored for bottleneck-related signals. [reports/bottleneck-map/watchlist.md:1-112464]()

### 瓶颈机会排名表 (Bottleneck Opportunity Ranking Table)
A table in `top-opportunities.md` that ranks potential investment opportunities based on various factors like signal strength, valuation, and purity. [reports/bottleneck-map/top-opportunities.md:19-25]()

### 镜子测试 (Mirror Test)
A self-reflection exercise where an investor must clearly articulate their investment thesis in a few sentences. If they cannot, they should not invest. A core anti-bias mechanism. [README.md:67]()
*   **Code Pointers**: `skills/investment-checklist.md` [skills/investment-checklist.md:175-186]()

### 信息丰富度评级 (Information Richness Rating)
A classification (A/B/C) of a company's information availability, used to adjust AI research strategies and acknowledge potential biases. [skills/investment-research.md:13-20]()
*   **Code Pointers**: `skills/investment-research.md` [skills/investment-research.md:13-20](), `skills/investment-team.md` [skills/investment-team.md:23-29]()

### 去劣指标压力测试 (Eliminating Bad Metrics Stress Test)
A quality screening methodology mentioned in the TOC for `stock_screener.py`, focusing on filtering out companies with undesirable financial characteristics.

### 召回池 (Recall Pool)
A list of stocks that meet certain initial screening criteria and are candidates for further research. Used for A-share and STAR Market screening.

## Diagrams

### AI Berkshire System Overview
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_USER["User Prompt (e.g., /investment-team 腾讯)"]
    end

    subgraph "Claude Code Environment"
        CC_SKILL_INVOCATION[("Skill Invocation: skills/investment-team.md")]
        CC_AGENT_ORCHESTRATION(Agent Orchestration)
        CC_TASK_MANAGEMENT(Task Management)
        CC_MESSAGE_BUS(Message Bus)
    end

    subgraph "Code Entity Space"
        direction LR
        subgraph "Skills (skills/)"
            SK_INV_TEAM["skills/investment-team.md"]
            SK_INV_RESEARCH["skills/investment-research.md"]
            SK_BOTTLENECK["skills/bottleneck-hunter.md"]
            SK_EARNINGS["skills/earnings-review.md"]
            SK_CHECKLIST["skills/investment-checklist.md"]
            SK_PRIVATE_CO["skills/private-company-research.md"]
        end

        subgraph "Tools (tools/)"
            TL_FIN_RIGOR["tools/financial_rigor.py"]
            TL_REPORT_AUDIT["tools/report_audit.py"]
            TL_DATA_ACQ["tools/stock_screener.py, tools/xueqiu_scraper.py, etc."]
        end

        subgraph "Reports (reports/)"
            RP_COMPANY_DIR["reports/{Company Name}/"]
            RP_BOTTLENECK_MAP["reports/bottleneck-map/master-map.md"]
            RP_WATCHLIST["reports/bottleneck-map/watchlist.md"]
            RP_TOP_OPPS["reports/bottleneck-map/top-opportunities.md"]
            RP_FINAL_REPORT["reports/{Company Name}/最终报告.md"]
        end

        subgraph "Data (data/)"
            DT_WATCHLIST["data/watchlist.json"]
            DT_FUNDAMENTALS["data/fundamentals.json"]
            DT_MORNINGSTAR["data/morningstar_fair_value_20260519.csv"]
        end
    end

    NL_USER --> CC_SKILL_INVOCATION
    CC_SKILL_INVOCATION --> SK_INV_TEAM
    SK_INV_TEAM -- "Creates Tasks for Agents" --> CC_AGENT_ORCHESTRATION
    CC_AGENT_ORCHESTRATION -- "Parallel Execution" --> SK_INV_TEAM
    CC_AGENT_ORCHESTRATION -- "Parallel Execution" --> SK_INV_RESEARCH
    CC_AGENT_ORCHESTRATION -- "Parallel Execution" --> SK_BOTTLENECK
    CC_AGENT_ORCHESTRATION -- "Parallel Execution" --> SK_EARNINGS
    CC_AGENT_ORCHESTRATION -- "Parallel Execution" --> SK_CHECKLIST
    CC_AGENT_ORCHESTRATION -- "Parallel Execution" --> SK_PRIVATE_CO

    SK_INV_TEAM -- "Calls for financial rigor" --> TL_FIN_RIGOR
    SK_INV_RESEARCH -- "Calls for financial rigor" --> TL_FIN_RIGOR
    SK_EARNINGS -- "Calls for financial rigor" --> TL_FIN_RIGOR
    SK_CHECKLIST -- "Calls for financial rigor" --> TL_FIN_RIGOR
    SK_BOTTLENECK -- "Data Acquisition" --> TL_DATA_ACQ

    TL_FIN_RIGOR -- "Uses" --> DT_FUNDAMENTALS
    TL_DATA_ACQ -- "Populates" --> DT_FUNDAMENTALS
    TL_DATA_ACQ -- "Uses" --> DT_WATCHLIST
    TL_DATA_ACQ -- "Uses" --> DT_MORNINGSTAR

    CC_AGENT_ORCHESTRATION -- "Sends messages to Team Lead" --> CC_MESSAGE_BUS
    CC_MESSAGE_BUS -- "Team Lead synthesizes" --> RP_FINAL_REPORT
    SK_BOTTLENECK -- "Generates" --> RP_BOTTLENECK_MAP
    SK_BOTTLENECK -- "Generates" --> RP_WATCHLIST
    SK_BOTTLENECK -- "Generates" --> RP_TOP_OPPS
    SK_INV_RESEARCH -- "Generates" --> RP_COMPANY_DIR
    SK_EARNINGS -- "Generates" --> RP_COMPANY_DIR

    RP_FINAL_REPORT -- "Audited by" --> TL_REPORT_AUDIT
    RP_BOTTLENECK_MAP -- "Audited by" --> TL_REPORT_AUDIT
    RP_WATCHLIST -- "Audited by" --> TL_REPORT_AUDIT
    RP_TOP_OPPS -- "Audited by" --> TL_REPORT_AUDIT
    RP_COMPANY_DIR -- "Audited by" --> TL_REPORT_AUDIT

    TL_REPORT_AUDIT -- "Verdict (准出/打回)" --> CC_SKILL_INVOCATION
```
Sources: [README.md:154-161](), [CLAUDE.md:10-15](), [skills/investment-team.md:1-213](), [skills/investment-research.md:1-210](), [skills/bottleneck-hunter.md:1-341](), [skills/earnings-review.md:1-219](), [skills/investment-checklist.md:1-240](), [skills/private-company-research.md:1-307](), [tools/financial_rigor.py:1-1000](), [reports/bottleneck-map/master-map.md:1-144433](), [reports/bottleneck-map/watchlist.md:1-112464](), [reports/bottleneck-map/top-opportunities.md:1-51]()

### Financial Rigor Tool Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_ANALYST["Analyst identifies data points for verification"]
    end

    subgraph "Code Entity Space"
        SK_ANY_SKILL["Any Skill (e.g., investment-research, earnings-review)"]
        TL_FIN_RIGOR["tools/financial_rigor.py"]
        TL_FIN_RIGOR_VERIFY_MC["verify-market-cap"]
        TL_FIN_RIGOR_CROSS_VAL["cross-validate"]
        TL_FIN_RIGOR_VERIFY_VAL["verify-valuation"]
        TL_FIN_RIGOR_THREE_SCENARIO["three-scenario"]
        DT_FIN_DATA["Financial Data Sources (e.g., Company Filings, Yahoo Finance, Macrotrends)"]
        RP_REPORT_SECTION["Report Section: '关键数据交叉验证记录'"]
    end

    NL_ANALYST --> SK_ANY_SKILL
    SK_ANY_SKILL -- "Invokes Bash command" --> TL_FIN_RIGOR_VERIFY_MC
    SK_ANY_SKILL -- "Invokes Bash command" --> TL_FIN_RIGOR_CROSS_VAL
    SK_ANY_SKILL -- "Invokes Bash command" --> TL_FIN_RIGOR_VERIFY_VAL
    SK_ANY_SKILL -- "Invokes Bash command" --> TL_FIN_RIGOR_THREE_SCENARIO

    TL_FIN_RIGOR_VERIFY_MC -- "Compares" --> DT_FIN_DATA
    TL_FIN_RIGOR_CROSS_VAL -- "Compares" --> DT_FIN_DATA
    TL_FIN_RIGOR_VERIFY_VAL -- "Calculates & Compares" --> DT_FIN_DATA
    TL_FIN_RIGOR_THREE_SCENARIO -- "Calculates" --> DT_FIN_DATA

    TL_FIN_RIGOR_VERIFY_MC -- "Outputs result" --> RP_REPORT_SECTION
    TL_FIN_RIGOR_CROSS_VAL -- "Outputs result" --> RP_REPORT_SECTION
    TL_FIN_RIGOR_VERIFY_VAL -- "Outputs result" --> RP_REPORT_SECTION
    TL_FIN_RIGOR_THREE_SCENARIO -- "Outputs result" --> RP_REPORT_SECTION

    RP_REPORT_SECTION -- "Embedded in final report" --> SK_ANY_SKILL
```
Sources: [tools/financial_rigor.py:1-1000](), [skills/investment-research.md:55-92](), [skills/investment-team.md:64-69](), [skills/earnings-review.md:78-92](), [skills/investment-checklist.md:70-74]()