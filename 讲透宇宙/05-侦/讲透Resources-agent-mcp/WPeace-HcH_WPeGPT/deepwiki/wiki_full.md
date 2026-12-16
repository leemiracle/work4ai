# Page: WPeGPT Overview

# WPeGPT Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ZH_CN.md](README.ZH_CN.md)
- [README.md](README.md)

</details>



WPeGPT is a sophisticated IDA Pro plugin designed to integrate Large Language Models (LLMs) into the binary analysis workflow. Originally inspired by Gepetto, WPeGPT has evolved into a multi-component architecture that supports both interactive analyst-driven exploration and fully automated, headless binary auditing.

The system leverages AI to explain function logic, rename variables, identify vulnerabilities, and generate exploits directly within the IDA environment or as part of an external analysis pipeline.

### System Capabilities
*   **Intelligent Analysis**: Automated categorization of strings into 10 behavioral buckets (e.g., networking, crypto, injection) [README.md:40-40]().
*   **IoC Extraction**: Automated extraction and decryption of network indicators (IPs, domains, C2 addresses) [README.md:41-41]().
*   **Prioritized Auditing**: A scoring system that ranks functions by "suspiciousness" using keyword matching and call tree analysis [README.md:42-42]().
*   **Automated Reporting**: Generation of structured JSON and human-readable Markdown reports [README.md:44-44]().

---

### High-Level Architecture

WPeGPT operates using a two-component model: an **IDA-resident plugin** that interacts with the Hex-Rays decompiler and an **external controller** that orchestrates complex analysis tasks via a custom TCP protocol.

#### Component Interaction Diagram
This diagram illustrates how the natural language requests from the analyst or controller are translated into code-level operations within IDA Pro.

```mermaid
graph TD
    subgraph "External Space"
        [Controller] --> |"JSON-RPC over TCP"| [WPeServer]
        [Controller] --> |"HTTPS"| [LLM_API]
    end

    subgraph "IDA Pro Process"
        [WPeServer] --> |"Command Dispatch"| [WPeGPT_Plugin]
        [WPeGPT_Plugin] --> |"Decompile"| [HexRays_Decompiler]
        [WPeGPT_Plugin] --> |"Write Comments/Names"| [IDA_Database]
        [Analyst_UI] --> |"Hotkeys/Menu"| [WPeGPT_Plugin]
    end

    [WPeGPT_Plugin] -.-> |"Async Requests"| [LLM_API]

    style [WPeServer] stroke-dasharray: 5 5
```
**Sources:** [README.md:26-30](), [README.md:58-58]()

---

### Core Components

The codebase is organized into three primary functional areas:

| Component | File / Directory | Role |
| :--- | :--- | :--- |
| **IDA Plugin** | `WPeGPT.py` | The main entry point for IDA. Handles UI integration, hotkeys, and direct AI queries. |
| **Configuration** | `WPeGPT_Config/config.py` | Centralized settings for API keys, models, proxies, and analysis thresholds. |
| **Automation Controller** | `wpe_ai_controller.py` | External script that manages the three-phase automated analysis pipeline. |

For a deep dive into the internal mechanics of these components, see [Core Architecture](#2).

---

### Automated Analysis Pipeline

WPeGPT v3.0 introduces a structured pipeline to move from a raw binary to a finished report without manual intervention. This pipeline is driven by `wpe_ai_controller.py` which communicates with the `WPeServer` running inside IDA.

#### Pipeline Flow: From Code to Intelligence
This diagram maps the logical analysis phases to the specific code entities responsible for them.

```mermaid
graph LR
    subgraph "Phase 1: Global Scan"
        P1["_extract_network_addresses"]
    end

    subgraph "Phase 2: Critical Path"
        P2["_rank_functions"]
    end

    subgraph "Phase 3: Deep Dive"
        P3["_generate_conclusion"]
    end

    P1 --> P2
    P2 --> P3

    subgraph "Code Entity Mapping"
        P1 --- F1["Strings Table"]
        P2 --- F2["Call Tree / BFS"]
        P3 --- F3["Shellcode Heuristics"]
    end
```
**Sources:** [README.md:31-31](), [README.md:58-58]()

For detailed information on these phases and the different analysis modes (`light`, `full`, `vuln`), see [Automated Analysis Pipeline](#3).

---

### Navigating the Wiki

To explore specific aspects of WPeGPT, follow the links below:

*   **[Getting Started: Installation & Configuration](#1.1)**: Setup instructions, dependency management (`requirements.txt`), and configuring `config.py` for different LLM providers like OpenAI or DeepSeek.
*   **[Interactive Usage: IDA Pro UI Integration](#1.2)**: Guide to using the plugin manually, including keyboard shortcuts (e.g., `Ctrl+Alt+G` for analysis) and the pseudocode context menu.
*   **[Core Architecture](#2)**: Technical details on `WPeServer`, the threading model, and the `WPeAIController`.
*   **[AI Integration & LLM Communication](#4)**: Details on prompt engineering (`_PROMPTS_CN`/`EN`), API transport, and proxy handling.
*   **[Output & Reporting](#5)**: Documentation on how results are stored in the `.idb` and the structure of the `WPeAI_Results` directory.

**Sources:** [README.md:60-109]()

---

# Page: Getting Started: Installation & Configuration

# Getting Started: Installation & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [WPeGPT_Config/config.py](WPeGPT_Config/config.py)
- [requirements.txt](requirements.txt)

</details>



This page provides a comprehensive guide for setting up WPeGPT within the IDA Pro environment. It covers the installation of Python dependencies, the deployment of plugin files, and the detailed configuration of AI models and analysis parameters.

## Installation Process

WPeGPT requires a functioning IDA Pro installation with **Python 3** support. The installation is divided into two primary steps: environment preparation and plugin deployment.

### 1. Environment Preparation
The plugin relies on the `openai` client library for LLM communication and `httpx` for network transport. These must be installed into the Python environment used by IDA Pro.

```bash
pip install -r ./requirements.txt
```

> **Note on Proxy Issues:** If you encounter connection errors while using a proxy, ensure your `urllib3` version is compatible. Version 1.26 has known issues; `v1.25.11` is recommended [README.md:129-133]().

### 2. Plugin Deployment
To install the plugin, the main script and its configuration directory must be moved to the IDA plugins folder [README.md:78-80]():
1. Locate your IDA Pro installation directory.
2. Copy `WPeGPT.py` into the `plugins/` directory.
3. Copy the entire `WPeGPT_Config/` folder into the `plugins/` directory.
4. Restart IDA Pro to initialize the plugin.

**Sources:** [README.md:60-83](), [requirements.txt:1-2]()

---

## Configuration (`config.py`)

All behavioral aspects of WPeGPT are governed by `WPeGPT_Config/config.py`. This file centralizes API credentials, model selection, and the heuristic limits for the automated analysis pipeline.

### AI Model and API Settings
WPeGPT supports any OpenAI-compatible API, including DeepSeek and Aliyun DashScope.

| Configuration Key | Description |
|:---|:---|
| `MODEL` | The specific model identifier (e.g., `gpt-4-turbo`, `deepseek-chat`) [WPeGPT_Config/config.py:7](). |
| `API_KEY` | Your authentication token for the AI provider [WPeGPT_Config/config.py:10](). |
| `API_BASE_URL` | The endpoint for the API provider (e.g., `https://api.deepseek.com`) [WPeGPT_Config/config.py:13](). |
| `FORWARD_PROXY` | Local proxy address (e.g., `http://127.0.0.1:7890`) if required [WPeGPT_Config/config.py:21](). |
| `ZH_CN` | Boolean flag: `True` for Chinese output, `False` for English [WPeGPT_Config/config.py:17](). |

### Analysis Pipeline Tuning
The automated analysis engine uses these constants to balance depth versus execution time.

| Configuration Key | Purpose |
|:---|:---|
| `MAX_WORKERS` | Number of concurrent threads for AI queries (default: 5) [WPeGPT_Config/config.py:24](). |
| `ANALYSIS_MODE` | Default mode for Auto-WPeGPT (`light`, `full`, or `vuln`) [WPeGPT_Config/config.py:30](). |
| `MAX_CRITICAL_LIGHT` | Top N functions to analyze in Phase 2 during `light` mode [WPeGPT_Config/config.py:35](). |
| `MAX_CRITICAL_FULL` | Top N functions to analyze in Phase 2 during `full` mode [WPeGPT_Config/config.py:36](). |
| `MAX_FULL_SCAN` | Limit for Phase 3 (Full Scan) analysis (0 = unlimited) [WPeGPT_Config/config.py:42](). |

**Sources:** [WPeGPT_Config/config.py:1-42]()

---

## Data Flow: From Configuration to Code Entity

The following diagrams illustrate how the configuration parameters translate into active objects and logic within the WPeGPT ecosystem.

### AI Client Initialization
This diagram shows how `WPeGPT_Config/config.py` variables are consumed by the plugin to establish communication with LLM providers.

**Title: Configuration to AI Engine Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Config)"
        CFG_MODEL["MODEL: 'deepseek-chat'"]
        CFG_KEY["API_KEY: 'sk-...'"]
        CFG_URL["API_BASE_URL: 'https://...'"]
        CFG_PROXY["FORWARD_PROXY: 'http://...'"]
    end

    subgraph "Code Entity Space (WPeGPT.py)"
        CLIENT_FACTORY["_build_client() function"]
        CLIENT_OBJ["openai.OpenAI Instance"]
        HTTP_CLIENT["httpx.Client (with Proxy)"]
    end

    CFG_MODEL --> CLIENT_FACTORY
    CFG_KEY --> CLIENT_FACTORY
    CFG_URL --> CLIENT_FACTORY
    CFG_PROXY --> HTTP_CLIENT
    
    HTTP_CLIENT --> CLIENT_OBJ
    CLIENT_FACTORY --> CLIENT_OBJ
```
**Sources:** [WPeGPT_Config/config.py:7-21](), [README.md:70-76]()

### Analysis Mode Logic
This diagram bridges the user-selected `ANALYSIS_MODE` to the specific execution phases managed by the controller.

**Title: Analysis Mode Execution Flow**
```mermaid
graph LR
    subgraph "Natural Language Space (Modes)"
        MODE_LIGHT["'light' Mode"]
        MODE_FULL["'full' Mode"]
        MODE_VULN["'vuln' Mode"]
    end

    subgraph "Code Entity Space (wpe_ai_controller.py)"
        PHASE1["Phase 1: Global Scan"]
        PHASE2["Phase 2: Critical Path"]
        PHASE3["Phase 3: Full Scan"]
        SCORE_FUNC["_rank_functions()"]
    end

    MODE_LIGHT --> PHASE1
    MODE_LIGHT --> PHASE2
    
    MODE_FULL --> PHASE1
    MODE_FULL --> PHASE2
    MODE_FULL --> PHASE3
    
    MODE_VULN --> PHASE2
    
    PHASE2 --> SCORE_FUNC
```
**Sources:** [WPeGPT_Config/config.py:27-42](), [README.md:32-38]()

---

## Summary of Analysis Modes

| Mode | Phase 1 (Strings) | Phase 2 (Critical Path) | Phase 3 (Full) | Target Use Case |
|:---|:---:|:---:|:---:|:---|
| `light` | Yes | Yes (Top 50) | No | Fast malware triage (2-5 min) |
| `full` | Yes | Yes (Top 30) | Yes (Top 200) | Deep binary understanding (10-30 min) |
| `vuln` | No | Yes (Top 30) | No | Security auditing/Bug hunting (5-20 min) |

**Sources:** [README.md:34-38](), [WPeGPT_Config/config.py:30-42]()

---

# Page: Interactive Usage: IDA Pro UI Integration

# Interactive Usage: IDA Pro UI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMG/menuInEdit.png](IMG/menuInEdit.png)
- [IMG/menuInPseudocode.png](IMG/menuInPseudocode.png)
- [IMG/useExample.gif](IMG/useExample.gif)
- [WPeGPT.py](WPeGPT.py)

</details>



This page documents how security analysts interact with WPeGPT directly within the IDA Pro interface. It covers the registration of UI hooks, the implementation of action handlers, and the synchronization of AI-generated data back into the IDA database (`.idb`/`.i64`).

## UI Integration Overview

WPeGPT integrates into IDA Pro through three primary interfaces:
1.  **Keyboard Shortcuts**: Rapid access to common AI analysis tasks.
2.  **Right-Click Context Menus**: Targeted analysis of specific functions or variables within the Pseudocode (Hex-Rays) window.
3.  **Menu Bar**: Global controls located under `Edit -> WPeGPT`.

The integration is managed by the `myplugin_WPeChatGPT` class, which serves as the `PLUGIN_ENTRY` point [WPeGPT.py:1083-1110]().

### Sources:
- [WPeGPT.py:1083-1110]()

## Keyboard Shortcuts and Action Handlers

WPeGPT registers several `idaapi.action_handler_t` classes to process user requests. These are bound to specific hotkeys during the plugin initialization in the `init` method of `myplugin_WPeChatGPT` [WPeGPT.py:1012-1064]().

| Action | Shortcut | Handler Class | Description |
| :--- | :--- | :--- | :--- |
| **Explain** | `Ctrl+Alt+G` | `ExplainHandler` | Decompiles the current function and requests a natural language explanation from the LLM. |
| **Rename** | `Ctrl+Alt+R` | `RenameHandler` | Analyzes function logic to suggest meaningful names for the function and its local variables. |
| **Vulnerability** | `Ctrl+Alt+E` | `VulnHandler` | Scans the current function for common software vulnerabilities (e.g., buffer overflows, logic flaws). |
| **WPeAI Auto** | `Ctrl+Alt+W` | `AutoHandler` | Launches the external `wpe_ai_controller.py` for automated pipeline analysis. |

### Data Flow: UI to AI Task
When a shortcut is pressed, the handler's `activate` method is called. The following diagram illustrates the flow from the user interaction to the asynchronous task management:

**UI Interaction Flow**
```mermaid
graph TD
    User["User (IDA Pseudocode Window)"] -- "Ctrl+Alt+G" --> Handler["ExplainHandler.activate()"]
    Handler -- "Get Current EA" --> IDA["idaapi.get_screen_ea()"]
    Handler -- "Decompile" --> HexRays["ida_hexrays.decompile()"]
    Handler -- "Request Task" --> TaskMgr["_start_async_ai_task()"]
    TaskMgr -- "Build Client" --> Factory["_build_client()"]
    Factory -- "Query LLM" --> LLM["LLM Provider (OpenAI/DeepSeek)"]
    LLM -- "Response" --> TaskMgr
    TaskMgr -- "Sync to IDB" --> Sync["ida_kernwin.execute_sync()"]
```

### Sources:
- [WPeGPT.py:1012-1064]() (Shortcut registration)
- [WPeGPT.py:657-674]() (ExplainHandler)
- [WPeGPT.py:734-751]() (RenameHandler)
- [WPeGPT.py:778-795]() (VulnHandler)
- [WPeGPT.py:873-903]() (AutoHandler)

## Pseudocode Context Menu Integration

WPeGPT hooks into the Hex-Rays context menu using the `WPe_Menu_Context` class, which inherits from `idaapi.UI_Hooks` [WPeGPT.py:977-999]().

### Menu Population
The `populating_widget_popup` method checks if the active widget is a Pseudocode view (`BWN_PSEUDOCODE`). If so, it attaches the WPeGPT action group to the right-click menu [WPeGPT.py:983-997](). This allows analysts to highlight specific code blocks or right-click anywhere in a function to trigger AI analysis.

### Variable Renaming Implementation
The `RenameHandler` specifically interacts with `ida_hexrays.rename_lvar` to apply AI-suggested names to local variables [WPeGPT.py:760-773](). It parses the AI response (expected in a specific format like `new_name || reason`) and updates the IDA database.

### Sources:
- [WPeGPT.py:977-999]() (UI Hooks)
- [WPeGPT.py:760-773]() (Variable Renaming)

## Edit Menu Bar

For users who prefer mouse-driven interaction or need to access global automation, WPeGPT adds a submenu to the IDA top menu bar.

**Menu Path**: `Edit -> WPeGPT`

Items included in this menu:
*   **WPeAI_AutoAnalysis**: Triggers the `AutoHandler` to start the three-phase automated pipeline [WPeGPT.py:873-903]().
*   **ExplainFunction**: Triggers `ExplainHandler`.
*   **RenameFunction**: Triggers `RenameHandler`.
*   **FindVulnerability**: Triggers `VulnHandler`.

### Sources:
- [WPeGPT.py:1046-1064]() (Menu attachment)

## Technical Detail: Asynchronous Execution

To prevent IDA Pro from freezing during network I/O with LLM APIs, all UI actions utilize the `_start_async_ai_task` wrapper [WPeGPT.py:612-637]().

1.  **Threading**: The task is spawned in a new `threading.Thread` [WPeGPT.py:636]().
2.  **State Management**: Tasks are tracked in the global `_wpe_tasks` dictionary with unique `task_id`s [WPeGPT.py:41]().
3.  **Thread Safety**: When the AI returns a result, the plugin uses `ida_kernwin.execute_sync` with the `MFF_WRITE` flag to safely update the IDA database from a background thread [WPeGPT.py:646-655]().

**Code Entity Association: UI to Database Write**
```mermaid
graph LR
    subgraph "Natural Language Space"
        AI_Resp["AI Response Text"]
        Explain["Explanation/Comments"]
        Names["Suggested Variable Names"]
    end

    subgraph "Code Entity Space"
        WPeGPT_py["WPeGPT.py"]
        CMD_Dispatch["_start_async_ai_task"]
        IDB_Write["idc.set_func_cmt"]
        LVAR_Rename["ida_hexrays.rename_lvar"]
    end

    AI_Resp --> WPeGPT_py
    WPeGPT_py --> CMD_Dispatch
    CMD_Dispatch -- "Sync Write" --> IDB_Write
    CMD_Dispatch -- "Sync Rename" --> LVAR_Rename
    IDB_Write --> IDA_DB[(".idb / .i64 Database")]
    LVAR_Rename --> IDA_DB
```

### Sources:
- [WPeGPT.py:41]() (Task dictionary)
- [WPeGPT.py:612-637]() (Async task start)
- [WPeGPT.py:646-655]() (Sync execution)
- [WPeGPT.py:722-727]() (Comment writing logic)

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WPeGPT.py](WPeGPT.py)
- [WPeGPT_Config/wpe_ai_controller.py](WPeGPT_Config/wpe_ai_controller.py)

</details>



WPeGPT employs a decoupled, two-component architecture designed to bridge the gap between static binary analysis in IDA Pro and the dynamic reasoning capabilities of Large Language Models (LLMs). The system consists of an **IDA-resident Plugin** (server-side) and an **External AI Controller** (client-side).

### System Overview

The architecture is built to support both interactive manual analysis and fully automated, headless binary auditing. By offloading heavy orchestration and LLM communication to an external process, the IDA Pro UI remains responsive during long-running analysis tasks.

#### Component Interaction Diagram
The following diagram illustrates how the components communicate via a JSON-RPC over TCP protocol.

**Diagram: WPeGPT Component Interaction**
```mermaid
graph TD
    subgraph "External Controller Space (Python Process)"
        ["wpe_ai_controller.py"] -- "JSON-RPC (TCP)" --> ["IDAConnection"]
        ["wpe_ai_controller.py"] -- "HTTPS" --> ["AIEngine (LLM)"]
    end

    subgraph "IDA Pro Space (IDA Process)"
        ["WPeServer (TCP Thread)"] -- "Internal Dispatch" --> ["WPeCommandHandler"]
        ["WPeCommandHandler"] -- "IDA API Calls" --> ["IDA SDK / Hex-Rays"]
        ["PLUGIN_ENTRY (WPeGPT.py)"] -- "Registers" --> ["WPeCommandHandler"]
        ["UI Callbacks (Hotkeys/Menus)"] -- "Async Tasks" --> ["WPeGPT.py Task Manager"]
    end

    ["IDAConnection"] <--> ["WPeServer (TCP Thread)"]
```
**Sources:** 
- `WPeGPT.py` Plugin Entry: [WPeGPT.py:843-858]()
- `WPeServer` implementation: [WPeGPT.py:648-672]()
- `wpe_ai_controller.py` logic: [WPeGPT_Config/wpe_ai_controller.py:615-640]()

---

### Core Components

#### 1. WPeGPT.py: The IDA Plugin
The primary entry point within IDA Pro. It initializes the UI, registers hotkeys, and manages the internal state of AI tasks. It acts as the "Server" for external commands and the "Manager" for internal UI-driven requests.
*   **Key Responsibilities:** UI integration, prompt template management, and thread-safe database synchronization via `execute_sync`.
*   **Details:** See [WPeGPT.py: The IDA Plugin](#2.1).

#### 2. WPeServer: TCP Command Interface
An embedded TCP server running in a background thread within IDA. It allows external scripts to query IDA for functions, strings, and decompiled code, or to write back analysis results (comments/renames).
*   **Key Responsibilities:** Listening on a local port, parsing JSON-RPC commands, and dispatching them to `WPeCommandHandler`.
*   **Details:** See [WPeServer: TCP Command Interface](#2.2).

#### 3. wpe_ai_controller.py: External Orchestration Controller
A standalone Python script that drives the "Automated Analysis Pipeline." It connects to the `WPeServer`, retrieves binary metadata, and orchestrates complex multi-phase analysis using a thread pool for concurrent LLM queries.
*   **Key Responsibilities:** Port discovery, BFS call-tree traversal, function ranking, and report generation.
*   **Details:** See [wpe_ai_controller.py: External Orchestration Controller](#2.3).

---

### Threading & Data Flow

WPeGPT utilizes a multi-threaded model to ensure IDA Pro does not hang during network-bound LLM operations.

| Component | Threading Model | Data Flow Direction |
| :--- | :--- | :--- |
| **Interactive UI** | Spawns `_start_async_ai_task` | IDA -> LLM -> IDA (Sync Write) |
| **WPeServer** | Dedicated `_accept_loop` thread | External Client -> WPeCommandHandler -> IDA |
| **AI Controller** | `ThreadPoolExecutor` (Concurrent) | IDA -> Controller -> LLM -> IDA |

#### Data Flow: Code Entity to AI Space
This diagram maps how internal IDA entities (functions, strings) are transformed into LLM prompts and eventually written back as database annotations.

**Diagram: Entity Transformation Flow**
```mermaid
graph LR
    subgraph "Code Entity Space (IDA)"
        [func_t] -- "ida_hexrays.decompile" --> [Pseudocode]
        [Strings] -- "idautils.Strings" --> [StringTable]
    end

    subgraph "Natural Language Space (LLM)"
        [Pseudocode] -- "WPeGPT.py: _PROMPTS_CN" --> [Prompt Template]
        [Prompt Template] -- "OpenAI API" --> [AI Explanation]
    end

    [AI Explanation] -- "idc.set_func_cmt" --> [WPeChat_START Annotation]
```
**Sources:**
- Prompt Construction: [WPeGPT.py:465-510]()
- Database Writeback: [WPeGPT.py:534-548]()
- Decompilation Command: [WPeGPT.py:101-105]()

---

### Key Architectural Patterns

*   **Port Discovery Mechanism:** Since multiple IDA instances might be running, `WPeServer` writes a `.wpe_server_port_[PID]` file to the system temp directory [WPeGPT.py:660-665](). The controller scans these files to identify which IDA instance to control [WPeGPT_Config/wpe_ai_controller.py:49-63]().
*   **Thread-Safe Writes:** Any modification to the IDA database from the TCP server or async tasks must use `ida_kernwin.execute_sync` with the `MFF_WRITE` flag to prevent race conditions and crashes [WPeGPT.py:538-542]().
*   **State Persistence:** Analysis results are tagged with `WPeChat_START` and `WPeChat_END` in comments. The controller checks for these tags to avoid redundant (and costly) re-analysis of functions [WPeGPT_Config/wpe_ai_controller.py:480-485]().

**Sources:**
- `execute_sync` usage: [WPeGPT.py:540]()
- Port file creation: [WPeGPT.py:663]()
- Command Dispatcher: [WPeGPT.py:51-58]()

---

# Page: WPeGPT.py: The IDA Plugin

# 2.1 WPeGPT.py: The IDA Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WPeGPT.py](WPeGPT.py)

</details>



`WPeGPT.py` serves as the primary entry point and resident component of the WPeGPT framework within IDA Pro. It implements the IDA plugin interface, manages the local TCP server for external orchestration, handles asynchronous AI communication, and provides the UI integration for interactive analysis.

## Plugin Entry & Initialization

The plugin follows the standard IDA Pro SDK pattern for Python plugins. It defines `myplugin_WPeChatGPT` which inherits from `idaapi.plugin_t` and exports `PLUGIN_ENTRY` to register the tool in the IDA environment.

### Key Lifecycle Components

*   **`init()`**: Checks for AI dependencies (`openai`, `httpx`) and loads the configuration from `WPeGPT_Config/config.py` [[WPeGPT.py:17-35]]().
*   **`run(arg)`**: The main execution loop. It initializes the `WPeServer` (see Section 2.2) to allow external control and attaches the context menu actions to the Hex-Rays pseudocode window [[WPeGPT.py:900-915]]().
*   **`term()`**: Ensures the background TCP server is shut down and task threads are joined when IDA closes [[WPeGPT.py:922-930]]().

### Natural Language to Code Entity Space: Entry Point
| Natural Language Concept | Code Entity (WPeGPT.py) | Role |
| :--- | :--- | :--- |
| **Plugin Class** | `myplugin_WPeChatGPT` [[WPeGPT.py:875]]() | Main plugin lifecycle manager. |
| **Hotkeys** | `_hotkeys` [[WPeGPT.py:882]]() | Maps keys (e.g., `Ctrl-Alt-G`) to analysis actions. |
| **Task Queue** | `_wpe_tasks` [[WPeGPT.py:41]]() | Global dictionary tracking async AI request states. |
| **Command Dispatcher** | `WPeCommandHandler` [[WPeGPT.py:47]]() | Maps incoming TCP JSON-RPC calls to IDA API actions. |

Sources: [[WPeGPT.py:17-47]](), [[WPeGPT.py:875-930]]()

## Command Dispatch Table: WPeCommandHandler

The `WPeCommandHandler` class acts as the bridge between the external controller (`wpe_ai_controller.py`) and the IDA Pro internal database. It uses a dynamic dispatch mechanism via `getattr` to route commands to specific methods prefixed with `cmd_` [[WPeGPT.py:51-58]]().

### Core Command Implementation

| Command Method | IDA API Used | Purpose |
| :--- | :--- | :--- |
| `cmd_get_info` | `idc.get_inf_attr`, `idaapi.get_inf_structure` | Retrieves binary architecture, entry point, and segment list [[WPeGPT.py:60-83]](). |
| `cmd_get_functions` | `idautils.Functions` | Enumerates all functions in the database with their sizes [[WPeGPT.py:85-92]](). |
| `cmd_get_function_detail`| `ida_hexrays.decompile` | Generates pseudocode for a specific function address [[WPeGPT.py:94-107]](). |
| `cmd_get_strings` | `idautils.Strings` | Scans the binary for strings within a specific length range [[WPeGPT.py:109-117]](). |
| `cmd_set_comment` | `idc.set_func_cmt`, `idc.set_cmt` | Writes AI-generated explanations back to the IDB [[WPeGPT.py:228-245]](). |

Sources: [[WPeGPT.py:47-245]]()

## Async AI Task Management

To prevent IDA Pro from freezing during long-running LLM network requests, `WPeGPT.py` implements an asynchronous task manager.

### The Task Lifecycle
1.  **Trigger**: A UI action or shortcut calls `_start_async_ai_task` [[WPeGPT.py:643]]().
2.  **Thread Spawning**: A new `threading.Thread` is created to execute `_wpe_ai_task_thread`.
3.  **AI Query**: The thread calls `_build_client` to get an OpenAI-compatible client and sends the formatted prompt [[WPeGPT.py:615-635]]().
4.  **Synchronization**: Once the AI responds, the thread uses `ida_kernwin.execute_sync` with the `MFF_WRITE` flag to safely update the IDA database from a background thread [[WPeGPT.py:588-605]]().

### Database Write Synchronization
IDA is single-threaded regarding database (IDB) modifications. `WPeGPT.py` uses a wrapper `_sync_write_action` to ensure all AI results are written back correctly.

```mermaid
sequenceDiagram
    participant UI as IDA UI/Hotkeys
    participant TM as Task Manager (_wpe_tasks)
    participant AI as LLM Provider (API)
    participant IDB as IDA Database (Main Thread)

    UI->>TM: _start_async_ai_task(prompt_type)
    TM->>AI: Thread: _wpe_ai_task_thread (HTTP POST)
    Note over AI: LLM Processing...
    AI-->>TM: Return JSON Response
    TM->>IDB: execute_sync(MFF_WRITE, _sync_write_action)
    Note right of IDB: set_func_cmt / rename_lvar
    IDB-->>UI: Update Pseudocode View
```
Sources: [[WPeGPT.py:575-650]](), [[WPeGPT.py:41-44]]()

## AI Client Factory & Prompt Templates

### AI Client Factory (`_build_client`)
The `_build_client` function instantiates the communication layer. It supports:
*   **Custom Base URLs**: Allows switching between OpenAI, DeepSeek, or local models [[WPeGPT.py:539]]().
*   **Proxy Support**: Configures `httpx.Client` with `FORWARD_PROXY` settings if defined in `config.py` [[WPeGPT.py:545-555]]().

### Prompt Templates
Prompts are stored in `_PROMPTS_CN` (Chinese) and `_PROMPTS_EN` (English) dictionaries. Each template is designed for a specific analysis goal:
*   **`explain`**: Summarizes function logic and identifies key behaviors [[WPeGPT.py:448]]().
*   **`rename`**: Suggests meaningful names for local variables based on their usage [[WPeGPT.py:461]]().
*   **`vuln`**: Scans pseudocode for buffer overflows, command injection, and logic flaws [[WPeGPT.py:475]]().

Sources: [[WPeGPT.py:440-520]](), [[WPeGPT.py:530-565]]()

## Code Entity Association Map

This diagram bridges the natural language analysis requests to the specific code entities responsible for processing them within `WPeGPT.py`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Explain this function'"]
        B["'Find vulnerabilities'"]
        C["'Rename variables'"]
    end

    subgraph "Code Entity Space (WPeGPT.py)"
        D["WPeCommandHandler.cmd_explain_function"]
        E["_PROMPTS_EN['vuln']"]
        F["_wpe_ai_task_thread"]
        G["_sync_write_action"]
    end

    A --> D
    B --> E
    D --> F
    E --> F
    F --> G
    C --> G
    
    style D stroke-dasharray: 5 5
    style F stroke-width:2px
```

Sources: [[WPeGPT.py:204-226]](), [[WPeGPT.py:475-485]](), [[WPeGPT.py:575-610]]()

---

# Page: WPeServer: TCP Command Interface

# WPeServer: TCP Command Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WPeGPT.py](WPeGPT.py)

</details>



The **WPeServer** is an embedded TCP server running within the IDA Pro process space. It facilitates bidirectional communication between the IDA plugin environment and external orchestration tools, specifically the `wpe_ai_controller.py` script. The server enables headless interaction with IDA's database (IDB) by exposing a JSON-RPC-like interface over a local socket.

### Server Lifecycle and Initialization

The server is initialized when the `myplugin_WPeChatGPT` class is instantiated by IDA [WPeGPT.py:470-474](). Upon initialization, the server binds to a random available port on the loopback interface (`127.0.0.1`) to avoid port conflicts and ensure security [WPeGPT.py:377-380]().

To allow external controllers to discover the active IDA instance, the server writes its assigned port to a temporary file named `.wpe_server_port_[PID]` (where `[PID]` is the Process ID of IDA) in the system's temporary directory [WPeGPT.py:382-385]().

#### Data Flow: Connection Setup
1.  **Start**: `WPeServer` starts a background daemon thread running `_accept_loop` [WPeGPT.py:387-391]().
2.  **Discovery**: The external controller (`wpe_ai_controller.py`) searches the temp directory for `.wpe_server_port_*` files.
3.  **Connection**: The controller connects to the discovered port.
4.  **Handling**: For every new connection, `WPeServer` spawns a dedicated client thread (`_wpe_handle_client`) to process incoming commands concurrently [WPeGPT.py:397-400]().

### Protocol Specification

The interface uses a **newline-delimited JSON-RPC** protocol. Each message sent to the server must be a single-line JSON object. The server responds with a JSON object containing a `status` field (`ok` or `error`) and a `data` payload.

| Field | Description |
| :--- | :--- |
| `command` | The name of the method to invoke (e.g., `get_info`). |
| `params` | A dictionary of arguments required by the command. |
| `task_id` | (Optional) Used for asynchronous tracking of AI tasks. |

**Sources:** [WPeGPT.py:402-424]()

### Supported Commands

Command dispatching is handled by the `WPeCommandHandler` class [WPeGPT.py:47-58]().

#### Database & Analysis Queries
| Command | Purpose | Key Data Returned |
| :--- | :--- | :--- |
| `get_info` | Retrieves metadata about the current binary. | Arch (x64/ARM), Entry Point, IDB path, Segment list [WPeGPT.py:60-83](). |
| `get_functions` | Lists all functions identified in the IDB. | Function names, start addresses, and sizes [WPeGPT.py:85-92](). |
| `get_function_detail` | Decompiles a specific function address. | Pseudocode (C-style), function comments, end address [WPeGPT.py:94-107](). |
| `get_strings` | Scans the IDB string table. | String content, address, and length [WPeGPT.py:109-117](). |
| `get_call_tree` | Maps function relationships. | A dictionary of callers and their callees [WPeGPT.py:119-168](). |

#### AI & Modification Commands
| Command | Purpose | Implementation Details |
| :--- | :--- | :--- |
| `explain_function` | Triggers asynchronous AI explanation. | Calls `_start_async_ai_task` with `explain` prompt [WPeGPT.py:170-174](). |
| `find_vulnerabilities` | Scans function for security flaws. | Calls `_start_async_ai_task` with `vuln` prompt [WPeGPT.py:176-180](). |
| `set_comment` | Writes a comment to a specific address. | Uses `idc.set_cmt` or `idc.set_func_cmt` [WPeGPT.py:202-212](). |
| `rename_function_addr` | Renames a function at a given address. | Uses `idc.set_name` with `SN_NOWARN` [WPeGPT.py:214-222](). |

#### Control Commands
*   **`poll_task`**: Checks the status of an asynchronous AI request using a `task_id` [WPeGPT.py:192-200]().
*   **`quit_ida`**: Forcefully terminates the IDA Pro process [WPeGPT.py:224-226]().
*   **`shutdown`**: Stops the TCP server and closes all active client sockets [WPeGPT.py:228-230]().

**Sources:** [WPeGPT.py:47-230]()

### System Architecture Diagrams

#### Component Relationship
The following diagram illustrates how the `WPeServer` acts as the bridge between the IDA kernel and the external Python controller.

```mermaid
graph TD
    subgraph "IDA Pro Process"
        A["IDA Kernel / Hex-Rays"] <--> B["WPeGPT.py (Plugin)"]
        B --> C["WPeCommandHandler"]
        C --> D["WPeServer (TCP)"]
    end

    subgraph "External Process"
        E["wpe_ai_controller.py"] <--> D
    end

    subgraph "Filesystem"
        F[".wpe_server_port_PID"]
        D -.->|"Writes Port"| F
        E -.->|"Reads Port"| F
    end
```
**Sources:** [WPeGPT.py:377-385](), [wpe_ai_controller.py:34-55]()

#### Command Execution Flow
This diagram tracks the flow of a `get_function_detail` request from the controller through the TCP server into the Hex-Rays decompiler.

```mermaid
sequenceDiagram
    participant C as wpe_ai_controller.py
    participant S as WPeServer (_wpe_handle_client)
    participant H as WPeCommandHandler (cmd_get_function_detail)
    participant I as IDA API (ida_hexrays)

    C->>S: {"command": "get_function_detail", "params": {"address": "0x401000"}}
    S->>H: dispatch("get_function_detail", params)
    H->>I: ida_hexrays.decompile(0x401000)
    I-->>H: cfunc_t object
    H-->>S: {"status": "ok", "data": {"pseudocode": "..."}}
    S-->>C: JSON Response String + \n
```
**Sources:** [WPeGPT.py:94-107](), [WPeGPT.py:402-424]()

### Implementation Details: Threading & Safety

The `WPeServer` manages concurrency through two primary mechanisms:
1.  **Client Threading**: Each TCP connection is handled in a new thread via `threading.Thread(target=self._wpe_handle_client)`. This prevents a slow network client from blocking the IDA UI or other clients [WPeGPT.py:398]().
2.  **Task Management**: AI operations, which may take seconds to complete, are tracked in the `_wpe_tasks` dictionary. The server returns a `task_id` immediately, allowing the external controller to poll for results without hanging the connection [WPeGPT.py:41-44](), [WPeGPT.py:537-550]().

**Sources:** [WPeGPT.py:37-45](), [WPeGPT.py:397-400]()

---

# Page: wpe_ai_controller.py: External Orchestration Controller

# wpe_ai_controller.py: External Orchestration Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WPeGPT_Config/wpe_ai_controller.py](WPeGPT_Config/wpe_ai_controller.py)

</details>



The `wpe_ai_controller.py` script serves as the headless orchestration engine for WPeGPT. It operates outside the IDA Pro process, communicating with the embedded `WPeServer` via a TCP JSON-RPC protocol to drive automated, multi-phase binary analysis. It manages concurrency through a thread pool, interacts with LLM providers, and generates comprehensive analysis reports in both JSON and Markdown formats.

## Architecture Overview

The controller is designed as a standalone Python script that can be launched manually or spawned by the IDA plugin. It implements a three-phase analysis pipeline (Global Scan, Critical Path Analysis, and Full Scan) to systematically audit a binary.

### Key Components

| Component | Description |
| :--- | :--- |
| `IDAConnection` | A TCP client that handles low-level socket communication, command serialization, and task polling. |
| `AIEngine` | A wrapper for LLM interactions, managing API requests, prompt delivery, and error handling. |
| `WPeAIController` | The central coordinator that executes the analysis phases and manages the data flow between IDA and the AI. |
| `TeeWriter` | A utility for simultaneous logging to the console and a physical log file. |

### Data Flow Diagram

```mermaid
graph TD
    subgraph "External Controller Space"
        CONTROLLER["WPeAIController (wpe_ai_controller.py)"]
        CONN["IDAConnection"]
        AI["AIEngine"]
        POOL["ThreadPoolExecutor"]
        REPORT["WPeAI_Results/"]
    end

    subgraph "IDA Pro Space"
        SERVER["WPeServer (TCP 127.0.0.1:Port)"]
        PLUGIN["WPeGPT.py (IDA Plugin)"]
        IDB[(".idb / .i64 Database")]
    end

    CONTROLLER -->|"send_command()"| CONN
    CONN <-->|"JSON-RPC (TCP)"| SERVER
    SERVER <-->|"execute_sync"| PLUGIN
    PLUGIN <--> IDB

    CONTROLLER -->|"query()"| AI
    AI <-->|"HTTPS"| LLM["LLM Provider (OpenAI/DeepSeek)"]

    CONTROLLER -->|"submit()"| POOL
    POOL -->|"Parallel Tasks"| CONN
    
    CONTROLLER -->|"write()"| REPORT
```
Sources: [WPeGPT_Config/wpe_ai_controller.py:113-131](), [WPeGPT_Config/wpe_ai_controller.py:218-356](), [WPeGPT_Config/wpe_ai_controller.py:534-547]()

## IDAConnection: TCP Client Implementation

The `IDAConnection` class manages the lifecycle of the connection to the `WPeServer` running inside IDA Pro.

### Server Discovery and Connection
Because IDA Pro may assign a random port to `WPeServer`, the controller uses `_discover_port_files` to scan the system's temporary directory for files matching `.wpe_server_port_*`.
*   **Port Discovery**: It reads the JSON data (host, port, PID) and validates if the process is still alive using `ctypes.windll.kernel32.OpenProcess` on Windows or `os.kill(pid, 0)` on Unix [WPeGPT_Config/wpe_ai_controller.py:49-89]().
*   **Persistence**: The `_reconnect` method ensures that the socket is established before sending commands [WPeGPT_Config/wpe_ai_controller.py:236-254]().

### Command Execution and Polling
The controller uses an asynchronous task model to avoid blocking the IDA UI.
1.  **`send_command(command, params)`**: Sends a JSON request to IDA. If the command involves AI analysis (e.g., `explain_function`), IDA returns a `task_id` [WPeGPT_Config/wpe_ai_controller.py:256-276]().
2.  **`_poll_task(task_id)`**: Periodically queries IDA for the status of the task. It waits until the status is `completed` or `failed` before returning the result [WPeGPT_Config/wpe_ai_controller.py:278-305]().

Sources: [WPeGPT_Config/wpe_ai_controller.py:218-305]()

## AIEngine: LLM Wrapper

The `AIEngine` class abstracts the communication with LLM APIs. It is initialized with configuration values from `WPeGPT_Config/config.py` including `API_KEY`, `API_BASE_URL`, and `MODEL`.

*   **`query(prompt)`**: Sends the formatted prompt to the configured LLM. It handles HTTP timeouts and connection errors, returning a standardized error message if the AI is unavailable [WPeGPT_Config/wpe_ai_controller.py:358-403]().
*   **Role**: Unlike the IDA plugin which handles prompt templating, the `AIEngine` in the controller primarily handles raw prompt delivery for high-level synthesis (like the final conclusion) [WPeGPT_Config/wpe_ai_controller.py:381-395]().

Sources: [WPeGPT_Config/wpe_ai_controller.py:358-403]()

## WPeAIController: Analysis Pipeline

The `WPeAIController` class implements the logic for the three analysis phases. It uses a `ThreadPoolExecutor` to perform concurrent analysis of multiple functions.

### Phase 0: Connection and Initialization
In `_phase0_connect`, the controller establishes the link with IDA and retrieves basic binary metadata (filename, MD5, processor architecture) using the `get_info` command [WPeGPT_Config/wpe_ai_controller.py:534-547]().

### Phase 1: Global Scan
The `_phase1_global_scan` method performs broad reconnaissance:
*   **Strings**: Fetches all strings via `get_strings`.
*   **Classification**: Uses `_classify_strings` to bucket strings into categories (e.g., "Networking", "Injection", "Crypto") [WPeGPT_Config/wpe_ai_controller.py:575-590]().
*   **IoC Extraction**: Extracts IP addresses and URLs using `_extract_network_addresses` [WPeGPT_Config/wpe_ai_controller.py:603-617]().

### Phase 2 & 3: Functional Analysis
These phases use the `ThreadPoolExecutor` (defaulting to `MAX_WORKERS` from config) to analyze functions in parallel.
*   **Scoring**: Functions are ranked using `_rank_functions` based on suspicious keywords, size, and call tree depth [WPeGPT_Config/wpe_ai_controller.py:734-775]().
*   **Deep Analysis**: For each function, the controller calls `explain_function` or `find_vulnerabilities` via `IDAConnection`. The results are written back to the IDA database as comments [WPeGPT_Config/wpe_ai_controller.py:650-675]().

### Phase 3: Conclusion Generation
After functional scanning, `_generate_conclusion` sends a summary of all findings (classified strings, IoCs, and function summaries) to the AI to determine the binary's overall intent (e.g., "Malicious - Shellcode Loader") [WPeGPT_Config/wpe_ai_controller.py:867-910]().

Sources: [WPeGPT_Config/wpe_ai_controller.py:504-910]()

## Concurrency and Synchronization

The controller manages a `ThreadPoolExecutor` to handle multiple IDA-bound tasks simultaneously.

```mermaid
sequenceDiagram
    participant C as WPeAIController
    participant P as ThreadPoolExecutor
    participant W as Worker Thread
    participant I as IDAConnection

    C->>P: submit(_analyze_function, func_addr)
    P->>W: execute
    W->>I: send_command("explain_function", ...)
    I->>I: _poll_task(task_id)
    Note over I: Waiting for IDA Hex-Rays...
    I-->>W: Result (JSON)
    W-->>C: Future Completed
```

### Resource Management
*   **Thread Safety**: Each worker thread maintains its own `IDAConnection` instance (or a shared one with synchronized socket access) to prevent interleaved JSON fragments [WPeGPT_Config/wpe_ai_controller.py:218-230]().
*   **Rate Limiting**: The `MAX_WORKERS` setting in `config.py` prevents overwhelming the IDA Pro UI or the LLM API [WPeGPT_Config/wpe_ai_controller.py:103]().

Sources: [WPeGPT_Config/wpe_ai_controller.py:20-21](), [WPeGPT_Config/wpe_ai_controller.py:103](), [WPeGPT_Config/wpe_ai_controller.py:650-670]()

## Output and Reporting

The controller persists all findings into the `WPeAI_Results` directory, named after the input binary.

1.  **`analysis_report.json`**: A machine-readable schema containing all string categories, IoCs, function scores, and AI summaries [WPeGPT_Config/wpe_ai_controller.py:912-944]().
2.  **`analysis_report.md`**: A human-readable report generated via `_generate_markdown_report`, featuring tables for suspicious functions and formatted AI conclusions [WPeGPT_Config/wpe_ai_controller.py:946-1036]().
3.  **Real-time Logging**: The `TeeWriter` class captures all stdout output and mirrors it to a `.log` file in the results directory [WPeGPT_Config/wpe_ai_controller.py:113-131]().

Sources: [WPeGPT_Config/wpe_ai_controller.py:113-131](), [WPeGPT_Config/wpe_ai_controller.py:912-1036]()

---

# Page: Automated Analysis Pipeline

# Automated Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMG/auto-wpegpt_menu.png](IMG/auto-wpegpt_menu.png)
- [IMG/autogptExample.gif](IMG/autogptExample.gif)
- [README.md](README.md)
- [WPeGPT_Config/wpe_ai_controller.py](WPeGPT_Config/wpe_ai_controller.py)

</details>



The **Automated Analysis Pipeline** in WPeGPT is a multi-stage, headless orchestration system designed to perform deep binary analysis without constant manual intervention. Driven by the `wpe_ai_controller.py` script, the pipeline coordinates between IDA Pro's static analysis engine and external Large Language Models (LLMs) to identify program intent, extract indicators of compromise (IoCs), and detect vulnerabilities.

### Pipeline Architecture Overview

The pipeline operates by establishing a TCP connection to the `WPeServer` running inside an IDA instance. It then executes a series of phases that transition from broad, global data collection to narrow, deep semantic analysis of specific code entities.

#### Analysis Workflow Diagram
The following diagram illustrates the flow from the initial connection through the three analysis phases, mapping the controller's logical steps to the underlying code entities.

```mermaid
graph TD
    subgraph "Natural Language Space (Controller Logic)"
        A["Start wpe_ai_controller.py"] --> B["Phase 0: Connection"]
        B --> C["Phase 1: Global Scan"]
        C --> D["Phase 2: Critical Path"]
        D --> E{"Mode == 'full'?"}
        E -- "Yes" --> F["Phase 3: Full Scan"]
        E -- "No" --> G["Generate Conclusion"]
        F --> G
        G --> H["Write Reports (JSON/MD)"]
    end

    subgraph "Code Entity Space (WPeGPT Entities)"
        B1["_phase0_connect()"]
        C1["_phase1_global_scan()"]
        D1["_phase2_critical_analysis()"]
        F1["_phase3_full_scan()"]
        G1["_generate_conclusion()"]
        
        B -.-> B1
        C -.-> C1
        D -.-> D1
        F -.-> F1
        G -.-> G1

        C1 --> S1["get_strings"]
        C1 --> S2["_extract_network_addresses"]
        D1 --> F2["get_call_tree"]
        D1 --> F3["_rank_functions"]
        F1 --> F4["explain_function (Batch)"]
    end
```
**Sources:** [WPeGPT_Config/wpe_ai_controller.py:388-466](), [WPeGPT_Config/wpe_ai_controller.py:535-560]()

---

### Analysis Modes

WPeGPT supports three distinct analysis modes that determine the depth of the pipeline and the resource allocation (time and API tokens). The mode is selected via the `ANALYSIS_MODE` setting in `config.py` or passed as a command-line argument to the controller.

| Mode | Phases Included | Focus | Resource Usage |
| :--- | :--- | :--- | :--- |
| `light` | 1 & 2 | Rapid assessment of strings and entry-point logic. | Low (~2-5 min) |
| `full` | 1, 2, & 3 | Exhaustive analysis of all reachable user functions. | High (~10-30 min) |
| `vuln` | 1 & 2 (Vuln) | Security-centric scan focusing on bug patterns. | Medium (~5-20 min) |

For detailed configuration of these modes, including function limits, see **[Analysis Modes: Light, Full, and Vuln](#3.1)**.

**Sources:** [README.md:32-38](), [WPeGPT_Config/config.py:46-52]()

---

### The Three Phases

The pipeline is structured to minimize noise by filtering standard library functions and prioritizing code that is likely to contain the "core" logic of the binary.

#### Phase 1: Global Scan
The initial phase performs a "wide-angle" scan of the binary's metadata. It fetches the entire string table and uses the LLM to categorize strings into behavioral buckets (e.g., networking, persistence, anti-analysis). It also attempts to automatically decrypt potential C2 addresses.
*   **Key Functions:** `_phase1_global_scan`, `_extract_network_addresses`.
*   For details, see **[Phase 1: Global Scan — String Classification & Network IoC Extraction](#3.2)**.

#### Phase 2: Critical Path Analysis
This phase builds a call graph starting from the binary's entry points (e.g., `main`, `WinMain`). It uses a Breadth-First Search (BFS) to identify reachable user functions and ranks them using a suspicion scoring algorithm based on keyword matching and complexity.
*   **Key Functions:** `_rank_functions`, `get_call_tree`.
*   For details, see **[Phase 2: Critical Path Analysis — Function Scoring & BFS Traversal](#3.3)**.

#### Phase 3: Full Scan & Conclusion
In `full` mode, the pipeline continues to analyze remaining functions that were not on the immediate critical path. Finally, it synthesizes all gathered intelligence into a high-level summary, classifying the binary as Malicious, Legitimate, or an Installer.
*   **Key Functions:** `_phase3_full_scan`, `_generate_conclusion`.
*   For details, see **[Phase 3: Full Scan & Conclusion Generation](#3.4)**.

**Sources:** [WPeGPT_Config/wpe_ai_controller.py:410-456](), [README.md:58]()

---

### Triggering the Pipeline

The pipeline can be initiated through three primary methods:

1.  **IDA Interactive Menu:** Navigating to `Edit -> WPeGPT -> Auto-WPeGPT` within IDA Pro. This spawns the controller as a subprocess using `AutoHandler`.
2.  **Keyboard Shortcut:** Pressing `Ctrl+Alt+W` triggers a `light` mode analysis by default.
3.  **Headless CLI:** Running `python wpe_ai_controller.py` from a terminal. The controller will automatically discover the active IDA instance by scanning for `.wpe_server_port_[PID]` files in the system temporary directory.

#### Connection Discovery Diagram
This diagram shows how the external controller locates and connects to the IDA-resident server.

```mermaid
graph LR
    subgraph "IDA Pro Process"
        P1["WPeGPT.py Plugin"] --> S1["WPeServer (TCP)"]
        S1 --> F1[".wpe_server_port_PID file"]
    end

    subgraph "External Controller"
        C1["wpe_ai_controller.py"] --> D1["_discover_port_files()"]
        D1 -- "Reads Port/PID" --> F1
        C1 -- "TCP Connect" --> S1
    end
```

**Sources:** [WPeGPT.py:1012-1025](), [WPeGPT_Config/wpe_ai_controller.py:49-88](), [README.md:105-109]()

---

# Page: Analysis Modes: Light, Full, and Vuln

# Analysis Modes: Light, Full, and Vuln

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WPeGPT.py](WPeGPT.py)
- [WPeGPT_Config/config.py](WPeGPT_Config/config.py)
- [WPeGPT_Config/wpe_ai_controller.py](WPeGPT_Config/wpe_ai_controller.py)

</details>



The `wpe_ai_controller.py` component of WPeGPT operates using three distinct analysis modes that dictate the depth, focus, and duration of the automated reverse engineering process. These modes allow an analyst to balance between a rapid overview of a binary's capabilities and an exhaustive security audit.

### Subprocess Spawning and Mode Selection

The automated analysis pipeline is typically initiated from within IDA Pro via the `AutoHandler` class in `WPeGPT.py`. When an analyst triggers the "Auto Analysis" command, the plugin determines the configured `ANALYSIS_MODE` and spawns `wpe_ai_controller.py` as an external subprocess.

In `WPeGPT.py`, the `AutoHandler` performs the following steps:
1.  Retrieves the current database path and temporary directory [WPeGPT.py:644-650]().
2.  Identifies the path to `wpe_ai_controller.py` within the `WPeGPT_Config` directory [WPeGPT.py:652-654]().
3.  Constructs a command line using `shlex.join` (or manual quoting on Windows) including the `--mode` flag [WPeGPT.py:657-664]().
4.  Executes the controller using `subprocess.Popen`, allowing the controller to run in a separate console window on Windows for real-time log monitoring [WPeGPT.py:666-675]().

Sources: [WPeGPT.py:640-678](), [WPeGPT_Config/wpe_ai_controller.py:25-42]()

---

### Comparison of Analysis Modes

The behavior of the `WPeAIController` is governed by the `ANALYSIS_MODE` constant defined in `config.py`. This value sets the default for the controller, though it can be overridden via the `--mode` CLI argument [WPeGPT_Config/wpe_ai_controller.py:102]().

| Mode | Primary Focus | Phase 2 Goal | Phase 3 Included? | Configuration Knob |
| :--- | :--- | :--- | :--- | :--- |
| `light` | High-level behavioral overview. | `explain_function` | No | `MAX_CRITICAL_LIGHT` |
| `full` | Exhaustive coverage of all logic. | `explain_function` | Yes | `MAX_CRITICAL_FULL` & `MAX_FULL_SCAN` |
| `vuln` | Security vulnerability research. | `find_vulnerabilities` | No | `MAX_CRITICAL_VULN` |

#### 1. Light Mode (`light`)
Designed for rapid triage. It focuses exclusively on the "Critical Path"—functions reachable from the entry point (e.g., `main`, `WinMain`) that exhibit suspicious characteristics [WPeGPT_Config/wpe_ai_controller.py:465-470]().
*   **Phases:** Phase 1 (Global Scan) and Phase 2 (Critical Path).
*   **AI Task:** Uses the `explain` prompt to summarize function logic.
*   **Time Range:** 1–3 minutes (depending on `MAX_CRITICAL_LIGHT`).

#### 2. Full Mode (`full`)
The most comprehensive mode. It performs a deep dive into the critical path and then proceeds to scan the remaining functions in the binary that were not reached via the entry-point BFS traversal [WPeGPT_Config/wpe_ai_controller.py:530-535]().
*   **Phases:** Phase 1, Phase 2, and Phase 3 (Full Scan).
*   **AI Task:** Uses the `explain` prompt.
*   **Time Range:** 5–15 minutes (depending on `MAX_FULL_SCAN`).

#### 3. Vuln Mode (`vuln`)
Specialized for bug hunting. It targets the same critical path as Light mode but changes the AI's objective from explanation to vulnerability identification [WPeGPT_Config/wpe_ai_controller.py:512-515]().
*   **Phases:** Phase 1 and Phase 2.
*   **AI Task:** Uses the `vuln` prompt to look for buffer overflows, logic flaws, and insecure API usage.
*   **Time Range:** 1–3 minutes.

Sources: [WPeGPT_Config/config.py:26-42](), [WPeGPT_Config/wpe_ai_controller.py:440-545]()

---

### Configuration Knobs and Resource Limits

The depth of analysis is controlled by integer limits in `config.py`. These limits prevent the LLM from consuming excessive tokens on large binaries.

*   **`MAX_CRITICAL_*`**: In Phase 2, the controller calculates a suspicion score for every reachable function. It sorts these functions and only sends the top $N$ functions for deep analysis [WPeGPT_Config/wpe_ai_controller.py:476-485]().
*   **`MAX_FULL_SCAN`**: In Phase 3 (Full mode only), the controller identifies all user functions not analyzed in Phase 2. It scans up to this number of functions, prioritized by suspicion score [WPeGPT_Config/wpe_ai_controller.py:537-542]().

#### Data Flow: Mode-Based Execution
The following diagram illustrates how the `WPeAIController.run()` method branches based on the selected mode.

**Controller Mode Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
    A["User selects 'Auto Analysis'"] -- "Spawns Process" --> B["wpe_ai_controller.py"]
    end

    subgraph "Code Entity Space"
    B --> C["WPeAIController.run()"]
    C --> D["_phase1_global_scan()"]
    D --> E{"ANALYSIS_MODE?"}
    
    E -- "light" --> F["_phase2_critical_path(mode='explain')"]
    E -- "vuln" --> G["_phase2_critical_path(mode='vuln')"]
    E -- "full" --> H["_phase2_critical_path(mode='explain')"]
    
    H --> I["_phase3_full_scan()"]
    F --> J["_generate_conclusion()"]
    G --> J
    I --> J
    end
    
    subgraph "Configuration Mapping"
    F -.-> K["MAX_CRITICAL_LIGHT"]
    G -.-> L["MAX_CRITICAL_VULN"]
    H -.-> M["MAX_CRITICAL_FULL"]
    I -.-> N["MAX_FULL_SCAN"]
    end
```
Sources: [WPeGPT_Config/wpe_ai_controller.py:438-550](), [WPeGPT_Config/config.py:35-42]()

---

### Implementation Details

#### Subprocess Communication
The `AutoHandler` in `WPeGPT.py` does not communicate with the controller via IPC. Instead, it relies on the `WPeServer` already running inside IDA.
1.  `WPeGPT.py` starts `WPeServer` on a random port [WPeGPT.py:456-465]().
2.  `WPeServer` writes its port and PID to a temporary file `.wpe_server_port_[PID]` [WPeGPT.py:469-478]().
3.  The spawned `wpe_ai_controller.py` calls `_discover_port_files()` to find the most recent port file and connects to the IDA instance via TCP [WPeGPT_Config/wpe_ai_controller.py:49-63]().

#### Concurrency Model
Regardless of the mode, functions are analyzed in parallel to minimize wall-clock time. The controller uses a `ThreadPoolExecutor` with `MAX_WORKERS` (default 5) to submit batches of functions to the AI engine [WPeGPT_Config/wpe_ai_controller.py:490-505]().

**Subprocess and Server Interaction**
```mermaid
sequenceDiagram
    participant IDA as IDA Pro (WPeGPT.py)
    participant SRV as WPeServer (TCP)
    participant CTL as wpe_ai_controller.py
    participant LLM as AI Engine (LLM)

    IDA->>SRV: Start Server & Write Port File
    IDA->>CTL: subprocess.Popen(mode)
    CTL->>CTL: _discover_port_files()
    CTL->>SRV: Connect (TCP)
    CTL->>SRV: cmd_get_functions / cmd_get_strings
    SRV-->>CTL: Binary Data
    CTL->>LLM: query(decompiled_code, prompt_mode)
    LLM-->>CTL: AI Response
    CTL->>SRV: cmd_set_comment / cmd_rename_function
    CTL->>CTL: _generate_conclusion()
```

Sources: [WPeGPT.py:448-480](), [WPeGPT_Config/wpe_ai_controller.py:66-89](), [WPeGPT_Config/wpe_ai_controller.py:440-450]()

---

# Page: Phase 1: Global Scan — String Classification & Network IoC Extraction

# Phase 1: Global Scan — String Classification & Network IoC Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [WPeGPT_Config/wpe_ai_controller.py](WPeGPT_Config/wpe_ai_controller.py)

</details>



Phase 1 of the WPeGPT automated analysis pipeline performs a comprehensive initial reconnaissance of the binary. The goal is to establish a behavioral baseline by categorizing all embedded strings into functional buckets and identifying network-related indicators of compromise (IoCs). This phase provides the necessary context for the AI to later synthesize the program's overall intent.

## Implementation & Data Flow

Phase 1 is orchestrated by the `WPeAIController` class in the external controller script. It communicates with the IDA-resident `WPeServer` to retrieve raw data, which is then processed locally.

### Data Acquisition
The controller initiates Phase 1 by requesting the full string table and basic binary information from IDA.

1.  **Binary Info**: Calls `get_info` to retrieve the input file name and base architecture [WPeGPT_Config/wpe_ai_controller.py:385-391]().
2.  **String Table**: Calls `get_strings` via the `IDAConnection` to fetch every string identified by IDA's string subview [WPeGPT_Config/wpe_ai_controller.py:403-406]().

### String Classification Logic
Once strings are retrieved, the controller iterates through them and matches them against predefined keyword lists to populate 10 behavioral buckets. This classification helps identify the "capabilities" of the binary (e.g., if it contains strings related to anti-debugging or persistence).

| Category | Description | Keywords (Examples) |
| :--- | :--- | :--- |
| **Networking** | C2 communication, APIs | `socket`, `connect`, `http`, `InternetOpen` |
| **Keylogging** | Input interception | `SetWindowsHookEx`, `GetAsyncKeyState`, `[Key]` |
| **Crypto** | Encryption/Hashing | `AES`, `RSA`, `CryptAcquireContext`, `MD5` |
| **Injection** | Process hollowing/injection | `WriteProcessMemory`, `CreateRemoteThread` |
| **Persistence** | Autostart mechanisms | `Software\Microsoft\Windows\CurrentVersion\Run` |
| **Antianalysis** | VM/Debugger detection | `IsDebuggerPresent`, `CheckRemoteDebuggerPresent` |
| **Dropper** | Resource extraction/download | `URLDownloadToFile`, `ExpandEnvironmentStrings` |
| **Code Execution** | Execution of commands | `ShellExecute`, `WinExec`, `CreateProcess` |
| **Memory/File Ops** | Low-level manipulation | `VirtualAlloc`, `MapViewOfFile`, `WriteFile` |
| **Installer** | Framework artifacts | `NSIS`, `Inno Setup`, `WiX` |

*Sources: [WPeGPT_Config/wpe_ai_controller.py:408-460]()*

### Network IoC Extraction & C2 Decryption
A specialized routine, `_extract_network_addresses`, is used to parse the string table for actionable network indicators.

1.  **Regex Matching**: The system uses regular expressions to find IPv4 addresses, Domains, and URLs [WPeGPT_Config/wpe_ai_controller.py:270-285]().
2.  **C2 Decryption (`_decrypt_network_addresses`)**: The controller looks for common obfuscation patterns used in malware (e.g., base64, simple XOR, or character shifting). If a string looks like an encoded network address, the controller attempts to normalize it to reveal the actual C2 [WPeGPT_Config/wpe_ai_controller.py:298-315]().

## Process Diagram: Phase 1 Data Flow

The following diagram illustrates how the `WPeAIController` interacts with the `WPeServer` (inside IDA) to transform raw binary strings into classified intelligence.

**Phase 1 Execution Flow**
```mermaid
graph TD
    subgraph "External Controller (wpe_ai_controller.py)"
        A["WPeAIController.run()"] --> B["_phase1_global_scan()"]
        B --> C["IDAConnection.send_command('get_strings')"]
        D["_classify_strings()"]
        E["_extract_network_addresses()"]
        F["_decrypt_network_addresses()"]
    end

    subgraph "IDA Pro (WPeGPT.py)"
        G["WPeServer._wpe_handle_client()"]
        H["WPeCommandHandler.get_strings()"]
        I["idautils.Strings()"]
    end

    C -- "JSON-RPC Request" --> G
    G --> H
    H --> I
    I -- "String List" --> H
    H -- "JSON-RPC Response" --> C
    C --> D
    D --> E
    E --> F
    F --> J["Populate self.results['strings'] & self.results['network']"]
```
*Sources: [WPeGPT_Config/wpe_ai_controller.py:397-470](), [WPeGPT.py:1120-1135]()*

## Mapping Natural Language to Code Entities

This table maps the conceptual "Phase 1" steps to the specific classes and functions in the codebase.

| Conceptual Step | Code Entity (Class/Function) | File Path |
| :--- | :--- | :--- |
| **Initiate Scan** | `WPeAIController._phase1_global_scan` | [WPeGPT_Config/wpe_ai_controller.py:397-470]() |
| **Network Discovery** | `WPeAIController._extract_network_addresses` | [WPeGPT_Config/wpe_ai_controller.py:263-296]() |
| **String Filtering** | `WPeAIController._classify_strings` (Inline logic) | [WPeGPT_Config/wpe_ai_controller.py:408-460]() |
| **IDA Server Logic** | `WPeCommandHandler.get_strings` | [WPeGPT.py:1120-1135]() |
| **Port Discovery** | `discover_server_port` | [WPeGPT_Config/wpe_ai_controller.py:66-89]() |

**Entity Relationship Diagram**
```mermaid
classDiagram
    class "WPeAIController" {
        +run()
        +_phase1_global_scan()
        +_extract_network_addresses(strings)
        +_decrypt_network_addresses(raw_ioc)
    }
    class "IDAConnection" {
        +send_command(cmd, params)
    }
    class "WPeServer" {
        +_wpe_handle_client()
    }
    class "WPeCommandHandler" {
        +get_strings()
        +get_info()
    }

    "WPeAIController" --> "IDAConnection" : "uses"
    "IDAConnection" ..> "WPeServer" : "TCP/JSON-RPC"
    "WPeServer" --> "WPeCommandHandler" : "dispatches to"
```
*Sources: [WPeGPT_Config/wpe_ai_controller.py:183-200](), [WPeGPT.py:996-1010]()*

## Output of Phase 1
The results of this phase are stored in the `self.results` dictionary of the controller, which is later used to generate the final report. Specifically:
*   **`self.results['strings']`**: A dictionary where keys are the 10 categories and values are lists of matching strings [WPeGPT_Config/wpe_ai_controller.py:465]().
*   **`self.results['network']`**: A list of extracted IPs, Domains, and URLs [WPeGPT_Config/wpe_ai_controller.py:466]().

These findings are also printed to the `TeeWriter` log in real-time, allowing the analyst to see discovered IoCs immediately [WPeGPT_Config/wpe_ai_controller.py:467-470]().

*Sources: [WPeGPT_Config/wpe_ai_controller.py:113-131](), [WPeGPT_Config/wpe_ai_controller.py:465-470]()*

---

# Page: Phase 2: Critical Path Analysis — Function Scoring & BFS Traversal

# Phase 2: Critical Path Analysis — Function Scoring & BFS Traversal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WPeGPT_Config/config.py](WPeGPT_Config/config.py)
- [WPeGPT_Config/wpe_ai_controller.py](WPeGPT_Config/wpe_ai_controller.py)

</details>



Phase 2 of the WPeGPT automated pipeline focuses on identifying and prioritizing the most significant functions within a binary for deep analysis. Rather than scanning functions in a linear or random order, the controller performs a **Critical Path Analysis** by traversing the call graph from known entry points and scoring functions based on their potential behavioral impact.

### Overview and Scope

The purpose of Phase 2 is to focus LLM resources on the "meat" of the binary—the logic reachable from `main` or `WinMain`—while ignoring unreachable code or boilerplate system functions. It utilizes a scoring algorithm to rank functions by "suspicion," ensuring that the top `MAX_CRITICAL` functions (defined in `config.py`) receive comprehensive decompilation and AI explanation.

This phase occurs after the Global Scan (Phase 1) and before the Full Scan (Phase 3) [WPeGPT_Config/wpe_ai_controller.py:1004-1014]().

---

### Call Tree Traversal & BFS

The analysis begins by fetching the complete call tree from the IDA-resident `WPeServer`. The controller uses a Breadth-First Search (BFS) algorithm to determine reachability.

1.  **Data Acquisition**: The controller calls `get_call_tree` via the TCP interface [WPeGPT_Config/wpe_ai_controller.py:1008]().
2.  **Root Identification**: The algorithm identifies entry points such as `main`, `WinMain`, `DllMain`, or `_start` [WPeGPT_Config/wpe_ai_controller.py:808-812]().
3.  **Reachability Mapping**: Starting from these roots, the BFS traverses the `call_tree` (a dictionary of caller-to-callees) to build a set of reachable functions. This effectively filters out orphaned code, library functions that are never called, and dead code blocks [WPeGPT_Config/wpe_ai_controller.py:814-825]().

#### Data Flow: Call Tree Discovery
```mermaid
graph TD
    subgraph "IDA Pro (WPeServer)"
        A["ida_gdl.gen_simple_call_chart()"] --> B["get_call_tree Command"]
    end
    
    subgraph "AI Controller (Phase 2)"
        B -- "JSON Response" --> C["_rank_functions()"]
        C --> D{"BFS Traversal"}
        D --> |"Roots: main, WinMain"| E["Reachable Set"]
        E --> F["Scoring Engine"]
    end
```
*Sources: [WPeGPT_Config/wpe_ai_controller.py:804-825](), [WPeGPT.py:1010-1025]()*

---

### Function Scoring Algorithm

The `_rank_functions` method assigns a numerical score to every reachable function. This score determines the priority for AI analysis. The scoring heuristic considers three primary factors:

#### 1. Keyword Matching (`_SUSPICIOUS_KW`)
Functions are checked against a list of suspicious keywords that often appear in malware or sensitive logic (e.g., `crypt`, `shell`, `inject`, `socket`, `http`, `writeprocess`, `regset`). If a function name matches one of these, its score is significantly boosted [WPeGPT_Config/wpe_ai_controller.py:770-776]().

#### 2. Graph Metrics (Fan-in/Fan-out)
*   **Fan-out**: Functions that call many other functions (high degree of outgoing edges) are treated as "orchestrators" or "dispatchers" and receive higher scores.
*   **Fan-in**: Functions called by many others are treated as "utilities." While important, they often have lower priority than the orchestrators in Phase 2 [WPeGPT_Config/wpe_ai_controller.py:778-782]().

#### 3. Code Complexity
The "size" of the function (derived from the number of instructions or basic blocks reported by IDA) acts as a multiplier. Larger functions are prioritized over tiny stubs [WPeGPT_Config/wpe_ai_controller.py:784-785]().

| Factor | Calculation Logic | Rationale |
| :--- | :--- | :--- |
| **Keyword Match** | `+100` per match | Direct indicator of sensitive behavior (e.g., `Encipher`). |
| **Fan-out** | `+ (callee_count * 5)` | Identifies high-level logic controllers. |
| **Function Size** | `+ (size / 10)` | Larger functions contain more logic to analyze. |
| **System Filter** | `Score = 0` | Functions identified as `__libc_start_main` or `__scrt_common_main` are ignored. |

*Sources: [WPeGPT_Config/wpe_ai_controller.py:760-802]()*

---

### Execution Flow: Phase 2

Once functions are ranked, the controller selects the top $N$ functions, where $N$ is determined by the `ANALYSIS_MODE` in `config.py`:
*   **Light Mode**: `MAX_CRITICAL_LIGHT` (Default: 50) [WPeGPT_Config/config.py:35]().
*   **Full Mode**: `MAX_CRITICAL_FULL` (Default: 30) [WPeGPT_Config/config.py:36]().
*   **Vuln Mode**: `MAX_CRITICAL_VULN` (Default: 30) [WPeGPT_Config/config.py:37]().

#### Implementation Detail: `_phase2_critical_path`
The controller uses a `ThreadPoolExecutor` to process these functions concurrently. For each function:
1.  **Decompile**: Request pseudocode from IDA via `get_function_detail` [WPeGPT_Config/wpe_ai_controller.py:863]().
2.  **AI Query**: Send the code to the LLM using the `explain` or `vuln` prompt template [WPeGPT_Config/wpe_ai_controller.py:869]().
3.  **Sync**: Write the AI's explanation and suggested name back to the IDA database as a comment and a function rename [WPeGPT_Config/wpe_ai_controller.py:878-886]().

#### Phase 2 Sequence Diagram
```mermaid
sequenceDiagram
    participant C as WPeAIController
    participant S as WPeServer (IDA)
    participant AI as LLM API

    C->>S: get_call_tree
    S-->>C: {caller: [callees], ...}
    C->>C: BFS from main/WinMain
    C->>C: _rank_functions(reachable_set)
    Note over C: Sort by score, take Top MAX_CRITICAL
    
    loop for each critical_func
        C->>S: get_function_detail(addr)
        S-->>C: {name: "sub_401000", pseudocode: "..."}
        C->>AI: query(prompt + pseudocode)
        AI-->>C: {explanation: "...", new_name: "AES_Encrypt"}
        C->>S: set_comment(addr, explanation)
        C->>S: rename_function_addr(addr, "AES_Encrypt")
    end
```
*Sources: [WPeGPT_Config/wpe_ai_controller.py:832-905](), [WPeGPT_Config/wpe_ai_controller.py:1008-1014]()*

### Critical Path Metrics
The results of Phase 2 are stored in the `self.analysis_results["critical_path"]` list, which is later used to generate the final `analysis_report.md` [WPeGPT_Config/wpe_ai_controller.py:898-903](). If a function has already been analyzed (detected by the presence of `WPeChat_START` tags in IDA), the controller skips it to save API tokens [WPeGPT_Config/wpe_ai_controller.py:857-860]().

*Sources: [WPeGPT_Config/wpe_ai_controller.py:832-905](), [WPeGPT_Config/config.py:32-42]()*

---

# Page: Phase 3: Full Scan & Conclusion Generation

# 3.4 Phase 3: Full Scan & Conclusion Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMG/vulnExample.gif](IMG/vulnExample.gif)
- [WPeGPT_Config/config.py](WPeGPT_Config/config.py)
- [WPeGPT_Config/wpe_ai_controller.py](WPeGPT_Config/wpe_ai_controller.py)

</details>



Phase 3 is the final stage of the automated analysis pipeline. It is exclusively executed when the `ANALYSIS_MODE` is set to `"full"` [WPeGPT_Config/config.py:27-30](). This phase focuses on broad coverage, scanning functions that were not reachable via the entry-point critical path analysis, followed by a centralized logic step that synthesizes all findings into a final security conclusion.

## Full Function Scan

The Full Scan aims to ensure that "floating" functions—those not directly called by the main execution flow (e.g., callback functions, anti-debug routines, or dynamically resolved exports)—are still inspected by the AI.

### Selection and Scoring
The controller identifies all user functions not analyzed in Phase 2. These functions are ranked using the `_rank_functions` scoring mechanism, which considers:
*   **Keyword Matches**: Presence of suspicious API or string patterns [WPeGPT_Config/wpe_ai_controller.py:644-666]().
*   **Complexity**: Function size and basic block count.
*   **Connectivity**: Fan-in and fan-out metrics.

The scan is bounded by the `MAX_FULL_SCAN` configuration value (default: 200) to prevent excessive API costs and time [WPeGPT_Config/config.py:42]().

### Concurrent Execution
Functions are dispatched to the `AIEngine` using a `ThreadPoolExecutor` [WPeGPT_Config/wpe_ai_controller.py:1072-1082](). The AI performs a "Fast Scan," providing a brief summary and a maliciousness assessment for each function.

**Sources:** [WPeGPT_Config/wpe_ai_controller.py:1063-1090](), [WPeGPT_Config/config.py:39-42]()

---

## Conclusion Generation Logic

The `_generate_conclusion` method is the pipeline's final decision-making engine. It does not simply summarize; it applies specific heuristics to classify the binary's intent.

### Decision Heuristics
The synthesis logic evaluates data from all three phases:

| Category | Source | Indicators |
| :--- | :--- | :--- |
| **Network IoC** | Phase 1 | C2 domains, IP addresses, and classified networking strings [WPeGPT_Config/wpe_ai_controller.py:1104-1108](). |
| **Behavioral Hits** | Phase 1 | Matches in buckets like `keylogger`, `injection`, or `persistence` [WPeGPT_Config/wpe_ai_controller.py:1109-1111](). |
| **Shellcode Loader** | Phase 2/3 | AI-detected patterns of `VirtualAlloc`, `WriteProcessMemory`, and `CreateRemoteThread`. |
| **Installer Detection** | Phase 1 | Presence of `Nullsoft`, `Inno Setup`, or `WiX` strings [WPeGPT_Config/wpe_ai_controller.py:1113-1115](). |

### Intent Classification
The controller assigns one of three primary classifications:
1.  **Malicious**: High concentration of injection, persistence, and C2 communication indicators.
2.  **Installer/Legitimate**: Presence of installer framework strings and standard file operations.
3.  **Suspicious/Unknown**: Presence of anti-analysis or crypto without clear malicious intent.

**Sources:** [WPeGPT_Config/wpe_ai_controller.py:1092-1135]()

---

## Data Flow: Synthesis to Report

The following diagram illustrates how disparate data points from the three phases converge in `_generate_conclusion` to produce the final `analysis_report.json`.

### Synthesis and Output Flow
```mermaid
graph TD
    subgraph "Phase Data Inputs"
        P1["Phase 1: Classified Strings & IoCs"]
        P2["Phase 2: Critical Path Summaries"]
        P3["Phase 3: Full Scan Results"]
    end

    subgraph "wpe_ai_controller.py"
        GC["_generate_conclusion()"]
        HEU["Heuristic Engine"]
        CLASS["Intent Classifier"]
    end

    subgraph "Output Persistence"
        JSON["analysis_report.json"]
        MD["analysis_report.md"]
        IDA["IDA Database Comments"]
    end

    P1 --> GC
    P2 --> GC
    P3 --> GC
    GC --> HEU
    HEU --> CLASS
    CLASS --> JSON
    CLASS --> MD
    CLASS --> IDA
```
**Sources:** [WPeGPT_Config/wpe_ai_controller.py:1092-1160](), [WPeGPT_Config/wpe_ai_controller.py:1175-1215]()

---

## Technical Implementation Details

### Final Conclusion Synthesis
The `_generate_conclusion` function builds a comprehensive prompt for the LLM that includes the binary's metadata, the identified network IoCs, and the summaries of all suspicious functions found across both Phase 2 and Phase 3 [WPeGPT_Config/wpe_ai_controller.py:1120-1130]().

### Conclusion Structure
The resulting conclusion is structured into the following sections in the final report:
*   **Binary Information**: Name, MD5, and Architecture.
*   **Behavioral Summary**: A high-level description of what the program does.
*   **Malicious Indicators**: A bulleted list of why the binary is flagged.
*   **Final Verdict**: The definitive classification (Malicious/Legitimate/Installer).

### Logic Mapping: Code to Natural Language
This diagram maps the internal code structures used during the conclusion phase to their final representation in the generated report.

```mermaid
classDiagram
    class WPeAIController {
        +_generate_conclusion()
        +_save_report()
        +results_dir: str
    }
    class AnalysisReport {
        +binary_info: dict
        +string_categories: dict
        +network_iocs: list
        +suspicious_functions: list
        +conclusion: str
    }
    WPeAIController --> AnalysisReport : "populates"
    AnalysisReport --> "analysis_report.json" : "serialized to"
    AnalysisReport --> "analysis_report.md" : "formatted to"
```
**Sources:** [WPeGPT_Config/wpe_ai_controller.py:1137-1173](), [WPeGPT_Config/wpe_ai_controller.py:1220-1250]()

### Reporting and Persistence
Once the conclusion is generated, the controller invokes `_save_report`. This writes the `analysis_report.json` and `analysis_report.md` files to the `<binary>_WPeAI_Results` directory [WPeGPT_Config/wpe_ai_controller.py:1175-1185](). Simultaneously, the final verdict is written back to the IDA database as a global comment at the entry point or in the "Program Segmentation" view using `set_cmt` [WPeGPT_Config/wpe_ai_controller.py:1150-1160]().

**Sources:** [WPeGPT_Config/wpe_ai_controller.py:1175-1250]()

---

# Page: AI Integration & LLM Communication

# AI Integration & LLM Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WPeGPT.py](WPeGPT.py)
- [WPeGPT_Config/wpe_ai_controller.py](WPeGPT_Config/wpe_ai_controller.py)
- [requirements.txt](requirements.txt)

</details>



WPeGPT leverages Large Language Models (LLMs) to perform semantic analysis of decompiled code. It abstracts various AI backends behind an OpenAI-compatible interface, allowing it to communicate with local or cloud-based models for function explanation, vulnerability detection, and automated renaming.

## Architecture Overview

The communication flow begins when a user triggers an action in IDA Pro or the external `wpe_ai_controller.py` initiates a request. The `WPeGPT.py` plugin acts as the primary client, managing API interactions, prompt construction, and response parsing.

### Code-to-Entity Mapping
The following diagram illustrates how the abstract concept of "LLM Integration" is implemented through specific classes and functions within the codebase.

**AI Communication Bridging Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space (AI)"
        P["Prompt Templates (_PROMPTS_EN/_PROMPTS_CN)"]
        R["AI Response (JSON/Markdown)"]
    end

    subgraph "Code Entity Space (WPeGPT)"
        direction TB
        BC["_build_client() in WPeGPT.py"]
        TM["_wpe_tasks Manager"]
        QC["query() in wpe_ai_controller.py"]
        CFG["config.py (API_KEY, MODEL)"]
    end

    CFG --> BC
    BC -->|"Initialize OpenAI Client"| P
    P -->|"Formatted with Pseudocode"| TM
    TM -->|"Async Request"| R
    QC -->|"TCP JSON-RPC"| TM
```
**Sources:**
- `WPeGPT.py`: [36-44](), [706-745]()
- `WPeGPT_Config/config.py`: [4-16]()
- `WPeGPT_Config/wpe_ai_controller.py`: [98-110]()

## OpenAI-Compatible API Integration

WPeGPT uses the `openai` Python library as its primary transport layer. It is designed to work with any provider that supports the OpenAI chat completion schema, including DeepSeek, Aliyun DashScope (Qwen), and local instances like Ollama or LocalAI.

### Client Initialization
The plugin dynamically builds an AI client using the `_build_client` function. This function handles:
*   **Authentication**: Uses `API_KEY` from `config.py`.
*   **Endpoint Routing**: Directs requests to `API_BASE_URL`.
*   **Proxy Configuration**: If `FORWARD_PROXY` is defined in `config.py`, it initializes an `httpx.Client` with proxy settings to pass to the OpenAI constructor.

### Supported Providers & Configuration
For a detailed guide on setting up specific providers and troubleshooting connection issues (such as `urllib3` version conflicts), see **[Supported LLM Providers & API Configuration](#4.1)**.

**Sources:**
- `WPeGPT.py`: [706-745]()
- `requirements.txt`: [1-2]()

## Prompt Engineering & Analysis Types

WPeGPT transforms decompiled C-like pseudocode into natural language prompts. It supports five distinct analysis types, each governed by a specific template in the `_PROMPTS_CN` (Chinese) or `_PROMPTS_EN` (English) dictionaries.

| Analysis Type | Code Function | Purpose |
| :--- | :--- | :--- |
| **Explain** | `cmd_explain_function` | Provides a high-level summary of logic and intent. |
| **Rename** | `cmd_rename_function` | Suggests meaningful names for local variables and the function itself. |
| **Vuln** | `cmd_find_vulnerabilities` | Identifies security flaws like buffer overflows or logic errors. |
| **Exploit** | `cmd_generate_exploit` | (If supported) Attempts to generate a PoC for identified vulnerabilities. |
| **Python** | `cmd_to_python` | Translates the decompiled C logic into functional Python code. |

### Prompt Processing Workflow
The system fetches pseudocode via `ida_hexrays.decompile` [WPeGPT.py:101](), cleans it, and injects it into the selected template. The resulting AI response is then parsed to extract either text for comments or JSON for database modifications.

For details on the prompt templates and how AI responses are written back to the IDB, see **[Prompt Templates & Analysis Types](#4.2)**.

**Sources:**
- `WPeGPT.py`: [101-107](), [470-655]()

## Task Management & Concurrency

To prevent the IDA Pro UI from freezing during long-running AI queries, WPeGPT implements an asynchronous task system.

**Task Lifecycle Diagram**
```mermaid
sequenceDiagram
    participant U as User/Controller
    participant T as _wpe_tasks Manager
    participant W as Worker Thread
    participant LLM as LLM Provider

    U->>T: Dispatch Command (e.g., cmd_explain_function)
    T->>T: Create task_id (Status: pending)
    T->>W: Spawn _start_async_ai_task
    U-->>T: Return task_id immediately
    W->>LLM: Send Prompt (HTTP POST)
    LLM-->>W: AI Response
    W->>T: Update task_id (Status: done, Result: text)
    U->>T: Poll Status (task_id)
    T-->>U: Return AI Result
```

*   **Thread Safety**: The `_wpe_tasks` dictionary is protected by `_wpe_tasks_lock` [WPeGPT.py:42]() to handle concurrent requests from the external `wpe_ai_controller.py`.
*   **Rate Limiting**: The external controller uses a `ThreadPoolExecutor` with a configurable `MAX_WORKERS` to manage API throughput and avoid provider rate limits [WPeGPT_Config/wpe_ai_controller.py:20]().

**Sources:**
- `WPeGPT.py`: [41-44](), [748-775]()
- `WPeGPT_Config/wpe_ai_controller.py`: [20](), [103]()

---

# Page: Supported LLM Providers & API Configuration

# Supported LLM Providers & API Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WPeGPT.py](WPeGPT.py)
- [WPeGPT_Config/config.py](WPeGPT_Config/config.py)
- [requirements.txt](requirements.txt)

</details>



This page details the technical implementation and configuration of Large Language Model (LLM) providers within WPeGPT. The system is designed to be provider-agnostic, supporting any service that adheres to the OpenAI-compatible API specification, including OpenAI, DeepSeek, and Aliyun DashScope (Qwen).

## Configuration Overview

Configuration is centralized in `WPeGPT_Config/config.py`. The plugin dynamically loads these settings at runtime to initialize the AI client factory.

| Configuration Key | Description | Source |
|:---|:---|:---|
| `MODEL` | The specific model identifier (e.g., `gpt-4-turbo`, `deepseek-chat`, `qwen-max`). | `[WPeGPT_Config/config.py:7]()` |
| `API_KEY` | The authentication token provided by the LLM service. | `[WPeGPT_Config/config.py:10]()` |
| `API_BASE_URL` | The endpoint for the provider (e.g., `https://api.openai.com/v1`). | `[WPeGPT_Config/config.py:13]()` |
| `FORWARD_PROXY` | HTTP/HTTPS proxy URL for environments with restricted internet access. | `[WPeGPT_Config/config.py:21]()` |
| `ZH_CN` | Boolean flag to toggle between Chinese (`True`) and English (`False`) prompts. | `[WPeGPT_Config/config.py:17]()` |

**Sources:** `[WPeGPT_Config/config.py:7-21]()`

---

## The Client Factory: `_build_client`

The `_build_client` function in `WPeGPT.py` serves as the primary factory for generating authenticated `openai.OpenAI` client instances. It handles the integration of proxy settings and custom transport layers.

### Implementation Details
The factory performs the following steps:
1.  **Dependency Check**: Verifies if `openai` and `httpx` are available in the IDA Python environment `[WPeGPT.py:18-27]()`.
2.  **Transport Configuration**: If `FORWARD_PROXY` is defined in `config.py`, it initializes an `httpx.Client` with the specified proxy `[WPeGPT.py:293-294]()`.
3.  **Client Instantiation**: Returns an `openai.OpenAI` object configured with the `api_key`, `base_url`, and the custom `http_client` `[WPeGPT.py:295-299]()`.

### Data Flow: Config to AI Client
The following diagram illustrates how configuration variables are mapped to the internal code entities that facilitate AI communication.

**LLM Configuration to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Config)"
        A["API_KEY"]
        B["API_BASE_URL"]
        C["FORWARD_PROXY"]
        D["MODEL"]
    end

    subgraph "Code Entity Space (WPeGPT.py)"
        E["config.API_KEY"]
        F["config.API_BASE_URL"]
        G["config.FORWARD_PROXY"]
        H["_build_client()"]
        I["httpx.Client(proxies=...)"]
        J["openai.OpenAI()"]
    end

    A --> E
    B --> F
    C --> G
    D --> K["_start_async_ai_task()"]
    
    E --> H
    F --> H
    G --> I
    I --> H
    H --> J
    J --> K
```
**Sources:** `[WPeGPT.py:288-300]()`, `[WPeGPT.py:302-310]()`

---

## Provider Compatibility & Specifics

WPeGPT supports multiple providers by leveraging the standardized OpenAI API format.

### Supported Providers
*   **OpenAI**: Standard integration via `https://api.openai.com/v1`.
*   **DeepSeek**: High-performance alternative using `https://api.deepseek.com`.
*   **Aliyun DashScope (Qwen)**: Compatible via their OpenAI-compatible endpoint.

### Proxy Handling
For users behind corporate firewalls, the `FORWARD_PROXY` setting is passed to the `httpx.Client`. This transport layer is then injected into the OpenAI client.
*   **Code Site**: `http_client = httpx.Client(proxies=config.FORWARD_PROXY)` `[WPeGPT.py:293-294]()`.

### urllib3 Version Compatibility
Users may encounter warnings regarding `urllib3` versions (e.g., `v2.0` requiring OpenSSL 1.1.1+). Since IDA Pro often uses its own bundled Python environment, it is recommended to ensure `urllib3<2.0` is installed if the system OpenSSL is outdated. This is implicitly managed by the `requirements.txt` environment setup `[requirements.txt:1-2]()`.

---

## Interaction Flow for AI Tasks

When a user triggers an AI action (e.g., "Explain Function"), the system follows a structured path from UI event to LLM request.

**AI Request Lifecycle**
```mermaid
sequenceDiagram
    participant U as User (IDA Pro)
    participant H as WPeCommandHandler
    participant T as _start_async_ai_task
    participant F as _build_client
    participant L as LLM Provider (API)

    U->>H: Right-Click -> Explain Function
    H->>T: Dispatch Task (task_id)
    activate T
    T->>F: Request Client Instance
    F-->>T: Return openai.OpenAI Object
    T->>L: chat.completions.create(model, messages)
    L-->>T: JSON Response
    T->>T: Update _wpe_tasks[task_id]
    deactivate T
    T->>U: IDA UI Refresh (execute_sync)
```

### Key Functions
*   **`_start_async_ai_task(prompt, task_id, model=None)`**: The core asynchronous wrapper that executes the LLM request in a separate thread to prevent IDA UI freezing `[WPeGPT.py:302-330]()`.
*   **`openai.chat.completions.create`**: The specific method used to send prompts to the configured `MODEL` `[WPeGPT.py:313-318]()`.
*   **`_wpe_tasks`**: A global dictionary used to track the status (`pending`, `done`, `error`) and results of ongoing AI requests `[WPeGPT.py:41-42]()`.

**Sources:** `[WPeGPT.py:302-335]()`, `[WPeGPT.py:41-44]()`

---

# Page: Prompt Templates & Analysis Types

# Prompt Templates & Analysis Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMG/resultExample.gif](IMG/resultExample.gif)
- [README.md](README.md)
- [WPeGPT.py](WPeGPT.py)

</details>



This page documents the prompt template system within WPeGPT, focusing on how natural language instructions are structured, how analysis types are categorized, and how the system bridges the gap between raw decompiled pseudocode and actionable AI-generated insights.

## Prompt Template System Overview

WPeGPT utilizes a structured dictionary-based prompt system to maintain consistency across different analysis tasks. These templates are stored in `WPeGPT.py` as `_PROMPTS_CN` (Chinese) and `_PROMPTS_EN` (English). The selection of the template set is governed by the `ZH_CN` flag defined in `WPeGPT_Config/config.py` [WPeGPT.py:37-37]().

### Data Flow: From Code to AI
The system extracts context from the IDA database (IDB), wraps it in a specific template based on the user's request, and transmits it to the LLM.

```mermaid
graph TD
    subgraph "IDA Pro Space"
        A["Pseudocode (ida_hexrays)"]
        B["Function Context (idc)"]
    end

    subgraph "WPeGPT Plugin Logic"
        C["ZH_CN Flag Check"]
        D{"Template Selector"}
        E["_PROMPTS_CN"]
        F["_PROMPTS_EN"]
        G["String Formatting (%)"]
    end

    subgraph "Natural Language Space"
        H["Final AI Prompt"]
        I["LLM Inference"]
    end

    A & B --> D
    C --> D
    D --> E
    D --> F
    E & F --> G
    G --> H
    H --> I
```
**Sources:** [WPeGPT.py:37-37](), [WPeGPT.py:1053-1070](), [WPeGPT.py:1120-1135]()

---

## Analysis Types & Templates

WPeGPT defines five primary analysis types. Each type corresponds to a key in the `_PROMPTS_*` dictionaries and serves a specific reverse engineering objective.

### 1. Explain (`explain`)
Provides a high-level summary of the function's purpose and behavior.
*   **Input:** Function pseudocode.
*   **Output:** A natural language explanation written back as a function comment [WPeGPT.py:1120-1123]().

### 2. Rename (`rename`)
Analyzes variable usage to suggest meaningful names for local variables and parameters.
*   **Input:** Function pseudocode.
*   **Output:** A JSON-formatted list of suggested renames [WPeGPT.py:1124-1127]().
*   **Implementation:** Uses `ida_hexrays.rename_lvar` to commit changes to the IDB [WPeGPT.py:1085-1100]().

### 3. Vulnerability (`vuln`)
Scans the function for common security flaws (e.g., buffer overflows, logic errors).
*   **Input:** Function pseudocode.
*   **Output:** A list of potential vulnerabilities and their impact [WPeGPT.py:1128-1131]().

### 4. Exploit (`exploit`)
Attempts to generate a Proof-of-Concept (PoC) for vulnerabilities found in the `vuln` phase.
*   **Input:** Function pseudocode + Vulnerability context.
*   **Output:** Exploit code (usually Python/C) [WPeGPT.py:1132-1135]().

### 5. Python Restore (`python`)
Translates decompiled C/C++ pseudocode into equivalent Python code, particularly useful for understanding custom encryption or encoding logic (e.g., XOR loops).
*   **Input:** Function pseudocode.
*   **Output:** Pure Python implementation of the logic [WPeGPT.py:50-51]().

**Sources:** [WPeGPT.py:1120-1135](), [WPeGPT.py:1085-1100]()

---

## Response Parsing & IDB Integration

Once the AI returns a response, WPeGPT must translate that natural language or JSON output back into the "Code Entity Space."

### Logic Flow: AI to IDA
The plugin uses `execute_sync` with the `MFF_WRITE` flag to ensure thread-safe updates to the IDA database [WPeGPT.py:1040-1045]().

```mermaid
graph LR
    subgraph "AI Output"
        AI_RES["LLM Response Text"]
    end

    subgraph "WPeGPT Parsers"
        P_CMT["Comment Formatter"]
        P_VAR["JSON Rename Parser"]
    end

    subgraph "IDA Database (Code Entity Space)"
        IDB_CMT["idc.set_func_cmt"]
        IDB_REN["ida_hexrays.rename_lvar"]
    end

    AI_RES --> P_CMT
    AI_RES --> P_VAR
    P_CMT --> IDB_CMT
    P_VAR --> IDB_REN
```

### Variable Renaming Mechanism
For the `rename` task, the AI is instructed to return a JSON object. The plugin iterates through this object and applies changes:
1.  It acquires the `vdui` (View Desktop User Interface) for the current pseudocode window [WPeGPT.py:1078-1079]().
2.  It iterates through the suggested names [WPeGPT.py:1089-1090]().
3.  It calls `ida_hexrays.rename_lvar` to update the variable name in the Hex-Rays decompiler view [WPeGPT.py:1099-1099]().

**Sources:** [WPeGPT.py:1040-1045](), [WPeGPT.py:1078-1100]()

---

## Technical Implementation Details

### Prompt Selection Logic
The `_start_async_ai_task` function is the primary entry point for interactive analysis. It selects the prompt based on the `analysis_type` parameter:

| Analysis Type | Source Template Key | Result Destination |
| :--- | :--- | :--- |
| `explain` | `_PROMPTS_CN['explain']` | Function Comment |
| `rename` | `_PROMPTS_CN['rename']` | Lvar Renames |
| `vuln` | `_PROMPTS_CN['vuln']` | Function Comment |
| `exploit` | `_PROMPTS_CN['exploit']` | Function Comment |

### Formatting with Pseudocode
Prompts are formatted using the `%` operator, where `%s` is replaced by the string representation of the decompiled function [WPeGPT.py:1053-1070](). 

Example structure (Simplified):
```python
# From _PROMPTS_EN['explain']
"Analyze the following pseudocode and explain its purpose:\n\n%s"
```

**Sources:** [WPeGPT.py:1053-1070](), [WPeGPT.py:1120-1135]()

---

# Page: Output & Reporting

# Output & Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMG/resultExample.gif](IMG/resultExample.gif)
- [README.md](README.md)
- [WPeGPT_Config/wpe_ai_controller.py](WPeGPT_Config/wpe_ai_controller.py)

</details>



WPeGPT persists analysis results through three primary mechanisms: direct annotations within the IDA database, structured external reports (JSON/Markdown), and real-time execution logs. This multi-layered approach ensures that insights are available both interactively during a reverse engineering session and offline for automated processing.

## IDA Database Annotations

The primary output for an analyst is the enrichment of the IDA `.idb` or `.i64` database. WPeGPT writes AI-generated insights directly into the database to provide immediate context during manual inspection.

### Comment Markers
To prevent redundant API calls and re-analysis, WPeGPT uses specific state markers within IDA comments. When a function is explained, the result is wrapped in `WPeChat_START` and `WPeChat_END` tags. The plugin checks for these tags before initiating new requests.

### Data Persistence Methods
The plugin utilizes several IDA Pro API wrappers to modify the database:
*   **Function Summaries**: Written as function-level comments using `idc.set_func_cmt` [WPeGPT.py:1016-1017]().
*   **Vulnerability/Exploit Data**: Written as repeatable or non-repeatable comments at specific addresses via `idc.set_cmt` [WPeGPT.py:1018-1019]().
*   **Variable Renaming**: AI-suggested names for local variables are applied using `ida_hexrays.rename_lvar` [WPeGPT.py:1030-1033]().
*   **Function Renaming**: Subroutines can be renamed globally using `idc.set_name` [WPeGPT.py:1027-1028]().

For details, see [IDA Database Annotations](#5.1).

## WPeAI_Results Report Directory

When running the [Automated Analysis Pipeline](#3), the `wpe_ai_controller.py` script generates a structured output directory named `<binary_name>_WPeAI_Results/` [wpe_ai_controller.py:109](). This directory serves as the permanent record for headless analysis runs.

### Report Formats
| Format | File Name | Purpose |
| :--- | :--- | :--- |
| **JSON** | `analysis_report.json` | Machine-readable schema containing binary metadata, categorized strings, network IoCs, and function scores. |
| **Markdown** | `analysis_report.md` | Human-readable report summarizing findings, suspicious functions, and the final AI conclusion. |
| **Log** | `wpe_ai_controller.log` | Real-time trace of the analysis execution, captured via the `TeeWriter` class. |

### TeeWriter Mechanism
The `TeeWriter` class in `wpe_ai_controller.py` [wpe_ai_controller.py:113-131]() facilitates real-time logging by simultaneously streaming data to `sys.stdout` (the console) and the log file. This ensures that even if the controller crashes, the progress up to that point is preserved.

For details, see [WPeAI_Results Report Directory](#5.2).

## Data Flow: From AI to Persistence

The following diagram illustrates how analysis data flows from the AI engine through the controller and plugin to reach the final output formats.

### Persistence Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space (AI Output)"
        AI_RESP["AI Response (JSON/Text)"]
    end

    subgraph "Code Entity Space (wpe_ai_controller.py)"
        CONTROLLER["WPeAIController"]
        TEE["TeeWriter"]
        REP_GEN["_generate_conclusion"]
    end

    subgraph "IDA Space (WPeGPT.py)"
        PLUGIN["WPeGPT Plugin"]
        CMT_TAGS["WPeChat_START/END Tags"]
    end

    AI_RESP --> CONTROLLER
    CONTROLLER --> TEE
    CONTROLLER --> REP_GEN
    
    REP_GEN -->|"Write File"| JSON["analysis_report.json"]
    REP_GEN -->|"Write File"| MD["analysis_report.md"]
    TEE -->|"Stream"| LOG["wpe_ai_controller.log"]
    
    CONTROLLER -->|"set_comment command"| PLUGIN
    PLUGIN -->|"idc.set_func_cmt"| CMT_TAGS
```
**Sources:** [wpe_ai_controller.py:113-131](), [wpe_ai_controller.py:157-159](), [WPeGPT.py:1016-1019]()

## Reporting Components and Code Entities

This table maps reporting features to the specific code entities responsible for their generation.

| System Name | Code Entity (Class/Function) | File Path |
| :--- | :--- | :--- |
| **Log Streamer** | `TeeWriter` | [WPeGPT_Config/wpe_ai_controller.py:113-131]() |
| **JSON Exporter** | `WPeAIController.run` | [WPeGPT_Config/wpe_ai_controller.py:20-20]() |
| **MD Exporter** | `_generate_conclusion` | [WPeGPT_Config/wpe_ai_controller.py:157-160]() |
| **IDA Writer** | `WPeCommandHandler` (set_comment) | [WPeGPT.py:823-833]() |
| **Variable Renamer** | `rename_lvar` | [WPeGPT.py:1030-1033]() |

### Data Association Diagram
```mermaid
graph LR
    subgraph "Reporting Logic"
        direction TB
        A["wpe_ai_controller.py"]
        B["WPeGPT.py"]
    end

    subgraph "Output Entities"
        JSON_OUT["analysis_report.json"]
        MD_OUT["analysis_report.md"]
        LOG_OUT["wpe_ai_controller.log"]
        IDA_DB["IDA .idb/.i64"]
    end

    A -- "TeeWriter.write()" --> LOG_OUT
    A -- "json.dump()" --> JSON_OUT
    A -- "markdown templates" --> MD_OUT
    B -- "idc.set_func_cmt()" --> IDA_DB
    B -- "ida_hexrays.rename_lvar()" --> IDA_DB
```
**Sources:** [wpe_ai_controller.py:119-123](), [WPeGPT.py:1016-1033]()

---
**Sources:**
*   Persistence logic: [WPeGPT.py:1010-1040]()
*   Report generation: [wpe_ai_controller.py:157-174]()
*   Logging mechanism: [wpe_ai_controller.py:113-131]()
*   Headless execution entry: [wpe_ai_controller.py:1-20]()

---

# Page: IDA Database Annotations

# IDA Database Annotations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WPeGPT.py](WPeGPT.py)
- [WPeGPT_Config/wpe_ai_controller.py](WPeGPT_Config/wpe_ai_controller.py)

</details>



The **IDA Database Annotations** system in WPeGPT is responsible for persisting AI-generated insights directly into the IDA Pro database (`.idb`/`.i64`). By writing results back to the database, WPeGPT ensures that analysis remains visible to the researcher within the standard IDA interface (Pseudocode and Disassembly views) and prevents redundant, costly LLM API calls through state-tracking markers.

## Core Annotation Mechanisms

WPeGPT utilizes several IDA SDK and IDC APIs to modify the database. These operations are typically wrapped in `execute_sync` with `MFF_WRITE` flags when called from background threads to ensure thread safety within IDA's single-threaded kernel [WPeGPT.py:656-658]().

### 1. Function and Address Comments
WPeGPT distinguishes between function-level summaries and specific address-level notes.

*   **Function Comments**: Used for general explanations and behavioral summaries. Implemented via `idc.set_func_cmt(ea, comment, repeatable)` [WPeGPT.py:104-105]().
*   **Address Comments**: Used for specific insights at a particular instruction or virtual address. Implemented via `idc.set_cmt(ea, comment, 0)` [WPeGPT.py:441-443]().

### 2. Renaming Entities
To improve code readability, WPeGPT renames functions and local variables based on AI suggestions.

*   **Function Renaming**: Global function names are updated using `idc.set_name(ea, new_name, idc.SN_CHECK)` [WPeGPT.py:445-447]().
*   **Local Variable Renaming**: Inside the Hex-Rays decompiler, local variables are renamed using `ida_hexrays.rename_lvar(func_details.entry_ea, old_name, new_name)` [WPeGPT.py:660-664](). This is critical for transforming generic names like `v1`, `a2` into semantic names like `socket_fd` or `buffer_ptr`.

| Annotation Type | IDA API Function | Scope | Use Case |
| :--- | :--- | :--- | :--- |
| **Function Comment** | `idc.set_func_cmt` | Function Header | High-level logic explanation |
| **Address Comment** | `idc.set_cmt` | Specific EA | Vulnerability markers, IoC notes |
| **Function Name** | `idc.set_name` | Global | Renaming `sub_1234` to `decrypt_payload` |
| **Local Variable** | `ida_hexrays.rename_lvar` | Function Scope | Renaming stack/register variables |

**Sources:** [WPeGPT.py:104-105](), [WPeGPT.py:441-447](), [WPeGPT.py:656-664]()

---

## State Management: WPeChat Markers

To prevent re-analyzing the same function multiple times (which saves tokens and time), WPeGPT implements a "State Marker" system using specific comment tags.

### Tag Definitions
*   **`WPeChat_START`**: Marks the beginning of an AI-generated block in a function comment.
*   **`WPeChat_END`**: Marks the end of the AI-generated block.

### Logic Flow
When a user triggers an analysis (e.g., via `Ctrl+Alt+G`), the `AutoHandler` or `WPeCommandHandler` checks the existing function comment [WPeGPT.py:643-646]().

1.  **Check**: Does the comment contain `WPeChat_START`?
2.  **Action**: If found, the plugin assumes the function has already been analyzed. It may skip the request or prompt the user to overwrite.
3.  **Write**: When writing new results, the plugin wraps the AI response:
    ```text
    <Existing User Comments>
    ----- WPeChat_START -----
    [AI Analysis Results...]
    ----- WPeChat_END -----
    ```

**Sources:** [WPeGPT.py:643-646](), [WPeGPT.py:668-672]()

---

## Data Flow: From LLM to Database

The following diagram illustrates how an AI response is parsed and distributed to various IDA database components.

### AI Result Distribution Flow
```mermaid
graph TD
    subgraph "Natural Language Space (LLM Response)"
        A["AI_Response_JSON"] -- "contains" --> B["'explanation'"]
        A -- "contains" --> C["'new_function_name'"]
        A -- "contains" --> D["'variables' list"]
    end

    subgraph "Code Entity Space (IDA Database)"
        B --> E["idc.set_func_cmt"]
        C --> F["idc.set_name"]
        D --> G["ida_hexrays.rename_lvar"]
        
        E -.-> H["Function: sub_401000"]
        F -.-> H
        G -.-> I["Local Var: v1 -> buf"]
    end

    subgraph "State Tracking"
        J["WPeChat_START/END"] -- "Wraps" --> E
    end
```
**Sources:** [WPeGPT.py:650-675](), [wpe_ai_controller.py:348-355]()

---

## Automated Controller Updates

When running in automated mode via `wpe_ai_controller.py`, the controller sends commands to the IDA-resident `WPeServer` to perform these annotations remotely.

### Sequence of Remote Annotations
1.  **`explain_function`**: The controller requests an explanation. The IDA plugin performs the decompile, sends it to the AI, and writes the comment back using the `WPeChat` markers [WPeGPT.py:433-439]().
2.  **`rename_function_addr`**: After the controller processes multiple functions, it may decide on a final naming scheme and send this command to update the IDA database [WPeGPT.py:445-447]().
3.  **`set_comment`**: Used for global annotations such as string classification or vulnerability findings at specific addresses [WPeGPT.py:441-443]().

### Controller-to-IDA Annotation Mapping
```mermaid
sequenceDiagram
    participant C as wpe_ai_controller.py
    participant S as WPeServer (IDA)
    participant DB as .idb Database

    C->>S: "set_comment" {address, comment}
    S->>DB: idc.set_cmt(ea, cmt)
    
    C->>S: "rename_function_addr" {address, new_name}
    S->>DB: idc.set_name(ea, name)

    Note over C,DB: Markers prevent redundant Phase 2/3 analysis
```
**Sources:** [WPeGPT.py:441-447](), [wpe_ai_controller.py:280-295]()

## Implementation Details

### Thread Synchronization
Because IDA is not thread-safe for database writes, all annotation logic initiated by the AI callback is wrapped in `ida_kernwin.execute_sync`.

```python
# Example of synchronized write in WPeGPT
def sync_rename_vars(ea, var_map):
    for old_name, new_name in var_map.items():
        ida_hexrays.rename_lvar(ea, old_name, new_name)

# Called via:
# ida_kernwin.execute_sync(functools.partial(sync_rename_vars, ea, vars), ida_kernwin.MFF_WRITE)
```
**Sources:** [WPeGPT.py:656-664]()

### Marker Insertion Logic
The `WPeChat_START` and `WPeChat_END` tags are appended to the existing comment to preserve any manual notes the analyst might have already written.

```python
# Pseudo-logic in WPeGPT.py
existing_cmt = idc.get_func_cmt(ea, 0) or ""
if "WPeChat_START" not in existing_cmt:
    new_cmt = f"{existing_cmt}\n\n----- WPeChat_START -----\n{ai_text}\n----- WPeChat_END -----\n"
    idc.set_func_cmt(ea, new_cmt, 0)
```
**Sources:** [WPeGPT.py:668-675]()

---

# Page: WPeAI_Results Report Directory

# 5.2. WPeAI_Results Report Directory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [WPeGPT_Config/wpe_ai_controller.py](WPeGPT_Config/wpe_ai_controller.py)

</details>



The **WPeAI_Results Report Directory** is the persistent storage layer for the automated analysis pipeline driven by `wpe_ai_controller.py`. When an analyst triggers an automated mode (`light`, `full`, or `vuln`), the controller aggregates multi-phase intelligence—including string classifications, network IoCs, function suspiciousness scores, and AI-generated summaries—into a structured output folder named `<binary_name>_WPeAI_Results/` [WPeGPT_Config/wpe_ai_controller.py:44-44]().

## Directory Structure and Lifecycle

The directory is created at the start of the analysis process. If an output path is not specified via the `--output` flag, it defaults to a subdirectory relative to the binary being analyzed [WPeGPT_Config/wpe_ai_controller.py:105-109]().

### File Components
| File | Format | Purpose |
| :--- | :--- | :--- |
| `analysis_report.json` | JSON | Machine-readable data containing the complete state of the analysis, including all function scores and AI responses. |
| `analysis_report.md` | Markdown | Human-readable executive summary and detailed function breakdown. |
| `wpe_ai_analysis.log` | Text | Real-time execution log capturing TCP communication, thread pool status, and AI provider errors. |

## Implementation Details: TeeWriter and Logging

The controller utilizes a `TeeWriter` class to handle real-time logging. This class duplicates `sys.stdout` to a file, ensuring that the console output seen by the analyst is preserved for post-mortem debugging [WPeGPT_Config/wpe_ai_controller.py:113-131]().

```mermaid
graph TD
    subgraph "Logging System"
        A["wpe_ai_controller.py"] --> B["TeeWriter"]
        B --> C["Standard Output (Console)"]
        B --> D["wpe_ai_analysis.log"]
    end
    
    subgraph "Report Generation"
        E["WPeAIController.run()"] --> F["_generate_report()"]
        F --> G["analysis_report.json"]
        F --> H["analysis_report.md"]
    end
```
**Sources:** [WPeGPT_Config/wpe_ai_controller.py:113-131](), [WPeGPT_Config/wpe_ai_controller.py:157-159]()

## The analysis_report.json Schema

This file serves as the ground truth for the analysis session. It is structured to allow other tools to ingest WPeGPT findings.

### Key Data Sections
1.  **Binary Metadata**: Basic info including filename and analysis timestamp.
2.  **String Categories**: The result of Phase 1 classification, grouping strings into 10 behavioral buckets (e.g., `networking`, `injection`, `antianalysis`) [README.md:40-40]().
3.  **Network IoCs**: Extracted and decrypted IP addresses, domains, and URLs [README.md:41-41]().
4.  **Function Analysis**: A list of analyzed functions containing:
    *   Function name and address.
    *   Suspiciousness score [README.md:42-42]().
    *   AI-generated purpose and behavior summary.
    *   Vulnerability findings (if in `vuln` mode).
5.  **Conclusion**: The final intent classification (Malicious, Legitimate, or Installer) generated in Phase 3 [README.md:58-58]().

## The analysis_report.md Format

The Markdown report is designed for human analysts to quickly assess the binary's capabilities. It follows a standard template defined in the `_LABELS` dictionary [WPeGPT_Config/wpe_ai_controller.py:134-200]().

### Sections
*   **Program Purpose Analysis**: An executive summary of what the binary does.
*   **Network IoCs**: A table of extracted network indicators.
*   **Suspicious Functions**: A prioritized list of functions that the analyst should examine manually.
*   **Critical Path Analysis Details**: Deep dives into the most important functions identified during BFS traversal.
*   **Statistics**: Summary of functions analyzed vs. skipped (stdlib filtering) [WPeGPT_Config/wpe_ai_controller.py:165-168]().

## Data Flow: From IDA to Report

The following diagram illustrates how data flows from the IDA database through the controller's logic into the final report files.

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro (WPeServer)"
    participant CTRL as "wpe_ai_controller.py"
    participant AI as "LLM Provider"
    participant FS as "WPeAI_Results/"

    CTRL->>IDA: get_info / get_strings
    IDA-->>CTRL: Binary Info / String Table
    CTRL->>CTRL: _extract_network_addresses()
    
    CTRL->>IDA: get_functions / get_call_tree
    IDA-->>CTRL: Function List / Call Graph
    CTRL->>CTRL: _rank_functions() (Scoring)
    
    CTRL->>AI: query(Prompt + Pseudocode)
    AI-->>CTRL: JSON/Markdown Response
    
    CTRL->>FS: Write analysis_report.json
    CTRL->>FS: Write analysis_report.md
```
**Sources:** [WPeGPT_Config/wpe_ai_controller.py:142-159](), [README.md:31-44]()

## CLI Flags for Output Control

The `wpe_ai_controller.py` provides several command-line arguments to customize the reporting behavior [WPeGPT_Config/wpe_ai_controller.py:6-9]():

*   `--mode`: Selects between `light`, `full`, and `vuln`. This determines the depth of the report.
*   `--output`: Overrides the default directory name for the results.
*   `--log-file`: Specifies a custom path for the execution log.

**Sources:**
- [README.md:40-58]()
- [WPeGPT_Config/wpe_ai_controller.py:6-46]()
- [WPeGPT_Config/wpe_ai_controller.py:113-200]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ZH_CN.md](README.ZH_CN.md)
- [README.md](README.md)
- [WPeGPT.py](WPeGPT.py)
- [WPeGPT_Config/config.py](WPeGPT_Config/config.py)
- [WPeGPT_Config/wpe_ai_controller.py](WPeGPT_Config/wpe_ai_controller.py)

</details>



This page provides technical definitions for codebase-specific terms, abbreviations, and architectural components within WPeGPT. It serves as a reference for onboarding engineers to understand the interaction between IDA Pro, the embedded TCP server, and the external AI controller.

## 1. Core System Components

| Term | Definition | Implementation Detail |
|:---|:---|:---|
| **WPeGPT.py** | The primary IDA Pro plugin entry point. | Implements `PLUGIN_ENTRY` and the `myplugin_WPeChatGPT` class [WPeGPT.py:1264-1311](). |
| **WPeServer** | An embedded TCP server running within the IDA process. | Listens on `127.0.0.1` at a random port to receive JSON-RPC commands [WPeGPT.py:530-618](). |
| **wpe_ai_controller.py** | External orchestration script for headless analysis. | Manages the three-phase analysis pipeline and concurrent AI queries [WPeGPT_Config/wpe_ai_controller.py:1-7](). |
| **WPeCommandHandler** | Command dispatcher within the IDA plugin. | Maps incoming TCP JSON strings to internal Python functions like `cmd_get_info` [WPeGPT.py:47-59](). |
| **AIEngine** | Wrapper for LLM communication. | Handles API requests to OpenAI, DeepSeek, or other compatible providers [WPeGPT_Config/wpe_ai_controller.py:284-332](). |

### System Entity Mapping: Plugin to Controller
The following diagram illustrates how "Natural Language Space" analysis concepts map to specific "Code Entity Space" classes and functions.

**Diagram: Analysis Flow Entity Mapping**
```mermaid
graph TD
    subgraph "IDA Pro Process Space"
        A["WPeGPT.py"] -- "spawns" --> B["WPeServer"]
        B -- "dispatches to" --> C["WPeCommandHandler"]
        C -- "executes" --> D["cmd_get_function_detail"]
        C -- "executes" --> E["cmd_set_comment"]
    end

    subgraph "External Controller Space"
        F["wpe_ai_controller.py"] -- "instantiates" --> G["IDAConnection"]
        G -- "JSON-RPC over TCP" --> B
        F -- "instantiates" --> H["AIEngine"]
        H -- "HTTPS API" --> I["LLM Provider (OpenAI/DeepSeek)"]
    end

    subgraph "Data Persistence"
        D -- "calls" --> J["ida_hexrays.decompile"]
        E -- "calls" --> K["idc.set_func_cmt"]
    end
```
**Sources:** [WPeGPT.py:530-550](), [WPeGPT.py:94-108](), [WPeGPT.py:383-399](), [WPeGPT_Config/wpe_ai_controller.py:218-282]()

---

## 2. Domain Concepts & Logic

### Analysis Modes
WPeGPT operates in three primary modes defined in `config.py` [WPeGPT_Config/config.py:26-30]():
*   **Light Mode**: Performs Global Scan (Phase 1) and analyzes critical path functions up to `MAX_CRITICAL_LIGHT` [WPeGPT_Config/config.py:35]().
*   **Full Mode**: Performs Global Scan, Critical Path analysis, and a broader scan of remaining functions up to `MAX_FULL_SCAN` [WPeGPT_Config/config.py:42]().
*   **Vuln Mode**: Focuses specifically on identifying security vulnerabilities in critical path functions [WPeGPT_Config/config.py:29]().

### Function Scoring Heuristics
Used in Phase 2 to prioritize functions for AI analysis. The scoring logic is implemented in `_rank_functions` [WPeGPT_Config/wpe_ai_controller.py:644-718]().
*   **Suspicious Keywords (`_SUSPICIOUS_KW`)**: A list of 80+ strings (e.g., "socket", "crypt", "shell") that increase a function's score [WPeGPT_Config/wpe_ai_controller.py:603-625]().
*   **Fan-in/Fan-out**: Functions with high reachability in the call tree are weighted more heavily.
*   **Stdlib Filtering**: Functions identified as compiler-generated or standard library (e.g., `__tmainCRTStartup`) are skipped [WPeGPT_Config/wpe_ai_controller.py:664-675]().

### String Classification Categories
Phase 1 categorizes binary strings into 10 behavioral buckets to determine binary intent [WPeGPT_Config/wpe_ai_controller.py:525-560]():
1.  **Networking**: C2, URLs, User-Agents.
2.  **Keylogging**: Keyboard hooks, raw input.
3.  **Crypto**: Hashing, AES/RSA constants.
4.  **Injection**: Process hollowing, thread injection.
5.  **Persistence**: Registry keys, startup folders.
6.  **Antianalysis**: Debugger detection, VM checks.
7.  **Dropper**: Resource loading, downloading.
8.  **Code Execution**: Shellcode, process creation.
9.  **Memory/File Ops**: Low-level API usage.
10. **Installer Framework**: NSIS, InnoSetup indicators.

---

## 3. Data Flow & Communication

### TCP Command Interface (JSON-RPC)
The `IDAConnection` class in the controller communicates with `WPeServer` using a newline-delimited JSON protocol [WPeGPT_Config/wpe_ai_controller.py:218-230]().

**Diagram: Command Dispatch Data Flow**
```mermaid
sequenceDiagram
    participant C as wpe_ai_controller.py
    participant S as WPeServer (_wpe_handle_client)
    participant H as WPeCommandHandler (dispatch)
    participant I as IDA API (idc/idaapi)

    C->>S: {"command": "get_info", "params": {}}
    S->>H: dispatch("get_info", {})
    H->>I: idc.get_inf_attr(INF_START_EA)
    I-->>H: 0x401000
    H-->>S: {"status": "ok", "data": {...}}
    S-->>C: {"status": "ok", "data": {...}}\n
```
**Sources:** [WPeGPT.py:580-610](), [WPeGPT.py:51-59](), [WPeGPT_Config/wpe_ai_controller.py:232-250]()

### Port Discovery Mechanism
Because multiple IDA instances can run simultaneously, WPeGPT uses "Port Files" for discovery [WPeGPT.py:552-578]().
*   **Port File**: A temporary file named `.wpe_server_port_[PID]` stored in the system temp directory.
*   **Content**: Contains a JSON object with `host`, `port`, `pid`, and `plugin_dir` [WPeGPT.py:568-573]().
*   **Discovery**: The controller scans for these files and attempts to connect to the most recently modified one [WPeGPT_Config/wpe_ai_controller.py:49-63]().

---

## 4. Configuration Keys Reference

Defined in `WPeGPT_Config/config.py`.

| Key | Type | Description |
|:---|:---|:---|
| `MODEL` | String | The LLM model identifier (e.g., `gpt-4-turbo`, `deepseek-chat`) [WPeGPT_Config/config.py:7](). |
| `API_BASE_URL` | String | The endpoint for the AI provider [WPeGPT_Config/config.py:13](). |
| `ZH_CN` | Boolean | If `True`, prompts and reports are generated in Chinese [WPeGPT_Config/config.py:17](). |
| `FORWARD_PROXY` | String | HTTP proxy for outbound AI requests [WPeGPT_Config/config.py:21](). |
| `MAX_WORKERS` | Integer | Max concurrent AI queries in the external controller [WPeGPT_Config/config.py:24](). |
| `MAX_CRITICAL_*` | Integer | Thresholds for deep analysis in different modes [WPeGPT_Config/config.py:35-37](). |

**Sources:** [WPeGPT_Config/config.py:1-42]()