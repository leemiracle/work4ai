<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/BinAssist · page 2 User Interface Tabs · fetched 2026-11-16 -->

# User Interface Tabs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [docs/tabs/actions-tab.md](docs/tabs/actions-tab.md)
- [docs/tabs/explain-tab.md](docs/tabs/explain-tab.md)
- [docs/tabs/query-tab.md](docs/tabs/query-tab.md)
- [docs/tabs/rag-tab.md](docs/tabs/rag-tab.md)
- [docs/tabs/settings-tab.md](docs/tabs/settings-tab.md)
- [docs/tabs/symgraph-tab.md](docs/tabs/symgraph-tab.md)
- [res/icon.svg](res/icon.svg)
- [src/views/binassist_sidebar.py](src/views/binassist_sidebar.py)

</details>



The BinAssist interface is integrated directly into the Binary Ninja sidebar as a unified widget. This widget serves as the primary interaction point for all LLM-powered reverse engineering workflows. The interface is divided into seven specialized tabs, each managed by a dedicated controller and view class.

## Overview of Sidebar Architecture

The `BinAssistSidebarWidget` [src/views/binassist_sidebar.py:26-26]() acts as the container for the `QTabWidget` [src/views/binassist_sidebar.py:42-42]() that hosts the seven tabs. It is responsible for initializing the Model-View-Controller (MVC) relationship for each tab, ensuring that controllers receive the necessary `BinaryView` and `ViewFrame` context from Binary Ninja [src/views/binassist_sidebar.py:151-171]().

### UI Component Relationships

The following diagram illustrates how the `BinAssistSidebarWidget` orchestrates the different controllers and views.

**Sidebar MVC Layout**
```mermaid
graph TD
    subgraph "Sidebar Container (BinAssistSidebarWidget)"
        B["BinAssistSidebarWidget"]
    end

    subgraph "Controllers (Logic)"
        EC["ExplainController"]
        QC["QueryController"]
        AC["ActionsController"]
        SGC["SemanticGraphController"]
        SYC["SymGraphController"]
        RC["RAGController"]
        STC["SettingsController"]
    end

    subgraph "Views (UI)"
        EV["ExplainTabView"]
        QV["QueryTabView"]
        AV["ActionsTabView"]
        SGV["SemanticGraphTabView"]
        SYV["SymGraphTabView"]
        RV["RagTabView"]
        STV["SettingsTabView"]
    end

    B --> EC & QC & AC & SGC & SYC & RC & STC
    EC --- EV
    QC --- QV
    AC --- AV
    SGC --- SGV
    SYC --- SYV
    RC --- RV
    STC --- STV
```
Sources: [src/views/binassist_sidebar.py:10-23](), [src/views/binassist_sidebar.py:56-130]()

---

## Tab Descriptions

### 1. Explain Tab
The **Explain** tab provides structured documentation for functions and individual instructions. It supports analysis at multiple IL levels (LLIL, MLIL, HLIL) and includes a dedicated security analysis panel for identifying risks like vulnerable API usage or network activity.
*   **Key Components**: `ExplainController`, `ExplainTabView`.
*   **For details, see [Explain Tab](#2.1)**.

### 2. Query Tab & ReAct Agent
The **Query** tab is an interactive chat interface. It supports **Context Macros** (e.g., `#func`, `#addr`) to inject binary data into prompts. It also hosts the **ReAct Agent**, an autonomous loop that uses MCP tools to investigate the binary, create plans, and synthesize findings.
*   **Key Components**: `QueryController`, `QueryTabView`, `ReActOrchestrator`.
*   **For details, see [Query Tab & ReAct Agent](#2.2)**.

### 3. Actions Tab
The **Actions** tab focuses on modifying the Binary Ninja database. It generates LLM-powered suggestions for renaming functions/variables, retyping, and creating structs. Each suggestion includes a confidence score (0.0 to 1.0) and can be applied in batch.
*   **Key Components**: `ActionsController`, `ActionsTabView`, `ActionsService`.
*   **For details, see [Actions Tab](#2.3)**.

### 4. Semantic Graph Tab
The **Semantic Graph** tab visualizes the binary as a knowledge graph. It extracts function relationships, summarizes their semantics, and identifies "communities" of related code. It also provides the interface for **GraphRAG**, allowing the LLM to query the graph for context.
*   **Key Components**: `SemanticGraphController`, `SemanticGraphTabView`, `GraphStore`.
*   **For details, see [Semantic Graph Tab](#2.4)**.

### 5. SymGraph Tab
The **SymGraph** tab is the collaboration hub. It allows users to push their analysis (symbols, graphs, documents) to a remote server or pull revisions from other researchers based on the binary's SHA256 hash. It includes a conflict resolution interface for merging remote changes.
*   **Key Components**: `SymGraphController`, `SymGraphTabView`, `SymGraphService`.
*   **For details, see [SymGraph Tab](#2.5)**.

### 6. RAG Tab
The **RAG** (Retrieval-Augmented Generation) tab manages external knowledge. Users can ingest PDFs, Markdown, or text files (like API manuals) into a local vector database. This indexed context is then automatically retrieved to ground LLM responses in the Explain and Query tabs.
*   **Key Components**: `RAGController`, `RagTabView`, `Whoosh` (for indexing).
*   **For details, see [RAG Tab & Document Management](#2.6)**.

### 7. Settings Tab
The **Settings** tab is the configuration engine. It manages LLM providers (OpenAI, Anthropic, Ollama, etc.), MCP server connections (Stdio, SSE), system prompts, and reasoning effort levels (None, Low, Medium, High).
*   **Key Components**: `SettingsController`, `SettingsTabView`, `SettingsService`.
*   **For details, see [Settings Tab](#2.7)**.

---

## Data Flow & Context Synchronization

The sidebar ensures that as you navigate in Binary Ninja, the tabs remain synchronized with your current location. When the cursor moves, the sidebar triggers `notifyOffsetChanged` [src/views/binassist_sidebar.py:131-150](), which propagates the new address to the active controllers.

**Binary Context Propagation**
```mermaid
graph LR
    subgraph "Binary Ninja Space"
        BN_Offset["Current Offset (Address)"]
        BN_View["BinaryView (Data)"]
    end

    subgraph "BinAssist Sidebar"
        SW["BinAssistSidebarWidget"]
        CS["ContextService"]
    end

    subgraph "Tab Controllers"
        EC["ExplainController"]
        QC["QueryController"]
        AC["ActionsController"]
    end

    BN_Offset -->|notifyOffsetChanged| SW
    BN_View -->|notifyViewChanged| SW
    
    SW -->|set_current_offset| EC
    SW -->|set_current_offset| QC
    SW -->|set_current_offset| AC
    
    EC & QC & AC --> CS
```
Sources: [src/views/binassist_sidebar.py:131-171](), [docs/tabs/query-tab.md:53-62]()

---

