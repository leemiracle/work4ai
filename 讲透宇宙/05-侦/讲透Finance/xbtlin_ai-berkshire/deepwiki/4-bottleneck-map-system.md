<!-- source: DeepWiki mcp.deepwiki.com · repo xbtlin/ai-berkshire · page 4 Bottleneck Map System · fetched 2026-11-12 -->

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

