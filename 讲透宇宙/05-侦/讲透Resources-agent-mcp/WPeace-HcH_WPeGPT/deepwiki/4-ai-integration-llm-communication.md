<!-- source: DeepWiki mcp.deepwiki.com · repo WPeace-HcH/WPeGPT · page 4 AI Integration & LLM Communication · fetched 2026-11-16 -->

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

