<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/IDAssist · page 1 Overview · fetched 2026-11-16 -->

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

