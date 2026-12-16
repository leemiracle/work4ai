# Page: Overview

# 1. Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



The `day-trader-skill` plugin is a suite of 11 Claude Code skills designed to form a complete, end-to-end day-trading pipeline [.claude-plugin/plugin.json:1-22, README.md:1-15]. It operates entirely on free, public data sources—such as Yahoo Finance charts, Nasdaq Trader symbol lists, SEC EDGAR filings, and House Clerk disclosures—using pure standard-library Python without requiring external package installations or proprietary API keys [README.md:5-7, 125-126]. 

By coordinating a sequence of specialized tools, the pipeline takes a trader from initial market discovery and news context analysis down to precise entry/exit timing, risk rule enforcement, and human-supervised order execution via the Alpaca Model Context Protocol (MCP) server [README.md:9-17, 60-75].

Sources: [.claude-plugin/plugin.json:1-22](), [README.md:1-126]()

---

## Pipeline & System Architecture

The pipeline follows a sequential, file-backed state architecture. Each skill in the lifecycle reads and writes structured JSON artifacts within a local `trader/` directory, allowing individual components to be run independently or as an integrated workflow [README.md:76-85].

### Diagram: Day-Trading Pipeline Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language & Command Space"
        A["/trader-scanner"] --> B["/trader-news"]
        B --> C["/trader-entry"]
        C --> D["/trader-exit"]
        D --> E["/trader-timemachine"]
        E --> F["/trader-budget"]
        F --> G["/trader-risk"]
        G --> H["/trader-broker"]
    end

    subgraph "Code Entity Space (Python Modules)"
        A --> A1["trader-scanner/scan.py"]
        B --> B1["trader-news/news.py"]
        C --> C1["trader-entry/entry.py"]
        D --> D1["trader-exit/exit.py"]
        E --> E1["trader-timemachine/timemachine.py"]
        F --> F1["trader-budget/size.py"]
        G --> G1["trader-risk/check.py"]
        H --> H1["trader-broker/ticket.py"]
    end
```
*Figure 1: Mapping Claude Code conversational commands to their underlying standalone Python entry points in the codebase.*

Sources: [README.md:60-85]()

---

### Diagram: Artifact State Flow Across Pipeline Stages
```mermaid
graph LR
    U["universe.json"] --> S["trader-scanner/scan.py"]
    S --> N["trader-news/news.py"]
    N --> E["trader-entry/entry.py"]
    E --> X["trader-exit/exit.py"]
    X --> P["trader/plan.json"]
    P --> T["trader-timemachine/timemachine.py"]
    P --> B["trader-budget/size.py"]
    B --> O["trader/orders.json"]
    O --> R["trader-risk/check.py"]
    R --> Broker["Alpaca MCP Server"]
```
*Figure 2: Data flow and intermediate state persistence via local JSON files within the `trader/` workspace.*

Sources: [README.md:76-121]()

---

## Child Pages

For more granular technical details regarding packaging, distribution, and internal skill structures, please refer to the following child pages:

* **[Installation & Plugin Manifests](#1.1)** — Covers plugin packaging and distribution via `.claude-plugin/plugin.json` and marketplace configurations, versioning schemes, and MIT licensing terms [.claude-plugin/plugin.json:1-22, LICENSE:1-22].
* **[Skill Anatomy & Conventions](#1.2)** — Details the uniform directory layout of each `trader-*` component, including `SKILL.md` frontmatter definitions, standalone stdlib Python scripts, and example configuration fixtures [README.md:50-58].

Sources: [.claude-plugin/plugin.json:1-22](), [LICENSE:1-21](), [README.md:50-58]()

---

# Page: Installation & Plugin Manifests

# Installation & Plugin Manifests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [LICENSE](LICENSE)

</details>



## Purpose & Scope

This page details the packaging, distribution manifests, metadata configuration, versioning policy, and licensing model for the `day-trader-skill` repository. It explains how Claude Code discovers, loads, and structures the eleven day-trading skills through `.claude-plugin/plugin.json` and integrates with the Anthropic plugin marketplace via `.claude-plugin/marketplace.json`.

Sources: [.claude-plugin/plugin.json:1-22](), [.claude-plugin/marketplace.json:1-18]()

---

## 1. Plugin Manifest Specification (`plugin.json`)

The core configuration file for the plugin is located at `.claude-plugin/plugin.json` [.claude-plugin/plugin.json:1-22](). This manifest defines the plugin identity, author information, release version, repository links, licensing terms, search keywords, and the root skill directory.

The manifest contains the following key-value pairs:
* `name`: Identifies the plugin as `"day-trader-skill"` [.claude-plugin/plugin.json:2-2]().
* `description`: Summarizes the 11 integrated day-trading skills (chart scanner, news monitor, entry/exit timers, time machine, risk/budget managers, broker executor, alerts, earnings analyst, Pelosi tracker) [.claude-plugin/plugin.json:3-3]().
* `version`: Specifies semantic version `"2.0.0"` [.claude-plugin/plugin.json:4-4]().
* `author`: Points to Jake Schincariol and `https://opusjake.ai` [.claude-plugin/plugin.json:5-8]().
* `license`: Declares the `"MIT"` license model [.claude-plugin/plugin.json:11-11]().
* `skills`: Directs Claude Code to discover skills recursively or at the root level via `"./"` [.claude-plugin/plugin.json:21-21]().

```mermaid
graph TD
    A["ClaudeCodeClient"] -->|Reads| B[".claude-plugin/plugin.json"]
    B -->|Parses| C["PluginMetadata"]
    C -->|RegistersName| D["day-trader-skill"]
    C -->|RegistersVersion| E["2.0.0"]
    C -->|SetsSkillRoot| F["./"]
    F -->|DiscoversSkills| G["11TraderSkills"]

    sub5["Sources: .claude-plugin/plugin.json:1-22"]
    style sub5 fill:none
```
*Figure 1: Plugin Loading and Manifest Ingestion Pipeline*

Sources: [.claude-plugin/plugin.json:1-22]()

---

## 2. Marketplace Distribution Manifest (`marketplace.json`)

Plugin distribution and registry listings are governed by `.claude-plugin/marketplace.json` [.claude-plugin/marketplace.json:1-18](). This file adheres to the Anthropic marketplace schema (`https://anthropic.com/claude-code/marketplace.schema.json`) [.claude-plugin/marketplace.json:2-2]().

The file structure maps marketplace metadata to the installable repository:
* `name` and `description`: High-level catalog descriptions for the marketplace index [.claude-plugin/marketplace.json:3-4]().
* `owner`: Defines plugin ownership under Jake Schincariol with homepage reference [.claude-plugin/marketplace.json:5-8]().
* `plugins`: An array containing plugin entries pointing to local source paths (`"./"`) and category classifications (`"productivity"`) [.claude-plugin/marketplace.json:9-17]().

```mermaid
graph TD
    H["MarketplaceRegistry"] -->|ValidatesAgainst| I["marketplace.schema.json"]
    I -->|AcceptsManifest| J[".claude-plugin/marketplace.json"]
    J -->|MapsOwner| K["JakeSchincariol"]
    J -->|ExposesPluginsArray| L["day-trader-skill Entry"]
    L -->|SourcePath| M["./"]
    L -->|Category| N["productivity"]

    sub6["Sources: .claude-plugin/marketplace.json:1-19"]
    style sub6 fill:none
```
*Figure 2: Marketplace Entity Space and Registry Mapping*

Sources: [.claude-plugin/marketplace.json:1-18]()

---

## 3. Versioning and Licensing

### Versioning Policy
The repository follows semantic versioning (`SemVer`). Version `2.0.0` is explicitly declared in `.claude-plugin/plugin.json` [.claude-plugin/plugin.json:4-4](), indicating a major release featuring the complete 11-skill pipeline architecture, offline test harness, and integration framework.

### Licensing Terms
The project is distributed under the MIT License, allowing unrestricted use, modification, distribution, and sublicensing, provided the copyright notice and permission notice are included in all copies [LICENSE:1-21](). The copyright is held by Jake Schincariol (2026) [LICENSE:3-3]().

Sources: [.claude-plugin/plugin.json:4-4](), [.claude-plugin/plugin.json:11-11](), [LICENSE:1-21]()

---

# Page: Skill Anatomy & Conventions

# Skill Anatomy & Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trader-alerts/alerts.example.json](trader-alerts/alerts.example.json)
- [trader-budget/config.example.json](trader-budget/config.example.json)
- [trader-scanner/SKILL.md](trader-scanner/SKILL.md)

</details>



The day-trading pipeline consists of modular functional units grouped into hyphenated `trader-*` directories. This page details the internal anatomy, structural conventions, execution models, and data contracts shared across all skills in the codebase. Every skill is designed to operate both as an autonomous Claude Code skill invoked via natural language and as a standalone command-line interface (CLI) executed directly via Python 3 without external dependencies.

---

## 1. Folder Layout & Component Archetypes

Each skill resides in its own root-level directory (e.g., `trader-scanner`, `trader-budget`, `trader-alerts`) and follows a strict compositional pattern consisting of three core artifacts:

1. **`SKILL.md`**: Defines the Claude Code skill metadata frontmatter (`name`, `description`, `argument-hint`), natural language triggers, and operational documentation.
2. **Standalone Python CLI**: A single-file or modular Python script (e.g., `scan.py`) implementing the domain logic, using exclusively Python standard library modules (`urllib`, `json`, `pathlib`, `argparse`, `datetime`, etc.).
3. **`*.example.json` / Configuration Fixtures**: Reference configuration schemas or template files (e.g., `config.example.json`, `alerts.example.json`) that define runtime defaults and expected JSON schemas.

```
trader-scanner/
├── SKILL.md            # Claude Code prompt integration & usage manual
├── scan.py             # Standalone Python CLI engine
└── ...
trader-budget/
├── config.example.json # Budget & risk parameters template
└── size.py             # Position sizing & budget CLI
trader-alerts/
├── alerts.example.json # Alert rules template
└── alerts.py           # Price alert monitor CLI
```

Sources: `trader-scanner/SKILL.md:1-44` [trader-scanner/SKILL.md:1-44](), `trader-budget/config.example.json:1-25` [trader-budget/config.example.json:1-25](), `trader-alerts/alerts.example.json:1-9` [trader-alerts/alerts.example.json:1-9]()

---

## 2. SKILL.md Frontmatter & Natural Language Interface

Every skill leverages a `SKILL.md` file featuring a YAML frontmatter block. This block maps user intents and natural language expressions to specific CLI commands. 

The frontmatter specifies three mandatory properties:
- `name`: The exact directory and skill identifier (e.g., `trader-scanner`).
- `description`: A detailed functional summary including data sources, rules, generated artifacts, and explicit phrasing patterns that trigger the skill.
- `argument-hint`: Expected CLI arguments or mode selectors (e.g., `[universe | daily | orb] [--at HH:MM]`).

```yaml
---
name: trader-scanner
description: >-
  Chart Scanner. Scans thousands of charts for setups: opening-range
  breakouts, flags, oversold bounces... Use when the user says "scan the market",
  "find me setups", "what is breaking out", or at the start of a trading day.
argument-hint: "[universe | daily | orb] [--at HH:MM]"
---
```

Sources: `trader-scanner/SKILL.md:1-16` [trader-scanner/SKILL.md:1-16]()

### Natural Language Space to Code Execution Mapping

The following diagram demonstrates how natural language prompts from the user are translated via `SKILL.md` frontmatter descriptions into concrete Python CLI invocations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User: 'scan the market for opening range breakouts'"]
        NL2["User: 'check budget and position limits'"]
        NL3["User: 'set up price alerts for TSLA'"]
    end

    subgraph "Claude Code Skill Matching"
        FM1["trader-scanner/SKILL.md frontmatter"]
        FM2["trader-budget/SKILL.md frontmatter"]
        FM3["trader-alerts/SKILL.md frontmatter"]
    end

    subgraph "Code Entity Space"
        CE1["python3 trader-scanner/scan.py orb"]
        CE2["python3 trader-budget/size.py check"]
        CE3["python3 trader-alerts/alerts.py add"]
    end

    NL1 --> FM1 --> CE1
    NL2 --> FM2 --> CE2
    NL3 --> FM3 --> CE3
```

Sources: `trader-scanner/SKILL.md:1-44` [trader-scanner/SKILL.md:1-44]()

---

## 3. Standalone Python CLI Design & Zero Dependencies

A defining architectural constraint across the codebase is the **complete absence of external Python dependencies**. Skills do not rely on third-party packages such as `pandas`, `requests`, or `numpy`. Instead, they rely entirely on the Python Standard Library.

### Core Design Patterns in CLI Scripts:
- **Environment Resolution**: Scripts resolve execution paths relative to `${CLAUDE_SKILL_DIR}` or search for local working state directories (`trader/`).
- **Standard Library Modules**: Network operations use `urllib.request`, parsing utilizes built-in `json` and `csv`, and date/time manipulation relies on `datetime`.
- **Command-Line Interface**: Built using `argparse`, supporting subcommands, positional parameters, and optional flags (e.g., `--min-price`, `--now`, `--json`, `--offline`).
- **Standardized Exit Codes**:
  - `0`: Successful execution with valid results or matched hits found.
  - `1`: Execution failure, empty results, or unhandled runtime exceptions, accompanied by a single clean error line.

```bash
python3 "${CLAUDE_SKILL_DIR}/scan.py" daily --symbols TSLA,NVDA,AMD
python3 "${CLAUDE_SKILL_DIR}/scan.py" orb --at 10:15 --json
```

Sources: `trader-scanner/SKILL.md:27-43` [trader-scanner/SKILL.md:27-43]()

---

## 4. Configuration & State Artifact Conventions

Skills communicate state exclusively by reading and writing structured JSON or plain-text artifacts inside a local `trader/` directory.

### Configuration (`*.example.json`)
Every skill that requires configurable parameters provides an `*.example.json` file. Users copy or reference these files to configure runtime behavior (e.g., capital limits, risk thresholds, stop-loss rules, brokerage preferences).

```json
{
  "budget": 5000,
  "cash_buffer_pct": 10,
  "max_position_pct": 75,
  "max_order_usd": 4000,
  "min_order_usd": 5,
  "max_loss_per_trade_usd": 50,
  "max_daily_loss_usd": 150,
  "min_reward_risk": 1.0,
  "require_stop": true,
  "broker": "alpaca",
  "paper": true
}
```

Sources: `trader-budget/config.example.json:1-25` [trader-budget/config.example.json:1-25]()

### Alert Rule Schemas
Alert definitions (`alerts.example.json`) illustrate the declarative JSON rule structure evaluated by monitoring engines:

```json
{
  "rules": [
    {"id": "opening-bell", "type": "opening_bell"},
    {"id": "tsla-plan-stop", "symbol": "TSLA", "type": "stop", "price": 358.32, "note": "plan stop", "date": "2026-10-19"},
    {"id": "tsla-flat-by", "symbol": "TSLA", "type": "time", "at": "15:55", "label": "flat by close", "before_close": true, "date": "2026-10-19"}
  ]
}
```

Sources: `trader-alerts/alerts.example.json:1-9` [trader-alerts/alerts.example.json:1-9]()

### Artifact Data Flow

The following sequence diagram illustrates how skill scripts interact with local configuration files and produce pipeline state artifacts within the `trader/` directory.

```mermaid
sequenceDiagram
    participant User as "Claude / User"
    participant Skill as "SKILL.md / CLI"
    participant Config as "trader/config.json"
    participant Output as "trader/ artifact storage"

    User->>Skill: "Execute scan or budget check"
    Skill->>Config: Read parameters (e.g. max_order_usd)
    Config-->>Skill: Return JSON configuration dict
    Skill->>Skill: Execute stdlib Python logic (scan.py / size.py)
    Skill->>Output: Write state artifact (watchlist.json / size.json)
    Output-->>User: Return exit code 0 and summary
```

Sources: `trader-scanner/SKILL.md:30-52` [trader-scanner/SKILL.md:30-52](), `trader-budget/config.example.json:1-25` [trader-budget/config.example.json:1-25]()

---

# Page: Trade Pipeline Architecture

# Trade Pipeline Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the trade pipeline architecture in the `day-trader-skill` plugin. The pipeline coordinates 11 sequential skills, allowing state to flow deterministically through local JSON artifacts housed in the project-local `trader/` directory [README.md:76-85](). 

As a parent architectural overview, this page outlines the pipeline stages from market discovery down to broker execution and ongoing monitoring. Detailed technical specifications, command usage, and internal logic for each stage are documented in their respective child pages:
- Discovery: [Discovery: Scanner & News](#2.1)
- Execution Timing: [Execution Timing: Entry & Exit](#2.2)
- Sizing, Risk & Execution: [Sizing, Risk & Order Execution](#2.3)
- Monitoring: [Monitoring: Price Alerts](#2.4)

---

## Pipeline State Flow Architecture

The day-trading pipeline executes as a deterministic sequence where each tool reads state written by its predecessor and outputs artifacts consumed downstream [README.md:76-79]().

```mermaid
graph TD
    subgraph "Discovery Stage"
        A["trader-scanner/scan.py"] -->|"writes trader/scans.json"| B["trader-news/news.py"]
    end
    subgraph "Timing Stage"
        B -->|"writes trader/news.json"| C["trader-entry/entry.py"]
        C -->|"writes trader/triggers.json"| D["trader-exit planning"]
    end
    subgraph "Sizing & Execution Stage"
        D -->|"writes trader/plan.json"| E["trader-budget/size.py"]
        E -->|"writes trader/orders.json"| F["trader-risk/check.py"]
        F -->|"passes validation"| G["trader-broker/ticket.py"]
    end
    subgraph "Broker"
        G -->|"Alpaca MCP Server"| H["Paper Trading Account"]
    end
```
Sources: `README.md:76-122`, `README.md:128-134`

---

## 2.1 Discovery: Scanner & News

The discovery phase filters approximately 5,900 US stock tickers [README.md:129]() to identify active trading candidates and pairs technical breakouts with foundational catalyst context.

For technical details, see [Discovery: Scanner & News](#2.1).

Sources: `README.md:64-65`, `README.md:129-132`

---

## 2.2 Execution Timing: Entry & Exit

Once candidates are discovered and contextualized, the execution timing stage monitors setup triggers bar-by-bar and pre-computes risk parameters, stop-loss levels, and profit targets before market entry.

For technical details, see [Execution Timing: Entry & Exit](#2.2).

Sources: `README.md:66-67`, `README.md:133-134`

---

## 2.3 Sizing, Risk & Order Execution

This stage allocates capital according to account rules, enforces strict risk parameters, and renders human-approved trade tickets for submission to the Alpaca Model Context Protocol (MCP) server [README.md:69-71]().

For technical details, see [Sizing, Risk & Order Execution](#2.3).

Sources: `README.md:69-71`, `README.md:109-119`

---

## 2.4 Monitoring: Price Alerts

While positions are open, the alerting component continuously monitors price action against predefined stops, targets, and end-of-day flattening rules [README.md:72]().

For technical details, see [Monitoring: Price Alerts](#2.4).

Sources: `README.md:72`, `README.md:121`

---

## Data Artifact Mapping in Code Space

State is decoupled across skills entirely via serialized JSON structures inside the local `trader/` directory. The following diagram maps pipeline modules directly to their respective data artifacts in code entity space.

```mermaid
graph LR
    Scan["trader-scanner/scan.py"] -->|Saves| Artifact1["trader/scans.json"]
    News["trader-news/news.py"] -->|Saves| Artifact2["trader/news.json"]
    Entry["trader-entry/entry.py"] -->|Saves| Artifact3["trader/triggers.json"]
    Exit["trader-exit/plan.py"] -->|Saves| Artifact4["trader/plan.json"]
    Budget["trader-budget/size.py"] -->|Saves| Artifact5["trader/orders.json"]
    Risk["trader-risk/check.py"] -->|Reads & Validates| Artifact5
    Broker["trader-broker/ticket.py"] -->|Executes Ticket| MCP["Alpaca MCP"]
```
Sources: `README.md:76-85`, `README.md:128-134`

---

# Page: Discovery: Scanner & News

# Discovery: Scanner & News

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trader-news/news.py](trader-news/news.py)
- [trader-scanner/scan.py](trader-scanner/scan.py)

</details>



## Purpose and Scope

The **Discovery** phase forms the top of the day-trading pipeline, responsible for filtering a massive universe of approximately 5,900 US-listed equities down to a high-probability watchlist, and augmenting those candidates with real-time news, regulatory filings, and price-movement context. 

This parent page provides a high-level architectural overview of candidate generation and catalyst monitoring. For detailed technical specifications, implementation internals, and command-line usage, refer to the child pages:
- [Chart Scanner (trader-scanner)](#2.1.1)
- [News Monitor (trader-news)](#2.1.2)

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace ["Natural Language & Market Universe"]
        Universe["US Ticker Universe (~5,900 Stocks)"]
        Catalysts["SEC Filings & Yahoo RSS Headlines"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ScanPy["trader-scanner/scan.py"]
        UniverseTxt["trader/universe.txt"]
        WatchlistJson["trader/watchlist.json"]
        NewsPy["trader-news/news.py"]
        NewsState["trader/state/news.json"]
    end

    Universe -->|Downloads Nasdaq Lists| ScanPy
    ScanPy -->|Writes Universe| UniverseTxt
    UniverseTxt -->|Scans Daily/ORB| ScanPy
    ScanPy -->|Generates Hits| WatchlistJson
    WatchlistJson -->|Drives Watchlist| NewsPy
    Catalysts -->|Fetches RSS & 8-K| NewsPy
    NewsPy -->|Tracks Seen Items| NewsState

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [trader-scanner/scan.py:4-10](), [trader-news/news.py:32-35]()*

---

## 1. Pipeline Overview: From Universe to Watchlist

The discovery pipeline operates in two sequential stages: **Universe Filtering** followed by **Technical/Catalyst Scanning**. 

1. **Universe Ingestion**: The system downloads official symbol directories from Nasdaq Trader (`nasdaqlisted.txt` and `otherlisted.txt`), cleansing them to isolate common stocks, ordinary shares, and ADRs while filtering out warrants, units, rights, and preferred shares [trader-scanner/scan.py:11-27]().
2. **Setup Scanning**: Using daily close data or intraday 5-minute bars via Yahoo Finance endpoints (`query1.finance.yahoo.com` / `query2.finance.yahoo.com`), the scanner evaluates technical setups such as 20-day breakouts, bull flags, moving-average reclaims, and opening-range breakouts (ORB) [trader-scanner/scan.py:28-52]().
3. **Catalyst Integration**: Once tickers are identified in `trader/watchlist.json`, the news monitor queries Yahoo Finance RSS headlines and SEC EDGAR 8-K Atom feeds to surface material corporate disclosures, executive changes, and earnings results [trader-news/news.py:18-26]().

---

## 2. Chart Scanner (`trader-scanner`)

The `trader-scanner` skill (`scan.py`) handles the mechanical filtering of charts and historical bar data. It operates in three core modes:
- **`universe`**: Downloads and filters raw symbol files into `trader/universe.txt` [trader-scanner/scan.py:4-13]().
- **`daily`**: Performs pre-market scans on 3 months of daily closing prices to detect multi-day patterns like breakout highs, bull flags, and oversold bounces [trader-scanner/scan.py:28-38]().
- **`orb`**: Evaluates intraday 5-minute bars after 9:50 AM ET to capture Opening-Range Breakouts, sorting candidates by volume-weighted momentum [trader-scanner/scan.py:7-51]().

For deep dives into filtering heuristics, offline bundle handling, and output JSON schemas, see [Chart Scanner (trader-scanner)](#2.1.1).

*Sources: [trader-scanner/scan.py:4-69]()*

---

## 3. News Monitor (`trader-news`)

The `trader-news` skill (`news.py`) bridges technical candidates with fundamental catalysts. It dynamically aggregates watchlists from scanner hits (`trader/watchlist.json`), active exit plans (`trader/plan.json`), and current portfolio holdings (`trader/portfolio.json`) [trader-news/news.py:14-16](). 

Key architectural components include:
- **Yahoo RSS Headlines**: Pulls real-time headline feeds per ticker to catch breaking news [trader-news/news.py:19-20]().
- **SEC EDGAR 8-K Feeds**: Maps tickers to CIK numbers using `company_tickers.json` and parses Atom XML feeds for material events (e.g., item `2.02` earnings results, item `5.02` officer changes) [trader-news/news.py:21-25]().
- **Deduplication State**: Persists seen headlines and filings in `trader/state/news.json` over a 30-day window to eliminate duplicate alerts [trader-news/news.py:32-35]().

For detailed configuration of SEC User-Agent requirements, offline testing fixtures, and keyword tagging logic, see [News Monitor (trader-news)](#2.1.2).

*Sources: [trader-news/news.py:1-64]()*

---

# Page: Chart Scanner (trader-scanner)

# Chart Scanner (trader-scanner)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/trader-scanner/spark-5m-live-2026-10-20-1001.json](tests/fixtures/trader-scanner/spark-5m-live-2026-10-20-1001.json)
- [tests/fixtures/trader-scanner/symdir/nasdaqlisted.txt](tests/fixtures/trader-scanner/symdir/nasdaqlisted.txt)
- [trader-scanner/SKILL.md](trader-scanner/SKILL.md)
- [trader-scanner/scan.py](trader-scanner/scan.py)

</details>



## Purpose and Scope

The Chart Scanner (`trader-scanner`) is the foundational discovery module of the day-trading pipeline. Its primary responsibility is to ingest thousands of US-listed ticker symbols from Nasdaq Trader directories, filter them down to tradable common equities and ADRs, and evaluate them against pre-market daily close rules and intraday Opening-Range Breakout (ORB) rules using free Yahoo Finance endpoints (`spark` and `v8`). It eliminates manual chart-flipping by outputting structured JSON watchlists (`trader/watchlist.json`) consumed by downstream execution and news-monitoring skills (`trader-news` and `trader-entry`).

Sources: `trader-scanner/SKILL.md:20-36` [trader-scanner/SKILL.md](), `trader-scanner/scan.py:2-69` [trader-scanner/scan.py]()

---

## Symbol Directory Ingestion (`universe` mode)

The `universe` mode builds the local tradable stock directory by fetching official exchange files (`nasdaqlisted.txt` and `otherlisted.txt`) from Nasdaq Trader (`https://www.nasdaqtrader.com/dynamic/SymDir/`). 

### Filtering Rules
When parsing the raw text files, tickers undergo a multi-step filtration pipeline:
1. **Exclusions**: Test issues, ETFs, and NextShares are immediately discarded [trader-scanner/scan.py:11-14]().
2. **Ticker Format**: Tickers must be plain 1-5 letter symbols, or 1-4 letters plus one class letter after a dot (e.g., `BRK.B`). Preferred shares with `$` (e.g., `ABR$D`) and unit/warrant/right suffixes (`.U`, `.W`, `.R`) are excluded [trader-scanner/scan.py:15-17]().
3. **Keyword Exclusions**: Securities identified in their security name as warrants, SPAC units/rights, notes, ETNs, debentures, percentage coupons, or non-American/Global depositary shares are excluded [trader-scanner/scan.py:18-21]().
4. **Inclusions**: Securities explicitly described as common stock, common shares, ordinary shares, shares of beneficial interest, ADS/ADR, American/Global depositary shares, or partnership/trust units are retained [trader-scanner/scan.py:22-24]().

The resulting parsed symbols are written to `trader/universe.txt` in a `SYMBOL|Name` format [trader-scanner/SKILL.md:49]().

```mermaid
graph TD
    A["nasdaqlisted.txt and otherlisted.txt"] --> B["fetch_symbol_directories()"]
    B --> C["Filter: Drop ETFs, Test Issues, NextShares"]
    C --> D["Filter: Validate Ticker Format 1-5 chars or class dot"]
    D --> E["Filter: Exclude Warrants, SPAC Units, Rights, Notes"]
    E --> F["Filter: Retain Common Stock, ADRs, Ordinary Shares"]
    F --> G["Write trader/universe.txt"]

    sub5["Sources: trader-scanner/scan.py:11-26"]
    style sub5 fill:none,stroke:none
```
Sources: `trader-scanner/SKILL.md:53-76` [trader-scanner/SKILL.md](), `trader-scanner/scan.py:11-27` [trader-scanner/scan.py](), `tests/fixtures/trader-scanner/symdir/nasdaqlisted.txt:1-21` [tests/fixtures/trader-scanner/symdir/nasdaqlisted.txt]()

---

## Daily Scan Mode (`daily` mode)

The `daily` mode executes a pre-market scan of daily closes by querying Yahoo Finance's `spark` endpoint in batches of 20 symbols per request to respect endpoint limitations (`SPARK_MAX = 20`) [trader-scanner/scan.py:28-29, 86]().

### Liquidity & Setups
Liquidity filters check that `regularMarketPrice >= --min-price` (default `5`) and `regularMarketVolume >= --min-volume` (default `1,000,000`) [trader-scanner/scan.py:29-30](). Today's daily bar is excluded until the session closes [trader-scanner/scan.py:38]().

The following setups are evaluated purely on daily closing prices:
* `breakout_20d`: The last close exceeds every close of the preceding 20 sessions [trader-scanner/scan.py:32]().
* `bull_flag`: Up more than 10% over the 10 sessions before the last 5, with the final 5 closes contained within a 5% price range [trader-scanner/scan.py:33-34]().
* `reclaim_ma20`: The previous close was below the 20-day moving average, and the current close is above it [trader-scanner/scan.py:35]().
* `oversold`: Wilder's 14-period RSI is under 30 [trader-scanner/scan.py:36]().
* `oversold_bounce`: RSI 14 was under 30 yesterday and closed higher today [trader-scanner/scan.py:37]().

```mermaid
graph TD
    A["trader/universe.txt"] --> B["scan_daily() batch requests 20 symbols"]
    B --> C["Yahoo Spark Endpoint query1/query2"]
    C --> D["Apply Liquidity Filters: min-price & min-volume"]
    D --> E["Evaluate Daily Setups: breakout_20d, bull_flag, reclaim_ma20, oversold, oversold_bounce"]
    E --> F["Write trader/watchlist.json"]

    sub4["Sources: trader-scanner/scan.py:28-38"]
    style sub4 fill:none,stroke:none
```
Sources: `trader-scanner/SKILL.md:77-101` [trader-scanner/SKILL.md](), `trader-scanner/scan.py:28-39` [trader-scanner/scan.py]()

---

## Opening-Range Breakout Mode (`orb` mode)

The `orb` mode runs during the active trading session (after 9:50 AM ET) to detect Opening-Range Breakouts on 5-minute bars (`BAR_MIN = 5`) [trader-scanner/SKILL.md:33, 102-106](). The opening range duration is defined by `--or-minutes` (default `15` minutes, corresponding to the 9:30, 9:35, and 9:40 5-minute bars) [trader-scanner/scan.py:40-41]().

### Two-Stage Detection Architecture
1. **Stage 1 (Spark Screen)**: Fetches 1-day 5-minute bar spark closes in batches of 20. A symbol advances only if a completed bar *after* the range closed at or above the highest close of the range (a necessary condition to eliminate false positives efficiently) [trader-scanner/scan.py:41-44]().
2. **Stage 2 (V8 Chart Confirmation)**: Fetches full v8 chart objects containing real high and low prices for candidates. Range high is established as the highest high of the range bars. A hit is flagged on the *first* completed bar to close above that range high. To maintain performance, Stage 2 caps verification at `--max-confirm` (default `200`) symbols, prioritizing the most traded candidates (`price * volume so far`) [trader-scanner/scan.py:44-48]().

```mermaid
graph TD
    A["Active Session 5-m Bars"] --> B["Stage 1: scan_orb_stage1() spark batch checks"]
    B --> C{"Completed bar close >= range high close?"}
    C -->|No| D["Discard Symbol"]
    C -->|Yes| E["Candidate Added"]
    E --> F["Sort Candidates by Liquidity: price * volume"]
    F --> G["Stage 2: scan_orb_stage2() v8 chart fetch (max-confirm cap)"]
    G --> H["Check High/Low Realized Breakout"]
    H --> I["Write trader/watchlist.json"]

    sub3["Sources: trader-scanner/scan.py:40-51"]
    style sub3 fill:none,stroke:none
```
Sources: `trader-scanner/SKILL.md:102-128` [trader-scanner/SKILL.md](), `trader-scanner/scan.py:40-52` [trader-scanner/scan.py](), `tests/fixtures/trader-scanner/spark-5m-live-2026-10-20-1001.json:1-50` [tests/fixtures/trader-scanner/spark-5m-live-2026-10-20-1001.json]()

---

## Output Artifacts & Data Flow

The scanner writes structured state files into the local `trader/` directory, acting as the upstream provider for downstream pipeline consumers like `trader-news` and `trader-entry` [trader-scanner/SKILL.md:45-52]().

| Artifact Path | Format | Description | Consumer Skills |
| --- | --- | --- | --- |
| `trader/universe.txt` | Plain Text | One `SYMBOL\|Name` per line representing validated US common equities and ADRs. | `daily`, `orb` modes |
| `trader/watchlist.json` | JSON | Contains `mode`, `as_of`, `universe`, `scanned`, `failed`, and `hits[]` array holding ticker metadata and setup types. | `trader-news`, `trader-entry` |
| `trader/config.json` | JSON | Configuration options such as `no_entries_after` time limits. | `orb` mode |

```mermaid
graph TD
    A["trader-scanner/scan.py"] -->|"writes"| B["trader/universe.txt"]
    A -->|"writes"| C["trader/watchlist.json"]
    B -->|"ingests"| A
    C -->|"reads hits[].symbol"| D["trader-news (News Monitor)"]
    C -->|"reads hits[].symbol"| E["trader-entry (Entry Timer)"]

    sub2["Sources: trader-scanner/SKILL.md:45-52"]
    style sub2 fill:none,stroke:none
```
Sources: `trader-scanner/SKILL.md:45-52` [trader-scanner/SKILL.md](), `trader-scanner/scan.py:4-9` [trader-scanner/scan.py]()

---

## Natural Language to Code Mapping

This mapping bridges natural language user requests to the concrete Python classes and entry-point functions within `trader-scanner`.

```mermaid
graph TD
    NL1["User: 'scan the market / build my universe'"] --> CLI1["python3 scan.py universe"]
    CLI1 --> Code1["fetch_symbol_directories() in trader-scanner/scan.py"]

    NL2["User: 'pre-market scan / daily setups'"] --> CLI2["python3 scan.py daily"]
    CLI2 --> Code2["scan_daily() in trader-scanner/scan.py"]

    NL3["User: 'opening range breakouts / what is breaking out'"] --> CLI3["python3 scan.py orb"]
    CLI3 --> Code3["scan_orb_stage1() & scan_orb_stage2() in trader-scanner/scan.py"]

    sub1["Sources: trader-scanner/SKILL.md:11-15, 30-35"]
    style sub1 fill:none,stroke:none
```
Sources: `trader-scanner/SKILL.md:11-15, 30-35` [trader-scanner/SKILL.md](), `trader-scanner/scan.py:4-9` [trader-scanner/scan.py]()

---

# Page: News Monitor (trader-news)

# News Monitor (trader-news)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/trader-news/company_tickers.json](tests/fixtures/trader-news/company_tickers.json)
- [tests/fixtures/trader-news/sec-8-K-0000320193.xml](tests/fixtures/trader-news/sec-8-K-0000320193.xml)
- [trader-news/SKILL.md](trader-news/SKILL.md)
- [trader-news/news.py](trader-news/news.py)

</details>



## Purpose and Scope

The `trader-news` skill (`trader-news/SKILL.md` [trader-news/SKILL.md:1-14]()) acts as a catalyst and news monitor within the day-trading pipeline. Before a technical setup on a chart is traded, `trader-news` gathers intelligence from two primary external feeds for every active stock: Yahoo Finance headline RSS feeds and SEC EDGAR 8-K filing Atom feeds (`trader-news/news.py` [trader-news/news.py:18-26]()). 

Its core responsibilities include:
- Parsing Yahoo Finance RSS headlines per ticker (`trader-news/news.py` [trader-news/news.py:19-20]()).
- Mapping ticker symbols to SEC CIK numbers using `company_tickers.json` to query EDGAR 8-K filings (`trader-news/news.py` [trader-news/news.py:21-23]()).
- Monitoring price-move contexts against yesterday's close using Yahoo Finance chart endpoints (`trader-news/news.py` [trader-news/news.py:28-30]()).
- Tracking historical views using local state storage (`trader/state/news.json`) to prevent duplicate alerts over a 30-day window (`trader-news/news.py` [trader-news/news.py:32-33]()).

Sources: `trader-news/SKILL.md` [trader-news/SKILL.md:1-14](), `trader-news/news.py` [trader-news/news.py:1-40]()

---

## Data Ingestion & External Feeds

The `news.py` script operates entirely on Python's standard library (`trader-news/news.py` [trader-news/news.py:2]()), executing HTTP requests to three distinct endpoints per ticker:

1. **Yahoo Finance Headline RSS**:
   `https://feeds.finance.yahoo.com/rss/2.0/headline?s=<TICKER>&region=US&lang=en-US` (`trader-news/news.py` [trader-news/news.py:19-20]())
2. **SEC EDGAR Atom Feed**:
   `https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=<CIK>&type=8-K&count=10&output=atom` (`trader-news/news.py` [trader-news/news.py:21-23]())
3. **Yahoo Finance Chart Endpoint** (for price movement calculations):
   `https://query2.finance.yahoo.com/v8/finance/chart/<TICKER>?range=1d&interval=5m` (`trader-news/news.py` [trader-news/news.py:28-30]())

SEC EDGAR requests require a compliant `User-Agent` containing a valid email address (configured via `sec_user_agent` in `trader/config.json` or the `SEC_USER_AGENT` environment variable). If missing, SEC EDGAR fetching is safely bypassed while Yahoo RSS headlines continue to function (`trader-news/news.py` [trader-news/news.py:24-26]()).

Sources: `trader-news/news.py` [trader-news/news.py:18-40]()

---

## Ticker-to-CIK Mapping and SEC 8-K Processing

To query SEC filings, tickers must be mapped to their corresponding Central Index Key (CIK). The system references SEC's official mapping file (`tests/fixtures/trader-news/company_tickers.json` [tests/fixtures/trader-news/company_tickers.json:1-37]()), linking identifiers like `AAPL` to CIK `320193`.

```json
{
  "1": {
    "cik_str": 320193,
    "ticker": "AAPL",
    "title": "Apple Inc."
  }
}
```
*Sources: `tests/fixtures/trader-news/company_tickers.json` [tests/fixtures/trader-news/company_tickers.json:1-10]()ing*

SEC Atom feeds (`tests/fixtures/trader-news/sec-8-K-0000320193.xml` [tests/fixtures/trader-news/sec-8-K-0000320193.xml:1-117]()) contain `<entry>` nodes detailing 8-K submissions. Important 8-K items are flagged with `!` in the output according to predefined category codes (`trader-news/news.py` [trader-news/news.py:65-76]()):

| 8-K Item | Description | Important (`!`) Flag |
| --- | --- | --- |
| `1.03` | Bankruptcy or Receivership | Yes (`trader-news/news.py` [trader-news/news.py:66]()) |
| `1.05` | Cybersecurity Incident | Yes (`trader-news/news.py` [trader-news/news.py:67]()) |
| `2.02` | Results of Operations and Financial Condition (Earnings) | Yes (`trader-news/news.py` [trader-news/news.py:68]()) |
| `5.02` | Departure/Election of Directors or Officers | Yes (`trader-news/news.py` [trader-news/news.py:72]()) |

Sources: `tests/fixtures/trader-news/company_tickers.json` [tests/fixtures/trader-news/company_tickers.json:1-37](), `tests/fixtures/trader-news/sec-8-K-0000320193.xml` [tests/fixtures/trader-news/sec-8-K-0000320193.xml:48-92](), `trader-news/news.py` [trader-news/news.py:65-76]()

---

## Price Movement Context & Tagging Engine

The monitor calculates intraday price variation relative to yesterday's close (`trader-news/news.py` [trader-news/news.py:28-30]()). Stocks exhibiting a price move equal to or exceeding `MOVE_PCT` (default `3.0%`) are explicitly marked as `MOVING` (`trader-news/news.py` [trader-news/news.py:63]()):

```python
MOVE_PCT = 3.0  # a stock this far from yesterday's close is flagged as moving
```
*Sources: `trader-news/news.py` [trader-news/news.py:63-63]()*

Headlines are scanned using regular expression keyword tuples to assign semantic tags (`trader-news/news.py` [trader-news/news.py:77-88]()):
- `earnings`: `\bearnings\b|\bresults\b|\bEPS\b|\bguidance\b|\bforecast\b`
- `analyst`: `\bupgrade[sd]?\b|\bdowngrade[sd]?\b|price target|\boutperform\b`
- `legal`: `\blawsuit\b|\bsued\b|\bprobe\b|\binvestigation\b`
- `halt`: `\bhalt(?:s|ed)?\b|\btrading (?:pause|suspen)`

Sources: `trader-news/news.py` [trader-news/news.py:63-88]()

---

## State Management and CLI Interface

The script `trader-news/news.py` reads watchlists dynamically from three pipeline files if explicit `--tickers` arguments are omitted (`trader-news/news.py` [trader-news/news.py:14-16]()):
- `trader/watchlist.json` (produced by `trader-scanner`)
- `trader/plan.json` (produced by `trader-exit`)
- `trader/portfolio.json` (updated by `trader-broker`)

Seen items are tracked in `trader/state/news.json` with a retention window of `KEEP_DAYS = 30` (`trader-news/news.py` [trader-news/news.py:32-33](), [trader-news/news.py:62]()).

CLI Options:
```bash
python3 "${CLAUDE_SKILL_DIR}/news.py"                         # watchlist + plan + portfolio
python3 "${CLAUDE_SKILL_DIR}/news.py" --tickers TSLA NVDA --hours 12
python3 "${CLAUDE_SKILL_DIR}/news.py" --no-sec --json
```
*Sources: `trader-news/SKILL.md` [trader-news/SKILL.md:26-30](), `trader-news/news.py` [trader-news/news.py:8-16]()*

Sources: `trader-news/SKILL.md` [trader-news/SKILL.md:24-43](), `trader-news/news.py` [trader-news/news.py:1-40]()

---

## Architecture and Data Flow Diagrams

### Diagram 1: Natural Language Space to Code Entity Space (News Pipeline)

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["User asks: 'Any news on TSLA?' or 'Why is this moving?'"] --> B["Claude invokes /trader-news skill"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> C["CLI Entrypoint: trader-news/news.py"]
        C --> D["Watchlist Resolver: watch_from_files()"]
        D --> E["Feed Fetcher: Yahoo RSS & SEC Atom XML"]
        E --> F["CIK Matcher: tests/fixtures/trader-news/company_tickers.json"]
        E --> G["Price Move Checker: Yahoo Chart Endpoint"]
        F & G --> H["Keyword Tagger & Important 8-K Filter: IMPORTANT_ITEMS"]
        H --> I["State Persister: trader/state/news.json"]
    end

    NaturalLanguageSpace --> CodeEntitySpace
```
*Sources: `trader-news/SKILL.md` [trader-news/SKILL.md:1-14](), `trader-news/news.py` [trader-news/news.py:120-157]()*, `tests/fixtures/trader-news/company_tickers.json` [tests/fixtures/trader-news/company_tickers.json:1-37]()

### Diagram 2: Execution Sequence & Data Artifact Flow

```mermaid
sequenceDiagram
    autonumber
    participant User as "User / Claude"
    participant Script as "news.py"
    participant Artifacts as "trader/watchlist.json"
    participant SEC as "SEC EDGAR / Yahoo RSS"
    participant State as "trader/state/news.json"

    User->>Script: "python3 news.py"
    Script->>Artifacts: "Load watchlist, plan, and portfolio"
    Artifacts-->>Script: "Return ticker symbols (e.g. TSLA, AAPL)"
    
    loop For each ticker
        Script->>SEC: "Fetch Yahoo RSS & SEC 8-K Atom feed"
        SEC-->>Script: "Return XML feed entries"
        Script->>SEC: "Query Yahoo chart endpoint for price delta"
        SEC-->>Script: "Return intraday prices vs close"
    end

    Script->>State: "Check seen items (30-day window)"
    State-->>Script: "Filter out previously displayed items"
    Script->>User: "Output new headlines, MOVING flags, & 8-K alerts"
    Script->>State: "Update seen items state file"
```
*Sources: `trader-news/SKILL.md` [trader-news/SKILL.md:62-75](), `trader-news/news.py` [trader-news/news.py:18-40]()*, `tests/fixtures/trader-news/sec-8-K-0000320193.xml` [tests/fixtures/trader-news/sec-8-K-0000320193.xml:1-117]()

---

# Page: Execution Timing: Entry & Exit

# Execution Timing: Entry & Exit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trader-entry/entry.py](trader-entry/entry.py)
- [trader-exit/exit.py](trader-exit/exit.py)

</details>



## Purpose and Scope
This page covers section 2.2 of the day-trading pipeline: **Execution Timing: Entry & Exit**. The purpose of this stage is to transition from candidate discovery (scanner and news) to concrete trade execution parameters by evaluating real-time triggers and formulating pre-entry risk management plans. 

This is a parent page providing a high-level architectural overview. Detailed technical specifications, command-line arguments, and bar-by-bar evaluation logic are documented in the child pages:
- For entry condition checks and bar-by-bar watch loops, see [Entry Timer (trader-entry)](#2.2.1).
- For stop placement, target calculation, R multiples, and bracket structures, see [Exit Planner (trader-exit)](#2.2.2).

---

## Pipeline Context & Flow
The execution timing phase takes candidate assets identified by the scanner and news monitors and applies deterministic timing and risk boundaries before any capital allocation occurs. 

```mermaid
graph TD
    A["Scanner/News Output"] --> B["trader-entry (entry.py)"]
    B -->|"trader/entry.json"| C["trader-exit (exit.py)"]
    C -->|"trader/plan.json"| D["trader-budget (size.py)"]

    subgraph "Execution Timing Stage"
    B
    C
    end
```
*Figure 1: Flow of artifacts between Entry Timer and Exit Planner.*

Sources: `trader-entry/entry.py:1-51` [trader-entry/entry.py:1-51](), `trader-exit/exit.py:1-39` [trader-exit/exit.py:1-39]()

---

## Entry Timer (`trader-entry`)
The Entry Timer skill (`trader-entry`) watches a setup bar by bar using Yahoo Finance free chart data, determining the precise moment to enter a long position [trader-entry/entry.py:1-51](). It supports opening-range breakouts (`orb`) and absolute price thresholds (`level`), filtering triggers using volume multipliers and market hour guardrails (`no_entries_before`, `no_entries_after`) [trader-entry/entry.py:12-35]().

The core entry logic never places actual orders; instead, it evaluates completed candles and writes out standardized trigger confirmation state to local disk.

For complete documentation on check commands, watch loops, setup types, and offline replay modes, see [Entry Timer (trader-entry)](#2.2.1).

Sources: `trader-entry/entry.py:1-51` [trader-entry/entry.py:1-51]()

---

## Exit Planner (`trader-exit`)
The Exit Planner skill (`trader-exit`) establishes stop-loss and profit-target parameters *before* a trade is entered [trader-exit/exit.py:1-39](). Operating exclusively on the long side for v2 plans, it calculates risk profiles using opening-range midpoints, fixed percentages, or Average True Range (`atr`) metrics [trader-exit/exit.py:13-20]().

Targets are calculated as R multiples (e.g., `2R`) derived from the distance between the entry price and the stop level [trader-exit/exit.py:23-25](). The resulting parameters are serialized into local operational artifacts to guide downstream position sizing and risk verification.

For complete documentation on stop types, risk validation rules, and configuration defaults, see [Exit Planner (trader-exit)](#2.2.2).

Sources: `trader-exit/exit.py:1-39` [trader-exit/exit.py:1-39]()

---

## Component Architecture Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Entry["Opening Range Breakout & Level Triggers"]
        NL_Exit["Stop-Loss & R-Multiple Targets"]
    end

    subgraph "Code Entity Space"
        CE_Entry["trader-entry/entry.py"]
        CE_Exit["trader-exit/exit.py"]
        CE_Config["trader/config.json"]
        CE_Artifacts["trader/entry.json & trader/plan.json"]
    end

    NL_Entry --> CE_Entry
    NL_Exit --> CE_Exit
    CE_Entry --> CE_Artifacts
    CE_Exit --> CE_Artifacts
    CE_Config --> CE_Entry
    CE_Config --> CE_Exit
```
*Figure 2: Mapping natural language concepts of trade timing and planning to underlying code files and configuration entities.*

Sources: `trader-entry/entry.py:1-51` [trader-entry/entry.py:1-51](), `trader-exit/exit.py:1-39` [trader-exit/exit.py:1-39]()

---

# Page: Entry Timer (trader-entry)

# Entry Timer (trader-entry)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/trader-entry/TSLA-2026-10-19-5m.json](tests/fixtures/trader-entry/TSLA-2026-10-19-5m.json)
- [trader-entry/SKILL.md](trader-entry/SKILL.md)
- [trader-entry/entry.py](trader-entry/entry.py)

</details>



## Purpose and Scope

The `trader-entry` skill functions as the execution timing component of the day trading pipeline. It ingests free Yahoo Finance 1-minute or 5-minute bar data (or offline fixtures), computes opening ranges or monitors custom price levels, and evaluates market conditions bar-by-bar to identify breakout triggers [trader-entry/SKILL.md:1-16](), [trader-entry/entry.py:2-48](). 

Key characteristics of `trader-entry`:
- **Long Side Only**: Version 2 plans restrict executions exclusively to the long side [trader-entry/SKILL.md:10](), [trader-entry/entry.py:12]().
- **No Order Execution**: The skill never places orders or interacts with brokers; it produces informational signals and writes `trader/entry.json` for downstream consumption by `/trader-exit` [trader-entry/SKILL.md:10-11](), [trader-entry/entry.py:3]().
- **Closed-Bar Prudence**: Intraday wicks that temporarily breach levels do not trigger signals. Only fully completed bars that close beyond the target level are evaluated [trader-entry/SKILL.md:20-23](), [trader-entry/entry.py:15-16]().

Sources: [trader-entry/SKILL.md:1-16](), [trader-entry/entry.py:2-48]()

---

## Command-Line Interface & Commands

The skill is driven via standalone Python standard library CLI located at `trader-entry/entry.py` [trader-entry/SKILL.md:29-36](), [trader-entry/entry.py:1-3](). It accepts several subcommands and flags:

- `check SYMBOL`: Evaluates the current state of a ticker against a setup (default: opening range breakout using 5-minute bars) [trader-entry/SKILL.md:30](), [trader-entry/entry.py:5]()
- `check SYMBOL --write`: Evaluates the setup and persists output artifacts to `trader/entry.json` [trader-entry/SKILL.md:31](), [trader-entry/entry.py:8]()
- `check SYMBOL --setup level --level PRICE`: Evaluates the first completed bar closing above a specific custom price level [trader-entry/SKILL.md:32](), [trader-entry/entry.py:7]()
- `check SYMBOL --interval 1m --min-volume-x MULTIPLIER`: Configures timeframe granularity and volume filters [trader-entry/SKILL.md:33](), [trader-entry/entry.py:8]()
- `watch SYMBOL --until TIME`: Polls bar data continuously, printing one line per closed bar until a trigger or expiration occurs [trader-entry/SKILL.md:34](), [trader-entry/entry.py:9]()
- `watchlist`: Iterates over symbols cataloged in `trader/watchlist.json` to check for hits [trader-entry/SKILL.md:35](), [trader-entry/entry.py:10]()

Global options include `--or-minutes N` (default `15`), `--json`, `--offline FILE` (for local Yahoo chart JSON/gzip files), and `--now "YYYY-MM-DD HH:MM"` for deterministic time-travel and backtesting [trader-entry/SKILL.md:38-42](), [trader-entry/entry.py:6-47]().

Sources: [trader-entry/SKILL.md:29-42](), [trader-entry/entry.py:5-51]()

---

## Setup Types & Bar-by-Bar Trigger Logic

The skill recognizes two primary setup configurations and enforces strict chronological and price constraints before declaring a trigger:

1. **Opening Range Breakout (`orb`)**: Computes the high and low of the initial opening window (default: first 15 minutes of the session, such as 9:30, 9:35, and 9:40 5-minute bars) [trader-entry/SKILL.md:55-57](), [trader-entry/entry.py:12-16](). The active threshold is the range high [trader-entry/SKILL.md:57]().
2. **Custom Level (`level`)**: Compares bar closes against an explicitly provided price point (e.g., a 20-day high sourced from `/trader-scanner`) [trader-entry/SKILL.md:58](), [trader-entry/entry.py:17-18]().

### Trigger Evaluation Rules
- **Closed-Bar Requirement**: A bar is finalized only when the session clock passes its start timestamp plus its interval (e.g., 5 minutes) and Yahoo data availability has settled [trader-entry/SKILL.md:64-66](), [trader-entry/entry.py:23-26]().
- **Close Condition**: The trigger requires a bar `close` strictly greater than the target level (`range high` or `--level`). Wicks exceeding the level or exact equality do not qualify [trader-entry/SKILL.md:59-61](), [trader-entry/entry.py:15-16]().
- **Volume Validation**: Optional constraints via `--min-volume-x X` require the trigger bar's volume to equal or exceed $X$ times the average volume of the opening range bars [trader-entry/SKILL.md:67-69](), [trader-entry/entry.py:19-21]().
- **Time Windows**: Entries are restricted between configured bounds (default: no entries before `09:45` or after `15:30` Eastern Time, adjusting dynamically on early-close days) [trader-entry/SKILL.md:70-71](), [trader-entry/entry.py:28-34]().

Sources: [trader-entry/SKILL.md:53-75](), [trader-entry/entry.py:12-34]()

---

## Code Implementation & Data Flow

The script `trader-entry/entry.py` provides modular helper functions for time calculations, API fallback handling, and output generation.

```mermaid
graph TD
    A["CLI Entry Point (entry.py)"] --> B["Time Parsing & NYSE Calendar (parse_now / eastern_offset)"]
    A --> C["Data Ingestion (Yahoo API / --offline)"]
    C --> D["Bar Validation & Grid Alignment (INTERVALS)"]
    D --> E["Setup Evaluation (orb / level / volume)"]
    E --> F{"Trigger Met?"}
    F -->|Yes| G["Write trader/entry.json & Exit 0"]
    F -->|No| H["Output Status: Waiting / Expired / No-Data"]

    sub5["Sources: trader-entry/entry.py"]
```
Sources: [trader-entry/entry.py:53-169]()

### Key Classes and Functions
- `EntryError`: Custom exception class used across evaluation routines to raise validation or data errors [trader-entry/entry.py:107-108]().
- `eastern_offset(utc)` and `to_eastern(utc)`: Handle Eastern Time conversions accounting for US daylight saving rules (second Sunday in November / first Sunday in March transitions) [trader-entry/SKILL.md:38](), [trader-entry/entry.py:113-140]().
- `parse_now(text)`: Converts human-readable time strings or ISO timestamps into naive UTC datetimes for simulation [trader-entry/entry.py:159-169]().

```mermaid
graph TD
    subgraph Natural Language Space
        NL1["Opening Range Breakout"]
        NL2["Custom Level Check"]
        NL3["Save Entry Artifact"]
    end

    subgraph Code Entity Space
        CE1["entry.py: check() / setup == 'orb'"]
        CE2["entry.py: check() / setup == 'level'"]
        CE3["entry.py: write_entry_json() / trader/entry.json"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE3

    sub6["Sources: trader-entry/SKILL.md, trader-entry/entry.py"]
```
Sources: [trader-entry/SKILL.md:1-137](), [trader-entry/entry.py:1-169]()

---

# Page: Exit Planner (trader-exit)

# Exit Planner (trader-exit)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/trader-budget/plan-tsla.json](tests/fixtures/trader-budget/plan-tsla.json)
- [trader-exit/SKILL.md](trader-exit/SKILL.md)
- [trader-exit/exit.py](trader-exit/exit.py)

</details>



## Purpose and Scope

The `trader-exit` skill functions as the Exit Planner stage within the execution timing pipeline of the `day-trader-skill` architecture [trader-exit/SKILL.md:4-10](). Its primary objective is to calculate and establish predefined trade stops, targets, risk multiples ($R$), and bracket structures before trade entry [trader-exit/SKILL.md:20-23](). By defining these parameters in advance, it prevents emotional decision-making during fast market movements [trader-exit/SKILL.md:22-25](). It reads execution triggers, computes risk-reward boundaries, and persists a deterministic trading plan to `trader/plan.json` for downstream consumption by the Time Machine (`trader-timemachine`), Budget Manager (`trader-budget`), and Price Alerts (`trader-alerts`) [trader-exit/SKILL.md:10-14, 48]().

Sources: [trader-exit/SKILL.md:1-132](), [trader-exit/exit.py:1-40]()

---

## Pipeline Data Flow and Artifact Exchange

The Exit Planner sits directly downstream of the Entry Timer (`trader-entry`) and upstream of capital allocation and risk management modules [trader-exit/SKILL.md:10-14](). It ingests local state files and external chart feeds, validates trade constraints, and outputs a canonical execution plan.

```mermaid
graph TD
    A["trader/entry.json"] -->| "reads entry price, bar, ORB" | C["ExitPlanner (exit.py)"]
    B["trader/config.json"] -->| "reads flat_by & min_reward_risk" | C
    D["YahooChartAPI"] -->| "session bars for atr:K stop" | C
    C -->| "writes validated plan" | E["trader/plan.json"]
    E -->| "consumed by" | F["trader-budget / trader-timemachine / trader-alerts"]

    subCode["Code Entities"]
    subCodeStyle["exit.py parse_now() & PlanError"]
```
*Diagram 1: Data flow connecting local storage artifacts to `exit.py` planning functions.*

Sources: [trader-exit/SKILL.md:41-49](), [trader-exit/exit.py:41-63]()

---

## Stop and Target Mechanics

Stops and targets are calculated deterministically based on command-line arguments or defaults stored in configuration files [trader-exit/SKILL.md:30-40](). For long positions, stops are rounded down to the nearest cent (away from the entry price) to maximize safety margin, while targets are rounded half-up [trader-exit/SKILL.md:62-64]().

### Supported Stop Rules
* **`or-mid`**: Opening-range midpoint, serving as the default for opening-range breakout (`orb`) setups [trader-exit/SKILL.md:54]().
* **`or-low`**: Opening-range low, representing a wider stop structure resulting in fewer allocated shares for an identical maximum dollar loss [trader-exit/SKILL.md:55]().
* **`price:X`**: An explicit user-defined price point [trader-exit/SKILL.md:56]().
* **`pct:X`**: A fixed percentage decline beneath the entry price [trader-exit/SKILL.md:57]().
* **`atr:K`**: $K$ times the 14-bar Average True Range (ATR) calculated from session bars up to the entry bar [trader-exit/SKILL.md:58]().

### Target Rules
* **`2R` (Default)**: Entry price plus two times the risk per share ($2 \times \text{Risk}$) [trader-exit/SKILL.md:64]().
* **`1R` / `1.5R`**: Alternative fixed multiples of risk [trader-exit/SKILL.md:64]().
* **`price:X`**: An explicit target price [trader-exit/SKILL.md:64]().

```mermaid
graph TD
    Start["exit.py plan"] --> ReadEntry["Read trader/entry.json"]
    ReadEntry --> CheckRules{Validation Checks}
    CheckRules -->| "Stop >= Entry" | Error1["Raise PlanError"]
    CheckRules -->| "Target <= Entry" | Error1
    CheckRules -->| "Risk < 0.05% price" | Error1
    CheckRules -->| "Valid Parameters" | Calc["Compute Risk & Reward"]
    Calc --> Round["Round Stop (Floor) & Target (Half-Up)"]
    Round --> WritePlan["Write trader/plan.json"]

    subCodeEnt["Code Entities: PlanError, MIN_RISK_PCT, CENT"]
```
*Diagram 2: Execution flow and validation rules implemented inside `exit.py`.*

Sources: [trader-exit/SKILL.md:50-72](), [trader-exit/exit.py:59-62, 96-98]()

---

## Output Schema (`trader/plan.json`)

When executed with the `--write` flag, `exit.py` serializes the generated parameters into `trader/plan.json` [trader-exit/SKILL.md:31, 48](). A representative output fixture for TSLA illustrates the schema structure [tests/fixtures/trader-budget/plan-tsla.json:1-21]():

```json
{
  "created_by": "trader-exit",
  "symbol": "TSLA",
  "side": "buy",
  "date": "2026-10-19",
  "setup": "orb",
  "entry": 364.18,
  "entry_time": "10:15 AM",
  "entry_bar": 8,
  "interval": "5m",
  "opening_range": {"high": 362.18, "low": 354.47, "minutes": 15},
  "stop": 358.32,
  "stop_rule": "or_mid",
  "stop_label": "opening-range midpoint",
  "target": 370.04,
  "target_r": 1.0,
  "target_label": "1R (one times the risk)",
  "risk_per_share": 5.86,
  "reward_risk": 1.0,
  "flat_by": "15:55"
}
```

Sources: [tests/fixtures/trader-budget/plan-tsla.json:1-21](), [trader-exit/SKILL.md:48]()

---

# Page: Sizing, Risk & Order Execution

# Sizing, Risk & Order Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trader-broker/ticket.py](trader-broker/ticket.py)
- [trader-budget/size.py](trader-budget/size.py)
- [trader-risk/check.py](trader-risk/check.py)

</details>



## Purpose & Scope
This section covers the final operational triad of the day-trading pipeline: position sizing (`trader-budget`), pre-trade risk compliance (`trader-risk`), and human-approved order execution (`trader-broker`). Together, these components take the analytical exit plans generated earlier and convert them into constrained, validated order tickets ready for submission via the Alpaca Model Context Protocol (MCP) toolset.

As a parent page, this document provides a high-level overview of capital allocation rules, risk enforcement, and execution gating. For deep technical walkthroughs, implementation code, and schema details, refer to the child pages:
- [Budget Manager (trader-budget)](#2.3.1)
- [Risk Manager (trader-risk)](#2.3.2)
- [Order Executor (trader-broker)](#2.3.3)

---

## 1. Trade Pipeline Architecture

The trade execution pipeline operates as a deterministic, state-driven sequence where local JSON artifacts pass data between isolated Python modules (`size.py`, `check.py`, and `ticket.py`). No module directly invokes network operations for placement without passing through the rigorous validation and manual approval gates.

```mermaid
graph TD
    Plan["trader/plan.json"] --> Size["trader-budget/size.py"]
    Config["trader/config.json"] --> Size
    Size --> Orders["trader/orders.json"]
    Orders --> Risk["trader-risk/check.py"]
    Config --> Risk
    Portfolio["trader/portfolio.json"] --> Risk
    BrokerState["trader/state/broker.json"] --> Risk
    Risk --> RiskState["trader/state/risk.json"]
    RiskState --> Ticket["trader-broker/ticket.py"]
    Ticket --> Approval["Human Approval"]
    Approval --> Alpaca["Alpaca MCP Interface"]

    sub5["Sources: trader-budget/size.py, trader-risk/check.py, trader-broker/ticket.py"]
```
*Sources: trader-budget/size.py:4-8, trader-risk/check.py:2-10, trader-broker/ticket.py:2-23*

---

## 2. Budget Manager (`trader-budget`)

The budget manager determines exact position sizing based on available capital, cash buffers, position caps, and maximum allowable loss per trade. Implemented entirely within standard library Python (`trader-budget/size.py`), it consumes trade plans from `trader/plan.json` and user configurations from `trader/config.json` to produce concrete bracket orders in `trader/orders.json`.

Whole shares are strictly enforced because downstream broker APIs require whole share quantities for bracket orders. Sizing bounds are calculated against risk-per-share, position percentages, maximum order limits, and available cash.

For detailed documentation on sizing algorithms, configuration properties, and the `orders.json` schema, see [Budget Manager (trader-budget)](#2.3.1).

*Sources: trader-budget/size.py:2-52, trader-budget/size.py:62-85*

---

## 3. Risk Manager (`trader-risk`)

The risk manager evaluates every proposed order in `trader/orders.json` against hard constraints defined in `trader/config.json`, account portfolio constraints (`trader/portfolio.json`), live prices, and historical executions (`trader/state/broker.json`). Each order is assigned either a `PASS` or `BLOCK` verdict, recorded in `trader/state/risk.json`.

Key safety checks include format verification, asset class validation (restricting options/crypto unless explicitly allowed), maximum loss caps per trade and per day, time-of-day trading windows, and Pattern Day Trader (PDT) guardrails. Orders are evaluated sequentially as if each passing order had already filled, catching cumulative over-allocation bugs across a batch.

For detailed documentation on risk rules, verification fixtures, and `check.py` execution semantics, see [Risk Manager (trader-risk)](#2.3.2).

*Sources: trader-risk/check.py:2-60, trader-risk/check.py:70-76*

---

## 4. Order Executor (`trader-broker`)

The order executor (`trader-broker/ticket.py`) handles human-in-the-loop verification and tracking. It renders proposed orders as plain-English tickets alongside the exact JSON payload intended for Alpaca's `place_stock_order` tool. Crucially, an order is marked as `READY` only if `trader-risk` has explicitly passed that exact order fingerprint today, ensuring no unvalidated modifications reach execution.

```mermaid
graph TD
    OrdersIn["trader/orders.json"] --> Fingerprint["fingerprint() Hash"]
    RiskJson["trader/state/risk.json"] --> Verify{"Matched & Passed Today?"}
    Fingerprint --> Verify
    Verify -- "Yes" --> Ready["Ticket State: READY"]
    Verify -- "No" --> Blocked["Ticket State: NOT READY"]
    Ready --> Human["Explicit Human Reply ('yes')"]
    Human --> Record["trader/state/broker.json"]
    Record --> AlpacaMCP["Alpaca MCP Execution"]

    sub6["Sources: trader-broker/ticket.py:10-15, trader-broker/ticket.py:145-150"]
```
*Sources: trader-broker/ticket.py:10-15, trader-broker/ticket.py:145-150*

The module refuses batch approvals ("yes to all", "sure") and demands explicit word-for-word confirmation. All decisions and subsequent order lifecycle states (placed, denied, filled, flattened) are appended to `trader/state/broker.json`.

For detailed documentation on ticket rendering, paper-trading defaults, and Alpaca MCP integration, see [Order Executor (trader-broker)](#2.3.3).

*Sources: trader-broker/ticket.py:2-34, trader-broker/ticket.py:145-173*

---

# Page: Budget Manager (trader-budget)

# Budget Manager (trader-budget)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/trader-budget/berkshire-q2-2026-top5.json](tests/fixtures/trader-budget/berkshire-q2-2026-top5.json)
- [trader-budget/SKILL.md](trader-budget/SKILL.md)
- [trader-budget/config.example.json](trader-budget/config.example.json)
- [trader-budget/size.py](trader-budget/size.py)
- [trader-budget/targets.example.json](trader-budget/targets.example.json)

</details>



## Purpose and Scope

The `trader-budget` skill functions as the capital allocation and position-sizing engine within the day-trading pipeline. It ingests trade plans generated by `trader-exit` (`trader/plan.json`) and configuration profiles (`trader/config.json`) to compute exact, whole-share position sizes bounded by four distinct risk and capital limits: max loss per trade, position capitalization caps, maximum order sizes, and available cash buffers [trader-budget/SKILL.md:4-10](). 

Implemented entirely as a standard library Python CLI script (`trader-budget/size.py`) [trader-budget/size.py:1-881](), the module outputs a single bracket order proposal matching Alpaca's `place_stock_order` schema (`trader/orders.json`) [trader-budget/SKILL.md:8-9](). It executes no network calls and places no live orders; execution is strictly left downstream to `trader-risk` and `trader-broker` [trader-budget/SKILL.md:23-24]().

Sources: [trader-budget/SKILL.md:1-16](), [trader-budget/size.py:1-52]()

---

## Configuration and Rules Schema

The behavior of the Budget Manager is governed by JSON configuration files. New installations initialize their working configuration (`trader/config.json`) from `trader-budget/config.example.json` [trader-budget/SKILL.md:52-53]().

The configuration schema defines risk profiles, execution parameters, and operational flags:

```json
{
  "budget": 5000,
  "cash_buffer_pct": 10,
  "max_position_pct": 75,
  "max_order_usd": 4000,
  "min_order_usd": 5,
  "max_loss_per_trade_usd": 50,
  "max_daily_loss_usd": 150,
  "max_trades_per_day": 3,
  "max_orders_per_day": 10,
  "min_reward_risk": 1.0,
  "require_stop": true,
  "no_entries_before": "09:45",
  "no_entries_after": "15:30",
  "flat_by": "15:55",
  "fractional": false,
  "broker": "alpaca",
  "paper": true,
  "blocked": [],
  "allow_options": false,
  "allow_margin": false,
  "allow_short": false,
  "pdt_guard": false,
  "sec_user_agent": "Your Name you@example.com"
}
```

In `size.py`, these parameters are enforced through a fallback dictionary (`DEFAULTS`) [trader-budget/size.py:62-85]() and loaded into runtime memory via `load_config(path)` [trader-budget/size.py:170-175]():

```python
def load_config(path):
    cfg = dict(DEFAULTS)
    if path and os.path.exists(path):
        cfg.update(read_json(path, "config"))
    return cfg
```

Sources: [trader-budget/config.example.json:1-25](), [trader-budget/size.py:62-85](), [trader-budget/size.py:170-175]()

---

## Position Sizing Core Engine (`size.py`)

The sizing algorithm evaluates trade plans against strict risk parameters. Because Alpaca bracket orders require whole shares, fractional quantities are truncated using `math.floor()` [trader-budget/SKILL.md:72-73]().

### The Four Sizing Limits

For any given trade plan, `size.py` calculates the allowable share quantity as the minimum outcome across four constraints [trader-budget/SKILL.md:73-81]():

1. **Max Loss Limit**: `max_loss_per_trade_usd / (entry - stop)` [trader-budget/SKILL.md:77]()
2. **Position Cap Limit**: `(budget * max_position_pct / 100) / entry` [trader-budget/SKILL.md:78]()
3. **Max Order Limit**: `max_order_usd / entry` [trader-budget/SKILL.md:79]()
4. **Cash Buffer Limit**: `(budget * (100 - cash_buffer_pct) / 100) / entry` (bounded by `trader/portfolio.json` cash if present) [trader-budget/SKILL.md:80]()

### Refusal Conditions

The engine halts and writes no order proposal (`SizeError`) under specific validation failures [trader-budget/size.py:91-92]():
* Calculated share quantity evaluates to zero (stop distance exceeds max risk tolerance) [trader-budget/SKILL.md:88]()
* Total order value falls below `min_order_usd` [trader-budget/SKILL.md:88]()
* Reward-to-risk ratio is less than `min_reward_risk` [trader-budget/SKILL.md:88]()
* Target is below or stop is above entry (invalid geometric setup) [trader-budget/SKILL.md:88-89]()
* Ticker is present in the `blocked` list [trader-budget/SKILL.md:90]()
* Plan targets a short execution when `allow_short` is false [trader-budget/SKILL.md:90]()

### Time and Clock Management

Time checks in `size.py` rely on New York Eastern Standard/Daylight Time calculations without requiring external timezone libraries (`zoneinfo` or `pytz`) [trader-budget/size.py:95-156](). Functions like `eastern_offset()` [trader-budget/size.py:103-111]() determine Daylight Savings Time transitions based on US congressional rules (second Sunday in November to first Sunday in March).

```mermaid
title "Budget Manager Data Flow to Code Entities"

graph TD
    subgraph Natural_Language_Space ["User / Pipeline Input"]
        PLN["trader/plan.json"]
        CFG["trader/config.json"]
        PRS["trader/prices.json"]
    end

    subgraph Code_Entity_Space ["size.py Execution Flow"]
        RJ["read_json()"]
        LC["load_config()"]
        PN["parse_now()"]
        SZ["Size calculation engine"]
        WR["--write flag"]
        ORD["trader/orders.json"]
    end

    PLN -->|Path argument| RJ
    CFG -->|Path argument| LC
    PRS -->|Optional fresh quote| SZ
    PN -->|Timestamp check| SZ
    RJ --> SZ
    LC --> SZ
    SZ -->|Bracket proposal| WR
    WR -->|JSON Serialization| ORD
```

Sources: [trader-budget/SKILL.md:72-92](), [trader-budget/size.py:62-175](), [trader-budget/size.py:380-550]()

---

## Order Proposal Schema (`orders.json`)

When executed with the `--write` flag, `size.py` serializes a proposed bracket order structure directly to `trader/orders.json` [trader-budget/SKILL.md:31](). This payload mirrors the exact signature required by Alpaca's `place_stock_order` endpoint while embedding metadata nodes (`why`, `plan`) for downstream risk auditing [trader-budget/SKILL.md:116-123]().

```json
{
  "symbol": "TSLA",
  "side": "buy",
  "qty": "8",
  "type": "market",
  "time_in_force": "day",
  "order_class": "bracket",
  "take_profit_limit_price": "370.04",
  "stop_loss_stop_price": "358.32",
  "why": "opening-range breakout on TSLA: 8 shares, bound by your $50 max loss per trade (8 x 5.86 = $46.88 at the stop)",
  "plan": {
    "entry": 364.18,
    "stop": 358.32,
    "target": 370.04,
    "risk_per_share": 5.86,
    "max_loss": 46.88,
    "setup": "orb",
    "entry_time": "10:15 AM",
    "flat_by": "15:55"
  }
}
```

Sources: [trader-budget/SKILL.md:115-121]()

---

## Alternative Allocation Modes: Weights Mode

In addition to single-trade bracket sizing, `size.py` supports portfolio-level multi-stock weight distribution (retained from version 1 architecture) [trader-budget/SKILL.md:129-138]() via `--weights` arguments or external target files like `trader-budget/targets.example.json` [trader-budget/targets.example.json:1-11]().

### Allocation Pipeline
1. **Cash Buffer Deduction**: The cash buffer percentage is subtracted from the total budget before allocations are computed [trader-budget/size.py:39-40]().
2. **Renormalization**: Target weights are adjusted to sum to 100% across unblocked securities [trader-budget/size.py:40-41]().
3. **Position Capping**: Any stock exceeding `max_position_pct` is pinned at the maximum threshold, with excess capital iteratively redistributed among remaining positions [trader-budget/size.py:42-44]().
4. **Minimum Order Filtering**: Slices falling below `min_order_usd` are purged [trader-budget/size.py:45-46]().
5. **Rounding & Whole Shares**: Capital amounts round to whole dollars or whole shares depending on configuration flags [trader-budget/size.py:47-49]().

```json
{
  "source": "Berkshire Hathaway Inc 13F-HR, Q2 2026 (period 2026-06-30, filed 2026-08-14, accession 0001193125-26-352200), top 5 renormalised",
  "as_of": "2026-06-30",
  "weights": [
    {"ticker": "AAPL", "name": "Apple", "weight": 30.67, "pct_of_13f": 22.04},
    {"ticker": "AXP", "name": "American Express", "weight": 23.85, "pct_of_13f": 17.14},
    {"ticker": "GOOGL", "name": "Alphabet", "weight": 17.56, "pct_of_13f": 12.62},
    {"ticker": "KO", "name": "Coca-Cola", "weight": 15.11, "pct_of_13f": 10.86},
    {"ticker": "BAC", "name": "Bank of America", "weight": 12.80, "pct_of_13f": 9.20}
  ]
}
```

```mermaid
title "Constraint Evaluation & Allocation Logic"

graph TD
    subgraph Natural_Language_Space ["Allocation Parameters"]
        WGT["--weights or targets.json"]
        BGT["Budget & Cash Buffer"]
    end

    subgraph Code_Entity_Space ["size.py Weight Functions"]
        CF["Cash buffer reduction"]
        RN["Renormalise weights"]
        PC["Apply max_position_pct cap"]
        MO["Filter min_order_usd"]
        WS["Whole share / dollar rounding"]
    end

    BGT --> CF
    WGT --> RN
    CF --> RN
    RN --> PC
    PC --> MO
    MO --> WS
```

Sources: [trader-budget/SKILL.md:129-138](), [trader-budget/size.py:35-51](), [trader-budget/targets.example.json:1-11](), [tests/fixtures/trader-budget/berkshire-q2-2026-top5.json:1-48]()

---

# Page: Risk Manager (trader-risk)

# Risk Manager (trader-risk)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/trader-risk/orders-reel.json](tests/fixtures/trader-risk/orders-reel.json)
- [tests/fixtures/trader-risk/orders-tsla.json](tests/fixtures/trader-risk/orders-tsla.json)
- [trader-risk/SKILL.md](trader-risk/SKILL.md)
- [trader-risk/check.py](trader-risk/check.py)

</details>



## Purpose and Scope

The Risk Manager (`trader-risk`) functions as the gatekeeper between order proposals (`trader/orders.json`) and the broker execution layer (`trader-broker`). It evaluates every proposed trade against account constraints, risk parameters, and market schedules defined in `trader/config.json` and portfolio states [trader-risk/SKILL.md:23-28](). A `BLOCK` verdict is terminal for that specific order proposal: it prevents the order from being presented to the user for confirmation and blocks it from reaching the broker [trader-risk/SKILL.md:23-25](). 

This leaf page documents the `check.py` implementation, rule validation hierarchy, entry-versus-exit handling, Pattern Day Trader (PDT) guard logic, timezone/calendar calculations, and validation fixtures.

Sources: [trader-risk/SKILL.md:1-28](), [trader-risk/check.py:1-60]()

---

## Core Architecture and Data Flow

The risk management pipeline reads proposed state artifacts and evaluates them sequentially. Orders are checked in file order as if each passed order had filled sequentially, ensuring cumulative batch limits are enforced properly [trader-risk/SKILL.md:59-60]().

```mermaid
graph TD
    subgraph "Proposal Artifacts"
        O["orders.json"]
        C["config.json"]
        P["portfolio.json"]
        Pr["prices.json"]
        Sb["state/broker.json"]
    end

    subgraph "Code Entity Space"
        CP["check.py main()"]
        ER["check_entry() / check_exit()"]
        RC["Rule Validators"]
    end

    subgraph "Output Artifacts"
        SR["state/risk.json"]
    end

    O --> CP
    C --> CP
    P --> CP
    Pr --> CP
    Sb --> CP
    CP --> ER
    ER --> RC
    RC --> SR
```
*Figure 1: Data flow from raw trader artifacts through `check.py` rule evaluation to `state/risk.json`.*

Sources: [trader-risk/SKILL.md:38-48](), [trader-risk/check.py:1-15]()

---

## Rule Validation Matrix

The risk engine classifies operations into **entries** (opening or adding to a position) and **exits** (reducing an existing position) [trader-risk/SKILL.md:51-56](). Exits are validated exclusively for format, asset class, and short-sale limits to ensure exiting a position is never blocked by day limits or trading windows [trader-risk/SKILL.md:52-56](). Entries undergo comprehensive rule checks.

| Check Category | Target | Blocking Condition / Rule Evaluation |
| --- | --- | --- |
| `format` | All Orders | Missing symbol/side, conflicting `qty`/`notional` attributes, non-market/non-day notional orders, limit orders without limit prices, or malformed bracket legs [trader-risk/SKILL.md:64](). |
| `asset` | All Orders | OCC option symbols when `allow_options` is false, cryptocurrencies, or non-US equity/ETF tickers [trader-risk/SKILL.md:65](). |
| `short` | All Orders | Selling short when holdings are insufficient and `allow_short` is false [trader-risk/SKILL.md:66](). |
| `blocked` | Entries | Ticker matching items in the `blocked` configuration list [trader-risk/SKILL.md:67](). |
| `size` | Entries | Order value below `min_order_usd` or exceeding `max_order_usd` [trader-risk/SKILL.md:68](). |
| `position` | Entries | Resulting position size exceeding `max_position_pct` of total account value [trader-risk/SKILL.md:69](). |
| `cash` | Entries | Buy orders breaching the cash buffer requirement or necessitating margin when `allow_margin` is false [trader-risk/SKILL.md:70](). |
| `stop` | Entries | Missing stop orders when `require_stop` is true (evaluated via bracket parameters or plan definitions), or stop prices placed on the incorrect side of the entry [trader-risk/SKILL.md:71](). |
| `loss` | Entries | Calculated risk (`qty` $\times$ `entry` - `stop`) exceeding `max_loss_per_trade_usd` [trader-risk/SKILL.md:72](). |
| `reward:risk` | Entries | Risk-reward ratio (`target` - `entry`) / (`entry` - `stop`) falling below `min_reward_risk` [trader-risk/SKILL.md:73](). |
| `daily loss` | Entries | Cumulative max losses of today's executed entries plus the candidate exceeding `max_daily_loss_usd` [trader-risk/SKILL.md:74](). |
| `trades` | Entries | Count of placed entries today meeting or exceeding `max_trades_per_day` [trader-risk/SKILL.md:75](). |
| `window` | Entries | Current New York time falling outside `no_entries_before` and `no_entries_after` boundaries, or market closure (weekends, holidays, early closes) [trader-risk/SKILL.md:76](). |
| `pdt` | Entries | Accumulating $\ge 3$ day trades within the trailing 5 business days while `pdt_guard` is enabled [trader-risk/SKILL.md:77](). |
| `duplicate` | Entries | Duplicate symbol/side combinations within the batch or already logged as placed today [trader-risk/SKILL.md:78](). |
| `daily limit` | Entries | Total daily orders meeting or exceeding `max_orders_per_day` [trader-risk/SKILL.md:79](). |

Sources: [trader-risk/SKILL.md:51-80](), [trader-risk/check.py:21-56]()

---

## Risk Measurement and Entry Price Determination

For risk calculations involving market orders, `check.py` establishes the reference entry price by taking the **higher** of the order plan's specified entry and a fresh price retrieved from `trader/prices.json` (provided the price timestamp is within 15 minutes) [trader-risk/SKILL.md:84-87](). This prevents stale plans from understating risk if the underlying asset's price has run up [trader-risk/SKILL.md:85-87]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        SF["Stale Plan Entry"]
        FP["Fresh Price Feed"]
    end

    subgraph "Code Entity Space"
        CH["check.py: get_entry_price()"]
        MX["max(plan_entry, fresh_price)"]
        LK["Risk Calculation (qty * (entry - stop))"]
    end

    SF --> CH
    FP --> CH
    CH --> MX
    MX --> LK
```
*Figure 2: Mapping natural language price freshness constraints to `check.py` entry valuation logic.*

Sources: [trader-risk/SKILL.md:84-87](), [trader-risk/check.py:41-45]()

---

## Time, Calendar, and PDT Guard Implementation

`check.py` computes market hours and calendar restrictions entirely in New York time without relying on local machine timezone files [trader-risk/SKILL.md:91-93](). 

- **Daylight Saving Time**: Automatically shifts UTC offsets between `-4` (EDT) and `-5` (EST) based on US rule changes (second Sunday in November and first Sunday in March) [trader-risk/check.py:139-145]().
- **Holidays & Early Closes**: Pre-programmed dictionary lookups for NYSE holidays and 1:00 PM ET early closures (such as Christmas Eve and the day after Thanksgiving) [trader-risk/check.py:94-120]().
- **PDT Guard**: FINRA Regulatory Notice 26-10 (effective June 4, 2026) adjusted pattern day trader rules, but legacy broker enforcement can be mirrored by toggling `"pdt_guard": true` in configuration to track 5-day rolling windows of same-day round trips [trader-risk/SKILL.md:94-99]().

Sources: [trader-risk/SKILL.md:91-99](), [trader-risk/check.py:94-145]()

---

## Order Validation Fixtures

Test fixtures validate rule enforcement under deterministic payloads. For example, `orders-tsla.json` models a single TSLA opening-range breakout bracket order [tests/fixtures/trader-risk/orders-tsla.json:1-31]().

```json
{
  "created_by": "trader-budget",
  "status": "proposed",
  "orders": [
    {
      "symbol": "TSLA",
      "side": "buy",
      "qty": "8",
      "type": "market",
      "order_class": "bracket",
      "take_profit_limit_price": "370.04",
      "stop_loss_stop_price": "358.32"
    }
  ]
}
```

Batch proposals such as `orders-reel.json` test multi-order portfolio allocations across AAPL, AXP, GOOGL, KO, and BAC to verify sequential portfolio constraints and position caps [tests/fixtures/trader-risk/orders-reel.json:1-41]().

Sources: [tests/fixtures/trader-risk/orders-tsla.json:1-31](), [tests/fixtures/trader-risk/orders-reel.json:1-41]()

---

# Page: Order Executor (trader-broker)

# Order Executor (trader-broker)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trader-broker/SKILL.md](trader-broker/SKILL.md)
- [trader-broker/claude_desktop_config.example.json](trader-broker/claude_desktop_config.example.json)
- [trader-broker/ticket.py](trader-broker/ticket.py)

</details>



## Purpose and Scope
The `trader-broker` skill (`trader-broker/SKILL.md:1-18`) is the final execution gateway in the day-trading pipeline. It is the only component authorized to translate proposed trade plans into concrete broker instructions. Operating by default on paper-trading accounts, it enforces strict human-in-the-loop verification via explicit text confirmations and tool permission gates. Its core engine, `ticket.py` (`trader-broker/ticket.py:1-34`), handles ticket rendering, state evaluation (`READY` status verification against risk records), order fingerprinting, and execution result logging without ever directly connecting to a market endpoint.

Sources: `trader-broker/SKILL.md:1-18` [], `trader-broker/ticket.py:1-34` []

---

## The Three-Gate Security Model
Because execution carries financial risk, `trader-broker` relies on a mandatory three-gate validation sequence for every single order, ensuring no automated or unverified trades reach the broker [trader-broker/SKILL.md:20-31]:

1. **Rule Validation Gate**: `trader-risk` must have issued a `PASS` verdict for the exact order on the current trading day, verified via cryptographic fingerprinting (`trader-broker/SKILL.md:26`).
2. **Explicit Text Gate**: The user must enter an exact affirmative reply (e.g., `"yes"` or `"y"`) targeting the specific order index, rejecting bulk approvals or vague statements (`trader-broker/SKILL.md:27`, `trader-broker/ticket.py:13-15`).
3. **MCP Tool Permission Gate**: The underlying tool (such as `place_stock_order`) must be configured to `"Needs approval"`, requiring a manual click of "Allow once" inside the Claude interface (`trader-broker/SKILL.md:28-29`).

```mermaid
graph TD
    A["proposed_orders"] --> B["ticket.py show"]
    B --> C{trader-risk PASS?}
    C -- "No" --> D["BLOCKED"]
    C -- "Yes" --> E["READY State"]
    E --> F["ticket.py approve --reply yes"]
    F --> G["Claude Tool Permission: Needs approval"]
    G --> H["Alpaca MCP place_stock_order"]
    H --> I["Broker Execution"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `trader-broker/SKILL.md:20-31` [], `trader-broker/ticket.py:1-34` []

---

## Implementation: `ticket.py` and CLI Commands
The standalone script `ticket.py` (`trader-broker/ticket.py:1-34`) manages local order lifecycle logs and decision records without network dependencies.

### Command Line Interface
* `python3 ticket.py show`: Renders human-readable plain-English tickets alongside the raw JSON payload expected by `place_stock_order` (`trader-broker/ticket.py:7-12`).
* `python3 ticket.py approve --index N --reply "yes"`: Validates and records explicit user consent for order `N` (`trader-broker/ticket.py:13-15`).
* `python3 ticket.py result --index N --status placed --broker-id ID`: Records the post-execution status (`placed`, `denied`, or `failed`) (`trader-broker/ticket.py:17-18`).
* `python3 ticket.py fill --symbol SYM --side SIDE --qty Q --price P`: Updates portfolio cash and shares upon execution fill confirmation (`trader-broker/ticket.py:19`).
* `python3 ticket.py flatten --symbol SYM --qty Q`: Generates a liquidation ticket adhering to the session's flat-by schedule (`trader-broker/ticket.py:20-21`).
* `python3 ticket.py log`: Dumps the day's decision audit trail (`trader-broker/ticket.py:22`).

### Time Management and Fingerprinting
`ticket.py` operates using New York Eastern Time calculations (`trader-broker/ticket.py:64-112`) to correctly evaluate trading day boundaries without external timezone libraries. It computes daylight saving time rules using the second Sunday of March and first Sunday of November transitions (`trader-broker/ticket.py:70-79`).

To prevent parameter tampering between the risk check and final execution, `fingerprint(order)` generates a SHA-256 hash of core Alpaca fields (`trader-broker/ticket.py:145-149`):

```python
def fingerprint(order):
    core = {k: order[k] for k in ALPACA_FIELDS if k in order and order[k] is not None}
    blob = json.dumps(core, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]
```

```mermaid
graph TD
    subgraph "Natural Language & CLI Space"
        A["User Command: ticket.py approve"]
        B["User Input String: yes"]
    end

    subgraph "Code Entity Space"
        C["ticket.py:parse_now"] --> D["ticket.py:fingerprint"]
        D --> E["ticket.py:read_json"]
        E --> F["ticket.py:tool_input"]
        F --> G["trader/state/broker.json"]
    end

    A --> C
    B --> C

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `trader-broker/ticket.py:1-173` []

---

## Data Flow and State Artifacts
`trader-broker` reads proposed trade rules and portfolio state files, appending all interaction decisions to an immutable decision log.

| File Path | Role in `trader-broker` | Read/Write |
| --- | --- | --- |
| `trader/orders.json` | Proposed order payloads generated by `trader-budget` (`trader-broker/SKILL.md:52`). | Read |
| `trader/state/risk.json` | Verdicts from `trader-risk`; required for an order to achieve `READY` status (`trader-broker/SKILL.md:53`). | Read |
| `trader/state/broker.json` | Append-only audit trail recording every approval, rejection, broker ID, and max loss (`trader-broker/SKILL.md:54`). | Read / Write |
| `trader/portfolio.json` | Cash and open share quantities, updated by fill events (`trader-broker/SKILL.md:55`). | Read / Write |
| `trader/plan.json` | Trading schedule constraints including flat-by times (`trader-broker/SKILL.md:56`). | Read |

Sources: `trader-broker/SKILL.md:48-57` []

---

## Broker Integration Configuration

### Setup A: Alpaca MCP Server (Claude Desktop)
The official Alpaca Model Context Protocol (MCP) server runs locally via `uvx` (`trader-broker/SKILL.md:60-67`). It connects to a paper trading account by default using environment variables defined in `claude_desktop_config.json` (`trader-broker/SKILL.md:68-88`).

Example configuration from `claude_desktop_config.example.json`:
```json
{
  "mcpServers": {
    "alpaca": {
      "command": "uvx",
      "args": ["alpaca-mcp-server"],
      "env": {
        "ALPACA_API_KEY": "YOUR_PAPER_API_KEY_TYPED_HERE_NEVER_IN_CHAT",
        "ALPACA_SECRET_KEY": "YOUR_PAPER_SECRET_KEY_TYPED_HERE_NEVER_IN_CHAT",
        "ALPACA_PAPER_TRADE": "true",
        "ALPACA_TOOLSETS": "account,trading,stock-data"
      }
    }
  }
}
```

#### Tool Permission Rules
To maintain safety guarantees, tool permissions must be explicitly configured (`trader-broker/SKILL.md:97-110`):
* `place_stock_order`: Set strictly to **Needs approval** (`trader-broker/SKILL.md:98`).
* Order modification/cancellation tools (`cancel_order_by_id`, `close_position`): Set to **Needs approval** (`trader-broker/SKILL.md:100-103`).
* High-risk multi-instrument tools (`place_option_order`, `close_all_positions`): Set to **Blocked** (`trader-broker/SKILL.md:104-107`).
* Read-only telemetry (`get_account_info`, `get_stock_snapshot`): Safe for **Always allow** (`trader-broker/SKILL.md:108-110`).

### Setup B: Interactive Brokers Connector
Alternatively, users can configure the verified Interactive Brokers MCP connector (`trader-broker/SKILL.md:127-136`). IBKR drafts instructions for review directly within the IBKR interface, requiring `"broker": "ibkr"` to be set in `trader/config.json` (`trader-broker/SKILL.md:134-136`).

Sources: `trader-broker/SKILL.md:58-137` [], `trader-broker/claude_desktop_config.example.json:1-15` []

---

# Page: Monitoring: Price Alerts

# Monitoring: Price Alerts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/trader-alerts/stooq-AAPL.csv](tests/fixtures/trader-alerts/stooq-AAPL.csv)
- [tests/fixtures/trader-alerts/yahoo-AAPL.json](tests/fixtures/trader-alerts/yahoo-AAPL.json)
- [trader-alerts/SKILL.md](trader-alerts/SKILL.md)
- [trader-alerts/alerts.example.json](trader-alerts/alerts.example.json)
- [trader-alerts/alerts.py](trader-alerts/alerts.py)

</details>



## Purpose and Scope
The `trader-alerts` skill (`alerts.py`) monitors market prices, evaluates trigger conditions against active trade plans, and manages the NYSE trading calendar and clock (`trader-alerts/SKILL.md:1-26` [], `trader-alerts/alerts.py:2-45` []). It operates entirely on the Python standard library, fetching delayed quotes via Yahoo and Stooq endpoints, and outputs status updates to inform the user and write cached prices to `trader/prices.json` for downstream consumption by `trader-budget` and `trader-risk`.

Sources: `trader-alerts/SKILL.md:1-26` [], `trader-alerts/alerts.py:2-45` []

---

## CLI Interface & Core Commands
The skill is driven by `alerts.py`, exposing subcommands for clock evaluation, quote fetching, alert generation, rule management, and tick checking (`trader-alerts/alerts.py:4-16` []):

- `clock`: Reports whether the NYSE is open, current session time, and the next open/close (`trader-alerts/SKILL.md:30` []).
- `add`: Registers new rules. Supports `--from-plan` (reading `trader/plan.json`), `--opening-bell`, specific `--symbol`, `--stop`, `--target`, `--at`, `--pct`, and `--before-close` flags (`trader-alerts/SKILL.md:31-36` []).
- `check`: Evaluates all active rules against current quotes, ringing matched rules once and exiting with status `1` if nothing rang (`trader-alerts/SKILL.md:37` [], `trader-alerts/alerts.py:13` []).
- `quote`: Fetches and caches delayed quotes for specified symbols or all `--holdings` and plan tickers into `trader/prices.json` (`trader-alerts/SKILL.md:38-39` []).
- `list`: Lists active registered rules (`trader-alerts/SKILL.md:40` []).
- `reset`: Clears fired state for a specific rule ID to allow it to ring again (`trader-alerts/SKILL.md:41` []).

Sources: `trader-alerts/SKILL.md:30-42` [], `trader-alerts/alerts.py:4-16` []

---

## Rule Types and File Artifacts
Rules are defined in JSON configurations and track state to ensure alerts fire only once per valid period (`trader-alerts/SKILL.md:57-70` [], `trader-alerts/alerts.py:18-33` []).

### Rule Types
- `above` / `target`: Triggers when the price reaches or exceeds `price` (`trader-alerts/SKILL.md:61` [], `trader-alerts/alerts.py:19` []).
- `below` / `stop`: Triggers when the price drops to or below `price` (`trader-alerts/SKILL.md:62` [], `trader-alerts/alerts.py:20` []).
- `pct_move`: Triggers when price shifts by `pct` percent from previous close or a specified `ref` value (`trader-alerts/SKILL.md:63` [], `trader-alerts/alerts.py:21-22` []).
- `time`: Triggers when New York time passes `at` (e.g., `"15:55"`) on a trading day (`trader-alerts/SKILL.md:64` [], `trader-alerts/alerts.py:24-25` []). Supports `"before_close": true` which shifts the trigger 3 hours earlier on 1:00 p.m. early-close sessions (`trader-alerts/SKILL.md:69-70` [], `trader-alerts/alerts.py:25-27` []).
- `opening_bell`: Triggers once per trading day when the NYSE opens (`trader-alerts/SKILL.md:65` [], `trader-alerts/alerts.py:23` []).

### Data Artifacts
| File Path | Description |
| --- | --- |
| `trader/plan.json` | Trade plan generated by `trader-exit`, ingested by `add --from-plan` (`trader-alerts/SKILL.md:51` []) |
| `trader/alerts.json` | Active rules configuration file, matching `alerts.example.json` (`trader-alerts/SKILL.md:52` [], `trader-alerts/alerts.example.json:1-9` []) |
| `trader/state/alerts.json` | Execution state tracking which rules have already fired (`trader-alerts/SKILL.md:53` []) |
| `trader/prices.json` | Latest fetched quotes cache for risk and budget calculations (`trader-alerts/SKILL.md:54` []) |
| `trader/portfolio.json` | Current holdings inventory used by `quote --holdings` (`trader-alerts/SKILL.md:55` []) |

Sources: `trader-alerts/SKILL.md:51-70` [], `trader-alerts/alerts.example.json:1-9` [], `trader-alerts/alerts.py:18-33` []

```mermaid
graph TD
    UserCLI["alerts.py CLI"] -->|Reads/Writes| PlanJSON["trader/plan.json"]
    UserCLI -->|Reads/Writes| AlertsJSON["trader/alerts.json"]
    UserCLI -->|Tracks Fired State| StateAlerts["trader/state/alerts.json"]
    UserCLI -->|Caches Quotes| PricesJSON["trader/prices.json"]
    UserCLI -->|Queries Endpoints| YahooAPI["Yahoo Finance Chart v8"]
    UserCLI -->|Queries Endpoints| StooqAPI["Stooq CSV Endpoint"]
```
Sources: `trader-alerts/SKILL.md:47-56` [], `trader-alerts/alerts.py:1-45` []

---

## Quote Sources & Offline Mode
Quotes are fetched via unofficial free endpoints one ticker at a time with polite throttling (`trader-alerts/SKILL.md:72-87` [], `trader-alerts/alerts.py:34-41` []):

- **Yahoo (`yahoo`)**: Default provider querying `query2.finance.yahoo.com/v8/finance/chart/<TICKER>`. Implements automatic fallback to `query1.finance.yahoo.com` on HTTP `429` or `5xx` errors, with a single retry pause (`PAUSE = 0.5`, `BACKOFF = 2.0`) (`trader-alerts/SKILL.md:74-77` [], `trader-alerts/alerts.py:35-37` [], `trader-alerts/alerts.py:61-63` []). Identifies via user agent `day-trader-skill/2.0` (`trader-alerts/alerts.py:60` []).
- **Stooq (`stooq`)**: Queries Stooq CSV endpoints (`stooq.com/q/l/?s=...`) (`trader-alerts/SKILL.md:78` [], `trader-alerts/alerts.py:38-39` []). Included as a fallback source.
- **Offline Mode (`--offline DIR`)**: Bypasses network calls by reading cached files from a fixture directory (e.g., `tests/fixtures/trader-alerts/yahoo-AAPL.json` or `stooq-AAPL.csv`) (`trader-alerts/SKILL.md:44-45` [], `trader-alerts/alerts.py:40` []).

Sources: `trader-alerts/SKILL.md:72-87` [], `trader-alerts/alerts.py:34-41` [], `trader-alerts/alerts.py:60-63` []

---

## NYSE Clock & Timezone Engine
The skill implements deterministic New York timezone handling and market scheduling without reliance on system timezone configuration files (`trader-alerts/SKILL.md:100-102` [], `trader-alerts/alerts.py:105-146` []):

- **Daylight Saving Time (DST)**: Calculated via `eastern_offset()` based on US rules (second Sunday in March to first Sunday in November) (`trader-alerts/alerts.py:111-120` []).
- **Calendar & Holidays**: Hardcoded holiday schedules and 1:00 p.m. early closes for 2026 and 2027 (`NYSE_HOLIDAYS`, `NYSE_EARLY_CLOSE`) sourced from official NYSE calendars (`trader-alerts/SKILL.md:91-98` [], `trader-alerts/alerts.py:66-92` []).

```mermaid
graph TD
    CLIInvoke["alerts.py check"] --> ParseNow["parse_now()"]
    ParseNow --> EasternConv["to_eastern() / eastern_offset()"]
    EasternConv --> MarketCheck["market_status() / trading_day()"]
    MarketCheck -->|Open Session| FetchQuotes["quote fetch (Yahoo/Stooq)"]
    FetchQuotes --> EvalRules["Evaluate Rules (stop, target, time, pct)"]
    EvalRules -->|Condition Met| FireAlert["Check State trader/state/alerts.json"]
    FireAlert -->|First Time| RingAlert["Emit Alert Message & Exit 0"]
    FireAlert -->|Already Fired| SkipAlert["Suppress Alert"]
```
Sources: `trader-alerts/SKILL.md:30-42` [], `trader-alerts/alerts.py:105-146` []

---

# Page: Research & Simulation Skills

# Research & Simulation Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trader-analyst/facts.py](trader-analyst/facts.py)
- [trader-pelosi/ptr.py](trader-pelosi/ptr.py)
- [trader-timemachine/timemachine.py](trader-timemachine/timemachine.py)

</details>



The non-pipeline analytical skills within the `day-trader-skill` plugin provide independent research, simulation, and fundamental validation tools. These skills operate outside the real-time trade execution pipeline, allowing users to backtest trade plans via Monte Carlo simulation [trader-timemachine/timemachine.py:2-64](), parse SEC XBRL financial reports [trader-analyst/facts.py:1-40](), and track congressional stock disclosures [trader-pelosi/ptr.py:1-32]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Monte Carlo Replay"] --> B["Time Machine Simulation"]
        C["SEC XBRL Filing Parser"] --> D["Earnings Analysis"]
        E["Congressional Disclosure Index"] --> F["Pelosi Trade Tracker"]
    end
    subgraph "Code Entity Space"
        B --> G["timemachine.py:run()"]
        D --> H["facts.py:Fetcher.json()"]
        F --> I["ptr.py:load_index()"]
    end
```
Sources: `trader-timemachine/timemachine.py:2-64` [trader-timemachine/timemachine.py:2-64](), `trader-analyst/facts.py:92-123` [trader-analyst/facts.py:92-123](), `trader-pelosi/ptr.py:127-134` [trader-pelosi/ptr.py:127-134]()

---

## 3.1. Time Machine (`trader-timemachine`)

The Time Machine skill executes a 10,000-run Monte Carlo replay over historical 5-minute bars to evaluate trade plans before risking capital [trader-timemachine/timemachine.py:2-64](). It samples past market sessions to simulate potential price trajectories, calculating statistical win rates, expected R-multiples, and generating ASCII fan charts [trader-timemachine/timemachine.py:8-38](). 

For full details on the simulation algorithm, bar sampling pool construction, and command options, see [Time Machine (trader-timemachine)](#3.1).

Sources: `trader-timemachine/timemachine.py:2-64` [trader-timemachine/timemachine.py:2-64]()

---

## 3.2. Earnings Analyst (`trader-analyst`)

The Earnings Analyst skill parses SEC XBRL "company facts" and submission feeds via `facts.py` [trader-analyst/facts.py:1-40](). It normalizes quarterly financial metrics—such as revenue, gross margin, operating margin, net income, and diluted EPS—and derives missing fourth-quarter values from 10-K filings [trader-analyst/facts.py:22-32](). Results can be exported or merged into JSON files [trader-analyst/facts.py:34-37]().

For full details on XBRL concept mapping, restatement handling, and metric derivation formulas, see [Earnings Analyst (trader-analyst)](#3.2).

Sources: `trader-analyst/facts.py:1-40` [trader-analyst/facts.py:1-40]()

---

## 3.3. Pelosi Tracker (`trader-pelosi`)

The Pelosi Tracker skill indexes House Clerk financial disclosure ZIP archives and parses Periodic Transaction Reports (PTRs) filed under the STOCK Act [trader-pelosi/ptr.py:1-32](). Managed via `ptr.py`, the skill extracts transaction types, asset tickers, owner categories, and filing dates while maintaining local state to prevent duplicate alerts [trader-pelosi/ptr.py:29-31]().

For full details on XML index parsing, PDF text extraction workflows, and disclosure state tracking, see [Pelosi Tracker (trader-pelosi)](#3.3).

Sources: `trader-pelosi/ptr.py:1-32` [trader-pelosi/ptr.py:1-32]()

---

```mermaid
graph TD
    subgraph "External Data Sources"
        YH["Yahoo Finance v8 API"] --> TM["trardermachine.py"]
        SEC["SEC EDGAR XBRL API"] --> AN["facts.py"]
        HOU["House Clerk Disclosures"] --> PT["ptr.py"]
    end
    subgraph "Outputs & Artifacts"
        TM --> J1["trader/timemachine.json"]
        AN --> J2["metrics.json"]
        PT --> J3["trader/state/pelosi.json"]
    end
```
Sources: `trader-analyst/facts.py:15-21` [trader-analyst/facts.py:15-21](), `trader-pelosi/ptr.py:14-18` [trader-pelosi/ptr.py:14-18](), `trader-timemachine/timemachine.py:9-16` [trader-timemachine/timemachine.py:9-16]()

---

# Page: Time Machine (trader-timemachine)

# Time Machine (trader-timemachine)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/trader-timemachine/TSLA-60d5m.json.gz](tests/fixtures/trader-timemachine/TSLA-60d5m.json.gz)
- [trader-timemachine/SKILL.md](trader-timemachine/SKILL.md)
- [trader-timemachine/timemachine.py](trader-timemachine/timemachine.py)

</details>



## Purpose and Scope

The `trader-timemachine` skill is a non-pipeline analytical tool that sits between trade planning (`trader-exit`) and capital allocation (`trader-budget`) [trader-timemachine/SKILL.md:21-23]. Its core purpose is to execute a 10,000-run Monte Carlo simulation over historical 5-minute bar sessions (typically the past 60 days of data) to evaluate trade plans before risking capital [trader-timemachine/SKILL.md:4-10]. It calculates statistical probabilities for hitting targets first versus stops first, simulates historical backtests of the exact setup rule across past sessions, computes expected $R$-multiples, and outputs structured analytical verdicts [trader-timemachine/SKILL.md:7-10].

Sources: [trader-timemachine/SKILL.md:1-17](), [trader-timemachine/timemachine.py:1-64]()

---

## 1. Implementation Architecture & Data Flow

Implemented entirely in standard library Python (`timemachine.py`), the module operates without external dependencies [trader-timemachine/SKILL.md:32], [trader-timemachine/timemachine.py:2]. It ingests trade parameters from `trader/plan.json` [trader-timemachine/SKILL.md:50] and historical price action via Yahoo Finance's unofficial v8 chart API (or offline JSON/gzip fixtures) [trader-timemachine/SKILL.md:43], [trader-timemachine/timemachine.py:60-62].

```mermaid
graph TD
    sub5["Natural Language Space"]
    sub5 -->|"'run the time machine'"| A["trader-timemachine SKILL.md"]
    sub5 -->|"'simulate this trade'"| A

    subcode["Code Entity Space"]
    A -->|Invokes CLI| B["timemachine.py main()"]
    B -->|Reads plan| C["trader/plan.json"]
    B -->|Fetches chart data| D["Yahoo Chart API / --offline FILE"]
    D --> E["_load_chart_data() / parse_offline"]
    E --> F["_build_pool()"]
    C & F --> G["run_simulation() / Monte Carlo Engine"]
    G --> H["_compute_verdict()"]
    H -->|Writes output| I["trader/timemachine.json"]
```
*Diagram 1: Natural Language invocation bridging to core Python execution entities in `timemachine.py`.*

Sources: [trader-timemachine/SKILL.md:32-44](), [trader-timemachine/timemachine.py:1-80]()

---

## 2. Monte Carlo Simulation Engine & Probability Calculations

The simulation engine constructs a pool of full trading sessions from historical 5-minute bars, transforming each bar into percentage ratios relative to the previous bar's close [trader-timemachine/SKILL.md:56-59], [trader-timemachine/timemachine.py:17-22].

### Session Pool and Walk Logic
1. **Filtering Full Sessions**: The engine retains only complete sessions (78 bars from 9:30 AM to 4:00 PM New York time) prior to the target plan's date, omitting half-days, gaps, and the current session [trader-timemachine/SKILL.md:56-57], [trader-timemachine/timemachine.py:19-20].
2. **Ratio Computation**: Each bar $i$ in a session is represented as a 4-tuple of ratios over the prior bar close: `(open, high, low, close) / prev_close` [trader-timemachine/SKILL.md:58-59], [trader-timemachine/timemachine.py:21-22].
3. **Random Walk**: For each simulation run, starting from the entry price, the engine walks forward bar-by-bar [trader-timemachine/SKILL.md:61-63], [trader-timemachine/timemachine.py:23-27]. For bar index $i$, it samples a slot $j = i + \text{randint}(-window, window)$ and draws a random past bar from `pool[j]`, scaling it to the current price [trader-timemachine/SKILL.md:61-63], [trader-timemachine/timemachine.py:24-25].
4. **Trigger Evaluation**: Stops are checked before targets on every bar (a conservative assumption where touching both triggers the stop) [trader-timemachine/SKILL.md:62-63], [trader-timemachine/timemachine.py:26-27].

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["_build_pool()"] -->|Generates 78-bar session ratios| B["pool[slot_j]"]
    B --> C["run_simulation()"]
    C -->|Draws random bar & scales| D["Walk Step loop"]
    D -->|Evaluates stop vs target| E["_check_bar_triggers()"]
    E -->|Records outcome| F["Target First / Stop First / Neither"]
    F --> G["_compute_verdict()"]
```
*Diagram 2: Simulation pipeline executing stochastic path generation and trigger checks.*

Sources: [trader-timemachine/SKILL.md:56-73](), [trader-timemachine/timemachine.py:17-42]()

---

## 3. Input/Output Artifacts & CLI Interface

The module supports multiple command-line interfaces for execution, writing, and ASCII fan-chart rendering [trader-timemachine/SKILL.md:32-40], [trader-timemachine/timemachine.py:8-16].

### Artifact Summary

| File Path | Description |
| --- | --- |
| `trader/plan.json` | Input trade plan containing symbol, date, entry price, entry time/bar, stop rules, targets, and opening range [trader-timemachine/SKILL.md:50]. |
| `trader/timemachine.json` | Output artifact (generated via `--write`) storing simulation results (`mc`), historical backtest stats (`history`), and analytical verdicts [trader-timemachine/SKILL.md:52]. |
| `tests/fixtures/trader-timemachine/TSLA-60d5m.json.gz` | Gzipped test fixture containing 60 days of 5-minute OHLCV chart data for TSLA [tests/fixtures/trader-timemachine/TSLA-60d5m.json.gz:1-1]. |

Sources: [trader-timemachine/SKILL.md:46-53](), [tests/fixtures/trader-timemachine/TSLA-60d5m.json.gz:1-1]()

---

# Page: Earnings Analyst (trader-analyst)

# Earnings Analyst (trader-analyst)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/trader-analyst/companyfacts-CIK0000320193.json](tests/fixtures/trader-analyst/companyfacts-CIK0000320193.json)
- [tests/fixtures/trader-analyst/submissions-CIK0000021344.json](tests/fixtures/trader-analyst/submissions-CIK0000021344.json)
- [trader-analyst/SKILL.md](trader-analyst/SKILL.md)
- [trader-analyst/facts.py](trader-analyst/facts.py)
- [trader-analyst/metrics.example.json](trader-analyst/metrics.example.json)

</details>



## Purpose and Scope

The `trader-analyst` skill parses reported financial data directly from SEC EDGAR via XBRL company facts and submission feeds [trader-analyst/SKILL.md:4-5](). It computes comparative metrics across quarters (revenue, gross/operating/net margins, net income, and diluted EPS) [trader-analyst/SKILL.md:6-8](), detects restatements, derives fourth-quarter figures from full-year 10-K filings [facts.py:26-28](), and aggregates trailing twelve months (TTM) performance into `trader/metrics.json` [trader-analyst/SKILL.md:42-45](). It operates entirely via the Python standard library with no external dependencies [trader-analyst/SKILL.md:25]().

Sources: [trader-analyst/SKILL.md:1-123](), [trader-analyst/facts.py:1-40]()

---

## SEC EDGAR API Endpoints & Authentication

The tool interfaces with three primary SEC endpoints and an archive resolution path [facts.py:17-20]():

| Endpoint Purpose | URL Pattern | Target Data |
|------------------|-------------|-------------|
| Ticker-to-CIK Mapping | `https://www.sec.gov/files/company_tickers.json` | JSON dictionary mapping ticker symbols to CIK identifiers [facts.py:17]() |
| XBRL Company Facts | `https://data.sec.gov/api/xbrl/companyfacts/CIK##########.json` | All XBRL-tagged facts organized by GAAP taxonomy concepts [facts.py:18]() |
| Submissions History | `https://data.sec.gov/submissions/CIK##########.json` | Metadata list of all filings (10-Q, 10-K, 8-K) with accession numbers [facts.py:19]() |
| Filing Archive | `https://www.sec.gov/Archives/edgar/data/<cik>/<accession>/index.json` | Primary documents and exhibit indices (e.g., EX-99.1 press releases) [facts.py:20]() |

### Authentication Requirements
SEC API policies require a valid User-Agent string containing a contact email [facts.py:15-16](). The `user_agent()` function resolves this value from command-line arguments, environment variables (`SEC_USER_AGENT`), or `trader/config.json` (`sec_user_agent`) [facts.py:79-89](). If the string lacks an `@` symbol or matches the placeholder `you@example.com`, execution aborts with a `FactsError` [facts.py:57-60, 87-89]().

Sources: [facts.py:15-60](), [facts.py:79-89]()

---

## Architecture & Core Modules

The implementation centers around `facts.py`, which provides modular extraction routines and a robust HTTP client wrapper [facts.py:1-549]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserCmd["User Query: 'Analyze TSLA earnings'"]
        SkillFront["SKILL.md Frontmatter & Instructions"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        MainExec["main() entrypoint in facts.py"]
        UAValidator["user_agent() validation"]
        DataFetcher["Fetcher class HTTP/Offline client"]
        PeriodBuilder["periods() datetime parsing"]
        ConceptMapper["CONCEPTS dictionary lookup"]
    end

    UserCmd --> MainExec
    SkillFront --> MainExec
    MainExec --> UAValidator
    UAValidator --> DataFetcher
    DataFetcher --> PeriodBuilder
    PeriodBuilder --> ConceptMapper

    style UserCmd fill:#fff,stroke:#000,stroke-width:1px
    style SkillFront fill:#fff,stroke:#000,stroke-width:1px
    style MainExec fill:#fff,stroke:#000,stroke-width:1px
    style UAValidator fill:#fff,stroke:#000,stroke-width:1px
    style DataFetcher fill:#fff,stroke:#000,stroke-width:1px
    style PeriodBuilder fill:#fff,stroke:#000,stroke-width:1px
    style ConceptMapper fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [trader-analyst/SKILL.md:1-123](), [trader-analyst/facts.py:42-156]()

### Key Classes and Functions

- `FactsError`: Custom exception class used for configuration errors, missing offline fixtures, and HTTP failures [facts.py:75-76]().
- `Fetcher`: Manages network rate-limiting (`pause=0.15` seconds between requests), gzip decompression, and offline fixture fallback [facts.py:92-123]().
- `user_agent()`: Validates and retrieves the required SEC User-Agent string [facts.py:79-89]().
- `facts_for()`: Extracts raw fact units for a specific US-GAAP concept [facts.py:131-139]().
- `periods()`: Filters duration facts from 10-Q, 10-K, 20-F, and 40-F forms, prioritizing restatements via accession timestamps (`accn` and `filed` dates) [facts.py:141-156]().

Sources: [trader-analyst/facts.py:75-156]()

---

## Data Flow & Period Derivation

XBRL facts report performance across specific start and end dates [facts.py:141-156](). The analysis pipeline maps GAAP concepts using a prioritized taxonomy dictionary (`CONCEPTS`) [facts.py:62-71]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NLQuery["Request Ticker Metrics & Quarters"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        GetFacts["facts_for(companyfacts, concept)"]
        ExtractPeriods["periods(facts) deduplication"]
        DeriveQ4["10-K Annual minus Sum(10-Q1..3)"]
        OutputJSON["metrics.json output generation"]
    end

    NLQuery --> GetFacts
    GetFacts --> ExtractPeriods
    ExtractPeriods --> DeriveQ4
    DeriveQ4 --> OutputJSON

    style NLQuery fill:#fff,stroke:#000,stroke-width:1px
    style GetFacts fill:#fff,stroke:#000,stroke-width:1px
    style ExtractPeriods fill:#fff,stroke:#000,stroke-width:1px
    style DeriveQ4 fill:#fff,stroke:#000,stroke-width:1px
    style OutputJSON fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [trader-analyst/facts.py:62-71](), [trader-analyst/facts.py:131-156]()

### Handling Derived Fourth Quarters
Companies do not file a standalone fourth-quarter 10-Q [trader-analyst/SKILL.md:61-63](). The engine computes Q4 by taking the full-year 10-K reported figure and subtracting the sum of the first three quarters (`Q1`, `Q2`, `Q3`) [facts.py:26-28](). Derived EPS is approximated due to weighted-average share count variations across periods [facts.py:28]().

Sources: [trader-analyst/SKILL.md:61-63](), [trader-analyst/facts.py:26-28]()

---

## Output Schema: `metrics.example.json`

When executed with `--metrics`, the tool updates `trader/metrics.json` [trader-analyst/SKILL.md:42-45](). The structure conforms to the reference schema demonstrated in `metrics.example.json`:

```json
{
  "as_of": "2026-10-13",
  "companies": [
    {
      "ticker": "AAPL",
      "name": "Apple Inc.",
      "cik": "0000320193",
      "period_end": "2026-06-27",
      "revenue_ttm": 466823000000,
      "net_income_ttm": 128930000000,
      "eps_ttm": 8.71,
      "revenue_growth_yoy": 16.4,
      "eps_growth_yoy": 28.7,
      "net_income_growth_yoy": 27.1,
      "gross_margin": 50.1,
      "operating_margin": 32.6,
      "net_margin": 27.2,
      "source": "SEC XBRL company facts"
    }
  ]
}
```

### Sector Specifics
- **Banks & Insurers**: Financial institutions report interest income and net revenue structures that do not map to standard gross profit concepts. For these entities, gross and operating margins are set to `null` rather than zero [trader-analyst/SKILL.md:69](), [metrics.example.json:31-32]().
- **One-Off Items**: When net income exceeds operating income, non-operating gains or tax items are flagged [trader-analyst/SKILL.md:68]().

Sources: [trader-analyst/SKILL.md:68-69](), [trader-analyst/metrics.example.json:1-85]()

---

## Offline Testing & Fixtures

The test suite exercises the analyst module using cached SEC fixtures located under `tests/fixtures/trader-analyst/` [trader-analyst/SKILL.md:25](), [tests/fixtures/trader-analyst/companyfacts-CIK0000320193.json:1](), [tests/fixtures/trader-analyst/submissions-CIK0000021344.json:1](). When invoked with `--offline <DIR>`, the `Fetcher` loads local JSON payloads without initiating outbound HTTP calls [facts.py:35-37](), [facts.py:97-102]().

Sources: [facts.py:35-37](), [facts.py:97-102](), [tests/fixtures/trader-analyst/companyfacts-CIK0000320193.json:1]()

---

# Page: Pelosi Tracker (trader-pelosi)

# Pelosi Tracker (trader-pelosi)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/trader-pelosi/2026FD.zip](tests/fixtures/trader-pelosi/2026FD.zip)
- [tests/fixtures/trader-pelosi/ptr-20035143.txt](tests/fixtures/trader-pelosi/ptr-20035143.txt)
- [trader-pelosi/SKILL.md](trader-pelosi/SKILL.md)
- [trader-pelosi/ptr.py](trader-pelosi/ptr.py)

</details>



### Purpose and Scope
The `trader-pelosi` skill monitors congressional stock disclosures mandated by the STOCK Act. It interfaces with the U.S. House Clerk's public financial disclosure portal to download annual ZIP archives (`<YEAR>FD.zip`), parse XML index metadata, track Periodic Transaction Reports (PTRs) for specific members of Congress (e.g., Nancy Pelosi), and parse PDF text payloads into structured transaction attributes (asset, owner, transaction type, date, disclosure delay, and amount ranges). 

Sources: `trader-pelosi/SKILL.md:1-15`, `trader-pelosi/ptr.py:1-32`

---

## 1. Architecture and Data Flow

The Pelosi tracker operates entirely within standard Python library constraints (`urllib`, `xml.etree.ElementTree`, `zipfile`, `json`), interacting with remote Clerk endpoints and local JSON state files.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User: 'what is Pelosi buying?'"] --> B["CLI Command: ptr.py index --member pelosi"]
        C["User: 'watch for new PTRs'"] --> D["CLI Command: ptr.py new --member pelosi --read"]
    end

    subgraph "Code Entity Space"
        B --> E["load_index(year, offline)"]
        D --> F["load_state(path)"]
        E --> G["download(INDEX_URL)"]
        G --> H["read_index_bytes(data)"]
        H --> I["parse_index(xml_bytes, year)"]
        I --> J["select(rows, members, kind, since)"]
        D --> K["fetch(doc_id)"]
        K --> L["parse(ptr_text, filed, json_out)"]
        L --> M["trader/state/pelosi.json"]
    end

    Sources: ["trader-pelosi/SKILL.md:36-95", "trader-pelosi/ptr.py:48-134"]
```

Sources: `trader-pelosi/SKILL.md:36-95`, `trader-pelosi/ptr.py:48-134`

---

## 2. Remote Endpoints and Artifact Schema

The module targets specific Clerk resources and generates local persistence files:

- **Index Archive URL**: `https://disclosures-clerk.house.gov/public_disc/financial-pdfs/%d%s.zip` `[trader-pelosi/ptr.py:48]()`
- **PTR PDF URL**: `https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/%d/%s.pdf` `[trader-pelosi/ptr.py:49]()`
- **Annual/Other Disclosure URL**: `https://disclosures-clerk.house.gov/public_disc/financial-pdfs/%d/%s.pdf` `[trader-pelosi/ptr.py:50]()`
- **State File**: `trader/state/pelosi.json` (tracks seen `DocID` values to prevent duplicate alerts) `[trader-pelosi/SKILL.md:41-42]()`
- **Downloaded PDFs**: Stored under `trader/state/ptr-pdfs/` `[trader-pelosi/SKILL.md:42]()`

Sources: `trader-pelosi/SKILL.md:36-44`, `trader-pelosi/ptr.py:48-51`

---

## 3. Core Implementation in `ptr.py`

### Index Ingestion and Parsing
The index ZIP contains an XML file (`<YEAR>FD.xml`) detailing all member submissions for the year. `load_index()` handles fetching and fallback to local fixtures (`--offline`) via `read_index_bytes()` and `parse_index()`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["load_index()"] --> B{"offline param provided?"}
        B -- Yes --> C["Open local file path"]
        B -- No --> D["download(INDEX_URL)"]
        C --> E["read_index_bytes()"]
        D --> E
        E --> F{"Starts with b'PK'?"}
        F -- Yes --> G["zipfile.ZipFile.read() XML"]
        F -- No --> H["Return raw bytes"]
        G --> I["parse_index(xml_bytes, year)"]
        H --> I
        I --> J["ET.fromstring(xml_bytes)"]
        J --> K["Iterate <Member> elements"]
        K --> L["Construct filing dict & sort desc"]
    end

    Sources: ["trader-pelosi/ptr.py:93-134"]
```

Sources: `trader-pelosi/ptr.py:93-134`

### Member Filtering & Date Normalization
Filings are filtered against member query strings using `member_match()` and dates are standardized via `iso()`.

- `iso(mdy)`: Converts dates like `'08/21/2026'` into ISO format (`'2026-08-21'`), adjusting two-digit years to `20xx`. `[trader-pelosi/ptr.py:68-79]()`
- `member_match(row, member)`: Evaluates strings like `"pelosi"`, `"Nancy Pelosi"`, or `"Pelosi, Nancy"` against filing metadata (`row["last"]`, `row["first"]`). `[trader-pelosi/ptr.py:136-148]()`
- `select(rows, members, kind, since)`: Filters rows by filing type (`kind="P"` for Periodic Transaction Reports), date thresholds (`since`), and matched members. `[trader-pelosi/ptr.py:151-161]()`

Sources: `trader-pelosi/ptr.py:68-161`

---

## 4. Disclosure Data Structure & Parsing Fixtures

PTR text documents (extracted via `pdftotext -layout` or read directly) contain tabular asset rows. For example, filing ID `#20035143` reflects transactions by Hon. Nancy Pelosi's spouse (Paul Pelosi) in Bloom Energy Corp (`BE`) and Intel Corp (`INTC`) option contracts and common stock.

```json
{
  "doc_id": "20035143",
  "type": "P",
  "type_name": "Periodic Transaction Report",
  "name": "Hon. Nancy Pelosi",
  "district": "CA11",
  "year": 2026,
  "filed": "2026-08-21"
}
```

Sample row entry from text fixtures (`tests/fixtures/trader-pelosi/ptr-20035143.txt`):
```text
          SP          Bloom Energy Corporation Class A         P                07/24/2026 07/24/2026            $1,000,001 -
                      Common Stock (BE) [ST]                                                                     $5,000,000
                      F      S      : New
                      D           : Purchased 10,000 shares.
```

Sources: `tests/fixtures/trader-pelosi/ptr-20035143.txt`, `trader-pelosi/SKILL.md:96-107`

---

## 5. Senate Disclosures and Safety Constraints

### The Senate Manual Route
Senate financial disclosures reside at `https://efdsearch.senate.gov`, which requires interactive legal agreement acknowledgement before search queries can execute. Because programmatic bypass of legal disclaimers violates safety bounds, the skill implements a manual workflow:
1. User opens `https://efdsearch.senate.gov/search/` and accepts terms manually. `[trader-pelosi/SKILL.md:121-126]()`
2. User executes search for Periodic Transactions and locates filings. `[trader-pelosi/SKILL.md:127-128]()`
3. User pastes table data or text snippets into chat for structured markdown/JSON formatting. `[trader-pelosi/SKILL.md:130-133]()`

### Safety Boundaries
- **No Inside Information**: Disclosures arrive 30–45 days post-trade; they represent retrospective public filings rather than actionable predictive signals. `[trader-pelosi/SKILL.md:24-27]()`
- **Range Amounts**: Dollar amounts are retained as recorded ranges (e.g., `"$1,000,001 - $5,000,000"`), never flattened to exact point estimates. `[trader-pelosi/SKILL.md:51()`]
- **Execution Separation**: `trader-pelosi` never executes orders or copies option contracts automatically. Downstream execution requires passing through `/trader-scanner`, `/trader-entry`, `/trader-budget`, `/trader-risk`, and explicit human confirmation in `/trader-broker`. `[trader-pelosi/SKILL.md:112-116()`, `trader-pelosi/SKILL.md:135-150()`]`

Sources: `trader-pelosi/SKILL.md:24-27`, `trader-pelosi/SKILL.md:51`, `trader-pelosi/SKILL.md:112-150`

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/_load.py](tests/_load.py)
- [tests/test_repo.py](tests/test_repo.py)

</details>



The testing infrastructure provides an offline, deterministic test suite for the `day-trader-skill` repository. It verifies repository structure, frontmatter compliance, Python 3.8 compatibility, safety rules, and per-skill logic without making live network requests or executing real trades. 

For deep technical details, explore the child pages:
- Test Harness & Module Loading: See [Test Harness & Module Loading](#4.1).
- Per-Skill Test Modules: See [Per-Skill Test Modules](#4.2).
- Fixture Catalog: See [Fixture Catalog](#4.3).

```mermaid
graph TD
    sub-topic-4-1["Test Harness & Module Loading"] --> tests_load_py["tests/_load.py"]
    sub-topic-4-1 --> tests_test_repo_py["tests/test_repo.py"]
    sub-topic-4-2["Per-Skill Test Modules"] --> skill_tests["tests/test_*.py"]
    sub-topic-4-3["Fixture Catalog"] --> fixtures_dir["tests/fixtures/"]
    
    tests_test_repo_py --> check_skills["Repo.test_eleven_skill_folders_at_the_root()"]
    tests_load_py --> load_func["load(folder, name)"]

    classDef default stroke:#000,fill:none;
```
*Sources: `tests/_load.py:1-16` [tests/_load.py:1-15](), `tests/test_repo.py:35-140` [tests/test_repo.py:35-139]()*

---

## 4.1 Test Harness & Module Loading

Because skill directories contain hyphens (e.g., `trader-scanner`), standard python imports cannot resolve them directly. The test harness provides `tests/_load.py` using `importlib.util` to dynamically load Python scripts from hyphenated folders [tests/_load.py:1-15](). 

Repository-level tests (`tests/test_repo.py`) enforce structural rules, validating that all eleven core skills exist at the root, frontmatter descriptions meet length requirements, safety rules ("not financial advice") are present, and no Python 3.9+ syntax or banned v1-only skills remain [tests/test_repo.py:35-139]().

For details, see [Test Harness & Module Loading](#4.1).

*Sources: `tests/_load.py:1-16` [tests/_load.py:1-15](), `tests/test_repo.py:35-140` [tests/test_repo.py:35-139]()*

---

## 4.2 Per-Skill Test Modules

Each trading pipeline stage and research component possesses a corresponding test script under `tests/`. These modules test unit operations such as chart parsing, risk check evaluations, stop/target generation, and Monte Carlo trade replays using isolated static fixtures.

For details, see [Per-Skill Test Modules](#4.2).

*Sources: `tests/test_repo.py:8-16` [tests/test_repo.py:8-16]()*

---

## 4.3 Fixture Catalog

The `tests/fixtures/` directory stores static payloads representing external market data, filings, and error cases. These include Yahoo Finance chart JSON, Stooq daily CSV files, SEC XBRL/XML filings, and gzipped historical bar archives. N/D (No Data) and edge-case malformed structures are also cataloged here to test resilience.

For details, see [Fixture Catalog](#4.3).

*Sources: `tests/test_repo.py:89-89` [tests/test_repo.py:89-89]()*

---

# Page: Test Harness & Module Loading

# Test Harness & Module Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/_load.py](tests/_load.py)
- [tests/test_repo.py](tests/test_repo.py)

</details>



## Purpose and Scope
This page details the test harness implementation and repository structural validation mechanisms used across the `day-trader-skill` codebase. Specifically, it covers the `tests/_load.py` importlib loader designed to import Python modules from hyphenated skill directories [tests/_load.py:1-15]() and the repository-level lint and structure test suite defined in `tests/test_repo.py` [tests/test_repo.py:1-139]().

---

## The Module Loader (`tests/_load.py`)
Because the skill folders contain hyphens (e.g., `trader-scanner`, `trader-budget`), standard Python dot-notation imports fail due to syntax restrictions on identifiers containing hyphens. To bypass this restriction during testing, the test suite uses a dedicated loader utility located at `tests/_load.py` [tests/_load.py:1-15]().

The `load(folder, name)` function programmatically constructs a file path to the target module script, creates an abstract syntax module specification via `importlib.util.spec_from_file_location()`, and executes the module in its own namespace [tests/_load.py:10-15]().

```mermaid
graph TD
    A["Caller requesting module"] -->|"load(folder, name)"| B["tests/_load.py:load()"]
    B -->|"os.path.join(ROOT, folder, name + '.py')"| C["Absolute Path Resolution"]
    C -->|"importlib.util.spec_from_file_location('trader_' + name, path)"| D["Module Spec Creation"]
    D -->|"importlib.util.module_from_spec(spec)"| E["Module Instance"]
    E -->|"spec.loader.exec_module(mod)"| F["Executed Module Object (mod)"]

    style A fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Data flow of the `tests/_load.py` module loader bridging hyphenated folder paths to Python module execution.*

Sources: [tests/_load.py:1-15]()

---

## Repository Linting & Structural Test Suite (`tests/test_repo.py`)
Repository consistency, manifest correctness, safety requirements, and environment constraints are enforced by `tests/test_repo.py` [tests/test_repo.py:1-139](). The test suite is encapsulated in the `Repo` test case class inheriting from `unittest.TestCase` [tests/test_repo.py:35-139]().

### Core Structural Validations
* **Skill Folder Layout**: `test_eleven_skill_folders_at_the_root()` verifies that exactly 11 expected skill directories with valid `SKILL.md` files exist at the repository root [tests/test_repo.py:36-39]().
* **Manifest Verification**: `test_plugin_manifest_points_at_the_root_skills()` ensures `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` correctly specify plugin names, versions, and root directories [tests/test_repo.py:60-70]().
* **Frontmatter & Safety Rules**: `test_frontmatter_name_and_description()` checks frontmatter block integrity [tests/test_repo.py:45-52](), while `test_order_path_skills_carry_the_safety_rule()` confirms that all skills along the order pipeline include the mandatory `"not financial advice"` safety string [tests/test_repo.py:53-59]().

### Environment & Compatibility Constraints
* **Python 3.8 Compatibility**: `test_every_tool_runs_on_python_3_8()` parses every Python file in the repository to prevent the introduction of Python 3.9+ features (such as `zoneinfo`, `match` statements, `.removeprefix()`, `.removesuffix()`, or generic type subscripting like `list[`) [tests/test_repo.py:103-120]().
* **Trading Defaults**: `test_day_trading_limits_ship_in_the_example_config()` and `test_paper_trading_is_the_default()` validate that `trader-budget/config.example.json` enforces safety limits (such as `require_stop: True`, `paper: True`, and mandatory max loss thresholds) [tests/test_repo.py:121-137]().

```mermaid
graph TD
    A["unittest.TestCase"] --> B["Repo [tests/test_repo.py:35]"]
    B --> C["test_eleven_skill_folders_at_the_root [tests/test_repo.py:36]"]
    B --> D["test_frontmatter_name_and_description [tests/test_repo.py:45]"]
    B --> E["test_order_path_skills_carry_the_safety_rule [tests/test_repo.py:53]"]
    B --> F["test_plugin_manifest_points_at_the_root_skills [tests/test_repo.py:60]"]
    B --> G["test_every_tool_runs_on_python_3_8 [tests/test_repo.py:103]"]
    B --> H["test_day_trading_limits_ship_in_the_example_config [tests/test_repo.py:121]"]

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Structure of the `Repo` test class validating repository layout, safety rules, and Python version compatibility.*

Sources: [tests/test_repo.py:1-139]()

---

# Page: Per-Skill Test Modules

# Per-Skill Test Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_alerts.py](tests/test_alerts.py)
- [tests/test_analyst.py](tests/test_analyst.py)
- [tests/test_broker.py](tests/test_broker.py)
- [tests/test_budget.py](tests/test_budget.py)
- [tests/test_entry.py](tests/test_entry.py)
- [tests/test_exit.py](tests/test_exit.py)
- [tests/test_news.py](tests/test_news.py)
- [tests/test_pelosi.py](tests/test_pelosi.py)
- [tests/test_risk.py](tests/test_risk.py)
- [tests/test_scanner.py](tests/test_scanner.py)
- [tests/test_timemachine.py](tests/test_timemachine.py)

</details>



## Purpose and Scope

This page provides a technical walkthrough of the per-skill test modules located in the `tests/` directory of the `day-trader-skill` repository. Each test module isolates a specific trade pipeline stage, discovery tool, execution controller, or analytical research component. They use Python's standard `unittest` framework alongside offline data fixtures to verify deterministic calculations, edge cases, date/time logic, and CLI interactions without external network dependencies.

Sources: `tests/test_scanner.py` [tests/test_scanner.py:1-13()], `tests/test_news.py` [tests/test_news.py:1-11()]

---

## 1. Discovery Tests: Scanner & News

The discovery phase tests validate symbol directory ingestion, filtering rules, spark quote parsing, and news feed transformations.

### Chart Scanner (`test_scanner.py`)
`tests/test_scanner.py` exercises `trader-scanner/scan.py`. It tests the `Universe` test class to verify classification rules for NASDAQ symbol files (`trader-scanner/scan.py` integration via `test_scanner.py`) [tests/test_scanner.py:55-114](). It ensures test issues, ETFs, warrants, units, preferred stocks, and common stocks are correctly filtered or kept. It also tests timezone handling, DST shifts, and spark-based intraday wall-clock scans [tests/test_scanner.py:115-137]().

### News Monitor (`test_news.py`)
`tests/test_news.py` exercises `trader-news/news.py`. It verifies Yahoo RSS XML feed parsing (`news.parse_rss`), SEC Atom 8-K filings (`news.parse_sec_atom`), symbol touching, deduplication (`news.dedupe`), and CLI dry-run flags [tests/test_news.py:28-136]().

```mermaid
graph TD
    A["NaturalLanguage:ScannerAndNews"] --> B["CodeFile:tests/test_scanner.py"]
    A --> C["CodeFile:tests/test_news.py"]
    B --> D["Class:Universe [tests/test_scanner.py:55]"]
    B --> E["Class:Spark [tests/test_scanner.py:134]"]
    C --> F["Class:Feeds [tests/test_news.py:28]"]
    C --> G["Class:Check [tests/test_news.py:85]"]
```
Sources: `tests/test_scanner.py` [tests/test_scanner.py:55-137](), `tests/test_news.py` [tests/test_news.py:28-136]()

---

## 2. Execution Timing & Exit Planning Tests: Entry & Exit

These modules validate breakout detection, opening range calculations, and stop/target price level derivations.

### Entry Timer (`test_entry.py`)
`tests/test_entry.py` validates `trader-entry/entry.py`. The `TheReel` test class evaluates 5-minute bar series for TSLA to confirm breakout triggering times, bar index indexing, and volume confirmation checks [tests/test_entry.py:81-163]().

### Exit Planner (`test_exit.py`)
`tests/test_exit.py` tests `trader-exit/exit.py`. The `Math` test class checks opening-range midpoint stops (`or-mid`), ATR-based stops, risk-to-reward ratios (`1R`, `2R`), and rounding rules [tests/test_exit.py:46-135]().

Sources: `tests/test_entry.py` [tests/test_entry.py:81-163](), `tests/test_exit.py` [tests/test_exit.py:46-135]()

---

## 3. Sizing, Risk & Broker Execution Tests

Capital allocation, rule validation, and bracket order rendering are tested via budget, risk, and broker test suites.

### Budget Manager (`test_budget.py`)
`tests/test_budget.py` tests `trader-budget/size.py`. It confirms position sizing against account buffers, max position limits, and max-loss-per-trade bounds [tests/test_budget.py:76-146]().

### Risk Manager (`test_risk.py`)
`tests/test_risk.py` evaluates `trader-risk/check.py`. It runs PASS/BLOCK assertions on orders, tests PDT guard constraints, checks stop requirement enforcement, and verifies fingerprint matching between broker and risk modules [tests/test_risk.py:89-138]().

### Order Executor (`test_broker.py`)
`tests/test_broker.py` tests `trader-broker/ticket.py`. It validates natural language confirmation parsing (`ExplicitYes`), plain English ticket renderings (`TicketShape`), and the multi-step approval workflow [tests/test_broker.py:41-151]().

```mermaid
graph TD
    A["NaturalLanguage:SizingRiskBroker"] --> B["CodeFile:tests/test_budget.py"]
    A --> C["CodeFile:tests/test_risk.py"]
    A --> D["CodeFile:tests/test_broker.py"]
    B --> E["Class:TheReel [tests/test_budget.py:76]"]
    C --> F["Class:TheReel [tests/test_risk.py:89]"]
    D --> G["Class:ExplicitYes [tests/test_broker.py:41]"]
    D --> H["Class:TicketShape [tests/test_broker.py:70]"]
```
Sources: `tests/test_budget.py` [tests/test_budget.py:76-146](), `tests/test_risk.py` [tests/test_risk.py:89-138](), `tests/test_broker.py` [tests/test_broker.py:41-151]()

---

## 4. Monitoring & Research Tests

Non-pipeline analytical skills and monitoring components are covered by alerts, analyst, pelosi, and timemachine tests.

### Price Alerts (`test_alerts.py`)
`tests/test_alerts.py` tests `trader-alerts/alerts.py`. It verifies NYSE holiday schedules, Daylight Saving Time offsets, Yahoo/Stooq quote parsing, and quote error handling [tests/test_alerts.py:45-134]().

### Earnings Analyst (`test_analyst.py`)
`tests/test_analyst.py` tests `trader-analyst/facts.py`. It verifies SEC XBRL companyfacts parsing, TTM (Trailing Twelve Months) metric derivations, and 10-Q/10-K comparisons [tests/test_analyst.py:26-105]().

### Pelosi Tracker (`test_pelosi.py`)
`tests/test_pelosi.py` tests `trader-pelosi/ptr.py`. It validates ZIP archive index loading, member name querying, and STOCK Act periodic transaction report (PTR) parsing [tests/test_pelosi.py:28-149]().

### Time Machine (`test_timemachine.py`)
`tests/test_timemachine.py` tests `trader-timemachine/timemachine.py`. It executes deterministic Monte Carlo replays, verifies bit-for-bit output agreement with reel benchmarks, and evaluates historical session simulations [tests/test_timemachine.py:83-156]().

Sources: `tests/test_alerts.py` [tests/test_alerts.py:45-134](), `tests/test_analyst.py` [tests/test_analyst.py:26-105](), `tests/test_pelosi.py` [tests/test_pelosi.py:28-149](), `tests/test_timemachine.py` [tests/test_timemachine.py:83-156]()

---

# Page: Fixture Catalog

# Fixture Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/trader-alerts/stooq-ZZZZ.csv](tests/fixtures/trader-alerts/stooq-ZZZZ.csv)
- [tests/fixtures/trader-alerts/yahoo-AXP.json](tests/fixtures/trader-alerts/yahoo-AXP.json)
- [tests/fixtures/trader-alerts/yahoo-BAC.json](tests/fixtures/trader-alerts/yahoo-BAC.json)
- [tests/fixtures/trader-alerts/yahoo-GOOGL.json](tests/fixtures/trader-alerts/yahoo-GOOGL.json)
- [tests/fixtures/trader-alerts/yahoo-KO.json](tests/fixtures/trader-alerts/yahoo-KO.json)
- [tests/fixtures/trader-alerts/yahoo-TSLA.json](tests/fixtures/trader-alerts/yahoo-TSLA.json)
- [tests/fixtures/trader-alerts/yahoo-ZZZZ.json](tests/fixtures/trader-alerts/yahoo-ZZZZ.json)
- [tests/fixtures/trader-analyst/000032019326000018/index.json](tests/fixtures/trader-analyst/000032019326000018/index.json)
- [tests/fixtures/trader-analyst/company_tickers.json](tests/fixtures/trader-analyst/company_tickers.json)
- [tests/fixtures/trader-analyst/companyfacts-CIK0000021344.json](tests/fixtures/trader-analyst/companyfacts-CIK0000021344.json)
- [tests/fixtures/trader-analyst/submissions-CIK0000320193.json](tests/fixtures/trader-analyst/submissions-CIK0000320193.json)
- [tests/fixtures/trader-entry/DEMO-1m-synthetic.json](tests/fixtures/trader-entry/DEMO-1m-synthetic.json)
- [tests/fixtures/trader-news/chart-TSLA.json](tests/fixtures/trader-news/chart-TSLA.json)
- [tests/fixtures/trader-news/sec-8-K-0000021344.xml](tests/fixtures/trader-news/sec-8-K-0000021344.xml)
- [tests/fixtures/trader-news/yahoo-AAPL.xml](tests/fixtures/trader-news/yahoo-AAPL.xml)
- [tests/fixtures/trader-news/yahoo-KO.xml](tests/fixtures/trader-news/yahoo-KO.xml)
- [tests/fixtures/trader-news/yahoo-TSLA.xml](tests/fixtures/trader-news/yahoo-TSLA.xml)
- [tests/fixtures/trader-pelosi/ptr-20033725-excerpt.txt](tests/fixtures/trader-pelosi/ptr-20033725-excerpt.txt)
- [tests/fixtures/trader-pelosi/ptr-20035562-excerpt.txt](tests/fixtures/trader-pelosi/ptr-20035562-excerpt.txt)
- [tests/fixtures/trader-pelosi/ptr-20035590.txt](tests/fixtures/trader-pelosi/ptr-20035590.txt)
- [tests/fixtures/trader-scanner/TSLA-5m-live-2026-10-20-1001.json](tests/fixtures/trader-scanner/TSLA-5m-live-2026-10-20-1001.json)
- [tests/fixtures/trader-scanner/daily-spark-2026-10-19.json](tests/fixtures/trader-scanner/daily-spark-2026-10-19.json)
- [tests/fixtures/trader-scanner/spark-3mo-live-2026-10-20.json](tests/fixtures/trader-scanner/spark-3mo-live-2026-10-20.json)
- [tests/fixtures/trader-scanner/symdir/otherlisted.txt](tests/fixtures/trader-scanner/symdir/otherlisted.txt)
- [tests/fixtures/trader-scanner/wall5m-2026-10-19.json.gz](tests/fixtures/trader-scanner/wall5m-2026-10-19.json.gz)

</details>



## Purpose and Scope
This section catalogs the offline test fixtures located under `tests/fixtures/`, detailing their structural schemas, formats (Yahoo chart JSON, Stooq CSV, SEC XML/JSON, gzipped bars), and how edge cases like `N/D` placeholders or delisted symbols are represented. These fixtures isolate unit and integration tests from live network dependencies.

Sources: `tests/fixtures/trader-alerts/stooq-ZZZZ.csv` [tests/fixtures/trader-alerts/stooq-ZZZZ.csv:1-2](), `tests/fixtures/trader-alerts/yahoo-ZZZZ.json` [tests/fixtures/trader-alerts/yahoo-ZZZZ.json:1]()

---

## 1. Fixture Inventory by Skill

The test fixture inventory is organized by pipeline skill subdirectories, matching the internal testing expectations of each module.

| Skill / Domain | Fixture Path | Format | Description |
| :--- | :--- | :--- | :--- |
| **trader-alerts** | `tests/fixtures/trader-alerts/yahoo-AXP.json` [tests/fixtures/trader-alerts/yahoo-AXP.json:1-1]() | JSON | Yahoo Finance daily/intraday quotes for AXP [tests/fixtures/trader-alerts/yahoo-AXP.json:1-1](). |
| **trader-alerts** | `tests/fixtures/trader-alerts/yahoo-ZZZZ.json` [tests/fixtures/trader-alerts/yahoo-ZZZZ.json:1]() | JSON | Delisted/not-found error payload (`"No data found, symbol may be delisted"`) [tests/fixtures/trader-alerts/yahoo-ZZZZ.json:1](). |
| **trader-alerts** | `tests/fixtures/trader-alerts/stooq-ZZZZ.csv` [tests/fixtures/trader-alerts/stooq-ZZZZ.csv:1-2]() | CSV | Stooq missing-data feed containing literal `N/D` strings [tests/fixtures/trader-alerts/stooq-ZZZZ.csv:1-2](). |
| **trader-analyst** | `tests/fixtures/trader-analyst/company_tickers.json` [tests/fixtures/trader-analyst/company_tickers.json:1-16]() | JSON | SEC CIK-to-ticker mapping table [tests/fixtures/trader-analyst/company_tickers.json:1-16](). |
| **trager-analyst** | `tests/fixtures/trader-analyst/companyfacts-CIK0000021344.json` [tests/fixtures/trader-analyst/companyfacts-CIK0000021344.json:1-1]() | JSON | US-GAAP XBRL structural facts for CIK 21344 (Coca-Cola) [tests/fixtures/trader-analyst/companyfacts-CIK0000021344.json:1-1](). |
| **trader-entry** | `tests/fixtures/trader-entry/DEMO-1m-synthetic.json` [tests/fixtures/trader-entry/DEMO-1m-synthetic.json:1-1]() | JSON | Synthetic 1-minute OHLCV bars containing `null` gaps for trigger logic validation [tests/fixtures/trader-entry/DEMO-1m-synthetic.json:1-1](). |
| **trader-scanner** | `tests/fixtures/trader-scanner/wall5m-2026-10-19.json.gz` | Gzip JSON | Compressed multi-ticker 5-minute historical quote archive. |

Sources: `tests/fixtures/trader-alerts/yahoo-AXP.json` [tests/fixtures/trader-alerts/yahoo-AXP.json:1-1](), `tests/fixtures/trader-alerts/yahoo-ZZZZ.json` [tests/fixtures/trader-alerts/yahoo-ZZZZ.json:1](), `tests/fixtures/trader-alerts/stooq-ZZZZ.csv` [tests/fixtures/trader-alerts/stooq-ZZZZ.csv:1-2](), `tests/fixtures/trader-analyst/company_tickers.json` [tests/fixtures/trader-analyst/company_tickers.json:1-16](), `tests/fixtures/trader-analyst/companyfacts-CIK0000021344.json` [tests/fixtures/trader-analyst/companyfacts-CIK0000021344.json:1-1](), `tests/fixtures/trader-entry/DEMO-1m-synthetic.json` [tests/fixtures/trader-entry/DEMO-1m-synthetic.json:1-1]()

---

## 2. Data Format Specifications

### Yahoo Chart JSON Schema
Yahoo Finance fixtures return structural responses containing metadata, timestamps, and indicator quotes. For example, `tests/fixtures/trader-alerts/yahoo-TSLA.json` stores intraday 5-minute bars with opening, high, low, close, and volume arrays [tests/fixtures/trader-alerts/yahoo-TSLA.json:1-1]().

```json
{
  "chart": {
    "result": [
      {
        "meta": {
          "currency": "USD",
          "symbol": "TSLA",
          "regularMarketPrice": 366.475
        },
        "timestamp": [1792416600, 1792416900],
        "indicators": {
          "quote": [
            {
              "open": [357.48, 359.20],
              "high": [362.18, 360.02],
              "low": [354.47, 356.37],
              "close": [359.18, 358.27],
              "volume": [3080684, 964899]
            }
          ]
        }
      }
    ],
    "error": null
  }
}
```

### Stooq CSV Schema
Stooq quotes provide tabular comma-separated values. When a ticker has no trading data or is invalid, fields contain literal string indicators such as `N/D` [tests/fixtures/trader-alerts/stooq-ZZZZ.csv:1-2]().

```csv
Symbol,Date,Time,Open,High,Low,Close,Volume
ZZZZ.US,N/D,N/D,N/D,N/D,N/D,N/D,N/D
```

### SEC XBRL and Submissions JSON
The `trader-analyst` fixtures incorporate Edgar API outputs, such as `submissions-CIK0000320193.json` containing arrays of accession numbers, filing dates, and forms (`10-Q`, `8-K`, `Form 4`) [tests/fixtures/trader-analyst/submissions-CIK0000320193.json:1-471](), alongside structured XBRL metric trees in `companyfacts-CIK0000021344.json` [tests/fixtures/trader-analyst/companyfacts-CIK0000021344.json:1-1]().

Sources: `tests/fixtures/trader-alerts/yahoo-TSLA.json` [tests/fixtures/trader-alerts/yahoo-TSLA.json:1-1](), `tests/fixtures/trader-alerts/stooq-ZZZZ.csv` [tests/fixtures/trader-alerts/stooq-ZZZZ.csv:1-2](), `tests/fixtures/trader-analyst/submissions-CIK0000320193.json` [tests/fixtures/trader-analyst/submissions-CIK0000320193.json:1-471](), `tests/fixtures/trader-analyst/companyfacts-CIK0000021344.json` [tests/fixtures/trader-analyst/companyfacts-CIK0000021344.json:1-1]()

---

## 3. Natural Language Space to Code Entity Space

The following diagrams map fixture file categories and test expectations to their corresponding python modules and parsing routines in the codebase.

### Diagram 1: Fixture-to-Parser Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Stooq CSV Missing Data"]
        B["Yahoo Chart Quote Payload"]
        C["SEC XBRL Company Facts"]
        D["Gzipped 5m Bar Archives"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        E["trader/alerts.py"]
        F["trader/analyst.py"]
        G["trader/scanner.py"]
        H["tests/_load.py"]
    end

    A -->|"parsed by"| E
    B -->|"parsed by"| E
    C -->|"parsed by"| F
    D -->|"ingested by"| G
    H -->|"loads fixtures into"| E
    H -->|"loads fixtures into"| F
    H -->|"loads fixtures into"| G

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources: `tests/fixtures/trader-alerts/stooq-ZZZZ.csv` [tests/fixtures/trader-alerts/stooq-ZZZZ.csv:1-2](), `tests/fixtures/trader-analyst/companyfacts-CIK0000021344.json` [tests/fixtures/trader-analyst/companyfacts-CIK0000021344.json:1-1]()

---

## 4. N/D and Edge Case Handling

The test suite explicitly asserts behavior against anomaly fixtures:
1. **Delisted Symbols**: Yahoo returns an error dictionary rather than a result array, as seen in `tests/fixtures/trader-alerts/yahoo-ZZZZ.json`:
   ```json
   {"chart":{"result":null,"error":{"code":"Not Found","description":"No data found, symbol may be delisted"}}}
   ```
2. **Missing Stooq Fields**: `tests/fixtures/trader-alerts/stooq-ZZZZ.csv` verifies that quote parsers gracefully handle `N/D` string tokens without raising type conversion exceptions [tests/fixtures/trader-alerts/stooq-ZZZZ.csv:1-2]().
3. **Synthetic Bar Gaps**: `tests/fixtures/trader-entry/DEMO-1m-synthetic.json` includes `null` entries within the price and volume arrays to test entry timer resilience against missing minute bars [tests/fixtures/trader-entry/DEMO-1m-synthetic.json:1-1]().

### Diagram 2: Edge Case Test Execution Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        X1["Stooq N/D CSV"]
        X2["Yahoo Not Found JSON"]
        X3["Synthetic Null-Bar JSON"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        P1["alerts.py check_quote"]
        P2["entry.py evaluate_triggers"]
        T["tests/test_alerts.py & test_entry.py"]
    end

    X1 -->|"read_stooq"| P1
    X2 -->|"parse_yahoo"| P1
    X3 -->|"load_bars"| P2
    P1 -->|"assert fallback"| T
    P2 -->|"assert skip_gap"| T

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources: `tests/fixtures/trader-alerts/stooq-ZZZZ.csv` [tests/fixtures/trader-alerts/stooq-ZZZZ.csv:1-2](), `tests/fixtures/trader-alerts/yahoo-ZZZZ.json` [tests/fixtures/trader-alerts/yahoo-ZZZZ.json:1](), `tests/fixtures/trader-entry/DEMO-1m-synthetic.json` [tests/fixtures/trader-entry/DEMO-1m-synthetic.json:1-1]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trader-risk/SKILL.md](trader-risk/SKILL.md)
- [trader-timemachine/SKILL.md](trader-timemachine/SKILL.md)

</details>



## Purpose and Scope

This section defines the key financial, architectural, and operational terms used across the `day-trader-skill` repository. It provides technical definitions, contextual mechanics within the 11-skill day-trading pipeline, and pointers to the relevant code entities, skill manifests, and artifact files.

Sources: [README.md:1-134](), [trader-risk/SKILL.md:1-122](), [trader-timemachine/SKILL.md:1-123]()

---

## Core Trading & Simulation Concepts

### Opening Range Breakout (ORB)
A day-trading momentum strategy where a trader enters a position when the asset's price breaks above or below the high or low of its opening price range (e.g., the first 15 minutes of the trading session from 9:30 AM to 9:45 AM ET). The `trader-scanner` skill evaluates the universe for these breakouts, and `trader-entry` monitors candles bar-by-bar to detect the trigger condition [README.md:64-98].

Sources: [README.md:64-98]()

### Pattern Day Trader Guard (PDT Guard)
A risk-management setting designed to track and restrict accounts from triggering the regulatory pattern day trading violation threshold (traditionally executing 4 or more day trades within a rolling 5-business-day window in a margin account). Implemented in `trader-risk/check.py`, the `pdt_guard` rule counts buy-and-sell round trips and pending intraday entries [trader-risk/SKILL.md:94-99].

Sources: [trader-risk/SKILL.md:94-99]()

### Bracket Order
An advanced composite order structure consisting of a primary entry order accompanied by two simultaneous conditional exit orders: a stop-loss order to cap downside risk and a take-profit target order to lock in gains. Constructed by `trader-budget` and validated by `trader-risk` before manual confirmation in `trader-broker` [README.md:109-119, trader-risk/SKILL.md:64-73].

Sources: [README.md:109-119](), [trader-risk/SKILL.md:64-73]()

### R Multiple
A standardized measure of trade risk where $1\text{R}$ equals the initial risk per share (the absolute difference between the entry price and the stop-loss price). Targets and outcomes are expressed in multiples of R (e.g., a $2\text{R}$ target is twice the distance of the risk) [trader-timemachine/SKILL.md:68-71].

Sources: [trader-timemachine/SKILL.md:68-71]()

### Paper Trading
The default execution mode of the broker interface (`trader-broker`), which routes all approved orders to a simulated brokerage environment rather than risking real capital. Explicitly enforced via the Alpaca Model Context Protocol (MCP) configuration [README.md:16-17, 116-117].

Sources: [README.md:16-17, 116-117]()

### Time Machine
A Monte Carlo simulation engine (`trader-timemachine`) that replays a proposed trade setup 10,000 times using historical 5-minute bar distributions from the past 60 sessions, combined with a historical backtest of the rule across past sessions, outputting statistical odds (target first vs. stop first) [README.md:100-108, trader-timemachine/SKILL.md:4-15].

Sources: [README.md:100-108](), [trader-timemachine/SKILL.md:4-15]()

### N/D (Not Determined / Edge Case)
A sentinel or fallback notation used when data fields (such as specific ratios, filings, or price metrics) cannot be computed due to missing ticks, incomplete market hours, or unparsed XML/JSON structures in analytical modules like `trader-analyst`.

Sources: [README.md:1-134]()

---

## Data Formats, Artifacts & Infrastructure

### Model Context Protocol (MCP)
An open protocol enabling AI models to securely connect to external tools and data sources. In this codebase, the primary MCP integration is used by `trader-broker` to interface with the Alpaca API for paper trading execution [README.md:116-119].

Sources: [README.md:116-119]()

### XBRL (Extensible Business Reporting Language)
An XML-based standard for business reporting used by SEC EDGAR. The `trader-analyst` skill parses XBRL-formatted `companyfacts` and submissions to extract fundamental earnings metrics [README.md:73].

Sources: [README.md:73]()

### CIK (Central Index Key)
A 10-digit numeric identifier assigned by the Securities and Exchange Commission (SEC) to individuals and entities that file disclosures. Used by `trader-news` and `trader-analyst` to map ticker symbols to their official EDGAR filing feeds [README.md:65, 73].

Sources: [README.md:65, 73]()

### OHLCV
Open, High, Low, Close, and Volume. The standard 5-minute and daily bar data components ingested from Yahoo Finance and Stooq by the scanner, entry timer, and time machine modules [README.md:6-7, 100-103].

Sources: [README.md:6-7, 100-103]()

### Stooq
A public financial data provider used alongside Yahoo Finance as a secondary source for historical quotes, CSV series, and price validation within `trader-alerts` and analytical routines [README.md:130-134].

Sources: [README.md:130-134]()

### plan.json
The central trade specification artifact generated by `trader-exit` containing the symbol, session date, entry price, entry time/bar, stop price, stop rule, target price, target R-multiple, and opening range boundaries. Consumed downstream by `trader-timemachine`, `trader-budget`, and `trader-risk` [trader-timemachine/SKILL.md:50].

Sources: [trader-timemachine/SKILL.md:50]()

### orders.json
The structured JSON batch file generated by `trader-budget` containing proposed bracket orders, quantities, side, and limits. Validated by `trader-risk` before being handed off to `trader-broker` [trader-risk/SKILL.md:42].

Sources: [trader-risk/SKILL.md:42]()

### Symbol Directory
The curated list of US stock and ETF ticker symbols (e.g., ingested from Nasdaq Trader's lists covering ~5,900 tickers) that populates the scanning universe for `trader-scanner` [README.md:6, 129].

Sources: [README.md:6, 129]()

### Public Trading Records (PTR)
House Clerk stock-trade disclosure ZIP archives and filings parsed by `trader-pelosi` to track congressional stock transactions under the STOCK Act [README.md:74].

Sources: [README.md:74]()

### Skill
An encapsulated Claude Code capability folder containing a `SKILL.md` frontmatter definition, a standalone standard-library Python CLI script, and configuration examples (`*.example.json`) with zero external dependencies [README.md:50-58].

Sources: [README.md:50-58]()

---

## Architectural Mapping Diagrams

The following diagrams bridge natural language trading concepts and data artifacts to their precise code entities and script paths within the repository.

### Diagram 1: Natural Language Execution Pipeline to Python Modules

```mermaid
graph TD
    A[""ScannerNL:ChartScanner""] --> B[""trader-scanner/scan.py""]
    C[""EntryTimerNL:BarWatcher""] --> D[""trader-entry/entry.py""]
    E[""ExitPlannerNL:StopTargetPlan""] --> F[""trader-exit/exit.py""]
    G[""TimeMachineNL:MonteCarloReplay""] --> H[""trader-timemachine/timemachine.py""]
    I[""RiskManagerNL:Gatekeeper""] --> J[""trader-risk/check.py""]
    K[""OrderExecutorNL:AlpacaBroker""] --> L[""trader-broker/ticket.py""]

    subgraph "NaturalLanguageSpace"
        A
        C
        E
        G
        I
        K
    end

    subgraph "CodeEntitySpace"
        B
        D
        F
        H
        J
        L
    end
```

Sources: [README.md:64-72](), [trader-risk/SKILL.md:31-36](), [trader-timemachine/SKILL.md:32-40]()

### Diagram 2: Data Artifacts Mapping

```mermaid
graph LR
    A[""PlanArtifact:trader/plan.json""] --> B[""trader-timemachine/timemachine.py""]
    C[""OrdersArtifact:trader/orders.json""] --> D[""trader-risk/check.py""]
    E[""ConfigArtifact:trader/config.json""] --> F[""trader-risk/check.py""]
    G[""StateArtifact:trader/state/broker.json""] --> H[""trader-risk/check.py""]

    subgraph "DataArtifacts"
        A
        C
        E
        G
    end

    subgraph "ConsumingScripts"
        B
        D
        F
        H
    end
```

Sources: [trader-risk/SKILL.md:40-48](), [trader-timemachine/SKILL.md:46-53]()