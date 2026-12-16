<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/data-formulator · page 3 System Architecture · fetched 2026-11-19 -->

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

