<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/data-formulator · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODESPACES.md](CODESPACES.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [src/app/App.tsx](src/app/App.tsx)
- [src/app/utils.tsx](src/app/utils.tsx)
- [src/views/DataFormulator.tsx](src/views/DataFormulator.tsx)
- [uv.lock](uv.lock)
- [yarn.lock](yarn.lock)

</details>



This page provides a high-level introduction to Data Formulator, describing its purpose, capabilities, and architectural structure. For detailed information about specific subsystems, see [System Architecture](#3), [Core Components](#4), and [AI and Model System](#6).

## What is Data Formulator

Data Formulator is a Microsoft Research prototype for AI-powered data exploration and visualization. It enables analysts to iteratively explore and visualize data through a novel **blended interface** that combines direct manipulation (drag-and-drop UI) with natural language prompts. The system leverages large language models (LLMs) to transform data, generate visualizations, and provide semantic explanations of analytical operations [README.md:85-88]().

The tool supports multiple data sources including file uploads (CSV, Excel, JSON), database connections (PostgreSQL, MySQL, BigQuery, MongoDB), live data streams with auto-refresh, and AI-powered data extraction from screenshots and unstructured text [README.md:55-83]().

**Sources:** [README.md:1-124](), [pyproject.toml:23-67]()

## Core Capabilities

Data Formulator provides four primary capabilities:

| Capability | Description | Key Technologies |
|------------|-------------|------------------|
| **Data Ingestion** | Load data from files, databases, screenshots, text, or URLs with auto-refresh | `ExternalDataLoader`, `UnifiedDataUploadDialog`, DuckDB |
| **Interactive Exploration** | Browse tables, create custom fields, track derivation lineage | Redux state, `DataThread` visualization |
| **AI-Powered Transformation** | Generate SQL/Python code to transform data based on NL prompts | `AnalystAgent`, `SandboxSession`, DuckDB |
| **Visualization Authoring** | Create charts via drag-and-drop or NL, with AI recommendations | Flint, Vega-Lite, `EncodingShelfCard` |

The system maintains complete **data provenance**, tracking how each derived table was created, including the source data, transformation code, LLM conversation, and semantic explanations. This enables users to understand, verify, and reproduce their analytical workflows.

**Sources:** [README.md:30-48](), [src/app/dfSlice.ts:8-14](), [src/app/utils.tsx:105-130]()

## Technology Stack

Data Formulator is built as a three-tier web application:

```mermaid
graph TB
    subgraph Frontend["Frontend Layer (React)"]
        React["React 18"]
        Redux["Redux Toolkit (dfSlice)"]
        MUI["Material-UI"]
        Vite["Vite Build Tool"]
    end
    
    subgraph Backend["Backend Layer (Flask)"]
        Flask["Flask Server"]
        AnalystAgent["AnalystAgent (Unified Agent)"]
        LiteLLM["LiteLLM (Multi-provider)"]
        Sandbox["Sandbox (Local/Docker)"]
    end
    
    subgraph Data["Data Layer"]
        DuckDB["DuckDB (Session Storage)"]
        Loaders["External Data Loaders"]
    end
    
    subgraph External["External Services"]
        LLMs["LLM Providers (OpenAI/Anthropic/etc.)"]
        DataSources["Databases (SQL/S3/BigQuery)"]
    end
    
    React --> Redux
    React --> MUI
    Vite --> React
    
    Flask --> AnalystAgent
    AnalystAgent --> LiteLLM
    AnalystAgent --> Sandbox
    Flask --> DuckDB
    
    Loaders --> DataSources
    Flask --> Loaders
    
    LiteLLM --> LLMs
    
    Frontend -. "NDJSON Streaming / REST" .-> Backend
```

**Frontend Stack:**
- **React 18** with TypeScript for UI components [package.json:63]().
- **Redux Toolkit** (`dfSlice`) for centralized state management [package.json:29]().
- **Material-UI (MUI)** for the design system [package.json:27]().
- **Flint** and **Vega-Lite** for declarative chart rendering [package.json:49, 86]().
- **Vite** for the build system [package.json:133]().

**Backend Stack:**
- **Flask** web server with CORS support [pyproject.toml:25]().
- **DuckDB** for session-based SQL query engine and Parquet storage [pyproject.toml:36]().
- **LiteLLM** for a unified interface to OpenAI, Azure, Anthropic, and Ollama [pyproject.toml:34]().
- **Sandbox** for safe execution of AI-generated Python code [DEVELOPMENT.md:182-204]().

**Sources:** [package.json:17-88](), [pyproject.toml:23-67](), [DEVELOPMENT.md:182-204]()

## System Architecture

Data Formulator follows a client-server architecture with session-based isolation. Each user session maintains its own workspace directory and DuckDB instance.

### High-Level Component Map

```mermaid
graph TB
    subgraph Browser["Browser (localhost:5173 / 5567)"]
        App["App (src/app/App.tsx)"]
        DataFormulatorFC["DataFormulatorFC (src/views/DataFormulator.tsx)"]
        
        subgraph ViewComponents["View Components"]
            DataThread["DataThread (src/views/DataThread.tsx)"]
            VisualizationView["VisualizationView (src/views/VisualizationView.tsx)"]
            DataSourceSidebar["DataSourceSidebar (src/views/DataSourceSidebar.tsx)"]
        end
        
        subgraph StateManagement["State Management"]
            dfSlice["dfSlice.ts (Redux State)"]
            apiClient["apiClient.ts (Identity & Workspace Headers)"]
        end
    end
    
    subgraph FlaskServer["Flask Server (py-src/data_formulator)"]
        AnalystRoute["/api/agent/analyst-streaming"]
        TablesRoute["/api/tables/*"]
        
        subgraph BackendCore["Backend Core"]
            AnalystAgent["AnalystAgent (Skill System)"]
            WorkspaceManager["WorkspaceManager (DuckDB/Parquet)"]
            LiteLLMClient["LiteLLM Integration"]
        end
    end
    
    App --> DataFormulatorFC
    DataFormulatorFC --> DataThread
    DataFormulatorFC --> VisualizationView
    DataFormulatorFC --> DataSourceSidebar
    
    apiClient -- "X-Identity-Id / X-Workspace-Id" --> AnalystRoute
    apiClient -- "X-Identity-Id / X-Workspace-Id" --> TablesRoute
    
    AnalystRoute --> AnalystAgent
    AnalystAgent --> LiteLLMClient
    TablesRoute --> WorkspaceManager
```

**Key Components:**
- **`App`**: Application root handling routing, session management, and global UI elements [src/app/App.tsx:170-200]().
- **`DataFormulatorFC`**: The primary workspace orchestrating the thread, visualization, and data views [src/views/DataFormulator.tsx:99-150]().
- **`dfSlice`**: Redux slice managing `DataFormulatorState`, including tables, charts, and the `DraftNode` lifecycle [src/app/dfSlice.ts:8-14]().
- **`apiClient`**: Handles communication with the backend, attaching identity and workspace headers [src/app/utils.tsx:175-195]().
- **`AnalystAgent`**: A unified agent that executes tools (Python, SQL, Visualization) to fulfill user requests [README.md:69]().
- **`WorkspaceManager`**: Manages per-session DuckDB databases and Parquet file persistence [src/app/utils.tsx:85-88]().

**Sources:** [src/app/App.tsx:1-124](), [src/views/DataFormulator.tsx:1-150](), [src/app/utils.tsx:15-195]()

## Data Model

Data Formulator organizes data and visualizations in a hierarchical structure tracked by Redux:

```mermaid
graph LR
    subgraph State["DataFormulatorState (Redux)"]
        Tables["inputTables / derivedTables"]
        Charts["charts: Chart[]"]
        Concepts["conceptShelfItems: FieldItem[]"]
        Workspace["activeWorkspace: WorkspaceSummary"]
    end
    
    subgraph TableStructure["Table Structure"]
        TableId["id: string"]
        Derive["derive: DeriveInfo"]
        Rows["dict: DictTable"]
    end
    
    subgraph Provenance["DeriveInfo (Provenance)"]
        Code["code: string (SQL/Python)"]
        Dialog["dialog: Message[]"]
        Explanation["explanation: string"]
    end
    
    subgraph ChartStructure["Chart Structure"]
        ChartId["id: string"]
        Encoding["encoding: EncodingMap"]
        VegaSpec["vegaSpec: VegaLiteSpec"]
    end
    
    Tables --> TableStructure
    TableStructure --> Derive
    Derive --> Provenance
    Charts --> ChartStructure
```

**Core Data Types:**
- **`DictTable`**: A column-oriented data representation used for UI rendering and transformation [src/app/utils.tsx:8]().
- **`DeriveInfo`**: Captures provenance, including the transformation code and the AI dialog that generated it [src/app/utils.tsx:7]().
- **`Chart`**: Represents a visualization with field-to-channel encodings and the compiled Vega-Lite specification [src/app/utils.tsx:7]().

**Sources:** [src/app/dfSlice.ts:8-14](), [src/app/utils.tsx:1-88]()

## User Workflow

Data Formulator supports a flexible, iterative exploration workflow:

1.  **Data Ingestion**: Load data via the `UnifiedDataUploadDialog` from files, databases, or AI extraction [src/views/DataFormulator.tsx:60]().
2.  **Browse & Select**: Use the `DataSourceSidebar` to browse catalogs and load tables into the workspace [src/views/DataFormulator.tsx:62]().
3.  **Explore & Branch**: Use the `DataThread` to branch into different analytical questions without losing context [README.md:41-48]().
4.  **Design Chart**: Configure visualizations on the `EncodingShelfCard` using drag-and-drop or natural language prompts [src/app/utils.tsx:61-63]().
5.  **AI Transform**: The `AnalystAgent` generates SQL or Python code to transform data to match the visual intent [README.md:69]().
6.  **Refine & Share**: Refine chart styles with the Restyle Agent and share findings as AI-generated Markdown reports [src/app/utils.tsx:61-63]().

**Sources:** [README.md:30-83](), [src/views/DataFormulator.tsx:99-155](), [src/app/utils.tsx:15-88]()

## Installation and Deployment

Data Formulator can be installed via Python PIP or run instantly with `uvx`:

```bash
pip install data_formulator
data_formulator
```

The application starts a Flask server (default port 5567) and opens the browser interface. It supports local deployment, Docker-based hosting, and multi-user authenticated profiles.

For details, see [Installation](#2.1) and [Architecture Overview](#1.2).

**Sources:** [README.md:14-23](), [pyproject.toml:102-104](), [DEVELOPMENT.md:12-58]()

---

