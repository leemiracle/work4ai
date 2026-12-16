<!-- source: DeepWiki mcp.deepwiki.com · repo WPeace-HcH/WPeGPT · page 6 Glossary · fetched 2026-11-16 -->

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