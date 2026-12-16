<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/data-formulator · page 9 API Reference · fetched 2026-11-19 -->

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

