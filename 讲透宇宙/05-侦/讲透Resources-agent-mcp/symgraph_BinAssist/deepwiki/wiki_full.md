# Page: BinAssist Overview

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

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [__init__.py](__init__.py)
- [docs/binassist-on-windows.md](docs/binassist-on-windows.md)
- [docs/getting-started.md](docs/getting-started.md)
- [requirements.txt](requirements.txt)
- [src/services/mcp_client.py](src/services/mcp_client.py)
- [src/services/mcp_client_service.py](src/services/mcp_client_service.py)
- [src/services/models/mcp_models.py](src/services/models/mcp_models.py)

</details>



This page provides a comprehensive technical guide for installing BinAssist, configuring its environment, and establishing the initial connection to Large Language Model (LLM) providers. It covers standard installations and specific workarounds required for Windows environments.

## Prerequisites

Before installation, ensure the following environment requirements are met:
*   **Binary Ninja**: Version 5000 or higher [docs/getting-started.md:9-9]().
*   **Python**: 3.8+ (typically the version bundled with Binary Ninja) [docs/getting-started.md:10-10]().
*   **Connectivity**: Internet access for cloud API providers (OpenAI, Anthropic) or local network access for local providers (Ollama, LM Studio) [docs/getting-started.md:11-11]().

## Installation Procedure

### 1. Plugin Deployment
BinAssist can be installed via the Binary Ninja Plugin Manager or by manually cloning the repository into the user plugins directory [docs/getting-started.md:23-38]().

| Platform | Manual Installation Path |
| :--- | :--- |
| **Linux** | `~/.binaryninja/plugins/` |
| **macOS** | `~/Library/Application Support/Binary Ninja/plugins/` |
| **Windows** | `%APPDATA%\Binary Ninja\plugins\` |

### 2. Dependency Management
BinAssist relies on several external libraries for LLM communication, search, and the Model Context Protocol (MCP).

```bash
pip install -r requirements.txt
```

Key dependencies include:
*   `openai` & `anthropic`: Official SDKs for cloud LLM providers [requirements.txt:1-2]().
*   `mcp`: Implementation of the Model Context Protocol [requirements.txt:7-7]().
*   `whoosh`: Engine for Full-Text Search (FTS) in RAG workflows [requirements.txt:9-9]().
*   `pywin32`: Required specifically for Windows to support MCP `stdio` transports [requirements.txt:8-8]().

### 3. Windows-Specific Configuration
Windows installations require manual intervention because Binary Ninja's bundled Python environment does not process `.pth` files automatically [docs/binassist-on-windows.md:14-15]().

**Path Fix Implementation:**
The plugin includes a manual path injection in `__init__.py` to ensure `pywin32` libraries are discoverable:
[__init__.py:7-16]()

**DLL Deployment:**
To support MCP `stdio` transports, `pywin32` DLLs must be copied to the Binary Ninja root directory:
```cmd
copy "%APPDATA%\Binary Ninja\python310\site-packages\pywin32_system32\*.dll" "C:\Program Files\Vector35\BinaryNinja\"
```
Sources: [docs/binassist-on-windows.md:45-55](), [__init__.py:3-16]()

---

## LLM Provider Configuration

BinAssist utilizes a provider abstraction layer to interact with various backends. Configuration is managed via the **Settings** tab.

### Configuration Data Flow
The following diagram illustrates how configuration moves from the UI to the persistent storage and finally to the LLM factory.

**Configuration Persistence and Provider Initialization**
```mermaid
graph TD
    subgraph "Natural Language Space (User Interface)"
        UI["Settings Tab UI"]
    end

    subgraph "Code Entity Space"
        SS["SettingsService"]
        SDB[("settings.db")]
        LPF["LLMProviderFactory"]
        BLLP["BaseLLMProvider"]
    end

    UI -- "Save Provider Config" --> SS
    SS -- "set_json('llm_providers', ...)" --> SDB
    LPF -- "get_provider()" --> SS
    LPF -- "Instantiates" --> BLLP
```
Sources: [src/services/mcp_client_service.py:86-86](), [docs/getting-started.md:193-199]()

### Supported Provider Types
1.  **Ollama (Local)**: Requires a running Ollama server at `http://localhost:11434` [docs/getting-started.md:113-113]().
2.  **OpenAI Platform**: Requires an API key and model name (e.g., `gpt-4o`) [docs/getting-started.md:131-142]().
3.  **Anthropic Platform**: Requires an API key for Claude models [docs/getting-started.md:158-167]().
4.  **OAuth Providers**: Supports `OpenAI OAuth` and `Anthropic OAuth` for users with Pro/Plus subscriptions [docs/getting-started.md:169-191]().

---

## MCP Integration Setup

The Model Context Protocol (MCP) allows BinAssist to extend LLM capabilities with external tools.

### MCP Client Architecture
The `MCPClientService` acts as a singleton manager for multiple `MCPConnection` instances.

**MCP Connection Lifecycle**
```mermaid
graph TD
    subgraph "Natural Language Space (Server Types)"
        STDIO["Local Process (stdio)"]
        SSE["Remote Server (sse)"]
        HTTP["Remote Server (streamablehttp)"]
    end

    subgraph "Code Entity Space"
        MCS["MCPClientService"]
        MC["MCPConnection"]
        M_MODELS["MCPServerConfig"]
        SDK["mcp.client.session.ClientSession"]
    end

    MCS -- "load_configuration()" --> M_MODELS
    MCS -- "manages" --> MC
    MC -- "connect()" --> SDK
    STDIO -.-> MC
    SSE -.-> MC
    HTTP -.-> MC
```
Sources: [src/services/mcp_client_service.py:59-103](), [src/services/mcp_client.py:74-110](), [src/services/models/mcp_models.py:21-26]()

### Configuring an MCP Server
1.  Navigate to **Settings > MCP Providers**.
2.  Add a server specifying the **Transport Type**:
    *   `stdio`: Requires `command` and `args` (e.g., `npx`, `-y`, `@modelcontextprotocol/server-everything`) [src/services/models/mcp_models.py:40-44]().
    *   `sse` / `streamablehttp`: Requires a `url` [src/services/models/mcp_models.py:36-39]().
3.  Test the connection to discover available tools [src/services/mcp_client_service.py:194-201]().

---

## Running Your First Analysis

Once configured, follow these steps to perform an initial analysis:

1.  **Open a Binary**: Load any executable into Binary Ninja and allow the native analysis to finish [docs/getting-started.md:205-208]().
2.  **Select a Function**: Click on a function in the Linear View or Graph View [docs/getting-started.md:210-213]().
3.  **Explain Function**:
    *   Open the BinAssist sidebar widget (Robot Icon) [docs/getting-started.md:65-68]().
    *   In the **Explain** tab, click **Explain Function** [docs/getting-started.md:218-219]().
    *   The `ExplainController` will fetch the function IL, query the active LLM provider, and stream the results [docs/getting-started.md:220-222]().

Sources: [docs/getting-started.md:201-226](), [__init__.py:18-22]()

---

# Page: Plugin Architecture & MVC Structure

# Plugin Architecture & MVC Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin.json](plugin.json)
- [res/icon.svg](res/icon.svg)
- [src/services/__init__.py](src/services/__init__.py)
- [src/services/llm_providers/anthropic_platform_api_provider.py](src/services/llm_providers/anthropic_platform_api_provider.py)
- [src/services/service_registry.py](src/services/service_registry.py)
- [src/views/binassist_sidebar.py](src/views/binassist_sidebar.py)

</details>



BinAssist follows a strict **Model-View-Controller (MVC)** architectural pattern to separate UI management, business logic, and data persistence. This separation ensures that the Binary Ninja UI remains responsive during long-running LLM operations and that context (such as the current function or instruction offset) is synchronized across all functional tabs.

## MVC Design Overview

The architecture is divided into three primary layers:

1.  **View Layer (`src/views/`)**: Manages the Qt-based UI components. The central entry point is the `BinAssistSidebarWidget`, which hosts a `QTabWidget` containing the seven functional tabs [src/views/binassist_sidebar.py:42-51]().
2.  **Controller Layer (`src/controllers/`)**: Acts as the intermediary. Controllers listen for UI signals (e.g., a button click in the "Explain" tab), trigger background work, and update the View when results are ready [src/views/binassist_sidebar.py:60-127]().
3.  **Model/Service Layer (`src/services/`)**: Contains the core business logic, LLM provider abstractions, and database interactions. Services are managed by a central `ServiceRegistry` [src/services/service_registry.py:30-36]().

### System Component Relationships

This diagram bridges the natural language concepts to the specific code entities that implement the MVC pattern.

**Diagram: BinAssist MVC Entity Mapping**
```mermaid
graph TD
    subgraph "View Space (UI)"
        SW["BinAssistSidebarWidget"]
        ETV["ExplainTabView"]
        QTV["QueryTabView"]
        ATV["ActionsTabView"]
    end

    subgraph "Controller Space (Logic)"
        EC["ExplainController"]
        QC["QueryController"]
        AC["ActionsController"]
    end

    subgraph "Model Space (Data & Services)"
        SR["ServiceRegistry"]
        SS["SettingsService"]
        LS["LLMService"]
        ADB["AnalysisDBService"]
    end

    SW -- "Bootstraps" --> EC
    SW -- "Bootstraps" --> QC
    SW -- "Bootstraps" --> AC

    EC -- "Updates" --> ETV
    QC -- "Updates" --> QTV
    AC -- "Updates" --> ATV

    EC -- "Requests Data" --> SR
    QC -- "Requests Data" --> SR
    SR -- "Provides" --> LS
    SR -- "Provides" --> SS
```
**Sources:** [src/views/binassist_sidebar.py:26-129](), [src/services/service_registry.py:38-71](), [src/services/__init__.py:1-15]()

---

## Sidebar Bootstrapping & Controller Lifecycle

The `BinAssistSidebarWidget` is the lifecycle manager for the plugin's UI. When a user opens the BinAssist sidebar in Binary Ninja, the widget performs the following:

1.  **Tab Initialization**: It creates instances of each `TabView` (e.g., `ExplainTabView`, `QueryTabView`) [src/views/binassist_sidebar.py:56-129]().
2.  **Controller Instantiation**: For each tab, it instantiates a corresponding Controller, passing in the View, the `BinaryView` (`data`), and the `ViewFrame` (`frame`) [src/views/binassist_sidebar.py:60-82]().
3.  **Signal Mapping**: It connects Qt signals from the Views (like `analyse_function_requested`) to methods in the Controllers [src/views/binassist_sidebar.py:85-87]().

### Context Propagation

Binary Ninja context—specifically the current memory address (`offset`) and the active `BinaryView`—must be consistent across all tabs. The sidebar widget acts as the central dispatcher for these updates:

*   **`notifyOffsetChanged(offset)`**: When the user clicks a different address in the disassembly, this method propagates the new hex string to the Views for display and the raw integer to the Controllers for analysis context [src/views/binassist_sidebar.py:131-150]().
*   **`notifyViewChanged(view_frame)`**: If the user switches tabs in Binary Ninja (e.g., moving from `binary_a` to `binary_b`), this method updates the internal references to `self.data` and `self.frame` across all controllers [src/views/binassist_sidebar.py:151-171]().

**Sources:** [src/views/binassist_sidebar.py:131-171]()

---

## Threading Model & UI Responsiveness

To prevent Binary Ninja from freezing during LLM API calls—which can take several seconds—BinAssist uses a non-blocking threading model.

1.  **Main UI Thread**: Handles all Qt event processing and rendering. No network I/O or heavy computation is performed here.
2.  **Worker Threads**: Controllers spawn background threads (typically `QThread` or `asyncio` loops) to handle LLM requests. For example, the `SymGraphController` uses specific workers like `QueryWorker` and `PushWorker` [src/views/binassist_sidebar.py:108-114]().
3.  **Async/Sync Bridge**: The `LLMService` and various providers use `asyncio` for efficient network I/O [src/services/llm_providers/anthropic_platform_api_provider.py:109-115](). These are bridged to the synchronous Binary Ninja environment using `asyncio.to_thread` or dedicated event loops [src/services/llm_providers/anthropic_platform_api_provider.py:166]().

### Data Flow for an LLM Request

**Diagram: Threaded Data Flow**
```mermaid
sequenceDiagram
    participant UI as ExplainTabView (UI Thread)
    participant C as ExplainController (UI Thread)
    participant LS as LLMService (Worker Thread)
    participant P as AnthropicProvider (Async/Network)

    UI->>C: signal: analyse_function_requested
    C->>C: Capture current context (offset, HLIL)
    C->>LS: chat_completion(request)
    activate LS
    Note over LS: Runs in background
    LS->>P: _chat_completion_impl()
    activate P
    P-->>LS: ChatResponse
    deactivate P
    LS-->>C: callback / signal with result
    deactivate LS
    C->>UI: update_display(markdown_text)
```
**Sources:** [src/views/binassist_sidebar.py:60-65](), [src/services/llm_providers/anthropic_platform_api_provider.py:109-166](), [src/services/llm_service.py:1-20]()

---

## Service Registry & Dependency Injection

BinAssist uses a `ServiceRegistry` to manage the lifecycle of singleton services. This ensures that components like `SettingsService` (which manages `settings.db`) and `LLMService` are initialized in the correct order [src/services/service_registry.py:30-36]().

| Service | Responsibility | Dependencies |
| :--- | :--- | :--- |
| `SettingsService` | Persistent storage of API keys, provider URLs, and plugin settings [src/services/service_registry.py:54-55](). | None |
| `LLMService` | Orchestrates LLM provider selection and request routing [src/services/service_registry.py:58-59](). | `SettingsService` |
| `SymGraphService` | Handles communication with the remote SymGraph collaboration server [src/services/__init__.py:32-36](). | `SettingsService` |

**Sources:** [src/services/service_registry.py:44-71](), [src/services/__init__.py:12-36]()

---

# Page: User Interface Tabs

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

# Page: Explain Tab

# Explain Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots/explain-tab-interface.png](docs/screenshots/explain-tab-interface.png)
- [docs/tabs/explain-tab.md](docs/tabs/explain-tab.md)
- [docs/workflows/explain-workflow.md](docs/workflows/explain-workflow.md)
- [src/controllers/explain_controller.py](src/controllers/explain_controller.py)
- [src/views/explain_tab_view.py](src/views/explain_tab_view.py)

</details>



The **Explain Tab** provides a persistent documentation interface for binary analysis. It enables users to generate, store, and refine LLM-powered explanations of functions and individual instructions while providing integrated security assessments.

## Purpose and Scope

The primary objective of the Explain Tab is to transform raw disassembly and Intermediate Language (IL) into a human-readable understanding of program behavior [docs/tabs/explain-tab.md:8-16](). Key capabilities include:
- **Multi-level IL Analysis**: Contextualizing code at LLIL, MLIL, and HLIL levels [docs/tabs/explain-tab.md:78-84]().
- **Persistent Documentation**: Storing explanations in a local SQLite database (`analysis.db`) indexed by binary hash and function address [src/controllers/explain_controller.py:154-162]().
- **Security Assessment**: Automated detection of risk levels, activity profiles (e.g., Network, File I/O), and security-relevant API usage [docs/tabs/explain-tab.md:44-55]().
- **Contextual Augmentation**: Enhancing LLM prompts using Retrieval-Augmented Generation (RAG) and Model Context Protocol (MCP) tool calling [src/controllers/explain_controller.py:92-131]().

## Architecture and Data Flow

The Explain Tab follows the Model-View-Controller (MVC) pattern. The `ExplainTabView` manages the UI state, while the `ExplainController` orchestrates the complex logic of gathering binary context, querying LLMs, and persisting results.

### Orchestration Diagram: Explain Request
The following diagram illustrates how the `ExplainController` bridges the "Natural Language Space" (prompts/explanations) with the "Code Entity Space" (Binary Ninja objects).

**Explain Workflow Orchestration**
```mermaid
sequenceDiagram
    participant V as ExplainTabView
    participant C as ExplainController
    participant BCS as BinaryContextService
    participant RAG as RAGService
    participant LLM as BaseLLMProvider
    participant DB as AnalysisDBService

    V->>C: explain_function_requested
    C->>BCS: get_function_at(current_offset)
    BCS-->>C: bn.Function (HLIL/MLIL/LLIL)
    
    rect "Context Enrichment"
        C->>RAG: search(code_content)
        RAG-->>C: SearchResults (Documentation)
    end

    C->>LLM: chat_completion(Prompt + IL + RAG)
    
    loop Streaming Response
        LLM-->>C: chunk (Markdown)
        C->>V: update_explanation(html)
    end

    C->>DB: save_explanation(hash, addr, content)
```
Sources: [src/controllers/explain_controller.py:137-146](), [src/controllers/explain_controller.py:390-440](), [src/services/binary_context_service.py:10-50](), [src/services/analysis_db_service.py:20-40]()

## Key Components

### 1. ExplainController
The `ExplainController` acts as the central hub. It utilizes the `BinaryContextService` to extract the current function's IL representations [src/controllers/explain_controller.py:44-48](). It manages the `StreamingMarkdownRenderer` and `ReasoningFilter` to handle responsive UI updates and strip `<thinking>` tags from models that support internal reasoning [src/controllers/explain_controller.py:81-88]().

### 2. ExplainTabView
The view is a complex `QWidget` that switches between a read-only `StreamingMarkdownBrowser` and a `QTextEdit` for "Edit Mode" [src/views/explain_tab_view.py:95-100](). It includes a `MarkdownCopyBrowser` subclass that ensures `Ctrl+C` copies the raw markdown source rather than rendered HTML [src/views/explain_tab_view.py:13-39]().

### 3. Security Analysis Panel
The security panel displays metadata extracted from the LLM's structured response or separate analysis passes. It tracks:
- **Risk Level**: (Low, Medium, High, Critical) [docs/tabs/explain-tab.md:50]().
- **Activity Profile**: Categories like "Cryptography" or "Network Communication" [docs/tabs/explain-tab.md:51]().
- **Security Flags**: Detection of dangerous patterns (e.g., `strcpy`, `system`) [docs/tabs/explain-tab.md:52]().

## LLM Orchestration and Caching

The controller implements a caching layer to avoid redundant LLM calls. When a user navigates to a function, the system checks the `AnalysisDBService` for an existing entry matching the binary's SHA256 and the function's start address [src/controllers/explain_controller.py:154-162]().

### Caching and Context Retrieval
```mermaid
graph TD
    subgraph "Code Entity Space"
        BV["bn.BinaryView"]
        FUNC["bn.Function"]
        ADDR["0x401234"]
    end

    subgraph "Data Persistence"
        ADB["AnalysisDBService"]
        CACHE[("analysis.db")]
    end

    subgraph "Natural Language Space"
        PROMPT["System/User Prompt"]
        EXPL["Markdown Explanation"]
    end

    BV -->|get_hash| ADDR
    ADDR -->|lookup| ADB
    ADB -->|query| CACHE
    CACHE -->|return if exists| EXPL
    EXPL -->|display| PROMPT
```
Sources: [src/controllers/explain_controller.py:148-163](), [src/services/analysis_db_service.py:100-120]()

## Advanced Features

### Edit Mode and RLHF
Users can toggle **Edit Mode** to manually correct LLM hallucinations or add domain-specific knowledge [docs/tabs/explain-tab.md:56-64](). Once saved, the manual edit replaces the LLM-generated content in the database. Additionally, the **RLHF (Reinforcement Learning from Human Feedback)** buttons (upvote/downvote) allow users to signal response quality, which is logged via the `RLHFService` for future model tuning [src/controllers/explain_controller.py:72-79]().

### RAG and MCP Integration
- **RAG**: When enabled, the controller calls `rag_service.search()` using the function's code as a query. It retrieves the top 3 most relevant documentation chunks to inject into the LLM prompt [src/controllers/explain_controller.py:92-131]().
- **MCP**: When enabled, the `MCPToolOrchestrator` allows the LLM to call tools (e.g., searching for cross-references or other functions) to build a more comprehensive explanation [src/controllers/explain_controller.py:50-53]().

### Implementation Details: IL Level Selection
The `BinaryContextService` provides the IL context. The LLM is typically provided with HLIL (High-Level IL) for general logic and MLIL (Medium-Level IL) for data flow details [docs/tabs/explain-tab.md:78-84]().

| Component | Responsibility |
| :--- | :--- |
| `BinaryContextService` | Extracts IL, function names, and addresses from `bn.BinaryView`. |
| `LLMProviderFactory` | Instantiates the configured provider (OpenAI, Anthropic, etc.). |
| `StreamingMarkdownRenderer` | Converts raw markdown chunks into HTML for the UI. |
| `AnalysisDBService` | Manages the SQLite schema for storing explanations. |

Sources: [src/controllers/explain_controller.py:40-55](), [src/views/explain_tab_view.py:60-82](), [src/services/streaming/streaming_renderer.py:10-20]()

---

# Page: Query Tab & ReAct Agent

# Query Tab & ReAct Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots/query-tab-interface.png](docs/screenshots/query-tab-interface.png)
- [docs/tabs/query-tab.md](docs/tabs/query-tab.md)
- [docs/workflows/query-workflow.md](docs/workflows/query-workflow.md)
- [src/controllers/query_controller.py](src/controllers/query_controller.py)
- [src/services/document_chat_tool.py](src/services/document_chat_tool.py)
- [src/services/streaming/streaming_renderer.py](src/services/streaming/streaming_renderer.py)
- [src/views/query_tab_view.py](src/views/query_tab_view.py)
- [src/views/streaming_markdown_browser.py](src/views/streaming_markdown_browser.py)

</details>



The **Query Tab** serves as the primary conversational interface within BinAssist, enabling users to interact with their binary through natural language. It bridges the gap between unstructured chat and structured binary analysis by integrating context macros, Model Context Protocol (MCP) tool calling, and an autonomous **ReAct (Reasoning + Acting)** agent workflow.

## 1. Interface & Architecture

The Query Tab is implemented via the `QueryTabView` class, which follows an MVC pattern orchestrated by the `QueryController`. It features a multi-pane layout managed by a `QSplitter` to handle chat history, streaming responses, and agent status panels.

### Component Overview
| Component | Class / Service | Responsibility |
|:---|:---|:---|
| **Chat Interface** | `QueryTabView` | Renders the message history, input box, and control checkboxes. [src/views/query_tab_view.py:62-102]() |
| **Streaming Engine** | `StreamingMarkdownBrowser` | Displays real-time LLM output with incremental HTML updates to prevent flicker. [src/views/streaming_markdown_browser.py:58-84]() |
| **Execution Controller** | `QueryController` | Manages the lifecycle of LLM requests, history persistence, and agent triggers. [src/controllers/query_controller.py:52-81]() |
| **Agent Orchestrator** | `ReActOrchestrator` | Handles multi-turn planning, tool execution, and self-reflection. [src/controllers/query_controller.py:33-35]() |

### Data Flow: Natural Language to Binary Space
The following diagram illustrates how a user query is enriched with binary context and routed through the agentic loop.

**Query Processing Pipeline**
```mermaid
graph TD
    User["User Input (e.g., 'Analyze #func')"] --> MacroProcessor["BinaryContextService (Macro Expansion)"]
    MacroProcessor --> Controller["QueryController"]
    
    subgraph "Execution Logic"
        Controller -->|Standard Chat| LLMThread["LLMQueryThread"]
        Controller -->|Agentic Mode| ReAct["ReActOrchestratorThread"]
    end
    
    LLMThread --> MCP["MCPToolOrchestrator"]
    ReAct --> MCP
    
    MCP --> BN["Binary Ninja API (Code Entity Space)"]
    BN --> Result["Context/Decompilation/XRefs"]
    Result --> LLMThread
    Result --> ReAct
    
    LLMThread --> UI["StreamingMarkdownBrowser"]
    ReAct --> UI
```
**Sources:** [src/controllers/query_controller.py:52-81](), [src/services/binary_context_service.py:9-15](), [src/views/query_tab_view.py:104-144]()

## 2. Context Macros

BinAssist uses a macro system to inject live binary data into LLM prompts. These are processed by the `BinaryContextService` before the message is sent to the provider.

| Macro | Description | Implementation Detail |
|:---|:---|:---|
| `#func` | Current function's IL/Decompiled code | Fetches `current_function` from `BinaryContextService`. |
| `#addr` | Data at current cursor | Retrieves hex/disassembly at `current_address`. |
| `#line` | Current instruction | Captures the specific line of IL or Assembly. |
| `#range(s, e)` | Arbitrary address range | Reads raw bytes or disassembly between offsets. |

**Sources:** [docs/tabs/query-tab.md:53-63](), [docs/workflows/query-workflow.md:29-39]()

## 3. ReAct Autonomous Agent

When "Agentic" mode is enabled, the `QueryController` spawns a `ReActOrchestratorThread` instead of a standard query thread. This agent follows the **Reasoning + Acting** loop to solve complex reverse engineering tasks.

### The ReAct Lifecycle
1.  **Planning**: The agent generates a `TodoList` of tasks (e.g., "Find XRefs to `malloc`", "Analyze caller of `sub_1234`").
2.  **Investigation Loop**: 
    *   **Action**: Selects a tool (e.g., `ga_get_functions`, `ga_get_xref_to`).
    *   **Observation**: Receives tool output from the `MCPToolOrchestrator`.
    *   **Reflection**: Updates the `FindingsCache` and adjusts the plan.
3.  **Synthesis**: Once the goal is met or the budget is exhausted, it produces a final report.

### Agent-UI Integration
The `QueryTabView` includes specialized panels to visualize the agent's internal state:
*   **Plan Panel**: Displays the `TodoList` with checkboxes (`[ ]`, `[x]`, `[->]`). [src/views/query_tab_view.py:119-120]()
*   **Approval Panel**: For high-risk tools, the agent pauses for user confirmation via the `ToolApprovalService`. [src/views/query_tab_view.py:120-121]()

**Agent Interaction Diagram**
```mermaid
sequenceDiagram
    participant UI as QueryTabView
    participant QC as QueryController
    participant RO as ReActOrchestratorThread
    participant MCP as MCPToolOrchestrator
    
    UI->>QC: submit_query_requested(text)
    QC->>RO: start()
    RO->>UI: update_plan(TodoList)
    loop Investigation
        RO->>RO: Reason (Internal Monologue)
        RO->>MCP: execute_tool(ToolCall)
        MCP-->>RO: ToolResult
        RO->>UI: update_findings(FindingsCache)
    end
    RO->>UI: response_complete(Synthesis)
```
**Sources:** [src/controllers/query_controller.py:33-35](), [docs/workflows/query-workflow.md:84-105]()

## 4. Streaming & Rendering

To maintain a responsive UI, BinAssist uses a custom streaming pipeline. LLM chunks are processed by a `ReasoningFilter` (to handle `<thought>` tags) and passed to the `StreamingMarkdownRenderer`.

### Key Classes
*   **`StreamingMarkdownBrowser`**: A `QTextBrowser` subclass that uses `QTextCursor.insertHtml()` for incremental updates, significantly reducing flicker compared to full `setHtml()` calls. [src/views/streaming_markdown_browser.py:58-84]()
*   **`BlockBoundaryDetector`**: Ensures that markdown blocks (like code fences or tables) are only rendered once they are "stable" (closed), preventing broken layout during streaming. [src/services/streaming/streaming_renderer.py:8-10]()
*   **`MarkdownCopyBrowser`**: Ensures that when a user copies text from the UI, they get the raw Markdown source instead of the rendered HTML. [src/views/query_tab_view.py:15-30]()

### Document Generation
The agent can use the `ga_add_document` tool to create standalone reports. This is handled by `document_chat_tool.py`, which registers a callback in the `QueryController` to create new chat entries in the `AnalysisDBService`. [src/services/document_chat_tool.py:11-27]()

**Sources:** [src/services/streaming/streaming_renderer.py:189-210](), [src/views/streaming_markdown_browser.py:121-150](), [src/services/document_chat_tool.py:43-60]()

## 5. Conversation History & Persistence

Conversations are persisted in `analysis.db` via the `AnalysisDBService`. 

*   **Schema**: Messages are stored with roles (`user`, `assistant`, `tool`), tool call IDs, and "native content" (for model-specific reasoning data). [src/controllers/query_controller.py:100-156]()
*   **Management**: The `history_table` in the UI allows users to switch between, rename, or delete past sessions. [src/views/query_tab_view.py:123]()
*   **Context Snapshots**: Each chat can store a `ContextSnapshot`, allowing the LLM to remember which function or address was active when the conversation started. [src/controllers/query_controller.py:29-31]()

**Sources:** [src/controllers/query_controller.py:9-12](), [src/views/query_tab_view.py:123-134]()

---

# Page: Actions Tab

# Actions Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots/actions-tab-interface.png](docs/screenshots/actions-tab-interface.png)
- [docs/tabs/actions-tab.md](docs/tabs/actions-tab.md)
- [src/controllers/actions_controller.py](src/controllers/actions_controller.py)
- [src/controllers/actions_llm_thread.py](src/controllers/actions_llm_thread.py)
- [src/services/actions_service.py](src/services/actions_service.py)
- [src/services/actions_tool_registry.py](src/services/actions_tool_registry.py)
- [src/services/actions_tools.py](src/services/actions_tools.py)
- [src/services/models/action_models.py](src/services/models/action_models.py)
- [src/views/actions_tab_view.py](src/views/actions_tab_view.py)

</details>



The **Actions Tab** provides an automated, LLM-powered workflow for refining binary analysis within Binary Ninja. It leverages structured LLM tool calling to generate precise suggestions for renaming functions and variables, retyping variables, and identifying data structures. Unlike the conversational nature of the Query Tab, the Actions Tab focuses on high-fidelity, actionable modifications to the Binary Ninja database (`BinaryView`).

## System Architecture

The Actions system follows the standard BinAssist MVC pattern. The `ActionsController` orchestrates the flow between the UI and the underlying logic, utilizing specialized background threads to maintain UI responsiveness during long-running LLM queries or database operations.

### Data Flow: Analysis to Application

The following diagram illustrates how a user request for analysis moves from the UI through the LLM and back into the Binary Ninja database as a series of applied changes.

**Actions Analysis and Application Pipeline**

```mermaid
graph TD
    subgraph "Code Entity Space (Binary Ninja)"
        BV["BinaryView"]
        Func["Current Function Context"]
    end

    subgraph "UI Space (ActionsTabView)"
        BtnAnalyse["Analyse Function Button"]
        Table["Proposed Actions Table"]
        BtnApply["Apply Actions Button"]
    end

    subgraph "Natural Language & Logic Space"
        AC["ActionsController"]
        ATRegistry["ActionsToolRegistry"]
        LLMThread["ActionsLLMThread"]
        ApplyThread["ActionsApplyThread"]
        AService["ActionsService"]
        LLM["LLM Provider (OpenAI/Anthropic/etc)"]
    end

    BtnAnalyse -->|analyse_function_requested| AC
    AC -->|get_current_context| Func
    AC -->|get_tool_definitions| ATRegistry
    AC -->|start| LLMThread
    LLMThread -->|Streaming Tool Calls| LLM
    LLM -->|rename_function / rename_variable| LLMThread
    LLMThread -->|tool_calls_detected| AC
    AC -->|execute_tool| ATRegistry
    ATRegistry -->|ActionProposal| Table
    
    BtnApply -->|apply_actions_requested| AC
    AC -->|start| ApplyThread
    ApplyThread -->|apply_action| AService
    AService -->|Rename/Retype API| BV
    AService -->|ActionResult| AC
    AC -->|update_status| Table
```

**Sources:** [src/controllers/actions_controller.py:143-168](), [src/services/actions_tool_registry.py:38-56](), [src/views/actions_tab_view.py:11-50]()

## Action Types and Tooling

The system defines four core action types via the `ActionType` enum [src/services/models/action_models.py:12-17](). Each action is implemented as a specialized tool class that provides an OpenAI-compatible JSON schema to the LLM.

| Action Type | Tool Class | Purpose |
| :--- | :--- | :--- |
| `RENAME_FUNCTION` | `RenameFunctionTool` | Suggests names based on behavior and API calls [src/services/actions_tools.py:51-83](). |
| `RENAME_VARIABLE` | `RenameVariableTool` | Proposes descriptive names for local variables/arguments [src/services/actions_tools.py:131-163](). |
| `RETYPE_VARIABLE` | `RetypeVariableTool` | Recommends C-types based on usage patterns (e.g., `int` to `char*`). |
| `AUTO_CREATE_STRUCT` | `CreateStructTool` | Identifies offset patterns to define new structures. |

### The ActionsToolRegistry

The `ActionsToolRegistry` acts as the bridge between the LLM's tool-calling capabilities and the internal `ActionProposal` models.

1.  **Definition Generation**: It aggregates tool definitions from the concrete tool classes to form the `tools` parameter in the LLM request [src/services/actions_tool_registry.py:58-70]().
2.  **Execution and Accumulation**: When the `ActionsLLMThread` detects a tool call, the controller invokes `execute_tool`. The registry runs the tool logic and stores the resulting `ActionProposal` objects in `active_suggestions` [src/services/actions_tool_registry.py:76-121]().

**Sources:** [src/services/actions_tool_registry.py:38-56](), [src/services/actions_tools.py:10-31]()

## Validation and Application Pipeline

Before any change is committed to the Binary Ninja database, it passes through the `ActionsService` validation layer.

### Validation Logic

The `ActionsService` implements safety checks to ensure LLM suggestions do not corrupt the database or introduce invalid identifiers:
*   **Function Names**: Validates against C identifier rules and length requirements [src/services/actions_service.py:145-163]().
*   **Variable Names**: Ensures names are alphanumeric and distinct from the current name [src/services/actions_service.py:165-183]().
*   **Types**: Validates that the suggested type string is parsable by Binary Ninja's type parser.

### Background Execution

Applying changes is performed in the `ActionsApplyThread` to prevent UI freezes [src/controllers/actions_controller.py:37-48]().

**Application Logic Flow**

```mermaid
sequenceDiagram
    participant UI as ActionsTabView
    participant AC as ActionsController
    participant AT as ActionsApplyThread
    participant AS as ActionsService
    participant BN as Binary Ninja API

    UI->>AC: on_apply_actions_clicked(selected_data)
    AC->>AT: start(selected_actions)
    loop For each Action
        AT->>AT: _convert_view_data_to_proposal()
        AT->>AS: apply_action(ActionProposal)
        AS->>AS: validate_function_name()
        AS->>BN: function.name = new_name
        BN-->>AS: success
        AS-->>AT: ActionResult(success=True)
        AT-->>AC: action_applied.emit(result)
        AC->>UI: update_row_status(row, "Success")
    end
    AT-->>AC: apply_complete.emit()
```

**Sources:** [src/controllers/actions_controller.py:54-95](), [src/services/actions_service.py:99-142]()

## Confidence Scoring

Every `ActionProposal` generated by the LLM includes a `confidence` float (0.0 to 1.0) [src/services/models/action_models.py:21-29](). 
*   **High Confidence (0.9+)**: Applied to the UI with green highlights or automatic selection.
*   **Low Confidence (<0.5)**: Flagged for manual review in the `proposed_actions_table` [src/views/actions_tab_view.py:129-163]().

The `ActionsLLMThread` enforces these constraints by setting a low `temperature` (0.1) in the `ChatRequest` to ensure deterministic and conservative suggestions [src/controllers/actions_llm_thread.py:98-105]().

**Sources:** [src/services/models/action_models.py:20-29](), [src/controllers/actions_llm_thread.py:110-141]()

---

# Page: Semantic Graph Tab

# Semantic Graph Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots/semantic-graph-tab-interface.png](docs/screenshots/semantic-graph-tab-interface.png)
- [docs/screenshots/semantic-graph-visual-explore.png](docs/screenshots/semantic-graph-visual-explore.png)
- [docs/tabs/semantic-graph-tab.md](docs/tabs/semantic-graph-tab.md)
- [docs/workflows/semantic-graph-workflow.md](docs/workflows/semantic-graph-workflow.md)
- [src/controllers/semantic_graph_controller.py](src/controllers/semantic_graph_controller.py)
- [src/services/graphrag/taint_analyzer.py](src/services/graphrag/taint_analyzer.py)
- [src/views/semantic_graph_tab_view.py](src/views/semantic_graph_tab_view.py)

</details>



The **Semantic Graph Tab** provides an interface for building and exploring a multi-layered knowledge graph of a binary. It integrates structural information (call graphs), semantic enrichment (LLM-generated summaries), and security-specific analysis (taint paths) into a unified SQLite-backed graph store. This graph serves as the foundation for **GraphRAG**, allowing the LLM to query the binary's architecture and security posture.

## Architecture Overview

The Semantic Graph system follows an MVC pattern where the `SemanticGraphController` orchestrates data flow between the UI and the underlying analysis services.

### Data Flow Diagram
This diagram shows how structural data from the `BinaryView` is transformed into a queryable knowledge graph.

**Graph Construction Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        LLM["LLM Provider"]
        Query["User Query"]
    end

    subgraph "Code Entity Space"
        BN["BinaryView (Code/IL)"]
        GStore["GraphStore (analysis.db)"]
        FTS["FTS5 Search Index"]
    end

    BN -->|"StructureExtractor"| GStore
    GStore -->|"SemanticExtractor"| LLM
    LLM -->|"Summaries/Flags"| GStore
    GStore -->|"FTS5 Trigger"| FTS
    Query -->|"GraphRAGQueryEngine"| FTS
    FTS -->|"Context"| LLM
```
Sources: `[src/controllers/semantic_graph_controller.py:35-52]()`, `[src/services/graphrag/graph_store.py:14-30]()`, `[docs/tabs/semantic-graph-tab.md:10-18]()`

## Analysis Pipelines

The tab exposes four primary analysis pipelines via the `ManualAnalysisPanel` and `SemanticGraphController`.

### 1. Structural Re-Indexing
The `ReindexWorker` performs the initial pass. It uses the `StructureExtractor` to map all functions and their direct call relationships. This creates `FUNCTION` nodes and `CALLS` edges in the `GraphStore`.
*   **Trigger**: `handle_reindex()` in `SemanticGraphController`.
*   **Key Action**: Maps function addresses, sizes, and imports/exports.

### 2. Semantic Analysis
The `SemanticWorker` iterates through indexed functions that lack summaries. It passes function metadata and IL to an LLM to generate:
*   **Purpose Summary**: A high-level description of the function's intent.
*   **Activity Profile**: Specific actions (e.g., "parses JSON", "allocates memory").
*   **Security Flags**: Categorizations such as `NETWORK_CAPABLE`, `CRYPTO`, or `FILE_IO`.

### 3. Security & Taint Analysis
The `TaintAnalyzer` performs a source-to-sink analysis across the graph.
*   **Sources**: Functions flagged with `NETWORK_CAPABLE` or matching `TAINT_SOURCES` (e.g., `recv`, `read`).
*   **Sinks**: Functions matching `TAINT_SINKS` (e.g., `strcpy`, `system`).
*   **Implementation**: Uses a Depth-First Search (DFS) with a `MAX_PATH_LENGTH` of 10 to find paths from sources to sinks, creating `TAINT_FLOWS_TO` and `VULNERABLE_VIA` edges.

### 4. Community Detection
The `CommunityDetector` applies the **Label Propagation** algorithm to the call graph.
*   **Goal**: Group functions into functional modules (e.g., "Crypto Module", "Networking Stack").
*   **Storage**: Results are stored in the `graph_communities` table.

Sources: `[src/controllers/semantic_graph_controller.py:152-190]()`, `[src/services/graphrag/taint_analyzer.py:37-115]()`, `[docs/tabs/semantic-graph-tab.md:73-82]()`

## Visual Graph Renderer

The **Visual Graph** sub-tab provides an interactive visualization of the semantic network using `QGraphicsView`.

### Visual Implementation Details
*   **N-Hops Logic**: The renderer fetches nodes within $N$ steps of the current address to prevent UI lag on large binaries.
*   **Edge Rendering**: Uses `QPainterPath` to draw Bezier curves for edges, with specific color coding for different relationship types (Calls vs. Taint Flows).
*   **Node Interaction**: Double-clicking a node triggers a `navigate_requested` signal, which the controller handles by updating the Binary Ninja UI to that address.

**UI to Code Mapping**
```mermaid
sequenceDiagram
    participant User
    participant View as SemanticGraphGraphView
    participant Ctrl as SemanticGraphController
    participant BN as BinaryNinja UI

    User->>View: Double-Click Node
    View->>Ctrl: navigate_requested(address)
    Ctrl->>Ctrl: handle_navigate(address)
    Ctrl->>BN: view_frame.navigate("Linear", address)
```
Sources: `[src/views/semantic_graph_tab_view.py:26-41]()`, `[src/controllers/semantic_graph_controller.py:128-141]()`, `[docs/tabs/semantic-graph-tab.md:40-54]()`

## Search and GraphRAG

The tab implements two search modalities:

### FTS5 Full-Text Search
The `SemanticGraphSearchView` allows users to query the `node_fts` virtual table. This table indexes:
*   Function names.
*   LLM-generated summaries.
*   Security flags.

### GraphRAG Query Engine
The `GraphRAGQueryEngine` is a service used by the ReAct agent (in the Query Tab) to perform semantic lookups. It bridges the gap between natural language questions and the graph data.
*   **Functionality**: It can perform "activity analysis" by searching for specific semantic behaviors across the entire graph.
*   **Tools**: It exposes tools to the LLM like `search_functions_by_purpose` and `trace_call_chain`.

| Feature | Implementation | Data Source |
| :--- | :--- | :--- |
| **Search** | SQLite FTS5 | `node_fts` table |
| **Visuals** | QGraphicsScene | `graph_nodes` & `graph_edges` |
| **Summaries** | LLM Provider | `BNAnalysis` / `llm_summary` |
| **Taint** | DFS Pathfinding | `TAINT_FLOWS_TO` edges |

Sources: `[src/controllers/semantic_graph_controller.py:71-72]()`, `[src/services/graphrag/query_engine.py:1-20]()`, `[docs/tabs/semantic-graph-tab.md:56-65]()`

## Key Classes and Functions

### `SemanticGraphController`
`[src/controllers/semantic_graph_controller.py:35]()`
The central orchestrator. It manages worker threads for long-running analysis tasks to keep the Binary Ninja UI responsive.

### `TaintAnalyzer`
`[src/services/graphrag/taint_analyzer.py:37]()`
Implements the security analysis logic. It contains hardcoded lists of `TAINT_SOURCES` (line 40) and `TAINT_SINKS` (line 51) used to bootstrap the analysis.

### `ClickableGraphicsView`
`[src/views/semantic_graph_tab_view.py:26]()`
A custom `QGraphicsView` that translates visual clicks into domain-specific events (e.g., identifying which function node was selected).

### `GraphStore`
`[src/services/graphrag/graph_store.py]()`
The persistence layer. It manages the `analysis.db` tables `graph_nodes` and `graph_edges`, handling batch inserts and relationship queries.

Sources: `[src/controllers/semantic_graph_controller.py:35-52]()`, `[src/services/graphrag/taint_analyzer.py:37-64]()`, `[src/views/semantic_graph_tab_view.py:26-41]()`

---

# Page: SymGraph Tab

# SymGraph Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [docs/tabs/settings-tab.md](docs/tabs/settings-tab.md)
- [docs/tabs/symgraph-tab.md](docs/tabs/symgraph-tab.md)
- [src/controllers/symgraph_controller.py](src/controllers/symgraph_controller.py)
- [src/services/models/symgraph_models.py](src/services/models/symgraph_models.py)
- [src/services/symgraph_service.py](src/services/symgraph_service.py)
- [src/views/symgraph_tab_view.py](src/views/symgraph_tab_view.py)

</details>



The SymGraph tab provides a collaborative synchronization layer for BinAssist, allowing researchers to share symbols, semantic graph data, and analysis documents via a central SymGraph API. It facilitates multi-user workflows by managing binary revisions, detecting naming conflicts across different disassemblers, and synchronizing GraphRAG data.

## System Architecture and Data Flow

The SymGraph integration follows a strict Model-View-Controller (MVC) pattern. The `SymGraphController` manages long-running network operations using specialized `QThread` workers to maintain UI responsiveness.

### Collaboration Data Flow

The following diagram illustrates the flow of data between the local Binary Ninja session and the remote SymGraph service.

**Diagram: SymGraph Sync Pipeline**
```mermaid
graph TD
    subgraph "Binary Ninja Session"
        BN_DB["BinaryView (BNDB)"]
        LOCAL_GRAPH["GraphStore (analysis.db)"]
        DOCS["TranscriptService (analysis.db)"]
    end

    subgraph "SymGraphController"
        PW["PushWorker"]
        PRW["PullPreviewWorker"]
        UW["UploadWorker"]
        QW["QueryWorker"]
    end

    subgraph "SymGraph Remote Service"
        API["SymGraph API V1"]
        BLOB["Raw Binary Storage"]
        REV_DB["Revision & Symbol Store"]
    end

    BN_DB -->|Raw Bytes| UW
    UW -->|HTTP POST /binaries| BLOB
    
    BN_DB -->|Symbols| PW
    LOCAL_GRAPH -->|Nodes/Edges| PW
    DOCS -->|Transcripts| PW
    PW -->|Create Revision| API
    
    API -->|Metadata| QW
    QW -->|BinaryStats| BN_DB
    
    API -->|Symbol/Graph/Doc Data| PRW
    PRW -->|Conflict Resolution| BN_DB
    PRW -->|Merge Policy| LOCAL_GRAPH
```
**Sources:** [src/controllers/symgraph_controller.py:5-30](), [src/services/symgraph_service.py:103-121](), [docs/tabs/symgraph-tab.md:5-20]()

## Binary Identity and Fingerprinting

SymGraph identifies binaries primarily by their SHA256 hash. However, to support cross-tool synchronization (e.g., matching a binary between Binary Ninja and IDA Pro), BinAssist extracts additional metadata and fingerprints.

### Implementation Details
*   **SHA256**: The primary key for binary lookup [src/services/symgraph_service.py:155-157]().
*   **Metadata Normalization**: The `SymGraphController` normalizes architecture, platform, and format strings before pushing to ensure consistency across different disassembler backends [src/controllers/symgraph_controller.py:188-195]().
*   **Raw Binary Storage**: If the remote service does not have the binary, BinAssist attempts to upload the original bytes from the `RawView` [docs/tabs/symgraph-tab.md:18-20]().

**Sources:** [src/services/symgraph_service.py:155-157](), [src/controllers/symgraph_controller.py:168-178](), [docs/tabs/symgraph-tab.md:7-13]()

## Pull Workflow and Conflict Resolution

When importing data, the `PullPreviewWorker` fetches remote symbols and compares them against the local database to generate a `PullPreviewResult` containing `ConflictEntry` objects.

### Conflict States
| State | Description | Implementation Logic |
| :--- | :--- | :--- |
| `NEW` | Exists remotely but not locally at that address. | [src/services/models/symgraph_models.py:15-15]() |
| `CONFLICT` | Exists in both, but the names or types differ. | [src/services/models/symgraph_models.py:16-16]() |
| `SAME` | Local and remote values are identical. | [src/services/models/symgraph_models.py:17-17]() |

### Symbol Filtering
BinAssist uses the `is_default_name` function and `DEFAULT_NAME_PATTERNS` to filter out auto-generated symbols (e.g., `sub_`, `FUN_`, `fcn.`) during the merge process to prevent polluting the local database with generic names from other tools [src/services/symgraph_service.py:49-70]().

**Sources:** [src/services/models/symgraph_models.py:13-19](), [src/services/symgraph_service.py:47-71](), [src/views/symgraph_tab_view.py:59-70]()

## Graph Merge Policies

When importing Semantic Graph data, the `SymGraphController` applies one of three merge policies to the `GraphStore`.

**Diagram: Graph Merge Logic (`ApplySymbolsWorker`)**
```mermaid
stateDiagram-v2
    [*] --> CheckPolicy
    
    state CheckPolicy <<choice>>
    
    CheckPolicy --> UPSERT : "Policy: UPSERT"
    UPSERT --> AddNodes : "Add remote nodes"
    AddNodes --> UpdateExisting : "Update local nodes if remote is newer"
    
    CheckPolicy --> PREFER_LOCAL : "Policy: PREFER_LOCAL"
    PREFER_LOCAL --> CheckExistence
    CheckExistence --> Skip : "Node exists locally"
    CheckExistence --> AddRemote : "Node is new"
    
    CheckPolicy --> REPLACE : "Policy: REPLACE"
    REPLACE --> ClearLocal : "analysis_db_service.clear_graph()"
    ClearLocal --> ImportAll : "Import all remote nodes/edges"
```
**Sources:** [src/views/symgraph_tab_view.py:59-61](), [docs/tabs/symgraph-tab.md:75-80]()

## Push Workflow and Revision Management

Publishing analysis creates a `BinaryRevision` on the SymGraph server. The `PushWorker` orchestrates a multi-stage upload process.

### Push Stages
1.  **Binary Verification**: Checks if the SHA256 exists; if not, calls `upload_binary` [src/controllers/symgraph_controller.py:170-178]().
2.  **Revision Creation**: Calls `create_binary_revision` to initialize a new version [src/controllers/symgraph_controller.py:180-186]().
3.  **Chunked Symbol Push**: Symbols are uploaded in batches to handle large binaries [src/controllers/symgraph_controller.py:197-200]().
4.  **Graph Payload**: Serializes the local `GraphStore` nodes and edges into a JSON payload [src/controllers/symgraph_controller.py:154-155]().
5.  **Document Sync**: Uploads selected transcripts from the `TranscriptService` [src/controllers/symgraph_controller.py:153-153]().

**Sources:** [src/controllers/symgraph_controller.py:131-200](), [src/services/models/symgraph_models.py:139-156](), [docs/tabs/symgraph-tab.md:85-120]()

## Technical Reference

### Key Classes
*   **`SymGraphService`**: The singleton API client using `httpx`. Manages authentication headers and URL construction [src/services/symgraph_service.py:103-121]().
*   **`SymGraphController`**: The UI-to-Service bridge. Spawns workers and handles `Signal` responses to update the `SymGraphTabView` [src/controllers/symgraph_controller.py:5-30]().
*   **`Symbol`**: Data model for shared analysis entities (Functions, Variables, Types, Comments) [src/services/models/symgraph_models.py:164-187]().

### API Configuration
SymGraph requires configuration in the Settings tab. The `SymGraphService` uses `settings_service` to retrieve the `API URL` and `API Key` [src/services/symgraph_service.py:135-168]().

**Sources:** [src/services/symgraph_service.py:103-179](), [src/controllers/symgraph_controller.py:50-130](), [docs/tabs/settings-tab.md:142-167]()

---

# Page: RAG Tab & Document Management

# RAG Tab & Document Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots/rag-tab-interface.png](docs/screenshots/rag-tab-interface.png)
- [docs/tabs/rag-tab.md](docs/tabs/rag-tab.md)
- [src/controllers/rag_controller.py](src/controllers/rag_controller.py)
- [src/services/models/rag_models.py](src/services/models/rag_models.py)
- [src/services/rag_service.py](src/services/rag_service.py)
- [src/views/rag_tab_view.py](src/views/rag_tab_view.py)

</details>



The RAG (Retrieval-Augmented Generation) tab provides a centralized interface for managing external documentation that enhances LLM analysis within BinAssist. By ingesting technical manuals, API documentation, or protocol specifications, users can provide the LLM with ground-truth context that is not present in the binary itself.

## Architecture & Data Flow

The RAG system is built on a hybrid search architecture that combines keyword-based retrieval (BM25) with semantic vector search. The `RAGService` acts as a singleton coordinator for the indexing and retrieval pipeline.

### Document Ingestion Pipeline
When a user adds a document, the `RAGController` spawns a `DocumentIngestionThread` to prevent UI blocking. The document is processed through the following stages:
1.  **Chunking**: The document is split into smaller segments (default 500 characters) [src/services/rag_service.py:103-104]().
2.  **Indexing**: Textual content is indexed using the **Whoosh** library with a `StandardAnalyzer` [src/services/rag_service.py:133-133]().
3.  **Embedding**: If enabled, vector embeddings are generated via the active LLM provider and stored in a local cache (`embeddings.pkl`) [src/services/rag_service.py:118-118]().
4.  **Metadata Persistence**: Document statistics and file hashes are saved to `metadata.json` to track consistency [src/services/rag_service.py:119-119]().

### Component Relationship Diagram
This diagram illustrates how the UI components interact with the underlying service layer and the filesystem.

Title: RAG System Architecture
```mermaid
graph TD
    subgraph "View Layer (Qt)"
        V["RagTabView"]
    end

    subgraph "Controller Layer"
        C["RAGController"]
        T["DocumentIngestionThread"]
    end

    subgraph "Service Layer (Singleton)"
        S["RAGService"]
        LF["LLMProviderFactory"]
    end

    subgraph "Persistence Layer (Disk)"
        W["Whoosh Index (rag_index)"]
        EC["Embeddings Cache (embeddings.pkl)"]
        MD["Metadata (metadata.json)"]
    end

    V -- "Signals (add_documents_requested)" --> C
    C -- "Spawns" --> T
    T -- "ingest_documents(IngestRequest)" --> S
    S -- "get_embeddings()" --> LF
    S -- "Write" --> W
    S -- "Pickle" --> EC
    S -- "JSON" --> MD
    S -- "Emit Results" --> C
    C -- "refresh_documents(data)" --> V
```
Sources: [src/views/rag_tab_view.py:10-16](), [src/controllers/rag_controller.py:27-60](), [src/services/rag_service.py:45-106](), [src/services/models/rag_models.py:58-64]()

## Search Mechanisms

BinAssist supports three search modes defined in the `SearchType` enum: `TEXT`, `VECTOR`, and `HYBRID` [src/services/models/rag_models.py:8-12]().

| Mode | Implementation | Best For |
| :--- | :--- | :--- |
| **Text** | BM25F scoring via Whoosh `QueryParser` [src/services/rag_service.py:16-17]() | Exact technical terms, function names, error codes. |
| **Vector** | Cosine similarity against LLM embeddings [src/services/rag_service.py:51-51]() | Conceptual queries and natural language questions. |
| **Hybrid** | Reciprocal Rank Fusion of Text and Vector results | General purpose analysis context. |

### Context Injection Flow
When RAG is enabled in the **Explain** or **Query** tabs, the following flow occurs to associate "Natural Language Space" (user queries) with "Code Entity Space" (binary context).

Title: RAG Context Injection Pipeline
```mermaid
sequenceDiagram
    participant U as User Query
    participant QC as QueryController
    participant RS as RAGService
    participant W as WhooshIndex
    participant LLM as LLMProvider

    U->>QC: "Explain how this #func uses AES"
    QC->>RS: search_documents(SearchRequest)
    RS->>W: Full-Text Search (BM25)
    RS->>RS: Vector Similarity Search
    RS->>RS: Rank Fusion (Hybrid)
    RS-->>QC: List[SearchResult]
    QC->>LLM: Prompt + [Code IL] + [RAG Snippets]
    LLM-->>U: "The function implements AES-GCM as described in [Doc.pdf]..."
```
Sources: [src/services/rag_service.py:47-52](), [src/services/models/rag_models.py:67-73](), [docs/tabs/rag-tab.md:101-110]()

## Implementation Details

### Data Models
The system uses specialized dataclasses to manage the lifecycle of a document:
*   `DocumentMetadata`: Tracks `file_hash`, `chunk_count`, and `file_size` [src/services/models/rag_models.py:27-35]().
*   `SearchResult`: Contains the `snippet`, `score`, and `filename` for display in the UI or injection into prompts [src/services/models/rag_models.py:16-24]().
*   `RAGStats`: Aggregates index-wide metrics for the Statistics Panel [src/services/models/rag_models.py:48-55]().

### Thread Safety
The `RAGService` implements a `threading.RLock` (Reentrant Lock) named `_operation_lock` [src/services/rag_service.py:82-82](). This ensures that while a background thread is writing new chunks to the Whoosh index, the main UI thread can still safely query the index for search previews without causing database corruption.

### Index Management
The index is stored in the user's Binary Ninja directory under `binassist/rag_index` [src/services/rag_service.py:112-117]().
*   **Clear Index**: Wipes the `rag_index` directory and resets the `embeddings.pkl` and `metadata.json` files [src/services/rag_service.py:120-123]().
*   **Refresh**: Re-scans the selected file on disk, recalculates the hash, and updates chunks if the file has changed [docs/tabs/rag-tab.md:129-135]().

## UI Reference

The `RagTabView` is split into two primary functional areas using a `QSplitter` [src/views/rag_tab_view.py:28-42]():

1.  **Document Management Panel**: 
    *   **Table**: Displays `Name`, `Size`, and `Chunks` [src/views/rag_tab_view.py:113-115]().
    *   **Actions**: Add Documents, Refresh, Delete, and Clear Index [src/views/rag_tab_view.py:138-140]().
2.  **Search Documents Panel**:
    *   **Query Input**: A `QLineEdit` for testing retrieval performance [src/views/rag_tab_view.py:71-71]().
    *   **Results**: A read-only `QTextEdit` that displays matching snippets and their relevance scores [src/views/rag_tab_view.py:90-93]().

Sources: [src/views/rag_tab_view.py:1-180](), [docs/tabs/rag-tab.md:28-71]()

---

# Page: Settings Tab

# Settings Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [docs/screenshots/add-provider-dialog.png](docs/screenshots/add-provider-dialog.png)
- [docs/screenshots/settings-tab-full.png](docs/screenshots/settings-tab-full.png)
- [docs/tabs/settings-tab.md](docs/tabs/settings-tab.md)
- [docs/tabs/symgraph-tab.md](docs/tabs/symgraph-tab.md)
- [src/controllers/settings_controller.py](src/controllers/settings_controller.py)
- [src/services/settings_service.py](src/services/settings_service.py)
- [src/views/settings_tab_view.py](src/views/settings_tab_view.py)

</details>



The **Settings Tab** serves as the central configuration hub for BinAssist, managing the orchestration of Large Language Models (LLMs), Model Context Protocol (MCP) servers, and collaborative analysis via SymGraph. It provides a technical interface for defining provider capabilities, managing authentication flows (including OAuth), and configuring local and remote data persistence paths.

## LLM Provider Management

BinAssist uses a provider abstraction layer that allows users to configure multiple backend LLM services. The `SettingsService` manages the persistence of these configurations in `settings.db` [[src/services/settings_service.py:102-123]](), while the `SettingsController` handles the validation and testing of connectivity [[src/controllers/settings_controller.py:67-91]]().

### Provider Configuration and Testing
Users can add, edit, or duplicate providers. The configuration includes the provider type (e.g., OpenAI, Anthropic, Ollama), model identifier, API keys, and custom timeouts [[src/services/settings_service.py:102-123]]().

The testing workflow utilizes a `ProviderTestWorker` (a `QThread`) to perform non-blocking connectivity checks [[src/controllers/settings_controller.py:146-155]]().

| Configuration Field | Description | Code Reference |
|:---|:---|:---|
| `provider_type` | The backend protocol (OpenAI, Anthropic, Ollama, etc.) | `ProviderType` [[src/services/models/provider_types.py:1-15]]() |
| `reasoning_effort` | Effort level for "thinking" models (none, low, medium, high) | [[src/services/settings_service.py:113]]() |
| `timeout` | Request timeout in seconds | `DEFAULT_PROVIDER_TIMEOUT_SECONDS` [[src/services/llm_providers/base_provider.py:9-9]]() |
| `max_tokens` | Maximum response length | [[src/services/settings_service.py:109]]() |

### Reasoning Effort Levels
For models supporting extended thinking (e.g., Claude 3.7, OpenAI o1), users can configure the `reasoning_effort` level. This setting is propagated through the `LLMService` to the specific provider implementation to adjust the token budget allocated for internal reasoning [[src/views/settings_tab_view.py:128-143]]().

### LLM Provider Data Flow
This diagram illustrates how a provider configuration is validated and tested from the UI through to the network request.

**Provider Validation and Test Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        A["SettingsTabView"] -- "llm_provider_test_requested" --> B["SettingsController"]
    end

    subgraph "Code Entity Space"
        B -- "validate_provider_test_config()" --> C{"Valid?"}
        C -- "Yes" --> D["ProviderTestWorker (QThread)"]
        D -- "asyncio.run_until_complete" --> E["LLMProviderFactory.create_provider()"]
        E --> F["BaseLLMProvider.test_connectivity()"]
        F -- "HTTP/REST" --> G["LLM Endpoint (OpenAI/Anthropic/Ollama)"]
    end
```
Sources: [[src/views/settings_tab_view.py:16-16]](), [[src/controllers/settings_controller.py:67-91]](), [[src/controllers/settings_controller.py:146-180]]()

---

## MCP Server Configuration

BinAssist integrates with the Model Context Protocol (MCP) to extend the LLM's capabilities with external tools. The Settings tab allows configuration of three transport types: **SSE**, **Streamable HTTP**, and **Stdio** [[src/services/settings_service.py:132-132]]().

### Transport Details
*   **SSE / Streamable HTTP**: Requires a remote URL.
*   **Stdio**: Requires a local command, optional arguments, and environment variables. The `SettingsController` provides utility functions `parse_mcp_args` and `parse_mcp_env` to handle shell-style arguments and JSON-formatted environment blocks [[src/controllers/settings_controller.py:40-64]]().

### MCP Persistence Schema
MCP configurations are stored in the `mcp_providers` table within `settings.db` [[src/services/settings_service.py:127-140]]().

| Column | Type | Purpose |
|:---|:---|:---|
| `transport` | TEXT | SSE, HTTP, or Stdio |
| `command` | TEXT | Executable for Stdio transport |
| `args` | TEXT | JSON list of arguments |
| `env` | TEXT | JSON object of environment variables |

Sources: [[src/services/settings_service.py:127-140]](), [[src/controllers/settings_controller.py:40-64]]()

---

## SymGraph and System Prompt Management

### SymGraph API Configuration
The Settings tab configures the connection to the SymGraph collaboration server. This includes the `API URL` and `API Key` [[src/views/settings_tab_view.py:29-32]](). The `SymGraphService` uses these settings to authenticate push/pull requests for sharing symbols and knowledge graphs [[src/services/symgraph_service.py:34-34]]().

### System Prompt Management
The System Prompt defines the base personality and constraints for the LLM. BinAssist allows users to modify this prompt globally. The `SettingsService` persists the custom prompt, and the UI provides a "Reset to Default" mechanism to restore the standard reverse engineering assistant prompt [[src/views/settings_tab_view.py:169-185]]().

---

## Database and Persistence Architecture

BinAssist maintains two distinct SQLite databases to separate configuration from analysis data.

1.  **Settings Database (`settings.db`)**: Managed by `SettingsService`. Stores LLM providers, MCP servers, OAuth credentials, and global plugin settings [[src/services/settings_service.py:69-73]]().
2.  **Analysis Database (`analysis.db`)**: Managed by `AnalysisDBService`. Stores function explanations, chat history, and the semantic graph nodes/edges [[src/services/settings_service.py:186-193]]().

### Persistence Data Flow
The following diagram bridges the UI settings to the underlying SQLite implementation.

**Settings Persistence Architecture**
```mermaid
graph LR
    subgraph "Natural Language Space (UI)"
        UI["SettingsTabView"] -- "Signal: database_path_changed" --> CTRL["SettingsController"]
    end

    subgraph "Code Entity Space"
        CTRL -- "update_setting()" --> SS["SettingsService (Singleton)"]
        SS -- "SQL: UPDATE settings" --> DB[("settings.db (SQLite)")]
        
        SS -- "SQL: INSERT/UPDATE" --> LLMT["llm_providers table"]
        SS -- "SQL: INSERT/UPDATE" --> MCPT["mcp_providers table"]
    end
```
Sources: [[src/services/settings_service.py:27-42]](), [[src/services/settings_service.py:91-140]](), [[src/views/settings_tab_view.py:27-27]]()

### Key Implementation Details
*   **Singleton Pattern**: `SettingsService` uses a thread-safe singleton pattern to ensure consistent access across the plugin [[src/services/settings_service.py:33-43]]().
*   **Thread Safety**: Database operations are protected by a reentrant lock (`_db_lock`) and use separate connections per operation to prevent contention [[src/services/settings_service.py:50-52]](), [[src/services/settings_service.py:79-81]]().
*   **Migrations**: The service includes a migration pipeline (e.g., `migrate_add_reasoning_effort`) to update schemas as new features are added without losing user data [[src/services/settings_service.py:155-176]]().

Sources: [[src/services/settings_service.py:27-81]](), [[src/services/settings_service.py:155-176]]()

---

# Page: LLM Provider System

# LLM Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/llm_providers/base_provider.py](src/services/llm_providers/base_provider.py)
- [src/services/llm_providers/gemini_oauth_provider.py](src/services/llm_providers/gemini_oauth_provider.py)
- [src/services/llm_providers/openai_oauth_provider.py](src/services/llm_providers/openai_oauth_provider.py)
- [src/services/llm_providers/provider_factory.py](src/services/llm_providers/provider_factory.py)
- [src/services/llm_service.py](src/services/llm_service.py)
- [src/services/message_format_service.py](src/services/message_format_service.py)
- [src/services/models/llm_models.py](src/services/models/llm_models.py)
- [src/services/models/provider_types.py](src/services/models/provider_types.py)

</details>



The **LLM Provider System** is a modular abstraction layer that allows BinAssist to interface with a wide variety of Large Language Model (LLM) backends. By decoupling the core analysis logic from specific API implementations, BinAssist supports local models (Ollama, LM Studio), commercial platforms (OpenAI, Anthropic, Gemini), and specialized subscription-based access via OAuth.

The system is built on three pillars: a **Factory Pattern** for dynamic instantiation, an **Adapter Pattern** for message format translation, and a robust **Retry Mechanism** for handling rate limits and network instability.

### Core Architecture Overview

The architecture bridges the gap between the generic internal representation of chat interactions and the heterogeneous requirements of external providers.

#### Provider Logic Flow
This diagram illustrates how a request from a BinAssist controller (like the Query Tab) flows through the abstraction layer to a concrete implementation.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["LLMService"] -- "get_active_provider()" --> B["LLMProviderFactory"]
        B -- "instantiates" --> C["BaseLLMProvider"]
        C -- "specializes" --> D["OpenAIPlatformApiProvider"]
        C -- "specializes" --> E["OllamaProvider"]
        C -- "specializes" --> F["GeminiOAuthProvider"]
        
        G["MessageFormatService"] -- "to_native_format()" --> H["MessageFormatAdapter"]
    end

    subgraph "Natural Language Space"
        I["User Query / Macro"] --> A
        D -- "HTTPS / JSON" --> J["OpenAI API"]
        E -- "Localhost" --> K["Ollama Server"]
        F -- "OAuth / Proxy" --> L["Google Code Assist"]
    end

    A -- "Uses" --> G
```
**Sources:** [src/services/llm_service.py:40-58](), [src/services/llm_providers/provider_factory.py:29-39](), [src/services/message_format_service.py:33-55]()

### Provider Abstraction & Factory

The `LLMProviderFactory` [src/services/llm_providers/provider_factory.py:29-34]() is the central registry for all supported LLM backends. It maps `ProviderType` [src/services/models/provider_types.py:17-45]() enums to specific factory implementations that know how to initialize a provider with its required configuration (URLs, keys, timeouts).

Every provider inherits from `BaseLLMProvider` [src/services/llm_providers/base_provider.py:39-43](), which provides:
*   **Standardized Interface:** Methods for `chat_completion`, `chat_completion_stream`, and `generate_embeddings`.
*   **Rate Limit Handling:** An automated retry mechanism `_with_rate_limit_retry` [src/services/llm_providers/base_provider.py:125-144]() that uses exponential backoff and jitter.
*   **OAuth Persistence:** Logic to update refreshed credentials back to the database [src/services/llm_providers/base_provider.py:88-119]().

For details on the registry and base class capabilities, see [Provider Abstraction & Factory](#3.1).

### Message Format Adaptation

Because different LLMs use different JSON structures for chat history and tool calls (e.g., Anthropic's content blocks vs. OpenAI's tool_calls array), BinAssist uses the `MessageFormatService` [src/services/message_format_service.py:1-6]().

The `MessageFormatAdapter` [src/services/message_format_service.py:33-55]() interface allows each provider to:
1.  **Serialize:** Convert internal `ChatMessage` [src/services/models/llm_models.py:51-59]() objects to native API formats.
2.  **Deserialize:** Parse native responses back into normalized `ChatResponse` objects.
3.  **Display:** Extract simplified text for the UI logs.

| Adapter Class | Target Format | Key Characteristic |
| :--- | :--- | :--- |
| `OpenAIMessageAdapter` | OpenAI / Compatible | Uses `tool_calls` array and `role: assistant` |
| `AnthropicMessageAdapter` | Claude API | Uses `content` arrays with `type: tool_use` |
| `GeminiMessageAdapter` | Native Gemini | Uses `contents` and `parts` structure |

**Sources:** [src/services/message_format_service.py:57-183](), [src/services/message_format_service.py:185-200]()

### Supported Providers & OAuth

BinAssist supports a wide range of deployment scenarios, from completely offline air-gapped environments to cloud-scale reasoning.

*   **Platform APIs:** Direct access via API keys for OpenAI, Anthropic, Gemini, and X.ai.
*   **Local Backends:** Integration with Ollama and LM Studio for privacy-conscious analysis.
*   **Subscription Proxies:** Specialized providers like `OpenAIOAuthProvider` [src/services/llm_providers/openai_oauth_provider.py:24-45]() and `GeminiOAuthProvider` [src/services/llm_providers/gemini_oauth_provider.py:99-106]() allow users to leverage their ChatGPT Pro or Google Code Assist subscriptions. These implement complex PKCE OAuth flows to manage session tokens.

For a list of all supported models and configuration parameters, see [Supported Providers & Configuration](#3.2).
For details on the authentication handshake and token refresh logic, see [OAuth Authentication Flows](#3.3).

### LLM Capabilities Mapping
The system tracks what each provider is capable of via the `ProviderType` helper methods.

```mermaid
graph LR
    subgraph "Capabilities"
        Embed["Supports Embeddings"]
        Tools["Supports Tool Calls"]
        Stream["Supports Streaming"]
    end

    subgraph "Provider Implementations"
        OP["OPENAI_PLATFORM"]
        AP["ANTHROPIC_PLATFORM"]
        OL["OLLAMA"]
        GO["GEMINI_OAUTH"]
    end

    OP --> Embed & Tools & Stream
    AP --> Tools & Stream
    OL --> Embed & Stream
    GO --> Tools & Stream
```
**Sources:** [src/services/models/provider_types.py:140-180]()

---

# Page: Provider Abstraction & Factory

# Provider Abstraction & Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/llm_providers/base_provider.py](src/services/llm_providers/base_provider.py)
- [src/services/llm_providers/gemini_oauth_provider.py](src/services/llm_providers/gemini_oauth_provider.py)
- [src/services/llm_providers/openai_oauth_provider.py](src/services/llm_providers/openai_oauth_provider.py)
- [src/services/llm_providers/provider_factory.py](src/services/llm_providers/provider_factory.py)
- [src/services/message_format_service.py](src/services/message_format_service.py)
- [src/services/models/provider_types.py](src/services/models/provider_types.py)
- [src/services/models/reasoning_models.py](src/services/models/reasoning_models.py)

</details>



The LLM Provider System in BinAssist is built on a robust abstraction layer that decouples high-level analysis logic (Explain, Query, Actions) from the specific protocols and authentication mechanisms of various AI vendors. This architecture allows the platform to support a diverse range of backends—from local Ollama instances to complex OAuth-based subscription services like ChatGPT Pro and Gemini Code Assist—using a unified interface.

## BaseLLMProvider Architecture

All LLM integrations must inherit from `BaseLLMProvider`, which defines the contract for chat completions, streaming, and embeddings. The base class provides built-in resilience features, including an exponential backoff retry mechanism for rate limits and automated OAuth token persistence.

### Key Capabilities

*   **Chat Completion**: Supports both blocking (`chat_completion`) and asynchronous streaming (`chat_completion_stream`) modes [src/services/llm_providers/base_provider.py:202-230]().
*   **Rate Limit Resilience**: Implements a retry loop with random jitter and exponential backoff. It defaults to 50 retries with delays between 10 and 30 seconds [src/services/llm_providers/base_provider.py:72-75, 125-181]().
*   **OAuth Lifecycle**: Provides a protected method `_persist_oauth_api_key` to automatically update refreshed credentials in the `SettingsService` [src/services/llm_providers/base_provider.py:88-120]().
*   **Reasoning Configuration**: Integrates with `ReasoningConfig` to handle "Extended Thinking" parameters across different vendors (e.g., Anthropic `budget_tokens` vs OpenAI `reasoning_effort`) [src/services/models/reasoning_models.py:31-40]().

### Provider Data Flow

The following diagram illustrates how a request flows from a Controller through the abstraction layer to a concrete implementation.

**LLM Request Pipeline**
```mermaid
sequenceDiagram
    participant C as Controller (e.g. QueryController)
    participant F as LLMProviderFactory
    participant P as ConcreteProvider (e.g. GeminiOAuthProvider)
    participant M as MessageFormatService

    C->>F: create_provider(config)
    F-->>C: BaseLLMProvider instance
    C->>P: chat_completion_stream(ChatRequest)
    P->>M: to_native_format(ChatMessage)
    M-->>P: Provider-Specific JSON
    P->>P: _ensure_valid_token() (if OAuth)
    P->>External API: HTTPS Request (Streaming)
    External API-->>P: SSE / JSON Chunks
    P->>C: AsyncGenerator[ChatResponse]
```
Sources: [src/services/llm_providers/provider_factory.py:29-86](), [src/services/llm_providers/base_provider.py:214-230](), [src/services/llm_providers/gemini_oauth_provider.py:145-182](), [src/services/message_format_service.py:33-55]()

## LLMProviderFactory & Registry

The `LLMProviderFactory` uses a registry pattern to map `ProviderType` enums to specific factory implementations. This allows the system to instantiate the correct class based on the `provider_type` string stored in the settings database.

### Supported Provider Types
The `ProviderType` enum categorizes backends into three primary categories [src/services/models/provider_types.py:17-45]():
1.  **PLATFORM**: Direct API access (e.g., `OPENAI_PLATFORM`, `ANTHROPIC_PLATFORM`).
2.  **OAUTH**: Subscription-based access requiring PKCE flows (e.g., `OPENAI_OAUTH`, `GEMINI_OAUTH`).
3.  **LOCAL/PROXY**: Local deployments or multi-model proxies (e.g., `OLLAMA`, `LMSTUDIO`, `LITELLM`).

### Factory Implementation Details
The factory maintains a mapping of `_factories: Dict[ProviderType, ProviderFactory]` [src/services/llm_providers/provider_factory.py:38](). When `create_provider` is called, it:
1.  Resolves the string type to a `ProviderType` enum [src/services/llm_providers/provider_factory.py:67-75]().
2.  Retrieves the registered factory [src/services/llm_providers/provider_factory.py:81]().
3.  Returns a concrete instance of `BaseLLMProvider` configured with the user's API keys and URLs [src/services/llm_providers/provider_factory.py:84]().

**Factory Registry Logic**
```mermaid
classDiagram
    class LLMProviderFactory {
        -_factories: Dict
        +register_factory(type, factory)
        +create_provider(config) BaseLLMProvider
    }
    class ProviderFactory {
        <<interface>>
        +create_provider(config)*
    }
    class OpenAIPlatformApiProviderFactory {
        +create_provider(config)
    }
    class GeminiOAuthProviderFactory {
        +create_provider(config)
    }

    LLMProviderFactory o-- ProviderFactory
    ProviderFactory <|-- OpenAIPlatformApiProviderFactory
    ProviderFactory <|-- GeminiOAuthProviderFactory
```
Sources: [src/services/llm_providers/provider_factory.py:15-100](), [src/services/llm_providers/openai_platform_api_provider.py:1-20](), [src/services/llm_providers/gemini_oauth_provider.py:99-136]()

## MessageFormatService Adapter Pattern

Different LLM providers expect vastly different JSON structures for chat history and tool calls. The `MessageFormatService` uses an adapter pattern to translate BinAssist's internal `ChatMessage` models into vendor-specific formats.

### Adapter Responsibilities
Each `MessageFormatAdapter` must implement three core functions [src/services/message_format_service.py:33-55]():
1.  `to_native_format`: Converts a `ChatMessage` to the provider's JSON structure.
2.  `from_native_format`: Parses provider responses back into a `ChatMessage`.
3.  `extract_display_info`: Extracts a plain-text summary for UI logging (e.g., identifying tool calls vs. standard text) [src/services/message_format_service.py:47-49]().

### Implementation Variations
| Feature | OpenAI Adapter | Anthropic Adapter | Gemini Adapter |
| :--- | :--- | :--- | :--- |
| **Role Key** | `role` | `role` | `role` |
| **Content Key** | `content` (string) | `content` (list/string) | `parts` (list of dicts) |
| **Tool Calls** | `tool_calls` | `type: "tool_use"` | `function_call` |
| **Tool Results** | `role: "tool"` | `type: "tool_result"` | `function_response` |

Sources: [src/services/message_format_service.py:57-103](), [src/services/message_format_service.py:185-220](), [src/services/llm_providers/gemini_oauth_provider.py:105-106]()

## Runtime Provider Selection

Providers are selected at runtime based on the active configuration in the `SettingsService`.

1.  **Configuration Retrieval**: The UI or a background service requests the current provider configuration from `settings.db`.
2.  **Capabilities Check**: The system queries `ProviderType` helper methods to determine if the selected provider supports required features like `supports_tool_calls()` or `supports_embeddings()` [src/services/models/provider_types.py:140-165]().
3.  **Instantiation**: The `LLMProviderFactory` creates the provider instance.
4.  **Authentication**: If the provider is OAuth-based (like `GeminiOAuthProvider`), it performs an internal check `_ensure_valid_token()` before every request, triggering a refresh flow if the stored token is expired [src/services/llm_providers/gemini_oauth_provider.py:145-182]().

**Provider Capabilities Matrix**
| Provider Type | Tool Calling | Streaming | Embeddings | Reasoning |
| :--- | :--- | :--- | :--- | :--- |
| `ANTHROPIC_PLATFORM` | Yes | Yes | No | Yes |
| `OPENAI_PLATFORM` | Yes | Yes | Yes | Yes |
| `OLLAMA` | Limited | Yes | Yes | Experimental |
| `GEMINI_OAUTH` | Yes | Yes | No | No |

Sources: [src/services/models/provider_types.py:140-180](), [src/services/models/reasoning_models.py:31-50]()

---

# Page: Supported Providers & Configuration

# Supported Providers & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/__init__.py](src/services/__init__.py)
- [src/services/llm_providers/anthropic_claude_cli_provider.py](src/services/llm_providers/anthropic_claude_cli_provider.py)
- [src/services/llm_providers/anthropic_platform_api_provider.py](src/services/llm_providers/anthropic_platform_api_provider.py)
- [src/services/llm_providers/litellm_provider.py](src/services/llm_providers/litellm_provider.py)
- [src/services/llm_providers/ollama_provider.py](src/services/llm_providers/ollama_provider.py)
- [src/services/llm_providers/openai_platform_api_provider.py](src/services/llm_providers/openai_platform_api_provider.py)

</details>



This page details the concrete implementations of the LLM provider system in BinAssist. Each provider adapts a specific API (e.g., OpenAI, Anthropic, Ollama) to the internal `BaseLLMProvider` interface, handling unique message formats, tool-calling conventions, and authentication mechanisms.

## Provider Architecture Overview

The provider system uses a factory pattern to instantiate the appropriate class based on the `ProviderType` stored in the settings database. Data flows from the `LLMService` through the `LLMProviderFactory` to the specific implementation.

### Data Flow and Class Relationship

The following diagram illustrates how the abstract request from BinAssist services is transformed by concrete provider implementations into API-specific network calls.

**LLM Request Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["ExplainController"] -- "ChatRequest" --> B["LLMService"]
        C["ReActOrchestrator"] -- "ChatRequest" --> B
    end

    subgraph "Code Entity Space"
        B -- "get_provider()" --> D["LLMProviderFactory"]
        D -- "instantiate" --> E["BaseLLMProvider"]
        
        E <|-- F["OpenAIPlatformApiProvider"]
        E <|-- G["AnthropicPlatformApiProvider"]
        E <|-- H["OllamaProvider"]
        E <|-- I["LiteLLMProvider"]
        E <|-- J["AnthropicClaudeCliProvider"]

        F -- "httpx/openai-python" --> K["OpenAI API"]
        G -- "anthropic-python" --> L["Anthropic API"]
        H -- "httpx" --> M["Ollama /api/chat"]
        I -- "openai-python" --> N["LiteLLM Proxy (Bedrock)"]
        J -- "subprocess" --> O["claude CLI"]
    end
```
Sources: `[src/services/llm_providers/base_provider.py:18-45]()`, `[src/services/llm_providers/provider_factory.py:10-30]()`, `[src/services/llm_service.py:40-60]()`

---

## Concrete Provider Implementations

### 1. OpenAI Platform Provider
Implemented in `OpenAIPlatformApiProvider`, this class supports the standard OpenAI API, including GPT-4o and the `o1`/`o3` reasoning models.

*   **Implementation**: Uses the `openai` Python SDK. It handles reasoning models by automatically extending the `timeout` and managing `max_completion_tokens` instead of `max_tokens` for `o*` models `[src/services/llm_providers/openai_platform_api_provider.py:72-74]()`.
*   **Configuration**:
    *   **URL**: Defaults to `https://api.openai.com/v1`.
    *   **API Key**: Required.
    *   **Reasoning Effort**: Maps to the `reasoning_effort` parameter for compatible models.
*   **Tool Calling**: Converts BinAssist `ToolCall` objects into OpenAI-specific `tool_calls` JSON format `[src/services/llm_providers/openai_platform_api_provider.py:137-153]()`.

Sources: `[src/services/llm_providers/openai_platform_api_provider.py:48-125]()`

### 2. Anthropic Platform Provider
The `AnthropicPlatformApiProvider` manages Claude 3.5 Sonnet/Haiku and Claude 3 Opus models.

*   **Implementation**: Uses the `anthropic` Python SDK. It features specialized handling for "Extended Thinking" (Reasoning).
*   **Reasoning Configuration**: When `reasoning_effort` is enabled, it sets `temperature` to 1.0 (required by Anthropic) and injects the `thinking` budget into the payload `[src/services/llm_providers/anthropic_platform_api_provider.py:153-163]()`.
*   **Data Flow**:
    1.  `_prepare_messages` converts roles to Anthropic's user/assistant format.
    2.  `_extract_system_message` pulls the system prompt into a top-level parameter.
    3.  `_convert_tools_to_anthropic` maps JSON schemas to Anthropic's tool definition format.

Sources: `[src/services/llm_providers/anthropic_platform_api_provider.py:55-108]()`, `[src/services/llm_providers/anthropic_platform_api_provider.py:114-164]()`

### 3. Ollama Provider
`OllamaProvider` is designed for local inference, interacting directly with Ollama's native `/api/chat` and `/api/embed` endpoints.

*   **Implementation**: Uses `httpx` for direct REST communication. It strips `/v1` from URLs to use Ollama's native API instead of the OpenAI-compatibility layer to ensure full tool-calling support `[src/services/llm_providers/ollama_provider.py:64-68]()`.
*   **Reasoning**: Supports `gpt-oss` and other reasoning models by setting the `think` parameter in the payload `[src/services/llm_providers/ollama_provider.py:116-125]()`.
*   **Configuration**:
    *   **URL**: Typically `http://localhost:11434`.
    *   **API Key**: Not required.

Sources: `[src/services/llm_providers/ollama_provider.py:48-84]()`, `[src/services/llm_providers/ollama_provider.py:95-132]()`

### 4. LiteLLM & AWS Bedrock Provider
`LiteLLMProvider` extends `OpenAIPlatformApiProvider` to support AWS Bedrock and other enterprise providers via a LiteLLM proxy.

*   **Key Quirks**:
    *   **Bedrock Support**: Detects Bedrock models and ensures `tools=[]` is sent even when no tools are used (a Bedrock-specific requirement) `[src/services/llm_providers/litellm_provider.py:48-53]()`.
    *   **Timeouts**: Automatically uses longer retry delays (5s-15s) because Bedrock latency is often higher than direct APIs `[src/services/llm_providers/litellm_provider.py:110-112]()`.
*   **Normalization**: The `_normalize_nonstream_response` method handles cases where LiteLLM returns plain dicts instead of SDK objects `[src/services/llm_providers/litellm_provider.py:126-140]()`.

Sources: `[src/services/llm_providers/litellm_provider.py:43-118]()`

### 5. Anthropic Claude CLI Provider
The `AnthropicClaudeCliProvider` is a unique implementation that executes the `claude` command-line tool.

*   **Purpose**: Allows users to use Claude without an API key if they are already authenticated via the `claude` CLI.
*   **Implementation**: Uses `subprocess.Popen` to run CLI commands. It captures the output and simulates streaming by chunking the final text `[src/services/llm_providers/anthropic_claude_cli_provider.py:52-54]()`.
*   **MCP Integration**: It can dynamically generate a temporary MCP configuration file to allow the CLI to use the same tools configured in BinAssist `[src/services/llm_providers/anthropic_claude_cli_provider.py:84-105]()`.

Sources: `[src/services/llm_providers/anthropic_claude_cli_provider.py:45-82]()`, `[src/services/llm_providers/anthropic_claude_cli_provider.py:167-180]()`

---

## Configuration Mapping

Providers are configured via the `SettingsService`. The following table maps the UI fields in the **Settings Tab** to the internal configuration dictionary passed to the providers.

| UI Field | Internal Key | Provider Usage |
| :--- | :--- | :--- |
| Provider Name | `name` | Used for logging and selection. |
| Base URL | `url` | Endpoint for the API (e.g., `http://localhost:11434`). |
| API Key | `api_key` | Authentication header. |
| Model Name | `model` | The specific LLM identifier (e.g., `claude-3-5-sonnet-latest`). |
| Max Tokens | `max_tokens` | The hard limit for completion length. |
| Timeout | `timeout` | Network timeout in seconds. |
| Reasoning Effort | `reasoning_effort` | Controls "Thinking" mode (none, low, medium, high). |

### Provider Capability Mapping

**Provider Capability & Data Interaction**
```mermaid
classDiagram
    class BaseLLMProvider {
        +chat_completion(ChatRequest)
        +stream_chat_completion(ChatRequest)
        +get_embeddings(EmbeddingRequest)
    }

    class OllamaProvider {
        -url: "http://localhost:11434"
        -native_api: "/api/chat"
    }

    class AnthropicPlatformApiProvider {
        -api_key: str
        -thinking_budget: int
    }

    class LiteLLMProvider {
        -is_bedrock: bool
        -retry_delay: 5.0
    }

    BaseLLMProvider <|-- OllamaProvider
    BaseLLMProvider <|-- AnthropicPlatformApiProvider
    BaseLLMProvider <|-- LiteLLMProvider

    note for OllamaProvider "Local Inference\nNo API Key Required"
    note for AnthropicPlatformApiProvider "Native Thinking\nBlocks Support"
    note for LiteLLMProvider "Proxy for Bedrock\n& Enterprise APIs"
```
Sources: `[src/services/llm_providers/base_provider.py:18-45]()`, `[src/services/llm_providers/ollama_provider.py:48-60]()`, `[src/services/llm_providers/anthropic_platform_api_provider.py:55-70]()`, `[src/services/llm_providers/litellm_provider.py:43-62]()`

## Error Handling and Retries

All providers utilize the `_with_rate_limit_retry` decorator or method from `BaseLLMProvider`.

1.  **AuthenticationError**: Raised when API keys are invalid or expired.
2.  **RateLimitError**: Triggered by HTTP 429 responses. The system performs exponential backoff.
3.  **NetworkError**: Triggered by timeouts or DNS failures.
4.  **APIProviderError**: A catch-all for malformed JSON or unexpected API responses.

Sources: `[src/services/llm_providers/base_provider.py:19-21]()`, `[src/services/llm_providers/ollama_provider.py:148-151]()`, `[src/services/llm_providers/openai_platform_api_provider.py:19-21]()`

---

# Page: OAuth Authentication Flows

# OAuth Authentication Flows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/llm_providers/__init__.py](src/services/llm_providers/__init__.py)
- [src/services/llm_providers/base_provider.py](src/services/llm_providers/base_provider.py)
- [src/services/llm_providers/gemini_oauth_provider.py](src/services/llm_providers/gemini_oauth_provider.py)
- [src/services/llm_providers/oauth_callback_server.py](src/services/llm_providers/oauth_callback_server.py)
- [src/services/llm_providers/oauth_codex_utils.py](src/services/llm_providers/oauth_codex_utils.py)
- [src/services/llm_providers/oauth_utils.py](src/services/llm_providers/oauth_utils.py)
- [src/services/llm_providers/oauth_worker.py](src/services/llm_providers/oauth_worker.py)
- [src/services/llm_providers/openai_oauth_provider.py](src/services/llm_providers/openai_oauth_provider.py)
- [src/services/migrations/add_oauth_credentials.py](src/services/migrations/add_oauth_credentials.py)
- [src/services/migrations/migrate_provider_type_names.py](src/services/migrations/migrate_provider_type_names.py)

</details>



BinAssist supports OAuth-based authentication for premium LLM subscriptions, specifically targeting **OpenAI (ChatGPT Pro/Plus)** via the Codex Responses API and **Google Gemini** via the Code Assist proxy. This implementation allows users to utilize their existing consumer subscriptions for high-performance binary analysis without requiring separate enterprise API keys.

The system utilizes the **Proof Key for Code Exchange (PKCE)** flow to securely handle authentication within the Binary Ninja environment, supported by a local callback server to streamline the credential acquisition process.

## 1. Architecture Overview

The OAuth subsystem is integrated into the LLM provider factory pattern. Providers requiring OAuth inherit from `BaseLLMProvider` and implement specialized token management logic.

### Core Components
- **OAuth Workers**: `QThread`-based workers that manage the non-blocking authentication lifecycle in the background [src/services/llm_providers/oauth_worker.py:46-75]().
- **Callback Server**: `OAuthCallbackServer` is a temporary `aiohttp` web server that listens on localhost to capture authorization codes [src/services/llm_providers/oauth_callback_server.py:44-57]().
- **Utility Layers**: Provider-specific utilities (`oauth_codex_utils.py`, `oauth_gemini_utils.py`) handle PKCE generation, JWT parsing, and token exchange [src/services/llm_providers/oauth_codex_utils.py:84-135]().

### Natural Language to Code Entity Mapping: Authentication Flow
The following diagram maps the conceptual steps of the OAuth flow to the specific classes and functions responsible for execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User starts Auth"]
        B["Browser Login"]
        C["Capture Code"]
        D["Exchange Tokens"]
        E["Save Credentials"]
    end

    subgraph "Code Entity Space"
        A --> OpenAIOAuthWorker["OpenAIOAuthWorker.run()"]
        OpenAIOAuthWorker --> PKCE["generate_pkce()"]
        PKCE --> Browser["webbrowser.open()"]
        
        Browser --> B
        B --> CallbackServer["OAuthCallbackServer._handle_callback()"]
        
        CallbackServer --> C
        C --> Exchange["exchange_code_for_tokens()"]
        
        Exchange --> D
        D --> Persist["_persist_oauth_api_key()"]
        Persist --> E
    end

    style OpenAIOAuthWorker stroke-dasharray: 5 5
    style OAuthCallbackServer stroke-dasharray: 5 5
```
**Sources:** [src/services/llm_providers/oauth_worker.py:125-188](), [src/services/llm_providers/oauth_callback_server.py:44-93](), [src/services/llm_providers/oauth_codex_utils.py:84-151]()

---

## 2. OpenAI OAuth (ChatGPT Pro/Plus)

The `OpenAIOAuthProvider` implements the protocol used by the official Codex CLI. This allows BinAssist to interface with the `backend-api/codex/responses` endpoint [src/services/llm_providers/openai_oauth_provider.py:54-57]().

### Implementation Details
- **PKCE Generation**: Generates a random 32-byte verifier and a SHA-256 challenge [src/services/llm_providers/oauth_codex_utils.py:84-98]().
- **Originator Validation**: The API strictly requires the `originator` header to be set to `codex_cli_rs` [src/services/llm_providers/openai_oauth_provider.py:11-17]().
- **Account Identification**: Extracts the `chatgpt-account-id` from JWT claims to support organizational subscriptions [src/services/llm_providers/oauth_codex_utils.py:185-212]().

### Token Persistence
Credentials are stored as a JSON blob within the `api_key` field of the `llm_providers` table. This blob includes the `access_token`, `refresh_token`, and `expires_at` timestamp [src/services/llm_providers/oauth_codex_utils.py:280-300]().

**Sources:** [src/services/llm_providers/openai_oauth_provider.py:1-23](), [src/services/llm_providers/oauth_codex_utils.py:53-64]()

---

## 3. Gemini OAuth (Google Code Assist)

The `GeminiOAuthProvider` routes requests through the Google Code Assist proxy (`cloudcode-pa.googleapis.com`) [src/services/llm_providers/gemini_oauth_provider.py:65-67]().

### Token Refresh Logic
The provider automatically checks for token expiration before every request using `_ensure_valid_token()`. If expired, it uses the `refresh_token` to obtain a new `access_token` [src/services/llm_providers/gemini_oauth_provider.py:145-182]().

```python
# Logic from GeminiOAuthProvider._ensure_valid_token
if is_token_expired(self._credentials):
    tokens = await refresh_access_token(refresh_token)
    self._credentials["access_token"] = tokens["access_token"]
    self._persist_oauth_api_key(json.dumps(self._credentials))
```
[src/services/llm_providers/gemini_oauth_provider.py:154-172]()

**Sources:** [src/services/llm_providers/gemini_oauth_provider.py:3-18](), [src/services/llm_providers/gemini_oauth_provider.py:141-182]()

---

## 4. The Local Callback Server

To avoid manual copy-pasting of authorization codes, BinAssist spawns a temporary `OAuthCallbackServer`.

### Port Hunting
The server attempts to bind to a range of ports (1455-1460) to find an available slot on the user's machine [src/services/llm_providers/oauth_callback_server.py:118-143]().

### Data Flow: Capture and Signal
The following diagram illustrates how the callback server bridges the external browser environment back into the BinAssist internal state.

```mermaid
sequenceDiagram
    participant B as Browser
    participant S as OAuthCallbackServer
    participant W as OpenAIOAuthWorker
    participant DB as SettingsService

    W->>S: start()
    S-->>W: returns redirect_uri (port 1455)
    W->>B: opens auth URL
    B->>S: GET /auth/callback?code=xyz&state=abc
    Note over S: Validates state
    S->>W: resolve _result_future with {code, state}
    S-->>B: Returns 200 OK (HTML Success Page)
    W->>W: exchange_code_for_tokens()
    W->>DB: update_llm_provider(api_key=json_blob)
    W->>S: stop()
```
**Sources:** [src/services/llm_providers/oauth_callback_server.py:148-177](), [src/services/llm_providers/oauth_worker.py:136-188](), [src/services/llm_providers/base_provider.py:88-119]()

---

## 5. Credential Persistence and Migrations

OAuth credentials require structured storage. While initially stored in the `api_key` field for compatibility, the system includes migrations for dedicated credential management.

### Migration: `oauth_credentials` Table
The migration `migrate_add_oauth_credentials` creates a dedicated table to store tokens, provider names, and expiry timestamps [src/services/migrations/add_oauth_credentials.py:29-47]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `provider_name` | TEXT | Unique ID (e.g., 'openai_oauth') |
| `access_token` | TEXT | Current bearer token |
| `refresh_token` | TEXT | Token used to renew access |
| `expires_at` | REAL | Unix timestamp of expiration |

### Provider Type Rationalization
The migration `migrate_provider_type_names` ensures that legacy provider strings (like `openai_codex`) are mapped to the standard `openai_oauth` format [src/services/migrations/migrate_provider_type_names.py:40-47]().

**Sources:** [src/services/migrations/add_oauth_credentials.py:64-81](), [src/services/migrations/migrate_provider_type_names.py:87-98]()

---

# Page: GraphRAG & Semantic Analysis Engine

# GraphRAG & Semantic Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/semantic_graph_controller.py](src/controllers/semantic_graph_controller.py)
- [src/services/graphrag/models.py](src/services/graphrag/models.py)
- [src/services/graphrag/taint_analyzer.py](src/services/graphrag/taint_analyzer.py)
- [src/views/semantic_graph_tab_view.py](src/views/semantic_graph_tab_view.py)

</details>



The **GraphRAG (Graph Retrieval-Augmented Generation)** subsystem is BinAssist's core engine for transforming raw binary structures into a queryable, semantically enriched knowledge graph. It bridges the gap between low-level assembly/IL and high-level conceptual understanding by combining structural analysis from Binary Ninja with LLM-powered summarization and security-focused data flow analysis.

### System Architecture Overview

The GraphRAG pipeline operates as a multi-stage transformation process. It begins with structural extraction, proceeds to semantic enrichment, performs specialized security analysis, and finally clusters the resulting graph into logical communities.

Binary Structure to Knowledge Graph Pipeline
```mermaid
graph TD
    subgraph "Code Entity Space (Binary Ninja)"
        BV["BinaryView"]
        Funcs["Functions & MLIL"]
        Xrefs["Cross References"]
    end

    subgraph "GraphRAG Engine"
        SE["StructureExtractor"]
        SemE["SemanticExtractor"]
        TA["TaintAnalyzer"]
        CD["CommunityDetector"]
    end

    subgraph "Natural Language Space (LLM & UI)"
        LLM["LLM Provider"]
        GQE["GraphRAGQueryEngine"]
        GS["GraphStore (SQLite)"]
    end

    BV --> SE
    Funcs --> SE
    Xrefs --> SE

    SE -->|"Structural Edges"| GS
    GS --> SemE
    SemE <-->|"Summarization"| LLM
    SemE -->|"Semantic Edges"| GS
    
    GS --> TA
    TA -->|"Security Edges"| GS
    
    GS --> CD
    CD -->|"Community Edges"| GS
    
    GS <--> GQE
    GQE <-->|"Semantic Search"| LLM
```
Sources: [src/services/graphrag/graphrag_service.py:15-60](), [src/controllers/semantic_graph_controller.py:35-50]()

---

### Core Components

#### 4.1 Graph Store & Data Model
The `GraphStore` manages the persistence of the Binary Knowledge Graph within the `analysis.db` SQLite database. It utilizes a 4-level semantic hierarchy—ranging from `FUNCTION` (Level 0) to `BINARY` (Level 2)—and categorizes relationships into Structural, Semantic, Security, and Community edges. The store includes an FTS5 virtual table for rapid full-text searching of decompiled code and LLM-generated summaries.

For details, see [Graph Store & Data Model](#4.1).

Sources: [src/services/graphrag/models.py:8-79](), [src/services/graphrag/graph_store.py:20-50]()

#### 4.2 Structure & Semantic Extraction
The `StructureExtractor` maps the physical reality of the binary (call graphs, thunks, and xrefs) into the graph schema. Once the structure is established, the `SemanticExtractor` iterates through functions to generate high-level summaries using the configured LLM. This process populates the `llm_summary` field and creates `SIMILAR_PURPOSE` or `DEPENDS_ON` edges based on functional logic.

For details, see [Structure & Semantic Extraction](#4.2).

Sources: [src/services/graphrag/graphrag_service.py:110-145](), [src/services/graphrag/models.py:103-117]()

#### 4.3 Security Analysis: Taint & Network Flow
The engine performs automated security auditing via the `TaintAnalyzer` and `NetworkFlowAnalyzer`. It identifies "sources" (e.g., `recv`, `read`) and "sinks" (e.g., `system`, `memcpy`) to find potential vulnerability paths. These paths are materialized in the graph as `TAINT_FLOWS_TO` and `VULNERABLE_VIA` edges, allowing the LLM to reason about reachability and attack surface.

For details, see [Security Analysis: Taint & Network Flow](#4.3).

Sources: [src/services/graphrag/taint_analyzer.py:40-82](), [src/services/graphrag/taint_analyzer.py:92-115]()

#### 4.4 Community Detection & Query Engine
To handle large binaries, the `CommunityDetector` uses the Leiden/Label Propagation algorithm to group related functions into `MODULE` or `COMMUNITY` nodes. The `GraphRAGQueryEngine` then uses these groupings to provide context-aware answers. It can answer complex questions like "What is the overall purpose of the network subsystem?" by traversing the hierarchy rather than just looking at individual functions.

For details, see [Community Detection & Query Engine](#4.4).

Sources: [src/services/graphrag/community_detector.py:15-40](), [src/services/graphrag/query_engine.py:20-60]()

---

### Integration with UI

The `SemanticGraphTabView` provides a visual interface for the GraphRAG engine, allowing users to trigger reindexing, view N-hop neighborhoods of the current function, and search the graph using semantic queries.

UI to Engine Mapping
```mermaid
graph LR
    subgraph "SemanticGraphTabView (UI)"
        List["List View"]
        Graph["Visual Graph"]
        Search["Search View"]
    end

    subgraph "Controllers & Services"
        SGC["SemanticGraphController"]
        GRS["GraphRAGService"]
        GQE["GraphRAGQueryEngine"]
    end

    List -->|"navigate_requested"| SGC
    Graph -->|"visual_refresh_requested"| SGC
    Search -->|"search_query_requested"| SGC
    
    SGC --> GRS
    SGC --> GQE
```
Sources: [src/views/semantic_graph_tab_view.py:43-60](), [src/controllers/semantic_graph_controller.py:54-71]()

---

# Page: Graph Store & Data Model

# Graph Store & Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/analysis_db_service.py](src/services/analysis_db_service.py)
- [src/services/graphrag/graph_store.py](src/services/graphrag/graph_store.py)
- [src/services/graphrag/models.py](src/services/graphrag/models.py)

</details>



The **Graph Store** is the persistence layer for the BinAssist Knowledge Graph. It bridges the gap between the raw structural analysis provided by Binary Ninja and the high-level semantic insights generated by LLMs. It utilizes a SQLite-backed architecture to store nodes and edges, providing full-text search (FTS5) capabilities, batch processing for performance, and a stale-tracking mechanism to manage the lifecycle of analysis data.

### Graph Data Architecture

BinAssist represents binary analysis as a multi-layered graph. The data model is centered around two primary entities: `GraphNode` and `GraphEdge`.

#### Node Hierarchy
The graph uses a 4-level semantic hierarchy to organize information [src/services/graphrag/models.py:12-17]():
*   **Level 0 (FUNCTION/EXTERNAL/THUNK):** The finest granularity, containing decompiled code, disassembly, and LLM-generated summaries [src/services/graphrag/models.py:53-54]().
*   **Level 1 (MODULE/COMMUNITY):** Mid-level groupings detected via the Leiden algorithm or logical subsystems [src/services/graphrag/models.py:55-56]().
*   **Level 2 (BINARY):** The coarsest level, representing the overall binary summary and attack surface [src/services/graphrag/models.py:57-58]().

#### Edge Classifications
Edges define the relationships between nodes and are categorized into four groups [src/services/graphrag/models.py:74-79]():
1.  **STRUCTURAL:** Direct call graphs and cross-references from Binary Ninja (`CALLS`, `CONTAINS`, `REFERENCES`) [src/services/graphrag/models.py:85-95]().
2.  **SEMANTIC:** LLM-inferred relationships (`SIMILAR_PURPOSE`, `DEPENDS_ON`) [src/services/graphrag/models.py:106-116]().
3.  **SECURITY:** Derived from taint analysis and vulnerability scanning (`TAINT_FLOWS_TO`, `VULNERABLE_VIA`) [src/services/graphrag/models.py:122-137]().
4.  **COMMUNITY:** Clustering relationships (`BELONGS_TO_COMMUNITY`) [src/services/graphrag/models.py:143-147]().

**Sources:** [src/services/graphrag/models.py:8-192]()

---

### Data Model to Code Mapping

The following diagram illustrates how natural language concepts in the Knowledge Graph map to specific Python classes and SQLite tables within the `AnalysisDBService`.

**Natural Language to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Function["Function Entity"]
        CallRel["Call Relationship"]
        Comm["Community/Module"]
        FTS["Full Text Search"]
    end

    subgraph "Code Entity Space (analysis.db)"
        GN["GraphNode (Class)"]
        GE["GraphEdge (Class)"]
        GNT["graph_nodes (Table)"]
        GET["graph_edges (Table)"]
        FTS5["node_fts (Virtual Table)"]
    end

    Function --> GN
    GN --> GNT
    CallRel --> GE
    GE --> GET
    Comm --> GN
    FTS --> FTS5
```
**Sources:** [src/services/graphrag/models.py:195-235](), [src/services/analysis_db_service.py:157-205]()

---

### GraphStore Implementation

The `GraphStore` class [src/services/graphrag/graph_store.py:30]() manages the interaction with the `AnalysisDBService`. It handles the conversion between Python dataclasses and SQLite rows, ensuring thread safety and data integrity.

#### Persistence and Schema
The underlying storage is `analysis.db`, managed by `AnalysisDBService`. The schema for nodes includes extensive metadata for both structural and semantic analysis:

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | TEXT | UUID for the node |
| `binary_id` | TEXT | Hash of the binary (BuildID/PDB GUID) |
| `address` | INTEGER | Virtual address in the binary |
| `llm_summary` | TEXT | Semantic summary generated by LLM |
| `security_flags` | TEXT | JSON list of identified risks |
| `is_stale` | INTEGER | Boolean flag for out-of-date analysis |

**Sources:** [src/services/analysis_db_service.py:157-186](), [src/services/graphrag/graph_store.py:97-128]()

#### Batch Processing & Deduplication
To handle large binaries with thousands of functions, `GraphStore` implements a batching mechanism [src/services/graphrag/graph_store.py:38-40]().
*   **Node Cache:** A thread-safe dictionary `_node_cache` [src/services/graphrag/graph_store.py:44-45]() maps `(binary_hash, address)` to `node_id` to prevent duplicate entries during high-speed ingestion.
*   **Batch Queues:** Nodes and edges are queued and flushed in chunks (default 100) to minimize disk I/O overhead [src/services/graphrag/graph_store.py:27]().

**Sources:** [src/services/graphrag/graph_store.py:26-46]()

---

### Data Flow: Analysis to Persistence

This diagram shows the flow of data from the Binary Ninja `BinaryView` through the extraction services into the `GraphStore`.

**Data Flow Pipeline**
```mermaid
sequenceDiagram
    participant BV as BinaryView (Binary Ninja)
    participant SE as StructureExtractor
    participant GS as GraphStore
    participant DB as AnalysisDBService (analysis.db)

    BV->>SE: Extract Call Graph
    SE->>GS: add_node_to_batch(GraphNode)
    SE->>GS: add_edge_to_batch(source, target)
    Note over GS: Reaches DEFAULT_BATCH_SIZE
    GS->>DB: execute_many("INSERT INTO graph_nodes...")
    GS->>DB: execute_many("INSERT INTO graph_edges...")
    DB-->>GS: Commit Transaction
```
**Sources:** [src/services/graphrag/graph_store.py:27](), [src/services/graphrag/graph_store.py:174-200](), [src/services/analysis_db_service.py:82-88]()

---

### Advanced Storage Features

#### FTS5 Virtual Table
BinAssist utilizes SQLite's **FTS5** extension to enable rapid semantic searching. The `node_fts` virtual table indexes the `name`, `signature`, `llm_summary`, and `decompiled_code` columns [src/services/analysis_db_service.py:214-220](). This allows the `GraphRAGQueryEngine` to perform keyword searches across the entire knowledge base.

#### The `is_stale` Lifecycle
Analysis data can become outdated if a user renames a function or if the underlying binary is modified.
*   **Stale Marking:** When changes are detected, the `is_stale` flag is set to `1` [src/services/analysis_db_service.py:184]().
*   **Lifecycle:** The `GraphStore` tracks `created_at` and `updated_at` timestamps in milliseconds [src/services/graphrag/graph_store.py:81-82](). Nodes marked as stale are prioritized for re-analysis by the `SemanticExtractor`.

#### Community Storage
Communities (clusters of related functions) are stored as nodes of type `COMMUNITY` or `MODULE` [src/services/graphrag/models.py:29-35](). These nodes do not have a single address but are linked to their member functions via `BELONGS_TO_COMMUNITY` edges [src/services/graphrag/models.py:143-144](). This hierarchical structure allows the LLM to zoom in and out of different abstraction levels during a `GraphRAG` query.

**Sources:** [src/services/analysis_db_service.py:157-220](), [src/services/graphrag/graph_store.py:81-128](), [src/services/graphrag/models.py:8-148]()

---

# Page: Structure & Semantic Extraction

# Structure & Semantic Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/binary_context_service.py](src/services/binary_context_service.py)
- [src/services/function_summary_service.py](src/services/function_summary_service.py)
- [src/services/graphrag/extraction_prompts.py](src/services/graphrag/extraction_prompts.py)
- [src/services/graphrag/function_signature_generator.py](src/services/graphrag/function_signature_generator.py)
- [src/services/graphrag/query_engine.py](src/services/graphrag/query_engine.py)
- [src/services/graphrag/semantic_extractor.py](src/services/graphrag/semantic_extractor.py)
- [src/services/graphrag/structure_extractor.py](src/services/graphrag/structure_extractor.py)
- [src/views/semantic_graph/manual_analysis_panel.py](src/views/semantic_graph/manual_analysis_panel.py)

</details>



The **Structure & Semantic Extraction** pipeline is responsible for transforming raw binary data from Binary Ninja into a semantically enriched knowledge graph. This process occurs in two distinct phases: a high-speed structural extraction that maps the call graph and security features, followed by an LLM-driven semantic analysis that generates natural language summaries for every function.

## Extraction Pipeline Overview

The extraction process is orchestrated to maintain UI responsiveness while populating the `GraphStore`. It bridges the **Code Entity Space** (addresses, IL, call graphs) and the **Natural Language Space** (summaries, categories, security risk descriptions).

### Data Flow Diagram
This diagram illustrates how code entities from the `BinaryView` are processed by various extractors and stored as `GraphNode` and `GraphEdge` entities.

**Extraction Logic Flow**
```mermaid
graph TD
    subgraph "Code Entity Space (Binary Ninja)"
        BV["BinaryView"]
        Func["Function Object"]
        IL["HLIL / Assembly"]
    end

    subgraph "Extraction Engine"
        SE["StructureExtractor"]
        SGE["FunctionSignatureGenerator"]
        SFE["SecurityFeatureExtractor"]
        SME["SemanticExtractor"]
        FSS["FunctionSummaryService"]
    end

    subgraph "Graph Store (SQLite)"
        GN["GraphNode (FUNCTION)"]
        GE["GraphEdge (CALLS)"]
        FTS["FTS5 Search Index"]
    end

    BV -->|Iterate Functions| SE
    SE -->|Generate Masked Sig| SGE
    SE -->|Extract IO/Net APIs| SFE
    SE -->|Create Structural Node| GN
    SE -->|Map Callers/Callees| GE
    
    GN -->|Stale Node| SME
    SME -->|Request Prompt| FSS
    FSS -->|RAG/MCP Context| LLM["LLM Provider"]
    LLM -->|Summary/Category| SME
    SME -->|Update Node| GN
    GN -->|Trigger| FTS
```
Sources: `src/services/graphrag/structure_extractor.py:42-53`(), `src/services/graphrag/semantic_extractor.py:65-109`(), `src/services/graphrag/function_summary_service.py:29-36`()

---

## StructureExtractor

The `StructureExtractor` class performs the initial "fast" pass of the binary. It is designed to index thousands of functions in seconds by avoiding heavy LLM calls or complex decompilation during the first phase.

### Key Responsibilities
- **Node Creation**: Creates `GraphNode` entries for every function, storing basic metadata like `address`, `name`, and `signature` [src/services/graphrag/structure_extractor.py:55-67]().
- **Relationship Mapping**: Iterates through `function.callees` and `function.callers` to create `GraphEdge` entries with `EdgeType.CALLS` [src/services/graphrag/structure_extractor.py:96-138]().
- **Security Flagging**: Uses the `SecurityFeatureExtractor` to identify functions using risky APIs (Network, File IO) and marks them with `security_flags` [src/services/graphrag/structure_extractor.py:74-84]().
- **Vulnerability Propagation**: If a callee is marked as risky, the caller is automatically tagged with `CALLS_VULNERABLE_FUNCTION` [src/services/graphrag/structure_extractor.py:125-137]().

Sources: `src/services/graphrag/structure_extractor.py:39-167`()

---

## FunctionSignatureGenerator

To identify similar functions across different binaries or re-indexings, the `BinaryNinjaFunctionSignatureGenerator` creates a canonical masked-prefix signature.

### Masking Logic
The generator reads up to 64 bytes of instruction data [src/services/graphrag/function_signature_generator.py:10](). It applies masking to ensure signatures remain stable despite minor offset changes:
1. **Branch Masking**: All bytes after the first byte of branch-like instructions (e.g., `jmp`, `call`, `b`) are replaced with `?` [src/services/graphrag/function_signature_generator.py:69-72]().
2. **Operand Masking**: Instructions involving memory references, absolute addresses, or displacements (e.g., `rip`, `ptr`, `0x`) have their trailing 4 bytes masked [src/services/graphrag/function_signature_generator.py:74-77](), [src/services/graphrag/function_signature_generator.py:91-111]().

Sources: `src/services/graphrag/function_signature_generator.py:7-45`()

---

## SemanticExtractor & LLM Integration

The `SemanticExtractor` handles the "slow" pass, enriching the graph with LLM-generated insights. It processes "stale" nodes—those that have structural data but no summary [src/services/graphrag/semantic_extractor.py:82-83]().

### Prompt Generation Hierarchy
The extractor uses a tiered approach to generate prompts:
1. **Unified Path**: It first attempts to use `FunctionSummaryService.generate_full_query()`. This ensures that semantic extraction uses the same high-quality prompts as the "Explain" tab, including RAG (Retrieval-Augmented Generation) and MCP (Model Context Protocol) context if enabled [src/services/graphrag/semantic_extractor.py:161-171]().
2. **Legacy Path**: If the service is unavailable, it falls back to `extraction_prompts.py`, which uses a complexity-based template [src/services/graphrag/semantic_extractor.py:178-181]().

### Complexity Analysis
Before prompting the LLM, the system analyzes the function's code to determine the appropriate summary depth. The `analyze_complexity` function calculates a score based on line count, branches (`if`, `switch`), loops (`for`, `while`), and call density [src/services/graphrag/extraction_prompts.py:22-44]().

| Level | Criteria (Score) | LLM Guidance |
| :--- | :--- | :--- |
| **Simple** | Score < 2 | Concise summary (2-4 sentences) |
| **Moderate** | Score 2-3 | Detailed summary (1-2 paragraphs) |
| **Complex** | Score 4-5 | Thorough summary (2-3 paragraphs) |
| **Very Complex**| Score >= 6 | Multi-paragraph summary covering all paths |

Sources: `src/services/graphrag/semantic_extractor.py:111-151`(), `src/services/graphrag/extraction_prompts.py:46-62`()

---

## Semantic Query Engine

Once extracted, the semantic data is queried via the `GraphRAGQueryEngine`. This engine bridges the gap between the structured graph and the user's natural language queries.

### Semantic Search vs. Structure Context
The engine provides a `get_semantic_analysis` method that returns a unified view of a function's code and its LLM-derived meaning.

**Semantic Context Mapping**
```mermaid
classDiagram
    class GraphRAGQueryEngine {
        +get_semantic_analysis(address)
        +search_semantic(query)
        +get_call_context(address)
    }
    class SemanticResult {
        +String name
        +String summary
        +String category
        +List security_flags
        +List callers
        +List callees
    }
    GraphRAGQueryEngine ..> SemanticResult : returns
    SemanticResult --|> GraphNode : derived from
```

### Key Query Functions
- **search_semantic**: Performs a full-text search against the `llm_summary` and `name` fields using the FTS5 index [src/services/graphrag/query_engine.py:54-64]().
- **get_call_context**: Retrieves a recursive list of callers and callees up to a specified depth, including their LLM summaries to provide "semantic data flow" context [src/services/graphrag/query_engine.py:115-146]().
- **get_similar_functions**: Identifies related functions using three heuristics: shared callers, shared callees, and FTS keyword matching [src/services/graphrag/query_engine.py:66-113]().

Sources: `src/services/graphrag/query_engine.py:9-52`(), `src/services/graphrag/query_engine.py:115-146`()

---

# Page: Security Analysis: Taint & Network Flow

# Security Analysis: Taint & Network Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/semantic_graph_controller.py](src/controllers/semantic_graph_controller.py)
- [src/services/graphrag/__init__.py](src/services/graphrag/__init__.py)
- [src/services/graphrag/graphrag_service.py](src/services/graphrag/graphrag_service.py)
- [src/services/graphrag/network_flow_analyzer.py](src/services/graphrag/network_flow_analyzer.py)
- [src/services/graphrag/security_feature_extractor.py](src/services/graphrag/security_feature_extractor.py)
- [src/services/graphrag/security_features.py](src/services/graphrag/security_features.py)
- [src/services/graphrag/taint_analyzer.py](src/services/graphrag/taint_analyzer.py)
- [src/views/semantic_graph/__init__.py](src/views/semantic_graph/__init__.py)
- [src/views/semantic_graph_tab_view.py](src/views/semantic_graph_tab_view.py)

</details>



The Security Analysis engine in BinAssist provides automated discovery of potential vulnerabilities and data movement patterns within a binary. By leveraging the GraphRAG structure, it identifies data paths between untrusted sources and dangerous sinks, categorizes function behaviors using a feature-based scoring system, and maps the high-level network protocol flow.

## Taint Analysis Engine

The `TaintAnalyzer` is responsible for identifying source-to-sink data flows. It uses a graph-based approach to find paths from functions that ingest external data (Sources) to functions that perform sensitive operations (Sinks) [src/services/graphrag/taint_analyzer.py:37-38]().

### Taint Sources and Sinks
The analyzer maintains predefined sets of API names categorized by their security impact:
*   **Taint Sources**: Functions like `recv`, `read`, `getc`, and `getenv` that introduce external data [src/services/graphrag/taint_analyzer.py:40-49]().
*   **Taint Sinks**: Functions like `strcpy`, `system`, `memcpy`, and `sqlite3_exec` that are susceptible to misuse (e.g., overflows, injections) [src/services/graphrag/taint_analyzer.py:51-64]().

### Path Finding Implementation
The analyzer performs a Depth-First Search (DFS) starting from identified source nodes to find paths to sink nodes within a `MAX_PATH_LENGTH` of 10 hops [src/services/graphrag/taint_analyzer.py:38-38](), [src/services/graphrag/taint_analyzer.py:117-135]().

**Taint Path Extraction Workflow**
```mermaid
graph TD
    subgraph "Source Discovery"
        S1["Check Security Flags"]
        S2["Check Network/File APIs"]
        S3["Normalize Function Names"]
    end

    subgraph "Pathfinding (DFS)"
        P1["Stack: [SourceNode]"]
        P2["Pop Node & Path"]
        P3["Check if Sink"]
        P4["Get Neighbors (CALLS)"]
    end

    S1 --> P1
    S2 --> P1
    S3 --> P1
    P1 --> P2
    P2 --> P3
    P3 -- "No" --> P4
    P4 -- "Next Hop" --> P1
    P3 -- "Yes" --> E1["Create TAINT_FLOWS_TO Edge"]
    E1 --> E2["Create VULNERABLE_VIA Edge"]

    style S1 stroke-dasharray: 5 5
```
Sources: `[src/services/graphrag/taint_analyzer.py:92-135]()`, `[src/services/graphrag/taint_analyzer.py:166-190]()`

### Taint Graph Edges
When a path is found, the analyzer enriches the graph with two specialized edge types:
1.  `TAINT_FLOWS_TO`: Represents a step-by-step propagation of data between adjacent functions in the call graph [src/services/graphrag/taint_analyzer.py:145-155]().
2.  `VULNERABLE_VIA`: A direct edge connecting a source to a sink, highlighting a complete vulnerability chain [src/services/graphrag/taint_analyzer.py:157-164]().

## Security Feature Extraction

The `SecurityFeatureExtractor` analyzes individual functions to determine their "Security Profile." This is used to populate `GraphNode` attributes like `security_flags`, `network_apis`, and `risk_level` [src/services/graphrag/security_feature_extractor.py:22-23]().

### Feature Classification
The extractor uses the `SecurityFeatures` dataclass to aggregate findings [src/services/graphrag/security_features.py:8-20](). It identifies:
*   **Network APIs**: Sockets, SSL/TLS, and HTTP operations [src/services/graphrag/security_feature_extractor.py:30-87]().
*   **File I/O APIs**: File descriptors, stream I/O, and directory manipulation [src/services/graphrag/security_feature_extractor.py:89-142]().
*   **Dangerous Functions**: Mapped to specific risk types like `BUFFER_OVERFLOW_RISK` or `COMMAND_INJECTION_RISK` [src/services/graphrag/taint_analyzer.py:74-82]().

### Activity Profiling and Risk Assignment
Based on the collected APIs, the system calculates an `activity_profile` and assigns a `risk_level` (e.g., CRITICAL, HIGH, MEDIUM, LOW) [src/services/graphrag/security_features.py:125-220]().

| Profile | Trigger Condition |
| :--- | :--- |
| `NETWORK_SERVER` | Presence of `listen`, `accept`, or `WSAAccept` [src/services/graphrag/security_features.py:133-140]() |
| `CRYPTO_CIPHER` | Presence of both encryption and decryption APIs [src/services/graphrag/security_features.py:178-179]() |
| `FILE_DELETER` | Presence of `unlink`, `remove`, or `DeleteFile` [src/services/graphrag/security_features.py:168-169]() |

Sources: `[src/services/graphrag/security_features.py:125-186]()`

## Network Flow Analysis

The `NetworkFlowAnalyzer` maps how data enters and exits the binary relative to its entry points. Unlike Taint Analysis which tracks data between specific functions, Network Flow identifies the high-level relationship between the binary's entry points and its network surface [src/services/graphrag/network_flow_analyzer.py:53-62]().

### Analysis Logic
1.  **Node Discovery**: Identifies functions calling `NETWORK_SEND_APIS` (e.g., `send`, `SSL_write`) and `NETWORK_RECV_APIS` (e.g., `recv`, `InternetReadFile`) [src/services/graphrag/network_flow_analyzer.py:67-97]().
2.  **Entry Point Identification**: Searches for standard entry points like `main`, `DllMain`, or `WinMain` [src/services/graphrag/network_flow_analyzer.py:100-107]().
3.  **Edge Creation**:
    *   `NETWORK_SEND`: Created from an entry point to a function that eventually sends data [src/services/graphrag/network_flow_analyzer.py:60-61]().
    *   `NETWORK_RECV`: Created from a function that receives data back to its callers [src/services/graphrag/network_flow_analyzer.py:61-62]().

## UI Integration

Security analysis results are visualized in the **Semantic Graph Tab**. The `SemanticGraphController` manages the execution of these analyzers through background worker threads to ensure UI responsiveness [src/controllers/semantic_graph_controller.py:47-48]().

**Security Analysis Orchestration**
```mermaid
graph LR
    subgraph "View: SemanticGraphTabView"
        V1["Security Analysis Button"]
        V2["Network Flow Button"]
    end

    subgraph "Controller: SemanticGraphController"
        C1["handle_security_analysis()"]
        C2["handle_network_flow_analysis()"]
    end

    subgraph "Workers"
        W1["SecurityWorker"]
        W2["NetworkWorker"]
    end

    subgraph "Services"
        S1["TaintAnalyzer"]
        S2["NetworkFlowAnalyzer"]
    end

    V1 -- "Signal" --> C1
    V2 -- "Signal" --> C2
    C1 --> W1
    C2 --> W2
    W1 -- "find_taint_paths()" --> S1
    W2 -- "analyze()" --> S2
```
Sources: `[src/controllers/semantic_graph_controller.py:58-60]()`, `[src/views/semantic_graph_tab_view.py:48-49]()`, `[src/controllers/semantic_graph_controller.py:328-360]()`

### Display in Visual Graph
Edges generated by these analyzers are rendered in the `SemanticGraphGraphView`. Users can toggle visibility for `TAINT_FLOWS_TO`, `VULNERABLE_VIA`, `NETWORK_SEND`, and `NETWORK_RECV` edge types to inspect the security posture of the binary [src/controllers/semantic_graph_controller.py:119-120](), [src/views/semantic_graph_tab_view.py:57-58]().

---

# Page: Community Detection & Query Engine

# Community Detection & Query Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/graphrag/community_detector.py](src/services/graphrag/community_detector.py)
- [src/services/graphrag/graphrag_tools.py](src/services/graphrag/graphrag_tools.py)
- [src/services/graphrag/query_engine.py](src/services/graphrag/query_engine.py)
- [src/services/graphrag/semantic_extractor.py](src/services/graphrag/semantic_extractor.py)
- [src/services/llm_providers/oauth_gemini_utils.py](src/services/llm_providers/oauth_gemini_utils.py)

</details>



The **Community Detection and Query Engine** represents the final stage of the GraphRAG pipeline in BinAssist. While previous stages focus on extracting individual function semantics and call structures, this subsystem clusters functions into logical "communities" and provides an interface for the LLM to perform high-level reasoning over the binary's architecture.

## Community Detection (Label Propagation)

The `CommunityDetector` class implements a clustering algorithm to group related functions based on their call relationships. This allows the system to identify functional modules (e.g., "Network Stack", "Crypto Library") even when symbols are stripped.

### Label Propagation Algorithm
The detector uses an iterative **Label Propagation** algorithm [src/services/graphrag/community_detector.py:57-66]():
1.  **Initialization**: Each node starts with a unique label (its own node ID) [src/services/graphrag/community_detector.py:174-176]().
2.  **Propagation**: In each iteration, every node adopts the most frequent label among its neighbors in the undirected call graph [src/services/graphrag/community_detector.py:178-183]().
3.  **Convergence**: The process continues until labels stabilize or the maximum iteration count (default 100) is reached [src/services/graphrag/community_detector.py:126-141]().
4.  **Refinement**: Small communities below a threshold (`min_size`) are merged into larger ones to prevent over-segmentation [src/services/graphrag/community_detector.py:146-146]().

### Purpose Inference
Once communities are formed, the detector attempts to infer a "purpose" for each group by analyzing keywords in the function names and LLM summaries within that community [src/services/graphrag/community_detector.py:31-54]().

| Purpose Category | Keywords / Symbols |
| :--- | :--- |
| **Network** | `socket`, `connect`, `send`, `recv`, `http`, `WSA` |
| **Crypto** | `aes`, `sha`, `crypt`, `rsa`, `cipher`, `hmac` |
| **Memory** | `malloc`, `free`, `heap`, `VirtualAlloc`, `mmap` |
| **File I/O** | `fopen`, `ReadFile`, `CreateFile`, `fseek` |

**Sources:** [src/services/graphrag/community_detector.py:1-54](), [src/services/graphrag/community_detector.py:57-152]()

---

## GraphRAG Query Engine

The `GraphRAGQueryEngine` serves as the primary interface for retrieving structured knowledge from the `GraphStore`. It bridges the gap between raw graph data and the natural language context required by the LLM.

### Key Retrieval Functions
*   **`get_semantic_analysis(address)`**: Returns a comprehensive dictionary containing the LLM summary, security flags, category, and a list of callers/callees for a specific function [src/services/graphrag/query_engine.py:14-52]().
*   **`search_semantic(query, limit)`**: Executes a full-text search (FTS5) against the `llm_summary` and `name` fields of nodes [src/services/graphrag/query_engine.py:54-64]().
*   **`get_call_context(address, depth, direction)`**: Traverses the graph to a specified depth to provide a "neighborhood" view of a function's interactions [src/services/graphrag/query_engine.py:115-146]().
*   **`get_similar_functions(address)`**: Identifies related functions using three heuristics: shared callers, shared callees, and FTS similarity of their summaries [src/services/graphrag/query_engine.py:66-113]().

### Data Flow: Code to Semantic Space
The following diagram illustrates how raw Binary Ninja entities are transformed into semantic nodes and then queried.

**Code to Semantic Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space (Binary Ninja)"
        BN_Func["binaryninja.Function"]
        BN_Addr["0x401234"]
        BN_HLIL["High Level IL"]
    end

    subgraph "Semantic Graph Space (Analysis DB)"
        GN["GraphNode (FUNCTION)"]
        GE["GraphEdge (CALLS)"]
        GC["GraphCommunity"]
    end

    subgraph "Natural Language Space (LLM)"
        Summary["'This function parses HTTP headers...'"]
        Vuln["'Buffer Overflow Vulnerability'"]
    end

    BN_Func -->|StructureExtractor| GN
    BN_HLIL -->|SemanticExtractor| Summary
    Summary -->|CommunityDetector| GC
    GN -->|GraphRAGQueryEngine| Summary
    Summary -->|ga_record_vulnerability| Vuln
```
**Sources:** [src/services/graphrag/query_engine.py:9-52](), [src/services/graphrag/semantic_extractor.py:38-109](), [src/services/graphrag/graphrag_tools.py:47-87]()

---

## GraphRAG Tools

BinAssist exposes the Query Engine capabilities to the LLM via a set of 9 tools (3 Write, 6 Read). These tools allow the `ReActOrchestrator` to autonomously investigate the binary.

### Tool Categories

#### 1. Write Tools (Knowledge Augmentation)
These tools allow the LLM to record its findings back into the `GraphStore`, enriching the graph for future queries.
*   **`ga_record_vulnerability`**: Records a discovered vulnerability, adding flags and propagating `CALLS_VULNERABLE` edges to callers [src/services/graphrag/graphrag_tools.py:49-87]().
*   **`ga_add_security_flag`**: Attaches custom flags like `HANDLES_USER_INPUT` or `CRYPTO_OPERATION` [src/services/graphrag/graphrag_tools.py:89-113]().
*   **`ga_create_edge`**: Establishes non-structural relationships such as `SIMILAR_PURPOSE` or `TAINT_FLOWS_TO` [src/services/graphrag/graphrag_tools.py:115-158]().

#### 2. Read Tools (Discovery)
*   **`ga_search_semantic`**: FTS search over function summaries [src/services/graphrag/graphrag_tools.py:181-190]().
*   **`ga_get_call_context`**: Explores call hierarchies [src/services/graphrag/query_engine.py:115-117]().
*   **`ga_get_community_info`**: Retrieves information about a function's neighbors in its detected community [src/services/graphrag/community_detector.py:57-59]().

### LLM Tool Interaction Flow
This diagram shows how the LLM uses `GraphRAGTools` to transition from a high-level query to specific code analysis.

**LLM Tool Execution Pipeline**
```mermaid
sequenceDiagram
    participant LLM as LLM (ReAct Agent)
    participant GT as GraphRAGTools
    participant QE as GraphRAGQueryEngine
    participant GS as GraphStore

    LLM->>GT: ga_search_semantic("AES decryption")
    GT->>QE: search_semantic("AES decryption")
    QE->>GS: FTS5 Query (graph_nodes)
    GS-->>QE: [0x401000, 0x402500]
    QE-->>GT: List[FunctionResults]
    GT-->>LLM: "Found 2 functions related to AES..."
    
    LLM->>GT: ga_get_call_context(0x401000)
    GT->>QE: get_call_context(0x401000)
    QE->>GS: Get Callers/Callees
    GS-->>QE: {callers: [main], callees: [set_key]}
    QE-->>GT: Context Data
    GT-->>LLM: "0x401000 is called by main..."
```
**Sources:** [src/services/graphrag/graphrag_tools.py:1-20](), [src/services/graphrag/query_engine.py:54-64](), [src/services/graphrag/query_engine.py:115-146]()

---

## Semantic Extraction Pipeline

The `SemanticExtractor` orchestrates the population of the graph with LLM-generated summaries.

1.  **Stale Node Identification**: It queries the `GraphStore` for nodes marked `is_stale` or missing summaries [src/services/graphrag/semantic_extractor.py:82-83]().
2.  **Context Assembly**: For each node, it gathers decompiled code (HLIL) and disassembly via `BinaryContextService` [src/services/graphrag/semantic_extractor.py:117-122]().
3.  **Prompt Generation**: It uses the `FunctionSummaryService` to generate a prompt that includes the code and any existing RAG or MCP context [src/services/graphrag/semantic_extractor.py:160-171]().
4.  **LLM Call & Update**: The LLM's response is parsed to extract a functional `category` and the summary is saved to the node, clearing the `is_stale` flag [src/services/graphrag/semantic_extractor.py:143-150]().

**Sources:** [src/services/graphrag/semantic_extractor.py:38-151](), [src/services/graphrag/semantic_extractor.py:153-176]()

---

# Page: ReAct Autonomous Agent

# ReAct Autonomous Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/query_controller.py](src/controllers/query_controller.py)
- [src/services/react/__init__.py](src/services/react/__init__.py)
- [src/services/react/react_orchestrator.py](src/services/react/react_orchestrator.py)

</details>



The **ReAct Autonomous Agent** in BinAssist implements a "Reasoning + Acting" framework that allows the LLM to perform multi-turn, goal-oriented investigations within a binary. Unlike simple chat interactions, the ReAct agent can autonomously plan a sequence of actions, execute tools via the **Model Context Protocol (MCP)**, observe the results, and refine its strategy until an objective is met.

The agent is designed to bridge the gap between high-level natural language queries (e.g., "Find where this binary handles network authentication and check for buffer overflows") and the low-level execution of analysis tools.

### High-Level Architecture

The ReAct system is built around a centralized orchestrator that manages a stateful investigation loop. It maintains a persistent memory of findings and a dynamic task list to ensure progress toward the user's objective.

Investigation Workflow Overview:
1.  **Planning Phase**: The agent decomposes the user's objective into a structured `TodoList`.
2.  **Investigation Loop**: A cyclic process of reasoning (selecting a task), acting (calling tools), and observing (caching findings).
3.  **Synthesis Phase**: The agent aggregates all accumulated findings into a final response.

#### Natural Language to Code Entity Mapping
The following diagram illustrates how the `ReActOrchestrator` translates high-level user intent into specific code-level tool executions and state updates.

**ReAct Logic Flow**
```mermaid
graph TD
    User["User Objective (Natural Language)"] --> Orchestrator["ReActOrchestrator [src/services/react/react_orchestrator.py]"]
    
    subgraph "Reasoning Space"
        Orchestrator --> Planner["ReActPlanningThread [src/controllers/react_thread.py]"]
        Planner --> Todo["TodoListManager [src/services/react/todo_list_manager.py]"]
    end
    
    subgraph "Acting Space (Code Entity Space)"
        Orchestrator --> ToolExec["MCPToolOrchestrator [src/services/mcp_tool_orchestrator.py]"]
        ToolExec --> BN_API["Binary Ninja API / MCP Tools"]
    end
    
    subgraph "Memory & Observation"
        BN_API --> Findings["FindingsCache [src/services/react/findings_cache.py]"]
        Findings --> Orchestrator
    end
    
    Orchestrator --> Synthesis["Final Synthesis"]
    Synthesis --> UI["Query Tab Transcript"]
```
**Sources:** [src/services/react/react_orchestrator.py:40-97](), [src/controllers/react_thread.py:10-15](), [src/services/react/todo_list_manager.py:10-20]()

---

### Core Components

The ReAct framework relies on several specialized services to manage the complexity of autonomous execution:

| Component | Responsibility |
| :--- | :--- |
| `ReActOrchestrator` | The central engine managing the lifecycle (Plan → Investigate → Synthesize). [src/services/react/react_orchestrator.py:40-46]() |
| `TodoListManager` | Maintains a list of tasks, their completion status, and priority. [src/services/react/todo_list_manager.py:10-15]() |
| `FindingsCache` | Stores structured knowledge discovered during tool execution to prevent redundant work. [src/services/react/findings_cache.py:10-15]() |
| `ContextWindowManager` | Monitors token usage and prunes conversation history to prevent LLM context overflow. [src/services/react/react_orchestrator.py:78-85]() |
| `ReActOrchestratorThread` | A `QThread` wrapper that runs the orchestrator without blocking the Binary Ninja UI. [src/controllers/react_thread.py:130-140]() |

**Sources:** [src/services/react/react_orchestrator.py:68-85](), [src/controllers/react_thread.py:130-145]()

---

### The Investigation Lifecycle

The agent operates in a structured lifecycle managed by `ReActOrchestrator.analyze()`. This method coordinates the transition between different states of the investigation.

**Orchestration State Machine**
```mermaid
stateDiagram-v2
    [*] --> Planning: objective_received
    Planning --> InvestigationLoop: plan_approved
    
    state InvestigationLoop {
        [*] --> Reasoning: get_next_task
        Reasoning --> Acting: tool_call_generated
        Acting --> Observing: tool_output_received
        Observing --> Reasoning: update_todos_and_findings
    }
    
    InvestigationLoop --> Synthesis: all_tasks_done_OR_max_iterations
    InvestigationLoop --> Synthesis: objective_met
    
    Synthesis --> [*]
```
**Sources:** [src/services/react/react_orchestrator.py:131-220]()

#### Key Features of the Lifecycle:
*   **Self-Reflection**: After each tool execution, the agent evaluates if the findings change the overall plan.
*   **Context Management**: The `ContextWindowManager` ensures that long investigations (which can generate massive tool outputs) do not exceed the model's `context_limit_tokens`. [src/services/react/react_orchestrator.py:78-85]()
*   **Orphaned Tool Cleanup**: If a process is cancelled or fails, the orchestrator cleans up the conversation history to ensure it remains valid for future turns. [src/services/react/react_orchestrator.py:103-113]()

---

### Integration with MCP Tools

The ReAct agent does not have hardcoded binary analysis logic. Instead, it interacts with the binary via the **Model Context Protocol (MCP)**. The `MCPToolOrchestrator` provides the LLM with a standardized set of tools (e.g., `get_function_info`, `search_symbols`, `read_memory`).

For details on how tools are executed and approved, see [MCP Tool Orchestration & Approval](#6.2).

---

### Detailed Documentation

For more specific technical details on the ReAct implementation, refer to the following child pages:

#### [ReAct Orchestrator & Lifecycle](#5.1)
Deep dive into the `analyze()` method, the three-phase lifecycle, multi-turn tool calling, self-reflection logic, and how the agent handles dynamic task budget extensions and context window pruning.

#### [Todo List, Findings Cache & Thread Integration](#5.2)
Detailed look at `TodoListManager` (adaptive task tracking), `FindingsCache` (knowledge accumulation), and the threading model (`ReActOrchestratorThread`) that integrates the agent into the Binary Ninja UI and `QueryController`.

**Sources:** [src/controllers/query_controller.py:33-35](), [src/services/react/react_orchestrator.py:40-97]()

---

# Page: ReAct Orchestrator & Lifecycle

# ReAct Orchestrator & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/context_window_manager.py](src/services/context_window_manager.py)
- [src/services/models/context_models.py](src/services/models/context_models.py)
- [src/services/models/react_models.py](src/services/models/react_models.py)
- [src/services/react/react_orchestrator.py](src/services/react/react_orchestrator.py)
- [src/services/react/react_prompts.py](src/services/react/react_prompts.py)

</details>



The `ReActOrchestrator` is the central engine for autonomous investigation within BinAssist. It implements a **Reasoning and Acting (ReAct)** framework, allowing the LLM to systematically explore a binary by planning tasks, executing MCP tools, reflecting on findings, and synthesizing a final answer. Unlike standard chat, the orchestrator manages a stateful lifecycle that persists across multiple turns and handles complex context constraints.

## 1. The Three-Phase Lifecycle

The core of the orchestrator is the `analyze()` method [src/services/react/react_orchestrator.py:131-235](), which governs the transition between three distinct phases: Planning, Investigation, and Synthesis.

### 1.1 Phase 1: Planning
In this phase, the orchestrator defines the scope of work. It can either use an `approved_plan` provided by the `QueryController` (if the user has already reviewed a plan) or generate a new one using `_run_planning()` [src/services/react/react_orchestrator.py:237-270]().
*   **Prompting**: Uses `ReActPrompts.get_planning_prompt()` [src/services/react/react_prompts.py:29-54]().
*   **State**: The `TodoListManager` is initialized with a list of 3-5 actionable steps [src/services/react/react_orchestrator.py:162-168]().

### 1.2 Phase 2: Investigation Loop
This is a multi-turn loop where the agent performs the actual analysis. Each iteration consists of:
1.  **Tool Execution**: The LLM selects and calls MCP tools to gather data (e.g., reading IL, searching for strings).
2.  **Finding Accumulation**: Results are summarized and stored in the `FindingsCache` [src/services/react/react_orchestrator.py:69-69]().
3.  **Self-Reflection**: The agent evaluates its progress using `_run_reflection()` [src/services/react/react_orchestrator.py:440-512](). It decides whether to `CONTINUE` or if it is `READY` to synthesize.
4.  **Dynamic Budgeting**: The loop continues until `all_complete()` is true or the `max_iterations` limit is reached [src/services/react/react_orchestrator.py:178-184]().

### 1.3 Phase 3: Synthesis
Once the investigation is complete or the budget is exhausted, `_run_synthesis()` [src/services/react/react_orchestrator.py:514-555]() is called.
*   **Prompting**: Uses `ReActPrompts.get_synthesis_prompt()` [src/services/react/react_prompts.py:126-149]().
*   **Output**: Produces a final `ReActResult` containing the comprehensive answer and a list of all `Finding` objects discovered during the process [src/services/models/react_models.py:61-70]().

### Lifecycle Data Flow
This diagram illustrates how the `ReActOrchestrator` moves between natural language objectives and the internal state machines.

```mermaid
graph TD
    subgraph "Natural Language Space"
        OBJ["Objective (User Question)"]
        ANS["Final Synthesis (Markdown)"]
    end

    subgraph "ReActOrchestrator Lifecycle"
        PLAN["_run_planning()"]
        LOOP["Investigation Loop"]
        REFL["_run_reflection()"]
        SYNT["_run_synthesis()"]
    end

    subgraph "Code Entity Space"
        TLM["TodoListManager"]
        FCH["FindingsCache"]
        CWM["ContextWindowManager"]
        MCP["MCPToolOrchestrator"]
    end

    OBJ --> PLAN
    PLAN --> TLM
    TLM --> LOOP
    LOOP --> MCP
    MCP --> FCH
    FCH --> REFL
    REFL -- "CONTINUE" --> LOOP
    REFL -- "READY" --> SYNT
    SYNT --> ANS
    
    LOOP -.-> CWM
```
**Sources:** [src/services/react/react_orchestrator.py:131-235](), [src/services/react/react_prompts.py:11-150](), [src/services/models/react_models.py:23-82]()

---

## 2. Multi-Turn Tool Calling & Orchestration

The orchestrator does not execute tools directly; it delegates to the `MCPToolOrchestrator`. 

### Tool Execution Flow
1.  **Request**: The orchestrator sends a `ChatRequest` including the current `todo_manager` status and `findings` [src/services/react/react_orchestrator.py:284-315]().
2.  **Call**: The LLM returns one or more `ToolCall` objects.
3.  **Execution**: The orchestrator iterates through these calls, invoking `mcp_orchestrator.execute_tool()` [src/services/react/react_orchestrator.py:349-354]().
4.  **Feedback**: `ToolResult` objects are appended to the `conversation_history`.

### Orphaned Tool Call Cleanup
To prevent API errors from malformed conversation histories (e.g., a tool call without a corresponding result due to a crash or cancellation), the orchestrator runs `_cleanup_orphaned_tool_calls()` [src/services/react/react_orchestrator.py:103-130](). This utilizes `ContextWindowManager._validate_and_fix_tool_pairs()` to ensure every `tool_use` block has a matching `tool_result` [src/services/context_window_manager.py:154-162]().

**Sources:** [src/services/react/react_orchestrator.py:330-400](), [src/services/context_window_manager.py:154-162]()

---

## 3. Context Window Management

Long-running investigations can easily exceed the token limits of LLM providers. The `ContextWindowManager` [src/services/context_window_manager.py:43-92]() provides a safety layer.

### Management Strategy
| Feature | Implementation |
| :--- | :--- |
| **Threshold Trigger** | Compression triggers when usage hits a configured percentage (default 75%) of the limit [src/services/models/context_models.py:21-21](). |
| **Tool Truncation** | Individual tool results exceeding `max_tool_result_tokens` are truncated before being added to history [src/services/context_window_manager.py:202-225](). |
| **Summarization** | Older parts of the conversation are summarized by the LLM to reclaim space while preserving "Important discoveries" and "Key addresses" [src/services/context_window_manager.py:64-77](). |
| **Coherence Preservation** | The manager ensures at least `min_recent_tool_pairs` (default 2) are kept in full detail to maintain immediate context for the agent [src/services/models/context_models.py:27-27](). |

```mermaid
graph LR
    subgraph "ContextWindowManager Lifecycle"
        START["check_and_manage()"]
        VAL["_validate_and_fix_tool_pairs()"]
        COUNT["_count_tokens()"]
        COMP["_compress_history()"]
        TRUNC["_emergency_truncate()"]
    end

    START --> VAL
    VAL --> COUNT
    COUNT -- "> Threshold" --> COMP
    COMP -- "Still > Limit" --> TRUNC
    COUNT -- "< Threshold" --> END["Return History"]
    TRUNC --> END
    COMP --> END
```
**Sources:** [src/services/context_window_manager.py:136-201](), [src/services/models/context_models.py:14-43]()

---

## 4. Self-Reflection & Dynamic Adaptation

A unique feature of the `ReActOrchestrator` is its ability to modify its own plan mid-investigation via `_run_reflection()` [src/services/react/react_orchestrator.py:440-512]().

The LLM is prompted to provide a structured response containing:
*   **Assessment**: A progress review.
*   **Plan Updates**: Instructions to `ADD` or `REMOVE` tasks from the `TodoListManager` [src/services/react/react_prompts.py:108-111]().
*   **Decision**: `READY` (to synthesize) or `CONTINUE` (to keep investigating) [src/services/react/react_prompts.py:112-112]().

If the agent finds that a task is more complex than expected, it can dynamically extend its "task budget" by adding new todos, which the `TodoListManager` integrates into the UI in real-time.

**Sources:** [src/services/react/react_orchestrator.py:470-500](), [src/services/react/react_prompts.py:89-123]()

---

# Page: Todo List, Findings Cache & Thread Integration

# Todo List, Findings Cache & Thread Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/query_controller.py](src/controllers/query_controller.py)
- [src/controllers/react_thread.py](src/controllers/react_thread.py)
- [src/services/react/findings_cache.py](src/services/react/findings_cache.py)
- [src/services/react/todo_list_manager.py](src/services/react/todo_list_manager.py)

</details>



This page details the mechanisms used by the ReAct agent to maintain state, track progress, and integrate with the Binary Ninja UI. It covers the management of investigation steps via the `TodoListManager`, the accumulation of knowledge through the `FindingsCache`, and the threading architecture that enables asynchronous execution without blocking the user interface.

## TodoListManager: Adaptive Task Tracking

The `TodoListManager` is responsible for parsing, tracking, and formatting the agent's internal "To-Do" list. This list is dynamically generated by the LLM during the **Planning Phase** and can be updated as the investigation progresses.

### Task Lifecycle and State
Tasks are represented as `Todo` objects [src/services/react/todo_list_manager.py:13]() which transition through states defined in the `TodoStatus` enum: `PENDING`, `IN_PROGRESS`, and `COMPLETE` [src/services/react/todo_list_manager.py:77-106]().

### Implementation Details
*   **LLM Parsing**: The manager uses regular expressions to extract tasks from LLM responses, supporting markdown checkboxes (`- [ ]`), numbered lists (`1.`), and bullet points [src/services/react/todo_list_manager.py:35-68]().
*   **Prompt Injection**: It provides a `format_for_prompt()` method that converts the current list into a markdown checklist for the LLM's system context, using markers like `[x]` for complete and `[->]` for in-progress tasks [src/services/react/todo_list_manager.py:159-181]().
*   **Tool Tracking**: It records which tools were used to address specific tasks via `add_tool_used()` [src/services/react/todo_list_manager.py:107-112]().

### Todo List Data Flow
The following diagram illustrates how the `TodoListManager` bridges the gap between the LLM's natural language planning and the structured tracking of investigation steps.

**Diagram: Todo List Lifecycle**
```mermaid
graph TD
    subgraph "Natural Language Space"
        LLM_PLAN["LLM Planning Response (Markdown)"]
    end

    subgraph "Code Entity Space"
        TLM["TodoListManager [src/services/react/todo_list_manager.py]"]
        TODO_OBJ["Todo Object [src/services/models/react_models.py]"]
        TRANSCRIPT["TranscriptService [src/services/transcript_service.py]"]
    end

    LLM_PLAN -->|initialize_from_llm_response| TLM
    TLM -->|creates| TODO_OBJ
    TODO_OBJ -->|mark_in_progress| TLM
    TODO_OBJ -->|mark_complete| TLM
    TLM -->|to_transcript_snapshot| TRANSCRIPT
    TLM -->|format_for_prompt| LLM_PROMPT["LLM System Context"]
```
**Sources:** [src/services/react/todo_list_manager.py:29-181](), [src/services/models/react_models.py:1-20]()

---

## FindingsCache: Knowledge Accumulation

The `FindingsCache` serves as the short-term memory for the ReAct agent. It stores "facts" discovered during tool execution and summaries of each iteration.

### Relevance Scoring
The cache implements a heuristic scoring system to prioritize information:
*   **High Relevance (Score 9)**: Keywords like "vulnerability", "overflow", "rce", and "memory corruption" [src/services/react/findings_cache.py:33-39]().
*   **Medium Relevance (Score 6)**: Structural keywords like "function", "xref", "pointer", and "struct" [src/services/react/findings_cache.py:41-45]().
*   **Low Relevance (Score 3)**: General output that doesn't match specific heuristics [src/services/react/findings_cache.py:110]().

### Knowledge Synthesis
During the **Synthesis Phase**, the orchestrator calls `format_detailed()`, which aggregates all findings and iteration summaries (up to 2000 characters per summary) to provide the LLM with a comprehensive history of the investigation [src/services/react/findings_cache.py:144-160]().

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **Extraction** | Heuristically extracts facts from raw tool output strings. | [src/services/react/findings_cache.py:70-105]() |
| **Relevance** | Clamps scores between 1-10 based on security/reversing keywords. | [src/services/react/findings_cache.py:107-118]() |
| **Injection** | Sorts findings by relevance for inclusion in the next iteration's prompt. | [src/services/react/findings_cache.py:119-142]() |

**Sources:** [src/services/react/findings_cache.py:29-179](), [src/services/models/react_models.py:21-40]()

---

## Thread Integration & Orchestration

To keep the Binary Ninja UI responsive, the ReAct agent runs within `QThread` wrappers. The `QueryController` manages these threads and routes signals between the background processes and the UI components.

### ReActOrchestratorThread
This class wraps the `ReActOrchestrator` and handles the asynchronous `asyncio` event loop required for LLM communication [src/controllers/react_thread.py:31-50]().

*   **Signals**: It exposes numerous signals (e.g., `iteration_started`, `finding_discovered`, `todos_updated`) that the UI uses to update the `TranscriptService` and the `StreamingMarkdownBrowser` [src/controllers/react_thread.py:40-49]().
*   **Cancellation**: Supports graceful termination via `cancel()`, which propagates the signal down to the orchestrator and the underlying LLM provider [src/controllers/react_thread.py:85-91]().

### QueryController Integration
The `QueryController` acts as the central hub. When a user initiates a ReAct query:
1.  It prepares the `ReActConfig` and `initial_context` [src/controllers/query_controller.py:1-50]().
2.  It instantiates the `ReActOrchestratorThread` [src/controllers/query_controller.py:33]().
3.  It connects the thread's signals to local handlers that update the UI state and transcript [src/controllers/react_thread.py:127-134]().

**Diagram: Threading and Signal Flow**
```mermaid
sequenceDiagram
    participant UI as QueryTab (UI)
    participant QC as QueryController [src/controllers/query_controller.py]
    participant ROT as ReActOrchestratorThread [src/controllers/react_thread.py]
    participant RO as ReActOrchestrator [src/services/react/react_orchestrator.py]

    UI->>QC: on_query_submitted(text)
    QC->>ROT: start()
    ROT->>RO: analyze(objective)
    
    loop Investigation Loop
        RO->>ROT: on_finding(finding)
        ROT-->>QC: finding_discovered.emit(finding)
        QC->>UI: update_transcript(finding)
        
        RO->>ROT: on_todos_updated(snapshot)
        ROT-->>QC: todos_updated.emit(snapshot)
        QC->>UI: update_todo_panel(snapshot)
    end
    
    RO->>ROT: return ReActResult
    ROT-->>QC: analysis_complete.emit(result)
    QC->>UI: show_final_answer(result)
```

### LLMQueryThread
While `ReActOrchestratorThread` handles the autonomous loop, the `LLMQueryThread` is used for standard chat interactions and the initial **Planning Phase** [src/controllers/query_controller.py:52-81](). It supports streaming chunks via the `response_chunk` signal and detects tool calls in the LLM response [src/controllers/query_controller.py:54-57]().

**Sources:** [src/controllers/query_controller.py:52-156](), [src/controllers/react_thread.py:31-178]()

---

# Page: MCP (Model Context Protocol) Integration

# MCP (Model Context Protocol) Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [src/services/mcp_client.py](src/services/mcp_client.py)
- [src/services/mcp_client_service.py](src/services/mcp_client_service.py)
- [src/services/mcp_connection_manager.py](src/services/mcp_connection_manager.py)
- [src/services/mcp_exceptions.py](src/services/mcp_exceptions.py)
- [src/services/mcp_tool_orchestrator.py](src/services/mcp_tool_orchestrator.py)
- [src/services/models/mcp_models.py](src/services/models/mcp_models.py)

</details>



The **Model Context Protocol (MCP)** integration in BinAssist provides a standardized way to extend the Large Language Model's (LLM) capabilities by connecting to external and internal tool servers. This architecture allows the LLM to perform actions beyond text generation, such as querying the binary analysis graph, searching documentation, or interacting with the local file system and network via third-party MCP servers.

## Architectural Overview

The MCP subsystem follows a service-oriented architecture, where a central service manages multiple connections to various MCP servers. These servers can be local processes (Stdio) or remote services (SSE/Streamable HTTP).

### Component Relationship Diagram
This diagram illustrates how the MCP services bridge the "Natural Language Space" (LLM tool calls) to the "Code Entity Space" (specific tool implementations and server connections).

**MCP System Orchestration**
```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        [LLM_Tool_Call] --> |"JSON Tool Request"| [MCPToolOrchestrator]
    end

    subgraph "Service Layer"
        [MCPToolOrchestrator] --> |"Route"| [MCPClientService]
        [MCPConnectionManager] --> |"Lazy Init"| [MCPClientService]
        [MCPClientService] --> |"Manage"| [MCPConnection]
    end

    subgraph "Code Entity Space (Transports)"
        [MCPConnection] --> |"stdio_client"| [Local_Process_Server]
        [MCPConnection] --> |"sse_client"| [Remote_SSE_Server]
        [MCPConnection] --> |"streamablehttp_client"| [HTTP_Server]
    end

    [MCPToolOrchestrator] -.-> |"Inject Context"| [BinaryContextService]
    [MCPClientService] -.-> |"Config"| [SettingsService]
```
Sources: [src/services/mcp_client_service.py:59-102](), [src/services/mcp_tool_orchestrator.py:43-52](), [src/services/mcp_connection_manager.py:52-60]()

## Core Components

### MCP Client Service & Connection Management
The `MCPClientService` is a singleton that manages the lifecycle of all MCP server connections. It handles loading configurations from the `SettingsService`, maintaining connection health, and providing a unified interface for tool discovery across all active servers.

*   **Transport Support**: Supports `stdio`, `sse`, and `streamablehttp` transports via the official MCP Python SDK.
*   **Lazy Initialization**: Connections are typically established only when required by the user (e.g., when enabling MCP in the Query Tab).
*   **Health Monitoring**: Periodically checks connection status to ensure tools remain available during long-running agent tasks.

For details, see [MCP Client Service & Connection Management](#6.1).

Sources: [src/services/mcp_client_service.py:69-102](), [src/services/mcp_client.py:74-110](), [src/services/models/mcp_models.py:21-25]()

### MCP Tool Orchestration & Approval
The `MCPToolOrchestrator` is responsible for routing tool calls generated by the LLM to the correct MCP server. It also handles the conversion of MCP tool schemas into the OpenAI function-calling format expected by the LLM providers.

*   **Tool Routing**: Maps tool names back to their originating server using an internal `_tool_server_map`.
*   **Context Injection**: Automatically injects binary context (like current function address or architecture) into tool arguments if the tool schema requires it.
*   **Approval Workflow**: Interfaces with the `ToolApprovalService` to ensure high-risk tools (e.g., shell execution) require explicit user consent.

For details, see [MCP Tool Orchestration & Approval](#6.2).

Sources: [src/services/mcp_tool_orchestrator.py:43-52](), [src/services/mcp_tool_orchestrator.py:106-146](), [src/services/mcp_connection_manager.py:80-130]()

## Integration with Internal Tools

While MCP is primarily used for external extensions, BinAssist treats its own internal analysis capabilities (like GraphRAG) as virtual MCP tools. This allows the LLM to use the same interface for both local binary analysis and external API calls.

**Internal vs. External Tool Mapping**
| Tool Category | Implementation Entity | Transport |
| :--- | :--- | :--- |
| **GraphRAG Tools** | `execute_graphrag_tool` | Internal Function Call |
| **Document Search** | `execute_document_chat_tool` | Internal Function Call |
| **Third-Party Tools** | `MCPConnection` | Stdio / SSE / HTTP |

**Tool Execution Flow**
```mermaid
sequenceDiagram
    participant LLM as "LLM Provider"
    participant ORCH as "MCPToolOrchestrator"
    participant MGR as "MCPConnectionManager"
    participant SVC as "MCPClientService"
    participant CONN as "MCPConnection"

    LLM->>ORCH: ToolCall (name="search_graph", args={...})
    ORCH->>MGR: get_available_tools_for_llm()
    MGR->>SVC: get_available_tools()
    SVC-->>ORCH: List[MCPTool]
    
    ORCH->>SVC: execute_tool(request)
    SVC->>CONN: session.call_tool(name, arguments)
    CONN-->>SVC: ToolResult
    SVC-->>ORCH: MCPToolExecutionResult
    ORCH-->>LLM: ToolResult (formatted for LLM)
```
Sources: [src/services/mcp_tool_orchestrator.py:162-187](), [src/services/mcp_connection_manager.py:80-130](), [src/services/mcp_client.py:218-240]()

## Configuration and Persistence

MCP server configurations (URLs, commands, environment variables) are stored in the `settings.db` via the `SettingsService`.

*   **Server Config**: Defined by `MCPServerConfig`, which includes fields for transport type, URLs, and subprocess arguments.
*   **Persistence**: Handled by `MCPClientService.save_configuration()`, which serializes server metadata into JSON for storage.

Sources: [src/services/models/mcp_models.py:29-45](), [src/services/mcp_client_service.py:159-173]()

---

# Page: MCP Client Service & Connection Management

# MCP Client Service & Connection Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [src/services/mcp_client.py](src/services/mcp_client.py)
- [src/services/mcp_client_service.py](src/services/mcp_client_service.py)
- [src/services/models/mcp_models.py](src/services/models/mcp_models.py)

</details>



The Model Context Protocol (MCP) integration in BinAssist enables the LLM to interact with external tools and resources through a standardized interface. This system is managed by the `MCPClientService`, a singleton that orchestrates multiple `MCPConnection` instances, handles asynchronous lifecycle events within Binary Ninja's threaded environment, and provides health monitoring for connected servers.

### System Architecture Overview

The MCP integration follows a layered approach where the `MCPClientService` acts as the high-level manager for the `MCPConnection` objects, which in turn wrap the official MCP Python SDK transports.

#### Code Entity Space to System Architecture
The following diagram maps the logical system components to their specific code implementations.

**MCP Component Mapping**
```mermaid
graph TD
    subgraph "Service Layer"
        Service["MCPClientService"]
        Settings["SettingsService"]
    end

    subgraph "Connection Layer"
        Conn["MCPConnection"]
        Transport["MCP SDK Transports"]
    end

    subgraph "Data Models"
        MConfig["MCPServerConfig"]
        MTool["MCPTool"]
        MStatus["MCPConnectionStatus"]
    end

    Service -->|"manages"| Conn
    Service -->|"persists via"| Settings
    Conn -->|"uses"| Transport
    Conn -->|"stores"| MTool
    MConfig -->|"configures"| Conn
    Conn -->|"reports"| MStatus
```
Sources: `[src/services/mcp_client_service.py:59-102]()`, `[src/services/mcp_client.py:74-89]()`, `[src/services/models/mcp_models.py:13-35]()`

---

### MCPClientService

The `MCPClientService` is a singleton class responsible for the global state of MCP integrations [src/services/mcp_client_service.py:72-78](). It bridges the gap between the synchronous Binary Ninja UI/Plugin environment and the asynchronous `asyncio` requirements of the MCP SDK.

#### Key Responsibilities
*   **Configuration Management**: Loading and saving server definitions from the `SettingsService` [src/services/mcp_client_service.py:108-157]().
*   **Connection Lifecycle**: Initializing, connecting, and gracefully shutting down connections to multiple servers [src/services/mcp_client_service.py:250-310]().
*   **Health Monitoring**: Periodically checking the status of active connections to ensure they haven't timed out or crashed [src/services/mcp_client_service.py:488-530]().
*   **Thread Safety**: Using `threading.RLock` and `threading.Lock` to ensure safe access to connection dictionaries across different plugin threads [src/services/mcp_client_service.py:90-94]().

#### Asyncio Bridge
Because Binary Ninja operates primarily with a synchronous API and QThreads, the `MCPClientService` maintains an internal `asyncio` event loop. It uses `concurrent.futures` and `anyio` (where available) to execute async MCP commands from synchronous contexts [src/services/mcp_client_service.py:10-20]().

---

### MCPConnection & Transports

Each `MCPConnection` object represents a session with a specific MCP server [src/services/mcp_client.py:74-77](). It abstracts the complexity of the three supported transport types.

| Transport Type | Code Entity | Description |
| :--- | :--- | :--- |
| **SSE** | `sse_client` | Server-Sent Events for remote web-based MCP servers [src/services/mcp_client.py:48-53](). |
| **Stdio** | `stdio_client` | Local process communication via standard input/output [src/services/mcp_client.py:63-71](). |
| **Streamable HTTP** | `streamablehttp_client` | HTTP-based streaming transport [src/services/mcp_client.py:55-61](). |

#### Connection Lifecycle Flow
The connection process involves establishing the transport, initializing the `ClientSession`, and discovering capabilities.

**MCP Connection Sequence**
```mermaid
sequenceDiagram
    participant S as MCPClientService
    participant C as MCPConnection
    participant SDK as MCP Python SDK
    participant SRV as MCP Server

    S->>C: connect()
    C->>SDK: transport_client(config.url/command)
    SDK->>SRV: Establish Connection
    SRV-->>SDK: Connected
    C->>SDK: ClientSession(read, write)
    C->>SDK: session.initialize()
    SDK->>SRV: initialize request
    SRV-->>SDK: capabilities response
    C->>C: _discover_capabilities()
    C->>SDK: list_tools() / list_resources()
    C-->>S: Connection Success
```
Sources: `[src/services/mcp_client.py:90-115]()`, `[src/services/mcp_client.py:171-210]()`, `[src/services/mcp_client.py:328-360]()`

---

### Capability Discovery & Tool Execution

Once connected, the `MCPConnection` queries the server for its available tools and resources [src/services/mcp_client.py:328-335]().

#### Data Models
*   **MCPTool**: Represents a function the LLM can call. It includes a `to_llm_format()` method that converts the tool schema into the OpenAI/Anthropic function calling format [src/services/models/mcp_models.py:105-129]().
*   **MCPResource**: Represents data (like logs or files) that can be read by the LLM [src/services/models/mcp_models.py:146-152]().

#### Fresh-Connection Fallback
To ensure reliability, the `MCPClientService` implements a fallback mechanism. If a tool execution fails due to a connection error, the service attempts to reconnect and retry the operation once before reporting a failure to the orchestrator [src/services/mcp_client_service.py:420-450]().

---

### Implementation Details

#### Stdio Error Handling
On Windows and within Binary Ninja's environment, `stderr` redirection for subprocesses can be problematic. `MCPConnection` includes a specialized `_get_stdio_errlog` method to find a valid file descriptor for the `stdio` server's error logs, falling back to `os.devnull` if necessary to prevent the plugin from hanging [src/services/mcp_client.py:157-169]().

#### Health Monitor Logic
The health monitor runs periodically (default 60 seconds) [src/services/mcp_client_service.py:100](). It checks the `status` of each connection. If a connection is marked as `CONNECTED` but the underlying transport has failed, it updates the status to `FAILED`, allowing the UI and the tool orchestrator to react accordingly [src/services/mcp_client_service.py:488-510]().

**Health Check Logic**
```mermaid
graph TD
    Start["Health Check Trigger"] --> Loop["For each Connection in _managed_connections"]
    Loop --> Check["is_connected property?"]
    Check -- "No" --> Next["Skip"]
    Check -- "Yes" --> Ping["session.list_tools(limit=1)"]
    Ping -- "Success" --> UpdateTime["Update _last_health_check"]
    Ping -- "Failure" --> SetFailed["status = MCPConnectionStatus.FAILED"]
    SetFailed --> Next
    UpdateTime --> Next
```
Sources: `[src/services/mcp_client_service.py:488-530]()`, `[src/services/models/mcp_models.py:177-180]()`

#### Configuration Persistence
The `MCPServerConfig` objects are converted to/from dictionaries for storage in the `settings.db` via the `SettingsService` [src/services/mcp_client_service.py:108-144](). Supported fields include `command`, `args`, `env`, and `cwd` for local servers, and `url` and `headers` for remote ones [src/services/models/mcp_models.py:29-45]().

Sources: `[src/services/mcp_client_service.py:1-102]()`, `[src/services/mcp_client.py:1-115]()`, `[src/services/models/mcp_models.py:1-200]()`

---

# Page: MCP Tool Orchestration & Approval

# MCP Tool Orchestration & Approval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/mcp_connection_manager.py](src/services/mcp_connection_manager.py)
- [src/services/mcp_tool_orchestrator.py](src/services/mcp_tool_orchestrator.py)
- [src/services/models/transcript_models.py](src/services/models/transcript_models.py)
- [src/services/tool_approval_service.py](src/services/tool_approval_service.py)

</details>



The MCP Tool Orchestration and Approval system provides the execution and governance layer for Model Context Protocol (MCP) tools within BinAssist. It manages the lifecycle of tool discovery, routing calls to appropriate servers, enforcing safety via a risk-based approval pipeline, and formatting tool definitions for Large Language Model (LLM) consumption.

## Tool Orchestration Architecture

The `MCPToolOrchestrator` [src/services/mcp_tool_orchestrator.py:43-52]() acts as the central router for all tool-related activities. It bridges the gap between the LLM's intent (expressed as `ToolCall` objects) and the physical execution on either local internal services or remote MCP servers.

### Key Components

| Component | Responsibility |
| :--- | :--- |
| `MCPToolOrchestrator` | Routes calls, handles concurrent execution, and aggregates results. |
| `MCPConnectionManager` | Manages lazy initialization and caching of tool definitions. |
| `ToolApprovalService` | Classifies tools into risk tiers and manages user permissions. |
| `MCPClientService` | Provides the underlying transport for external MCP servers. |

### Tool Execution Flow

The orchestrator utilizes a `ThreadPoolExecutor` to handle multiple tool calls concurrently, which is critical for the ReAct agent's investigation loops.

```mermaid
sequenceDiagram
    participant LLM as "LLM Provider"
    participant ORCH as "MCPToolOrchestrator"
    participant APPR as "ToolApprovalService"
    participant MCP as "MCPClientService"
    participant GRAG as "GraphRAG / Internal Tools"

    LLM->>ORCH: execute_tool_calls(tool_calls)
    loop For Each ToolCall
        ORCH->>APPR: request_approval(chat_id, tool_name, args)
        alt Approved (Read-only or Granted)
            APPR-->>ORCH: ApprovalOutcome(approved=True)
            alt External MCP Tool
                ORCH->>MCP: execute_tool(server, name, args)
                MCP-->>ORCH: Tool Result
            else Internal Tool
                ORCH->>GRAG: execute_graphrag_tool(name, args)
                GRAG-->>ORCH: Tool Result
            end
        else Pending/Denied
            APPR-->>ORCH: ApprovalOutcome(approved=False)
            ORCH-->>LLM: "Action requires user approval"
        end
    end
    ORCH-->>LLM: List[ToolResult]
```
Sources: [src/services/mcp_tool_orchestrator.py:162-187](), [src/services/tool_approval_service.py:68-102](), [src/services/mcp_connection_manager.py:80-129]()

## Tool Discovery & Formatting

Tools are exposed to the LLM using the OpenAI function calling schema. The `MCPConnectionManager` performs lazy initialization [src/services/mcp_connection_manager.py:131-140](), ensuring MCP servers are only contacted when the user enables tool usage in the UI.

### Tool Categorization
BinAssist merges tools from three distinct sources into a single list for the LLM:
1.  **External MCP Tools**: Discovered via connected MCP servers [src/services/mcp_connection_manager.py:101-108]().
2.  **GraphRAG Tools**: Internal tools for semantic binary analysis [src/services/mcp_connection_manager.py:117-117]().
3.  **Document Chat**: Internal RAG tools for querying ingested documentation [src/services/mcp_connection_manager.py:120-120]().

### Schema Conversion
The orchestrator converts `MCPTool` definitions into the `type: function` format required by LLM providers [src/services/mcp_tool_orchestrator.py:106-146](). It maps MCP JSON schemas to OpenAI parameters, ensuring `required` fields and `properties` are preserved.

Sources: [src/services/mcp_tool_orchestrator.py:64-100](), [src/services/mcp_connection_manager.py:52-60]()

## Tool Approval & Risk Tiers

The `ToolApprovalService` [src/services/tool_approval_service.py:38-43]() implements a gatekeeper pattern to prevent autonomous agents from performing destructive or sensitive actions without explicit user consent.

### Risk Classification
Tools are classified into tiers based on their name and source using `classify()` [src/services/tool_approval_service.py:55-66]():

| Tier | Logic | Examples |
| :--- | :--- | :--- |
| `READ_ONLY` | Keywords like "get", "list", "read", "search". | `list_functions`, `read_memory` |
| `MUTATING` | Keywords like "rename", "patch", "set", "update". | `rename_function`, `set_comment` |
| `EXTERNAL` | Keywords like "push", "network", "upload". | `symgraph_push` |
| `UNKNOWN` | Fallback for unrecognized patterns. | Custom MCP tools |

### Approval Decisions
When a non-read-only tool is called, the system generates an `ApprovalRequest` [src/services/models/transcript_models.py:68-79](). Users can provide three types of decisions [src/services/tool_approval_service.py:40-42]():
*   **Allow Once**: The specific tool call is executed; subsequent calls require new approval.
*   **Allow Session**: A `BNChatApprovalGrants` entry is created in the analysis database [src/services/tool_approval_service.py:142-156](), allowing the tool for the duration of the chat.
*   **Deny**: The tool execution is aborted, and a failure message is returned to the LLM.

Sources: [src/services/tool_approval_service.py:25-30](), [src/services/tool_approval_service.py:114-126]()

## Implementation Detail: Orchestration Loop

The system prevents infinite tool-calling loops and handles timeouts to maintain UI responsiveness.

```mermaid
classDiagram
    class MCPToolOrchestrator {
        -Dict tool_server_map
        -float _tool_timeout
        +execute_tool_calls(List tool_calls)
        -_execute_single_tool_call(ToolCall)
        -_convert_mcp_tool_to_llm_format(mcp_tool)
    }
    class ToolApprovalService {
        -Dict _pending_by_request
        +classify(tool_name, tool_source)
        +request_approval(chat_id, tool_name)
        +resolve_pending(request_id, decision)
    }
    class MCPConnectionManager {
        -ConnectionState _state
        +ensure_connections()
        +get_available_tools_for_llm()
    }

    MCPToolOrchestrator --> ToolApprovalService : checks permissions
    MCPToolOrchestrator --> MCPConnectionManager : retrieves tools
    MCPConnectionManager --> MCPClientService : transport
```

### Context Injection
The orchestrator can inject Binary Ninja context (like current address or function) into tool arguments if the tool schema requires it, using the `BinaryContextService` [src/services/mcp_tool_orchestrator.py:56-56]().

### Error Handling
If a tool execution fails (timeout, connection loss, or server error), the orchestrator catches the exception and returns a formatted `ToolResult` containing the error message [src/services/mcp_tool_orchestrator.py:186-187](). This allows the LLM to "see" the error and potentially attempt a correction or alternative tool.

Sources: [src/services/mcp_tool_orchestrator.py:10-24](), [src/services/mcp_connection_manager.py:141-183]()

---

# Page: Data Persistence Layer

# Data Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/analysis_db_service.py](src/services/analysis_db_service.py)
- [src/services/db_migrations.py](src/services/db_migrations.py)
- [src/services/settings_service.py](src/services/settings_service.py)

</details>



The Data Persistence Layer in BinAssist is responsible for the lifecycle of all non-volatile data, including user configurations, binary analysis results, LLM conversation histories, and semantic knowledge graphs. It utilizes two distinct SQLite databases located in the Binary Ninja user directory to separate global application state from binary-specific analysis data.

### Architecture Overview

Persistence is managed by two primary singleton services: `SettingsService` and `AnalysisDBService`. Both services implement thread-safe access patterns using reentrant locks (`threading.RLock`) to ensure database integrity during concurrent operations from background worker threads and the UI.

#### Database Separation
| Database | Service | Scope | Primary Contents |
| :--- | :--- | :--- | :--- |
| `settings.db` | `SettingsService` | Global | LLM/MCP providers, API keys, UI preferences, OAuth tokens. |
| `analysis.db` | `AnalysisDBService` | Per-Binary | Function explanations, chat history, GraphRAG nodes/edges. |

**Data Flow and Service Interaction**
The following diagram illustrates how various services interact with the persistence layer to retrieve configuration and store analysis results.

**Persistence Layer Interaction Diagram**
```mermaid
graph TD
    subgraph "Code Entity Space"
        SettingsService["SettingsService (singleton)"]
        AnalysisDBService["AnalysisDBService (singleton)"]
        DBMigrations["DatabaseMigrations"]
    end

    subgraph "Storage Space"
        settings_db[("settings.db")]
        analysis_db[("analysis.db")]
    end

    subgraph "Consumer Services"
        LLMProviderFactory["LLMProviderFactory"]
        GraphStore["GraphStore"]
        ExplainController["ExplainController"]
        QueryController["QueryController"]
    end

    LLMProviderFactory -- "get_active_provider()" --> SettingsService
    ExplainController -- "get_analysis()" --> AnalysisDBService
    QueryController -- "save_chat_message()" --> AnalysisDBService
    GraphStore -- "CRUD operations" --> AnalysisDBService

    SettingsService -- "SQL" --> settings_db
    AnalysisDBService -- "SQL" --> analysis_db
    DBMigrations -- "migrate_analysis_db()" --> analysis_db
end
```
Sources: [src/services/settings_service.py:27-59](), [src/services/analysis_db_service.py:29-60](), [src/services/db_migrations.py:89-116]()

---

### Analysis Database (`analysis.db`)

The `AnalysisDBService` manages the `analysis.db` file. This database acts as the long-term memory for BinAssist's analysis of specific binaries. Data is indexed by a binary hash (SHA256) to ensure that explanations and chat histories remain contextually relevant even when multiple binaries are open.

Key responsibilities include:
*   **Context Caching**: Storing LLM-generated summaries for functions and lines to avoid redundant API calls [src/services/analysis_db_service.py:31-33]().
*   **Conversation Persistence**: Storing full chat histories, including provider-specific "native" message formats to support complex tool-calling metadata [src/services/db_migrations.py:159-190]().
*   **GraphRAG Storage**: Persisting the semantic knowledge graph (nodes, edges, and communities) and providing FTS5 full-text search capabilities over decompiled code and summaries [src/services/analysis_db_service.py:156-186]().

For a deep dive into the schema and hash-based retrieval, see [Analysis Database (analysis.db)](#7.1).

Sources: [src/services/analysis_db_service.py:1-120](), [src/services/db_migrations.py:159-200]()

---

### Settings Database (`settings.db`)

The `SettingsService` manages the `settings.db` file, which stores global application state. Unlike the analysis database, these settings are binary-agnostic and persist across different Binary Ninja sessions and files.

Key responsibilities include:
*   **Provider Management**: CRUD operations for LLM providers (OpenAI, Anthropic, Ollama, etc.) and MCP (Model Context Protocol) servers [src/services/settings_service.py:102-140]().
*   **Secrets Storage**: Securely storing API keys and OAuth credentials (refresh tokens) for cloud providers [src/services/settings_service.py:167-174]().
*   **System Prompts**: Versioning and managing the system prompts used to guide LLM behavior across different tabs [src/services/settings_service.py:155-175]().

For details on the serialization layer and provider configurations, see [Settings Database (settings.db)](#7.2).

Sources: [src/services/settings_service.py:83-145](), [src/services/settings_service.py:167-175]()

---

### Migration System

BinAssist uses a centralized migration utility, `DatabaseMigrations`, to handle schema evolution. When the plugin initializes, it checks the `schema_version` table in each database and applies pending migration scripts sequentially.

**Migration Lifecycle**
```mermaid
sequenceDiagram
    participant S as SettingsService/AnalysisDBService
    participant M as DatabaseMigrations
    participant DB as SQLite File

    S->>M: get_schema_version(db_path)
    M->>DB: SELECT version FROM schema_version
    DB-->>M: current_version (e.g., 2)
    M-->>S: version 2
    
    S->>M: migrate_analysis_db(db_path)
    Note over M: Check migrations > 2
    M->>M: _migration_003_native_message_storage()
    M->>DB: ALTER TABLE / CREATE TABLE
    M->>M: set_schema_version(db_path, 3)
    M->>DB: INSERT INTO schema_version
    M-->>S: Success
```
Sources: [src/services/db_migrations.py:24-55](), [src/services/db_migrations.py:89-116]()

**Schema Evolution Examples:**
*   **Migration 003**: Introduced `BNChatMessages` for native provider format storage [src/services/db_migrations.py:159-160]().
*   **Migration 006**: Enabled FTS5 virtual tables for the semantic graph [src/services/db_migrations.py:100-100]().
*   **Migration 010**: Added support for agent transcripts and tool approval logs [src/services/db_migrations.py:104-104]().

Sources: [src/services/db_migrations.py:89-105]()

---

# Page: Analysis Database (analysis.db)

# Analysis Database (analysis.db)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/analysis_db_service.py](src/services/analysis_db_service.py)
- [src/services/db_migrations.py](src/services/db_migrations.py)
- [src/services/graphrag/graph_store.py](src/services/graphrag/graph_store.py)
- [src/services/migrations/__init__.py](src/services/migrations/__init__.py)

</details>



The `analysis.db` is the primary persistence layer for binary-specific data in BinAssist. Unlike `settings.db`, which stores global configuration, `analysis.db` stores the results of LLM interactions, GraphRAG extractions, and user-generated explanations, all keyed by the binary's unique hash.

## Core Architecture: AnalysisDBService

The `AnalysisDBService` class acts as a singleton manager for the SQLite database located in the Binary Ninja user directory at `~/.binaryninja/binassist/analysis.db` [src/services/analysis_db_service.py:64-70](). It handles initialization, schema enforcement, and thread-safe access.

### Thread Safety and Performance
To support concurrent analysis and UI updates, the service implements:
*   **Reentrant Locking**: A `threading.RLock` (`_db_lock`) protects database operations [src/services/analysis_db_service.py:52]().
*   **WAL Mode**: Write-Ahead Logging is enabled for improved performance during concurrent reads and writes [src/services/analysis_db_service.py:87]().
*   **Foreign Keys**: Explicitly enabled via `PRAGMA foreign_keys = ON` to maintain referential integrity [src/services/analysis_db_service.py:86]().

### Binary Hash Calculation
Data is scoped to specific binaries using a `binary_hash`. This hash is derived from the Binary Ninja `BinaryView`. If a `BuildID` or `PDB GUID` is available, it is used for high-fidelity identification; otherwise, a SHA-256 hash of the raw binary buffer is calculated [src/services/analysis_db_service.py:1010-1035]().

Sources: [src/services/analysis_db_service.py:29-88](), [src/services/analysis_db_service.py:1010-1035]()

---

## Schema Overview

The database uses a relational schema with several specialized tables for different analysis facets.

| Table Name | Purpose | Key Columns |
| :--- | :--- | :--- |
| `BNAnalysis` | General analysis results/summaries | `binary_hash`, `analysis_type`, `content` |
| `BNLineExplanations` | Line-by-line code annotations | `binary_hash`, `func_addr`, `line_idx` |
| `BNChatMessages` | Native chat history storage | `chat_id`, `provider_type`, `native_message_data` |
| `BNContext` | Cached context for LLM prompts | `binary_hash`, `context_key`, `context_data` |
| `graph_nodes` | GraphRAG nodes (functions, etc.) | `id`, `type`, `address`, `llm_summary` |
| `graph_edges` | GraphRAG edges (calls, flows) | `source_id`, `target_id`, `type`, `weight` |
| `llm_renames` | Suggested vs. Applied renames | `binary_hash`, `address`, `old_name`, `new_name` |

### Database Schema Logic Flow
This diagram illustrates how `AnalysisDBService` manages the transition from raw binary data to persisted analysis.

```mermaid
graph TD
    subgraph "Binary Ninja Context"
        BV["BinaryView (BV)"]
    end

    subgraph "AnalysisDBService (Singleton)"
        Service["AnalysisDBService"]
        Migrator["DatabaseMigrations"]
        HashCalc["_get_binary_hash()"]
    end

    subgraph "SQLite Persistence (analysis.db)"
        BNAnalysis["BNAnalysis (Summaries)"]
        BNChatMessages["BNChatMessages (History)"]
        GraphNodes["graph_nodes (Semantic)"]
        FTS["node_fts (FTS5 Search)"]
    end

    BV --> HashCalc
    HashCalc --> Service
    Service --> Migrator
    Migrator --> BNAnalysis
    Service --> BNChatMessages
    Service --> GraphNodes
    GraphNodes -- "Triggers" --> FTS
```
Sources: [src/services/analysis_db_service.py:157-230](), [src/services/db_migrations.py:89-105]()

---

## Native Message Storage & Migration

BinAssist uses a "Native Message" format for chat persistence. Instead of normalizing all LLM responses into a single flat structure, `BNChatMessages` stores the `native_message_data` as a JSON string exactly as returned by the provider (e.g., OpenAI, Anthropic) [src/services/db_migrations.py:167-177]().

### Legacy Migration
The `DatabaseMigrations` class handles the evolution of the schema through a versioned migration pipeline [src/services/db_migrations.py:94-105](). 
*   **Migration 003**: Introduced `BNChatMessages` to replace legacy chat history formats [src/services/db_migrations.py:159-190]().
*   **Migration 006**: Added FTS5 virtual tables for the Semantic Graph [src/services/db_migrations.py:100]().
*   **Migration 007**: Added the `llm_renames` table for tracking Action Tab suggestions [src/services/db_migrations.py:101]().

Sources: [src/services/db_migrations.py:24-120]()

---

## GraphRAG Persistence

The `graph_nodes` and `graph_edges` tables form the backbone of the Semantic Graph and GraphRAG systems. 

### Data Flow: Code to Graph Store
The `GraphStore` class manages high-level operations on these tables, including batching for performance [src/services/graphrag/graph_store.py:30-45]().

```mermaid
sequenceDiagram
    participant BV as BinaryView
    participant SE as SemanticExtractor
    participant GS as GraphStore
    participant DB as analysis.db

    SE->>BV: Extract Structure (Calls/Refs)
    SE->>SE: Generate LLM Summaries
    SE->>GS: upsert_node(GraphNode)
    GS->>GS: Batch Nodes (DEFAULT_BATCH_SIZE=100)
    GS->>DB: INSERT INTO graph_nodes
    DB-->>DB: Fire FTS5 Triggers (graph_nodes_ai)
    GS->>DB: INSERT INTO graph_edges
```
Sources: [src/services/graphrag/graph_store.py:27-45](), [src/services/analysis_db_service.py:233-250]()

### FTS5 and Triggers
To enable fast semantic searching, the `node_fts` virtual table is kept in sync with `graph_nodes` via three SQLite triggers:
1.  `graph_nodes_ai`: After Insert [src/services/analysis_db_service.py:233]()
2.  `graph_nodes_ad`: After Delete [src/services/analysis_db_service.py:241]()
3.  `graph_nodes_au`: After Update [src/services/analysis_db_service.py:246]()

These triggers ensure that `name`, `signature`, `llm_summary`, and `raw_content` are always searchable via the `MATCH` operator.

---

## Key Functions

### `_ensure_table_schema`
Used during initialization to verify that existing tables match the expected Python definitions. If a mismatch in columns or types is detected, the service automatically renames the old table to a backup (e.g., `table_backup_1`) and creates a fresh one [src/services/analysis_db_service.py:126-154]().

### `get_analysis` / `save_analysis`
The primary getters and setters for the `BNAnalysis` table. They handle JSON serialization/deserialization of content automatically [src/services/analysis_db_service.py:365-410]().

### `upsert_node`
A complex operation in `GraphStore` that handles node deduplication by `(binary_hash, address)`. It calculates `is_stale` flags and manages the `user_edited` bit to prevent LLM summaries from overwriting manual user corrections [src/services/graphrag/graph_store.py:174-210]().

Sources: [src/services/analysis_db_service.py:126-154](), [src/services/graphrag/graph_store.py:174-210]()

---

# Page: Settings Database (settings.db)

# Settings Database (settings.db)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/migrations/add_bypass_proxy.py](src/services/migrations/add_bypass_proxy.py)
- [src/services/migrations/add_litellm_configs.py](src/services/migrations/add_litellm_configs.py)
- [src/services/migrations/add_mcp_stdio_fields.py](src/services/migrations/add_mcp_stdio_fields.py)
- [src/services/migrations/add_provider_timeout.py](src/services/migrations/add_provider_timeout.py)
- [src/services/migrations/add_provider_type.py](src/services/migrations/add_provider_type.py)
- [src/services/migrations/add_reasoning_effort.py](src/services/migrations/add_reasoning_effort.py)
- [src/services/settings_service.py](src/services/settings_service.py)

</details>



The `settings.db` database is the central persistence layer for BinAssist's configuration, provider credentials, and system-wide preferences. Managed by the `SettingsService`, it ensures that user configurations—ranging from LLM API keys to Model Context Protocol (MCP) server definitions—are persisted across Binary Ninja sessions in a thread-safe manner.

## SettingsService Architecture

The `SettingsService` is implemented as a thread-safe singleton [src/services/settings_service.py:36-42](). It manages a SQLite database located in the Binary Ninja user directory under `binassist/settings.db` [src/services/settings_service.py:63-69]().

### Singleton and Thread Safety
To prevent race conditions during concurrent UI updates or background LLM requests, the service employs two levels of locking:
1.  **Initialization Lock**: A `threading.Lock` used during `__new__` to ensure only one instance of the service exists [src/services/settings_service.py:34-40]().
2.  **Database Lock**: A `threading.RLock` (reentrant lock) used to synchronize all database read/write operations [src/services/settings_service.py:50]().

### Data Flow: Settings Serialization
The service provides a serialization layer that converts Python types (bool, int, dict) to SQLite-compatible strings.
*   **Storage**: Values are stored in the `settings` table as strings with a corresponding `type` column [src/services/settings_service.py:92-99]().
*   **Retrieval**: The `get_setting` method automatically casts the string back to the original Python type based on the stored metadata [src/services/settings_service.py:228-245]().

## Database Schema

The schema consists of four primary tables designed to separate general configuration from specialized provider credentials.

### 1. `settings` Table
Stores general key-value pairs for plugin behavior (e.g., `active_llm_provider`, `system_prompt_version`).

| Column | Type | Description |
| :--- | :--- | :--- |
| `key` | TEXT (PK) | Unique setting identifier. |
| `value` | TEXT | Serialized value. |
| `type` | TEXT | Data type for casting (string, int, bool, json). |
| `category` | TEXT | Groups settings (general, ui, symgraph). |

### 2. `llm_providers` Table
Contains configuration for LLM backends.

| Column | Type | Description |
| :--- | :--- | :--- |
| `name` | TEXT (UQ) | Friendly name for the provider. |
| `provider_type` | TEXT | Enum value (e.g., `openai_platform`, `ollama`). |
| `model` | TEXT | Specific model string (e.g., `gpt-4o`). |
| `api_key` | TEXT | Encrypted or plain-text API key. |
| `reasoning_effort` | TEXT | Level for reasoning models (none, low, medium, high). |
| `is_active` | BOOLEAN | Indicates the currently selected provider. |

### 3. `mcp_providers` Table
Stores definitions for Model Context Protocol servers.

| Column | Type | Description |
| :--- | :--- | :--- |
| `transport` | TEXT | `HTTP` (SSE) or `stdio`. |
| `command` | TEXT | Executable for stdio servers. |
| `args` | TEXT | JSON array of command-line arguments. |
| `env` | TEXT | JSON object of environment variables. |

### 4. `oauth_credentials` Table
Stores tokens for providers requiring OAuth2 flows (OpenAI Codex, Google Gemini).

| Column | Type | Description |
| :--- | :--- | :--- |
| `provider_id` | TEXT (PK) | Identifier (e.g., `openai_oauth`). |
| `access_token` | TEXT | Current bearer token. |
| `refresh_token` | TEXT | Token used to renew access. |
| `expires_at` | REAL | Epoch timestamp for expiration. |

**Sources:** [src/services/settings_service.py:91-140](), [src/services/migrations/add_oauth_credentials.py:25-45]()

## Implementation & Data Flow

### Provider CRUD Operations
The `SettingsService` provides high-level methods for managing LLM and MCP providers. When an LLM provider is updated, the service ensures that only one provider is marked as `is_active` at any given time [src/services/settings_service.py:440-455]().

### System Component Diagram
This diagram maps the `SettingsService` methods to the underlying database entities.

Title: SettingsService Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConf["User Configuration"]
        LLMConf["LLM Backend Settings"]
        MCPConf["External Tool Servers"]
        Auth["OAuth Tokens"]
    end

    subgraph "Code Entity Space (settings.db)"
        SS["SettingsService"]
        T_Set["table: settings"]
        T_LLM["table: llm_providers"]
        T_MCP["table: mcp_providers"]
        T_OAuth["table: oauth_credentials"]
        
        SS -- "set_setting()" --> T_Set
        SS -- "add_llm_provider()" --> T_LLM
        SS -- "save_mcp_provider()" --> T_MCP
        SS -- "save_oauth_credentials()" --> T_OAuth
    end

    UserConf --> SS
    LLMConf --> SS
    MCPConf --> SS
    Auth --> SS
```
**Sources:** [src/services/settings_service.py:207-226](), [src/services/settings_service.py:387-415](), [src/services/settings_service.py:612-635]()

## Migration Lifecycle

BinAssist uses an idempotent migration system to evolve the schema without data loss. Migrations are executed during service initialization [src/services/settings_service.py:57]().

### Migration Pipeline
Each migration is a standalone function that checks for the existence of columns before attempting `ALTER TABLE` statements.

1.  **Provider Type Migration**: Adds `provider_type` and attempts to auto-detect types for legacy configs [src/services/migrations/add_provider_type.py:27-59]().
2.  **Reasoning Effort**: Adds support for extended thinking models (o1, Claude 3.7) [src/services/migrations/add_reasoning_effort.py:29-57]().
3.  **MCP Stdio Fields**: Expands the MCP table to support local process execution via `command`, `args`, and `env` [src/services/migrations/add_mcp_stdio_fields.py:25-48]().
4.  **LiteLLM Configs**: Adds `model_family` and `is_bedrock` for AWS/GCP integrations [src/services/migrations/add_litellm_configs.py:26-71]().

Title: Database Migration Data Flow
```mermaid
sequenceDiagram
    participant App as SettingsService.__init__
    participant Mig as Migration Engine
    participant DB as settings.db
    
    App->>Mig: _run_migrations()
    Mig->>DB: PRAGMA table_info(llm_providers)
    DB-->>Mig: Current Columns
    Note over Mig: Check if 'reasoning_effort' exists
    Mig->>DB: ALTER TABLE llm_providers ADD COLUMN...
    DB-->>Mig: Success
    Mig->>App: Migration Complete
```
**Sources:** [src/services/settings_service.py:155-175](), [src/services/migrations/add_reasoning_effort.py:41-57]()

## System Prompt Versioning

The `SettingsService` tracks the `system_prompt_version` to ensure that LLM interactions use the latest optimized prompts.
*   **Default Population**: During the first run, `_populate_defaults` inserts the initial system prompt and version [src/services/settings_service.py:182-205]().
*   **Updates**: If the codebase includes a higher version number than the database, the UI prompts the user to reset or update their custom prompts.

**Sources:** [src/services/settings_service.py:182-205](), [src/services/settings_service.py:247-260]()

---

# Page: SymGraph Collaboration Service

# SymGraph Collaboration Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/symgraph_controller.py](src/controllers/symgraph_controller.py)
- [src/services/models/symgraph_models.py](src/services/models/symgraph_models.py)
- [src/services/symgraph_service.py](src/services/symgraph_service.py)
- [src/views/symgraph_tab_view.py](src/views/symgraph_tab_view.py)

</details>



The SymGraph Collaboration Service provides a remote synchronization system for binary analysis data. It allows multiple analysts to share function names, variable types, comments, and semantic graph data across different sessions and environments. The system uses a centralized API to manage binary revisions, track symbol provenance, and resolve conflicts between local and remote datasets.

### System Overview

The collaboration workflow is centered around the identity of the binary, established through SHA256 hashing and metadata fingerprinting (such as PDB GUIDs or Build IDs). Analysts can "Push" their local analysis to a shared repository or "Pull" updates from other contributors.

```mermaid
graph TD
    subgraph "Local Environment (Binary Ninja)"
        BA_UI["SymGraphTabView"] -- "Signals" --> BA_CTRL["SymGraphController"]
        BA_CTRL -- "Jobs" --> WORKERS["Worker Threads (Push/Pull/Query)"]
        WORKERS -- "Data" --> DB["AnalysisDBService"]
        WORKERS -- "Data" --> GS["GraphStore"]
    end

    subgraph "Remote Space (SymGraph API)"
        API["SymGraph API Endpoint"]
        REV["Binary Revisions"]
        SYM["Symbol Store"]
        DOC["Document Store"]
    end

    WORKERS -- "HTTPS/JSON" --> API
    API <--> REV
    API <--> SYM
    API <--> DOC
```
**Sources:** [src/controllers/symgraph_controller.py:5-30](), [src/services/symgraph_service.py:103-110](), [src/views/symgraph_tab_view.py:38-60]()

### Binary Identity and Discovery

Before any synchronization occurs, the system must identify the binary. The `SymGraphController` queries the remote service using the binary's SHA256 hash to retrieve statistics and available revisions.

*   **Fingerprinting:** The system tracks `BuildID` and `PDB GUID` to ensure that symbols are mapped to the correct binary version even if the file hash differs slightly (e.g., due to header modifications).
*   **Metadata Normalization:** Binary architecture, platform, and format are mapped to standard identifiers to ensure cross-tool compatibility.
*   **Unauthenticated Discovery:** Basic existence checks and statistics (symbol counts, node counts) can be performed without an API key, while data modification requires authentication.

For details on how binary identity is modeled, see [SymGraph API Client & Data Models](#8.1).

### Synchronization Workflows

The service supports two primary workflows managed by specialized worker threads in the `SymGraphController`:

| Workflow | Key Components | Description |
| :--- | :--- | :--- |
| **Push** | `PushWorker`, `SymbolExport` | Exports local symbols and graph data. Supports "Full" or "Function" scopes. |
| **Pull** | `PullPreviewWorker`, `ApplySymbolsWorker` | Previews remote changes, detects conflicts, and merges data into the local database. |
| **Upload** | `UploadWorker` | Uploads the raw binary bytes to the remote server if it does not already exist. |

#### Conflict Resolution Pipeline
When pulling data, the `SymGraphService` generates a `PullPreviewResult` containing a list of `ConflictEntry` objects. These entries categorize changes into:
*   **NEW:** Data exists remotely but not locally.
*   **CONFLICT:** Data exists in both places with different values.
*   **SAME:** Data is identical in both locations.

For details on the merge policies (Upsert, Replace, Prefer Local), see [SymGraph Controller & Graph Merging](#8.2).

### Code-to-System Mapping

The following diagram bridges the high-level collaboration concepts to the specific classes and methods implemented in the codebase.

```mermaid
classDiagram
    class SymGraphController {
        +query_binary()
        +push_data()
        +pull_preview()
        +apply_symbols()
    }
    
    class SymGraphService {
        +create_binary_revision()
        +push_symbols_chunked()
        +get_pull_preview()
        +upload_binary()
    }

    class SymGraphModels {
        <<DataModel>>
        +Symbol
        +GraphNode
        +ConflictEntry
        +PushResult
    }

    SymGraphController ..> SymGraphService : Uses for API calls
    SymGraphService ..> SymGraphModels : Returns/Accepts
    SymGraphController ..> QueryWorker : Spawns [src/controllers/symgraph_controller.py:77-81]
    SymGraphController ..> PushWorker : Spawns [src/controllers/symgraph_controller.py:131-135]
```
**Sources:** [src/controllers/symgraph_controller.py:50-160](), [src/services/symgraph_service.py:103-120](), [src/services/models/symgraph_models.py:13-35]()

### Component Interaction

The interaction between the UI and the background services is managed via signals and worker threads to prevent the Binary Ninja UI from freezing during long-running network operations.

1.  **Request:** User clicks "Refresh" or "Push" in `SymGraphTabView`.
2.  **Orchestration:** `SymGraphController` initiates the appropriate `QThread` (e.g., `PushWorker`).
3.  **Execution:** The worker thread calls `SymGraphService` methods which use `httpx` for async communication with the API [src/services/symgraph_service.py:17-20]().
4.  **Completion:** The worker emits a `finished` or `error` signal back to the controller, which updates the view.

### Child Pages
*   [SymGraph API Client & Data Models](#8.1): Detailed documentation of the `SymGraphService` and the data structures used for communication.
*   [SymGraph Controller & Graph Merging](#8.2): Deep dive into the threading model, conflict resolution logic, and the graph merge pipeline.

**Sources:** [src/controllers/symgraph_controller.py:1-160](), [src/services/symgraph_service.py:1-210](), [src/services/models/symgraph_models.py:1-220](), [src/views/symgraph_tab_view.py:1-180]()

---

# Page: SymGraph API Client & Data Models

# SymGraph API Client & Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/models/symgraph_models.py](src/services/models/symgraph_models.py)
- [src/services/symgraph_service.py](src/services/symgraph_service.py)
- [src/views/symgraph_tab_view.py](src/views/symgraph_tab_view.py)

</details>



The SymGraph collaboration system allows BinAssist users to share, synchronize, and version binary analysis data across a distributed team. The `SymGraphService` acts as the primary interface for communicating with the remote SymGraph API, handling binary identity verification, chunked data transmission, and conflict detection.

## SymGraphService Architecture

The `SymGraphService` is implemented as a thread-safe singleton that manages an asynchronous `httpx` client. It distinguishes between unauthenticated operations (e.g., checking if a binary exists) and authenticated operations (e.g., pushing new symbols or graph nodes) [src/services/symgraph_service.py:103-121]().

### API Communication Pipeline

The service utilizes a layered approach to request execution:
1.  **Configuration**: Retrieves the base URL and API key from `settings_service` [src/services/symgraph_service.py:134-169]().
2.  **Validation**: Ensures `httpx` is available and checks for valid authentication before sensitive operations [src/services/symgraph_service.py:181-190]().
3.  **Request Execution**: Wraps `httpx` calls with standardized error handling for network issues (`SymGraphNetworkError`) and API-level failures (`SymGraphAPIError`) [src/services/symgraph_service.py:83-101]().

### Code-to-System Mapping: Client Operations

The following diagram maps the logical operations of the SymGraph client to the specific methods and data structures in the codebase.

**Diagram: SymGraph Client Interaction Flow**
```mermaid
graph TD
    subgraph "SymGraphService (Client Space)"
        SGS["SymGraphService"]
        GBS["get_binary_stats()"]
        PB["push_binary_data()"]
        GPV["get_pull_preview()"]
        UB["upload_binary()"]
    end

    subgraph "Data Models (Code Entity Space)"
        BS["BinaryStats"]
        PR["PushResult"]
        PPR["PullPreviewResult"]
        BUR["BinaryUploadResult"]
    end

    subgraph "Remote API (Network Space)"
        R_STATS["GET /binaries/{sha256}/stats"]
        R_PUSH["POST /binaries/{sha256}/push"]
        R_PULL["POST /binaries/{sha256}/pull-preview"]
        R_UPLOAD["POST /binaries/upload"]
    end

    SGS --> GBS
    SGS --> PB
    SGS --> GPV
    SGS --> UB

    GBS -.->|returns| BS
    PB -.->|returns| PR
    GPV -.->|returns| PPR
    UB -.->|returns| BUR

    GBS === R_STATS
    PB === R_PUSH
    GPV === R_PULL
    UB === R_UPLOAD
```
Sources: [src/services/symgraph_service.py:103-121](), [src/services/symgraph_service.py:255-265](), [src/services/symgraph_service.py:465-475](), [src/services/symgraph_service.py:530-545]().

## Data Models

The SymGraph subsystem uses a set of specialized dataclasses to represent binary metadata, graph structures, and synchronization results.

### Binary Identity and Metadata
*   **BinaryStats**: Provides counts for symbols, functions, and graph components (nodes/edges) stored on the server [src/services/models/symgraph_models.py:73-81]().
*   **BinaryRevision**: Represents a specific version of a binary's analysis on the server, including version numbers and visibility (public/private) [src/services/models/symgraph_models.py:138-146]().
*   **BinaryUploadResult**: Returned when uploading a raw binary file, containing the SHA256 and server-side ID [src/services/models/symgraph_models.py:116-125]().

### Graph and Symbol Models
*   **Symbol**: Represents a named entity at a specific address, including its type (Function, Variable, etc.), confidence, and provenance [src/services/models/symgraph_models.py:163-174]().
*   **GraphNode**: A node in the semantic knowledge graph, containing an LLM-generated summary and embedding vector [src/services/models/symgraph_models.py:236-248]().
*   **GraphEdge**: Defines relationships between `GraphNode` entities [src/services/models/symgraph_models.py:270-276]().

### Conflict and Sync Models
The sync pipeline uses specialized structures to handle the "Pull Preview" workflow, where local changes are compared against remote updates before application.

| Class | Purpose | Key Fields |
| :--- | :--- | :--- |
| `ConflictEntry` | Describes a discrepancy between local and remote data. | `address`, `local_val`, `remote_val`, `action` [src/services/models/symgraph_models.py:343-353]() |
| `PullPreviewResult` | Aggregates all changes found during a pull request. | `symbols`, `graph_nodes`, `conflicts` [src/services/models/symgraph_models.py:369-378]() |
| `PushResult` | Summarizes the outcome of a push operation. | `success`, `version`, `symbols_added` [src/services/models/symgraph_models.py:321-331]() |

Sources: [src/services/models/symgraph_models.py:13-35](), [src/services/models/symgraph_models.py:73-102](), [src/services/models/symgraph_models.py:163-187](), [src/services/models/symgraph_models.py:343-378]().

## Synchronization Pipeline

The synchronization process involves complex data flow between the local Binary Ninja session and the remote SymGraph instance.

### Conflict Detection and Resolution
When a user requests a pull preview via `get_pull_preview()`, the service sends local metadata to the server. The server responds with a `PullPreviewResult`. The system categorizes differences using the `ConflictAction` enum:
1.  **NEW**: Exists only on the remote server [src/services/models/symgraph_models.py:15]().
2.  **CONFLICT**: Different values exist for the same address/entity [src/services/models/symgraph_models.py:16]().
3.  **SAME**: Local and remote data match [src/services/models/symgraph_models.py:17]().
4.  **LOCAL_ONLY**: Exists locally but has not been pushed [src/services/models/symgraph_models.py:18]().

### Data Flow: Push Operation
The push operation uses a chunked approach to transmit large graphs or symbol sets to avoid timeout issues.

**Diagram: Push Pipeline and Data Transformation**
```mermaid
sequenceDiagram
    participant C as SymGraphController
    participant S as SymGraphService
    participant M as PushResult
    participant API as SymGraph API

    C->>S: push_binary_data(sha256, symbols, nodes, edges)
    Note over S: Prepare SymbolExport & GraphExport
    S->>API: POST /binaries/{sha256}/push
    API-->>S: JSON Response {success: true, version: 5, ...}
    S->>M: from_dict(response)
    M-->>S: PushResult Object
    S-->>C: PushResult
```
Sources: [src/services/symgraph_service.py:465-475](), [src/services/models/symgraph_models.py:321-331](), [src/views/symgraph_tab_view.py:57-58]().

## Document Management

SymGraph supports attaching external documentation (e.g., malware reports, API docs) to a binary analysis.
*   **Document**: Represents the full content and metadata of a document [src/services/models/symgraph_models.py:228-233]().
*   **DocumentSummary**: A lightweight version used for listing available documentation without downloading full content [src/services/models/symgraph_models.py:217-225]().

The `SymGraphService` provides methods to fetch document lists (`get_documents`) and retrieve specific document content (`get_document_content`) [src/services/symgraph_service.py:581-610]().

Sources: [src/services/models/symgraph_models.py:217-233](), [src/services/symgraph_service.py:581-610]().

---

# Page: SymGraph Controller & Graph Merging

# SymGraph Controller & Graph Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/symgraph_controller.py](src/controllers/symgraph_controller.py)
- [src/services/symgraph_service.py](src/services/symgraph_service.py)
- [src/views/symgraph_tab_view.py](src/views/symgraph_tab_view.py)

</details>



The **SymGraph Controller** is the orchestrator for BinAssist's collaborative features. It manages the lifecycle of binary synchronization between the local Binary Ninja session and the remote SymGraph API. This includes handling multi-threaded network operations, normalizing binary metadata across different disassemblers, and implementing complex graph merge policies to resolve conflicts between local analysis and remote contributions.

## Controller Architecture & Worker Threads

The `SymGraphController` [src/controllers/symgraph_controller.py:50-76]() utilizes a multi-threaded architecture based on `QThread` to ensure the Binary Ninja UI remains responsive during long-running network operations or heavy graph processing.

### Worker Thread Specializations

| Worker Class | Purpose | Key Signals |
|:---|:---|:---|
| `QueryWorker` | Checks if a binary exists on the server and retrieves high-level statistics. | `query_complete`, `query_error` |
| `UploadWorker` | Uploads the raw binary bytes to the server for central storage. | `upload_complete`, `upload_error` |
| `PushWorker` | Executes the multi-stage pipeline to send symbols, graph data, and documents. | `push_complete`, `push_error` |
| `PullPreviewWorker` | Calculates differences between local and remote states to generate a conflict list. | `preview_complete`, `preview_error` |
| `ApplySymbolsWorker` | Applies selected remote symbols and graph nodes to the local Binary Ninja database. | `apply_complete`, `apply_error` |

### Controller Data Flow
The following diagram illustrates how the `SymGraphController` bridges the UI (Natural Language/User Actions) with the Service Layer (Code Entities).

**SymGraph Threading & Service Bridge**
```mermaid
graph TD
    subgraph "UI Space (SymGraphTabView)"
        A["User Clicks 'Push'"] -- "push_execute_requested" --> B["SymGraphController"]
        A["User Clicks 'Refresh'"] -- "query_requested" --> B
    end

    subgraph "Controller Space (SymGraphController)"
        B -- "instantiates" --> C["PushWorker: QThread"]
        B -- "instantiates" --> D["QueryWorker: QThread"]
        
        C -- "asyncio.run" --> E["symgraph_service.push_all"]
        D -- "asyncio.run" --> F["symgraph_service.query_binary"]
    end

    subgraph "Service Space (SymGraphService)"
        E -- "HTTP POST" --> G["SymGraph API /v1/push"]
        F -- "HTTP GET" --> H["SymGraph API /v1/query"]
    end

    G -- "PushResult" --> C
    H -- "QueryResult" --> D
    C -- "push_complete" --> A
    D -- "query_complete" --> A
```
Sources: [src/controllers/symgraph_controller.py:77-130](), [src/controllers/symgraph_controller.py:131-161](), [src/views/symgraph_tab_view.py:49-58]()

## Binary Metadata Normalization

To support collaboration across different tools (Binary Ninja, Ghidra, IDA Pro), BinAssist normalizes architecture and platform metadata before pushing to SymGraph. This ensures that a binary analyzed in Binary Ninja can be correlated with the same binary analyzed elsewhere.

The `SymGraphController` maps internal Binary Ninja strings to standardized SymGraph values:
*   **Architecture Mapping**: Maps `x86_64` to `amd64`, `armv7` to `arm`, etc. [src/controllers/symgraph_controller.py:1130-1150]()
*   **Platform Mapping**: Maps `linux-x86_64` to `linux`, `windows-x86_64` to `windows`. [src/controllers/symgraph_controller.py:1152-1165]()
*   **Format Mapping**: Identifies `ELF`, `PE`, `Mach-O` from the `BinaryView`. [src/controllers/symgraph_controller.py:1167-1175]()

## The Push Pipeline

The `PushWorker` executes a sequential pipeline to ensure data integrity. If a binary does not exist on the server, it can optionally upload the raw bytes before submitting analysis data.

1.  **Binary Existence Check**: Verifies if the SHA256 is known.
2.  **Revision Creation**: Creates a new `BinaryRevision` [src/services/models/symgraph_models.py:45-55]() to group the incoming data.
3.  **Metadata Update**: Pushes normalized arch/platform info.
4.  **Symbol Chunking**: Symbols are pushed in batches (default 100) to avoid payload size limits [src/controllers/symgraph_controller.py:197-210]().
5.  **Graph Data**: Submits the `GraphNode` and `GraphEdge` collections.
6.  **Document Ingestion**: Uploads any associated RAG documents or notes.

Sources: [src/controllers/symgraph_controller.py:162-240](), [src/services/symgraph_service.py:380-410]()

## Graph Merging & Conflict Resolution

When pulling data, the `PullPreviewWorker` compares remote symbols against the local `BinaryView`. It identifies three states for every symbol: `NEW`, `CONFLICT`, or `SAME` [src/services/models/symgraph_models.py:135-145]().

### Merge Policies
The `SymGraphTabView` allows users to select a `merge_policy` [src/views/symgraph_tab_view.py:59-61]() which dictates how the `ApplySymbolsWorker` behaves:

| Policy | Behavior |
|:---|:---|
| `upsert` | (Default) Applies all new symbols and updates existing ones if the remote version is newer or different. |
| `prefer_local` | Only applies symbols that do not currently exist in the local database. |
| `replace` | Overwrites all local symbols with the remote state, effectively "resetting" the local view to the server's version. |

### Default Name Filtering
To prevent "pollution" of the graph with generic disassembler names (e.g., `sub_401234` or `FUN_00401234`), the controller uses `is_default_name()` [src/services/symgraph_service.py:66-70](). This function checks names against a list of `DEFAULT_NAME_PATTERNS` [src/services/symgraph_service.py:49-63]() covering Binary Ninja, Ghidra, IDA, and radare2. Default names are typically ignored during the merge process unless specifically forced by the user.

**Symbol Conflict Logic**
```mermaid
flowchart TD
    START["ApplySymbolsWorker.run()"] --> LOOP["For each RemoteSymbol"]
    LOOP --> EXISTS{"Local exists at Address?"}
    EXISTS -- "No" --> APPLY["Apply Remote Name/Type"]
    EXISTS -- "Yes" --> POLICY{"Check Merge Policy"}
    
    POLICY -- "replace" --> APPLY
    POLICY -- "prefer_local" --> SKIP["Skip Symbol"]
    POLICY -- "upsert" --> IS_DEF{"Is Local Name Default?"}
    
    IS_DEF -- "Yes" --> APPLY
    IS_DEF -- "No" --> COMPARE{"Remote == Local?"}
    
    COMPARE -- "No" --> CONFLICT["Mark as CONFLICT"]
    COMPARE -- "Yes" --> SKIP
```
Sources: [src/controllers/symgraph_controller.py:380-450](), [src/services/symgraph_service.py:47-70]()

## Symbol Provenance Tracking

BinAssist tracks the source of symbols to maintain a "chain of custody" for analysis. When symbols are applied via the `ApplySymbolsWorker`, the system records:
1.  **Source Revision**: The specific SymGraph revision ID the symbol originated from.
2.  **Author**: The user who originally pushed the symbol.
3.  **Confidence**: If the symbol was generated by an LLM (via the Actions tab) vs. a human.

This provenance is stored in the local `analysis.db` and is used to visualy distinguish between "verified" symbols and "suggested" symbols in the UI [src/controllers/symgraph_controller.py:460-480]().

Sources: [src/controllers/symgraph_controller.py:455-490](), [src/services/analysis_db_service.py:150-180]()

---

# Page: Streaming, Transcript & RLHF

# Streaming, Transcript & RLHF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/chat_edit_manager.py](src/controllers/chat_edit_manager.py)
- [src/services/document_chat_tool.py](src/services/document_chat_tool.py)
- [src/services/models/rlhf_models.py](src/services/models/rlhf_models.py)
- [src/services/rlhf_service.py](src/services/rlhf_service.py)
- [src/services/streaming/__init__.py](src/services/streaming/__init__.py)
- [src/services/streaming/block_boundary.py](src/services/streaming/block_boundary.py)
- [src/services/streaming/reasoning_filter.py](src/services/streaming/reasoning_filter.py)
- [src/services/streaming/render_update.py](src/services/streaming/render_update.py)
- [src/services/streaming/streaming_renderer.py](src/services/streaming/streaming_renderer.py)
- [src/services/transcript_renderer.py](src/services/transcript_renderer.py)
- [src/services/transcript_service.py](src/services/transcript_service.py)
- [src/views/streaming_markdown_browser.py](src/views/streaming_markdown_browser.py)

</details>



This section covers the technologies BinAssist uses to provide a responsive, interactive, and data-driven chat experience. This includes the incremental markdown rendering pipeline for real-time LLM responses, the structured transcript system for logging complex agentic workflows, and the Reinforcement Learning from Human Feedback (RLHF) service for capturing user quality signals.

## Streaming Markdown Rendering

BinAssist implements a high-performance streaming pipeline to display LLM output as it is generated. This pipeline minimizes UI flicker and ensures that complex markdown structures (like tables and code blocks) render correctly even when the underlying text is incomplete.

### Rendering Pipeline Architecture

The pipeline consists of several specialized components that transform a raw character stream into rich HTML:

1.  **`ReasoningFilter`**: Intercepts the stream to strip `<reasoning>` tags (used by models like DeepSeek or O1) and emits a "Thinking..." signal to the UI [src/services/streaming/reasoning_filter.py:13-31]().
2.  **`BlockBoundaryDetector`**: Analyzes the incoming markdown to find "stable" boundaries (e.g., completed paragraphs or closed code fences) [src/services/streaming/block_boundary.py:14-17]().
3.  **`StreamingMarkdownRenderer`**: Uses the boundaries to perform incremental HTML conversion, ensuring that the `markdown` library only processes complete blocks to avoid malformed HTML [src/services/streaming/streaming_renderer.py:189-202]().
4.  **`StreamingMarkdownBrowser`**: A specialized `QTextBrowser` that uses `QTextCursor.insertHtml()` for incremental updates, maintaining the user's scroll position and allowing for markdown-aware copy operations [src/views/streaming_markdown_browser.py:58-81]().

### Component Interaction

The following diagram illustrates how a raw chunk from an LLM provider flows through the rendering system to the user's screen.

**Streaming Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Stream (Chunks)"] --> B["ReasoningFilter"]
        B -->|"Content Only"| C["StreamingMarkdownRenderer"]
        B -->|"Signal"| D["UI Thinking Indicator"]
    end

    subgraph "Code Entity Space"
        C --> E["BlockBoundaryDetector"]
        E -->|"Stable Text"| F["RenderUpdate (INCREMENTAL)"]
        F --> G["StreamingMarkdownBrowser"]
        G -->|"QTextCursor.insertHtml()"| H["User View"]
    end

    subgraph "Persistence"
        G --> I["AnalysisDBService"]
    end
```
Sources: [src/services/streaming/reasoning_filter.py:13-31](), [src/services/streaming/streaming_renderer.py:189-215](), [src/views/streaming_markdown_browser.py:157-185]().

For details, see [Streaming Markdown Rendering](#9.1).

## Transcript System & RLHF Feedback

The Transcript System provides a structured audit log of all interactions, including user messages, assistant responses, tool calls, and agentic internal thoughts. The RLHF service complements this by allowing users to provide quality feedback on these interactions.

### Transcript Service & Rendering
The `TranscriptService` manages the persistence of `TranscriptEvent` objects in the `BNChatTranscriptEvents` table [src/services/transcript_service.py:24-31](). Unlike raw chat history, transcripts support complex event kinds:
*   `TOOL_CALL_REQUESTED` / `TOOL_CALL_COMPLETED`: Captures tool execution details [src/services/models/transcript_models.py:18-22]().
*   `TODO_UPDATED`: Tracks the ReAct agent's internal task list [src/services/transcript_renderer.py:71-72]().
*   `ARTIFACT_REF`: Handles large tool outputs by storing them as external files and providing a preview in the UI [src/services/transcript_service.py:129-135]().

The `TranscriptRenderer` converts these events into a rich HTML view, utilizing "Tool Cards" with expandable arguments and results [src/services/transcript_renderer.py:83-110]().

### RLHF Feedback Collection
The `RLHFService` provides a mechanism for users to upvote or downvote LLM responses. This feedback is stored in the `feedback` table within `analysis.db` along with the prompt, system message, and binary metadata [src/services/rlhf_service.py:25-51]().

**Transcript & RLHF Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserMsg["User Query"]
        AsstMsg["Assistant Response"]
        Feedback["Upvote/Downvote"]
    end

    subgraph "Code Entity Space"
        UserMsg --> TS["TranscriptService.append_event()"]
        AsstMsg --> TS
        TS --> T_DB[("BNChatTranscriptEvents Table")]
        
        Feedback --> RS["RLHFService.store_feedback()"]
        RS --> R_DB[("feedback Table")]
        
        TR["TranscriptRenderer"] --> T_DB
        TR --> UI["StreamingMarkdownBrowser"]
    end
```
Sources: [src/services/transcript_service.py:122-152](), [src/services/rlhf_service.py:101-136](), [src/services/transcript_renderer.py:16-34]().

### Document Integration
BinAssist supports a specialized tool, `ga_add_document`, which allows the LLM to generate standalone reports or summaries [src/services/document_chat_tool.py:11-27](). These documents are treated as new chat sessions and are integrated into the transcript and SymGraph synchronization workflows.

For details, see [Transcript System & RLHF Feedback](#9.2).

## Related Pages
*   **[Query Tab & ReAct Agent](#2.2)**: Describes the primary consumer of the streaming and transcript systems.
*   **[Analysis Database (analysis.db)](#7.1)**: Details the schema for transcript events and RLHF feedback storage.
*   **[SymGraph Collaboration Service](#8)**: Explains how documents generated via transcripts are shared.

---

# Page: Streaming Markdown Rendering

# Streaming Markdown Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/document_chat_tool.py](src/services/document_chat_tool.py)
- [src/services/streaming/__init__.py](src/services/streaming/__init__.py)
- [src/services/streaming/block_boundary.py](src/services/streaming/block_boundary.py)
- [src/services/streaming/reasoning_filter.py](src/services/streaming/reasoning_filter.py)
- [src/services/streaming/render_update.py](src/services/streaming/render_update.py)
- [src/services/streaming/streaming_renderer.py](src/services/streaming/streaming_renderer.py)
- [src/views/streaming_markdown_browser.py](src/views/streaming_markdown_browser.py)

</details>



BinAssist employs a sophisticated streaming pipeline to render LLM responses in real-time while maintaining UI responsiveness and minimizing visual flicker. This system bridges the gap between raw text chunks emitted by LLM providers and a rich, interactive HTML display within the Binary Ninja sidebar.

## System Architecture

The streaming pipeline is designed as a series of filters and detectors that transform a stream of characters into structured UI updates.

### Data Flow Diagram

The following diagram illustrates the transformation of data from the LLM provider to the `StreamingMarkdownBrowser`.

"LLM Stream Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Chunk (Raw Text)"] --> B["ReasoningFilter"]
        B -- "Content Only" --> C["StreamingMarkdownRenderer"]
        B -- "Thinking Event" --> UI["UI Status Indicator"]
    end

    subgraph "Processing Space"
        C --> D["BlockBoundaryDetector"]
        D -- "Stable Blocks" --> E["markdown.convert()"]
        D -- "Unstable Tail" --> F["Partial HTML"]
    end

    subgraph "Code Entity Space"
        E --> G["RenderUpdate (INCREMENTAL)"]
        F --> G
        G --> H["StreamingMarkdownBrowser.apply_render_update()"]
        H --> I["QTextCursor.insertHtml()"]
    end
```
Sources: `[src/services/streaming/reasoning_filter.py:33-36]()`, `[src/services/streaming/streaming_renderer.py:199-212]()`, `[src/services/views/streaming_markdown_browser.py:157-180]()`

## Core Components

### StreamingMarkdownBrowser
The `StreamingMarkdownBrowser` is a specialized `QTextBrowser` subclass that implements hybrid rendering. It maintains the original Markdown source to ensure that user copy operations (Ctrl+C) return clean Markdown rather than the rendered HTML [src/views/streaming_markdown_browser.py:96-100]().

Key features include:
*   **Incremental Updates**: Uses `QTextCursor.insertHtml()` to append new content without re-rendering the entire document [src/views/streaming_markdown_browser.py:135-143]().
*   **Flicker Reduction**: Maintains a `_committed_html` state and a `_pending_start` cursor position to selectively replace only the "unstable" tail of a message [src/views/streaming_markdown_browser.py:173-180]().
*   **Auto-Scroll Logic**: The `ScrollPositionTracker` determines if the user is currently at the bottom of the transcript. If so, it automatically scrolls to reveal new content; otherwise, it preserves the user's current scroll position [src/views/streaming_markdown_browser.py:42-56]().

### StreamingRenderer & Block Boundaries
Rendering Markdown while it is still being streamed is challenging because Markdown syntax (like tables or code blocks) often requires a closing delimiter to be valid. The `StreamingMarkdownRenderer` uses a `BlockBoundaryDetector` to identify "stable" text that can be safely converted to HTML [src/services/streaming/streaming_renderer.py:202-208]().

"Block Boundary Logic"
| Component | Responsibility |
| :--- | :--- |
| `BlockBoundaryDetector` | Scans text for newlines and identifies if the current line is inside a fenced code block, a list, or a table [src/services/streaming/block_boundary.py:17-50](). |
| `RenderUpdate` | A data model that carries either a `FULL_REPLACE` payload or an `INCREMENTAL` update containing `committed_html` (stable) and `pending_html` (unstable) [src/services/streaming/render_update.py:14-18](). |
| `preprocess_markdown_for_display` | A utility that fixes common LLM Markdown artifacts, such as missing blank lines before tables or lists, to ensure the Python-Markdown library parses them correctly [src/services/streaming/streaming_renderer.py:154-159](). |

Sources: `[src/services/streaming/block_boundary.py:14-90]()`, `[src/services/streaming/render_update.py:8-36]()`, `[src/services/streaming/streaming_renderer.py:189-215]()`

### ReasoningFilter
Modern models (like DeepSeek-R1 or O1) often emit "thinking" or "reasoning" blocks wrapped in `<reasoning>` tags. The `ReasoningFilter` is a state-machine based filter that strips these blocks from the primary display stream [src/services/streaming/reasoning_filter.py:13-17]().

*   **States**: Switches between `NORMAL` and `IN_REASONING` [src/services/streaming/reasoning_filter.py:8-10]().
*   **Placeholders**: Can trigger an `on_thinking_start` callback to update the UI (e.g., showing a "Thinking..." spinner) while discarding the actual reasoning text [src/services/streaming/reasoning_filter.py:61-66]().

Sources: `[src/services/streaming/reasoning_filter.py:1-87]()`

## Implementation Details

### Incremental Rendering Pipeline
The following sequence diagram shows how a single text chunk from an LLM is processed and rendered.

"Chunk Processing Sequence"
```mermaid
sequenceDiagram
    participant LLM as LLM Provider
    participant RF as ReasoningFilter
    participant SR as StreamingMarkdownRenderer
    participant BD as BlockBoundaryDetector
    participant SMB as StreamingMarkdownBrowser

    LLM->>RF: feed("chunk")
    RF->>SR: on_content("filtered text")
    SR->>BD: find_last_stable_boundary(pending)
    BD-->>SR: boundary_index
    SR->>SR: Convert stable text to HTML
    SR->>SMB: apply_render_update(RenderUpdate)
    SMB->>SMB: cursor.setPosition(_pending_start)
    SMB->>SMB: cursor.insertHtml(committed + pending)
```
Sources: `[src/services/streaming/reasoning_filter.py:33-36]()`, `[src/services/streaming/streaming_renderer.py:199-215]()`, `[src/views/streaming_markdown_browser.py:157-185]()`

### Markdown Preprocessing
To ensure consistent rendering across different LLM providers, the `streaming_renderer.py` module applies several regex-based corrections:
1.  **Soft Breaks**: Preserves single newlines as `<br>` tags outside of code blocks to match common chat UI expectations [src/services/streaming/streaming_renderer.py:124-128]().
2.  **Table Padding**: Ensures tables have a preceding blank line, as required by the `markdown` library's `tables` extension [src/services/streaming/streaming_renderer.py:34-40]().
3.  **List Correction**: Inserts blank lines between prose and list items to prevent them from being rendered as a single paragraph [src/services/streaming/streaming_renderer.py:85-89]().

Sources: `[src/services/streaming/streaming_renderer.py:34-159]()`

---

# Page: Transcript System & RLHF Feedback

# Transcript System & RLHF Feedback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/models/rlhf_models.py](src/services/models/rlhf_models.py)
- [src/services/rlhf_service.py](src/services/rlhf_service.py)
- [src/services/transcript_renderer.py](src/services/transcript_renderer.py)
- [src/services/transcript_service.py](src/services/transcript_service.py)

</details>



The Transcript System and RLHF (Reinforcement Learning from Human Feedback) service provide the auditing, visualization, and data collection backbone for BinAssist. While the streaming markdown renderer handles real-time output, the Transcript System manages a structured, persistent log of all interactions—including hidden agentic events like tool calls and plan updates. The RLHF service complements this by capturing user evaluations of model responses to facilitate future fine-tuning.

## Transcript Service

The `TranscriptService` is responsible for persisting and retrieving `TranscriptEvent` objects. It acts as a bridge between the raw `BNChatMessages` stored in the analysis database and a more granular event-driven log used for rendering complex UI components like tool cards and task checklists.

### Event Logging & Persistence
Events are stored in the `BNChatTranscriptEvents` table within the `analysis.db` [src/services/transcript_service.py:93-96](). The service supports backfilling events from existing chat history to ensure legacy conversations can be viewed in the modern transcript format [src/services/transcript_service.py:43-60]().

**Key Event Kinds (`TranscriptEventKind`):**
*   `ASSISTANT_MESSAGE` / `USER_MESSAGE`: Standard chat turns [src/services/transcript_service.py:65-67]().
*   `TOOL_CALL_REQUESTED` / `TOOL_CALL_COMPLETED`: Tracks the lifecycle of MCP tool executions [src/services/transcript_service.py:44-47]().
*   `TODO_UPDATED`: Captures snapshots of the ReAct agent's task list [src/services/transcript_renderer.py:71-72]().
*   `ITERATION_NOTICE`: Logs internal agent reasoning steps or loop counts [src/services/transcript_renderer.py:75-76]().

### Artifact Management
To prevent the SQLite database from bloating due to large tool outputs (e.g., a full disassembly dump), the service implements an artifact system. If a message exceeds `LARGE_ARTIFACT_THRESHOLD` (4000 characters), the content is offloaded to a file in the `transcript_artifacts` directory, and a `ArtifactRef` is stored in the database instead [src/services/transcript_service.py:25-32, 129-135]().

### Transcript Data Flow

The following diagram illustrates how natural language messages and agent actions are transformed into persistent transcript events.

**Transcript Event Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input / LLM Response"]
    end

    subgraph "Code Entity Space"
        B["QueryController"]
        C["TranscriptService"]
        D[("BNChatTranscriptEvents (SQLite)")]
        E["TranscriptRenderer"]
        F["transcript_artifacts (Filesystem)"]
    end

    A --> B
    B -- "append_event()" --> C
    C -- "Check Size > 4000" --> F
    C -- "INSERT" --> D
    D -- "get_transcript_events()" --> C
    C -- "render()" --> E
    E -- "HTML Generation" --> G["Sidebar UI"]
```
Sources: [src/services/transcript_service.py:24-32](), [src/services/transcript_service.py:122-135](), [src/services/transcript_renderer.py:16-34]()

---

## Transcript Renderer

The `TranscriptRenderer` transforms a sequence of `TranscriptEvent` objects into a rich HTML document. It uses a card-based layout to distinguish between different types of information.

### Grouping and Visualization
The renderer groups related events using a `correlation_id` [src/services/transcript_renderer.py:41-60](). For example, a `TOOL_CALL_REQUESTED`, `APPROVAL_DECISION`, and `TOOL_CALL_COMPLETED` sharing the same ID are collapsed into a single "Tool Card" [src/services/transcript_renderer.py:83-103]().

**UI Components:**
| Component | Event Type | Visual Style |
| :--- | :--- | :--- |
| **Message Card** | `ASSISTANT_MESSAGE`, `USER_MESSAGE` | Bubble with markdown rendering [src/services/transcript_renderer.py:67-70]() |
| **Tool Card** | `TOOL_CALL_*` | Status indicator (Pending/Executing/Completed) and expandable argument/result blocks [src/services/transcript_renderer.py:129-142]() |
| **Task Card** | `TODO_UPDATED` | Checklist showing completed vs. pending agent tasks [src/services/transcript_renderer.py:145-155]() |
| **Note Card** | `FINDING_ADDED`, `ITERATION_NOTICE` | Small informational banners for agent state changes [src/services/transcript_renderer.py:73-76]() |

### Interactive Elements
The renderer supports interactive state through a set of `expanded_keys`. When a user clicks "Show details" on a tool card, the UI triggers a `tool-expand` action, adding the `correlation_id` to the set and re-rendering the HTML to show the full JSON arguments and results [src/services/transcript_renderer.py:107-123]().

Sources: [src/services/transcript_renderer.py:39-61](), [src/services/transcript_renderer.py:63-81](), [src/services/transcript_renderer.py:83-143]()

---

## RLHF Feedback Service

The `RLHFService` is a singleton responsible for collecting "Reinforcement Learning from Human Feedback" data. It allows users to upvote or downvote model responses, which are then stored with full context (prompt, system message, and binary metadata) for future model fine-tuning or evaluation.

### Data Model
Feedback is encapsulated in the `RLHFFeedbackEntry` class [src/services/models/rlhf_models.py:9-18]().
*   **Prompt/Response**: The exact text exchanged.
*   **Feedback**: A boolean (True for upvote, False for downvote).
*   **Metadata**: A JSON string containing the filename, file size, and SHA256 of the binary being analyzed [src/services/models/rlhf_models.py:54-61]().

### Storage Implementation
The service maintains a `feedback` table in the `analysis.db` (or a fallback `binassist_rlhf.db`) [src/services/rlhf_service.py:53-72, 80-91](). It provides methods for storing new feedback and retrieving statistics (total upvotes vs. downvotes) [src/services/rlhf_service.py:101-136, 181-194]().

**RLHF Feedback Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        U["User Click (Upvote/Downvote)"]
        R["Model Response Text"]
    end

    subgraph "Code Entity Space"
        S["RLHFService (Singleton)"]
        M["RLHFFeedbackEntry"]
        D[("feedback table (analysis.db)")]
        B["BinaryNinja.user_directory()"]
    end

    U --> S
    R --> M
    S -- "store_feedback(RLHFFeedbackEntry)" --> D
    S -- "Path Discovery" --> B
```
Sources: [src/services/rlhf_service.py:25-40](), [src/services/rlhf_service.py:101-136](), [src/services/models/rlhf_models.py:9-31]()

### RLHF Statistics
The `get_feedback_stats()` method allows the UI to display aggregate performance metrics for a given model, calculating the ratio of helpful responses as perceived by the user [src/services/rlhf_service.py:181-200]().

Sources: [src/services/rlhf_service.py:181-205](), [src/services/models/rlhf_models.py:34-45]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin.json](plugin.json)
- [requirements.txt](requirements.txt)
- [src/controllers/query_controller.py](src/controllers/query_controller.py)
- [src/controllers/semantic_graph_controller.py](src/controllers/semantic_graph_controller.py)
- [src/services/analysis_db_service.py](src/services/analysis_db_service.py)
- [src/services/graphrag/graph_store.py](src/services/graphrag/graph_store.py)
- [src/services/graphrag/taint_analyzer.py](src/services/graphrag/taint_analyzer.py)
- [src/services/llm_providers/base_provider.py](src/services/llm_providers/base_provider.py)
- [src/services/llm_providers/gemini_oauth_provider.py](src/services/llm_providers/gemini_oauth_provider.py)
- [src/services/llm_providers/openai_oauth_provider.py](src/services/llm_providers/openai_oauth_provider.py)
- [src/services/mcp_client.py](src/services/mcp_client.py)
- [src/services/mcp_client_service.py](src/services/mcp_client_service.py)
- [src/services/models/mcp_models.py](src/services/models/mcp_models.py)
- [src/services/react/react_orchestrator.py](src/services/react/react_orchestrator.py)
- [src/services/settings_service.py](src/services/settings_service.py)
- [src/services/symgraph_service.py](src/services/symgraph_service.py)
- [src/views/semantic_graph_tab_view.py](src/views/semantic_graph_tab_view.py)
- [src/views/symgraph_tab_view.py](src/views/symgraph_tab_view.py)

</details>



This glossary defines technical terms, abbreviations, and domain-specific concepts used within the BinAssist codebase. It serves as a reference for onboarding engineers to understand the mapping between high-level reverse engineering concepts and their concrete implementations in the code.

## Core System Terms

### ReAct (Reasoning + Acting)
An autonomous agent framework that enables the LLM to perform multi-step analysis by interleaving reasoning traces ("Thoughts") with tool executions ("Actions").
*   **Implementation**: Managed by the `ReActOrchestrator` [src/services/react/react_orchestrator.py:40-46]().
*   **Data Flow**: The orchestrator runs a loop of `Planning` -> `Investigation` -> `Synthesis` [src/services/react/react_orchestrator.py:158-210]().
*   **Key Classes**: `ReActOrchestratorThread` [src/controllers/query_controller.py:33]() and `TodoListManager` [src/services/react/react_orchestrator.py:68]().

### MCP (Model Context Protocol)
An open standard that allows BinAssist to connect to external tool servers (like [BinAssistMCP](https://github.com/jtang613/BinAssistMCP)) to provide the LLM with capabilities like reading memory, patching bytes, or searching the symbol table.
*   **Implementation**: Handled by `MCPClientService` [src/services/mcp_client_service.py:15]() and `MCPToolOrchestrator` [src/services/mcp_tool_orchestrator.py:18]().
*   **Transports**: Supports `stdio`, `SSE`, and `StreamableHTTP` [src/services/settings_service.py:132]().

### GraphRAG
A Retrieval-Augmented Generation pattern that uses a knowledge graph instead of a flat vector database. It represents functions as nodes and calls/data-flow as edges to provide structural context to the LLM.
*   **Implementation**: `GraphRAGService` [src/controllers/semantic_graph_controller.py:41]() and `GraphStore` [src/services/graphrag/graph_store.py:30]().
*   **Storage**: Backed by the `graph_nodes` and `graph_edges` tables in `analysis.db` [src/services/analysis_db_service.py:157-190]().

---

## Technical Concept Mapping

The following diagram bridges natural language analysis concepts to the specific classes and services in the BinAssist codebase.

**Concept to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Explain this function'"]
        B["'Find a path from recv to strcpy'"]
        C["'Rename all sub_ functions'"]
        D["'What does this binary do?'"]
    end

    subgraph "Code Entity Space"
        A --> E["ExplainController"]
        B --> F["TaintAnalyzer"]
        C --> G["ActionsService"]
        D --> H["GraphRAGQueryEngine"]
    end

    subgraph "Data Persistence"
        E & F & G & H --> I["AnalysisDBService (analysis.db)"]
        J["SettingsService (settings.db)"]
    end

    E -.-> K["LLMProviderFactory"]
    H -.-> L["GraphStore"]
```
**Sources**: [src/controllers/query_controller.py:10-18](), [src/services/analysis_db_service.py:29-33](), [src/services/graphrag/graph_store.py:30-34](), [src/controllers/semantic_graph_controller.py:35-50]()

---

## Database & Persistence Terms

| Term | Definition | File Pointer |
| :--- | :--- | :--- |
| **Analysis DB** | SQLite database (`analysis.db`) storing binary-specific data like summaries, chat history, and graph nodes. | [src/services/analysis_db_service.py:29]() |
| **Settings DB** | SQLite database (`settings.db`) storing global config, LLM provider credentials, and MCP server paths. | [src/services/settings_service.py:27]() |
| **FTS5** | SQLite Full-Text Search extension used for semantic searching of function summaries. | [src/services/analysis_db_service.py:144]() |
| **Binary Hash** | SHA256 of the binary used as a primary key to separate analysis data between different files. | [src/services/analysis_db_service.py:32]() |

---

## Analysis & Graph Terms

### Taint Analysis
The process of tracking data flow from a "source" (e.g., network input) to a "sink" (e.g., a dangerous function like `memcpy`).
*   **Implementation**: `TaintAnalyzer` [src/services/graphrag/taint_analyzer.py:15]().
*   **Edges**: Generates `TAINT_FLOWS_TO` and `VULNERABLE_VIA` edge types [README.md:58-61]().

### Community Detection
Clustering functions into groups based on their call relationships to infer high-level modules (e.g., "Crypto Module", "Network Stack").
*   **Implementation**: `CommunityDetector` using the Label Propagation algorithm [src/services/graphrag/community_detector.py:18]().
*   **Storage**: Results stored in the `graph_communities` table [src/services/analysis_db_service.py:204]().

### SymGraph
The collaborative layer of BinAssist that allows multiple researchers to push and pull symbols and graph data to a central server.
*   **Implementation**: `SymGraphService` [src/services/symgraph_service.py:103]().
*   **Merge Policies**: `upsert`, `prefer_local`, and `replace` [src/views/symgraph_tab_view.py:59-61]().

---

## UI & Streaming Terms

### Streaming Renderer
A pipeline that takes incremental tokens from an LLM and renders them as Markdown in real-time while filtering out internal "reasoning" tags.
*   **Implementation**: `StreamingMarkdownRenderer` [src/controllers/query_controller.py:25]() and `ReasoningFilter` [src/controllers/query_controller.py:27]().

### Transcript
An HTML-based event log that displays the "thought process" of the ReAct agent, including tool cards and status updates.
*   **Implementation**: `TranscriptService` [src/services/transcript_service.py:30]() and `TranscriptRenderer` [src/services/transcript_renderer.py:31]().

---

## Data Flow: LLM Request Pipeline

The following diagram illustrates how a user query travels through the system to an LLM and back to the UI.

**LLM Query Data Flow**
```mermaid
sequenceDiagram
    participant UI as QueryTabView
    participant CTRL as QueryController
    participant THREAD as LLMQueryThread
    participant FACT as LLMProviderFactory
    participant PROV as BaseLLMProvider
    participant API as LLM API (OpenAI/Anthropic)

    UI->>CTRL: submit_query(text)
    CTRL->>CTRL: _prepare_messages(context)
    CTRL->>THREAD: start(messages, config)
    THREAD->>FACT: create_provider(config)
    FACT-> PROV: Instantiate (e.g. OpenAIProvider)
    THREAD->>PROV: chat_completion_stream(request)
    PROV->>API: HTTP POST /v1/chat/completions
    API-->>PROV: Token Stream
    PROV-->>THREAD: Yield Tokens
    THREAD-->>CTRL: response_chunk(token)
    CTRL-->>UI: Update Markdown View
```
**Sources**: [src/controllers/query_controller.py:52-77](), [src/services/llm_providers/provider_factory.py:19](), [src/services/llm_providers/base_provider.py:9]()

---

## Abbreviations

*   **HLIL / MLIL / LLIL**: High, Medium, and Low Level Intermediate Languages in Binary Ninja [README.md:19]().
*   **RLHF**: Reinforcement Learning from Human Feedback; used in the `RLHFService` to collect upvotes/downvotes on LLM responses [src/services/rlhf_service.py:22]().
*   **SOA**: Service Oriented Architecture; the design pattern used to separate logic into standalone services [src/services/symgraph_service.py:6]().
*   **WAL**: Write-Ahead Logging; the SQLite journal mode used for thread-safe database access [src/services/analysis_db_service.py:87]().

**Sources**: [README.md:1-100](), [src/services/analysis_db_service.py:1-100](), [src/services/settings_service.py:1-100](), [src/services/symgraph_service.py:1-100](), [src/controllers/query_controller.py:1-100](), [src/controllers/semantic_graph_controller.py:1-100]()