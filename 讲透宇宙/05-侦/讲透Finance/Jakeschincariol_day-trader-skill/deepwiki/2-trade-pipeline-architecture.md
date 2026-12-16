<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/day-trader-skill · page 2 Trade Pipeline Architecture · fetched 2026-11-12 -->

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

