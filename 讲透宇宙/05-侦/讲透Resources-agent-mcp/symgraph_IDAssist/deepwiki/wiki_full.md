# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/tabs/settings-tab.md](docs/tabs/settings-tab.md)
- [docs/tabs/symgraph-tab.md](docs/tabs/symgraph-tab.md)
- [ida-plugin.json](ida-plugin.json)
- [src/services/internal_tools.py](src/services/internal_tools.py)

</details>



IDAssist is an AI-powered reverse engineering plugin for IDA Pro 9.x [ida-plugin.json:4-19](). It integrates LLM-driven analysis, semantic knowledge graphs, RAG-powered document search, and collaborative sync directly into the IDA interface [README.md:9-11](). Built using Python and PySide6, IDAssist operates as a dockable panel that communicates with multiple pluggable LLM backends to analyze binaries, suggest renames, answer natural-language queries about code, and build searchable knowledge bases [README.md:11]().

Sources: [ida-plugin.json:4-19](), [README.md:9-11]()

---

## High-Level Architecture (MVC Pattern)

IDAssist implements a Model-View-Controller (MVC) architecture to maintain clear separation between the user interface, event handling state machines, and backend services [README.md:63-67]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["User UI Request"]
        LLMResp["LLM Streaming Response"]
    end

    subgraph "CodeEntitySpace"
        PluginEntry["idassist_plugin.py"] --> Form["src/views/idassist_form.py"]
        Form --> Views["src/views/ (PySide6 Tabs)"]
        Views --> Controllers["src/controllers/ (Signal Handlers)"]
        Controllers --> Services["src/services/ (Business Logic & DB)"]
        Services --> InternalTools["src/services/internal_tools.py"]
    end

    UserQuery --> PluginEntry
    InternalTools --> LLMResp

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level MVC architecture bridging user interaction concepts to code modules.*

Key structural components include:
- **Plugin Entry & Docking**: `idassist_plugin.py` initializes the plugin lifecycle and exposes dockable tab containers [README.md:84]().
- **Views (`src/views/`)**: PySide6 widgets that manage tab layouts, render markdown streams, and emit Qt signals on user actions [README.md:65]().
- **Controllers (`src/controllers/`)**: Business orchestrators that connect UI signals to backend workers and maintain session state [README.md:66]().
- **Services (`src/services/`)**: Core logic modules handling LLM provider requests, SQLite persistence, RAG indexing, and GraphRAG processing [README.md:67]().

Sources: [README.md:63-75](), [docs/index.md:83-101]()

---

## Key Features

IDAssist bundles a rich array of reverse engineering and AI capabilities, organized into distinct functional subsystems:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ExplainFeat["Function Explanation & Security Analysis"]
        QueryFeat["Interactive Chat & ReAct Agent"]
        GraphFeat["Semantic Knowledge Graph"]
        RagFeat["RAG Document Search"]
        SyncFeat["SymGraph Collaboration"]
    end

    subgraph "CodeEntitySpace"
        ExplainService["src/services/explain_service.py"]
        QueryController["src/controllers/query_controller.py"]
        GraphStore["src/services/graphrag/graph_store.py"]
        RagService["src/services/rag_service.py"]
        SymGraphService["src/services/symgraph_service.py"]
        InternalTools["src/services/internal_tools.py"]
    end

    ExplainFeat --> ExplainService
    QueryFeat --> QueryController
    QueryFeat --> InternalTools
    GraphFeat --> GraphStore
    RagFeat --> RagService
    SyncFeat --> SymGraphService

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Subsystem mapping between feature descriptions and internal code components.*

### Feature Matrix

| Feature | Description | Code / Module Reference |
| :--- | :--- | :--- |
| **Function Explanation** | Generates natural-language summaries, security flags, activity profiles, and risk assessments [README.md:18](). | `src/services/explain_service.py` [README.md:67]() |
| **Interactive Query Chat** | Chat interface with persistent history and context macros (`#func`, `#addr`, `#line`, `#range`) [README.md:20](). | `src/controllers/query_controller.py` [README.md:66]() |
| **Automated Actions** | AI-driven rename and retype suggestions with confidence scores applied back to the IDB [README.md:22](). | `src/services/internal_tools.py` [src/services/internal_tools.py:97-120]() |
| **Semantic Graph (GraphRAG)** | Knowledge graph indexing functions, call relationships, data flows, and community detection [README.md:24](). | `src/services/graphrag/` [README.md:90]() |
| **RAG Search** | Hybrid text and vector search over uploaded reference documents (`.txt`, `.md`, `.pdf`) using Whoosh [README.md:26](). | `src/services/rag_service.py` [README.md:141-142]() |
| **MCP & Internal Tools** | Built-in IDA tool execution and external Model Context Protocol (MCP) server integration [README.md:50-51](). | `src/services/internal_tools.py` [src/services/internal_tools.py:50-155]() |
| **SymGraph Sync** | Collaborative symbol push/pull, binary SHA256 revision management, and conflict resolution [README.md:28]() | `src/services/symgraph_service.py` [docs/tabs/symgraph-tab.md:7-13]() |

Sources: [README.md:16-30](), [docs/index.md:18-27](), [src/services/internal_tools.py:50-155]()

---

## Child Pages & Documentation Set

For detailed instructions and deeper technical specifications, refer to the following child pages:

- **[Getting Started & Installation](#1.1)** — Covers IDA plugin installation methods, `requirements.txt` dependencies, `ida-plugin.json` metadata, supported IDA versions (`9.1` through `9.4`), first-run configuration, and user data directories [ida-plugin.json:19-33] [README.md:77-114]().
- **[Documentation Set & Screenshots](#1.2)** — Details the `docs/` directory layout, per-tab user guides, step-by-step workflow documentation, asset mappings, and MkDocs index configuration [docs/index.md:1-125] [docs/tabs/settings-tab.md:1-152]().

Sources: [ida-plugin.json:19-33](), [README.md:77-114](), [docs/index.md:1-124]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/getting-started.md](docs/getting-started.md)
- [ida-plugin.json](ida-plugin.json)
- [requirements.txt](requirements.txt)
- [src/services/internal_tools.py](src/services/internal_tools.py)
- [src/services/migrations/add_aws_bedrock_config.py](src/services/migrations/add_aws_bedrock_config.py)
- [tests/__init__.py](tests/__init__.py)

</details>



## Purpose and Scope
This page covers the technical requirements, installation workflows, manifest configuration, dependency specifications, user data directory layout, and first-run bootstrapping steps for deploying the IDAssist plugin within IDA Pro 9.x environments.

Sources: `docs/getting-started.md`, `ida-plugin.json`

---

## Supported IDA Versions & Environment Prerequisites
IDAssist targets IDA Pro 9.x releases with embedded Python 3 support and the Hex-Rays decompiler backend. 

| Requirement | Supported Version / Constraint | Technical Rationale |
| :--- | :--- | :--- |
| **IDA Pro** | `9.1`, `9.2`, `9.3`, `9.4` | Relies on IDA 9.x UI APIs, widget models, and Hex-Rays API wrappers defined in `ida-plugin.json`. |
| **Python** | `3.11+` (Bundled with IDA) | Required for modern typing constructs, async operations (`anyio`), and SDK compatibility. |
| **Decompiler** | Hex-Rays (Recommended) | Enables pseudocode extraction via `ida_hexrays` during analysis and tool execution. |

Sources: `ida-plugin.json:19-19`, `docs/getting-started.md:7-10`

---

## Plugin Metadata Manifest (`ida-plugin.json`)
The plugin behavior, entry point, compatibility matrix, and required third-party packages are declared in `ida-plugin.json`. IDA plugin loaders parse this file during initialization.

```json
{
  "IDAMetadataDescriptorVersion": 1,
  "plugin": {
    "name": "IDAssist",
    "entryPoint": "idassist_plugin.py",
    "version": "2.3.0",
    "idaVersions": ["9.1", "9.2", "9.3", "9.4"]
  }
}
```

Sources: `ida-plugin.json:1-35`

---

## Python Dependencies & `requirements.txt`
IDAssist relies on external packages for LLM client communication (`openai`, `anthropic`), document indexing (`whoosh`), Model Context Protocol integrations (`mcp`), and database operations. These are declared identically in both the manifest and `requirements.txt`.

```text
boto3
openai
anthropic
pysqlite3
markdown
httpx
anyio>=4.6
mcp==1.23.3
whoosh
aiohttp
pywin32; platform_system == "Windows"
```

Sources: `ida-plugin.json:22-33`, `requirements.txt:1-12`

---

## Installation Procedures
Administrators can install IDAssist using either automated package managers or manual file extraction into the user plugin directory.

```
Title: Installation and Bootstrapping Data Flow
```
```mermaid
graph TD
    User(["User"]) -->|"Runs CLI or Manual Extract"| Installer["hcli / Unzip Utility"]
    Installer -->|"Copies Files"| PluginDir["IDA Plugins Directory (~/.idapro/plugins/ or %APPDATA%)"]
    PluginDir -->|"Executes pip install"| PythonEnv["IDA Bundled Python Environment"]
    PythonEnv -->|"Installs packages from"| ReqFile["requirements.txt"]
    PluginDir -->|"Loads entryPoint"| PluginEntry["idassist_plugin.py"]
    PluginEntry -->|"Calls"| UserData["get_user_data_dir()"]
    UserData -->|"Initializes"| SqliteDB["settings.db"]

    sub5["Code Entity Space"]
    PluginEntry --- idassist_plugin_py["idassist_plugin.py"]
    UserData --- get_user_data_dir_func["src/ida_compat.py:get_user_data_dir()"]
    SqliteDB --- settings_db["settings.db"]
end
```

Sources: `docs/getting-started.md:12-51`, `src/services/migrations/add_aws_bedrock_config.py:75-81`, `ida-plugin.json:5-5`

---

## User Data Directory & First-Run Configuration
Upon initial execution, IDAssist provisions a local user data directory to store persistent SQLite databases (`settings.db`, caches, and vector indices). 

Configuration migrations—such as adding provider parameters or AWS Bedrock specific attributes—are executed against the settings database via schema migration scripts:

```python
db_path = os.path.join(get_user_data_dir(), 'settings.db')
if os.path.exists(db_path):
    migrate_add_aws_bedrock_config(db_path)
```

```
Title: Configuration and Database Migration Flow
```
```mermaid
graph TD
    StartInit["IDA Plugin Initialization"] --> CheckDB["Check settings.db Existence"]
    CheckDB -->|"Missing"| CreateDB["Create SQLite Database"]
    CheckDB -->|"Exists"| RunMigration["migrate_add_aws_bedrock_config(db_path)"]
    RunMigration --> InspectSchema["PRAGMA table_info(llm_providers)"]
    InspectSchema --> AlterTable["ALTER TABLE llm_providers ADD COLUMN aws_region..."]
    AlterTable --> Commit["Commit Schema Changes"]

    sub5["Code Entity Space"]
    RunMigration --- migrate_func["src/services/migrations/add_aws_bedrock_config.py:10-72"]
    CreateDB --- db_service["src/services/settings_service.py"]
end
```

Sources: `src/services/migrations/add_aws_bedrock_config.py:10-82`, `docs/getting-started.md:66-146`

---

# Page: Documentation Set & Screenshots

# Documentation Set & Screenshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots/actions_tab.png](docs/screenshots/actions_tab.png)
- [docs/screenshots/explain_tab.png](docs/screenshots/explain_tab.png)
- [docs/screenshots/icon.png](docs/screenshots/icon.png)
- [docs/screenshots/main_interface.png](docs/screenshots/main_interface.png)
- [docs/screenshots/query_tab.png](docs/screenshots/query_tab.png)
- [docs/screenshots/rag_tab.png](docs/screenshots/rag_tab.png)
- [docs/screenshots/semantic_graph_tab.png](docs/screenshots/semantic_graph_tab.png)
- [docs/screenshots/settings_tab.png](docs/screenshots/settings_tab.png)
- [docs/screenshots/slideshow.gif](docs/screenshots/slideshow.gif)
- [docs/tabs/actions-tab.md](docs/tabs/actions-tab.md)
- [docs/tabs/explain-tab.md](docs/tabs/explain-tab.md)
- [docs/tabs/query-tab.md](docs/tabs/query-tab.md)
- [docs/tabs/rag-tab.md](docs/tabs/rag-tab.md)
- [docs/tabs/semantic-graph-tab.md](docs/tabs/semantic-graph-tab.md)
- [docs/workflows/explain-workflow.md](docs/workflows/explain-workflow.md)
- [docs/workflows/semantic-graph-workflow.md](docs/workflows/semantic-graph-workflow.md)

</details>



## Purpose and Scope

This page maps the contents of the `docs/` directory within the IDAssist repository. It details the structural organization of user-facing reference guides, step-by-step workflow documentation, visual screenshot assets, and the MkDocs indexing configuration. The documentation subsystem mirrors the MVC architecture of IDAssist, establishing a direct link between user-facing tab manuals and their backing Qt views, controllers, and database services.

Sources: [docs/tabs/explain-tab.md:1-92](), [docs/tabs/query-tab.md:1-138]()

---

## 1. Directory Structure & Documentation Map

The `docs/` directory is organized into distinct subdirectories separating tab references, operational workflows, and UI screenshots:

```
docs/
├── tabs/
│   ├── explain-tab.md
│   ├── query-tab.md
│   ├── rag-tab.md
│   ├── semantic-graph-tab.md
│   └── actions-tab.md
├── workflows/
│   ├── explain-workflow.md
│   └── semantic-graph-workflow.md
└── screenshots/
    ├── explain_tab.png
    ├── query_tab.png
    ├── rag_tab.png
    ├── semantic_graph_tab.png
    ├── actions_tab.png
    ├── main_interface.png
    ├── icon.png
    └── slideshow.gif
```

### Documentation to Component Mapping

The following diagram maps documentation topics in Natural Language Space (`docs/tabs/`) directly to their corresponding view and controller classes in Code Entity Space.

```mermaid
graph TD
    DocExplain["docs/tabs/explain-tab.md"] --> CodeExplain["ExplainTabView & ExplainController"]
    DocQuery["docs/tabs/query-tab.md"] --> CodeQuery["QueryTabView & QueryController"]
    DocGraph["docs/tabs/semantic-graph-tab.md"] --> CodeGraph["SemanticGraphTabView & semantic_graph_controller"]
    DocRag["docs/tabs/rag-tab.md"] --> CodeRag["RagTabView & RagController"]
    DocActions["docs/tabs/actions-tab.md"] --> CodeActions["Actions Tab & ActionsController"]

    subgraph "Natural Language Space"
        DocExplain
        DocQuery
        DocGraph
        DocRag
        DocActions
    end

    subgraph "Code Entity Space"
        CodeExplain
        CodeQuery
        CodeGraph
        CodeRag
        CodeActions
    end
```

Sources: [docs/tabs/explain-tab.md:1-10](), [docs/tabs/query-tab.md:1-15](), [docs/tabs/semantic-graph-tab.md:1-15]()

---

## 2. Per-Tab Reference Guides (`docs/tabs/`)

Each tab in the IDAssist dockable panel has a dedicated reference document outlining its UI elements, persistent storage mechanics, and IDA integration hooks.

### Explain Tab Reference (`docs/tabs/explain-tab.md`)
* **Purpose**: Generates natural-language explanations of functions and individual lines using configured LLM providers, accompanied by risk scoring and API detection [docs/tabs/explain-tab.md:6-9]().
* **Key Elements**: Current offset display, RAG/MCP toggles, `StreamingMarkdownBrowser` view, security analysis panel, and RLHF feedback links [docs/tabs/explain-tab.md:12-53]().
* **Storage**: Explanations persist in `~/.idapro/idassist/analysis.db`, keyed by binary SHA-256 hash and function offset [docs/tabs/explain-tab.md:73-79]().

### Query Tab Reference (`docs/tabs/query-tab.md`)
* **Purpose**: Provides an interactive chat interface supporting conversation persistence, context macros (`#func`, `#addr`, `#line`), MCP tool calling, and ReAct autonomous agent loops [docs/tabs/query-tab.md:6-9]().
* **Key Elements**: Chat history table, context macro evaluator, markdown streaming browser, and sortable session storage [docs/tabs/query-tab.md:12-64]().

### RAG Tab Reference (`docs/tabs/rag-tab.md`)
* **Purpose**: Manages document ingestion, Whoosh indexing, and vector/hybrid search for retrieval-augmented generation [docs/tabs/rag-tab.md:6-9]().
* **Key Elements**: Document management section (`.txt`, `.md`, `.rst`, `.pdf`), Whoosh index directory at `~/.idapro/idassist/rag_index/`, and search query type selector (Hybrid, Text, Vector) [docs/tabs/rag-tab.md:12-56]().

### Semantic Graph Tab Reference (`docs/tabs/semantic-graph-tab.md`)
* **Purpose**: Builds and explores a knowledge graph of binary functions, call relationships, data flows, and security characteristics [docs/tabs/semantic-graph-tab.md:6-9]().
* **Key Elements**: List View, Visual Graph (`QGraphicsView`), Search View (7 semantic query types), and Manual Analysis Panel [docs/tabs/semantic-graph-tab.md:34-144]().

### Actions Tab Reference (`docs/tabs/actions-tab.md`)
* **Purpose**: Proposes automated renames for functions, variables, and types with confidence scores, allowing selective application back to the IDB [docs/tabs/actions-tab.md:6-9]().
* **Key Elements**: Proposed Actions Table, Action Type selectors (`rename_function`, `rename_variable`, `retype_variable`, `create_struct`), and apply/clear pipelines [docs/tabs/actions-tab.md:12-56]().

Sources: [docs/tabs/explain-tab.md:1-92](), [docs/tabs/query-tab.md:1-138](), [docs/tabs/rag-tab.md:1-75](), [docs/tabs/semantic-graph-tab.md:1-167](), [docs/tabs/actions-tab.md:1-99]()

---

## 3. Workflow Documentation (`docs/workflows/`)

Workflow guides explain multi-step analysis procedures, connecting user operations to background execution services.

```mermaid
graph TD
    WFlowExplain["docs/workflows/explain-workflow.md"] --> ExecExplain["ida_hexrays.decompile & analysis_db_service"]
    WFlowGraph["docs/workflows/semantic-graph-workflow.md"] --> ExecGraph["GraphStore & graphrag_service"]
    WFlowQuery["docs/workflows/query-workflow.md"] --> ExecQuery["mcp_client_service & react_orchestrator"]

    subgraph "Workflow Guides"
        WFlowExplain
        WFlowGraph
        WFlowQuery
    end

    subgraph "Execution Services"
        ExecExplain
        ExecGraph
        ExecQuery
    end
```

### Explain Workflow (`docs/workflows/explain-workflow.md`)
* **Scope**: Step-by-step instructions for selecting a function via IDA navigation or context-menu shortcuts (`Ctrl+Shift+E`), generating streaming explanations, reviewing risk levels, and saving results [docs/workflows/explain-workflow.md:1-56]().

### Semantic Graph Workflow (`docs/workflows/semantic-graph-workflow.md`)
* **Scope**: Instructions for indexing binary structures via `idautils.Functions()`, executing semantic analysis passes, running security and network flow analysis, and querying the resulting graph [docs/workflows/semantic-graph-workflow.md:1-73]().

Sources: [docs/workflows/semantic-graph-workflow.md:1-140](), [docs/workflows/explain-workflow.md:1-113]()

---

## 4. Visual Assets & Screenshots (`docs/screenshots/`)

The `docs/screenshots/` folder houses image files embedded across reference manuals and workflow pages.

| Asset Filename | Target Reference Guide | Description |
|----------------|------------------------|-------------|
| `explain_tab.png` | `docs/tabs/explain-tab.md` | Streaming explanation window with Security Analysis panel |
| `query_tab.png` | `docs/tabs/query-tab.md` | Chat interface showing context macros and streaming markdown |
| `rag_tab.png` | `docs/tabs/rag-tab.md` | Document management table and search query result window |
| `semantic_graph_tab.png` | `docs/tabs/semantic-graph-tab.md` | Interactive `QGraphicsView` node map with call edges |
| `actions_tab.png` | `docs/tabs/actions-tab.md` | Proposed renames table with confidence scores |
| `main_interface.png` | Root wiki / Overview | Full IDA Pro workspace with IDAssist docked panel |
| `slideshow.gif` | Marketing / README | Animated walkthrough of core plugin capabilities |

Sources: [docs/tabs/explain-tab.md:3-5](), [docs/tabs/query-tab.md:3-5](), [docs/tabs/rag-tab.md:3-5](), [docs/tabs/semantic-graph-tab.md:3-5](), [docs/tabs/actions-tab.md:3-5]()

---

# Page: Plugin Core & IDA Integration

# Plugin Core &IDA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [idassist_plugin.py](idassist_plugin.py)
- [src/ida_compat.py](src/ida_compat.py)
- [src/views/idassist_form.py](src/views/idassist_form.py)

</details>



## Purpose and Scope
This section covers the core architecture of the IDAssist plugin, its integration lifecycle within IDA Pro 9.x, the dockable UI container form, and the compatibility abstractions (`ida_compat`, `qt_compat`) that ensure thread-safety and cross-platform execution. 

As a parent page, this document provides a high-level overview of the plugin core components. Detailed implementation guides are available in the linked child pages.

---

## 2.1 Plugin Entry Point and Hooks

The plugin entry point is managed by `IDAssistPlugin`, which subclasses `idaapi.plugin_t` [idassist_plugin.py:192-201] to initialize IDAssist as a persistent plugin (`idaapi.PLUGIN_KEEP`). It registers global hotkeys (`Ctrl+Shift+A`, `Ctrl+Shift+E`, `Ctrl+Shift+Q`), context-menu action handlers [idassist_plugin.py:46-125] for functions and selections, `IDAssistIDBHooks` for monitoring IDB updates [idassist_plugin.py:131-155], and `IDAssistPopupHooks` for injecting IDAssist submenus into IDA's disassembly and pseudocode views [idassist_plugin.py:161-174].

For full implementation details, see [Plugin Entry Point and Hooks](#2.1).

### Plugin Lifecycle & Hook Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PluginRegistration["PluginRegistration"]
        ContextMenuActions["ContextMenuActions"]
        IDBHooks["DatabaseHooks"]
    end
    subgraph "CodeEntitySpace"
        IDAssistPlugin["IDAssistPlugin"]
        IDAssistPopupHooks["IDAssistPopupHooks"]
        IDAssistIDBHooks["IDAssistIDBHooks"]
    end
    PluginRegistration === IDAssistPlugin
    ContextMenuActions === IDAssistPopupHooks
    IDBHooks === IDAssistIDBHooks
```

Sources: `[idassist_plugin.py:46-201]()`

---

## 2.2 IDAssistForm Dockable Panel

`IDAssistForm` subclasses `idaapi.PluginForm` [src/views/idassist_form.py:60-61] to create a singleton dockable widget container hosting the primary analysis tabs (Explain, Query, Actions, Semantic Graph, SymGraph, RAG, and Settings). It wires up UI tab views to their respective controllers, tracks cursor movements and active view levels via `IDAssistUIHooks` [src/views/idassist_form.py:16-57], and coordinates binary context initialization across controllers [src/views/idassist_form.py:125-158].

For full implementation details, see [IDAssistForm Dockable Panel](#2.2).

Sources: `[src/views/idassist_form.py:1-180]()`

---

## 2.3 Compatibility Layers (`ida_compat`, `qt_compat`)

The compatibility subsystem bridges IDAssist code with IDA Pro's internal APIs and provides UI shims. `IDALogger` wraps `ida_kernwin.msg()` to mirror logging interfaces [src/ida_compat.py:21-60], while `execute_on_main_thread` wraps `idaapi.execute_sync()` using `MFF_FAST` [src/ida_compat.py:63-79] to guarantee thread-safe database mutations. Additional helpers manage user data directories (`get_user_data_dir`) and binary identification (`get_binary_hash`) [src/ida_compat.py:82-133].

For full implementation details, see [Compatibility Layers (ida_compat, qt_compat)](#2.3).

### Compatibility & Threading Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LoggingFacility["LoggingFacility"]
        MainThreadSync["MainThreadSynchronization"]
        BinaryContextResolver["BinaryContextResolver"]
    end
    subgraph "CodeEntitySpace"
        IDALogger["IDALogger"]
        execute_on_main_thread["execute_on_main_thread"]
        get_binary_hash["get_binary_hash"]
    end
    LoggingFacility === IDALogger
    MainThreadSync === execute_on_main_thread
    BinaryContextResolver === get_binary_hash
```

Sources: `[src/ida_compat.py:1-137]()`

---

# Page: Plugin Entry Point and Hooks

# Plugin Entry Point and Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-plugin.json](ida-plugin.json)
- [idassist_plugin.py](idassist_plugin.py)
- [src/ida_compat.py](src/ida_compat.py)
- [src/services/internal_tools.py](src/services/internal_tools.py)
- [src/views/idassist_form.py](src/views/idassist_form.py)

</details>



### Purpose and Scope
This page details the bootstrap sequence, `idaapi.plugin_t` registration, action handlers, context-menu integration, UI/IDB hook observation, and deferred initialization of the IDAssist plugin within IDA Pro 9.x [idassist_plugin.py:1-200](), [src/views/idassist_form.py:1-124]().

---

## Plugin Lifecycle and Entry Point

IDAssist registers itself with IDA Pro via the module-level `PLUGIN_ENTRY()` export point in `idassist_plugin.py`, which instantiates `IDAssistPlugin` [idassist_plugin.py:1-200](). The plugin class inherits from `idaapi.plugin_t` and specifies configuration flags such as `idaapi.PLUGIN_KEEP` to ensure the plugin remains resident in memory after execution [idassist_plugin.py:192-201]().

When IDA loads the plugin, it initializes shortcut bindings (e.g., `Ctrl+Shift+A`), registers action handlers with `ida_kernwin`, and hooks into IDA's UI and database notification systems. To prevent race conditions during early IDA startup where the user interface or pseudocode generator may not be fully initialized, IDAssist employs a one-shot `_DeferredOpenHook` subclassing `ida_kernwin.UI_Hooks` [idassist_plugin.py:180-190](). The hook waits for the `ready_to_run()` callback before invoking the primary panel creation logic [idassist_plugin.py:187-190]().

```mermaid
graph TD
    A["IDA Pro Startup"] --> B["PLUGIN_ENTRY()"]
    B --> C["IDAssistPlugin.__init__()"]
    C --> D["Register Action Handlers"]
    C --> E["Register IDB & Popup Hooks"]
    C --> F["_DeferredOpenHook"]
    F --> G["ready_to_run()"]
    G --> H["IDAssistForm.open()"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Figure: Plugin initialization and deferred startup flow.*

Sources: `idassist_plugin.py:1-210](), [src/views/idassist_form.py:60-87`

---

## Actions, Hotkeys, and Context Menus

IDAssist maps user interactions from hotkeys and context menus to specific controller methods via `ida_kernwin.action_handler_t` subclasses [idassist_plugin.py:46-125](). 

### Registered Actions and Handlers
* **`idassist:explain_function` (`ExplainFunctionAction`)**: Triggered via `Ctrl+Shift+E` or context menu. Opens `IDAssistForm`, switches the active tab to `ExplainTabView`, and invokes `ExplainController.explain_function()` [idassist_plugin.py:46-64, 105-114]().
* **`idassist:rename_suggestions` (`RenameSuggestionsAction`)**: Triggered via context menu. Focuses `ExplainTabView` or actions view and initiates `ActionsController.analyze_function()` [idassist_plugin.py:65-83]().
* **`idassist:ask_about_selection` (`AskAboutSelectionAction`)**: Triggered via `Ctrl+Shift+Q` or context menu. Focuses `QueryTabView` and injects context macros like `#func` into the prompt input [idassist_plugin.py:84-125]().

### Context Menu Integration
The `IDAssistPopupHooks` class overrides `finish_populating_widget_popup()` to dynamically inject IDAssist submenus into IDA's disassembly (`BWN_DISASM`) and pseudocode (`BWN_PSEUDOCODE`) views [idassist_plugin.py:161-174]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Explain Current Function"]
        NL2["Ask About Code Selection"]
        NL3["Get Rename Suggestions"]
    end

    subgraph "Code Entity Space"
        CE1["ExplainFunctionAction / ExplainHotkeyAction"]:::code
        CE2["AskAboutSelectionAction / QueryHotkeyAction"]:::code
        CE3["RenameSuggestionsAction"]:::code
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3

    CE1 --> V1["ExplainController.explain_function()"]:::code
    CE2 --> V2["QueryController / QueryTabView"]:::code
    CE3 --> V3["ActionsController.analyze_function()"]:::code

    classDef code font-family:monospace;
```
*Figure: Mapping user-facing actions to underlying code controllers.*

Sources: `idassist_plugin.py:46-174`

---

## UI and IDB State Hooks

To maintain synchronized state between IDA's active workspace and the IDAssist dockable panel, the plugin registers two major hook sets:

1. **`IDAssistUIHooks`** (subclass of `ida_kernwin.UI_Hooks`): Implements `screen_ea_changed(ea, prev_ea)` to broadcast cursor navigation events to active tab controllers, and `current_widget_changed(widget, prev_widget)` to track whether the user is active in the pseudocode view (`BWN_PSEUDOCODE`) or disassembly view (`BWN_DISASM`), updating the global `ViewLevel` state [src/views/idassist_form.py:16-58]().
2. **`IDAssistIDBHooks`** (subclass of `ida_idp.IDB_Hooks`): Monitors database-level modifications such as `renamed(ea, new_name, is_local)`, notifying the semantic graph controller (`semantic_graph_controller.on_name_changed()`) to mark cached entities as stale [idassist_plugin.py:131-155]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        U1["User moves cursor in disassembly/pseudocode"]
        U2["User renames a function or symbol in IDB"]
        U3["User switches between IDA views"]
    end

    subgraph "Code Entity Space"
        H1["IDAssistUIHooks.screen_ea_changed()"]:::code
        H2["IDAssistIDBHooks.renamed()"]:::code
        H3["IDAssistUIHooks.current_widget_changed()"]:::code
    end

    U1 --> H1
    U2 --> H2
    U3 --> H3

    H1 --> C1["Controller Context Refresh"]:::code
    H2 --> C2["SemanticGraphController.on_name_changed()"]:::code
    H3 --> C3["set_tracked_view_level(ViewLevel)"]:::code

    classDef code font-family:monospace;
```
*Figure: Event propagation from IDA workspace modifications to IDAssist subsystems.*

Sources: `idassist_plugin.py:131-155](), [src/views/idassist_form.py:16-58`

---

## Deferred Panel Opening and Binary Context Wiring

`IDAssistForm` acts as a singleton dockable container subclassing `idaapi.PluginForm` [src/views/idassist_form.py:60-63](). Its `open()` class method instantiates the form or brings the existing window to focus using IDA workspace persistence flags (`WOPN_TAB`, `WOPN_RESTORE`, `WOPN_PERSIST`) [src/views/idassist_form.py:66-78]().

During `OnCreate()`, the form builds a Qt tab container (`QTabWidget`) hosting all subsystem views and instantiates their corresponding MVC controllers [src/views/idassist_form.py:88-113](). It then triggers `_initialize_binary_context()`, which retrieves the binary hash via `get_binary_hash()`, invokes `initialize_binary()` across controllers, and seeds initial cursor offsets [src/views/idassist_form.py:115-159]().

```mermaid
graph TD
    A["IDAssistForm.open()"] --> B["OnCreate()"]
    B --> C["Initialize QTabWidget"]
    C --> D["Instantiate Views and Controllers"]
    D --> E["_initialize_binary_context()"]
    E --> F["get_binary_hash()"]
    E --> G["controller.initialize_binary()"]
    E --> H["controller.set_current_offset(ea)"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Figure: Form instantiation and binary context wiring sequence.*

Sources: `src/views/idassist_form.py:60-159](), [src/ida_compat.py:98-133`

---

# Page: IDAssistForm Dockable Panel

# IDAssistForm Dockable Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [idassist_plugin.py](idassist_plugin.py)
- [src/ida_compat.py](src/ida_compat.py)
- [src/views/idassist_form.py](src/views/idassist_form.py)

</details>



## Purpose and Scope
This page details the implementation of the `IDAssistForm` dockable panel (`[src/views/idassist_form.py:1-300]()`), which serves as the primary graphical container for the IDAssist IDA Pro plugin. It hosts the root `QTabWidget` containing all analysis views (Explain, Query, Actions, Semantic Graph, SymGraph, RAG, and Settings), manages the tab-to-controller wiring lifecycle, coordinates binary context initialization, and implements UI hooks for cursor position and active view tracking (`[src/views/idassist_form.py:16-124]`).

---

## Dockable Container Architecture (`IDAssistForm`)

`IDAssistForm` subclasses `idaapi.PluginForm` to integrate natively into the IDA Pro docking system (`[src/views/idassist_form.py:60-79]()`). It enforces a singleton pattern via a class-level `_instance` reference, ensuring that only one panel instance exists during an IDA session.

The panel is opened via the `@classmethod` `open()`, which invokes IDA's window management framework with flags enabling tab docking, state restoration, and workspace persistence (`[src/views/idassist_form.py:66-79]()`):

```python
        cls._instance.Show(
            "IDAssist",
            options=(
                idaapi.PluginForm.WOPN_TAB
                | idaapi.PluginForm.WOPN_RESTORE
                | idaapi.PluginForm.WOPN_PERSIST
            ),
        )
```

### Component Architecture Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["IDAssist Plugin Form"] --> B["Tabbed Widget Container"]
        B --> C["Explain Tab View"]
        B --> D["Query Tab View"]
        B --> E["Settings Tab View"]
    end

    subgraph "Code Entity Space"
        F["IDAssistForm : PluginForm"] --> G["tabs : QTabWidget"]
        G --> H["ExplainTabView : QWidget"]
        G --> I["QueryTabView : QWidget"]
        G --> J["SettingsTabView : QWidget"]
    end

    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
    E -.-> J
```

Sources: `[src/views/idassist_form.py:60-114]()`, `[src/views/idassist_form.py:160-180]()`

---

## Tab and Controller Wiring

When IDA triggers `OnCreate(self, form)`, `IDAssistForm` converts the native IDA form handle into a PySide6 widget using `self.FormToPyQtWidget(form)` [src/views/idassist_form.py:90-95](). It instantiates a root `QTabWidget` and sequentially initializes each tab subsystem, pairing each view with its respective MVC controller [src/views/idassist_form.py:100-110]().

The wiring sequence follows a strict pattern where the View is instantiated first, passed into the Controller's constructor, and the resulting View widget is added to the tab container:

```python
    def _init_settings_tab(self):
        try:
            from src.views.settings_tab_view import SettingsTabView
            from src.controllers.settings_controller import SettingsController

            self.settings_view = SettingsTabView()
            self.settings_controller = SettingsController(self.settings_view)
            self.tabs.addTab(self.settings_view, "Settings")
        except Exception as e:
            log.log_error(f"Failed to init Settings tab: {e}")
```

Sources: `[src/views/idassist_form.py:88-180]()`

---

## Binary Context and Cursor Tracking (`IDAssistUIHooks`)

IDAssist tracks user navigation across disassembly and pseudocode windows to maintain real-time context for LLM queries and graph analysis. This is achieved through `IDAssistUIHooks`, which subclasses `ida_kernwin.UI_Hooks` [src/views/idassist_form.py:16-59]().

### Cursor and View State Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        K["Screen Address Changed"] --> L["Notify Listeners"]
        M["Widget Changed"] --> N["Detect View Level Asm/Pseudocode"]
    end

    subgraph "Code Entity Space"
        O["IDAssistUIHooks.screen_ea_changed"] --> P["listener(ea)"]
        Q["IDAssistUIHooks.current_widget_changed"] --> R["set_tracked_view_level"]
        R --> S["ViewLevel.PSEUDO_C or ViewLevel.ASM"]
    end

    K -.-> O
    L -.-> P
    M -.-> Q
    N -.-> R
```

Sources: `[src/views/idassist_form.py:16-59]()`, `[src/services/binary_context_service.py:1-50]()`

### Binary Context Initialization

Upon creation, `IDAssistForm` calls `_initialize_binary_context()`, which queries `get_binary_hash()` from the compatibility layer (`[src/ida_compat.py:98-133]()`). If a binary is loaded, it provisions each controller via `initialize_binary()` and seeds initial cursor offsets using `ida_kernwin.get_screen_ea()` (`[src/views/idassist_form.py:125-159]()`).

Sources: `[src/views/idassist_form.py:125-159]()`, `[src/ida_compat.py:98-133]()`

---

## View Levels

The UI tracks active IDA code views to adjust prompt context macro generation (e.g., whether to inject raw assembly or decompiler pseudocode). Inside `IDAssistUIHooks.current_widget_changed`, widget types are evaluated against IDA constants (`[src/views/idassist_form.py:45-58]()`):

* `ida_kernwin.BWN_PSEUDOCODE`: Sets tracked view level to `ViewLevel.PSEUDO_C`.
* `ida_kernwin.BWN_DISASM`: Sets tracked view level to `ViewLevel.ASM`.

Sources: `[src/views/idassist_form.py:45-58]()`

---

# Page: Compatibility Layers (ida_compat, qt_compat)

# Compatibility Layers (ida_compat, qt_compat)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [idassist_plugin.py](idassist_plugin.py)
- [src/daemon_worker.py](src/daemon_worker.py)
- [src/ida_compat.py](src/ida_compat.py)
- [src/qt_compat.py](src/qt_compat.py)
- [src/views/idassist_form.py](src/views/idassist_form.py)
- [tests/test_qt_compat.py](tests/test_qt_compat.py)
- [tests/test_settings_workers.py](tests/test_settings_workers.py)

</details>



## Purpose and Scope
The compatibility layers provide crucial abstraction boundaries between the IDAssist codebase and its underlying runtime environments (IDA Pro 9.x APIs, PySide6/PyQt5 bindings, and background threading primitives). These modules (`src/ida_compat.py`, `src/qt_compat.py`, and `src/daemon_worker.py`) ensure cross-version stability, thread safety when modifying the IDA database, robust logging across headless and GUI modes, and safe background task lifecycles that prevent segmentation faults during plugin teardown.

Sources: `[src/ida_compat.py:1-137]()`, `[src/qt_compat.py:1-131]`, `[src/daemon_worker.py:1-117]()`

---

## 1. IDA Core Integration and Utility Services (`src/ida_compat.py`)

The `src/ida_compat.py` module encapsulates host-dependent interactions with IDA Pro. It detects whether the code is running inside IDA via `_IN_IDA` [src/ida_compat.py:11-18] and exposes utility wrappers.

### IDALogger
`IDALogger` mimics the Binary Ninja logging interface (`log.log_info`, `log_error`, etc.) while routing output directly to the IDA output window using `ida_kernwin.msg()` when running inside IDA, or falling back to `print()` in standalone execution environments [src/ida_compat.py:21-58].

### Thread-Safety Rules and `execute_on_main_thread`
IDA Pro requires that all modifications to the IDB (Database) occur strictly on IDA's main UI thread. Any background worker or asynchronous network callback attempting to alter functions, names, or types must marshal its execution back to the main thread. 

The `execute_on_main_thread(callback)` function wraps `idaapi.execute_sync()` using `idaapi.MFF_FAST` [src/ida_compat.py:63-80]. Outside of IDA (such as in unit tests), it executes the callback immediately.

### Binary Identification and User Directories
* `get_binary_hash()`: Computes or retrieves the SHA-256 hash of the target binary [src/ida_compat.py:98-133]. It attempts to read the original input SHA-256 stored in the IDB via `ida_nalt.retrieve_input_file_sha256()` so that detached `.i64`/`.idb` databases resolve correctly. If unavailable, it streams the input file from disk.
* `get_user_data_dir()`: Resolves the persistent plugin directory (`~/.idapro/idassist/`), creating it if it does not exist [src/ida_compat.py:82-95].

```mermaid
graph TD
    A["NaturalLanguage:MainThreadRequirement"] --> B["CodeEntity:execute_on_main_thread"]
    C["NaturalLanguage:IDAOutputLogging"] --> D["CodeEntity:IDALogger"]
    E["NaturalLanguage:BinaryFingerprint"] --> F["CodeEntity:get_binary_hash"]
    G["NaturalLanguage:UserConfigurationDir"] --> H["CodeEntity:get_user_data_dir"]

    sub5["src/ida_compat.py"]
    B --> sub5
    D --> sub5
    F --> sub5
    H --> sub5
```
*Title: Natural Language to Code Entity Mapping for IDA Compatibility*

Sources: `[src/ida_compat.py:1-137]()`

---

## 2. PySide6/Qt Binding Shim (`src/qt_compat.py`)

The `src/qt_compat.py` module normalizes Qt imports across different IDA Pro versions, supporting PySide6 (IDA >= 9.2) and falling back to PyQt5 (IDA <= 9.1) [src/qt_compat.py:2-54].

### Key Mechanisms
* **PySide6 6.8.0 Bug Bypass**: PySide6 version `6.8.0` contains a known crash bug in package metadata. The shim checks `importlib.metadata` and forces a fallback to PyQt5 if `6.8.0` is detected [src/qt_compat.py:29-35].
* **Explicit Binding Exports**: To circumvent wildcard import limitations in certain embedded Python 3.14 / PySide6 builds, `_binding_exports(*modules)` iterates through module attributes explicitly [src/qt_compat.py:9-22].
* **Cross-Binding Helpers**:
  * `exec_dialog(obj, *args)`: Handles differences between PySide6 `.exec()` and PyQt5 `.exec_()` [src/qt_compat.py:78-82].
  * `utc_timezone()`: Provides cross-binding `QTimeZone` creation [src/qt_compat.py:85-89].
  * `apply_stop_button_style(button)` / `clear_stop_button_style(button)`: Injects stop-state CSS styling for streaming cancellation buttons [src/qt_compat.py:92-130].

```mermaid
graph TD
    Start["Import qt_compat"] --> CheckVersion{{"PySide6 == 6.8.0?"}}
    CheckVersion -- Yes --> Fallback["Fallback to PyQt5"]
    CheckVersion -- No --> LoadPySide6["Load PySide6 QtCore/QtGui/QtWidgets"]
    LoadPySide6 --> Export["_binding_exports() explicit attribute collection"]
    Fallback --> Export
    Export --> Bindings["Expose Signal, QAction, QWidget globally"]

    sub6["src/qt_compat.py"]
    CheckVersion --> sub6
    Fallback --> sub6
    LoadPySide6 --> sub6
    Export --> sub6
    Bindings --> sub6
```
*Title: Qt Binding Resolution Flow*

Sources: `[src/qt_compat.py:1-130]()`, `[tests/test_qt_compat.py:1-49]()`

---

## 3. Threading Base and Daemon Workers (`src/daemon_worker.py`)

A critical challenge in embedded Qt/IDA plugins is the destruction lifecycle of `QThread`. Deleting a settings or AI query dialog while a network request or background task is unwinding can abort the entire IDA Pro process if a `QThread` object does not outlive its native thread.

### DaemonWorker Architecture
`DaemonWorker` subclasses `QObject` to provide Qt signal capabilities (`finished = Signal()`) while backing execution with a daemon Python `threading.Thread` rather than a native `QThread` [src/daemon_worker.py:10-18].

```mermaid
graph TD
    NL1["NaturalLanguage:CancellableWorkerThread"] --> CE1["CodeEntity:DaemonWorker"]
    NL2["NaturalLanguage:AsynchronousTaskCancellation"] --> CE2["CodeEntity:requestInterruption"]
    NL3["NaturalLanguage:BoundedAsyncioExecution"] --> CE3["CodeEntity:run_async_task"]

    sub7["src/daemon_worker.py"]
    CE1 --> sub7
    CE2 --> sub7
    CE3 --> sub7
```
*Title: Natural Language to Code Entity Mapping for Threading Workers*

### Key Methods and Cooperative Cancellation
* `start()`: Spawns a daemon thread targeting `_bootstrap()`, which invokes `run()` and guarantees emission of the `finished` signal on completion [src/daemon_worker.py:30-50].
* `requestInterruption()` / `quit()`: Sets an internal `threading.Event()` and safely cancels any active `asyncio` loop task via `loop.call_soon_threadsafe(task.cancel)` [src/daemon_worker.py:57-75].
* `run_async_task(loop, task, timeout_seconds)`: Executes an `asyncio` task within a cooperative polling loop, checking interruption flags and enforcing deadlines to raise `asyncio.TimeoutError` if necessary [src/daemon_worker.py:100-117].

Sources: `[src/daemon_worker.py:1-117]()`, `[tests/test_settings_workers.py:1-46]()`

---

# Page: UI Tabs and Controllers

# UI Tabs and Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tabs/actions-tab.md](docs/tabs/actions-tab.md)
- [docs/tabs/explain-tab.md](docs/tabs/explain-tab.md)
- [docs/tabs/query-tab.md](docs/tabs/query-tab.md)
- [docs/tabs/rag-tab.md](docs/tabs/rag-tab.md)
- [docs/tabs/semantic-graph-tab.md](docs/tabs/semantic-graph-tab.md)
- [idassist_plugin.py](idassist_plugin.py)
- [src/ida_compat.py](src/ida_compat.py)
- [src/views/idassist_form.py](src/views/idassist_form.py)

</details>



## Purpose and Scope

IDAssist implements a modular Model-View-Controller (MVC) tab architecture housed within a single dockable IDA Pro panel (`[src/views/idassist_form.py:4-8]()`). The container widget, `IDAssistForm`, subclasses `idaapi.PluginForm` and embeds a `QTabWidget` that hosts all analysis, search, knowledge graph, collaboration, and configuration tabs (`[src/views/idassist_form.py:60-118]()`). 

Each tab pairs a Qt-based view component with a dedicated controller responsible for handling UI signals, orchestrating background workers, interacting with the IDA database via main-thread wrappers, and communicating with persistence services.

Title: "IDAssist MVC Tab Architecture"
```mermaid
graph TD
    A["IDAssistPlugin"] --> B["IDAssistForm"]
    B --> C["QTabWidget"]
    C --> D1["ExplainTabView / ExplainController"]
    C --> D2["QueryTabView / QueryController"]
    C --> D3["ActionsView / ActionsController"]
    C --> D4["SemanticGraphTabView / SemanticGraphController"]
    C --> D5["RagTabView / RagController"]
    C --> D6["SymGraphTabView / SymGraphController"]
    C --> D7["SettingsTabView / SettingsController"]
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D1 fill:none,stroke:#000,stroke-width:1px
    style D2 fill:none,stroke:#000,stroke-width:1px
    style D3 fill:none,stroke:#000,stroke-width:1px
    style D4 fill:none,stroke:#000,stroke-width:1px
    style D5 fill:none,stroke:#000,stroke-width:1px
    style D6 fill:none,stroke:#000,stroke-width:1px
    style D7 fill:none,stroke:#000,stroke-width:1px
```
Sources: `[src/views/idassist_form.py:60-118]()`, `[idassist_plugin.py:192-201]()`

---

## 3.1. Query Tab

The Query tab provides an interactive chat interface for asking natural-language questions about the loaded binary. It features a streaming markdown browser, chat history persistence, context macro expansion (`#func`, `#addr`, `#line`), MCP tool integration, and autonomous ReAct agent execution.

For details, see [Query Tab Reference](../tabs/query-tab.md).

Sources: `[docs/tabs/query-tab.md:1-138]()`

---

## 3.2. Explain and Actions Tabs

The Explain tab generates function and line explanations with automatic security analysis, risk scoring, and activity profiling. The Actions tab provides an interactive table of suggested code improvements—including function renames, variable renaming, variable retyping, and structure creation—allowing analysts to selectively apply changes back to the IDB.

For details, see [Explain Tab Reference](../tabs/explain-tab.md) and [Actions Tab Reference](../tabs/actions-tab.md).

Sources: `[docs/tabs/explain-tab.md:1-92]()`, `[docs/tabs/actions-tab.md:1-99]()`

---

## 3.3. Semantic Graph Tab

The Semantic Graph tab builds and explores a knowledge graph representing binary functions, call structures, data flows, and security relationships. It offers four sub-views (List View, Visual Graph, Search View, and Manual Analysis Panel) backed by automated extraction pipelines.

For details, see [Semantic Graph Tab Reference](../tabs/semantic-graph-tab.md).

Sources: `[docs/tabs/semantic-graph-tab.md:1-167]()`

---

## 3.4. RAG Tab

The RAG (Retrieval-Augmented Generation) tab manages document ingestion, Whoosh text indexing, vector search parameters, and retrieval settings. Uploaded reference documents are leveraged across analysis tabs to inject context into LLM prompts.

For details, see [RAG Tab Reference](../tabs/rag-tab.md).

Sources: `[docs/tabs/rag-tab.md:1-75]()`

---

## 3.5. Settings Tab

The Settings tab provides configuration interfaces for LLM providers, API keys, Model Context Protocol (MCP) server integration, background validation workers, and OAuth authentication flows.

Sources: `[src/views/idassist_form.py:160-171]()`

---

## Binary Context and UI Hooks

To maintain synchronization between the active IDA workspace and IDAssist controllers, `IDAssistForm` registers `IDAssistUIHooks` (`[src/views/idassist_form.py:16-57]()`). When the user changes cursor position (`screen_ea_changed`) or switches code views (`current_widget_changed`), context updates are broadcast to all active controllers.

Title: "Cursor Tracking and Context Synchronization Flow"
```mermaid
sequenceDiagram
    participant User as "User"
    participant IDA as "ida_kernwin"
    participant Hook as "IDAssistUIHooks"
    participant Form as "IDAssistForm"
    participant Ctrl as "Controllers"

    User->>IDA: "NavigateCursor(ea)"
    IDA->>Hook: "screen_ea_changed(ea, prev_ea)"
    Hook->>Ctrl: "listener(ea)"
    Note over Ctrl: "Update current offset & refresh view state"
    
    User->>IDA: "SwitchWidget(widget)"
    IDA->>Hook: "current_widget_changed(widget, prev_widget)"
    Hook->>Form: "Detect BWN_PSEUDOCODE or BWN_DISASM"
    Note over Form: "set_tracked_view_level(ViewLevel)"
```
Sources: `[src/views/idassist_form.py:16-57]()`, `[src/views/idassist_form.py:125-159]()`

---

# Page: Query Tab

# Query Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/query_controller.py](src/controllers/query_controller.py)
- [src/services/react/findings_cache.py](src/services/react/findings_cache.py)
- [src/services/react/todo_list_manager.py](src/services/react/todo_list_manager.py)
- [src/views/query_tab_view.py](src/views/query_tab_view.py)
- [src/views/streaming_markdown_browser.py](src/views/streaming_markdown_browser.py)

</details>



## Purpose and Scope
The Query Tab is the primary conversational and agentic interface for IDAssist. It integrates real-time LLM interaction, streaming markdown rendering, tool execution approval workflows, and ReAct (Reason+Act) autonomous agent task management. This page details the architectural design, user interface components (`QueryTabView`, `StreamingMarkdownBrowser`), controller logic (`QueryController`, `LLMQueryThread`), and agent support structures (`FindingsCache`, `TodoListManager`) that orchestrate interactions between the user, IDA Pro, and configured language models.

Sources: [src/views/query_tab_view.py:60-141](), [src/controllers/query_controller.py:37-65]()

---

## 1. QueryTabView Layout and UI Components

The `QueryTabView` class inherits from `QWidget` [src/views/query_tab_view.py:60]() and organizes its components inside a vertical splitter (`QSplitter`) [src/views/query_tab_view.py:111](). The layout contains a top status row, a main streaming display browser, plan and approval panels for agent execution gating, a chat history table, and a bottom input text widget [src/views/query_tab_view.py:108-139]().

```
+-------------------------------------------------------------------------+
| QueryTabView Layout Hierarchy                                            |
|                                                                         |
|  [Offset / Model Status / RAG / MCP / Agent Checkboxes]                |
|  +-------------------------------------------------------------------+  |
|  | QSplitter (Vertical)                                              |  |
|  |   - query_browser (StreamingMarkdownBrowser)                      |  |
|  |   - query_editor (Markdown Editor)                                |  |
|  |   - plan_panel (ReAct Plan Review UI)                             |  |
|  |   - approval_panel (Tool Call Approval UI)                        |  |
|  |   - history_table (Chat Sessions & Metadata)                      |  |
|  |   - input_widget (Prompt Text Area & Controls)                    |  |
|  +-------------------------------------------------------------------+  |
|  [Bottom Action Buttons: New, Stop, Submit, RLHF Feedback]              |
+-------------------------------------------------------------------------+
```
Sources: [src/views/query_tab_view.py:102-141]()

### Streaming Markdown and Copy Operations
The primary text rendering pane is implemented via `StreamingMarkdownBrowser`, inheriting from `QTextBrowser` [src/views/streaming_markdown_browser.py:68](). It provides:
- **Hybrid Cursor Rendering**: Incremental updates append HTML deltas via `QTextCursor.insertHtml()` rather than triggering full document reloads (`setHtml()`), significantly reducing UI flicker during active LLM token streaming [src/views/streaming_markdown_browser.py:74-75, 131-158]().
- **Scroll Tracking**: `ScrollPositionTracker` monitors whether the user is scrolled to the bottom of the browser (`_BOTTOM_THRESHOLD = 50`), preserving reading position or auto-scrolling when new tokens arrive [src/views/streaming_markdown_browser.py:9, 39-66, 141-143]().
- **Markdown Source Copying**: Intercepts `Ctrl+C` and context menu copy events via `MarkdownCopyBrowser` / `StreamingMarkdownBrowser` to copy the underlying markdown source text instead of the rendered HTML [src/views/query_tab_view.py:14-41](), [src/views/streaming_markdown_browser.py:68, 96-127]().

Sources: [src/views/query_tab_view.py:14-59](), [src/views/streaming_markdown_browser.py:1-161]()

---

## 2. QueryController Orchestration and Asynchronous Execution

`QueryController` manages chat sessions, communicates with settings services, prepares message history payloads, and spawns background worker threads for LLM requests [src/controllers/query_controller.py:37-65]().

### LLMQueryThread
Async LLM querying is performed off the main UI thread using `LLMQueryThread`, which subclasses `QThread` [src/controllers/query_controller.py:37-38](). 
- `LLMQueryThread.run()` initializes an `asyncio` event loop via `asyncio.run(self._async_query())` [src/controllers/query_controller.py:58-62]().
- It instantiates the target LLM provider using `LLMProviderFactory` [src/controllers/query_controller.py:10, 77-78]().
- Incoming chat dictionaries are mapped to strong `ChatMessage` data classes, preserving message roles (`system`, `user`, `assistant`, `tool`), tool calls, and native reasoning/thinking blocks [src/controllers/query_controller.py:84-140]().

```mermaid
graph TD
    A["QueryController"] -->|Spawns| B["LLMQueryThread"]
    B -->|Runs Event Loop| C["asyncio.run(_async_query)"]
    C -->|Creates Provider| D["LLMProviderFactory"]
    D -->|Streams Tokens| E["StreamingMarkdownBrowser"]
    B -->|Emits Signals| F["response_chunk / tool_calls_detected"]
```
Sources: [src/controllers/query_controller.py:37-145]()

Sources: [src/controllers/query_controller.py:37-145]()

---

## 3. ReAct Agent Loop Components

When autonomous agentic mode is active, the query subsystem utilizes specialized helper classes to track investigation progress, plan steps, and cache discovered facts.

### FindingsCache
`FindingsCache` accumulates investigation discoveries made by the ReAct agent during tool execution [src/services/react/findings_cache.py:18-37]().
- **Relevance Scoring**: Automatically scores extracted lines using high-relevance keywords (e.g., `vulnerability`, `overflow`, `malware`, `injection`) and medium-relevance keywords (e.g., `xref`, `import`, `symbol`) on a scale from 1 to 10 [src/services/react/findings_cache.py:22-34, 78-106]().
- **Prompt Injection**: Formats top-scored findings for inclusion in subsequent LLM prompts to maintain context across agent iterations [src/services/react/findings_cache.py:108-131]().

Sources: [src/services/react/findings_cache.py:1-167]()

### TodoListManager
`TodoListManager` parses planning responses from the LLM to construct and track structured investigation steps [src/services/react/todo_list_manager.py:18-32]().
- **Parsing**: Supports markdown checkboxes (`- [ ]`), numbered lists (`1.`), and bullet points (`-`) [src/services/react/todo_list_manager.py:28-41]().
- **State Tracking**: Manages `Todo` items through `PENDING`, `IN_PROGRESS`, and `COMPLETE` states, generating transcript snapshots and progress summaries (e.g., `2/5 tasks complete`) [src/services/react/todo_list_manager.py:13-146]().

Sources: [src/services/react/todo_list_manager.py:1-185]()

---

## 4. Data Flow and Event Architecture

The Query Tab connects UI user actions to backend services through Qt signals and slots.

```mermaid
graph TD
    UI["QueryTabView"] -->|submit_query_requested| QC["QueryController"]
    QC -->|Builds Prompt & Context| QT["LLMQueryThread"]
    QT -->|Invokes Provider API| LLM["BaseLLMProvider"]
    LLM -->|Streams Chunks| SMB["StreamingMarkdownBrowser"]
    QC -->|Parses Plan| TDM["TodoListManager"]
    QC -->|Caches Facts| FC["FindingsCache"]
```
Sources: [src/views/query_tab_view.py:70-90](), [src/controllers/query_controller.py:37-65]()

### Natural Language Space to Code Entity Space Mapping
The following diagram bridges abstract user interactions in the query interface to concrete classes and methods within the codebase.

```mermaid
graph TD
    NL_Query[""User Prompt & Chat Input""] -->|Triggers| UI_View[""QueryTabView src/views/query_tab_view.py""]
    UI_View -->|Emits submit_query_requested| Controller[""QueryController src/controllers/query_controller.py""]
    Controller -->|Spawns QThread| Worker[""LLMQueryThread src/controllers/query_controller.py""]
    Worker -->|Executes ReAct Loop| Agent[""ReActOrchestratorThread src/controllers/react_thread.py""]
    Agent -->|Updates Tasks| TodoMgr[""TodoListManager src/services/react/todo_list_manager.py""]
    Agent -->|Stores Discoveries| Cache[""FindingsCache src/services/react/findings_cache.py""]
    Agent -->|Renders Transcript| Renderer[""StreamingMarkdownBrowser src/views/streaming_markdown_browser.py""]
```
Sources: [src/views/query_tab_view.py:60-90](), [src/controllers/query_controller.py:30-45](), [src/views/streaming_markdown_browser.py:68-80](), [src/services/react/findings_cache.py:18-40](), [src/services/react/todo_list_manager.py:18-25]()

Sources: [src/views/query_tab_view.py:60-90](), [src/controllers/query_controller.py:30-45](), [src/views/streaming_markdown_browser.py:68-80](), [src/services/react/findings_cache.py:18-40](), [src/services/react/todo_list_manager.py:18-25]()

---

# Page: Explain and Actions Tabs

# Explain and Actions Tabs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/actions_llm_thread.py](src/controllers/actions_llm_thread.py)
- [src/controllers/explain_controller.py](src/controllers/explain_controller.py)
- [src/controllers/rag_controller.py](src/controllers/rag_controller.py)
- [src/services/actions_service.py](src/services/actions_service.py)
- [src/services/actions_tool_registry.py](src/services/actions_tool_registry.py)
- [src/services/actions_tools.py](src/services/actions_tools.py)
- [src/services/mcp_tool_orchestrator.py](src/services/mcp_tool_orchestrator.py)
- [src/services/migrations/add_bypass_proxy.py](src/services/migrations/add_bypass_proxy.py)
- [src/services/models/action_models.py](src/services/models/action_models.py)
- [src/views/actions_tab_view.py](src/views/actions_tab_view.py)
- [src/views/explain_tab_view.py](src/views/explain_tab_view.py)

</details>



## Purpose and Scope

This page covers the technical design, component hierarchy, and data flow of the **Explain** and **Actions** tabs within IDAssist. These two tabs represent primary user-facing inspection and modification interfaces built on top of IDAssist's Model-View-Controller (MVC) architecture. 

- **Explain Tab**: Provides markdown-rendered function and line-level explanations powered by pluggable LLMs, optional RAG context augmentation, and Model Context Protocol (MCP) tool support.
- **Actions Tab**: Facilitates automated reverse-engineering recommendations (function renaming, variable renaming, variable retyping, and structure creation) via dedicated tool registries and safe IDA database execution.

Sources: `[src/views/explain_tab_view.py:59-121]()`, `[src/controllers/explain_controller.py:26-36]()`, `[src/views/actions_tab_view.py:10-49]()`, `[src/services/actions_service.py:31-38]()`

---

## 1. Explain Tab Architecture & Implementation

The Explain tab combines a streaming markdown browser interface with interactive panels for function-level analysis, line-level inspection, security insights, and configuration toggles (RAG and MCP).

### View Layer: `ExplainTabView` and `MarkdownCopyBrowser`

The view is rooted in `ExplainTabView` (`[src/views/explain_tab_view.py:59]()`), which coordinates layout via a vertical `QSplitter` (`[src/views/explain_tab_view.py:92-116]()`). It maintains several child UI components:
- **`StreamingMarkdownBrowser`**: A specialized text browser for real-time markdown streaming during LLM queries (`[src/views/explain_tab_view.py:162-164]()`).
- **`MarkdownCopyBrowser`**: A subclass of `QTextBrowser` that intercepts clipboard operations (`Ctrl+C` and context menu actions) to copy the raw markdown source text rather than the rendered HTML output (`[src/views/explain_tab_view.py:13-57]()`).
- **Control Toggles**: Checkboxes for toggling RAG (`[src/views/explain_tab_view.py:136-139]()`) and MCP (`[src/views/explain_tab_view.py:141-144]()`) context injection dynamically.

### Controller Layer: `ExplainController`

`ExplainController` (`[src/controllers/explain_controller.py:26-86]()`) manages user intent, background LLM threading, tool execution orchestration, and binary context synchronization. Key orchestration mechanisms include:
- **Cursor Navigation & Auto-load**: The controller monitors cursor changes via `set_current_offset()` using a 500ms debounce timer (`_autoload_timer`) to prevent redundant GraphRAG lookups while scrolling through assembly or pseudocode views (`[src/controllers/explain_controller.py:76-82]()`).
- **RAG Context Integration**: When RAG is enabled, `_get_rag_context()` performs a hybrid search via `rag_service` to inject relevant documentation chunks into the prompt context (`[src/controllers/explain_controller.py:87-130]()`).
- **Streaming & Reasoning Filters**: Leverages `StreamingMarkdownRenderer` and `ReasoningFilter` to separate internal model thinking blocks from final response text during streaming (`[src/controllers/explain_controller.py:67-74]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Requests Function Explanation"]
        LLMStream["LLM Streaming Response"]
    end

    subgraph "Code Entity Space"
        ETV["ExplainTabView\n(src/views/explain_tab_view.py)"]
        EC["ExplainController\n(src/controllers/explain_controller.py)"]
        SMB["StreamingMarkdownBrowser\n(src/views/streaming_markdown_browser.py)"]
        BCS["BinaryContextService\n(src/services/binary_context_service.py)"]
        RS["RagService\n(src/services/rag_service.py)"]
    end

    UserIntent -->|Click Explain| ETV
    ETV -->|explain_function_requested Signal| EC
    EC -->|Get Context| BCS
    EC -->|Optional Hybrid Search| RS
    EC -->|Stream Chunks| SMB
    LLMStream --> SMB
```
Sources: `[src/views/explain_tab_view.py:13-164](), [src/controllers/explain_controller.py:26-130]()`

---

## 2. Actions Tab Architecture & Tool-Driven Edits

The Actions tab bridges natural language suggestions from LLMs with strict IDA database modifications. It evaluates the current function context, submits requests to specialized action tools, displays proposals in an interactive table, and executes approved modifications safely on IDA's main thread.

### View Layer: `ActionsTabView`

`ActionsTabView` (`[src/views/actions_tab_view.py:10-49]`) provides a split interface containing:
- **Proposed Actions Table (`QTableWidget`)**: Displays suggested code modifications across 5 columns: *Select*, *Action*, *Description*, *Status*, and *Confidence* (`[src/views/actions_tab_view.py:70-74]()`). Supports selection and inline double-click editing (`[src/views/actions_tab_view.py:92-93]()`).
- **Available Actions List (`QListWidget`)**: Lists supported action types that can be triggered manually (`[src/views/actions_tab_view.py:96-100]()`).

### Service Layer: `ActionsService` and Action Tools

`ActionsService` (`[src/services/actions_service.py:31-38]()`) acts as the transaction manager for modifying the IDA database. Because IDA Pro API calls are strictly non-thread-safe, all mutations are wrapped with `execute_on_main_thread()` (`[src/services/actions_service.py:7-10]()`).

The subsystem relies on a modular tool structure:
- **`ActionsToolRegistry`**: Registers and coordinates the four native action tools, accumulating their suggestions into `ActionProposal` DTOs (`[src/services/actions_tool_registry.py:25-44]()`).
- **Action Tools (`[src/services/actions_tools.py]()`)**:
  - `RenameFunctionTool`: Suggests descriptive function names (`[src/services/actions_tools.py:43-122]()`).
  - `RenameVariableTool`: Suggests meaningful variable identifiers.
  - `RetypeVariableTool`: Proposes correct type definitions based on usage analysis.
  - `CreateStructTool`: Infers and creates structures from offset patterns.

```mermaid
graph TD
    subgraph "Natural Language Space"
        LLMGen["LLM Generates Tool Call"]
        Proposal["ActionProposal DTO\n(src/services/models/action_models.py)"]
    end

    subgraph "Code Entity Space"
        ATV["ActionsTabView\n(src/views/actions_tab_view.py)"]
        ATR["ActionsToolRegistry\n(src/services/actions_tool_registry.py)"]
        AS["ActionsService\n(src/services/actions_service.py)"]
        EMT["execute_on_main_thread()\n(src/ida_compat.py)"]
        IDADB[("IDA Pro Database")]
    end

    LLMGen -->|Tool Arguments| ATR
    ATR -->|Create Proposal| Proposal
    Proposal -->|Render Row| ATV
    ATV -->|Apply Actions Clicked| AS
    AS -->|Dispatch Mutation| EMT
    EMT -->|Write Changes| IDADB
```
Sources: `[src/views/actions_tab_view.py:10-118](), [src/services/actions_service.py:31-118](), [src/services/actions_tool_registry.py:25-93]()`

---

## 3. Summary of Core Classes and Files

| Component Role | Class Name | File Path | Primary Responsibility |
| :--- | :--- | :--- | :--- |
| **Explain View** | `ExplainTabView` | `[src/views/explain_tab_view.py]()` | UI layout for function/line explanations, toggles, and splitters. |
| **Markdown Copy** | `MarkdownCopyBrowser` | `[src/views/explain_tab_view.py]()` | Intercepts clipboard events to copy raw markdown instead of rendered HTML. |
| **Explain Controller** | `ExplainController` | `[src/controllers/explain_controller.py]()` | Orchestrates LLM streaming, RAG queries, debounce timers, and state. |
| **Actions View** | `ActionsTabView` | `[src/views/actions_tab_view.py]()` | Renders proposed actions table and available actions list. |
| **Actions Service** | `ActionsService` | `[src/services/actions_service.py]()` | Handles IDA database interactions and thread-safe mutation dispatch. |
| **Tool Registry** | `ActionsToolRegistry` | `[src/services/actions_tool_registry.py]()` | Manages action tools and accumulates structured proposals. |

Sources: `[src/views/explain_tab_view.py:1-164](), [src/controllers/explain_controller.py:26-86](), [src/views/actions_tab_view.py:10-49](), [src/services/actions_service.py:31-62](), [src/services/actions_tool_registry.py:25-44]()`

---

# Page: Semantic Graph Tab

# Semantic Graph Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/workflows/semantic-graph-workflow.md](docs/workflows/semantic-graph-workflow.md)
- [src/controllers/actions_controller.py](src/controllers/actions_controller.py)
- [src/controllers/semantic_graph_controller.py](src/controllers/semantic_graph_controller.py)
- [src/services/graphrag/taint_analyzer.py](src/services/graphrag/taint_analyzer.py)
- [src/views/semantic_graph/manual_analysis_panel.py](src/views/semantic_graph/manual_analysis_panel.py)
- [src/views/semantic_graph_tab_view.py](src/views/semantic_graph_tab_view.py)

</details>



## Purpose and Scope
The Semantic Graph Tab provides a specialized user interface and control layer for building, querying, and visualizing the binary's GraphRAG knowledge graph within IDA Pro. It bridges structural reverse engineering data (functions, cross-references, call graphs) with semantic intelligence (LLM function summaries, taint paths, network flows, and community clustering). 

The subsystem is implemented via an MVC pattern: `SemanticGraphTabView` (`[src/views/semantic_graph_tab_view.py:41-95]()`) serves as the dockable UI container holding sub-views and the manual analysis panel (`[src/views/semantic_graph/manual_analysis_panel.py:17-152]()`), while `SemanticGraphController` (`[src/controllers/semantic_graph_controller.py:33-70]()`) handles user commands, asynchronous background workers, and coordinates with graph services (`GraphRAGService`, `GraphStore`, `TaintAnalyzer`, `NetworkFlowAnalyzer`).

Sources: `[src/controllers/semantic_graph_controller.py:33-78]()`, `[src/views/semantic_graph_tab_view.py:41-95]`, `[src/views/semantic_graph/manual_analysis_panel.py:17-152]()`, `[docs/workflows/semantic-graph-workflow.md:1-15]()`

---

## 1. UI Architecture and Sub-Tabs

The `SemanticGraphTabView` class manages a tabbed interface (`QTabWidget`) containing four primary sub-views:
1. **List View (`SemanticGraphListView`)**: Displays callers, callees, edge tables, security flags, and LLM-generated natural-language summaries for the currently selected function (`[src/views/semantic_graph_tab_view.py:83-90]()`).
2. **Visual Graph (`SemanticGraphGraphView`)**: Renders an interactive 2D node-link diagram using `QGraphicsView` and `ClickableGraphicsView`, supporting adjustable $N$-hop neighborhood expansion and edge-type filtering (`[src/views/semantic_graph_tab_view.py:24-38]`, `[src/views/semantic_graph_tab_view.py:84-91]()`).
3. **Search (`SemanticGraphSearchView`)**: Provides interfaces for seven distinct query types, including semantic vector search, call context lookup, and security flag filtering (`[src/views/semantic_graph_tab_view.py:85-92]()`, `[docs/workflows/semantic-graph-workflow.md:104-116]()`).
4. **Manual Analysis Panel (`ManualAnalysisPanel`)**: Organizes pipeline triggers for structural re-indexing, LLM semantic analysis, taint/security analysis, network flow analysis, and community detection (`[src/views/semantic_graph/manual_analysis_panel.py:17-152]()`).

Sources: `[src/views/semantic_graph_tab_view.py:24-95]()`, `[src/views/semantic_graph/manual_analysis_panel.py:17-152]()`, `[docs/workflows/semantic-graph-workflow.md:76-117]()`

---

## 2. Controller Orchestration and Event Flow

`SemanticGraphController` initializes binary contexts via `get_binary_hash()` (`[src/controllers/semantic_graph_controller.py:33-78]()`) and wires UI signals from `SemanticGraphTabView` to execution handlers (`[src/controllers/semantic_graph_controller.py:51-69]()`). 

When a user navigates to an offset or clicks "Go", `SemanticGraphController.set_current_offset()` resolves the IDA function object, retrieves matching graph nodes via `GraphRAGService.get_node_by_address()` and `GraphStore`, and updates the view status (`[src/controllers/semantic_graph_controller.py:79-120]()`).

```mermaid
graph TD
    UI["SemanticGraphTabView"] -->|"go_requested / navigate_requested"| C["SemanticGraphController"]
    C -->|"get_binary_hash()"| H["ida_compat"]
    C -->|"get_node_by_address()"| S["GraphRAGService"]
    S -->|"get_callers / get_callees"| GS["GraphStore"]
    GS -->|"Node & Edge DTOs"| C
    C -->|"update_status / set_callers"| UI
    
    sub_title["Controller Orchestration Flow"]
```
Sources: `[src/controllers/semantic_graph_controller.py:33-120]()`, `[src/views/semantic_graph_tab_view.py:41-60]()`

---

## 3. Graph Analysis Pipelines

The semantic graph subsystem executes multi-stage analysis workflows driven by the `ManualAnalysisPanel` and controller actions (`[src/controllers/semantic_graph_controller.py:149-200]()`, `[src/views/semantic_graph/manual_analysis_panel.py:42-133]()`):

| Pipeline Stage | Executing Class / Service | Description |
|----------------|---------------------------|-------------|
| **ReIndex Binary** | `GraphRAGService` | Extracts structural function definitions via `idautils.Functions()` and maps cross-reference call edges (`[docs/workflows/semantic-graph-workflow.md:23-31]()`). |
| **Semantic Analysis** | LLM Provider Subsystem | Iterates over unsummarized nodes, sending decompiled pseudocode to the active LLM to generate function summaries (`[docs/workflows/semantic-graph-workflow.md:33-46]()`). |
| **Security Analysis** | `TaintAnalyzer` | Traces taint propagation from sources (e.g., `recv`, `fread`, environment reads) to sinks (e.g., `strcpy`, `system`, format strings), creating `TAINT_FLOWS_TO` and `VULNERABLE_VIA` edges (`[src/services/graphrag/taint_analyzer.py:90-113]()`). |
| **Network Flow Analysis** | `NetworkFlowAnalyzer` | Identifies functions performing network operations and constructs flow edges (`[docs/workflows/semantic-graph-workflow.md:58-64]()`). |
| **Community Detection** | `CommunityDetector` | Clusters related functions into functional modules (e.g., parsers, crypto routines) using graph algorithms (`[docs/workflows/semantic-graph-workflow.md:67-72]()`). |

Sources: `[src/controllers/semantic_graph_controller.py:149-200]()`, `[src/views/semantic_graph/manual_analysis_panel.py:42-133]()`, `[src/services/graphrag/taint_analyzer.py:90-113]()`, `[docs/workflows/semantic-graph-workflow.md:23-73]()`

---

## 4. Bridging Natural Language Space to Code Entity Space

To connect user-facing analysis requests to underlying implementation classes, the following diagrams illustrate how natural-language operations translate into specific Python classes and methods in the codebase.

### Diagram: Analysis Request to Subsystem Routing

```mermaid
graph TD
    User["UserActionInManualPanel"] -->|"Click ReIndex"| SGT["SemanticGraphTabView"]
    SGT -->|"reindex_requested"| SGC["SemanticGraphController"]
    SGC -->|"index_binary()"| GRS["GraphRAGService"]
    GRS -->|"extract_structure()"| GST["GraphStore"]

    User2["Click Security Analysis"] --> SGT
    SGT -->|"security_analysis_requested"| SGC
    SGC -->|"run_security_analysis()"| TA["TaintAnalyzer"]
    TA -->|"find_taint_paths()"| GST

    sub_title["Natural Language to Code Entity Mapping"]
```
Sources: `[src/controllers/semantic_graph_controller.py:51-69]()`, `[src/views/semantic_graph/manual_analysis_panel.py:42-133]()`, `[src/services/graphrag/taint_analyzer.py:90-113]()`

### Diagram: Query and Navigation Execution Flow

```mermaid
graph TD
    UI["SemanticGraphSearchView"] -->|"search_query_requested"| Ctrl["SemanticGraphController"]
    Ctrl -->|"query()"| QE["GraphRAGQueryEngine"]
    QE -->|"execute_query()"| Store["GraphStore"]
    Store -->|"Retrieve Nodes/Edges"| QE
    QE -->|"Return Results"| Ctrl
    Ctrl -->|"navigate_requested"| IDA["ida_kernwin.jumpto"]

    sub_title["Search and Navigation Code Mapping"]
```
Sources: `[src/controllers/semantic_graph_controller.py:68-136]()`, `[src/views/semantic_graph_tab_view.py:41-60]()`

---

# Page: RAG Tab

# RAG Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/actions_llm_thread.py](src/controllers/actions_llm_thread.py)
- [src/controllers/rag_controller.py](src/controllers/rag_controller.py)
- [src/views/rag_tab_view.py](src/views/rag_tab_view.py)

</details>



## Purpose and Scope
The RAG (Retrieval-Augmented Generation) Tab provides a dedicated interface for managing external reference documents, building and maintaining local search indices (Whoosh and vector stores), and executing search queries against ingested technical documentation. This subsystem bridges auxiliary knowledge sources with IDAssist's analytical engines. 

The implementation follows the Model-View-Controller (MVC) pattern, dividing responsibilities between `RagTabView` for UI layout and signal emission, and `RAGController` for asynchronous task orchestration and service delegation.

Sources: `src/views/rag_tab_view.py:9-16()`, `src/controllers/rag_controller.py:46-67()`

---

## View and Controller Architecture

The RAG subsystem is structured around two primary classes:
- **`RagTabView`**: Inherits from `QWidget` (`[src/views/rag_tab_view.py:9]()`) and builds a split layout (`[src/views/rag_tab_view.py:27-38]()`) housing a document management group box (`[src/views/rag_tab_view.py:43-58]()`) and a search panel (`[src/views/rag_tab_view.py:60-95]()`). It emits Qt signals for user interactions such as document addition, deletion, indexing refreshes, and search queries (`[src/views/rag_tab_view.py:10-15]()`).
- **`RAGController`**: Instantiated with a view reference (`[src/controllers/rag_controller.py:49-50]()`), it binds view signals to controller slots (`[src/controllers/rag_controller.py:60-67()`), manages background worker threads for heavy ingestion operations (`[src/controllers/rag_controller.py:95-98]()`), and interacts directly with `rag_service` (`[src/controllers/rag_service.py]`).

### Diagram: RAG Tab MVC Signal Routing

```mermaid
graph TD
    User["User Interaction"] --> View["RagTabView src/views/rag_tab_view.py"]
    View -->|add_documents_requested| Controller["RAGController src/controllers/rag_controller.py"]
    View -->|refresh_requested| Controller
    View -->|delete_documents_requested| Controller
    View -->|search_requested| Controller
    View -->|clear_index_requested| Controller
    
    Controller -->|rag_service.list_documents| Service["rag_service src/services/rag_service.py"]
    Controller -->|rag_service.delete_documents| Service
    Controller -->|Start QThread| Thread["DocumentIngestionThread src/controllers/rag_controller.py"]
    Thread -->|ingest_documents| Service
```
Sources: `src/views/rag_tab_view.py:9-16()`, `src/controllers/rag_controller.py:46-67()`

---

## Document Ingestion Pipeline

To prevent blocking the IDA Pro main UI thread during intensive file parsing, chunking, and embedding generation, document ingestion runs asynchronously via `DocumentIngestionThread`.

### Ingestion Flow and Execution
1. **File Selection**: The user clicks the "Add Documents" button, triggering a native file dialog (`[src/controllers/rag_controller.py:73-81]()`) supporting text (`.txt`, `.md`, `.rst`), PDF (`.pdf`), and generic files (`[src/controllers/rag_controller.py:75-79]()`).
2. **Thread Initialization**: Selected paths are handed to `DocumentIngestionThread` (`[src/controllers/rag_controller.py:95]()`), which subclasses `QThread` (`[src/controllers/rag_controller.py:13()`]).
3. **Request Packaging**: Inside `DocumentIngestionThread.run()` (`[src/controllers/rag_controller.py:23-43]()`), an `IngestRequest` is constructed with file paths, chunk size configurations (`chunk_size=500`), and snippet bounds (`max_snippet_length=500`) (`[src/controllers/rag_controller.py:28-33]()`).
4. **Service Invocation**: `rag_service.ingest_documents(request)` is invoked (`[src/controllers/rag_controller.py:35]()`) to parse contents, populate the Whoosh index, and compute vector embeddings.
5. **Signal Feedback**: Progress updates and completion statuses are emitted back to the controller via `progress_update` and `ingestion_complete` signals (`[src/controllers/rag_controller.py:15-16(), 38-40]()`), prompting a table refresh (`[src/controllers/rag_controller.py:118()`]).

### Diagram: Document Ingestion Pipeline

```mermaid
graph TD
    Dialog["QFileDialog src/controllers/rag_controller.py"] -->|Selected Paths| Thread["DocumentIngestionThread src/controllers/rag_controller.py"]
    Thread -->|Builds IngestRequest| Request["IngestRequest src/services/models/rag_models.py"]
    Request -->|rag_service.ingest_documents| RagSvc["rag_service src/services/rag_service.py"]
    RagSvc -->|Whoosh Index / Embeddings| Storage["Whoosh & Vector Store"]
    Thread -->|ingestion_complete Signal| Ctrl["RAGController src/controllers/rag_controller.py"]
    Ctrl -->|refresh_documents| View["RagTabView src/views/rag_tab_view.py"]
```
Sources: `src/controllers/rag_controller.py:13-98()`, `src/views/rag_tab_view.py:9-16()`

---

## Search and Retrieval Configuration

The search panel within `RagTabView` allows users to query ingested documents interactively without leaving the IDA Pro environment (`[src/views/rag_tab_view.py:60-95]()`).

### Search Controls and Parameters
- **Query Input**: A `QLineEdit` widget captures text queries, connected to both return-pressed events and a push button (`[src/views/rag_tab_view.py:69-84]()`).
- **Search Type Selection**: A `QComboBox` lets users select between retrieval strategies: `Hybrid`, `Text`, and `Vector` (`[src/views/rag_tab_view.py:77-78()`]).
- **Results Display**: Retrieved document segments and snippets are rendered inside a read-only `QTextEdit` field (`[src/views/rag_tab_view.py:89-92()`]).

Sources: `src/views/rag_tab_view.py:60-95()`

---

# Page: Settings Tab

# Settings Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [docs/tabs/settings-tab.md](docs/tabs/settings-tab.md)
- [docs/tabs/symgraph-tab.md](docs/tabs/symgraph-tab.md)
- [src/controllers/settings_controller.py](src/controllers/settings_controller.py)
- [src/services/mcp_client.py](src/services/mcp_client.py)
- [src/services/mcp_client_service.py](src/services/mcp_client_service.py)
- [src/views/settings_tab_view.py](src/views/settings_tab_view.py)

</details>



The Settings tab serves as the central configuration hub for IDAssist, managing LLM provider registries, Model Context Protocol (MCP) server configurations, SymGraph collaboration credentials, the global system prompt, and local SQLite database paths. This page details the architectural implementation of `SettingsTabView`, controller-driven validation workflows, background validation worker threads, and MCP configuration parsing routines.

---

## 1. UI Layout and `SettingsTabView` Architecture

The visual layout of the settings interface is implemented by `SettingsTabView`, inheriting from PySide6's `QWidget` [src/views/settings_tab_view.py:9-9](). It constructs a scrollable container (`QScrollArea`) that houses distinct group boxes for LLM Providers, MCP Providers, SymGraph integration, System Prompt customization, and Database Paths [src/views/settings_tab_view.py:42-68]().

The LLM Provider section displays a `QTableWidget` (`self.llm_table`) tracking provider name, model identifier, provider type, and endpoint URL across four columns [src/views/settings_tab_view.py:75-79](). Management buttons (`Add`, `Edit`, `Duplicate`, `Delete`, `Test`) emit Qt signals (`llm_provider_add_requested`, `llm_provider_edit_requested`, `llm_provider_duplicate_requested`, `llm_provider_delete_requested`, `llm_provider_test_requested`) connected to controller slots [src/views/settings_tab_view.py:11-15, 91-101](). Additionally, an active provider dropdown (`self.active_provider_combo`) and a reasoning effort selector (`self.reasoning_effort_combo`) allow operators to control model execution context and extended thinking budgets (`None`, `Low`, `Medium`, `High`) [src/views/settings_tab_view.py:122-142]().

Similarly, the MCP Provider section manages external tool servers via `self.mcp_table` with columns for Name, Target, Enabled state, and Transport type, emitting corresponding MCP signal hooks [src/views/settings_tab_view.py:155-159]().

```mermaid
graph TD
    A["SettingsTabView"] --> B["create_llm_provider_section"]
    A --> C["create_mcp_provider_section"]
    A --> D["create_symgraph_section"]
    A --> E["create_system_prompt_section"]
    A --> F["create_database_paths_section"]
    B --> G["llm_table"]
    B --> H["active_provider_combo"]
    B --> I["reasoning_effort_combo"]
    C --> J["mcp_table"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I,J default;
```
*Figure 1: `SettingsTabView` UI composition hierarchy mapping container widgets to functional sections.*

Sources: `src/views/settings_tab_view.py:9-171`

---

## 2. Provider Configuration, Parsing, and Validation Flows

Before persisting settings or issuing test connections, configurations are evaluated through pure validation and parsing functions located in `src/controllers/settings_controller.py`. 

### MCP Argument and Environment Parsing
MCP stdio transports allow arbitrary command-line arguments and environment variables. The UI permits these to be entered as raw strings or JSON arrays/objects. They are parsed using `parse_mcp_args()` and `parse_mcp_env()` [src/controllers/settings_controller.py:30-54]().
* `parse_mcp_args(raw_args)` inspects if the string starts with `[` to decode JSON lists, falling back to `shlex.split()` respecting operating system shell rules [src/controllers/settings_controller.py:36-42]().
* `parse_mcp_env(raw_env)` enforces strict validation ensuring environment dictionaries map string keys to string values [src/controllers/settings_controller.py:51-54]().

### Provider Connectivity and Model Discovery Validation
Provider test configurations are checked via `validate_provider_test_config(provider_config)` [src/controllers/settings_controller.py:57-82](). This function verifies:
1. Valid `ProviderType` enums [src/controllers/settings_controller.py:60-65]().
2. Presence of a valid model identifier [src/controllers/settings_controller.py:67-68]().
3. Endpoint URL requirements (exempting CLI, Bedrock, and OAuth providers) [src/controllers/settings_controller.py:70-74]().
4. Presence of an API key or completed OAuth authentication state [src/controllers/settings_controller.py:76-81]().

Live model discovery is supported by select providers (such as Bedrock, OpenAI Platform, xAI, LMStudio, Ollama) and validated using `validate_provider_model_fetch_config()` [src/controllers/settings_controller.py:115-150]().

```mermaid
sequenceDiagram
    participant UI as SettingsTabView
    participant Ctrl as SettingsController
    participant Val as validate_provider_test_config
    participant Wrk as ProviderTestWorker

    UI->>Ctrl: on_llm_test_clicked(row)
    Ctrl->>Val: validate_provider_test_config(config)
    alt Validation Fails
        Val-->>Ctrl: Error Message String
        Ctrl-->>UI: Show Warning Dialog
    else Validation Passes
        Val-->>Ctrl: None
        Ctrl->>Wrk: __init__(provider_config)
        Wrk->>Wrk: run() (Background Thread)
        Wrk-->>Ctrl: test_completed(success, message)
        Ctrl-->>UI: Update Status Indicator
    end
```
*Figure 2: Natural Language to Code Entity Space mapping the provider test validation flow from `SettingsTabView` through `validate_provider_test_config` to `ProviderTestWorker`.*

Sources: `src/controllers/settings_controller.py:30-150`, `src/views/settings_tab_view.py:91-112`

---

## 3. Background Validation Workers and Threading

To prevent UI freezes during network operations (such as verifying API keys, testing MCP connectivity, or probing SymGraph endpoints), IDAssist offloads tasks to asynchronous background workers inheriting from `DaemonWorker` [src/controllers/settings_controller.py:153-177]().

`ProviderTestWorker` snapshots the active configuration dictionary upon instantiation to ensure thread safety and prevent drift from persisted storage while the worker executes [src/controllers/settings_controller.py:158-163](). Inside its `run()` method, it spins up a dedicated `asyncio` event loop, binds the provider test task with a derived timeout buffer (`get_provider_worker_timeout_seconds`), and emits the `test_completed` Qt signal upon completion [src/controllers/settings_controller.py:164-177]().

Similarly, MCP server connectivity and tool discovery are managed through `MCPClientService` [src/services/mcp_client_service.py:45-82](). `MCPClientService` loads server definitions from `SettingsService`, normalizing transport identifiers (`streamablehttp`, `sse`, `stdio`) into `MCPServerConfig` instances [src/services/mcp_client_service.py:87-134]().

```mermaid
graph TD
    A["SettingsController"] --> B["ProviderTestWorker"]
    B --> C["DaemonWorker"]
    C --> D["asyncio.new_event_loop"]
    D --> E["_test_provider"]
    E --> F["test_completed Signal"]
    F --> G["SettingsTabView Status Update"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G default;
```
*Figure 3: Background validation worker execution pipeline bridging controller orchestration with asynchronous Qt signal emission.*

Sources: `src/controllers/settings_controller.py:153-2110`, `src/services/mcp_client_service.py:45-154`

---

## 4. MCP Client Integration and Transport Lifecycles

The underlying MCP communication layer (`src/services/mcp_client.py`) establishes sessions with external servers using the official Model Context Protocol SDK [src/services/mcp_client.py:3-6](). The `MCPConnection` class handles transport lifecycles across three distinct modes [src/services/mcp_client.py:63-97]():
* **Server-Sent Events (SSE)**: Initialized via `sse_client` over HTTP endpoints [src/services/mcp_client.py:161-182]().
* **Streamable HTTP**: Initialized via `streamablehttp_client` [src/services/mcp_client.py:45-50, 183-190]().
* **Stdio Process**: Spawns local executable processes via `stdio_client` and `StdioServerParameters`, managing safe redirection of process stderr and resource cleanup [src/services/mcp_client.py:52-60, 107-160]().

When connecting, `MCPConnection` manages context entry, timeout boundaries, and capability discovery (`_discover_capabilities`), ensuring proper cleanup in case of exceptions [src/services/mcp_client.py:79-146]().

```mermaid
graph TD
    A["MCPClientService.load_configuration"] --> B["SettingsService.get_mcp_providers"]
    B --> C["MCPServerConfig.from_dict"]
    C --> D["MCPConnection"]
    D --> E{"Transport Type"}
    E -->|sse| F["_connect_sse"]
    E -->|streamablehttp| G["_connect_streamablehttp"]
    E -->|stdio| H["_connect_stdio"]
    F --> I["ClientSession.initialize"]
    G --> I
    H --> I
    I --> J["_discover_capabilities"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I,J default;
```
*Figure 4: Natural Language to Code Entity Space mapping the MCP server configuration loading and connection routing architecture through `MCPClientService` and `MCPConnection`.*

Sources: `src/services/mcp_client_service.py:87-134`, `src/services/mcp_client.py:63-182`

---

## 5. SymGraph and Local Database Path Configuration

The lower sections of `SettingsTabView` manage collaborative settings and local storage locations:
* **SymGraph Section**: Exposes API URL, API key input fields, visibility toggles, and connectivity testing hooks [docs/tabs/settings-tab.md:114-126](). Authentication errors (`SymGraphAuthError`, `SymGraphNetworkError`, `SymGraphAPIError`) are handled by controller signal routes [src/controllers/settings_controller.py:24-24]().
* **System Prompt Section**: Provides an editable text area allowing operators to customize the standing persona and global instructions sent to the LLM [docs/tabs/settings-tab.md:127-133]().
* **Database Paths Section**: Configures paths for the Analysis Database (`analysis.db`), RLHF Feedback Database (`rlhf.db`), and RAG Index storage directory, with file browser integration and default fallbacks under `~/.idapro/idassist/` [docs/tabs/settings-tab.md:134-145]().

Sources: `src/views/settings_tab_view.py:29-36`, `docs/tabs/settings-tab.md:114-145`

---

# Page: LLM Provider Layer

# LLM Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/llm_providers/provider_factory.py](src/services/llm_providers/provider_factory.py)
- [src/services/llm_service.py](src/services/llm_service.py)
- [src/services/models/provider_types.py](src/services/models/provider_types.py)

</details>



## Purpose and Scope

The LLM Provider Layer in IDAssist manages communication with diverse language model backends, ranging from local instances (such as Ollama and LM Studio) to commercial cloud platforms (such as OpenAI, Anthropic, and AWS Bedrock) and OAuth subscription tiers. This subsystem provides a decoupled, pluggable architecture centered around an abstract base provider contract, a dynamic factory registry, and centralized request orchestration via `LLMService`.

For detailed specifications, see the child pages:
- [Base Provider Contract and Factory](#4.1)
- [OpenAI-Compatible Providers](#4.2)
- [AWS Bedrock Provider](#4.3)
- [OAuth Subscription Providers](#4.4)

---

## Architecture and Component Relationships

The LLM Provider Layer bridges high-level plugin actions (such as chat completions, tool execution, and code explanations) with concrete vendor APIs. The central orchestrator `LLMService` queries the `SettingsService` for the active configuration and delegates instantiation to `LLMProviderFactory`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        LS["LLMService\nsrc/services/llm_service.py"]
        SS["SettingsService\nsrc/services/settings_service.py"]
        PF["LLMProviderFactory\nsrc/services/llm_providers/provider_factory.py"]
        PT["ProviderType\nsrc/services/models/provider_types.py"]
        BP["BaseLLMProvider\nsrc/services/llm_providers/base_provider.py"]
        
        LS -->|Queries Active Config| SS
        LS -->|Requests Provider| PF
        PF -->|Validates Type| PT
        PF -->|Instantiates| BP
    end
    
    subgraph "Natural Language Space"
        NLP["Active LLM Backend Selection & Request Routing"]
    end
    
    NLP -.-> LS
```
*Figure 1: Architectural relationship between LLMService, SettingsService, and LLMProviderFactory.*

Sources: `src/services/llm_service.py:27-72`, `src/services/llm_providers/provider_factory.py:29-95`, `src/services/models/provider_types.py:17-48`

---

## Pluggable Provider Abstraction and Factory Registry

IDAssist utilizes a factory and registry pattern implemented in `LLMProviderFactory` to support multiple vendor APIs and authentication protocols. Provider types are centrally enumerated in `ProviderType`, which categorizes providers by vendor and authentication method (e.g., `PLATFORM`, `OAUTH`, `CLI`, or proxy wrappers) [src/services/models/provider_types.py:6-12]().

The factory dynamically loads and registers default provider implementations upon initialization, handling missing optional dependencies gracefully [src/services/llm_providers/provider_factory.py:36-187]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        FAC["LLMProviderFactory\nsrc/services/llm_providers/provider_factory.py"]
        ENUM["ProviderType\nsrc/services/models/provider_types.py"]
        OP["OpenAIPlatformApiProviderFactory\nsrc/services/llm_providers/openai_platform_api_provider.py"]
        BP_FAC["BedrockProviderFactory\nsrc/services/llm_providers/bedrock_provider.py"]
        OAUTH_FAC["OpenAIOAuthProviderFactory\nsrc/services/llm_providers/openai_oauth_provider.py"]
        
        FAC -->|Registers| ENUM
        FAC -->|Creates| OP
        FAC -->|Creates| BP_FAC
        FAC -->|Creates| OAUTH_FAC
    end
    
    subgraph "Natural Language Space"
        SUB["Dynamic Vendor Plugin Registration & Instantiation"]
    end
    
    SUB -.-> FAC
```
*Figure 2: Concrete provider factory registration and instantiation mapping.*

Sources: `src/services/llm_providers/provider_factory.py:29-187`, `src/services/models/provider_types.py:17-48`

---

## Sub-Topics and Child Pages

### 4.1 Base Provider Contract and Factory
Covers the `BaseLLMProvider` abstract API contract, `ProviderType` enumeration, `ProviderCapabilities` definitions, factory registration logic, automatic rate-limit retry mechanisms, and the exception hierarchy (`LLMProviderError`, `AuthenticationError`, `RateLimitError`) [src/services/llm_providers/provider_factory.py:15-28](). For details, see [Base Provider Contract and Factory](#4.1).

Sources: `src/services/llm_providers/provider_factory.py:15-95`

### 4.2 OpenAI-Compatible Providers
Details `OpenAIPlatformApiProvider` and its specialized subclasses (including OpenWebUI, LMStudio, xAI, Gemini platform, Ollama, and LiteLLM wrappers), focusing on message preparation, streaming responses, reasoning effort parameters, and dynamic model discovery [src/services/llm_providers/provider_factory.py:131-178](). For details, see [OpenAI-Compatible Providers](#4.2).

Sources: `src/services/llm_providers/provider_factory.py:131-178`

### 4.3 AWS Bedrock Provider
Explores the integration with AWS Bedrock via `boto3`, utilizing the `Converse` and `ConverseStream` APIs, translation of tool configurations (`toolConfig`), and configuration migration utilities [src/services/llm_providers/provider_factory.py:120-128](). For details, see [AWS Bedrock Provider](#4.3).

Sources: `src/services/llm_providers/provider_factory.py:120-128`

### 4.4 OAuth Subscription Providers
Examines subscription-backed integrations such as OpenAI Codex (Responses API) and Gemini Code Assist, covering the PKCE authorization flow, secure token refresh and persistence, OAuth background workers, and Anthropic CLI wrappers [src/services/llm_providers/provider_factory.py:100-108](). For details, see [OAuth Subscription Providers](#4.4).

Sources: `src/services/llm_providers/provider_factory.py:100-108`, `src/services/llm_providers/provider_factory.py:149-187`

---

# Page: Base Provider Contract and Factory

# Base Provider Contract and Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/llm_providers/base_provider.py](src/services/llm_providers/base_provider.py)
- [src/services/llm_providers/gemini_oauth_provider.py](src/services/llm_providers/gemini_oauth_provider.py)
- [src/services/llm_providers/openai_oauth_provider.py](src/services/llm_providers/openai_oauth_provider.py)
- [src/services/llm_providers/provider_factory.py](src/services/llm_providers/provider_factory.py)
- [src/services/models/llm_models.py](src/services/models/llm_models.py)
- [src/services/models/provider_types.py](src/services/models/provider_types.py)
- [tests/test_provider_types.py](tests/test_provider_types.py)

</details>



## Purpose and Scope
This section details the foundational LLM provider abstraction layer in IDAssist. It covers the `BaseLLMProvider` abstract base class, the `ProviderType` enumeration, normalized request/response data classes (`llm_models`), the provider exception hierarchy, built-in rate-limit retry mechanics, and the dynamic registration factory (`LLMProviderFactory`). This architecture decouples IDA Pro UI controllers and agents from concrete vendor APIs (OpenAI, Anthropic, AWS Bedrock, Gemini, Ollama, etc.).

Sources: `src/services/llm_providers/base_provider.py:1-60`, `src/services/llm_providers/provider_factory.py:1-40`, `src/services/models/provider_types.py:1-25`, `src/services/models/llm_models.py:1-20`

---

## ProviderType Enum and Taxonomy
The `ProviderType` enumeration defines the supported backend categories, categorized by authentication method (Platform API key, OAuth subscription, CLI wrapper, or Local/Proxy).

```
+---------------------------------------------------------------------------------+
|                       Natural Language Space                                    |
|   "Connect via ChatGPT Plus OAuth"  -->  ProviderType.OPENAI_OAUTH              |
|   "Run local Ollama instance"       -->  ProviderType.OLLAMA                    |
|   "AWS Bedrock Converse API"        -->  ProviderType.BEDROCK                   |
+---------------------------------------------------------------------------------+
                                       |
                                       v
+---------------------------------------------------------------------------------+
|                       Code Entity Space                                         |
|   - Class: ProviderType (enum)                                                  |
|   - Methods: get_display_names(), get_default_urls(), supports_tool_calls()     |
|   - File: src/services/models/provider_types.py                                 |
+---------------------------------------------------------------------------------+
```

Sources: `src/services/models/provider_types.py:17-72`, `tests/test_provider_types.py:12-74`

Key behaviors exposed by `ProviderType` class methods include:
- **Display Names**: Human-readable descriptions for the settings UI (`src/services/models/provider_types.py:50-71`).
- **Default URLs**: Baseline endpoint URLs for local servers and cloud APIs (`src/services/models/provider_types.py:74-95`).
- **Default Models**: Pre-populated model identifiers (`src/services/models/provider_types.py:98-150`).
- **Capability Checkers**: Classmethods such as `supports_embeddings()`, `supports_tool_calls()`, `supports_streaming()`, `requires_api_key()`, and `uses_oauth()` (`src/services/models/provider_types.py:153-170`).

Sources: `src/services/models/provider_types.py:50-170`, `tests/test_provider_types.py:20-54`

---

## Normalized LLM Data Classes (`llm_models`)
IDAssist normalizes requests and responses around an OpenAI-compatible data structure. The core data classes in `src/services/models/llm_models.py` include:

- `MessageRole`: Enum containing `SYSTEM`, `USER`, `ASSISTANT`, and `TOOL`.
- `ToolCall` & `ToolResult`: Represents model-invoked tool calls and their execution outcomes.
- `ChatMessage`: Individual conversation turns supporting text content, tool calls, and provider-specific `native_content`.
- `ChatRequest` & `ChatResponse`: Standardized input and output payloads for completion requests.
- `EmbeddingRequest` & `EmbeddingResponse`: Payloads for text vectorization.
- `ProviderCapabilities`: Describes whether a provider supports chat, streaming, tools, embeddings, vision, or model discovery.

Sources: `src/services/models/llm_models.py:1-176`

---

## BaseLLMProvider Abstract API
`BaseLLMProvider` defines the mandatory interface and shared infrastructure for all concrete LLM providers. Subclasses must implement asynchronous chat completion and streaming interfaces.

```
+---------------------------------------------------------------------------------+
|                       Natural Language Space                                    |
|   "Execute chat request with exponential backoff on HTTP 429 rate limit"        |
+---------------------------------------------------------------------------------+
                                       |
                                       v
+---------------------------------------------------------------------------------+
|                       Code Entity Space                                         |
|   - Class: BaseLLMProvider (src/services/llm_providers/base_provider.py)        |
|   - Methods: _with_rate_limit_retry(), _persist_oauth_api_key()                 |
+---------------------------------------------------------------------------------+
```

Sources: `src/services/llm_providers/base_provider.py:23-171`

### Core Initialization & Token Persistence
Upon initialization, `BaseLLMProvider` normalizes configuration dictionaries (`name`, `model`, `url`, `api_key`, `max_tokens`, `timeout`, `disable_tls`, and rate-limit parameters). It supplies `_persist_oauth_api_key(api_key)` to update OAuth credential blobs back to the settings database when tokens are refreshed.

Sources: `src/services/llm_providers/base_provider.py:29-104`

### Rate-Limit Retry Mechanism
`BaseLLMProvider` implements robust rate-limit handling via `_with_rate_limit_retry` and `_with_rate_limit_retry_stream`. 

```mermaid
sequenceDiagram
    participant Caller as "QueryController"
    participant Provider as "BaseLLMProvider"
    participant API as "LLMVendorAPI"

    Caller->>Provider: "_with_rate_limit_retry(operation_callable)"
    loop Up to rate_limit_max_retries
        Provider->>API: "Execute async request"
        alt RateLimitError (HTTP 429) caught
            Provider->>Provider: "Calculate random uniform delay (min/max)"
            Provider->>Provider: "asyncio.sleep(delay)"
        else Success / Other Exception
            API-->>Provider: "Return result or raise error"
        end
    end
    Provider-->>Caller: "Return ChatResponse or raise RateLimitError"
```

Sources: `src/services/llm_providers/base_provider.py:109-171`

---

## Exception Hierarchy
IDAssist defines a dedicated exception hierarchy for provider operations, allowing catch blocks to distinguish between rate limits, authentication failures, and network drops:

- `LLMProviderError`: Base exception for provider failures.
- `APIProviderError`: Raised when the remote API returns an error status.
- `AuthenticationError`: Raised when API keys or OAuth tokens are invalid/expired.
- `RateLimitError`: Raised when rate limits are exhausted after retries.
- `NetworkError`: Raised on connection timeouts or socket failures.

Sources: `src/services/llm_providers/base_provider.py:1-60`, `src/services/llm_providers/openai_oauth_provider.py:30-45`

---

## Factory Registration and Instantiation
`LLMProviderFactory` manages provider instantiation using the registry design pattern.

```mermaid
flowchart TD
    Config["Config Dict (provider_type, model, api_key)"] --> Factory["LLMProviderFactory.create_provider()"]
    Factory --> Extract["Extract provider_type string/enum"]
    Extract --> Lookup{"Lookup in _factories registry"}
    Lookup -- "Found" --> Create["factory.create_provider(config)"]
    Lookup -- "Not Found" --> Raise["Raise LLMProviderError"]
    Create --> Return["Return concrete BaseLLMProvider instance"]
```

Sources: `src/services/llm_providers/provider_factory.py:29-95`

### Default Factory Registration
During initialization (`_register_default_factories`), `LLMProviderFactory` dynamically attempts to import and register available provider factories, safely handling missing optional dependencies (such as `boto3` or platform-specific drivers):
- `ANTHROPIC_CLI`: `AnthropicClaudeCliProviderFactory`
- `ANTHROPIC_PLATFORM`: `AnthropicPlatformApiProviderFactory`
- `BEDROCK`: `BedrockProviderFactory`
- `LITELLM`: `LiteLLMProviderFactory`
- `OLLAMA`: `OllamaProviderFactory`
- `OPENAI_OAUTH`: `OpenAIOAuthProviderFactory`
- `OPENAI_PLATFORM`, `LMSTUDIO`, `XAI_PLATFORM`, `GEMINI_PLATFORM`: `OpenAIPlatformApiProviderFactory`
- `OPENWEBUI`: `OpenWebUIPlatformApiProviderFactory`
- `GEMINI_OAUTH`: `GeminiOAuthProviderFactory`

Sources: `src/services/llm_providers/provider_factory.py:96-187`

---

# Page: OpenAI-Compatible Providers

# OpenAI-Compatible Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/__init__.py](src/services/__init__.py)
- [src/services/llm_providers/anthropic_claude_cli_provider.py](src/services/llm_providers/anthropic_claude_cli_provider.py)
- [src/services/llm_providers/anthropic_platform_api_provider.py](src/services/llm_providers/anthropic_platform_api_provider.py)
- [src/services/llm_providers/litellm_provider.py](src/services/llm_providers/litellm_provider.py)
- [src/services/llm_providers/ollama_provider.py](src/services/llm_providers/ollama_provider.py)
- [src/services/llm_providers/openai_platform_api_provider.py](src/services/llm_providers/openai_platform_api_provider.py)
- [src/services/llm_providers/openwebui_platform_api_provider.py](src/services/llm_providers/openwebui_platform_api_provider.py)
- [tests/test_openwebui_provider.py](tests/test_openwebui_provider.py)

</details>



## Purpose and Scope
This page details the implementation of OpenAI-compatible LLM providers within IDAssist. It covers the core `OpenAIPlatformApiProvider` class and its specialized subclasses (`OpenWebUIPlatformApiProvider`, `LiteLLMProvider`, and `OllamaProvider`), explaining how messages are translated, streaming and reasoning capabilities are managed, and how various self-hosted or proxied backends integrate into the plugin's architecture.

---

## 1. Base Architecture: `OpenAIPlatformApiProvider`

The `OpenAIPlatformApiProvider` class serves as the foundation for interacting with OpenAI API endpoints and any backend adhering to the OpenAI Chat Completions specification [src/services/llm_providers/openai_platform_api_provider.py:34-40](). It wraps the official `openai.OpenAI` SDK client alongside `httpx.Client` for fine-grained network control [src/services/llm_providers/openai_platform_api_provider.py:54-68]().

### Configuration and Network Isolation
During initialization, the provider validates user configurations and configures connection parameters such as timeouts, base URLs, proxy bypassing, and TLS verification flags [src/services/llm_providers/openai_platform_api_provider.py:42-92]().

```
Title: "OpenAI-Compatible Provider Initialization and Network Flow"
graph TD
    Config["Config Dictionary"] --> Init["OpenAIPlatformApiProvider.__init__()"]
    Init --> Val["validate_config() & API key check"]
    Val --> URL["_get_client_base_url()"]
    URL --> HTTP["_create_http_client(timeout)"]
    HTTP --> Proxy["bypass_proxy (trust_env=False)"]
    HTTP --> TLS["disable_tls (verify=False)"]
    Proxy --> Client["openai.OpenAI Client Instance"]
    TLS --> Client
```

Sources: `src/services/llm_providers/openai_platform_api_provider.py:34-92`

---

## 2. Message Preparation and Tool Calling

Internal `ChatMessage` structures are translated into dictionaries conforming to the OpenAI Chat Completions API format via `_prepare_messages` [src/services/llm_providers/openai_platform_api_provider.py:103-140](). This includes:
* Role mapping (converting `MessageRole` enums to string identifiers) [src/services/llm_providers/openai_platform_api_provider.py:108-111]().
* Tool call formatting, ensuring arguments are serialized as valid JSON strings [src/services/llm_providers/openai_platform_api_provider.py:113-131]().
* Preserving tool response identifiers (`tool_call_id`) and names [src/services/llm_providers/openai_platform_api_provider.py:132-137]().

```
Title: "Natural Language Space to Code Entity Space: Message Translation"
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Chat Message with Tool Context"]
    end
    subgraph "Code Entity Space"
        UserMsg --> Prep["OpenAIPlatformApiProvider._prepare_messages()"]
        Prep --> Role["ChatMessage.role -> role string"]
        Prep --> Content["ChatMessage.content -> content string"]
        Prep --> Tools["ToolCall -> openai_msg['tool_calls']"]
        Tools --> Args["json.dumps(tc.arguments)"]
    end
```

Sources: `src/services/llm_providers/openai_platform_api_provider.py:103-140`

---

## 3. Reasoning Models Support

IDAssist includes specialized heuristics for reasoning models (`o1`, `o2`, `o3`, `o4`, and `gpt-5`) [src/services/llm_providers/openai_platform_api_provider.py:94-102](). 

When `_is_reasoning_model()` evaluates to `true`:
* Token limits are routed to `max_completion_tokens` instead of `max_tokens` [src/services/llm_providers/openai_platform_api_provider.py:163-164]().
* Incompatible parameters (such as `temperature`) are omitted [src/services/llm_providers/openai_platform_api_provider.py:165]().

Sources: `src/services/llm_providers/openai_platform_api_provider.py:94-102`, `src/services/llm_providers/openai_platform_api_provider.py:163-168`

---

## 4. Specialized Subclasses and Variations

### OpenWebUI Provider
`OpenWebUIPlatformApiProvider` adapts base OpenAI connectivity for OpenWebUI deployments, which typically host their OpenAI-compatible endpoints beneath an `/api` prefix [src/services/llm_providers/openwebui_platform_api_provider.py:15-28](). It dynamically normalizes custom root URLs and appends or verifies the API base path without duplicating route segments [src/services/llm_providers/openwebui_platform_api_provider.py:38-67]().

Sources: `src/services/llm_providers/openwebui_platform_api_provider.py:15-67`, `tests/test_openwebui_provider.py:19-126`

### LiteLLM and AWS Bedrock Provider
`LiteLLMProvider` extends `OpenAIPlatformApiProvider` to interface with proxies like LiteLLM [src/services/llm_providers/litellm_provider.py:28-38](). It handles model family detection (`_detect_model_family`), Bedrock prefix stripping/parsing (`_is_bedrock_model`), and adjusted retry delay intervals for proxy throughput constraints [src/services/llm_providers/litellm_provider.py:40-155]().

Sources: `src/services/llm_providers/litellm_provider.py:28-155`

### Ollama Provider
`OllamaProvider` connects directly to Ollama's native API endpoints rather than the standard OpenAI SDK client [src/services/llm_providers/ollama_provider.py:33-40](). It strips `/v1` suffixes from configured base URLs, manages top-level `think` parameters for reasoning-capable local models, and normalizes Ollama response payloads into IDAssist structures [src/services/llm_providers/ollama_provider.py:48-162]().

Sources: `src/services/llm_providers/ollama_provider.py:33-162`

---

# Page: AWS Bedrock Provider

# AWS Bedrock Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/llm_providers/bedrock_provider.py](src/services/llm_providers/bedrock_provider.py)
- [src/services/message_format_service.py](src/services/message_format_service.py)
- [tests/test_bedrock_factory.py](tests/test_bedrock_factory.py)
- [tests/test_bedrock_message_format.py](tests/test_bedrock_message_format.py)
- [tests/test_bedrock_migration.py](tests/test_bedrock_migration.py)
- [tests/test_bedrock_provider.py](tests/test_bedrock_provider.py)

</details>



The purpose of this page is to document the technical implementation of the AWS Bedrock Provider in IDAssist. This covers integration with the AWS Bedrock `Converse` and `ConverseStream` APIs, credential resolution through `boto3`, tool configuration translation, database migrations for AWS-specific fields, and unit testing strategies.

---

## 1. Credential Chain and Client Initialization

The Bedrock provider is implemented by the `BedrockProvider` class, which extends `BaseLLMProvider`. It delegates authentication to the `boto3` library, supporting explicit access keys, named profiles, or the standard AWS credential chain (environment variables, IAM roles, and shared credentials files).

During initialization, the provider parses configuration parameters including `aws_region`, `aws_profile`, `aws_access_key_id`, and `aws_secret_access_key`, and validates that access and secret keys are provided together or omitted entirely [src/services/llm_providers/bedrock_provider.py:38-67]().

### Credential Resolution Architecture

```mermaid
graph TD
    Config["config: Dict[str, Any]"] -->|passed to| Init["BedrockProvider.__init__"]
    Init -->|calls| Validate["BedrockProvider.validate_config"]
    Init -->|invokes| CreateClient["BedrockProvider._create_client"]
    CreateClient -->|checks aws_profile| Session["boto3.Session"]
    Session -->|builds client with region & keys| Client["bedrock-runtime client"]
```
Sources: `[src/services/llm_providers/bedrock_provider.py:31-97]()`

---

## 2. Converse API & Message Translation

IDAssist utilizes Bedrock's unified `Converse` and `ConverseStream` APIs to support a wide range of foundation models (such as Anthropic Claude and Amazon Nova) without managing model-specific request schemas.

The `_prepare_messages` static method translates internal `ChatMessage` objects into the Bedrock Converse format [src/services/llm_providers/bedrock_provider.py:99-150]():
- System messages are extracted and routed to the top-level `system` block.
- User and assistant messages are mapped to `converse_messages` with structured content blocks (`text`, `toolUse`, and `toolResult`).
- Tool execution results (`MessageRole.TOOL`) are normalized into user messages containing `toolResult` blocks.

Sources: `[src/services/llm_providers/bedrock_provider.py:99-150]()`, `[tests/test_bedrock_provider.py:153-177]()`

---

## 3. Tool Configuration and Schema Translation

When the LLM interacts with internal IDA tools or MCP (Model Context Protocol) tools, tool definitions must be translated from OpenAI-compatible schemas into Bedrock's expected `toolConfig` format.

The `_build_tool_config` method converts tool definitions by extracting function names, descriptions, and parameter schemas into Bedrock's `toolSpec` and `inputSchema` structures [src/services/llm_providers/bedrock_provider.py:168-183]().

Sources: `[src/services/llm_providers/bedrock_provider.py:168-183]()`

---

## 4. Database Schema Migration & Factory Registration

To persist Bedrock-specific configurations (`aws_region`, `aws_profile`, `aws_access_key_id`, `aws_secret_access_key`) in the SQLite settings database, a dedicated migration script is provided.

### Migration & Factory Architecture

```mermaid
graph TD
    Migration["migrate_add_aws_bedrock_config"] -->|alters schema| DB["settings.db (llm_providers)"]
    Factory["LLMProviderFactory"] -->|registers| BedrockFactory["BedrockProviderFactory"]
    BedrockFactory -->|creates instance| Prov["BedrockProvider"]
```
Sources: `[tests/test_bedrock_migration.py:12-148]()`, `[tests/test_bedrock_factory.py:10-64]()`, `[src/services/llm_providers/bedrock_provider.py:31-97]()`

The migration `migrate_add_aws_bedrock_config` is fully idempotent, checking for existing columns before adding them and ensuring backward compatibility with existing provider records [tests/test_bedrock_migration.py:65-81]().

Sources: `[tests/test_bedrock_migration.py:12-148]()`, `[tests/test_bedrock_factory.py:10-64]()`

---

## 5. Testing and Mocking Strategy

Unit tests for the Bedrock provider rely heavily on `unittest.mock` to simulate `boto3` client interactions without requiring live AWS credentials or network connectivity [tests/test_bedrock_provider.py:28-102]().

Key test suites validate:
- Non-streaming chat completions and token usage extraction (`TestBedrockProviderChat`) [tests/test_bedrock_provider.py:29-117]()
- Streaming responses via `ConverseStream` [tests/test_bedrock_provider.py:178-180]()
- System prompt handling and tool-result formatting [tests/test_bedrock_provider.py:128-177]()
- Factory registration and configuration parsing [tests/test_bedrock_factory.py:16-64]()
- Database schema migrations [tests/test_bedrock_migration.py:45-81]()

Sources: `[tests/test_bedrock_provider.py:1-180]`, `[tests/test_bedrock_factory.py:1-102]`, `[tests/test_bedrock_migration.py:1-150]()`

---

# Page: OAuth Subscription Providers

# OAuth Subscription Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/__init__.py](src/services/__init__.py)
- [src/services/llm_providers/__init__.py](src/services/llm_providers/__init__.py)
- [src/services/llm_providers/anthropic_claude_cli_provider.py](src/services/llm_providers/anthropic_claude_cli_provider.py)
- [src/services/llm_providers/anthropic_platform_api_provider.py](src/services/llm_providers/anthropic_platform_api_provider.py)
- [src/services/llm_providers/base_provider.py](src/services/llm_providers/base_provider.py)
- [src/services/llm_providers/gemini_oauth_provider.py](src/services/llm_providers/gemini_oauth_provider.py)
- [src/services/llm_providers/litellm_provider.py](src/services/llm_providers/litellm_provider.py)
- [src/services/llm_providers/oauth_gemini_utils.py](src/services/llm_providers/oauth_gemini_utils.py)
- [src/services/llm_providers/oauth_worker.py](src/services/llm_providers/oauth_worker.py)
- [src/services/llm_providers/ollama_provider.py](src/services/llm_providers/ollama_provider.py)
- [src/services/llm_providers/openai_oauth_provider.py](src/services/llm_providers/openai_oauth_provider.py)
- [src/services/migrations/add_oauth_credentials.py](src/services/migrations/add_oauth_credentials.py)
- [src/services/migrations/migrate_provider_type_names.py](src/services/migrations/migrate_provider_type_names.py)

</details>



## Purpose and Scope

This page documents the OAuth-based subscription provider subsystem within IDAssist. Unlike standard API key providers (e.g., direct OpenAI or Anthropic platform keys), OAuth subscription providers enable users to leverage their existing conversational or developer subscriptions—such as ChatGPT Plus/Pro via the OpenAI Codex Responses API, Google Gemini Code Assist via the Cloud Code proxy, and the Anthropic Claude CLI wrapper. 

This section covers the PKCE (Proof Key for Code Exchange) authentication lifecycle, background QThread workers (`OAuthWorkerBase`, `OpenAIOAuthWorker`), token persistence mechanisms, provider-specific request wrappers, and schema migrations (`oauth_credentials`, provider type naming conventions).

Sources: `src/services/llm_providers/openai_oauth_provider.py:1-45]`, `src/services/llm_providers/gemini_oauth_provider.py:1-46]`, `src/services/llm_providers/oauth_worker.py:1-63]`

---

## 1. Provider Architecture & Naming Conventions

IDAssist groups LLM providers using a rationalized naming convention following the `VENDOR_AUTHMETHOD` pattern (`openai_oauth`, `gemini_oauth`, `anthropic_cli`). This architecture distinguishes direct platform key usage from subscription-backed OAuth flows and local CLI wrappers.

- **`openai_oauth`**: Authenticates via ChatGPT Pro/Plus OAuth PKCE flow, communicating with the Codex Responses API (`https://chatgpt.com/backend-api/codex/responses`).
- **`gemini_oauth`**: Authenticates via Google OAuth, routing requests through the Code Assist proxy (`https://cloudcode-pa.googleapis.com`) using native Gemini `contents/parts` JSON structures.
- **`anthropic_cli`**: Wraps the local `claude` command-line executable, bypassing API auth entirely while supporting MCP server config mounting.

Sources: `src/services/migrations/migrate_provider_type_names.py:1-40]`, `src/services/llm_providers/openai_oauth_provider.py:4-15]`, `src/services/llm_providers/gemini_oauth_provider.py:4-18]`

---

## 2. PKCE Authentication Flow and Background Workers

To prevent blocking the Qt main thread during browser-based OAuth exchanges, IDAssist implements asynchronous authentication workers built on `QThread` and asyncio event loops.

### Worker Hierarchy & Lifecycle
`OAuthWorkerBase` (`[src/services/llm_providers/oauth_worker.py:33-111]()`) extends `QThread` to host an isolated event loop (`_run_async`). Concrete implementations like `OpenAIOAuthWorker` (`[src/services/llm_providers/oauth_worker.py:112-190]()`) manage callback servers, browser launches, authorization code exchanges, and signal emission (`authentication_complete`, `authentication_failed`, `status_update`).

```mermaid
graph TD
    UI["SettingsTabView / SettingsController"] -->|"Starts"| Worker["OpenAIOAuthWorker"]
    subgraph "Background Thread"
        Worker -->|"_run_async()"| Loop["asyncio.AbstractEventLoop"]
        Loop -->|"Spawns"| Server["OAuthCallbackServer"]
        Loop -->|"Calls"| Browser["webbrowser.open(authorize_url)"]
        Browser -->|"User Login"| Server
        Server -->|"Receives Auth Code"| Loop
        Loop -->|"exchange_code_for_tokens()"| TokenEndpoint["OAuth Provider Endpoint"]
    end
    TokenEndpoint -->|"Returns Tokens"| Worker
    Worker -->|"authentication_complete(dict)"| UI
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Background OAuth Worker execution flow bridging Qt UI threads and async callback servers.*

Sources: `src/services/llm_providers/oauth_worker.py:33-190]`

---

## 3. OpenAI Codex Provider & Responses API

The OpenAI Codex provider (`[src/services/llm_providers/openai_oauth_provider.py:1-112]()`) implements the protocol used by the official Codex CLI (`codex-cli-rs`). It communicates with `https://chatgpt.com/backend-api/codex/responses`.

### Critical Protocol Requirements
To ensure compatibility with the Codex backend, the provider enforces strict payload and header parameters:
- **`originator` header**: Must be explicitly set to `"codex_cli_rs"` (`[src/services/llm_providers/openai_oauth_provider.py:11]()`).
- **`OpenAI-Beta` header**: Must include `"responses=experimental"` (`[src/services/llm_providers/openai_oauth_provider.py:12]()`).
- **`chatgpt-account-id` header**: Must be lowercase (`[src/services/llm_providers/openai_oauth_provider.py:13]()`).
- **`CODEX_INSTRUCTIONS`**: Must match the official rust-v0.80.0 prompt verbatim; custom instructions are rejected by the backend (`[src/services/llm_providers/openai_oauth_provider.py:60-63]()`).
- **Streaming & Storage**: `stream` must be `true`, and `store` must be `false` (`[src/services/llm_providers/openai_oauth_provider.py:15-16]()`).

Sources: `src/services/llm_providers/openai_oauth_provider.py:1-112]`

---

## 4. Gemini Code Assist Provider & Utilities

The Gemini OAuth provider (`[src/services/llm_providers/gemini_oauth_provider.py:1-193]()`) routes requests through the Code Assist proxy (`cloudcode-pa.googleapis.com`). It uses the native Gemini API structure rather than the OpenAI-compatible translation layer.

```mermaid
graph TD
    Req["ChatRequest"] -->|"GeminiOAuthProvider._chat_completion_impl()"| Ensure["GeminiOAuthProvider._ensure_valid_token()"]
    Ensure -->|"Checks Expiry"| Expiry{"Is Expired?"}
    Expiry -->|Yes| Refresh["oauth_gemini_utils.refresh_access_token()"]
    Refresh -->|"Persists Token"| Persist["BaseLLMProvider._persist_oauth_api_key()"]
    Expiry -->|No| Headers["GeminiOAuthProvider._get_headers()"]
    Persist --> Headers
    Headers -->|"POST cloudcode-pa.googleapis.com/v1internal:streamGenerateContent?alt=sse"| Proxy["Code Assist Proxy"]
    Proxy -->|"SSE Stream"| Parse["Response Parser"]
    Parse -->|"ChatResponse"| UI["QueryController"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Gemini OAuth request lifecycle, token refresh validation, and proxy transmission.*

Sources: `src/services/llm_providers/gemini_oauth_provider.py:1-193]`, `src/services/llm_providers/base_provider.py:72-103]`

---

## 5. Token Persistence & Database Migrations

OAuth tokens require secure local persistence across sessions. IDAssist handles this via the `BaseLLMProvider._persist_oauth_api_key` method (`[src/services/llm_providers/base_provider.py:72-103]()`) and the `oauth_credentials` table migration (`[src/services/migrations/add_oauth_credentials.py:15-73]()`).

### Schema & Migration Details
- **`oauth_credentials` Table**: Stores `id`, `provider_name` (UNIQUE), `access_token`, `refresh_token`, `expires_at`, `created_at`, and `updated_at` (`[src/services/migrations/add_oauth_credentials.py:51-60]()`).
- **Provider Type Migration**: Converts legacy provider strings (`anthropic` -> `anthropic_platform`, `openai_codex` -> `openai_oauth`, etc.) via `migrate_provider_type_names` (`[src/services/migrations/migrate_provider_type_names.py:28-40]`).

Sources: `src/services/llm_providers/base_provider.py:72-103]`, `src/services/migrations/add_oauth_credentials.py:15-73]`, `src/services/migrations/migrate_provider_type_names.py:28-96]`

---

## 6. Anthropic CLI Provider

The Anthropic Claude Code CLI provider (`[src/services/llm_providers/anthropic_claude_cli_provider.py:30-65]()`) executes the local `claude` command-line utility to interact with Anthropic models without managing raw API keys.

### Key Implementation Aspects
- **CLI Discovery**: Automatically searches system paths and platform-specific default installation directories (npm global paths, Homebrew paths on macOS/Linux, and Scoop shims on Windows) (`[src/services/llm_providers/anthropic_claude_cli_provider.py:139-185]()`).
- **MCP Server Mounting**: Generates temporary JSON configuration files (`_get_mcp_config`) mapping active MCP SSE/HTTP servers so that the CLI subprocess can invoke tool servers during execution (`[src/services/llm_providers/anthropic_claude_cli_provider.py:66-128]()`).
- **Simulated Streaming**: Because subprocess CLI execution returns a consolidated output, the provider simulates token streaming by chunking the final response payload (`[src/services/llm_providers/anthropic_claude_cli_provider.py:37-39]()`).

Sources: `src/services/llm_providers/anthropic_claude_cli_provider.py:30-185]`

---

# Page: Tooling, Agents and Streaming

# Tooling, Agents and Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-plugin.json](ida-plugin.json)
- [src/services/internal_tools.py](src/services/internal_tools.py)
- [src/services/react/react_orchestrator.py](src/services/react/react_orchestrator.py)

</details>



## Purpose and Scope
This page provides a high-level architectural overview of IDAssist's execution engine: how Large Language Models invoke tools, how the autonomous ReAct (Reasoning and Acting) agent loop operates, how external Model Context Protocol (MCP) and internal IDA tools are orchestrated and gated by security risk tiers, and how responses are incrementally parsed and rendered via streaming markdown views.

As a parent page, this document summarizes the core components and links to detailed child pages for each sub-topic.

---

## Tooling, Agents, and Streaming Architecture

The following diagram bridges the natural language processing space to the underlying code entities that execute tool calls and render output:

```mermaid
graph TD
    sub0[""Natural Language Space""] --> sub1[""Code Entity Space""]
    
    sub1 --> A[""LLM Chat Request""]
    A --> B[""ReActOrchestrator""]
    B --> C[""TodoListManager & FindingsCache""]
    B --> D[""MCPToolOrchestrator""]
    B --> E[""execute_internal_tool""]
    
    D --> F[""mcp_client & ConnectionManager""]
    E --> G[""execute_on_main_thread (IDA API)""]
    
    A --> H[""StreamingMarkdownRenderer""]
    H --> I[""StreamingMarkdownBrowser""]
```
*Figure 1: High-level mapping of agent execution and streaming rendering.*

**Sources:** `[src/services/react/react_orchestrator.py:27-174]()`, `[src/services/internal_tools.py:50-199]()`, `[ida-plugin.json:22-33]()`

---

## 5.1 Internal IDA Tools
IDAssist defines a suite of built-in reverse engineering utilities (`INTERNAL_TOOL_DEFINITIONS`) that allow the LLM to inspect and modify the active binary database directly [src/services/internal_tools.py:50-155](). These tools cover decompilation (`decompile_function`), disassembly (`get_disassembly`), cross-reference lookups (`get_xrefs`), database navigation (`navigate_to`), renaming (`rename_function`, `rename_variable`), binary-wide function and string queries, and markdown document creation (`ga_add_document`) [src/services/internal_tools.py:52-154]().

Because IDA Pro APIs are strictly non-thread-safe outside the main UI thread, all internal tool dispatches (`execute_internal_tool`) are wrapped using `execute_on_main_thread()` [src/services/internal_tools.py:7-12](). 

For full technical specifications, dispatcher routing logic, and implementation details, see [Internal IDA Tools](#5.1).

**Sources:** `[src/services/internal_tools.py:1-199]()`

---

## 5.2 MCP Client and Tool Orchestration
To extend capabilities beyond internal IDA features, IDAssist integrates the Model Context Protocol (MCP) via `mcp_client` and `mcp_client_service`. The `MCPToolOrchestrator` manages connections to external MCP servers, handles lifecycle events, translates MCP tool definitions into OpenAI/Bedrock compatible function schemas, and executes tool calls asynchronously.

To maintain binary integrity and prevent unauthorized modifications, the tool orchestration layer includes a `ToolApprovalService` that enforces risk tiers on incoming tool calls, prompting the user for approval when destructive or sensitive operations are requested.

For connection management, exception handling, data models, and risk tier definitions, see [MCP Client and Tool Orchestration](#5.2).

**Sources:** `[ida-plugin.json:28-29]()`

---

## 5.3 ReAct Agent Loop
The autonomous investigation engine is driven by `ReActOrchestrator`, which coordinates a multi-step planning, investigation, reflection, and synthesis cycle [src/services/react/react_orchestrator.py:27-33](). When given a high-level objective, the agent initializes a task list via `TodoListManager`, tracks intermediate conclusions using `FindingsCache`, and executes iterative tool calls while maintaining strict context window limits via `ContextWindowManager` [src/services/react/react_orchestrator.py:55-73]().

```mermaid
graph TD
    Start[""User Objective""] --> Plan[""Plan Investigation""]
    Plan --> Appr[""Plan Approval UX""]
    Appr --> Loop[""Investigation Loop""]
    Loop --> Tool[""Execute Tool Call""]
    Tool --> Reflect[""Reflect & Update Todos""]
    Reflect --> Check{""All Complete?""}
    Check -- No --> Loop
    Check -- Yes --> Synth[""Synthesize Final Answer""]
```
*Figure 2: The ReAct agent execution loop.*

For detailed breakdowns of `react_prompts`, findings caching, thread control, and plan approval UX, see [ReAct Agent Loop](#5.3).

**Sources:** `[src/services/react/react_orchestrator.py:27-174]()`

---

## 5.4 Streaming and Transcript Rendering
To deliver a responsive user experience during long LLM text generation and tool execution phases, IDAssist utilizes `StreamingMarkdownRenderer` for incremental token parsing and styling. Responses are rendered inside `StreamingMarkdownBrowser` views embedded within the UI tabs.

Additionally, session transcripts are managed via `transcript_service` and `transcript_renderer` to capture conversation turns, tool interactions, and allow Reinforcement Learning from Human Feedback (RLHF) annotations.

For incremental parsing algorithms, transcript data models, and RLHF feedback workflows, see [Streaming and Transcript Rendering](#5.4).

**Sources:** `[ida-plugin.json:26-26]()`

---

# Page: Internal IDA Tools

# Internal IDA Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-plugin.json](ida-plugin.json)
- [src/services/binary_context_service.py](src/services/binary_context_service.py)
- [src/services/function_summary_service.py](src/services/function_summary_service.py)
- [src/services/internal_tools.py](src/services/internal_tools.py)

</details>



## Purpose and Scope

This page documents the internal IDA Pro tool integration subsystem within IDAssist, located in `src/services/internal_tools.py` [src/services/internal_tools.py:1-466](). IDAssist provides a set of native reverse engineering tools that can be invoked directly by Large Language Models (LLMs) via function/tool-calling schemas, or triggered through the Actions tab and ReAct agent loops. Because IDA Pro APIs are strictly single-threaded, all operations interacting with the database or UI must be dispatched onto the main thread using `execute_on_main_thread` [src/ida_compat:]().

Sources: [src/services/internal_tools.py:1-8](), [src/ida_compat:]()

---

## 1. Tool Definitions and Schema (`INTERNAL_TOOL_DEFINITIONS`)

IDAssist exposes a static list of tool dictionaries known as `INTERNAL_TOOL_DEFINITIONS` [src/services/internal_tools.py:50-155](). Each definition includes a unique tool `name`, a human-readable `description`, and a JSON schema defining expected input parameters.

The available built-in tools include:
- `decompile_function`: Retrieves Hex-Rays pseudocode for a given function address [src/services/internal_tools.py:52-61]().
- `get_disassembly`: Retrieves raw disassembly listing for a function [src/services/internal_tools.py:63-72]().
- `get_xrefs`: Queries cross-references (to, from, or both) for a specified address [src/services/internal_tools.py:73-84]().
- `navigate_to`: Repositions the IDA active cursor to a target memory address [src/services/internal_tools.py:85-95]().
- `rename_function`: Renames a function in the IDA database [src/services/internal_tools.py:96-107]().
- `rename_variable`: Renames local variables within a decompiled function [src/services/internal_tools.py:108-120]().
- `get_function_list`: Scans and lists functions in the binary with optional filters and limits [src/services/internal_tools.py:121-131]().
- `get_strings`: Extracts string references from data segments [src/services/internal_tools.py:132-142]().
- `ga_add_document`: Creates a standalone analysis report or chat document containing custom markdown content [src/services/internal_tools.py:143-154]().

The utility function `get_internal_tools_for_llm(exclude_names)` converts these raw definitions into OpenAI/Bedrock-compatible tool-calling declarations while allowing callers to filter out tools shadowed by external Model Context Protocol (MCP) servers [src/services/internal_tools.py:158-178]().

Sources: [src/services/internal_tools.py:50-178]()

---

## 2. Execution Dispatcher and Main-Thread Safety

When an LLM or UI controller triggers a tool invocation, the request flows through `execute_internal_tool(name, arguments)` [src/services/internal_tools.py:181-199](). 

### Diagram: Tool Dispatcher Routing

```mermaid
graph TD
    A["LLM / Agent Loop"] -->|Call Tool: name, arguments| B["execute_internal_tool(name, arguments)"]
    B -->|Lookup Handler| C{"Handler Map"}
    C -->|decompile_function| D["_decompile_function()"]
    C -->|get_xrefs| E["_get_xrefs()"]
    C -->|rename_function| F["_rename_function()"]
    C -->|ga_add_document| G["_ga_add_document()"]
    C -->|Unknown| H["Return Error String"]
    D -->|IDA API Request| I["execute_on_main_thread()"]
    E -->|IDA API Request| I
    F -->|IDA API Request| I
    I -->|Safe IDA Core Access| J["IDA Pro Database / UI"]
```
Sources: [src/services/internal_tools.py:181-199](), [src/ida_compat:]()

Because background worker threads (such as streaming LLM completion workers or analysis loops) cannot directly call IDA Pro database functions without risking crashes or database corruption, `execute_internal_tool` delegates execution to handlers wrapped with `execute_on_main_thread` [src/services/internal_tools.py:7-12]().

Sources: [src/services/internal_tools.py:1-12](), [src/services/internal_tools.py:181-199]()

---

## 3. Key Tool Handlers

### Decompilation and Context Services
Decompilation requests are processed by `_decompile_function`, which coordinates with Hex-Rays (`ida_hexrays`) via `BinaryContextService` [src/services/binary_context_service.py:18-33]() and `FunctionSummaryService` [src/services/function_summary_service.py:17-40]() to obtain pseudocode at specified view levels (`ViewLevel.PSEUDO_C` or `ViewLevel.ASM`) [src/services/binary_context_service.py:36-40]().

### Cross-References and Navigation
The `get_xrefs` and `navigate_to` handlers query `idautils` and `ida_kernwin` APIs. `navigate_to` adjusts the IDA UI screen cursor to facilitate user inspection when an LLM identifies a vulnerability or anomaly.

### Renaming APIs
`rename_function` and `rename_variable` modify symbol and local variable tables within IDA. These tools empower agents to automatically propagate symbolic names discovered during analysis back into the IDB database.

### Document Chat Creation (`ga_add_document`)
The `ga_add_document` tool allows the LLM to generate independent markdown reports or summaries [src/services/internal_tools.py:143-154](). It integrates via a registered callback handler (`set_document_chat_handler`) [src/services/internal_tools.py:40-48]() which instantiates a new document chat session inside IDAssist's persistence and UI layers.

### Diagram: Context and Tool Execution Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        L["LLM Tool Call Event"]
        T["Tool Name & Arguments"]
    end
    
    subgraph "Code Entity Space"
        E["execute_internal_tool()"]
        M["execute_on_main_thread()"]
        BC["BinaryContextService"]
        FS["FunctionSummaryService"]
        IDB["IDA Pro IDB & Hex-Rays Decompiler"]
    end

    L --> T
    T --> E
    E --> M
    M --> BC
    M --> FS
    BC --> IDB
    FS --> IDB
```
Sources: [src/services/internal_tools.py:40-199](), [src/services/binary_context_service.py:18-118](), [src/services/function_summary_service.py:17-68]()

Sources: [src/services/internal_tools.py:40-199](), [src/services/binary_context_service.py:18-118](), [src/services/function_summary_service.py:17-68]()

---

# Page: MCP Client and Tool Orchestration

# MCP Client and Tool Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/workflows/query-workflow.md](docs/workflows/query-workflow.md)
- [src/services/actions_service.py](src/services/actions_service.py)
- [src/services/mcp_client.py](src/services/mcp_client.py)
- [src/services/mcp_client_service.py](src/services/mcp_client_service.py)
- [src/services/mcp_connection_manager.py](src/services/mcp_connection_manager.py)
- [src/services/mcp_tool_orchestrator.py](src/services/mcp_tool_orchestrator.py)
- [src/services/migrations/add_mcp_stdio_fields.py](src/services/migrations/add_mcp_stdio_fields.py)
- [src/services/models/mcp_models.py](src/services/models/mcp_models.py)
- [src/services/models/transcript_models.py](src/services/models/transcript_models.py)
- [src/services/tool_approval_service.py](src/services/tool_approval_service.py)
- [src/views/settings_tab_view.py](src/views/settings_tab_view.py)

</details>



## Purpose and Scope

This section details the Model Context Protocol (MCP) client subsystem and tool orchestration framework within IDAssist. The MCP architecture allows IDAssist to connect to external and internal context providers via multiple transport mechanisms (SSE, Streamable HTTP, and Stdio), discover remote tools and resources, and seamlessly integrate them into LLM conversations alongside internal IDA and GraphRAG tools. Additionally, this page covers the runtime tool approval gating mechanism and risk tier classification that safeguards binary integrity during autonomous tool execution.

Sources: [src/services/mcp_client_service.py:1-82](), [src/services/mcp_connection_manager.py:1-47](), [src/services/mcp_tool_orchestrator.py:1-36](), [src/services/tool_approval_service.py:1-43]()

---

## 1. Data Models and Configuration

The MCP subsystem relies on structured dataclasses and enums defined in `src/services/models/mcp_models.py` to manage server configurations, tool definitions, resources, and connection states.

### Key Data Structures

- **`MCPTransportType`**: An enumeration of supported communication protocols: `sse`, `streamablehttp`, and `stdio` [src/services/models/mcp_models.py:21-26]().
- **`MCPServerConfig`**: Represents an individual MCP server definition containing name, transport type, enabled state, timeout, and transport-specific parameters (`url`, `headers`, `command`, `args`, `env`, `cwd`) [src/services/models/mcp_models.py:29-45](). Post-initialization validation ensures required parameters are present [src/services/models/mcp_models.py:46-54]().
- **`MCPConfig`**: A container holding a list of `MCPServerConfig` instances, providing helper methods like `get_enabled_servers()` and `get_server_by_name()` [src/services/models/mcp_models.py:88-102]().
- **`MCPTool`**: Wraps remote MCP tool metadata (`name`, `description`, `schema`, `server_name`) and provides `to_llm_format()` to serialize tools into OpenAI function-calling structures [src/services/models/mcp_models.py:105-130]().
- **`MCPResource`**: Represents addressable resources provided by an MCP server (`uri`, `name`, `description`, `mime_type`, `server_name`) [src/services/models/mcp_models.py:146-165]().
- **`MCPConnectionInfo`**: Tracks active connection status, hosted tools, and resources for a specific server [src/services/models/mcp_models.py:169-191]().
- **`MCPTestResult`**: Aggregates health check outcomes, tool counts, and resource lists for UI validation [src/services/models/mcp_models.py:194-228]().

Sources: [src/services/models/mcp_models.py:1-228]()

---

## 2. Core MCP Client and Connection Management

The connection architecture spans three distinct abstraction layers: `MCPConnection` for raw protocol transport, `MCPClientService` for lifecycle and configuration persistence, and `MCPConnectionManager` for caching and integration with the Query Controller.

### Transport Implementation (`MCPConnection`)
`MCPConnection` (`src/services/mcp_client.py`) establishes sessions using the official MCP Python SDK (`mcp.client.session.ClientSession`) [src/services/mcp_client.py:25-78]().
- **SSE Transport**: Connects via `sse_client` using a specified URL and timeout [src/services/mcp_client.py:161-182]().
- **Streamable HTTP Transport**: Connects via `streamablehttp_client` [src/services/mcp_client.py:183-210]().
- **Stdio Transport**: Spawns local subprocesses via `stdio_client` and `StdioServerParameters`, managing safe environment routing and fallback error logging (`_get_stdio_errlog`) [src/services/mcp_client.py:147-160]().

### Service Orchestration (`MCPClientService`)
Implemented as a thread-safe singleton (`_instance`, `_lock`), `MCPClientService` (`src/services/mcp_client_service.py`) coordinates configuration loading from `SettingsService`, persistent saves, and active server connections [src/services/mcp_client_service.py:45-82](). It normalizes transport strings from the SQLite settings database (`streamablehttp`, `sse`, `stdio`) and manages background initialization [src/services/mcp_client_service.py:87-154]().

### Lazy Initialization and Caching (`MCPConnectionManager`)
`MCPConnectionManager` (`src/services/mcp_connection_manager.py`) coordinates tool retrieval for LLM context injection [src/services/mcp_connection_manager.py:38-55](). It implements lazy initialization—connections are only opened when requested—and enforces rate limits on reconnection retries (`_connection_retry_delay = 5.0`) [src/services/mcp_connection_manager.py:119-172]().

```mermaid
title "MCP Connection and Tool Resolution Flow"
graph TD
    A["QueryController"] --> B["MCPConnectionManager.get_available_tools_for_llm"]
    B --> C{{"Cache Fresh?"}}
    C -- "Yes" --> D["Return Cached Tools"]
    C -- "No" --> E["MCPConnectionManager.ensure_connections"]
    E --> F["MCPClientService.load_configuration"]
    F --> G["MCPConnection.connect"]
    G --> H["MCPClientService.get_available_tools"]
    H --> I["MCPConnectionManager._convert_tools_for_llm"]
    I --> J["Merge External, Internal & GraphRAG Tools"]
    J --> K["Update Cache & Return Tools"]

    classDef default fill:#f5f5f5,stroke:#333,stroke-width:1px;
```
Sources: [src/services/mcp_client.py:63-106](), [src/services/mcp_client_service.py:45-139](), [src/services/mcp_connection_manager.py:38-118]()

---

## 3. Tool Orchestration

`MCPToolOrchestrator` (`src/services/mcp_tool_orchestrator.py`) manages the dispatch and execution of tool calls returned by the LLM [src/services/mcp_tool_orchestrator.py:26-36]().

### Tool Routing and Merging
When compiling tools for the LLM, `MCPConnectionManager` merges three distinct tool sources:
1. **External MCP Tools**: Provided by connected external servers (`MCPClientService.get_available_tools()`) [src/services/mcp_connection_manager.py:86-95]().
2. **Internal IDA Tools**: Core disassembly and analysis primitives (`INTERNAL_TOOL_DEFINITIONS`) such as `decompile_function`, `get_disassembly`, `get_xrefs`, `navigate_to`, `rename_function`, `rename_variable`, and `get_strings` [src/services/mcp_tool_orchestrator.py:22]().
3. **GraphRAG Tools**: Semantic graph queries (`GRAPHRAG_TOOL_NAMES`) [src/services/mcp_tool_orchestrator.py:23]().

External tool definitions take precedence if name collisions occur with internal tools [src/services/mcp_connection_manager.py:70-74]().

### Concurrent Tool Execution
`MCPToolOrchestrator.execute_tool_calls()` processes batches of `ToolCall` objects concurrently using a `ThreadPoolExecutor` (`_max_concurrent_tools = 3`) [src/services/mcp_tool_orchestrator.py:145-177](). Each tool call execution is guarded by timeout thresholds (`_tool_timeout = 30.0`) and error-catching wrappers that return formatted `ToolResult` structures [src/services/mcp_tool_orchestrator.py:45-47, 161-177]().

Sources: [src/services/mcp_tool_orchestrator.py:1-177](), [src/services/mcp_connection_manager.py:66-118]()

---

## 4. Tool Approval Service and Risk Tiers

To prevent unintended modifications to binaries or sensitive external communications during autonomous agent execution, `ToolApprovalService` (`src/services/tool_approval_service.py`) evaluates tool calls against strict risk tiers and requires user authorization when necessary [src/services/tool_approval_service.py:38-51]().

### Risk Tier Classifications
The `ToolRiskTier` class defines four security levels:
- **`READ_ONLY`**: Non-destructive operations (e.g., querying disassembly, reading decompiled code, searching graphs). Bypasses interactive approval gating [src/services/tool_approval_service.py:25-29, 72-74]().
- **`MUTATING`**: Database-modifying actions (e.g., renaming functions or variables, retyping, patching, adding comments) [src/services/tool_approval_service.py:64]().
- **`EXTERNAL`**: Network or synchronization operations (e.g., pushing to remote SymGraph instances, HTTP calls) [src/services/tool_approval_service.py:62-63]().
- **`UNKNOWN`**: Unclassified tools defaulting to strict approval requirements [src/services/tool_approval_service.py:29, 61, 66]().

### Approval Flow and Session Grants
When the LLM requests a non-read-only tool, `ToolApprovalService.request_approval()` checks for existing session-wide permissions (`BNChatApprovalGrants`) [src/services/tool_approval_service.py:68-80, 142-155](). If no session grant exists, an `ApprovalRequest` is created, logged to the transcript service, and queued for UI resolution [src/services/tool_approval_service.py:81-102]().

```mermaid
title "Tool Approval and Risk Gating Lifecycle"
graph TD
    A["ToolCall Requested"] --> B["ToolApprovalService.classify"]
    B --> C{{"Risk Tier?"}}
    C -- "READ_ONLY" --> D["Execute Tool Immediately"]
    C -- "MUTATING / EXTERNAL / UNKNOWN" --> E{{"Has Session Grant?"}}
    E -- "Yes" --> F["Log Decision (ALLOW_SESSION) & Execute"]
    E -- "No" --> G["Create ApprovalRequest & Queue"]
    G --> H["TranscriptService.append_approval_requested"]
    H --> I["Wait for User Resolution (allow_once / allow_session / deny)"]
    I --> J{{"Decision Outcome"}}
    J -- "Deny" --> K["Return Failure Result"]
    J -- "Allow Once" --> L["Execute Tool Call"]
    J -- "Allow Session" --> M["Save Grant in BNChatApprovalGrants & Execute"]

    classDef default fill:#f5f5f5,stroke:#333,stroke-width:1px;
```
Sources: [src/services/tool_approval_service.py:25-156](), [src/services/models/transcript_models.py:69-79]()

---

# Page: ReAct Agent Loop

# ReAct Agent Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/react_thread.py](src/controllers/react_thread.py)
- [src/services/react/findings_cache.py](src/services/react/findings_cache.py)
- [src/services/react/react_orchestrator.py](src/services/react/react_orchestrator.py)
- [src/services/react/todo_list_manager.py](src/services/react/todo_list_manager.py)
- [src/views/streaming_markdown_browser.py](src/views/streaming_markdown_browser.py)

</details>



The ReAct Agent Loop is the core mechanism for IDAssist's autonomous analysis capabilities. It orchestrates the interaction between the Large Language Model (LLM) and various internal tools to achieve a user-defined objective. This page details the `react_orchestrator`, `react_prompts`, `findings_cache`, `todo_list_manager`, `react_thread` controller, and the plan approval user experience.

## ReAct Orchestrator

The `ReActOrchestrator` class [src/services/react/react_orchestrator.py:27-33]() is responsible for managing the entire ReAct (Reasoning and Acting) agent execution. It coordinates the planning, investigation iterations, reflection, and synthesis phases.

### Initialization and State Management

The orchestrator is initialized with an LLM provider, an MCP tool orchestrator, a list of available MCP tools, and a `ReActConfig` [src/services/react/react_orchestrator.py:36-48](). It maintains several state management components:
- `todo_manager`: An instance of `TodoListManager` [src/services/react/react_orchestrator.py:55]() to track investigation steps.
- `findings`: An instance of `FindingsCache` [src/services/react/react_orchestrator.py:56]() to accumulate discoveries.
- `conversation_history`: A list of `ChatMessage` objects [src/services/react/react_orchestrator.py:64]() to maintain context across iterations.
- `context_manager`: A `ContextWindowManager` [src/services/react/react_orchestrator.py:72]() to prevent context overflow by managing the conversation history.

### Analysis Flow

The `analyze` method [src/services/react/react_orchestrator.py:119-130]() initiates the ReAct loop. It begins by clearing previous state and initializing the conversation history with a system prompt [src/services/react/react_orchestrator.py:136-143]().

The analysis proceeds in two main phases:

1.  **Planning Phase**: The orchestrator first generates a plan to address the user's objective. If an `approved_plan` is provided (e.g., from user interaction), it skips LLM-based planning and initializes the `todo_manager` directly [src/services/react/react_orchestrator.py:148-154](). Otherwise, it calls `_run_planning` to generate a plan using the LLM.
2.  **Investigation Loop**: This is an iterative process where the agent executes tasks from the `todo_manager`. The loop continues until all tasks are complete, the maximum number of iterations is reached, or the process is cancelled [src/services/react/react_orchestrator.py:163-174]().

Within each iteration of the investigation loop, the orchestrator performs the following steps:
-   **Select Next Action**: The LLM is prompted to decide the next action (tool use, reflection, or final answer) based on the current objective, findings, and todo list.
-   **Execute Action**:
    -   **Tool Use**: If the LLM decides to use a tool, the `mcp_orchestrator` is invoked to execute the tool. The tool's output is then processed and added to the conversation history.
    -   **Reflection**: The LLM reflects on the current state, updates the todo list, or refines its understanding.
    -   **Final Answer**: If the LLM determines the objective is met, it provides a final answer.
-   **Update State**: The `findings` cache and `todo_manager` are updated based on the action's outcome.
-   **Context Management**: The `ContextWindowManager` ensures the conversation history remains within the LLM's context window.

### Callbacks

The `ReActOrchestrator` provides several callbacks [src/services/react/react_orchestrator.py:75-83]() to allow external components (like the UI) to receive progress updates, including:
-   `on_progress`: For general status messages.
-   `on_todos_updated`: When the todo list changes.
-   `on_finding`: When a new finding is discovered.
-   `on_iteration_start`/`on_iteration_complete`: For tracking iteration progress.
-   `on_content`: For streaming LLM output.
-   `on_tool_event`: For structured tool lifecycle events.

```mermaid
graph TD
    A[User Objective] --> B{ReActOrchestrator.analyze()};
    B --> C{Initialize State};
    C --> D{System Prompt};
    D --> E{Planning Phase};
    E -- Approved Plan Exists --> F[Initialize TodoListManager from Approved Plan];
    E -- No Approved Plan --> G[LLM Generates Plan];
    G --> F;
    F --> H{Investigation Loop};
    H -- Not Cancelled AND (Todos Pending OR Max Iterations Not Reached) --> I{LLM: Select Next Action};
    I -- Action: Tool Use --> J[MCPToolOrchestrator.execute_tool()];
    J --> K[Process Tool Output];
    K --> L[FindingsCache.add_finding()];
    K --> M[Conversation History Update];
    I -- Action: Reflection --> N[LLM Reflects, Updates TodoList];
    N --> M;
    I -- Action: Final Answer --> O[LLM Provides Final Answer];
    M --> P{ContextWindowManager.manage_context()};
    P --> H;
    H -- All Todos Complete OR Max Iterations Reached OR Cancelled --> Q{Synthesis Phase};
    Q --> R[LLM Generates Final Report];
    R --> S[ReActResult];
    S --> T[Return Result];

    subgraph Callbacks
        J -- on_tool_event --> U[UI Update];
        K -- on_finding --> U;
        F -- on_todos_updated --> U;
        H -- on_iteration_start/complete --> U;
        I -- on_content --> U;
        B -- on_progress --> U;
    end
```
**Diagram: ReAct Orchestrator Flow**
Sources: [src/services/react/react_orchestrator.py:27-174]()

## ReAct Prompts

The `ReActPrompts` class [src/services/react/react_prompts.py]() (not fully provided, but referenced) is responsible for generating the various prompts used by the LLM throughout the ReAct loop. These prompts guide the LLM in planning, selecting tools, reflecting, and synthesizing information. They typically include:
-   **System Prompt**: Sets the overall persona and instructions for the agent.
-   **Planning Prompt**: Guides the LLM to break down the objective into actionable steps.
-   **Investigation Prompt**: Provides the current state (objective, findings, todo list, conversation history) and asks the LLM to decide the next action.
-   **Reflection Prompt**: Asks the LLM to review progress and adjust the plan.
-   **Synthesis Prompt**: Guides the LLM to compile all findings into a final answer.

The prompts are crucial for steering the LLM's behavior and ensuring it effectively utilizes the available tools and information.

Sources: [src/services/react/react_orchestrator.py:142]()

## Findings Cache

The `FindingsCache` class [src/services/react/findings_cache.py:18]() accumulates and manages discoveries made during the investigation. Its primary roles are:
-   **Storing Findings**: It stores `Finding` objects, each containing a `fact`, `evidence`, `tool_used`, `relevance`, `iteration`, and `timestamp` [src/services/react/findings_cache.py:43-50]().
-   **Extracting from Tool Output**: The `extract_from_tool_output` method [src/services/react/findings_cache.py:59-94]() uses heuristics and keyword matching to automatically identify potential facts from raw tool outputs and assign a relevance score.
-   **Relevance Scoring**: Findings are scored based on keywords, with `HIGH_RELEVANCE_KEYWORDS` and `MEDIUM_RELEVANCE_KEYWORDS` [src/services/react/findings_cache.py:22-34]() influencing the score [src/services/react/findings_cache.py:97-106]().
-   **Formatting for Prompts**: The `format_for_prompt` method [src/services/react/findings_cache.py:108-131]() prepares a concise summary of the most relevant findings for injection into LLM prompts, helping the LLM stay focused.
-   **Detailed Formatting for Synthesis**: The `format_detailed` method [src/services/react/findings_cache.py:133-149]() provides a more comprehensive view of findings and iteration summaries for the final report generation.
-   **Iteration Summaries**: It also stores LLM-generated summaries for each investigation iteration [src/services/react/findings_cache.py:38]().

```mermaid
graph TD
    A[Tool Output (string)] --> B{FindingsCache.extract_from_tool_output()};
    B --> C{Split into lines};
    C --> D{Filter short/metadata lines};
    D --> E{Calculate Relevance Score};
    E -- High Relevance --> F[Add Finding (fact, evidence, tool, relevance, iteration, timestamp)];
    E -- Medium Relevance --> F;
    E -- Low Relevance --> G[Discard];
    F --> H[Findings List];
    H --> I{FindingsCache.format_for_prompt()};
    I --> J[Concise Findings for LLM Prompt];
    H --> K{FindingsCache.format_detailed()};
    K --> L[Detailed Findings for Final Synthesis];
    M[LLM Iteration Summary] --> N[FindingsCache.add_iteration_summary()];
    N --> O[Iteration Summaries List];
    O --> K;
```
**Diagram: Findings Cache Data Flow**
Sources: [src/services/react/findings_cache.py:18-149]()

## Todo List Manager

The `TodoListManager` class [src/services/react/todo_list_manager.py:19]() is responsible for managing the investigation steps or "todos" for the ReAct agent.

### Key Functionality

-   **Initialization from LLM Response**: The `initialize_from_llm_response` method [src/services/react/todo_list_manager.py:24-65]() parses the LLM's planning output to extract individual todo items. It supports various markdown formats (checkboxes, numbered lists, bullet points).
-   **Tracking Progress**: It tracks the status of each `Todo` item (PENDING, IN_PROGRESS, COMPLETE) [src/services/react/todo_list_manager.py:67-95]().
-   **Retrieving Todos**: Methods like `get_next_pending` [src/services/react/todo_list_manager.py:67-71]() and `get_current_in_progress` [src/services/react/todo_list_manager.py:73-77]() allow the orchestrator to query the state of the todo list.
-   **Updating Todos**: `mark_current_in_progress` [src/services/react/todo_list_manager.py:81-86]() and `mark_current_complete` [src/services/react/todo_list_manager.py:88-95]() update the status of tasks.
-   **Tool Usage Tracking**: `add_tool_used` [src/services/react/todo_list_manager.py:97-100]() associates tools with the currently in-progress task.
-   **Progress Summary**: `get_progress_summary` [src/services/react/todo_list_manager.py:122-124]() provides a compact string indicating completion status.
-   **Formatting for Prompts**: The `format_for_prompt` method [src/services/react/todo_list_manager.py:148-170]() generates a markdown-formatted representation of the todo list, including status markers, for inclusion in LLM prompts.
-   **Transcript Snapshot**: `to_transcript_snapshot` [src/services/react/todo_list_manager.py:126-146]() creates a structured dictionary suitable for UI display or logging.

```mermaid
graph TD
    A[LLM Plan Response (string)] --> B{TodoListManager.initialize_from_llm_response()};
    B --> C{Parse Markdown/Numbered List};
    C --> D[List of Todo Objects];
    D -- get_next_pending() --> E{Next PENDING Todo};
    D -- mark_current_in_progress() --> F{Todo Status: IN_PROGRESS};
    D -- mark_current_complete() --> G{Todo Status: COMPLETE};
    D -- add_tool_used() --> H{Associate Tool with IN_PROGRESS Todo};
    D --> I{TodoListManager.format_for_prompt()};
    I --> J[Formatted Todo List for LLM Prompt];
    D --> K{TodoListManager.to_transcript_snapshot()};
    K --> L[Structured Todo Data for UI];
```
**Diagram: Todo List Manager Data Flow**
Sources: [src/services/react/todo_list_manager.py:19-170]()

## ReAct Thread Controller

The `ReActOrchestratorThread` class [src/controllers/react_thread.py:20]() acts as a Qt `QThread` wrapper for the `ReActOrchestrator`. This is crucial for running the potentially long-running ReAct analysis in a background thread, preventing the IDA Pro UI from freezing.

### Threading and Signals

-   **Background Execution**: The `run` method [src/controllers/react_thread.py:81-98]() sets up an `asyncio` event loop and executes the `_run_analysis` coroutine, which in turn calls the `ReActOrchestrator.analyze` method.
-   **Qt Signals**: It defines numerous `Signal` objects [src/controllers/react_thread.py:29-38]() to communicate progress and results back to the main UI thread. These signals include `planning_complete`, `iteration_started`, `todos_updated`, `finding_discovered`, `progress_update`, `content_chunk`, `tool_event`, `analysis_complete`, and `analysis_error`.
-   **Callbacks to Signals**: The `ReActOrchestrator`'s callbacks (e.g., `on_progress`, `on_todos_updated`) are connected to internal methods of `ReActOrchestratorThread` (e.g., `_on_progress`, `_on_todos_updated`) [src/controllers/react_thread.py:117-123](). These methods then emit the corresponding Qt signals, ensuring thread-safe updates to the UI.
-   **Cancellation**: The `cancel` method [src/controllers/react_thread.py:74-78]() allows the UI to request cancellation of the ongoing analysis, which is propagated to the `ReActOrchestrator`.

```mermaid
graph TD
    A[QueryController] --> B[ReActOrchestratorThread.start()];
    B -- QThread.run() --> C[asyncio event loop];
    C --> D[ReActOrchestrator.analyze()];

    subgraph ReActOrchestrator
        D -- on_progress --> E[ReActOrchestratorThread._on_progress()];
        D -- on_todos_updated --> F[ReActOrchestratorThread._on_todos_updated()];
        D -- on_finding --> G[ReActOrchestratorThread._on_finding()];
        D -- on_iteration_start --> H[ReActOrchestratorThread._on_iteration_start()];
        D -- on_iteration_complete --> I[ReActOrchestratorThread._on_iteration_complete()];
        D -- on_content --> J[ReActOrchestratorThread._on_content()];
        D -- on_tool_event --> K[ReActOrchestratorThread._on_tool_event()];
    end

    E --> L[progress_update.emit(str, int)];
    F --> M[todos_updated.emit(object)];
    G --> N[finding_discovered.emit(object)];
    H --> O[iteration_started.emit(int, str)];
    I --> P[iteration_complete.emit(int, str)];
    J --> Q[content_chunk.emit(str)];
    K --> R[tool_event.emit(object)];

    D -- Analysis Complete --> S[ReActOrchestratorThread.analysis_complete.emit(ReActResult)];
    D -- Analysis Error --> T[ReActOrchestratorThread.analysis_error.emit(str)];

    L --> U[QueryTabView (UI)];
    M --> U;
    N --> U;
    O --> U;
    P --> U;
    Q --> U;
    R --> U;
    S --> U;
    T --> U;

    U -- User Cancel --> B[ReActOrchestratorThread.cancel()];
```
**Diagram: ReAct Thread and UI Communication**
Sources: [src/controllers/react_thread.py:20-166]()

## Plan Approval UX

The plan approval UX is a critical part of the ReAct agent loop, allowing the user to review and approve the LLM's initial investigation plan before tools are executed. This provides a safety mechanism and allows the user to guide the agent's direction.

When the `ReActOrchestrator` completes its planning phase, it emits a signal (via `ReActOrchestratorThread.planning_complete`) containing the proposed plan. The `QueryController` (not provided in this context, but implied by the architecture) receives this signal and presents the plan to the user in the `QueryTabView`.

The `StreamingMarkdownBrowser` [src/views/streaming_markdown_browser.py:68]() is used to display the LLM's output, including the proposed plan. This browser supports incremental rendering and markdown formatting, making the plan readable.

The user then has the option to:
-   **Approve the Plan**: If approved, the `ReActOrchestrator.analyze` method is called again, but this time with the `approved_plan` argument populated [src/services/react/react_orchestrator.py:120](). This tells the orchestrator to skip the LLM planning phase and directly initialize the `TodoListManager` with the user-approved plan [src/services/react/react_orchestrator.py:148-154]().
-   **Modify the Plan**: The user might be able to edit the plan, which would then be passed back as an `approved_plan`.
-   **Reject/Cancel**: The user can cancel the analysis, stopping the ReAct loop.

This approval step ensures that the agent's actions align with the user's expectations and prevents unintended tool executions.

Sources: [src/services/react/react_orchestrator.py:120](), [src/services/react/react_orchestrator.py:148-154](), [src/views/streaming_markdown_browser.py:68]()

---

# Page: Streaming and Transcript Rendering

# Streaming and Transcript Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/symgraph_controller.py](src/controllers/symgraph_controller.py)
- [src/services/models/transcript_models.py](src/services/models/transcript_models.py)
- [src/services/streaming/streaming_renderer.py](src/services/streaming/streaming_renderer.py)
- [src/services/symgraph_service.py](src/services/symgraph_service.py)
- [src/services/tool_approval_service.py](src/services/tool_approval_service.py)
- [src/services/transcript_renderer.py](src/services/transcript_renderer.py)
- [src/services/transcript_service.py](src/services/transcript_service.py)

</details>



This page details the mechanisms for rendering LLM responses, particularly focusing on streaming markdown output and the persistent storage and rendering of chat transcripts. It covers the `StreamingMarkdownRenderer` for incremental parsing, the `StreamingMarkdownBrowser` for displaying this output, and the `transcript_service` and `transcript_renderer` for managing and presenting historical interactions. The `transcript_models` define the data structures used, and the system also incorporates RLHF (Reinforcement Learning from Human Feedback) feedback mechanisms.

## Streaming Markdown Renderer

The `StreamingMarkdownRenderer` [src/services/streaming/streaming_renderer.py:189-239]() is responsible for incrementally parsing and rendering markdown content as it arrives from a streaming LLM. This allows for a responsive user experience where text appears as it's generated, rather than waiting for the entire response.

The renderer maintains two internal buffers: `_committed_markdown` and `_pending_markdown` [src/services/streaming/streaming_renderer.py:193-194](). Chunks of incoming markdown are appended to `_pending_markdown` via the `on_chunk` method [src/services/streaming/streaming_renderer.py:199-201](). The core logic for incremental parsing resides in the `_parse_and_render_incrementally` method [src/services/streaming/streaming_renderer.py:203-238](). This method uses a `BlockBoundaryDetector` [src/services/streaming/block_boundary.py]() to identify complete markdown blocks. Once a block is deemed complete, it's moved from `_pending_markdown` to `_committed_markdown`, and the corresponding HTML is generated and sent to the `_update_callback` [src/services/streaming/streaming_renderer.py:191]().

The rendering process involves several preprocessing steps to ensure consistent and correct display of markdown elements like tables, horizontal rules, and lists, which LLMs might not always format perfectly for standard markdown parsers [src/services/streaming/streaming_renderer.py:34-159]().

```mermaid
graph TD
    A[LLM Stream] --> B{on_chunk(chunk)}
    B --> C{_pending_markdown += chunk}
    C --> D{_parse_and_render_incrementally()}
    D -- Detects complete blocks --> E{BlockBoundaryDetector}
    E -- Complete block --> F{Move to _committed_markdown}
    F --> G{Render HTML for committed block}
    G --> H{_update_callback(RenderUpdate)}
    D -- Remaining partial block --> C
```
Sources:
* [src/services/streaming/streaming_renderer.py:1-239]()
* [src/services/streaming/block_boundary.py]()

## Streaming Markdown Browser

The `StreamingMarkdownBrowser` is a UI component (likely a `QWebEngineView` or similar) that displays the incrementally rendered HTML from the `StreamingMarkdownRenderer`. It receives `RenderUpdate` objects from the renderer's `_update_callback` and updates its content accordingly. This allows for a live-updating display of the LLM's response.

While the specific implementation of `StreamingMarkdownBrowser` is not provided in the given files, its role is to bridge the `RenderUpdate` events from the `StreamingMarkdownRenderer` to the user interface. It would typically append new HTML content or replace partial content as updates arrive.

```mermaid
graph TD
    A[StreamingMarkdownRenderer] -- RenderUpdate(html_diff, scroll_to_bottom) --> B[StreamingMarkdownBrowser (UI Component)]
    B -- Displays HTML --> C[User Interface]
```
Sources:
* [src/services/streaming/streaming_renderer.py:9]()

## Transcript Service and Renderer

The `transcript_service` [src/services/transcript_service.py:1-454]() and `transcript_renderer` [src/services/transcript_renderer.py:1-300]() work together to manage and display the history of interactions with the LLM, including user messages, assistant responses, tool calls, and system notices.

### Transcript Service (`TranscriptService`)

The `TranscriptService` [src/services/transcript_service.py:24-454]() is responsible for persisting and retrieving `TranscriptEvent` objects [src/services/models/transcript_models.py:53-66]() to and from the `analysis_db`.

Key functionalities include:
*   **Initialization**: Sets up the connection to the `analysis_db` and creates a directory for storing large artifacts [src/services/transcript_service.py:28-31]().
*   **Listeners**: Allows other components to register as listeners to be notified when the transcript changes [src/services/transcript_service.py:33-42]().
*   **Event Appending**: The `append_event` method [src/services/transcript_service.py:122-149]() stores `TranscriptEvent` objects in the database. It handles large content by saving it as an artifact and storing a reference, along with a preview, in the event metadata [src/services/transcript_service.py:126-135]().
*   **Event Retrieval**: `get_transcript_events` [src/services/transcript_service.py:83-121]() retrieves all events for a given binary and chat ID, ordered by `event_index`.
*   **Artifact Management**: `save_artifact` [src/services/transcript_service.py:200-214]() and `get_artifact` [src/services/transcript_service.py:216-230]() handle the storage and retrieval of large content associated with transcript events.
*   **Backfilling**: `ensure_backfilled` [src/services/transcript_service.py:43-81]() ensures that older chat messages are converted into the new `TranscriptEvent` format if they exist in the database.

### Transcript Renderer (`TranscriptRenderer`)

The `TranscriptRenderer` [src/services/transcript_renderer.py:12-300]() takes a list of `TranscriptEvent` objects and renders them into a structured HTML representation suitable for display in a web view.

Key functionalities include:
*   **Rendering**: The `render` method [src/services/transcript_renderer.py:14-34]() orchestrates the rendering process, grouping related events (e.g., tool calls) and generating HTML cards for each.
*   **Event Grouping**: `_group_events` [src/services/transcript_renderer.py:39-61]() groups tool-related events (request, start, complete, failed, approval) using a `correlation_id` to present them as a single logical unit.
*   **Card Rendering**: Various `_render_message_card`, `_render_tool_group`, `_render_note_card`, `_render_task_card` methods [src/services/transcript_renderer.py:63-81, 83-135, 137-144, 146-153]() generate specific HTML structures for different event types, applying distinct styling and displaying relevant metadata.
*   **Markdown Conversion**: It uses `render_markdown_to_html` [src/services/streaming/streaming_renderer.py:162-187]() (the static version) to convert markdown content within events to HTML.
*   **Expandable Details**: Tool call groups can be expanded/collapsed to show full arguments and results [src/services/transcript_renderer.py:107-126]().

```mermaid
graph TD
    A[LLM Response / User Input / Tool Execution] --> B{TranscriptService.append_event()}
    B -- Stores TranscriptEvent --> C[analysis_db (SQLite)]
    C -- Stores large artifacts --> D[transcript_artifacts/ (Filesystem)]

    E[UI Request for Chat History] --> F{TranscriptService.get_transcript_events()}
    F -- List of TranscriptEvent --> G{TranscriptRenderer.render()}
    G -- Groups events --> H{_group_events()}
    H -- Renders HTML cards --> I{_render_item() / _render_tool_group() / etc.}
    I -- Converts Markdown --> J{render_markdown_to_html()}
    J -- Final HTML --> K[StreamingMarkdownBrowser (UI Display)]
```
Sources:
* [src/services/transcript_service.py:1-454]()
* [src/services/transcript_renderer.py:1-300]()
* [src/services/streaming/streaming_renderer.py:162-187]()

## Transcript Models

The `transcript_models` [src/services/models/transcript_models.py:1-93]() define the data structures used by the `TranscriptService` and `TranscriptRenderer`.

*   `TranscriptEventKind` [src/services/models/transcript_models.py:8-23](): An `Enum` defining the various types of events that can occur in a chat transcript (e.g., `USER_MESSAGE`, `ASSISTANT_MESSAGE`, `TOOL_CALL_COMPLETED`, `APPROVAL_REQUESTED`).
*   `ArtifactRef` [src/services/models/transcript_models.py:43-49](): A dataclass representing a reference to a large artifact stored on the filesystem, including its ID, file path, and a preview.
*   `TranscriptEvent` [src/services/models/transcript_models.py:53-66](): The core dataclass for a single event in the transcript. It includes fields like `id`, `binary_hash`, `chat_id`, `event_kind`, `actor_role`, `content_text`, `metadata`, and an optional `artifact_ref`.
*   `ApprovalRequest` [src/services/models/transcript_models.py:69-79](): A dataclass representing a request for user approval for a tool execution, including details about the tool, its arguments, and risk tier.
*   `ContextSnapshot` [src/services/models/transcript_models.py:82-93](): A dataclass capturing the state of the LLM's context window at a given point, including token counts and compaction status.

```mermaid
classDiagram
    direction LR
    class TranscriptEventKind {
        <<Enum>>
        USER_MESSAGE
        ASSISTANT_MESSAGE
        TOOL_CALL_REQUESTED
        TOOL_CALL_COMPLETED
        APPROVAL_REQUESTED
        ...
    }

    class ArtifactRef {
        +artifact_id: str
        +file_path: str
        +preview_text: str
        +mime_type: str
    }

    class TranscriptEvent {
        +id: int
        +binary_hash: str
        +chat_id: str
        +event_kind: TranscriptEventKind
        +correlation_id: Optional[str]
        +actor_role: Optional[str]
        +content_text: Optional[str]
        +metadata: Dict[str, Any]
        +artifact_ref: Optional[ArtifactRef]
        +source_message_id: Optional[int]
        +created_at: Optional[str]
    }

    class ApprovalRequest {
        +request_id: str
        +chat_id: int
        +binary_hash: str
        +correlation_id: str
        +tool_name: str
        +tool_source: str
        +risk_tier: str
        +args_preview: str
        +args_data: Dict[str, Any]
    }

    class ContextSnapshot {
        +provider_label: str
        +model_name: str
        +token_count: int
        +token_limit: int
        +peak_token_count: int
        +message_count: int
        +compacted: bool
        +compaction_summary: Optional[str]
    }

    TranscriptEvent --> TranscriptEventKind
    TranscriptEvent --> ArtifactRef
```
Sources:
* [src/services/models/transcript_models.py:1-93]()

## RLHF Feedback

The system incorporates a mechanism for Reinforcement Learning from Human Feedback (RLHF) through the `ToolApprovalService` [src/services/tool_approval_service.py:1-200](). When an LLM proposes a tool call, especially one with `MUTATING` or `EXTERNAL` risk tiers, the `ToolApprovalService` can request user approval [src/services/tool_approval_service.py:68-102]().

This approval process is recorded as `APPROVAL_REQUESTED` and `APPROVAL_DECISION` events in the transcript [src/services/models/transcript_models.py:15-16](). The user's decision (allow once, allow for session, or deny) provides explicit feedback on the LLM's proposed actions. This feedback can be used to refine future LLM behavior, either by directly influencing prompts or by serving as training data for RLHF models.

The `ToolApprovalService` also manages session-based grants, allowing users to approve certain tools for the duration of a session, reducing repetitive prompts for common actions [src/services/tool_approval_service.py:142-155]().

```mermaid
graph TD
    A[LLM Proposes Tool Call] --> B{ToolApprovalService.request_approval()}
    B -- Classifies Risk Tier --> C{ToolRiskTier (READ_ONLY, MUTATING, EXTERNAL)}
    C -- If MUTATING or EXTERNAL --> D[User Approval Requested (UI)]
    D -- User Decision (Allow/Deny) --> E{ToolApprovalService.resolve_pending()}
    E -- Records APPROVAL_DECISION --> F[TranscriptService.append_event()]
    F --> G[analysis_db (RLHF Data)]
    B -- If READ_ONLY or Session Granted --> H[Tool Execution]
```
Sources:
* [src/services/tool_approval_service.py:1-200]()
* [src/services/models/transcript_models.py:15-16]()
* [src/services/transcript_service.py:1-454]()

---

# Page: GraphRAG Semantic Knowledge Graph

# GraphRAG Semantic Knowledge Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/graphrag/function_signature_generator.py](src/services/graphrag/function_signature_generator.py)
- [src/services/graphrag/graphrag_service.py](src/services/graphrag/graphrag_service.py)
- [src/services/graphrag/models.py](src/services/graphrag/models.py)
- [src/services/graphrag/query_engine.py](src/services/graphrag/query_engine.py)
- [src/services/graphrag/structure_extractor.py](src/services/graphrag/structure_extractor.py)

</details>



The GraphRAG Semantic Knowledge Graph is a core component of IDAssist, providing a structured representation of the analyzed binary. This graph enables advanced semantic querying, RAG (Retrieval Augmented Generation) for LLMs, and various analyses such as security feature extraction and community detection. It bridges the gap between raw binary data and high-level semantic understanding, allowing LLMs to reason about the codebase more effectively.

The subsystem is broadly divided into two main parts: the **Extraction Pipeline**, responsible for populating the graph with data from the binary, and the **Graph Store and Query Engine**, which handles persistence, retrieval, and querying of the graph data.

For details on how data is extracted and transformed into graph entities, see [Extraction Pipeline](#6.1).
For details on how the graph is stored, queried, and exposed to LLMs, see [Graph Store and Query Engine](#6.2).

## Overview of the GraphRAG Subsystem

The GraphRAG subsystem constructs and maintains a knowledge graph for each analyzed binary. This graph is not merely a call graph; it's a rich semantic representation that includes structural information (functions, calls, cross-references), semantic relationships (LLM-derived similarities, dependencies), security-relevant features (taint paths, vulnerable calls), and community groupings.

The primary goal is to provide a structured context for LLMs, allowing them to perform tasks like:
*   **Semantic Search**: Finding functions based on their purpose, not just their names or code.
*   **Contextual Understanding**: Providing relevant callers, callees, and related functions when analyzing a specific function.
*   **Security Analysis**: Identifying potential vulnerabilities, taint flows, and attack surfaces.
*   **Code Summarization**: Generating high-level summaries of functions, modules, or the entire binary.

The graph uses a hierarchical structure for nodes, ranging from fine-grained `FUNCTION` nodes to coarser `BINARY` nodes [src/services/graphrag/models.py:8-40](). Edges represent various relationships, categorized into structural, semantic, security, and community types [src/services/graphrag/models.py:70-147]().

### GraphRAG Subsystem Architecture

The following diagram illustrates the high-level architecture of the GraphRAG subsystem and its interaction with other IDAssist components.

```mermaid
graph TD
    subgraph "IDA Pro Environment"
        IDA[("IDA Pro API")]
    end

    subgraph "IDAssist Plugin"
        direction LR
        IDA_COMPAT[src/ida_compat.py]
        GRAPH_RAG_SERVICE[src/services/graphrag/graphrag_service.py]
        GRAPH_STORE[src/services/graphrag/graph_store.py]
        QUERY_ENGINE[src/services/graphrag/query_engine.py]
        EXTRACTION_PIPELINE[Extraction Pipeline]
        LLM_PROVIDER[LLM Provider Layer]
        ANALYSIS_DB[src/services/analysis_db_service.py]
        GRAPH_MODELS[src/services/graphrag/models.py]
    end

    IDA -- "Function/Xref/Decompilation" --> IDA_COMPAT
    IDA_COMPAT -- "execute_on_main_thread" --> EXTRACTION_PIPELINE
    EXTRACTION_PIPELINE -- "Populates" --> GRAPH_STORE
    GRAPH_STORE -- "Persists to" --> ANALYSIS_DB
    GRAPH_RAG_SERVICE -- "Orchestrates" --> EXTRACTION_PIPELINE
    GRAPH_RAG_SERVICE -- "Manages" --> GRAPH_STORE
    GRAPH_RAG_SERVICE -- "Exposes Querying" --> QUERY_ENGINE
    QUERY_ENGINE -- "Retrieves from" --> GRAPH_STORE
    LLM_PROVIDER -- "Used by" --> EXTRACTION_PIPELINE
    GRAPH_MODELS -- "Defines Node/Edge Types" --> GRAPH_STORE
    GRAPH_MODELS -- "Defines Node/Edge Types" --> EXTRACTION_PIPELINE
    GRAPH_MODELS -- "Defines Node/Edge Types" --> QUERY_ENGINE

    subgraph "LLM Interaction"
        LLM_AGENT[LLM Agent (ReAct)]
        GRAPH_RAG_TOOLS[GraphRAG Tools]
    end

    LLM_AGENT -- "Invokes" --> GRAPH_RAG_TOOLS
    GRAPH_RAG_TOOLS -- "Uses" --> QUERY_ENGINE
```
Sources:
- [src/services/graphrag/models.py:8-40]()
- [src/services/graphrag/models.py:70-147]()
- [src/services/graphrag/graphrag_service.py]()
- [src/services/graphrag/graph_store.py]()
- [src/services/graphrag/query_engine.py]()
- [src/services/analysis_db_service.py]()

## Extraction Pipeline

The Extraction Pipeline is responsible for populating the GraphRAG store with data derived from the binary. This involves several specialized extractors that analyze different aspects of the code and generate graph nodes and edges. The process combines structural analysis (from IDA Pro) with semantic analysis (using LLMs) and security-specific feature extraction.

Key components of the extraction pipeline include:
*   **Structure Extractor**: Gathers basic function information, call graphs, and decompiled code [src/services/graphrag/structure_extractor.py](). It also generates canonical function signatures [src/services/graphrag/function_signature_generator.py]().
*   **Semantic Extractor**: Uses LLMs to summarize functions and identify semantic relationships.
*   **Security Feature Extractor**: Identifies security-relevant patterns, APIs, and data (e.g., network APIs, file paths, IP addresses) [src/services/graphrag/security_feature_extractor.py]().
*   **Community Detector**: Groups related functions into modules or communities.
*   **Taint Analyzer & Network Flow Analyzer**: (Planned) These will identify data flow paths and network interactions.

The `GraphRAGService` orchestrates the extraction process, particularly the `index_function` method for structural extraction [src/services/graphrag/graphrag_service.py:46-47]() and `summarize_stale_nodes` for semantic analysis [src/services/graphrag/graphrag_service.py:50-52]().

For a detailed breakdown of each extractor and its role, see [Extraction Pipeline](#6.1).

Sources:
- [src/services/graphrag/structure_extractor.py]()
- [src/services/graphrag/function_signature_generator.py]()
- [src/services/graphrag/security_feature_extractor.py]()
- [src/services/graphrag/graphrag_service.py:46-47]()
- [src/services/graphrag/graphrag_service.py:50-52]()

## Graph Store and Query Engine

The Graph Store is the persistence layer for the GraphRAG data, storing `GraphNode` and `GraphEdge` objects [src/services/graphrag/models.py:196-276](). It leverages the `AnalysisDBService` for underlying storage. The `GraphStore` class provides methods for upserting nodes and edges, and retrieving them by various criteria.

The `GraphRAGQueryEngine` [src/services/graphrag/query_engine.py]() provides a high-level interface for querying the graph. It exposes methods like `get_semantic_analysis` to retrieve detailed information about a function, `search_semantic` for full-text search on summaries, `get_similar_functions` to find related code, and `get_call_context` to explore call graphs [src/services/graphrag/query_engine.py:14-146](). These query capabilities are crucial for the RAG aspect, allowing the LLM to retrieve relevant context.

The `GraphRAGService` acts as a facade, simplifying interactions with both the `GraphStore` and the `GraphRAGQueryEngine` [src/services/graphrag/graphrag_service.py:34-44](). It ensures that the graph data is consistently managed and accessible. The query engine's functionalities are exposed to the LLM through specialized GraphRAG tools, enabling the LLM to dynamically query the graph during its reasoning process.

For a detailed explanation of the graph schema, persistence mechanisms, and the specific query methods available, see [Graph Store and Query Engine](#6.2).

Sources:
- [src/services/graphrag/models.py:196-276]()
- [src/services/graphrag/query_engine.py]()
- [src/services/graphrag/query_engine.py:14-146]()
- [src/services/graphrag/graphrag_service.py:34-44]()

---

# Page: Extraction Pipeline

# Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/semantic_graph_controller.py](src/controllers/semantic_graph_controller.py)
- [src/services/graphrag/function_signature_generator.py](src/services/graphrag/function_signature_generator.py)
- [src/services/graphrag/graph_store.py](src/services/graphrag/graph_store.py)
- [src/services/graphrag/models.py](src/services/graphrag/models.py)
- [src/services/graphrag/query_engine.py](src/services/graphrag/query_engine.py)
- [src/services/graphrag/semantic_extractor.py](src/services/graphrag/semantic_extractor.py)
- [src/services/graphrag/structure_extractor.py](src/services/graphrag/structure_extractor.py)
- [src/services/graphrag/taint_analyzer.py](src/services/graphrag/taint_analyzer.py)
- [src/views/semantic_graph_tab_view.py](src/views/semantic_graph_tab_view.py)

</details>



The Extraction Pipeline in IDAssist is a critical subsystem responsible for analyzing a loaded binary, extracting semantic and structural information, identifying security features, performing taint and network flow analyses, and detecting communities within the binary’s function call graph. This pipeline populates and updates the semantic knowledge graph (GraphRAG), linking natural language insights obtained from LLMs with disassembly and graph representations extracted via IDA Pro and custom analysis components.

This page provides a detailed technical overview of each core extraction component—their implementation, data flow, interactions, and how they contribute collectively to creating a rich, queryable knowledge graph of the binary. All components cooperatively operate to bridge the gap between raw binary code and semantic understanding, enabling powerful reverse engineering workflows.

---

## 1. Components of the Extraction Pipeline

The pipeline integrates multiple specialized extractors and analyzers, each producing complementary data about the binary. These modules primarily consume addresses and functions from IDA Pro APIs and metadata and produce nodes and edges inside the GraphRAG data store.

| Component                       | Purpose                                                                                         | Key Classes / Functions                                     |
| -------------------------------| ------------------------------------------------------------------------------------------------| ------------------------------------------------------------|
| **Semantic Extractor**          | Uses LLMs to generate natural language summaries and semantic tags for functions.              | `SemanticExtractor` ([src/services/graphrag/semantic_extractor.py:27-173]())  |
| **Structure Extractor**         | Extracts functions, their signatures, disassembly, decompiled pseudocode, and call graph edges. | `StructureExtractor` ([src/services/graphrag/structure_extractor.py:47-186]())    |
| **Function Signature Generator** | Generates stable masked function signatures used for similarity/comparison.                    | `IDAFunctionSignatureGenerator` ([src/services/graphrag/function_signature_generator.py:17-106]())  |
| **Security Feature Extractor** | Extracts security-related features like risky API calls, network artifacts, and I/O usage.      | `SecurityFeatureExtractor` (used by semantic & structure extractors)               |
| **Taint Analyzer**             | Analyzes data flow from taint sources to sinks to identify vulnerable data paths.               | `TaintAnalyzer` ([src/services/graphrag/taint_analyzer.py:26-184]())                 |
| **Network Flow Analyzer**      | [Not fully provided in source content, but conceptually analyzes network-related data flows]    | (integration implied via `NetworkFlowAnalyzer` class usage)          |
| **Community Detector**         | Uses community detection algorithms (Leiden) to cluster related functions into modules.         | `CommunityDetector` (used by `semantic_graph_controller.py`)         |
| **Extraction Prompts**         | Templates and heuristics for generating prompts to LLMs used during semantic extraction.        | Functions under `extraction_prompts` (referenced in semantic extractor) |

### Extraction Pipeline Data Flow Overview

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        LLM[LLM Providers]
        Prompts[Extraction Prompts]
    end
    subgraph "Processing in IDAssist"
        SemanticExtractor["SemanticExtractor\n- LLM summary\n- Category extraction"]
        StructureExtractor["StructureExtractor\n- Function nodes\n- Call edges\n- Signatures"]
        SecurityFeatureExtractor["SecurityFeatureExtractor\n- Security flags\n- Network & I/O APIs"]
        TaintAnalyzer["TaintAnalyzer\n- Taint paths\n- Vulnerability edges"]
        CommunityDetector["CommunityDetector\n- Function clustering"]
        GraphStore["GraphStore\n- Stores nodes & edges\n- SQLite-backed"]
    end
    subgraph "Code Entity Space"
        IDA["IDA Pro\n- Function enumeration\n- Decompilation\n- XRefs"]
        Binary["Binary Data\n- Addresses\n- Names\n- Disassembly"]
    end

    IDA --> StructureExtractor
    StructureExtractor --> GraphStore
    StructureExtractor --> SecurityFeatureExtractor
    SecurityFeatureExtractor --> SemanticExtractor
    SemanticExtractor --> LLM
    LLM --> Prompts
    Prompts --> SemanticExtractor
    SemanticExtractor --> GraphStore
    GraphStore --> TaintAnalyzer
    TaintAnalyzer --> GraphStore
    GraphStore --> CommunityDetector
    CommunityDetector --> GraphStore
```

**Explanation:**  
- The pipeline begins by enumerating functions in the binary using IDA APIs.  
- `StructureExtractor` extracts function nodes, signatures (via `IDAFunctionSignatureGenerator`), decompiled code, and call edges.  
- Security-relevant features on code (e.g., risky APIs, network functions) are extracted by `SecurityFeatureExtractor` and added to nodes.  
- `SemanticExtractor` applies LLM-generated summarization and semantic tagging based on prompts, enhancing graph node metadata.  
- The `TaintAnalyzer` traverses the graph for taint flows between taint sources and sinks, adding vulnerability edges.  
- `CommunityDetector` groups functions by similarity using graph community algorithms, creating modular nodes.  
- All these nodes and edges are persisted in the `GraphStore` SQLite database for querying and visualization.

Sources:  
[src/services/graphrag/semantic_extractor.py:27-173](),  
[src/services/graphrag/structure_extractor.py:47-186](),  
[src/services/graphrag/function_signature_generator.py:17-106](),  
[src/services/graphrag/taint_analyzer.py:26-184](),  
[src/controllers/semantic_graph_controller.py:33-159]()


---

## 2. Semantic Extractor

### Role and Implementation

The `SemanticExtractor` asynchronously processes functions flagged as stale or needing semantic analysis. It leverages LLM providers to summarize function decompiled code into natural language, extract categories, and produce semantic tags in the knowledge graph.

- It batches processing to control request rate (`batch_size` and delay configurable).  
- Functions already manually edited by users are skipped to preserve manual annotations.  
- The extractor refreshes security features on each node before summarization.  
- Prompts for the LLM are generated either via a `FunctionSummaryService` (if available) integrating RAG/MCP support, or fall back to legacy prompt formats.  
- Results are saved back to the `GraphStore`, updating the function node’s `llm_summary`, category, confidence, and stale status.

### Key Class & Methods

- `SemanticExtractor.__init__` – constructor taking LLM provider, graph store, binary_hash.  
- `summarize_stale_nodes()` – main async entry to summarize nodes; reports progress.  
- `_summarize_node()` – actual summarization call for one function node.  
- `_generate_prompt_for_node()` – builds the prompt for LLM request.

### LLM Prompt Integration

Semantic extraction relies on the `extraction_prompts` module for standardized prompt templates, ensuring consistent and context-aware summarization.

---

## 3. Structure Extractor

### Role and Implementation

The `StructureExtractor` collects and indexes structural details from the binary functions, including:

- Enumeration of functions via `idautils.Functions()` and `ida_funcs.get_func_name()`.  
- Signature generation using `IDAFunctionSignatureGenerator` which collects a masked hex byte sequence of instructions.  
- Retrieves decompiled code using Hex-Rays decompiler APIs (if available).  
- Retrieves raw disassembly lines.  
- It detects function calls by traversing cross-references (`idautils.CodeRefsFrom`, `CodeRefsTo`), creating `CALLS` and `CALLS_VULNERABLE` edges accordingly.  

The extracted nodes and edges are stored in the `GraphStore` SQLite database.

### Key Class & Methods

- `StructureExtractor.extract_function(func_ea, binary_hash)` – extracts one function node with enriched attributes and call edges.  
- `_extract_call_edges()` internal method gathering call references and inserting edges.  
- Uses the `SecurityFeatureExtractor` internally to annotate extracted nodes with security-relevant flags and API usage.

---

## 4. Function Signature Generator

A utility used mainly by the `StructureExtractor` to generate stable function signatures that aid in identifying and comparing functions across binaries or versions.

- Operates on IDA’s disassembly lines, masking variable operands and branch targets with wildcards (`?`) to produce a canonical masked signature string.  
- Limits signature length to 64 bytes (tokens).  
- Uses `execute_on_main_thread` decorator to safely invoke IDA API operations on the main thread.

---

## 5. Security Feature Extractor

While source code is not fully covered here, this extractor analyzes function code or decompiled text to identify:

- Presence of network-related APIs, file I/O APIs, URLs, IP addresses, domains, registry keys.  
- Generates flags indicating various security risks and characteristics (e.g., BUFFER_OVERFLOW_RISK).  
- These flags influence taint and vulnerability analyses.

It is tightly integrated into both `StructureExtractor` and `SemanticExtractor` pipelines to enrich node metadata.

---

## 6. Taint Analyzer

### Role

The `TaintAnalyzer` traces data flows from taint sources (e.g., input functions such as `recv`, `read`) to taint sinks (e.g., vulnerable function calls like `strcpy`, `system`). It finds potentially vulnerable paths where unsafe data may propagate.

### Implementation Details

- Gathers lists of source and sink nodes based on security flags and known API patterns.  
- Uses depth-first search (DFS) in the function call graph to find paths up to max length 10.  
- Adds `TAINT_FLOWS_TO` edges along taint paths and `VULNERABLE_VIA` edges to mark vulnerability relationships.  
- Supports cancellation for interruptible analysis.

---

## 7. Community Detector

The community detection module employs clustering algorithms (e.g., Leiden) to detect groups of related functions forming logical modules or communities in the call graph.

- Assigns community membership nodes and `BELONGS_TO_COMMUNITY` edges to structure the graph hierarchically above individual functions.  
- Facilitates higher-level analysis and navigation.

---

## 8. Extraction Prompts

These are prompt templates and heuristics used for LLM calls during semantic extraction:

- Provide standardized phrasing and structure for summarization queries.  
- Extract categories and tags from LLM replies.  
- Facilitate interoperability with RAG and MCP mechanisms.

---

## 9. Integration with SemanticGraphController and View

The extraction pipeline is orchestrated and invoked from the `SemanticGraphController`, which responds to user requests in the SemanticGraph UI tab.

- The controller initializes components with the current binary hash and injects LLM providers.  
- User actions like "Semantic Analysis", "ReIndex Binary", "Security Analysis", and "Community Detection" trigger respective pipeline components in worker threads.  
- The controller updates the SemanticGraph Tab view models (`list_view`, `graph_view`) with extracted content and analysis status.

```mermaid
graph TD
    SGController["SemanticGraphController"]
    SGTabView["SemanticGraphTabView"]
    SemanticExtractor["SemanticExtractor"]
    StructureExtractor["StructureExtractor"]
    SecurityExtractor["SecurityFeatureExtractor"]
    TaintAnalyzer["TaintAnalyzer"]
    CommunityDetector["CommunityDetector"]
    NetworkFlowAnalyzer["NetworkFlowAnalyzer"]
    GraphStore["GraphStore (SQLite)"]
    LLMFactory["LLMProviderFactory"]
    FunctionSignatureGenerator["IDAFunctionSignatureGenerator"]

    SGTabView -- signals --> SGController
    SGController --> StructureExtractor
    StructureExtractor --> FunctionSignatureGenerator
    StructureExtractor --> SecurityExtractor
    StructureExtractor --> GraphStore
    SGController --> SemanticExtractor
    SemanticExtractor --> SecurityExtractor
    SemanticExtractor --> LLMFactory
    SemanticExtractor --> GraphStore
    SGController --> TaintAnalyzer
    TaintAnalyzer --> GraphStore
    SGController --> CommunityDetector
    CommunityDetector --> GraphStore
    SGController --> NetworkFlowAnalyzer
    NetworkFlowAnalyzer --> GraphStore
    GraphStore --> SGTabView
```

---

## 10. Summary of Data Flow for Function Analysis

```mermaid
flowchart TD
    idafunc[IDA Pro Function EA]
    decomp[Decompiled Code / Disassembly]
    siggen[IDAFunctionSignatureGenerator]
    security[SecurityFeatureExtractor]
    semantic[SemanticExtractor / LLM]
    graphstore[GraphStore (SQLite)]
    calls[Call Edges Extraction]
    taint[TaintAnalyzer]
    community[CommunityDetector]

    idafunc --> siggen
    idafunc --> decomp
    decomp --> security
    idafunc --> calls
    siggen --> graphstore
    decomp --> graphstore
    security --> graphstore
    calls --> graphstore
    graphstore --> semantic
    semantic --> graphstore
    graphstore --> taint
    taint --> graphstore
    graphstore --> community
    community --> graphstore
```

---

# Detailed Descriptions of Key Classes and Files

### SemanticExtractor (`src/services/graphrag/semantic_extractor.py`)

- Asynchronous, batch-based function summarization using LLM providers.  
- Uses `FunctionSummaryService` if available for prompt enhancements (RAG, MCP).  
- Respects manual edits to nodes, skips nodes without code.  
- Updates summary, category, confidence, security flags on graph nodes.

### StructureExtractor (`src/services/graphrag/structure_extractor.py`)

- Extracts function nodes with up-to-date names, decompiled code, signatures, and disassembly.  
- Calls `SecurityFeatureExtractor` for security metadata extraction.  
- Extracts call relations as edges, including vulnerability call edges (`CALLS_VULNERABLE`).  
- Uses multi-threading with cancellation support.

### IDAFunctionSignatureGenerator (`src/services/graphrag/function_signature_generator.py`)

- Generates canonical masked function signatures by parsing disassembly on the main thread.  
- Masks branch targets and certain operands for stable matching.

### TaintAnalyzer (`src/services/graphrag/taint_analyzer.py`)

- DFS over call graph to discover flows from sources to sinks.  
- Adds taint propagation edges to graph.  
- Identifies potential vulnerable data paths.

### GraphStore (`src/services/graphrag/graph_store.py`)

- SQLite-based persistent storage for nodes and edges with batch insert support.  
- Provides APIs to retrieve, upsert nodes and edges; supports deduplication.  
- Normalizes security flags and categories saved on nodes.

---

# Summary

The Extraction Pipeline is a foundational IDAssist subsystem that synthesizes multiple layers of analysis—from IDA Pro’s raw binary parsing to advanced semantic reasoning powered by LLMs—into a unified, extensible semantic graph data model. This graph serves as a repository of knowledge for interactive reverse engineering, enriched by security insights and community structure. It tightly integrates with the Semantic Graph UI tab and is extensible for future analyses such as network flow.

---

# References

- SemanticGraphController orchestration and signal wiring: [src/controllers/semantic_graph_controller.py:33-159]()  
- SemanticExtractor async LLM integration and batch control: [src/services/graphrag/semantic_extractor.py:27-173]()  
- StructureExtractor function and call edge extraction: [src/services/graphrag/structure_extractor.py:47-186]()  
- Function signature generation logic: [src/services/graphrag/function_signature_generator.py:17-106]()  
- TaintAnalyzer DFS traversal and edge insertion: [src/services/graphrag/taint_analyzer.py:26-184]()  
- GraphStore node/edge SQLite persistence: [src/services/graphrag/graph_store.py:19-172]()  
- SemanticGraphTabView signals and controls: [src/views/semantic_graph_tab_view.py:41-155]()

---

# Page: Graph Store and Query Engine

# Graph Store and Query Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/graphrag/function_signature_generator.py](src/services/graphrag/function_signature_generator.py)
- [src/services/graphrag/graph_store.py](src/services/graphrag/graph_store.py)
- [src/services/graphrag/graphrag_service.py](src/services/graphrag/graphrag_service.py)
- [src/services/graphrag/graphrag_tools.py](src/services/graphrag/graphrag_tools.py)
- [src/services/graphrag/models.py](src/services/graphrag/models.py)
- [src/services/graphrag/query_engine.py](src/services/graphrag/query_engine.py)
- [src/services/graphrag/semantic_extractor.py](src/services/graphrag/semantic_extractor.py)
- [src/services/graphrag/structure_extractor.py](src/services/graphrag/structure_extractor.py)

</details>



This page details the GraphRAG subsystem's persistence schema, data models, query engine, the `graphrag_tools` exposed to the LLM, and the `GraphRAGService` orchestration. It covers how graph data is stored, retrieved, and made accessible for both internal analysis and LLM interaction.

## Graph Store Persistence Schema

The `GraphStore` [src/services/graphrag/graph_store.py:19-20]() is responsible for persisting graph nodes and edges in an SQLite database, managed by the `AnalysisDBService` [src/services/graphrag/graph_store.py:23](). It uses a thread-safe approach with `_db_lock` [src/services/graphrag/graph_store.py:24]() for database operations and `_batch_lock` [src/services/graphrag/graph_store.py:27]() for batching inserts.

The core entities stored are `GraphNode` and `GraphEdge` [src/services/graphrag/models.py:196-197]().

### GraphNode Schema

`GraphNode` objects represent various entities within the binary, such as functions, modules, communities, or the entire binary. Each node has a unique ID, a `binary_hash` to associate it with a specific binary, a `node_type` [src/services/graphrag/models.py:8-40](), and an `address` (for functions). It stores various attributes including:

*   `id`: Unique identifier for the node.
*   `binary_hash`: Identifier for the binary this node belongs to.
*   `node_type`: Type of the node (e.g., `FUNCTION`, `MODULE`, `BINARY`) [src/services/graphrag/models.py:8-40]().
*   `address`: Virtual address of the entity (e.g., function start address).
*   `name`: Name of the entity (e.g., function name).
*   `signature`: Canonical masked-prefix signature for functions [src/services/graphrag/function_signature_generator.py:20]().
*   `decompiled_code`: Decompiled C-like code.
*   `disassembly`: Raw assembly code.
*   `raw_content`: Original raw code (either decompiled or disassembly).
*   `llm_summary`: Summary generated by the LLM.
*   `confidence`: Confidence score of the LLM summary.
*   `embedding`: Vector embedding of the node's content.
*   `security_flags`: List of security-related flags.
*   `network_apis`, `file_io_apis`, `ip_addresses`, `urls`, `file_paths`, `domains`, `registry_keys`: Extracted features.
*   `category`: LLM-inferred category.
*   `risk_level`: Inferred risk level.
*   `activity_profile`: Summary of activity.
*   `analysis_depth`: Depth of analysis performed.
*   `created_at`, `updated_at`: Timestamps.
*   `is_stale`: Flag indicating if the node needs re-summarization by the LLM.
*   `user_edited`: Flag indicating if the node was manually edited by a user.

The `_graph_node_select` method [src/services/graphrag/graph_store.py:74-84]() defines the columns selected from the `graph_nodes` table, and `_row_to_node` [src/services/graphrag/graph_store.py:86-117]() maps database rows to `GraphNode` objects.

### GraphEdge Schema

`GraphEdge` objects represent relationships between nodes. Key attributes include:

*   `id`: Unique identifier for the edge.
*   `binary_hash`: Identifier for the binary.
*   `source_id`: ID of the source node.
*   `target_id`: ID of the target node.
*   `edge_type`: Type of relationship (e.g., `CALLS`, `SIMILAR_PURPOSE`, `TAINT_FLOWS_TO`) [src/services/graphrag/models.py:70-148]().
*   `weight`: Numerical weight of the edge.
*   `confidence`: Confidence score of the edge.
*   `reason`: Textual reason for the edge.
*   `created_at`, `updated_at`: Timestamps.
*   `is_stale`: Flag indicating if the edge needs re-evaluation.
*   `user_edited`: Flag indicating if the edge was manually edited.

The `EdgeType` enum [src/services/graphrag/models.py:70-148]() categorizes edges into `STRUCTURAL`, `SEMANTIC`, `SECURITY`, and `COMMUNITY` types.

### Data Serialization

The `GraphStore` handles serialization and deserialization of list-like fields (e.g., `security_flags`, `network_apis`) to JSON strings for storage in SQLite [src/services/graphrag/graph_store.py:38-50]().

### Diagram: Graph Store Schema

```mermaid
erDiagram
    "graph_nodes" {
        TEXT id PK
        TEXT binary_id FK "binaries.hash"
        TEXT type
        INTEGER address
        TEXT name
        TEXT signature
        TEXT decompiled_code
        TEXT disassembly
        TEXT raw_content
        TEXT llm_summary
        REAL confidence
        BLOB embedding
        TEXT security_flags "JSON list"
        TEXT network_apis "JSON list"
        TEXT file_io_apis "JSON list"
        TEXT ip_addresses "JSON list"
        TEXT urls "JSON list"
        TEXT file_paths "JSON list"
        TEXT domains "JSON list"
        TEXT registry_keys "JSON list"
        TEXT category
        TEXT risk_level
        TEXT activity_profile
        INTEGER analysis_depth
        INTEGER created_at
        INTEGER updated_at
        BOOLEAN is_stale
        BOOLEAN user_edited
    }

    "graph_edges" {
        TEXT id PK
        TEXT binary_id FK "binaries.hash"
        TEXT source_id FK "graph_nodes.id"
        TEXT target_id FK "graph_nodes.id"
        TEXT edge_type
        REAL weight
        REAL confidence
        TEXT reason
        INTEGER created_at
        INTEGER updated_at
        BOOLEAN is_stale
        BOOLEAN user_edited
    }

    "binaries" {
        TEXT hash PK
        TEXT name
        TEXT path
        INTEGER size
        INTEGER last_modified
        INTEGER created_at
    }

    "graph_nodes" ||--o{ "graph_edges" : "source_id"
    "graph_nodes" ||--o{ "graph_edges" : "target_id"
    "binaries" ||--o{ "graph_nodes" : "binary_id"
    "binaries" ||--o{ "graph_edges" : "binary_id"
```
Sources:
- [src/services/graphrag/graph_store.py:19-20]()
- [src/services/graphrag/graph_store.py:23]()
- [src/services/graphrag/graph_store.py:24]()
- [src/services/graphrag/graph_store.py:27]()
- [src/services/graphrag/graph_store.py:38-50]()
- [src/services/graphrag/graph_store.py:74-84]()
- [src/services/graphrag/graph_store.py:86-117]()
- [src/services/graphrag/models.py:8-40]()
- [src/services/graphrag/models.py:70-148]()
- [src/services/graphrag/models.py:196-197]()
- [src/services/graphrag/function_signature_generator.py:20]()

## GraphRAG Models

The `src/services/graphrag/models.py` file defines the data structures used for the GraphRAG system.

### `NodeType` Enum

The `NodeType` enum [src/services/graphrag/models.py:8-40]() categorizes nodes into a 4-level semantic hierarchy:
*   **Level 0 (Finest):** `FUNCTION`, `EXTERNAL`, `THUNK`
*   **Level 1:** `MODULE`, `COMMUNITY`
*   **Level 2 (Coarsest):** `BINARY`

It provides methods like `from_string` [src/services/graphrag/models.py:42-50]() for parsing and `get_level` [src/services/graphrag/models.py:52-59]() for hierarchy comparison.

### `EdgeType` Enum

The `EdgeType` enum [src/services/graphrag/models.py:70-148]() defines various types of relationships between nodes, grouped into:
*   **STRUCTURAL:** `CONTAINS`, `CALLS`, `FLOWS_TO`, `REFERENCES`, `INHERITS` [src/services/graphrag/models.py:84-99]()
*   **SEMANTIC:** `SIMILAR_PURPOSE`, `DEPENDS_ON`, `IMPLEMENTS`, `RELATED_TO` [src/services/graphrag/models.py:106-116]()
*   **SECURITY:** `VULNERABLE_VIA`, `TAINT_FLOWS_TO`, `CALLS_VULNERABLE`, `NETWORK_SEND`, `NETWORK_RECV` [src/services/graphrag/models.py:122-137]()
*   **COMMUNITY:** `BELONGS_TO_COMMUNITY`, `SIBLING` [src/services/graphrag/models.py:143-147]()

It includes utility methods like `is_structural` [src/services/graphrag/models.py:159-164](), `is_semantic` [src/services/graphrag/models.py:166-171](), `is_security` [src/services/graphrag/models.py:173-178](), `is_community` [src/services/graphrag/models.py:180-183](), and `is_directed` [src/services/graphrag/models.py:187-193]().

### `GraphNode` and `GraphEdge` Data Classes

These dataclasses [src/services/graphrag/models.py:196-197]() define the structure for nodes and edges, respectively, mirroring the database schema. They include fields for identifiers, types, content, LLM-generated summaries, security features, and timestamps.

Sources:
- [src/services/graphrag/models.py:8-40]()
- [src/services/graphrag/models.py:42-50]()
- [src/services/graphrag/models.py:52-59]()
- [src/services/graphrag/models.py:70-148]()
- [src/services/graphrag/models.py:84-99]()
- [src/services/graphrag/models.py:106-116]()
- [src/services/graphrag/models.py:122-137]()
- [src/services/graphrag/models.py:143-147]()
- [src/services/graphrag/models.py:159-164]()
- [src/services/graphrag/models.py:166-171]()
- [src/services/graphrag/models.py:173-178]()
- [src/services/graphrag/models.py:180-183]()
- [src/services/graphrag/models.py:187-193]()
- [src/services/graphrag/models.py:196-197]()

## Query Engine

The `GraphRAGQueryEngine` [src/services/graphrag/query_engine.py:9-10]() provides methods for retrieving and querying the graph data. It acts as an interface between the raw `GraphStore` and higher-level consumers, including the LLM tools.

Key functionalities include:

*   `get_semantic_analysis(address: int)` [src/services/graphrag/query_engine.py:15-52](): Retrieves a comprehensive semantic analysis for a given function address, including LLM summary, security flags, callers, callees, and code snippets.
*   `search_semantic(query: str, limit: int)` [src/services/graphrag/query_engine.py:54-64](): Performs a full-text search on node summaries and returns matching functions.
*   `get_similar_functions(address: int, limit: int)` [src/services/graphrag/query_engine.py:66-113](): Finds functions semantically similar to a given function by analyzing shared callers, callees, and keyword matches from LLM summaries.
*   `get_call_context(address: int, depth: int, direction: str)` [src/services/graphrag/query_engine.py:115-146](): Extracts call graph context (callers and callees) up to a specified depth and direction.
*   `get_security_analysis(address: int)` [src/services/graphrag/query_engine.py:148-168](): Provides security-specific analysis for a function, including security flags and vulnerable callers.

The query engine leverages the `GraphStore` for data access and performs additional logic to enrich the results, such as truncating code snippets and extracting keywords.

Sources:
- [src/services/graphrag/query_engine.py:9-10]()
- [src/services/graphrag/query_engine.py:15-52]()
- [src/services/graphrag/query_engine.py:54-64]()
- [src/services/graphrag/query_engine.py:66-113]()
- [src/services/graphrag/query_engine.py:115-146]()
- [src/services/graphrag/query_engine.py:148-168]()

## GraphRAG Tools for LLM

The `graphrag_tools.py` [src/services/graphrag/graphrag_tools.py:1-13]() module defines a set of tools that the LLM can invoke to interact with the semantic knowledge graph. These tools are exposed to the LLM via function calling mechanisms, allowing it to query and modify the graph during conversations.

There are 9 tools in total: 3 write tools and 6 read tools.

### Write Tools

These tools allow the LLM to add or modify graph data:

1.  `ga_record_vulnerability` [src/services/graphrag/graphrag_tools.py:49-86](): Records a discovered vulnerability on a function, adding security flags and propagating `CALLS_VULNERABLE` edges.
2.  `ga_add_security_flag` [src/services/graphrag/graphrag_tools.py:88-112](): Adds a custom security flag to a function node.
3.  `ga_create_edge` [src/services/graphrag/graphrag_tools.py:114-157](): Creates a semantic, security, or community relationship edge between two functions. Structural edge types are explicitly disallowed.

### Read Tools

These tools allow the LLM to retrieve information from the graph:

1.  `ga_get_semantic_analysis` [src/services/graphrag/graphrag_tools.py:160-175](): Retrieves full semantic analysis for a function.
2.  `ga_search_semantic` [src/services/graphrag/graphrag_tools.py:177-190](): Searches for functions based on semantic queries.
3.  `ga_get_similar_functions` [src/services/graphrag/graphrag_tools.py:192-205](): Finds functions semantically similar to a given function.
4.  `ga_get_call_context` [src/services/graphrag/graphrag_tools.py:207-222](): Retrieves call graph context (callers/callees) for a function.
5.  `ga_get_security_analysis` [src/services/graphrag/graphrag_tools.py:224-237](): Provides security-specific analysis for a function.
6.  `ga_get_function_code` [src/services/graphrag/graphrag_tools.py:239-252](): Retrieves the decompiled or disassembled code for a function.

Each tool definition includes a `name`, `description`, and a `schema` [src/services/graphrag/graphrag_tools.py:47-252]() describing its input parameters, which is used by the LLM for function calling.

### Diagram: LLM Interaction with GraphRAG Tools

```mermaid
graph TD
    A[LLM] -->|Function Call Request| B{GraphRAG Tools}
    B -->|ga_record_vulnerability| C[GraphStore: upsert_node, add_edge]
    B -->|ga_add_security_flag| C
    B -->|ga_create_edge| C
    B -->|ga_get_semantic_analysis| D[GraphRAGQueryEngine: get_semantic_analysis]
    B -->|ga_search_semantic| D
    B -->|ga_get_similar_functions| D
    B -->|ga_get_call_context| D
    B -->|ga_get_security_analysis| D
    B -->|ga_get_function_code| D
    D -->|Query Data| E[GraphStore]
    C -->|Modify Data| E
    E -->|Data Response| D
    D -->|Tool Output| A
    C -->|Tool Output| A
```
Sources:
- [src/services/graphrag/graphrag_tools.py:1-13]()
- [src/services/graphrag/graphrag_tools.py:47-252]()
- [src/services/graphrag/graphrag_tools.py:49-86]()
- [src/services/graphrag/graphrag_tools.py:88-112]()
- [src/services/graphrag/graphrag_tools.py:114-157]()
- [src/services/graphrag/graphrag_tools.py:160-175]()
- [src/services/graphrag/graphrag_tools.py:177-190]()
- [src/services/graphrag/graphrag_tools.py:192-205]()
- [src/services/graphrag/graphrag_tools.py:207-222]()
- [src/services/graphrag/graphrag_tools.py:224-237]()
- [src/services/graphrag/graphrag_tools.py:239-252]()

## GraphRAG Service Orchestration

The `GraphRAGService` [src/services/graphrag/graphrag_service.py:14-20]() acts as a high-level facade for the entire GraphRAG subsystem. It orchestrates the interaction between the `GraphStore`, `StructureExtractor`, and `SemanticExtractor`.

### Key Components and Flow

1.  **Initialization:** The `GraphRAGService` is a singleton [src/services/graphrag/graphrag_service.py:28-32]() that initializes with an `AnalysisDBService` [src/services/graphrag/graphrag_service.py:22-23]() instance and creates a `GraphStore` [src/services/graphrag/graphrag_service.py:23]() instance.
2.  **Structure Extraction:** The `index_function` method [src/services/graphrag/graphrag_service.py:46-48]() uses a `StructureExtractor` [src/services/graphrag/structure_extractor.py:48-50]() to populate the graph with structural information (functions, call graphs, cross-references, basic block flows).
    *   The `StructureExtractor` [src/services/graphrag/structure_extractor.py:48-50]() uses IDA Pro APIs (`ida_funcs`, `idautils`, `ida_hexrays`) to gather function details, decompiled code, disassembly, and cross-references [src/services/graphrag/structure_extractor.py:24-31]().
    *   It also leverages `IDAFunctionSignatureGenerator` [src/services/graphrag/function_signature_generator.py:17-20]() to create canonical function signatures and `SecurityFeatureExtractor` [src/services/graphrag/security_feature_extractor.py:8-9]() to identify security-relevant features.
    *   Crucially, IDA API calls are wrapped in `execute_on_main_thread` [src/ida_compat:6-7]() to ensure thread safety [src/services/graphrag/structure_extractor.py:78-81]().
3.  **Semantic Extraction (LLM Summarization):** The `summarize_stale_nodes` method [src/services/graphrag/graphrag_service.py:50-53]() uses a `SemanticExtractor` [src/services/graphrag/semantic_extractor.py:27-45]() to generate LLM summaries and enrich nodes with semantic information.
    *   The `SemanticExtractor` [src/services/graphrag/semantic_extractor.py:27-45]() identifies "stale" nodes (those without an LLM summary or marked for re-analysis) [src/services/graphrag/semantic_extractor.py:63-71]().
    *   It constructs prompts for the LLM, potentially using the `FunctionSummaryService` for unified RAG/MCP support [src/services/graphrag/semantic_extractor.py:141-162]().
    *   The LLM's response is then parsed, and the node's `llm_summary`, `category`, and `confidence` are updated [src/services/graphrag/semantic_extractor.py:131-138]().
4.  **Graph Store Operations:** The service provides direct access to `GraphStore` methods for `get_node_by_address` [src/services/graphrag/graphrag_service.py:34-35](), `upsert_node` [src/services/graphrag/graphrag_service.py:37-38](), `add_edge` [src/services/graphrag/graphrag_service.py:40-41](), and `search_nodes` [src/services/graphrag/graphrag_service.py:43-44]().

### Diagram: GraphRAG Service Orchestration

```mermaid
graph TD
    A[IDA Pro UI/Core] -->|User Action / Analysis Trigger| B(GraphRAGService)
    B -->|get_instance()| B
    B -->|index_function(func_ea, binary_hash)| C(StructureExtractor)
    C -->|IDA API Calls (on main thread)| D[IDA Pro Database]
    C -->|generate()| E(IDAFunctionSignatureGenerator)
    C -->|extract_features_from_code()| F(SecurityFeatureExtractor)
    C -->|upsert_node(), add_edge()| G(GraphStore)
    B -->|summarize_stale_nodes(binary_hash, provider)| H(SemanticExtractor)
    H -->|get_stale_nodes()| G
    H -->|generate_full_query()| I(FunctionSummaryService)
    I -->|LLM Request| J[LLM Provider]
    J -->|LLM Response| H
    H -->|upsert_node()| G
    B -->|Query Engine Methods| K(GraphRAGQueryEngine)
    K -->|Query Data| G
    G -->|SQLite DB (analysis.db)| L[AnalysisDBService]
    L -->|Thread-safe access| M[SQLite Database File]

    subgraph "GraphRAG Subsystem"
        B
        C
        E
        F
        G
        H
        I
        K
    end
```
Sources:
- [src/services/graphrag/graphrag_service.py:14-20]()
- [src/services/graphrag/graphrag_service.py:22-23]()
- [src/services/graphrag/graphrag_service.py:23]()
- [src/services/graphrag/graphrag_service.py:28-32]()
- [src/services/graphrag/graphrag_service.py:34-35]()
- [src/services/graphrag/graphrag_service.py:37-38]()
- [src/services/graphrag/graphrag_service.py:40-41]()
- [src/services/graphrag/graphrag_service.py:43-44]()
- [src/services/graphrag/graphrag_service.py:46-48]()
- [src/services/graphrag/graphrag_service.py:50-53]()
- [src/services/graphrag/structure_extractor.py:24-31]()
- [src/services/graphrag/structure_extractor.py:48-50]()
- [src/services/graphrag/structure_extractor.py:78-81]()
- [src/services/graphrag/function_signature_generator.py:17-20]()
- [src/services/graphrag/security_feature_extractor.py:8-9]()
- [src/services/graphrag/semantic_extractor.py:27-45]()
- [src/services/graphrag/semantic_extractor.py:63-71]()
- [src/services/graphrag/semantic_extractor.py:131-138]()
- [src/services/graphrag/semantic_extractor.py:141-162]()
- [src/ida_compat:6-7]()

---

# Page: SymGraph Collaboration

# SymGraph Collaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/symgraph_controller.py](src/controllers/symgraph_controller.py)
- [src/services/models/symgraph_models.py](src/services/models/symgraph_models.py)
- [src/services/streaming/streaming_renderer.py](src/services/streaming/streaming_renderer.py)
- [src/services/symgraph_service.py](src/services/symgraph_service.py)
- [src/views/symgraph_tab_view.py](src/views/symgraph_tab_view.py)

</details>



The SymGraph Collaboration features in IDAssist enable users to synchronize their analysis data—including symbols, documents, and semantic graphs—with a remote SymGraph platform. This facilitates collaborative reverse engineering efforts, allowing teams to share and merge their findings efficiently. The integration supports querying existing binary information, pushing local analysis to the remote platform, and pulling remote changes into the local IDA Pro database.

This page provides a high-level overview of the SymGraph integration. For detailed information on specific components, please refer to the child pages:

- [SymGraphService HTTP Client](#7.1) — Covers the client-side communication with the SymGraph API.
- [Sync Workers and Conflict Resolution](#7.2) — Explains the background processes and strategies for handling data discrepancies.
- [SymGraph Data Models and Tab View](#7.3) — Describes the data structures used and the user interface for interaction.

## Architecture Overview

The SymGraph collaboration functionality is primarily managed by the `SymGraphController` [src/controllers/symgraph_controller.py:3-7]() and interacts with the `SymGraphService` [src/services/symgraph_service.py:3-7]() for API communication. The user interface is provided by the `SymGraphTabView` [src/views/symgraph_tab_view.py:3-6](). This separation ensures a clear MVC (Model-View-Controller) pattern, where the controller orchestrates data flow between the view and the service layer.

The core workflow involves:
1.  **Querying**: Checking the status of the current binary on the remote SymGraph platform.
2.  **Pushing**: Uploading local analysis data (symbols, documents, graph data) to SymGraph.
3.  **Pulling/Importing**: Retrieving analysis data from SymGraph and applying it to the local IDB, with conflict resolution mechanisms.

### SymGraph Collaboration Component Diagram

```mermaid
graph TD
    subgraph "IDAssist Plugin"
        A[SymGraphTabView] --> B(SymGraphController);
        B --> C(SymGraphService);
        B --> D(AsyncWorker);
        B --> E(QueryWorker);
        B --> F(UploadWorker);
        B --> G(PushWorker);
        B --> H(PullPreviewWorker);
        B --> I(ApplySymbolsWorker);
        C --> J(settings_service);
        C --> K(symgraph_models);
        B --> L(analysis_db_service);
        B --> M(GraphStore);
    end

    subgraph "SymGraph Platform (Remote)"
        N[SymGraph API]
    end

    C -- HTTP/S --> N;

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
- [src/controllers/symgraph_controller.py:3-7]()
- [src/services/symgraph_service.py:3-7]()
- [src/views/symgraph_tab_view.py:3-6]()
- [src/controllers/symgraph_controller.py:48-73]()
- [src/controllers/symgraph_controller.py:75-99]()
- [src/controllers/symgraph_controller.py:101-126]()
- [src/controllers/symgraph_controller.py:128-194]()
- [src/controllers/symgraph_controller.py:196-260]()
- [src/controllers/symgraph_controller.py:262-300]()
- [src/services/symgraph_service.py:21-28]()
- [src/services/settings_service.py]()
- [src/services/analysis_db_service.py]()
- [src/services/graphrag/graph_store.py]()

## SymGraphService HTTP Client

The `SymGraphService` [src/services/symgraph_service.py:89-108]() acts as the primary interface for IDAssist to communicate with the remote SymGraph API. It handles HTTP requests using the `httpx` library [src/services/symgraph_service.py:17-20](), manages authentication via API keys [src/services/symgraph_service.py:147-154](), and constructs appropriate headers [src/services/symgraph_service.py:156-165](). This service is responsible for all network interactions, including querying binary statistics, uploading raw binaries, pushing analysis data (symbols, documents, graphs), and pulling data. It also includes error handling for network issues, authentication failures, and API-specific errors [src/services/symgraph_service.py:59-87]().

A key aspect of the `SymGraphService` is its handling of binary revisions and fingerprints. When pushing data, it can create new binary revisions [src/controllers/symgraph_controller.py:178-183]() and associate fingerprints with the binary to ensure data integrity and versioning. For details, see [SymGraphService HTTP Client](#7.1).

Sources:
- [src/services/symgraph_service.py:89-108]()
- [src/services/symgraph_service.py:17-20]()
- [src/services/symgraph_service.py:147-154]()
- [src/services/symgraph_service.py:156-165]()
- [src/services/symgraph_service.py:59-87]()
- [src/controllers/symgraph_controller.py:178-183]()

## Sync Workers and Conflict Resolution

Synchronization operations with SymGraph are performed asynchronously using dedicated worker threads, all inheriting from `QThread` [src/controllers/symgraph_controller.py:48-73](). This prevents the IDA Pro UI from freezing during potentially long-running network operations. The `SymGraphController` [src/controllers/symgraph_controller.py:3-7]() orchestrates these workers:

-   `QueryWorker` [src/controllers/symgraph_controller.py:75-99](): Fetches binary information and available revisions from SymGraph.
-   `UploadWorker` [src/controllers/symgraph_controller.py:101-126](): Handles the upload of the raw binary file.
-   `PushWorker` [src/controllers/symgraph_controller.py:128-194](): Pushes local symbols, documents, and graph data to SymGraph. It supports different `PushScope`s [src/services/models/symgraph_models.py:21-24]() (e.g., `FULL_BINARY` or `CURRENT_FUNCTION`) and can ensure the binary is uploaded first if needed [src/controllers/symgraph_controller.py:168-176]().
-   `PullPreviewWorker` [src/controllers/symgraph_controller.py:196-260](): Retrieves a preview of remote changes, identifying `ConflictEntry`s [src/services/models/symgraph_models.py:301-317]() and their `ConflictAction`s [src/services/models/symgraph_models.py:13-18]() (e.g., `NEW`, `CONFLICT`, `SAME`, `LOCAL_ONLY`).
-   `ApplySymbolsWorker` [src/controllers/symgraph_controller.py:262-300](): Applies selected remote changes to the local IDB, respecting user-defined merge policies.

Conflict resolution is a critical part of the pull process. When `PullPreviewWorker` identifies discrepancies, the `SymGraphTabView` [src/views/symgraph_tab_view.py:3-6]() presents these conflicts to the user, allowing them to choose actions for each entry. For details, see [Sync Workers and Conflict Resolution](#7.2).

Sources:
- [src/controllers/symgraph_controller.py:48-73]()
- [src/controllers/symgraph_controller.py:3-7]()
- [src/controllers/symgraph_controller.py:75-99]()
- [src/controllers/symgraph_controller.py:101-126]()
- [src/controllers/symgraph_controller.py:128-194]()
- [src/services/models/symgraph_models.py:21-24]()
- [src/controllers/symgraph_controller.py:168-176]()
- [src/controllers/symgraph_controller.py:196-260]()
- [src/services/models/symgraph_models.py:301-317]()
- [src/services/models/symgraph_models.py:13-18]()
- [src/controllers/symgraph_controller.py:262-300]()
- [src/views/symgraph_tab_view.py:3-6]()

## SymGraph Data Models and Tab View

The `symgraph_models` module [src/services/models/symgraph_models.py:1-6]() defines the Data Transfer Objects (DTOs) used for communication with the SymGraph API. These include `BinaryStats` [src/services/models/symgraph_models.py:73-114](), `BinaryRevision` [src/services/models/symgraph_models.py:138-162](), `Symbol` [src/services/models/symgraph_models.py:165-209](), `Document` [src/services/models/symgraph_models.py:320-344](), `GraphNode` [src/services/models/symgraph_models.py:347-371](), `GraphEdge` [src/services/models/symgraph_models.py:374-398](), and various result objects like `QueryResult` [src/services/models/symgraph_models.py:401-416]() and `PullPreviewResult` [src/services/models/symgraph_models.py:470-485](). These models include parsing logic (`from_dict` class methods) to convert raw API responses into structured Python objects.

The `SymGraphTabView` [src/views/symgraph_tab_view.py:39-40]() provides the user interface within IDA Pro for interacting with SymGraph. It features an overview section displaying local and remote binary status [src/views/symgraph_tab_view.py:93-175](), and separate tabs for "Import From SymGraph" and "Publish To SymGraph" [src/views/symgraph_tab_view.py:87-88](). The view uses signals to communicate user actions (e.g., `query_requested`, `push_execute_requested`) to the `SymGraphController` [src/views/symgraph_tab_view.py:50-59](). It also displays preview tables for symbols, documents, and graph data, allowing users to review changes before applying or pushing them. For details, see [SymGraph Data Models and Tab View](#7.3).

### SymGraph Data Flow Diagram

```mermaid
graph TD
    subgraph "IDA Pro (Local)"
        A[SymGraphTabView] -- "User Actions (Signals)" --> B(SymGraphController);
        B -- "Extract Local Data" --> C(IDA API);
        B -- "Read/Write Local DB" --> D(analysis_db_service);
        B -- "Read/Write Graph Store" --> E(GraphStore);
        B -- "Get Binary Hash" --> F(get_binary_hash);
        B -- "Get Settings" --> G(settings_service);
    end

    subgraph "IDAssist Services"
        H[SymGraphService] -- "API Calls" --> I(SymGraph Platform);
        B -- "Call API Methods" --> H;
    end

    subgraph "SymGraph Platform (Remote)"
        I[SymGraph API]
    end

    subgraph "Data Models"
        J(symgraph_models.Symbol)
        K(symgraph_models.Document)
        L(symgraph_models.GraphNode)
        M(symgraph_models.GraphEdge)
        N(symgraph_models.ConflictEntry)
        O(symgraph_models.QueryResult)
        P(symgraph_models.PushResult)
        Q(symgraph_models.PullPreviewResult)
    end

    H -- "Uses" --> J;
    H -- "Uses" --> K;
    H -- "Uses" --> L;
    H -- "Uses" --> M;
    H -- "Uses" --> N;
    H -- "Uses" --> O;
    H -- "Uses" --> P;
    H -- "Uses" --> Q;

    B -- "Processes" --> J;
    B -- "Processes" --> K;
    B -- "Processes" --> L;
    B -- "Processes" --> M;
    B -- "Processes" --> N;
    B -- "Processes" --> O;
    B -- "Processes" --> P;
    B -- "Processes" --> Q;

    A -- "Displays" --> O;
    A -- "Displays" --> N;
    A -- "Displays" --> P;
    A -- "Displays" --> Q;

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
    style Q fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [src/services/models/symgraph_models.py:1-6]()
- [src/services/models/symgraph_models.py:73-114]()
- [src/services/models/symgraph_models.py:138-162]()
- [src/services/models/symgraph_models.py:165-209]()
- [src/services/models/symgraph_models.py:320-344]()
- [src/services/models/symgraph_models.py:347-371]()
- [src/services/models/symgraph_models.py:374-398]()
- [src/services/models/symgraph_models.py:401-416]()
- [src/services/models/symgraph_models.py:470-485]()
- [src/views/symgraph_tab_view.py:39-40]()
- [src/views/symgraph_tab_view.py:93-175]()
- [src/views/symgraph_tab_view.py:87-88]()
- [src/views/symgraph_tab_view.py:50-59]()

---

# Page: SymGraphService HTTP Client

# SymGraphService HTTP Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/symgraph_controller.py](src/controllers/symgraph_controller.py)
- [src/services/streaming/streaming_renderer.py](src/services/streaming/streaming_renderer.py)
- [src/services/symgraph_service.py](src/services/symgraph_service.py)

</details>



This page details the `SymGraphService` HTTP client, which facilitates communication between IDAssist and the remote SymGraph platform. It covers the REST endpoints used, authentication mechanisms, TLS handling, chunked data transfer for large payloads, management of binary revisions and fingerprints, and the process of building conflict entries during synchronization.

## SymGraphService Overview

The `SymGraphService` [src/services/symgraph_service.py:90-96]() acts as the primary interface for all SymGraph API interactions. It is implemented as a singleton [src/services/symgraph_service.py:101-107]() to ensure a single, consistent point of access to the SymGraph backend. This service handles network requests, authentication, error handling, and data serialization/deserialization for various SymGraph operations.

```mermaid
classDiagram
    direction LR
    class SymGraphService {
        +base_url: str
        +web_url: str
        +api_key: Optional[str]
        +has_api_key: bool
        -_get_headers(authenticated: bool) Dict[str, str]
        -_check_httpx()
        -_check_auth()
        -_is_private_network() bool
        -_client_kwargs(timeout: float) Dict
        +query_binary(...) QueryResult
        +upload_binary(...) BinaryUploadResult
        +create_binary_revision(...) BinaryRevision
        +update_binary_metadata(...)
        +push_symbols(...) PushResult
        +push_documents(...) PushResult
        +push_graph(...) PushResult
        +pull_symbols(...) List[Symbol]
        +pull_documents(...) List[Document]
        +pull_graph(...) Tuple[List[GraphNode], List[GraphEdge]]
        +pull_preview(...) PullPreviewResult
        +get_binary_url(...) str
    }
    class SymGraphController {
        +query_symgraph()
        +upload_binary_to_symgraph()
        +push_to_symgraph()
        +pull_from_symgraph()
        +preview_pull_from_symgraph()
        +apply_symbols_from_pull()
    }
    class QueryWorker {
        +run()
    }
    class UploadWorker {
        +run()
    }
    class PushWorker {
        +run()
    }
    class PullPreviewWorker {
        +run()
    }
    class ApplySymbolsWorker {
        +run()
    }

    SymGraphService <.. SymGraphController : "uses"
    SymGraphService <.. QueryWorker : "calls"
    SymGraphService <.. UploadWorker : "calls"
    SymGraphService <.. PushWorker : "calls"
    SymGraphService <.. PullPreviewWorker : "calls"
    SymGraphService <.. ApplySymbolsWorker : "calls"
```
**Diagram Title: SymGraph Service and Worker Interactions**
Sources:
- [src/services/symgraph_service.py:90-96]()
- [src/services/symgraph_service.py:101-107]()
- [src/controllers/symgraph_controller.py:75-99]()
- [src/controllers/symgraph_controller.py:101-127]()
- [src/controllers/symgraph_controller.py:129-159]()
- [src/controllers/symgraph_controller.py:205-229]()
- [src/controllers/symgraph_controller.py:231-255]()

## REST Endpoints and Data Flow

The `SymGraphService` interacts with several REST endpoints on the SymGraph platform. All communication is asynchronous, leveraging the `httpx` library [src/services/symgraph_service.py:17-20]().

### Binary Query (`/api/v1/binaries/{sha256}`)

The `query_binary` method [src/services/symgraph_service.py:201-229]() retrieves information about a binary, including its existence, basic statistics, and available revisions.

- **Endpoint:** `GET /api/v1/binaries/{sha256}`
- **Parameters:** `sha256` (path), `include_versions` (query)
- **Response:** `QueryResult` object [src/services/models/symgraph_models.py:100-106]() containing `BinaryStats` [src/services/models/symgraph_models.py:20-26]() and a list of `BinaryRevision` [src/services/models/symgraph_models.py:28-34]() objects.
- **Usage:** Initiated by `QueryWorker` [src/controllers/symgraph_controller.py:75-99]() when the user requests to query SymGraph for a binary.

### Binary Upload (`/api/v1/binaries/upload`)

The `upload_binary` method [src/services/symgraph_service.py:231-259]() uploads the raw bytes of a binary. This is typically done before pushing symbols or graph data if the binary doesn't already exist on the platform.

- **Endpoint:** `POST /api/v1/binaries/upload`
- **Payload:** `multipart/form-data` with `file` (binary bytes) and `filename`.
- **Response:** `BinaryUploadResult` object [src/services/models/symgraph_models.py:95-98]() containing the SHA256 hash of the uploaded binary.
- **Usage:** Handled by `UploadWorker` [src/controllers/symgraph_controller.py:101-127]() or as part of the `PushWorker` [src/controllers/symgraph_controller.py:168-175]() if `ensure_binary_upload` is true.

### Create Binary Revision (`/api/v1/binaries/{sha256}/revisions`)

The `create_binary_revision` method [src/services/symgraph_service.py:261-280]() creates a new revision for a given binary, which acts as a container for symbols, documents, and graph data.

- **Endpoint:** `POST /api/v1/binaries/{sha256}/revisions`
- **Payload:** JSON with `visibility` (e.g., "public", "private").
- **Response:** `BinaryRevision` object [src/services/models/symgraph_models.py:28-34]() representing the newly created revision.
- **Usage:** Called by `PushWorker` [src/controllers/symgraph_controller.py:178-183]() before pushing any data.

### Update Binary Metadata (`/api/v1/binaries/{sha256}/metadata`)

The `update_binary_metadata` method [src/services/symgraph_service.py:282-299]() allows updating arbitrary metadata associated with a binary.

- **Endpoint:** `PATCH /api/v1/binaries/{sha256}/metadata`
- **Payload:** JSON dictionary of metadata.
- **Usage:** Called by `PushWorker` [src/controllers/symgraph_controller.py:187-192]() to update metadata during a push operation.

### Push Symbols (`/api/v1/binaries/{sha256}/revisions/{revision_id}/symbols`)

The `push_symbols` method [src/services/symgraph_service.py:301-334]() sends a list of `Symbol` objects to a specific binary revision. This operation supports chunked transfer for large symbol sets.

- **Endpoint:** `POST /api/v1/binaries/{sha256}/revisions/{revision_id}/symbols`
- **Payload:** JSON array of `Symbol` objects [src/services/models/symgraph_models.py:36-44]().
- **Response:** `PushResult` object [src/services/models/symgraph_models.py:90-93]() indicating success.
- **Usage:** Called by `PushWorker` [src/controllers/symgraph_controller.py:194-194]() (implied, not shown in provided code) to push symbols.

### Push Documents (`/api/v1/binaries/{sha256}/revisions/{revision_id}/documents`)

The `push_documents` method [src/services/symgraph_service.py:336-369]() sends a list of `Document` objects to a specific binary revision, also supporting chunked transfer.

- **Endpoint:** `POST /api/v1/binaries/{sha256}/revisions/{revision_id}/documents`
- **Payload:** JSON array of `Document` objects [src/services/models/symgraph_models.py:80-88]().
- **Response:** `PushResult` object [src/services/models/symgraph_models.py:90-93]().
- **Usage:** Called by `PushWorker` (implied, not shown in provided code) to push documents.

### Push Graph (`/api/v1/binaries/{sha256}/revisions/{revision_id}/graph`)

The `push_graph` method [src/services/symgraph_service.py:371-404]() sends graph data (nodes and edges) to a specific binary revision, supporting chunked transfer.

- **Endpoint:** `POST /api/v1/binaries/{sha256}/revisions/{revision_id}/graph`
- **Payload:** JSON object containing `nodes` (array of `GraphNode` [src/services/models/symgraph_models.py:46-54]()) and `edges` (array of `GraphEdge` [src/services/models/symgraph_models.py:56-64]()).
- **Response:** `PushResult` object [src/services/models/symgraph_models.py:90-93]().
- **Usage:** Called by `PushWorker` (implied, not shown in provided code) to push graph data.

### Pull Symbols (`/api/v1/binaries/{sha256}/revisions/{revision_id}/symbols`)

The `pull_symbols` method [src/services/symgraph_service.py:406-430]() retrieves symbols for a given binary revision.

- **Endpoint:** `GET /api/v1/binaries/{sha256}/revisions/{revision_id}/symbols`
- **Response:** List of `Symbol` objects [src/services/models/symgraph_models.py:36-44]().
- **Usage:** Used during the pull preview and apply operations.

### Pull Documents (`/api/v1/binaries/{sha256}/revisions/{revision_id}/documents`)

The `pull_documents` method [src/services/symgraph_service.py:432-456]() retrieves documents for a given binary revision.

- **Endpoint:** `GET /api/v1/binaries/{sha256}/revisions/{revision_id}/documents`
- **Response:** List of `Document` objects [src/services/models/symgraph_models.py:80-88]().
- **Usage:** Used during the pull preview and apply operations.

### Pull Graph (`/api/v1/binaries/{sha256}/revisions/{revision_id}/graph`)

The `pull_graph` method [src/services/symgraph_service.py:458-482]() retrieves graph data (nodes and edges) for a given binary revision.

- **Endpoint:** `GET /api/v1/binaries/{sha256}/revisions/{revision_id}/graph`
- **Response:** Tuple containing a list of `GraphNode` [src/services/models/symgraph_models.py:46-54]() and a list of `GraphEdge` [src/services/models/symgraph_models.py:56-64]().
- **Usage:** Used during the pull preview and apply operations.

### Pull Preview (`/api/v1/binaries/{sha256}/revisions/{revision_id}/preview`)

The `pull_preview` method [src/services/symgraph_service.py:484-510]() provides a preview of changes that would occur if a specific revision were applied, including conflict detection.

- **Endpoint:** `GET /api/v1/binaries/{sha256}/revisions/{revision_id}/preview`
- **Parameters:** `local_symbols_fingerprint`, `local_documents_fingerprint`, `local_graph_fingerprint` (query parameters for conflict detection).
- **Response:** `PullPreviewResult` object [src/services/models/symgraph_models.py:108-114]() containing lists of `ConflictEntry` [src/services/models/symgraph_models.py:116-123]() objects.
- **Usage:** Initiated by `PullPreviewWorker` [src/controllers/symgraph_controller.py:205-229]() to show potential conflicts to the user.

Sources:
- [src/services/symgraph_service.py:201-229]()
- [src/services/symgraph_service.py:231-259]()
- [src/services/symgraph_service.py:261-280]()
- [src/services/symgraph_service.py:282-299]()
- [src/services/symgraph_service.py:301-334]()
- [src/services/symgraph_service.py:336-369]()
- [src/services/symgraph_service.py:371-404]()
- [src/services/symgraph_service.py:406-430]()
- [src/services/symgraph_service.py:432-456]()
- [src/services/symgraph_service.py:458-482]()
- [src/services/symgraph_service.py:484-510]()
- [src/services/models/symgraph_models.py:20-26]()
- [src/services/models/symgraph_models.py:28-34]()
- [src/services/models/symgraph_models.py:36-44]()
- [src/services/models/symgraph_models.py:46-54]()
- [src/services/models/symgraph_models.py:56-64]()
- [src/services/models/symgraph_models.py:80-88]()
- [src/services/models/symgraph_models.py:90-93]()
- [src/services/models/symgraph_models.py:95-98]()
- [src/services/models/symgraph_models.py:100-106]()
- [src/services/models/symgraph_models.py:108-114]()
- [src/services/models/symgraph_models.py:116-123]()
- [src/controllers/symgraph_controller.py:75-99]()
- [src/controllers/symgraph_controller.py:101-127]()
- [src/controllers/symgraph_controller.py:168-175]()
- [src/controllers/symgraph_controller.py:178-183]()
- [src/controllers/symgraph_controller.py:187-192]()
- [src/controllers/symgraph_controller.py:194-194]()
- [src/controllers/symgraph_controller.py:205-229]()

## Authentication Headers

All authenticated requests to the SymGraph API require an API key. The `_get_headers` method [src/services/symgraph_service.py:156-165]() constructs the necessary HTTP headers. If `authenticated` is `True` and an API key is configured via `settings_service.get_symgraph_api_key()` [src/services/symgraph_service.py:147-149](), an `X-API-Key` header is added. If no API key is present for an authenticated request, a `SymGraphAuthError` [src/services/symgraph_service.py:173-175]() is raised.

Sources:
- [src/services/symgraph_service.py:147-149]()
- [src/services/symgraph_service.py:156-165]()
- [src/services/symgraph_service.py:173-175]()

## TLS Handling

The `SymGraphService` automatically handles TLS verification. For private network addresses (e.g., `localhost`, RFC 1918 ranges), TLS verification is disabled by setting `verify=False` in the `httpx` client configuration [src/services/symgraph_service.py:195-199](). This is determined by the `_is_private_network` method [src/services/symgraph_service.py:177-193](), which parses the `base_url` and checks against common private IP ranges. This allows for easier local development and deployment without requiring valid TLS certificates for internal services.

Sources:
- [src/services/symgraph_service.py:177-193]()
- [src/services/symgraph_service.py:195-199]()

## Chunked Push/Import

To handle potentially large datasets (symbols, documents, graph nodes/edges), the `SymGraphService` implements chunked data transfer for push operations. Methods like `_push_data_in_chunks` [src/services/symgraph_service.py:512-547]() are used internally by `push_symbols`, `push_documents`, and `push_graph`. This method iterates through the provided data, splits it into chunks of a predefined size (`_CHUNK_SIZE`), and sends each chunk as a separate HTTP request. This prevents excessively large single requests and improves reliability over unstable networks.

Sources:
- [src/services/symgraph_service.py:512-547]()

## Binary Revisions

SymGraph supports versioning of analysis data through "binary revisions." When pushing data, a new `BinaryRevision` [src/services/models/symgraph_models.py:28-34]() is typically created first via `create_binary_revision` [src/services/symgraph_service.py:261-280](). This revision then serves as the target for subsequent `push_symbols`, `push_documents`, and `push_graph` operations. This allows multiple sets of analysis data to be associated with a single binary, enabling tracking of changes and different analysis perspectives.

Sources:
- [src/services/models/symgraph_models.py:28-34]()
- [src/services/symgraph_service.py:261-280]()

## Fingerprints

Fingerprints are used to efficiently detect changes and identify conflicts between local and remote data. For pull preview operations, the client sends fingerprints of its current local state (symbols, documents, graph) to the SymGraph server [src/services/symgraph_service.py:484-510](). The server then compares these fingerprints with the target revision's data to determine what has changed and what conflicts exist.

The `PushWorker` also accepts `fingerprints` as an optional argument [src/controllers/symgraph_controller.py:153](), which are a list of `{'type': str, 'value': str}` dictionaries. These can be used to associate external identifiers or hashes with the pushed data.

Sources:
- [src/services/symgraph_service.py:484-510]()
- [src/controllers/symgraph_controller.py:153]()

## Conflict Entry Building

During a pull preview, the SymGraph server returns a `PullPreviewResult` [src/services/models/symgraph_models.py:108-114]() which contains lists of `ConflictEntry` objects [src/services/models/symgraph_models.py:116-123](). Each `ConflictEntry` describes a potential conflict, such as a local modification that would be overwritten by the remote data, or a remote change that would conflict with a local default name.

The `is_default_name` function [src/services/symgraph_service.py:52-57]() is crucial for conflict detection. It uses a set of regular expressions (`DEFAULT_NAME_PATTERNS` [src/services/symgraph_service.py:35-49]()) to identify automatically generated symbol names (e.g., `sub_12345`, `FUN_ABCDE`). When a remote symbol has a user-defined name and the local symbol at the same address has a default name, this is typically considered a "remote wins" scenario, as the user-defined name is more valuable. Conversely, if both local and remote have user-defined names, it's a true conflict requiring user intervention.

```mermaid
flowchart TD
    A[IDAssist User Initiates Pull Preview] --> B{SymGraphController.preview_pull_from_symgraph};
    B --> C[PullPreviewWorker];
    C --> D{symgraph_service.pull_preview(sha256, local_fingerprints)};
    D -- HTTP GET --> E[SymGraph Server];
    E -- Compares fingerprints & local data --> F[Generates ConflictEntry list];
    F -- HTTP Response (PullPreviewResult) --> D;
    D --> C;
    C --> G[PullPreviewWorker.pull_preview_complete Signal];
    G --> H{SymGraphController.handle_pull_preview_complete};
    H --> I[SymGraphTabView Updates UI with Conflicts];

    subgraph Conflict Entry Building (Server-side logic, informed by client fingerprints)
        J[Local Symbol Name] -- is_default_name() --> K{Is Default?};
        L[Remote Symbol Name] -- is_default_name() --> M{Is Default?};
        K -- Yes --> N{Local Default, Remote User-Defined?};
        M -- No --> N;
        N -- Yes --> O[Suggest Remote Wins];
        K -- No --> P{Local User-Defined, Remote User-Defined?};
        M -- No --> P;
        P -- Yes --> Q[Suggest Manual Merge/Conflict];
        Q --> F;
        O --> F;
    end
```
**Diagram Title: Pull Preview and Conflict Detection Flow**
Sources:
- [src/services/symgraph_service.py:35-49]()
- [src/services/symgraph_service.py:52-57]()
- [src/services/symgraph_service.py:484-510]()
- [src/services/models/symgraph_models.py:108-114]()
- [src/services/models/symgraph_models.py:116-123]()
- [src/controllers/symgraph_controller.py:205-229]()

Sources:
- [src/services/symgraph_service.py:35-49]()
- [src/services/symgraph_service.py:52-57]()
- [src/services/symgraph_service.py:484-510]()
- [src/services/models/symgraph_models.py:108-114]()
- [src/services/models/symgraph_models.py:116-123]()

---

# Page: Sync Workers and Conflict Resolution

# Sync Workers and Conflict Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/symgraph_controller.py](src/controllers/symgraph_controller.py)
- [src/services/models/symgraph_models.py](src/services/models/symgraph_models.py)
- [src/services/streaming/streaming_renderer.py](src/services/streaming/streaming_renderer.py)
- [src/services/symgraph_service.py](src/services/symgraph_service.py)
- [src/views/symgraph_tab_view.py](src/views/symgraph_tab_view.py)

</details>



This page details the worker threads used by the `SymGraphController` for interacting with the SymGraph platform, including querying, uploading, pushing, and pulling data. It also covers the mechanisms for conflict resolution, push scopes, and merge policies that govern how local and remote changes are reconciled.

## SymGraphController Worker Threads

The `SymGraphController` orchestrates interactions with the SymGraph backend, offloading network operations and potentially long-running tasks to dedicated worker threads to maintain UI responsiveness. These workers are `QThread` subclasses, allowing them to run asynchronous operations in a separate event loop.

### AsyncWorker
The `AsyncWorker` [src/controllers/symgraph_controller.py:48-74]() is a generic base class for running any `asyncio` coroutine in a new event loop on a separate thread. It emits `finished` and `error` signals upon completion or failure, respectively. This provides a flexible way to execute asynchronous SymGraph service calls without blocking the main IDA Pro UI thread.

Sources:
* [src/controllers/symgraph_controller.py:48-74]()

### QueryWorker
The `QueryWorker` [src/controllers/symgraph_controller.py:75-99]() is responsible for querying the SymGraph platform for information about a specific binary, identified by its SHA256 hash. It uses `symgraph_service.query_binary()` [src/controllers/symgraph_controller.py:91-91]() to fetch `QueryResult` [src/services/models/symgraph_models.py:300-317]() objects, which include binary statistics and available revisions.

Sources:
* [src/controllers/symgraph_controller.py:75-99]()
* [src/services/models/symgraph_models.py:300-317]()

### UploadWorker
The `UploadWorker` [src/controllers/symgraph_controller.py:101-127]() handles the upload of raw binary files to SymGraph. This is typically done when a binary is not yet known to the SymGraph platform. It calls `symgraph_service.upload_binary()` [src/controllers/symgraph_controller.py:119-119]() and emits `upload_complete` or `upload_error` signals.

Sources:
* [src/controllers/symgraph_controller.py:101-127]()

### PushWorker
The `PushWorker` [src/controllers/symgraph_controller.py:129-2051]() is a complex worker responsible for pushing local analysis data (symbols, documents, graph data) to SymGraph. It can optionally ensure the raw binary is uploaded first if `ensure_binary_upload` is set to `True` [src/controllers/symgraph_controller.py:168-176]().

The push process involves:
1.  **Optional Binary Upload**: If `ensure_binary_upload` is true, it uploads the raw binary using `symgraph_service.upload_binary()` [src/controllers/symgraph_controller.py:171-171]().
2.  **Create Binary Revision**: If symbols or graph data are being pushed, it creates a new binary revision using `symgraph_service.create_binary_revision()` [src/controllers/symgraph_controller.py:179-183]().
3.  **Update Binary Metadata**: If `binary_metadata` is provided, it updates the binary's metadata via `symgraph_service.update_binary_metadata()` [src/controllers/symgraph_controller.py:188-192]().
4.  **Push Symbols**: Symbols are pushed in chunks using `symgraph_service.push_symbols()` [src/controllers/symgraph_controller.py:194-194]().
5.  **Push Documents**: Documents are pushed using `symgraph_service.push_documents()` [src/controllers/symgraph_controller.py:200-200]().
6.  **Push Graph Data**: Graph nodes and edges are pushed using `symgraph_service.push_graph_data()` [src/controllers/symgraph_controller.py:206-206]().

Sources:
* [src/controllers/symgraph_controller.py:129-2051]()
* [src/controllers/symgraph_controller.py:168-176]()
* [src/controllers/symgraph_controller.py:171-171]()
* [src/controllers/symgraph_controller.py:179-183]()
* [src/controllers/symgraph_controller.py:188-192]()
* [src/controllers/symgraph_controller.py:194-194]()
* [src/controllers/symgraph_controller.py:200-200]()
* [src/controllers/symgraph_controller.py:206-206]()

### PullPreviewWorker
The `PullPreviewWorker` [src/controllers/symgraph_controller.py:219-243]() fetches a preview of changes that would be applied if a pull operation were executed. It calls `symgraph_service.pull_preview()` [src/controllers/symgraph_controller.py:233-233]() to get a `PullPreviewResult` [src/services/models/symgraph_models.py:340-354]() which contains `ConflictEntry` [src/services/models/symgraph_models.py:356-370]() objects detailing the differences between local and remote states.

Sources:
* [src/controllers/symgraph_controller.py:219-243]()
* [src/controllers/symgraph_controller.py:233-233]()
* [src/services/models/symgraph_models.py:340-354]()
* [src/services/models/symgraph_models.py:356-370]()

### ApplySymbolsWorker
The `ApplySymbolsWorker` [src/controllers/symgraph_controller.py:245-299]() is responsible for applying selected symbols from a `PullPreviewResult` to the local IDA Pro database. This worker operates on a list of `ConflictEntry` objects and applies changes based on the `ConflictAction` [src/services/models/symgraph_models.py:13-19]() and the chosen merge policy.

The application logic involves:
*   **Renaming functions/data**: `ida_name.set_name()` [src/controllers/symgraph_controller.py:274-274]()
*   **Applying types**: `ida_typeinf.apply_type()` [src/controllers/symgraph_controller.py:278-278]()
*   **Adding comments**: `idc.set_cmt()` [src/controllers/symgraph_controller.py:282-282]()
*   **Adding documents**: `analysis_db_service.add_document()` [src/controllers/symgraph_controller.py:286-286]()
*   **Adding graph nodes/edges**: `GraphStore.add_node()` and `GraphStore.add_edge()` [src/controllers/symgraph_controller.py:290-291]()

All IDA database modifications are wrapped in `execute_on_main_thread()` [src/ida_compat.py:32-32]() to ensure thread safety.

Sources:
* [src/controllers/symgraph_controller.py:245-299]()
* [src/services/models/symgraph_models.py:13-19]()
* [src/controllers/symgraph_controller.py:274-274]()
* [src/controllers/symgraph_controller.py:278-278]()
* [src/controllers/symgraph_controller.py:282-282]()
* [src/controllers/symgraph_controller.py:286-286]()
* [src/controllers/symgraph_controller.py:290-291]()
* [src/ida_compat.py:32-32]()

### Worker Thread Diagram

```mermaid
graph TD
    A[SymGraphController] --> B{AsyncWorker Base};
    B --> C[QueryWorker];
    B --> D[UploadWorker];
    B --> E[PushWorker];
    B --> F[PullPreviewWorker];
    B --> G[ApplySymbolsWorker];

    C -- "sha256" --> CS[symgraph_service.query_binary()];
    CS -- "QueryResult" --> C;

    D -- "filename, bytes" --> DS[symgraph_service.upload_binary()];
    DS -- "BinaryUploadResult" --> D;

    E -- "sha256, symbols, docs, graph" --> ES1[symgraph_service.upload_binary()];
    E -- "sha256, visibility" --> ES2[symgraph_service.create_binary_revision()];
    E -- "sha256, metadata" --> ES3[symgraph_service.update_binary_metadata()];
    E -- "sha256, symbols" --> ES4[symgraph_service.push_symbols()];
    E -- "sha256, docs" --> ES5[symgraph_service.push_documents()];
    E -- "sha256, graph" --> ES6[symgraph_service.push_graph_data()];
    ES1 & ES2 & ES3 & ES4 & ES5 & ES6 -- "PushResult" --> E;

    F -- "sha256, revision, policy" --> FS[symgraph_service.pull_preview()];
    FS -- "PullPreviewResult" --> F;

    G -- "ConflictEntry list, policy" --> GS1[execute_on_main_thread(ida_name.set_name)];
    G --> GS2[execute_on_main_thread(ida_typeinf.apply_type)];
    G --> GS3[execute_on_main_thread(idc.set_cmt)];
    G --> GS4[execute_on_main_thread(analysis_db_service.add_document)];
    G --> GS5[execute_on_main_thread(GraphStore.add_node/edge)];
    GS1 & GS2 & GS3 & GS4 & GS5 -- "Success/Error" --> G;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:1px
    style D fill:#ccf,stroke:#333,stroke-width:1px
    style E fill:#ccf,stroke:#333,stroke-width:1px
    style F fill:#ccf,stroke:#333,stroke-width:1px
    style G fill:#ccf,stroke:#333,stroke-width:1px
```
Title: SymGraphController Worker Threads
Sources:
* [src/controllers/symgraph_controller.py:48-299]()
* [src/services/symgraph_service.py:1-1215]()
* [src/services/analysis_db_service.py:1-1]()
* [src/services/graphrag/graph_store.py:1-1]()
* [src/ida_compat.py:32-32]()

## Conflict Resolution

When pulling data from SymGraph, conflicts can arise if local changes overlap with remote changes. The `PullPreviewResult` [src/services/models/symgraph_models.py:340-354]() contains a list of `ConflictEntry` [src/services/models/symgraph_models.py:356-370]() objects, each describing a potential conflict.

### ConflictAction Enum
The `ConflictAction` enum [src/services/models/symgraph_models.py:13-19]() defines the type of conflict for a given symbol or data point:
*   `NEW`: The item exists remotely but not locally.
*   `CONFLICT`: The item exists both locally and remotely, but with different values.
*   `SAME`: The item exists both locally and remotely with identical values.
*   `LOCAL_ONLY`: The item exists locally but not remotely (not directly handled by `PullPreviewResult` but relevant for push scenarios).

Sources:
* [src/services/models/symgraph_models.py:13-19]()
* [src/services/models/symgraph_models.py:340-354]()
* [src/services/models/symgraph_models.py:356-370]()

### Merge Policies

The `SymGraphTabView` [src/views/symgraph_tab_view.py:60-63]() defines several merge policies that dictate how conflicts are resolved when applying remote changes:
*   `MERGE_POLICY_UPSERT`: This is the default policy. It will insert new remote items and update existing local items with remote values.
*   `MERGE_POLICY_PREFER_LOCAL`: This policy will insert new remote items but will not overwrite existing local items that have different values. Local changes are preserved.
*   `MERGE_POLICY_REPLACE`: This policy will replace all local items with their remote counterparts, effectively discarding local changes for conflicting items.

The `ApplySymbolsWorker` [src/controllers/symgraph_controller.py:245-299]() takes the selected merge policy into account when processing `ConflictEntry` objects. For example, if `MERGE_POLICY_PREFER_LOCAL` is chosen, a `CONFLICT` entry for a symbol will be skipped if the local symbol is not a default name (i.e., it has been manually renamed).

Sources:
* [src/views/symgraph_tab_view.py:60-63]()
* [src/controllers/symgraph_controller.py:245-299]()

## Push Scopes

The `PushScope` enum [src/services/models/symgraph_models.py:21-24]() defines the granularity of data to be pushed to SymGraph:
*   `FULL_BINARY`: Pushes all relevant analysis data (symbols, documents, graph) for the entire binary.
*   `CURRENT_FUNCTION`: Pushes analysis data only for the currently focused function in IDA Pro. This allows for more granular updates.

The `SymGraphController` [src/controllers/symgraph_controller.py:301-301]() uses this scope to determine which data to extract from the local IDA database before initiating a `PushWorker` [src/controllers/symgraph_controller.py:129-2051]() operation.

Sources:
* [src/services/models/symgraph_models.py:21-24]()
* [src/controllers/symgraph_controller.py:301-301]()
* [src/controllers/symgraph_controller.py:129-2051]()

## Data Flow for Sync Operations

```mermaid
graph TD
    subgraph "IDA Pro UI Thread"
        A[SymGraphTabView] --> B{User Action: Refresh/Push/Pull};
        B -- "query_requested()" --> C[SymGraphController];
        B -- "push_execute_requested()" --> C;
        B -- "pull_preview_requested()" --> C;
        B -- "apply_selected_requested()" --> C;
    end

    subgraph "Worker Threads (QThread)"
        C -- "start QueryWorker" --> QW[QueryWorker];
        C -- "start UploadWorker" --> UW[UploadWorker];
        C -- "start PushWorker" --> PW[PushWorker];
        C -- "start PullPreviewWorker" --> PPW[PullPreviewWorker];
        C -- "start ApplySymbolsWorker" --> ASW[ApplySymbolsWorker];
    end

    subgraph "SymGraphService (Asyncio Event Loop)"
        QW --> QS[symgraph_service.query_binary()];
        UW --> US[symgraph_service.upload_binary()];
        PW --> PS[symgraph_service.push_*()];
        PPW --> PPS[symgraph_service.pull_preview()];
    end

    subgraph "IDA Pro Main Thread (via execute_on_main_thread)"
        ASW -- "ConflictEntry list, Merge Policy" --> AM[Apply Modifications];
        AM --> IDA_NAME[ida_name.set_name];
        AM --> IDA_TYPE[ida_typeinf.apply_type];
        AM --> IDA_CMT[idc.set_cmt];
        AM --> ADB[analysis_db_service.add_document];
        AM --> GS[GraphStore.add_node/edge];
    end

    QS -- "QueryResult" --> QW;
    US -- "BinaryUploadResult" --> UW;
    PS -- "PushResult" --> PW;
    PPS -- "PullPreviewResult" --> PPW;

    QW -- "query_complete(QueryResult)" --> C;
    UW -- "upload_complete(BinaryUploadResult)" --> C;
    PW -- "push_complete(PushResult)" --> C;
    PPW -- "pull_preview_complete(PullPreviewResult)" --> C;
    ASW -- "apply_complete()" --> C;

    C -- "update_status_labels()" --> A;
    C -- "update_preview_tables()" --> A;
    C -- "show_message_box()" --> A;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style QW fill:#ccf,stroke:#333,stroke-width:1px
    style UW fill:#ccf,stroke:#333,stroke-width:1px
    style PW fill:#ccf,stroke:#333,stroke-width:1px
    style PPW fill:#ccf,stroke:#333,stroke-width:1px
    style ASW fill:#ccf,stroke:#333,stroke-width:1px
    style QS fill:#eef,stroke:#333,stroke-width:1px
    style US fill:#eef,stroke:#333,stroke-width:1px
    style PS fill:#eef,stroke:#333,stroke-width:1px
    style PPS fill:#eef,stroke:#333,stroke-width:1px
    style AM fill:#efe,stroke:#333,stroke-width:1px
    style IDA_NAME fill:#efe,stroke:#333,stroke-width:1px
    style IDA_TYPE fill:#efe,stroke:#333,stroke-width:1px
    style IDA_CMT fill:#efe,stroke:#333,stroke-width:1px
    style ADB fill:#efe,stroke:#333,stroke-width:1px
    style GS fill:#efe,stroke:#333,stroke-width:1px
```
Title: SymGraph Sync Data Flow
Sources:
* [src/controllers/symgraph_controller.py:1-2051]()
* [src/views/symgraph_tab_view.py:1-1422]()
* [src/services/symgraph_service.py:1-1215]()
* [src/ida_compat.py:32-32]()
* [src/services/analysis_db_service.py:1-1]()
* [src/services/graphrag/graph_store.py:1-1]()

---

# Page: SymGraph Data Models and Tab View

# SymGraph Data Models and Tab View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [docs/tabs/settings-tab.md](docs/tabs/settings-tab.md)
- [docs/tabs/symgraph-tab.md](docs/tabs/symgraph-tab.md)
- [src/services/models/symgraph_models.py](src/services/models/symgraph_models.py)
- [src/views/symgraph_tab_view.py](src/views/symgraph_tab_view.py)

</details>



This page details the data transfer objects (DTOs) and parsing logic used for SymGraph integration, as well as the implementation of the `SymGraphTabView` which handles the import and publish pipelines, signals, and preview tables for SymGraph operations.

## SymGraph Data Models

The `symgraph_models.py` module defines the data structures used to interact with the SymGraph API. These models are designed to be consistent with existing IDAssist model architecture patterns.

### Enums

Several enumerations define key concepts for SymGraph operations:

*   `ConflictAction`: Describes the status of a symbol during a pull operation, indicating whether it's `NEW`, `CONFLICT`, `SAME`, or `LOCAL_ONLY` [src/services/models/symgraph_models.py:13-19]().
*   `PushScope`: Specifies the scope of a push operation, either `FULL_BINARY` or `CURRENT_FUNCTION` [src/services/models/symgraph_models.py:22-25]().
*   `SymbolType`: Categorizes the type of symbol, such as `FUNCTION`, `VARIABLE`, `TYPE`, `STRUCT`, `ENUM`, or `COMMENT` [src/services/models/symgraph_models.py:28-35]().

Sources:
*   src/services/models/symgraph_models.py

### Data Transfer Objects (DTOs)

The module defines several `dataclass` objects to represent various SymGraph entities:

*   `BinaryStats`: Holds statistics about a binary in SymGraph, including symbol, function, graph node/edge counts, and last queried timestamp [src/services/models/symgraph_models.py:73-82](). It includes a `from_dict` class method to parse API responses, handling both nested and flat data formats [src/services/models/symgraph_models.py:84-102]().
*   `BinaryUploadResult`: Encapsulates the result of uploading a raw binary, including SHA256, binary ID, file size, and whether it was a new upload [src/services/models/symgraph_models.py:117-125]().
*   `BinaryRevision`: Represents metadata for an accessible binary revision, such as version, creation timestamp, visibility, and ownership [src/services/models/symgraph_models.py:140-145](). It provides a `display_label` property for UI presentation [src/services/models/symgraph_models.py:157-160]().
*   `Symbol`: Describes a single symbol from SymGraph, including its address, type, name, data type, content (for comments), confidence, provenance, and optional metadata [src/services/models/symgraph_models.py:164-174](). It has a `display_name` property to prioritize name over content for display [src/services/models/symgraph_models.py:190-196]().
*   `ConflictEntry`: Details a conflict detected during a pull preview, specifying the symbol, its local and remote values, and the `ConflictAction` [src/services/models/symgraph_models.py:212-220]().
*   `PullPreviewResult`: Aggregates the results of a pull preview, containing lists of `ConflictEntry` objects, documents, and graph data [src/services/models/symgraph_models.py:260-265]().
*   `PushPreviewResult`: Aggregates the results of a push preview, containing lists of symbols, documents, and graph data to be pushed [src/services/models/symgraph_models.py:279-283]().
*   `Document`: Represents a document associated with a binary, including its ID, title, content, type, and version [src/services/models/symgraph_models.py:297-303]().
*   `GraphData`: Stores graph-related information, such as node and edge counts, and a summary [src/services/models/symgraph_models.py:320-323]().
*   `BinaryDetails`: Provides comprehensive details about a binary, including its SHA256, ID, file size, storage status, and associated `BinaryStats` and `BinaryRevision` objects [src/services/models/symgraph_models.py:337-346]().
*   `SymGraphSettings`: Stores configuration for SymGraph, such as API URL and API key [src/services/models/symgraph_models.py:360-363]().

### Parsing Utilities

Helper functions are provided for robust parsing of various data types from API responses:

*   `_parse_address(value: Any) -> int`: Safely parses an address, handling integers, hexadecimal strings, or `None` [src/services/models/symgraph_models.py:37-54]().
*   `_parse_int(value: Any, default: int = 0) -> int`: Safely parses an integer, handling various input types and providing a default value [src/services/models/symgraph_models.py:57-70]().

Sources:
*   src/services/models/symgraph_models.py

## SymGraph Tab View (`SymGraphTabView`)

The `SymGraphTabView` class [src/views/symgraph_tab_view.py:39-40]() is a `QWidget` that provides the user interface for interacting with the SymGraph service. It organizes functionality into "Status", "Import From SymGraph", and "Publish To SymGraph" sections.

### UI Structure

The tab is built using a `QVBoxLayout` and contains an overview section and a `QTabWidget` for the "Import" and "Publish" workflows [src/views/symgraph_tab_view.py:80-91]().

#### Overview Section

The overview section displays local and remote status information:

*   **Local Status**: Shows the current binary's name and SHA256 [src/views/symgraph_tab_view.py:99-126]().
*   **Remote Status**: Displays whether the binary exists in SymGraph, along with statistics (`BinaryStats`), latest revision, and accessible versions [src/views/symgraph_tab_view.py:128-175](). It includes controls for `Refresh`, `Upload Binary`, `Open in SymGraph`, and `Auto-refresh` [src/views/symgraph_tab_view.py:140-153]().

#### Import From SymGraph Tab

This tab allows users to preview and apply changes from a remote SymGraph revision.

*   **Configuration**: Users can select a `Source Revision`, choose `SymbolType` filters (Functions, Variables, Types, Comments), and decide whether to `Include Graph Data` [src/views/symgraph_tab_view.py:200-229](). Advanced filters include `Name Filter`, `Min Confidence`, and `Graph Merge` policy (`Upsert`, `Prefer Local`, `Replace`) [src/views/symgraph_tab_view.py:231-259]().
*   **Preview**: After clicking `Preview Import`, results are displayed in three sub-tabs:
    *   **Changes**: A `QTableWidget` showing `ConflictEntry` objects with address, type, local/remote names, and status. It supports filtering by `New`, `Conflicts`, `Unchanged`, and various selection actions [src/views/symgraph_tab_view.py:261-349]().
    *   **Documents**: Lists remote documents by title, size, date, and version [src/views/symgraph_tab_view.py:351-370]().
    *   **Graph**: Summarizes the remote graph payload [src/views/symgraph_tab_view.py:372-384]().
*   **Apply Actions**: Buttons for `Apply Recommended` (all new symbols) and `Apply Selected` (checked symbols and documents) [src/views/symgraph_tab_view.py:386-400]().

#### Publish To SymGraph Tab

This tab enables users to stage and publish local analysis to SymGraph.

*   **Configuration**: Users select a `PushScope` (`Current Function` or `Full Binary`), `Visibility` (`Public` or `Private`), and data classes to include (Functions, Variables, Types, Comments, Graph Data) [src/views/symgraph_tab_view.py:402-431](). An `Advanced Filters` section allows for a `Name Filter` [src/views/symgraph_tab_view.py:433-444]().
*   **Preview**: Clicking `Preview Publish` populates three sub-tabs:
    *   **Symbols**: A `QTableWidget` showing symbols to be published, with row-level selection [src/views/symgraph_tab_view.py:446-470]().
    *   **Documents**: Lists local documents marked for push, with row-level selection and `DOCUMENT_TYPE_OPTIONS` for categorization [src/views/symgraph_tab_view.py:472-500]().
    *   **Graph**: Summarizes the graph payload to be pushed [src/views/symgraph_tab_view.py:502-514]().
*   **Publish Action**: The `Publish Selected` button initiates the push operation [src/views/symgraph_tab_view.py:516-526]().

### Signals

`SymGraphTabView` emits several `Signal`s to communicate user actions to its controller:

*   `query_requested`: User clicked "Refresh" [src/views/symgraph_tab_view.py:50]().
*   `upload_binary_requested`: User clicked "Upload Binary" [src/views/symgraph_tab_view.py:51]().
*   `auto_refresh_changed(bool)`: Auto-refresh checkbox state changed [src/views/symgraph_tab_view.py:52]().
*   `open_binary_requested`: User clicked "Open in SymGraph" [src/views/symgraph_tab_view.py:53]().
*   `pull_preview_requested`: User clicked "Preview Import" [src/views/symgraph_tab_view.py:54]().
*   `apply_selected_requested(list)`: User clicked "Apply Selected" [src/views/symgraph_tab_view.py:55]().
*   `apply_all_new_requested`: User clicked "Apply Recommended" [src/views/symgraph_tab_view.py:56]().
*   `push_preview_requested`: User clicked "Preview Publish" [src/views/symgraph_tab_view.py:57]().
*   `push_execute_requested`: User clicked "Publish Selected" [src/views/symgraph_tab_view.py:58]().

### Data Flow and State Management

The view maintains internal state variables to manage the displayed data and user selections:

*   `_all_conflicts`: Stores the full list of `ConflictEntry` objects from a pull preview [src/views/symgraph_tab_view.py:68]().
*   `_conflict_selection_state`: Tracks which conflicts are selected by the user [src/views/symgraph_tab_view.py:69]().
*   `_push_preview_symbols`, `_pull_preview_documents`, `_push_preview_documents`: Store the lists of symbols and documents for their respective previews [src/views/symgraph_tab_view.py:71-73]().
*   `_open_binary_url`: Stores the URL to open the binary in the SymGraph web UI [src/views/symgraph_tab_view.py:74]().
*   `_merge_policy`: Stores the selected graph merge policy [src/views/symgraph_tab_view.py:75]().

Methods like `update_status`, `update_pull_preview_table`, `update_push_preview_symbols_table`, and `update_push_preview_documents_table` are responsible for updating the UI based on data received from the controller [src/views/symgraph_tab_view.py:530-1422]().

### SymGraph Tab View Architecture

```mermaid
graph TD
    subgraph "IDAssist Application"
        A[SymGraphTabView] -->|Emits Signals| B(SymGraphController)
        B -->|Calls SymGraphService| C(SymGraphService)
        C -->|Uses DTOs| D(symgraph_models.py)
        C -->|Communicates with| E(SymGraph Platform)
        B -->|Updates UI| A
        B -->|Interacts with IDA DB| F(IDA Pro Database)
    end

    subgraph "SymGraphTabView (src/views/symgraph_tab_view.py)"
        A1[Overview Section]
        A2[Import From SymGraph Tab]
        A3[Publish To SymGraph Tab]

        A1 -->|Displays| A1a(Local Status)
        A1 -->|Displays| A1b(Remote Status)
        A1b -->|User Action: Refresh| A_query_requested(query_requested Signal)
        A1b -->|User Action: Upload Binary| A_upload_binary_requested(upload_binary_requested Signal)
        A1b -->|User Action: Open in SymGraph| A_open_binary_requested(open_binary_requested Signal)
        A1b -->|User Action: Auto-refresh Toggle| A_auto_refresh_changed(auto_refresh_changed Signal)

        A2 -->|User Configures Preview| A2a(Source Revision, Symbol Types, Graph Data, Filters)
        A2a -->|User Action: Preview Import| A_pull_preview_requested(pull_preview_requested Signal)
        A2 -->|Displays Preview Results| A2b(Changes Table)
        A2 -->|Displays Preview Results| A2c(Documents Table)
        A2 -->|Displays Preview Results| A2d(Graph Summary)
        A2b -->|User Action: Apply Selected| A_apply_selected_requested(apply_selected_requested Signal)
        A2b -->|User Action: Apply Recommended| A_apply_all_new_requested(apply_all_new_requested Signal)

        A3 -->|User Configures Publish| A3a(Scope, Visibility, Data Classes, Filters)
        A3a -->|User Action: Preview Publish| A_push_preview_requested(push_preview_requested Signal)
        A3 -->|Displays Preview Results| A3b(Symbols Table)
        A3 -->|Displays Preview Results| A3c(Documents Table)
        A3 -->|Displays Preview Results| A3d(Graph Summary)
        A3b -->|User Action: Publish Selected| A_push_execute_requested(push_execute_requested Signal)

        A -.- A1
        A -.- A2
        A -.- A3
    end

    subgraph "symgraph_models.py"
        D1[ConflictAction Enum]
        D2[PushScope Enum]
        D3[SymbolType Enum]
        D4[BinaryStats Dataclass]
        D5[BinaryUploadResult Dataclass]
        D6[BinaryRevision Dataclass]
        D7[Symbol Dataclass]
        D8[ConflictEntry Dataclass]
        D9[PullPreviewResult Dataclass]
        D10[PushPreviewResult Dataclass]
        D11[Document Dataclass]
        D12[GraphData Dataclass]
        D13[BinaryDetails Dataclass]
        D14[SymGraphSettings Dataclass]
        D15[_parse_address Function]
        D16[_parse_int Function]
    end

    A_query_requested --> B
    A_upload_binary_requested --> B
    A_auto_refresh_changed --> B
    A_open_binary_requested --> B
    A_pull_preview_requested --> B
    A_apply_selected_requested --> B
    A_apply_all_new_requested --> B
    A_push_preview_requested --> B
    A_push_execute_requested --> B
```
Sources:
*   src/views/symgraph_tab_view.py
*   src/services/models/symgraph_models.py
*   docs/tabs/symgraph-tab.md

### SymGraph Data Model Relationships

```mermaid
erDiagram
    BinaryDetails {
        string sha256 PK
        string binary_id
        int file_size
        bool is_stored
        BinaryStats stats
        BinaryRevision latest_revision
        list<BinaryRevision> accessible_revisions
        string open_url
    }

    BinaryStats {
        int symbol_count
        int function_count
        int graph_node_count
        int graph_edge_count
        int query_count
        string last_queried_at
    }

    BinaryRevision {
        int version PK
        string created_at
        string visibility
        bool is_latest
        string owner_username
    }

    Symbol {
        int address PK
        string symbol_type
        string name
        string data_type
        string content
        float confidence
        string provenance
        dict metadata
    }

    Document {
        string document_id PK
        string title
        string content
        string document_type
        int version
    }

    GraphData {
        int node_count
        int edge_count
        string summary
    }

    ConflictEntry {
        Symbol symbol PK
        string local_value
        string remote_value
        ConflictAction action
    }

    PullPreviewResult {
        list<ConflictEntry> conflicts
        list<Document> documents
        GraphData graph_data
    }

    PushPreviewResult {
        list<Symbol> symbols
        list<Document> documents
        GraphData graph_data
    }

    SymGraphSettings {
        string api_url
        string api_key
    }

    BinaryDetails ||--o{ BinaryStats : "has"
    BinaryDetails ||--o{ BinaryRevision : "has latest"
    BinaryDetails ||--o{ BinaryRevision : "has accessible"
    PullPreviewResult ||--o{ ConflictEntry : "contains"
    PullPreviewResult ||--o{ Document : "contains"
    PullPreviewResult ||--o{ GraphData : "contains"
    PushPreviewResult ||--o{ Symbol : "contains"
    PushPreviewResult ||--o{ Document : "contains"
    PushPreviewResult ||--o{ GraphData : "contains"
    ConflictEntry ||--o{ Symbol : "refers to"
```
Sources:
*   src/services/models/symgraph_models.py

---

# Page: Persistence and Configuration

# Persistence and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/db_migrations.py](src/services/db_migrations.py)
- [src/services/settings_service.py](src/services/settings_service.py)

</details>



IDAssist utilizes SQLite databases for persistent storage of its configuration, user settings, and analysis data. This page provides a high-level overview of the different SQLite-backed stores and the migration system that ensures schema compatibility across updates. Detailed information about each service and its schema can be found in the linked child pages.

## SettingsService

The `SettingsService` is a thread-safe singleton responsible for managing all plugin-wide configuration. It stores data in `settings.db`, located within the IDA user directory [src/services/settings_service.py:50-53](). This database holds key-value pairs for general settings, as well as dedicated tables for LLM and MCP provider configurations, OAuth credentials, and SymGraph settings. The service provides a CRUD (Create, Read, Update, Delete) API for interacting with these settings.

For details on the `settings.db` schema, thread-safety, and specific configuration options, see [SettingsService](#8.1).

```mermaid
graph TD
    subgraph "IDAssist Plugin"
        A[SettingsService] --> B(settings.db)
    end

    subgraph "settings.db Tables"
        B --> C(settings)
        B --> D(llm_providers)
        B --> E(mcp_providers)
        B --> F(oauth_credentials)
        B --> G(symgraph_settings)
    end

    C -- "Key-Value Pairs" --> H[General Settings]
    D -- "LLM Provider Config" --> I[API Keys, URLs, Models]
    E -- "MCP Provider Config" --> J[Command, Args, Env]
    F -- "OAuth Tokens" --> K[Access/Refresh Tokens]
    G -- "SymGraph Specifics" --> L[Sync Settings]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
```
**SettingsService Overview**
Sources: [src/services/settings_service.py:15-141]()

## Analysis DB and Context Services

Beyond general settings, IDAssist maintains an `analysis.db` for storing data specific to the currently loaded binary. This database is managed by the `AnalysisDbService` and houses information such as provenance data, renames, chat histories, and GraphRAG-related entities. Several other services, including `BinaryContextService`, `FunctionSummaryService`, `ContextWindowManager`, `RagService`, and `RLHFService`, interact with this database to persist and retrieve their respective data. The `ServiceRegistry` ensures these services are properly initialized and accessible.

For a deep dive into the `analysis.db` schema, the roles of the various context services, and how they contribute to the overall analysis, see [Analysis DB and Context Services](#8.2).

```mermaid
graph TD
    subgraph "IDAssist Plugin"
        A[AnalysisDbService] --> B(analysis.db)
        C[BinaryContextService] --> B
        D[FunctionSummaryService] --> B
        E[ContextWindowManager] --> B
        F[RagService] --> B
        G[RLHFService] --> B
    end

    subgraph "analysis.db Tables"
        B --> H(BNAnalysis)
        B --> I(BNChatHistory)
        B --> J(BNChatMessages)
        B --> K(GraphNodes)
        B --> L(GraphEdges)
        B --> M(GraphCommunities)
        B --> N(RAGDocuments)
        B --> O(RLHFTranscripts)
    end

    H -- "Binary Provenance" --> P[Binary Hash, Path]
    I -- "Old Chat History" --> Q[Legacy Chat Data]
    J -- "Native Chat Messages" --> R[Provider-specific Messages]
    K -- "Semantic Graph Nodes" --> S[Functions, Strings, etc.]
    L -- "Semantic Graph Edges" --> T[Relationships]
    M -- "Graph Communities" --> U[Clustered Nodes]
    N -- "RAG Documents" --> V[Ingested Text]
    O -- "RLHF Feedback" --> W[User Ratings, Approvals]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
```
**Analysis Database and Related Services**
Sources: [src/services/db_migrations.py:71-87]()

## Schema Migrations

To ensure compatibility and allow for schema evolution, IDAssist incorporates a database migration system. The `_run_migrations` method within `SettingsService` orchestrates the execution of various migration scripts located in the `src/services/migrations/` package [src/services/settings_service.py:143-165](). These migrations handle changes such as adding new columns (e.g., `provider_type`, `timeout`, `bypass_proxy`, `aws_bedrock_config`), updating existing data, and creating new tables. The `DatabaseMigrations` class provides utilities for managing schema versions [src/services/db_migrations.py:11-69]().

For a detailed explanation of the migration runner and the specific changes introduced by each migration script, see [Schema Migrations](#8.3).

```mermaid
graph TD
    subgraph "IDAssist Plugin Lifecycle"
        A[IDAssistPlugin Init] --> B[SettingsService Init]
        B --> C[SettingsService._init_database()]
        C --> D[SettingsService._create_tables()]
        D --> E[SettingsService._run_migrations()]
    end

    subgraph "Migration System"
        E --> F{Migration Scripts}
        F -- "migrate_add_provider_type" --> G[Add 'provider_type' column]
        F -- "migrate_add_bypass_proxy" --> H[Add 'bypass_proxy' column]
        F -- "migrate_add_provider_timeout" --> I[Add 'timeout' column]
        F -- "migrate_add_oauth_credentials" --> J[Add OAuth tables]
        F -- "migrate_add_mcp_stdio_fields" --> K[Add MCP stdio fields]
        F -- "migrate_add_aws_bedrock_config" --> L[Add AWS Bedrock config]
        F -- "migrate_provider_type_names" --> M[Rename provider types]
    end

    subgraph "Database Files"
        N(settings.db)
        O(analysis.db)
    end

    G --> N
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
    style O fill:#f9f,stroke:#333,stroke-width:2px
```
**Schema Migration Flow**
Sources: [src/services/settings_service.py:143-165](), [src/services/db_migrations.py:11-69]()

---

# Page: SettingsService

# SettingsService

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/settings_service.py](src/services/settings_service.py)
- [tests/test_settings_service.py](tests/test_settings_service.py)

</details>



The `SettingsService` [src/services/settings_service.py:15-934]() is a core component of IDAssist, responsible for managing all plugin configurations and user preferences. It provides a thread-safe API for Create, Read, Update, and Delete (CRUD) operations on settings stored in a SQLite database named `settings.db`. This page details its architecture, database schema, and key functionalities including LLM/MCP provider management, OAuth credentials, system prompts, and SymGraph settings.

## Architecture and Thread-Safety

The `SettingsService` is implemented as a singleton [src/services/settings_service.py:24-31](), ensuring that only one instance exists throughout the application's lifecycle. This is crucial for maintaining a consistent view of settings and preventing race conditions. To guarantee thread-safety for database operations, it employs a reentrant lock (`_db_lock`) [src/services/settings_service.py:38](). All interactions with the SQLite database are protected by this lock, allowing multiple threads to safely read and write settings.

The `settings.db` file is located within the IDA user data directory, retrieved via `get_user_data_dir()` [src/services/settings_service.py:51]().

```mermaid
classDiagram
    direction LR
    class SettingsService {
        -_instance: SettingsService
        -_lock: threading.Lock
        -_db_lock: threading.RLock
        -_db_path: str
        -_connection: sqlite3.Connection
        +__new__(): SettingsService
        +__init__()
        -_init_database()
        -_get_connection(): sqlite3.Connection
        -_create_tables()
        -_run_migrations()
        -_populate_defaults()
        +get_setting(key: str, default: Any)
        +set_setting(key: str, value: Any, category: str)
        +delete_setting(key: str)
        +get_all_settings()
        +get_llm_providers()
        +add_llm_provider(name: str, ...)
        +update_llm_provider(id: int, ...)
        +delete_llm_provider(id: int)
        +set_active_llm_provider(id: int)
        +get_active_llm_provider()
        +get_mcp_providers()
        +add_mcp_provider(name: str, ...)
        +update_mcp_provider(id: int, ...)
        +delete_mcp_provider(id: int)
        +get_oauth_credentials(provider_type: str)
        +set_oauth_credentials(provider_type: str, ...)
        +delete_oauth_credentials(provider_type: str)
        +get_system_prompt()
        +set_system_prompt(prompt: str)
        +get_symgraph_settings()
        +set_symgraph_settings(url: str, ...)
    }
    class threading.Lock
    class threading.RLock
    class sqlite3.Connection
    class sqlite3.Cursor
    class src.ida_compat.get_user_data_dir

    SettingsService "1" -- "1" threading.Lock : "_lock"
    SettingsService "1" -- "1" threading.RLock : "_db_lock"
    SettingsService "1" -- "1" sqlite3.Connection : "_connection"
    SettingsService ..> src.ida_compat.get_user_data_dir : "uses"
    sqlite3.Connection "1" -- "*" sqlite3.Cursor : "creates"
```
**SettingsService Class Diagram**
Sources: [src/services/settings_service.py:15-934]()

## Database Schema (`settings.db`)

The `settings.db` SQLite database contains several tables to store different types of configuration data.

### `settings` Table

This table stores general key-value pair settings for the plugin.

| Column       | Type    | Description                                   |
| :----------- | :------ | :-------------------------------------------- |
| `key`        | `TEXT`  | Primary key, unique identifier for the setting |
| `value`      | `TEXT`  | The setting's value (stored as string)        |
| `type`       | `TEXT`  | Data type of the value (e.g., 'string', 'int', 'json') |
| `category`   | `TEXT`  | Optional category for grouping settings       |
| `created_at` | `TIMESTAMP` | Timestamp of creation                     |
| `updated_at` | `TIMESTAMP` | Timestamp of last update                  |

Sources: [src/services/settings_service.py:75-84]()

### `llm_providers` Table

This table stores configurations for various Large Language Model (LLM) providers.

| Column                | Type      | Description                                       |
| :-------------------- | :-------- | :------------------------------------------------ |
| `id`                  | `INTEGER` | Primary key, auto-incrementing                      |
| `name`                | `TEXT`    | Unique name of the LLM provider                   |
| `model`               | `TEXT`    | The specific model name (e.g., `gpt-4`, `llama3`) |
| `url`                 | `TEXT`    | API endpoint URL                                  |
| `max_tokens`          | `INTEGER` | Maximum tokens for the model                      |
| `api_key`             | `TEXT`    | API key for authentication (can be NULL)          |
| `disable_tls`         | `BOOLEAN` | Whether to disable TLS verification               |
| `provider_type`       | `TEXT`    | Type of provider (e.g., `openai_platform`, `bedrock`) |
| `reasoning_effort`    | `TEXT`    | Level of reasoning effort (e.g., `none`, `low`, `medium`) |
| `model_family`        | `TEXT`    | Family of the model (e.g., `openai`, `ollama`)    |
| `is_bedrock`          | `BOOLEAN` | Flag indicating if it's an AWS Bedrock provider   |
| `litellm_params`      | `TEXT`    | JSON string for LiteLLM specific parameters       |
| `timeout`             | `INTEGER` | Request timeout in seconds                        |
| `bypass_proxy`        | `BOOLEAN` | Whether to bypass system proxy for this provider  |
| `aws_region`          | `TEXT`    | AWS region for Bedrock providers                  |
| `aws_profile`         | `TEXT`    | AWS profile for Bedrock providers                 |
| `aws_access_key_id`   | `TEXT`    | AWS Access Key ID for Bedrock providers           |
| `aws_secret_access_key` | `TEXT`    | AWS Secret Access Key for Bedrock providers       |
| `is_active`           | `BOOLEAN` | Flag indicating the currently active provider     |
| `created_at`          | `TIMESTAMP` | Timestamp of creation                           |
| `updated_at`          | `TIMESTAMP` | Timestamp of last update                        |

Sources: [src/services/settings_service.py:87-110]()

### `mcp_providers` Table

This table stores configurations for Multi-Component Pipeline (MCP) providers.

| Column       | Type      | Description                                       |
| :----------- | :-------- | :------------------------------------------------ |
| `id`         | `INTEGER` | Primary key, auto-incrementing                      |
| `name`       | `TEXT`    | Unique name of the MCP provider                   |
| `url`        | `TEXT`    | API endpoint URL                                  |
| `enabled`    | `BOOLEAN` | Whether the MCP provider is enabled               |
| `transport`  | `TEXT`    | Communication transport (e.g., `streamablehttp`)  |
| `command`    | `TEXT`    | Command to execute for the MCP tool               |
| `args`       | `TEXT`    | JSON string of command-line arguments             |
| `env`        | `TEXT`    | JSON string of environment variables              |
| `cwd`        | `TEXT`    | Current working directory for the MCP process     |
| `created_at` | `TIMESTAMP` | Timestamp of creation                           |
| `updated_at` | `TIMESTAMP` | Timestamp of last update                        |

Sources: [src/services/settings_service.py:113-127]()

### `oauth_credentials` Table

This table stores OAuth 2.0 credentials for various providers.

| Column          | Type      | Description                                       |
| :-------------- | :-------- | :------------------------------------------------ |
| `id`            | `INTEGER` | Primary key, auto-incrementing                      |
| `provider_type` | `TEXT`    | Unique identifier for the OAuth provider (e.g., `openai_codex`, `gemini_code_assist`) |
| `access_token`  | `TEXT`    | OAuth access token                                |
| `refresh_token` | `TEXT`    | OAuth refresh token                               |
| `expires_at`    | `INTEGER` | Unix timestamp when the access token expires      |
| `created_at`    | `TIMESTAMP` | Timestamp of creation                           |
| `updated_at`    | `TIMESTAMP` | Timestamp of last update                        |

Sources: [src/services/settings_service.py:290-297]()

### `symgraph_settings` Table

This table stores settings related to the SymGraph collaboration platform.

| Column       | Type      | Description                                       |
| :----------- | :-------- | :------------------------------------------------ |
| `id`         | `INTEGER` | Primary key, auto-incrementing                      |
| `url`        | `TEXT`    | SymGraph server URL                               |
| `api_key`    | `TEXT`    | API key for SymGraph authentication               |
| `username`   | `TEXT`    | Username for SymGraph                             |
| `created_at` | `TIMESTAMP` | Timestamp of creation                           |
| `updated_at` | `TIMESTAMP` | Timestamp of last update                        |

Sources: [src/services/settings_service.py:300-307]()

## Settings CRUD Operations

The `SettingsService` provides a comprehensive API for managing settings.

### General Settings

- `get_setting(key: str, default: Any = None)`: Retrieves a setting by its key. If the key does not exist, it returns the `default` value [src/services/settings_service.py:310-330]().
- `set_setting(key: str, value: Any, category: str = 'general')`: Stores or updates a setting. Values are automatically serialized to JSON if they are not primitive types [src/services/settings_service.py:332-364]().
- `delete_setting(key: str)`: Removes a setting from the database [src/services/settings_service.py:366-378]().
- `get_all_settings()`: Retrieves all key-value settings [src/services/settings_service.py:380-396]().

### LLM Provider Settings

- `get_llm_providers()`: Returns a list of all configured LLM providers [src/services/settings_service.py:400-424]().
- `add_llm_provider(...)`: Adds a new LLM provider configuration [src/services/settings_service.py:426-470]().
- `update_llm_provider(id: int, ...)`: Updates an existing LLM provider by its ID [src/services/settings_service.py:472-524]().
- `delete_llm_provider(id: int)`: Deletes an LLM provider by its ID [src/services/settings_service.py:526-538]().
- `set_active_llm_provider(id: int)`: Sets a specific LLM provider as active, deactivating all others [src/services/settings_service.py:540-562]().
- `get_active_llm_provider()`: Retrieves the currently active LLM provider [src/services/settings_service.py:564-580]().

### MCP Provider Settings

- `get_mcp_providers()`: Returns a list of all configured MCP providers [src/services/settings_service.py:584-608]().
- `add_mcp_provider(...)`: Adds a new MCP provider configuration [src/services/settings_service.py:610-648]().
- `update_mcp_provider(id: int, ...)`: Updates an existing MCP provider by its ID [src/services/settings_service.py:650-694]().
- `delete_mcp_provider(id: int)`: Deletes an MCP provider by its ID [src/services/settings_service.py:696-708]().

### OAuth Credentials

- `get_oauth_credentials(provider_type: str)`: Retrieves OAuth credentials for a given provider type [src/services/settings_service.py:712-728]().
- `set_oauth_credentials(provider_type: str, access_token: str, refresh_token: str, expires_at: int)`: Stores or updates OAuth credentials [src/services/settings_service.py:730-758]().
- `delete_oauth_credentials(provider_type: str)`: Deletes OAuth credentials for a provider type [src/services/settings_service.py:760-772]().

### System Prompt

- `get_system_prompt()`: Retrieves the global system prompt used for LLM interactions [src/services/settings_service.py:776-788]().
- `set_system_prompt(prompt: str)`: Sets the global system prompt [src/services/settings_service.py:790-802]().

### SymGraph Settings

- `get_symgraph_settings()`: Retrieves SymGraph connection settings [src/services/settings_service.py:806-822]().
- `set_symgraph_settings(url: str, api_key: str, username: str)`: Stores or updates SymGraph connection settings [src/services/settings_service.py:824-852]().

## Database Migrations

The `SettingsService` automatically runs database migrations during initialization via `_run_migrations()` [src/services/settings_service.py:45](). This ensures that the database schema is always up-to-date with the latest version of the plugin. Migrations are defined in the `src/services/migrations` package and handle schema changes such as adding new columns (e.g., `migrate_add_aws_bedrock_config` [src/services/migrations/add_aws_bedrock_config.py]()) or renaming existing ones.

```mermaid
graph TD
    A[IDAssist Plugin Startup] --> B{SettingsService Initialized?}
    B -- No --> C[SettingsService.__new__()]
    C --> D[SettingsService.__init__()]
    D --> E[SettingsService._init_database()]
    E --> F[SettingsService._create_tables()]
    F --> G[SettingsService._run_migrations()]
    G -- Calls --> G1[migrate_add_provider_type()]
    G -- Calls --> G2[migrate_add_reasoning_effort()]
    G -- Calls --> G3[migrate_add_litellm_configs()]
    G -- Calls --> G4[migrate_add_provider_timeout()]
    G -- Calls --> G5[migrate_add_mcp_stdio_fields()]
    G -- Calls --> G6[migrate_add_oauth_credentials()]
    G -- Calls --> G7[migrate_provider_type_names()]
    G -- Calls --> G8[migrate_add_bypass_proxy()]
    G -- Calls --> G9[migrate_add_aws_bedrock_config()]
    G --> H[SettingsService._populate_defaults()]
    H --> I[SettingsService Ready]
    B -- Yes --> I
```
**SettingsService Initialization and Migration Flow**
Sources: [src/services/settings_service.py:32-47](), [src/services/settings_service.py:143-173]()

## Example: AWS Bedrock Configuration

The `llm_providers` table includes specific fields for AWS Bedrock configurations, such as `aws_region`, `aws_profile`, `aws_access_key_id`, and `aws_secret_access_key` [src/services/settings_service.py:103-106](). These fields are added via a migration script `migrate_add_aws_bedrock_config` [src/services/migrations/add_aws_bedrock_config.py](). The `test_settings_service.py` [tests/test_settings_service.py:1-159]() demonstrates how these fields are persisted and retrieved, ensuring that Bedrock-specific settings are correctly handled.

```mermaid
sequenceDiagram
    participant T as "tests/test_settings_service.py"
    participant S as "SettingsService (simulated)"
    participant DB as "settings.db"
    participant M as "migrate_add_aws_bedrock_config"

    T->>DB: _create_base_table() (initial schema)
    T->>M: migrate_add_aws_bedrock_config(db_path)
    M->>DB: ALTER TABLE llm_providers ADD COLUMN aws_region TEXT DEFAULT ''
    M->>DB: ALTER TABLE llm_providers ADD COLUMN aws_profile TEXT DEFAULT ''
    M->>DB: ALTER TABLE llm_providers ADD COLUMN aws_access_key_id TEXT DEFAULT ''
    M->>DB: ALTER TABLE llm_providers ADD COLUMN aws_secret_access_key TEXT DEFAULT ''
    T->>S: _add_provider("Test AWS", ..., provider_type="bedrock", aws_region="us-west-2", ...)
    S->>DB: INSERT INTO llm_providers (name, ..., aws_region, ...) VALUES (...)
    T->>S: _get_providers()
    S->>DB: SELECT id, name, ..., aws_region, ... FROM llm_providers
    DB-->>S: Row data including AWS fields
    S-->>T: Provider dictionary with AWS fields
    T->>T: Assert p['aws_region'] == 'us-west-2'
```
**AWS Bedrock Settings Persistence Flow**
Sources: [tests/test_settings_service.py:1-159](), [src/services/settings_service.py:103-106]()

---

# Page: Analysis DB and Context Services

# Analysis DB and Context Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/__init__.py](src/services/__init__.py)
- [src/services/analysis_db_service.py](src/services/analysis_db_service.py)
- [src/services/binary_context_service.py](src/services/binary_context_service.py)
- [src/services/function_summary_service.py](src/services/function_summary_service.py)
- [src/services/llm_providers/anthropic_claude_cli_provider.py](src/services/llm_providers/anthropic_claude_cli_provider.py)
- [src/services/llm_providers/anthropic_platform_api_provider.py](src/services/llm_providers/anthropic_platform_api_provider.py)
- [src/services/llm_providers/litellm_provider.py](src/services/llm_providers/litellm_provider.py)
- [src/services/llm_providers/ollama_provider.py](src/services/llm_providers/ollama_provider.py)

</details>



This page details the core services responsible for managing binary analysis data, providing context to the LLM, and handling user interactions related to analysis. These services form the backbone of IDAssist's ability to understand and interact with the loaded binary.

## `AnalysisDBService`

The `AnalysisDBService` [src/services/analysis_db_service.py:14-18]() is a singleton service responsible for persisting binary analysis data, query responses, and chat histories. It organizes data by binary hash, enabling multi-binary support and context caching. The service uses SQLite for storage and manages its database file (`analysis.db`) within the IDAssist user directory [src/services/analysis_db_service.py:48-53]().

### Implementation Details

The service ensures thread-safe database operations using a reentrant lock (`_db_lock`) [src/services/analysis_db_service.py:37](). It initializes the database, creates necessary tables, and runs migrations to ensure schema compatibility [src/services/analysis_db_service.py:43-45]().

Key features include:
*   **Schema Management**: The `_ensure_table_schema` method [src/services/analysis_db_service.py:109-137]() checks and updates table schemas, renaming old tables as backups if schema changes are detected. This is crucial for maintaining data integrity across plugin updates.
*   **Binary-Specific Data**: All data is associated with a `binary_id`, which is derived from the binary's hash [src/services/analysis_db_service.py:18](). This allows IDAssist to maintain separate analysis contexts for different binaries.
*   **Data Types**: The database stores various types of analysis data, including:
    *   **Provenance**: Records of actions performed by the user or LLM, such as renames, comments, and type changes [src/services/analysis_db_service.py:200-210]().
    *   **Chats**: Stores chat messages and responses, including tool calls and results [src/services/analysis_db_service.py:212-223]().
    *   **GraphRAG Data**: Nodes, edges, and communities for the semantic knowledge graph [src/services/analysis_db_service.py:140-186]().
    *   **Function Summaries**: LLM-generated summaries of functions [src/services/analysis_db_service.py:225-233]().
    *   **RLHF Feedback**: User feedback on LLM responses [src/services/analysis_db_service.py:235-243]().
    *   **RAG Documents**: Ingested documents for Retrieval Augmented Generation [src/services/analysis_db_service.py:245-253]().

### Data Flow

```mermaid
graph TD
    A[IDAssist Plugin] --> B{AnalysisDBService};
    B -- "_init_database()" --> C[analysis.db (SQLite)];
    B -- "_create_tables()" --> C;
    B -- "_run_migrations()" --> C;

    subgraph Data Storage
        D[Provenance] --> B;
        E[Chat History] --> B;
        F[GraphRAG Data] --> B;
        G[Function Summaries] --> B;
        H[RLHF Feedback] --> B;
        I[RAG Documents] --> B;
    end

    subgraph Data Retrieval
        J[get_provenance_entries] --> B;
        K[get_chat_history] --> B;
        L[get_graph_nodes/edges] --> B;
        M[get_function_summary] --> B;
        N[get_rlhf_feedback] --> B;
        O[get_rag_documents] --> B;
    end

    B -- "CRUD Operations" --> C;
```
Title: AnalysisDBService Data Flow
Sources: [src/services/analysis_db_service.py:14-253]()

### Key Methods

*   `_init_database()`: Sets up the SQLite database file path and tests the connection [src/services/analysis_db_service.py:46-63]().
*   `_get_connection()`: Provides a thread-safe SQLite connection, enabling foreign keys and WAL mode [src/services/analysis_db_service.py:65-71]().
*   `_ensure_table_schema()`: Compares existing table schemas with expected ones and performs migrations by renaming old tables [src/services/analysis_db_service.py:109-137]().
*   `get_binary_id()`: Retrieves the unique identifier for the current binary, typically its SHA256 hash [src/services/analysis_db_service.py:255-264]().
*   `add_provenance_entry()`: Stores actions like renames, comments, and type changes [src/services/analysis_db_service.py:266-286]().
*   `add_chat_message()`: Persists chat messages, including user queries and LLM responses [src/services/analysis_db_service.py:300-324]().
*   `add_graph_node()`, `add_graph_edge()`, `add_graph_community()`: Methods for storing GraphRAG data [src/services/analysis_db_service.py:400-424]().
*   `add_function_summary()`: Saves LLM-generated function summaries [src/services/analysis_db_service.py:600-619]().
*   `add_rlhf_feedback()`: Records user feedback on LLM responses [src/services/analysis_db_service.py:640-660]().
*   `add_rag_document()`: Ingests and stores documents for RAG [src/services/analysis_db_service.py:680-700]().

Sources: [src/services/analysis_db_service.py]()

## `BinaryContextService`

The `BinaryContextService` [src/services/binary_context_service.py:51-54]() is responsible for extracting context-aware information from IDA Pro. It translates Binary Ninja API calls (from its BinAssist predecessor) to their IDA Pro equivalents, providing a unified interface for accessing binary information.

### Implementation Details

This service operates by querying IDA Pro's API to gather details about the currently loaded binary and the user's current cursor position. It handles thread-safety by executing IDA API calls on the main thread using `execute_on_main_thread` [src/services/binary_context_service.py:98]().

Key aspects include:
*   **View Level Tracking**: It tracks the current view level (Assembly or Pseudo-C) using `_tracked_view_level` [src/services/binary_context_service.py:43-49](), which is updated by UI hooks.
*   **Context Snapshot**: The `_build_context_snapshot` method [src/services/binary_context_service.py:74-82]() aggregates various pieces of information into a single dictionary, including offset, view level, binary info, function context, and view capabilities.
*   **IDA API Abstraction**: It wraps numerous IDA API calls (e.g., `idaapi`, `idautils`, `ida_funcs`, `ida_hexrays`) to provide a consistent interface [src/services/binary_context_service.py:18-30]().

### Data Flow

```mermaid
graph TD
    A[IDA Pro UI] -- "Cursor Movement / View Change" --> B{BinaryContextService};
    B -- "get_current_context()" --> C[IDA API (idaapi, idautils, etc.)];
    C -- "Binary Info, Function Data, Code" --> B;
    B -- "Context Snapshot (Dict)" --> D[LLM, UI Controllers];

    subgraph IDA API Calls
        C1[ida_kernwin.get_screen_ea()]
        C2[ida_nalt.get_root_filename()]
        C3[ida_ida.inf_get_procname()]
        C4[ida_funcs.get_func()]
        C5[ida_hexrays.decompile_function()]
        C6[ida_bytes.get_bytes()]
    end

    C --> C1;
    C --> C2;
    C --> C3;
    C --> C4;
    C --> C5;
    C --> C6;
```
Title: BinaryContextService Data Flow
Sources: [src/services/binary_context_service.py:51-172]()

### Key Methods

*   `set_current_offset()`: Updates the internal tracking of the current address [src/services/binary_context_service.py:59-61]().
*   `get_binary_hash()`: Returns the SHA256 hash of the loaded binary [src/services/binary_context_service.py:68-70]().
*   `get_current_context()`: Retrieves a comprehensive context snapshot for the current IDA screen address [src/services/binary_context_service.py:84-99]().
*   `get_context_for_address()`: Retrieves a context snapshot for a specified address [src/services/binary_context_service.py:101-117]().
*   `_get_binary_info()`: Extracts metadata about the loaded binary (filename, architecture, entry point, etc.) [src/services/binary_context_service.py:119-170]().
*   `_get_function_context()`: Gathers details about the function containing a given address (name, address, arguments, etc.) [src/services/binary_context_service.py:200-250]().
*   `get_code_at_level()`: Retrieves code (assembly or pseudocode) for a given address and view level [src/services/binary_context_service.py:300-340]().
*   `get_binary_metadata_for_rlhf()`: Extracts specific binary metadata for RLHF feedback storage [src/services/binary_context_service.py:172-195]().

Sources: [src/services/binary_context_service.py]()

## `FunctionSummaryService`

The `FunctionSummaryService` [src/services/function_summary_service.py:10-14]() provides a unified interface for generating function explanation prompts and LLM queries. It ensures that both the Explain tab and semantic analysis features use consistent prompt formats and support for RAG and MCP.

### Implementation Details

This service leverages the `BinaryContextService` to obtain function-specific information and code. It can optionally integrate RAG (Retrieval Augmented Generation) and MCP (Model Context Protocol) contexts into the generated prompts.

Key features:
*   **Consistent Prompting**: Ensures that function analysis prompts are generated uniformly across different features [src/services/function_summary_service.py:10-14]().
*   **RAG/MCP Integration**: Dynamically adds RAG and MCP context to prompts based on configuration [src/services/function_summary_service.py:119-132]().
*   **Code Fallback**: If pseudocode (Hex-Rays decompiler output) is unavailable, it attempts to fall back to assembly code [src/services/function_summary_service.py:84-87]().

### Data Flow

```mermaid
graph TD
    A[UI (Explain Tab)] --> B{FunctionSummaryService};
    C[Semantic Analysis Worker] --> B;

    B -- "get_context_for_address()" --> D[BinaryContextService];
    D -- "Function Context, Code Data" --> B;

    B -- "generate_query_with_context()" --> E{RAGService};
    E -- "Relevant Documents" --> B;

    B -- "Formatted Prompt (with RAG/MCP)" --> F[LLMService];
    F -- "LLM Response" --> G[UI / Analysis Result];
```
Title: FunctionSummaryService Data Flow
Sources: [src/services/function_summary_service.py:10-163]()

### Key Methods

*   `__init__()`: Initializes the service, optionally enabling RAG and MCP [src/services/function_summary_service.py:36-40]().
*   `format_function_prompt()`: Generates the base function explanation prompt, retrieving context and code from `BinaryContextService` [src/services/function_summary_service.py:49-94]().
*   `generate_query_with_context()`: Augments a given prompt with RAG and/or MCP context if enabled [src/services/function_summary_service.py:96-133]().
*   `generate_full_query()`: Orchestrates the generation of a complete LLM query for a function, including base prompt and optional RAG/MCP context [src/services/function_summary_service.py:135-163]().
*   `_format_explanation()`: Formats the function explanation into a markdown string, including function details and code [src/services/function_summary_service.py:165-175]().

Sources: [src/services/function_summary_service.py]()

## `ContextWindowManager`

The `ContextWindowManager` is not explicitly defined as a separate class in the provided code snippets. However, its functionality is implicitly handled by the `BinaryContextService` and `FunctionSummaryService` which gather and format context for the LLM. The `BinaryContextService` provides the raw binary context, and the `FunctionSummaryService` structures this context into prompts suitable for LLMs, effectively managing the "context window" for specific analysis tasks.

The `BinaryContextService`'s `_build_context_snapshot` [src/services/binary_context_service.py:74-82]() and `get_code_at_level` [src/services/binary_context_service.py:300-340]() methods are key components in assembling the information that would typically be managed by a context window manager. The `FunctionSummaryService` then takes this raw context and formats it into a coherent prompt, potentially including RAG and MCP data, to fit within the LLM's token limits.

Sources: [src/services/binary_context_service.py:74-82](), [src/services/binary_context_service.py:300-340](), [src/services/function_summary_service.py:96-133]()

## `RAGService`

The `RAGService` (Retrieval Augmented Generation Service) is responsible for managing and querying a local document store to provide relevant context to the LLM. While the full implementation of `RAGService` is not provided, its interaction is visible in `FunctionSummaryService` [src/services/function_summary_service.py:121-124]().

The `FunctionSummaryService` calls `rag_service.search_documents()` [src/services/function_summary_service.py:280]() to retrieve relevant documents based on the code content. This suggests that `RAGService` maintains an index of documents (likely using Whoosh, as mentioned in the overall documentation) and performs searches against it.

### Data Flow (Conceptual)

```mermaid
graph TD
    A[User / Analysis Task] --> B{FunctionSummaryService};
    B -- "Code Content" --> C[RAGService];
    C -- "SearchRequest (SearchType.CODE_CONTEXT)" --> D[Whoosh Index / Document Store];
    D -- "Relevant Documents" --> C;
    C -- "RAG Context String" --> B;
    B -- "LLM Prompt with RAG Context" --> E[LLMService];
```
Title: RAGService Conceptual Data Flow
Sources: [src/services/function_summary_service.py:121-124](), [src/services/function_summary_service.py:280]()

## `RLHFService`

The `RLHFService` (Reinforcement Learning from Human Feedback Service) is responsible for collecting user feedback on LLM responses. This feedback is crucial for improving the LLM's performance and alignment over time. The `AnalysisDBService` includes a table for `rlhf_feedback` [src/services/analysis_db_service.py:235-243]() and a method `add_rlhf_feedback` [src/services/analysis_db_service.py:640-660](), indicating that the `RLHFService` would interact with the `AnalysisDBService` to persist this data.

### Data Flow (Conceptual)

```mermaid
graph TD
    A[LLM Response] --> B[UI (Transcript / Chat)];
    B -- "User Feedback (Thumbs Up/Down, Comment)" --> C{RLHFService};
    C -- "add_rlhf_feedback()" --> D[AnalysisDBService];
    D -- "Store Feedback" --> E[analysis.db];
```
Title: RLHFService Conceptual Data Flow
Sources: [src/services/analysis_db_service.py:235-243](), [src/services/analysis_db_service.py:640-660]()

## `ServiceRegistry`

The `ServiceRegistry` [src/services/__init__.py:9]() is a central component for managing the lifecycle and dependency injection of various services within IDAssist. It ensures that services are initialized correctly and can be accessed globally.

### Implementation Details

The `ServiceRegistry` is typically implemented as a singleton pattern, providing a single point of access for all registered services. It allows services to be registered and retrieved by type or name. This pattern helps in decoupling services and managing their dependencies.

The `src/services/__init__.py` file exports `get_service_registry` and `reset_service_registry` [src/services/__init__.py:12](), indicating its role in managing service instances.

### Data Flow

```mermaid
graph TD
    A[IDAssist Plugin Startup] --> B{ServiceRegistry};
    B -- "register_service(AnalysisDBService)" --> B;
    B -- "register_service(BinaryContextService)" --> B;
    B -- "register_service(FunctionSummaryService)" --> B;
    B -- "register_service(RAGService)" --> B;
    B -- "register_service(RLHFService)" --> B;
    B -- "register_service(SettingsService)" --> B;
    B -- "register_service(LLMService)" --> B;

    C[Any Component (e.g., Controller)] -- "get_service(AnalysisDBService)" --> B;
    B -- "AnalysisDBService Instance" --> C;
```
Title: ServiceRegistry Data Flow
Sources: [src/services/__init__.py:9-12]()

---

# Page: Schema Migrations

# Schema Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/db_migrations.py](src/services/db_migrations.py)
- [src/services/llm_providers/__init__.py](src/services/llm_providers/__init__.py)
- [src/services/llm_providers/oauth_worker.py](src/services/llm_providers/oauth_worker.py)
- [src/services/migrations/__init__.py](src/services/migrations/__init__.py)
- [src/services/migrations/add_mcp_stdio_fields.py](src/services/migrations/add_mcp_stdio_fields.py)
- [src/services/migrations/add_oauth_credentials.py](src/services/migrations/add_oauth_credentials.py)
- [src/services/migrations/add_provider_timeout.py](src/services/migrations/add_provider_timeout.py)
- [src/services/migrations/migrate_provider_type_names.py](src/services/migrations/migrate_provider_type_names.py)
- [src/services/models/mcp_models.py](src/services/models/mcp_models.py)

</details>



This page details the database migration system used by IDAssist, focusing on the `db_migrations` runner and the individual migration scripts located in the `migrations/` package. IDAssist uses SQLite databases for persistence, and as the application evolves, the database schemas may change. The migration system ensures that existing user data is updated correctly to new schema versions.

## Overview of the Migration System

IDAssist employs a versioned migration approach for its SQLite databases. Each database (e.g., `settings.db`, `analysis.db`) has its own schema version, tracked in a `schema_version` table. When the application starts, it checks the current schema version and applies any pending migrations sequentially until the database is up-to-date.

The core logic for managing migrations resides in the `DatabaseMigrations` class [src/services/db_migrations.py:11-102](). This class provides methods to:
*   `get_schema_version`: Retrieve the current schema version of a given database [src/services/db_migrations.py:14-40]().
*   `set_schema_version`: Update the schema version after a successful migration [src/services/db_migrations.py:42-69]().
*   `migrate_analysis_db`: Apply migrations specifically for the `analysis.db` [src/services/db_migrations.py:71-102]().

For the `settings.db`, migrations are typically handled directly by the `SettingsService` or individual migration scripts, as its schema changes are less frequent and often involve adding columns rather than complex data transformations.

### Migration Workflow

1.  **Check Current Version**: The system first queries the `schema_version` table to determine the database's current version. If the table doesn't exist, the version is considered `0`.
2.  **Identify Pending Migrations**: A list of all available migrations, ordered by version number, is maintained. The system iterates through this list, applying any migration whose version is greater than the current database version.
3.  **Apply Migration**: Each migration function is called with the database path. These functions contain SQL statements (e.g., `ALTER TABLE`, `CREATE TABLE`, `UPDATE`) to modify the schema or data.
4.  **Update Version**: If a migration is successful, the `schema_version` table is updated to reflect the new version.
5.  **Error Handling**: If any migration fails, the process stops, and an error is logged.

```mermaid
graph TD
    A[Application Start] --> B{Get DB Schema Version};
    B -- Version 0 --> C[Create schema_version table];
    B -- Version > 0 --> D[Compare current version with available migrations];
    C --> D;
    D -- Pending Migrations Found --> E{For each pending migration};
    E --> F[Execute Migration Script];
    F -- Success --> G[Update schema_version table];
    F -- Failure --> H[Log Error & Stop];
    G --> E;
    E -- No more pending migrations --> I[DB Up-to-date];
    I --> J[Continue Application Startup];
```
**Diagram: Database Migration Workflow**

Sources:
*   [src/services/db_migrations.py:11-102]()

## `db_migrations` Runner

The `DatabaseMigrations` class [src/services/db_migrations.py:11-102]() acts as the runner for schema migrations. It encapsulates the logic for version tracking and sequential application of migration scripts.

### Key Functions

*   `get_schema_version(db_path: str) -> int`: Connects to the specified SQLite database, checks for the `schema_version` table, and retrieves the latest version number. If the table doesn't exist or is empty, it returns `0`. [src/services/db_migrations.py:14-40]()
*   `set_schema_version(db_path: str, version: int) -> bool`: Creates the `schema_version` table if it doesn't exist and inserts a new record with the provided `version` and a timestamp. [src/services/db_migrations.py:42-69]()
*   `migrate_analysis_db(db_path: str) -> bool`: This is the orchestrator for `analysis.db` migrations. It defines an ordered list of migration functions (`_migration_001_initial_schema`, `_migration_002_add_indexes`, etc.) and applies them one by one if their version is greater than the current database version. [src/services/db_migrations.py:71-102]()

### Example `analysis.db` Migrations

The `analysis.db` contains various data related to binary analysis, chat history, and GraphRAG. Its migrations include:

*   `_migration_001_initial_schema`: Sets up the initial tables. [src/services/db_migrations.py:104-115]()
*   `_migration_002_add_indexes`: Adds indexes to improve query performance on `BNAnalysis` and `BNChatHistory` tables. [src/services/db_migrations.py:117-134]()
*   `_migration_003_native_message_storage`: Introduces the `BNChatMessages` table for storing provider-specific message formats and migrates existing chat history. [src/services/db_migrations.py:136-173]()

Sources:
*   [src/services/db_migrations.py:11-102]()
*   [src/services/db_migrations.py:14-40]()
*   [src/services/db_migrations.py:42-69]()
*   [src/services/db_migrations.py:71-102]()
*   [src/services/db_migrations.py:104-115]()
*   [src/services/db_migrations.py:117-134]()
*   [src/services/db_migrations.py:136-173]()

## The `migrations/` Package

The `src/services/migrations/` directory contains individual migration scripts that address specific schema changes, primarily for the `settings.db`. These scripts are typically imported and executed by the `SettingsService` during its initialization or when a specific feature requires a schema update.

The `__init__.py` file in this package [src/services/migrations/__init__.py:1-19]() lists all available migration functions, making them discoverable.

```mermaid
graph TD
    subgraph "src/services/migrations/"
        A["__init__.py"] --> B["add_aws_bedrock_config.py::migrate_add_aws_bedrock_config()"];
        A --> C["add_mcp_stdio_fields.py::migrate_add_mcp_stdio_fields()"];
        A --> D["add_oauth_credentials.py::migrate_add_oauth_credentials()"];
        A --> E["add_provider_timeout.py::migrate_add_provider_timeout()"];
        A --> F["migrate_provider_type_names.py::migrate_provider_type_names()"];
        A --> G["add_litellm_configs.py::migrate_add_litellm_configs()"];
        A --> H["add_provider_type.py::migrate_add_provider_type()"];
        A --> I["add_reasoning_effort.py::migrate_add_reasoning_effort()"];
    end
    J["SettingsService (or other service)"] --> A;
```
**Diagram: `migrations/` Package Structure and Usage**

Sources:
*   [src/services/migrations/__init__.py:1-19]()

### Specific Migration Scripts

Here are some notable migration scripts and their purposes:

#### 1. Bedrock Configuration (`add_aws_bedrock_config.py`)

This migration adds columns to the `llm_providers` table to store AWS Bedrock-specific configuration, such as `aws_access_key_id`, `aws_secret_access_key`, `aws_region_name`, and `aws_session_token`. This allows IDAssist to securely store and retrieve credentials for interacting with AWS Bedrock.

Sources:
*   [src/services/migrations/__init__.py:8]()

#### 2. MCP Stdio Fields (`add_mcp_stdio_fields.py`)

This script adds fields to the `mcp_providers` table to support the `stdio` transport type for MCP (Multi-tool Co-processor) servers. These fields include `command`, `args`, `env`, and `cwd`, which are necessary for launching and communicating with MCP servers via standard input/output.

The `MCPServerConfig` dataclass [src/services/models/mcp_models.py:29-44]() in `mcp_models.py` reflects these new fields, ensuring that the application can correctly serialize and deserialize MCP server configurations.

```python
# src/services/migrations/add_mcp_stdio_fields.py
def migrate_add_mcp_stdio_fields(db_path: str):
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(mcp_providers)")
        columns = [col[1] for col in cursor.fetchall()]

        field_definitions = {
            'command': "ALTER TABLE mcp_providers ADD COLUMN command TEXT DEFAULT ''",
            'args': "ALTER TABLE mcp_providers ADD COLUMN args TEXT DEFAULT '[]'",
            'env': "ALTER TABLE mcp_providers ADD COLUMN env TEXT DEFAULT '{}'",
            'cwd': "ALTER TABLE mcp_providers ADD COLUMN cwd TEXT DEFAULT ''",
        }

        for column_name, statement in field_definitions.items():
            if column_name not in columns:
                cursor.execute(statement)
                conn.commit()
                log.log_info(f"Added {column_name} column to mcp_providers")
            # ...
    except Exception as e:
        # ...
    finally:
        conn.close()
```
The migration checks if each column already exists before attempting to add it, preventing errors on subsequent runs. [src/services/migrations/add_mcp_stdio_fields.py:12-35]()

Sources:
*   [src/services/migrations/add_mcp_stdio_fields.py:1-41]()
*   [src/services/models/mcp_models.py:29-44]()

#### 3. Provider Timeout (`add_provider_timeout.py`)

This migration adds a `timeout` column to the `llm_providers` table. This column stores an integer representing the timeout duration (in seconds) for operations with a specific LLM provider, defaulting to 90 seconds. This allows users to configure provider-specific timeouts.

```python
# src/services/migrations/add_provider_timeout.py
def migrate_add_provider_timeout(db_path: str):
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(llm_providers)")
        columns = [col[1] for col in cursor.fetchall()]

        if 'timeout' not in columns:
            cursor.execute('''
                ALTER TABLE llm_providers
                ADD COLUMN timeout INTEGER DEFAULT 90
            ''')
            conn.commit()
            log.log_info("Added timeout column to llm_providers")
        # ...
    except Exception as e:
        # ...
    finally:
        conn.close()
```
Sources:
*   [src/services/migrations/add_provider_timeout.py:1-39]()
*   [src/services/migrations/add_provider_timeout.py:21-33]()

#### 4. OAuth Credentials (`add_oauth_credentials.py`)

This migration creates a new table named `oauth_credentials` to store OAuth tokens (access token, refresh token, expiry) for providers that use OAuth for authentication, such as `openai_oauth` (OpenAI Codex Responses API) and `anthropic_cli`. This table ensures secure and persistent storage of these credentials.

The `OAuthWorkerBase` [src/services/llm_providers/oauth_worker.py:33-110]() and its subclasses (e.g., `OpenAIOAuthWorker` [src/services/llm_providers/oauth_worker.py:113-188]()) are responsible for handling the OAuth flow and interacting with these stored credentials.

Sources:
*   [src/services/migrations/add_oauth_credentials.py:1-76]()
*   [src/services/llm_providers/oauth_worker.py:33-110]()
*   [src/services/llm_providers/oauth_worker.py:113-188]()

#### 5. Provider Type Renames (`migrate_provider_type_names.py`)

This migration updates the `provider_type` values in the `llm_providers` table to a new, more consistent naming convention. The new convention follows `VENDOR_AUTHMETHOD` (e.g., `anthropic_platform`, `openai_oauth`).

The `PROVIDER_TYPE_MIGRATION_MAP` [src/services/migrations/migrate_provider_type_names.py:28-35]() defines the mapping from old to new values.

```python
# src/services/migrations/migrate_provider_type_names.py
PROVIDER_TYPE_MIGRATION_MAP = {
    "anthropic": "anthropic_platform",
    "claude_code": "anthropic_cli",
    "openai": "openai_platform",
    "openai_codex": "openai_oauth",
}

def migrate_provider_type_names(db_path: str) -> bool:
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        # ... checks for table and column existence ...
        for old_value, new_value in PROVIDER_TYPE_MIGRATION_MAP.items():
            cursor.execute('''
                UPDATE llm_providers
                SET provider_type = ?
                WHERE provider_type = ?
            ''', (new_value, old_value))
            # ...
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        # ...
```
This ensures that existing provider configurations are automatically updated to match the new `ProviderType` enum values used throughout the application (e.g., in `BaseLLMProvider` [src/services/llm_providers/base_provider.py]() and `LLMProviderFactory` [src/services/llm_providers/provider_factory.py]()).

Sources:
*   [src/services/migrations/migrate_provider_type_names.py:1-111]()
*   [src/services/migrations/migrate_provider_type_names.py:28-35]()
*   [src/services/llm_providers/__init__.py:3-6]()
*   [src/services/llm_providers/__init__.py:7]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/daemon_worker.py](src/daemon_worker.py)
- [tests/test_qt_compat.py](tests/test_qt_compat.py)
- [tests/test_settings_workers.py](tests/test_settings_workers.py)

</details>



This page provides a high-level overview of the `tests/` suite within the IDAssist codebase, outlining the general patterns and types of tests implemented. It serves as a parent page, linking to more detailed child pages for specific testing areas. The testing framework primarily uses Python's `unittest` module.

The tests cover various aspects of the plugin, from core functionalities like LLM provider integration and message formatting to UI components and background workers. A significant focus is placed on ensuring robustness, especially concerning asynchronous operations and IDA Pro's Qt environment.

## Overview of the `tests/` Directory

The `tests/` directory contains unit and integration tests designed to validate the functionality and stability of the IDAssist plugin. The tests are organized to mirror the structure of the `src/` directory, making it easier to locate tests for specific modules. Key areas covered include:

- **LLM Provider Integration**: Verifying the correct interaction with various LLM APIs, including message formatting, streaming, and error handling.
- **Settings and Persistence**: Ensuring that user settings, provider configurations, and database migrations work as expected.
- **UI and Compatibility**: Testing the Qt-based UI components and the compatibility layer that bridges IDA Pro's environment with Python's asynchronous capabilities.
- **Worker Processes**: Validating the behavior of background workers, especially their ability to be interrupted safely.

The testing strategy often involves mocking external dependencies, such as network requests to LLM providers or IDA Pro's internal APIs, to ensure tests are fast, reliable, and isolated.

## Provider and Format Tests

This section covers tests related to the LLM provider abstraction layer, including the base provider contract, specific provider implementations (like Bedrock and OpenWebUI), and the message formatting used for communication with LLMs. These tests are crucial for ensuring that IDAssist can seamlessly integrate with various AI models and platforms. They validate the factory registration, migration logic for provider configurations, and the correct serialization/deserialization of messages. For details, see [Provider and Format Tests](#9.1).

## Settings, Worker and Qt Compat Tests

This area focuses on the reliability of the `SettingsService`, the behavior of background `DaemonWorker` threads, and the `qt_compat` module. Tests for settings ensure data persistence and correct configuration management. Worker tests, such as those in `tests/test_settings_workers.py` [tests/test_settings_workers.py:1-46](), validate the safe cancellation of asynchronous tasks, which is critical for preventing crashes in IDA Pro. The `qt_compat` tests, found in `tests/test_qt_compat.py` [tests/test_qt_compat.py:1-49](), verify that the Qt compatibility layer correctly exposes necessary PySide members and handles imports, ensuring the UI components function as expected in IDA's environment. For details, see [Settings, Worker and Qt Compat Tests](#9.2).

### DaemonWorker Cancellation Test

The `DaemonWorker` class [src/daemon_worker.py:10-117]() is designed to run background tasks safely, especially in a Qt environment where `QThread` objects can cause issues if not managed carefully. The `test_async_worker_cancels_without_destroying_a_qthread` test [tests/test_settings_workers.py:14-43]() specifically verifies that an asynchronous worker can be interrupted without causing a crash or resource leak.

```mermaid
graph TD
    A["TestSettingsWorkers.test_async_worker_cancels_without_destroying_a_qthread"] --> B["AsyncWorker.start()"]
    B --> C["threading.Thread(target=_bootstrap, daemon=True).start()"]
    C --> D["_bootstrap()"]
    D --> E["AsyncWorker.run()"]
    E --> F["asyncio.new_event_loop()"]
    E --> G["loop.create_task(wait_forever())"]
    E --> H["_set_async_task(loop, task)"]
    H --> I{"isInterruptionRequested()?"}
    I -- No --> J["run_async_task(loop, task, 30)"]
    G --> K["wait_forever()"]
    K --> L["started.set()"]
    L --> M["asyncio.Event().wait()"]
    A --> N["started.wait(1.0)"]
    N -- True --> O["worker.requestInterruption()"]
    O --> P["_interruption_requested.set()"]
    O --> Q{"loop is running?"}
    Q -- Yes --> R["loop.call_soon_threadsafe(task.cancel)"]
    R --> J
    J -- asyncio.CancelledError --> S["_clear_async_task()"]
    S --> T["loop.close()"]
    T --> U["finished.emit()"]
    A --> V["worker.wait(1000)"]
    A --> W["assertFalse(worker.isRunning())"]
```
**Diagram: DaemonWorker Async Cancellation Flow**
Sources: [tests/test_settings_workers.py:14-43](), [src/daemon_worker.py:10-117]()

### Qt Compatibility Module Test

The `qt_compat` module [src/qt_compat.py]() acts as a shim to ensure that IDAssist's Qt-based UI components work correctly within IDA Pro, which might use different PySide versions or configurations. The `test_all_consumer_imports_are_exported` test [tests/test_qt_compat.py:30-46]() programmatically checks that all symbols imported from `qt_compat` by other modules in the `src/` directory are indeed exported by `qt_compat`. This prevents `ImportError` issues and ensures the compatibility layer is complete.

```mermaid
graph TD
    A["TestQtCompat.test_all_consumer_imports_are_exported"] --> B["source_root = Path(__file__).parent.parent / 'src'"]
    B --> C["Iterate over *.py in source_root"]
    C --> D["ast.parse(path.read_text())"]
    D --> E["ast.walk(tree)"]
    E --> F{"node is ast.ImportFrom and node.module.endswith('qt_compat')?"}
    F -- Yes --> G["requested.update(alias.name for alias in node.names if alias.name != '*')"]
    G --> H["missing = sorted(name for name in requested if not hasattr(qt_compat, name))"]
    H --> I["assertEqual(missing, [])"]
```
**Diagram: Qt Compatibility Export Verification**
Sources: [tests/test_qt_compat.py:30-46]()

---

# Page: Provider and Format Tests

# 9.1. Provider and Format Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/llm_providers/bedrock_provider.py](src/services/llm_providers/bedrock_provider.py)
- [src/services/message_format_service.py](src/services/message_format_service.py)
- [tests/test_bedrock_factory.py](tests/test_bedrock_factory.py)
- [tests/test_bedrock_message_format.py](tests/test_bedrock_message_format.py)
- [tests/test_bedrock_migration.py](tests/test_bedrock_migration.py)
- [tests/test_bedrock_provider.py](tests/test_bedrock_provider.py)
- [tests/test_provider_types.py](tests/test_provider_types.py)

</details>



This page details the testing strategy and implementation for LLM providers, focusing on the AWS Bedrock provider, the provider factory, database migrations, and message format handling. It also covers general tests for `ProviderType` enumeration and the mocking techniques used.

## Bedrock Provider Tests

The `BedrockProvider` [src/services/llm_providers/bedrock_provider.py]() is tested extensively to ensure its correct integration with the AWS Bedrock Converse API. The tests primarily use `unittest.mock.patch` to simulate `boto3` client responses, allowing for isolated and deterministic testing without actual AWS calls.

### Chat Completion Tests

The `TestBedrockProviderChat` class [tests/test_bedrock_provider.py:29-462]() focuses on the `chat_completion` and `chat_completion_stream` methods of the `BedrockProvider`.

**Key Test Scenarios:**
*   **Content and Usage Extraction**: Verifies that the `chat_completion` method correctly extracts the generated text content and token usage from the mocked Bedrock API response [tests/test_bedrock_provider.py:103-117]().
*   **API Call Arguments**: Ensures that `chat_completion` calls the `boto3` `converse` method with the correct `modelId`, `messages`, and `inferenceConfig` parameters, including `maxTokens`, `temperature`, `topP`, and `stopSequences` [tests/test_bedrock_provider.py:119-127]().
*   **System Prompt Handling**: Confirms that system messages are correctly passed in the `system` field of the Bedrock `converse` request, separate from the main `messages` array [tests/test_bedrock_provider.py:130-151]().
*   **Tool Call and Tool Result Handling**: Tests the `_prepare_messages` static method [src/services/llm_providers/bedrock_provider.py:99-150]() to ensure that `ToolCall` objects from the internal `ChatMessage` format are correctly translated into Bedrock's `toolUse` blocks, and `TOOL` role messages (tool results) are translated into `toolResult` blocks within a `user` role message [tests/test_bedrock_provider.py:153-177]().
*   **Streaming Responses**: Validates that `chat_completion_stream` correctly yields chunks of content and eventually the final metadata (usage, stop reason) from a mocked streaming response [tests/test_bedrock_provider.py:179-219]().
*   **Error Handling**: Tests various error conditions, including `ClientError` (e.g., `AccessDeniedException` for authentication, `ThrottlingException` for rate limits), `NoCredentialsError`, and `ProfileNotFound`, ensuring they are mapped to the appropriate internal `APIProviderError` subclasses like `AuthenticationError` or `RateLimitError` [tests/test_bedrock_provider.py:221-309]().
*   **Model Discovery**: The `get_available_models` method is tested to ensure it correctly parses the `list_foundation_models` response from `boto3` and returns `ProviderModelDiscoveryResult` objects [tests/test_bedrock_provider.py:311-330]().

**Mocking Strategy:**
The `boto3` library is mocked using `@patch(BEDROCK_MODULE + '.boto3')` [tests/test_bedrock_provider.py:88](). A `MagicMock` object simulates the `boto3.Session` and its `client` method, which in turn returns another `MagicMock` representing the Bedrock client. This client's `converse` and `converse_stream` methods are then configured to return predefined mock responses (`self.mock_converse_response`, `self.mock_converse_stream_response`) [tests/test_bedrock_provider.py:36-66]().

```mermaid
graph TD
    subgraph "Test Execution"
        A[TestBedrockProviderChat] --> B{_do_chat / _do_stream}
        B --> C[patch boto3]
    end

    subgraph "Mocked boto3 Interaction"
        C --> D[boto3.Session.return_value = mock_session]
        D --> E[mock_session.client.return_value = mock_client]
        E --> F[mock_client.converse.return_value = mock_response]
        E --> G[mock_client.converse_stream.return_value = mock_stream_response]
    end

    subgraph "BedrockProvider"
        H[BedrockProvider.chat_completion] --> F
        I[BedrockProvider.chat_completion_stream] --> G
        J[BedrockProvider.get_available_models] --> K[mock_client.list_foundation_models]
    end

    subgraph "Internal Data Models"
        L[ChatRequest]
        M[ChatMessage]
        N[ToolCall]
    end

    F -- Bedrock Converse API format --> H
    G -- Bedrock ConverseStream API format --> I
    K -- Bedrock list_foundation_models API format --> J

    H -- ChatResponse --> A
    I -- AsyncGenerator[ChatResponse] --> A
    J -- ProviderModelDiscoveryResult --> A

    L --> H
    M --> H
    N --> H
    L --> I
    M --> I
    N --> I

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Bedrock Provider Test Flow with Mocking**
Sources: [tests/test_bedrock_provider.py:29-462](), [src/services/llm_providers/bedrock_provider.py:99-150]()

## Provider Factory Tests

The `LLMProviderFactory` [src/services/llm_providers/provider_factory.py]() is responsible for creating instances of `BaseLLMProvider` subclasses based on configuration. The `TestBedrockFactory` class [tests/test_bedrock_factory.py:16-102]() ensures that `BedrockProvider` is correctly registered and instantiated by the factory.

**Key Test Scenarios:**
*   **Registration**: Verifies that `ProviderType.BEDROCK` is recognized as a supported provider type by the factory [tests/test_bedrock_factory.py:23-24]().
*   **Provider Creation**: Tests the creation of a `BedrockProvider` instance with minimal and full configuration, including AWS-specific credentials (`aws_region`, `aws_profile`, `aws_access_key_id`, `aws_secret_access_key`) [tests/test_bedrock_factory.py:27-57]().
*   **Type Support**: Confirms that the `BedrockProviderFactory` specifically supports `ProviderType.BEDROCK` and no other types [tests/test_bedrock_factory.py:59-64]().
*   **Global Factory Integration**: Ensures that the global singleton `LLMProviderFactory` also includes `BEDROCK` support [tests/test_bedrock_factory.py:66-69]().
*   **Error Handling**: Checks that the factory raises an `LLMProviderError` if required configuration parameters are missing for `BedrockProvider` [tests/test_bedrock_factory.py:93-98]().

Sources: [tests/test_bedrock_factory.py:16-102]()

## Bedrock Migration Tests

The `add_aws_bedrock_config` migration [src/services/migrations/add_aws_bedrock_config.py]() is tested by `TestBedrockMigration` [tests/test_bedrock_migration.py:45-148]() to ensure that the `llm_providers` table in `settings.db` is correctly updated to include AWS-specific configuration columns.

**Key Test Scenarios:**
*   **Column Addition**: Verifies that the `aws_region`, `aws_profile`, `aws_access_key_id`, and `aws_secret_access_key` columns are added to the `llm_providers` table [tests/test_bedrock_migration.py:65-72]().
*   **Idempotency**: Ensures that running the migration multiple times does not cause errors or duplicate columns [tests/test_bedrock_migration.py:74-81]().
*   **Data Preservation**: Confirms that existing data in the `llm_providers` table remains intact after the migration [tests/test_bedrock_migration.py:83-96]().
*   **Default Values**: Checks that the newly added AWS columns have empty string as their default value for existing rows [tests/test_bedrock_migration.py:98-113]().
*   **Empty/Pre-migrated DBs**: Tests the migration's robustness when applied to an empty `llm_providers` table or a table that already contains the AWS columns [tests/test_bedrock_migration.py:115-147]().

The tests use `sqlite3` to create temporary database files and inspect their schema and data before and after applying the migration.

Sources: [tests/test_bedrock_migration.py:45-148](), [src/services/migrations/add_aws_bedrock_config.py]()

## Provider Type Tests

The `ProviderType` enumeration [src/services/models/provider_types.py]() defines all supported LLM provider types and their associated metadata (display names, default URLs, default models, capabilities). The `TestProviderTypeEnum` class [tests/test_provider_types.py:12-74]() validates the integrity and correctness of this enum.

**Key Test Scenarios:**
*   **Bedrock Existence**: Confirms that `ProviderType.BEDROCK` exists and has the correct string value [tests/test_provider_types.py:15-19]().
*   **Metadata Completeness**: Ensures that all `ProviderType` members have associated display names, default URLs, and default models [tests/test_provider_types.py:21-40]().
*   **Bedrock Defaults**: Verifies the specific default values and capabilities for `ProviderType.BEDROCK`, such as supporting tool calls and streaming but not embeddings or API keys [tests/test_provider_types.py:42-54]().
*   **Existing Provider Integrity**: Checks that the capabilities of other established provider types (e.g., OpenAI, Ollama) remain as expected [tests/test_provider_types.py:56-63]().
*   **String Conversion**: Tests the ability to convert `ProviderType` to and from its string representation [tests/test_provider_types.py:65-68]().
*   **No Duplicate Values**: Ensures that no two enum members share the same underlying string value [tests/test_provider_types.py:70-73]().

Sources: [tests/test_provider_types.py:12-74](), [src/services/models/provider_types.py]()

## Message Format Tests

The `MessageFormatService` [src/services/message_format_service.py]() is responsible for translating between the internal `ChatMessage` format and provider-specific message formats. `TestBedrockMessageFormat` [tests/test_bedrock_message_format.py:14-49]() specifically tests the Bedrock adapter.

**Key Test Scenarios:**
*   **Adapter Registration**: Confirms that the `BedrockMessageAdapter` is correctly registered with the `MessageFormatService` and can be retrieved [tests/test_bedrock_message_format.py:20-24]().
*   **User Message Normalization**: Verifies that `create_user_message` for Bedrock produces a normalized internal representation suitable for storage [tests/test_bedrock_message_format.py:26-29]().
*   **Tool Call Conversion**: Tests the `to_native_format` method for `ProviderType.BEDROCK` to ensure that `ChatMessage` objects containing `ToolCall` information are correctly converted into an OpenAI-compatible format for storage, which is then used by the Query tab's continuation logic [tests/test_bedrock_message_format.py:31-49](). This is crucial because while Bedrock has its own native tool format for API calls, the internal storage and Query tab logic might use a more generalized (OpenAI-like) representation.

```mermaid
graph TD
    subgraph "Internal Representation"
        A[ChatMessage]
        B[MessageRole]
        C[ToolCall]
    end

    subgraph "MessageFormatService"
        D[MessageFormatService]
        E[BedrockMessageAdapter]
        F[OpenAIMessageAdapter]
        G[AnthropicMessageAdapter]
    end

    subgraph "Provider-Specific Formats"
        H["Bedrock Converse API Format (Internal Storage)"]
        I["OpenAI API Format"]
        J["Anthropic API Format"]
    end

    A -- to_native_format(BEDROCK) --> E
    E -- "OpenAI-compatible JSON" --> H
    A -- to_native_format(OPENAI_PLATFORM) --> F
    F -- "OpenAI API JSON" --> I
    A -- to_native_format(ANTHROPIC_PLATFORM) --> G
    G -- "Anthropic API JSON" --> J

    H -- from_native_format --> A
    I -- from_native_format --> A
    J -- from_native_format --> A

    D -- get_adapter(ProviderType) --> E
    D -- get_adapter(ProviderType) --> F
    D -- get_adapter(ProviderType) --> G

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Message Format Service Data Flow**
Sources: [src/services/message_format_service.py:1-196](), [tests/test_bedrock_message_format.py:14-49]()

Sources: [tests/test_bedrock_message_format.py:14-49](), [src/services/message_format_service.py:1-196]()

---

# Page: Settings, Worker and Qt Compat Tests

# Settings, Worker and Qt Compat Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/daemon_worker.py](src/daemon_worker.py)
- [tests/test_qt_compat.py](tests/test_qt_compat.py)
- [tests/test_settings_service.py](tests/test_settings_service.py)
- [tests/test_settings_workers.py](tests/test_settings_workers.py)

</details>



This page details the unit and integration tests for the `SettingsService`, background `DaemonWorker` threads, and the `qt_compat` layer. These tests ensure the robustness and correct behavior of critical infrastructure components, particularly focusing on data persistence, thread safety, and compatibility with IDA's Qt environment.

## Settings Service Tests

The `TestSettingsServiceAWSFields` class in `tests/test_settings_service.py` focuses on verifying the persistence and retrieval of AWS-specific fields within the `llm_providers` table in the `settings.db` SQLite database. This is crucial for ensuring that LLM provider configurations, especially for AWS Bedrock, are correctly stored and managed.

The tests simulate the behavior of the `SettingsService` by directly interacting with the SQLite database.

### Setup and Teardown

Before each test, a temporary SQLite database file (`settings.db`) is created in a temporary directory [tests/test_settings_service.py:38-40](). The `_create_base_table` function [tests/test_settings_service.py:15-31]() initializes the `llm_providers` table with its original schema. Subsequently, the `migrate_add_aws_bedrock_config` migration [tests/test_settings_service.py:44]() is applied to add the AWS-specific columns (`aws_region`, `aws_profile`, `aws_access_key_id`, `aws_secret_access_key`) to the table. After each test, the temporary directory and its contents are removed [tests/test_settings_service.py:47-48]().

### Key Test Functions

*   `_add_provider(self, name, model, url, provider_type, **extra)`: This helper function simulates `SettingsService.add_llm_provider` by directly inserting a new LLM provider record into the `llm_providers` table [tests/test_settings_service.py:50-72](). It includes logic to handle the AWS-specific fields.
*   `_get_providers(self)`: This helper function simulates `SettingsService.get_llm_providers` by querying the `llm_providers` table and returning a list of provider dictionaries, including all AWS fields [tests/test_settings_service.py:74-94]().

### Test Cases

*   `test_add_provider_with_aws_fields`: Verifies that inserting a provider with AWS fields succeeds and returns a valid ID [tests/test_settings_service.py:96-105]().
*   `test_get_provider_returns_aws_fields`: Asserts that when a Bedrock provider is added, the retrieved provider record correctly contains the stored AWS region, profile, and access key ID [tests/test_settings_service.py:107-119]().
*   `test_non_bedrock_has_empty_aws_fields`: Confirms that non-Bedrock providers (e.g., Ollama) have empty strings for their AWS-specific fields, indicating that these fields are not populated for irrelevant provider types [tests/test_settings_service.py:121-127]().
*   `test_mixed_providers`: Ensures that both Bedrock and non-Bedrock providers can coexist in the database, and their respective AWS fields are correctly stored or left empty [tests/test_settings_service.py:129-139]().
*   `test_update_aws_fields`: Checks that updating the AWS-specific fields for an existing provider record works as expected [tests/test_settings_service.py:141-156]().

### Settings Service Test Flow

```mermaid
graph TD
    A[Start Test] --> B{setUp};
    B --> C[Create temp settings.db];
    C --> D[Call _create_base_table];
    D --> E[Apply migrate_add_aws_bedrock_config];
    E --> F{Test Case Execution};
    F -- _add_provider --> G[Insert LLM Provider into DB];
    F -- _get_providers --> H[Select LLM Providers from DB];
    F -- test_update_aws_fields --> I[Update LLM Provider in DB];
    G --> J[Assertions on DB state];
    H --> J;
    I --> J;
    J --> K{tearDown};
    K --> L[Remove temp settings.db];
    L --> M[End Test];
```
Sources:
* [tests/test_settings_service.py:1-159]()
* [src/services/migrations/add_aws_bedrock_config.py]()

## Worker Tests

The `TestSettingsWorkers` class in `tests/test_settings_workers.py` focuses on regression testing the `DaemonWorker` class, specifically its ability to handle asynchronous tasks and respond to interruption requests safely. The `DaemonWorker` is designed to prevent IDA process aborts when UI elements (like settings dialogs) are closed while background tasks are still running [src/daemon_worker.py:10-18]().

### DaemonWorker Overview

The `DaemonWorker` [src/daemon_worker.py:10-117]() is a `QObject`-derived class that runs its `run` method in a separate daemon Python thread. This design ensures that the worker's lifecycle is managed independently of Qt's event loop, preventing issues where deleting a `QThread` while its native thread is active could lead to crashes. It provides mechanisms for starting, checking status, requesting interruption, and waiting for the thread to finish. It also includes specific handling for `asyncio` tasks, allowing them to be cancelled cooperatively.

### Key Functions and Attributes

*   `_thread`: The underlying `threading.Thread` instance [src/daemon_worker.py:23]().
*   `_interruption_requested`: A `threading.Event` used to signal interruption to the worker's `run` method [src/daemon_worker.py:24]().
*   `_async_loop`, `_async_task`: Stores the `asyncio` event loop and task if the worker is running an asynchronous operation [src/daemon_worker.py:26-28]().
*   `start()`: Initializes and starts the daemon thread [src/daemon_worker.py:30-39]().
*   `run()`: Abstract method to be implemented by subclasses, containing the worker's main logic [src/daemon_worker.py:51]().
*   `requestInterruption()`: Sets the `_interruption_requested` event and attempts to cancel any active `asyncio` task [src/daemon_worker.py:57-70]().
*   `wait(timeout_ms)`: Joins the worker's thread, optionally with a timeout [src/daemon_worker.py:76-85]().
*   `_set_async_task(loop, task)`: Registers an `asyncio` loop and task with the worker, also checking for immediate interruption [src/daemon_worker.py:87-94]().
*   `run_async_task(loop, task, timeout_seconds)`: Executes an `asyncio` task, periodically checking for interruption and enforcing a timeout [src/daemon_worker.py:100-117]().

### Test Case: `test_async_worker_cancels_without_destroying_a_qthread`

This test verifies that an `AsyncWorker` (a subclass of `DaemonWorker`) can be started, perform an asynchronous operation, and then be safely interrupted and shut down without issues [tests/test_settings_workers.py:14-43]().

1.  An `AsyncWorker` subclass is defined, which overrides `run()` to create an `asyncio` event loop and a `wait_forever` task [tests/test_settings_workers.py:19-35]().
2.  The `wait_forever` task sets a `threading.Event` (`started`) to signal that it has begun, then waits indefinitely [tests/test_settings_workers.py:32-35]().
3.  The worker is started, and the test waits for the `started` event to confirm the async task is running [tests/test_settings_workers.py:37-39]().
4.  `requestInterruption()` is called on the worker [tests/test_settings_workers.py:40](). This should trigger the `asyncio.CancelledError` within the `run` method [tests/test_settings_workers.py:26]().
5.  The test then calls `worker.wait()` to ensure the worker thread terminates gracefully [tests/test_settings_workers.py:41]().
6.  Finally, it asserts that the worker is no longer running [tests/test_settings_workers.py:42]().

### DaemonWorker Test Flow

```mermaid
graph TD
    A[TestSettingsWorkers.test_async_worker_cancels_without_destroying_a_qthread] --> B{Instantiate AsyncWorker};
    B --> C[Call worker.start()];
    C --> D[AsyncWorker.run() starts in daemon thread];
    D --> E[asyncio.new_event_loop()];
    E --> F[loop.create_task(wait_forever())];
    F --> G[started.set()];
    G --> H[await asyncio.Event().wait()];
    H -- (in parallel) --> I[Test thread: self.assertTrue(started.wait(1.0))];
    I --> J[Test thread: worker.requestInterruption()];
    J --> K[DaemonWorker._interruption_requested.set()];
    K --> L[loop.call_soon_threadsafe(task.cancel())];
    L --> M[asyncio.CancelledError in wait_forever()];
    M --> N[AsyncWorker.run() exits];
    N --> O[DaemonWorker.finished.emit()];
    O --> P[Test thread: worker.wait(1000)];
    P --> Q[Test thread: self.assertFalse(worker.isRunning())];
    Q --> R[End Test];
```
Sources:
* [tests/test_settings_workers.py:1-46]()
* [src/daemon_worker.py:1-117]()

## Qt Compat Tests

The `TestQtCompat` class in `tests/test_qt_compat.py` is responsible for regression testing the `qt_compat` shim. This shim provides a compatibility layer for Qt bindings (PySide6 in this case) within IDA Pro, ensuring that necessary Qt symbols are available and correctly exposed, regardless of how they are imported.

### `qt_compat` Shim Purpose

The `src/qt_compat.py` module acts as an abstraction layer for Qt, primarily to handle potential differences or specific requirements when running within IDA Pro. It ensures that common Qt classes and functions are accessible consistently.

### Key Test Cases

*   `test_named_members_do_not_depend_on_module_all`: This test verifies that specific Qt members (like `QObject`, `QDateTime`, `QPointF`) are correctly identified and exported by the `_binding_exports` function, even if they are not explicitly listed in the `__all__` attribute of a mock Qt module [tests/test_qt_compat.py:14-29](). This ensures that the compatibility layer can find and expose commonly used Qt classes regardless of the underlying binding's `__all__` definition.
*   `test_all_consumer_imports_are_exported`: This is a comprehensive test that scans the entire `src` directory for Python files. It parses the Abstract Syntax Tree (AST) of each file to identify all symbols imported from `src.qt_compat` [tests/test_qt_compat.py:31-43](). It then asserts that every one of these imported symbols is actually present as an attribute of the `qt_compat` module itself [tests/test_qt_compat.py:44](). This guarantees that any part of the codebase that relies on `qt_compat` for a specific symbol will find it, preventing `AttributeError`s due to missing exports.

### Qt Compat Test Flow

```mermaid
graph TD
    A[TestQtCompat.test_named_members_do_not_depend_on_module_all] --> B{Create Mock Qt Module};
    B --> C[Mock Module: __all__=(), QObject, QDateTime, QPointF];
    C --> D[Call qt_compat._binding_exports(mock_module)];
    D --> E[Assert QObject, QDateTime, QPointF are in exports];
    E --> F[End Test];

    G[TestQtCompat.test_all_consumer_imports_are_exported] --> H{Scan src/ directory for .py files};
    H --> I[For each .py file:];
    I --> J[Parse AST];
    J --> K{Find ast.ImportFrom nodes where module ends with "qt_compat"};
    K --> L[Extract all imported names (excluding '*')];
    L --> M[Collect all requested names into a set];
    M --> N{Iterate through requested names};
    N --> O[Check if name exists as attribute of src.qt_compat];
    O -- Missing --> P[Add to 'missing' list];
    P --> Q[Assert 'missing' list is empty];
    Q --> R[End Test];
```
Sources:
* [tests/test_qt_compat.py:1-49]()
* [src/qt_compat.py]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-plugin.json](ida-plugin.json)
- [src/services/graphrag/function_signature_generator.py](src/services/graphrag/function_signature_generator.py)
- [src/services/graphrag/models.py](src/services/graphrag/models.py)
- [src/services/graphrag/query_engine.py](src/services/graphrag/query_engine.py)
- [src/services/graphrag/structure_extractor.py](src/services/graphrag/structure_extractor.py)
- [src/services/internal_tools.py](src/services/internal_tools.py)
- [src/services/llm_providers/base_provider.py](src/services/llm_providers/base_provider.py)
- [src/services/llm_providers/gemini_oauth_provider.py](src/services/llm_providers/gemini_oauth_provider.py)
- [src/services/llm_providers/openai_oauth_provider.py](src/services/llm_providers/openai_oauth_provider.py)
- [src/services/models/symgraph_models.py](src/services/models/symgraph_models.py)
- [src/views/query_tab_view.py](src/views/query_tab_view.py)
- [src/views/symgraph_tab_view.py](src/views/symgraph_tab_view.py)

</details>



This page provides definitions for key terms and concepts specific to the IDAssist plugin, including their purpose, implementation details, and relevant code pointers.

## IDAssist
IDAssist is an AI-powered reverse engineering plugin for IDA Pro 9.x. It integrates large language models (LLMs) with IDA Pro to provide features like LLM chat, semantic knowledge graphs (GraphRAG), RAG search, and collaboration capabilities via SymGraph. It aims to enhance the reverse engineering workflow by leveraging AI for analysis and understanding of binary code.

Sources: [ida-plugin.json:4-7]()

## SymGraph
SymGraph is a remote platform designed for collaboration on binary analysis. IDAssist integrates with SymGraph to allow users to synchronize symbols, documents, and semantic graphs. This enables sharing analysis results and collaborating with other reverse engineers. The `SymGraphService` handles HTTP communication with the platform, managing authentication, data transfer, and conflict resolution.

Sources: [ida-plugin.json:10-10](), [src/services/models/symgraph_models.py:1-656](), [src/views/symgraph_tab_view.py:1-1422]()

## GraphRAG
GraphRAG refers to the semantic knowledge graph and Retrieval Augmented Generation (RAG) subsystem within IDAssist. It involves extracting structural and semantic information from the binary, storing it in a graph database, and using this graph to augment LLM queries. This allows the LLM to reason over the binary's structure and semantics, providing more accurate and context-aware responses. Key components include `GraphStore` for persistence, `StructureExtractor` for initial graph population, and `GraphRAGQueryEngine` for querying the graph.

Sources: [src/services/graphrag/models.py:1-276](), [src/services/graphrag/query_engine.py:1-374](), [src/services/graphrag/structure_extractor.py:1-533]()

## MCP
MCP stands for "Multi-tool Co-processor." It's a framework that allows LLMs to interact with external tools and services. In IDAssist, MCP is used to enable the LLM to execute IDA-specific actions (like decompiling functions, renaming variables) and potentially interact with other external analysis tools. The `mcp` package is listed as a Python dependency.

Sources: [ida-plugin.json:29-29]()

## ReAct
ReAct (Reasoning and Acting) is an agentic loop used by IDAssist's LLM. It's a paradigm where the LLM interleaves reasoning steps (e.g., "I need to find X, so I will use tool Y") with action steps (executing tool Y). This allows the LLM to perform complex tasks by breaking them down into smaller, executable steps, dynamically choosing tools, and adapting its plan based on tool outputs. The "ReAct Agent" checkbox in the Query tab enables this mode.

Sources: [src/views/query_tab_view.py:172-172]()

## RLHF
RLHF stands for Reinforcement Learning from Human Feedback. In IDAssist, it refers to the mechanism for collecting user feedback on LLM responses. The `rlhf_feedback_requested` signal in `QueryTabView` indicates that users can provide upvote/downvote feedback, which can be used to improve the LLM's performance over time.

Sources: [src/views/query_tab_view.py:89-89]()

## ConflictAction
`ConflictAction` is an `Enum` defined in `symgraph_models.py` that specifies how conflicts are handled during synchronization operations with SymGraph. When pulling data from SymGraph, if a local item conflicts with a remote item, a `ConflictAction` determines the resolution strategy (e.g., `NEW`, `CONFLICT`, `SAME`, `LOCAL_ONLY`).

Sources: [src/services/models/symgraph_models.py:13-19]()

## PushScope
`PushScope` is an `Enum` in `symgraph_models.py` that defines the granularity of data to be pushed to SymGraph. It can be either `FULL_BINARY` (the entire binary's analysis) or `CURRENT_FUNCTION` (only the analysis related to the currently selected function).

Sources: [src/services/models/symgraph_models.py:21-24]()

## Merge Policy
The Merge Policy defines how changes are applied when synchronizing data with SymGraph, particularly during pull operations. In `SymGraphTabView`, policies like `MERGE_POLICY_UPSERT`, `MERGE_POLICY_PREFER_LOCAL`, and `MERGE_POLICY_REPLACE` are available. These policies dictate whether local changes are overwritten, preserved, or merged with remote changes.

Sources: [src/views/symgraph_tab_view.py:60-62]()

## Binary Revision
A `BinaryRevision` represents a specific version of a binary's analysis data stored on the SymGraph platform. It includes metadata such as the version number, creation timestamp, visibility, and whether it's the latest revision. This allows users to track changes and revert to previous states of analysis.

Sources: [src/services/models/symgraph_models.py:139-155]()

## Fingerprint
While not explicitly defined as a class or enum in the provided snippets, "fingerprint" in the context of SymGraph synchronization typically refers to a unique identifier or hash of the binary's content or its analysis state. This is used to detect changes and identify which binary revision is being referred to. The `BinaryUploadResult` contains a `sha256` field, which serves as a fingerprint for the raw binary.

Sources: [src/services/models/symgraph_models.py:116-135]()

## execute_on_main_thread
`execute_on_main_thread` is a utility function in `src/ida_compat.py` that ensures a given callable is executed on IDA Pro's main thread. This is crucial for thread-safety when interacting with IDA's API, as most IDA functions are not thread-safe and must be called from the main thread. It's used extensively by internal tools and graph extraction processes.

Sources: [src/services/internal_tools.py:12-12](), [src/services/graphrag/function_signature_generator.py:7-7](), [src/services/graphrag/structure_extractor.py:22-22]()

## ViewLevel
`ViewLevel` is an enum (likely defined in `binary_context_service.py`) that represents the current level of detail or scope the user is viewing in IDA Pro. For example, it could indicate whether the user is viewing a function, a basic block, or the entire binary. This context is used by IDAssist to tailor its responses and tool suggestions.

Sources: [src/services/graphrag/structure_extractor.py:20-20]()

## Context Macros
Context Macros are placeholders or variables that can be used in LLM queries within the Query tab. They allow users to dynamically insert information about the current IDA Pro context (e.g., current function name, address, selected text) into their prompts, making queries more relevant to the ongoing analysis.

Sources: [src/views/query_tab_view.py:1-901]() (Implied by the Query tab's functionality, though not explicitly defined in the provided snippet)

## Reasoning Effort
Reasoning Effort refers to the computational resources and time the LLM dedicates to generating a response. It can be influenced by factors like the complexity of the query, the number of tool calls, and the depth of the ReAct agent's planning. Users might have settings to control the "reasoning effort" to balance response quality with latency and cost.

## Responses API
The Responses API is an OpenAI endpoint used by the `OpenAICodexProvider` for ChatGPT Pro/Plus subscriptions. It's a specific API that requires particular headers and instructions to function correctly, mimicking the official Codex CLI. It enables IDAssist to leverage OpenAI's advanced models through a subscription model rather than direct API keys.

Sources: [src/services/llm_providers/openai_oauth_provider.py:5-23]()

## Code Assist proxy
The Code Assist proxy (`cloudcode-pa.googleapis.com`) is an endpoint used by the `GeminiOAuthProvider` to access Google Gemini models. This proxy is part of Google's infrastructure for tools like Code Assist and requires OAuth authentication rather than API keys. IDAssist routes Gemini requests through this proxy.

Sources: [src/services/llm_providers/gemini_oauth_provider.py:7-9](), [src/services/llm_providers/gemini_oauth_provider.py:52-52]()

## PKCE
PKCE (Proof Key for Code Exchange) is an OAuth 2.0 extension designed to prevent authorization code interception attacks. It's used by OAuth-based LLM providers like `OpenAICodexProvider` and `GeminiOAuthProvider` to securely authenticate users and obtain access tokens without exposing client secrets.

Sources: [src/services/llm_providers/openai_oauth_provider.py:19-19]() (Implied by "OAuth PKCE authentication")

## DaemonWorker
`DaemonWorker` is a base class for background worker threads in IDAssist. It's part of the `qt_compat` module, providing a mechanism for performing long-running tasks (like LLM queries, graph extraction, or SymGraph synchronization) in the background without blocking the IDA Pro UI.

## ProviderType
`ProviderType` is an `Enum` that categorizes different types of LLM providers (e.g., `openai_platform`, `aws_bedrock`, `gemini_oauth`). This allows IDAssist to dynamically load and manage various LLM integrations, each with its specific API and authentication requirements.

Sources: [src/services/llm_providers/base_provider.py:16-16](), [src/services/llm_providers/openai_oauth_provider.py:42-42](), [src/services/llm_providers/gemini_oauth_provider.py:43-43]()

## Document Chat
A Document Chat is a feature that allows the LLM to generate a new, standalone chat document with custom markdown content. This is useful for creating analysis reports, summaries, or findings that are separate from the main conversation flow. The `ga_add_document` internal tool is used to create these.

Sources: [src/services/internal_tools.py:36-37](), [src/services/internal_tools.py:144-154]()

## Approval Tier
Approval Tiers are part of the MCP (Multi-tool Co-processor) framework, defining different levels of user approval required before the LLM can execute certain tools or actions. This mechanism ensures that potentially sensitive or destructive actions are reviewed by the user, enhancing safety and control. The `approval_policy` in the `CODEX_INSTRUCTIONS` for the OpenAI provider hints at this concept.

Sources: [src/services/llm_providers/openai_oauth_provider.py:102-107]()

## Taint Analysis
Taint Analysis is a security analysis technique used by GraphRAG to track the flow of "tainted" data (e.g., user input, network data) through a program to identify potential vulnerabilities. The `TAINT_FLOWS_TO` edge type in `graphrag_models.py` indicates a path of taint propagation in the semantic graph.

Sources: [src/services/graphrag/models.py:125-125]()

## Community Detection
Community Detection is an algorithm used in GraphRAG to identify clusters of related functions or modules within the binary's call graph. The Leiden algorithm is mentioned as a method for this. The `MODULE` and `COMMUNITY` node types, and `BELONGS_TO_COMMUNITY` and `SIBLING` edge types, represent the results of this analysis in the semantic graph.

Sources: [src/services/graphrag/models.py:29-30](), [src/services/graphrag/models.py:34-35](), [src/services/graphrag/models.py:141-147]()

## Transcript
A Transcript refers to the complete history of a chat conversation with the LLM, including user queries, LLM responses, and any tool calls or intermediate steps. The `transcript_service` and `transcript_renderer` are responsible for managing and displaying this history, often in a streaming markdown browser.

Sources: [src/views/query_tab_view.py:1-901]() (Implied by chat history and streaming markdown browser)

### Natural Language Space to Code Entity Space Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        IDAssistNL["IDAssist (Plugin)"]
        SymGraphNL["SymGraph (Platform)"]
        GraphRAGNL["GraphRAG (Semantic Graph)"]
        MCPNL["MCP (Tool Orchestration)"]
        ReActNL["ReAct (Agent Loop)"]
        RLHFNL["RLHF (Feedback)"]
        ConflictActionNL["ConflictAction (SymGraph)"]
        PushScopeNL["PushScope (SymGraph)"]
        MergePolicyNL["Merge Policy (SymGraph)"]
        BinaryRevisionNL["Binary Revision (SymGraph)"]
        FingerprintNL["Fingerprint (Binary ID)"]
        ExecuteOnMainThreadNL["execute_on_main_thread (IDA Safety)"]
        ViewLevelNL["ViewLevel (IDA Context)"]
        ContextMacrosNL["Context Macros (Query Input)"]
        ResponsesAPINL["Responses API (OpenAI)"]
        CodeAssistProxyNL["Code Assist Proxy (Gemini)"]
        PKCENL["PKCE (OAuth Security)"]
        DaemonWorkerNL["DaemonWorker (Background Task)"]
        ProviderTypeNL["ProviderType (LLM Abstraction)"]
        DocumentChatNL["Document Chat (Tool Output)"]
        ApprovalTierNL["Approval Tier (MCP Safety)"]
        TaintAnalysisNL["Taint Analysis (Security)"]
        CommunityDetectionNL["Community Detection (Graph Analysis)"]
        TranscriptNL["Transcript (Chat History)"]
    end

    subgraph "Code Entity Space"
        IDAssistCode["ida-plugin.json::plugin.name"]
        SymGraphModels["src/services/models/symgraph_models.py"]
        SymGraphTabView["src/views/symgraph_tab_view.py"]
        GraphRAGModels["src/services/graphrag/models.py"]
        GraphRAGQueryEngine["src/services/graphrag/query_engine.py"]
        StructureExtractor["src/services/graphrag/structure_extractor.py"]
        MCPDependency["ida-plugin.json::pythonDependencies.mcp"]
        QueryTabViewReAct["src/views/query_tab_view.py::agentic_checkbox"]
        QueryTabViewRLHF["src/views/query_tab_view.py::rlhf_feedback_requested"]
        ConflictActionEnum["src/services/models/symgraph_models.py::ConflictAction"]
        PushScopeEnum["src/services/models/symgraph_models.py::PushScope"]
        MergePolicyConsts["src/views/symgraph_tab_view.py::MERGE_POLICY_UPSERT"]
        BinaryRevisionClass["src/services/models/symgraph_models.py::BinaryRevision"]
        BinaryUploadResultSHA256["src/services/models/symgraph_models.py::BinaryUploadResult.sha256"]
        ExecuteOnMainThreadFunc["src/ida_compat.py::execute_on_main_thread"]
        ViewLevelImport["src/services/graphrag/structure_extractor.py::ViewLevel"]
        QueryTabViewInput["src/views/query_tab_view.py::QTextEdit"]
        OpenAICodexProvider["src/services/llm_providers/openai_oauth_provider.py"]
        GeminiOAuthProvider["src/services/llm_providers/gemini_oauth_provider.py"]
        OAuthCodexUtils["src/services/llm_providers/oauth_codex_utils.py"]
        DaemonWorkerClass["src/qt_compat.py::DaemonWorker"]
        ProviderTypeEnum["src/services/llm_providers/base_provider.py::ProviderType"]
        DocumentChatTool["src/services/internal_tools.py::DOCUMENT_CHAT_TOOL_NAME"]
        CodexInstructionsApproval["src/services/llm_providers/openai_oauth_provider.py::CODEX_INSTRUCTIONS"]
        TaintFlowsToEdge["src/services/graphrag/models.py::EdgeType.TAINT_FLOWS_TO"]
        CommunityNodeTypes["src/services/graphrag/models.py::NodeType.COMMUNITY"]
        TranscriptService["src/services/streaming/transcript_service.py"]
    end

    IDAssistNL --> IDAssistCode
    SymGraphNL --> SymGraphModels
    SymGraphNL --> SymGraphTabView
    GraphRAGNL --> GraphRAGModels
    GraphRAGNL --> GraphRAGQueryEngine
    GraphRAGNL --> StructureExtractor
    MCPNL --> MCPDependency
    ReActNL --> QueryTabViewReAct
    RLHFNL --> QueryTabViewRLHF
    ConflictActionNL --> ConflictActionEnum
    PushScopeNL --> PushScopeEnum
    MergePolicyNL --> MergePolicyConsts
    BinaryRevisionNL --> BinaryRevisionClass
    FingerprintNL --> BinaryUploadResultSHA256
    ExecuteOnMainThreadNL --> ExecuteOnMainThreadFunc
    ViewLevelNL --> ViewLevelImport
    ContextMacrosNL --> QueryTabViewInput
    ResponsesAPINL --> OpenAICodexProvider
    CodeAssistProxyNL --> GeminiOAuthProvider
    PKCENL --> OAuthCodexUtils
    DaemonWorkerNL --> DaemonWorkerClass
    ProviderTypeNL --> ProviderTypeEnum
    DocumentChatNL --> DocumentChatTool
    ApprovalTierNL --> CodexInstructionsApproval
    TaintAnalysisNL --> TaintFlowsToEdge
    CommunityDetectionNL --> CommunityNodeTypes
    TranscriptNL --> TranscriptService
```
**Diagram 1: Natural Language to Code Entity Mapping**
Sources: [ida-plugin.json:4-7](), [src/services/models/symgraph_models.py:13-19](), [src/services/models/symgraph_models.py:21-24](), [src/views/symgraph_tab_view.py:60-62](), [src/services/models/symgraph_models.py:139-155](), [src/services/models/symgraph_models.py:116-135](), [src/ida_compat.py](), [src/services/graphrag/structure_extractor.py:20-20](), [src/views/query_tab_view.py:1-901](), [src/services/llm_providers/openai_oauth_provider.py:5-23](), [src/services/llm_providers/gemini_oauth_provider.py:7-9](), [src/services/llm_providers/gemini_oauth_provider.py:52-52](), [src/services/llm_providers/openai_oauth_provider.py:19-19](), [src/services/llm_providers/base_provider.py:16-16](), [src/services/internal_tools.py:36-37](), [src/services/internal_tools.py:144-154](), [src/services/llm_providers/openai_oauth_provider.py:102-107](), [src/services/graphrag/models.py:125-125](), [src/services/graphrag/models.py:29-30](), [src/services/graphrag/models.py:34-35](), [src/services/graphrag/models.py:141-147]()

```mermaid
graph TD
    subgraph "IDAssist Core"
        IDA["IDA Pro (Main Thread)"]
        IDAssistPlugin["IDAssistPlugin (Entry Point)"]
        IDAssistForm["IDAssistForm (Dockable Panel)"]
        QueryTabView["QueryTabView (UI)"]
        QueryController["QueryController (Logic)"]
        SettingsService["SettingsService (Config DB)"]
        BinaryContextService["BinaryContextService (IDA Context)"]
        ServiceRegistry["ServiceRegistry"]
    end

    subgraph "LLM Provider Layer"
        BaseLLMProvider["BaseLLMProvider (Abstract)"]
        OpenAICodexProvider["OpenAICodexProvider (OpenAI Responses API)"]
        GeminiOAuthProvider["GeminiOAuthProvider (Gemini Code Assist)"]
        ProviderTypeEnum["ProviderType (Enum)"]
        OAuthWorker["OAuthWorker (Token Refresh)"]
    end

    subgraph "Tooling & Agents"
        InternalTools["Internal IDA Tools (decompile, rename, etc.)"]
        MCPClient["MCP Client (External Tools)"]
        ReActOrchestrator["ReAct Orchestrator (Agent Loop)"]
        ToolApprovalService["Tool Approval Service"]
        StreamingMarkdownBrowser["StreamingMarkdownBrowser (UI)"]
        TranscriptService["TranscriptService (Chat History)"]
    end

    subgraph "GraphRAG Semantic Graph"
        GraphStore["GraphStore (SQLite DB)"]
        StructureExtractor["StructureExtractor (IDA -> Graph)"]
        SemanticExtractor["SemanticExtractor (LLM -> Graph)"]
        GraphRAGQueryEngine["GraphRAGQueryEngine (Graph Query)"]
        TaintAnalyzer["TaintAnalyzer"]
        CommunityDetector["CommunityDetector"]
    end

    subgraph "SymGraph Collaboration"
        SymGraphService["SymGraphService (HTTP Client)"]
        SymGraphController["SymGraphController (Sync Workers)"]
        SymGraphTabView["SymGraphTabView (UI)"]
        ConflictActionEnum["ConflictAction (Enum)"]
        PushScopeEnum["PushScope (Enum)"]
        BinaryRevisionClass["BinaryRevision (Model)"]
    end

    IDA -- "Hooks, UI Integration" --> IDAssistPlugin
    IDAssistPlugin -- "Creates" --> IDAssistForm
    IDAssistForm -- "Contains" --> QueryTabView
    QueryTabView -- "Signals" --> QueryController
    QueryController -- "Uses" --> ServiceRegistry
    ServiceRegistry -- "Provides" --> SettingsService
    ServiceRegistry -- "Provides" --> BinaryContextService

    QueryController -- "Uses" --> BaseLLMProvider
    BaseLLMProvider <|-- OpenAICodexProvider
    BaseLLMProvider <|-- GeminiOAuthProvider
    BaseLLMProvider -- "Uses" --> ProviderTypeEnum
    OpenAICodexProvider -- "Uses" --> OAuthWorker
    GeminiOAuthProvider -- "Uses" --> OAuthWorker

    QueryController -- "Invokes" --> ReActOrchestrator
    ReActOrchestrator -- "Calls" --> InternalTools
    ReActOrchestrator -- "Calls" --> MCPClient
    ReActOrchestrator -- "Checks" --> ToolApprovalService
    QueryTabView -- "Displays" --> StreamingMarkdownBrowser
    StreamingMarkdownBrowser -- "Gets data from" --> TranscriptService

    QueryController -- "Queries" --> GraphRAGQueryEngine
    GraphRAGQueryEngine -- "Accesses" --> GraphStore
    StructureExtractor -- "Populates" --> GraphStore
    SemanticExtractor -- "Enriches" --> GraphStore
    StructureExtractor -- "Uses" --> TaintAnalyzer
    StructureExtractor -- "Uses" --> CommunityDetector

    SymGraphTabView -- "Signals" --> SymGraphController
    SymGraphController -- "Uses" --> SymGraphService
    SymGraphService -- "Handles" --> ConflictActionEnum
    SymGraphService -- "Handles" --> PushScopeEnum
    SymGraphService -- "Returns" --> BinaryRevisionClass
```
**Diagram 2: IDAssist System Overview**
Sources: [ida-plugin.json:4-7](), [src/views/symgraph_tab_view.py:1-1422](), [src/services/models/symgraph_models.py:1-656](), [src/services/graphrag/models.py:1-276](), [src/services/graphrag/query_engine.py:1-374](), [src/services/graphrag/structure_extractor.py:1-533](), [ida-plugin.json:29-29](), [src/views/query_tab_view.py:172-172](), [src/views/query_tab_view.py:89-89](), [src/services/models/symgraph_models.py:13-19](), [src/services/models/symgraph_models.py:21-24](), [src/views/symgraph_tab_view.py:60-62](), [src/services/models/symgraph_models.py:139-155](), [src/services/models/symgraph_models.py:116-135](), [src/ida_compat.py](), [src/services/graphrag/structure_extractor.py:20-20](), [src/views/query_tab_view.py:1-901](), [src/services/llm_providers/openai_oauth_provider.py:5-23](), [src/services/llm_providers/gemini_oauth_provider.py:7-9](), [src/services/llm_providers/gemini_oauth_provider.py:52-52](), [src/services/llm_providers/openai_oauth_provider.py:19-19](), [src/services/llm_providers/base_provider.py:16-16](), [src/services/internal_tools.py:36-37](), [src/services/internal_tools.py:144-154](), [src/services/llm_providers/openai_oauth_provider.py:102-107](), [src/services/graphrag/models.py:125-125](), [src/services/graphrag/models.py:29-30](), [src/services/graphrag/models.py:34-35](), [src/services/graphrag/models.py:141-147]()