<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/BinAssist · page 1 BinAssist Overview · fetched 2026-11-16 -->

# BinAssist Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [__init__.py](__init__.py)
- [docs/screenshots/main-interface.png](docs/screenshots/main-interface.png)
- [plugin.json](plugin.json)
- [res/icon.svg](res/icon.svg)
- [res/robot.svg](res/robot.svg)
- [res/screenshot1.png](res/screenshot1.png)
- [res/screenshots.gif](res/screenshots.gif)
- [src/controllers/__init__.py](src/controllers/__init__.py)
- [src/views/binassist_sidebar.py](src/views/binassist_sidebar.py)

</details>



BinAssist is a comprehensive LLM-powered plugin for **Binary Ninja** designed to enhance binary analysis and reverse engineering workflows through intelligent automation [README.md:1-10](). It integrates local and remote Large Language Models (LLMs) directly into the Binary Ninja UI, providing context-aware assistance ranging from simple code explanation to autonomous agentic investigation [README.md:16-30]().

The plugin is built on a Model-View-Controller (MVC) architecture, ensuring that heavy LLM processing remains non-blocking and thread-safe within the Binary Ninja environment [src/views/binassist_sidebar.py:17-23](), [README.md:92-93]().

### Core Capabilities

*   **Intelligent Code Explanation**: Automated analysis of functions and instructions across all Intermediate Language (IL) levels (LLIL, MLIL, HLIL) [README.md:18-22]().
*   **Autonomous ReAct Agent**: A multi-step reasoning framework that uses tools via the Model Context Protocol (MCP) to solve complex reverse engineering tasks [README.md:26-30]().
*   **Semantic Graph Analysis (GraphRAG)**: Builds a searchable, LLM-enriched knowledge graph of the binary, including call relationships, security flags, and community detection [README.md:51-68]().
*   **Automated Actions**: LLM-driven suggestions for renaming functions/variables, retyping, and structure creation with confidence scoring [README.md:39-49]().
*   **Collaborative Workflows**: Synchronization of analysis insights across teams via the SymGraph service [README.md:97-98]().

---

### System Architecture

BinAssist utilizes a centralized sidebar widget to orchestrate specialized controllers and views. This structure allows each functional area (tab) to maintain its own state while sharing the global Binary Ninja context.

#### Component Interaction Diagram
This diagram shows how the `BinAssistSidebarWidget` bootstraps the system and propagates context from Binary Ninja to the individual controllers.

```mermaid
graph TD
    subgraph "Binary Ninja UI Space"
        BN_VIEW["BinaryView (self.data)"]
        BN_FRAME["ViewFrame (self.frame)"]
        BN_OFFSET["Offset (notifyOffsetChanged)"]
    end

    subgraph "BinAssist Core [src/views/binassist_sidebar.py]"
        SIDEBAR["BinAssistSidebarWidget"]
        TABS["QTabWidget"]
    end

    subgraph "Controllers [src/controllers/]"
        EC["ExplainController"]
        QC["QueryController"]
        AC["ActionsController"]
        SGC["SemanticGraphController"]
        SYM["SymGraphController"]
    end

    SIDEBAR -- "bootstraps" --> EC
    SIDEBAR -- "bootstraps" --> QC
    SIDEBAR -- "bootstraps" --> AC
    
    BN_VIEW -- "propagated to" --> EC
    BN_FRAME -- "propagated to" --> EC
    BN_OFFSET -- "updates" --> EC
    
    BN_VIEW -- "propagated to" --> QC
    BN_FRAME -- "propagated to" --> QC
    
    EC -- "manages" --> ET["ExplainTabView"]
    QC -- "manages" --> QT["QueryTabView"]
    AC -- "manages" --> AT["ActionsTabView"]

    style SIDEBAR stroke-width:4px
```
**Sources:** [src/views/binassist_sidebar.py:26-53](), [src/views/binassist_sidebar.py:131-150](), [src/views/binassist_sidebar.py:151-171]()

---

### Functional Tabs Overview

BinAssist organizes its capabilities into seven primary tabs within the Binary Ninja sidebar [src/views/binassist_sidebar.py:44-51]().

| Tab | Purpose | Key Code Entity |
| :--- | :--- | :--- |
| **Explain** | Function/Instruction level analysis and IL translation. | `ExplainController` |
| **Query** | Interactive chat and autonomous ReAct agent investigation. | `QueryController` |
| **Actions** | LLM-suggested database modifications (Renaming, Retyping). | `ActionsController` |
| **Semantic Graph** | GraphRAG, Taint Analysis, and Community Detection. | `SemanticGraphController` |
| **SymGraph** | Remote collaboration and symbol/graph synchronization. | `SymGraphController` |
| **RAG** | Ingestion and searching of external documentation. | `RAGController` |
| **Settings** | Configuration of LLM providers and MCP servers. | `SettingsController` |

#### Data Flow: Natural Language to Binary Ninja
This diagram illustrates how a user query in the "Query" tab transitions through the controller into the agentic loop that eventually interacts with the Binary Ninja API.

```mermaid
sequenceDiagram
    participant User
    participant QT as QueryTabView
    participant QC as QueryController
    participant RA as ReActOrchestrator
    participant MCP as MCPClientService
    participant BN as Binary Ninja API

    User->>QT: Inputs Query (e.g. "Find buffer overflows")
    QT->>QC: submit_query()
    QC->>RA: analyze(context)
    Note over RA: Investigation Loop (Planning -> Action)
    RA->>MCP: call_tool("search_functions")
    MCP->>BN: get_functions_by_name()
    BN-->>MCP: [Function List]
    MCP-->>RA: Tool Result
    RA->>QC: stream_response()
    QC->>QT: update_ui()
    QT-->>User: Displays Findings
```
**Sources:** [README.md:26-30](), [src/views/binassist_sidebar.py:67-76](), [src/controllers/query_controller.py]() (implied by [src/views/binassist_sidebar.py:71]())

---

### Implementation Details & Architecture

For in-depth technical documentation on specific subsystems, refer to the following child pages:

*   **[Getting Started & Installation](#1.1)**: Detailed steps for setting up Python dependencies and configuring LLM providers like Ollama, OpenAI, or Anthropic [plugin.json:25-37](), [README.md:109-126]().
*   **[Plugin Architecture & MVC Structure](#1.2)**: A deep dive into the threading model, signal/slot communication between UI and controllers, and how `BinAssistSidebarWidget` manages the plugin lifecycle [src/views/binassist_sidebar.py:26-171]().

**Sources:** [plugin.json:1-41](), [README.md:1-107](), [src/views/binassist_sidebar.py:1-171](), [__init__.py:1-22]()

---

