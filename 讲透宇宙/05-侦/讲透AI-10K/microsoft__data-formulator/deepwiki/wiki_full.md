# Page: Overview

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

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODESPACES.md](CODESPACES.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [src/app/dfSlice.tsx](src/app/dfSlice.tsx)
- [src/views/DataThread.tsx](src/views/DataThread.tsx)
- [src/views/VisualizationView.tsx](src/views/VisualizationView.tsx)
- [uv.lock](uv.lock)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document describes the core features of Data Formulator that enable AI-powered data exploration and visualization. Data Formulator is a Microsoft Research project that combines UI interactions with natural language to help analysts communicate intent, branch into alternative analyses, and share results.

The system provides a unified workspace with the following primary features:

1.  **Unified Analyst Agent** - A tool-calling agent that performs data loading, transformation, visualization, and reporting.
2.  **Blended Interface** - Combines drag-and-drop UI with natural language prompts.
3.  **Data Threads & Provenance** - Visualizes the complete lineage of data derivations and branching questions.
4.  **Flexible Data Loading** - Support for files, external databases via a plugin system, and AI-powered extraction from text/images.
5.  **Flint-Powered Visualization** - High-quality charts built on the Flint visualization language with semantic refinement.
6.  **Multi-Provider LLM Support** - Integration with OpenAI, Azure, Anthropic, Ollama, and more via LiteLLM.

---

## Unified Analyst Agent

Data Formulator uses a unified `AnalystAgent` architecture [py-src/data_formulator/agents/analyst_agent.py:22-25]() that replaces separate specialized agents with a single tool-calling loop. This agent can inspect data, transform it, create visualizations, and write reports based on user goals.

### Agent Skills and Tools
The agent's capabilities are partitioned into "skills," each defined by a `SKILL.md` description, a `tools.json` schema, and a `skill.py` implementation [py-src/data_formulator/agents/skills/registry.py:10-45]().

| Skill | Purpose | Key Tools |
| :--- | :--- | :--- |
| **Core** | Basic interaction | `ask_user`, `load_skill` |
| **Data** | Data manipulation | `inspect_source_data`, `execute_python_script` |
| **Visualize** | Chart creation | `visualize` |
| **Report** | Narrative generation | `write_report` |
| **Loading** | Data ingestion | `fetch_url`, `extract_data_from_text` |

### Code Execution and Sandboxing
When the agent needs to transform data, it generates Python code executed in a `SandboxSession` [py-src/data_formulator/sandbox/sandbox_session.py:14-20](). This maintains a persistent namespace across tool calls, allowing the agent to define functions or variables in one turn and use them in the next.

**Sources:** [py-src/data_formulator/agents/analyst_agent.py:22-150](), [py-src/data_formulator/agents/skills/registry.py:10-45](), [py-src/data_formulator/sandbox/sandbox_session.py:14-50]()

---

## Blended Interface: UI + Natural Language

Data Formulator provides multiple interaction modalities that can be mixed freely, ranging from pure UI manipulation to full autonomous agent exploration.

### The Interaction Loop
Users interact through the `EncodingShelfCard` [src/views/EncodingShelfCard.tsx:45-50]() and `EncodingBox` [src/components/EncodingBox.tsx:20-25]() components.

```mermaid
graph LR
    subgraph "Input Modalities"
        UI["Drag & Drop Fields<br/>(EncodingBox)"]
        NL["Natural Language Prompt<br/>(EncodingShelfCard)"]
        Agent["Analyst Agent Goal<br/>(DataThread Chat)"]
    end
    
    subgraph "Processing (src/app/dfSlice.tsx)"
        UpdateEnc["updateChartEncoding<br/>Redux Action"]
        AnalystReq["AnalystAgent Loop<br/>tool-calling"]
    end
    
    subgraph "Output"
        VegaSpec["Vega-Lite / Flint Spec"]
        DerivedTable["New Table Node<br/>in Data Thread"]
    end
    
    UI --> UpdateEnc
    NL --> AnalystReq
    Agent --> AnalystReq
    UpdateEnc --> VegaSpec
    AnalystReq --> DerivedTable
    AnalystReq --> VegaSpec
```

**Sources:** [src/views/EncodingShelfCard.tsx:45-100](), [src/components/EncodingBox.tsx:20-80](), [src/app/dfSlice.tsx:39-60]()

---

## Data Threads and Provenance

The system tracks every step of the analysis process, creating a directed graph of data derivations. This is visualized in the `DataThread` component [src/views/DataThread.tsx:4-21]().

### The `derive` Property
Every table in the Redux state `tables` map [src/app/dfSlice.tsx:170-185]() that isn't a base table contains a `derive` object tracking its origin:

*   **`source`**: Array of parent table IDs [src/components/ComponentType.ts:150-160]().
*   **`code`**: The SQL or Python code used to generate the table.
*   **`dialog`**: The conversation history that led to this derivation.

### Lineage Visualization
The `DataThread` recursively renders the lineage. It uses a `threadLayout` algorithm [src/app/layout.ts:50-100]() to position cards, handling merges (e.g., joins) and branches (e.g., different questions from the same table).

```mermaid
graph TD
    subgraph "DataThread (src/views/DataThread.tsx)"
        TableNode["Table Card<br/>(LoadedTableNode)"]
        TriggerNode["Trigger Card<br/>(InteractionEntry)"]
        Branch["Branching Path"]
    end
    
    subgraph "Provenance Logic"
        GetTriggers["getTriggers()<br/>(src/app/utils.ts)"]
        Traverse["Lineage Traversal"]
    end
    
    TableNode --> GetTriggers
    GetTriggers --> TriggerNode
    TriggerNode --> Branch
```

**Sources:** [src/views/DataThread.tsx:145-200](), [src/components/ComponentType.ts:150-200](), [src/app/utils.ts:28-35]()

---

## Flexible Data Loading

Data Formulator supports ingestion from diverse sources through the `UnifiedDataUploadDialog` [src/views/UnifiedDataUploadDialog.tsx:70-75]().

### External Data Loaders
The backend features an extensible `ExternalDataLoader` registry [py-src/data_formulator/data_loader/registry.py:10-20](). Loaders are responsible for schema discovery and data fetching.

| Loader Class | Source Type | Implementation File |
| :--- | :--- | :--- |
| `MySQLLoader` | MySQL | `py-src/data_formulator/data_loader/mysql_loader.py` |
| `PostgreSQLLoader` | PostgreSQL | `py-src/data_formulator/data_loader/postgres_loader.py` |
| `BigQueryLoader` | Google BigQuery | `py-src/data_formulator/data_loader/bigquery_loader.py` |
| `S3Loader` | Amazon S3 | `py-src/data_formulator/data_loader/s3_loader.py` |
| `DatabricksLoader` | Databricks | `py-src/data_formulator/data_loader/databricks_loader.py` |

### AI-Powered Extraction
The `DataLoadingChat` component [src/views/DataLoadingChat.tsx]() allows users to upload images or paste text. The `data-loading` agent skill uses vision-enabled LLMs to extract structured tables from these unstructured inputs [py-src/data_formulator/agents/skills/data_loading/skill.py:30-60]().

**Sources:** [src/views/UnifiedDataUploadDialog.tsx:70-150](), [py-src/data_formulator/data_loader/registry.py:10-50](), [py-src/data_formulator/agents/skills/data_loading/skill.py:30-100]()

---

## Multi-Provider LLM System

Data Formulator integrates with various LLM providers through LiteLLM [py-src/data_formulator/llm_client/litellm_client.py:10-15](), providing a unified interface for the Analyst Agent.

### Model Configuration
Users can configure models in the `ModelSelectionDialog` [src/views/ModelSelectionDialog.tsx](). Configurations are stored in the `ModelConfig` interface [src/app/dfSlice.tsx:105-116]().

### Execution and Reliability
*   **Streaming**: All agent interactions use an NDJSON streaming protocol [py-src/data_formulator/routes/agent_routes.py:50-80]().
*   **Error Handling**: The system includes an error repair loop that feeds traceback information back to the agent to fix generated code [py-src/data_formulator/agents/analyst_agent.py:120-140]().
*   **Reasoning Effort**: Supports O1-style models with configurable reasoning effort parameters [src/app/dfSlice.tsx:166-180]().

**Sources:** [src/views/ModelSelectionDialog.tsx:50-100](), [src/app/dfSlice.tsx:105-116](), [py-src/data_formulator/llm_client/litellm_client.py:10-40](), [py-src/data_formulator/routes/agent_routes.py:50-80]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODESPACES.md](CODESPACES.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [docs/dev-guides/14-model-capability-runtime-degradation.md](docs/dev-guides/14-model-capability-runtime-degradation.md)
- [package.json](package.json)
- [py-src/data_formulator/agents/agent_code_explanation.py](py-src/data_formulator/agents/agent_code_explanation.py)
- [py-src/data_formulator/agents/client_utils.py](py-src/data_formulator/agents/client_utils.py)
- [py-src/data_formulator/app.py](py-src/data_formulator/app.py)
- [pyproject.toml](pyproject.toml)
- [src/views/ModelSelectionDialog.tsx](src/views/ModelSelectionDialog.tsx)
- [tests/backend/agents/test_client_utils.py](tests/backend/agents/test_client_utils.py)
- [uv.lock](uv.lock)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document provides a technical overview of Data Formulator's architecture, detailing the interaction between its React frontend, Flask backend, and DuckDB storage layer. Data Formulator is designed as a three-tier system optimized for AI-assisted data exploration and visualization.

Key architectural goals include:
- **Session Isolation**: Ensuring user data and database connections are isolated via unique session IDs [py-src/data_formulator/app.py:50-56]().
- **AI Integration**: Leveraging a unified `AnalystAgent` [py-src/data_formulator/agents/agent_analyst.py:1-20]() and `LiteLLM` [py-src/data_formulator/agents/client_utils.py:2-3]() for multi-provider model support.
- **Data Persistence**: Using DuckDB and Parquet for high-performance local analytical storage [py-src/data_formulator/db_manager.py:1-20]().

## System Overview

Data Formulator operates as a client-server application. The backend serves the compiled frontend assets and provides a REST API for data operations and AI agent orchestration.

### Overall System Architecture

```mermaid
graph TB
    subgraph "External Services"
        LLM["LLM Providers (OpenAI, Anthropic, Ollama, etc.)"]
        ExtDB["External Databases (Postgres, MySQL, BigQuery, etc.)"]
    end
    
    subgraph "Backend: Flask (Port 5567)"
        App["app.py:49<br/>Flask App Instance"]
        AgentRoutes["agent_routes.py:45<br/>Analyst Agent Endpoints"]
        TableRoutes["tables_routes.py:31<br/>Data Management Endpoints"]
        
        subgraph "Core Logic"
            AnalystAgent["AnalystAgent<br/>Unified Tool Loop"]
            DBManager["DBManager<br/>DuckDB Session Manager"]
            LiteLLM["Client (client_utils.py)<br/>LiteLLM Wrapper"]
        end
    end
    
    subgraph "Frontend: React + Redux"
        AppFC["AppFC (App.tsx)<br/>Root Component"]
        Redux["dfSlice.ts<br/>Redux Toolkit Store"]
        
        subgraph "UI Regions"
            DataThread["DataThread.tsx<br/>Lineage Visualization"]
            VizView["VisualizationView.tsx<br/>Vega-Lite Charts"]
            EncodingShelf["EncodingShelf.tsx<br/>Intent Input"]
            DBPane["DBTableManager.tsx<br/>Data Source Sidebar"]
        end
    end

    subgraph "Storage Layer"
        DuckDB["DuckDB (.db files)<br/>Session-based SQL Engine"]
        Parquet["Parquet Files<br/>Workspace Persistence"]
    end

    %% Connections
    LLM <--> LiteLLM
    ExtDB <--> TableRoutes
    AppFC --> Redux
    Redux <--> AgentRoutes
    Redux <--> TableRoutes
    AgentRoutes --> AnalystAgent
    TableRoutes --> DBManager
    AnalystAgent --> DBManager
    DBManager <--> DuckDB
    DBManager <--> Parquet
```

**Sources:** [py-src/data_formulator/app.py:49-121](), [py-src/data_formulator/db_manager.py:20-50](), [src/app/dfSlice.ts:1-100](), [py-src/data_formulator/agents/agent_analyst.py:1-50]()

## Three-Tier Architecture Breakdown

### Presentation Tier (React Frontend)

The frontend is a React single-page application built with TypeScript and Vite. It uses Redux Toolkit for state management, specifically managing the `DataFormulatorState` which tracks tables, charts, and agent interactions.

**Key Technologies:**
- **React 18**: UI component framework [package.json:63]().
- **Redux Toolkit**: Centralized state and async thunks [package.json:29]().
- **Vega-Lite & Flint**: Semantic visualization engine [package.json:49, 86]().
- **Material-UI (MUI)**: Component library for the layout and dialogs [package.json:27]().

**Sources:** [package.json:17-88](), [src/app/dfSlice.ts:1-100]()

### Application Tier (Flask Backend)

The backend is a Flask application [py-src/data_formulator/app.py:49]() that orchestrates data transformations and AI calls. It uses `LiteLLM` to provide a provider-agnostic interface for LLMs, allowing users to switch between OpenAI, Azure, Anthropic, and local models like Ollama [py-src/data_formulator/agents/client_utils.py:19-58]().

**Backend Components:**
- **Analyst Agent**: A unified agent that uses tool-calling to visualize data, execute Python/SQL, and generate reports [py-src/data_formulator/agents/agent_analyst.py:1-50]().
- **Subprocess Sandbox**: AI-generated Python code is executed in an isolated subprocess with audit hooks to prevent unauthorized system access [DEVELOPMENT.md:180-188]().
- **External Data Loaders**: A plugin architecture for connecting to diverse data sources like S3, BigQuery, and Kusto [pyproject.toml:47-67]().

**Sources:** [py-src/data_formulator/app.py:49-121](), [py-src/data_formulator/agents/client_utils.py:1-100](), [DEVELOPMENT.md:180-205]()

### Data Tier (DuckDB & Storage)

Data Formulator uses DuckDB for session-based data management. Each session ID maps to a specific DuckDB connection [py-src/data_formulator/db_manager.py:20-50]().

**Storage Modes:**
1. **Local**: Data is stored in `~/.data_formulator` [py-src/data_formulator/app.py:60-65]().
2. **Azure Blob**: Workspaces can be persisted to Azure Blob Storage for cloud deployments [DEVELOPMENT.md:206-215]().
3. **Ephemeral**: Data is stored in memory or temporary directories and cleared on session exit [py-src/data_formulator/app.py:97-102]().

**Sources:** [py-src/data_formulator/db_manager.py:1-100](), [py-src/data_formulator/app.py:60-121]()

## Data Flow and Code Entity Mapping

The following diagrams bridge natural language concepts to specific code entities and demonstrate how data moves through the system.

### AI Transformation Pipeline (NL to Code)

This diagram shows how a user's natural language request is converted into data transformations by the `AnalystAgent`.

```mermaid
sequenceDiagram
    participant User as "User (NL Input)"
    participant UI as "EncodingShelf.tsx"
    participant AgentRoute as "agent_routes.py:<br/>analyst_streaming"
    participant Agent as "AnalystAgent.py"
    participant Client as "client_utils.py:<br/>Client.get_completion"
    participant Sandbox as "py_sandbox.py:<br/>run_transform_in_sandbox"
    participant DB as "DBManager:<br/>DuckDB"

    User->>UI: "Show me sales by region"
    UI->>AgentRoute: POST /api/agent/analyst-streaming
    AgentRoute->>Agent: agent.run(messages, tools)
    Agent->>Client: client.get_completion(prompt)
    Client-->>Agent: Generated Python Code
    Agent->>Sandbox: execute_python_script(code)
    Sandbox->>DB: pd.to_sql / db.execute
    DB-->>Agent: Resulting Table ID
    Agent-->>AgentRoute: NDJSON Stream (Chunked)
    AgentRoute-->>UI: Update Redux Store (dfSlice)
    UI->>User: Render Vega Chart
```

**Sources:** [py-src/data_formulator/agent_routes.py:358-430](), [py-src/data_formulator/agents/agent_analyst.py:1-100](), [py-src/data_formulator/py_sandbox.py:1-50]()

### Data Ingestion Mapping

Mapping of UI components to the backend loaders and storage entities.

```mermaid
graph LR
    subgraph "Frontend Components"
        Upload["UnifiedDataUploadDialog.tsx"]
        Catalog["VirtualizedCatalogTree.tsx"]
    end

    subgraph "Backend Entities"
        TableBP["tables_routes.py:<br/>tables_bp"]
        Loader["ExternalDataLoader.py<br/>(Abstract Class)"]
        Registry["data_loader/__init__.py:<br/>DATA_LOADERS"]
    end

    subgraph "Storage Entities"
        DuckConn["db_manager.py:<br/>DuckDBPyConnection"]
        ParquetFile["WorkspaceManager:<br/>.parquet files"]
    end

    Upload --> TableBP
    Catalog --> TableBP
    TableBP --> Registry
    Registry --> Loader
    Loader --> DuckConn
    DuckConn --> ParquetFile
```

**Sources:** [py-src/data_formulator/tables_routes.py:1-100](), [py-src/data_formulator/data_loader/external_data_loader.py:1-50](), [py-src/data_formulator/db_manager.py:20-50]()

## Deployment Profiles

Data Formulator supports three primary deployment profiles configured via environment variables in `app.py` [py-src/data_formulator/app.py:96-121]():

| Profile | Mode | Backend Storage | Identity Model |
| :--- | :--- | :--- | :--- |
| **Local Desktop** | Local | Local Filesystem (`~/.data_formulator`) | Single-user, no auth |
| **Multi-user (Anonymous)** | Ephemeral | Memory / Temp Dir | Session-based isolation [py-src/data_formulator/app.py:97-102]() |
| **Multi-user (Authenticated)** | Azure Blob | Azure Blob Storage | OIDC / MSAL Integration [package.json:18, 58]() |

**Sources:** [py-src/data_formulator/app.py:96-121](), [package.json:18, 58]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.python-version](.python-version)
- [CODESPACES.md](CODESPACES.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [package.json](package.json)
- [public/screenshot-stock-price-live.webp](public/screenshot-stock-price-live.webp)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)
- [yarn.lock](yarn.lock)

</details>



This page provides a high-level guide for installing and running Data Formulator. It covers the primary installation methods, initial configuration, and the basic workflow to create your first visualization.

For detailed installation instructions, see [Installation](#2.1). For step-by-step tutorials, see [Quick Start Guide](#2.2). For advanced configuration options, see [Configuration](#2.3). For development setup, see [Local Development Setup](#8.1).

## Purpose and Scope

This guide helps technical users:
- Install Data Formulator using `uv`, `pip`, or local development setup.
- Configure LLM API keys via environment variables or the UI.
- Understand the "Formulate" workflow combining UI encodings with Natural Language.
- Navigate the core system components and their associated code entities.

## Installation Overview

Data Formulator offers several installation paths depending on whether you are an end-user, a developer, or using cloud environments.

```mermaid
graph TB
    Start["Choose Installation Method"]
    
    UvPip["Option 1: UV / PIP<br/>(Easiest for Users)"]
    Codespaces["Option 2: GitHub Codespaces<br/>(Cloud-based)"]
    Dev["Option 3: Local Development<br/>(Full Control)"]
    
    UvRun["uvx data_formulator"]
    PipInstall["pip install data_formulator"]
    
    CSCreate["codespaces.new/<br/>microsoft/data-formulator"]
    CSAuto["postCreateCommand<br/>.devcontainer/devcontainer.json"]
    
    DevClone["Clone repository"]
    DevSetup["uv sync<br/>yarn install"]
    DevRun["uv run data_formulator --dev<br/>yarn start"]
    
    AppRunning["Data Formulator<br/>Running"]
    
    Start --> UvPip
    Start --> Codespaces
    Start --> Dev
    
    UvPip --> UvRun
    UvPip --> PipInstall
    PipInstall --> AppRunning
    UvRun --> AppRunning
    
    Codespaces --> CSCreate
    CSCreate --> CSAuto
    CSAuto --> AppRunning
    
    Dev --> DevClone
    DevClone --> DevSetup
    DevSetup --> DevRun
    DevRun --> AppRunning
    
    AppRunning --> Config["Configure API Keys<br/>via ModelSelectionDialog"]
```

**Installation Method Comparison**

| Method | Command | Best For | Requires |
|--------|---------|----------|----------|
| **uvx** | `uvx data_formulator` | Instant execution | [uv](https://docs.astral.sh/uv/) |
| **pip** | `pip install data_formulator` | Standard Python users | Python 3.11+ |
| **Codespaces** | [Open in Codespaces] | No local setup | GitHub Account |
| **Development** | `uv sync` + `yarn start` | Contributors | Python, Node.js, Yarn |

Sources: [README.md:89-115](), [DEVELOPMENT.md:1-25](), [.devcontainer/devcontainer.json:21-21]()

## Initial Configuration

Data Formulator requires access to Large Language Models (LLMs) to perform data transformations and report generation. 

### Model Configuration Flow

The system uses `litellm` to provide a unified interface to multiple providers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Show revenue by month'"]
    end

    subgraph "Code Entity Space"
        UI_Dialog["ModelSelectionDialog.tsx"]
        Redux_Config["dfSlice: modelConfigs"]
        Backend_Client["litellm_client.py: Client"]
        Env_Vars["python-dotenv: .env"]
    end

    UserIntent --> UI_Dialog
    UI_Dialog -->|Dispatches| Redux_Config
    Env_Vars -->|Loaded by| Backend_Client
    Redux_Config -->|Used by| Backend_Client
    Backend_Client -->|Calls| LLM_API["LLM Provider (OpenAI/Azure/etc)"]
```

### Configuration Methods

1.  **Environment Variables**: Create a `.env` file in the root directory. The backend uses `python-dotenv` to load these at startup [DEVELOPMENT.md:39-44]().
2.  **UI Settings**: Click the model icon in the `AppBar` to open the `ModelSelectionDialog` [src/app/components/dialogs/ModelSelectionDialog.tsx]().
3.  **Model Slots**: The system supports configuring different models for different tasks (e.g., a "reasoning" model for complex transformations and a faster model for simple chart styling).

Sources: [DEVELOPMENT.md:41-44](), [pyproject.toml:34-34](), [README.md:79-79]()

## Basic Usage Workflow

Data Formulator uses a "Data Thread" approach where every transformation creates a new node in a lineage graph.

### 1. Loading Data
Users can load data via the `UnifiedDataUploadDialog`. The backend supports local files (CSV, Excel, JSON), clipboard pasting, and external database connectors [pyproject.toml:47-62](). Data is stored in a session-specific `DuckDB` instance [pyproject.toml:36-36]().

### 2. The "Formulate" Loop
The core interaction happens in the `EncodingShelfCard`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL["'Bin age into 10y groups'"]
    end

    subgraph "Code Entity Space"
        Shelf["EncodingShelfCard.tsx"]
        Agent["AnalystAgent (skill: visualize)"]
        Sandbox["SandboxSession (Python/SQL)"]
        Thread["DataThread.tsx"]
    end

    NL --> Shelf
    Shelf -->|Triggers| Agent
    Agent -->|Generates Code| Sandbox
    Sandbox -->|Creates Table| Thread
    Thread -->|Renders| Chart["Vega-Lite / Flint Chart"]
```

1.  **Map Encodings**: Drag fields to `x`, `y`, or `color` channels.
2.  **Specify Intent**: Type a field name that doesn't exist or provide a natural language instruction.
3.  **Formulate**: The `AnalystAgent` generates Python or SQL code to transform the data [README.md:69-69]().
4.  **Execute**: Code runs in a `SandboxSession` (local subprocess or Docker) to produce a new table [DEVELOPMENT.md:180-188]().

### 3. Visualizing and Refining
Charts are rendered using the `Flint` semantic chart engine [README.md:51-51](). Users can refine charts using the `Restyle Agent` or by branching the `Data Thread` to explore alternative visualizations.

Sources: [README.md:41-48](), [README.md:69-69](), [DEVELOPMENT.md:182-187]()

## Next Steps

- **[Installation](#2.1)**: Detailed steps for local, Docker, and cloud setups.
- **[Quick Start Guide](#2.2)**: A step-by-step tutorial using sample data.
- **[Configuration](#2.3)**: Detailed reference for environment variables and model selection.
- **[System Architecture](#3)**: Deep dive into the React/Flask/DuckDB stack.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.python-version](.python-version)
- [CODESPACES.md](CODESPACES.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [package.json](package.json)
- [public/screenshot-stock-price-live.webp](public/screenshot-stock-price-live.webp)
- [py-src/data_formulator/data_loader/__init__.py](py-src/data_formulator/data_loader/__init__.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [uv.lock](uv.lock)
- [yarn.lock](yarn.lock)

</details>



This page provides step-by-step instructions for installing Data Formulator locally. It covers system requirements, installation methods (including `uv`, `pip`, and `devcontainer`), and configuration for the AI execution sandbox.

For configuration of API keys and model settings after installation, see [2.3 Configuration](). For detailed development workflows, see [8.1 Local Development Setup]().

---

## System Requirements

Data Formulator requires Python for the backend and AI agents. Node.js is only required if you are building the frontend from source.

| Component | Minimum Version | Purpose |
|-----------|----------------|---------|
| Python | 3.11+ | Backend server, AI agents, and data processing |
| uv (recommended) | Latest | Fast dependency management and execution |
| pip | Latest | Standard package management |
| Node.js* | 18+ | Frontend build (developer mode only) |
| Yarn* | 1.22+ | Frontend package management (developer mode only) |

*\*Only required for building from source or frontend development.*

Sources: [pyproject.toml:9](), [.python-version:1](), [package.json:11-12]()

---

## Installation Architecture

Data Formulator uses a three-tier architecture. The installation process sets up a Flask backend that serves a React frontend and manages a DuckDB-powered data layer.

### Installation and Execution Flow

```mermaid
graph TD
    subgraph "Environment Setup"
        UV["uv sync / pip install"]
        Yarn["yarn install / build"]
    end
    
    subgraph "Data Formulator Package"
        Backend["Flask Backend<br/>(py-src/data_formulator)"]
        Frontend["React Frontend Assets<br/>(dist/ / static/)"]
        Agents["Analyst Agent & Skills<br/>(data_formulator/agents)"]
    end
    
    subgraph "Execution Layer"
        Subprocess["Local Sandbox<br/>(Subprocess + Audit Hooks)"]
        DockerSB["Docker Sandbox<br/>(Disposable Containers)"]
    end

    UV --> Backend
    Yarn --> Frontend
    Backend --> Agents
    Agents --> Subprocess
    Agents -. "optional" .-> DockerSB
```

Sources: [pyproject.toml:103-104](), [py-src/data_formulator/data_loader/__init__.py:62-78](), [DEVELOPMENT.md:182-188]()

---

## Installation Options

### Option 1: Quick Run (Recommended for Users)
The fastest way to run Data Formulator is using `uvx`, which handles the environment and execution in one command.

```bash
# Run the latest stable version
uvx data_formulator

# Run a specific beta version
uvx data_formulator@0.8.0b1
```
Sources: [README.md:61-62]()

### Option 2: Standard PIP Install
You can install Data Formulator into your existing Python environment.

```bash
# Install from PyPI
pip install data_formulator

# Run the application (opens browser automatically)
data_formulator
```
Sources: [README.md:62](), [pyproject.toml:103]()

### Option 3: Developer Setup (From Source)
For users wanting to modify the code or use the latest features from the repository.

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/microsoft/data-formulator.git
    cd data-formulator
    ```
2.  **Setup Backend (with `uv`):**
    ```bash
    uv sync
    ```
3.  **Setup Frontend:**
    ```bash
    yarn
    yarn build
    ```
4.  **Run in Dev Mode:**
    ```bash
    # Terminal 1: Backend
    uv run data_formulator --dev
    
    # Terminal 2: Frontend
    yarn start
    ```
Sources: [DEVELOPMENT.md:12-24](), [DEVELOPMENT.md:62-79]()

---

## The AI Sandbox Setup

Data Formulator executes AI-generated Python code to transform data. To ensure system safety, this code runs in a sandbox.

### Sandbox Backends
| Backend | Mode | Implementation |
|---------|------|----------------|
| **Local** (Default) | `--sandbox local` | Uses a persistent warm subprocess with Python audit hooks to block dangerous operations (file writes, network). [DEVELOPMENT.md:186]() |
| **Docker** | `--sandbox docker` | Runs each execution turn in a fresh `docker run --rm` container. Requires Docker daemon. [DEVELOPMENT.md:187]() |

### Setting up Docker Sandbox
If you prefer the isolation of Docker:
1.  Build the sandbox image:
    ```bash
    docker build -t data-formulator-sandbox -f py-src/data_formulator/sandbox/Dockerfile.sandbox .
    ```
2.  Run the app with the docker flag:
    ```bash
    data_formulator --sandbox docker
    ```
Sources: [DEVELOPMENT.md:189-200]()

---

## Optional Dependencies and Connectors

Data Formulator includes a modular data-loader registry. While core dependencies are installed by default, specific loaders may require additional packages.

### Built-in Loaders
Loaders are imported via a `try/except` block in the registry [py-src/data_formulator/data_loader/__init__.py:146-158](). If a dependency is missing, the loader is disabled with a hint.

| Source | Dependency | Purpose |
|--------|------------|---------|
| **PostgreSQL** | `psycopg2-binary` | Connect to Postgres DBs |
| **MySQL** | `pymysql` | Connect to MySQL DBs |
| **BigQuery** | `google-cloud-bigquery` | Google Cloud data access |
| **Kusto** | `azure-kusto-data` | Azure Data Explorer |
| **S3 / Athena** | `boto3` | AWS storage and queries |
| **Browser** | `playwright` | Headless rendering for URL data extraction |

**To install browser rendering support:**
```bash
pip install "data_formulator[browser]"
python -m playwright install chromium
```
Sources: [pyproject.toml:23-67](), [pyproject.toml:70-74](), [requirements.txt:23-38]()

---

## Devcontainer Setup

For a consistent environment, a `devcontainer.json` is provided for VS Code and GitHub Codespaces.

### Configuration Features
The devcontainer environment includes:
- **Python 3.11-bullseye** base image.
- **Node.js 18** for frontend builds.
- **Azure CLI** for cloud resource access.
- **uv** for Python package management.
- **Port Forwarding**: Automatically forwards `5000` (Backend) and `5173` (Vite Dev Server).

Sources: [.devcontainer/devcontainer.json:6-18]()

### Lifecycle Command
Upon creation, the container executes:
`cd /workspaces/data-formulator && npm install && npm run build && uv sync && uv run data_formulator`
Sources: [.devcontainer/devcontainer.json:21]()

---

## Troubleshooting Installation

### Common Dependency Issues
- **LiteLLM Builds**: `litellm` is pinned `<1.92` to avoid Rust/maturin build requirements on Windows/macOS without a toolchain. [pyproject.toml:30-34]()
- **Playwright**: If URL loading fails, ensure `playwright install` was run after installing the `browser` extra. [pyproject.toml:73]()

### Plugin Directory
External data loaders can be added by placing `*_data_loader.py` files in the plugin directory. The resolution order for this directory is:
1.  `DF_PLUGIN_DIR` environment variable.
2.  `DATA_FORMULATOR_HOME/plugins`.
3.  `~/.data_formulator/plugins/`.

Sources: [py-src/data_formulator/data_loader/__init__.py:10-18]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODESPACES.md](CODESPACES.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [package.json](package.json)
- [public/df_gas_prices.json](public/df_gas_prices.json)
- [public/df_global_energy.json](public/df_global_energy.json)
- [public/df_movies.json](public/df_movies.json)
- [public/df_stock_prices_live.json](public/df_stock_prices_live.json)
- [public/df_unemployment.json](public/df_unemployment.json)
- [pyproject.toml](pyproject.toml)
- [src/app/dfSlice.tsx](src/app/dfSlice.tsx)
- [src/views/DataThread.tsx](src/views/DataThread.tsx)
- [src/views/VisualizationView.tsx](src/views/VisualizationView.tsx)
- [uv.lock](uv.lock)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This guide walks you through the end-to-end workflow of Data Formulator: from initial setup and data ingestion to AI-powered transformation and visualization. By the end of this guide, you will understand the basic system flow and be ready to explore advanced features like live data and automated reporting.

For detailed installation options, see [Installation](#2.1). For comprehensive configuration of LLM models, see [Configuration](#2.3).

---

## Installation and Launch

Data Formulator is typically installed via `pip` or `uv`. It requires Python 3.11+ and Node.js for frontend development.

```bash
# Recommended: Install and run via uv
uvx data_formulator

# Alternative: Install via pip
pip install data_formulator
python -m data_formulator
```

The application defaults to `http://localhost:5567`.

**Sources:** [README.md:89-105](), [pyproject.toml:9,62-67](), [DEVELOPMENT.md:12-25]()

---

## Initial Configuration

### Step 1: LLM Setup
On first launch, the `ModelSelectionDialog` will appear. Data Formulator uses **LiteLLM** to provide a unified interface to providers like OpenAI, Azure, Anthropic, and Ollama.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Intent"]
        Prompt["System Prompts / i18n"]
    end

    subgraph "Code Entity Space"
        Dialog["ModelSelectionDialog [src/views/ModelSelectionDialog.tsx]"]
        Client["Client Class [py-src/data_formulator/llm/client.py]"]
        LiteLLM["LiteLLM Integration [py-src/data_formulator/llm/client.py]"]
        Route["/api/models/test-model [py-src/data_formulator/model_endpoint_routes.py]"]
    end

    User --> Dialog
    Dialog --> Route
    Route --> Client
    Client --> LiteLLM
    LiteLLM --> Prompt
```

**Key Configuration Options:**
*   **Global Models**: Defined in `.env` (e.g., `OPENAI_API_KEY`).
*   **User Models**: Entered directly in the UI and stored in the `Credential Vault`.
*   **Reasoning Effort**: Adjustable parameter for models supporting reasoning (e.g., `o1`).

**Sources:** [src/app/dfSlice.tsx:105-116](), [py-src/data_formulator/agent_routes.py:10-25](), [DEVELOPMENT.md:39-45]()

---

## Data Loading Session

### Ingesting Data
The `UnifiedDataUploadDialog` serves as the entry point for data. You can load data via files, database connectors, or AI-powered extraction.

```mermaid
graph LR
    subgraph "Ingestion Flow"
        Upload["UnifiedDataUploadDialog [src/views/UnifiedDataUploadDialog.tsx]"]
        LoadThunk["loadTable Thunk [src/app/tableThunks.ts]"]
        TableRoute["/api/tables/load-table [py-src/data_formulator/tables_routes.py]"]
        DBManager["WorkspaceManager [py-src/data_formulator/workspace.py]"]
        DuckDB[("DuckDB [.parquet / .db]")]
    end

    Upload --> LoadThunk
    LoadThunk --> TableRoute
    TableRoute --> DBManager
    DBManager --> DuckDB
```

| Method | Description | Implementation |
| :--- | :--- | :--- |
| **File Upload** | CSV, Excel, Parquet, JSON. | `FileUploadTab` calls `/api/tables/load-table`. |
| **External Connectors** | PostgreSQL, MySQL, Snowflake, etc. | `ExternalDataLoader` base class [py-src/data_formulator/data_loader/base.py](). |
| **AI Extraction** | Extract tables from images/text. | `DataLoadingChat` agent calls `/api/agent/data-loading-chat`. |

**Sources:** [src/views/UnifiedDataUploadDialog.tsx:1-50](), [src/app/tableThunks.ts:10-40](), [py-src/data_formulator/tables_routes.py:20-50]()

---

## Creating Visualizations

### The Visualization Pipeline
Once data is loaded into the `DataThread`, it is stored as a `DictTable`. Visualizations are created by mapping fields to encodings in the `EncodingShelfCard`.

1.  **Select Table**: Click a table card in `DataThread`. This sets the `focusedTableId` in Redux.
2.  **Configure Encodings**: Drag fields from `ConceptShelf` to `EncodingBox` (X, Y, Color, Size).
3.  **Render**: `VisualizationView` assembles a Vega-Lite specification using the `Flint` engine.

```typescript
// Example of a Chart object in state
{ 
    id: "chart-12345", 
    chartType: "Bar Chart", 
    encodingMap: {
        "x": { field: "Category", type: "nominal" },
        "y": { field: "Sales", type: "quantitative", aggregate: "sum" }
    },
    tableRef: "table-67890"
}
```

**Sources:** [src/app/dfSlice.tsx:39-47, 166-180](), [src/views/VisualizationView.tsx:50-57](), [src/views/DataThread.tsx:68-85]()

---

## AI-Powered Data Transformation

If the required field does not exist in the source data, you can use **Natural Language Formulations**.

### The "Formulate" Loop
1.  **Intent**: User types a new concept (e.g., "Profit Margin") into an encoding channel.
2.  **Request**: `dfActions.formulate` triggers a request to `/api/agent/analyst-streaming`.
3.  **Agent Execution**: The `AnalystAgent` generates Python or SQL code to derive the data.
4.  **Sandbox**: Code is executed in a `SandboxSession` to ensure security and persistence.
5.  **New Table**: A new `DictTable` is added to the `DataThread` with `derive` metadata.

**Derivation Metadata:**
*   `source`: Parent table IDs.
*   `code`: The generated transformation script.
*   `explanation`: Natural language summary of the logic.

**Sources:** [src/app/dfSlice.tsx:26-35](), [src/views/DataThread.tsx:145-160](), [py-src/data_formulator/agent_routes.py:80-120]()

---

## Saving and Exporting

Data Formulator supports persistent workspaces.
*   **Auto-save**: State is persisted to `session_state.json` in the workspace directory.
*   **Export Session**: Downloads a JSON file containing the full Redux state (charts, tables, derivations).
*   **Download Data**: Derived tables can be exported as CSV or Parquet.

**Sources:** [src/app/dfSlice.tsx:70-80](), [DEVELOPMENT.md:206-215]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.template](.env.template)
- [docs/dev-guides/14-model-capability-runtime-degradation.md](docs/dev-guides/14-model-capability-runtime-degradation.md)
- [local_server.bat](local_server.bat)
- [local_server.sh](local_server.sh)
- [py-src/data_formulator/agents/agent_code_explanation.py](py-src/data_formulator/agents/agent_code_explanation.py)
- [py-src/data_formulator/agents/client_utils.py](py-src/data_formulator/agents/client_utils.py)
- [py-src/data_formulator/app.py](py-src/data_formulator/app.py)
- [src/app/AuthButton.tsx](src/app/AuthButton.tsx)
- [src/app/oidcConfig.ts](src/app/oidcConfig.ts)
- [src/views/ModelSelectionDialog.tsx](src/views/ModelSelectionDialog.tsx)
- [tests/backend/agents/test_client_utils.py](tests/backend/agents/test_client_utils.py)
- [tests/frontend/unit/app/getAccessToken.test.ts](tests/frontend/unit/app/getAccessToken.test.ts)

</details>



This page documents the configuration system for Data Formulator, including environment variables, API key management, model selection, deployment profiles, and server runtime settings.

## Configuration Overview

Data Formulator uses a multi-layered configuration system that combines environment files, command-line arguments, and runtime settings to control application behavior, model access, and security features.

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvFiles["Environment Files<br/>.env"]
        CLIArgs["CLI Arguments<br/>--port, --sandbox, etc."]
        RuntimeConfig["Runtime Configuration<br/>ModelSelectionDialog"]
    end
    
    subgraph "Application Layer"
        AppPy["app.py<br/>Flask Application"]
        AppConfig["app.config['CLI_ARGS']"]
    end
    
    subgraph "Frontend Layer"
        AppConfigEndpoint["/api/app-config"]
        ModelDialog["ModelSelectionDialog.tsx"]
        ReduxState["dfSlice<br/>models, serverConfig"]
    end
    
    subgraph "Runtime Behavior"
        Security["Security Settings<br/>Sandbox execution"]
        ModelAccess["Model Access<br/>LiteLLM integration"]
        UIBehavior["UI Behavior<br/>key visibility"]
    end
    
    EnvFiles --> AppPy
    CLIArgs --> AppPy
    AppPy --> AppConfig
    
    AppConfig --> AppConfigEndpoint
    AppConfigEndpoint --> ModelDialog
    
    RuntimeConfig --> ModelDialog
    ModelDialog --> ReduxState
    
    AppConfig --> Security
    ReduxState --> ModelAccess
    AppConfig --> UIBehavior
```

**Sources:** [py-src/data_formulator/app.py:44-57](), [py-src/data_formulator/app.py:96-121](), [src/views/ModelSelectionDialog.tsx:114-115]()

## Environment Variables and Files

Data Formulator loads configuration from `.env` files located in the project root and the `py-src/data_formulator` directory.

### Loading Hierarchy
The system uses `python-dotenv` to load environment variables in the following order, where later definitions override earlier ones:
1. `<project_root>/.env`
2. `<app_root>/.env` (where `app_root` is `py-src/data_formulator`)

**Sources:** [py-src/data_formulator/app.py:42-47]()

### Core Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `FLASK_SECRET_KEY` | *random* | Used to sign cookies. Required to preserve sessions across restarts [py-src/data_formulator/app.py:50](). |
| `DATA_FORMULATOR_HOME` | `~/.data_formulator` | Base directory for logs, sessions, and workspace data [py-src/data_formulator/app.py:60-63](). |
| `SANDBOX` | `local` | Code execution backend: `local` or `docker` [.env.template:11](). |
| `DISABLE_DATABASE` | `false` | Convenience preset for multi-user anonymous deployments. Bundles ephemeral workspace + no connectors [py-src/data_formulator/app.py:97-99](). |
| `WORKSPACE_BACKEND` | `local` | Storage backend for data: `local`, `azure_blob`, or `ephemeral` [py-src/data_formulator/app.py:100-102](). |
| `MAX_DISPLAY_ROWS` | `10000` | Maximum rows sent to the frontend for visualization [py-src/data_formulator/app.py:109](). |

**Sources:** [py-src/data_formulator/app.py:50-121](), [.env.template:1-120]()

## Model Configuration and Selection

Data Formulator utilizes **LiteLLM** to provide a unified interface to multiple LLM providers. Models can be configured globally via environment variables or added dynamically by users through the UI.

### Provider Configuration (.env)
Global models are configured using provider-specific prefixes. If `PROVIDER_ENABLED` is true, these models appear for all users.

```bash
# Example OpenAI Config
OPENAI_ENABLED=true
OPENAI_API_KEY=sk-...
OPENAI_MODELS=gpt-4o,gpt-4-turbo

# Example Azure Config
AZURE_ENABLED=true
AZURE_API_KEY=...
AZURE_API_BASE=https://resource.openai.azure.com/
AZURE_MODELS=gpt-4o
```
**Sources:** [.env.template:64-85]()

### Model Selection UI
The `ModelSelectionDialog` allows users to manage their active models and test connectivity.

```mermaid
sequenceDiagram
    participant UI as ModelSelectionDialog
    participant API as /api/models/test
    participant LiteLLM as LiteLLM (Backend)
    participant Redux as dfSlice
    
    UI->>API: POST {model_config}
    API->>LiteLLM: completion(messages=[test])
    LiteLLM-->>API: Success/Failure
    API-->>UI: {status: 'ok', message: '...'}
    UI->>Redux: dfActions.updateModelStatus
```

**Key Components:**
- **`ModelSelectionButton`**: Entry point in the AppBar [src/views/ModelSelectionDialog.tsx:93]().
- **`testedModels`**: Tracks the connectivity status (`ok`, `error`, `testing`) in Redux state [src/views/ModelSelectionDialog.tsx:100]().
- **`AzureCliCredential`**: In local desktop mode, the system can use `AzureCliCredential` for keyless Azure OpenAI access [py-src/data_formulator/agents/client_utils.py:6](), [tests/backend/agents/test_client_utils.py:92-111]().

**Sources:** [src/views/ModelSelectionDialog.tsx:93-172](), [py-src/data_formulator/agents/client_utils.py:1-55]()

### Reasoning Effort and Runtime Degradation
Data Formulator uses a tiered `reasoning_effort` system (`none`, `minimal`, `low`, `medium`, `high`) to control model behavior. 

- **Automatic Degradation**: The `Client` class uses `drop_params=True` in LiteLLM calls. If a model (e.g., a local Ollama model) does not support reasoning parameters, they are silently ignored [docs/dev-guides/14-model-capability-runtime-degradation.md:10-13]().
- **Image Handling**: If a model fails to process images, the `Client` automatically strips image blocks and retries the request with text only [py-src/data_formulator/agents/client_utils.py:170-173](), [docs/dev-guides/14-model-capability-runtime-degradation.md:11-12]().

**Sources:** [docs/dev-guides/14-model-capability-runtime-degradation.md:1-136](), [py-src/data_formulator/agents/client_utils.py:170-200]()

## Deployment Profiles

The system behavior changes significantly based on the deployment profile, controlled by environment variables and CLI flags.

| Profile | Key Settings | Description |
|:---|:---|:---|
| **Single-User Local** | `WORKSPACE_BACKEND=local` | Default mode. Data is stored in `~/.data_formulator`. Full access to custom models and connectors. |
| **Multi-User Anonymous** | `DISABLE_DATABASE=true` | Ephemeral workspaces. No data connectors or custom model additions allowed to prevent credential exposure [py-src/data_formulator/app.py:97-108](). |
| **Multi-User Authenticated** | `AUTH_PROVIDER=oidc` | Users must sign in via SSO. Sessions are managed via `flask-session` with a filesystem cache [py-src/data_formulator/app.py:58-79](). |

### Authentication (SSO/OIDC)
For multi-user deployments, Data Formulator supports OIDC/OAuth2.

- **Frontend Logic**: `oidcConfig.ts` manages the `UserManager` from `oidc-client-ts`. It supports both **Auto-discovery** (via `.well-known`) and **Manual endpoints** [src/app/oidcConfig.ts:13-17]().
- **Identity Flow**: The `AuthButton` component handles sign-in/sign-out. Upon login, the user's identity is stored in Redux, and `fetchWithIdentity` ensures the `Authorization: Bearer` token is attached to backend requests [src/app/AuthButton.tsx:29-105](), [src/app/oidcConfig.ts:184-190]().

**Sources:** [py-src/data_formulator/app.py:58-79](), [src/app/oidcConfig.ts:4-178](), [src/app/AuthButton.tsx:1-172](), [.env.template:107-160]()

## Server and Timeout Settings

### Flask Configuration
The backend is a Flask application configured in `py-src/data_formulator/app.py`.
- **Max Content Length**: Set to 500 MB to support large data uploads [py-src/data_formulator/app.py:53]().
- **Session Lifetime**: Permanent sessions last 1 year [py-src/data_formulator/app.py:54]().
- **JSON Encoding**: A `CustomJSONEncoder` handles `numpy` types and `bytes` (base64) for API responses [py-src/data_formulator/app.py:86-94]().

### Logging and Troubleshooting
- **File Logging**: Logs are persisted to `<DATA_FORMULATOR_HOME>/logs/data_formulator.log` [py-src/data_formulator/app.py:162-164]().
- **Sanitization**: A `SensitiveDataFilter` redacts API keys and tokens from logs before they are written to disk [py-src/data_formulator/app.py:159-168]().
- **Log Viewer**: Users can view runtime logs directly in the UI via the `LogViewerDialog` [src/views/ModelSelectionDialog.tsx:64]().

**Sources:** [py-src/data_formulator/app.py:49-94](), [py-src/data_formulator/app.py:148-170]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODESPACES.md](CODESPACES.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [docs/dev-guides/14-model-capability-runtime-degradation.md](docs/dev-guides/14-model-capability-runtime-degradation.md)
- [package.json](package.json)
- [py-src/data_formulator/agents/agent_code_explanation.py](py-src/data_formulator/agents/agent_code_explanation.py)
- [py-src/data_formulator/agents/client_utils.py](py-src/data_formulator/agents/client_utils.py)
- [py-src/data_formulator/app.py](py-src/data_formulator/app.py)
- [pyproject.toml](pyproject.toml)
- [src/views/ModelSelectionDialog.tsx](src/views/ModelSelectionDialog.tsx)
- [tests/backend/agents/test_client_utils.py](tests/backend/agents/test_client_utils.py)
- [uv.lock](uv.lock)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Data Formulator's system architecture, including the three-tier structure, core technologies, component organization, and deployment model. It maps high-level system concepts to concrete code entities (classes, functions, routes, files) to facilitate navigation of the codebase.

For detailed information about specific subsystems:
- [Frontend Architecture](#3.1) — Document the React + Redux + Material-UI frontend architecture including component hierarchy, routing, build system (Vite), layout tokens, and the split-pane workspace engine.
- [Backend Architecture](#3.2) — Explain the Flask backend structure including blueprint registration, agent routes, tables routes, session-based database management, and the unified error handling protocol (AppError, json_ok, stream_error_event).
- [Data Flow and AI Pipeline](#3.3) — Document how data flows through the system from ingestion through transformation to visualization, including the NDJSON streaming protocol used by all agent endpoints, AI agent processing, and the DraftNode lifecycle.
- [State Management](#3.4) — Explain Redux state management including the dfSlice structure, actions, selectors, async thunks, state migrations, and the auto-save mechanism.

## Architectural Overview

Data Formulator follows a **three-tier client-server architecture** with clear separation of concerns between presentation, application logic, and data storage layers.

### Three-Tier Architecture Mapping

```mermaid
graph TB
    subgraph ClientTier["Client Tier (Browser)"]
        AppFC["AppFC<br/>src/app/App.tsx"]
        DataFormulatorFC["DataFormulatorFC<br/>src/views/DataFormulator.tsx"]
        dfSlice["dfSlice<br/>src/app/dfSlice.ts"]
        fetchWithSession["fetchWithSession()<br/>src/app/utils.ts"]
    end
    
    subgraph AppTier["Application Tier (Python Flask)"]
        FlaskApp["Flask(__name__)<br/>py-src/data_formulator/app.py"]
        tables_bp["tables_bp<br/>py-src/data_formulator/tables_routes.py"]
        agent_bp["agent_bp<br/>py-src/data_formulator/agent_routes.py"]
        sse_bp["sse_bp<br/>py-src/data_formulator/sse_routes.py"]
        get_client["Client<br/>py-src/data_formulator/agents/client_utils.py"]
    end
    
    subgraph DataTier["Data Tier"]
        get_db_for_session["get_db_for_session()<br/>py-src/data_formulator/db_manager.py"]
        DuckDBConnection["duckdb.Connection<br/>session_{id}.db"]
        DATA_LOADERS["DATA_LOADERS registry<br/>py-src/data_formulator/data_loader/__init__.py"]
    end
    
    AppFC -->|"renders"| DataFormulatorFC
    DataFormulatorFC -->|"dispatches actions"| dfSlice
    fetchWithSession -->|"HTTP POST/GET"| FlaskApp
    dfSlice -->|"async thunks call"| fetchWithSession
    
    FlaskApp -->|"app.register_blueprint()"| tables_bp
    FlaskApp -->|"app.register_blueprint()"| agent_bp
    FlaskApp -->|"app.register_blueprint()"| sse_bp
    
    agent_bp -->|"calls"| get_client
    tables_bp -->|"calls"| get_db_for_session
    agent_bp -->|"calls"| get_db_for_session
    
    get_db_for_session -->|"creates/retrieves"| DuckDBConnection
    tables_bp -->|"uses loaders from"| DATA_LOADERS
    DATA_LOADERS -->|"ingest_data() writes to"| DuckDBConnection
```

**Key Architectural Principles:**

| Principle | Implementation |
|-----------|----------------|
| **Separation of Concerns** | `AppFC` (routing), `DataFormulatorFC` (workspace), `dfSlice` (state), blueprints (API routes). |
| **Session Isolation** | Per-session DuckDB files managed by `flask-session` and `db_manager.py`. |
| **AI-Agnostic Backend** | `Client` class abstracts LiteLLM/OpenAI/Azure/Ollama providers [py-src/data_formulator/agents/client_utils.py:20-20](). |
| **Extensible Data Sources** | `ExternalDataLoader` subclasses registered in the data loader system. |
| **Stateful UI** | Redux Toolkit for state with persistent session support [package.json:29-29](). |

**Sources:** [py-src/data_formulator/app.py:49-85](), [src/app/dfSlice.ts:7-13](), [py-src/data_formulator/agents/client_utils.py:20-55]()

## Component Organization

The codebase is organized into two primary packages with distinct responsibilities and a clear import hierarchy.

### Repository Structure with Key Components

```mermaid
graph TB
    subgraph Frontend["Frontend (src/)"]
        AppTSX["App.tsx<br/>AppFC component<br/>Routing & App Bar"]
        DataFormulatorTSX["DataFormulator.tsx<br/>DataFormulatorFC<br/>Main workspace layout"]
        dfSlice["dfSlice.ts<br/>Redux store<br/>dfActions, dfSelectors"]
        VisualizationView["VisualizationView.tsx<br/>VisualizationViewFC<br/>Vega-Lite rendering"]
        DataThread["DataThread.tsx<br/>DataThread<br/>Lineage visualization"]
        EncodingShelf["EncodingShelfCard.tsx<br/>EncodingShelfCard<br/>Chart configuration UI"]
        ConceptShelf["ConceptShelf.tsx<br/>ConceptShelf<br/>Field browser"]
        DataView["DataView.tsx<br/>FreeDataViewFC<br/>Table display"]
        utils["utils.ts<br/>fetchWithSession()<br/>getUrls()"]
    end
    
    subgraph Backend["Backend (py-src/data_formulator/)"]
        app_py["app.py<br/>Flask app instance<br/>run_app()"]
        tables_routes["tables_routes.py<br/>tables_bp<br/>@tables_bp.route()"]
        agent_routes["agent_routes.py<br/>agent_bp<br/>@agent_bp.route()"]
        llm_client["client_utils.py<br/>Client class"]
        db_manager["db_manager.py<br/>get_db_for_session()"]
        agent_code_explanation["agent_code_explanation.py<br/>CodeExplanationAgent"]
    end
    
    AppTSX -->|"renders"| DataFormulatorTSX
    DataFormulatorTSX -->|"renders"| VisualizationView
    DataFormulatorTSX -->|"renders"| DataThread
    VisualizationView -->|"renders"| EncodingShelf
    DataThread -->|"renders"| ConceptShelf
    DataThread -->|"renders"| DataView
    
    dfSlice -->|"uses"| utils
    utils -->|"HTTP requests to"| app_py
    
    app_py -->|"registers"| tables_routes
    app_py -->|"registers"| agent_routes
    
    agent_routes -->|"imports"| llm_client
    agent_routes -->|"calls"| agent_code_explanation
```

**Sources:** [py-src/data_formulator/app.py:49-121](), [py-src/data_formulator/agents/agent_code_explanation.py:151-178](), [src/views/ModelSelectionDialog.tsx:93-141]()

## Technology Stack

Data Formulator leverages modern web and AI technologies across its tiers:

### Client Tier Technologies
- **UI Framework:** React 18.2 with Material UI (MUI) 7.1.1 [package.json:63-69]().
- **State Management:** Redux Toolkit (@reduxjs/toolkit) [package.json:29-29]().
- **Visualization:** Vega, Vega-Lite, and the Flint chart engine [package.json:49-86]().
- **Rich Text:** Tiptap for AI-generated reports [package.json:30-38]().

### Application Tier Technologies
- **Web Framework:** Flask with Flask-Session for server-side state [pyproject.toml:25-66]().
- **LLM Gateway:** LiteLLM for unified access to OpenAI, Azure, Anthropic, and Ollama [pyproject.toml:34-34]().
- **Database:** DuckDB for high-performance analytical queries [pyproject.toml:36-36]().
- **Data Science:** Pandas and NumPy for data manipulation [pyproject.toml:24-37]().

**Sources:** [package.json:17-88](), [pyproject.toml:23-67]()

## Application Lifecycle

### Startup Sequence
1. **CLI Invocation:** The user runs `data_formulator` (defined in `pyproject.toml` [pyproject.toml:103-103]()).
2. **Flask Initialization:** `app.py` configures the Flask instance, including session storage in `DATA_FORMULATOR_HOME` [py-src/data_formulator/app.py:49-79]().
3. **Frontend Mounting:** The React app mounts, initializing the Redux store and checking for existing sessions.
4. **Model Discovery:** The frontend queries available models and populates the `ModelSelectionDialog` [src/views/ModelSelectionDialog.tsx:169-172]().
5. **Agent Readiness:** The `AnalystAgent` (Unified Agent) becomes available for processing NL queries and tool calls.

**Sources:** [py-src/data_formulator/app.py:49-85](), [src/views/ModelSelectionDialog.tsx:93-180]()

## Session and Storage Architecture

Data Formulator supports different deployment profiles by varying its storage backend:
- **Local Mode:** Uses the local filesystem for DuckDB files and workspace metadata [py-src/data_formulator/app.py:100-103]().
- **Ephemeral Mode:** Used for anonymous multi-user deployments; data is lost after session expiry [py-src/data_formulator/app.py:97-102]().
- **Azure Blob Mode:** Offloads workspace storage to Azure Blob Storage for cloud deployments [py-src/data_formulator/app.py:115-117]().

**Sources:** [py-src/data_formulator/app.py:97-121](), [DEVELOPMENT.md:206-208]()

## AI and Agent Architecture

The system uses a unified agent framework where the **AnalystAgent** coordinates specialized skills:
- **Data Transformation:** Generates SQL and Python via the `CodeExplanationAgent` [py-src/data_formulator/agents/agent_code_explanation.py:151-151]().
- **Model Interaction:** The `Client` class in `client_utils.py` handles provider-specific nuances like model name prefixing for Gemini/Anthropic/Ollama [py-src/data_formulator/agents/client_utils.py:29-52]() and salvaging tool calls from content for weaker models [py-src/data_formulator/agents/client_utils.py:170-176]().

**Sources:** [py-src/data_formulator/agents/client_utils.py:1-176](), [py-src/data_formulator/agents/agent_code_explanation.py:16-62]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/desktop-build.yml](.github/workflows/desktop-build.yml)
- [packaging/data_formulator_desktop.spec](packaging/data_formulator_desktop.spec)
- [py-src/data_formulator/desktop.py](py-src/data_formulator/desktop.py)
- [src/app/App.tsx](src/app/App.tsx)
- [src/app/layout.ts](src/app/layout.ts)
- [src/app/store.ts](src/app/store.ts)
- [src/app/tokens.ts](src/app/tokens.ts)
- [src/app/utils.tsx](src/app/utils.tsx)
- [src/views/DataFormulator.tsx](src/views/DataFormulator.tsx)
- [tests/frontend/unit/app/rehydrateBackfill.test.ts](tests/frontend/unit/app/rehydrateBackfill.test.ts)
- [vite.config.ts](vite.config.ts)

</details>



## Purpose and Scope

This page documents the technical architecture of Data Formulator's frontend, including the technology stack, build system, component hierarchy, state management patterns, and UI framework choices. For information about specific UI components and their functionality, see [Core Components](#4). For details about state management data structures, see [Redux State Structure](#7.2).

## Technology Stack

Data Formulator's frontend is built with modern web technologies optimized for interactive data visualization applications:

| Category | Technology | Version | Purpose |
|----------|-----------|---------|---------|
| UI Framework | React | ^18.2.0 | Component-based UI rendering |
| Language | TypeScript | ^4.9.5 | Type-safe development |
| Build Tool | Vite | ^5.4.19 | Fast development and optimized builds |
| State Management | Redux Toolkit | ^1.8.6 | Centralized application state |
| UI Components | Material-UI (MUI) | ^5.15.11 | Design system and components |
| Data Grid | AG-Grid | ^32.0.2 | High-performance table rendering |
| Visualization | Vega-Lite / Flint | ^5.5.0 / - | Declarative chart specifications |
| Routing | React Router | ^6.22.0 | Client-side navigation |
| Layout Engine | Allotment | ^1.19.0 | Split-pane workspace management |

**Sources:** [package.json:1-87](), [src/views/DataFormulator.tsx:16-17]()

## Build System and Development Toolchain

### Vite Configuration

Data Formulator uses Vite as its build tool, providing fast hot-module replacement (HMR) during development and optimized production builds. The development server proxies `/api` requests to the Flask backend (default port 5567).

```mermaid
graph LR
    subgraph "Development"
        Source["src/**/*.tsx<br/>TypeScript/React"] --> ViteDev["vite dev server<br/>:5173"]
        ViteDev --> HMR["Hot Module<br/>Replacement"]
        ViteDev --> Proxy["Proxy /api<br/>to :5567"]
    end
    
    subgraph "Production Build"
        Source --> ViteBuild["vite build"]
        ViteBuild --> Transpile["TypeScript → JavaScript"]
        Transpile --> Bundle["Code Splitting<br/>(manualChunks)"]
        Bundle --> Dist["py-src/data_formulator/dist"]
    end
```

The build configuration uses `manualChunks` to separate large dependencies like MUI, Vega, and D3 into distinct vendor bundles for better caching.

**Sources:** [vite.config.ts:8-57](), [package.json:51-54]()

## Application Root and Component Hierarchy

### App Entry Point

The `AppFC` component serves as the application root. It manages the global `ThemeProvider`, React Router `RouterProvider`, and session-level concerns like auto-save and global model fetching.

```mermaid
graph TB
    AppFC["AppFC<br/>(App.tsx)"]
    AppFC --> LayoutProvider["LayoutProvider<br/>(Context for density/width)"]
    AppFC --> Router["RouterProvider<br/>(React Router)"]
    
    Router --> Layout["Layout<br/>(AppBar + Outlet)"]
    Layout --> AppBar["AppBar<br/>(Global Nav)"]
    Layout --> DataFormulatorFC["DataFormulatorFC<br/>(Main Workspace)"]
    Layout --> About["About Page"]
    
    DataFormulatorFC --> DndProvider["DndProvider<br/>(React DnD)"]
    DataFormulatorFC --> Allotment["Allotment<br/>(Split Pane Engine)"]
```

The `AppFC` initializes critical application state on mount, such as fetching global models and syncing Vega locales.

**Sources:** [src/app/App.tsx:489-676](), [src/app/App.tsx:755-840](), [src/views/DataFormulator.tsx:99-160]()

### Workspace Layout (Allotment)

The workspace uses the `Allotment` split-pane engine to manage the relationship between the `DataThread` (lineage view) and the `VisualizationView`.

- **Left Pane:** `DataSourceSidebar` (collapsible rail).
- **Center Pane:** `DataThread` (visualizes derivation graph).
- **Right Pane:** `VisualizationView` (charts and data grid).

The layout is responsive, calculating the number of thread columns based on available width classes (`floor`, `compact`, `standard`, `wide`, `ultra`).

**Sources:** [src/views/DataFormulator.tsx:210-280](), [src/app/layout.ts:122-128]()

## Design System and Layout Tokens

### Layout Tokens

Data Formulator uses a centralized layout system in `src/app/layout.ts`. It defines "Density" (`compact` to `spacious`) and "Width Classes" to govern UI spacing without hardcoding pixel values in components.

| Token Category | Usage |
|----------------|-------|
| `TEXT_RAMP` | Scaled font sizes (xxs to xxl) |
| `ICON_RAMP` | Scaled MUI icon sizes |
| `REFERENCE` | Baseline dimensions for cards (248px), rails (40px), and sidebars |

**Sources:** [src/app/layout.ts:71-118]()

### Design Tokens

Visual constants are managed as tokens to ensure consistency across Material-UI components and custom SCSS.

- **Borders:** `borderColor.divider` (0.12 alpha) for sections, `borderColor.component` (0.10 alpha) for cards.
- **Shadows:** Ranging from `sm` (resting cards) to `xl` (floating dialogs).
- **Radius:** `sm` (4px) for inputs, `md` (8px) for panels.

**Sources:** [src/app/tokens.ts:14-128]()

## State Management Architecture

### Redux Store and dfSlice

The frontend uses Redux Toolkit with a primary slice `dfSlice`. The state includes `inputTables`, `derivedTables`, `charts`, and `activeWorkspace`.

```mermaid
graph LR
    subgraph "Redux Store (store.ts)"
        Reducer["dataFormulatorReducer"]
        Persist["Redux Persist<br/>(LocalForage)"]
    end
    
    subgraph "dfSlice (dfSlice.ts)"
        State["DataFormulatorState"]
        Actions["dfActions<br/>(Sync Reducers)"]
        Thunks["Async Thunks<br/>(API Calls)"]
    end
    
    Thunks --> API["Backend API<br/>(apiClient.ts)"]
    Actions --> State
    Persist --> State
```

### Persistence and Migrations

State is persisted to `localforage`. A `migrateState` function handles versioning to prevent crashes when the state schema changes. Specific fields like `serverConfig` and `globalModels` are blacklisted from persistence to ensure they are fetched fresh.

**Sources:** [src/app/store.ts:26-46](), [src/app/dfSlice.ts:250-400]()

## Build and Deployment Artifacts

The frontend is packaged for desktop use via PyInstaller, which bundles the Vite `dist` directory into the Python application.

- **Desktop Build:** Uses `pywebview` to render the frontend in a native window.
- **DPI Awareness:** On Windows, `SetProcessDpiAwarenessContext` is called to ensure the WebView2 content scales correctly on high-DPI displays.
- **CI/CD:** GitHub Actions build the frontend using `yarn build` before running `pyinstaller`.

**Sources:** [packaging/data_formulator_desktop.spec:14-15](), [py-src/data_formulator/desktop.py:144-160](), [.github/workflows/desktop-build.yml:51-61]()

## Key Utility Patterns

### API Communication

The frontend uses a centralized `getUrls` utility and an `apiRequest` wrapper (via `fetchWithIdentity`) that automatically injects:
- `X-Identity-Id`: Unique browser or user ID.
- `X-Workspace-Id`: The current active workspace context.

**Sources:** [src/app/utils.tsx:15-88](), [src/app/utils.tsx:175-200]()

### Auto-Save Mechanism

The `useAutoSave` hook monitors the Redux state and triggers `saveWorkspaceState` to the backend whenever serializable changes occur, ensuring data persistence without manual user action.

**Sources:** [src/app/useAutoSave.ts](), [src/app/App.tsx:65]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/log-sanitization.mdc](.cursor/rules/log-sanitization.mdc)
- [docs/dev-guides/14-model-capability-runtime-degradation.md](docs/dev-guides/14-model-capability-runtime-degradation.md)
- [py-src/data_formulator/agents/agent_code_explanation.py](py-src/data_formulator/agents/agent_code_explanation.py)
- [py-src/data_formulator/agents/agent_data_loading_chat.py](py-src/data_formulator/agents/agent_data_loading_chat.py)
- [py-src/data_formulator/agents/client_utils.py](py-src/data_formulator/agents/client_utils.py)
- [py-src/data_formulator/app.py](py-src/data_formulator/app.py)
- [py-src/data_formulator/error_handler.py](py-src/data_formulator/error_handler.py)
- [py-src/data_formulator/routes/agents.py](py-src/data_formulator/routes/agents.py)
- [py-src/data_formulator/routes/tables.py](py-src/data_formulator/routes/tables.py)
- [py-src/data_formulator/security/log_sanitizer.py](py-src/data_formulator/security/log_sanitizer.py)
- [src/views/DataLoadingChat.tsx](src/views/DataLoadingChat.tsx)
- [src/views/ModelSelectionDialog.tsx](src/views/ModelSelectionDialog.tsx)
- [tests/backend/agents/test_client_utils.py](tests/backend/agents/test_client_utils.py)
- [tests/backend/agents/test_data_loading_discovery_tools.py](tests/backend/agents/test_data_loading_discovery_tools.py)
- [tests/backend/data/test_source_metadata.py](tests/backend/data/test_source_metadata.py)
- [tests/backend/data/test_superset_smart_filter.py](tests/backend/data/test_superset_smart_filter.py)
- [tests/backend/errors/test_error_handler.py](tests/backend/errors/test_error_handler.py)
- [tests/backend/security/test_log_sanitizer.py](tests/backend/security/test_log_sanitizer.py)

</details>



## Purpose and Scope

This document covers the backend architecture of Data Formulator, focusing on the Flask-based web server, session-based workspace management, and the unified communication protocol between the frontend and AI agents. The backend serves as a bridge between the React frontend and core data services (DuckDB, Parquet) and LLM providers.

For details on the AI transformation logic, see [Data Flow and AI Pipeline](3.3). For information on how models are configured, see [Model Configuration and Selection](6.1).

## Overall Backend Architecture

The backend is built on Flask with a modular blueprint architecture. It manages user sessions, provides isolated data environments via DuckDB, and exposes streaming endpoints for AI interactions.

Title: Backend System Components
```mermaid
graph TB
    subgraph "Flask Application Layer [app.py]"
        FlaskApp["Flask(__name__)"]
        SessionMgmt["flask-session (FileSystem/Cachelib)"]
        StaticFiles["dist/ (Static Assets)"]
        ErrorHandler["error_handler.py"]
    end
    
    subgraph "Blueprints [routes/]"
        AgentBP["agent_bp (/api/agent)"]
        TablesBP["tables_bp (/api/tables)"]
    end
    
    subgraph "Data & Workspace Layer"
        WorkspaceFact["workspace_factory.py"]
        WS["Workspace Instance"]
        DuckDB["DuckDB (Session Storage)"]
        Parquet["Parquet Files (Tables)"]
    end
    
    subgraph "AI Agent Layer"
        AnalystAgent["AnalystAgent"]
        Client["client_utils.py (LiteLLM)"]
        Sandbox["SandboxSession (Code Execution)"]
    end
    
    FlaskApp --> AgentBP
    FlaskApp --> TablesBP
    FlaskApp --> SessionMgmt
    
    AgentBP --> AnalystAgent
    TablesBP --> WorkspaceFact
    WorkspaceFact --> WS
    WS --> DuckDB
    WS --> Parquet
    
    AnalystAgent --> Client
    AnalystAgent --> Sandbox
```
**Sources:** [py-src/data_formulator/app.py:48-79](), [py-src/data_formulator/routes/agents.py:70-75](), [py-src/data_formulator/routes/tables.py:31-36]()

## Flask Application and Blueprints

The application entry point is `app.py`, which initializes the Flask instance, configures session storage, and registers functional blueprints.

### Application Initialization
The server uses `flask-session` with a filesystem backend to store session state, bypassing the 4KB cookie limit to support larger identity tokens [py-src/data_formulator/app.py:58-79](). It also configures a `CustomJSONEncoder` to handle `numpy` types and binary data serialization [py-src/data_formulator/app.py:86-94]().

### Blueprint Registration
The backend logic is partitioned into two primary blueprints:
1.  **`agent_bp`**: Handles AI-driven interactions, including streaming agent responses and data operation previews [py-src/data_formulator/routes/agents.py:70-75]().
2.  **`tables_bp`**: Manages data ingestion, table metadata, and direct DuckDB queries [py-src/data_formulator/routes/tables.py:31-36]().

**Sources:** [py-src/data_formulator/app.py:48-94](), [py-src/data_formulator/routes/agents.py:70-75](), [py-src/data_formulator/routes/tables.py:31-36]()

## Session-Based Database Management

Data Formulator ensures data isolation by creating a unique `Workspace` for each user identity.

Title: Session-to-Code Mapping
```mermaid
sequenceDiagram
    participant FE as "Frontend (App.tsx)"
    participant BE as "Backend (routes/tables.py)"
    participant WF as "workspace_factory.py"
    participant WS as "Workspace (datalake/workspace.py)"

    FE->>BE: GET /api/tables/list-tables
    BE->>BE: get_identity_id()
    BE->>WF: get_workspace(identity_id)
    WF->>WS: Instantiate Workspace
    WS->>WS: Load session_state.json & DuckDB
    BE-->>FE: Return JSON Table List
```
**Sources:** [py-src/data_formulator/routes/tables.py:34-36](), [py-src/data_formulator/workspace_factory.py:1-20](), [py-src/data_formulator/auth/identity.py:1-30]()

### Workspace Management
The `get_workspace` function resolves the storage backend (local, ephemeral, or Azure Blob) based on the server configuration [py-src/data_formulator/app.py:100-114](). Each workspace manages its own DuckDB connection and Parquet file catalog, ensuring that one user's data is never visible to another.

## Unified Communication Protocol

The backend uses a strict protocol for error handling and streaming to ensure the frontend can gracefully handle LLM failures and long-running agent tasks.

### Error Handling Protocol
Data Formulator uses a unified error envelope defined in `error_handler.py`.
*   **`AppError`**: A custom exception class containing an `ErrorCode`, a user-friendly `message`, and optional technical `detail` [py-src/data_formulator/errors.py:1-50]().
*   **`json_ok(data)`**: A helper to wrap successful responses in a standard JSON structure [py-src/data_formulator/error_handler.py:14-16]().
*   **`classify_and_wrap_llm_error(exc)`**: Intercepts raw exceptions from LiteLLM/OpenAI and maps them to standard codes like `LLM_RATE_LIMIT` or `LLM_AUTH_FAILED` while sanitizing the message for the UI [py-src/data_formulator/error_handler.py:76-100]().

### Streaming Protocol (NDJSON)
Agent endpoints (like `/api/agent/analyst-streaming`) return a `multipart/x-mixed-replace` or simple NDJSON stream. Each line is a JSON object with a `type` field:
*   `type: "chunk"`: Partial text or tool-call delta.
*   `type: "warning"`: Non-fatal advisory notices (e.g., "table truncated") [py-src/data_formulator/error_handler.py:137-158]().
*   `type: "error"`: Fatal stream error formatted via `stream_error_event(error)` [py-src/data_formulator/error_handler.py:107-130]().

**Sources:** [py-src/data_formulator/error_handler.py:1-200](), [py-src/data_formulator/errors.py:1-50]()

## Key Backend Routes

### Agent Routes (`/api/agent`)
| Route | Method | Function | Purpose |
| :--- | :--- | :--- | :--- |
| `/analyst-streaming` | POST | `analyst_streaming()` | Main entry point for the Analyst Agent loop. |
| `/data-operation-preview` | POST | `preview_data_operation()` | Fetches sample rows for proposed data loading steps [py-src/data_formulator/routes/agents.py:78-147](). |
| `/code-explanation` | POST | `explain_code()` | Runs the `CodeExplanationAgent` to describe derived fields [py-src/data_formulator/agents/agent_code_explanation.py:151-180](). |

### Tables Routes (`/api/tables`)
| Route | Method | Function | Purpose |
| :--- | :--- | :--- | :--- |
| `/get-table` | GET | `get_table_data()` | Retrieves rows with support for DuckDB-based pushdown filtering [py-src/data_formulator/routes/tables.py:104-180](). |
| `/create-table` | POST | `create_table()` | Ingests CSV/JSON/Parquet files into the workspace. |
| `/query` | POST | `query_table()` | Executes custom SQL against the session DuckDB. |

**Sources:** [py-src/data_formulator/routes/agents.py:70-150](), [py-src/data_formulator/routes/tables.py:31-200]()

## AI Client Integration

All LLM calls are routed through the `Client` class in `client_utils.py`, which wraps `litellm`.

Title: AI Request Flow
```mermaid
graph LR
    subgraph "Agent Logic"
        Agent["AnalystAgent / CodeExplanationAgent"]
    end
    
    subgraph "Communication Client [client_utils.py]"
        ClientObj["Client.get_completion()"]
        Salvage["_salvage_tool_calls_from_content()"]
        ImageRetry["Image Degradation Loop"]
    end
    
    subgraph "External"
        LiteLLM["LiteLLM Library"]
        Models["OpenAI / Anthropic / Ollama"]
    end
    
    Agent --> ClientObj
    ClientObj --> Salvage
    ClientObj --> ImageRetry
    ClientObj --> LiteLLM
    LiteLLM --> Models
```

The `Client` class implements a "salvage" mechanism to recover JSON tool calls from models that fail to use the native tool-calling API [py-src/data_formulator/agents/client_utils.py:170-190](). It also handles runtime capability degradation, such as automatically retrying without images if a model reports a deserialization error [docs/dev-guides/14-model-capability-runtime-degradation.md:1-50]().

**Sources:** [py-src/data_formulator/agents/client_utils.py:1-200](), [docs/dev-guides/14-model-capability-runtime-degradation.md:1-50]()

---

# Page: Data Flow and AI Pipeline

# Data Flow and AI Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-src/data_formulator/agents/agent_data_loading_chat.py](py-src/data_formulator/agents/agent_data_loading_chat.py)
- [py-src/data_formulator/routes/agents.py](py-src/data_formulator/routes/agents.py)
- [src/app/dfSlice.tsx](src/app/dfSlice.tsx)
- [src/i18n/locales/en/common.json](src/i18n/locales/en/common.json)
- [src/i18n/locales/zh/common.json](src/i18n/locales/zh/common.json)
- [src/views/DataLoadingChat.tsx](src/views/DataLoadingChat.tsx)
- [src/views/DataThread.tsx](src/views/DataThread.tsx)
- [src/views/InteractionEntryCard.tsx](src/views/InteractionEntryCard.tsx)
- [src/views/SimpleChartRecBox.tsx](src/views/SimpleChartRecBox.tsx)
- [src/views/VisualizationView.tsx](src/views/VisualizationView.tsx)
- [tests/backend/agents/test_data_loading_discovery_tools.py](tests/backend/agents/test_data_loading_discovery_tools.py)

</details>



This page details how data flows through Data Formulator from initial ingestion to final visualization, focusing on the AI-powered transformation pipeline, the **DraftNode** lifecycle, and the **NDJSON streaming protocol** used by agent endpoints.

---

## Data Flow Overview

Data Formulator follows a cyclic workflow where users iteratively transform and visualize data. The flow begins with data ingestion, progresses through chart configuration, triggers AI-based transformations when needed, and produces derived tables that feed back into the visualization pipeline.

### High-Level Flow Diagram

```mermaid
graph TB
    Upload["User uploads/pastes data"]
    CreateTable["Create DictTable in Redux"]
    ConfigChart["User configures Chart<br/>with EncodingMap"]
    CheckFields["Check if all fields exist"]
    DirectViz["Generate visualization<br/>using Vega-Lite"]
    ClickFormulate["User clicks Formulate button"]
    SelectBase["selectBaseTables()<br/>determine required tables"]
    BuildPayload["Build API request payload<br/>with tables, fields, prompt"]
    SendAPI["POST to /api/agent/analyst-streaming"]
    AIProcess["AnalystAgent: Tool-calling loop<br/>(execute_python, visualize, etc.)"]
    Streaming["NDJSON Stream: 'heartbeat', 'notification', 'action'"]
    ReturnResult["Result: rows, code, dialog"]
    CreateDerived["Create new DictTable<br/>with derive metadata"]
    UpdateState["Update Redux state"]
    CreateChart["Create new Chart<br/>or update existing"]
    
    Upload --> CreateTable
    CreateTable --> ConfigChart
    ConfigChart --> CheckFields
    CheckFields -->|"All fields exist"| DirectViz
    CheckFields -->|"Custom fields needed"| ClickFormulate
    ClickFormulate --> SelectBase
    SelectBase --> BuildPayload
    BuildPayload --> SendAPI
    SendAPI --> AIProcess
    AIProcess --> Streaming
    Streaming --> ReturnResult
    ReturnResult --> CreateDerived
    CreateDerived --> UpdateState
    UpdateState --> CreateChart
    CreateChart --> ConfigChart
```

**Sources:** [src/views/EncodingShelfCard.tsx:251-746](), [src/views/DataThread.tsx:165-220](), [py-src/data_formulator/routes/agents.py:37-41]()

---

## NDJSON Streaming Protocol

All AI agent endpoints (e.g., `/api/agent/analyst-streaming`, `/api/agent/data-loading-chat`) use a line-delimited JSON (NDJSON) protocol to provide real-time feedback to the UI.

### Message Types
Each chunk in the stream is a `SSEMessage` object:

| Type | Description |
| :--- | :--- |
| `heartbeat` | Sent periodically to keep the connection alive. |
| `notification` | Text updates about the agent's progress (e.g., "Running code...", "Inspecting data"). |
| `action` | Structured data indicating a tool call or a final result (e.g., a new table or chart). |

### Backend Implementation
The backend uses a wrapper `_with_warnings` to inject accumulated warnings into the stream before application chunks are yielded.

```python
# From py-src/data_formulator/routes/agents.py:150-164
def _with_warnings(gen):
    from data_formulator.error_handler import flush_stream_warnings
    for chunk in gen:
        for w in flush_stream_warnings():
            yield w
        yield chunk
```

**Sources:** [src/app/dfSlice.tsx:62-67](), [py-src/data_formulator/routes/agents.py:150-164]()

---

## AI Agent Processing: The Analyst Agent

The `AnalystAgent` is the central intelligence of the system, replacing legacy specialized agents. It operates in a tool-calling loop where it can reason, execute code, and ask for user clarification.

### Core Skills and Tools
The agent has access to several skills, defined by `SKILL.md` and `tools.json` files:
- **`execute_python_script`**: Runs pandas/numpy code in a sandbox.
- **`visualize`**: Generates chart specifications.
- **`inspect_source_data`**: Samples rows and schema from tables.
- **`ask_user`**: Pauses execution to request missing information.

### Clarification Lifecycle
When the agent needs more information, it emits a `clarify` event. The UI renders this via the `ClarificationPanel`.

```mermaid
sequenceDiagram
    participant UI as React Frontend
    participant API as /api/agent/analyst-streaming
    participant Agent as AnalystAgent
    UI->>API: User Request
    Agent->>Agent: Reasoning
    Agent->>API: Action: clarify (questions)
    API->>UI: NDJSON {type: "action", data: {type: "clarify", ...}}
    UI->>UI: Render ClarificationPanel
    UI->>API: User submits answers
    Agent->>Agent: Process answers
    Agent->>API: Final Result
```

**Sources:** [src/views/SimpleChartRecBox.tsx:31-32](), [py-src/data_formulator/agents/agent_data_loading_chat.py:37-53](), [src/views/DataLoadingChat.tsx:39-41]()

---

## The DraftNode Lifecycle

Data Formulator uses a **DraftNode** mechanism to manage the transition from AI-generated suggestions to committed state in the Redux store.

### 1. Creation
When an agent proposes a transformation or a new visualization, it is first added to the `state.draftNodes` map. A `DraftNode` contains the proposed `table`, `chart`, and `report` content.

### 2. Promotion
If the user accepts the suggestion (e.g., by clicking "Confirm" or interacting with the chart), the system "promotes" the draft.

```typescript
// From src/app/dfSlice.tsx (implied logic)
// Promotion moves content from draftNodes to the primary tables/charts collections.
```

### 3. Cleaning
Unused draft nodes are cleaned up to prevent state bloat. The `DraftNode` lifecycle ensures that experimental AI outputs do not clutter the user's primary workspace until explicitly approved.

**Sources:** [src/app/dfSlice.tsx:5-7](), [src/app/dfSlice.tsx:119-124]()

---

## Data Ingestion and Table Creation

### DictTable Structure
All ingested data is converted into `DictTable` objects stored in `state.tables`.

| Property | Type | Description |
| :--- | :--- | :--- |
| `id` | string | Unique table identifier. |
| `rows` | any[] | Array of row objects (empty if virtual). |
| `names` | string[] | Column names. |
| `derive` | `DeriveMetadata` | Transformation metadata (code, source tables, dialog). |
| `virtual` | `VirtualTableInfo` | DuckDB table reference for large datasets. |

### Field Resolution
The system extracts active fields from the encoding map and checks which ones exist in the current table using `conceptShelfItems`.

```mermaid
graph LR
    EncodingMap["EncodingMap<br/>{x: {fieldID: 'concept-123'}}"]
    ConceptShelf["conceptShelfItems array"]
    FindField["Find FieldItem by ID"]
    CheckExists["Check if field.name exists in table"]
    UseExisting["Use existing field"]
    NeedDerive["Requires AI derivation"]
    
    EncodingMap --> ConceptShelf
    ConceptShelf --> FindField
    FindField --> CheckExists
    CheckExists -->|"exists"| UseExisting
    CheckExists -->|"not exists"| NeedDerive
```

**Sources:** [src/app/dfSlice.tsx:39-47](), [src/views/EncodingShelfCard.tsx:301-307]()

---

## Data Visualization Assembly

### Vega-Lite Specification
The `assembleVegaChart` utility generates the final specification for the `VisualizationView`.

1. **Template Selection**: Retrieves a `ChartTemplate` (e.g., Bar Chart, Scatter Plot).
2. **Encoding Mapping**: Maps the `EncodingMap` to Vega-Lite channels (x, y, color).
3. **Data Preparation**: Uses `prepVisTable` to handle aggregations (sum, mean, count) using `d3.flatGroup`.

```typescript
// From src/app/utils.tsx:138-145
export function prepVisTable(table: any[], allFields: FieldItem[], encodingMap: EncodingMap) {
    let { aggregateFields, groupByFields } = extractFieldsFromEncodingMap(encodingMap, allFields);
    // ... grouping and aggregation logic using d3 ...
}
```

**Sources:** [src/app/utils.tsx:52-56](), [src/app/utils.tsx:138-190](), [src/views/VisualizationView.tsx:52-56]()

---

## AI Pipeline Implementation Summary

| Component | Responsibility | Key File |
| :--- | :--- | :--- |
| `AnalystAgent` | Core reasoning and tool execution loop. | `py-src/data_formulator/analyst/agent.py` |
| `DataLoadingAgent` | File extraction, URL fetching, and load planning. | `py-src/data_formulator/agents/agent_data_loading_chat.py` |
| `DeriveData` | Backend route for table transformations. | `py-src/data_formulator/routes/agents.py` |
| `SandboxSession` | Namespace persistence for Python execution. | `py-src/data_formulator/analyst/agent.py` |
| `streamRequest` | Frontend utility for NDJSON stream consumption. | `src/app/apiClient.ts` |

**Sources:** [py-src/data_formulator/routes/agents.py:37-41](), [py-src/data_formulator/agents/agent_data_loading_chat.py:1-12](), [src/views/SimpleChartRecBox.tsx:28-30]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/App.tsx](src/app/App.tsx)
- [src/app/dfSlice.tsx](src/app/dfSlice.tsx)
- [src/app/stateMigrations.ts](src/app/stateMigrations.ts)
- [src/app/tableThunks.ts](src/app/tableThunks.ts)
- [src/app/useAutoSave.tsx](src/app/useAutoSave.tsx)
- [src/app/utils.tsx](src/app/utils.tsx)
- [src/views/DataFormulator.tsx](src/views/DataFormulator.tsx)
- [src/views/DataThread.tsx](src/views/DataThread.tsx)
- [src/views/VisualizationView.tsx](src/views/VisualizationView.tsx)

</details>



This document describes the Redux-based state management architecture in Data Formulator. It covers the central Redux store, the `dfSlice` structure, asynchronous operations via thunks, state migrations, and the automated persistence mechanism.

---

## Redux Store Architecture

Data Formulator uses Redux Toolkit for centralized state management. The store is configured in `src/app/store.ts` and the primary application logic resides in the `dataFormulatorSlice` defined in `src/app/dfSlice.tsx`.

### Data Flow and Store Integration

```mermaid
graph TB
    subgraph "State Management Layer"
        store["Redux Store (store.ts)"]
        dfSlice["dfSlice.tsx"]
        persist["Redux Persist / useAutoSave.tsx"]
        migrate["stateMigrations.ts"]
    end

    subgraph "Action Producers"
        UI["React Components"]
        Thunks["Async Thunks (tableThunks.ts, dfSlice.tsx)"]
        SSE["SSE Handler (SSEActions.ts)"]
    end

    UI -->|"dispatch(dfActions.x)"| store
    Thunks -->|"dispatch(fulfilled/rejected)"| store
    SSE -->|"dispatch(handleSSEMessage)"| store
    
    store -->|"selects via dfSelectors"| UI
    store -.->|"serializes via"| persist
    persist -->|"writes to"| Workspace["workspace/session_state.json"]
    Workspace -->|"hydrates & upgrades via"| migrate
    migrate -->|"initializes"| store
```

**Sources:** [src/app/store.ts:1-20](), [src/app/dfSlice.tsx:24-166](), [src/app/useAutoSave.tsx:62-120]()

---

## State Structure (`DataFormulatorState`)

The `DataFormulatorState` interface defines the complete application state tree. Since version 0.8, the state has been restructured to separate input tables from derived tables and to track tabular metadata more granularly.

### Core State Segments

| Field | Type | Purpose |
|-------|------|---------|
| `inputTables` | `InputTable[]` | Base tables loaded by the user (file, DB, etc.). |
| `derivedTables` | `LoadedTableNode[]` | Tables produced by AI transformations or SQL operations. |
| `tableSemantics` | `TableSemanticsInfo[]` | Curated metadata (semantic types, units, custom names). |
| `charts` | `Chart[]` | Visualization specifications. |
| `textTurns` | `TextTurn[]` | Natural language explanations and AI conversation history. |
| `draftNodes` | `DraftNode[]` | Transient states for tables/charts currently being generated. |
| `activeWorkspace` | `WorkspaceSummary` | Metadata about the currently open workspace. |
| `serverConfig` | `ServerConfig` | Global settings pushed from the Flask backend on startup. |

**Sources:** [src/app/dfSlice.tsx:166-260]()

### Tabular Data Resolution
Tabular data (rows) is often stored in the `displayRowsCache` [src/app/displayRowsCache.ts]() rather than Redux to prevent UI lag with large datasets. The Redux state tracks the metadata and derivation lineage.

**Sources:** [src/views/VisualizationView.tsx:53-57](), [src/app/dfSlice.tsx:22-23]()

---

## Actions and Reducers

The `dfSlice` handles synchronous mutations. Key functional areas include:

### Thread and Lineage Management
Data Formulator uses a parent-child relationship to build the Data Thread.
- `promoteDraft`: Converts a `DraftNode` into a concrete `LoadedTableNode` or `Chart` [src/app/dfSlice.tsx:556-590]().
- `deleteTable`: Removes a table and recursively cleans up its descendants in the derivation tree [src/app/dfSlice.tsx:456-486]().

### Chart & Encoding Mutations
- `updateChartEncoding`: Updates a specific channel (x, y, color) for a chart [src/app/dfSlice.tsx:645-653]().
- `createNewChart`: Initializes a fresh chart specification from a `CHART_TEMPLATE` [src/app/dfSlice.tsx:613-625]().

**Sources:** [src/app/dfSlice.tsx:400-797]()

---

## Async Thunks

Complex operations involving the backend or AI agents are implemented as `createAsyncThunk`.

### `loadTable` (Unified Data Ingestion)
Located in `src/app/tableThunks.ts`, this thunk is the entry point for all data loading (CSV, Excel, Database, etc.).

1. **Duplicate Check**: Computes a content hash of the incoming data to prevent redundant loads [src/app/tableThunks.ts:101-131]().
2. **Backend Ingestion**: Calls `/api/tables/create-table` or connector endpoints to persist data in the workspace [src/app/tableThunks.ts:160-200]().
3. **Semantic Inference**: Dispatches `fetchFieldSemanticType` to get AI-generated field descriptions [src/app/tableThunks.ts:243-245]().

**Sources:** [src/app/tableThunks.ts:85-256]()

### AI Pipeline Thunks
- `fetchFieldSemanticType`: Asks the Analyst Agent to describe columns and suggest starter questions [src/app/dfSlice.tsx:327-353]().
- `fetchGlobalModelList`: Retrieves available LLM configurations from the server [src/app/dfSlice.tsx:382-398]().

---

## State Migrations

As the application evolves, the structure of `session_state.json` changes. The `migrateState` function in `src/app/stateMigrations.ts` ensures backward compatibility.

### Migration Mechanism
Each migration is a pure transform that bumps the `__stateVersion`.
- **Version 1**: Backfilled `parentNodeId` for text turns [src/app/stateMigrations.ts:93-106]().
- **Version 2**: Removed legacy `anchored` flags [src/app/stateMigrations.ts:111-121]().
- **Version 3**: Major refactor consolidating `tables` into `inputTables`/`derivedTables` and extracting `tableSemantics` [src/app/stateMigrations.ts:127-180]().

**Sources:** [src/app/stateMigrations.ts:28-180]()

---

## Auto-Save Mechanism

The `useAutoSave` hook provides a debounced persistence layer that syncs the Redux state to the backend workspace.

### Serialization Logic
Before saving, the state is processed by `getSerializableState` to remove sensitive or transient data.

```mermaid
graph LR
    Redux["Redux State"] --> Filter["getSerializableState()"]
    Filter -->|"Strip Secrets"| Exclude["Exclude: api_keys, identity"]
    Filter -->|"Strip Transient"| Trans["Exclude: tableLoadsInFlight, synthesisStatus"]
    Filter -->|"Sanitize"| Connect["stripConnectorPrefillFromEntries()"]
    Connect --> JSON["session_state.json"]
```

**Key Features:**
- **Debounce**: Waits 3000ms after the last change before triggering a save [src/app/useAutoSave.tsx:33]().
- **Sensitive Field Filtering**: Fields like `api_key` or `identity` are never written to disk [src/app/useAutoSave.tsx:16-30]().
- **Version Stamping**: Attaches `DF_STATE_VERSION` to the payload for future migrations [src/app/useAutoSave.tsx:50]().

**Sources:** [src/app/useAutoSave.tsx:12-61](), [src/app/useAutoSave.tsx:62-120]()

---

## Selectors

Selectors in `dfSelectors` provide a computed view of the state, often aggregating data across multiple slices.

- `getAllTables`: Combines `inputTables` and `derivedTables` into a single list for UI components [src/app/dfSlice.tsx:820-823]().
- `selectCanvasTarget`: Determines which entity (table, chart, or report) is currently focused in the main workspace [src/app/dfSlice.tsx:903-908]().
- `getDerivedTables`: Returns tables that have a `derive` property, used by the `DataThread` view [src/app/dfSlice.tsx:825-828]().

**Sources:** [src/app/dfSlice.tsx:818-935]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/App.tsx](src/app/App.tsx)
- [src/app/utils.tsx](src/app/utils.tsx)
- [src/views/DataFormulator.tsx](src/views/DataFormulator.tsx)

</details>



This document provides an overview of Data Formulator's primary user interface components and their organization. It describes the component hierarchy, responsibilities, and how components integrate with the Redux state management system.

For detailed information about state management patterns, see [State Management](#3.4). For specific implementation details of individual component groups, refer to the child pages of this section.

---

## Component Architecture Overview

Data Formulator's frontend is organized as a React application with a hierarchical component structure. The application follows a modular design where each major UI area is encapsulated in a dedicated component with clear responsibilities.

**Component Architecture Diagram**

```mermaid
graph TB
    AppFC["AppFC<br/>Application Root"]
    AppBar["AppBar<br/>Navigation & Menus"]
    Router["RouterProvider<br/>react-router-dom"]
    
    About["About<br/>Landing Page"]
    DataFormulatorFC["DataFormulatorFC<br/>Main Workspace"]
    MessageSnackbar["MessageSnackbar<br/>Notifications"]
    
    DataThread["DataThread<br/>Lineage View"]
    VisualizationViewFC["VisualizationViewFC<br/>Chart Area"]
    FreeDataViewFC["FreeDataViewFC<br/>Table Display"]
    ReportView["ReportView<br/>Report Generation"]
    
    ConceptShelf["ConceptShelf<br/>Field Browser"]
    EncodingShelfCard["EncodingShelfCard<br/>Chart Config"]
    
    ModelSelectionButton["ModelSelectionButton<br/>LLM Selector"]
    UnifiedDataUploadDialog["UnifiedDataUploadDialog<br/>Data Import"]
    
    AppFC --> AppBar
    AppFC --> Router
    AppFC --> MessageSnackbar
    
    Router --> About
    Router --> DataFormulatorFC
    
    AppBar --> ModelSelectionButton
    
    DataFormulatorFC --> DataThread
    DataFormulatorFC --> VisualizationViewFC
    DataFormulatorFC --> FreeDataViewFC
    DataFormulatorFC --> ReportView
    DataFormulatorFC --> UnifiedDataUploadDialog
    
    DataThread --> ConceptShelf
    VisualizationViewFC --> EncodingShelfCard
```

**Sources:** [src/app/App.tsx:4-62](), [src/views/DataFormulator.tsx:99-347]()

---

## Application Root and Session Management

The `AppFC` component serves as the application entry point and manages global concerns including routing, session state, and the application shell. It handles workspace auto-naming via the `useWorkspaceAutoName` hook and manages identity migration for users moving between anonymous and authenticated states.

For details, see [Application Root and Session Management](#4.1).

**AppFC Responsibilities**

| Responsibility | Implementation | Key Code |
|----------------|----------------|----------|
| Application shell | Renders AppBar, router, and notification system | [src/app/App.tsx:533-895]() |
| Theme provider | Wraps app in Material-UI theme | [src/app/App.tsx:576-621](), [890-894]() |
| Routing setup | Configures routes for `/about` and `/app` | [src/app/App.tsx:848-862]() |
| Session initialization | Fetches available models and session ID on mount | [src/app/App.tsx:570-574]() |
| Workspace Naming | Auto-generates names based on content | [src/app/App.tsx:66]() |

**Sources:** [src/app/App.tsx:66-80](), [src/app/App.tsx:848-862](), [src/app/App.tsx:19]()

---

## Data Thread Visualization

The `DataThread` component visualizes the lineage of data transformations. It represents tables as nodes in a graph, showing how derived tables are created from source tables through AI-powered transformations or manual code.

For details, see [Data Thread Visualization](#4.2).

**Data Thread Responsibilities**

| Feature | Implementation | Key Code |
|---------|----------------|----------|
| Lineage Graph | Visualizes table relationships and derivation paths | [src/views/DataFormulator.tsx:46]() |
| Thread Layout | Manages column-based layout of nodes | [src/views/DataFormulator.tsx:47-53]() |
| Concept Management | Hosts the `ConceptShelf` for field browsing | [src/views/DataFormulator.tsx:210-215]() |

**Sources:** [src/views/DataFormulator.tsx:46-53](), [src/views/DataFormulator.tsx:210-215]()

---

## Encoding Shelf and Chart Configuration

The `EncodingShelfCard` and `EncodingBox` components allow users to map data fields to visual channels (x, y, color, etc.). This area supports natural language restyling and manages "staleness" detection when data changes but encodings remain from a previous state.

For details, see [Encoding Shelf and Chart Configuration](#4.3).

**Sources:** [src/views/DataFormulator.tsx:40](), [src/app/utils.tsx:61-62]()

---

## Visualization View

`VisualizationViewFC` is responsible for rendering the active chart using the **Flint** engine and **Vega-Lite**. It provides controls for chart magnification, uniform scaling, and handles the display rows cache to ensure smooth rendering of large datasets.

For details, see [Visualization View](#4.4).

**Sources:** [src/views/VisualizationView.tsx:1-100](), [src/app/utils.tsx:12]()

---

## Concept Shelf and Data Display

The `ConceptShelf` displays available fields from the focused table, while the `DataView` (often utilizing `SelectableDataGrid`) provides a tabular view of the data. These components support virtualization for performance and type inference for field categories.

For details, see [Concept Shelf and Data Display](#4.5).

**Sources:** [src/views/DataFormulator.tsx:210-215](), [src/app/App.tsx:84]()

---

## Data Loading Interfaces

Data Formulator provides a `UnifiedDataUploadDialog` that centralizes various data ingestion methods, including file uploads, database connections, and AI-powered extraction from unstructured text or images via the `DataLoadingChat`.

For details, see [Data Loading Interfaces](#4.6).

**Sources:** [src/views/UnifiedDataUploadDialog.tsx:1-100](), [src/app/utils.tsx:26-27]()

---

## Report View and Chartifact System

The `ReportView` component allows users to transition from data exploration to storytelling. It uses the `TiptapReportEditor` for rich-text editing and the "Chartifact" system to embed interactive visualizations directly into AI-generated or user-edited Markdown reports.

For details, see [Report View and Chartifact System](#4.7).

**Sources:** [src/views/ReportView.tsx:1-50](), [src/views/DataFormulator.tsx:61]()

---

## Component Lifecycle and Data Refresh

The workspace implements automatic data refresh mechanisms using custom hooks to keep visualizations and derivations synchronized with changing source data.

**Data Refresh Hooks**

| Hook | Purpose | Source |
|------|---------|--------|
| `useDataRefresh` | Manages global data refresh triggers | [src/views/DataFormulator.tsx:65]() |
| `useDerivedTableRefresh` | Monitors source tables and refreshes derived tables when data changes | [src/views/DataFormulator.tsx:65]() |

**Sources:** [src/views/DataFormulator.tsx:65](), [src/app/useDataRefresh.ts:1-50]()

---

## Drag-and-Drop Context

The workspace is wrapped in a `DndProvider` to enable drag-and-drop interactions for chart configuration and field manipulation.

**DnD Context Setup**

```mermaid
graph TB
    AppComponent["DataFormulatorFC"]
    DndProvider["DndProvider<br/>(HTML5Backend)"]
    
    Workspace["Workspace Layout"]
    
    DragSources["Drag Sources:<br/>• ConceptShelf fields<br/>• EncodingBox items"]
    
    DropTargets["Drop Targets:<br/>• Encoding channels<br/>• Chart areas"]
    
    AppComponent --> DndProvider
    DndProvider --> Workspace
    Workspace --> DragSources
    Workspace --> DropTargets
```

**Sources:** [src/views/DataFormulator.tsx:43-44](), [src/views/DataFormulator.tsx:315-346]()

---

# Page: Application Root and Session Management

# Application Root and Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/App.tsx](src/app/App.tsx)
- [src/app/IdentityMigrationDialog.tsx](src/app/IdentityMigrationDialog.tsx)
- [src/app/useWorkspaceAutoName.tsx](src/app/useWorkspaceAutoName.tsx)
- [src/app/utils.tsx](src/app/utils.tsx)
- [src/views/DataFormulator.tsx](src/views/DataFormulator.tsx)
- [tests/frontend/unit/app/IdentityMigrationDialog.test.tsx](tests/frontend/unit/app/IdentityMigrationDialog.test.tsx)
- [tests/frontend/unit/app/useWorkspaceAutoName.test.tsx](tests/frontend/unit/app/useWorkspaceAutoName.test.tsx)

</details>



## Purpose and Scope

This document describes the `AppFC` component, which serves as the root of the Data Formulator React application, and the session management system that maintains user state across frontend and backend. This includes application initialization, workspace auto-naming, identity migration for SSO users, and global UI elements like the AppBar and language switcher.

For information about the Redux state structure managed by sessions, see [Redux State Structure](#7.2). For details on the Flask backend architecture, see [Backend Architecture](#3.2).

---

## Application Root Component Overview

The `AppFC` component [src/app/App.tsx:489-676]() is the top-level React functional component that orchestrates the entire application. It is responsible for:

- Initializing the session and workspace environment.
- Setting up the Material-UI theme and global styles.
- Rendering the global `AppBar` with navigation and session controls.
- Managing user identity and authentication state (SSO).
- Handling identity migration for users transitioning from anonymous to authenticated sessions.
- Providing global notification systems via `MessageSnackbar`.

**Component Hierarchy**

```mermaid
graph TB
    AppFC["AppFC (src/app/App.tsx)"]
    ThemeProvider["ThemeProvider (MUI theme wrapper)"]
    LayoutProvider["LayoutProvider (src/app/LayoutProvider.tsx)"]
    AppBar["AppBar (Global navigation bar)"]
    IdentityMigrationDialog["IdentityMigrationDialog (src/app/IdentityMigrationDialog.tsx)"]
    RouterProvider["RouterProvider (React Router)"]
    DataFormulatorFC["DataFormulatorFC (Main workspace)"]
    MessageSnackbar["MessageSnackbar (src/views/MessageSnackbar.tsx)"]
    
    AppFC --> ThemeProvider
    ThemeProvider --> LayoutProvider
    LayoutProvider --> AppBar
    LayoutProvider --> IdentityMigrationDialog
    LayoutProvider --> RouterProvider
    LayoutProvider --> MessageSnackbar
    
    AppBar --> ModelSelectionButton["ModelSelectionButton"]
    AppBar --> LanguageSwitcher["Language Switcher"]
    
    RouterProvider --> DataFormulatorFC
    RouterProvider --> About["About View"]
```

Sources: [src/app/App.tsx:489-676](), [src/views/DataFormulator.tsx:99-170]()

---

## Session and Identity Management

### Namespaced Identity
Data Formulator uses a namespaced identity format `type:id` (e.g., `user:alice@example.com` or `browser:uuid`) to distinguish between authenticated users and anonymous browser sessions [src/app/utils.tsx:133-151](). This identity is passed in the `X-Identity-Id` header for all API requests [src/app/utils.tsx:185]().

### Identity Migration
When a user logs in via SSO, the system detects if there are existing workspaces associated with their previous anonymous `browser` ID. The `IdentityMigrationDialog` [src/app/IdentityMigrationDialog.tsx:39-155]() is shown to offer two paths:
1.  **Import Data**: Calls `/api/sessions/migrate` to move anonymous workspaces to the authenticated user's root [src/app/IdentityMigrationDialog.tsx:89-103]().
2.  **Start Fresh**: Switches identity without moving data, leaving the anonymous data on the server [src/app/IdentityMigrationDialog.tsx:105-107]().

**Identity Migration Flow**
```mermaid
sequenceDiagram
    participant User
    participant App as "AppFC"
    participant Dialog as "IdentityMigrationDialog"
    participant API as "Backend API"

    App->>App: Detect Identity Change (browser -> user)
    App->>Dialog: Render(oldBrowserId)
    Dialog->>API: GET /api/sessions/list?source_identity=browser:uuid
    API-->>Dialog: { sessions: [...] }
    Note over Dialog: Show "Import Previous Data?" if count > 0
    User->>Dialog: Click "Import Data"
    Dialog->>API: POST /api/sessions/migrate
    API-->>Dialog: { moved: [...] }
    Dialog->>App: finishMigration() -> purge store & reload
```
Sources: [src/app/IdentityMigrationDialog.tsx:39-155](), [src/app/App.tsx:15-19](), [tests/frontend/unit/app/IdentityMigrationDialog.test.tsx:89-115]()

---

## Workspace Management

### Workspace Lifecycle
Workspaces are the primary unit of session storage. The frontend interacts with workspaces through the `workspaceService` [src/app/workspaceService.ts]().
- **Creation**: New sessions are generated with a timestamped ID via `generateSessionId` [src/views/DataFormulator.tsx:91-97]().
- **Loading**: Workspaces are loaded into the Redux store, replacing the current state [src/app/workspaceService.ts:68-80]().
- **Auto-Save**: The `useAutoSave` hook periodically persists the serializable Redux state to the backend [src/app/useAutoSave.ts]().

### Workspace Auto-Naming
The `useWorkspaceAutoName` hook [src/app/useWorkspaceAutoName.tsx:24-97]() automatically generates descriptive names for "Untitled Sessions".
1.  **Trigger**: Activated once a workspace has substance (a table or a user query) and still has the default name [src/app/useWorkspaceAutoName.tsx:47-52]().
2.  **Context**: It gathers table names and the first user interaction [src/app/useWorkspaceAutoName.tsx:60-70]().
3.  **LLM Call**: Calls `/api/agent/workspace-name` to generate a short, relevant title [src/app/useWorkspaceAutoName.tsx:76-86]().
4.  **Update**: Dispatches `dfActions.setActiveWorkspace` and updates backend metadata [src/app/useWorkspaceAutoName.tsx:88-89]().

Sources: [src/app/useWorkspaceAutoName.tsx:24-97](), [tests/frontend/unit/app/useWorkspaceAutoName.test.tsx:106-128]()

---

## Global UI Elements

### AppBar and Navigation
The `AppBar` [src/app/App.tsx:126-135]() provides global controls:
- **Language Switcher**: A menu to toggle between supported locales (e.g., English, Chinese). It updates the `i18next` instance and synchronizes Vega-Lite locales [src/app/App.tsx:113-116]().
- **Model Selection**: The `ModelSelectionButton` [src/views/ModelSelectionDialog.tsx]() allows users to configure and switch between LLM providers.
- **View Mode**: Toggles between different workspace layouts (e.g., gallery vs. thread view).
- **Workspace Actions**: Buttons for creating, saving, and exporting workspaces.

### Theming and Layout
The application uses a custom Material-UI theme defined in `AppFC` [src/app/App.tsx:530-556](). 
- **Tokens**: Layout constants like `buttonVar`, `iconVar`, and `textVar` are used to maintain consistent sizing [src/app/layout.ts]().
- **Responsiveness**: The `LayoutProvider` [src/app/LayoutProvider.tsx]() tracks container sizes to adjust the number of visible columns in the `DataThread` view.

**State to UI Mapping**
```mermaid
graph LR
    subgraph "Redux State (dfSlice)"
        ActiveWS["activeWorkspace"]
        Models["globalModels / models"]
        Identity["identity"]
    end

    subgraph "UI Entities"
        Title["AppBar Title"]
        ModelBtn["ModelSelectionButton"]
        MigrateDlg["IdentityMigrationDialog"]
    end

    ActiveWS -- "displayName" --> Title
    Models -- "selectedModelId" --> ModelBtn
    Identity -- "type == 'browser'" --> MigrateDlg
```
Sources: [src/app/App.tsx:530-556](), [src/app/layout.ts](), [src/app/dfSlice.ts]()

---

## Routing and Error Handling

The application uses `react-router-dom` for navigation [src/app/App.tsx:633-644]().

| Path | Component | Description |
| :--- | :--- | :--- |
| `/` | `DataFormulatorFC` | The main workspace for data exploration and visualization. |
| `/about` | `About` | Documentation and version information. |
| `/oidc/callback` | `OidcCallback` | Handles authentication redirects for SSO providers [src/app/OidcCallback.tsx](). |

**Error Boundary**: The router configuration includes an `errorElement` [src/app/App.tsx:640-642]() that catches rendering crashes and prompts the user to refresh the session.

Sources: [src/app/App.tsx:633-644](), [src/app/OidcCallback.tsx]()

---

# Page: Data Thread Visualization

# Data Thread Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/dfSlice.tsx](src/app/dfSlice.tsx)
- [src/views/DataThread.tsx](src/views/DataThread.tsx)
- [src/views/DataThreadCards.tsx](src/views/DataThreadCards.tsx)
- [src/views/VisualizationView.tsx](src/views/VisualizationView.tsx)
- [src/views/threadLayout.ts](src/views/threadLayout.ts)

</details>



The **DataThread** component provides a visual representation of data derivation lineage in Data Formulator. It organizes tables into "threads" — vertical columns that show transformation pipelines from source data through intermediate derived tables to final results. Users can see how tables are related, navigate between different analysis branches, and understand the provenance of their data transformations.

For information about the underlying data structures that track derivation, see [Data Provenance and Derivation](#7.4). For details on table management operations, see [Database Table Manager](#5.1).

**Sources**: [src/views/DataThread.tsx:1-2082]()

---

## Purpose and Scope

The DataThread visualization serves three primary functions:

1. **Lineage Visualization**: Displays the parent-child relationships between tables, showing how data flows through transformation steps.
2. **Thread Organization**: Groups related tables into separate vertical "threads" representing independent analysis branches.
3. **Navigation Interface**: Provides quick access to tables and their associated charts through an interactive visual hierarchy.

The component reads from Redux state and renders a scrollable, interactive view that updates automatically as users create new derived tables or charts.

**Sources**: [src/views/DataThread.tsx:1718-2081]()

---

## Core Concepts

### Threads

A **thread** is a vertical column displaying a linear sequence of data transformations. Each thread shows:
- Parent tables (source data).
- Transformation triggers (SQL/Python code that derived new tables).
- Derived tables (results of transformations).
- Associated charts for each table.

Tables are organized into threads based on their derivation relationships. The system creates separate threads when:
- Multiple tables derive from the same parent (branching).
- A table is marked as "anchored" (checkpoint).
- A transformation chain exceeds a specific width limit.

**Sources**: [src/views/DataThread.tsx:1827-1873](), [src/views/threadLayout.ts:30-31]()

### Thread0 (Workspace)

**Thread0** is a special thread that displays "hanging tables" — tables with no derivation relationships:
- Uploaded files that haven't been transformed.
- Database connections without derived children.
- Isolated tables removed from transformation chains.

Thread0 uses a compact view layout and always appears first (leftmost) in the visualization.

**Sources**: [src/views/DataThread.tsx:1875-1879](), [src/views/DataThread.tsx:637-684]()

### Leaf Tables

A **leaf table** is a table at the end of a derivation chain with either:
- No child tables deriving from it.
- Only anchored children (which stop traversal).

The system identifies leaf tables to determine thread grouping. Each thread contains one or more leaf tables that share a common ancestor path.

**Sources**: [src/views/DataThread.tsx:1780-1786]()

### Anchoring

Tables can be **anchored** to mark them as stable checkpoints. Anchoring:
- Stops lineage traversal at that point.
- Treats the anchored table as a new "root" for subsequent derivations.
- Allows users to simplify complex visualizations by hiding intermediate steps.
- Prevents accidental deletion of tables with dependencies.

Users toggle anchoring by clicking the table icon. Anchored tables display a solid icon; unanchored derived tables show a semi-transparent icon.

**Sources**: [src/views/DataThread.tsx:1066-1070]()

### Triggers

A **trigger** represents a transformation step that created a derived table. Each trigger contains:
- Source table(s) that were transformed.
- Generated SQL or Python code.
- Natural language instruction (user prompt).
- Associated intermediate chart (visualization planned during transformation).
- Explanation and dialog history.

Triggers appear between parent and child tables in the thread visualization.

**Sources**: [src/views/DataThread.tsx:907-929](), [src/app/dfSlice.tsx:5-7]()

---

## Component Architecture

```mermaid
graph TB
    DataThread["DataThread<br/>(Main Component)"]
    
    subgraph "Thread Organization"
        ThreadLogic["Thread Grouping Logic<br/>leafTableGroups calculation<br/>isLeafTable / isHangingTable"]
        Thread0["CompactThread0View<br/>Displays hanging tables"]
        ThreadGroup["SingleThreadGroupView<br/>Displays regular threads"]
    end
    
    subgraph "UI Elements"
        TableCard["Table Card<br/>buildTableCard function<br/>Shows table info + actions"]
        TriggerCard["TriggerCard<br/>Shows transformation step"]
        ChartElement["MemoizedChartObject<br/>VegaLiteChartElement<br/>Chart thumbnails"]
        AgentStatus["AgentStatusBox<br/>AI operation status"]
    end
    
    subgraph "Popup Components"
        MetadataPopup["MetadataPopup<br/>Edit table metadata"]
        StreamingSettings["StreamingSettingsPopup<br/>Configure auto-refresh"]
        TableMenu["Table Menu<br/>Actions: metadata/refresh/delete"]
    end
    
    subgraph "Navigation"
        JumpButtons["Jump Buttons<br/>Navigate between threads"]
        DrawerToggle["Expand/Collapse Controls<br/>ChevronLeft/ChevronRight"]
        ScrollRef["scrollRef<br/>Auto-scroll to focused items"]
    end
    
    subgraph "Redux State"
        Tables["tables: DictTable[]"]
        Charts["charts: Chart[]"]
        ConceptShelf["conceptShelfItems: FieldItem[]"]
        Focus["focusedTableId<br/>focusedChartId"]
        AgentActions["agentActions: AgentAction[]"]
    end
    
    DataThread --> ThreadLogic
    ThreadLogic --> Thread0
    ThreadLogic --> ThreadGroup
    
    ThreadGroup --> TableCard
    ThreadGroup --> TriggerCard
    Thread0 --> TableCard
    
    TableCard --> ChartElement
    TableCard --> AgentStatus
    TableCard --> TableMenu
    
    TableMenu --> MetadataPopup
    TableMenu --> StreamingSettings
    
    DataThread --> JumpButtons
    DataThread --> DrawerToggle
    DataThread --> ScrollRef
    
    Tables --> ThreadLogic
    Charts --> ChartElement
    ConceptShelf --> ChartElement
    Focus --> ScrollRef
    AgentActions --> AgentStatus
```

**Sources**: [src/views/DataThread.tsx:1718-2081]()

---

## Thread Organization Logic

### Table Classification

The system classifies tables into three categories:

```mermaid
graph TB
    AllTables["All Tables<br/>from Redux state"]
    
    LeafCheck{"isLeafTable?<br/>No children OR<br/>only anchored children"}
    HangingCheck{"isHangingTable?<br/>No parent AND<br/>no descendants"}
    
    LeafTables["Leaf Tables"]
    HangingTables["Hanging Tables<br/>(Thread0)"]
    RegularLeaf["Regular Leaf Tables<br/>(Threads 1+)"]
    
    AllTables --> LeafCheck
    LeafCheck -->|Yes| LeafTables
    LeafCheck -->|No| Intermediate["Intermediate Tables<br/>(shown in thread chains)"]
    
    LeafTables --> HangingCheck
    HangingCheck -->|Yes| HangingTables
    HangingCheck -->|No| RegularLeaf
```

**Sources**: [src/views/DataThread.tsx:1780-1825]()

### Thread Grouping Algorithm

The `leafTableGroups` construction process:

1. **Filter Leaf Tables**: Identify all tables that are endpoints in derivation chains.
2. **Separate Hanging Tables**: Extract tables with no parents/descendants into Thread0.
3. **Group by Parent**: For regular leaf tables, group by immediate parent table ID.
4. **Split Large Groups**: If a group exceeds 4 tables, split into subgroups.
5. **Handle Anchored Tables**: Anchored tables create separate groups.
6. **Filter Short Threads**: Only include threads with length > 1 (move singles to Thread0).
7. **Sort by Ancestry**: Order threads by their ancestor chain for consistent layout.

```mermaid
graph LR
    Start["Leaf Tables"] --> GroupByParent["Group by<br/>immediateParentTableId"]
    GroupByParent --> SplitLarge["Split groups > 4<br/>into subgroups"]
    SplitLarge --> FilterLength["Filter threads<br/>length > 1"]
    FilterLength --> Thread0["Move length=1<br/>to Thread0"]
    FilterLength --> RegularThreads["Regular Threads<br/>(1, 2, 3, ...)"]
```

**Sources**: [src/views/DataThread.tsx:1827-1873]()

### Table Ordering

Tables within threads are ordered by ancestor chain:

```mermaid
graph TB
    OrderCalc["tableOrder = Map<br/>index + anchored ? +tableCount : 0"]
    
    GetAncestors["getAncestorOrders<br/>Returns: [trigger orders, leaf order]"]
    
    Compare["Sort leafTables<br/>Compare ancestor arrays element-by-element"]
    
    OrderCalc --> GetAncestors
    GetAncestors --> Compare
    
    Example1["Example A: [0, 3, 5]<br/>Example B: [0, 2, 7]<br/>B comes first (2 < 3)"]
    
    Compare --> Example1
```

**Sources**: [src/views/DataThread.tsx:1792-1811]()

---

## UI Elements and Layout

### Thread Layout Geometry

The visual layout is governed by the `threadLayout.ts` utility and `layout.ts` tokens, ensuring consistency between the rendering pane and the resize snap points.

| Constant | Value (Reference) | Description |
|----------|-------------------|-------------|
| `CARD_WIDTH` | 232px | Visual width of a single thread card/column |
| `CARD_GAP` | 8px | Horizontal gap between adjacent columns |
| `PANEL_PADDING` | 16px | Total horizontal padding inside the thread panel |
| `MAX_THREAD_COLUMNS` | 3 | Max number of columns the thread panel will ever lay out |

**Sources**: [src/views/threadLayout.ts:21-31](), [src/app/layout.ts:16-19]()

### Table Card Structure

Each table card displays:

```mermaid
graph TB
    TableCard["Table Card<br/>(Card component)"]
    
    Header["Header Row"]
    Icon["Table Icon<br/>TableRowsIcon / CloudQueueIcon"]
    StreamIcon["StreamIcon<br/>(if auto-refresh active)"]
    Name["Editable Table Name<br/>EditableTableName component"]
    
    Actions["Action Buttons"]
    AddChart["AddchartIcon<br/>Create new chart"]
    Delete["DeleteIcon<br/>Delete table"]
    
    Content["Content Area"]
    Charts["Chart Thumbnails<br/>buildChartCards"]
    AgentStatus["Agent Status<br/>AgentStatusBox"]
    
    TableCard --> Header
    Header --> Icon
    Header --> StreamIcon
    Header --> Name
    
    TableCard --> Actions
    Actions --> AddChart
    Actions --> Delete
    
    TableCard --> Content
    Content --> Charts
    Content --> AgentStatus
```

**Icon Behavior**:
- **Non-derived tables**: Icon opens menu with metadata/refresh/delete options.
- **Derived tables**: Icon toggles anchored status (clickable if no dependencies).
- **Virtual tables** (`table.virtual=true`): Show `CloudQueueIcon`.
- **Regular tables**: Show `TableRowsIcon`.

**Sources**: [src/views/DataThread.tsx:931-1197](), [src/views/DataThreadCards.tsx:133-170]()

### Chart Thumbnails

Chart elements are memoized for performance using `MemoizedChartObject`. Thumbnails are wrapped in `buildChartCard` which adds selection borders and unread indicators.

```typescript
// Selection logic in buildChartCard
let selectedClassName = focusedChartId == chartElement.chartId ? 'selected-card' : '';
```

**Sources**: [src/views/DataThreadCards.tsx:32-102](), [src/views/DataThread.tsx:1582-1716]()

### Trigger Cards and Reference Chips

- **Trigger Cards**: Rendered by `TriggerCard` (from `EncodingShelfCard`). Shows natural language instructions and code-generated field encodings.
- **Table Reference Chips**: Used when a table is a continuation of an earlier column. It is a clickable pointer (`buildTableRefChip`) that navigates back to the original table node.

**Sources**: [src/views/DataThreadCards.tsx:133-170](), [src/views/DataThread.tsx:907-929]()

### Thinking and Agent Status

The `ThinkingStepsBanner` and `AgentStatusBox` provide feedback during AI operations.
- `LiveStatus` provides a ticking timer for active steps.
- `PlanStepsView` renders the sequence of actions the agent is taking (e.g., "running code", "thinking").

**Sources**: [src/views/DataThread.tsx:106-156](), [src/views/DataThread.tsx:375-497]()

---

## Visual Highlighting System

### Highlighting Rules

The system highlights the lineage path to the focused table using `highlightedTableIds`:

```mermaid
graph TB
    FocusCheck{"Is focusedTableId set?"}
    
    LeafCheck{"Is focused table<br/>a leaf table?"}
    IntermediateCheck{"Is focused table<br/>in newTableIds?"}
    
    HighlightAll["highlightedTableIds =<br/>[...all ancestors, focusedTableId]"]
    HighlightPartial["highlightedTableIds =<br/>ancestors up to focusedTableId"]
    NoHighlight["highlightedTableIds = []"]
    
    FocusCheck -->|Yes| LeafCheck
    FocusCheck -->|No| NoHighlight
    
    LeafCheck -->|Yes| HighlightAll
    LeafCheck -->|No| IntermediateCheck
    
    IntermediateCheck -->|Yes| HighlightPartial
    IntermediateCheck -->|No| NoHighlight
```

**Sources**: [src/views/DataThread.tsx:1216-1221]()

---

## User Interactions

### Navigation Actions

| Action | Trigger | Redux Action Dispatched |
|--------|---------|------------------------|
| **Focus Table** | Click table card | `dfActions.setFocused({ type: 'table', tableId })` |
| **Focus Chart** | Click chart thumbnail | `dfActions.setFocused({ type: 'chart', chartId })` |
| **Delete Table** | Click `DeleteIcon` | `dfActions.deleteTable(tableId)` |
| **Delete Chart** | Click chart delete button | `dfActions.deleteChartById(chartId)` |

**Sources**: [src/views/DataThread.tsx:1021-1160](), [src/app/dfSlice.tsx:119-124]()

### Editable Table Names

The `EditableTableName` component allows inline renaming of tables. It supports keyboard shortcuts (`Enter` to save, `Escape` to cancel) and updates the global state via `dfActions.updateTableDisplayId`.

**Sources**: [src/views/DataThread.tsx:518-635]()

---

## Live Data Support

### Auto-Refresh for Streaming Sources

Tables with `source.type='stream'` or `source.type='database'` can enable auto-refresh. The `StreamingSettingsPopup` allows users to toggle `autoRefresh` and set a `refreshInterval`.

**Sources**: [src/views/DataThread.tsx:127-288](), [src/views/DataThread.tsx:1076-1109]()

### Refresh Propagation

When a source table is refreshed, the system automatically propagates updates to derived tables by calling the `/api/agent/refresh-derived-data` endpoint.

**Sources**: [src/views/DataThread.tsx:809-872](), [src/views/DataThread.tsx:874-905]()

---

## Performance and Sampling

### Data Sampling for Visualization

To maintain UI responsiveness, charts in the thread view sample large datasets:

```typescript
// Sample rows for preview rendering
if (table.rows.length > 1000) {
    visTableRows = structuredClone(_.sampleSize(table.rows, 1000));
}
```

**Sources**: [src/views/DataThread.tsx:1592-1596](), [src/views/VisualizationView.tsx:52-53]()

### Memoization

The component uses `useMemo` for calculating `chartElements` and `leafTableGroups` to ensure that expensive layout calculations only occur when relevant state (tables, charts, focus) changes.

**Sources**: [src/views/DataThread.tsx:1757-1776](), [src/views/DataThread.tsx:1827-1873]()

---

# Page: Encoding Shelf and Chart Configuration

# Encoding Shelf and Chart Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-src/data_formulator/agents/agent_chart_restyle.py](py-src/data_formulator/agents/agent_chart_restyle.py)
- [src/app/restyle.ts](src/app/restyle.ts)
- [src/components/ChartTemplates.tsx](src/components/ChartTemplates.tsx)
- [src/i18n/locales/en/chart.json](src/i18n/locales/en/chart.json)
- [src/i18n/locales/zh/chart.json](src/i18n/locales/zh/chart.json)
- [src/views/AgentChatInput.tsx](src/views/AgentChatInput.tsx)
- [src/views/ChartQuickConfig.tsx](src/views/ChartQuickConfig.tsx)
- [src/views/ChartVariantStrip.tsx](src/views/ChartVariantStrip.tsx)
- [src/views/EncodingBox.tsx](src/views/EncodingBox.tsx)
- [src/views/EncodingShelfCard.tsx](src/views/EncodingShelfCard.tsx)
- [src/views/EncodingShelfThread.tsx](src/views/EncodingShelfThread.tsx)

</details>



## Purpose and Scope

The Encoding Shelf is the primary interface for configuring chart visualizations and triggering AI-powered data transformations in Data Formulator. It serves as a bridge between user intent (natural language and drag-and-drop) and the underlying visualization engine (Flint/Vega-Lite). 

This document details the technical implementation of `EncodingShelfCard`, `EncodingBox`, and the associated AI styling systems (Restyle Agent), as well as the mechanisms for staleness detection and smart sorting.

---

## Component Architecture

The encoding shelf system is implemented primarily in the `EncodingShelfCard` component, which provides a dual-mode interface for chart configuration and data formulation.

### Component Hierarchy

```mermaid
graph TB
    EncodingShelfCard["EncodingShelfCard (Main View)"]
    EncodingBox["EncodingBox (Channel Config)"]
    ChartVariantStrip["ChartVariantStrip (Style Management)"]
    TriggerCard["TriggerCard (Lineage Display)"]
    EncodingShelfThread["EncodingShelfThread (Linage Wrapper)"]
    AgentChatInput["AgentChatInput (Shared UI)"]

    EncodingShelfCard --> EncodingBox
    EncodingShelfCard --> ChartVariantStrip
    EncodingShelfCard --> AgentChatInput
    EncodingShelfThread --> EncodingShelfCard
    EncodingShelfThread --> TriggerCard
```

**Sources:** [src/views/EncodingShelfCard.tsx:126-136](), [src/views/EncodingBox.tsx:166-166](), [src/views/ChartVariantStrip.tsx:82-82](), [src/views/EncodingShelfThread.tsx:84-84]()

### Data Flow: Natural Language to Code Entities

The system maps UI actions and natural language prompts to Redux state changes and API calls.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["'Make the bars blue and add a mean line'"]
        RestyleInstruction["instruction (string)"]
    end

    subgraph "Code Entity Space"
        CallRestyle["callRestyleAgent() (restyle.ts)"]
        RestyleAPI["/api/agent/chart-restyle"]
        Variant["ChartStyleVariant (ComponentType.ts)"]
        ReduxAction["dfActions.updateStyleVariant"]
    end

    UserPrompt --> RestyleInstruction
    RestyleInstruction --> CallRestyle
    CallRestyle --> RestyleAPI
    RestyleAPI --> Variant
    Variant --> ReduxAction
```

**Sources:** [src/app/restyle.ts:139-160](), [src/views/ChartVariantStrip.tsx:149-180](), [py-src/data_formulator/agents/agent_chart_restyle.py:104-111]()

---

## Chart Type and Templates

Charts are initialized using templates defined in `flint-chart` and extended with UI metadata in `ChartTemplates.tsx`.

- **Template Library**: `CHART_TEMPLATES` groups charts into categories like "Points", "Bars", and "Circular" [src/components/ChartTemplates.tsx:133-136]().
- **Icons**: The `CHART_ICONS` map associates template names with SVG/Image assets for display in the selector [src/components/ChartTemplates.tsx:76-120]().
- **Availability**: `checkChartAvailability` determines if a chart type can be rendered based on the currently assigned fields and data rows [src/views/EncodingShelfCard.tsx:88-88]().

---

## EncodingBox and Field Assignment

The `EncodingBox` component handles individual channel configuration (e.g., X, Y, Color).

### Features:
- **Drag-and-Drop**: Uses `react-dnd` to accept `FieldItem` drops from the Concept Shelf [src/views/EncodingBox.tsx:34-34]().
- **Type Resolution**: If an encoding's `dtype` is "auto", the system resolves it from the table metadata using `tableTypeToEncodingType` [src/views/ChartQuickConfig.tsx:56-72]().
- **Smart Sort**: The `EncodingBox` triggers an inference for categorical levels when a field is assigned to a discrete axis, allowing the user to apply "smart" sorting suggested by the LLM [src/views/EncodingBox.tsx:200-210]().

---

## Restyle Agent and Style Variants

Data Formulator allows users to refine the *style* of a chart without changing the underlying data transformation. This is handled by the **Restyle Agent**.

### Implementation Logic:
1. **Payload Construction**: `buildSpecForRestyle` strips the `data` block from the Vega-Lite spec and prepares a small `dataSample` (10 rows) for the LLM to reason about formatting [src/app/restyle.ts:74-106]().
2. **Generative UI**: The agent returns `configUI` controls (sliders, toggles) that are rendered in the `ChartQuickConfig` bar, allowing direct manipulation of the new style [py-src/data_formulator/agents/agent_chart_restyle.py:66-89]().
3. **Staleness Detection**: Since variants are "baked" specs, they can become stale if the underlying data schema changes. The system uses `computeEncodingFingerprint` and `isVariantStale` to detect when a variant no longer matches the chart's current encodings [src/views/ChartVariantStrip.tsx:29-30]().

### Restyle Data Flow Diagram

```mermaid
graph TD
    UI["ChartVariantStrip (UI)"]
    BuildSpec["buildSpecForRestyle()"]
    Agent["ChartRestyleAgent (Python)"]
    NewSpec["vlSpec + configUI"]
    Redux["dfActions.setActiveVariant"]

    UI -->|"User Instruction"| BuildSpec
    BuildSpec --> Agent
    Agent --> NewSpec
    NewSpec --> Redux
```

**Sources:** [src/app/restyle.ts:139-181](), [py-src/data_formulator/agents/agent_chart_restyle.py:37-94]()

---

## Chart Quick Config

The `ChartQuickConfig` component provides a horizontal bar below the chart for immediate adjustments [src/views/ChartQuickConfig.tsx:4-8]().

- **Context-Aware Controls**: If a `ChartStyleVariant` is active, it renders the variant's `configUI` [src/views/ChartQuickConfig.tsx:155-166]().
- **Flint Options**: If no variant is active, it surfaces standard template options (e.g., "stack", "sort") provided by the Flint engine [src/views/ChartQuickConfig.tsx:42-42]().
- **Delete Protection**: Includes a confirmation popover to prevent accidental chart deletion [src/views/ChartQuickConfig.tsx:132-135]().

---

## Technical Details: Staleness and Fingerprinting

To ensure visual consistency, Data Formulator tracks the relationship between a chart's data encodings and its style variants.

- **Encoding Fingerprint**: A hash of the field names, types, and aggregations assigned to a chart [src/components/ComponentType.ts]().
- **isVariantStale**: A utility that compares the fingerprint stored in a `ChartStyleVariant` against the current chart state. If they mismatch, the UI prompts the user to "Refresh" the style, which triggers the Restyle Agent to migrate the old style to the new data structure [src/views/ChartVariantStrip.tsx:30-32]().

**Sources:** [src/views/ChartVariantStrip.tsx:29-32](), [src/app/restyle.ts:145-148]()

---

# Page: Visualization View

# Visualization View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/chartCache.ts](src/app/chartCache.ts)
- [src/app/dfSlice.tsx](src/app/dfSlice.tsx)
- [src/scss/VisualizationView.scss](src/scss/VisualizationView.scss)
- [src/views/ChartRenderService.tsx](src/views/ChartRenderService.tsx)
- [src/views/DataThread.tsx](src/views/DataThread.tsx)
- [src/views/VisualizationView.tsx](src/views/VisualizationView.tsx)

</details>



## Purpose and Scope

The Visualization View is the primary component for rendering and interacting with charts in Data Formulator. It displays Vega-Lite charts, provides zoom and sample size controls, and exposes transparency features including code inspection, explanations, and chat dialogs. This document covers the chart rendering pipeline, data preparation, UI controls, and the headless background rendering service.

For information about configuring chart encodings and channels, see [Encoding Shelf and Chart Configuration](4.3). For details on chart template specifications and encoding structures, see [Chart Encodings and Templates](7.3).

---

## Component Architecture

The Visualization View is implemented in a hierarchical structure with three main components: `VisualizationViewFC` (the container), `ChartEditorFC` (the focused chart editor), and `VegaChartRenderer` (the Vega-Lite renderer).

```mermaid
graph TB
    VisualizationViewFC["VisualizationViewFC<br/>(Container)"]
    ChartEditorFC["ChartEditorFC<br/>(Chart Editor)"]
    VegaChartRenderer["VegaChartRenderer<br/>(Memoized Renderer)"]
    EncodingShelfCard["EncodingShelfCard<br/>(Encoding UI)"]
    ChartRenderService["ChartRenderService<br/>(Headless Background)"]
    
    subgraph "Support Components"
        SampleSizeEditor["SampleSizeEditor<br/>(Sampling Controls)"]
        CodeBox["CodeBox<br/>(Syntax Highlighting)"]
        ChatDialog["ChatDialog<br/>(AI Conversation)"]
        ConceptExplCards["ConceptExplCards<br/>(Concept Display)"]
        CodeExplanationCard["CodeExplanationCard<br/>(Code Explanations)"]
    end
    
    subgraph "Utility Functions"
        getDataTable["getDataTable()<br/>(Table Selection)"]
        checkChartAvailability["checkChartAvailability()<br/>(Data Validation)"]
        assembleVegaChart["assembleVegaChart()<br/>(Spec Assembly)"]
    end
    
    VisualizationViewFC --> ChartEditorFC
    ChartEditorFC --> VegaChartRenderer
    ChartEditorFC --> EncodingShelfCard
    ChartEditorFC --> SampleSizeEditor
    ChartEditorFC --> ChatDialog
    ChartEditorFC --> ConceptExplCards
    ChartEditorFC --> CodeExplanationCard
    
    VegaChartRenderer --> CodeBox
    
    ChartEditorFC --> getDataTable
    ChartEditorFC --> checkChartAvailability
    ChartEditorFC --> assembleVegaChart
    
    ChartRenderService -.->|"Updates Cache"| VisualizationViewFC
```

**Sources:** [src/views/VisualizationView.tsx:1-1068](), [src/views/ChartRenderService.tsx:1-20]()

### VisualizationViewFC

The top-level component (`VisualizationViewFC`) handles chart selection and determines whether to show the chart editor or chart type selection interface. When no chart is focused or the chart type is `"?"`, it displays a grid of available chart templates from `CHART_TEMPLATES` and the `SimpleChartRecBox` for AI-powered recommendations.

**Key responsibilities:**
- Manages focused chart selection via `focusedIndex` [src/views/VisualizationView.tsx:1005-1067]().
- Displays chart type picker when needed.
- Delegates to `ChartEditorFC` for actual rendering.
- Handles chart synthesis status indicators.

**Sources:** [src/views/VisualizationView.tsx:1005-1067]()

### ChartEditorFC

The core editing component (`ChartEditorFC`) manages the entire chart editing experience including data preparation, rendering, and all interaction controls.

**Key state variables:**
- `visTableRows`: The prepared data rows for visualization [src/views/VisualizationView.tsx:436]().
- `visTableTotalRowCount`: Total rows in the source table [src/views/VisualizationView.tsx:437]().
- `dataVersion`: Version identifier to track data staleness [src/views/VisualizationView.tsx:439]().
- `localScaleFactor`: Chart zoom level (0.2 to 2.4) [src/views/VisualizationView.tsx:441]().
- `explanationMode`: Controls which explanation panel is visible (`'none'`, `'code'`, `'explanation'`, `'concepts'`) [src/views/VisualizationView.tsx:448]().

**Sources:** [src/views/VisualizationView.tsx:353-1003]()

### VegaChartRenderer

A memoized React component that handles the actual Vega-Lite rendering via `vega-embed`. Memoization prevents unnecessary re-renders when parent component state changes.

**Rendering logic:**
- Uses `canvas` renderer for better performance with large datasets [src/views/VisualizationView.tsx:324]().
- Handles special cases: `"Auto"` shows insight icon, `"Table"` delegates to `renderTableChart` [src/views/VisualizationView.tsx:330-340]().
- Generates skeleton placeholders when charts are unavailable [src/views/VisualizationView.tsx:342-346]().

**Sources:** [src/views/VisualizationView.tsx:284-350]()

---

## Chart Rendering Pipeline

The pipeline from data selection to rendered chart involves several stages: data table identification, field validation, data preparation, Vega-Lite assembly, and rendering.

```mermaid
graph LR
    subgraph "1. Table Selection"
        focusedChart["focusedChart<br/>(Chart object)"]
        getDataTable_fn["getDataTable()<br/>(src/views/ChartUtils.ts)"]
        selectedTable["DictTable<br/>(source table)"]
        
        focusedChart --> getDataTable_fn
        getDataTable_fn --> selectedTable
    end
    
    subgraph "2. Field Validation"
        extractFields["extractFieldsFromEncodingMap()<br/>(app/utils)"]
        checkAvail["checkChartAvailability()<br/>(src/views/ChartUtils.ts)"]
        
        selectedTable --> extractFields
        extractFields --> checkAvail
    end
    
    subgraph "3. Data Preparation"
        virtualCheck{"table.virtual?"}
        fetchDisplayRows["fetchDisplayRows()<br/>(line 475)"]
        sampleTable["/sample-table API<br/>(backend)"]
        localSample["_.sampleSize()<br/>(lodash)"]
        prepVisTable["prepVisTable()<br/>(app/utils)"]
        
        selectedTable --> virtualCheck
        virtualCheck -->|Yes| fetchDisplayRows
        virtualCheck -->|No| localSample
        fetchDisplayRows --> sampleTable
        sampleTable --> prepVisTable
        localSample --> prepVisTable
    end
    
    subgraph "4. Vega Assembly"
        assembleVegaChart["assembleVegaChart()<br/>(app/utils)"]
        vegaSpec["Vega-Lite Spec<br/>(JSON object)"]
        
        prepVisTable --> assembleVegaChart
        assembleVegaChart --> vegaSpec
    end
    
    subgraph "5. Rendering"
        vegaEmbed["vega-embed<br/>(canvas renderer)"]
        chartDOM["DOM Element<br/>(#focused-chart-element-{id})"]
        
        vegaSpec --> vegaEmbed
        vegaEmbed --> chartDOM
    end
```

**Sources:** [src/views/VisualizationView.tsx:144-170](), [src/views/VisualizationView.tsx:184-209](), [src/views/VisualizationView.tsx:475-528](), [src/app/utils.tsx:210-250]()

### Table Selection Logic

The `getDataTable` function implements a selection algorithm that prioritizes tables based on field availability and usage [src/views/ChartUtils.ts](). It ensures that the chart is always rendered against the most relevant data source in the current thread.

### Data Sampling and Cache

Data Formulator uses a specialized `displayRowsCache` to manage sampled data for visualization [src/app/displayRowsCache.ts:1-20]().

| Scenario | Method | Implementation |
|----------|--------|----------------|
| Virtual table | Backend `/sample-table` API | Triggered in `fetchDisplayRows` [src/views/VisualizationView.tsx:485]() |
| Large in-memory table | Client-side sampling | `_.sampleSize(visTable, 5000)` [src/views/VisualizationView.tsx:444-447]() |
| Small table | Full data | Direct pass-through to `prepVisTable` |

**Sources:** [src/views/VisualizationView.tsx:475-528](), [src/app/displayRowsCache.ts:1-20]()

---

## Headless Chart Render Service

The `ChartRenderService` is a background service that renders charts off-screen to generate thumbnails and SVG artifacts.

**Key Responsibilities:**
- Watches the Redux store for all charts (`dfSelectors.getAllCharts`) [src/app/chartCache.ts:135]().
- Renders charts headlessly using `vega.View` without attaching to the DOM [src/app/chartCache.ts:64-65]().
- Populates the `chartCache` (module-level Map) with SVG and PNG data [src/app/chartCache.ts:26-36]().
- Updates `state.chartThumbnails` in Redux for UI elements like `DataThread` [src/app/chartCache.ts:13-15]().

**Sources:** [src/views/ChartRenderService.tsx:1-160](), [src/app/chartCache.ts:1-135]()

---

## User Interface Controls

### Zoom and Scaling
The `VisualizationView` implements uniform magnification using `localScaleFactor` [src/views/VisualizationView.tsx:441](). This factor scales the chart's width and height relative to the base configuration defined in `ClientConfig` [src/app/dfSlice.tsx:128-135]().

### Explanation Panels
The view provides three specialized explanation panels, managed by `explanationMode`:
1. **Code View**: Renders transformation code (SQL/Python) using `CodeBox` [src/views/VisualizationView.tsx:892-918]().
2. **Natural Language Explanation**: Renders AI-generated Markdown via `MuiMarkdown` [src/views/VisualizationView.tsx:920-945]().
3. **Concept Cards**: Displays derived field semantics via `ConceptExplCards` [src/views/VisualizationView.tsx:883-890]().

**Sources:** [src/views/VisualizationView.tsx:882-946](), [src/views/ExplComponents.tsx:1-100]()

---

## Data Flow and State Management

```mermaid
graph TB
    subgraph "Redux State (dfSlice)"
        charts["charts[]"]
        focusedChartId["focusedChartId"]
        displayRowsTick["displayRowsTick"]
        chartThumbnails["chartThumbnails{}"]
    end
    
    subgraph "VisualizationView (Local State)"
        visTableRows["visTableRows"]
        dataVersion["dataVersion"]
    end
    
    subgraph "External Cache"
        chartCache["chartCache (Map)<br/>(SVG/PNG artifacts)"]
        displayRowsCache["displayRowsCache (Map)<br/>(Sampled Data)"]
    end
    
    charts -->|Selection| focusedChartId
    focusedChartId -->|Trigger Fetch| visTableRows
    visTableRows -->|Populate| displayRowsCache
    displayRowsCache -->|Notify| displayRowsTick
    
    displayRowsTick -->|Trigger Render| ChartRenderService
    ChartRenderService -->|Update| chartCache
    ChartRenderService -->|Dispatch| chartThumbnails
```

**Sources:** [src/app/dfSlice.tsx:166-200](), [src/app/chartCache.ts:26-36](), [src/app/displayRowsCache.ts:1-20](), [src/views/ChartRenderService.tsx:137-160]()

---

# Page: Concept Shelf and Data Display

# Concept Shelf and Data Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/data/utils.ts](src/data/utils.ts)
- [src/views/DataView.tsx](src/views/DataView.tsx)
- [src/views/ExplComponents.tsx](src/views/ExplComponents.tsx)
- [src/views/SelectableDataGrid.tsx](src/views/SelectableDataGrid.tsx)
- [src/views/ViewUtils.tsx](src/views/ViewUtils.tsx)

</details>



This page documents the components responsible for browsing available data fields and displaying tabular data in Data Formulator. The **ConceptShelf** provides a collapsible panel of draggable field cards, while the **DataView** and **SelectableDataGrid** components render table data with sortable, draggable column headers and virtualization support for large datasets.

For information about how fields are used in chart encodings, see [Encoding Shelf and Chart Configuration](#4.3). For data transformation and lineage tracking, see [Data Thread Visualization](#4.2).

---

## Architecture Overview

The field browsing and data display system consists of three primary components that work together to provide an interactive data exploration interface:

```mermaid
graph TB
    subgraph "ConceptShelf Component"
        CS["ConceptShelf<br/>src/views/ConceptShelf.tsx:172-306"]
        CG["ConceptGroup<br/>src/views/ConceptShelf.tsx:51-169"]
        CC["ConceptCard<br/>src/views/ConceptCard.tsx:57-162"]
        OC["OperatorCard<br/>Field operators"]
        
        CS --> CG
        CG --> CC
        CS --> OC
    end
    
    subgraph "DataView Component"
        DV["FreeDataViewFC<br/>src/views/DataView.tsx:52-172"]
        BC["Breadcrumbs<br/>Table lineage"]
        SDG["SelectableDataGrid<br/>src/views/SelectableDataGrid.tsx:242-460"]
        DH["DraggableHeader<br/>src/views/SelectableDataGrid.tsx:129-240"]
        
        DV --> BC
        DV --> SDG
        SDG --> DH
    end
    
    subgraph "Redux State"
        CSItems["conceptShelfItems:<br/>FieldItem[]"]
        Tables["tables:<br/>DictTable[]"]
        Focus["focusedId:<br/>FocusedId"]
    end
    
    subgraph "Drag and Drop System"
        DND["react-dnd"]
        ConceptDrag["'concept-card' type<br/>From ConceptShelf"]
        HeaderDrag["'concept-card' type<br/>From column headers"]
        EncodingDrop["EncodingBox drops<br/>See page 4.3"]
    end
    
    CSItems --> CS
    Tables --> CS
    Tables --> DV
    Focus --> DV
    CSItems --> SDG
    
    CC -.drag.-> DND
    DH -.drag.-> DND
    DND -.drop.-> EncodingDrop
    
    ConceptDrag --> DND
    HeaderDrag --> DND
```

**Sources:** [src/views/ConceptShelf.tsx:1-306](), [src/views/DataView.tsx:1-172](), [src/views/SelectableDataGrid.tsx:1-460](), [src/views/ConceptCard.tsx:1-162]()

---

## Field Grouping and Display Logic

Fields in the ConceptShelf are dynamically grouped by their source type and table reference. The grouping logic determines how fields are organized and displayed to users:

```mermaid
graph LR
    subgraph "Input"
        CSI["conceptShelfItems:<br/>FieldItem[]"]
        TABS["tables:<br/>DictTable[]"]
    end
    
    subgraph "Grouping Function"
        GCI["groupConceptItems<br/>src/views/ViewUtils.tsx:36-47"]
        Logic["Logic:<br/>1. Original fields by table<br/>2. Custom fields<br/>3. New fields"]
    end
    
    subgraph "Output Groups"
        G1["Group: Table Display Name"]
        G2["Group: 'new fields'"]
    end
    
    subgraph "Rendering"
        CG1["ConceptGroup component"]
        Expand["Expand/Collapse logic<br/>Show first 6, expand for more"]
        Sort["Sort within group:<br/>Focused table fields first"]
    end
    
    CSI --> GCI
    TABS --> GCI
    GCI --> Logic
    Logic --> G1
    Logic --> G2
    
    G1 --> CG1
    G2 --> CG1
    
    CG1 --> Expand
    CG1 --> Sort
```

**Sources:** [src/views/ConceptShelf.tsx:184-229](), [src/views/ViewUtils.tsx:36-47]()

### Field Source Types

| Source Type | Description | Color Theme | Location |
|------------|-------------|-------------|----------|
| `"original"` | Base table columns from uploaded/connected data | Primary blue | From source tables |
| `"custom"` | User-created computed fields or transformations | Orange | User-defined |

**Sources:** [src/views/SelectableDataGrid.tsx:102-114](), [src/views/ConceptCard.tsx:116-123]()

---

## ConceptShelf Component

The `ConceptShelf` component provides a collapsible side panel displaying all available fields grouped by their source. It serves as the primary interface for discovering and accessing data fields.

### Key Features

**Collapsible Panel**: The ConceptShelf can be toggled open/closed. When closed, it occupies only 32px width; when open, it expands to 240px with a smooth transition [src/views/ConceptShelf.tsx:237-248]().

**Field Operators**: Six aggregate operators are displayed at the top: `count`, `sum`, `average`, `median`, `max`, `min`. These are draggable `OperatorCard` components [src/views/ConceptShelf.tsx:210-217]().

**Group Expansion**: Each `ConceptGroup` initially displays the first 6 fields. If more exist, an expand button appears to show all fields [src/views/ConceptShelf.tsx:53-168]().

**Clean Unused Concepts**: The "new fields" group includes a cleanup button that removes unreferenced custom concepts via the `clearUnReferencedCustomConcepts` action [src/views/ConceptShelf.tsx:56-58](), [src/views/ConceptShelf.tsx:87-123]().

**Focus Highlighting**: Fields belonging to the `focusedTable` are sorted to the top of each group and have enhanced visibility [src/views/ConceptShelf.tsx:220-228]().

**Sources:** [src/views/ConceptShelf.tsx:172-306](), [src/views/ConceptShelf.tsx:51-169]()

---

## ConceptCard Component

Individual field cards in the ConceptShelf are rendered by the `ConceptCard` component. Each card represents a `FieldItem` and supports drag-and-drop to encoding channels.

### Drag and Drop Implementation

Each `ConceptCard` uses the `useDrag` hook from `react-dnd` to enable dragging [src/views/ConceptCard.tsx:73-80]():

```typescript
const [{ isDragging }, drag] = useDrag(() => ({
    type: "concept-card",
    item: { type: 'concept-card', fieldID: field.id, source: "conceptShelf" },
    collect: (monitor) => ({
        isDragging: monitor.isDragging(),
    }),
}));
```

### Field Type Indicators

The `getIconFromType` utility maps data types to visual icons [src/views/ViewUtils.tsx:49-70]():

| Type | Icon | Description |
|------|------|-------------|
| `Type.Number` / `Type.Integer` | `NumericalIcon` | Quantitative data |
| `Type.String` | `StringIcon` | Categorical/text data |
| `Type.Date` | `DateIcon` | Temporal data |
| `Type.Boolean` | `BooleanIcon` | Boolean values |
| `Type.Auto` | `AutoFixHighIcon` | Type inference |

**Sources:** [src/views/ViewUtils.tsx:49-70](), [src/views/ConceptCard.tsx:105-108]()

---

## DataView Component

The `FreeDataViewFC` component (exported as `DataView`) renders the currently focused table. It derives the target table from the Redux `focusedId` or an explicit `tableId` prop [src/views/DataView.tsx:74-81]().

### Table Search and Filtering

The DataView includes a search header [src/views/DataView.tsx:39](). Search terms are temporary and cleared when switching tables [src/views/DataView.tsx:84-87](). The search is committed only on Enter or clicking the search icon, rather than every keystroke [src/views/DataView.tsx:56-62]().

### Dynamic Column Width Calculation

The DataView samples up to 29 rows to estimate column widths based on content length [src/views/DataView.tsx:125-142]():

```typescript
const calculateColumnWidth = (name: string) => {
    const sampledRows = Array.from({ length: sampleSize }, (_, i) => rowData[Math.floor(i * step)]);
    const avgLength = values.reduce((sum, val) => sum + val.length, 0) / values.length;
    const minWidth = Math.max(60, contentLength * 8 > 240 ? 240 : contentLength * 8) + 50;
    return { minWidth, width: minWidth };
};
```

**Sources:** [src/views/DataView.tsx:52-172](), [src/views/ViewUtils.tsx:81-106]()

---

## SelectableDataGrid Component

The `SelectableDataGrid` component renders tabular data using `TableVirtuoso` for efficient virtualization [src/views/SelectableDataGrid.tsx:7]().

### Virtual Table Handling and Pushdown

For virtual tables, data is sampled from the backend via the `SAMPLE_TABLE` endpoint [src/views/SelectableDataGrid.tsx:35-36](). This allows browsing massive datasets without loading all rows into the browser memory.

```typescript
// Virtual data fetching logic
const fetchVirtualData = (sortByColumnIds: string[], sortOrder: 'asc' | 'desc') => {
    setIsLoading(true);
    // message structure sent to backend
    let message = {
        table: tableId,
        size: 1000,
        method: sortOrder === 'asc' ? 'head' : 'bottom',
        order_by_fields: sortByColumnIds
    };
    // ... apiRequest to SAMPLE_TABLE
};
```

**Sources:** [src/views/SelectableDataGrid.tsx:285-321]()

### DraggableHeader Component

Column headers are draggable, allowing users to drag fields directly from the grid to encoding channels [src/views/SelectableDataGrid.tsx:156-168]().

- **Field Identification**: It resolves the column to a `FieldItem` in the Redux store [src/views/SelectableDataGrid.tsx:151-152]().
- **Source Styling**: Headers are color-coded based on whether the field is `"original"` or `"custom"` [src/views/SelectableDataGrid.tsx:172-178]().
- **Sorting Interaction**: Sorting cycles through Ascending -> Descending -> Clear [src/views/SelectableDataGrid.tsx:137-141]().

**Sources:** [src/views/SelectableDataGrid.tsx:129-240]()

---

## Data Transformation Utilities

The system performs automatic type inference and refinement when loading data.

### Type Inference and Refinement

The `inferTypeFromValueArray` function iterates through data values to find the most specific compatible type [src/data/utils.ts:158-179]().

`refineTemporalType` downgrades `DateTime` to `Date` if all time components are midnight [src/data/utils.ts:185-198]():

```typescript
export const refineTemporalType = (values: any[], inferredType: Type): Type => {
    if (inferredType !== Type.DateTime) return inferredType;
    const allMidnight = nonNull.every(v => {
        // ... checks for zero time parts
    });
    return allMidnight ? Type.Date : Type.DateTime;
};
```

**Sources:** [src/data/utils.ts:158-198]()

### Formatting and Alignment

Cell values are formatted based on their data type and semantic type [src/views/ViewUtils.tsx:81-106](). Numbers are formatted with locale-aware separators, while temporal values use Intl formatters. Numeric types and Durations are right-aligned [src/views/ViewUtils.tsx:168-171]().

**Sources:** [src/views/ViewUtils.tsx:81-171]()

---

# Page: Data Loading Interfaces

# Data Loading Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-src/data_formulator/agents/agent_data_loading_chat.py](py-src/data_formulator/agents/agent_data_loading_chat.py)
- [py-src/data_formulator/agents/agent_workflow_distill.py](py-src/data_formulator/agents/agent_workflow_distill.py)
- [py-src/data_formulator/data_loader/sample_datasets_loader.py](py-src/data_formulator/data_loader/sample_datasets_loader.py)
- [py-src/data_formulator/routes/agents.py](py-src/data_formulator/routes/agents.py)
- [src/components/ComponentType.tsx](src/components/ComponentType.tsx)
- [src/components/LoadPlanCard.tsx](src/components/LoadPlanCard.tsx)
- [src/i18n/locales/en/dataLoading.json](src/i18n/locales/en/dataLoading.json)
- [src/i18n/locales/zh/dataLoading.json](src/i18n/locales/zh/dataLoading.json)
- [src/views/DBTableManager.tsx](src/views/DBTableManager.tsx)
- [src/views/DataLoadingChat.tsx](src/views/DataLoadingChat.tsx)
- [src/views/UnifiedDataUploadDialog.tsx](src/views/UnifiedDataUploadDialog.tsx)
- [tests/backend/agents/test_data_loading_discovery_tools.py](tests/backend/agents/test_data_loading_discovery_tools.py)
- [tests/frontend/unit/app/i18nLocales.test.ts](tests/frontend/unit/app/i18nLocales.test.ts)

</details>



## Purpose and Scope

This page documents the **frontend UI components** for data ingestion into Data Formulator. These interfaces manage the transition from external data sources—including structured databases, local files, and unstructured AI-extracted content—into the system's internal Redux state and DuckDB storage.

The data loading system supports three primary entry points:
- **Unified Data Upload Dialog**: A central hub for file uploads, copy-pasting, and connector management.
- **AI-Powered Data Loading Chat**: A conversational interface for extracting structured tables from text, images, and URLs using LLMs.
- **Load Plan Confirmation Flow**: A specialized UI for reviewing multi-table extraction results or database imports before they are committed to the workspace.

For technical details on the backend plugins that facilitate database connections, see [External Data Loaders](5.2). For the underlying storage architecture, see [DuckDB Integration and Workspace Storage](5.3).

---

## Unified Data Upload Dialog

The `UnifiedDataUploadDialog` is the primary entry point for bringing data into a session. It manages a state machine of `UploadTabType` views, transitioning between simple file uploads and complex connector configurations.

### Architecture and Data Flow

```mermaid
graph TB
    subgraph "Entry Point"
        AppFC["AppFC.tsx"] -- "openDialog('data-upload')" --> UDUD["UnifiedDataUploadDialog"]
    end

    subgraph "Tab Navigation"
        UDUD -- "UploadTabType" --> Menu["'menu' (DataSourceCard)"]
        UDUD -- "UploadTabType" --> Paste["'paste' / 'upload' / 'url'"]
        UDUD -- "UploadTabType" --> Database["'database' (Connector List)"]
        UDUD -- "UploadTabType" --> Extract["'extract' (DataLoadingChat)"]
        UDUD -- "UploadTabType" --> Conn["'connector:id' (DataLoaderForm)"]
    end

    subgraph "Confirmation Flow"
        Conn -- "Success" --> MTP["MultiTablePreview"]
        MTP -- "Confirm" --> LoadThunk["loadTable (Async Thunk)"]
    end

    subgraph "Storage"
        LoadThunk -- "SQL/Parquet" --> DuckDB["DuckDB / Workspace Storage"]
        LoadThunk -- "Redux" --> dfSlice["dfSlice.tables"]
    end

    UDUD -.-> |"generateUUID()"| SessionID["Session ID"]
```
**Sources:** [src/views/UnifiedDataUploadDialog.tsx:68-91](), [src/views/UnifiedDataUploadDialog.tsx:148-187](), [src/app/tableThunks.ts:1-50]()

### Key Components

| Component | File Path | Responsibility |
| :--- | :--- | :--- |
| `UnifiedDataUploadDialog` | [src/views/UnifiedDataUploadDialog.tsx:68-200]() | Main container and tab state manager. |
| `DataSourceCard` | [src/views/UnifiedDataUploadDialog.tsx:138-190]() | Renders individual source tiles (e.g., CSV, Postgres) with icons and descriptions. |
| `DataLoaderForm` | [src/views/DBTableManager.tsx:88-126]() | Dynamic form generator for connector parameters (host, port, auth). |
| `MultiTablePreview` | [src/views/MultiTablePreview.tsx:1-100]() | Renders a grid of sample rows for multiple tables before final import. |

**Sources:** [src/views/UnifiedDataUploadDialog.tsx:138-190](), [src/views/DBTableManager.tsx:88-126]()

---

## AI-Powered Data Loading Chat

The `DataLoadingChat` component provides a conversational interface for unstructured data extraction. It leverages the `DataLoadingAgent` (backend) to process natural language, images, and files into structured `DictTable` objects.

### Natural Language to Code Entity Mapping

This diagram maps conversational concepts to the underlying code entities that handle them.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["'Extract the revenue table from this image'"]
        AgentResponse["'I found 1 table. Here is a preview.'"]
    end

    subgraph "Code Entity Space"
        DLC["DataLoadingChat.tsx"]
        DLA["DataLoadingAgent (agent_data_loading_chat.py)"]
        Tool1["show_user_data_preview (Tool)"]
        Tool2["execute_python (Tool)"]
        Store["Redux: dataCleanBlocks"]
    end

    UserPrompt --> DLC
    DLC -- "POST /api/agent/data-loading-chat" --> DLA
    DLA -- "Calls" --> Tool2
    Tool2 -- "Produces" --> Tool1
    Tool1 -- "NDJSON Stream" --> DLC
    DLC -- "Dispatch" --> Store
    Store -- "Render" --> AgentResponse
```
**Sources:** [src/views/DataLoadingChat.tsx:39-53](), [py-src/data_formulator/agents/agent_data_loading_chat.py:37-54](), [py-src/data_formulator/routes/agents.py:77-147]()

### Implementation Details

*   **Tool-Based Extraction**: The `DataLoadingAgent` uses a tool-calling loop. It can call `execute_python` to clean data using Pandas or `fetch_url` to retrieve remote content [py-src/data_formulator/agents/agent_data_loading_chat.py:40-54]().
*   **NDJSON Streaming**: The frontend uses `streamRequest` to process real-time updates from the agent, allowing the UI to show partial reasoning or progress bars [src/views/DataLoadingChat.tsx:38-40]().
*   **Table Preview Generation**: The agent triggers a preview in the UI by calling `show_user_data_preview`, which passes table data back to the frontend to be rendered in a `TablePreviewRow` [src/views/DataLoadingChat.tsx:44-46]().

**Sources:** [py-src/data_formulator/agents/agent_data_loading_chat.py:37-54](), [src/views/DataLoadingChat.tsx:38-53]()

---

## Load Plan Confirmation Flow

When an agent proposes multiple tables or a complex database import, the system generates a `LoadPlan`. This plan acts as a staging area where users can configure filters and row limits before data enters the workspace.

### Load Plan Data Structure

| Property | Type | Description |
| :--- | :--- | :--- |
| `options` | `LoadPlanOption[]` | Groups of tables that can be loaded together. |
| `tables` | `LoadPlanCandidate[]` | Individual table metadata including `sourceId`, `tableKey`, and `query`. |
| `query` | `LoadQuery` | Contains `filters`, `limit`, and `orderBy` parameters [src/components/ComponentType.tsx:7-8](). |

**Sources:** [src/components/ComponentType.tsx:188-200](), [src/components/LoadPlanCard.tsx:19-24]()

### Implementation: LoadPlanCard

The `LoadPlanCard` is responsible for rendering the candidate tables and their associated controls.

1.  **Preview Fetching**: For each candidate, the component calls the `/api/agent/data-operation-preview` endpoint to fetch sample rows [src/components/LoadPlanCard.tsx:12-15]().
2.  **Filter Application**: Users can toggle filters defined in the `LoadQuery`. The `buildLoadQueryImportOptions` function merges these UI selections into the final import request [src/components/LoadPlanCard.tsx:59-80]().
3.  **Ambiguity Handling**: If the workspace already contains data, the card offers two actions: `Load in new workspace` or `Add to current workspace` [src/components/LoadPlanCard.tsx:30-35]().

```mermaid
sequenceDiagram
    participant User
    participant LPC as LoadPlanCard
    participant API as /api/agent/data-operation-preview
    participant Redux as dfSlice / tableThunks

    LPC->>API: POST (operation_id, plan_id)
    API-->>LPC: JSON (previews: rows, columns)
    LPC->>User: Render TablePreviewRow + Filters
    User->>LPC: Select Tables + "Load Selected"
    LPC->>Redux: dispatch(loadTable(candidates))
    Redux->>Redux: Update state.tables
```
**Sources:** [src/components/LoadPlanCard.tsx:87-141](), [py-src/data_formulator/routes/agents.py:77-100]()

---

## Technical Reference

### Key Functions

*   **`loadTable` (Async Thunk)**: The central mechanism for committing data. It handles the backend registration of the table and updates the Redux store with the new `DictTable` object [src/app/tableThunks.ts:42]().
*   **`createTableFromText`**: A utility used by the `DataLoadingChat` to convert CSV-formatted strings (produced by LLMs) into the system's internal `DictTable` format [src/data/utils.ts:44]().
*   **`preview_data_operation`**: A backend route that executes bounded reads (usually 50 rows) on remote sources to populate the frontend previews without performing a full import [py-src/data_formulator/routes/agents.py:77-80]().

### Metadata Synchronization

When a user browses a hierarchical data source (like a SQL database), the `DataLoaderForm` and `DataLoadingChat` trigger a catalog sync.
*   **Endpoint**: `sync-catalog-metadata` [src/views/DBTableManager.tsx:103-105]().
*   **Logic**: The backend `ExternalDataLoader` fetches schemas and caches them in the `user_home` directory to enable fast searching via `find_data` and `list_data` tools [py-src/data_formulator/agents/agent_data_loading_chat.py:45-47]().

**Sources:** [src/views/DBTableManager.tsx:100-126](), [py-src/data_formulator/agents/agent_data_loading_chat.py:40-54](), [py-src/data_formulator/routes/agents.py:77-147]()

---

# Page: Report View and Chartifact System

# Report View and Chartifact System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/views/ChartifactDialog.tsx](src/views/ChartifactDialog.tsx)
- [src/views/ReportView.tsx](src/views/ReportView.tsx)
- [src/views/TiptapReportEditor.tsx](src/views/TiptapReportEditor.tsx)

</details>



The **Report View and Chartifact System** provides the infrastructure for generating, rendering, and editing AI-driven data reports. It bridges the gap between raw data visualizations and narrative storytelling by allowing the `AnalystAgent` to compose Markdown documents that embed live charts.

## Overview

The system consists of three primary layers:
1.  **Report Generation**: A specialized skill within the `AnalystAgent` that uses a tool-calling loop to inspect data and write narrative content.
2.  **Rendering Engine**: The `ReportView` and `TiptapReportEditor` components which handle Markdown-to-HTML conversion, chart embedding, and rich-text editing.
3.  **Export & Interoperability**: The `Chartifact` system, which bundles Markdown, Vega-Lite specifications, and raw CSV data into a single portable format for external tools.

## Implementation Architecture

The following diagram illustrates the data flow from the `AnalystAgent` through the Redux state into the UI components.

### Report Generation and Rendering Flow
```mermaid
graph TD
    subgraph "Natural Language Space (Agent)"
        A["AnalystAgent (skill: report)"] -- "Tool Call: write_report" --> B["Report Content (Markdown)"]
        A -- "Tool Call: inspect_source_data" --> C["Inspection Steps"]
    end

    subgraph "Code Entity Space (State & UI)"
        B --> D["dfSlice: GeneratedReport"]
        C --> D
        D -- "useSelector" --> E["ReportView.tsx"]
        E -- "props" --> F["TiptapReportEditor.tsx"]
        
        subgraph "Editor Extensions"
            F --> G["StarterKit"]
            F --> H["Markdown Extension"]
            F --> I["Custom Chart Extension"]
        end
        
        I -- "calls" --> J["getCachedChart()"]
        J -- "returns" --> K["Chart Blob/URL"]
    end
    
    K --> L["Rendered Embedded Chart"]
```
**Sources:** [src/views/ReportView.tsx:34-58](), [src/views/TiptapReportEditor.tsx:33-45](), [src/app/dfSlice.ts:160-175]()

## Key Components

### ReportView
The `ReportView` is the top-level container for displaying reports. It manages the lifecycle of a report, including switching between different generated versions, handling export actions (PDF, Image, Copy), and toggling edit modes.

*   **Chart Scaling**: It calculates optimal dimensions for embedded charts using `embedDimsFor`, ensuring they fit within the report column (max 720px) while preserving aspect ratios [src/views/ReportView.tsx:82-91]().
*   **Export Logic**: It utilizes `html2canvas` to render the report DOM into a canvas for image export and `jspdf` for PDF generation [src/views/ReportView.tsx:151-250]().

### TiptapReportEditor
A rich-text editor based on the Tiptap framework that supports both viewing and editing.

*   **Markdown Support**: Uses `tiptap-markdown` to allow users to edit in a WYSIWYG environment while persisting data as Markdown [src/views/TiptapReportEditor.tsx:7-13]().
*   **Streaming UI**: While the agent is generating, it displays a specialized `InspectingStatus` view showing tool-call progress (e.g., "Inspecting Table X") with durations [src/views/TiptapReportEditor.tsx:92-140]().
*   **Custom Chart Nodes**: It renders a placeholder `[IMAGE(chart-id)]` as a live-rendered Vega-Lite chart by resolving the ID against the `chartCache` [src/views/TiptapReportEditor.tsx:36-40]().

### Chartifact System
The `Chartifact` format is a Data Formulator-specific Markdown extension designed for portability.

*   **`convertToChartifact`**: This function transforms standard Markdown into a "Self-Contained Report". It replaces `[IMAGE(id)]` tags with full `vega-lite` JSON blocks and appends the underlying data as CSV blocks at the end of the document [src/views/ChartifactDialog.tsx:133-228]().
*   **Styling**: It injects CSS blocks based on the selected report style (e.g., "social post", "executive summary", "blog post") to ensure the report looks consistent when pasted into other Markdown-compliant editors [src/views/ChartifactDialog.tsx:11-130]().

**Sources:** [src/views/ReportView.tsx:34-100](), [src/views/ChartifactDialog.tsx:133-140](), [src/views/TiptapReportEditor.tsx:47-60]()

## Data Structures

### GeneratedReport
Defined in the Redux slice, this structure tracks the content and metadata of a report.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Unique identifier for the report. |
| `content` | `string` | The Markdown text of the report. |
| `status` | `'generating' \| 'finished'` | Current state of the agent's writing process. |
| `inspectionSteps` | `InspectStep[]` | List of data inspections performed by the agent. |

**Sources:** [src/app/dfSlice.ts:160-175](), [src/views/TiptapReportEditor.tsx:53-60]()

## Chartifact Conversion Logic

The conversion process ensures that the report is not dependent on the Data Formulator session state once exported.

### Chartifact Conversion Sequence
```mermaid
sequenceDiagram
    participant U as User
    participant CV as convertToChartifact
    participant S as Redux Store
    participant V as Vega Assembler
    participant D as Data Utils

    U->>CV: Request Export
    CV->>S: Get Charts & Tables
    loop For each [IMAGE(chartId)]
        CV->>V: assembleVegaChart(chart.encodingMap, rows)
        V-->>CV: Vega-Lite Spec
        CV->>D: exportTableToDsv(table)
        D-->>CV: CSV Content
        CV->>CV: Replace tag with JSON block
    end
    CV->>CV: Append CSS Styles
    CV->>CV: Append CSV Data Blocks
    CV-->>U: Return Chartifact Markdown
```
**Sources:** [src/views/ChartifactDialog.tsx:142-215](), [src/views/ChartifactDialog.tsx:224-230]()

## Key Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `embedDimsFor` | `ReportView.tsx` | Calculates scale-to-fit dimensions for charts in reports [src/views/ReportView.tsx:82-91](). |
| `renderReportToCanvas` | `ReportView.tsx` | Clones the report DOM and uses `html2canvas` for export [src/views/ReportView.tsx:151-175](). |
| `convertToChartifact` | `ChartifactDialog.tsx` | Converts internal Markdown to a portable format with embedded specs and data [src/views/ChartifactDialog.tsx:133-135](). |
| `generateStyleCSS` | `ChartifactDialog.tsx` | Returns a Markdown CSS block based on the report's visual style [src/views/ChartifactDialog.tsx:11-13](). |

**Sources:** [src/views/ReportView.tsx:82-91](), [src/views/ReportView.tsx:151-175](), [src/views/ChartifactDialog.tsx:133-135](), [src/views/ChartifactDialog.tsx:11-13]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/ComponentType.tsx](src/components/ComponentType.tsx)
- [src/views/DBTableManager.tsx](src/views/DBTableManager.tsx)
- [src/views/UnifiedDataUploadDialog.tsx](src/views/UnifiedDataUploadDialog.tsx)

</details>



## Purpose and Scope

This page documents the data storage, loading, and persistence layer of Data Formulator. The system uses **DuckDB** as its primary storage engine with session-based isolation, provides an extensible **data loader framework** for connecting to external data sources, and implements an **auto-refresh mechanism** for live data tracking.

For information about data transformations and AI-generated code execution, see [Data Transformation Pipeline](#6.3). For details on data lineage and provenance tracking, see [Data Provenance and Derivation](#7.4).

---

## DuckDB Integration and Workspace Storage

Data Formulator uses DuckDB as a session-based SQL engine. Depending on the deployment mode, data is stored in a local workspace directory, an ephemeral temp path, or Azure Blob Storage.

For details, see [DuckDB Integration and Workspace Storage](#5.3).

### Workspace Architecture
The `WorkspaceManager` coordinates storage across different backends. In local mode, it manages a directory containing:
- `workspace.yaml`: Workspace metadata.
- `session_state.json`: The serialized Redux state.
- `*.parquet`: Data tables stored in Parquet format for efficient DuckDB access.

**Sources:** [src/views/UnifiedDataUploadDialog.tsx:68-112](), [src/components/ComponentType.tsx:94-128]()

---

## Database Table Manager

The `DBManagerPane` component is the primary interface for managing the underlying database state. It allows users to view available tables, manage connections, and inspect schema metadata.

For details, see [Database Table Manager](#5.1).

### Component Structure

```mermaid
graph TB
    subgraph "DBManagerPane [src/views/DBTableManager.tsx]"
        TableSelection["DataSourceSidebar<br/>(Sources/Sessions/Knowledge)"]
        MainContent["Table Details Panel"]
    end
    
    subgraph "DataSourceSidebar"
        Tree["VirtualizedCatalogTree<br/>(Browse Tables/Views)"]
        ActionButtons["Import/Export/Reset DB"]
    end
    
    subgraph "Table Details"
        Preview["MultiTablePreview<br/>(Data Grid)"]
        LoaderForm["DataLoaderForm<br/>(Connection Config)"]
    end
    
    TableSelection --> Tree
    MainContent --> Preview
    MainContent --> LoaderForm
```

**Sources:** [src/views/DBTableManager.tsx:88-126](), [src/views/DBTableManager.tsx:185-216]()

---

## External Data Loaders

Data Formulator features a plugin-based architecture for connecting to external data sources including PostgreSQL, MySQL, BigQuery, Snowflake, and cloud storage.

For details, see [External Data Loaders](#5.2).

### Loader Workflow
1. **Discovery**: The frontend queries available loaders via the `CONNECTOR_URLS` [src/views/UnifiedDataUploadDialog.tsx:50]().
2. **Configuration**: The `DataLoaderForm` dynamically renders fields based on `paramDefs` provided by the backend [src/views/DBTableManager.tsx:92]().
3. **Ingestion**: Data is fetched and registered into the local DuckDB instance.

**Sources:** [src/views/DBTableManager.tsx:88-126](), [src/views/UnifiedDataUploadDialog.tsx:54-68]()

---

## Data Refresh and Live Data

To support real-time exploration, Data Formulator implements an auto-refresh mechanism for external sources.

For details, see [Data Refresh and Live Data](#5.4).

### Refresh Propagation
- **Content Hashing**: The system computes hashes to detect changes without downloading entire datasets [src/views/DBTableManager.tsx:978-1030]().
- **Refresh Dialog**: Users are prompted via `RefreshDataDialog` when source data changes are detected.
- **Row Limits**: The system enforces `MAX_IMPORT_ROWS` to maintain performance during live updates.

**Sources:** [src/views/DBTableManager.tsx:1230-1248](), [src/views/UnifiedDataUploadDialog.tsx:55-65]()

---

## Catalog Metadata and Knowledge System

The system maintains a catalog of all accessible data sources and a "Knowledge Store" for user-defined rules and domain-specific context.

For details, see [Catalog Metadata and Knowledge System](#5.5).

### Metadata Sync
The system uses the `sync-catalog-metadata` endpoint to keep the `VirtualizedCatalogTree` up to date with external schemas. This metadata is injected into LLM prompts to help the Analyst Agent understand available data structures.

**Sources:** [src/views/DBTableManager.tsx:100-110](), [src/components/ComponentType.tsx:43-90]()

---

## Data Ingestion Interfaces

The `UnifiedDataUploadDialog` serves as the entry point for all data types, supporting file uploads, URL imports, and AI-powered data extraction.

### Unified Upload Flow

```mermaid
graph LR
    subgraph "UnifiedDataUploadDialog [src/views/UnifiedDataUploadDialog.tsx]"
        TabMenu["UploadTabType<br/>(upload|paste|database|extract)"]
        ChatInterface["DataLoadingChat<br/>(NL Data Extraction)"]
        LocalLink["Local Folder Linking"]
    end
    
    subgraph "Processing [src/data/utils.ts]"
        TextProc["createTableFromText"]
        ObjProc["createTableFromObjectArray"]
    end
    
    TabMenu --> TextProc
    ChatInterface --> ObjProc
    LocalLink --> DuckDB["DuckDB Workspace"]
```

**Sources:** [src/views/UnifiedDataUploadDialog.tsx:68-91](), [src/views/UnifiedDataUploadDialog.tsx:138-187](), [src/data/utils.ts:44]()

---

# Page: Database Table Manager

# Database Table Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-src/data_formulator/data_connector.py](py-src/data_formulator/data_connector.py)
- [py-src/data_formulator/data_loader/external_data_loader.py](py-src/data_formulator/data_loader/external_data_loader.py)
- [src/components/ComponentType.tsx](src/components/ComponentType.tsx)
- [src/components/VirtualizedCatalogTree.tsx](src/components/VirtualizedCatalogTree.tsx)
- [src/views/DBTableManager.tsx](src/views/DBTableManager.tsx)
- [src/views/DataSourceSidebar.tsx](src/views/DataSourceSidebar.tsx)
- [src/views/UnifiedDataUploadDialog.tsx](src/views/UnifiedDataUploadDialog.tsx)
- [tests/frontend/unit/views/DataSourceSidebar.test.tsx](tests/frontend/unit/views/DataSourceSidebar.test.tsx)

</details>



## Purpose and Scope

The Database Table Manager provides a unified interface for discovering, importing, and managing data sources. While the `DBManagerPane` ([src/views/DBTableManager.tsx:185-1146]()) manages tables within the session's DuckDB instance, the system has evolved to prioritize the `DataSourceSidebar` ([src/views/DataSourceSidebar.tsx:5-9]() ) as the primary persistent entry point for data management. 

This component allows users to:
* Browse connected external data sources (PostgreSQL, MySQL, Kusto, etc.).
* Manage workspaces and sessions.
* View and search a knowledge base of rules and experiences.
* Drag-and-drop tables from a `VirtualizedCatalogTree` into the workspace.
* Import local files (CSV, Excel, JSON) or entire DuckDB databases.

**Sources**: [src/views/DBTableManager.tsx:185-1146](), [src/views/DataSourceSidebar.tsx:5-9]()

## DataSourceSidebar Architecture

The `DataSourceSidebar` is a persistent, collapsible panel on the left edge of the application. It utilizes a tabbed interface to separate different data management concerns.

### Component Structure and Tabs

```mermaid
graph TD
    subgraph "DataSourceSidebar [DataSourceSidebar.tsx:11-37]"
        Tabs["Tab Navigation [DataSourceSidebar.tsx:216-237]"]
        SourcesTab["'sources' Tab"]
        SessionsTab["'sessions' Tab"]
        KnowledgeTab["'knowledge' Tab"]
    end

    subgraph "Sources View [DataSourceSidebar.tsx:246-325]"
        ConnList["Connector List [DataSourceSidebar.tsx:253-275]"]
        CatalogTree["VirtualizedCatalogTree [VirtualizedCatalogTree.tsx:5-15]"]
        Preview["ConnectorTablePreview [DataSourceSidebar.tsx:80]"]
    end

    subgraph "Sessions View [DataSourceSidebar.tsx:327-375]"
        WorkspaceList["listWorkspaces [workspaceService.ts:75]"]
        NewSession["New Session Action [DataSourceSidebar.test.tsx:158]"]
    end

    subgraph "Knowledge View [DataSourceSidebar.tsx:377-385]"
        KP["KnowledgePanel [KnowledgePanel.tsx:66]"]
    end

    Tabs --> SourcesTab & SessionsTab & KnowledgeTab
    SourcesTab --> SourcesView
    SessionsTab --> SessionsView
    KnowledgeTab --> KnowledgeView
```

**Sources**: [src/views/DataSourceSidebar.tsx:11-37](), [src/views/DataSourceSidebar.tsx:216-385](), [src/components/VirtualizedCatalogTree.tsx:5-15]()

### Data Flow: Catalog to Workspace

The sidebar facilitates the transition from "External Catalog" to "Active Workspace Table" through a combination of metadata syncing and drag-and-drop actions.

```mermaid
sequenceDiagram
    participant UI as DataSourceSidebar
    participant VCT as VirtualizedCatalogTree
    participant API as Backend (/api/connectors)
    participant Store as Redux (dfSlice)
    participant DB as DuckDB (Backend)

    UI->>API: GET /get-catalog-tree [DataSourceSidebar.test.tsx:62]
    API-->>UI: CatalogNode[] hierarchy
    UI->>VCT: Render nodes
    User->>VCT: Drag TableNode [VirtualizedCatalogTree.tsx:84]
    VCT->>Store: dispatch(loadTable) [tableThunks.ts:42]
    Store->>DB: Ingest via ExternalDataLoader [external_data_loader.py:11]
    DB-->>Store: Success (TableMetadata)
    Store-->>UI: Update loadedMap (show checkmark) [VirtualizedCatalogTree.tsx:22]
```

**Sources**: [src/views/DataSourceSidebar.tsx:70-74](), [src/components/VirtualizedCatalogTree.tsx:22-84](), [py-src/data_formulator/data_loader/external_data_loader.py:11]()

## Virtualized Catalog Tree

To handle large enterprise catalogs (5000+ nodes), the system uses `VirtualizedCatalogTree` ([src/components/VirtualizedCatalogTree.tsx:5-15]()).

### Implementation Details
* **Virtualization Engine**: Uses `react-virtuoso` for windowing against an ancestor scroll element or `react-window` for self-contained lists ([src/components/VirtualizedCatalogTree.tsx:8-11]()).
* **Flattening Logic**: The tree is flattened into a `FlatRow[]` array for the virtual list, tracking `depth` and `isExpanded` state ([src/components/VirtualizedCatalogTree.tsx:45-70]()).
* **Node Types**: Distinguishes between `namespace` (folders), `table_group` (multi-table datasets), and `table` (leaf nodes) ([src/components/VirtualizedCatalogTree.tsx:52]()).
* **Large Table Detection**: Tables exceeding `RECOMMENDED_MAX_IMPORT_ROWS` (1,000,000) or `RECOMMENDED_MAX_IMPORT_BYTES` (512 MB) trigger a warning to use the conversational loader instead of direct import ([src/views/DataSourceSidebar.tsx:106-126]()).

**Sources**: [src/components/VirtualizedCatalogTree.tsx:5-70](), [src/views/DataSourceSidebar.tsx:106-126]()

## Data Import Interfaces

Data Formulator provides multiple pathways for importing data, coordinated by the `UnifiedDataUploadDialog` ([src/views/UnifiedDataUploadDialog.tsx:68]()).

### Import Methods

| Method | Component / Route | Logic |
| :--- | :--- | :--- |
| **File Upload** | `handleDBFileUpload` | Parses CSV/Excel/JSON into DuckDB via Pandas ([src/views/DBTableManager.tsx:318-350]()). |
| **External Connector** | `DataLoaderForm` | Uses `ExternalDataLoader` to fetch and ingest remote data ([src/views/DBTableManager.tsx:1148]()). |
| **Local Folder** | `local-folder` | Mounts a local directory for file-based exploration ([src/views/UnifiedDataUploadDialog.tsx:68]()). |
| **Database File** | `upload-db-file` | Replaces session DuckDB with an existing `.db` file ([py-src/data_formulator/tables_routes.py:398-461]()). |

### Data Connector Lifecycle
The `DataConnector` class in the backend ([py-src/data_formulator/data_connector.py:4-20]()) wraps `ExternalDataLoader` implementations. It auto-generates Flask blueprints for:
1. **Auth**: Handling credentials and SSO tokens.
2. **Catalog**: Fetching hierarchical metadata with progress reporting via `_report_progress` ([py-src/data_formulator/data_connector.py:64-67]()).
3. **Data**: Executing SPJQ (Select-Project-Join-Query) probes and full ingestions.

**Sources**: [src/views/UnifiedDataUploadDialog.tsx:68](), [src/views/DBTableManager.tsx:318-350](), [py-src/data_formulator/data_connector.py:4-67]()

## Backend Table Management

The `tables_bp` blueprint manages the session-isolated DuckDB instance.

### Key Backend Entities

```mermaid
graph LR
    subgraph "Code Entity Space"
        TM["db_manager [tables_routes.py:38]"]
        EDL["ExternalDataLoader [external_data_loader.py:39]"]
        DC["DataConnector [data_connector.py:11]"]
    end

    subgraph "Natural Language Space"
        DB["Session Database"]
        Loader["Data Loader Plugin"]
        Route["API Endpoint"]
    end

    TM --- DB
    EDL --- Loader
    DC --- Route
```

### Table Metadata and Hashing
When a table is imported, the system computes a content hash ([py-src/data_formulator/tables_routes.py:791-847]()) to detect changes during refresh. This hash covers:
* Row counts.
* Column schema.
* Sampled data from the head, tail, and middle of the table.

**Sources**: [py-src/data_formulator/tables_routes.py:38](), [py-src/data_formulator/data_loader/external_data_loader.py:39](), [py-src/data_formulator/data_connector.py:11](), [py-src/data_formulator/tables_routes.py:791-847]()

## Session and Workspace Management

The `sessions` tab in the sidebar interacts with `workspaceService.ts` to manage the lifecycle of user analysis.

* **List Workspaces**: Fetches all available session files (`.json` states and `.db` files) ([src/app/workspaceService.ts:75]()).
* **Time Formatting**: Sessions are displayed with compact relative time (e.g., "2m", "3h", "yesterday") to fit the narrow sidebar ([src/views/DataSourceSidebar.tsx:131-151]()).
* **Switching Sessions**: Clicking a session triggers `loadWorkspace`, which resets the Redux state and reconnects the DuckDB manager to the target session file ([src/app/workspaceService.ts:75]()).

**Sources**: [src/app/workspaceService.ts:75](), [src/views/DataSourceSidebar.tsx:131-151]()

---

# Page: External Data Loaders

# External Data Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-src/data_formulator/data_connector.py](py-src/data_formulator/data_connector.py)
- [py-src/data_formulator/data_loader/athena_data_loader.py](py-src/data_formulator/data_loader/athena_data_loader.py)
- [py-src/data_formulator/data_loader/azure_blob_data_loader.py](py-src/data_formulator/data_loader/azure_blob_data_loader.py)
- [py-src/data_formulator/data_loader/bigquery_data_loader.py](py-src/data_formulator/data_loader/bigquery_data_loader.py)
- [py-src/data_formulator/data_loader/clickhouse_data_loader.py](py-src/data_formulator/data_loader/clickhouse_data_loader.py)
- [py-src/data_formulator/data_loader/external_data_loader.py](py-src/data_formulator/data_loader/external_data_loader.py)
- [py-src/data_formulator/data_loader/kusto_data_loader.py](py-src/data_formulator/data_loader/kusto_data_loader.py)
- [py-src/data_formulator/data_loader/local_folder_data_loader.py](py-src/data_formulator/data_loader/local_folder_data_loader.py)
- [py-src/data_formulator/data_loader/mongodb_data_loader.py](py-src/data_formulator/data_loader/mongodb_data_loader.py)
- [py-src/data_formulator/data_loader/mssql_data_loader.py](py-src/data_formulator/data_loader/mssql_data_loader.py)
- [py-src/data_formulator/data_loader/mysql_data_loader.py](py-src/data_formulator/data_loader/mysql_data_loader.py)
- [py-src/data_formulator/data_loader/postgresql_data_loader.py](py-src/data_formulator/data_loader/postgresql_data_loader.py)
- [py-src/data_formulator/data_loader/probe_utils.py](py-src/data_formulator/data_loader/probe_utils.py)
- [py-src/data_formulator/data_loader/s3_data_loader.py](py-src/data_formulator/data_loader/s3_data_loader.py)
- [py-src/data_formulator/data_loader/superset_data_loader.py](py-src/data_formulator/data_loader/superset_data_loader.py)
- [src/views/DataSourceSidebar.tsx](src/views/DataSourceSidebar.tsx)
- [tests/backend/auth/test_oidc_provider.py](tests/backend/auth/test_oidc_provider.py)
- [tests/backend/data/test_all_loader_verification.py](tests/backend/data/test_all_loader_verification.py)
- [tests/backend/data/test_data_connector_config.py](tests/backend/data/test_data_connector_config.py)
- [tests/backend/data/test_data_connector_framework.py](tests/backend/data/test_data_connector_framework.py)
- [tests/backend/data_loader/test_clickhouse_loader.py](tests/backend/data_loader/test_clickhouse_loader.py)

</details>



This page documents the external data loader system that enables Data Formulator to connect to and import data from various external databases and data sources. The system provides a pluggable architecture where each data source type implements the `ExternalDataLoader` abstract base class, maintaining a unified interface for data ingestion.

For information about the internal DuckDB database management, see section 5.3. For details about the database table manager UI, see section 5.1.

## Purpose and Architecture

The external data loader system enables Data Formulator to connect to various external data sources and import data into the session-based DuckDB instance. The system is designed around the `ExternalDataLoader` abstract base class that defines a common interface for all data source implementations.

### System Architecture

The data loader architecture consists of four main layers:

1.  **Frontend UI Layer**: `DataSourceSidebar` and `VirtualizedCatalogTree` components provide the user interface for browsing and dragging tables [src/views/DataSourceSidebar.tsx:41]().
2.  **Backend API Layer**: `DataConnector` instances auto-generate Flask Blueprints with auth, catalog, and data routes [py-src/data_formulator/data_connector.py:4-19]().
3.  **Data Loader Plugin Layer**: Concrete implementations of `ExternalDataLoader` for each data source (e.g., `MySQLDataLoader`, `PostgreSQLDataLoader`).
4.  **Data Storage Layer**: Session-isolated DuckDB databases store imported data, often managed via PyArrow for high-performance ingestion [py-src/data_formulator/data_loader/external_data_loader.py:14-27]().

**External Data Loader Architecture**

```mermaid
graph TB
    subgraph "Frontend (React/TypeScript)"
        DataSourceSidebar["DataSourceSidebar<br/>src/views/DataSourceSidebar.tsx"]
        CatalogTree["VirtualizedCatalogTree<br/>Hierarchy Browsing"]
        Preview["ConnectorTablePreview<br/>Sample & Schema"]
    end
    
    subgraph "Backend API (Flask)"
        ConnectorAPI["DataConnector Blueprint<br/>py-src/data_formulator/data_connector.py"]
        AuthRoute["/api/connectors/.../auth"]
        CatalogRoute["/api/connectors/.../get-catalog"]
        FetchRoute["/api/connectors/.../fetch-data"]
    end
    
    subgraph "Data Loader Implementations"
        Base["ExternalDataLoader<br/>(Abstract Base)"]
        MySQL["MySQLDataLoader"]
        Kusto["KustoDataLoader"]
        Postgres["PostgreSQLDataLoader"]
        BigQuery["BigQueryDataLoader"]
        S3["S3DataLoader"]
    end
    
    subgraph "External Data Sources"
        MySQLDB[(MySQL)]
        KustoDB[(Azure Data Explorer)]
        PostgresDB[(PostgreSQL)]
        BQDB[(BigQuery)]
        S3Storage[(Amazon S3)]
    end
    
    subgraph "DuckDB Layer"
        SessionDB[(Session DuckDB)]
        ParquetUtils["parquet_utils.py"]
    end
    
    DataSourceSidebar --> CatalogRoute
    CatalogTree --> CatalogRoute
    Preview --> FetchRoute
    
    ConnectorAPI --> Base
    Base -.->|inherits| MySQL
    Base -.->|inherits| Kusto
    Base -.->|inherits| Postgres
    Base -.->|inherits| BigQuery
    Base -.->|inherits| S3
    
    MySQL --> MySQLDB
    Kusto --> KustoDB
    Postgres --> PostgresDB
    BigQuery --> BQDB
    S3 --> S3Storage
    
    MySQL --> ParquetUtils
    Kusto --> ParquetUtils
    Postgres --> ParquetUtils
    BigQuery --> ParquetUtils
    S3 --> ParquetUtils
    
    ParquetUtils --> SessionDB
```

Sources: [py-src/data_formulator/data_connector.py:11-20](), [src/views/DataSourceSidebar.tsx:70-85](), [py-src/data_formulator/data_loader/external_data_loader.py:54-62]()

## Base ExternalDataLoader Interface

The `ExternalDataLoader` abstract base class defines the common interface that all data loaders must implement. This ensures consistency across different data source types and enables the system to interact with any data source through the same API.

### Required and Core Methods

| Method | Purpose | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `list_params()` | Define connection parameters | `list[dict]` | Returns metadata for connection fields (name, type, sensitive, etc.) [py-src/data_formulator/data_loader/mysql_data_loader.py:28-37](). |
| `auth_paths()` | Define auth options | `list[dict]` | Returns available auth methods (e.g., credentials, ambient, SSO) [py-src/data_formulator/data_loader/mssql_data_loader.py:94-135](). |
| `fetch_data_as_arrow()` | Primary data fetch | `pa.Table` | Fetches data from source and returns a PyArrow table [py-src/data_formulator/data_loader/postgresql_data_loader.py:192-225](). |
| `list_tables()` | Enumerate catalog | `list[dict]` | Returns flat list of tables with metadata for simple sources [py-src/data_formulator/data_loader/bigquery_data_loader.py:80-157](). |
| `list_catalog_nodes()` | Hierarchical catalog | `list[CatalogNode]` | Returns nodes for multi-level sources (e.g., DB -> Schema -> Table) [py-src/data_formulator/data_loader/postgresql_data_loader.py:236-278](). |
| `probe()` | Summarize data | `dict` | Computes SPJQ (Select-Project-Join-Query) summaries for the catalog [py-src/data_formulator/data_loader/external_data_loader.py:265-276](). |

### Catalog Hierarchy

Loaders for complex systems define their structure via `catalog_hierarchy()`:
*   **MySQL/PostgreSQL**: `database` -> `schema` -> `table` [py-src/data_formulator/data_loader/postgresql_data_loader.py:227-234]().
*   **Superset**: `dashboard` -> `dataset` [py-src/data_formulator/data_loader/superset_data_loader.py:126-130]().

Sources: [py-src/data_formulator/data_loader/external_data_loader.py:36-52](), [py-src/data_formulator/data_loader/external_data_loader.py:229-263]()

## Available Data Loaders

Data Formulator includes multiple implementations for common data sources, registered in the backend and discovered by the frontend.

### Relational Databases (SQL)

*   **MySQL**: Uses `pymysql` and implements `ST_AsText` for geometry types during fetch [py-src/data_formulator/data_loader/mysql_data_loader.py:107-112]().
*   **PostgreSQL**: Uses `psycopg2`. Handles PostGIS types and cross-database references [py-src/data_formulator/data_loader/postgresql_data_loader.py:100-103]().
*   **SQL Server (MSSQL)**: Uses `mssql-python` for direct connectivity. Supports Microsoft Entra ID (Azure AD) ambient auth [py-src/data_formulator/data_loader/mssql_data_loader.py:98-118]().
*   **BigQuery**: Uses `google-cloud-bigquery`. Supports service account files and Application Default Credentials (ADC) [py-src/data_formulator/data_loader/bigquery_data_loader.py:30-49]().
*   **Athena**: Executes SQL on AWS Athena and reads results from S3 via PyArrow [py-src/data_formulator/data_loader/athena_data_loader.py:52-61]().

### Cloud Storage & Analytics

*   **Amazon S3**: Loads Parquet, CSV, and JSON using `pyarrow.fs.S3FileSystem` [py-src/data_formulator/data_loader/s3_data_loader.py:73-81]().
*   **Azure Blob Storage**: Loads files via `pyarrow.fs.AzureFileSystem`. Supports SAS tokens and Managed Identity [py-src/data_formulator/data_loader/azure_blob_data_loader.py:94-111]().
*   **Kusto (ADX)**: Supports KQL queries and delegated Microsoft sign-in for token exchange [py-src/data_formulator/data_loader/kusto_data_loader.py:130-140]().
*   **Apache Superset**: Treats dashboards as namespaces and datasets as tables. Uses Superset's Chart Data API [py-src/data_formulator/data_loader/superset_data_loader.py:36-42]().

## Data Probing and SPJQ

To provide a rich preview in the `DataSourceSidebar` without loading full datasets, loaders implement "probes".

### SPJQ (Select, Project, Join, Query) Probes

The `probe()` method allows the frontend to request specific summaries of external data [py-src/data_formulator/data_loader/external_data_loader.py:265-276]().
1.  **Selection**: Filtering rows.
2.  **Projection**: Selecting specific columns.
3.  **Aggregation**: Computing counts, mins, maxes.

Loaders often use `probe_utils.run_probe_on_duckdb` by fetching a small sample into a temporary DuckDB instance to compute these stats efficiently if the source doesn't support direct probing [py-src/data_formulator/data_loader/s3_data_loader.py:139-141]().

**Natural Language to Probe Flow**

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["'Show me the average price per category'"]
    end
    
    subgraph "Code Entity Space"
        AnalystAgent["AnalystAgent<br/>skills/data-loading"]
        ProbeQuery["Probe Query Object<br/>{column, operator, value}"]
        ExternalLoader["ExternalDataLoader.probe()"]
        SQLGenerator["build_where_clause_inline()<br/>external_data_loader.py"]
    end
    
    UserQuery --> AnalystAgent
    AnalystAgent --> ProbeQuery
    ProbeQuery --> ExternalLoader
    ExternalLoader --> SQLGenerator
```

Sources: [py-src/data_formulator/data_loader/external_data_loader.py:197-227](), [py-src/data_formulator/data_loader/probe_utils.py:1-20]()

## Frontend Integration

The `DataSourceSidebar` serves as the primary entry point for external data.

### Catalog Browsing

The `VirtualizedCatalogTree` renders the hierarchy provided by the loader. It supports:
*   **Search/Filtering**: Filtering nodes by name or description [py-src/data_formulator/data_connector.py:153-172]().
*   **Lazy Loading**: Fetching children nodes only when a namespace is expanded.
*   **Large Table Detection**: Tables exceeding `RECOMMENDED_MAX_IMPORT_ROWS` (1M) or `RECOMMENDED_MAX_IMPORT_BYTES` (512MB) trigger a warning to use the conversational loader instead of a direct import [src/views/DataSourceSidebar.tsx:106-126]().

### Data Import Flow

1.  **Selection**: User drags a table node or clicks "Import".
2.  **Options**: User can select specific columns and apply filters (handled by `apply_import_projection`) [py-src/data_formulator/data_loader/external_data_loader.py:14-27]().
3.  **Fetch**: Backend calls `fetch_data_as_arrow()`.
4.  **Ingestion**: The resulting PyArrow table is saved as a Parquet file in the workspace and registered in the session DuckDB [py-src/data_formulator/data_connector.py:343-365]().

**Table Ingestion Sequence**

```mermaid
sequenceDiagram
    participant UI as DataSourceSidebar.tsx
    participant API as DataConnector.py
    participant LDR as ExternalDataLoader
    participant DDB as DuckDB / Workspace
    
    UI->>API: POST /fetch-data (table_ref, options)
    API->>LDR: fetch_data_as_arrow(source_table, options)
    LDR-->>API: pyarrow.Table
    API->>API: normalize_dtype_to_app_type()
    API->>DDB: Save to Parquet & ATTACH
    DDB-->>UI: Success (TableMetadata)
```

Sources: [src/views/DataSourceSidebar.tsx:70-85](), [py-src/data_formulator/data_connector.py:343-365](), [py-src/data_formulator/data_loader/external_data_loader.py:11-12]()

## Plugin Architecture

Developers can add custom loaders by placing Python files in the `DF_PLUGIN_DIR`.

### Implementing a New Loader

To add a new source:
1.  **Inherit**: Create a class inheriting from `ExternalDataLoader` [py-src/data_formulator/data_loader/external_data_loader.py:54]().
2.  **Params**: Define `list_params()` for the UI connection form.
3.  **Auth**: Implement `auth_paths()` to specify how the user authenticates (e.g., credentials, tokens).
4.  **Fetch**: Implement `fetch_data_as_arrow()` using the source's Python SDK to return a `pyarrow.Table`.
5.  **Catalog**: Implement `list_catalog_nodes()` for hierarchical browsing.

The `DataConnector.from_loader()` helper then wraps this class to create the necessary Flask routes automatically [py-src/data_formulator/data_connector.py:13-20]().

Sources: [py-src/data_formulator/data_connector.py:4-20](), [py-src/data_formulator/data_loader/external_data_loader.py:54-62]()

---

# Page: DuckDB Integration and Workspace Storage

# DuckDB Integration and Workspace Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-src/data_formulator/agents/agent_utils_sql.py](py-src/data_formulator/agents/agent_utils_sql.py)
- [py-src/data_formulator/datalake/__init__.py](py-src/data_formulator/datalake/__init__.py)
- [py-src/data_formulator/datalake/azure_blob_workspace.py](py-src/data_formulator/datalake/azure_blob_workspace.py)
- [py-src/data_formulator/datalake/azure_blob_workspace_manager.py](py-src/data_formulator/datalake/azure_blob_workspace_manager.py)
- [py-src/data_formulator/datalake/catalog_cache.py](py-src/data_formulator/datalake/catalog_cache.py)
- [py-src/data_formulator/datalake/file_manager.py](py-src/data_formulator/datalake/file_manager.py)
- [py-src/data_formulator/datalake/parquet_utils.py](py-src/data_formulator/datalake/parquet_utils.py)
- [py-src/data_formulator/datalake/table_names.py](py-src/data_formulator/datalake/table_names.py)
- [py-src/data_formulator/datalake/workspace.py](py-src/data_formulator/datalake/workspace.py)
- [py-src/data_formulator/datalake/workspace_manager.py](py-src/data_formulator/datalake/workspace_manager.py)
- [py-src/data_formulator/routes/sessions.py](py-src/data_formulator/routes/sessions.py)
- [src/app/workspaceService.ts](src/app/workspaceService.ts)
- [src/views/dataLoadingSuggestions.ts](src/views/dataLoadingSuggestions.ts)
- [tests/backend/data/test_catalog_cache.py](tests/backend/data/test_catalog_cache.py)
- [tests/backend/data/test_workspace_manager.py](tests/backend/data/test_workspace_manager.py)
- [tests/backend/routes/test_session_export_import.py](tests/backend/routes/test_session_export_import.py)

</details>



## Purpose and Scope

This document explains the backend storage architecture of Data Formulator, focusing on how **DuckDB** is used for session-based data storage and SQL query execution, and how the **Workspace** system manages persistent user data. Data Formulator supports three backend modes: **local** (filesystem-based), **azure_blob** (cloud-based), and **ephemeral** (short-lived sessions).

For information about connecting to external data sources, see [External Data Loaders](5.2). For details on the frontend database management UI, see [Database Table Manager](5.1).

---

## Architecture Overview

Data Formulator uses a tiered storage approach. DuckDB serves as the active query engine, while the Workspace system manages the physical persistence of data files (Parquet, CSV, etc.) and session state.

### System Role and Data Flow

```mermaid
graph TB
    subgraph "Frontend (React/Redux)"
        UI["Workspace UI"]
        Store["Redux Store<br/>(session_state.json)"]
    end
    
    subgraph "Backend Manager"
        WM["WorkspaceManager<br/>(Local / AzureBlob)"]
        WS["Workspace Instance"]
    end

    subgraph "Storage Layer"
        DuckDB["DuckDB Engine<br/>(SQL Execution)"]
        FS["Filesystem / Blob Storage<br/>(workspace.yaml, .parquet)"]
    end

    UI -->|"/api/sessions/save"| WM
    WM -->|Manages| WS
    WS -->|Persists State| Store
    WS -->|Reads/Writes| FS
    DuckDB -->|Reads| FS
```

Sources: [py-src/data_formulator/datalake/workspace.py:179-188](), [py-src/data_formulator/datalake/workspace_manager.py:49-60](), [src/app/workspaceService.ts:1-9]()

---

## Workspace Structure

Each user session is contained within a workspace. A workspace is a directory (or blob prefix) containing metadata, data files, and session state.

### Directory Layout
- `workspace.yaml`: Metadata tracking all data sources and table schemas. [py-src/data_formulator/datalake/workspace_metadata.py:45-45]()
- `session_state.json`: Auto-persisted frontend Redux state (stripped of sensitive fields). [py-src/data_formulator/datalake/workspace_manager.py:29-30]()
- `workspace_meta.json`: Lightweight metadata (ID, display name, timestamps) for fast listing. [py-src/data_formulator/datalake/workspace_manager.py:30-30]()
- `data/`: Subdirectory containing `.parquet` files for ingested data and original source files (CSV, Excel). [py-src/data_formulator/datalake/workspace_manager.py:59-59]()
- `catalog_cache/`: Cached search results for external data loaders. [py-src/data_formulator/datalake/catalog_cache.py:37-37]()

Sources: [py-src/data_formulator/datalake/workspace_manager.py:5-14](), [py-src/data_formulator/datalake/workspace.py:183-188]()

---

## Workspace Management

The system distinguishes between managing the *collection* of workspaces and managing an *individual* workspace.

### WorkspaceManager vs. Workspace

| Entity | Responsibility | Key Functions |
| :--- | :--- | :--- |
| `WorkspaceManager` | Lifecycle of multiple workspaces for a user (Create, List, Delete, Rename). | `list_workspaces()`, `create_workspace()`, `save_session_state()` |
| `Workspace` | Operations within a single workspace (Table metadata, file I/O, Parquet management). | `add_table_metadata()`, `write_parquet()`, `list_tables()` |

Sources: [py-src/data_formulator/datalake/workspace_manager.py:49-60](), [py-src/data_formulator/datalake/workspace.py:179-188]()

### Backend Modes

1.  **Local**: Workspaces are stored in `~/.data_formulator/workspaces/`. [py-src/data_formulator/datalake/workspace.py:72-76]()
2.  **Azure Blob**: Every file lives as a blob under a specific container prefix. It uses a local scratch directory for sandboxed code execution. [py-src/data_formulator/datalake/azure_blob_workspace.py:7-20]()
3.  **Ephemeral**: Workspaces are short-lived and managed with a TTL. The frontend uses `workspaceDB` (IndexedDB) for client-side recovery. [src/app/workspaceService.ts:29-32]()

Sources: [py-src/data_formulator/datalake/workspace.py:54-62](), [py-src/data_formulator/datalake/azure_blob_workspace.py:87-99](), [src/app/workspaceService.ts:128-146]()

---

## DuckDB Integration

DuckDB is the primary engine for session-based SQL execution. It allows Data Formulator to handle large datasets by keeping them in Parquet files and querying them on-demand.

### Parquet Utilities and Hashing

Data Formulator uses Parquet as the intermediate storage format for its performance and schema preservation.

- **Sanitization**: Table names are sanitized to be SQL-safe (lowercase, alphanumeric). [py-src/data_formulator/datalake/parquet_utils.py:70-76]()
- **Content Hashing**: Tables are hashed using a sampling strategy (first, middle, and last rows) to detect changes without reading the entire file. [py-src/data_formulator/datalake/parquet_utils.py:175-200]()
- **Type Mapping**: Arrow/Pandas dtypes are mapped to standardized "App Types" (e.g., `integer`, `datetime`, `string`). [py-src/data_formulator/datalake/parquet_utils.py:134-159]()

Sources: [py-src/data_formulator/datalake/parquet_utils.py:1-10](), [py-src/data_formulator/datalake/table_names.py:1-10]()

### Workspace and DuckDB Interaction

```mermaid
graph LR
    subgraph "Workspace Instance"
        Meta["workspace.yaml"]
        Files["data/*.parquet"]
    end

    subgraph "DuckDB Engine"
        Query["SQL Execution"]
        View["Virtual Tables"]
    end

    Files -->|REGISTER| View
    Query -->|SELECT| View
    View -->|Materialize| Files
    Meta -->|Schema Info| Query
```

Sources: [py-src/data_formulator/datalake/workspace.py:179-188](), [py-src/data_formulator/datalake/parquet_utils.py:161-169]()

---

## Session Persistence

The frontend state is auto-persisted to `session_state.json`. Before saving, the backend strips sensitive fields such as API keys and connection passwords.

### Sensitive Field Stripping
The following fields are never persisted to disk:
- `models`, `selectedModelId`, `testedModels`
- `dataLoaderConnectParams`
- `identity`
- `agentRules`, `serverConfig`

Sources: [py-src/data_formulator/datalake/workspace_manager.py:32-41](), [py-src/data_formulator/datalake/workspace_manager.py:44-47]()

### Recovery and Migration
When loading a workspace, the system performs state migrations to ensure compatibility with newer versions of the application. In ephemeral mode, the system hydrates previews for input tables to ensure the UI remains responsive.

Sources: [src/app/workspaceService.ts:100-123](), [src/app/workspaceService.ts:149-169]()

---

## Implementation Details

### Key Classes

- **`WorkspaceManager`**: Handles the filesystem layout and session state persistence. [py-src/data_formulator/datalake/workspace_manager.py:49]()
- **`Workspace`**: Manages table metadata and file-level operations. [py-src/data_formulator/datalake/workspace.py:179]()
- **`AzureBlobWorkspace`**: An extension of `Workspace` that redirects all I/O to Azure Blob Storage. [py-src/data_formulator/datalake/azure_blob_workspace.py:87]()
- **`CatalogSnapshot`**: A dataclass representing a point-in-time state of an external data source's metadata. [py-src/data_formulator/datalake/catalog_cache.py:41-54]()

### File Uploads
Uploaded files (CSV, Excel, etc.) are stored as-is in the workspace. The system detects text encoding (UTF-8, GBK, etc.) and normalizes it to ensure consistent reading by DuckDB.

Sources: [py-src/data_formulator/datalake/file_manager.py:5-9](), [py-src/data_formulator/datalake/file_manager.py:63-80]()

### Scratch Directory
Even in cloud-based modes (Azure Blob), the system maintains a local `scratch/` directory. This is used by AI agents for:
- Sandboxed Python code execution.
- Temporary storage for intermediate DataFrames.
- Cross-turn namespace serialization.

Sources: [py-src/data_formulator/datalake/workspace.py:117-120](), [py-src/data_formulator/datalake/azure_blob_workspace.py:152-163]()

---

# Page: Data Refresh and Live Data

# Data Refresh and Live Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/useDataRefresh.tsx](src/app/useDataRefresh.tsx)
- [src/views/RefreshDataDialog.tsx](src/views/RefreshDataDialog.tsx)

</details>



## Purpose and Scope

This document describes the data refresh and live data mechanisms in Data Formulator. It covers how the system enables automatic monitoring and refreshing of external data sources, how changes are detected using content hashing, and how refreshes propagate through derived tables. It also details the unified row limit architecture (`frontendRowLimit`, `MAX_IMPORT_ROWS`) that governs data volume across different deployment modes. For information about initially loading data from external sources, see [External Data Loaders (5.2)](/5.2). For information about how DuckDB manages table storage, see [DuckDB Integration (5.3)](/5.3).

---

## System Architecture

Data Formulator implements a refresh system that separates concerns between frontend timing controls and backend data refresh capabilities. The system supports both manual refresh via the `RefreshDataDialog` and automatic polling at configurable intervals managed by the `useDataRefresh` hook.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Frontend State Management"
        TableSource["DictTable.source<br/>{type, autoRefresh,<br/>refreshIntervalSeconds,<br/>canRefresh}"]
        RefreshHook["useDataRefresh<br/>Custom hook managing<br/>timers and polling"]
        RefreshDialog["RefreshDataDialog<br/>Manual data update UI"]
    end
    
    subgraph "Backend Metadata Storage"
        MetadataTable["_df_table_source_metadata<br/>DuckDB table storing<br/>connection info"]
        ContentHash["content_hash column<br/>MD5 of sampled rows"]
    end
    
    subgraph "Refresh Execution"
        RefreshRoute["/data-loader/refresh-table<br/>Re-imports from source"]
        DataLoader["DATA_LOADERS[type]<br/>Connector-specific refresh"]
        HashCompute["compute_table_content_hash<br/>Samples rows for hash"]
    end
    
    subgraph "Derived Table Updates"
        RefreshDerivedRoute["/refresh-derived-data<br/>Re-runs Python code"]
        RecursiveRefresh["refreshDerivedTables<br/>Recursive propagation"]
    end
    
    RefreshDialog -->|"Manual upload/paste"| TableSource
    TableSource -->|"Interval timer"| RefreshHook
    RefreshHook -->|"POST request"| RefreshRoute
    RefreshRoute -->|"Query metadata"| MetadataTable
    RefreshRoute -->|"Call refresh"| DataLoader
    DataLoader -->|"Re-import data"| RefreshRoute
    RefreshRoute -->|"Compute new hash"| HashCompute
    HashCompute -->|"Compare hashes"| ContentHash
    ContentHash -->|"If changed"| RecursiveRefresh
    RecursiveRefresh -->|"For each child"| RefreshDerivedRoute
    RefreshDerivedRoute -->|"Execute code"| RecursiveRefresh
```

**Sources:** [src/views/RefreshDataDialog.tsx:59-64](), [src/app/useDataRefresh.tsx:38-46](), [py-src/data_formulator/tables_routes.py:1040-1123](), [src/views/DataThread.tsx:126-288]()

---

## Content Hash-Based Change Detection

The system uses MD5 content hashing to detect whether table data has changed after a refresh, avoiding unnecessary resampling and derived table updates when data is unchanged.

### Hash Computation Strategy

The hash computation uses a sampling approach to handle large tables efficiently by combining schema metadata with specific row segments.

| Sample Component | Implementation | Purpose |
|:---|:---|:---|
| **Schema Metadata** | `count:N\|cols:c1,c2...` | Detect row count or schema changes |
| **First 50 rows** | `LIMIT 50` | Detect changes at start of dataset |
| **Last 50 rows** | `WHERE _rn > count - 50` | Detect appends at the end |
| **Middle 50 rows** | `WHERE (_rn - 50) % step = 0` | Detect changes in middle of dataset |

**Sources:** [py-src/data_formulator/tables_routes.py:791-848]()

### Implementation Details

The `compute_table_content_hash` function in `tables_routes.py` implements this strategy. When a table is refreshed via `/data-loader/refresh-table`:
1. The backend re-imports data from the source using the stored metadata [py-src/data_formulator/tables_routes.py:1040-1060]().
2. A new content hash is computed [py-src/data_formulator/tables_routes.py:1085-1088]().
3. If the new hash differs from the stored hash, `data_changed` is set to `true` [py-src/data_formulator/tables_routes.py:1091-1095]().
4. The frontend receives this flag and only updates its local state if the data actually changed [src/app/useDataRefresh.tsx:136-143]().

---

## Auto-Refresh and Manual Refresh

### useDataRefresh Hook
The `useDataRefresh` hook manages polling for tables with `autoRefresh` enabled. It uses a `Map` of `timeoutRefs` to track active timers for each table [src/app/useDataRefresh.tsx:42-45]().

- **Streaming Sources:** Fetches data directly from a URL and parses as JSON or CSV [src/app/useDataRefresh.tsx:60-105]().
- **Database Sources:** Calls the backend refresh endpoint and requests a fresh sample if `data_changed` is true [src/app/useDataRefresh.tsx:112-169]().
- **Compression:** The hook includes a `compressBlob` utility using the browser's `CompressionStream` API for efficient data handling [src/app/useDataRefresh.tsx:14-19]().

### RefreshDataDialog
For manual refreshes, the `RefreshDataDialog` allows users to update a table by pasting content, providing a URL, or uploading a file [src/views/RefreshDataDialog.tsx:67-72]().
- **Validation:** It performs strict column validation, ensuring the new data matches the existing schema (column count and names) [src/views/RefreshDataDialog.tsx:81-111]().
- **Large Content Handling:** Optimizes UI performance by truncating previews of large pasted content (threshold: 50,000 chars) [src/views/RefreshDataDialog.tsx:75-79]().

**Sources:** [src/app/useDataRefresh.tsx:38-50](), [src/views/RefreshDataDialog.tsx:59-134]()

---

## Row Limits and Architecture

Data Formulator enforces unified row limits to ensure performance across different deployment modes (Local vs. Cloud/Ephemeral).

### Unified Limit Architecture

| Limit Constant | Value | Purpose |
|:---|:---|:---|
| `MAX_IMPORT_ROWS` | 1,000,000 | Hard limit for data imported into DuckDB |
| `frontendRowLimit` | 10,000 - 50,000 | Limit for rows transferred to the React frontend |

### Deployment Modes
1. **Workspace Mode (Local):** Data is persisted in Parquet files. The `frontendRowLimit` is typically higher (e.g., 50,000) as latency is low [py-src/data_formulator/workspace.py:22-45]().
2. **Ephemeral Mode (Cloud):** Data exists only in memory or temporary storage. The `frontendRowLimit` is stricter (e.g., 10,000) to minimize network overhead [py-src/data_formulator/workspace.py:346-370]().

**Sources:** [py-src/data_formulator/tables_routes.py:916-935](), [src/app/useDataRefresh.tsx:146-153]()

---

## Refresh Propagation

When a source table is refreshed, the change must propagate to all child tables in the derivation graph.

```mermaid
graph LR
    Source["Source Table (Refreshed)"]
    Child1["Derived Table A"]
    Child2["Derived Table B"]
    GrandChild["Derived Table C"]

    Source --"Trigger"--> Child1
    Source --"Trigger"--> Child2
    Child1 --"Trigger"--> GrandChild
    
    subgraph "Propagation Logic"
        Check["findDependentTables"]
        Exec["POST /refresh-derived-data"]
        Update["updateTableRows"]
    end
```

### Propagation Flow
1. **Find Dependents:** The system identifies all tables where `derive.source` contains the refreshed table ID [src/views/DataThread.tsx:812-815]().
2. **Re-execute Transformation:** For each dependent, it gathers parent data and calls the backend `/refresh-derived-data` endpoint to re-run the Python transformation code [src/views/DataThread.tsx:830-850]().
3. **Recursive Cascade:** Once a child is updated, the process repeats for its own children until the entire branch is consistent [src/views/DataThread.tsx:868-870]().

**Sources:** [src/views/DataThread.tsx:809-872](), [py-src/data_formulator/agent_routes.py:714-793]()

---

## Backend Metadata and Security

The `_df_table_source_metadata` table in DuckDB acts as the source of truth for refresh operations.

### Metadata Schema and Management
- **Persistence:** Metadata includes `data_loader_type`, `data_loader_params`, and `content_hash` [py-src/data_formulator/tables_routes.py:764-789]().
- **Security:** The `save_table_metadata` function explicitly strips sensitive keys like `password`, `api_key`, or `secret` before saving to disk [py-src/data_formulator/tables_routes.py:858-862]().
- **Refresh Route:** The `/data-loader/refresh-table` endpoint uses this metadata to re-instantiate the correct `ExternalDataLoader` and pull fresh data [py-src/data_formulator/tables_routes.py:1040-1070]().

**Sources:** [py-src/data_formulator/tables_routes.py:764-789](), [py-src/data_formulator/tables_routes.py:850-871](), [py-src/data_formulator/tables_routes.py:1040-1123]()

---

# Page: Catalog Metadata and Knowledge System

# Catalog Metadata and Knowledge System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-src/data_formulator/datalake/catalog_cache.py](py-src/data_formulator/datalake/catalog_cache.py)
- [py-src/data_formulator/knowledge/store.py](py-src/data_formulator/knowledge/store.py)
- [py-src/data_formulator/routes/knowledge.py](py-src/data_formulator/routes/knowledge.py)
- [src/api/knowledgeApi.ts](src/api/knowledgeApi.ts)
- [src/views/KnowledgePanel.tsx](src/views/KnowledgePanel.tsx)
- [tests/backend/data/test_catalog_cache.py](tests/backend/data/test_catalog_cache.py)
- [tests/backend/knowledge/test_knowledge_store.py](tests/backend/knowledge/test_knowledge_store.py)
- [tests/backend/routes/test_knowledge_routes.py](tests/backend/routes/test_knowledge_routes.py)

</details>



The Catalog Metadata and Knowledge System provides the infrastructure for persisting data source insights and user-specific rules. It bridges the gap between raw database schemas and AI-assisted exploration by maintaining a searchable cache of external catalogs and a Markdown-based knowledge store for user preferences and reusable workflows.

## Catalog Metadata Sync System

Data Formulator uses a multi-tier caching strategy to allow AI agents to reason about external data sources without requiring expensive live connections for every prompt.

### Catalog Cache (`catalog_cache`)
The catalog cache persists results from `list_tables()` and schema introspection. It is stored as JSON files within the workspace directory: `<workspace_root>/catalog_cache/<source_id>.json` [py-src/data_formulator/datalake/catalog_cache.py:1-20]().

*   **Schema Versioning**: The system tracks a `CATALOG_CACHE_SCHEMA_VERSION` (currently 2) to handle migrations in metadata structure [py-src/data_formulator/datalake/catalog_cache.py:38]().
*   **Freshness Tracking**: The cache maintains independent timestamps for `listing_refreshed_at` and `metadata_refreshed_at`, allowing the system to distinguish between a simple list of table names and a full schema introspection [py-src/data_formulator/datalake/catalog_cache.py:41-54]().
*   **Atomic Writes**: To prevent corruption during concurrent access, the system uses a temporary file and `os.replace` for atomic updates [py-src/data_formulator/datalake/catalog_cache.py:116-134]().

### Metadata Merging and Seeding
The system supports different refresh modes to preserve enriched metadata:
*   **Listing Mode**: When a shallow listing is performed, it is merged with existing cached metadata using `_merge_catalog_listing` to ensure descriptions or column details are not lost [py-src/data_formulator/datalake/catalog_cache.py:136-164]().
*   **Seed if Missing**: Used by lightweight probes to populate the cache only if no rich snapshot exists [py-src/data_formulator/datalake/catalog_cache.py:178-180]().

### Catalog Metadata Data Flow
The following diagram illustrates how metadata moves from external sources into the cache and eventually into the AI prompt.

**Metadata Synchronization Flow**
```mermaid
graph TD
    subgraph "External Data Space"
        EDS["External Data Source"]
    end

    subgraph "Backend (Python)"
        CM["catalog_cache.py"]
        CS["CatalogSnapshot"]
        DL["ExternalDataLoader"]
        DBM["DBManager"]
    end

    subgraph "Storage"
        JSON["<source_id>.json"]
    end

    EDS -- "list_tables() / get_metadata()" --> DL
    DL --> DBM
    DBM -- "save_catalog(mode='replace')" --> CM
    CM -- "Atomic Write" --> JSON
    JSON -- "load_catalog_snapshot()" --> CM
    CM --> CS
    CS -- "Injected into Prompt" --> Agent["Analyst Agent"]
```
Sources: [py-src/data_formulator/datalake/catalog_cache.py:41-54](), [py-src/data_formulator/datalake/catalog_cache.py:167-175](), [py-src/data_formulator/datalake/catalog_cache.py:116-124]()

## Knowledge System

The Knowledge System allows users to persist "Rules" (manual constraints) and "Workflows" (distilled agent experiences).

### KnowledgeStore
The `KnowledgeStore` class manages Markdown files with YAML front matter located in the user's home directory under `knowledge/rules/` and `knowledge/workflows/` [py-src/data_formulator/knowledge/store.py:4-16]().

*   **Directory Constraints**: 
    *   `rules`: Flat directory structure [py-src/data_formulator/knowledge/store.py:44]().
    *   `workflows`: Supports one level of sub-directories (e.g., `category/file.md`) [py-src/data_formulator/knowledge/store.py:45]().
*   **Path Safety**: All I/O operations are wrapped in `ConfinedDir` to prevent directory traversal attacks [py-src/data_formulator/knowledge/store.py:10]().
*   **Search Engine**: Implements a keyword-based search with a scoring algorithm that handles CJK (Chinese, Japanese, Korean) and ASCII character mixing [py-src/data_formulator/knowledge/store.py:91-125]().

### Data Source Memory
A special file, `data-memory.md`, acts as a durable scratchpad for the user's data environment. It records relationships, terminology, and known corrections that are injected into agent prompts to provide context about specific data sources [py-src/data_formulator/knowledge/store.py:32-41]().

### Workflow Distillation
Workflows are produced via the `distill_workflow` endpoint [py-src/data_formulator/routes/knowledge.py:199-213](). This process takes a session's history—including table derivations and user instructions—and uses an LLM to summarize it into a reusable Markdown workflow [src/api/knowledgeApi.ts:172-191]().

## KnowledgePanel UI

The `KnowledgePanel` component provides the interface for managing these assets.

*   **Management**: Supports CRUD operations (Create, Read, Update, Delete) for rules and workflows [src/views/KnowledgePanel.tsx:175-210]().
*   **Search**: Real-time filtering of knowledge items via the `searchKnowledge` API [src/views/KnowledgePanel.tsx:150-162]().
*   **Memory Editor**: A dedicated interface for editing the `data-memory.md` file, including a "lock" mechanism to prevent accidental edits [src/views/KnowledgePanel.tsx:190-205]().

**Knowledge System Architecture**
```mermaid
graph LR
    subgraph "Frontend (React)"
        KP["KnowledgePanel.tsx"]
        KA["knowledgeApi.ts"]
    end

    subgraph "Backend (Flask)"
        KR["routes/knowledge.py"]
        KS["knowledge/store.py"]
    end

    subgraph "Filesystem"
        MD["Markdown + YAML FM"]
        DM["data-memory.md"]
    end

    KP -- "API Calls" --> KA
    KA -- "POST /api/knowledge/*" --> KR
    KR -- "get_store()" --> KS
    KS -- "ConfinedDir I/O" --> MD
    KS -- "read/rewrite" --> DM
```
Sources: [src/views/KnowledgePanel.tsx:41-53](), [py-src/data_formulator/routes/knowledge.py:26-32](), [py-src/data_formulator/knowledge/store.py:4-16]()

## Agent Knowledge Injection

Knowledge is injected into the Analyst Agent's prompts in two ways:

1.  **Always-Apply Rules**: Rules marked with `always_apply: true` in their front matter are automatically included in the system prompt for every request [src/api/knowledgeApi.ts:26-27](), [py-src/data_formulator/knowledge/store.py:183]().
2.  **Contextual Retrieval**: During tool execution or prompt assembly, the agent can search the `KnowledgeStore` for relevant workflows or rules based on the current user query [py-src/data_formulator/knowledge/store.py:252-260]().

### Knowledge API Reference

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/knowledge/list` | `POST` | Lists items in a category (`rules` or `workflows`) [py-src/data_formulator/routes/knowledge.py:94-107]() |
| `/api/knowledge/read` | `POST` | Reads content and metadata of a specific file [py-src/data_formulator/routes/knowledge.py:113-127]() |
| `/api/knowledge/write` | `POST` | Saves or updates a knowledge item [py-src/data_formulator/routes/knowledge.py:133-148]() |
| `/api/knowledge/search` | `POST` | Searches across knowledge categories [py-src/data_formulator/routes/knowledge.py:174-192]() |
| `/api/knowledge/memory/read` | `POST` | Retrieves the data source memory content [py-src/data_formulator/routes/knowledge.py:57-60]() |

Sources: [py-src/data_formulator/routes/knowledge.py:26-213](), [src/api/knowledgeApi.ts:56-191]()

---

# Page: AI and Model System

# AI and Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dev-guides/14-model-capability-runtime-degradation.md](docs/dev-guides/14-model-capability-runtime-degradation.md)
- [py-src/data_formulator/agents/agent_code_explanation.py](py-src/data_formulator/agents/agent_code_explanation.py)
- [py-src/data_formulator/agents/client_utils.py](py-src/data_formulator/agents/client_utils.py)
- [py-src/data_formulator/app.py](py-src/data_formulator/app.py)
- [src/views/ModelSelectionDialog.tsx](src/views/ModelSelectionDialog.tsx)
- [tests/backend/agents/test_client_utils.py](tests/backend/agents/test_client_utils.py)

</details>



This document describes the AI and model infrastructure that powers Data Formulator's natural language data transformation capabilities. It covers the LLM client abstraction layer, model configuration, the unified agent architecture, and the utilities for prompt engineering and response parsing.

For information about specific agent implementations, see [Unified Analyst Agent](#6.2). For details on the data transformation execution pipeline, see [Data Transformation Pipeline](#6.3). For configuring LiteLLM provider settings, see [LiteLLM Integration](#6.4).

## Overview

The AI system consists of three layers:

1.  **Model Configuration Layer** - User-facing interface for adding, testing, and selecting LLM models from multiple providers.
2.  **Client Abstraction Layer** - Unified interface via LiteLLM that routes requests to appropriate providers and manages runtime degradation.
3.  **Agent Layer** - Specialized agents (primarily the `AnalystAgent`) that construct prompts, call LLMs, and execute tools.

## Model Configuration System

### Model Configuration Structure

Each model in Data Formulator is represented by a `ModelConfig` object stored in Redux state. The system distinguishes between `globalModels` (pre-configured by the administrator) and user-defined `models`.

| Property | Type | Description |
| :--- | :--- | :--- |
| `id` | string | Unique identifier for the model configuration. |
| `endpoint` | string | Provider name: `openai`, `azure`, `anthropic`, `gemini`, `ollama`. |
| `model` | string | Model identifier (e.g., `gpt-4o`, `claude-3.5-sonnet`). |
| `auth_mode` | string | Authentication strategy, e.g., `api_key` or `azure_identity`. |
| `api_key` | string | API key (masked as `******` in UI if already configured). |

**Sources:** [src/views/ModelSelectionDialog.tsx:8-13](), [src/views/ModelSelectionDialog.tsx:79-100]()

### Model Selection and Testing

The `ModelSelectionDialog` component provides the interface for managing models. Users can test configurations via the `/api/models/test` endpoint, which performs a live completion check.

```mermaid
graph TB
    subgraph "ModelSelectionDialog Component"
        ModelTable["Model Table View"]
        TestBtn["Test Button"]
        Status["Status Indicator"]
    end
    
    subgraph "Redux State (dfSlice)"
        GlobalModels["globalModels"]
        UserModels["models"]
        SelectedModel["selectedModelId"]
        TestedModels["testedModels"]
    end
    
    subgraph "Backend Routes"
        TestRoute["/api/models/test"]
        AzureStatus["/api/local/azure-status"]
    end
    
    ModelTable --> GlobalModels
    ModelTable --> UserModels
    TestBtn --> |"POST"| TestRoute
    TestRoute --> |"Update"| TestedModels
    Status --> TestedModels
```

**Sources:** [src/views/ModelSelectionDialog.tsx:93-172](), [py-src/data_formulator/app.py:103-121]()

## Client and Runtime Degradation

Data Formulator uses a unified `Client` class to interface with LiteLLM. This layer handles provider-specific model prefixing (e.g., adding `ollama/` or `anthropic/`) and normalizes API base URLs.

### Capability Degradation Strategy

The system adopts a "no pre-check" strategy. Instead of checking model capabilities (vision, reasoning) upfront, it attempts the call and handles failures gracefully:
*   **`drop_params=True`**: LiteLLM automatically ignores unsupported parameters like `reasoning_effort` for older models.
*   **Image Degradation**: If a model fails to deserialize images, the client catches the error, strips image blocks from the message, and retries with text only.
*   **Reasoning Tiers**: Agents use `reasoning_effort_for()` to request specific intensity (e.g., `low`, `minimal`), which is mapped to provider-specific settings (like Claude's `thinking` budget).

**Sources:** [py-src/data_formulator/agents/client_utils.py:26-55](), [docs/dev-guides/14-model-capability-runtime-degradation.md:3-48]()

## Unified Agent Architecture

Data Formulator has transitioned to a unified `AnalystAgent` architecture. This agent serves as the central brain, coordinating between visualization, data transformation, and reporting through a tool-calling loop.

### Core Agent Utilities

Agents rely on several utility functions for processing data and LLM responses:
*   **`generate_data_summary`**: Creates a Markdown representation of tables, including schema and sample values, to provide context to the LLM.
*   **`_salvage_tool_calls_from_content`**: A recovery mechanism for weaker models that emit JSON actions in the text content rather than using native tool-calling features.
*   **`inject_language_instruction`**: Injects i18n instructions into system prompts based on the user's selected UI language.

**Sources:** [py-src/data_formulator/agents/client_utils.py:170-200](), [py-src/data_formulator/agents/agent_code_explanation.py:160-176]()

### Specialist Agents

While the `AnalystAgent` handles the main loop, specialized agents perform focused tasks:

| Agent | File | Purpose |
| :--- | :--- | :--- |
| `CodeExplanationAgent` | `agent_code_explanation.py` | Generates LaTeX formulas and natural language summaries for derived fields. |
| `DataCleanAgent` | `agent_data_clean.py` | Handles data extraction from images and unstructured text. |

```mermaid
graph LR
    subgraph "AnalystAgent (Brain)"
        Loop["Tool Calling Loop"]
    end
    
    subgraph "Specialized Agents"
        Explainer["CodeExplanationAgent"]
        Cleaner["DataCleanAgent"]
    end
    
    subgraph "Execution Skills"
        Python["execute_python_script"]
        Vis["visualize"]
        Report["report"]
    end
    
    Loop --> Python
    Loop --> Vis
    Loop --> Report
    Explainer -.-> |"Explains Output"| Python
```

**Sources:** [py-src/data_formulator/agents/agent_code_explanation.py:151-180](), [docs/dev-guides/14-model-capability-runtime-degradation.md:52-68]()

## Detailed Sub-Pages

*   **[Model Configuration and Selection](#6.1)**: Details on provider setup, Azure Identity, and the testing interface.
*   **[Unified Analyst Agent](#6.2)**: Architecture of the tool-calling loop, skills, and the sandbox session.
*   **[Data Transformation Pipeline](#6.3)**: How code is generated, repaired, and executed against DuckDB.
*   **[LiteLLM Integration](#6.4)**: Unified interface details, salvage operations, and i18n prompt injection.

---

# Page: Model Configuration and Selection

# Model Configuration and Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dev-guides/14-model-capability-runtime-degradation.md](docs/dev-guides/14-model-capability-runtime-degradation.md)
- [py-src/data_formulator/agents/agent_code_explanation.py](py-src/data_formulator/agents/agent_code_explanation.py)
- [py-src/data_formulator/agents/agent_language.py](py-src/data_formulator/agents/agent_language.py)
- [py-src/data_formulator/agents/agent_sort_data.py](py-src/data_formulator/agents/agent_sort_data.py)
- [py-src/data_formulator/agents/client_utils.py](py-src/data_formulator/agents/client_utils.py)
- [py-src/data_formulator/app.py](py-src/data_formulator/app.py)
- [src/views/ModelSelectionDialog.tsx](src/views/ModelSelectionDialog.tsx)
- [tests/backend/agents/test_agent_language.py](tests/backend/agents/test_agent_language.py)
- [tests/backend/agents/test_client_utils.py](tests/backend/agents/test_client_utils.py)
- [tests/backend/agents/test_semantic_types.py](tests/backend/agents/test_semantic_types.py)
- [tests/backend/agents/test_sort_data_agent.py](tests/backend/agents/test_sort_data_agent.py)

</details>



The Model Configuration and Selection system provides the interface for configuring, testing, and assigning AI models to specific task types within Data Formulator. This system manages connections to external LLM providers including OpenAI, Azure OpenAI, Anthropic, Gemini, and Ollama through the `ModelSelectionDialog` component and backend `Client` utility class. It features a slot-based architecture, reasoning effort tiers, and a runtime degradation strategy for vision and reasoning capabilities.

## System Overview

The Model Configuration system consists of frontend React components that interface with backend Flask routes to configure and test LLM connections. The `ModelSelectionButton` and `ModelSelectionDialog` components handle the user interface, while the `Client` class in `py-src/data_formulator/agents/client_utils.py` abstracts provider differences using LiteLLM [py-src/data_formulator/agents/client_utils.py:2]().

The system distinguishes between **Global Models** (configured via environment variables or server settings) and **User-Defined Models** (added via the UI and stored in the session) [src/views/ModelSelectionDialog.tsx:97-98]().

## Core Concepts

### ModelConfig Interface
Each model configuration represents a connection to a specific LLM provider, defined by the `ModelConfig` interface in the Redux slice [src/app/dfSlice.ts]().

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique identifier for the model entry |
| `endpoint` | string | Provider name (openai, azure, anthropic, gemini, ollama) |
| `model` | string | Model name (e.g., "gpt-4o", "claude-3-5-sonnet") |
| `api_key` | string | Authentication key (masked in UI as `******`) |
| `api_base` | string | Custom base URL for API endpoint |
| `auth_mode` | string | Auth strategy (e.g., `api_key` or `azure_identity`) |

Sources: [src/views/ModelSelectionDialog.tsx:8-15](), [src/views/ModelSelectionDialog.tsx:79-80]()

### Reasoning Effort Parameter
Data Formulator uses a tiered `reasoning_effort` system to control model behavior for complex tasks. Tiers are defined in `py-src/data_formulator/agent_config.py` [docs/dev-guides/14-model-capability-runtime-degradation.md:36-40]():

- **`none` / `minimal`**: Used for single-round extraction, chart restyling, or simple filtering.
- **`low` / `medium` / `high`**: Used for heavy code generation (data transformation) and multi-step agent loops.

Sources: [docs/dev-guides/14-model-capability-runtime-degradation.md:43-71]()

## System Architecture

**Model Configuration and Selection Architecture**

```mermaid
graph TB
    subgraph "Frontend: src/views/"
        MSB["ModelSelectionButton"]
        MSD["ModelSelectionDialog"]
        LV["LogViewerDialog"]
    end

    subgraph "State: src/app/dfSlice.ts"
        Store["Redux Store"]
        Actions["dfActions.updateModelStatus"]
        Selectors["dfSelectors.getSelectedModel"]
    end

    subgraph "Backend: py-src/data_formulator/"
        Routes["agent_routes.py /api/agent/test-model"]
        Client["agents/client_utils.py: Client Class"]
        LiteLLM["LiteLLM Library"]
    end

    MSB --> MSD
    MSD -- "dispatch" --> Actions
    Actions --> Store
    MSD -- "POST" --> Routes
    Routes --> Client
    Client -- "drop_params=True" --> LiteLLM
    LiteLLM -- "API Call" --> Provider["LLM Provider (OpenAI/Azure/etc)"]
    
    MSD -- "View Logs" --> LV
```

Sources: [src/views/ModelSelectionDialog.tsx:7-14](), [py-src/data_formulator/agents/client_utils.py:2](), [docs/dev-guides/14-model-capability-runtime-degradation.md:10-11]()

## Runtime Degradation Strategy

Data Formulator follows a "fail-and-retry" strategy rather than pre-checking model capabilities. This is managed primarily in the `Client` class [docs/dev-guides/14-model-capability-runtime-degradation.md:5-8]().

1. **Parameter Dropping**: All calls use `drop_params=True` via LiteLLM. If a model (like Ollama) doesn't support `reasoning_effort`, the parameter is silently ignored instead of crashing [docs/dev-guides/14-model-capability-runtime-degradation.md:11-12]().
2. **Vision Degradation**: If a request containing images fails with a deserialization error, the `Client` catches it via `_is_image_deserialize_error()`, strips the image blocks, and retries the request as text-only [docs/dev-guides/14-model-capability-runtime-degradation.md:12-13](), [py-src/data_formulator/agents/client_utils.py:170-185]().
3. **Salvaging Tool Calls**: Weak models that emit JSON in the content block instead of using native tool calls are handled by `_salvage_tool_calls_from_content`, which extracts and reformats the JSON into a proper tool call [py-src/data_formulator/agents/client_utils.py:170-175]().

Sources: [docs/dev-guides/14-model-capability-runtime-degradation.md:1-33](), [py-src/data_formulator/agents/client_utils.py:170-185]()

## Configuration Workflow

**Model Testing and Selection Sequence**

```mermaid
sequenceDiagram
    participant UI as ModelSelectionDialog.tsx
    participant Store as dfSlice.ts
    participant API as agent_routes.py
    participant C as client_utils.py:Client
    participant ID as Azure Identity

    UI->>UI: User enters Endpoint/Model/Key
    UI->>API: POST /api/agent/test-model
    API->>C: Client.from_config(config)
    
    alt Azure Identity Mode
        C->>ID: AzureCliCredential()
    end
    
    C->>C: get_completion("hello")
    C-->>API: Success/Failure
    API-->>UI: Result + Diagnostics
    
    UI->>Store: dispatch(dfActions.updateModelStatus)
    UI->>Store: dispatch(dfActions.setSelectedModelId)
```

Sources: [src/views/ModelSelectionDialog.tsx:165-187](), [py-src/data_formulator/agents/client_utils.py:6-8](), [py-src/data_formulator/agent_routes.py:131-171]()

## Provider Specifics

### Azure Identity
In local mode, Data Formulator can use the Azure CLI for authentication [src/views/ModelSelectionDialog.tsx:143-147](). The frontend checks status via `/api/local/azure-status` [src/views/ModelSelectionDialog.tsx:155-159](). The backend `Client` uses `AzureCliCredential` to obtain tokens for the `https://cognitiveservices.azure.com/.default` scope [py-src/data_formulator/agents/client_utils.py:6-8]().

### Ollama and Local Models
For Ollama, the `Client` automatically normalizes the `api_base` by stripping trailing `/api` suffixes [tests/backend/agents/test_client_utils.py:68-72](). Because LiteLLM's Ollama streaming sometimes leaks tool calls as raw JSON, the `Client` implements `_synthesize_stream` to replay buffered responses as streams for consistent parsing [py-src/data_formulator/agents/client_utils.py:9-17]().

### Prompt Language Injection
The system injects language instructions into agent prompts based on the user's selected locale [py-src/data_formulator/agents/agent_language.py:71-76]().
- **Full Mode**: Detailed rules for text-heavy agents (e.g., `ReportGen`, `CodeExplanation`) [py-src/data_formulator/agents/agent_language.py:148-150]().
- **Compact Mode**: Minimal instructions for code-generation agents to avoid distracting the model [py-src/data_formulator/agents/agent_language.py:135-137]().

Sources: [py-src/data_formulator/agents/agent_language.py:1-26](), [py-src/data_formulator/agents/agent_code_explanation.py:171-174]()

## UI Components

- **ModelSelectionDialog**: The main configuration hub. It handles model testing, slot assignment, and credential entry [src/views/ModelSelectionDialog.tsx:22-25]().
- **LogViewerDialog**: Allows developers and users to inspect the raw JSON communication between Data Formulator and the LLM providers to diagnose failures [src/views/ModelSelectionDialog.tsx:64]() [src/views/LogViewerDialog.tsx]().
- **Remembered Endpoints**: The UI fetches previously used endpoints via `getUrls().MODEL_ENDPOINTS` to speed up configuration [src/views/ModelSelectionDialog.tsx:169-172]().

Sources: [src/views/ModelSelectionDialog.tsx:22-64](), [src/views/ModelSelectionDialog.tsx:169-172]()

---

# Page: Unified Analyst Agent

# Unified Analyst Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-src/data_formulator/agents/agent_data_load.py](py-src/data_formulator/agents/agent_data_load.py)
- [py-src/data_formulator/agents/agent_data_loading_chat.py](py-src/data_formulator/agents/agent_data_loading_chat.py)
- [py-src/data_formulator/agents/agent_utils.py](py-src/data_formulator/agents/agent_utils.py)
- [py-src/data_formulator/agents/context.py](py-src/data_formulator/agents/context.py)
- [py-src/data_formulator/analyst/agent.py](py-src/data_formulator/analyst/agent.py)
- [py-src/data_formulator/analyst/skills/core/SKILL.md](py-src/data_formulator/analyst/skills/core/SKILL.md)
- [py-src/data_formulator/analyst/skills/core/tools.json](py-src/data_formulator/analyst/skills/core/tools.json)
- [py-src/data_formulator/analyst/skills/data_loading/SKILL.md](py-src/data_formulator/analyst/skills/data_loading/SKILL.md)
- [py-src/data_formulator/analyst/skills/data_loading/skill.py](py-src/data_formulator/analyst/skills/data_loading/skill.py)
- [py-src/data_formulator/analyst/skills/data_loading/tools.json](py-src/data_formulator/analyst/skills/data_loading/tools.json)
- [py-src/data_formulator/routes/agents.py](py-src/data_formulator/routes/agents.py)
- [src/views/DataLoadingChat.tsx](src/views/DataLoadingChat.tsx)
- [tests/backend/agents/test_analyst_connector_skill.py](tests/backend/agents/test_analyst_connector_skill.py)
- [tests/backend/agents/test_data_loading_discovery_tools.py](tests/backend/agents/test_data_loading_discovery_tools.py)

</details>



The **AnalystAgent** is the central AI shell in Data Formulator that coordinates data exploration, visualization, and report generation. It replaces the legacy architecture of separate `DataAgent` and `ReportGenAgent` with a unified tool-calling loop and a modular **Skill** system [py-src/data_formulator/analyst/agent.py:4-11](). 

This agent follows a "one-action-per-turn" rule to ensure that every AI-generated artifact (like a chart or a report) is observed by the model before it decides its next step [py-src/data_formulator/analyst/agent.py:27-30]().

---

## Architecture and Turn Model

The AnalystAgent implements a standard tool-calling loop enhanced by a registry of skills. The loop distinguishes between **Inspection Tools** (internal data gathering) and **Committing Actions** (user-visible artifacts) [py-src/data_formulator/analyst/agent.py:13-31]().

### The Tool-Calling Loop

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message"]
        FinalAns["Plain Text Answer<br/>(End of Turn)"]
    end

    subgraph "Code Entity Space: AnalystAgent"
        AgentLoop["AnalystAgent.run() loop"]
        SkillReg["SkillRegistry"]
        ToolCall["LLM Tool Call"]
        
        subgraph "Inspection Tools (Private)"
            ExecPy["execute_python_script"]
            InspSrc["inspect_source_data"]
            LoadSk["load_skill"]
        end
        
        subgraph "Committing Actions (Public)"
            Vis["visualize"]
            Ask["ask_user"]
            Rep["write_report (Gated)"]
        end
    end

    UserMsg --> AgentLoop
    AgentLoop --> ToolCall
    ToolCall --> ExecPy & InspSrc & LoadSk
    ExecPy & InspSrc & LoadSk -->|Observation| AgentLoop
    
    AgentLoop --> Vis & Ask & Rep
    Vis & Ask & Rep -->|Action Event| FinalAns
```
**Sources:** [py-src/data_formulator/analyst/agent.py:13-31](), [py-src/data_formulator/analyst/skills/core/SKILL.md:53-64]()

### One-Action-Per-Turn Rule
To prevent the agent from making "blind" decisions, the shell enforces a strict cardinality guard: only **one committing action** is allowed per turn [py-src/data_formulator/analyst/agent.py:27-30](). If the LLM attempts to call multiple actions (e.g., `visualize` and `ask_user` simultaneously), the shell executes only the first one and provides the result back to the model for the next iteration [py-src/data_formulator/analyst/skills/core/SKILL.md:53-57]().

---

## Core Skills and Tools

The agent starts every session with the `core` skill auto-loaded [py-src/data_formulator/analyst/agent.py:75-76](). This skill provides the baseline capabilities for data inspection and visualization.

### Built-in Inspection Tools
These tools are used by the agent to gather information and are never shown to the user [py-src/data_formulator/analyst/skills/core/SKILL.md:24-40]().

| Tool Name | Implementation | Purpose |
|:---|:---|:---|
| `execute_python_script` | [py-src/data_formulator/analyst/skills/core/tools.json:5-22]() | Runs Python code (pandas, numpy) in a sandbox to compute stats or transform data. |
| `inspect_source_data` | [py-src/data_formulator/analyst/skills/core/tools.json:26-40]() | Retrieves schema, field stats, and sample rows for workspace tables. |
| `load_skill` | [py-src/data_formulator/analyst/skills/core/SKILL.md:35-36]() | Injects new skill instructions (e.g., `data-loading`) into the LLM context. |

### Always-Available Actions
| Action | Purpose |
|:---|:---|
| `visualize` | Commits a data transformation and renders a chart [py-src/data_formulator/analyst/skills/core/tools.json:44-90](). |
| `ask_user` | Pauses the run to ask the user for clarification or a choice [py-src/data_formulator/analyst/skills/core/tools.json:94-135](). |

**Sources:** [py-src/data_formulator/analyst/skills/core/SKILL.md:1-136](), [py-src/data_formulator/analyst/agent.py:70-76]()

---

## Gated Skills

Skills are modular packages containing a `SKILL.md` (instructions), `tools.json` (definitions), and a `skill.py` (handler logic) [py-src/data_formulator/analyst/skills/core/SKILL.md:1-14]().

### Data Loading Skill
Used when the user's request requires data not currently in the workspace [py-src/data_formulator/analyst/skills/data_loading/SKILL.md:7-11](). It provides tools for discovery and actions for connecting to external sources.

*   **Discovery Tools**: `list_data`, `find_data`, `describe_data`, `probe_data` [py-src/data_formulator/analyst/skills/data_loading/tools.json:5-112]().
*   **Actions**: `propose_data_operation` (materialize tables) and `propose_connection` (open connector form) [py-src/data_formulator/analyst/skills/data_loading/tools.json:141-190]().

### Report Generation Skill
Unlocks the `write_report` action, which allows the agent to synthesize findings into a Markdown document with embedded charts [py-src/data_formulator/analyst/agent.py:21-23]().

**Sources:** [py-src/data_formulator/analyst/skills/data_loading/SKILL.md:1-109](), [py-src/data_formulator/analyst/agent.py:7-23]()

---

## Sandbox and Namespace Persistence

To allow the agent to perform complex multi-step analysis, the system uses a **SandboxSession**.

### Python Execution Logic
While each individual `execute_python_script` call technically runs in a fresh process for safety, the `SandboxSession` manages a persistent workspace directory (usually `scratch/`) where DataFrames are auto-saved as Parquet files [py-src/data_formulator/agents/agent_data_loading_chat.py:43-44]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        Agent["AnalystAgent"]
        Sandbox["SandboxSession"]
        FS["Filesystem (scratch/)"]
    end

    subgraph "Execution Flow"
        Call1["execute_python_script (Step 1)"]
        Save["df.to_parquet('df_1.parquet')"]
        Call2["execute_python_script (Step 2)"]
        Load["pd.read_parquet('df_1.parquet')"]
    end

    Agent --> Call1
    Call1 --> Sandbox
    Sandbox --> Save
    Save --> FS
    FS --> Load
    Load --> Sandbox
    Sandbox --> Call2
    Call2 --> Agent
```
**Sources:** [py-src/data_formulator/agents/agent_data_loading_chat.py:37-53](), [py-src/data_formulator/analyst/skills/core/SKILL.md:26-32]()

---

## Implementation Details

### Streaming Argument Extraction
For streaming actions like `write_report`, the agent uses a `_StreamingArgExtractor` [py-src/data_formulator/analyst/agent.py:117-125](). This class incrementally decodes JSON fragments from the LLM's tool-call arguments, allowing the UI to render report text as it is being generated [py-src/data_formulator/analyst/agent.py:106-115]().

### Skill Rehydration
Because the AnalystAgent is stateless across HTTP requests, it uses a **Skill Loaded Banner** (`[SKILL LOADED: {name}]`) stamped into the conversation history [py-src/data_formulator/analyst/agent.py:77-83](). When a run resumes, the `_rehydrate_loaded_skills` function scans the dialog for these banners to determine which tools should be offered to the LLM [py-src/data_formulator/analyst/agent.py:77-84]().

**Sources:** [py-src/data_formulator/analyst/agent.py:77-165](), [py-src/data_formulator/routes/agents.py:37-41]()

---

# Page: Data Transformation Pipeline

# Data Transformation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [docker-compose.yml](docker-compose.yml)
- [py-src/data_formulator/agents/agent_data_load.py](py-src/data_formulator/agents/agent_data_load.py)
- [py-src/data_formulator/agents/agent_data_loading_chat.py](py-src/data_formulator/agents/agent_data_loading_chat.py)
- [py-src/data_formulator/agents/agent_utils.py](py-src/data_formulator/agents/agent_utils.py)
- [py-src/data_formulator/agents/context.py](py-src/data_formulator/agents/context.py)
- [py-src/data_formulator/routes/agents.py](py-src/data_formulator/routes/agents.py)
- [py-src/data_formulator/sandbox/docker_sandbox.py](py-src/data_formulator/sandbox/docker_sandbox.py)
- [py-src/data_formulator/sandbox/local_sandbox.py](py-src/data_formulator/sandbox/local_sandbox.py)
- [py-src/data_formulator/sandbox/not_a_sandbox.py](py-src/data_formulator/sandbox/not_a_sandbox.py)
- [py-src/data_formulator/security/sanitize.py](py-src/data_formulator/security/sanitize.py)
- [src/views/DataLoadingChat.tsx](src/views/DataLoadingChat.tsx)
- [src/views/SourceTableShelf.tsx](src/views/SourceTableShelf.tsx)
- [tests/backend/agents/test_data_loading_discovery_tools.py](tests/backend/agents/test_data_loading_discovery_tools.py)
- [tests/backend/security/test_global_model_security.py](tests/backend/security/test_global_model_security.py)

</details>



## Purpose and Scope

The **Data Transformation Pipeline** is the core mechanism in Data Formulator for converting natural language intents and visualization specifications into executable code. It orchestrates a multi-stage process involving code generation via the **Analyst Agent**, execution within secure sandboxes (**Local** or **Docker**), and automatic error repair. This pipeline ensures that every transformation is reproducible, traceable through a provenance graph, and safe to execute.

---

## Pipeline Architecture

The pipeline follows a request-response cycle between the React frontend and the Flask backend. It leverages specialized agents to handle different aspects of the transformation lifecycle, from initial formulation to human-readable explanations.

### High-Level Data Flow

```mermaid
graph TB
    subgraph "Frontend (React/Redux)"
        UserInput["User Input<br/>(NL Prompt / Encodings)"]
        dfSlice["dfSlice.ts<br/>(State Management)"]
        deriveNewData["deriveNewData()<br/>(Request Builder)"]
    end
    
    subgraph "Backend (Flask/Python)"
        AnalystRoute["/api/analyst-streaming"]
        AnalystAgent["AnalystAgent<br/>(Unified Agent)"]
        Sandbox["SandboxSession<br/>(Python/SQL Execution)"]
        CodeRepair["Error Repair Loop<br/>(Self-Correction)"]
    end
    
    subgraph "Knowledge & Metadata"
        Catalog["Catalog Cache<br/>(Schema/Samples)"]
        KnowledgeStore["KnowledgeStore<br/>(User Rules)"]
    end

    UserInput --> deriveNewData
    deriveNewData --> AnalystRoute
    AnalystRoute --> AnalystAgent
    AnalystAgent --> Catalog
    AnalystAgent --> KnowledgeStore
    AnalystAgent --> Sandbox
    Sandbox --> CodeRepair
    CodeRepair --> AnalystAgent
    AnalystAgent --> dfSlice
    dfSlice --> UserInput
```

**Sources:** [py-src/data_formulator/routes/agents.py:37-41](), [src/app/dfSlice.ts:1-100](), [py-src/data_formulator/analyst/agent.py:1-50]()

---

## Code Generation and Execution

### The Analyst Agent and Sandbox

The **Analyst Agent** is the primary driver of transformations. It uses tool-calling to interact with data. When a user requests a transformation, the agent generates Python or SQL code and executes it via the `execute_python_script` skill [py-src/data_formulator/analyst/agent.py:37-40]().

#### Sandbox Execution Modes
Data Formulator supports two primary sandbox environments for executing generated Python code:

1.  **Local Sandbox**: Uses a persistent "warm" subprocess [py-src/data_formulator/sandbox/local_sandbox.py:4-8](). It employs Python `addaudithook` to block dangerous operations such as network access, arbitrary file writes, and sensitive module imports [py-src/data_formulator/sandbox/local_sandbox.py:105-158]().
2.  **Docker Sandbox**: Provides stronger isolation by running code in a dedicated container [py-src/data_formulator/sandbox/docker_sandbox.py:4-12](). The workspace is mounted read-only, and results are passed back via a specific output directory [py-src/data_formulator/sandbox/docker_sandbox.py:100-105]().

**Sources:** [py-src/data_formulator/sandbox/local_sandbox.py:1-20](), [py-src/data_formulator/sandbox/docker_sandbox.py:1-25]()

### Data Operations Module (SPJQ)

For transformations involving external databases or complex joins, the system uses a structured **SPJQ** (Select, Project, Join, Query) model defined in the `data_operations` module.

| Class | Role |
| :--- | :--- |
| `DataOperation` | Represents a high-level transformation plan [src/dataOperations/models.ts:51-53]() |
| `OperationFilter` | Defines predicates for data reduction |
| `SPJQ` | Encapsulates the relational algebra for the operation |
| `DataOperationExecutor` | Handles the translation of plans into executable queries [py-src/data_formulator/routes/agents.py:34-35]() |

**Sources:** [src/dataOperations/models.ts:1-60](), [py-src/data_formulator/routes/agents.py:77-147]()

---

## Error Repair and Self-Correction

The pipeline includes an automated **Error Repair Loop**. If the generated code fails during execution, the system captures the error message and stack trace, sanitizes it to remove sensitive paths [py-src/data_formulator/security/sanitize.py:166-175](), and feeds it back to the agent.

```mermaid
sequenceDiagram
    participant A as Analyst Agent
    participant S as Sandbox
    participant R as Repair Logic

    A->>S: Execute(Generated Code)
    S-->>R: Execution Error (e.g. KeyError)
    R->>R: Sanitize Error Message
    R->>A: Prompt: "Code failed with error X. Please fix."
    A->>S: Execute(Repaired Code)
    S-->>A: Success (DataFrame/Table)
```

**Sources:** [py-src/data_formulator/security/sanitize.py:149-165](), [py-src/data_formulator/agents/agent_data_loading_chat.py:100-115]()

---

## Code Explanation Agent

Once a transformation is successful, the `CodeExplanationAgent` is invoked to provide a human-readable summary of what the generated code does. This helps users verify the logic and learn the underlying syntax.

### Explanation Process
1.  **Context Assembly**: The agent receives the generated code, input table schemas, and a sample of the resulting data [py-src/data_formulator/agents/agent_code_explanation.py:64-90]().
2.  **Multi-part Output**: The agent generates two sections:
    *   **Logic Summary**: A high-level description of the transformation steps.
    *   **Concept Mapping**: A mapping of new columns to their derivation logic [py-src/data_formulator/agents/agent_code_explanation.py:12-30]().

**Sources:** [py-src/data_formulator/agents/agent_code_explanation.py:1-50](), [py-src/data_formulator/routes/agents.py:30-31]()

---

## Data Loading and Extraction

The pipeline also handles the initial ingestion of data through the `DataLoadingAgent`.

### Capabilities
*   **Table Extraction**: Extracts structured tables from unstructured text or images [py-src/data_formulator/agents/agent_data_loading_chat.py:7-9]().
*   **URL Fetching**: Uses `fetch_url` to retrieve data from public endpoints, as the Python sandbox itself has no network access [py-src/data_formulator/agents/agent_data_loading_chat.py:44-45]().
*   **Load Plans**: Proposes a `LoadPlan` for user confirmation before finalizing the import [py-src/data_formulator/agents/agent_data_loading_chat.py:50-51]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserMsg["'Load the table from this image'"]
        AgentReasoning["Agent: 'I will use OCR...'"]
    end
    
    subgraph "Code Entity Space"
        AgentClass["DataLoadingAgent"]
        ToolCall["show_user_data_preview"]
        LoadPlan["LoadPlan Candidate"]
        DuckDB["DuckDB.import_table()"]
    end

    UserMsg --> AgentClass
    AgentClass --> ToolCall
    ToolCall --> LoadPlan
    LoadPlan --> DuckDB
```

**Sources:** [py-src/data_formulator/agents/agent_data_loading_chat.py:37-65](), [src/views/DataLoadingChat.tsx:39-42]()

---

## Security and Sanitization

To protect the system and the user, the pipeline implements several security layers:
*   **Code Signing**: Results can be signed to ensure integrity [py-src/data_formulator/routes/agents.py:24-25]().
*   **Sensitive Data Filtering**: Environment variables like `API_KEY` or `PASSWORD` are scrubbed from the sandbox environment before execution [py-src/data_formulator/sandbox/local_sandbox.py:45-48]().
*   **Traceback Cleaning**: The system extracts only the final exception line from tracebacks to avoid exposing internal file structures to the LLM or the user [py-src/data_formulator/security/sanitize.py:25-42]().

**Sources:** [py-src/data_formulator/security/sanitize.py:1-50](), [py-src/data_formulator/sandbox/local_sandbox.py:43-55]()

---

# Page: LiteLLM Integration

# LiteLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dev-guides/14-model-capability-runtime-degradation.md](docs/dev-guides/14-model-capability-runtime-degradation.md)
- [py-src/data_formulator/agents/agent_code_explanation.py](py-src/data_formulator/agents/agent_code_explanation.py)
- [py-src/data_formulator/agents/agent_language.py](py-src/data_formulator/agents/agent_language.py)
- [py-src/data_formulator/agents/agent_sort_data.py](py-src/data_formulator/agents/agent_sort_data.py)
- [py-src/data_formulator/agents/client_utils.py](py-src/data_formulator/agents/client_utils.py)
- [py-src/data_formulator/app.py](py-src/data_formulator/app.py)
- [src/views/ModelSelectionDialog.tsx](src/views/ModelSelectionDialog.tsx)
- [tests/backend/agents/test_agent_language.py](tests/backend/agents/test_agent_language.py)
- [tests/backend/agents/test_client_utils.py](tests/backend/agents/test_client_utils.py)
- [tests/backend/agents/test_semantic_types.py](tests/backend/agents/test_semantic_types.py)
- [tests/backend/agents/test_sort_data_agent.py](tests/backend/agents/test_sort_data_agent.py)

</details>



## Purpose and Scope

This document describes how Data Formulator integrates [LiteLLM](https://github.com/BerriAI/litellm) to provide a unified interface for multiple Large Language Model (LLM) providers. The integration allows AI agents to interact with OpenAI, Azure OpenAI, Anthropic, Google Gemini, and Ollama models through a consistent API. Key features include provider-specific configuration, automatic salvage of tool calls from weak models, image degradation retry loops, and a multi-language injection system for agent prompts.

---

## Architecture Overview

The LiteLLM integration serves as an abstraction layer between AI agents and external LLM providers. It standardizes the interface while preserving provider-specific capabilities like Azure Active Directory authentication and reasoning effort parameters.

### AI Agent to Code Entity Mapping

The following diagram bridges the natural language agent concepts to the specific code entities responsible for LLM interaction.

```mermaid
graph TB
    subgraph "AI Agents (Logic)"
        DeriveAgent["AnalystAgent<br/>Unified Agent"]
        CodeExplAgent["CodeExplanationAgent<br/>agent_code_explanation.py"]
        SortAgent["SortDataAgent<br/>agent_sort_data.py"]
    end
    
    subgraph "Client Abstraction (Code Space)"
        ClientClass["Client class<br/>client_utils.py"]
        GetCompletion["Client.get_completion()"]
        GetCompletionTools["Client.get_completion_with_tools()"]
        SalvageTools["_salvage_tool_calls_from_content()"]
        RetryLoop["Image Degradation Loop"]
    end
    
    subgraph "External Interface"
        LiteLLMCompletion["litellm.completion(drop_params=True)"]
        AzureAuth["AzureCliCredential / DefaultAzureCredential"]
    end
    
    DeriveAgent --> ClientClass
    CodeExplAgent --> ClientClass
    SortAgent --> ClientClass
    
    ClientClass --> GetCompletion
    ClientClass --> GetCompletionTools
    
    GetCompletion --> RetryLoop
    GetCompletionTools --> SalvageTools
    
    RetryLoop --> LiteLLMCompletion
    SalvageTools --> LiteLLMCompletion
    ClientClass -.auth.-> AzureAuth
```
**Sources:** [py-src/data_formulator/agents/client_utils.py:18-244](), [py-src/data_formulator/agents/agent_code_explanation.py:151-178](), [py-src/data_formulator/agents/agent_sort_data.py:70-97]()

---

## The Client Class

The `Client` class is the primary interface for all LLM calls. It handles provider-specific prefixing, parameter mapping, and authentication.

### Key Implementation Details

1.  **Model Prefixing**: The client automatically adds provider prefixes (e.g., `anthropic/`, `gemini/`, `ollama/`) if they are missing, ensuring LiteLLM routes requests correctly [py-src/data_formulator/agents/client_utils.py:202-212]().
2.  **Azure Authentication**: If `endpoint` is `azure` and no `api_key` is provided, the client attempts to use `AzureCliCredential` (in local mode) or `DefaultAzureCredential` [py-src/data_formulator/agents/client_utils.py:221-235]().
3.  **Parameter Sanitization**: Uses `drop_params=True` in `litellm.completion` to prevent errors when passing reasoning or tool parameters to models that do not support them [py-src/data_formulator/agents/client_utils.py:291-314]().

### Image Degradation Retry Loop
If a request contains images and the LLM provider returns a deserialization error (indicating lack of vision support), the `Client` automatically strips images from the messages and retries the request [py-src/data_formulator/agents/client_utils.py:321-338]().

**Sources:** [py-src/data_formulator/agents/client_utils.py:187-338](), [docs/dev-guides/14-model-capability-runtime-degradation.md:1-40]()

---

## Salvage Tool Calls

Weak or open-source models often fail to use native tool-calling APIs, instead emitting JSON blocks within their text content. The integration includes a "salvage" mechanism to recover these actions.

### Data Flow for Tool Recovery

```mermaid
graph LR
    subgraph "LLM Response"
        RawContent["'Here is the action: {&quot;name&quot;: &quot;visualize&quot;, ...}'"]
    end
    
    subgraph "client_utils.py"
        ExtractJSON["_extract_json_objects()"]
        MatchTool["_match_tool_from_obj()"]
        Rewrite["In-place response modification"]
    end
    
    subgraph "Agent Turn"
        AgentLoop["Agent tool-calling loop"]
    end
    
    RawContent --> ExtractJSON
    ExtractJSON --> MatchTool
    MatchTool --> Rewrite
    Rewrite --> AgentLoop
```

*   **`_extract_json_objects`**: Uses a string-aware brace-counting algorithm to find top-level JSON substrings [py-src/data_formulator/agents/client_utils.py:57-90]().
*   **`_match_tool_from_obj`**: Matches extracted JSON against known tool schemas using three strategies: nested wrappers, flat explicit wrappers, or bare arguments matched by required keys [py-src/data_formulator/agents/client_utils.py:93-167]().
*   **`_salvage_tool_calls_from_content`**: If no native `tool_calls` exist, it searches the content for valid tool matches and injects them into the response object so the agent can proceed [py-src/data_formulator/agents/client_utils.py:170-184]().

**Sources:** [py-src/data_formulator/agents/client_utils.py:57-184]()

---

## i18n Language Injection System

Data Formulator uses a centralized system to ensure LLM outputs respect the user's interface language while keeping internal code and JSON keys in English.

### Injection Logic

The `agent_language.py` module provides `build_language_instruction` to generate prompt fragments based on the BCP-47 language code [py-src/data_formulator/agents/agent_language.py:104-131]().

| Mode | Target Agents | Description |
| :--- | :--- | :--- |
| `full` | `ReportGen`, `CodeExplanation`, `AnalystAgent` | Detailed field-by-field rules for text-heavy outputs [py-src/data_formulator/agents/agent_language.py:148-187](). |
| `compact` | `DataTransformation`, `DataLoad` | Minimal 3-sentence instruction to avoid distracting code-gen models [py-src/data_formulator/agents/agent_language.py:135-143](). |

### Usage in Agents
Agents call `inject_language_instruction` to merge these rules into their `SYSTEM_PROMPT` [py-src/data_formulator/agents/agent_language.py:71-101]().

```python
# Example from CodeExplanationAgent
system_prompt = inject_language_instruction(SYSTEM_PROMPT, self.language_instruction)
```
**Sources:** [py-src/data_formulator/agents/agent_language.py:1-187](), [py-src/data_formulator/agents/agent_code_explanation.py:171-173]()

---

## Reasoning Effort Management

Reasoning effort (e.g., for OpenAI `o1` or Anthropic `thinking`) is managed via a tiered system defined in `agent_config.py`.

| Tier | Purpose |
| :--- | :--- |
| `none` / `minimal` | Single-round extraction, formatting, or explanation (e.g., `code_explanation`, `sort_data`) [docs/dev-guides/14-model-capability-runtime-degradation.md:62-68](). |
| `low` | Default for complex tasks like code generation and multi-step tool use [docs/dev-guides/14-model-capability-runtime-degradation.md:56-61](). |
| `medium` / `high` | Reserved for high-complexity reasoning, can be overridden via env vars [docs/dev-guides/14-model-capability-runtime-degradation.md:73-82](). |

The `reasoning_effort_for(agent_id, model)` function resolves the correct parameter based on the model's capabilities and the agent's requirements [docs/dev-guides/14-model-capability-runtime-degradation.md:36-39]().

**Sources:** [docs/dev-guides/14-model-capability-runtime-degradation.md:34-105](), [py-src/data_formulator/agents/agent_sort_data.py:96]()

---

## Provider-Specific Details

### Ollama
LiteLLM's streaming path for Ollama often leaks tool calls as raw JSON content. The integration handles this by calling Ollama non-streaming and then using `_synthesize_stream` to replay the result as a stream for the agent [py-src/data_formulator/agents/client_utils.py:9-54]().

### Azure OpenAI
The client supports `api_version` defaulting and `api_base` normalization (stripping trailing slashes or `/api` suffixes) [py-src/data_formulator/agents/client_utils.py:214-220](). In local desktop mode, it specifically prioritizes `AzureCliCredential` to leverage the user's active CLI session [py-src/data_formulator/agents/client_utils.py:223-227]().

**Sources:** [py-src/data_formulator/agents/client_utils.py:9-54](), [py-src/data_formulator/agents/client_utils.py:214-235]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/ComponentType.tsx](src/components/ComponentType.tsx)
- [src/views/DBTableManager.tsx](src/views/DBTableManager.tsx)
- [src/views/UnifiedDataUploadDialog.tsx](src/views/UnifiedDataUploadDialog.tsx)

</details>



This page provides an overview of the core data types and structures used throughout Data Formulator. The system's type system is organized into four major categories: data models (tables and fields), visualization models (charts and encodings), state management structures (Redux state tree), and transformation metadata (derivation tracking and provenance).

**Child Pages:**
- [Core Data Types](#7.1) — Detailed reference for `DictTable`, `FieldItem`, `Chart`, `EncodingItem`, and other fundamental types.
- [Redux State Structure](#7.2) — Complete documentation of `DataFormulatorState`, workspace management, and the `DraftNode` lifecycle.
- [Chart Encodings and Templates](#7.3) — Chart type system, encoding channels, style variants, and Flint/Vega-Lite integration.
- [Data Provenance and Derivation](#7.4) — Transformation tracking, lineage, and the `derive` metadata structure used by AI agents.

## System Architecture: Data Flow Through Structures

The data structures form a pipeline from ingestion to visualization. Understanding this flow helps clarify the role of each structure in the unified Analyst Agent loop.

**Data Structure Pipeline**

```mermaid
graph TD
    subgraph "Ingestion Layer"
        Raw["Raw Data (CSV/Excel/DB)"]
        DictTable["DictTable (rows, names, types)"]
        FieldItem["FieldItem (Concept Shelf)"]
    end
    
    subgraph "Interaction Layer"
        InteractionEntry["InteractionEntry (NL Prompt)"]
        Trigger["Trigger (Intent Context)"]
        DraftNode["DraftNode (Pending Derivation)"]
    end
    
    subgraph "Transformation Layer"
        DataOperation["DataOperation (SPJQ/Python)"]
        DerivedTable["Derived DictTable (with derive metadata)"]
    end
    
    subgraph "Visualization Layer"
        Chart["Chart (EncodingMap)"]
        VegaSpec["Vega-Lite JSON Spec"]
    end

    Raw --> DictTable
    DictTable --> FieldItem
    FieldItem --> InteractionEntry
    InteractionEntry --> Trigger
    Trigger --> DraftNode
    DraftNode --> DataOperation
    DataOperation --> DerivedTable
    DerivedTable --> Chart
    Chart --> VegaSpec
```

Sources: [src/components/ComponentType.tsx:11-41](), [src/app/dfSlice.tsx:71-123](), [src/dataOperations/models.ts]()

## Core Structures Overview

### Data and Transformation Structures (`ComponentType.tsx`)

These structures represent the state of data and its derivation history. They are primarily defined in [src/components/ComponentType.tsx]().

| Structure | Purpose | Location |
|-----------|---------|----------|
| `DictTable` | Represents a table with columns, rows, and metadata. Includes `derive` property for transformation tracking. | `DataFormulatorState.tables` |
| `FieldItem` | Represents a field in the concept shelf. Tracks source (`original`, `derived`, or `custom`). | `DataFormulatorState.conceptShelfItems` |
| `DraftNode` | Represents a table currently being generated by the AI agent. Includes status (`running`, `clarifying`). | `DataFormulatorState.tables` (as ThreadNode) |
| `TextTurn` | Represents a non-table interaction, such as a clarification question or explanation. | `DataFormulatorState.tables` (as ThreadNode) |
| `Trigger` | Captures the intent (chart and interaction) that led to a derivation. | `DictTable.derive.trigger` |

**Key Code Locations:**
- Table and Node definitions: [src/components/ComponentType.tsx:11-185]()
- Table creation utilities: [src/data/utils.ts:44-129]()

### Visualization Structures

Visualization structures define how data maps to visual representations through the Flint engine and Vega-Lite.

| Structure | Purpose | Location |
|-----------|---------|----------|
| `Chart` | Specification containing `chartType`, `encodingMap`, and `tableRef`. | `DataFormulatorState.charts` |
| `EncodingMap` | Maps visual channels (x, y, color, etc.) to `EncodingItem` objects. | `Chart.encodingMap` |
| `EncodingItem` | Defines field mapping, including `aggregate`, `bin`, and `sortOrder`. | Each channel in `EncodingMap` |
| `ChartTemplate` | Template defining available channels and defaults for a chart type. | [src/components/ChartTemplates.tsx]() |

**Key Code Locations:**
- Chart interface: [src/components/ComponentType.tsx:210-235]()
- Encoding Item: [src/components/ComponentType.tsx:237-255]()
- Chart Templates: [src/components/ChartTemplates.tsx:20-80]()

### State Management Structures (`dfSlice.tsx`)

The Redux state tree stores the entire application context, including the active workspace and AI configuration.

| Structure | Purpose | Location |
|-----------|---------|----------|
| `DataFormulatorState` | Root state containing tables, charts, and configuration. | [src/app/dfSlice.tsx:71-123]() |
| `ModelConfig` | LLM configuration including `endpoint`, `model`, and credentials. | `DataFormulatorState.models` |
| `Workspace` | Metadata for the active session (name, ID, creation time). | `DataFormulatorState.activeWorkspace` |
| `DataCleanBlock` | Represents a step in the AI-powered data extraction/cleaning process. | `DataFormulatorState.dataCleanBlocks` |

**Key Code Locations:**
- State definition: [src/app/dfSlice.tsx:71-123]()
- Reducer Actions: [src/app/dfSlice.tsx:368-1051]()

## Type Definition Mapping

The following diagram bridges the conceptual "Natural Language Space" (user inputs) to the "Code Entity Space" (internal structures).

**NL to Code Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space (User)"
        UserPrompt["'Show me average price by category'"]
        Clarify["'Which category field should I use?'"]
    end

    subgraph "Code Entity Space (System)"
        InteractionEntry["InteractionEntry (role: 'prompt')"]
        Trigger["Trigger (interaction context)"]
        ClarificationQuestion["ClarificationQuestion (options)"]
        DataOperation["DataOperation (OperationFilter/SPJQ)"]
    end

    UserPrompt --> InteractionEntry
    InteractionEntry --> Trigger
    Trigger --> ClarificationQuestion
    ClarificationQuestion --> Clarify
    Trigger --> DataOperation
```

Sources: [src/components/ComponentType.tsx:45-90](), [src/dataOperations/models.ts]()

## Primary Type Locations

| File | Key Exports | Purpose |
|------|-------------|---------|
| [src/components/ComponentType.tsx]() | `DictTable`, `FieldItem`, `Chart`, `Trigger`, `DraftNode`, `TextTurn` | Core data and visualization types. |
| [src/app/dfSlice.tsx]() | `DataFormulatorState`, `ModelConfig`, `dfActions`, `dfSelectors` | Redux state and action definitions. |
| [src/data/types.ts]() | `Type` enum | Data type primitives (String, Number, Date, etc.). |
| [src/dataOperations/models.ts]() | `DataOperation`, `OperationFilter`, `LoadQuery` | Transformation and SPJQ definitions. |
| [src/app/utils.tsx]() | `CONNECTOR_URLS`, `getUrls` | API endpoint and utility constants. |

Sources: [src/components/ComponentType.tsx](), [src/app/dfSlice.tsx](), [src/data/types.ts](), [src/dataOperations/models.ts]()

---

# Page: Core Data Types

# Core Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/ComponentType.tsx](src/components/ComponentType.tsx)
- [src/data/utils.ts](src/data/utils.ts)
- [src/views/DBTableManager.tsx](src/views/DBTableManager.tsx)
- [src/views/DataView.tsx](src/views/DataView.tsx)
- [src/views/SelectableDataGrid.tsx](src/views/SelectableDataGrid.tsx)
- [src/views/UnifiedDataUploadDialog.tsx](src/views/UnifiedDataUploadDialog.tsx)
- [src/views/ViewUtils.tsx](src/views/ViewUtils.tsx)

</details>



This page documents the fundamental TypeScript data structures and interfaces that form the foundation of Data Formulator's data model. These types define how tables, fields, charts, and visualizations are represented throughout the application.

For information about how these types are managed in Redux state, see [7.2 Redux State Structure](). For details on chart encoding specifications and templates, see [7.3 Chart Encodings and Templates]().

---

## Overview of Core Types

Data Formulator's type system centers around three primary entities: **tables** (`DictTable`), **fields** (`FieldItem`), and **charts** (`Chart`). These types support both user-uploaded data and AI-generated derived data, with full provenance tracking.

### Entity Relationship Diagram

Titled: "Core Entity Space Relationship"
```mermaid
graph TB
    subgraph "Core Data Structures"
        DictTable["DictTable<br/>Table representation"]
        FieldItem["FieldItem<br/>Field/column metadata"]
        Chart["Chart<br/>Visualization config"]
    end
    
    subgraph "Supporting Types"
        EncodingMap["EncodingMap<br/>Channel mappings"]
        EncodingItem["EncodingItem<br/>Single encoding"]
        Trigger["Trigger<br/>Derivation context"]
        Derive["Derive metadata<br/>code, source, explanation"]
    end
    
    subgraph "Data Types"
        Type["Type enum<br/>String, Number, Date, Boolean, Integer"]
    end
    
    DictTable -->|"contains"| FieldItem
    DictTable -->|"optional"| Derive
    Chart -->|"references"| DictTable
    Chart -->|"contains"| EncodingMap
    EncodingMap -->|"maps channels to"| EncodingItem
    EncodingItem -->|"references"| FieldItem
    Derive -->|"optional"| Trigger
    Trigger -->|"embeds"| Chart
    FieldItem -->|"has type"| Type
```

**Sources:** [src/components/ComponentType.tsx:4-41](), [src/data/types.ts:1-20]()

---

## DictTable: The Core Table Type

`DictTable` is the fundamental data structure representing both base tables (user-uploaded) and derived tables (AI-generated). It uses a dictionary/object-per-row format for efficient access and manipulation.

### Structure

```typescript
export interface DictTable {
    kind: 'table';
    id: string;                    // Unique identifier
    displayId: string;             // User-friendly display name
    names: string[];               // Column names (ordered)
    rows: any[];                   // Row data as objects
    metadata: Record<string, {     // Column metadata
        type: Type;
        levels: any[];
    }>;
    derive?: {                     // Derivation metadata (optional)
        source: string[];          // Source table IDs
        trigger: Trigger;          // Triggering context
        code?: string;             // Transformation code
        codeSignature?: string;    // Hash for caching
        outputVariable?: string;   // Python variable name
    };
    virtual?: {                    // For large external datasets
        tableId: string;
        rowCount: number;
    };
    description?: string;          // AI or user description
}
```

### Key Properties

| Property | Type | Purpose |
|----------|------|---------|
| `id` | `string` | Unique identifier, also used as table name in DuckDB. |
| `displayId` | `string` | User-editable display name shown in UI. |
| `names` | `string[]` | Column names in display order. |
| `rows` | `any[]` | Row data, each object has properties matching `names`. |
| `metadata` | `Record` | Maps column names to their inferred `Type` and categorical `levels`. |
| `derive` | `object?` | Present only for derived tables, contains provenance. |
| `virtual` | `object?` | Used for server-side pushdown (DuckDB) where full rows aren't in memory. |

### Creation and Usage

Tables are created via the `createTableFromFromObjectArray` function, which performs type inference and column name cleaning:

```typescript
// From src/data/utils.ts:95-156
export const createTableFromFromObjectArray = (
    title: string, 
    values: any[], 
    derive?: any
): DictTable
```

**Sources:** [src/components/ComponentType.tsx:210-226](), [src/data/utils.ts:95-156](), [src/views/DataView.tsx:91-108]()

---

## FieldItem: Concept Shelf Fields

`FieldItem` represents a single field (column) in the concept shelf, which serves as a unified catalog of all available data attributes across tables.

### Structure

```typescript
export interface FieldItem {
    id: string;                    // Unique identifier (e.g. "original--table--field")
    name: string;                  // Field display name
    source: FieldSource;           // "custom" | "original"
    tableRef: string;              // Parent table ID
}
```

### Field Sources and Identification

Field IDs follow a strict naming convention to ensure uniqueness:
- **Original fields**: `original--{tableId}--{fieldName}`
- **Custom fields**: `custom--{tableId}--{fieldName}`

Titled: "Field Provenance Logic"
```mermaid
graph LR
    Original["'original'<br/>From base tables"]
    Custom["'custom'<br/>User-defined virtual fields"]
    
    Original -->|"ID format"| OrigID["'original--tableId--fieldName'"]
    Custom -->|"ID format"| CustID["'custom--tableId--fieldName'"]
    
    OrigID -->|"Resolved in"| SelectableDataGrid["SelectableDataGrid.tsx:151-152"]
    CustID -->|"Resolved in"| ViewUtils["groupConceptItems(): ViewUtils.tsx:38-47"]
```

**Sources:** [src/components/ComponentType.tsx:9-26](), [src/views/SelectableDataGrid.tsx:151-152](), [src/views/ViewUtils.tsx:36-47]()

---

## Chart and Encodings

### Chart Structure

The `Chart` type defines a visualization specification, linking data tables to visual encodings.

```typescript
export interface Chart {
    id: string;
    tableRef: string;              // Data table ID
    chartType: string;             // Template name (e.g. "bar_chart")
    encodingMap: EncodingMap;      // Channel-to-field mappings
    style?: ChartStyle;
    description?: string;
}
```

### EncodingMap and EncodingItem

`EncodingMap` is a dictionary mapping visual channels (from the `flint-chart` library) to encoding specifications:

```typescript
export type EncodingMap = Record<string, EncodingItem>;

export interface EncodingItem {
    fieldID?: string;              // Reference to FieldItem.id
    aggregate?: string;            // e.g., "sum", "mean", "count"
    bin?: boolean;
    type?: Type;                   // Visual encoding type (quantitative, nominal, etc.)
}
```

**Sources:** [src/components/ComponentType.tsx:234-255](), [src/app/dfSlice.tsx:514-522]()

---

## Data Loading and Connectors

### ConnectorInstance

Represents a connection to an external data source (e.g., PostgreSQL, S3, Snowflake).

```typescript
export interface ConnectorInstance {
    id: string;
    type: string;                  // e.g. "postgres", "s3"
    name: string;
    params: Record<string, any>;   // Connection parameters
    auth_mode?: string;
    auth_paths?: ConnectorAuthPath[];
}
```

### CatalogNode

Used to represent the hierarchical structure of external databases in the `VirtualizedCatalogTree`.

```typescript
export interface CatalogNode {
    id: string;
    name: string;
    kind: 'container' | 'item';
    type?: string;                 // e.g. "table", "view", "database"
    children?: CatalogNode[];
}
```

**Sources:** [src/components/ComponentType.tsx:315-325](), [src/views/DBTableManager.tsx:92-100]()

---

## DataOperation

Represents a high-level data transformation intent generated by the AI agent, used for the "Data Operations Discovery" flow.

```typescript
export interface DataOperation {
    id: string;
    operation: 'filter' | 'group_by' | 'join' | 'pivot' | 'bin' | 'calculate';
    description: string;           // Natural language explanation
    sql?: string;                  // Equivalent SQL
    python?: string;               // Equivalent Python
}
```

**Sources:** [src/components/ComponentType.tsx:153-154](), [src/dataOperations/models.ts]()

---

## Type System

### Type Enumeration

Data Formulator uses a `Type` enum for column data types, mapping to both DuckDB types and Vega-Lite data types.

```typescript
export enum Type {
    String = "string",
    Number = "number",
    Integer = "integer",
    Boolean = "boolean",
    Date = "date",
    DateTime = "datetime",
    Time = "time",
    Duration = "duration",
    Auto = "auto"
}
```

### Type Inference and Formatting

The system uses `inferTypeFromValueArray` to detect types during ingestion and `formatCellValue` for UI display.

| Function | File | Purpose |
|----------|------|---------|
| `inferTypeFromValueArray` | `src/data/utils.ts` | Detects the most specific `Type` from a sample of values. |
| `refineTemporalType` | `src/data/utils.ts` | Downgrades `DateTime` to `Date` if time components are zero. |
| `formatCellValue` | `src/views/ViewUtils.tsx` | Formats values (e.g., locale-aware numbers, ISO dates) for `SelectableDataGrid`. |
| `getColumnAlign` | `src/views/ViewUtils.tsx` | Returns `'right'` for numeric types to align columns. |

**Sources:** [src/data/types.ts:9-20](), [src/data/utils.ts:158-198](), [src/views/ViewUtils.tsx:81-171]()

---

# Page: Redux State Structure

# Redux State Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/App.tsx](src/app/App.tsx)
- [src/app/dfSlice.tsx](src/app/dfSlice.tsx)
- [src/app/utils.tsx](src/app/utils.tsx)
- [src/views/DataFormulator.tsx](src/views/DataFormulator.tsx)
- [src/views/DataThread.tsx](src/views/DataThread.tsx)
- [src/views/VisualizationView.tsx](src/views/VisualizationView.tsx)

</details>



This document provides a detailed technical reference for the `DataFormulatorState` structure, which manages the application's global state using Redux Toolkit. It covers data persistence, workspace management, the visualization state, and the lifecycle of data transformations.

## DataFormulatorState Structure

The application state is defined by the `DataFormulatorState` interface in [src/app/dfSlice.tsx:166-248](). It is designed to be serializable for persistence via `redux-persist` [src/app/store.ts:47-53]().

### Core State Categories

| Category | Properties | Description |
| :--- | :--- | :--- |
| **Workspace** | `activeWorkspace`, `inputTables`, `derivedTables` | Manages the current project context and data provenance. |
| **Visualization** | `charts`, `focusedId`, `activeThreadId` | Stores chart configurations and UI focus state. |
| **Data Metadata** | `conceptShelfItems`, `tableSemantics` | Field definitions, types, and AI-inferred semantic information. |
| **AI & Models** | `models`, `selectedModelId`, `customModels` | LLM configurations and provider settings. |
| **UI State** | `viewMode`, `clientConfig`, `messages` | Layout preferences, row limits, and notification queues. |
| **Transient Cache** | `displayRowsCache` | A non-serializable cache for large data previews. |

Sources: [src/app/dfSlice.tsx:166-248](), [src/app/dfSlice.tsx:26-35]()

## Natural Language to Code Entity Mapping

The following diagram bridges the gap between high-level user concepts and the specific Redux state entities that represent them.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NL_Data["'My uploaded CSV'"]
        NL_Chart["'A Bar Chart of Sales'"]
        NL_Field["'The Price column'"]
        NL_AI["'The GPT-4o model'"]
    end

    subgraph "Code Entity Space (DataFormulatorState)"
        InputTable["inputTables: InputTable[]"]
        ChartObj["charts: Chart[]"]
        FieldItem["conceptShelfItems: FieldItem[]"]
        ModelCfg["models: ModelConfig[]"]
        TableSem["tableSemantics: TableSemanticsInfo[]"]
    end

    NL_Data --> InputTable
    NL_Chart --> ChartObj
    NL_Field --> FieldItem
    NL_Field --> TableSem
    NL_AI --> ModelCfg

    InputTable -.-> |"tableId"| TableSem
    ChartObj -.-> |"tableRef"| InputTable
    FieldItem -.-> |"tableId"| InputTable
```

Sources: [src/app/dfSlice.tsx:5-23](), [src/app/dfSlice.tsx:166-248]()

## Detailed State Components

### Tables and Data Provenance
Data Formulator distinguishes between raw data and derived transformations:
*   **`inputTables`**: Tables loaded via file upload or external connectors [src/app/dfSlice.tsx:213-213]().
*   **`derivedTables`**: Tables generated by AI through SQL or Python transformations. They contain a `derive` property [src/components/ComponentType.ts:169-182]() that tracks the source table and transformation code.
*   **`tableSemantics`**: Stores AI-inferred semantic types (e.g., "geographic", "temporal") and descriptions for fields [src/app/dfSlice.tsx:220-220]().

### Concept Shelf and Fields
The `conceptShelfItems` array stores `FieldItem` objects. These represent the available dimensions and measures for visualization. When a user drags a header, they are interacting with this state [src/views/DataView.tsx:340-355]().

### Visualization State
Charts are stored in the `charts` array. Each `Chart` object contains:
*   `chartType`: The Flint template ID (e.g., "Bar Chart") [src/app/dfSlice.tsx:42-42]().
*   `encodingMap`: A mapping of channels (x, y, color) to `FieldItem` references [src/app/dfSlice.tsx:43-43]().
*   `tableRef`: The ID of the table the chart is visualizing [src/app/dfSlice.tsx:44-44]().

### The `displayRowsCache`
To maintain UI performance, the actual row data for tables is **not** stored in the primary Redux state. Instead, it is managed by the `displayRowsCache` [src/app/displayRowsCache.ts:10-25](), which is a singleton object that stores `DictTable` data in memory. The Redux state only holds the metadata and IDs needed to look up data in this cache.

Sources: [src/app/dfSlice.tsx:222-222](), [src/app/displayRowsCache.ts:10-25]()

## Data Flow and Lifecycle

### DraftNode Lifecycle
The `DraftNode` represents a transformation or visualization in progress. It is used to track the "thinking" state of the AI agent before a table or chart is finalized.

```mermaid
sequenceDiagram
    participant UI as EncodingShelf / Chat
    participant Thunk as analyst-streaming (Thunk)
    participant State as DataFormulatorState
    participant Agent as AnalystAgent (Backend)

    UI->>Thunk: User submits NL prompt
    Thunk->>State: dfActions.setDraftNode (Status: 'thinking')
    Thunk->>Agent: POST /api/agent/analyst-streaming
    Agent-->>Thunk: SSE Stream (plan, code, result)
    Thunk->>State: dfActions.updateDraftNode (Status: 'running')
    Agent-->>Thunk: Final Data / Code
    Thunk->>State: dfActions.promoteDraft (Converts to Table/Chart)
    Thunk->>State: dfActions.clearDraftNode
```

Sources: [src/app/dfSlice.tsx:685-715](), [src/views/DataThread.tsx:145-156](), [src/app/utils.tsx:33-33]()

### Key Redux Actions (dfActions)
*   **`loadTable`**: An async thunk that processes uploaded files, generates IDs, and populates the `inputTables` and `conceptShelfItems` [src/app/tableThunks.ts:28-60]().
*   **`updateChartEncoding`**: Updates the mapping between a chart channel and a data field [src/app/dfSlice.tsx:547-578]().
*   **`setFocused`**: Updates the `focusedId` to track which table, chart, or report the user is currently interacting with [src/app/dfSlice.tsx:638-644]().

### Selectors (dfSelectors)
The system uses `reselect` to derive complex UI state:
*   **`selectCanvasTarget`**: Determines if the main view should show a Table, Chart, or Report based on the current focus [src/app/dfSlice.tsx:1020-1035]().
*   **`getDerivedTables`**: Filters the table list for derived nodes to build the Data Thread [src/app/dfSlice.tsx:980-982]().

Sources: [src/app/dfSlice.tsx:970-1050](), [src/app/tableThunks.ts:28-60]()

---

# Page: Chart Encodings and Templates

# Chart Encodings and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-src/data_formulator/agents/semantic_types.py](py-src/data_formulator/agents/semantic_types.py)
- [py-src/data_formulator/workflows/chart_semantics.py](py-src/data_formulator/workflows/chart_semantics.py)
- [py-src/data_formulator/workflows/create_vl_plots.py](py-src/data_formulator/workflows/create_vl_plots.py)
- [src/assets/chart-icon-bullet.svg](src/assets/chart-icon-bullet.svg)
- [src/assets/chart-icon-connected-scatter.svg](src/assets/chart-icon-connected-scatter.svg)
- [src/assets/chart-icon-ecdf.svg](src/assets/chart-icon-ecdf.svg)
- [src/assets/chart-icon-gantt.svg](src/assets/chart-icon-gantt.svg)
- [src/assets/chart-icon-placeholder.svg](src/assets/chart-icon-placeholder.svg)
- [src/assets/chart-icon-range-area.svg](src/assets/chart-icon-range-area.svg)
- [src/assets/chart-icon-slope.svg](src/assets/chart-icon-slope.svg)
- [src/components/ChartTemplates.tsx](src/components/ChartTemplates.tsx)
- [src/views/EncodingBox.tsx](src/views/EncodingBox.tsx)
- [src/views/EncodingShelfCard.tsx](src/views/EncodingShelfCard.tsx)
- [src/views/EncodingShelfThread.tsx](src/views/EncodingShelfThread.tsx)

</details>



This document explains the technical implementation of the chart template system, visual encoding channels, and the assembly process that transforms Data Formulator's encoding model into executable Vega-Lite specifications.

## Overview

Data Formulator uses a declarative encoding system that maps data fields to visual channels. This system is governed by a registry of chart templates that define the available visual structures and how data should be injected into them.

```mermaid
graph TB
    subgraph "Encoding Definition"
        EM["EncodingMap"]
        EI["EncodingItem"]
    end
    
    subgraph "Template Registry"
        CT["ChartTemplate"]
        VL["Vega-Lite Base Template"]
        Paths["Path Mapping"]
    end
    
    subgraph "Flint Engine Integration"
        AVG["assembleVegaChart()"]
        VLS["Vega-Lite Spec"]
        VE["vega-embed"]
    end
    
    EM -->|contains| EI
    CT -->|contains| VL
    CT -->|contains| Paths
    
    EM --> AVG
    CT --> AVG
    Data["Table Rows"] --> AVG
    
    AVG --> VLS
    VLS --> VE
    VE --> Rendered["Canvas Render"]
```

Sources: [src/app/utils.tsx:192-466](), [src/components/ChartTemplates.tsx:123-135]()

## 1. Encoding Channels and Items

The `EncodingMap` is a dictionary where keys are visual `Channel` names and values are `EncodingItem` objects.

### EncodingItem Structure
Each `EncodingItem` defines the configuration for a single visual channel.

| Property | Type | Description |
|----------|------|-------------|
| `fieldID` | `string` | Reference to a `FieldItem.id` in the concept shelf [src/components/ComponentType.tsx:122-122](). |
| `aggregate` | `AggrOp` | Aggregation function (sum, mean, count, etc.) [src/components/ComponentType.tsx:123-123](). |
| `bin` | `boolean` | Whether to bin quantitative values [src/components/ComponentType.tsx:124-124](). |
| `stack` | `string` | Stacking mode: "zero", "normalize", "center", or "layered" [src/components/ComponentType.tsx:125-125](). |
| `sortOrder` | `string` | "ascending" or "descending" [src/components/ComponentType.tsx:126-126](). |
| `sortBy` | `string` | Field or method to sort by (default, x, y, or custom values) [src/components/ComponentType.tsx:127-127](). |
| `scheme` | `string` | Color scheme for color encodings [src/components/ComponentType.tsx:128-128](). |

Sources: [src/components/ComponentType.tsx:118-130]()

### Channel Types
Channels are grouped into three main categories for UI and logic:
1.  **Position**: `x`, `y`, `x2`, `y2`, `latitude`, `longitude`, `theta`, `radius`.
2.  **Legends**: `color`, `size`, `shape`, `opacity`, `text`.
3.  **Facets**: `column`, `row`.

Sources: [src/views/EncodingBox.tsx:59-72](), [src/components/ChartTemplates.tsx:113-118]()

## 2. Chart Template System

The `ChartTemplate` interface defines the skeleton of a visualization. Templates are categorized in the `CHART_TEMPLATES` registry.

### Template Definition
```mermaid
classDiagram
    class ChartTemplate {
        +chart: string
        +icon: ReactElement
        +template: object
        +channels: Channel[]
        +paths: Record~Channel, Path[]~
        +postProcessor: function
    }
    
    class Path {
        <<typedef>>
        (string | number)[]
    }
```

- **`template`**: A partial Vega-Lite specification containing the mark type and static transforms [src/components/ChartTemplates.tsx:156]().
- **`paths`**: Maps each channel to one or more JSON paths within the `template` where the encoding configuration should be injected [src/app/utils.tsx:282-302]().
- **`postProcessor`**: A function that runs after encoding injection to apply data-dependent logic, such as dynamic axis type coercion [src/components/ChartTemplates.tsx:156]().

### Chart Icons (`CHART_ICONS`)
Icons are statically imported SVG/PNG assets mapped to chart names.
- **Static Imports**: Icons like `chartIconScatter`, `chartIconColumn`, and `chartIconUSMap` are imported from `../assets/` [src/components/ChartTemplates.tsx:21-65]().
- **Registry**: `CHART_ICONS` maps strings like "Bar Chart" to `<ChartIcon src={...} />` components [src/components/ChartTemplates.tsx:76-120]().

Sources: [src/components/ChartTemplates.tsx:13-131]()

## 3. Spec Assembly (Flint Integration)

The `assembleVegaChart` function in `src/app/utils.tsx` is the primary engine for generating valid Vega-Lite specifications.

### The Assembly Pipeline

1.  **Template Retrieval**: Fetches the base template using `getChartTemplate(chartType)` [src/app/utils.tsx:200-201]().
2.  **Encoding Construction**: For each channel, it builds a Vega-Lite encoding object, resolving `fieldID` to a field name and determining the `type` (quantitative, nominal, etc.) [src/app/utils.tsx:210-230]().
3.  **Path Injection**: Injects the constructed encoding objects into the template at the specified JSON paths [src/app/utils.tsx:282-302]().
4.  **Nominal Axis Limiting**: Analyzes data cardinality. If a nominal axis has too many unique values (default > 68), it filters the data and adds an "omitted" visual cue [src/app/utils.tsx:419-453]().
5.  **Post-Processing**: Executes the template's `postProcessor` for final refinements [src/app/utils.tsx:456-458]().

### Data Preprocessing (`prepVisTable`)
Before assembly, data is pre-aggregated if the chart requires it.
- **Aggregation**: Uses `d3.flatGroup` to group by non-aggregated fields and applies `sum`, `mean`, `count`, etc. [src/app/utils.tsx:151-188]().
- **Naming Convention**: Aggregated fields are renamed to `{field}_{op}` (e.g., `Sales_sum`) [src/app/utils.tsx:181-184]().

Sources: [src/app/utils.tsx:120-466]()

## 4. Semantic Type Resolution

The system uses a mirror of the `flint-chart` type registry to handle data types on both the frontend and backend.

### Frontend Type Inference
The `getDType` function (and `detect_field_type` in Python) determines the Vega-Lite type:
- **Temporal**: Detected if the field is a `Date` or `Year` [py-src/data_formulator/workflows/create_vl_plots.py:96-97]().
- **Ordinal**: Used for 4-digit years or low-cardinality numeric sets [py-src/data_formulator/workflows/create_vl_plots.py:101-111]().
- **Quantitative**: Default for numeric data.
- **Nominal**: Default for strings/booleans.

### Backend Semantic Types
The Python `TYPE_REGISTRY` in `py-src/data_formulator/workflows/chart_semantics.py` maps semantic types (like `Profit`, `Latitude`, `Month`) to their primary Vega-Lite encoding types and aggregation roles [py-src/data_formulator/workflows/chart_semantics.py:46-102]().

Sources: [py-src/data_formulator/workflows/chart_semantics.py:35-102](), [py-src/data_formulator/agents/semantic_types.py:30-104]()

## 5. Chart Style Variants

The system supports `ChartStyleVariant` to track visual refinements (like color schemes or axis scales) independently of the data encoding.

- **Fingerprint**: `computeEncodingFingerprint(chart)` generates a hash of the current data encodings [src/components/ComponentType.tsx:220-231]().
- **Staleness**: `isVariantStale(variant, chart)` checks if a style variant was generated for an older version of the chart's data encodings [src/components/ComponentType.tsx:233-236]().
- **Restyle Agent**: The AI can generate variants via `callRestyleAgent`, which updates visual properties without changing the data mapping [src/app/restyle.ts:88-105]().

Sources: [src/components/ComponentType.tsx:210-236](), [src/views/EncodingShelfCard.tsx:42-42]()

---

# Page: Data Provenance and Derivation

# Data Provenance and Derivation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/dfSlice.tsx](src/app/dfSlice.tsx)
- [src/views/DataThread.tsx](src/views/DataThread.tsx)
- [src/views/DataThreadCards.tsx](src/views/DataThreadCards.tsx)
- [src/views/VisualizationView.tsx](src/views/VisualizationView.tsx)

</details>



## Purpose and Scope

This page documents how Data Formulator tracks the complete history and lineage of derived tables. Every table created through AI-powered transformation or data manipulation maintains a full record of its origin, including source tables, transformation code, LLM conversations, and semantic explanations. This provenance system enables reproducibility, refresh propagation, and lineage visualization.

For information about the AI agents that generate transformation code, see [Unified Analyst Agent](#6.2). For details on how lineage is visualized in the UI, see [Data Thread Visualization](#4.2).

---

## Core Data Structure: The `derive` Property

Every derived table in Data Formulator contains a `derive` property that captures complete provenance information. Base tables (loaded from files, databases, or extractions) have no `derive` property, while transformed tables maintain this metadata throughout their lifetime.

### Derive Structure Components

The `derive` object contains five key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `source` | `string[]` | Array of parent table IDs that were inputs to the transformation |
| `code` | `string` | The SQL or Python code that produced this table |
| `dialog` | `ChatMessage[]` | Complete LLM conversation history including prompts and responses |
| `explanation` | `DeriveExplanation` | Semantic explanations with code concepts and natural language descriptions |
| `trigger` | `Trigger` | Context about what initiated this derivation (user action, chart, etc.) |

```mermaid
graph TB
    DictTable["DictTable (src/components/ComponentType.ts)"]
    DictTable --> id["id: string"]
    DictTable --> displayId["displayId: string"]
    DictTable --> rows["rows: any[]"]
    DictTable --> names["names: string[]"]
    DictTable --> derive["derive?: DeriveInfo"]
    
    derive --> source["source: string[]"]
    derive --> code["code: string"]
    derive --> dialog["dialog: ChatMessage[]"]
    derive --> explanation["explanation: DeriveExplanation"]
    derive --> trigger["trigger: Trigger"]
    
    trigger --> triggerTableId["tableId: string"]
    trigger --> resultTableId["resultTableId: string"]
    trigger --> instruction["instruction: string"]
    trigger --> chart["chart?: Chart"]
```

**Diagram: DictTable structure with derive property showing complete provenance metadata**

Sources: [src/components/ComponentType.ts:1-50](), [src/app/dfSlice.tsx:7-47]()

---

## Derivation Metadata Captured

### Source Table References

The `source` array maintains all parent table IDs, enabling multi-table joins and transformations. When a derived table is created, the system records every input table. The `derive.source` field is used during refresh operations to identify which inputs must be gathered to re-run a transformation [src/views/DataThread.tsx:820-830]().

### Transformation Code

The `code` property stores the exact SQL or Python code executed to produce the derived table. This enables:

1. **Re-execution** - Running the same transformation when source data changes [src/views/DataThread.tsx:830-850]().
2. **Inspection** - Users can view the exact logic that produced results in the `CodeExplanationCard` [src/views/VisualizationView.tsx:95-97]().
3. **Debugging** - Understanding failures or unexpected results via the agent's error repair loop.

### LLM Conversation Dialog

The `dialog` array preserves the complete conversation between the user and the AI agent. This is stored as `ChatMessage[]` in the `derive` object [src/components/ComponentType.ts:1-50]().

### Semantic Explanations

The `explanation` object contains metadata generated by the `CodeExplanationAgent`. This includes concept explanations which are extracted and displayed in the UI using `extractConceptExplanations` [src/views/VisualizationView.tsx:95-97]().

### Trigger Context

The `trigger` object captures the specific circumstances that initiated the derivation:

```mermaid
graph LR
    Trigger["Trigger (src/components/ComponentType.ts)"]
    Trigger --> tableId["tableId: Source table for step"]
    Trigger --> resultTableId["resultTableId: New derived table ID"]
    Trigger --> instruction["instruction: User NL prompt"]
    Trigger --> chart["chart?: Intermediate chart config"]
```

**Diagram: Trigger structure capturing derivation initiation context**

The `chart` property stores the intermediate chart configuration that was being worked on when the derivation was triggered, allowing users to see the visualization intent behind each transformation step [src/components/ComponentType.ts:1-50]().

---

## Lineage Chain Representation

Tables form directed acyclic graphs (DAGs) through their parent-child relationships. The system uses the `derive.source` array and the `trigger.tableId` to construct lineage chains.

### Parent-Child Relationships

```mermaid
graph TB
    BaseTable["Base Table (no derive)"]
    
    Derived1["Derived Table 1<br/>source: [Base]"]
    
    Derived2["Derived Table 2<br/>source: [Derived1]"]
    
    Join["Derived Join Table<br/>source: [Base, Derived2]"]
    
    BaseTable --> Derived1
    Derived1 --> Derived2
    BaseTable --> Join
    Derived2 --> Join
```

**Diagram: Example lineage DAG showing multi-parent derivations**

### Walking the Lineage Chain

The `getTriggers()` utility function recursively walks parent relationships to build the complete derivation chain [src/app/utils.tsx:28-28]().

This function:
1. Starts at the target table.
2. Extracts its `derive.trigger`.
3. Finds the parent table referenced by `trigger.tableId`.
4. Recursively gets triggers from the parent.
5. Returns the ordered chain from root to leaf.

Sources: [src/app/utils.tsx:28-28](), [src/views/DataThread.tsx:709-710]()

---

## Anchoring: Marking Stable Checkpoints

Tables can be marked as **anchored** to designate them as stable intermediate results.

### 1. Lineage Traversal Control
Anchored tables stop the `getTriggers()` traversal, simplifying the lineage display and treating the anchored table as an effective "base" for downstream derivations [src/views/DataThread.tsx:1830-1850]().

### 2. Visual Thread Organization
The `DataThread` component uses anchoring to organize derivation chains into separate threads. An anchored table starts a new thread grouping by generating a new `groupId` [src/views/DataThread.tsx:1834-1840]().

### 3. Deletion Protection
Tables with descendants cannot be manually unanchored in certain UI states to ensure lineage integrity [src/views/DataThread.tsx:1066-1073]().

Sources: [src/views/DataThread.tsx:1828-1850](), [src/app/dfSlice.tsx:166-200]()

---

## Refresh Propagation Through Lineage

When source data changes, Data Formulator automatically refreshes all dependent derived tables by re-executing their transformation code via the `/api/agent/refresh-derived-data` endpoint [src/views/DataThread.tsx:840-850]().

### Refresh Mechanism

```mermaid
graph TB
    SourceRefresh["Source table refreshed"]
    SourceRefresh --> UpdateSource["dfActions.updateTableRows"]
    UpdateSource --> FindDerived["Find children via derive.source"]
    
    subgraph PropagationLoop["Loop for each derived table"]
        GatherParents["Gather parent rows"]
        FetchRefresh["POST /api/agent/refresh-derived-data"]
        UpdateDerived["dfActions.updateTableRows"]
        RecurseChildren["Recurse for descendants"]
    end
    
    FindDerived --> PropagationLoop
```

**Diagram: Refresh propagation algorithm traversing the lineage DAG**

Sources: [src/views/DataThread.tsx:810-872](), [src/views/DataThread.tsx:874-905]()

---

## Lineage Visualization in DataThread

The `DataThread` component renders the complete lineage as a visual thread diagram.

### Thread Organization

Tables are organized into **threads** based on their lineage. If a table has no parent, it is assigned to `ROOTLESS_THREAD_ID` [src/components/ComponentType.ts:7-7]().

```typescript
// Thread grouping logic in DataThread.tsx
let leafTableGroups = regularLeafTables.reduce((groups, leafTable) => {
    const triggers = getTriggers(leafTable, tables);
    const immediateParentTableId = triggers.length > 0 
        ? triggers[triggers.length - 1].tableId 
        : 'root';
    
    let groupId = immediateParentTableId + (leafTable.anchored ? ('-' + leafTable.id) : '');
    // ...
}, {});
```

Sources: [src/views/DataThread.tsx:1828-1850]()

### Visual Elements

The lineage is rendered using several specialized card components:
- `buildTableCard`: Renders the main table node [src/views/DataThreadCards.tsx:68-68]().
- `buildTriggerCard`: Renders the transformation step between tables [src/views/DataThreadCards.tsx:174-182]().
- `buildTableRefChip`: Renders a pointer to a table whose main card is elsewhere [src/views/DataThreadCards.tsx:133-140]().

### Highlighting and Navigation

The UI provides navigation features such as `setFocused` which updates the global state to highlight specific tables or charts in the lineage [src/views/DataThreadCards.tsx:151-152]().

Sources: [src/views/DataThread.tsx:1732-1755](), [src/views/DataThreadCards.tsx:1-200]()

---

## Backend Provenance Storage

### Session-Based Isolation
Provenance data is stored in session-specific DuckDB databases. The `WorkspaceManager` manages these sessions, ensuring that transformation code and results are isolated [src/app/dfSlice.tsx:78-78]().

### Code Execution Sandbox
When refreshing derived tables, the transformation code is re-executed in a sandboxed environment via the `refresh-derived-data` endpoint. This endpoint takes `input_tables` and `code` as parameters [src/views/DataThread.tsx:840-850]().

Sources: [src/views/DataThread.tsx:840-850](), [src/app/dfSlice.tsx:70-103]()

---

## Summary

Data Formulator's provenance system provides complete traceability from base tables through transformation chains to final visualizations. This enables reproducibility, transparency, and automatic updates through dependency chains.

Sources: [src/views/DataThread.tsx](), [src/app/dfSlice.tsx](), [src/components/ComponentType.ts](), [src/views/DataThreadCards.tsx]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/dev-guides-first.mdc](.cursor/rules/dev-guides-first.mdc)
- [.cursor/rules/i18n-no-hardcoded-strings.mdc](.cursor/rules/i18n-no-hardcoded-strings.mdc)
- [.cursor/skills/error-handling/SKILL.md](.cursor/skills/error-handling/SKILL.md)
- [.cursor/skills/language-injection/SKILL.md](.cursor/skills/language-injection/SKILL.md)
- [CODESPACES.md](CODESPACES.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)
- [yarn.lock](yarn.lock)

</details>



This guide provides technical information for developers who want to contribute to Data Formulator, extend its functionality, or understand its internal architecture. It covers development environment setup, code organization, development workflows, and extension patterns.

For installation and configuration instructions for end users, see [Installation](#2.1) and [Configuration](#2.3). For API documentation, see [Frontend Utilities](#9.1) and [Backend HTTP Routes](#9.2).

---

## Development Environment Overview

Data Formulator is a full-stack application with a React frontend and a Flask backend. Development typically involves running a Vite dev server alongside the Python backend.

```mermaid
graph TB
    subgraph "Development Machine"
        subgraph "Frontend Environment [Yarn + Vite]"
            ViteDev["Vite Dev Server<br/>'yarn start'<br/>Port 5173"]
            SourceTS["TypeScript Source<br/>src/"]
            Vitest["Vitest<br/>'yarn test'"]
        end
        
        subgraph "Backend Environment [uv + Flask]"
            FlaskDev["Flask Server<br/>'uv run data_formulator --dev'<br/>Port 5567"]
            PythonSrc["Python Source<br/>py-src/data_formulator/"]
            Pytest["Pytest<br/>'uv run pytest'"]
        end
    end
    
    subgraph "Browser"
        ReactApp["React UI<br/>http://localhost:5173"]
    end
    
    SourceTS --> ViteDev
    ViteDev --> ReactApp
    ReactApp --> FlaskDev
    FlaskDev --> PythonSrc
```

**Sources:** [DEVELOPMENT.md:10-80](), [package.json:89-95](), [pyproject.toml:102-110]()

---

## Technology Stack and Dependencies

The project uses a modern JavaScript/TypeScript stack for the frontend and Python for the backend.

### Frontend Dependencies

| Category | Key Packages | Purpose |
|----------|--------------|---------|
| **Framework** | `react`, `react-dom` | Core UI framework |
| **State Management** | `@reduxjs/toolkit`, `react-redux`, `redux-persist` | Centralized state with persistence |
| **UI Library** | `@mui/material`, `@mui/icons-material` | Material Design components |
| **Visualization** | `vega`, `vega-lite`, `flint-chart` | Declarative charts and Flint engine |
| **Rich Text** | `@tiptap/core`, `react-markdown` | Report editing and rendering |
| **Build Tool** | `vite`, `vitest` | Fast development and testing |

**Sources:** [package.json:17-88](), [package.json:108-135]()

### Backend Dependencies

| Category | Key Packages | Purpose |
|----------|--------------|---------|
| **Web Server** | `flask`, `flask-cors` | Web server framework |
| **Data Engine** | `duckdb`, `pandas`, `pyarrow` | SQL engine and data manipulation |
| **AI Integration** | `litellm`, `openai` | Unified LLM interface |
| **Security** | `PyJWT`, `azure-identity` | Auth and identity management |
| **Sandbox** | `playwright` (optional) | Headless browser for data loading |

**Sources:** [pyproject.toml:23-78]()

---

## Project Structure and Code Organization

The codebase is split between `src/` (TypeScript frontend) and `py-src/` (Python backend).

```mermaid
graph LR
    subgraph "Repository Root"
        direction TB
        Frontend["src/<br/>React Components & Redux"]
        Backend["py-src/data_formulator/<br/>Flask Routes & AI Agents"]
        Sandbox["py-src/data_formulator/sandbox/<br/>Code Execution"]
        Docs["docs/dev-guides/<br/>Technical Specs"]
    end

    subgraph "Key Code Entities"
        AnalystAgent["AnalystAgent<br/>agents/analyst_agent.py"]
        DFSlice["dfSlice<br/>store/dfSlice.ts"]
        DBManager["DBManagerPane<br/>components/DBManagerPane.tsx"]
        ExternalLoader["ExternalDataLoader<br/>data_loader/external_data_loader.py"]
    end
```

**Sources:** [pyproject.toml:85-91](), [DEVELOPMENT.md:203](), [.cursor/rules/dev-guides-first.mdc:11-30]()

---

## Development Workflow

### Local Setup and Execution
The project recommends using `uv` for Python dependency management. Developers typically run the backend in `--dev` mode to serve API requests while the frontend runs via Vite for hot-reloading.

For detailed setup instructions, see [Local Development Setup](#8.1).

### Build and Deployment
Production builds involve bundling the frontend into the Python package's `dist` folder and then creating a Python wheel. Desktop versions are packaged using PyInstaller.

For build steps and CI/CD details, see [Building and Deployment](#8.2).

### Frontend Conventions
The frontend strictly follows an i18n-first approach (no hardcoded strings) and uses Redux Toolkit for all state management.

For UI patterns and i18n rules, see [Frontend Development](#8.3).

**Sources:** [DEVELOPMENT.md:99-140](), [.cursor/rules/i18n-no-hardcoded-strings.mdc:1-9]()

---

## Extension Points

### Data Connectors
Data Formulator can be extended to support new databases or APIs by implementing the `ExternalDataLoader` interface. This allows the system to browse catalogs and fetch data into the session DuckDB.

For a tutorial on adding loaders, see [Adding External Data Loaders](#8.4).

### AI Agents and Skills
The system uses a unified `AnalystAgent` framework. Developers can add new capabilities by defining "Skills"—combinations of a `SKILL.md` prompt, `tools.json` definitions, and Python implementations.

For instructions on creating new agent skills, see [Adding New AI Agents and Skills](#8.5).

**Sources:** [pyproject.toml:98-100](), [.cursor/rules/dev-guides-first.mdc:18-26]()

---

## Core Development Principles

1.  **Safety First**: AI-generated code must run in a sandbox. The default `local` sandbox uses audit hooks, while the `docker` sandbox provides full container isolation. [DEVELOPMENT.md:180-195]()
2.  **Unified Protocol**: All AI agents and data loaders follow the NDJSON streaming protocol for real-time UI updates. [.cursor/skills/error-handling/SKILL.md:33-49]()
3.  **Language Neutrality**: Prompts are dynamically injected with language instructions based on the user's UI settings to ensure multi-lingual support. [.cursor/skills/language-injection/SKILL.md:13-25]()
4.  **Documentation Sync**: Any change to cross-cutting conventions must be reflected in the `docs/dev-guides/` directory. [.cursor/rules/dev-guides-first.mdc:33-56]()

**Sources:** [DEVELOPMENT.md:180-203](), [.cursor/rules/dev-guides-first.mdc:1-70]()

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/path-safety.mdc](.cursor/rules/path-safety.mdc)
- [.cursor/skills/path-safety/SKILL.md](.cursor/skills/path-safety/SKILL.md)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.python-version](.python-version)
- [CODESPACES.md](CODESPACES.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [package.json](package.json)
- [public/screenshot-stock-price-live.webp](public/screenshot-stock-price-live.webp)
- [pyproject.toml](pyproject.toml)
- [tests/backend/README.md](tests/backend/README.md)
- [tests/frontend/README.md](tests/frontend/README.md)
- [tests/frontend/setup.ts](tests/frontend/setup.ts)
- [tests/frontend/unit/app/dfSelectors.test.ts](tests/frontend/unit/app/dfSelectors.test.ts)
- [tests/frontend/unit/data/resolveExcelCellValue.test.ts](tests/frontend/unit/data/resolveExcelCellValue.test.ts)
- [tests/test_plan.md](tests/test_plan.md)
- [uv.lock](uv.lock)
- [vitest.config.ts](vitest.config.ts)
- [yarn.lock](yarn.lock)

</details>



This page provides technical instructions for setting up a complete development environment for Data Formulator. The project uses a modern toolchain including **uv** for Python backend management and **yarn** for the React frontend.

---

## Prerequisites

Data Formulator requires the following toolchains for local development:

| Tool | Version | Purpose |
|------|---------|---------|
| **Python** | ≥ 3.11 | Backend Flask server, AI agents, DuckDB integration. [pyproject.toml:9]() |
| **Node.js** | ≥ 18.x | Frontend build system (Vite), package management. [.devcontainer/devcontainer.json:11]() |
| **uv** | Latest | Recommended Python package and environment manager. [DEVELOPMENT.md:8]() |
| **Yarn** | Latest | JavaScript dependency management. [DEVELOPMENT.md:7]() |

---

## Backend Setup (Python)

The backend is a Flask application located in `py-src/`. It manages data transformations, AI agent coordination, and DuckDB session storage.

### 1. Environment Initialization
The recommended way to set up the backend is using `uv`, which provides faster installation and reproducible builds via `uv.lock`.

```bash
# Sync dependencies and create a virtual environment (.venv)
uv sync

# Run the full application (automatically builds/serves frontend)
uv run data_formulator

# Run in development mode (backend only, for frontend development)
uv run data_formulator --dev
```
**Sources:** [DEVELOPMENT.md:16-19](), [uv.lock:1-9]()

### 2. Configuration & API Keys
Data Formulator uses `python-dotenv` to load configurations. Copy `.env.template` to `.env` and configure your LLM providers.

*   **LLM Providers:** Set `{PROVIDER}_ENABLED=true` and `{PROVIDER}_API_KEY=...` (e.g., `OPENAI_API_KEY`). [DEVELOPMENT.md:41]()
*   **Sandbox Settings:** Configure `SANDBOX=local` (default) or `SANDBOX=docker`. [DEVELOPMENT.md:184-187]()

### 3. Key Backend Dependencies
| Package | Role |
|---------|------|
| `flask` | Web framework and routing. [pyproject.toml:25]() |
| `litellm` | Unified interface for OpenAI, Anthropic, Azure, etc. [pyproject.toml:34]() |
| `duckdb` | In-process SQL engine for session data. [pyproject.toml:36]() |
| `pandas` | Dataframe manipulation for agents. [pyproject.toml:24]() |

---

## Frontend Setup (TypeScript/React)

The frontend is a React application built with Vite, located in the root `src/` directory.

### 1. Install Dependencies
```bash
yarn install
```
**Sources:** [DEVELOPMENT.md:65](), [yarn.lock:1-36]()

### 2. Development Workflow
To develop the frontend with Hot Module Replacement (HMR):
1.  **Start Backend:** `uv run data_formulator --dev` (Starts Flask on port 5567).
2.  **Start Frontend:** `yarn start` (Starts Vite on port 5173).
3.  **Access:** Open `http://localhost:5173`. Vite proxies API requests to the backend.

**Sources:** [DEVELOPMENT.md:72-79](), [package.json:91]()

---

## DevContainer Setup

For a zero-install experience, Data Formulator provides a `.devcontainer` configuration. This is ideal for GitHub Codespaces or VS Code Remote Containers.

### DevContainer Data Flow
The container pre-installs Node.js 18, Python 3.11, and `uv`.

```mermaid
graph TD
    subgraph "DevContainer (Bullseye)"
        PostCreate["postCreateCommand"]
        NPM["npm install & build"]
        UVSync["uv sync"]
        Run["uv run data_formulator"]
        
        PostCreate --> NPM
        NPM --> UVSync
        UVSync --> Run
    end
    
    Port5173["Port 5173 (Vite)"]
    Port5000["Port 5000 (Flask)"]
    
    Run -.-> Port5173
    Run -.-> Port5000
```
**Sources:** [.devcontainer/devcontainer.json:6-21](), [CODESPACES.md:7-19]()

---

## Testing

The project maintains a comprehensive test suite for both backend and frontend.

### 1. Backend Testing (pytest)
Backend tests are organized by concern (unit, security, integration) in the `tests/backend/` directory.

```bash
# Run all backend tests
pytest

# Run specific security tests
pytest tests/backend/security/test_sandbox_security.py
```
**Key Backend Test Entities:**
*   `test_sandbox_security.py`: Verifies audit hooks block file writes and process execution. [tests/test_plan.md:118-122]()
*   `test_auth.py`: Validates identity extraction and namespace isolation. [tests/test_plan.md:103-109]()

### 2. Frontend Testing (vitest)
Frontend tests use Vitest and React Testing Library.

```bash
# Run frontend tests
yarn test

# Watch mode
yarn test:watch
```
**Key Frontend Test Entities:**
*   `dfSelectors.test.ts`: Tests Redux state logic, specifically `getActiveModel`. [tests/frontend/unit/app/dfSelectors.test.ts:22-117]()
*   `safeCellRender.test.tsx`: Ensures component rendering safety. [tests/frontend/README.md:17]()

**Sources:** [package.json:93-94](), [tests/test_plan.md:48-55](), [tests/backend/README.md:3-18]()

---

## Code Entity Mapping

The following diagram bridges the high-level system components to specific code entities involved in the development environment.

### Development Service Mapping
```mermaid
graph LR
    subgraph "Frontend Space (Vite/Vitest)"
        ViteConfig["vite.config.ts"]
        PackageJson["package.json"]
        VitestConfig["vitest.config.ts"]
        DFSlice["src/app/dfSlice.ts"]
        
        PackageJson -- "defines scripts" --> ViteConfig
        VitestConfig -- "configures" --> Vitest["vitest"]
    end

    subgraph "Backend Space (uv/pytest)"
        PyProject["pyproject.toml"]
        UVLock["uv.lock"]
        Conftest["tests/conftest.py"]
        RunApp["data_formulator:run_app"]
        
        PyProject -- "manages deps" --> UVLock
        PyProject -- "entry point" --> RunApp
        Conftest -- "sets path" --> Pytest["pytest"]
    end

    ViteConfig -- "proxies to" --> RunApp
```
**Sources:** [package.json:89-95](), [pyproject.toml:102-110](), [tests/test_plan.md:17](), [DEVELOPMENT.md:72-79]()

### Sandbox and Security Entities
```mermaid
graph TD
    subgraph "Natural Language Concept"
        CodeExecution["Code Execution Sandbox"]
        PathSafety["Path Traversal Protection"]
        Identity["User Identity"]
    end

    subgraph "Code Entity Space"
        LocalSandbox["LocalSubprocessSandbox"]
        DockerSandbox["DockerSandbox"]
        ConfinedDir["data_formulator.utils.path_utils.ConfinedDir"]
        AuthExtractor["data_formulator.auth.get_identity"]
        
        CodeExecution --> LocalSandbox
        CodeExecution --> DockerSandbox
        PathSafety --> ConfinedDir
        Identity --> AuthExtractor
    end
```
**Sources:** [DEVELOPMENT.md:182-195](), [tests/test_plan.md:118-122](), [tests/test_plan.md:151-155](), [tests/test_plan.md:103-109]()

---

# Page: Building and Deployment

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/desktop-build.yml](.github/workflows/desktop-build.yml)
- [.github/workflows/python-build.yml](.github/workflows/python-build.yml)
- [Dockerfile](Dockerfile)
- [eslint.config.js](eslint.config.js)
- [packaging/data_formulator_desktop.spec](packaging/data_formulator_desktop.spec)
- [py-src/data_formulator/desktop.py](py-src/data_formulator/desktop.py)
- [py-src/data_formulator/sandbox/Dockerfile.sandbox](py-src/data_formulator/sandbox/Dockerfile.sandbox)
- [src/app/layout.ts](src/app/layout.ts)
- [src/app/tokens.ts](src/app/tokens.ts)
- [tests/frontend/unit/app/rehydrateBackfill.test.ts](tests/frontend/unit/app/rehydrateBackfill.test.ts)
- [vite.config.ts](vite.config.ts)

</details>



This document covers the build processes, continuous integration/continuous deployment (CI/CD) pipeline, and deployment strategies for the Data Formulator system. It explains how the frontend and backend components are built, packaged as Python artifacts, distributed as desktop applications, and containerized.

## Build Process Overview

Data Formulator uses a dual-build approach that separately compiles the React frontend and packages the Python backend. The frontend build output is embedded into the Python package, enabling single-command installation via `pip` or packaging into a standalone desktop executable via PyInstaller.

```mermaid
graph TD
    subgraph "Frontend_Source"
        TSX["src/**/*.tsx<br/>React Components"]
        TS["src/**/*.ts<br/>TypeScript Logic"]
        ViteConfig["vite.config.ts"]
    end
    
    subgraph "Backend_Source"
        FlaskApp["py-src/data_formulator/app.py"]
        DesktopApp["py-src/data_formulator/desktop.py"]
        PyProject["pyproject.toml"]
    end
    
    subgraph "Build_Tools"
        ViteBuild["yarn build<br/>(Vite)"]
        UVBuild["uv build<br/>(Python Artifacts)"]
        PyInst["pyinstaller<br/>(Desktop Build)"]
    end
    
    subgraph "Build_Outputs"
        FrontendDist["py-src/data_formulator/dist/"]
        WheelPkg["dist/*.whl"]
        DesktopExe["dist/Data Formulator.exe<br/>dist/Data Formulator.app"]
    end
    
    TSX --> ViteBuild
    TS --> ViteBuild
    ViteConfig --> ViteBuild
    ViteBuild --> FrontendDist
    
    FrontendDist --> UVBuild
    PyProject --> UVBuild
    UVBuild --> WheelPkg
    
    FrontendDist --> PyInst
    DesktopApp --> PyInst
    PyInst --> DesktopExe
```

**Build Architecture**

The frontend build is configured to output directly into the Python source tree at `py-src/data_formulator/dist` [vite.config.ts:24](), which is then included in the Python distribution.

Sources: [vite.config.ts:23-25](), [.github/workflows/python-build.yml:33-38]()

## Frontend Build Process

The frontend uses **Vite** for fast compilation and **Rollup** for production bundling.

### Build Configuration

Vite is configured to perform aggressive code splitting to optimize loading performance. The configuration in [vite.config.ts:30-41]() defines manual chunks for major dependency groups:
- `vendor-react`: Core React and Redux libraries.
- `vendor-mui`: Material-UI components and styles.
- `vendor-vega`: Vega-Lite and visualization engines.
- `vendor-d3`: D3 utility libraries.
- `vendor-editor`: Code editing and formatting (Prism, Prettier).

### Build Commands

The build is typically executed via:
```bash
yarn build
```
This runs `vite build`, producing a single main entry point `DataFormulator.js` [vite.config.ts:27]() and hashed assets.

Sources: [vite.config.ts:1-57](), [.github/workflows/python-build.yml:35-36]()

## Backend and Package Distribution

Data Formulator uses `uv` for modern Python dependency management and building.

### Python Artifacts

The CI pipeline runs `uv build` to generate standard Python distribution formats [.github/workflows/python-build.yml:38]():
1. **Wheel (.whl)**: A built distribution format that includes the compiled frontend.
2. **Source Distribution (.tar.gz)**: The raw source package.

### PyPI Deployment

Deployment to PyPI is automated via GitHub Actions. It uses **Trusted Publishing** (OIDC) [.github/workflows/python-build.yml:13-15]() to securely upload artifacts without requiring long-lived secret tokens. The deployment is triggered when a commit message contains the `[deploy]` tag [.github/workflows/python-build.yml:51]().

Sources: [.github/workflows/python-build.yml:1-64]()

## Desktop Application Packaging

For users who prefer a standalone application, Data Formulator is packaged using **PyInstaller**.

### Desktop Specification

The build is controlled by `packaging/data_formulator_desktop.spec`. Key implementation details include:
- **Resource Collection**: It collects specific skills (`SKILL.md`, `tools.json`) and data loader guides [packaging/data_formulator_desktop.spec:15-22]().
- **Dependency Bundling**: It explicitly collects modules for `litellm`, `azure.identity`, `duckdb`, and `webview` [packaging/data_formulator_desktop.spec:26-39]().
- **Windows Runtime Fix**: A specialized function `_configure_windows_runtime` ensures that `Python.Runtime.dll` (for `pythonnet`) is bundled as DATA rather than a native BINARY to prevent loading failures in the WinForms backend [packaging/data_formulator_desktop.spec:79-96]().

### Desktop Coordination

The desktop application includes a coordination mechanism in `py-src/data_formulator/desktop.py` to ensure only one instance runs at a time:
- **Single Instance Claim**: Uses a local socket on port `49731` (default) to detect existing instances [py-src/data_formulator/desktop.py:13-46]().
- **Activation**: If a new instance is launched while one is already running, it signals the existing instance to `restore()` and `show()` its window [py-src/data_formulator/desktop.py:29-38](), then exits.
- **Startup Spinner**: Displays a "Loading Data Formulator..." HTML splash screen while the Flask backend initializes [py-src/data_formulator/desktop.py:97-141]().

Sources: [packaging/data_formulator_desktop.spec:1-149](), [py-src/data_formulator/desktop.py:1-161](), [.github/workflows/desktop-build.yml:60-61]()

## Docker Deployment

Data Formulator provides a multi-stage `Dockerfile` for containerized deployment.

### Container Architecture

1. **Stage 1 (frontend-builder)**: Uses `node:20-slim` to run `yarn build` [Dockerfile:7-19]().
2. **Stage 2 (runtime)**: Uses `python:3.11-slim`. It copies the built frontend from Stage 1 into the Python package directory [Dockerfile:51]().
3. **Security**: Runs as a non-root `appuser` [Dockerfile:36-58]().
4. **Data Persistence**: Workspace data is stored in a deterministic path `/home/appuser/.data_formulator` [Dockerfile:42]().

### Sandbox Isolation

A separate `Dockerfile.sandbox` provides a minimal Python environment for executing AI-generated transformation code in isolation [py-src/data_formulator/sandbox/Dockerfile.sandbox:1-29](). It includes `pandas`, `numpy`, and `duckdb` but runs as a restricted `sandbox` user [py-src/data_formulator/sandbox/Dockerfile.sandbox:26-27]().

Sources: [Dockerfile:1-68](), [py-src/data_formulator/sandbox/Dockerfile.sandbox:1-29]()

## CI/CD Workflows

### Python Build Workflow (`python-build.yml`)
- **Triggers**: Push/PR to `main` [.github/workflows/python-build.yml:6-10]().
- **Tasks**: Frontend build, Python artifact creation, artifact validation via `twine check` [.github/workflows/python-build.yml:33-40]().
- **Publishing**: Pushes to PyPI if `[deploy]` is in the commit message [.github/workflows/python-build.yml:51]().

### Desktop Build Workflow (`desktop-build.yml`)
- **Matrix**: Builds for Windows x64 and macOS [.github/workflows/desktop-build.yml:23-31]().
- **Self-Test**: Executes a startup test (`DF_DESKTOP_SELF_TEST`) to ensure the packaged app can initialize its sandbox and internal modules before archiving [.github/workflows/desktop-build.yml:63-78]().
- **Release**: Automatically attaches `.zip` archives to GitHub Releases when a tag is pushed [.github/workflows/desktop-build.yml:103-124]().

Sources: [.github/workflows/python-build.yml:1-64](), [.github/workflows/desktop-build.yml:1-124]()

---

# Page: Frontend Development

# Frontend Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/dev-guides-first.mdc](.cursor/rules/dev-guides-first.mdc)
- [.cursor/rules/i18n-no-hardcoded-strings.mdc](.cursor/rules/i18n-no-hardcoded-strings.mdc)
- [.cursor/skills/error-handling/SKILL.md](.cursor/skills/error-handling/SKILL.md)
- [.cursor/skills/language-injection/SKILL.md](.cursor/skills/language-injection/SKILL.md)
- [src/i18n/TRANSLATION_GUIDE.md](src/i18n/TRANSLATION_GUIDE.md)
- [src/i18n/locales/en/common.json](src/i18n/locales/en/common.json)
- [src/i18n/locales/en/messages.json](src/i18n/locales/en/messages.json)
- [src/i18n/locales/en/model.json](src/i18n/locales/en/model.json)
- [src/i18n/locales/zh/common.json](src/i18n/locales/zh/common.json)
- [src/i18n/locales/zh/messages.json](src/i18n/locales/zh/messages.json)
- [src/i18n/locales/zh/model.json](src/i18n/locales/zh/model.json)
- [src/views/InteractionEntryCard.tsx](src/views/InteractionEntryCard.tsx)
- [src/views/SimpleChartRecBox.tsx](src/views/SimpleChartRecBox.tsx)

</details>



This page provides guidance for frontend development in Data Formulator, covering component structure, Redux state management patterns, i18n conventions, and developer guidelines.

## 1. Frontend Technology Stack

Data Formulator's frontend is built with React 18 and TypeScript, using Redux Toolkit for state management and Material-UI for components. The build system uses Vite for fast development and optimized production builds.

### Technology Stack and Key Dependencies

```mermaid
graph TD
    subgraph "Core Framework"
        React["react@18.2.0"]
        ReactDOM["react-dom@18.2.0"]
        TypeScript["typescript@4.9.5"]
    end
    
    subgraph "State Management"
        ReduxToolkit["@reduxjs/toolkit@1.9.7"]
        ReactRedux["react-redux@8.0.4"]
        ReduxPersist["redux-persist@6.0.0"]
    end
    
    subgraph "UI Components"
        MuiMaterial["@mui/material@7.3.4"]
        MuiIcons["@mui/icons-material@7.3.4"]
        MuiLab["@mui/lab@7.0.1-beta.18"]
        EmotionReact["@emotion/react@11.14.0"]
    end
    
    subgraph "Visualization"
        Vega["vega@6.2.0"]
        VegaLite["vega-lite@6.4.1"]
        VegaEmbed["vega-embed@6.21.0"]
        ReactVega["react-vega@7.6.0"]
        D3["d3@7.3.0"]
    end
    
    subgraph "Drag and Drop"
        ReactDnD["react-dnd@16.0.1"]
        ReactDnDHTML5["react-dnd-html5-backend@16.0.1"]
    end
    
    subgraph "Build Tools"
        Vite["vite@5.4.21"]
        ViteReactPlugin["@vitejs/plugin-react-swc@3.7.0"]
        ESLint["eslint@9.15.0"]
        TypeScriptESLint["typescript-eslint@8.16.0"]
    end
    
    React --> ReactRedux
    ReactRedux --> ReduxToolkit
    React --> MuiMaterial
    React --> ReactVega
    ReactVega --> VegaLite
    VegaLite --> Vega
    VegaEmbed --> VegaLite
    React --> ReactDnD
    Vite --> ViteReactPlugin
```

Sources: [package.json:1-89]()

## 2. Component Architecture

The application follows a hierarchical component structure with clear separation of concerns. Components are organized by functionality and integrate with Redux for state management.

### Component Hierarchy

```mermaid
graph TD
    AppFC["AppFC<br/>src/app/App.tsx"]
    DataFormulatorFC["DataFormulatorFC<br/>src/views/DataFormulator.tsx"]
    VisualizationViewFC["VisualizationViewFC<br/>src/views/VisualizationView.tsx"]
    DataThread["DataThread<br/>src/views/DataThread.tsx"]
    FreeDataViewFC["FreeDataViewFC<br/>src/views/DataView.tsx"]
    ConceptShelf["ConceptShelf<br/>src/views/ConceptShelf.tsx"]
    EncodingShelfCard["EncodingShelfCard<br/>src/views/EncodingShelfCard.tsx"]
    ReportView["ReportView<br/>src/views/ReportView.tsx"]
    ModelSelectionButton["ModelSelectionButton<br/>src/views/ModelSelectionDialog.tsx"]
    UnifiedDataUploadDialog["UnifiedDataUploadDialog<br/>src/views/UnifiedDataUploadDialog.tsx"]
    SimpleChartRecBox["SimpleChartRecBox<br/>src/views/SimpleChartRecBox.tsx"]
    
    AppFC --> DataFormulatorFC
    AppFC --> ModelSelectionButton
    DataFormulatorFC --> VisualizationViewFC
    DataFormulatorFC --> DataThread
    DataFormulatorFC --> FreeDataViewFC
    DataFormulatorFC --> ReportView
    DataFormulatorFC --> UnifiedDataUploadDialog
    VisualizationViewFC --> EncodingShelfCard
    DataThread --> ConceptShelf
    DataFormulatorFC --> SimpleChartRecBox
```

Sources: [src/app/App.tsx:533-575](), [src/views/DataFormulator.tsx:1-70](), [src/views/SimpleChartRecBox.tsx:4-45]()

## 3. Redux State Management

Data Formulator uses Redux Toolkit for centralized state management with a single `dataFormulatorSlice` that manages all application state.

### Redux State Structure

```mermaid
graph TD
    DataFormulatorState["DataFormulatorState<br/>src/app/dfSlice.tsx"]
    
    subgraph "Data State"
        tables["tables: DictTable[]"]
        charts["charts: Chart[]"]
        conceptShelfItems["conceptShelfItems: FieldItem[]"]
    end
    
    subgraph "UI State"
        focusedTableId["focusedTableId: string"]
        viewMode["viewMode: 'editor' | 'report'"]
        messages["messages: Message[]"]
    end
    
    subgraph "Configuration State"
        models["models: ModelConfig[]"]
        selectedModelId["selectedModelId: string"]
        config["config: ClientConfig"]
    end
    
    DataFormulatorState --> tables
    DataFormulatorState --> charts
    DataFormulatorState --> focusedTableId
    DataFormulatorState --> viewMode
    DataFormulatorState --> models
```

Sources: [src/app/dfSlice.tsx:71-176]()

## 4. Internationalization (i18n)

Data Formulator implements a strict i18n system using `react-i18next`. **Hardcoded UI strings are prohibited** in the frontend code.

### 4.1 Implementation Rules
All user-visible text must use the `t()` function from `useTranslation` hook or the `i18n.t()` instance for non-component contexts (thunks, utilities).

- **Rule:** Never hardcode strings directly in components [ .cursor/rules/i18n-no-hardcoded-strings.mdc:9-10]().
- **Contexts:** Use `useTranslation()` in components and `i18n.t()` in thunks/helpers [ .cursor/rules/i18n-no-hardcoded-strings.mdc:30-40]().

### 4.2 Locale Files and Structure
Translations are stored in JSON files under `src/i18n/locales/{lang}/`.

| Namespace | File | Purpose |
|---|---|---|
| `common` | `common.json` | App-wide UI strings (Save, Cancel, Close) |
| `messages` | `messages.json` | Snackbar, error, and system messages |
| `model` | `model.json` | LLM configuration UI strings |
| `agent` | `messages.json` | Backend agent messages (via `message_code`) |

Sources: [src/i18n/locales/en/common.json:1-104](), [src/i18n/locales/en/messages.json:1-91](), [src/i18n/locales/en/model.json:1-85]()

### 4.3 Language Injection and Backend Messages
When the backend returns messages, they often include a `message_code`. The frontend uses `translateBackend()` to map these codes to localized strings.

```typescript
import { translateBackend } from '../app/utils';

// Usage in components
const msg = translateBackend(event.message, event.message_code, event.message_params);
```

Sources: [ .cursor/rules/i18n-no-hardcoded-strings.mdc:60-75](), [src/views/SimpleChartRecBox.tsx:28-28]()

### 4.4 Translation Architecture

```mermaid
graph LR
    subgraph "Frontend"
        Component["React Component"]
        i18nInstance["i18next Instance"]
        tFunc["t() function"]
    end
    
    subgraph "Locale Storage"
        EN["en/common.json"]
        ZH["zh/common.json"]
    end
    
    Component --> tFunc
    tFunc --> i18nInstance
    i18nInstance --> EN
    i18nInstance --> ZH
```

Sources: [src/i18n/TRANSLATION_GUIDE.md:9-34]()

## 5. Development Guidelines (Dev-Guides)

Contributors must follow established conventions documented in `docs/dev-guides/`. The `.cursor/rules/dev-guides-first.mdc` rule enforces reading these before development.

### Key Developer Guides
- **Unified Error Handling:** `docs/dev-guides/7-unified-error-handling.md` covers the `AppError` and `json_ok` protocol [ .cursor/rules/dev-guides-first.mdc:21-21]().
- **Path Safety:** `docs/dev-guides/8-path-safety.md` for backend file access [ .cursor/rules/dev-guides-first.mdc:22-22]().
- **Unified Row Limits:** `docs/dev-guides/13-unified-row-limits.md` for data loading caps [ .cursor/rules/dev-guides-first.mdc:26-26]().

### Error Handling Pattern
The frontend uses a unified error handling system. Errors from `apiRequest()` or `streamRequest()` should be passed to `handleApiError()`.

```mermaid
sequenceDiagram
    participant FE as Frontend (apiClient.ts)
    participant BE as Backend (error_handler.py)
    
    FE->>BE: apiRequest(url)
    alt Success
        BE-->>FE: HTTP 200 {"status": "success", "data": ...}
    else Business Error
        BE-->>FE: HTTP 200 {"status": "error", "error": {"code", "message"}}
    end
    FE->>FE: handleApiError(e, 'ComponentName')
```

Sources: [ .cursor/skills/error-handling/SKILL.md:14-31](), [ .cursor/skills/error-handling/SKILL.md:131-144]()

## 6. Interaction Components

### 6.1 SimpleChartRecBox
The `SimpleChartRecBox` is a key component for agent interaction, providing a text input for natural language commands and showing the agent's progress via an overlay.

- **Agent Overlay:** Displays the current step of the agent's plan using `AgentWorkingOverlay` [src/views/SimpleChartRecBox.tsx:90-121]().
- **Starter Chips:** Provides suggested questions for the user [src/views/SimpleChartRecBox.tsx:67-88]().

### 6.2 InteractionEntryCard
Visualizes the conversation history between the user and the agent.

- **Plan Steps:** Uses `PlanStepsView` to show the agent's internal reasoning steps with icons (Terminal, Search, AutoGraph) [src/views/InteractionEntryCard.tsx:110-135]().
- **Markdown Rendering:** Renders agent prose using `CompactMarkdown` with `remark-gfm` support [src/views/InteractionEntryCard.tsx:138-152]().

Sources: [src/views/SimpleChartRecBox.tsx:105-121](), [src/views/InteractionEntryCard.tsx:28-39]()

---

# Page: Adding External Data Loaders

# Adding External Data Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-src/data_formulator/data_connector.py](py-src/data_formulator/data_connector.py)
- [py-src/data_formulator/data_loader/__init__.py](py-src/data_formulator/data_loader/__init__.py)
- [py-src/data_formulator/data_loader/athena_data_loader.py](py-src/data_formulator/data_loader/athena_data_loader.py)
- [py-src/data_formulator/data_loader/azure_blob_data_loader.py](py-src/data_formulator/data_loader/azure_blob_data_loader.py)
- [py-src/data_formulator/data_loader/bigquery_data_loader.py](py-src/data_formulator/data_loader/bigquery_data_loader.py)
- [py-src/data_formulator/data_loader/external_data_loader.py](py-src/data_formulator/data_loader/external_data_loader.py)
- [py-src/data_formulator/data_loader/kusto_data_loader.py](py-src/data_formulator/data_loader/kusto_data_loader.py)
- [py-src/data_formulator/data_loader/mongodb_data_loader.py](py-src/data_formulator/data_loader/mongodb_data_loader.py)
- [py-src/data_formulator/data_loader/mssql_data_loader.py](py-src/data_formulator/data_loader/mssql_data_loader.py)
- [py-src/data_formulator/data_loader/mysql_data_loader.py](py-src/data_formulator/data_loader/mysql_data_loader.py)
- [py-src/data_formulator/data_loader/postgresql_data_loader.py](py-src/data_formulator/data_loader/postgresql_data_loader.py)
- [py-src/data_formulator/data_loader/s3_data_loader.py](py-src/data_formulator/data_loader/s3_data_loader.py)
- [requirements.txt](requirements.txt)
- [src/views/DataSourceSidebar.tsx](src/views/DataSourceSidebar.tsx)

</details>



## Purpose and Scope

This document provides a technical guide for implementing new external data loaders in Data Formulator. The system uses a plugin-based architecture where loaders inherit from the `ExternalDataLoader` abstract base class. This enables seamless integration with the frontend UI for catalog browsing, authentication, and data ingestion into the local DuckDB session.

## Data Loader Architecture Overview

The data loader system follows a provider pattern. Each loader implementation encapsulates the logic for connecting to a specific source (e.g., PostgreSQL, Kusto, S3), enumerating its catalog, and fetching data as PyArrow tables.

**Diagram: External Data Loader Architecture**

```mermaid
graph TB
    subgraph "Base Layer"
        ABC["ExternalDataLoader<br/>(Abstract Base Class)"]
    end
    
    subgraph "Implementations"
        PG["PostgreSQLDataLoader"]
        MS["MySQLDataLoader"]
        KU["KustoDataLoader"]
        BQ["BigQueryDataLoader"]
        ATH["AthenaDataLoader"]
        BLOB["AzureBlobDataLoader"]
        PLUG["Custom Plugin Loader"]
    end
    
    subgraph "Management & Discovery"
        Registry["data_loader/__init__.py<br/>(DATA_LOADERS registry)"]
        Connector["DataConnector<br/>(Flask Blueprint Generator)"]
    end
    
    subgraph "Frontend UI"
        Sidebar["DataSourceSidebar.tsx"]
        Tree["VirtualizedCatalogTree.tsx"]
    end
    
    ABC -.->|inherits| PG
    ABC -.->|inherits| KU
    ABC -.->|inherits| PLUG
    
    PG --> Registry
    KU --> Registry
    PLUG --> Registry
    
    Registry --> Connector
    Connector --> Sidebar
    Sidebar --> Tree
```

**Sources:** [py-src/data_formulator/data_loader/external_data_loader.py:54-142](), [py-src/data_formulator/data_loader/__init__.py:62-78](), [py-src/data_formulator/data_connector.py:11-20]()

## The ExternalDataLoader Interface

All custom loaders must inherit from `ExternalDataLoader` [py-src/data_formulator/data_loader/external_data_loader.py:54](). The interface defines several lifecycle methods for parameter discovery, authentication, and data retrieval.

### Core Interface Methods

| Method | Role | Context |
| :--- | :--- | :--- |
| `list_params()` | Returns list of UI field definitions. | Defines the connection form. |
| `auth_paths()` | Defines auth methods (e.g., "Credentials" vs "Ambient"). | Controls auth UI selection. |
| `__init__(params)` | Initializes the client connection. | Called when a user connects. |
| `list_tables()` | Enumerates databases/tables/files. | Populates the catalog tree. |
| `fetch_data_as_arrow()` | Fetches a specific table/query as PyArrow. | Used for import and preview. |
| `probe_table()` | (Optional) Returns row count/column stats. | Used for "SPJQ" smart probes. |

**Sources:** [py-src/data_formulator/data_loader/external_data_loader.py:203-315](), [py-src/data_formulator/data_loader/mysql_data_loader.py:24-37]()

## Implementation Steps

### 1. Define Connection Parameters
Loaders define their UI fields via `list_params`. Parameters can be categorized by `tier` ("auth", "connection", "filter") and marked as `sensitive` to ensure they are masked in logs and excluded from workspace metadata [py-src/data_formulator/data_loader/external_data_loader.py:89]().

```python
@staticmethod
def list_params() -> list[dict[str, Any]]:
    return [
        {"name": "host", "type": "string", "required": True, "tier": "connection"},
        {"name": "password", "type": "string", "sensitive": True, "tier": "auth"}
    ]
```
**Sources:** [py-src/data_formulator/data_loader/mysql_data_loader.py:28-37](), [py-src/data_formulator/data_loader/external_data_loader.py:89]()

### 2. Configure Authentication Paths
The `auth_paths()` method allows a single loader to support multiple login styles, such as Username/Password (`kind: "credentials"`) or Azure CLI/Managed Identity (`kind: "ambient"`) [py-src/data_formulator/data_loader/mssql_data_loader.py:95-135]().

**Sources:** [py-src/data_formulator/data_loader/mssql_data_loader.py:95-135](), [py-src/data_formulator/data_loader/kusto_data_loader.py:109-140]()

### 3. Implement Catalog Hierarchy
Loaders return a list of `CatalogNode` objects. Nodes can be `database`, `schema`, `table`, or `file`. This hierarchy is rendered as a tree in the `DataSourceSidebar` [src/views/DataSourceSidebar.tsx:41]().

```python
def list_tables(self) -> list[dict[str, Any]]:
    # Return nodes with 'path' (list of strings) and 'node_type'
    return [{
        "name": "my_table",
        "path": ["my_db", "public", "my_table"],
        "node_type": "table",
        "metadata": {"row_count": 1000}
    }]
```
**Sources:** [py-src/data_formulator/data_loader/external_data_loader.py:38-52](), [py-src/data_formulator/data_connector.py:118-131]()

### 4. Fetch Data (Arrow Integration)
The core data transfer method is `fetch_data_as_arrow`. It must return a `pyarrow.Table`. This ensures high-performance ingestion into DuckDB without intermediate CSV serialization [py-src/data_formulator/data_loader/mysql_data_loader.py:114-137]().

**Sources:** [py-src/data_formulator/data_loader/mysql_data_loader.py:114-137](), [py-src/data_formulator/data_loader/postgresql_data_loader.py:141-143]()

## Advanced Probe Implementation (SPJQ)
Data Formulator supports **Select, Project, Join, Query (SPJQ)** probes. This allows the system to fetch metadata, distinct values, or filtered samples without loading the entire dataset. Implement `probe_table` using `probe_utils` to enable these features [py-src/data_formulator/data_loader/probe_utils.py:1-20]().

**Sources:** [py-src/data_formulator/data_loader/probe_utils.py:1-20](), [py-src/data_formulator/data_loader/mysql_data_loader.py:170-198]()

## Plugin Mechanism (DF_PLUGIN_DIR)

Data Formulator supports external plugins without modifying the core source code. 

1. Create a Python file named `*_data_loader.py` (e.g., `my_custom_data_loader.py`).
2. Define a class inheriting from `ExternalDataLoader`.
3. Set the environment variable `DF_PLUGIN_DIR` to the directory containing your file.
4. The system will automatically scan this directory at startup and register the loader [py-src/data_formulator/data_loader/__init__.py:10-37]().

**Diagram: Code Entity Mapping for Plugin Loading**

```mermaid
graph LR
    subgraph "Natural Language / User Space"
        Env["DF_PLUGIN_DIR env var"]
        Home["~/.data_formulator/plugins"]
    end
    
    subgraph "Code Entity Space"
        Scanner["_scan_external_plugins()"]
        Registry["PLUGIN_LOADERS dict"]
        Base["ExternalDataLoader base class"]
    end
    
    Env --> Scanner
    Home --> Scanner
    Scanner -->|inspects subclasses of| Base
    Scanner -->|populates| Registry
```

**Sources:** [py-src/data_formulator/data_loader/__init__.py:10-37](), [py-src/data_formulator/data_loader/__init__.py:163-200]()

## Security and Safety

- **Credential Vaulting**: Sensitive parameters (passwords, keys) are handled by the `Credential Vault` and are never stored in plain text within workspace files [py-src/data_formulator/data_loader/external_data_loader.py:89]().
- **Path Safety**: For loaders that access local files (e.g., `LocalFolderDataLoader`), the `ConfinedDir` utility ensures they cannot traverse outside allowed directories [py-src/data_formulator/data_connector.py:44]().
- **SQL Injection Prevention**: Use `_esc_id` and `_esc_str` helpers when building queries for relational sources to sanitize identifiers and literals [py-src/data_formulator/data_loader/external_data_loader.py:120-138]().

**Sources:** [py-src/data_formulator/data_loader/external_data_loader.py:89](), [py-src/data_formulator/data_loader/external_data_loader.py:120-138](), [py-src/data_formulator/data_connector.py:44]()

---

# Page: Adding New AI Agents and Skills

# Adding New AI Agents and Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-src/data_formulator/agents/agent_data_load.py](py-src/data_formulator/agents/agent_data_load.py)
- [py-src/data_formulator/agents/agent_utils.py](py-src/data_formulator/agents/agent_utils.py)
- [py-src/data_formulator/agents/context.py](py-src/data_formulator/agents/context.py)
- [py-src/data_formulator/analyst/agent.py](py-src/data_formulator/analyst/agent.py)
- [py-src/data_formulator/analyst/skills/core/SKILL.md](py-src/data_formulator/analyst/skills/core/SKILL.md)
- [py-src/data_formulator/analyst/skills/core/tools.json](py-src/data_formulator/analyst/skills/core/tools.json)
- [py-src/data_formulator/analyst/skills/data_loading/SKILL.md](py-src/data_formulator/analyst/skills/data_loading/SKILL.md)
- [py-src/data_formulator/analyst/skills/data_loading/skill.py](py-src/data_formulator/analyst/skills/data_loading/skill.py)
- [py-src/data_formulator/analyst/skills/data_loading/tools.json](py-src/data_formulator/analyst/skills/data_loading/tools.json)
- [tests/backend/agents/test_analyst_connector_skill.py](tests/backend/agents/test_analyst_connector_skill.py)

</details>



## Purpose and Scope

This guide explains how to extend Data Formulator's AI capabilities by creating new specialized agents or modular skills. The system has evolved from a collection of standalone agents to a **Unified Analyst Agent** framework. New capabilities should be implemented as **Skills** that plug into the `AnalystAgent` [py-src/data_formulator/analyst/agent.py:4-31]().

---

## Unified Analyst Agent Framework

The `AnalystAgent` serves as a shell hosting **core actions** and a registry of **skills** that unlock **gated actions** on demand [py-src/data_formulator/analyst/agent.py:4-11]().

### Architecture Overview

```mermaid
graph TB
    subgraph "AnalystAgent Shell (agent.py)"
        Registry["SkillRegistry"]
        Loop["Tool-Calling Loop"]
        Sandbox["SandboxSession"]
    end

    subgraph "Skill: core"
        T1["execute_python_script"]
        T2["inspect_source_data"]
        A1["visualize"]
        A2["ask_user"]
    end

    subgraph "Skill: data-loading (Gated)"
        T3["list_data / find_data"]
        A3["propose_data_operation"]
    end

    subgraph "Custom Skill (New)"
        TNew["New Tool"]
        ANew["New Action"]
    end

    Registry -->|Loads| T1 & T2 & A1 & A2
    Loop -->|Calls| Registry
    Registry -.->|Unlock via load_skill| T3 & A3
    Registry -.->|Plugin| TNew & ANew
```

**Sources:** [py-src/data_formulator/analyst/agent.py:13-31](), [py-src/data_formulator/analyst/skills/core/SKILL.md:1-14]()

---

## The Skill Pattern

A skill is defined by a directory containing three core files. This pattern ensures that the LLM understands its capabilities while keeping the implementation logic separate.

### 1. `SKILL.md` (Manifest)
A Markdown file with YAML frontmatter that defines the skill's identity and toolset.
- **name**: Unique identifier used in `load_skill(name)`.
- **tools**: Internal data-gathering functions (results hidden from user).
- **actions**: User-visible commits (renders UI artifacts).

**Example:** [py-src/data_formulator/analyst/skills/data_loading/SKILL.md:1-23]()

### 2. `tools.json` (JSON Schema)
Standard OpenAI-style tool definitions for every tool and action listed in `SKILL.md`.

**Sources:** [py-src/data_formulator/analyst/skills/core/tools.json:1-136](), [py-src/data_formulator/analyst/skills/data_loading/tools.json:1-177]()

### 3. `skill.py` (Implementation)
A Python class that handles the logic for the tools and actions.

| Method | Role | Return Type |
|--------|------|-------------|
| `handle_tool` | Logic for data-gathering tools. | `ToolResult` |
| `handle_action` | Logic for UI-committing actions. | `Generator[Event, ...]` |

**Sources:** [py-src/data_formulator/analyst/skills/data_loading/skill.py:26-68]()

---

## Implementation Detail: Tools vs. Actions

Data Formulator distinguishes between **Tools** and **Actions** to manage the agent's turn-taking behavior.

### Tool/Action Flow

```mermaid
sequenceDiagram
    participant Agent as AnalystAgent
    participant Reg as SkillRegistry
    participant Skill as CustomSkill
    participant UI as Frontend

    Agent->>Reg: handle_tool("my_tool", args)
    Reg->>Skill: handle_tool(...)
    Skill-->>Agent: ToolResult (JSON String)
    Note over Agent: Agent continues thinking...
    
    Agent->>Reg: handle_action("my_action", args)
    Reg->>Skill: handle_action(...)
    loop Events
        Skill->>Agent: yield Event (type: "chart", "text_delta", etc)
        Agent->>UI: Stream NDJSON Event
    end
    Skill-->>Agent: return observation_str
    Note over Agent: Observation fed back as tool result
```

**Sources:** [py-src/data_formulator/analyst/agent.py:13-31](), [py-src/data_formulator/analyst/skills/data_loading/skill.py:52-68]()

---

## Adding a New Skill: Step-by-Step

### Step 1: Create the Directory
Create `py-src/data_formulator/analyst/skills/<skill_name>/`.

### Step 2: Define Capabilities (`SKILL.md`)
```markdown
---
name: my-skill
description: Does something specialized.
when_to_use: When the user asks for X.
always_on: false
tools:
  - my_data_tool
actions:
  - my_ui_action
---
# Skill: My Skill
Instructions for the LLM on how to use these tools...
```

### Step 3: Implement Logic (`skill.py`)
Use the `SkillContext` to access the workspace and session state.

```python
from data_formulator.analyst.skills.base import Event, SkillContext, ToolResult

class MySkill:
    def handle_tool(self, name, args, ctx: SkillContext) -> ToolResult:
        if name == "my_data_tool":
            # Logic here
            return ToolResult(text='{"status": "done"}')
        
    def handle_action(self, action, spec, ctx: SkillContext):
        if action == "my_ui_action":
            yield {"type": "status", "content": "Processing..."}
            # Return string becomes the "observation" the agent reads next
            return "Action completed successfully."
```

**Sources:** [py-src/data_formulator/analyst/skills/data_loading/skill.py:26-68]()

### Step 4: Register the Skill
Add the skill to the `SkillRegistry` in `py-src/data_formulator/analyst/skills/__init__.py`.

---

## Agent Utilities & Context

When building skills, use the provided utilities to maintain consistency and context awareness.

### System Prompt Composition
The `compose_system_prompt` function handles the injection of coding rules and language-specific instructions (i18n) [py-src/data_formulator/agents/agent_utils.py:21-50]().

### Context Builders
Use `build_lightweight_table_context` to provide the agent with a compact view of the workspace, including schema, metadata, and data samples [py-src/data_formulator/agents/context.py:154-170]().

### Reasoning Content
For models that support chain-of-thought (e.g., DeepSeek), use `attach_reasoning_content` and `accumulate_reasoning_content` to ensure the reasoning trace is preserved across tool-calling turns [py-src/data_formulator/agents/agent_utils.py:57-106]().

---

## Data Loading Agent (Special Case)

The `DataLoadingChat` agent (endpoint `/data-loading-chat`) is a specialized agent for initial data ingestion. It uses a specific prompt to infer semantic types and suggest table names from raw data samples [py-src/data_formulator/agents/agent_data_load.py:21-78]().

**Key logic in `DataLoadingChat`:**
1. **Suggest Name**: Converts generic names like "table_0" to "Monthly Sales" [py-src/data_formulator/agents/agent_data_load.py:23-29]().
2. **Infer Types**: Maps columns to `string`, `number`, `date`, etc [py-src/data_formulator/agents/agent_data_load.py:33]().
3. **Semantic Annotation**: Identifies `intrinsic_domain` (e.g., [0, 100] for percentages) and `unit` (e.g., "USD") [py-src/data_formulator/agents/agent_data_load.py:37-51]().

**Sources:** [py-src/data_formulator/agents/agent_data_load.py:21-78](), [py-src/data_formulator/agents/agent_data_load.py:107-120]()

---

## NDJSON Streaming Protocol

All agent endpoints that support streaming must follow the NDJSON (Newline Delimited JSON) protocol. Each line is a standalone JSON object representing an `Event` [py-src/data_formulator/analyst/agent.py:27-30]().

| Event Type | Field | Description |
|------------|-------|-------------|
| `text_delta` | `content` | Incremental stream of the assistant's text reply. |
| `status` | `content` | Progress message shown to the user. |
| `interact` | `form` | Renders a UI component (e.g., a choice or connection form). |
| `error` | `message` | Signals a failure in tool execution or LLM call. |

**Sources:** [py-src/data_formulator/analyst/agent.py:106-137](), [py-src/data_formulator/analyst/skills/data_loading/skill.py:173-175]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/App.tsx](src/app/App.tsx)
- [src/app/utils.tsx](src/app/utils.tsx)
- [src/views/DataFormulator.tsx](src/views/DataFormulator.tsx)

</details>



This document provides a comprehensive reference for Data Formulator's APIs, organized into three major categories: frontend utilities, backend HTTP routes, and Redux state management. Each category has detailed documentation in its respective sub-section.

For information about the overall system architecture and data flow, see [System Architecture](#3). For details about AI model integration and LLM operations, see [AI and Model System](#6).

## Overview of API Structure

Data Formulator's API is organized into three main layers:

1.  **Frontend Utilities** (detailed in [Frontend Utilities](#9.1)): TypeScript functions in `utils.tsx` that provide endpoint URL generation, identity-aware fetching, chart assembly, and data processing.
2.  **Backend HTTP Routes** (detailed in [Backend HTTP Routes](#9.2)): Flask blueprints that group related HTTP endpoints (`tables_bp`, `agent_bp`, `connectors_bp`) for database operations, AI-powered transformations, and external data connectivity.
3.  **Redux Actions and Selectors** (detailed in [Redux Actions and Selectors](#9.3)): Redux state management functions in `dfSlice.ts` including synchronous actions, async thunks for workspace management, and selector functions.

All backend routes follow a consistent request/response format using JSON, with standardized error handling. Frontend components interact with the backend through `fetchWithIdentity`, which automatically handles `X-Identity-Id` and `X-Workspace-Id` headers [src/app/utils.tsx:184-213]().

**API Architecture Diagram**

```mermaid
graph TB
    subgraph "React Components"
        Components["React Components<br/>DataFormulatorFC<br/>EncodingShelfCard<br/>VisualizationView"]
    end
    
    subgraph "Frontend API Layer"
        Redux["Redux Store<br/>dfSlice"]
        
        subgraph "Frontend Utilities"
            getUrls["getUrls()<br/>URL registry"]
            fetchWithIdentity["fetchWithIdentity()<br/>Auth & Workspace headers"]
            assembleVegaChart["assembleVegaLite()<br/>Vega-Lite spec builder"]
            prepVisTable["prepVisTable()<br/>Data aggregation"]
        end
        
        subgraph "Redux Actions & Thunks"
            SyncActions["Synchronous Actions<br/>loadTable()<br/>updateChartEncoding()"]
            AsyncThunks["Async Thunks<br/>addTableToStore()<br/>createNewChart()"]
            WorkspaceService["Workspace Service<br/>loadWorkspace()<br/>saveWorkspaceState()"]
        end
        
        subgraph "Redux Selectors"
            Selectors["Selectors<br/>getDerivedTables()<br/>selectCanvasTarget()"]
        end
    end
    
    subgraph "Backend Flask App"
        MainApp["app.py"]
        
        subgraph "tables_bp Blueprint"
            ListTables["/api/tables/list-tables"]
            CreateTable["/api/tables/create-table"]
            SampleTable["/api/tables/sample-table"]
        end
        
        subgraph "agent_bp Blueprint"
            AnalystStream["/api/agent/analyst-streaming"]
            DataLoadChat["/api/agent/data-loading-chat"]
            CodeExpl["/api/agent/code-expl"]
            ChartRestyle["/api/agent/chart-restyle"]
        end

        subgraph "connectors_bp Blueprint"
            ImportData["/api/connectors/import-data"]
            SyncCatalog["/api/connectors/sync-catalog-metadata"]
        end
    end
    
    subgraph "Backend Services"
        DBManager["WorkspaceManager<br/>DuckDB + Parquet Storage"]
        AnalystAgent["AnalystAgent<br/>Tool-calling loop"]
        DataLoaders["ExternalDataLoader<br/>Connectors"]
    end
    
    Components -->|"dispatch()"| SyncActions
    Components -->|"dispatch()"| AsyncThunks
    Components -->|"useSelector()"| Selectors
    
    SyncActions -->|"update"| Redux
    AsyncThunks -->|"fetch via"| fetchWithIdentity
    WorkspaceService -->|"fetch via"| fetchWithIdentity
    Selectors -->|"read"| Redux
    
    fetchWithIdentity -->|"HTTP POST/GET"| tables_bp
    fetchWithIdentity -->|"HTTP POST"| agent_bp
    fetchWithIdentity -->|"HTTP GET/POST"| connectors_bp
    
    getUrls -->|"provides URLs"| fetchWithIdentity
    
    tables_bp -->|"execute SQL"| DBManager
    connectors_bp -->|"connect to"| DataLoaders
    agent_bp -->|"execute SQL"| DBManager
    agent_bp -->|"call LLM"| AnalystAgent
```

**Sources**: [src/app/utils.tsx:15-130](), [src/app/dfSlice.ts:8-14](), [src/app/workspaceService.ts:98](), [src/views/DataFormulator.tsx:67-71]()

## Quick Reference Tables

### Frontend Utilities (See [Frontend Utilities](#9.1) for details)

The frontend provides utilities for URL management, network communication, chart assembly, and data processing.

| Function | Location | Purpose |
|----------|----------|---------|
| `getUrls()` | [src/app/utils.tsx:15-88]() | Returns object mapping endpoint names to URL paths |
| `fetchWithIdentity()` | [src/app/utils.tsx:184-213]() | Enhanced fetch with identity and workspace headers |
| `streamRequest()` | [src/app/utils.tsx:238-275]() | Handles NDJSON streaming responses from agents |
| `assembleVegaLite()` | [src/app/utils.tsx:12]() | (Imported) Converts encoding map to Vega-Lite spec |
| `prepVisTable()` | [src/app/utils.tsx:433-490]() | Applies aggregations and grouping to data |
| `computeContentHash()` | [src/app/utils.tsx:277-302]() | Computes hash for change detection in live data |
| `getBrowserId()` | [src/app/identity.ts:15]() | Generates/retrieves persistent anonymous ID |

**Sources**: [src/app/utils.tsx:1-500](), [src/app/identity.ts:1-20]()

### Backend HTTP Routes (See [Backend HTTP Routes](#9.2) for details)

Backend routes are organized into blueprints. All routes accept/return JSON and follow consistent error handling via `AppError`.

#### AI Agent Routes (`agent_bp`)

| Route | HTTP Method | Purpose |
|-------|-------------|---------|
| `/api/agent/analyst-streaming` | POST | Unified agent for visualization and transformation |
| `/api/agent/data-loading-chat` | POST | AI-powered data extraction from text/images |
| `/api/agent/code-expl` | POST | Explain transformation code |
| `/api/agent/chart-restyle` | POST | Refine chart styles via NL |
| `/api/agent/workspace-name` | POST | Auto-generate workspace title |

#### Table and Connector Routes

| Route | HTTP Method | Purpose |
|-------|-------------|---------|
| `/api/tables/list-tables` | GET | List tables in the current workspace |
| `/api/tables/create-table` | POST | Create table from file upload |
| `/api/connectors/import-data` | POST | Import data from external source |
| `/api/connectors/sync-catalog-metadata` | POST | Sync external metadata to Knowledge Store |

**Sources**: [src/app/utils.tsx:15-130]()

### Redux Actions and Selectors (See [Redux Actions and Selectors](#9.3) for details)

Redux provides centralized state management through actions, thunks, and selectors.

#### Key Thunks and Actions

| Action/Thunk | Location | Purpose |
|--------------|----------|---------|
| `dfActions.loadTable` | [src/app/dfSlice.ts:10]() | Adds a new table object to the state |
| `dfActions.updateChartEncoding` | [src/app/dfSlice.ts:10]() | Updates a specific channel in a chart |
| `tableThunks.loadTable` | [src/app/dfSlice.ts:93]() | Async thunk to fetch table data and add to store |
| `addTableToStore` | [src/app/dfSlice.ts:93]() | Thunk to register a new table in the workspace |

#### Key Selectors

| Selector | Location | Returns |
|----------|----------|---------|
| `dfSelectors.getDerivedTables` | [src/views/DataFormulator.tsx:101]() | All tables derived from others |
| `dfSelectors.selectCanvasTarget` | [src/views/DataFormulator.tsx:104]() | Currently active chart or table in focus |
| `dfSelectors.selectSessionEmpty` | [src/views/DataFormulator.tsx:112]() | Boolean indicating if workspace has no data |

**Sources**: [src/app/dfSlice.ts:1-100](), [src/views/DataFormulator.tsx:100-115]()

## Common API Patterns

### Identity and Workspace Headers

All API calls that interact with user data must include identity and workspace context. The `fetchWithIdentity()` utility automatically injects these headers [src/app/utils.tsx:184-213]().

**Identity Flow**

```mermaid
sequenceDiagram
    participant UI as "React Component"
    participant FW as "fetchWithIdentity()"
    participant Store as "Redux Store"
    participant API as "Backend API"
    
    UI->>FW: "fetch('/api/tables/list-tables')"
    FW->>Store: "Get state.identity & state.activeWorkspace"
    Store-->>FW: "{type: 'user', id: 'abc'}, {id: 'ws_123'}"
    FW->>API: "Headers: X-Identity-Id: 'user:abc', X-Workspace-Id: 'ws_123'"
    API-->>FW: "JSON Response"
    FW-->>UI: "Data"
```

**Sources**: [src/app/utils.tsx:139-213]()

### NDJSON Streaming Pattern

AI agent endpoints use Line-Delimited JSON (NDJSON) to provide real-time feedback (thoughts, tool calls, status updates).

**Streaming Sequence**

```mermaid
sequenceDiagram
    participant UI as "AnalystChat"
    participant SR as "streamRequest()"
    participant Agent as "/api/agent/analyst-streaming"
    
    UI->>SR: "Request with prompt"
    SR->>Agent: "POST request"
    loop Stream Events
        Agent-->>SR: '{"type": "thought", "content": "..."}\n'
        SR->>UI: "onChunk(event)"
        Agent-->>SR: '{"type": "tool_call", "tool": "execute_sql"}\n'
        SR->>UI: "onChunk(event)"
    end
    Agent-->>SR: '{"type": "result", "data": {...}}\n'
    SR-->>UI: "Complete"
```

**Sources**: [src/app/utils.tsx:238-275]()

### Workspace Persistence Pattern

Data Formulator uses an auto-save mechanism that serializes the Redux state to the backend `save-workspace-state` endpoint [src/app/workspaceService.ts:98]().

**Auto-Save Lifecycle**

```mermaid
graph LR
    StateChange["Redux State Change"]
    Debounce["useAutoSave (Debounced)"]
    Serialize["getSerializableState()"]
    Backend["/api/sessions/save"]
    Storage["workspace.yaml + session_state.json"]

    StateChange --> Debounce
    Debounce --> Serialize
    Serialize --> Backend
    Backend --> Storage
```

**Sources**: [src/app/useAutoSave.ts:99](), [src/app/workspaceService.ts:98]()

---

# Page: Frontend Utilities

# Frontend Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/App.tsx](src/app/App.tsx)
- [src/app/utils.tsx](src/app/utils.tsx)
- [src/data/utils.ts](src/data/utils.ts)
- [src/views/DataFormulator.tsx](src/views/DataFormulator.tsx)
- [src/views/DataView.tsx](src/views/DataView.tsx)
- [src/views/SelectableDataGrid.tsx](src/views/SelectableDataGrid.tsx)
- [src/views/ViewUtils.tsx](src/views/ViewUtils.tsx)

</details>



## Purpose and Scope

This document provides reference documentation for the frontend utility functions defined in [src/app/utils.tsx]() and data processing utilities in [src/data/utils.ts](). These utilities support the core operations of Data Formulator's React frontend, including:

1.  **API Endpoint Management**: Centralized backend endpoint paths and connector action URLs.
2.  **Identity & Workspace Awareness**: Enhanced fetch wrapper `fetchWithIdentity` that automatically handles session-based identity and active workspace headers.
3.  **Data Processing & Type Inference**: Utilities for reading files, inferring types, and refining temporal precision.
4.  **Chart Assembly**: Vega-Lite specification generation from encoding maps using the `flint-chart` engine.
5.  **Data Lineage**: Trigger traversal and provenance tracking for the Data Thread.
6.  **Code Execution**: TypeScript/JavaScript execution in VM sandboxes for data transformations.

**Sources**: [src/app/utils.tsx:1-677](), [src/data/utils.ts:1-220]()

---

## API Endpoint Management

### The `getUrls()` and `CONNECTOR_URLS` Constants

Data Formulator centralizes all backend API endpoint paths to enable easy refactoring and consistent routing across the frontend.

**Sources**: [src/app/utils.tsx:15-88](), [src/app/utils.tsx:105-130]()

| Category | Constant/Function | Purpose | Example Endpoints |
| :--- | :--- | :--- | :--- |
| **Agent Operations** | `getUrls()` | AI-powered transformation and analysis | `ANALYST_STREAMING`, `CODE_EXPL_URL`, `CHART_RESTYLE` |
| **Table Operations** | `getUrls()` | DuckDB table management | `LIST_TABLES`, `CREATE_TABLE`, `GET_COLUMN_STATS` |
| **Connectors** | `CONNECTOR_URLS` | External data source CRUD | `LIST`, `CREATE`, `UPDATE(id)`, `DELETE(id)` |
| **Connector Actions** | `CONNECTOR_ACTION_URLS` | Specific connector operations | `IMPORT_DATA`, `SYNC_CATALOG_METADATA`, `PREVIEW_DATA` |
| **Sessions** | `getUrls()` | Workspace state persistence | `SESSION_SAVE`, `SESSION_LOAD`, `SESSION_IMPORT` |

---

## Identity-Aware Networking

### `fetchWithIdentity()`

This is the primary networking utility for all authenticated or session-bound requests. It wraps `fetch` to automatically inject identity and workspace context into request headers.

**Sources**: [src/app/utils.tsx:210-252]()

**Function Signature**:
```typescript
export async function fetchWithIdentity(
    url: string | URL,
    options: RequestInit = {}
): Promise<Response>
```

**Implementation Details**:
1.  **Identity Injection**: Calls `getCurrentNamespacedIdentity()` to retrieve the identity in `type:id` format (e.g., `user:email` or `browser:uuid`) from the Redux store or localStorage [src/app/utils.tsx:139-151](). This is sent via the `X-Identity-Id` header.
2.  **Workspace Injection**: Calls `getActiveWorkspaceId()` to retrieve the current workspace ID from the Redux store [src/app/utils.tsx:160-168](). This is sent via the `X-Workspace-Id` header.
3.  **Auth Retry**: If the request returns a `401 Unauthorized`, it attempts to refresh the access token via `getAccessToken()` and retries the request once [src/app/utils.tsx:236-248]().

### `streamRequest()`

Handles Server-Sent Events (SSE) and NDJSON streams from agent endpoints (e.g., `ANALYST_STREAMING`). It uses the same identity injection logic as `fetchWithIdentity`.

**Sources**: [src/app/utils.tsx:254-289]()

**Diagram: Networking Identity Flow**

```mermaid
graph TD
    subgraph "Frontend Redux Store"
        StateIdentity["state.identity<br/>(type, id)"]
        StateWS["state.activeWorkspace.id"]
    end

    subgraph "Networking Utils"
        fetchWithIdentity["fetchWithIdentity(url, options)"]
        getCurrentNamespacedIdentity["getCurrentNamespacedIdentity()"]
        getActiveWorkspaceId["getActiveWorkspaceId()"]
    end

    subgraph "Backend Flask"
        Route["/api/* Route"]
        IdentityCheck["IdentityMiddleware<br/>(Extracts X-Identity-Id)"]
    end

    fetchWithIdentity --> getCurrentNamespacedIdentity
    fetchWithIdentity --> getActiveWorkspaceId
    getCurrentNamespacedIdentity -.-> StateIdentity
    getActiveWorkspaceId -.-> StateWS
    fetchWithIdentity -- "Header: X-Identity-Id" --> IdentityCheck
    fetchWithIdentity -- "Header: X-Workspace-Id" --> IdentityCheck
    IdentityCheck --> Route
```

**Sources**: [src/app/utils.tsx:139-252]()

---

## Data Processing and Type Utilities

### Table Creation from Text

Data Formulator provides robust client-side parsing for CSV, TSV, and JSON files, handling encoding issues common in different locales.

*   **`readFileText`**: Reads a `File` object as text, attempting `UTF-8` first and falling back to `GBK` for Chinese-locale Excel compatibility [src/data/utils.ts:16-23]().
*   **`createTableFromText`**: Uses `d3.dsvFormat` to parse text. It automatically detects tab vs. comma delimiters based on frequency and handles duplicate column names by appending `_1`, `_2`, etc. [src/data/utils.ts:39-93]().

### Type Inference and Refinement

Data Formulator performs aggressive type inference to ensure the AI and visualization engine have correct semantic information.

**Sources**: [src/data/utils.ts:158-198]()

1.  **`inferTypeFromValueArray`**: Iterates through values against a priority list: `Boolean` -> `Integer` -> `DateTime` -> `Date` -> `Time` -> `Duration` -> `Number` -> `String` [src/data/utils.ts:158-179]().
2.  **`refineTemporalType`**: Specifically downgrades `DateTime` to `Date` if every non-null value in the column has a zero time component (midnight) [src/data/utils.ts:185-198]().

### `computeContentHash()`

Computes a deterministic hash for table data to detect changes in live data sources. To maintain performance on large tables, it uses a sampling strategy:
*   First 50 rows.
*   Last 50 rows.
*   50 evenly distributed middle rows.

**Sources**: [src/app/utils.tsx:318-389]()

---

## Chart Assembly and Visualization

### `assembleVegaChart()`

This utility bridges the internal Data Formulator `EncodingMap` and the Vega-Lite specification. It leverages the `flint-chart` library for the core assembly while applying Data Formulator-specific logic for facets and temporal data.

**Sources**: [src/app/utils.tsx:543-677]()

**Key Logic**:
*   **Temporal Conversion**: Automatically converts numeric timestamps to ISO strings if they are detected as likely timestamps via `isLikelyTimestamp()` [src/app/utils.tsx:677]().
*   **Nominal Truncation**: If a nominal axis (e.g., Color or X-axis labels) exceeds a threshold (default 30), it selects the top values and adds an "...N items omitted" placeholder to the domain [src/app/utils.tsx:677]().
*   **Facet Scaling**: Automatically adjusts chart width and height based on the number of facet columns to ensure the visualization remains legible within the UI [src/app/utils.tsx:677]().

### `prepVisTable()`

Pre-processes tabular data for visualization by applying aggregations (sum, mean, count, etc.) and grouping. This is used when the frontend needs to perform client-side aggregation before passing data to the chart renderer.

**Sources**: [src/app/utils.tsx:489-541]()

**Diagram: Chart Assembly Pipeline**

```mermaid
graph LR
    subgraph "Input Entities"
        EncMap["EncodingMap<br/>(x, y, color...)"]
        Table["DictTable.rows"]
        Meta["TableSemantics"]
    end

    subgraph "Assembly Logic (src/app/utils.tsx)"
        prepVisTable["prepVisTable()<br/>(Client-side Aggregation)"]
        assembleVegaChart["assembleVegaChart()"]
        isLikelyTimestamp["isLikelyTimestamp()"]
    end

    subgraph "External Libraries"
        Flint["flint-chart<br/>(assembleVegaLite)"]
        VegaLite["Vega-Lite Spec"]
    end

    EncMap --> prepVisTable
    Table --> prepVisTable
    prepVisTable --> assembleVegaChart
    Meta --> assembleVegaChart
    assembleVegaChart --> isLikelyTimestamp
    assembleVegaChart --> Flint
    Flint --> VegaLite
```

**Sources**: [src/app/utils.tsx:489-677]()

---

## Data Lineage and Provenance

### `getTriggers()`

Recursively traces the derivation lineage of a table by collecting all `Trigger` objects. This allows the `DataThread` component to visualize how a table was transformed.

**Sources**: [src/app/utils.tsx:677]()

**Algorithm**:
1.  Starts at the target table.
2.  If the table has a `derive` property, it extracts the `trigger`.
3.  It follows the `trigger.tableId` to the parent table.
4.  Stops if the parent table is "anchored" (explicitly saved by the user) or if it reaches an original input table.

---

## Code Execution Sandbox

### `runCodeOnInputListsInVM()`

Executes AI-generated transformation code (TypeScript/JavaScript) against input data rows.

**Sources**: [src/app/utils.tsx:391-438]()

*   **TypeScript Transpilation**: Uses `ts.transpile` to convert the code to runnable JavaScript [src/app/utils.tsx:406]().
*   **Safer Mode**: Uses `vm-browserify` to run code in a new context, isolating it from the main application state [src/app/utils.tsx:413-421]().
*   **Faster Mode**: Uses a direct `Function` constructor with `structuredClone` to prevent the code from mutating the original input data [src/app/utils.tsx:422-429]().

**Sources**: [src/app/utils.tsx:391-438]()

---

# Page: Backend HTTP Routes

# Backend HTTP Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-src/data_formulator/agents/agent_data_loading_chat.py](py-src/data_formulator/agents/agent_data_loading_chat.py)
- [py-src/data_formulator/datalake/azure_blob_workspace_manager.py](py-src/data_formulator/datalake/azure_blob_workspace_manager.py)
- [py-src/data_formulator/datalake/workspace_manager.py](py-src/data_formulator/datalake/workspace_manager.py)
- [py-src/data_formulator/knowledge/store.py](py-src/data_formulator/knowledge/store.py)
- [py-src/data_formulator/routes/agents.py](py-src/data_formulator/routes/agents.py)
- [py-src/data_formulator/routes/knowledge.py](py-src/data_formulator/routes/knowledge.py)
- [py-src/data_formulator/routes/sessions.py](py-src/data_formulator/routes/sessions.py)
- [py-src/data_formulator/routes/tables.py](py-src/data_formulator/routes/tables.py)
- [src/api/knowledgeApi.ts](src/api/knowledgeApi.ts)
- [src/app/workspaceService.ts](src/app/workspaceService.ts)
- [src/views/DataLoadingChat.tsx](src/views/DataLoadingChat.tsx)
- [src/views/KnowledgePanel.tsx](src/views/KnowledgePanel.tsx)
- [src/views/dataLoadingSuggestions.ts](src/views/dataLoadingSuggestions.ts)
- [tests/backend/agents/test_data_loading_discovery_tools.py](tests/backend/agents/test_data_loading_discovery_tools.py)
- [tests/backend/data/test_source_metadata.py](tests/backend/data/test_source_metadata.py)
- [tests/backend/data/test_superset_smart_filter.py](tests/backend/data/test_superset_smart_filter.py)
- [tests/backend/data/test_workspace_manager.py](tests/backend/data/test_workspace_manager.py)
- [tests/backend/knowledge/test_knowledge_store.py](tests/backend/knowledge/test_knowledge_store.py)
- [tests/backend/routes/test_knowledge_routes.py](tests/backend/routes/test_knowledge_routes.py)
- [tests/backend/routes/test_session_export_import.py](tests/backend/routes/test_session_export_import.py)

</details>



This document provides a comprehensive technical reference for the HTTP routes exposed by the Flask backend. These routes handle agent interactions, table management, session persistence, knowledge storage, and external data source integration.

## Overview

The Data Formulator backend is structured around Flask Blueprints that isolate functionality by domain. All responses follow a unified protocol using `AppError` for failures and `json_ok` for successes.

**System Route Architecture**

```mermaid
graph TB
    subgraph "Flask Application (app.py)"
        AgentBP["agent_bp<br/>/api/agent"]
        TablesBP["tables_bp<br/>/api/tables"]
        SessionBP["session_bp<br/>/api/sessions"]
        KnowledgeBP["knowledge_bp<br/>/api/knowledge"]
        ModelBP["model_bp<br/>/api/models"]
    end

    subgraph "Agent Endpoints"
        Analyst["/analyst-streaming"]
        LoadingChat["/data-loading-chat"]
        Explain["/code-explanation"]
    end

    subgraph "Storage Layer"
        WSM["WorkspaceManager"]
        DuckDB["DuckDB Session"]
        KStore["KnowledgeStore"]
    end

    AgentBP --> Analyst
    AgentBP --> LoadingChat
    AgentBP --> Explain
    
    Analyst --> WSM
    LoadingChat --> WSM
    LoadingChat --> KStore
    TablesBP --> DuckDB
    KnowledgeBP --> KStore
```

Sources: [py-src/data_formulator/routes/agents.py:70](), [py-src/data_formulator/routes/tables.py:31](), [py-src/data_formulator/routes/knowledge.py:26]()

---

## Unified Response Protocol

The backend uses a standard JSON response format defined in the error handler.

*   **Success (`json_ok`)**: Returns `{"status": "success", "data": ...}`.
*   **Error (`AppError`)**: Returns `{"status": "error", "error_code": "...", "message": "..."}`.

Common `ErrorCode` values include `AUTH_REQUIRED`, `INVALID_REQUEST`, `TABLE_NOT_FOUND`, and `MODEL_ERROR`.

Sources: [py-src/data_formulator/error_handler.py:1-50](), [py-src/data_formulator/errors.py:1-30]()

---

## Agent Routes (`/api/agent`)

These routes drive the AI-powered features of Data Formulator. Most use **NDJSON (Newline Delimited JSON)** streaming to provide real-time feedback (reasoning, tool calls, and status updates).

### POST `/analyst-streaming`
**Purpose**: The main entry point for the `AnalystAgent`. It handles data visualization requests, report generation, and general data analysis.
- **Input**: `messages` (chat history), `model` configuration, `context` (tables, charts, shelf items).
- **Streaming Events**: `reasoning`, `tool_call`, `status`, `error`.
- **Implementation**: Orchestrates the `AnalystAgent` tool-calling loop, including Python execution in a sandbox.

Sources: [py-src/data_formulator/routes/agents.py:255-320](), [py-src/data_formulator/analyst/agent.py:37-100]()

### POST `/data-loading-chat`
**Purpose**: Powers the `DataLoadingChat` UI for extracting data from unstructured sources or files.
- **Functionality**: Supports `fetch_url`, `read_file`, and `execute_python` to prepare `LoadPlan` candidates.
- **Implementation**: Uses `DataLoadingAgent` to process attachments and text into structured tables.

Sources: [py-src/data_formulator/routes/agents.py:339-400](), [py-src/data_formulator/agents/agent_data_loading_chat.py:4-25]()

### POST `/code-explanation`
**Purpose**: Generates natural language explanations for generated SQL or Python code.
- **Implementation**: Uses `CodeExplanationAgent` to describe the logic of a `derive` step.

Sources: [py-src/data_formulator/routes/agents.py:428-460]()

### POST `/sort-data`
**Purpose**: Suggests optimal sorting orders for chart encodings based on data semantics.

Sources: [py-src/data_formulator/routes/agents.py:463-490]()

---

## Table & Data Routes (`/api/tables`)

These routes manage the DuckDB-backed session data and large-scale data operations.

### POST `/sample-table`
**Purpose**: Retrieves a subset of rows for frontend display.
- **Optimization**: For tables > 100,000 rows, it uses DuckDB pushdown to avoid loading full Parquet files into memory.
- **Implementation**: `_build_filter_where_duckdb` translates frontend filters (range, in, contains) into SQL `WHERE` clauses.

Sources: [py-src/data_formulator/routes/tables.py:162-239](), [py-src/data_formulator/routes/tables.py:41-54]()

### POST `/data-operation-preview`
**Purpose**: Returns preview rows for a `DataOperation` (e.g., a join or filter plan) before it is finalized.
- **Data Flow**: Resolves `live_loader` for the source, applies projections, and slices to `PREVIEW_ROW_LIMIT` (50 rows).

Sources: [py-src/data_formulator/routes/agents.py:77-147]()

---

## Knowledge Routes (`/api/knowledge`)

Manages user-defined rules, distilled workflows, and the "Data Memory" cross-session context.

**Knowledge Data Flow**

```mermaid
sequenceDiagram
    participant UI as KnowledgePanel.tsx
    participant API as knowledgeApi.ts
    participant Route as knowledge.py
    participant Store as KnowledgeStore.py
    participant FS as ConfinedDir (Disk)

    UI->>API: readKnowledge(category, path)
    API->>Route: POST /api/knowledge/read
    Route->>Store: store.read(category, path)
    Store->>FS: read_text(safe_path)
    FS-->>UI: Markdown Content + Frontmatter
```

Sources: [src/views/KnowledgePanel.tsx:111-150](), [py-src/data_formulator/knowledge/store.py:226-250]()

### Key Endpoints:
- **`/memory/read|append|rewrite`**: Manages `data-memory.md`, a shared file providing durable context about data sources to agents.
- **`/list`**: Lists Markdown files in `rules/` (flat) or `workflows/` (1-level nested).
- **`/distill-workflow`**: An AI route that takes session events and "distills" them into a reusable workflow file.

Sources: [py-src/data_formulator/routes/knowledge.py:57-88](), [py-src/data_formulator/routes/knowledge.py:198-212]()

---

## Session & Workspace Routes (`/api/sessions`)

Handles the lifecycle of workspaces and session persistence.

### POST `/save`
**Purpose**: Persists the Redux state to `session_state.json` in the workspace directory.
- **Security**: Strips sensitive fields (keys, models, identity) before writing to disk using `_strip_sensitive`.

Sources: [py-src/data_formulator/datalake/workspace_manager.py:44-46](), [py-src/data_formulator/routes/sessions.py:80-100]()

### POST `/load`
**Purpose**: Hydrates a workspace.
- **Process**: Reads `session_state.json`, runs `migrateState` to handle schema version changes, and triggers `prepareInputTablePreviews` to hydrate the data grid.

Sources: [src/app/workspaceService.ts:149-170](), [py-src/data_formulator/routes/sessions.py:40-78]()

---

## Model Endpoint Routes (`/api/models`)

Provides metadata about available LLM configurations.

### GET `/list-models`
**Purpose**: Returns the list of globally configured models (from environment variables) and user-defined models.
- **Source**: Aggregates from `model_registry` and workspace-specific settings.

Sources: [py-src/data_formulator/model_registry.py:1-50]()

---

# Page: Redux Actions and Selectors

# Redux Actions and Selectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-src/data_formulator/datalake/azure_blob_workspace_manager.py](py-src/data_formulator/datalake/azure_blob_workspace_manager.py)
- [py-src/data_formulator/datalake/workspace_manager.py](py-src/data_formulator/datalake/workspace_manager.py)
- [py-src/data_formulator/routes/sessions.py](py-src/data_formulator/routes/sessions.py)
- [src/app/dfSlice.tsx](src/app/dfSlice.tsx)
- [src/app/tableThunks.ts](src/app/tableThunks.ts)
- [src/app/workspaceService.ts](src/app/workspaceService.ts)
- [src/views/DataThread.tsx](src/views/DataThread.tsx)
- [src/views/VisualizationView.tsx](src/views/VisualizationView.tsx)
- [src/views/dataLoadingSuggestions.ts](src/views/dataLoadingSuggestions.ts)
- [tests/backend/data/test_workspace_manager.py](tests/backend/data/test_workspace_manager.py)
- [tests/backend/routes/test_session_export_import.py](tests/backend/routes/test_session_export_import.py)

</details>



This page documents the Redux actions and selectors defined in the `dfSlice` that manage application state in Data Formulator. It covers synchronous actions (reducers), asynchronous thunks, memoized selectors, and the workspace service integration.

## Overview

The Data Formulator Redux slice is defined in `src/app/dfSlice.tsx` using Redux Toolkit. It serves as the central state management hub for data tables, visualization configurations, and AI agent interactions.

```mermaid
graph TB
    subgraph "dfSlice.tsx & tableThunks.ts"
        dfActions["dfActions<br/>(Synchronous Reducers)"]
        dfSelectors["dfSelectors<br/>(Memoized Selectors)"]
        AsyncThunks["Async Thunks<br/>loadTable<br/>fetchFieldSemanticType<br/>fetchAvailableModels"]
    end
    
    subgraph "External Services"
        WS["workspaceService.ts<br/>(API / Storage)"]
        DB["workspaceDB.ts<br/>(IndexedDB)"]
    end
    
    subgraph "Redux Store"
        Store["DataFormulatorState"]
    end
    
    dfActions -->|"updates"| Store
    AsyncThunks -->|"API calls"| WS
    AsyncThunks -->|"updates"| Store
    WS -->|"Local cache"| DB
    dfSelectors -->|"reads"| Store
```
**Diagram: Redux State Flow and Service Integration**

Sources: [src/app/dfSlice.tsx:4-166](), [src/app/workspaceService.ts:5-18]()

## Async Thunks

Async thunks handle complex operations involving network requests or multi-step state updates.

### loadTable (Unified Loading)
The `loadTable` thunk in `src/app/tableThunks.ts` is the entry point for all data ingestion. It handles duplicate detection, backend ingestion for database sources, and metadata enrichment.

| Phase | Description | Citation |
|-------|-------------|----------|
| **Duplicate Check** | Compares `contentHash` or `virtual.tableId` against existing tables to avoid redundant loads. | [src/app/tableThunks.ts:97-131]() |
| **Ingestion** | For database sources, calls `CONNECTOR_ACTION_URLS.IMPORT_DATA`. For files, uploads to the workspace. | [src/app/tableThunks.ts:143-164]() |
| **State Update** | Dispatches `dfActions.loadTable` to add the record to the Redux store. | [src/app/tableThunks.ts:182-182]() |
| **Enrichment** | Triggers `fetchFieldSemanticType` and `fetchColumnStats` to profile the new data. | [src/app/tableThunks.ts:183-184]() |

Sources: [src/app/tableThunks.ts:85-202]()

### fetchFieldSemanticType
Calls the backend to infer semantic types (e.g., "temporal", "geographic") for table columns.
- **Backend Endpoint**: `SERVER_PROCESS_DATA_ON_LOAD`
- **Fulfilled Handler**: Updates `table.metadata` with inferred types and applies suggested `displayId` if provided by the agent.

Sources: [src/app/dfSlice.tsx:266-291](), [src/app/dfSlice.tsx:981-1010]()

### fetchAvailableModels
Fetches available LLM model configurations from the backend.
- **Backend Endpoint**: `CHECK_AVAILABLE_MODELS`
- **Logic**: Merges global models (configured via `.env`) with user-defined models in state. It auto-selects a model if `selectedModelId` is undefined.

Sources: [src/app/dfSlice.tsx:327-347](), [src/app/dfSlice.tsx:1012-1034]()

## Workspace Service

`workspaceService.ts` provides a unified API for all workspace operations (Save, Load, List, Delete), abstracting the specific backend mode (`local`, `azure_blob`, or `ephemeral`).

| Function | Responsibility | Citation |
|----------|----------------|----------|
| `loadWorkspace` | Fetches state from server, migrates it, and hydrates input table previews. | [src/app/workspaceService.ts:149-180]() |
| `listWorkspaces` | Aggregates server-side workspaces and local recovery workspaces from `workspaceDB`. | [src/app/workspaceService.ts:128-146]() |
| `saveWorkspace` | Persists state to the server. If in `ephemeral` mode, also saves a recovery snapshot to IndexedDB. | [src/app/workspaceService.ts:188-210]() |

```mermaid
sequenceDiagram
    participant UI as DataThread UI
    participant Redux as Redux (dfSlice)
    participant WS as workspaceService
    participant API as Flask Backend
    participant DB as IndexedDB (Recovery)

    UI->>Redux: dispatch(loadTable)
    Redux->>WS: saveWorkspace(state)
    WS->>API: POST /api/sessions/save
    alt isEphemeralBackend
        WS->>DB: workspaceDB.save(snapshot)
    end
    API-->>WS: 200 OK
    WS-->>Redux: fulfilled
```
**Diagram: Workspace Persistence Sequence**

Sources: [src/app/workspaceService.ts:29-210](), [py-src/data_formulator/routes/sessions.py:62-93]()

## Synchronous Actions (dfActions)

Synchronous actions are defined as reducers in `dfSlice.tsx`.

### Table and Chart Management
- **`createNewChart`**: Generates a new `Chart` object. It calls `autoPopulateMapEncodings` to automatically map latitude/longitude fields if a map chart is selected [src/app/dfSlice.tsx:651-666]().
- **`updateChartEncoding`**: Replaces the `EncodingItem` for a specific channel. Triggers a check for data staleness [src/app/dfSlice.tsx:724-733]().
- **`deleteTable`**: Removes a table and cleans up all dependent charts and concept shelf items [src/app/dfSlice.tsx:506-523]().
- **`promoteDraft`**: Transitions a `DraftNode` (AI proposal) into a permanent `DictTable` and `Chart` in the main workspace [src/app/dfSlice.tsx:636-649]().

### UI and Focus State
- **`setFocused`**: A unified action to set focus on a table, chart, or report. It marks charts as "read" when focused [src/app/dfSlice.tsx:870-903]().
- **`addMessages`**: Pushes notification messages to the global snackbar queue [src/app/dfSlice.tsx:904-907]().

Sources: [src/app/dfSlice.tsx:492-977]()

## Selectors (dfSelectors)

Selectors provide memoized access to derived state, preventing unnecessary re-renders.

| Selector | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `getAllCharts` | Combines user charts and trigger charts. | Uses `createSelector` to merge `state.charts` and charts found in `state.tables[].derive.trigger`. [src/app/dfSlice.tsx:1066-1075]() |
| `getActiveModel` | Resolves the LLM config. | Finds the model matching `selectedModelId` or defaults to the first available model. [src/app/dfSlice.tsx:1054-1056]() |
| `getActiveBaseTableIds` | Lineage resolution. | Identifies the source tables for the currently focused view. [src/app/dfSlice.tsx:1057-1063]() |

Sources: [src/app/dfSlice.tsx:1053-1094]()

## Data Flow: From Load to Visualization

1.  **Ingestion**: `loadTable` thunk is called via `UnifiedDataUploadDialog` [src/views/DataThread.tsx:70]().
2.  **Persistence**: `workspaceService.saveWorkspace` is triggered (often via auto-save middleware) [src/app/workspaceService.ts:188]().
3.  **Metadata**: `fetchFieldSemanticType` populates `table.metadata` [src/app/dfSlice.tsx:266]().
4.  **Concept Shelf**: `dfActions.loadTable` extracts fields into `state.conceptShelfItems` [src/app/dfSlice.tsx:492]().
5.  **Visualization**: `VisualizationView` uses `dfSelectors.getAllCharts` to render the chart using Vega-Lite [src/views/VisualizationView.tsx:51-56]().

Sources: [src/app/tableThunks.ts:85-202](), [src/app/dfSlice.tsx:492-504](), [src/views/VisualizationView.tsx:51-56]()

---

# Page: Examples and Tutorials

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

# Page: Basic Workflow Tutorial

# Basic Workflow Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/df_gas_prices.json](public/df_gas_prices.json)
- [public/df_global_energy.json](public/df_global_energy.json)
- [public/df_movies.json](public/df_movies.json)
- [public/df_stock_prices_live.json](public/df_stock_prices_live.json)
- [public/df_unemployment.json](public/df_unemployment.json)
- [src/app/dfSlice.tsx](src/app/dfSlice.tsx)
- [src/i18n/locales/en/common.json](src/i18n/locales/en/common.json)
- [src/i18n/locales/zh/common.json](src/i18n/locales/zh/common.json)
- [src/views/DataThread.tsx](src/views/DataThread.tsx)
- [src/views/InteractionEntryCard.tsx](src/views/InteractionEntryCard.tsx)
- [src/views/SimpleChartRecBox.tsx](src/views/SimpleChartRecBox.tsx)
- [src/views/VisualizationView.tsx](src/views/VisualizationView.tsx)

</details>



## Purpose and Scope

This tutorial provides a technical walkthrough of the core Data Formulator workflow, demonstrating how to load data, create visualizations, leverage AI-powered transformations via the **Analyst Agent**, and track data lineage. It details the interaction between React components, Redux state, and the Flask backend orchestrating LLM tool calls.

For advanced multi-step transformations and anchoring intermediate results, see [Advanced Data Transformation](10.2). For detailed model configuration and LLM integration, see [Model Configuration and Selection](6.1).

## Workflow Overview

The Data Formulator workflow follows an iterative cycle where users alternate between UI-based chart specification and AI-powered data transformation. The system architecture supports this through three coordinated layers: the React frontend managing user interactions, the Flask backend orchestrating AI operations, and DuckDB storing intermediate results.

### Natural Language to Code Entity Space Mapping

The following diagram bridges user-facing actions to the underlying code entities that handle them.

```mermaid
graph TB
    subgraph "Natural Language Space (User Actions)"
        LoadAction["Load Data"]
        ChatAction["Chat with Agent / Formulate"]
        InspectAction["Inspect Lineage"]
        ReportAction["Write Report"]
    end
    
    subgraph "Code Entity Space (System Implementation)"
        UnifiedUpload["UnifiedDataUploadDialog<br/>[src/views/UnifiedDataUploadDialog.tsx]"]
        AnalystAgent["AnalystAgent Skill Loop<br/>[py-src/data_formulator/agents/analyst_agent.py]"]
        DataThreadComp["DataThread View<br/>[src/views/DataThread.tsx]"]
        ReportViewComp["ReportView / Chartifact<br/>[src/views/ReportView.tsx]"]
        
        DFSlice["Redux State (dfSlice)<br/>[src/app/dfSlice.tsx]"]
        DuckDB["DuckDB Session Manager<br/>[py-src/data_formulator/database/db_manager.py]"]
    end
    
    LoadAction -.-> UnifiedUpload
    ChatAction -.-> AnalystAgent
    InspectAction -.-> DataThreadComp
    ReportAction -.-> ReportViewComp
    
    UnifiedUpload --> DFSlice
    AnalystAgent --> DuckDB
    DuckDB --> DFSlice
    DataThreadComp --> DFSlice
```
**Sources:** [src/views/DataThread.tsx:27-30](), [src/app/dfSlice.tsx:166-170](), [src/views/UnifiedDataUploadDialog.tsx:1-20]()

---

## Step 1: Model Configuration

Before performing any AI-powered transformations, users must configure an LLM provider. Data Formulator uses **LiteLLM** to provide a unified interface to multiple providers.

1.  **Selection:** Users interact with the `ModelSelectionDialog`. Configurations are stored in `DataFormulatorState.models` [src/app/dfSlice.tsx:105-117]().
2.  **Authentication:** Sensitive keys are handled via the `Credential Vault` or environment variables, while non-sensitive metadata is stored in Redux [src/app/dfSlice.tsx:112-115]().
3.  **Active Model:** The `activeModel` ID determines which configuration is sent to the backend `/api/agent/analyst-streaming` endpoint during formulation.

**Sources:** [src/app/dfSlice.tsx:105-117](), [src/views/VisualizationView.tsx:55-57]()

---

## Step 2: Data Loading

Data Formulator supports multiple ingestion methods, unified under the `UnifiedDataUploadDialog` [src/views/UnifiedDataUploadDialog.tsx:1-20]().

### The Data Loading Pipeline

```mermaid
sequenceDiagram
    participant User
    participant UI as UnifiedDataUploadDialog
    participant Store as Redux (dfSlice)
    participant Backend as Flask (tables_bp)
    participant DB as DuckDB

    User->>UI: Upload File / Paste Text
    UI->>Backend: POST /api/tables/upload-workspace-table
    Backend->>DB: Register Parquet/CSV in Session
    DB-->>Backend: Table Metadata (schema)
    Backend-->>UI: Table ID & Schema
    UI->>Store: dispatch(addTableToStore)
    Store->>Store: Update conceptShelfItems
```

**Key Implementation Details:**
*   **Sample Datasets:** Loaded as JSON files (e.g., `df_movies.json`) and parsed into `DictTable` structures [public/df_movies.json:1]().
*   **AI-Extraction:** The `DataLoadingChat` allows users to paste raw text or images. The agent uses the `extract_data` skill to produce structured tables [src/views/DataThread.tsx:70-74]().
*   **DuckDB Integration:** All loaded tables are registered in a session-specific DuckDB instance to allow for SQL-based transformations later [src/app/dfSlice.tsx:78]().

**Sources:** [src/app/dfSlice.tsx:18-22](), [src/views/DataThread.tsx:68-70](), [public/df_movies.json:1]()

---

## Step 3: Chart Configuration and "Formulate"

Visualizations are defined in the `EncodingShelfCard` [src/views/EncodingShelfCard.tsx:1-20]().

1.  **Direct Mapping:** Dragging existing fields from the `ConceptShelf` to `EncodingBox` (e.g., `x`, `y`, `color`) updates the `Chart` object in Redux [src/app/dfSlice.tsx:39-47]().
2.  **Natural Language Specification:** If a user types a concept that doesn't exist (e.g., "Total Profit" when only "Revenue" and "Cost" exist), the chart is marked as "stale" or "incomplete".
3.  **Triggering the Agent:** Clicking the "Formulate" button (or sending a message in `SimpleChartRecBox`) triggers the **Analyst Agent** [src/views/SimpleChartRecBox.tsx:26-35]().

**Sources:** [src/app/dfSlice.tsx:39-47](), [src/views/SimpleChartRecBox.tsx:31-35]()

---

## Step 4: The Analyst Agent Loop

The `AnalystAgent` is a unified agent that uses tool-calling to fulfill user requests. It replaces the legacy separate data and visualization agents.

### Analyst Agent Tool Flow

```mermaid
graph LR
    subgraph "AnalystAgent Turn [py-src/data_formulator/agents/analyst_agent.py]"
        Input["User Request + Encodings"]
        Loop{"Tool Call Loop"}
        
        Tool1["inspect_source_data"]
        Tool2["execute_python_script<br/>(via Sandbox)"]
        Tool3["visualize<br/>(Vega-Lite generation)"]
        Tool4["write_report"]
        
        Finish["Final Response"]
    end

    Input --> Loop
    Loop --> Tool1
    Tool1 --> Loop
    Loop --> Tool2
    Tool2 --> Loop
    Loop --> Tool3
    Tool3 --> Loop
    Loop --> Tool4
    Tool4 --> Finish
```

**Execution Details:**
*   **Sandbox:** Python code generated by the agent is executed in a `SandboxSession` to ensure safety and persistence of variables across tool calls [src/views/VisualizationView.tsx:95-97]().
*   **Streaming Status:** While the agent works, the `ThinkingStepsBanner` in the `DataThread` view displays real-time progress (e.g., "Running code...", "Inspecting data...") using the NDJSON streaming protocol [src/views/DataThread.tsx:145-156]().
*   **NDJSON Protocol:** The backend streams events like `heartbeat`, `notification`, and `action` to the frontend [src/app/dfSlice.tsx:62-67]().

**Sources:** [src/views/DataThread.tsx:145-156](), [src/app/dfSlice.tsx:62-67](), [src/views/SimpleChartRecBox.tsx:90-104]()

---

## Step 5: Results and Lineage Tracking

Once the agent completes a turn, the results are materialized in the UI.

### Visualization and Data View
*   **VisualizationView:** Renders the resulting chart using the `Flint` engine and `vega-embed` [src/views/VisualizationView.tsx:51-56]().
*   **FreeDataView:** Displays the underlying `DictTable`, including any newly derived columns [src/views/VisualizationView.tsx:89-92]().

### Data Lineage in DataThread
The `DataThread` component visualizes the relationship between tables, triggers (user actions), and charts [src/views/DataThread.tsx:27-30]().

*   **Nodes:** Represents `LoadedTableNode`, `Trigger`, and `Chart` [src/views/DataThread.tsx:30]().
*   **Lineage:** Tracks how a derived table was produced from a base table via a specific agent interaction [src/views/DataThread.tsx:68]().
*   **Interaction Cards:** The `InteractionEntryCard` displays the conversation history, including the agent's "thinking" steps and code snippets [src/views/InteractionEntryCard.tsx:110-116]().

**Sources:** [src/views/DataThread.tsx:27-30](), [src/views/VisualizationView.tsx:51-56](), [src/views/InteractionEntryCard.tsx:110-116]()

---

## Step 6: Reporting

After exploring and creating multiple charts, users can generate a summary report.

1.  **Trigger:** User asks the agent to "Write a report summarizing the exploration" [src/views/SimpleChartRecBox.tsx:60-63]().
2.  **Skill Loading:** The agent loads the `report` skill and uses the `write_report` tool.
3.  **Rendering:** The `ReportView` renders the generated Markdown. Embedded charts are managed by the **Chartifact** system, which allows users to select specific visualizations to include in the final document [src/app/dfSlice.tsx:137-164]().

**Sources:** [src/views/SimpleChartRecBox.tsx:60-63](), [src/app/dfSlice.tsx:137-164]()

---

# Page: Advanced Data Transformation

# Advanced Data Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-src/data_formulator/agents/agent_data_loading_chat.py](py-src/data_formulator/agents/agent_data_loading_chat.py)
- [py-src/data_formulator/routes/agents.py](py-src/data_formulator/routes/agents.py)
- [src/i18n/locales/en/common.json](src/i18n/locales/en/common.json)
- [src/i18n/locales/zh/common.json](src/i18n/locales/zh/common.json)
- [src/views/AgentPausePanel.tsx](src/views/AgentPausePanel.tsx)
- [src/views/DataLoadingChat.tsx](src/views/DataLoadingChat.tsx)
- [src/views/InteractionEntryCard.tsx](src/views/InteractionEntryCard.tsx)
- [src/views/SimpleChartRecBox.tsx](src/views/SimpleChartRecBox.tsx)
- [tests/backend/agents/test_data_loading_discovery_tools.py](tests/backend/agents/test_data_loading_discovery_tools.py)
- [tests/frontend/unit/views/ClarificationPanel.test.tsx](tests/frontend/unit/views/ClarificationPanel.test.tsx)

</details>



This page demonstrates advanced data transformation capabilities in Data Formulator, including multi-step derivations, natural language prompting, AI-assisted ideation, iterative refinement, the data operations discovery flow, and the clarification/pause system. This builds on basic data loading and visualization covered in [Basic Workflow Tutorial](#10.1).

For live data sources and auto-refresh functionality, see [Working with Live Data Sources](#10.3). For AI agent system details, see [Unified Analyst Agent](#6.2) and [Data Transformation Pipeline](#6.3).

---

## Multi-Step Data Derivations

Data Formulator supports chaining multiple transformations to build complex analytical pipelines. Each transformation creates a new derived table that references its parent tables, forming a lineage graph.

### Derivation Chain Structure

```mermaid
graph TB
    BaseTable["Base Table (cars.csv)<br/>source: undefined<br/>anchored: false"]
    
    DerivedTable1["Derived Table 1<br/>derive.source: [cars.csv]<br/>derive.code: SQL/Python<br/>derive.trigger.instruction"]
    
    DerivedTable2["Derived Table 2<br/>derive.source: [table-1]<br/>derive.code: SQL/Python<br/>derive.trigger.instruction"]
    
    DerivedTable3["Derived Table 3<br/>derive.source: [table-1, cars.csv]<br/>Multiple source merge"]
    
    AnchoredTable["Anchored Table<br/>anchored: true<br/>Stops lineage traversal"]
    
    BaseTable -->|"Transformation 1"| DerivedTable1
    DerivedTable1 -->|"Transformation 2"| DerivedTable2
    BaseTable -->|"Merge operation"| DerivedTable3
    DerivedTable1 -->|"Merge operation"| DerivedTable3
    DerivedTable2 -->|"Anchor point"| AnchoredTable
    
    TriggerCard1["TriggerCard<br/>instruction<br/>displayInstruction<br/>chart snapshot"]
    TriggerCard2["TriggerCard<br/>instruction<br/>displayInstruction<br/>chart snapshot"]
    
    DerivedTable1 -.stores.-> TriggerCard1
    DerivedTable2 -.stores.-> TriggerCard2
```

Each derived table stores a `derive` property containing:
- **source**: Array of parent table IDs.
- **code**: Generated SQL or Python transformation code.
- **dialog**: LLM conversation history for refinement.
- **trigger**: Context including instruction, chart configuration, and source table references.

**Sources:** [src/components/ComponentType.ts:31-40](), [src/views/DataThread.tsx:686-872]()

### Lineage Visualization in DataThread

The `DataThread` component [src/views/DataThread.tsx:686-1250]() displays the complete derivation chain:

```mermaid
graph LR
    subgraph "DataThread UI Components"
        ThreadView["DataThread Component"]
        ThreadGroups["SingleThreadGroupView<br/>Per derivation branch"]
        TableCards["Table Cards<br/>buildTableCard()"]
        TriggerCards["TriggerCard Components<br/>Shows transformation context"]
        ChartCards["Chart Cards<br/>Associated visualizations"]
    end
    
    subgraph "State Tracking"
        Tables["tables: DictTable[]"]
        Triggers["getTriggers()<br/>Extracts derivation chain"]
        FocusState["focusedTableId<br/>focusedChartId"]
    end
    
    ThreadView --> ThreadGroups
    ThreadGroups --> TableCards
    ThreadGroups --> TriggerCards
    ThreadGroups --> ChartCards
    
    Tables --> Triggers
    Triggers --> ThreadView
    FocusState --> ThreadView
```

The visualization is constructed by:
1. **getTriggers()** [src/app/utils.ts:1-100]() recursively walks the `derive.source` references.
2. **SingleThreadGroupView** [src/views/DataThread.tsx:686-872]() renders each branch.
3. **TriggerCard** [src/views/EncodingShelfCard.tsx:131-250]() displays transformation instructions with highlighted field names.

**Sources:** [src/views/DataThread.tsx:686-1250](), [src/app/utils.ts:1-150]()

---

## Data Operations Discovery Flow

Data Formulator uses a specialized `DataLoadingAgent` to discover and preview data from external sources or unstructured inputs.

### Discovery Pipeline

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt["User: 'Find sales data in Postgres'"]
        AgentChat["DataLoadingChat.tsx"]
    end

    subgraph "Code Entity Space"
        DiscoveryAgent["DataLoadingAgent (agent_data_loading_chat.py)"]
        ListTool["_tool_list_data"]
        FindTool["_tool_find_data"]
        ProbeTool["_tool_probe_data"]
        PreviewTool["_tool_show_user_data_preview"]
    end

    UserPrompt --> AgentChat
    AgentChat --> DiscoveryAgent
    DiscoveryAgent --> ListTool
    DiscoveryAgent --> FindTool
    FindTool --> ProbeTool
    ProbeTool --> PreviewTool
    PreviewTool --> AgentChat
```

**Sources:** [py-src/data_formulator/agents/agent_data_loading_chat.py:37-111](), [src/views/DataLoadingChat.tsx:51-53]()

### Key Discovery Tools
The `DataLoadingAgent` provides several tools for navigating and extracting data:
*   **`list_data`**: Browses the catalog hierarchy of connected sources [py-src/data_formulator/agents/agent_data_loading_chat.py:45]().
*   **`find_data`**: Regex search across cached catalogs [py-src/data_formulator/agents/agent_data_loading_chat.py:46]().
*   **`probe_data`**: Runs a bounded read (count, distinct values, sample) to size a slice before loading [py-src/data_formulator/agents/agent_data_loading_chat.py:48]().
*   **`show_user_data_preview`**: Renders an interactive table preview with a "Load" button [py-src/data_formulator/agents/agent_data_loading_chat.py:49]().

**Sources:** [py-src/data_formulator/agents/agent_data_loading_chat.py:40-53](), [tests/backend/agents/test_data_loading_discovery_tools.py:84-202]()

---

## Clarification and Pause System

When an agent encounters ambiguity or requires user selection (e.g., choosing between multiple possible load plans), it triggers the **Agent Pause** system.

### Clarification Architecture

```mermaid
graph TB
    subgraph "System Names"
        Analyst["AnalystAgent"]
        PauseUI["AgentPausePanel.tsx"]
        Clarify["ClarificationPanel"]
        Explain["ExplanationPanel"]
    end

    subgraph "Code Entities"
        ToolCall["Tool: propose_load_plan"]
        PauseState["InteractionEntry.status = 'paused'"]
        Response["ClarificationResponse"]
    end

    Analyst --> ToolCall
    ToolCall --> PauseState
    PauseState --> Clarify
    Clarify --> Response
    Response --> Analyst
```

**Sources:** [src/views/AgentPausePanel.tsx:4-19](), [src/views/SimpleChartRecBox.tsx:50-51]()

### AgentPausePanel Components
The system uses a unified chrome for all "agent pause" moments [src/views/AgentPausePanel.tsx:4-19]():
1.  **`ClarificationPanel`**: Used when the agent asks a question or presents multiple data loading options (`DataOperation`) [src/views/AgentPausePanel.tsx:144-168]().
2.  **`ExplanationPanel`**: Renders agent answers and suggested follow-up chart actions [src/views/AgentPausePanel.tsx:149-152]().

**Body Types:**
*   **Single Choice**: Rendered as buttons or radio groups [tests/frontend/unit/views/ClarificationPanel.test.tsx:109-132]().
*   **Free Text**: An inline `TextField` for the user to type specific instructions [tests/frontend/unit/views/ClarificationPanel.test.tsx:169-205]().
*   **Data Operation**: Displays a `DataOperationCard` for multi-table load confirmation [src/views/AgentPausePanel.tsx:37-38]().

**Sources:** [src/views/AgentPausePanel.tsx:73-138](), [tests/frontend/unit/views/ClarificationPanel.test.tsx:33-205]()

---

## Iterative Refinement

Refinement allows modifying existing transformations without starting from scratch by maintaining conversation context.

### Refinement Request Structure

When refinement conditions are met (table has dialog, not anchored, same sources, formulate mode), the request includes conversation history:

```typescript
// Refinement request to /refine-data
{
  token: string,
  mode: 'formulate',
  input_tables: DictTable[],
  chart_type: string,
  chart_encodings: {[channel: string]: string},
  dialog: Message[],                    // Conversation history
  latest_data_sample: any[],            // Current table preview
  new_instruction: string,              // Additional refinement request
  model: ModelConfig,
  max_repair_attempts: number,
  agent_coding_rules: string[],
  language: 'sql' | 'python'
}
```

The backend agent uses the dialog history to understand context and make incremental modifications rather than regenerating the entire transformation.

**Sources:** [src/views/EncodingShelfCard.tsx:606-628]()

### Iteration UI in DataThread
The `PlanStepsView` [src/views/InteractionEntryCard.tsx:110-135]() provides visual feedback during long-running or multi-step refinements:
*   **Shimmer Animation**: Applied to the active step during streaming [src/views/InteractionEntryCard.tsx:70-83]().
*   **Step Icons**: Semantic icons (Terminal, Search, Graph) derived from the agent's step descriptions [src/views/InteractionEntryCard.tsx:28-39]().

**Sources:** [src/views/InteractionEntryCard.tsx:42-105](), [src/views/SimpleChartRecBox.tsx:90-127]()

---

## Advanced Techniques

### SQL vs Python Transformations

The system automatically selects the transformation language:

```mermaid
graph TB
    CheckVirtual{"Any input table<br/>has virtual property?"}
    UseSql["language: 'sql'<br/>Execute in DuckDB<br/>Result may be virtual"]
    UsePython["language: 'python'<br/>Execute in sandbox<br/>Result is materialized"]
    
    CheckVirtual -->|"Yes"| UseSql
    CheckVirtual -->|"No"| UsePython
```

**Virtual tables** [src/components/ComponentType.ts:184-190]():
```typescript
interface VirtualTable {
    tableId: string,    // DuckDB table name
    rowCount: number    // Total row count
}
```

Virtual tables store data in DuckDB without loading into memory, enabling efficient operations on large datasets. SQL transformations on virtual tables produce virtual results, while Python transformations always materialize data.

**Sources:** [src/views/EncodingShelfCard.tsx:568](), [src/components/ComponentType.ts:184-190]()

### Refresh Propagation

When a base table is updated, all derived tables are automatically refreshed by recursively re-executing their transformation code [src/views/DataThread.tsx:810-872]():

```typescript
const refreshDerivedTables = async (
    sourceTableId: string, 
    newRows: any[]
) => {
    const derivedTables = tables.filter(
        t => t.derive?.source?.includes(sourceTableId)
    );
    
    for (const derivedTable of derivedTables) {
        if (derivedTable.derive && derivedTable.derive.code) {
            // Re-execute transformation logic...
            // Update table and recurse
            await refreshDerivedTables(derivedTable.id, result.rows);
        }
    }
};
```

This ensures the entire derivation chain stays consistent when upstream data changes.

**Sources:** [src/views/DataThread.tsx:810-872]()

---

# Page: Working with Live Data Sources

# Working with Live Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-src/data_formulator/data_connector.py](py-src/data_formulator/data_connector.py)
- [py-src/data_formulator/data_loader/external_data_loader.py](py-src/data_formulator/data_loader/external_data_loader.py)
- [src/app/useDataRefresh.tsx](src/app/useDataRefresh.tsx)
- [src/views/DataSourceSidebar.tsx](src/views/DataSourceSidebar.tsx)
- [src/views/RefreshDataDialog.tsx](src/views/RefreshDataDialog.tsx)

</details>



This document explains how Data Formulator supports live data sources that automatically refresh at specified intervals. Live data sources enable real-time monitoring and analysis by continuously pulling updated data from external databases, APIs, or streaming endpoints.

For information about initially connecting to external databases, see [External Data Loaders](#5.2). For managing tables in the database, see [Database Table Manager](#5.1).

---

## Overview

Data Formulator's live data feature allows tables imported from external sources to be automatically refreshed on a schedule. When live data is enabled, the system:

1.  Stores connection metadata for each imported table.
2.  Periodically re-imports data from the original source via the `useDataRefresh` hook [src/app/useDataRefresh.tsx:38-45]().
3.  Detects changes using content hashing or backend-provided flags [src/app/useDataRefresh.tsx:136-143]().
4.  Propagates updates through dependent derived tables.
5.  Automatically updates visualizations.

**Sources**: [src/app/useDataRefresh.tsx:38-45](), [py-src/data_formulator/data_connector.py:4-19]()

---

## Live Data Architecture

The live data system uses a split-responsibility architecture where the frontend manages refresh timing and the backend manages data connections and catalog synchronization.

### System Components Diagram

```mermaid
graph TB
    subgraph "Frontend React"
        DataSourceSidebar["DataSourceSidebar.tsx<br/>Catalog Tree & Sources"]
        useDataRefresh["useDataRefresh Hook<br/>Refresh Logic & Timers"]
        RefreshDialog["RefreshDataDialog.tsx<br/>Manual/File Refresh UI"]
        dfSlice["dfSlice.ts<br/>Refresh Config State"]
    end
    
    subgraph "Backend Flask"
        DataConnector["DataConnector.py<br/>Blueprint Generator"]
        ExternalLoader["ExternalDataLoader.py<br/>Source-specific Logic"]
        CatalogSync["/sync-catalog-metadata<br/>Metadata Management"]
        RefreshEndpoint["/refresh-data<br/>Connector Route"]
    end
    
    subgraph "External Sources"
        Database["PostgreSQL/MySQL<br/>BigQuery/Kusto"]
        Streaming["JSON/CSV Streams<br/>REST APIs"]
    end
    
    useDataRefresh -->|"triggers"| RefreshEndpoint
    useDataRefresh -->|"fetches"| Streaming
    DataSourceSidebar -->|"configures"| dfSlice
    dfSlice -->|"drives"| useDataRefresh
    RefreshEndpoint -->|"instantiates"| DataConnector
    DataConnector -->|"uses"| ExternalLoader
    ExternalLoader -->|"queries"| Database
    RefreshDialog -->|"manual update"| dfSlice
```

**Key Design Principles**:
- **Unified Analyst Agent Integration**: Large tables are handed off to the conversational data-loading chat instead of direct full import [src/views/DataSourceSidebar.tsx:102-107]().
- **Progress Reporting**: Long-running catalog listings report progress via a registry, allowing the frontend to poll status [py-src/data_formulator/data_connector.py:64-68]().
- **Change Detection**: Backend returns a `data_changed` flag; if false, the frontend skips resampling to save resources [src/app/useDataRefresh.tsx:136-143]().

**Sources**: [src/app/useDataRefresh.tsx:38-55](), [py-src/data_formulator/data_connector.py:64-89](), [src/views/DataSourceSidebar.tsx:102-107]()

---

## Data Source Configuration

### Refresh Configuration State

The frontend manages refresh settings through the `refreshConfigs` selector, which tracks which tables require periodic updates [src/app/useDataRefresh.tsx:41-45]().

| Property | Description |
| :--- | :--- |
| `autoRefresh` | Boolean flag to enable periodic background updates. |
| `refreshIntervalSeconds` | Duration between refresh attempts. |
| `connectorId` | ID of the `DataConnector` responsible for the source [src/app/useDataRefresh.tsx:118-121](). |
| `url` | Endpoint for streaming JSON/CSV data [src/app/useDataRefresh.tsx:61-65](). |

### Catalog Metadata Sync

The system synchronizes catalog metadata to provide users with searchable, annotated views of external data sources. The `DataSourceSidebar` uses a `VirtualizedCatalogTree` to display this hierarchy [src/views/DataSourceSidebar.tsx:41-43]().

**Sources**: [src/app/useDataRefresh.tsx:41-45](), [src/views/DataSourceSidebar.tsx:41-43]()

---

## Data Refresh Implementation

### Automatic Refresh Hook (`useDataRefresh`)

The `useDataRefresh` hook is the central engine for live data. It maintains timers for each table and handles both streaming URLs and database connectors [src/app/useDataRefresh.tsx:38-45]().

**1. Streaming Refresh (`fetchStreamData`)**:
Fetches raw text from a URL, attempts to parse it as JSON (array) or CSV/TSV, and returns new rows [src/app/useDataRefresh.tsx:60-97]().

**2. Database Refresh (`refreshDatabaseTable`)**:
Calls the backend `REFRESH_DATA` endpoint. The backend performs the heavy lifting, and the frontend only requests a fresh sample if `data_changed` is true [src/app/useDataRefresh.tsx:112-161]().

```mermaid
sequenceDiagram
    participant Hook as useDataRefresh
    participant API as Backend API
    participant Connector as DataConnector
    participant DB as External Source

    Hook->>API: POST /refresh-data (connector_id, table_name)
    API->>Connector: refresh_data()
    Connector->>DB: Execute Query
    DB-->>Connector: Result Set
    Connector->>Connector: Compute Hash & Update Storage
    Connector-->>API: {data_changed: true, content_hash: "..."}
    API-->>Hook: {data_changed: true}
    Hook->>API: POST /sample-table
    API-->>Hook: [New Sample Rows]
```

**Sources**: [src/app/useDataRefresh.tsx:60-161](), [py-src/data_formulator/data_connector.py:127-135]()

---

## Manual Refresh and File Updates

The `RefreshDataDialog` provides a UI for manually updating data or replacing a table's contents via file upload, paste, or URL [src/views/RefreshDataDialog.tsx:59-64]().

### Validation Logic
Before a refresh is accepted, the system validates that the schema of the new data matches the existing table [src/views/RefreshDataDialog.tsx:81-111]():
- Column count must match.
- Column names must be identical (order-independent).
- Missing or extra columns trigger an error message [src/views/RefreshDataDialog.tsx:99-108]().

**Sources**: [src/views/RefreshDataDialog.tsx:59-111]()

---

## External Data Connector Lifecycle

The `DataConnector` class wraps `ExternalDataLoader` implementations to provide a standardized Flask Blueprint [py-src/data_formulator/data_connector.py:4-19]().

### Catalog Progress Registry
For sources like Kusto or large databases where enumerating tables is slow, the connector uses a thread-safe registry to report progress [py-src/data_formulator/data_connector.py:64-77]().

```python
def _set_catalog_progress(connector_id: str, message: str) -> None:
    with _CATALOG_PROGRESS_LOCK:
        _CATALOG_PROGRESS[connector_id] = {
            "message": message,
            "updated_at": time.time(),
        }
```

### Automatic Reconnection
The system implements an auto-reconnect policy with exponential backoff to handle transient network blips during refresh operations [py-src/data_formulator/data_connector.py:54-58]().

**Sources**: [py-src/data_formulator/data_connector.py:4-77](), [py-src/data_formulator/data_connector.py:54-58]()

---

## Security and Performance

### Large Table Handling
Direct import is discouraged for tables exceeding **1,000,000 rows** or **512 MB** uncompressed [src/views/DataSourceSidebar.tsx:106-107](). These tables are redirected to the conversational loader where users can apply filters or aggregations before importing [src/views/DataSourceSidebar.tsx:121-126]().

### SQL Injection Prevention
The `ExternalDataLoader` base class provides utilities for building safe `WHERE` clauses [py-src/data_formulator/data_loader/external_data_loader.py:140-158]().
- `_esc_id`: Quotes SQL identifiers and rejects dangerous characters like semicolons or null bytes [py-src/data_formulator/data_loader/external_data_loader.py:120-129]().
- `build_where_clause`: Uses parameterized execution (placeholders) to prevent injection [py-src/data_formulator/data_loader/external_data_loader.py:181-190]().

**Sources**: [src/views/DataSourceSidebar.tsx:106-126](), [py-src/data_formulator/data_loader/external_data_loader.py:120-190]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/log-sanitization.mdc](.cursor/rules/log-sanitization.mdc)
- [py-src/data_formulator/error_handler.py](py-src/data_formulator/error_handler.py)
- [py-src/data_formulator/security/log_sanitizer.py](py-src/data_formulator/security/log_sanitizer.py)
- [src/views/LocalInstallUpgradePanel.tsx](src/views/LocalInstallUpgradePanel.tsx)
- [src/views/LogViewerDialog.tsx](src/views/LogViewerDialog.tsx)
- [src/views/MessageSnackbar.tsx](src/views/MessageSnackbar.tsx)
- [tests/backend/errors/test_error_handler.py](tests/backend/errors/test_error_handler.py)
- [tests/backend/security/test_log_sanitizer.py](tests/backend/security/test_log_sanitizer.py)

</details>



This page provides diagnostic guidance and solutions for common issues encountered when installing, configuring, and using Data Formulator. It covers installation problems, model configuration failures, data loading errors, AI agent issues, and runtime errors.

For information about initial setup and configuration, see [Configuration](#2.3). For development environment issues, see [Local Development Setup](#8.1).

---

## Diagnostic Tools and Logging

Data Formulator provides built-in tools to inspect the internal state and backend logs, which are essential for debugging connectivity and execution issues.

### Backend Log Viewer
For local installations, the `LogViewerDialog` provides direct access to the server logs located at `<DATA_FORMULATOR_HOME>/logs/data_formulator.log`.

*   **Access:** Click the terminal icon in the AppBar (only visible when `serverConfig.IS_LOCAL_MODE` is true) [src/views/LogViewerDialog.tsx:7-14]().
*   **Features:**
    *   **Tail Logs:** View the latest 500 lines of server output [src/views/LogViewerDialog.tsx:44]().
    *   **Saved State:** Inspect the raw JSON of the `activeWorkspace` session state [src/views/LogViewerDialog.tsx:128-148]().
    *   **Auto-Folding:** Large JSON objects in logs (like agent conversations) are automatically folded for readability [src/views/LogViewerDialog.tsx:59-81]().

### Message Snackbar and Diagnostics
The `MessageSnackbar` component tracks all system notifications, errors, and warnings.

*   **Diagnostics:** Error messages from backend agents often include a `diagnostics` payload. Clicking "diagnostics" in the snackbar reveals the full JSON metadata for the failure [src/views/MessageSnackbar.tsx:53-101]().
*   **History:** The system retains the latest 30 messages, grouped by content to prevent flooding [src/views/MessageSnackbar.tsx:149-173]().

**Sources:** [src/views/LogViewerDialog.tsx:1-15]() [src/views/MessageSnackbar.tsx:19-27]()

---

## Installation and Setup Issues

### Python Version and Dependency Conflicts
Data Formulator requires Python 3.9 or higher.

**Problem: Installation fails with dependency conflicts**
**Solution:**
1. Create a fresh virtual environment.
2. Upgrade pip: `pip install --upgrade pip`.
3. Install via `pip install data_formulator`.

### Local Install Upgrade Panel
If you are using a hosted or anonymous deployment, certain features like database connectors are disabled for security [src/views/LocalInstallUpgradePanel.tsx:5-10]().

**Problem: "Data connectors require a local install" message appears.**
**Solution:** Follow the instructions in the `LocalInstallUpgradePanel` to install locally using `uvx`:
```bash
uvx --prerelease=allow data-formulator
```
This unlocks:
*   Live database connectors (Postgres, MySQL, Kusto, etc.) [src/views/LocalInstallUpgradePanel.tsx:126-132]().
*   Persistent workspaces and agent knowledge [src/views/LocalInstallUpgradePanel.tsx:138-140]().
*   Local credential management [src/views/LocalInstallUpgradePanel.tsx:142-144]().

**Sources:** [src/views/LocalInstallUpgradePanel.tsx:32-37]() [src/views/LocalInstallUpgradePanel.tsx:125-145]()

---

## Model Configuration and Connectivity

### Model Testing Workflow

```mermaid
graph TB
    User["User adds model in<br/>ModelSelectionDialog"]
    Config["ModelConfig object<br/>[src/app/dfSlice.ts]"]
    Hash["simpleHash function<br/>generates model.id"]
    TestEndpoint["POST /test-model<br/>[py-src/data_formulator/routes/model_routes.py]"]
    GetClient["get_client function<br/>[py-src/data_formulator/agents/client_utils.py]"]
    ClientClass["Client or OpenAIClientAdapter<br/>[py-src/data_formulator/agents/client.py]"]
    LLM_API["External LLM API<br/>(OpenAI, Azure, LiteLLM)"]
    
    User --> Config
    Config --> Hash
    Hash --> TestEndpoint
    TestEndpoint --> GetClient
    GetClient --> ClientClass
    ClientClass --> LLM_API
    
    LLM_API -->|"Success"| Success["status: 'ok'"]
    LLM_API -->|"Failure"| Error["AppError / ErrorCode<br/>[py-src/data_formulator/errors.py]"]
```

**Sources:** [py-src/data_formulator/agents/client_utils.py:26-158]() [src/views/ModelSelectionDialog.tsx:79-178]()

### Unified Error Classification
The backend uses `classify_and_wrap_llm_error` to map raw exceptions from providers into structured `AppError` objects [py-src/data_formulator/error_handler.py:76-100]().

| Error Code | Common Cause | Fix |
| :--- | :--- | :--- |
| `LLM_AUTH_FAILED` | 401 Unauthorized / Invalid Key | Check `api_key` in `ModelConfig` [py-src/data_formulator/error_handler.py:57-58]() |
| `LLM_RATE_LIMIT` | 429 Too Many Requests | Wait for quota reset; `retry` flag is set to `True` [py-src/data_formulator/error_handler.py:59-60]() |
| `LLM_CONTEXT_TOO_LONG` | Input data exceeds token limit | Reduce table rows or simplify instructions [py-src/data_formulator/error_handler.py:61-62]() |
| `LLM_TIMEOUT` | Network/Connection issues | Check `api_base` URL or increase `formulateTimeoutSeconds` [py-src/data_formulator/error_handler.py:65-66]() |
| `LLM_CONTENT_FILTERED` | Responsible AI trigger | Modify prompt to avoid sensitive/flagged content [py-src/data_formulator/error_handler.py:69-70]() |

**Sources:** [py-src/data_formulator/error_handler.py:55-73]() [py-src/data_formulator/errors.py:9-30]()

---

## Security and Data Privacy

### Log Sanitization
If you are sharing logs for troubleshooting, Data Formulator automatically attempts to redact sensitive information via `SensitiveDataFilter` [py-src/data_formulator/security/log_sanitizer.py:191-192]().

*   **Redacted Data:** Passwords in URLs, `api_key`, `client_secret`, `Bearer` tokens, and `connection_string` values are replaced with `***` or `[REDACTED]` [py-src/data_formulator/security/log_sanitizer.py:41-54]().
*   **Verification:** You can verify sanitization behavior in the test suite [tests/backend/security/test_log_sanitizer.py:29-172]().

### Error Response Safety
The `classify_and_wrap_llm_error` function ensures that original exception messages containing secrets (like full connection strings) are preserved in server logs but **never** sent to the client [py-src/data_formulator/error_handler.py:76-83](). The client only receives a `safe_message` [py-src/data_formulator/error_handler.py:84]().

**Sources:** [py-src/data_formulator/security/log_sanitizer.py:107-188]() [py-src/data_formulator/error_handler.py:133-142]()

---

## AI Agent and Sandbox Issues

### Python Execution Failures
When the Analyst Agent generates Python code, it is executed in a `SandboxSession`.

*   **Problem:** Code fails with `ImportError`.
    *   **Cause:** The sandbox only allows a pre-defined set of libraries (e.g., `pandas`, `numpy`).
    *   **Solution:** The agent should automatically attempt to repair the code using the error message [py-src/data_formulator/error_handler.py:87-100]().
*   **Problem:** Sandbox execution times out.
    *   **Solution:** Increase the timeout in the application settings. This is handled by the `stream_error_event` if the backend process hangs [py-src/data_formulator/error_handler.py:107-130]().

### Streaming Warnings
During an agent session, non-fatal issues (like a failed tool call that was recovered) are sent as `warning` events in the NDJSON stream [py-src/data_formulator/error_handler.py:137-157]().

*   **Logic:** Warnings are accumulated in `flask.g` and flushed to the frontend without terminating the request [py-src/data_formulator/error_handler.py:160-184]().

**Sources:** [py-src/data_formulator/error_handler.py:107-130]() [py-src/data_formulator/error_handler.py:182-194]()

---

## Visualization and UI Troubleshooting

### Chart Rendering Pipeline

```mermaid
graph LR
    Chart["Chart object<br/>[src/app/dfSlice.ts]"]
    Assemble["assembleVegaChart<br/>[src/app/utils.tsx]"]
    VegaEmbed["vega-embed<br/>Library"]
    ErrorBound["AppError Boundary<br/>[src/app/App.tsx]"]
    
    Chart --> Assemble
    Assemble --> VegaEmbed
    VegaEmbed -->|"Render Fail"| ErrorBound
    ErrorBound --> MessageSnackbar["MessageSnackbar<br/>[src/views/MessageSnackbar.tsx]"]
```

**Common Visualization Issues:**
*   **Empty Chart:** Verify that the `prepVisTable` function is receiving data. Check the `ConceptShelf` to ensure fields are correctly mapped.
*   **Type Mismatch:** If a quantitative field is treated as nominal, Vega-Lite may fail. Use the `SelectableDataGrid` to verify inferred types [src/app/dfSlice.ts]().

**Sources:** [src/views/MessageSnackbar.tsx:103-146]() [src/app/utils.tsx]()

---

# Page: Security Considerations

# Security Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.template](.env.template)
- [docker-compose.yml](docker-compose.yml)
- [py-src/data_formulator/agents/reasoning_log.py](py-src/data_formulator/agents/reasoning_log.py)
- [py-src/data_formulator/auth/gateways/oidc_gateway.py](py-src/data_formulator/auth/gateways/oidc_gateway.py)
- [py-src/data_formulator/auth/token_store.py](py-src/data_formulator/auth/token_store.py)
- [py-src/data_formulator/sandbox/docker_sandbox.py](py-src/data_formulator/sandbox/docker_sandbox.py)
- [py-src/data_formulator/sandbox/local_sandbox.py](py-src/data_formulator/sandbox/local_sandbox.py)
- [py-src/data_formulator/sandbox/not_a_sandbox.py](py-src/data_formulator/sandbox/not_a_sandbox.py)
- [py-src/data_formulator/security/path_safety.py](py-src/data_formulator/security/path_safety.py)
- [py-src/data_formulator/security/sanitize.py](py-src/data_formulator/security/sanitize.py)
- [src/app/AuthButton.tsx](src/app/AuthButton.tsx)
- [src/app/OidcCallback.tsx](src/app/OidcCallback.tsx)
- [src/app/oidcConfig.ts](src/app/oidcConfig.ts)
- [src/views/SourceTableShelf.tsx](src/views/SourceTableShelf.tsx)
- [tests/backend/agents/test_reasoning_logger.py](tests/backend/agents/test_reasoning_logger.py)
- [tests/backend/auth/test_oidc_gateway.py](tests/backend/auth/test_oidc_gateway.py)
- [tests/backend/auth/test_token_store.py](tests/backend/auth/test_token_store.py)
- [tests/backend/security/test_confined_dir_extended.py](tests/backend/security/test_confined_dir_extended.py)
- [tests/backend/security/test_global_model_security.py](tests/backend/security/test_global_model_security.py)
- [tests/frontend/unit/app/OidcCallback.test.tsx](tests/frontend/unit/app/OidcCallback.test.tsx)
- [tests/frontend/unit/app/getAccessToken.test.ts](tests/frontend/unit/app/getAccessToken.test.ts)

</details>



This document describes the security architecture and mechanisms implemented in Data Formulator to protect against common vulnerabilities, manage sensitive credentials, and ensure safe execution of user-provided and AI-generated code. Data Formulator implements a defense-in-depth model across session isolation, credential management, input sanitization, code sandboxing, and log filtering.

---

## Security Architecture Overview

Data Formulator's security model is designed to handle sensitive data and API keys in multi-user environments.

```mermaid
graph TB
    subgraph "Client Layer (Browser)"
        UI["React UI"]
        Vault["Credential Vault<br/>(Browser Memory)"]
    end

    subgraph "Backend Layer (Flask)"
        Auth["Auth Gateway<br/>(OIDC/OAuth2)"]
        Sanitize["SensitiveDataFilter<br/>(Log Sanitization)"]
        Routes["API Routes<br/>(Session Isolated)"]
    end

    subgraph "Execution Layer"
        LocalSB["LocalSandbox<br/>(Audit Hooks)"]
        DockerSB["DockerSandbox<br/>(Containerized)"]
        Confined["ConfinedDir<br/>(Path Safety)"]
    end

    UI -->|"Session Cookies / Bearer"| Auth
    Vault -->|"Temporary Headers"| Routes
    Routes -->|"Audit Log"| Sanitize
    Routes -->|"Code Execution"| LocalSB
    Routes -->|"Code Execution"| DockerSB
    LocalSB --> Confined
    DockerSB --> Confined
```

**Sources**: [py-src/data_formulator/security/sanitize.py:1-172](), [py-src/data_formulator/sandbox/local_sandbox.py:106-158](), [src/app/oidcConfig.ts:1-188]()

---

## Session and Identity Management

### Authentication Modes
Data Formulator supports three primary identity models configured via the `AUTH_PROVIDER` environment variable [.env.template:107-124]():

1.  **Anonymous (Default)**: No login required; uses browser-generated IDs.
2.  **Frontend OIDC (PKCE)**: The browser handles the OAuth2 flow. Tokens are stored in `localStorage` via `oidc-client-ts` [src/app/oidcConfig.ts:153-164]().
3.  **Backend OIDC (Confidential Client)**: The server handles the code exchange using `OIDC_CLIENT_SECRET`. Tokens are stored in a server-side `TokenStore` and never exposed to the browser [py-src/data_formulator/auth/gateways/oidc_gateway.py:6-18]().

### Session Isolation
All data operations are isolated by `session_id`. For local deployments, workspaces are stored in `DATA_FORMULATOR_HOME/workspaces/` [.env.template:40-48](). In multi-user authenticated modes, the system ensures that users can only access their own workspace directories [py-src/data_formulator/security/path_safety.py:1-40]().

**Sources**: [src/app/oidcConfig.ts:59-62](), [py-src/data_formulator/auth/gateways/oidc_gateway.py:139-168](), [.env.template:21-30]()

---

## Credential Vault and API Key Management

Data Formulator prevents API key leakage through a tiered management strategy:

### Global vs. User Models
*   **Global Models**: Configured via environment variables (e.g., `OPENAI_API_KEY`). These are resolved server-side by the `ModelRegistry`. The frontend only sees a `is_global: true` flag and never handles the actual key [tests/backend/security/test_global_model_security.py:36-52]().
*   **User Models**: Users can provide their own keys in the UI. These are stored in the frontend state and passed in the request header, but are **never** logged by the backend.

### SSRF Protection
To prevent the server from being used as an SSRF proxy, the `DF_ALLOWED_API_BASES` environment variable defines a glob-pattern allowlist for custom model endpoints [.env.template:88-104](). The server validates the `api_base` against this list before initiating any request [tests/backend/security/test_global_model_security.py:128-149]().

**Sources**: [tests/backend/security/test_global_model_security.py:107-127](), [.env.template:64-85](), [py-src/data_formulator/security/sanitize.py:115-146]()

---

## Code Sandboxing

Code execution is the most sensitive operation in Data Formulator. The system provides two primary sandbox implementations defined by the `SANDBOX` environment variable [.env.template:11]().

### Local Sandbox (Subprocess + Audit Hooks)
The `LocalSandbox` executes Python code in a persistent warm worker process [py-src/data_formulator/sandbox/local_sandbox.py:29-40](). It uses `sys.addaudithook` to enforce a strict security policy at the Python runtime level:

*   **File Access**: Restricts `open()` calls to the `_allowed_workspace` directory and standard library paths [py-src/data_formulator/sandbox/local_sandbox.py:112-120]().
*   **Network**: Blocks `socket.connect`, `socket.bind`, and related networking calls to prevent data exfiltration [py-src/data_formulator/sandbox/local_sandbox.py:139-141]().
*   **Process Control**: Blocks `os.system`, `subprocess`, and `fork` to prevent escaping the sandbox [py-src/data_formulator/sandbox/local_sandbox.py:122-136]().
*   **Environment Scrubbing**: Sensitive environment variables (containing "KEY", "SECRET", "TOKEN") are deleted in the worker process before code execution [py-src/data_formulator/sandbox/local_sandbox.py:43-48]().

### Docker Sandbox
For higher isolation, the `DockerSandbox` runs code in a transient container [py-src/data_formulator/sandbox/docker_sandbox.py:48-64]().
*   **Read-Only Mounts**: The workspace directory is mounted as `ro` (read-only) [py-src/data_formulator/sandbox/docker_sandbox.py:161]().
*   **Resource Limits**: Enforces `--memory 512m`, `--cpus 1`, and `--pids-limit 256` [py-src/data_formulator/sandbox/docker_sandbox.py:142-148]().
*   **Ephemeral**: The container is removed (`--rm`) immediately after execution [py-src/data_formulator/sandbox/docker_sandbox.py:144]().

**Sources**: [py-src/data_formulator/sandbox/local_sandbox.py:106-158](), [py-src/data_formulator/sandbox/docker_sandbox.py:104-135]()

---

## Path Safety and Log Sanitization

### ConfinedDir
The `ConfinedDir` utility (and related path safety checks) ensures that file operations are restricted to the workspace root. It prevents directory traversal attacks (e.g., `../../etc/passwd`) by resolving absolute paths and verifying they reside within the designated `DATA_FORMULATOR_HOME` [py-src/data_formulator/security/path_safety.py:1-40]().

### SensitiveDataFilter (Log Sanitization)
The system uses a `SensitiveDataFilter` to scrub logs before they are written to disk or shown in the UI. 
*   **Credential Redaction**: Uses regex patterns to identify and mask strings that look like API keys, Bearer tokens, or passwords [py-src/data_formulator/security/sanitize.py:177-183]().
*   **Error Sanitization**: The `sanitize_error_message` function strips internal stack traces and file paths, returning only the final exception summary to the client [py-src/data_formulator/security/sanitize.py:166-174]().
*   **LLM Error Classification**: Maps complex provider errors (e.g., 429 Rate Limit, 401 Unauthorized) to generic, safe messages to avoid leaking upstream implementation details [py-src/data_formulator/security/sanitize.py:149-163]().

```mermaid
graph LR
    RawLog["Raw Log Entry / Error"]
    Traceback["_extract_traceback_summary()"]
    Regex["Regex Redaction<br/>(Keys/Tokens)"]
    HTML["html.escape()"]
    SafeLog["Safe Log Output"]

    RawLog --> Traceback
    Traceback --> Regex
    Regex --> HTML
    HTML --> SafeLog
```

**Sources**: [py-src/data_formulator/security/sanitize.py:25-42](), [py-src/data_formulator/security/sanitize.py:115-146](), [py-src/data_formulator/security/sanitize.py:177-183]()

---

## Multi-User Safety Checks

When deployed in multi-user modes, Data Formulator enforces additional restrictions [.env.template:14-20]():
*   **DISABLE_DATA_CONNECTORS**: Can be set to `true` to prevent users from connecting to external databases (PostgreSQL, MySQL, etc.), which reduces the risk of credential exposure in anonymous deployments.
*   **DISABLE_CUSTOM_MODELS**: Prevents users from adding their own LLM endpoints, forcing the use of server-side configured global models.
*   **FLASK_SECRET_KEY**: Must be set to a persistent value to ensure that session cookies and agent code signatures remain valid across server restarts [.env.template:21-30]().

**Sources**: [.env.template:1-30](), [py-src/data_formulator/auth/gateways/oidc_gateway.py:194-201]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODESPACES.md](CODESPACES.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [docs/dev-guides/14-model-capability-runtime-degradation.md](docs/dev-guides/14-model-capability-runtime-degradation.md)
- [package.json](package.json)
- [py-src/data_formulator/agents/agent_code_explanation.py](py-src/data_formulator/agents/agent_code_explanation.py)
- [py-src/data_formulator/agents/client_utils.py](py-src/data_formulator/agents/client_utils.py)
- [py-src/data_formulator/analyst/agent.py](py-src/data_formulator/analyst/agent.py)
- [py-src/data_formulator/analyst/skills/core/SKILL.md](py-src/data_formulator/analyst/skills/core/SKILL.md)
- [py-src/data_formulator/analyst/skills/core/tools.json](py-src/data_formulator/analyst/skills/core/tools.json)
- [py-src/data_formulator/app.py](py-src/data_formulator/app.py)
- [pyproject.toml](pyproject.toml)
- [src/app/dfSlice.tsx](src/app/dfSlice.tsx)
- [src/components/ChartTemplates.tsx](src/components/ChartTemplates.tsx)
- [src/components/ComponentType.tsx](src/components/ComponentType.tsx)
- [src/views/DBTableManager.tsx](src/views/DBTableManager.tsx)
- [src/views/DataThread.tsx](src/views/DataThread.tsx)
- [src/views/EncodingBox.tsx](src/views/EncodingBox.tsx)
- [src/views/EncodingShelfCard.tsx](src/views/EncodingShelfCard.tsx)
- [src/views/EncodingShelfThread.tsx](src/views/EncodingShelfThread.tsx)
- [src/views/ModelSelectionDialog.tsx](src/views/ModelSelectionDialog.tsx)
- [src/views/UnifiedDataUploadDialog.tsx](src/views/UnifiedDataUploadDialog.tsx)
- [src/views/VisualizationView.tsx](src/views/VisualizationView.tsx)
- [tests/backend/agents/test_client_utils.py](tests/backend/agents/test_client_utils.py)
- [uv.lock](uv.lock)
- [yarn.lock](yarn.lock)

</details>



This glossary defines technical terms, domain concepts, and architectural jargon specific to the **Data Formulator** codebase. It serves as a reference for onboarding engineers to understand how abstract concepts (like "Data Threads") map to specific implementation details in the React frontend and Flask backend.

---

## Core System Concepts

### Data Thread
A directed graph representation of the data exploration process. Unlike a linear chat history, a **Data Thread** allows for branching, where each node represents a state of data (a table) or an insight (a chart).
*   **Implementation**: Managed in the Redux state under `tables` and `charts` [src/app/dfSlice.tsx:166-170]().
*   **Visualization**: Rendered by the `DataThread` component [src/views/DataThread.tsx:145-156](), which uses a custom layout engine to position nodes based on their derivation lineage.
*   **Code Pointers**: 
    *   `ROOTLESS_THREAD_ID`: Used for nodes without a parent [src/components/ComponentType.tsx:7]().
    *   `derive`: A property on `DictTable` that tracks the provenance (SQL, Python, or NL trigger) [src/components/ComponentType.tsx:5]().

### Analyst Agent
The central AI orchestrator that handles user requests. It has been unified from separate agents into a single entity that uses "Skills" to perform tasks.
*   **Implementation**: Defined in the Python backend [py-src/data_formulator/analyst/agent.py]().
*   **Mechanism**: Uses a tool-calling loop where the agent can call functions defined in `tools.json` [py-src/data_formulator/analyst/skills/core/tools.json]().
*   **Communication**: Uses an NDJSON (Newline Delimited JSON) streaming protocol to send updates to the frontend [src/views/DataThread.tsx:27-28]().

### Concept Shelf
The UI region that displays available data fields (columns) and derived concepts.
*   **Implementation**: `conceptShelfItems` in Redux [src/app/dfSlice.tsx:184]().
*   **Data Structure**: Items are of type `FieldItem` [src/components/ComponentType.tsx:5]().

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **SPJQ** | Select-Project-Join-Query. A internal representation for data operations before they are compiled to SQL/Python. | `DataOperation` [src/views/VisualizationView.tsx:97]() |
| **NDJSON** | Newline Delimited JSON. The streaming format used for Agent-to-Frontend communication. | `SSEMessage` [src/app/dfSlice.tsx:62-67]() |
| **LiteLLM** | A provider-agnostic library used to interface with OpenAI, Azure, Anthropic, etc. | `pyproject.toml:34`() |
| **Flint** | The semantic chart engine used to generate Vega-Lite specifications. | `flint-chart` [package.json:49]() |
| **DraftNode** | A transient state in the Redux store representing a table or chart that is being generated but not yet "promoted" to the permanent thread. | `DraftNode` [src/app/dfSlice.tsx:5]() |
| **DictTable** | The primary data structure for tables, containing metadata, schema, and data references. | `DictTable` [src/components/ComponentType.tsx:30]() |

---

## Data Flow: Natural Language to Code Execution

The following diagram illustrates how a user's natural language intent is transformed into executable code and visualized in the UI.

### Intent Transformation Flow
```mermaid
graph TD
    User["User Input (NL)"] -- "POST /api/agent/analyst-streaming" --> AnalystAgent["AnalystAgent (Python)"]
    AnalystAgent -- "Tool Call" --> PythonSkill["execute_python_script (Skill)"]
    PythonSkill -- "Run in Sandbox" --> Sandbox["SandboxSession"]
    Sandbox -- "Return Data/Error" --> AnalystAgent
    AnalystAgent -- "NDJSON Stream" --> DataThread["DataThread (React)"]
    DataThread -- "Dispatch" --> dfActions["dfActions.addTableToStore"]
    dfActions -- "Update State" --> Redux["Redux Store (dfSlice)"]
    Redux -- "Re-render" --> VisView["VisualizationView"]

    subgraph "Backend Space"
    AnalystAgent
    PythonSkill
    Sandbox
    end

    subgraph "Frontend Space"
    DataThread
    dfActions
    Redux
    VisView
    end
```
**Sources:** [py-src/data_formulator/analyst/agent.py](), [src/views/DataThread.tsx:26-30](), [src/app/dfSlice.tsx:4-15](), [src/views/VisualizationView.tsx:50-55]().

---

## Implementation Details

### Model Configuration & Selection
Users can configure multiple LLM endpoints. The system tracks the "health" of these models via a testing mechanism.
*   **Class**: `ModelConfig` [src/app/dfSlice.tsx:105-116]().
*   **UI**: `ModelSelectionDialog` [src/views/ModelSelectionDialog.tsx:22-44]().
*   **Logic**: `testedModels` state tracks if a model is `ok`, `error`, or `testing` [src/views/ModelSelectionDialog.tsx:100-120]().

### Chart Encoding & Restyling
Charts are defined by an `EncodingMap` which maps visual channels (x, y, color) to data fields.
*   **Restyle Agent**: A specialized agent that takes NL instructions to modify chart aesthetics (e.g., "make the bars red").
*   **Implementation**: `callRestyleAgent` in [src/views/EncodingShelfCard.tsx:82]().
*   **Component**: `EncodingShelfCard` handles the drag-and-drop shelf UI [src/views/EncodingShelfCard.tsx:126-136]().

### Chart Generation Logic
```mermaid
graph LR
    subgraph "Chart Synthesis"
        Template["CHART_TEMPLATES"] --> Assemble["assembleVegaChart()"]
        EncMap["EncodingMap"] --> Assemble
        Data["prepVisTable()"] --> Assemble
        Assemble --> Vega["Vega-Lite Spec"]
    end

    subgraph "Code Entities"
        TemplateID["src/components/ChartTemplates.tsx"]
        Utils["src/app/utils.tsx"]
        VisViewComp["src/views/VisualizationView.tsx"]
    end

    Assemble -.-> Utils
    Vega -.-> VisViewComp
```
**Sources:** [src/app/utils.tsx:52](), [src/components/ChartTemplates.tsx:74](), [src/views/VisualizationView.tsx:52-57]().

---

## Workspace & Storage
Data Formulator supports different storage backends depending on the deployment mode.
*   **Local**: Files stored in `~/.data_formulator` [py-src/data_formulator/app.py:60-65]().
*   **Azure Blob**: For cloud-based multi-user deployments [py-src/data_formulator/app.py:115-117]().
*   **Ephemeral**: In-memory storage for anonymous sessions [py-src/data_formulator/app.py:97-102]().

**Sources:** [py-src/data_formulator/app.py:96-121](), [src/app/dfSlice.tsx:78]().