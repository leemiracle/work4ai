<!-- source: DeepWiki mcp.deepwiki.com · repo llnl/OGhidra · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ai_ghidra_capabilities.txt](ai_ghidra_capabilities.txt)
- [images/design.png](images/design.png)
- [images/function-summaries.png](images/function-summaries.png)
- [images/renaming-ui.png](images/renaming-ui.png)
- [tool_capabilities.md](tool_capabilities.md)

</details>



This page introduces OGhidra at a high level: what it is, the problem it solves, the three-system topology it operates within, and a summary of its key capabilities. For setup instructions, see [Getting Started](#1.1). For a detailed breakdown of architecture and data flow, see [Architecture Overview](#1.2).

---

## What Is OGhidra?

OGhidra is a Python application that bridges Large Language Models (LLMs) with the [Ghidra](https://ghidra-sre.org) reverse engineering platform. It enables a user to interact with an open binary in Ghidra using natural language queries, and to automate reverse engineering workflows such as bulk function renaming, malware pattern detection, and semantic binary search.

The core value proposition is that a user does not need to manually navigate Ghidra's complex UI for every task — they describe what they want in plain language, and OGhidra plans and executes the appropriate Ghidra API calls via an agentic loop, then synthesizes the results into a coherent answer.

OGhidra primarily targets local models via [Ollama](https://ollama.com) to maintain data privacy, but it also supports external providers like Google Gemini.

Sources: [README.md:1-27](), [src/bridge.py:66-99]()

---

## The Three-System Topology

OGhidra coordinates three distinct systems. Understanding which system owns which responsibility is essential for troubleshooting and extension.

**Three-System Topology**

```mermaid
graph TD
    User["User"]

    subgraph OGhidraPython ["OGhidra Python Application"]
        main["main.py\n(entrypoint)"]
        UI["OGhidraUI\n(src/ui.py)"]
        Bridge["Bridge\n(src/bridge.py)"]
        OC["OllamaClient\n(src/ollama_client.py)"]
        EC["ExternalClient\n(src/external_client.py)"]
        GC["GhidraMCPClient\n(src/ghidra_client.py)"]
        Config["BridgeConfig\n(src/config.py)"]
        Memory["SessionMemory\n(src/models/memory.py)"]
    end

    subgraph OllamaRuntime ["Ollama Runtime"]
        LLM["LLM Model\n(e.g. gemma3:27b)"]
        EmbedModel["Embedding Model\n(e.g. nomic-embed-text)"]
    end

    subgraph GhidraEnv ["Ghidra"]
        Plugin["OGhidraMCP Plugin\n(Java, HTTP server)"]
        GhidraCore["Ghidra Program Model\n(FunctionManager, Memory, SymbolTable)"]
    end

    ExternalLLM["Google Gemini API"]

    User --> main
    main --> UI
    main --> Bridge
    UI --> Bridge
    Bridge --> OC
    Bridge --> EC
    Bridge --> GC
    Bridge --> Memory
    Config --> Bridge
    Config --> UI
    OC --> LLM
    OC --> EmbedModel
    EC -.->|"LLM_PROVIDER=external"| ExternalLLM
    GC -->|"HTTP REST\nlocalhost:8080 / 8192-8202"| Plugin
    Plugin --> GhidraCore
```

Sources: [src/bridge.py:84-103](), [src/ghidra_client.py:20-65](), [src/config.py:25-32]()

| System | Technology | Default Address | Responsibility |
|--------|------------|-----------------|----------------|
| OGhidra Python App | Python 3.12+ | — | Agentic loop, UI, prompt construction, state management |
| Ollama | Local LLM runtime | `http://localhost:11434` | LLM inference, vector embeddings |
| Ghidra + OGhidraMCP | Java plugin + HTTP server | `http://localhost:8080` | Binary analysis, decompilation, symbol management |

---

## Python Module Responsibilities

The Python application is structured as a set of cooperating modules. All core logic lives under `src/`.

**Python Module Dependency Map**

```mermaid
graph TD
    main["main.py"]
    UI["src/ui.py\nOGhidraUI"]
    Bridge["src/bridge.py\nBridge"]
    OC["src/ollama_client.py\nOllamaClient"]
    EC["src/external_client.py\nExternalClient"]
    GC["src/ghidra_client.py\nGhidraMCPClient"]
    Config["src/config.py\nBridgeConfig / OllamaConfig / GhidraMCPConfig"]
    Memory["src/models/memory.py\nSessionMemory / ToolExecution / AnalysisState"]
    CAG["src/cag/manager.py\nCAGManager"]
    CmdParser["src/command_parser.py\nCommandParser"]
    CtxMgr["src/context_manager.py\nContextManager"]
    ExecGate["src/execution_gate.py\nExecutionGatekeeper"]
    LeadTracker["src/lead_tracker.py\nLeadTracker"]
    Compactor["src/session_compactor.py\nSessionCompactor"]
    CapsTxt["ai_ghidra_capabilities.txt\n(tool list injected into prompts)"]

    main --> UI
    main --> Bridge
    UI --> Bridge
    UI --> Config
    Bridge --> OC
    Bridge --> EC
    Bridge --> GC
    Bridge --> Memory
    Bridge --> CAG
    Bridge --> CmdParser
    Bridge --> CtxMgr
    Bridge --> ExecGate
    Bridge --> LeadTracker
    Bridge --> Compactor
    Config --> Bridge
    Config --> OC
    Config --> GC
    CapsTxt --> Bridge
```

Sources: [src/bridge.py:1-46](), [src/ui.py:1-25](), [src/ollama_client.py:1-19](), [src/ghidra_client.py:1-18](), [src/config.py:1-10](), [src/models/memory.py:1-18]()

| Module | Key Class(es) | Role |
|--------|--------------|------|
| `src/bridge.py` | `Bridge` | Drives the agentic loop; dispatches tool calls; manages session state |
| `src/ui.py` | `OGhidraUI` | Tkinter GUI; displays chain-of-thought and Smart Tool Buttons |
| `src/ollama_client.py` | `OllamaClient` | Client for Ollama `/api/generate` and `/api/embed`; handles retry logic |
| `src/ghidra_client.py` | `GhidraMCPClient` | Wraps OGhidraMCP HTTP endpoints; handles multi-instance switching |
| `src/config.py` | `BridgeConfig` | Pydantic settings models; reads from `.env` |
| `src/cag/manager.py` | `CAGManager` | Cache-Augmented Generation; manages knowledge and session caches |
| `src/lead_tracker.py` | `LeadTracker` | Prioritized investigation lead queue for malware analysis |
| `src/session_compactor.py` | `SessionCompactor` | Prunes and compacts conversation history when context limits are reached |

For deep coverage of each module, see [Python Application](#2).

---

## The Agentic Loop

When a user submits a query, `Bridge.process_query()` initiates a multi-phase agentic loop. This process prevents hallucinations by ensuring the LLM validates its assumptions against actual Ghidra data.

**Multi-Phase Query Pipeline**

```mermaid
sequenceDiagram
    participant User
    participant BridgeClass as "Bridge\n(src/bridge.py)"
    participant OllamaClientClass as "OllamaClient\n(src/ollama_client.py)"
    participant GhidraClientClass as "GhidraMCPClient\n(src/ghidra_client.py)"
    participant OGhidraMCPPlugin as "OGhidraMCP Plugin\n(Java HTTP Server)"

    User->>BridgeClass: "process_query(user_query)"
    Note over BridgeClass,OllamaClientClass: Phase 1 - Planning
    BridgeClass->>OllamaClientClass: "generate_with_phase(prompt, phase='planning')"
    OllamaClientClass-->>BridgeClass: "Structured tool call plan"
    Note over BridgeClass,GhidraClientClass: Phase 2 - Execution
    loop "For each planned tool call"
        BridgeClass->>BridgeClass: "execute_command(tool_name, params)"
        BridgeClass->>GhidraClientClass: "e.g. decompile_function(name=...)"
        GhidraClientClass->>OGhidraMCPPlugin: "HTTP GET/POST /decompile"
        OGhidraMCPPlugin-->>GhidraClientClass: "Decompiled code"
        GhidraClientClass-->>BridgeClass: "Tool result"
        BridgeClass->>BridgeClass: "Store in SessionMemory / CAGManager"
    end
    Note over BridgeClass,OllamaClientClass: Phase 3 - Analysis / Review
    BridgeClass->>OllamaClientClass: "generate_with_phase(results, phase='analysis')"
    OllamaClientClass-->>BridgeClass: "Synthesized response"
    BridgeClass-->>User: "Final response + CoT trace"
```

Sources: [src/bridge.py:439-512](), [src/ollama_client.py:407-431](), [src/ghidra_client.py:220-238](), [README.md:31-45]()

For a detailed explanation of each phase, see [Multi-Phase Processing Pipeline](#3.1).

---

## Key Capabilities Summary

| Capability | Config Flag(s) | Relevant Module |
|------------|---------------|-----------------|
| Natural language analysis | — | `Bridge` (src/bridge.py) |
| Malware pattern detection | — | `LeadTracker` (src/lead_tracker.py) |
| Cache-Augmented Generation (CAG) | `CAG_ENABLED` | `CAGManager` (src/cag/manager.py) |
| Session memory + RAG | `SESSION_HISTORY_ENABLED` | `SessionMemory`, `OllamaClient.embed()` |
| Multi-instance Ghidra support | — | `GhidraMCPClient.instances_use()` |
| Cloud LLM (Gemini/External) | `LLM_PROVIDER=external` | `ExternalClient` |
| Execution gates (safety pauses) | `EXECUTION_GATE_ENABLED` | `ExecutionGatekeeper` |
| Raw memory inspection | — | `GhidraMCPClient.read_bytes()` |

Sources: [src/config.py:44-214](), [ai_ghidra_capabilities.txt:1-45](), [README.md:19-27]()

---

## OGhidraMCP Plugin

The OGhidraMCP plugin is a Java extension that exposes Ghidra's program model via an HTTP REST API. It serves as the "Code Entity Space" provider for the Python application.

The plugin listens on port **8080** by default, but supports dynamic port allocation (**8192–8202**) to allow multiple Ghidra instances to be controlled simultaneously.

**OGhidraMCP HTTP API Categories**

```mermaid
graph LR
    GhidraMCPClientNode["GhidraMCPClient\n(src/ghidra_client.py)"]
    GhidraMCPClientNode --> HttpServer["OGhidraMCP\nHttpServer\n(Java, port 8080 or 8192+)"]
    HttpServer --> Discovery["/plugin-version\n/program"]
    HttpServer --> Listing["/methods /classes\n/strings /data\n/list_functions"]
    HttpServer --> Decompile["/decompile\n/decompile_function\n/disassemble_function"]
    HttpServer --> Navigation["/get_current_address\n/get_current_function"]
    HttpServer --> Xrefs["/xrefs_to /xrefs_from"]
    HttpServer --> Write["/renameFunction\n/renameData\n/renameVariable"]
    HttpServer --> Types["/set_function_prototype\n/set_local_variable_type"]
    HttpServer --> RawBytes["/read_bytes"]
    HttpServer --> GhidraModel["Ghidra Program Model\n(FunctionManager, SymbolTable\nMemory, Listing)"]
```

Sources: [src/ghidra_client.py:192-659](), [ai_ghidra_capabilities.txt:1-45](), [tool_capabilities.md:7-46]()

For the full HTTP API reference, see [HTTP API Reference](#4.2).

---

## Entry Points

OGhidra provides two primary ways to interact with the system via `main.py`:

- **GUI Mode**: `python main.py --ui` launches the Tkinter interface.
- **Interactive CLI**: `python main.py --interactive` provides a terminal-based chat interface.

Both entry points initialize the `Bridge` which coordinates the LLM and Ghidra clients based on the configuration defined in the `.env` file.

Sources: [README.md:163-174](), [src/bridge.py:66-225]()

For installation and setup details, see [Getting Started](#1.1).

---

