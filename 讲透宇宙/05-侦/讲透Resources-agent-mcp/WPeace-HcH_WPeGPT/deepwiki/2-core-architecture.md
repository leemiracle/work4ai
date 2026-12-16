<!-- source: DeepWiki mcp.deepwiki.com · repo WPeace-HcH/WPeGPT · page 2 Core Architecture · fetched 2026-11-16 -->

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

