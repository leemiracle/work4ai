<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/IDAssist · page 3 UI Tabs and Controllers · fetched 2026-11-16 -->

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

