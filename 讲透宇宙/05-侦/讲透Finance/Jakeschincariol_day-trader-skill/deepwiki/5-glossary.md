<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/day-trader-skill · page 5 Glossary · fetched 2026-11-12 -->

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