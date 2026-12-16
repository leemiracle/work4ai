<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/data-formulator · page 10 Examples and Tutorials · fetched 2026-11-19 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/df_gas_prices.json](public/df_gas_prices.json)
- [public/df_global_energy.json](public/df_global_energy.json)
- [public/df_movies.json](public/df_movies.json)
- [public/df_stock_prices_live.json](public/df_stock_prices_live.json)
- [public/df_unemployment.json](public/df_unemployment.json)
- [src/views/ExampleSessions.tsx](src/views/ExampleSessions.tsx)

</details>



This section provides step-by-step tutorials demonstrating common workflows and advanced features in Data Formulator. Each tutorial walks through a complete scenario, mapping user actions to specific system components, backend routes, and data structures.

For details on the initial setup, see [Installation](#2.1) and [Configuration](#2.3).

---

## Prerequisites and Setup

Before starting these tutorials, ensure you have:

1.  **Data Formulator installed** via `pip install data_formulator` or from source.
2.  **LLM API configured** with at least one model provider (OpenAI, Azure, Anthropic, or Ollama) [src/views/ConfigurationPanel.tsx:50-80]().
3.  **API keys stored** in `api-keys.env` or entered through the `ModelSelectionDialog` [src/components/ModelSelectionDialog.tsx:20-45]().

To verify your setup, run the server and navigate to `http://localhost:5000`. Confirm you can access the **Example Sessions** provided in the landing view [src/views/ExampleSessions.tsx:85-126]().

---

## Basic Workflow Tutorial (#10.1)

This tutorial walks through a complete workflow from loading data to creating visualizations and generating reports using the `AnalystAgent`.

### Overview: Seven-Stage Pipeline

```mermaid
graph LR
    A["Stage 1:<br/>Upload CSV"]
    B["Stage 2:<br/>Load to Workspace"]
    C["Stage 3:<br/>Browse Fields"]
    D["Stage 4:<br/>Create Chart"]
    E["Stage 5:<br/>Derive Data"]
    F["Stage 6:<br/>Refine & Customize"]
    G["Stage 7:<br/>Generate Report"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

### Key Stages
*   **Data Ingestion**: Use the `UnifiedDataUploadDialog` to bring in local files or connect to external sources [src/components/DataLoadMenu.tsx:40-60]().
*   **Visualization**: Drag fields from the `ConceptShelf` to the `EncodingShelfCard` to build charts [src/components/EncodingShelf.tsx:100-150]().
*   **Agent Interaction**: Use the `AnalystAgent` via the `/analyst-streaming` endpoint to perform data analysis tasks through a tool-calling loop [py-src/data_formulator/agents/analyst_agent.py:45-90]().

For the full step-by-step guide, see [Basic Workflow Tutorial](#10.1).

**Sources:** [src/components/DataLoadMenu.tsx:1-100](), [py-src/data_formulator/agents/analyst_agent.py:1-150]()

---

## Advanced Data Transformation (#10.2)

Demonstrate complex data transformations using natural language, custom code, multi-step derivations, and the clarification/pause system.

### Data Thread Lineage
Data Formulator tracks every transformation as a node in a directed graph, visualized by the `DataThread` component [src/components/DataThread.tsx:50-120]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        TableA["DictTable (Base)"]
        DeriveNode["DataOperation (SQL/Python)"]
        TableB["DictTable (Derived)"]
    end

    subgraph "Natural Language Space"
        Prompt["'Calculate growth rate'"]
        Explanation["'Computed YoY growth using LAG()'"]
    end

    Prompt -- "AnalystAgent.run()" --> DeriveNode
    TableA -- "sourceTableIds" --> DeriveNode
    DeriveNode -- "execute_python_script" --> TableB
    DeriveNode -- "CodeExplanationAgent" --> Explanation
```

### Advanced Features
*   **Error Repair**: The system automatically attempts to fix failing SQL or Python code by feeding error messages back to the LLM [py-src/data_formulator/agents/agent_utils.py:120-150]().
*   **Multi-step Derivations**: Chain multiple transformations where each `DraftNode` tracks its parent lineage [src/types/df-state.ts:80-110]().
*   **Custom Concepts**: Create new fields (e.g., bins, ratios) using the `ConceptDerivationDialog`.

For details, see [Advanced Data Transformation](#10.2).

**Sources:** [src/components/DataThread.tsx:1-200](), [py-src/data_formulator/agents/agent_utils.py:100-200](), [src/types/df-state.ts:1-150]()

---

## Working with Live Data Sources (#10.3)

Tutorial on setting up auto-refresh for live data sources, managing streaming data, and connecting to external databases.

### Live Data Flow
Data Formulator supports "Live" workspaces that can automatically refresh from external endpoints [src/views/ExampleSessions.tsx:20-21]().

```mermaid
graph TD
    subgraph "External Sources"
        DB["PostgreSQL / BigQuery"]
        API["REST API (JSON)"]
    end

    subgraph "Backend (Python)"
        Loader["ExternalDataLoader"]
        Sync["catalog_metadata_sync"]
        DuckDB["DuckDB (Session Storage)"]
    end

    subgraph "Frontend (React)"
        Sidebar["DataSourceSidebar"]
        Catalog["VirtualizedCatalogTree"]
    end

    DB -- "SPJQ probe" --> Loader
    API -- "fetch" --> Loader
    Loader --> DuckDB
    Loader -- "metadata" --> Sync
    Sync --> Catalog
    Catalog --> Sidebar
```

### Key Capabilities
*   **Auto-Refresh**: Configure tables to re-fetch data based on a schedule, with change detection via content hashing [py-src/data_formulator/components/table_manager.py:200-250]().
*   **Catalog Sync**: Browse large external schemas using the `VirtualizedCatalogTree` without loading all data at once [src/components/DataSourceSidebar.tsx:80-130]().
*   **Streaming**: Real-time updates for visualizations as new rows arrive in the workspace.

For details, see [Working with Live Data Sources](#10.3).

**Sources:** [src/views/ExampleSessions.tsx:1-50](), [src/components/DataSourceSidebar.tsx:1-150](), [py-src/data_formulator/components/table_manager.py:150-300]()

---

## Example Sessions

The application comes pre-configured with several example sessions that demonstrate these features:

| Session | Title | Description | Data Type |
| :--- | :--- | :--- | :--- |
| `stock-prices` | Stock Prices | Real-time stock prices for different companies | Live [public/df_stock_prices_live.json:1]() |
| `movies` | Movies | Analyze movie performance, budgets, and ratings | Static [public/df_movies.json:1]() |
| `global-energy` | Global Energy | Explore energy consumption and CO2 emissions | Static [public/df_global_energy.json:1]() |
| `gas-prices` | Gas Prices | Weekly gas prices across different grades | Static [public/df_gas_prices.json:1]() |
| `unemployment` | Unemployment | Rates across industries over time | Static [public/df_unemployment.json:1]() |

**Sources:** [src/views/ExampleSessions.tsx:85-126]()

---

