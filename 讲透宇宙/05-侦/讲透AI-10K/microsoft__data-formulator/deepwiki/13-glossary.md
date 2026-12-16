<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/data-formulator · page 13 Glossary · fetched 2026-11-19 -->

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