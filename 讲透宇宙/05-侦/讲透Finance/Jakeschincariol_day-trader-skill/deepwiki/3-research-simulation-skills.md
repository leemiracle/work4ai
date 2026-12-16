<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/day-trader-skill · page 3 Research & Simulation Skills · fetched 2026-11-12 -->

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

