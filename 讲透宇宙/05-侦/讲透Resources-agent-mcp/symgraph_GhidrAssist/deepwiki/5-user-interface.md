<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/GhidrAssist · page 5 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting-started.md](docs/getting-started.md)
- [docs/tabs/explain-tab.md](docs/tabs/explain-tab.md)
- [docs/tabs/query-tab.md](docs/tabs/query-tab.md)
- [docs/tabs/semantic-graph-tab.md](docs/tabs/semantic-graph-tab.md)
- [docs/workflows/explain-workflow.md](docs/workflows/explain-workflow.md)
- [docs/workflows/query-workflow.md](docs/workflows/query-workflow.md)
- [src/main/java/ghidrassist/core/MarkdownHelper.java](src/main/java/ghidrassist/core/MarkdownHelper.java)
- [src/main/java/ghidrassist/core/streaming/StreamingMarkdownRenderer.java](src/main/java/ghidrassist/core/streaming/StreamingMarkdownRenderer.java)
- [src/main/java/ghidrassist/ui/GhidrAssistUI.java](src/main/java/ghidrassist/ui/GhidrAssistUI.java)
- [src/main/java/ghidrassist/ui/tabs/ExplainTab.java](src/main/java/ghidrassist/ui/tabs/ExplainTab.java)
- [src/main/java/ghidrassist/ui/tabs/QueryTab.java](src/main/java/ghidrassist/ui/tabs/QueryTab.java)
- [src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java](src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java)
- [src/main/java/ghidrassist/ui/tabs/semanticgraph/SearchViewPanel.java](src/main/java/ghidrassist/ui/tabs/semanticgraph/SearchViewPanel.java)

</details>



The GhidrAssist user interface is a tab-based container integrated into the Ghidra `Docking` framework. It provides a unified workspace for interacting with LLMs, exploring the semantic knowledge graph, and managing background analysis tasks. The UI is designed to be theme-aware, supporting both Ghidra's light and dark modes through dynamic CSS generation.

## GhidrAssistUI Container

The `GhidrAssistUI` class [src/main/java/ghidrassist/ui/GhidrAssistUI.java:13-106]() serves as the primary container for the plugin's visual components. It inherits from `JPanel` and hosts a `JTabbedPane` that organizes the various functional modules of the extension.

### Tab Inventory
The UI is divided into several specialized tabs, each managed by a dedicated class:

| Tab Name | Implementation Class | Primary Purpose |
| :--- | :--- | :--- |
| **Explain** | `ExplainTab` | Function-level summaries and security assessments. |
| **Query** | `QueryTab` | Multi-turn chat, context macros, and agentic investigation. |
| **Actions** | `ActionsTab` | Applying LLM-suggested renames and structure changes. |
| **Semantic Graph** | `SemanticGraphTab` | Visualizing and searching the Knowledge Graph. |
| **SymGraph** | `SymGraphTab` | Collaboration and symbol synchronization. |
| **RAG** | `RAGManagementTab` | Managing document indexing and retrieval. |
| **Settings** | `SettingsTab` | LLM provider and plugin configuration. |

### UI Orchestration
The `TabController` [src/main/java/ghidrassist/core/TabController.java]() acts as the central mediator between the UI and the underlying services. When a user navigates in the Ghidra CodeBrowser, `GhidrAssistUI.updateLocation()` [src/main/java/ghidrassist/ui/GhidrAssistUI.java:90-97]() propagates the `ProgramLocation` to the relevant tabs and triggers analysis updates.

**UI Component Relationship**
```mermaid
graph TD
    subgraph "Ghidra Docking Framework"
        Provider["GhidrAssistProvider"]
    end

    subgraph "UI Container Space"
        UI["GhidrAssistUI (JPanel)"]
        TC["TabController"]
    end

    subgraph "Tab Space"
        ET["ExplainTab"]
        QT["QueryTab"]
        SGT["SemanticGraphTab"]
        AT["ActionsTab"]
        RT["RAGManagementTab"]
        ST["SettingsTab"]
    end

    Provider --> UI
    UI --> TC
    UI --> ET
    UI --> QT
    UI --> SGT
    UI --> AT
    UI --> RT
    UI --> ST
    
    TC -.->|Updates| ET
    TC -.->|Updates| QT
    TC -.->|Updates| SGT
```
Sources: [src/main/java/ghidrassist/ui/GhidrAssistUI.java:13-106](), [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:21-74](), [src/main/java/ghidrassist/ui/tabs/QueryTab.java:31-114]()

## Streaming Rendering Pipeline

To provide a responsive experience during long LLM generations, GhidrAssist employs a streaming rendering pipeline. This pipeline converts raw Markdown chunks from the LLM into formatted HTML within a `JEditorPane` or `JTextPane`.

### Rendering Components
*   **`StreamingMarkdownRenderer`**: Manages the state of "committed" (stable) and "pending" (in-progress) text [src/main/java/ghidrassist/core/streaming/StreamingMarkdownRenderer.java:13-169]().
*   **`MarkdownHelper`**: Handles the conversion of Markdown to HTML using the Flexmark library and applies theme-aware CSS [src/main/java/ghidrassist/core/MarkdownHelper.java:17-160]().
*   **`StreamingScrollManager`**: Ensures the UI automatically scrolls as new content arrives [src/main/java/ghidrassist/ui/tabs/QueryTab.java:90-91]().

### Theme-Aware CSS
GhidrAssist dynamically generates CSS by querying the `UIManager` for current theme colors (e.g., `Panel.background`, `Panel.foreground`). This ensures that code blocks, tables, and links remain readable regardless of whether the user is using a "FlatLaf Dark" or "Standard" Ghidra theme [src/main/java/ghidrassist/core/MarkdownHelper.java:30-79]().

**Markdown to Code Space Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Chunk["Markdown Chunk"]
        Block["Stable Block"]
    end

    subgraph "Code Entity Space"
        SMR["StreamingMarkdownRenderer"]
        MH["MarkdownHelper"]
        BBD["BlockBoundaryDetector"]
        JEP["JEditorPane / JTextPane"]
    end

    Chunk -->|append| SMR
    SMR -->|find boundary| BBD
    BBD -->|stable index| SMR
    SMR -->|fragment| MH
    MH -->|HTML + CSS| JEP
```
Sources: [src/main/java/ghidrassist/core/streaming/StreamingMarkdownRenderer.java:57-87](), [src/main/java/ghidrassist/core/MarkdownHelper.java:30-79]()

## Tab Details

### Explain & Query Tabs
These tabs provide the primary interface for LLM interaction. The **Explain Tab** focuses on automated function documentation and security risk profiling [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:119-168](), while the **Query Tab** supports interactive multi-turn conversations and the ReAct agentic mode [src/main/java/ghidrassist/ui/tabs/QueryTab.java:116-168]().
*   For details, see [Explain Tab & Query Tab](#5.1).

### Semantic Graph Tab
Provides a multi-view interface for the Graph-RAG system. It includes a `ListViewPanel` for tabular data, a `GraphViewPanel` for interactive 2D visualization of function relationships, and a `SearchViewPanel` for semantic search [src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java:108-114]().
*   For details, see [Semantic Graph Tab](#5.2).

### Actions & RAG Management Tabs
The **Actions Tab** allows users to review and apply LLM-suggested modifications to the Ghidra database, such as renaming variables or creating structures. The **RAG Management Tab** provides tools for indexing external documentation into the Lucene-based retrieval system.
*   For details, see [Actions Tab & RAG Management Tab](#5.3).

### Settings & MCP Servers Tabs
The **Settings Tab** centralizes provider configuration (API keys, models, URLs) and plugin-wide analysis options [src/main/java/ghidrassist/ui/tabs/SettingsTab.java](). The **MCP Servers Tab** manages connections to Model Context Protocol servers for extending LLM capabilities.
*   For details, see [Settings Tab & MCP Servers Tab](#5.4).

Sources: [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:1-170](), [src/main/java/ghidrassist/ui/tabs/QueryTab.java:1-170](), [src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java:1-165](), [docs/getting-started.md:41-45]()

---

