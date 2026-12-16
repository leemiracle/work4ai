<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/E-CommerceBench · page 5 Data & Evaluation · fetched 2026-11-18 -->

# Data & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/products.csv](data/products.csv)
- [evaluation/__init__.py](evaluation/__init__.py)

</details>



## Purpose and Scope

The Data & Evaluation module governs the static market initialization assets and the downstream performance analytics for the E-Commerce Bench codebase. This page provides a high-level architectural overview of how static catalog data populates the simulation environment and how runtime logs are processed into leaderboard metrics. 

For granular details on specific file schemas, configuration parameters, and script execution flags, refer to the child pages:
- [Market Datasets](#5.1)
- [Evaluation Scripts](#5.2)

Sources: `[data/products.csv:1-37](), [evaluation/__init__.py:1-1]()`

---

## 5.1 Market Datasets

The simulation relies on structured CSV datasets that establish the macroeconomic baseline, catalog offerings, supplier networks, categories, store archetypes, promotions, and time-based events. These files reside within the repository data directories and serve as the foundational parameters loaded during environment initialization.

For comprehensive documentation regarding product listings, supplier parameters, category hierarchies, store type configurations (`store_type_config.py`), promotion matrices, and event schedules, see [Market Datasets](#5.1).

```mermaid
graph TD
    A["CSVDataAssets"] -->|"data/products.csv"| B["EcommerceEnv"]
    B -->|"StoreTypeConfigs"| C["MarketSimulation"]
    
    style A fill:none,stroke:#000,stroke-width:1px;
    style B fill:none,stroke:#000,stroke-width:1px;
    style C fill:none,stroke:#000,stroke-width:1px;
```

Sources: `[data/products.csv:1-37]()`

---

## 5.2 Evaluation Scripts

To assess agent performance across 365-day merchant episodes, the repository provides offline analysis and visualization scripts. These utilities parse transaction logs, wallet balances, chatbox interactions, and inventory states to generate financial summaries and comparative run metrics.

For step-by-step usage instructions on balance plotting (`plot_daily_balance`), multi-run comparisons (`compare_runs`), chat log extraction (`extract_chatbox`), and expected log formats, see [Evaluation Scripts](#5.2).

```mermaid
graph TD
    D["SimulationLogs"] -->|"evaluation/__init__.py"| E["AnalysisScripts"]
    E -->|"MetricsAndPlots"| F["PerformanceLeaderboard"]
    
    style D fill:none,stroke:#000,stroke-width:1px;
    style E fill:none,stroke:#000,stroke-width:1px;
    style F fill:none,stroke:#000,stroke-width:1px;
```

Sources: `[evaluation/__init__.py:1-1]()`

---

