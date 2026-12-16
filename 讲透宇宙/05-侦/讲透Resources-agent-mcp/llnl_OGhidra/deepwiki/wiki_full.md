# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page covers the complete installation and initial configuration of OGhidra, from prerequisites through first launch. It ends once the system is verified healthy and ready to use. For details on what OGhidra does and how its components interrelate, see the [Architecture Overview (1.2)](). For full configuration reference beyond the defaults shown here, see the [Configuration Reference (2.5)]().

---

## Prerequisites Overview

OGhidra depends on three external systems that must all be running before the Python application can function.

**Dependency Map: Processes and Ports**

```mermaid
graph TD
    PY["main.py\n(Python 3.12+)"]
    OC["OllamaClient\nsrc/ollama_client.py"]
    GC["GhidraMCPClient\nsrc/ghidra_client.py"]

    OLL["ollama serve\nprocess"]
    GHI["Ghidra CodeBrowser\nprocess"]
    PLG["OGhidraMCPPlugin\n(GhidraMCPPlugin.java)"]

    PY --> OC
    PY --> GC
    OC -->|"HTTP :11434"| OLL
    GC -->|"HTTP :8080\nor :8192-8202"| PLG
    PLG --> GHI
```

Sources: [README.md:17-45](), [README.md:163-174]()

---

**Minimum requirements at a glance:**

| Component | Minimum | Recommended | Notes |
|-----------|---------|-------------|-------|
| Python | 3.12 | 3.12+ | [README.md:53-53]() |
| Ghidra | 11.0.3 | 12.0.3 | [README.md:54-56]() |
| Ollama | any | latest | [README.md:58-58]() |
| RAM | 8 GB | 32 GB+ | Depends on model size |
| Storage | 50 GB+ | 50 GB+ | Models + analysis data |
| OS | — | Win/Linux/Mac | [README.md:91-110]() |

Sources: [README.md:51-59](), [pyproject.toml:6-6]()

---

## Step 1: Install Ghidra

1. Download Ghidra 12.0.3 (Recommended) from the official GitHub releases page. [README.md:54-54]()
2. Extract the archive to your desired directory.
3. Verify Java 17+ (Required for Ghidra) or Java 21 (Required for Ghidra 12.0.3) is installed: `java -version`. [README.md:57-57](), [README.md:88-88]()
4. Launch Ghidra:
   - Windows: `ghidraRun.bat`
   - Linux/macOS: `./ghidraRun`
5. Create or open a project and import a binary. The OGhidraMCP plugin HTTP server only starts when a binary is open in the CodeBrowser tool. [README.md:146-146]()

Sources: [README.md:54-57](), [README.md:85-89]()

---

## Step 2: Install the OGhidraMCP Plugin

OGhidraMCP is the Ghidra extension that exposes an HTTP API, which `GhidraMCPClient` (`src/ghidra_client.py`) talks to. 

### Building the GhidraMCP Extension
As a developer, you must build the extension from source using Gradle. [README.md:81-83]()

1. **Set Installation Directory**:
   - Windows: `set GHIDRA_INSTALL_DIR=C:\path\to\ghidra` [README.md:95-95]()
   - Linux/Mac: `export GHIDRA_INSTALL_DIR=/path/to/ghidra` [README.md:105-105]()
2. **Run Build Script**:
   - Windows: `build_ghidra_plugin.bat` [README.md:98-98]()
   - Linux/Mac: `./build_ghidra_plugin.sh` [README.md:109-109]()
3. **Manual Build Alternative**:
   - Navigate to `OGhidraMCP/` and run `gradle buildExtension`. [README.md:121-122]()
4. **Locate Zip**: The extension is created in `OGhidraMCP/dist/` (e.g., `ghidra_12.0_PUBLIC_YYYYMMDD_OGhidraMCP.zip`). [README.md:126-127]()

### Installing in Ghidra
1. In Ghidra, go to **File** -> **Install Extensions**. [README.md:134-134]()
2. Click **Add Extension** (green plus icon) and select the zip file from the `dist/` directory. [README.md:135-137]()
3. Restart Ghidra. [README.md:138-138]()
4. **Enable the plugin**:
   - Open a Ghidra project and a binary in CodeBrowser. [README.md:141-146]()
   - **File** → **Configure** → **Enable Developer**. [README.md:142-142]()
   - Check the box to enable. The server starts on `http://localhost:8080/methods`. [README.md:143-144]()

Sources: [README.md:81-149]()

---

## Step 3: Install Ollama and Pull Models

`OllamaClient` (`src/ollama_client.py`) expects Ollama to be running and serving on `http://localhost:11434` by default. [README.md:186-186]()

**Install and start Ollama:**
Download from [ollama.com](https://ollama.com/) and ensure the process is running. [README.md:58-58]()

**Pull required models:**

| Model | Purpose | Approx. RAM |
|-------|---------|-------------|
| `gemma3:27b` | Recommended balanced model | ~20 GB |
| `nomic-embed-text` | Embedding model for RAG/Memory | < 1 GB |
| `gpt-oss:120b` | High-quality reasoning | ~80 GB |

```bash
ollama pull gemma3:27b
ollama pull nomic-embed-text
```

Sources: [README.md:152-161]()

---

## Step 4: Set Up the OGhidra Python Application

**Clone and Install:**
```bash
git clone https://github.com/LLNL/OGhidra.git
cd OGhidra

# Recommended: Using UV
uv sync                          

# Alternative: Using pip
pip install -r requirements.txt  
```

Sources: [README.md:63-69]()

---

## Step 5: Configure the `.env` File

Copy the template and edit it to match your environment: [README.md:72-73]()

```bash
cp .env.example .env
```

**Common `.env` Configurations:**

| Variable | Description | Default/Recommended |
|----------|-------------|---------------------|
| `LLM_PROVIDER` | 'ollama', 'external', or 'custom_api' | `ollama` |
| `OLLAMA_MODEL` | The reasoning model name | `gemma3:27b` |
| `OLLAMA_EMBEDDING_MODEL` | Model for vector storage | `nomic-embed-text` |
| `GHIDRA_BASE_URL` | URL for the GhidraMCP plugin | `http://localhost:8080/` |
| `CONTEXT_BUDGET` | Max tokens for LLM context | `100000` |

Sources: [.env.example:9-130](), [README.md:182-219]()

---

## Step 6: Launch OGhidra

`main.py` is the primary entrypoint. [README.md:167-170]()

**Launch flow: flags → interfaces → core components**

```mermaid
flowchart TD
    CLI["python main.py / uv run main.py"]

    CLI -->|"--ui"| UI["OGhidraUI\nsrc/ui.py\n(Tkinter GUI)"]
    CLI -->|"--interactive"| ICLI["Interactive CLI\nmain.py interactive loop"]

    UI --> BR["Bridge\nsrc/bridge.py"]
    ICLI --> BR

    BR --> OC2["OllamaClient\nsrc/ollama_client.py"]
    BR --> GC2["GhidraMCPClient\nsrc/ghidra_client.py"]

    OC2 -->|":11434"| OLLAMA["ollama serve"]
    GC2 -->|":8080"| PLUGIN["GhidraMCPPlugin\nHTTP server"]
```

**GUI mode (Recommended):**
```bash
uv run main.py --ui
```

**Interactive CLI mode:**
```bash
uv run main.py --interactive
```

Sources: [README.md:163-174]()

---

## Step 7: Verify Connectivity with Health Check

Once the application is running, confirm all three systems are reachable. 

**In the CLI**, type:
```bash
health
```

**Expected output:**
```text
✓ Ollama server: Connected
✓ GhidraMCP server: Connected
✓ Models available: gemma3:27b, nomic-embed-text
```

If a check fails, refer to the troubleshooting table below.

Sources: [README.md:172-174]()

---

## Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| `Cannot connect to Ollama` | Ollama process not running | Run `ollama serve` |
| `GhidraMCP connection failed` | CodeBrowser not open | Open a binary in Ghidra CodeBrowser |
| `Plugin not found` | Extension not enabled | File -> Configure -> Enable Developer |
| `Port 8080 in use` | Conflict with other service | Plugin will auto-switch to 8192+; update `.env` |
| `ModuleNotFoundError` | Missing dependencies | Run `uv sync` or `pip install -r requirements.txt` |

Sources: [README.md:141-148](), [README.md:78-110]()

---

## What's Next

Once the health check passes, OGhidra is ready for use. From here:

- **[Architecture Overview (1.2)]()** — Understand the agentic loop phases.
- **[User Interface (2.4)]()** — Learn how to use the GUI Smart Tool Buttons.
- **[Configuration Reference (2.5)]()** — Tune performance and context budgets.

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/design.png](images/design.png)
- [images/function-summaries.png](images/function-summaries.png)
- [images/renaming-ui.png](images/renaming-ui.png)
- [src/bridge.py](src/bridge.py)
- [src/config.py](src/config.py)

</details>



This page describes the structural layout of OGhidra: the three cooperating systems, how the Python application modules relate to each other, how data flows through the multi-phase agentic loop, and the role of each major class. For installation and setup, see [Getting Started](#1.1). For deep-dives into individual subsystems, see [Python Application](#2), [AI Features](#3), and [OGhidraMCP Plugin](#4).

---

## Three-System Topology

OGhidra is composed of three distinct systems that communicate over network protocols:

| System | Technology | Default Address |
|--------|------------|----------------|
| OGhidra Python Application | Python 3.12+ | local process |
| Ollama (or Cloud Provider) | Local LLM runtime / Cloud API | `http://localhost:11434` |
| Ghidra + OGhidraMCP | Java plugin, embedded HTTP server | `http://localhost:8080` (or `8192–8202`) |

The Python application never accesses Ghidra's Java API directly. All Ghidra interactions are mediated by the `GhidraMCPPlugin` HTTP server, which `GhidraMCPClient` queries over plain HTTP REST.

**Diagram: Top-level system topology — system names mapped to class names and file paths**

```mermaid
graph TD
    User["User"]

    subgraph PythonApp["OGhidra Python Application"]
        UI["OGhidraUI\nsrc/ui.py"]
        Bridge["Bridge\nsrc/bridge.py"]
        OC["OllamaClient\nsrc/ollama_client.py"]
        EC["ExternalClient\nsrc/external_client.py"]
        GC["GhidraMCPClient\nsrc/ghidra_client.py"]
        BC["BridgeConfig\nsrc/config.py"]
        SM["SessionMemory\nsrc/models/memory.py"]
        CAGTxt["ai_ghidra_capabilities.txt"]
    end

    subgraph OllamaProcess["Ollama Runtime"]
        OllamaGen["POST /api/generate\nlocalhost:11434"]
        OllamaEmbed["POST /api/embed\nlocalhost:11434"]
    end

    GeminiAPI["Google Gemini API\nvia ExternalClient"]

    subgraph GhidraProcess["Ghidra Process"]
        Plugin["GhidraMCPPlugin\nGhidraMCPPlugin.java\nport 8080 or 8192-8202"]
        GhidraCore["Ghidra Program Model\nFunctionManager / SymbolTable / Memory"]
    end

    User --> UI
    UI --> Bridge
    BC --> Bridge
    BC --> UI
    Bridge --> OC
    Bridge --> EC
    Bridge --> GC
    Bridge --> SM
    CAGTxt -->|"_load_capabilities_text()"| Bridge

    OC --> OllamaGen
    OC --> OllamaEmbed
    EC -->|"HTTPS"| GeminiAPI
    GC -->|"HTTP REST"| Plugin
    Plugin --> GhidraCore
```

Sources: [src/bridge.py:74-106](), [src/ghidra_client.py:20-65](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:81-134]()

---

## Python Application Modules

`main.py` is the entrypoint. It parses the `--ui` or `--interactive` flag and instantiates `BridgeConfig` from the `.env` file. `Bridge` is constructed with the resolved config and owns all sub-clients and session state for the lifetime of the process.

### Module Inventory

| File | Primary Classes | Role |
|------|----------------|------|
| `main.py` | — | Entrypoint; selects GUI or CLI mode |
| `src/bridge.py` | `Bridge` | Central orchestrator; drives the agentic loop; owns all sub-clients [src/bridge.py:64-116]() |
| `src/ollama_client.py` | `OllamaClient` | HTTP client for Ollama `/api/generate` and `/api/embed`; retry logic via `tenacity` [src/ollama_client.py:40-100]() |
| `src/external_client.py` | `ExternalClient` | HTTP client for Google Gemini and other external LLM providers |
| `src/ghidra_client.py` | `GhidraMCPClient` | HTTP client wrapping all OGhidraMCP REST endpoints; multi-instance switching [src/ghidra_client.py:20-65]() |
| `src/config.py` | `BridgeConfig`, `OllamaConfig`, `GhidraMCPConfig` | Pydantic `BaseSettings`; reads from `.env` [src/config.py:28-153]() |
| `src/ui.py` | `OGhidraUI` | Tkinter + ttkbootstrap GUI |
| `src/models/memory.py` | `SessionMemory`, `ToolExecution`, `AnalysisState` | Pydantic session state models [src/models/memory.py:455-535]() |
| `src/cag/manager.py` | `CAGManager` | Injects knowledge cache and session cache into LLM prompts |
| `src/context_manager.py` | `ContextManager` | Token budget management; result summarization; tiered context windows [src/context_manager.py:22-140]() |
| `src/execution_gate.py` | `ExecutionGatekeeper` | Pauses execution loop on critical findings, doom-loops, or high-risk tools [src/execution_gate.py:20-110]() |
| `src/session_compactor.py` | `SessionCompactor` | LLM-driven context pruning between agentic cycles |
| `src/lead_tracker.py` | `LeadTracker` | Prioritized queue of investigation leads for the next planning cycle |
| `src/coverage_tracker.py` | `CoverageTracker` | Tracks which functions and addresses have been analyzed |
| `src/command_parser.py` | `CommandParser` | Parses `EXECUTE: tool_name(param="value")` lines from LLM responses |

### Module Dependency Diagram

**Diagram: Python module dependencies — class names and file paths as identifiers**

```mermaid
graph TD
    main["main.py\nentrypoint"] -->|"--ui flag"| OGhidraUI["OGhidraUI\nsrc/ui.py"]
    main -->|"--interactive flag"| Bridge["Bridge\nsrc/bridge.py"]
    OGhidraUI --> Bridge

    BridgeConfig["BridgeConfig\nsrc/config.py"] --> Bridge
    BridgeConfig --> OGhidraUI

    Bridge --> OllamaClient["OllamaClient\nsrc/ollama_client.py"]
    Bridge --> ExternalClient["ExternalClient\nsrc/external_client.py"]
    Bridge --> GhidraMCPClient["GhidraMCPClient\nsrc/ghidra_client.py"]
    Bridge --> SessionMemory["SessionMemory\nsrc/models/memory.py"]
    Bridge --> CAGManager["CAGManager\nsrc/cag/manager.py"]
    Bridge --> ContextManager["ContextManager\nsrc/context_manager.py"]
    Bridge --> ExecutionGatekeeper["ExecutionGatekeeper\nsrc/execution_gate.py"]
    Bridge --> SessionCompactor["SessionCompactor\nsrc/session_compactor.py"]
    Bridge --> LeadTracker["LeadTracker\nsrc/lead_tracker.py"]
    Bridge --> CoverageTracker["CoverageTracker\nsrc/coverage_tracker.py"]
    Bridge --> CommandParser["CommandParser\nsrc/command_parser.py"]

    CAGTxt["ai_ghidra_capabilities.txt"] -->|"_load_capabilities_text()"| Bridge

    OllamaClient -->|"or"| ExternalClient
    note1["Bridge uses self.ollama\nas the internal LLM client name\nregardless of provider"]
```

> **Note:** `Bridge` always refers to the active LLM client as `self.ollama` internally, regardless of whether `OllamaClient` or `ExternalClient` is selected. See [src/bridge.py:102-108]().

Sources: [src/bridge.py:64-180](), [src/config.py:28-153]()

---

## Multi-Phase Agentic Loop

Every user query is processed through a three-phase cycle. The outer agentic loop repeats the full Planning → Execution → Review cycle up to `max_agentic_cycles` times (default `3`, set via `MAX_AGENTIC_CYCLES`). The inner execution loop runs up to `max_execution_steps` tool calls per cycle (default `10`, set via `MAX_EXECUTION_STEPS`).

### Phase Summary

| Phase | LLM role | Key method |
|-------|----------|------------|
| **Planning** | Receives user goal; outputs a multi-step plan as `EXECUTE: tool_name(...)` lines | `OllamaClient.generate_with_phase(phase="planning")` |
| **Execution** | `Bridge.execute_command()` dispatches each tool call to `GhidraMCPClient`; results accumulate in `ExecutionPhaseResults` | `Bridge.execute_command()` |
| **Review** | Receives all `ExecutionPhaseResults`; synthesizes a coherent final response | `OllamaClient.generate_with_phase(phase="review")` |

### Data Flow Sequence

**Diagram: Multi-phase agentic query pipeline with actual method names**

```mermaid
sequenceDiagram
    participant User
    participant UI as "OGhidraUI"
    participant Bridge as "Bridge"
    participant OC as "OllamaClient"
    participant GC as "GhidraMCPClient"
    participant SM as "SessionMemory"

    User->>UI: natural language query
    UI->>Bridge: process_query(user_query)

    Note over Bridge,OC: Phase 1 - Planning
    Bridge->>OC: generate_with_phase(prompt, phase="planning")
    OC-->>Bridge: plan text with EXECUTE: lines
    Bridge->>Bridge: CommandParser.parse(plan)

    Note over Bridge,GC: Phase 2 - Execution (inner loop, up to MAX_EXECUTION_STEPS)
    loop "for each planned tool call"
        Bridge->>Bridge: execute_command(tool_name, params)
        Bridge->>GC: e.g. decompile_function_by_address(address)
        GC-->>Bridge: tool result text
        Bridge->>SM: add_tool_execution(tool_name, params, result)
        Bridge->>Bridge: ExecutionGatekeeper.check(result)
        Bridge->>Bridge: _emit_cot(update_type, content)
    end

    Note over Bridge,OC: Phase 3 - Review
    Bridge->>OC: generate_with_phase(ExecutionPhaseResults, phase="review")
    OC-->>Bridge: synthesized analysis response

    Bridge-->>UI: final response + CoT trace
    UI-->>User: rendered response
```

### Execution Gate

During the execution phase, `ExecutionGatekeeper` inspects every tool result. When a trigger condition fires, it emits an `ExecutionGate` ([src/models/memory.py:431-448]()) with an `ExecutionSignal`. The `Bridge` surfaces this to the user via `_ui_gate_callback` ([src/bridge.py:385-389]()).

| `ExecutionGate.trigger` | Condition |
|------------------------|-----------|
| `artifact` | Sensitive string (IP address, credential) detected in result; `GATE_ON_ARTIFACT=true` [src/config.py:175-177]() |
| `repetition` | Same tool call repeated ≥ `gate_repetition_threshold` times; `GATE_ON_REPETITION=true` [src/config.py:179-181]() |
| `high_risk` | A destructive tool (e.g., `rename_function`) is about to execute; `GATE_ON_HIGH_RISK_TOOL=true` [src/config.py:191-193]() |

`ExecutionSignal` values are: `CONTINUE`, `PAUSE`, `ABORT` ([src/models/memory.py:420-429]()).

Sources: [src/bridge.py:364-413](), [src/models/memory.py:249-325](), [src/ollama_client.py:407-431](), [src/config.py:169-194]()

---

## OGhidraMCP Plugin

`GhidraMCPPlugin` ([OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:81-420]()) runs an embedded Java `HttpServer` inside Ghidra. It starts automatically on Code Browser load via `startServer()`.

### Port Allocation

`findAvailablePort()` ([OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:434-457]()) uses the following strategy:

1. Try `8080` (`DEFAULT_PORT`).
2. If occupied, scan `8192` through `8201` (`DYNAMIC_PORT_START` + `MAX_PORT_ATTEMPTS`).
3. Each active instance registers in `static ConcurrentHashMap<Integer, GhidraMCPPlugin> activeInstances`.

This allows multiple Ghidra windows to run simultaneously, each on a distinct port. The Python `GhidraMCPClient` discovers them via `instances_discover()`, lists them via `instances_list()`, and switches between them via `instances_use()`.

### HTTP Endpoint Categories

| Category | Example Endpoints | Python Client Method |
|----------|-------------------|---------------------|
| Discovery | `/plugin-version`, `/program` | `GhidraMCPClient._detect_api()` |
| Listing / Read | `/methods`, `/classes`, `/segments`, `/imports`, `/exports`, `/strings` | `list_methods()`, `list_imports()`, `list_strings()` |
| Decompile | `/decompile`, `/decompile_function`, `/disassemble_function` | `decompile_function()`, `decompile_function_by_address()` |
| Navigation | `/get_current_address`, `/get_current_function`, `/searchFunctions` | `get_current_address()`, `search_functions_by_name()` |
| Cross-References | `/xrefs_to`, `/xrefs_from`, `/function_xrefs` | `get_xrefs_to()`, `get_xrefs_from()` |
| Write / Rename | `/renameFunction`, `/renameData`, `/rename_function_by_address` | `rename_function()`, `rename_variable()` |
| Comments | `/set_decompiler_comment`, `/set_disassembly_comment` | `set_decompiler_comment()` |
| Raw Bytes | `/read_bytes` | `read_bytes()` |

All write operations execute on the Swing event thread via `SwingUtilities.invokeAndWait` to comply with Ghidra's threading model.

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:113-420]()

---

## Session and Memory Models

`Bridge` holds a `SessionMemory` instance (`self.session`) for the lifetime of the session. All session data is typed and serializable via Pydantic models in `src/models/memory.py`.

### Model Hierarchy

**Diagram: Pydantic model hierarchy for session and memory management**

```mermaid
graph TD
    SessionMemory["SessionMemory\nsession_id, messages,\ntool_executions, analysis_state,\nknowledge_base"]

    SessionMemory --> ConversationMessage["ConversationMessage\nrole: MessageRole\ncontent, metadata"]
    SessionMemory --> ToolExecution["ToolExecution\ntool_name, parameters,\nresult, success, reasoning"]
    SessionMemory --> AnalysisState["AnalysisState\nfunctions_decompiled,\nfunctions_renamed,\ncached_results"]
    SessionMemory --> KnowledgeArtifact["KnowledgeArtifact\nkey, value, category\nparsed from ARTIFACT: lines"]

    ExecutionPhaseResults["ExecutionPhaseResults\ngoal, plan, total_steps"] --> ToolExecution
    ExecutionPhaseResults --> ExecutionGate["ExecutionGate\nreason, trigger,\nsignal: ExecutionSignal"]

    StructuredPrompt["StructuredPrompt\nbuilt by build_structured_prompt()"] --> AnalysisState
    StructuredPrompt --> CAGContext["CAGContext\nworkplans,\nrelevant_memories,\nphase_guidance"]
    StructuredPrompt --> ToolExecution
    StructuredPrompt --> ConversationMessage
```

### Key Models

| Model | Lines | Primary Use |
|-------|-------|-------------|
| `SessionMemory` | [src/models/memory.py:455-535]() | Top-level container; stored as `Bridge.session` |
| `ToolExecution` | [src/models/memory.py:66-85]() | Records each tool call name, params, result, and success state |
| `AnalysisState` | [src/models/memory.py:88-119]() | Tracks decompiled, renamed, and annotated items across a session |
| `ExecutionPhaseResults` | [src/models/memory.py:249-325]() | Accumulates all tool results within one agentic cycle for the review phase |
| `StructuredPrompt` | [src/models/memory.py:158-247]() | Assembles prompt sections in a deterministic order |
| `CAGContext` | [src/models/memory.py:122-144]() | Holds workplans and memories injected by `CAGManager` into prompts |
| `ExecutionGate` | [src/models/memory.py:431-448]() | Records why and how the execution loop was paused |

`Bridge._parse_and_save_artifacts()` ([src/bridge.py:391-413]()) scans every LLM response for `ARTIFACT:` lines and stores them as `KnowledgeArtifact` entries in `SessionMemory.knowledge_base`.

Sources: [src/models/memory.py:1-535](), [src/bridge.py:391-413]()

---

## Configuration System

All configuration is handled by nested Pydantic `BaseSettings` models in `src/config.py`. `BridgeConfig` is the root model and aggregates `OllamaConfig`, `GhidraMCPConfig`, and `ExternalConfig`. Values are read from `.env` at startup.

### Configuration Hierarchy

| Class | Key Fields | Environment Variables |
|-------|------------|----------------------|
| `BridgeConfig` | `ollama`, `ghidra`, `external`, `llm_provider` | `LLM_PROVIDER` |
| `OllamaConfig` | `base_url`, `model`, `max_execution_steps`, `max_agentic_cycles`, `context_budget` | `OLLAMA_BASE_URL`, `OLLAMA_MODEL`, `MAX_EXECUTION_STEPS`, `CONTEXT_BUDGET` |
| `GhidraMCPConfig` | `base_url`, `timeout` | `GHIDRA_MCP_URL` |

### LLM Provider Selection

`llm_provider` in `BridgeConfig` selects the active LLM client at `Bridge` initialization ([src/bridge.py:84-99]()):

| `llm_provider` value | Instantiated class | Transport |
|---------------------|-------------------|-----------|
| `"ollama"` (default) | `OllamaClient` | HTTP to Ollama runtime |
| `"external"` or `"google"` | `ExternalClient` | HTTPS to Google Gemini API |

Runtime provider switching is possible without restarting via `Bridge.reload_llm_client()` ([src/bridge.py:227-258]()), which is called by `OGhidraUI`'s `ServerConfigDialog` after the user saves new settings.

Sources: [src/config.py:28-153](), [src/bridge.py:84-99](), [src/bridge.py:227-258]()

---

# Page: Python Application

# Python Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [src/bridge.py](src/bridge.py)
- [src/cag/__init__.py](src/cag/__init__.py)
- [src/config.py](src/config.py)
- [src/session_utils.py](src/session_utils.py)

</details>



This page describes the internal structure of the OGhidra Python application: its source modules, the classes they contain, and how they relate to each other at instantiation and runtime. It covers everything under `main.py` and the `src/` directory.

For the Ghidra-side Java plugin that the Python app communicates with, see [OGhidraMCP Plugin](#4). For AI-specific feature documentation (CAG, RAG, multi-phase pipeline), see [AI Features](#3).

---

## Source Tree

The Python application is rooted in the repository at the top level. All importable modules live under `src/`.

| File / Directory | Primary Class(es) | Role |
|---|---|---|
| `main.py` | — | CLI entrypoint; routes `--ui` / `--interactive` flags [main.py:1-44]() |
| `src/bridge.py` | `Bridge` | Agentic loop driver; coordinates all subsystems [src/bridge.py:64-102]() |
| `src/ui.py` | `OGhidraUI`, `ServerConfigDialog`, `SessionLoadDialog`, `WorkflowDiagram`, `MemoryInfoPanel` | Tkinter GUI |
| `src/ollama_client.py` | `OllamaClient` | HTTP client for Ollama's generate/embed APIs [src/ollama_client.py:144-150]() |
| `src/external_client.py` | `ExternalClient` | HTTP client for Google Gemini and similar cloud LLMs [src/bridge.py:20-20]() |
| `src/ghidra_client.py` | `GhidraMCPClient` | HTTP client wrapping all OGhidraMCP endpoints [src/ghidra_client.py:20-25]() |
| `src/config.py` | `BridgeConfig`, `OllamaConfig`, `GhidraMCPConfig`, `ExternalConfig` | Pydantic settings models loaded from `.env` [src/config.py:28-216]() |
| `src/models/memory.py` | `SessionMemory`, `ToolExecution`, `AnalysisState`, `ExecutionGate`, `StructuredPrompt`, … | Pydantic session state models |
| `src/command_parser.py` | `CommandParser` | Parses `EXECUTE: tool(...)` strings from LLM output [src/bridge.py:23-23]() |
| `src/cag/manager.py` | `CAGManager` | Cache-Augmented Generation manager [src/cag/__init__.py:9-9]() |
| `src/context_manager.py` | `ContextManager` | Tiered result formatting and context budget tracking [src/bridge.py:37-37]() |
| `src/execution_gate.py` | `ExecutionGatekeeper` | Pause-and-review logic for the agentic loop [src/bridge.py:34-34]() |
| `src/user_question.py` | `QuestionHandler` | Allows the LLM to surface mid-loop questions to the user [src/bridge.py:35-35]() |
| `src/session_compactor.py` | `SessionCompactor` | LLM-driven context pruning between agentic cycles [src/bridge.py:36-36]() |
| `src/analysis_dump.py` | `AnalysisDumper` | Captures raw tool output before truncation [src/bridge.py:38-38]() |
| `src/coverage_tracker.py` | `CoverageTracker` | Tracks which binary regions have been analyzed [src/bridge.py:39-39]() |
| `src/lead_tracker.py` | `LeadTracker` | Maintains a prioritized queue of investigation leads [src/bridge.py:40-40]() |
| `src/session_utils.py` | `SessionEmbedder`, `SessionSummarizer` | Utilities for embedding and summarizing session records [src/session_utils.py:19-113]() |

Sources: [src/bridge.py:1-41](), [src/config.py:1-10](), [src/ollama_client.py:1-20](), [src/ghidra_client.py:1-20](), [src/session_utils.py:1-15]()

---

## Module Dependency Diagram

The diagram below shows compile-time import relationships between the primary Python modules, using exact class names as identifiers.

**Figure: Python module imports (class-level)**

```mermaid
graph TD
    mainpy["main.py"]
    UI["OGhidraUI\nsrc/ui.py"]
    Bridge["Bridge\nsrc/bridge.py"]
    OC["OllamaClient\nsrc/ollama_client.py"]
    EC["ExternalClient\nsrc/external_client.py"]
    GC["GhidraMCPClient\nsrc/ghidra_client.py"]
    Config["BridgeConfig / OllamaConfig\nsrc/config.py"]
    Memory["SessionMemory / ToolExecution\nsrc/models/memory.py"]
    CAG["CAGManager\nsrc/cag/manager.py"]
    CM["ContextManager\nsrc/context_manager.py"]
    Gate["ExecutionGatekeeper\nsrc/execution_gate.py"]
    CP["CommandParser\nsrc/command_parser.py"]
    SC["SessionCompactor\nsrc/session_compactor.py"]
    LT["LeadTracker\nsrc/lead_tracker.py"]
    CT["CoverageTracker\nsrc/coverage_tracker.py"]
    mainpy -->|"--ui flag"| UI
    mainpy -->|"--interactive flag"| Bridge
    UI --> Bridge
    UI --> Config
    Bridge --> OC
    Bridge --> EC
    Bridge --> GC
    Bridge --> Memory
    Bridge --> CAG
    Bridge --> CM
    Bridge --> Gate
    Bridge --> CP
    Bridge --> SC
    Bridge --> LT
    Bridge --> CT
    Config --> Bridge
    Config --> UI
    Config --> GC
    OC --> Memory
```

Sources: [main.py:16-18](), [src/bridge.py:18-40](), [src/config.py:11-30]()

---

## Entrypoint: `main.py`

`main.py` parses command-line arguments and launches either:

- **`--ui`** → constructs a `BridgeConfig`, passes it to `OGhidraUI`, and enters the Tkinter main loop.
- **`--interactive`** → constructs a `BridgeConfig`, instantiates `Bridge` directly, and runs a read-eval-print loop for CLI commands [main.py:44-63]().

In both modes, `BridgeConfig` is loaded first from environment variables / `.env` via Pydantic [main.py:13-17](). The `Bridge` instance is always the owner of the LLM and Ghidra clients [src/bridge.py:100-105]().

Sources: [main.py:1-63]()

---

## Bridge (`src/bridge.py`)

`Bridge` is the central coordinator. It is documented in detail at [Bridge and Agentic Loop](#2.1). This section summarizes its structure for orientation purposes.

### Initialization

When `Bridge.__init__` runs, it creates and stores the following objects:

**Figure: Bridge instantiation — objects created at `__init__`**

```mermaid
graph LR
    Bridge["Bridge\n__init__"]
    Bridge --> OC2["self.ollama\nOllamaClient or ExternalClient"]
    Bridge --> GC2["self.ghidra_client\nGhidraMCPClient"]
    Bridge --> Sess["self.session\nSessionMemory"]
    Bridge --> CAG2["self.cag_manager\nCAGManager"]
    Bridge --> CM2["self.context_manager\nContextManager"]
    Bridge --> Gate2["self.execution_gate\nExecutionGatekeeper"]
    Bridge --> QH["self.question_handler\nQuestionHandler"]
    Bridge --> Compact["self.session_compactor\nSessionCompactor"]
    Bridge --> Cov["self.coverage_tracker\nCoverageTracker"]
    Bridge --> Lead["self.lead_tracker\nLeadTracker"]
    Bridge --> Dump["self.analysis_dumper\nAnalysisDumper"]
    Bridge --> CP2["self.command_parser\nCommandParser"]
```

Sources: [src/bridge.py:72-168]()

### Key Fields

| Field | Type | Purpose |
|---|---|---|
| `self.ollama` | `OllamaClient` or `ExternalClient` | Active LLM client [src/bridge.py:92-101]() |
| `self.ghidra_client` | `GhidraMCPClient` | Ghidra HTTP API wrapper [src/bridge.py:105-105]() |
| `self.session` | `SessionMemory` | Pydantic session state [src/bridge.py:115-115]() |
| `self.cag_manager` | `CAGManager` | Injects cached knowledge into LLM prompts [src/bridge.py:164-164]() |
| `self.context_manager` | `ContextManager` | Manages context budget and tiered result formatting [src/bridge.py:135-146]() |
| `self.execution_gate` | `ExecutionGatekeeper` | Pauses the loop on artifacts, repetitions, or high-risk tools [src/bridge.py:34-34]() |
| `self.provider` | `str` | Current LLM provider: `'ollama'`, `'external'`, or `'custom_api'` [src/bridge.py:84-101]() |

Sources: [src/bridge.py:72-181]()

### LLM Provider Selection

`Bridge.__init__` reads `config.llm_provider` to choose between local (`OllamaClient`) and cloud (`ExternalClient`) backends [src/bridge.py:84-101](). The active client is stored as `self.ollama` regardless of provider, so all downstream code uses a uniform interface.

---

## OllamaClient (`src/ollama_client.py`)

`OllamaClient` wraps Ollama's HTTP REST API. For full documentation see [OllamaClient](#2.2).

### Public Methods

| Method | Endpoint | Description |
|---|---|---|
| `generate(...)` | `POST /api/generate` | Core text generation; returns response string [src/ollama_client.py:314-368]() |
| `query(prompt, phase)` | delegates to `generate` | High-level interface accepting `str` or `(system, user)` tuple [src/ollama_client.py:218-266]() |
| `generate_with_phase(...)` | delegates to `generate` | Looks up phase-specific model from `model_map` before calling `generate` [src/ollama_client.py:268-312]() |
| `embed(text, model)` | `/api/embed` or `/api/embeddings` | Generates a vector embedding; auto-detects API version [src/ollama_client.py:428-483]() |
| `list_models()` | `GET /api/tags` | Returns list of installed Ollama model names [src/ollama_client.py:168-185]() |
| `check_health()` | `GET /api/tags` | Boolean connectivity check [src/ollama_client.py:152-166]() |

### Text Chunking

When input text exceeds the embedding model's context window, `embed()` automatically calls `_embed_chunked()` [src/ollama_client.py:485-537](), which uses `chunk_text_for_embedding()` [src/ollama_client.py:32-99]() to split on natural boundaries, embeds each chunk, then averages the vectors via `average_embeddings()` [src/ollama_client.py:102-134]().

Sources: [src/ollama_client.py:32-537]()

---

## GhidraMCPClient (`src/ghidra_client.py`)

`GhidraMCPClient` wraps the OGhidraMCP HTTP server. For full documentation see [GhidraMCP Client](#2.3).

### HTTP Helpers

All methods use two private helpers:

- `safe_get(endpoint, params)` [src/ghidra_client.py:89-121]() — issues a GET, returns `List[str]` (response lines), or a single-element error list.
- `safe_post(endpoint, data)` [src/ghidra_client.py:123-157]() — issues a POST with dict or string body, returns response text.

### Method Categories

| Category | Representative Methods |
|---|---|
| Listing | `list_methods`, `list_functions`, `list_imports`, `list_exports` [src/ghidra_client.py:159-224]() |
| Decompile | `decompile_function`, `decompile_function_by_address` [src/ghidra_client.py:240-272]() |
| Navigation | `get_current_address`, `get_current_function`, `get_function_by_address` [src/ghidra_client.py:274-323]() |
| Write / Rename | `rename_function`, `rename_data`, `rename_variable` [src/ghidra_client.py:355-408]() |
| Instance Mgmt | `instances_list`, `instances_discover`, `instances_use` [src/ghidra_client.py:534-585]() |

Sources: [src/ghidra_client.py:20-585]()

---

## Configuration (`src/config.py`)

All configuration is modelled with Pydantic. For a complete reference see [Configuration Reference](#2.5).

### Config Class Hierarchy

**Figure: Configuration model structure in `src/config.py`**

```mermaid
graph TD
    BridgeConfig["BridgeConfig\n(BaseSettings)\nsrc/config.py"]
    BridgeConfig --> OllamaConfig["OllamaConfig\n.ollama"]
    BridgeConfig --> GhidraMCPConfig["GhidraMCPConfig\n.ghidra"]
    BridgeConfig --> ExternalConfig["ExternalConfig\n.external"]
    BridgeConfig --> LLMProvider["llm_provider: str\n'ollama' or 'external'"]
    OllamaConfig --> ModelMap["model_map: Dict\n'planning'/'execution'/'analysis'"]
    OllamaConfig --> ContextBudget["context_budget\ncontext_budget_execution"]
    OllamaConfig --> ExecutionLoop["max_execution_steps\nmax_agentic_cycles"]
```

Sources: [src/config.py:28-216]()

`BridgeConfig` extends `BaseSettings`, which automatically reads matching environment variables (e.g. `OLLAMA_MODEL`, `GHIDRA_MCP_URL`) [src/config.py:216-276]().

---

## Session Models (`src/models/memory.py`)

The `src/models/memory.py` module provides Pydantic data models for session state. `Bridge` creates a `SessionMemory` instance at startup; all tool calls and LLM exchanges are recorded there.

### Core Model Relationships

**Figure: Pydantic model composition in `src/models/memory.py`**

```mermaid
graph TD
    SessionMemory["SessionMemory\nsrc/models/memory.py"]
    SessionMemory --> ConversationMessage["ConversationMessage\nrole: MessageRole"]
    SessionMemory --> ToolExecution["ToolExecution\ntool_name, parameters"]
    SessionMemory --> AnalysisState["AnalysisState\nfunctions_decompiled: Set"]
    ConversationMessage --> MessageRole["MessageRole (Enum)\nUSER ASSISTANT TOOL_CALL"]
    ExecutionPhaseResults["ExecutionPhaseResults"] --> ToolExecution
    ExecutionPhaseResults --> ExecutionGate["ExecutionGate\nreason, signal"]
    ExecutionGate --> ExecutionSignal["ExecutionSignal (Enum)\nCONTINUE PAUSE ABORT"]
```

Sources: [src/models/memory.py:20-535]()

### Key Models

| Model | Key Fields | Used By |
|---|---|---|
| `SessionMemory` | `messages`, `tool_executions`, `analysis_state` | `Bridge` [src/bridge.py:115-115]() |
| `ToolExecution` | `tool_name`, `parameters`, `result`, `success` | Recorded after tool execution [src/bridge.py:30-30]() |
| `AnalysisState` | `functions_decompiled`, `functions_renamed` | Injected into prompts as state context [src/bridge.py:180-188]() |
| `ExecutionGate` | `reason`, `signal: ExecutionSignal`, `trigger` | Emitted by `ExecutionGatekeeper` [src/bridge.py:32-32]() |

Sources: [src/models/memory.py:66-535]()

---

# Page: Bridge and Agentic Loop

# Bridge and Agentic Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bridge.py](src/bridge.py)
- [src/cag/workplans/ghidra_tasks.md](src/cag/workplans/ghidra_tasks.md)
- [src/command_parser.py](src/command_parser.py)
- [src/execution_gate.py](src/execution_gate.py)
- [src/ghidra_client.py](src/ghidra_client.py)

</details>



This page documents the `Bridge` class [src/bridge.py:64-225]() — the central orchestrator of OGhidra. It covers how `Bridge` initializes its subsystems, drives the multi-phase agentic loop, dispatches tool calls via `execute_command`, emits chain-of-thought updates, handles `ExecutionGate` pause events, and coordinates `SessionMemory` across LLM and Ghidra clients.

---

## Bridge Class Overview

`Bridge` [src/bridge.py:64-225]() is instantiated once per session (typically by `main.py` or `OGhidraUI`) and owns the entire analysis lifecycle. It selects an LLM provider at startup, wires together all subsystem clients, and maintains all session-level state.

**Bridge class structure — attributes mapped to their types:**

```mermaid
graph TD
    B["Bridge\nsrc/bridge.py"]

    B --> OC["self.ollama\nOllamaClient | ExternalClient | CustomAPIClient"]
    B --> GC["self.ghidra_client\nGhidraMCPClient"]
    B --> CP["self.command_parser\nCommandParser"]
    B --> SM["self.session\nSessionMemory"]
    B --> CAG["self.cag_manager\nCAGManager"]
    B --> CTX["self.context_manager\nContextManager"]
    B --> DUMP["self.analysis_dumper\nAnalysisDumper"]
    B --> EG["self.execution_gate\nExecutionGatekeeper"]
    B --> QH["self.question_handler\nQuestionHandler"]
    B --> SC["self.session_compactor\nSessionCompactor"]
    B --> COV["self.coverage_tracker\nCoverageTracker"]
    B --> LT["self.lead_tracker\nLeadTracker"]

    B --> CB1["self._ui_cot_callback\nCallable"]
    B --> CB2["self._ui_gate_callback\nCallable"]
    B --> CB3["self._ui_question_callback\nCallable"]
```

Sources: [src/bridge.py:72-225]()

### Provider Selection at Initialization

The LLM provider is resolved at construction time from `BridgeConfig.llm_provider` [src/bridge.py:84-101](). The selected client is always stored as `self.ollama` regardless of provider to maintain internal consistency.

| `llm_provider` value | Client instantiated | Config object used |
|---|---|---|
| `'ollama'` (default) | `OllamaClient` | `config.ollama` |
| `'external'` or `'google'` | `ExternalClient` | `config.external` |
| `'custom_api'` | `CustomAPIClient` | `config.custom_api` |

The class method `Bridge.set_ollama_client(self.ollama)` [src/bridge.py:108]() stores the client as a class-level singleton so that components like `CAGManager` can access embeddings without holding a direct reference to the `Bridge` instance.

---

## The Three-Phase Agentic Loop

The core logic resides in `process_query_with_agentic_loop` [src/bridge.py:1015-1215](). Each query runs one or more full **Planning → Execution → Analysis** cycles. The outer loop is bounded by `max_agentic_cycles` (default 3), while the inner execution loop is bounded by `max_execution_steps` (default 5-10).

**Agentic loop — phases and control flow:**

```mermaid
flowchart TD
    Q["process_query_with_agentic_loop(user_query)"]
    Q --> INIT["Initialize ExecutionPhaseResults\nset current_workflow_stage = 'planning'"]

    INIT --> PLAN["Phase 1 — Planning\nollama.generate_with_phase(..., phase='planning')\nLLM returns ordered tool call list"]

    PLAN --> EXEC_LOOP["Phase 2 — Execution Loop\ncurrent_workflow_stage = 'execution'\nfor each planned step"]

    EXEC_LOOP --> CMD["execute_command(tool_name, params)\n→ GhidraMCPClient method\n→ store ToolExecution in session"]
    CMD --> GATE{"ExecutionGatekeeper\n.check_after_execution()"}

    GATE -->|"ExecutionSignal.CONTINUE"| NEXT["next step"]
    NEXT --> EXEC_LOOP

    GATE -->|"ExecutionSignal.PAUSE"| EMIT_GATE["_emit_gate(ExecutionGate)\n→ _ui_gate_callback(gate)\nwait for user_feedback"]
    EMIT_GATE --> RESUME["resume or abort"]

    GATE -->|"ExecutionSignal.ABORT"| END["break loop"]

    EXEC_LOOP --> DONE_CHECK{"Goal achieved\nor max_steps reached?"}
    DONE_CHECK -->|"No and re-plan enabled"| RE_PLAN["Re-plan with CycleConclusions\nnext agentic cycle"]
    RE_PLAN --> PLAN

    DONE_CHECK -->|"Yes"| REVIEW["Phase 3 — Analysis/Review\ncurrent_workflow_stage = 'review'\nollama.generate_with_phase(..., phase='review')"]

    REVIEW --> ARTIFACTS["_parse_and_save_artifacts(response)\nsave ARTIFACT: to session.knowledge_base"]
    ARTIFACTS --> RETURN["return final_response + CoT trace"]
```

Sources: [src/bridge.py:1015-1215](), [src/models/memory.py:249-325](), [src/execution_gate.py:22-117]()

### Phase 1 — Planning
The LLM receives a prompt assembled by `_build_structured_prompt(phase="planning")` [src/bridge.py:439-512]() and returns a numbered, ordered list of tool calls. This includes `AnalysisState`, CAG context, and prior `CycleConclusions` [src/bridge.py:480-500]().

### Phase 2 — Execution
The inner execution loop iterates over planned steps. `Bridge` uses `self.executed_tools` [src/bridge.py:195]() (a set of `tool_name:params` signatures) to suppress duplicate calls within a cycle. If a tool result is too large, `ContextManager` [src/context_manager.py:25-45]() handles summarization or caching.

### Phase 3 — Analysis and Review
`_build_structured_prompt(phase="review")` [src/bridge.py:514-550]() assembles all `ExecutionPhaseResults` into a consolidated prompt. The LLM synthesizes a final response, which is then scanned by `_parse_and_save_artifacts` [src/bridge.py:391-413]() for persistent `KnowledgeArtifact` entries.

---

## Tool Execution: `execute_command`

`execute_command(tool_name, params)` [src/bridge.py:353-413]() is the single dispatch point for all Ghidra interactions.

**Tool dispatch path:**

```mermaid
flowchart LR
    EC["execute_command(tool_name, params)"]

    EC --> DISPATCH["getattr(self.ghidra_client, tool_name)(**params)"]

    DISPATCH --> GC["GhidraMCPClient methods\ne.g. decompile_function()\nlist_functions()"]

    GC --> CTX["ContextManager\n.process_result(...)"]
    CTX -->|"result_excerpt"| TE["ToolExecution(Pydantic)\ntool_name, parameters, result, success"]

    TE --> SM["SessionMemory\n.add_tool_execution()"]
    TE --> EG["ExecutionGatekeeper\n.check_after_execution()"]
```

Sources: [src/bridge.py:353-413](), [src/ghidra_client.py:19-152](), [src/command_parser.py:30-86]()

### Parameter Normalization
The `CommandParser` [src/command_parser.py:13-86]() handles the extraction of tool calls from LLM text. `GhidraMCPClient` performs additional "best-effort" coercion for integer parameters (like addresses or limits) using `_coerce_int_param` [src/ghidra_client.py:29-47]() to ensure the HTTP API receives valid types.

---

## ExecutionGate System

The `ExecutionGatekeeper` [src/execution_gate.py:22-117]() monitors the execution loop and triggers pause signals (`ExecutionSignal.PAUSE`) when critical events occur.

| Trigger | Description | Implementation |
|---|---|---|
| **Artifact** | Security findings (e.g., `SeDebugPrivilege`, `VirtualAlloc`) | `CRITICAL_ARTIFACT_PATTERNS` [src/execution_gate.py:61-84]() |
| **Repetition** | Doom-loop detection (N identical calls) | `gate_on_repetition` [src/execution_gate.py:154-180]() |
| **High Risk** | Destructive tools like `rename_function` | `HIGH_RISK_TOOLS` [src/execution_gate.py:37-40]() |
| **Clarification** | AI issued an `ask_user()` command | `QuestionHandler` integration [src/bridge.py:1124-1135]() |

**Gate flow — "Natural Language Space" to "Code Entity Space":**

```mermaid
sequenceDiagram
    participant LLM as "LLM (Natural Language)"
    participant Bridge as "Bridge.py"
    participant Gate as "ExecutionGatekeeper.py"
    participant UI as "OGhidraUI (User Interface)"

    LLM->>Bridge: "I will rename FUN_00401234 to 'malware_entry'"
    Bridge->>Bridge: execute_command("rename_function_by_address", {"new_name": "malware_entry", ...})
    Bridge->>Gate: check_before_execution("rename_function_by_address", ...)
    Note over Gate: trigger="high_risk"
    Gate-->>Bridge: ExecutionSignal.PAUSE
    Bridge->>UI: _ui_gate_callback(ExecutionGate)
    UI-->>Bridge: user_feedback="Proceed"
    Bridge->>Bridge: Resume execution
```

Sources: [src/execution_gate.py:22-117](), [src/bridge.py:385-389](), [src/models/memory.py:431-448]()

---

## Chain-of-Thought (CoT) Emission

`_emit_cot(update_type, content)` [src/bridge.py:364-383]() is the unified output channel. It mirrors status updates to the terminal and any registered UI callback.

| `update_type` | Usage |
|---|---|
| `'Cycle'` | Outer loop iteration starts/ends |
| `'Phase'` | Transition (Planning -> Execution -> Review) |
| `'Tool'` | Execution of a Ghidra tool and its result summary |
| `'Gate'` | `ExecutionGate` pause event notification |
| `'Memory'` | Notification of `KnowledgeArtifact` storage |

The UI sets `bridge._ui_cot_callback` during initialization [src/bridge.py:210](). This allows the agentic loop to run in a background thread while providing real-time visual feedback in the GUI's "Chain of Thought" panel.

Sources: [src/bridge.py:364-383](), [src/ui.py:1-50]()

---

# Page: OllamaClient

# OllamaClient

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/_execution_agent_rank_method.py](src/_execution_agent_rank_method.py)
- [src/custom_api_client.py](src/custom_api_client.py)
- [src/external_client.py](src/external_client.py)
- [src/ollama_client.py](src/ollama_client.py)
- [src/session_compactor.py](src/session_compactor.py)
- [tests/analyze_logs.py](tests/analyze_logs.py)
- [tests/read_log.py](tests/read_log.py)

</details>



`OllamaClient` is the Python component responsible for all communication with a locally running Ollama instance. It provides text generation, embedding, and model discovery methods consumed primarily by the `Bridge` class during the agentic loop. For documentation on the `Bridge` class itself and how it orchestrates these calls across planning, execution, and review phases, see [Bridge and Agentic Loop](). For configuration options that control this client's behavior, see [Configuration Reference](). For the optional external provider that implements the same interface using the Google Gemini API, see [LLM Provider Configuration]().

---

## Positioning in the System

`OllamaClient` sits between `Bridge` and the Ollama HTTP server. It is instantiated inside `Bridge.__init__` when the configured provider is `ollama` (the default), and stored as `self.ollama`.

**OllamaClient Relationships**

```mermaid
graph TD
    BridgeInit["Bridge.__init__\n(src/bridge.py:74)"]
    OllamaClient["OllamaClient\n(src/ollama_client.py:143)"]
    OllamaConfig["OllamaConfig\n(src/config.py:25)"]
    OllamaServer["Ollama HTTP Server\nlocalhost:11434"]
    GenerateEndpoint["/api/generate"]
    EmbedEndpoint["/api/embed or /api/embeddings"]
    TagsEndpoint["/api/tags"]
    BridgeClassMethod["Bridge.get_embeddings()\n(class method)"]

    BridgeInit -->|"OllamaClient(config=self.llm_config)"| OllamaClient
    OllamaConfig -->|"config arg"| OllamaClient
    OllamaClient -->|"generate() / query() / generate_with_phase()"| GenerateEndpoint
    OllamaClient -->|"embed()"| EmbedEndpoint
    OllamaClient -->|"list_models()"| TagsEndpoint
    GenerateEndpoint --> OllamaServer
    EmbedEndpoint --> OllamaServer
    TagsEndpoint --> OllamaServer
    BridgeClassMethod -->|"_ollama_client.embed()"| OllamaClient
```

Sources: [src/ollama_client.py:143-189](), [src/bridge.py:84-107](), [src/bridge.py:300-341]()

---

## Initialization

`OllamaClient.__init__` accepts an `OllamaConfig` Pydantic model and stores all configuration fields as instance attributes.

[src/ollama_client.py:146-189]()

| Instance Attribute | Source Config Field | Default | Purpose |
|---|---|---|---|
| `self.base_url` | `config.base_url` | `http://localhost:11434` | Ollama server base URL [src/ollama_client.py:160]() |
| `self.default_model` | `config.model` | `gemma3:27b` | Model used when no override is given [src/ollama_client.py:161]() |
| `self.embedding_model` | `config.embedding_model` | `nomic-embed-text` | Model used for `embed()` calls [src/ollama_client.py:162]() |
| `self.temperature` | `config.temperature` | `0.7` | Default sampling temperature [src/ollama_client.py:164]() |
| `self.max_tokens` | `config.max_tokens` | `2000` | Default max token limit [src/ollama_client.py:165]() |
| `self.timeout` | `config.timeout` | `120` | HTTP request timeout in seconds [src/ollama_client.py:166]() |
| `self.model_map` | `config.model_map` | `{}` | Phase-to-model mapping dict [src/ollama_client.py:168]() |
| `self.auth` | `config.username`, `config.password` | `None` | Basic Auth credentials [src/ollama_client.py:169]() |
| `self.llm_logging_enabled` | `config.llm_logging_enabled` | `False` | Enable LLM interaction log file [src/ollama_client.py:174]() |
| `self._embedding_api_version` | *(internal)* | `None` | Cached API version detection result [src/ollama_client.py:184]() |

If `llm_logging_enabled` is true, `_setup_llm_logger()` is called during `__init__` to create a dedicated `logging.Logger` named `"ollama-client"` (and `"llm-interactions"`) backed by a file handler at `config.llm_log_file`.

Sources: [src/ollama_client.py:146-190](), [src/ollama_client.py:192-225](), [src/config.py:25-83]()

---

## Public Method Reference

| Method | Signature | Returns | Maps to Ollama Endpoint |
|---|---|---|---|
| `query` | `(prompt, phase=None)` | `str` | delegates to `generate()` [src/ollama_client.py:261]() |
| `generate` | `(prompt, model, system_prompt, temperature, max_tokens, phase)` | `str` | `POST /api/generate` [src/ollama_client.py:286]() |
| `generate_with_phase` | `(prompt, phase, system_prompt)` | `str` | delegates to `generate()` [src/ollama_client.py:407]() |
| `list_models` | `()` | `List[str]` | `GET /api/tags` [src/ollama_client.py:433]() |
| `embed` | `(text, model)` | `List[float]` | `POST /api/embed` or `POST /api/embeddings` [src/ollama_client.py:450]() |
| `check_health` | `()` | `bool` | *(connectivity probe)* [src/ollama_client.py:672]() |

---

## Generation Methods

### `query()`

[src/ollama_client.py:261-284]()

`query` is a high-level wrapper over `generate`. It handles:
- A plain `str` prompt → passed directly as `prompt`.
- A `(system_prompt, user_prompt)` tuple → unpacked and forwarded as separate arguments.

This tuple format is used by `Bridge` to separate system instructions from user context in a single call.

### `generate()`

[src/ollama_client.py:286-405]()

The core generation call. Constructs a JSON payload for `POST /api/generate` with `stream: false` and returns `data['response']`.

Key behaviors:
- **Request delay**: If `config.request_delay > 0`, sleeps before sending the request [src/ollama_client.py:305]().
- **Model override**: Accepts an explicit `model` argument; falls back to `self.default_model` [src/ollama_client.py:311]().
- **Retry Logic**: Uses `tenacity` to retry on transient failures defined in `is_retryable_exception` [src/ollama_client.py:328-343]().
- **LLM logging**: When `llm_logging_enabled`, calls `_log_llm_interaction('generate', ...)` recording prompt, response, token counts, and wall-clock timing [src/ollama_client.py:390]().

### `generate_with_phase()`

[src/ollama_client.py:407-431]()

Extends `generate` with phase-aware model selection. If the `phase` argument matches a key in `self.model_map` with a non-empty value, that model is used instead of `self.default_model`.

**Phase-to-Model Routing**

```mermaid
flowchart TD
    A["generate_with_phase(prompt, phase)"]
    B{"phase in\nself.model_map\nand non-empty?"}
    C["model = model_map[phase]\ne.g. model_map['planning']"]
    D["model = None\n(uses self.default_model)"]
    E["generate(prompt, model=model, ...)"]
    F["POST /api/generate"]

    A --> B
    B -->|"Yes"| C
    B -->|"No"| D
    C --> E
    D --> E
    E --> F
```

The `model_map` is populated from `OllamaConfig.model_map`. Valid phase keys are `planning`, `execution`, `analysis`, `evaluation`, and `review`.

Sources: [src/ollama_client.py:407-431](), [src/config.py:261-276]()

---

## Embedding Methods

### `embed()` Entry Point

[src/ollama_client.py:450-483]()

`embed(text, model=None)` is the public entry point. If `len(text) > SAFE_EMBEDDING_CHARS` (~31,129 characters), it routes to `_embed_chunked`; otherwise it routes to `_embed_single`.

Module-level constants that control the threshold:
- `MAX_EMBEDDING_TOKENS = 8192` [src/ollama_client.py:25]()
- `SAFE_EMBEDDING_CHARS = 31129` [src/ollama_client.py:28]()

### Chunking Pipeline

When text exceeds `SAFE_EMBEDDING_CHARS`, `_embed_chunked` calls `chunk_text_for_embedding`, then embeds each chunk independently and averages the results using `average_embeddings`.

**Embedding Pipeline for Long Text**

```mermaid
flowchart TD
    E["embed(text)"]
    LenCheck{"len(text) >\nSAFE_EMBEDDING_CHARS\n(~31K chars)?"}
    Single["_embed_single(text, model, start_time)"]
    Chunked["_embed_chunked(text, model, start_time)"]
    ChunkFn["chunk_text_for_embedding(text)\n→ List[str]"]
    EachChunk["_embed_single(chunk, model, None)\nfor each chunk"]
    Avg["average_embeddings(chunk_embeddings)\n→ List[float]"]
    Return["return List[float]"]

    E --> LenCheck
    LenCheck -->|"No"| Single
    LenCheck -->|"Yes"| Chunked
    Chunked --> ChunkFn
    ChunkFn --> EachChunk
    EachChunk --> Avg
    Avg --> Return
    Single --> Return
```

Sources: [src/ollama_client.py:450-537]()

`chunk_text_for_embedding` breaks text at natural boundaries in priority order:
1. Double newline (`\n\n`) [src/ollama_client.py:66]()
2. Single newline (`\n`) [src/ollama_client.py:71]()
3. Sentence/Code boundaries (`. `, `.\n`, `;\n`, `}\n`) [src/ollama_client.py:76-81]()

Sources: [src/ollama_client.py:31-95]()

### Embedding API Version Auto-Detection

Ollama changed its embedding API in version 0.1.26:
- **New API**: `POST /api/embed` using `"input"` key [src/ollama_client.py:571-621]().
- **Legacy API**: `POST /api/embeddings` using `"prompt"` key [src/ollama_client.py:626-670]().

`_embed_single` checks `self._embedding_api_version` (initially `None`). On the first call, it tries `_embed_new_api`. If it returns HTTP 404, it falls back to `_embed_old_api` and caches the result.

Sources: [src/ollama_client.py:539-569]()

---

## Retry Logic

All HTTP POST calls use the `tenacity` library with a consistent policy:
- **Stop**: `stop_after_attempt(max_retries + 1)` (default 4 attempts) [src/ollama_client.py:329]().
- **Wait**: `wait_exponential(multiplier=1, min=2, max=10)` [src/ollama_client.py:330]().
- **Retry Condition**: `is_retryable_exception` returns `True` for HTTP 429, 500, 502, 503, 504, or Connection/Timeout errors [src/ollama_client.py:132-140]().

Sources: [src/ollama_client.py:132-140](), [src/ollama_client.py:328-343]()

---

## LLM Interaction Logging

When `llm_logging_enabled` is `True`, interactions are written to a structured log file.

### Log Entry Fields

| Field | Content |
|---|---|
| `timestamp` | ISO-8601 datetime [src/ollama_client.py:240]() |
| `interaction_type` | `"generate"` or `"embed"` [src/ollama_client.py:240]() |
| `prompt` | The input text [src/ollama_client.py:243]() |
| `response` | The LLM output [src/ollama_client.py:246]() |
| `tokens` | Token counts from Ollama (`prompt_eval_count`, `eval_count`) [src/ollama_client.py:249]() |
| `timing` | Request duration [src/ollama_client.py:252]() |

Sources: [src/ollama_client.py:192-259](), [tests/analyze_logs.py:15-35]()

---

## Integration with `Bridge`

`Bridge` references `OllamaClient` in two ways:
1. **Instance reference** (`self.ollama`): Used for `generate_with_phase` calls during agentic cycles [src/bridge.py:104]().
2. **Class-level singleton** (`Bridge._ollama_client`): Set via `Bridge.set_ollama_client(self.ollama)` [src/bridge.py:106](). The class method `Bridge.get_embeddings(texts)` uses this singleton to support `CAGManager` and session memory without needing an instance reference [src/bridge.py:343-351]().

Sources: [src/bridge.py:104-106](), [src/bridge.py:343-351]()

---

# Page: GhidraMCP Client

# GhidraMCP Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bridge_mcp_ghidra.py](src/bridge_mcp_ghidra.py)
- [src/cag/session_cache.py](src/cag/session_cache.py)
- [src/cag/templates/interactive_prompt.md](src/cag/templates/interactive_prompt.md)
- [src/cag/workplans/ghidra_tasks.md](src/cag/workplans/ghidra_tasks.md)
- [src/execution_gate.py](src/execution_gate.py)
- [src/ghidra_client.py](src/ghidra_client.py)
- [src/ghidra_mcp_client.py](src/ghidra_mcp_client.py)
- [tests/debug_scan.py](tests/debug_scan.py)
- [tests/test_extended_api.py](tests/test_extended_api.py)

</details>



This page documents the `GhidraMCPClient` class in [src/ghidra_client.py](), which is the Python-side HTTP wrapper around the OGhidraMCP Ghidra plugin. It translates Python method calls into HTTP requests against the plugin's REST server and exposes all Ghidra analysis operations to the rest of the Python application.

For documentation of the HTTP server itself (the Java plugin that `GhidraMCPClient` talks to), see page [4.2](). For documentation of how `GhidraMCPClient` is called within the agentic loop, see page [2.1]().

---

## Class Overview

`GhidraMCPClient` is a stateful HTTP client. It holds a persistent `httpx.Client` session, tracks which Ghidra instance is currently active, and wraps every HTTP call behind `safe_get` / `safe_post` helpers that normalize errors into plain return strings rather than raising exceptions.

It is instantiated once in `Bridge.__init__` [src/bridge.py:103]():

```python
self.ghidra_client = GhidraMCPClient(config=config.ghidra, ollama_client=self.ollama)
```

The `ollama_client` injection enables the one AI-augmented method, `analyze_function`, to generate an LLM summary of decompiled code inline before returning to the Bridge.

**Diagram: GhidraMCPClient in context**

```mermaid
graph TD
    B["Bridge\nsrc/bridge.py"]
    GC["GhidraMCPClient\nsrc/ghidra_client.py"]
    HC["httpx.Client\n(persistent session)"]
    CFG["GhidraMCPConfig\nsrc/config.py"]
    OC["OllamaClient / ExternalClient\n(optional, for analyze_function AI summary)"]
    PLUGIN["OGhidraMCP HTTP Server\nGhidraMCPPlugin.java\nport 8080 or 8192-8202"]

    B -->|"ghidra_client = GhidraMCPClient(config.ghidra, ollama)"| GC
    CFG -->|"base_url, timeout"| GC
    GC -->|"uses"| HC
    GC -->|"ollama_client.generate()"| OC
    HC -->|"HTTP GET/POST"| PLUGIN
```

Sources: [src/ghidra_client.py:19-60](), [src/bridge.py:101-104]()

---

## Initialization and Connection Setup

The constructor performs three tasks:

1. **Stores config and creates `httpx.Client`** with the configured `timeout` [src/ghidra_client.py:57-58]().
2. **Parses the default port** from `config.base_url` and seeds `active_instances` with the configured endpoint [src/ghidra_client.py:66-80]().
3. **Calls `_detect_api()`** to verify connectivity and hydrate instance info [src/ghidra_client.py:84]().

**`_detect_api()`** [src/ghidra_client.py:93-112]() issues a probe request to `/methods` with `limit=1`. If the response is a valid list (not an error string), it logs success and updates instance information.

**`_get_base_url()`** [src/ghidra_client.py:113-117]() returns the URL for the currently active instance:

```python
if self.current_instance_port and self.current_instance_port in self.active_instances:
    return self.active_instances[self.current_instance_port]["url"]
return str(self.config.base_url).rstrip("/")
```

All request helpers call `_get_base_url()` to construct the target URL, so switching instances via `instances_use()` automatically redirects all subsequent calls.

Sources: [src/ghidra_client.py:49-117]()

---

## HTTP Request Helpers

All API methods funnel through two helpers that handle URL construction, encoding, and error normalization.

### `safe_get`

[src/ghidra_client.py:119-151]()

```python
safe_get(endpoint: str, params: Dict[str, Any] = None) -> List[str]
```

- Strips leading slashes from `endpoint`, concatenates with base URL [src/ghidra_client.py:135-137]().
- Sends a GET request with query parameters using the persistent `httpx.Client` [src/ghidra_client.py:141]().
- On HTTP 200: returns `response.text.splitlines()` [src/ghidra_client.py:145]().
- On any other status or exception: returns a single-element list with an error string like `"Error 404: ..."` or `"Request failed: ..."` [src/ghidra_client.py:147-151]().

### `safe_post`

[src/ghidra_client.py:153-188]()

```python
safe_post(endpoint: str, data: Dict[str, Any] | str) -> str
```

- If `data` is a `dict`: sends as form-encoded body [src/ghidra_client.py:173-174]().
- If `data` is a `str`: UTF-8 encodes it as raw body [src/ghidra_client.py:176]().
- Returns the stripped response text on HTTP 200, or an error string otherwise [src/ghidra_client.py:180-188]().

### Parameter Coercion and Safety

To prevent context window overflow when an LLM requests bulk data, `GhidraMCPClient` enforces a `MAX_SAFE_LIMIT = 20` on pagination parameters for specific methods [src/ghidra_client.py:23-27](). 

It also provides `_coerce_int_param` [src/ghidra_client.py:29-47]() to handle cases where the LLM passes strings or booleans for integer fields like `offset` or `limit`.

Sources: [src/ghidra_client.py:23-47](), [src/ghidra_client.py:119-188]()

---

## API Method Catalog

Every public method maps to one or more HTTP endpoints. 

**Diagram: GhidraMCPClient methods → HTTP endpoints**

```mermaid
graph LR
    subgraph "GhidraMCPClient (src/ghidra_client.py)"
        LM["list_methods()"]
        LC["list_classes()"]
        LS["list_segments()"]
        LI["list_imports()"]
        LE["list_exports()"]
        LN["list_namespaces()"]
        LD["list_data_items()"]
        LST["list_strings(filter)"]
        LF["list_functions()"]
        SF["search_functions_by_name(query)"]
        DF["decompile_function(name)"]
        DFA["decompile_function_by_address(address)"]
        DSF["disassemble_function(address)"]
        AF["analyze_function(address)"]
        GFB["get_function_by_address(address)"]
        GCA["get_current_address()"]
        GCF["get_current_function()"]
        XT["get_xrefs_to(address)"]
        XF["get_xrefs_from(address)"]
        FX["get_function_xrefs(name)"]
        RF["rename_function(old,new)"]
        RFA["rename_function_by_address(addr,new)"]
        RD["rename_data(addr,new)"]
        RV["rename_variable(func,old,new)"]
        SDC["set_decompiler_comment(addr,comment)"]
        SDI["set_disassembly_comment(addr,comment)"]
        SFP["set_function_prototype(addr,proto)"]
        SLV["set_local_variable_type(addr,var,type)"]
        RB["read_bytes(addr,len,fmt)"]
    end

    subgraph "OGhidraMCP HTTP endpoints"
        E_methods["/methods"]
        E_classes["/classes"]
        E_segs["/segments"]
        E_imports["/imports"]
        E_exports["/exports"]
        E_ns["/namespaces"]
        E_data["/data"]
        E_strings["/strings"]
        E_listfuncs["/list_functions"]
        E_searchfuncs["/searchFunctions"]
        E_decomp["/decompile (POST body=name)"]
        E_decompaddr["/decompile_function"]
        E_disasm["/disassemble_function"]
        E_gfba["/get_function_by_address"]
        E_gca["/get_current_address"]
        E_gcf["/get_current_function"]
        E_xt["/xrefs_to"]
        E_xf["/xrefs_from"]
        E_fx["/function_xrefs"]
        E_rf["/renameFunction"]
        E_rfa["/rename_function_by_address"]
        E_rd["/renameData"]
        E_rv["/renameVariable"]
        E_sdc["/set_decompiler_comment"]
        E_sdi["/set_disassembly_comment"]
        E_sfp["/set_function_prototype"]
        E_slv["/set_local_variable_type"]
        E_rb["/read_bytes"]
    end

    LM --> E_methods
    LC --> E_classes
    LS --> E_segs
    LI --> E_imports
    LE --> E_exports
    LN --> E_ns
    LD --> E_data
    LST --> E_strings
    LF --> E_listfuncs
    SF --> E_searchfuncs
    DF --> E_decomp
    DFA --> E_decompaddr
    DSF --> E_disasm
    AF --> E_decompaddr
    GFB --> E_gfba
    GCA --> E_gca
    GCF --> E_gcf
    XT --> E_xt
    XF --> E_xf
    FX --> E_fx
    RF --> E_rf
    RFA --> E_rfa
    RD --> E_rd
    RV --> E_rv
    SDC --> E_sdc
    SDI --> E_sdi
    SFP --> E_sfp
    SLV --> E_slv
    RB --> E_rb
```

Sources: [src/ghidra_client.py:194-555](), [src/bridge_mcp_ghidra.py:62-241]()

### Method Reference Table

| Method | HTTP | Endpoint | Key Parameters |
|---|---|---|---|
| `list_methods` | GET | `/methods` | `offset`, `limit` |
| `list_classes` | GET | `/classes` | `offset`, `limit` |
| `list_segments` | GET | `/segments` | `offset`, `limit` |
| `list_imports` | GET | `/imports` | `offset`, `limit` |
| `list_exports` | GET | `/exports` | `offset`, `limit` |
| `list_namespaces` | GET | `/namespaces` | `offset`, `limit` |
| `list_data_items` | GET | `/data` | `offset`, `limit` |
| `list_strings` | GET | `/strings` | `offset`, `limit`, `filter` |
| `list_functions` | GET | `/list_functions` | `offset`, `limit` |
| `search_functions_by_name` | GET | `/searchFunctions` | `query`, `offset`, `limit` |
| `decompile_function` | POST | `/decompile` | `name` |
| `decompile_function_by_address` | GET | `/decompile_function` | `address` |
| `disassemble_function` | GET | `/disassemble_function` | `address` |
| `read_bytes` | GET | `/read_bytes` | `address`, `length`, `format` |

Sources: [src/ghidra_client.py:194-555](), [src/bridge_mcp_ghidra.py:62-241]()

---

## Multi-Instance Management

The OGhidraMCP plugin supports running multiple Ghidra instances concurrently. `GhidraMCPClient` maintains a local registry of discovered instances in `self.active_instances` [src/ghidra_client.py:63]().

### Instance Methods

| Method | Behavior |
|---|---|
| `instances_list()` | Scans known ports (8080, 8192–8202) for live instances and populates `active_instances` |
| `instances_discover(host, start_port, end_port)` | Scans an arbitrary port range on a given host for live OGhidraMCP instances |
| `instances_use(port)` | Sets `current_instance_port` to `port`; all subsequent calls use the new base URL [src/ghidra_client.py:114-116]() |
| `instances_current()` | Returns the info dict for the currently selected port |

**Diagram: Instance discovery and switching flow**

```mermaid
sequenceDiagram
    participant CLI as "CLI / Bridge\n(src/bridge.py)"
    participant GC as "GhidraMCPClient\n(src/ghidra_client.py)"
    participant I1 as "Instance :8080"
    participant I2 as "Instance :8192"

    CLI->>GC: "instances_list()"
    GC->>I1: "GET /plugin-version"
    GC->>I2: "GET /plugin-version"
    GC-->>CLI: "active_instances = {8080: {...}, 8192: {...}}"

    CLI->>GC: "instances_use(port=8192)"
    GC->>GC: "current_instance_port = 8192"
    GC-->>CLI: "Switched"

    CLI->>GC: "list_functions()"
    GC->>GC: "_get_base_url() → http://localhost:8192"
    GC->>I2: "GET /list_functions"
```

Sources: [src/ghidra_client.py:62-117](), [src/ghidra_client.py:630-720]()

---

## Error Handling

`GhidraMCPClient` follows a "return errors as data" pattern rather than raising exceptions for network failures.

- `safe_get` catches all `Exception` instances and returns `["Request failed: <message>"]` [src/ghidra_client.py:149-151]().
- `safe_post` returns `"Request failed: <message>"` on error [src/ghidra_client.py:185-188]().
- Non-200 HTTP responses are returned as `"Error <status>: <body>"` [src/ghidra_client.py:147, 183]().
- The `Bridge` (`execute_command`) and individual methods that call `safe_get` check whether the first element of the returned list starts with `"Error"` to detect failures.

Sources: [src/ghidra_client.py:119-188]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [src/cag/__init__.py](src/cag/__init__.py)
- [src/session_utils.py](src/session_utils.py)
- [src/ui.py](src/ui.py)
- [src/user_prefs_store.py](src/user_prefs_store.py)
- [src/user_question.py](src/user_question.py)

</details>



This page covers the two user-facing interfaces in OGhidra: the Tkinter-based GUI (`OGhidraUI` class in `src/ui.py`) and the interactive CLI (driven from `main.py`). Both interfaces delegate all AI and tool execution work to the `Bridge` class; this page focuses on how the interfaces are structured and how they are used.

---

## Launching the Interfaces

OGhidra is launched from `main.py` using one of two flags:

| Flag | Interface launched |
|------|--------------------|
| `--ui` | Tkinter GUI (`OGhidraUI`) |
| `--interactive` | Interactive CLI loop |

```bash
python main.py --ui
python main.py --interactive
```

Sources: [main.py:44-46](), [main.py:165-171]()

---

## Tkinter GUI

The GUI is implemented in `src/ui.py` and uses the `ttkbootstrap` library on top of standard `tkinter`/`ttk`. The root widget is managed by the `OGhidraUI` class, which constructs and owns all sub-panels and dialog classes.

### Component Hierarchy

**Diagram: GUI class hierarchy in `src/ui.py`**

```mermaid
graph TD
    OGhidraUI["OGhidraUI\n(root window)"]

    LP["Left Panel\n(workflow & status)"]
    RP["Right Panel\n(interaction)"]
    MB["Menu Bar\n(File / Tools / Help)"]

    WD["WorkflowDiagram\n(Canvas, 4 stages)"]
    MIP["MemoryInfoPanel\n(CAG + RAG controls)"]
    RenameList["Renamed Functions List\n(Listbox)"]

    QI["Query Input Box\n(ttk.Entry)"]
    AR["AI Response Area\n(scrolledtext)"]
    CoT["Chain-of-Thought Display\n(scrolledtext)"]
    STB["Smart Tool Buttons\n(ttk.Button grid)"]

    SCD["ServerConfigDialog\n(Toplevel)"]
    SLD["SessionLoadDialog\n(Toplevel)"]

    OGhidraUI --> MB
    OGhidraUI --> LP
    OGhidraUI --> RP
    LP --> WD
    LP --> MIP
    LP --> RenameList
    RP --> QI
    RP --> AR
    RP --> CoT
    RP --> STB
    MB -->|"Tools > Server Configuration"| SCD
    MB -->|"File > Load Session"| SLD
```

Sources: [src/ui.py:756-1180]()

---

### WorkflowDiagram

`WorkflowDiagram` renders a `tk.Canvas` widget that visualizes the four agentic pipeline stages. The active stage is highlighted; all others are rendered in a muted idle color.

Stages (in order): `Planning` → `Execution` → `Analysis` → `Review`

`Bridge` updates the active stage by calling the `_ui_cot_callback` registered by the UI, which in turn calls `WorkflowDiagram.set_current_stage(stage)`. During bulk function vector loading, `set_rag_progress(current, total)` overlays a progress text below the stage bar.

Relevant methods in `WorkflowDiagram`:

| Method | Purpose |
|--------|---------|
| `set_current_stage(stage)` | Highlight a stage; pass `None` to reset |
| `set_rag_progress(current, total, active)` | Display RAG vector save progress |
| `complete_rag_stage()` | Clear RAG progress overlay |
| `get_widget()` | Return the underlying `tk.Canvas` |

Sources: [src/ui.py:1865-1990]()

---

### Bridge–UI Callback Wiring

`Bridge` exposes callback slots that the UI sets at startup. These allow the agentic loop running in a background thread to push updates to the UI safely.

**Diagram: Bridge callback slots and UI receivers**

```mermaid
graph LR
    Bridge["Bridge\n(src/bridge.py)"]

    cot["_ui_cot_callback\n(update_type, content)"]
    gate["_ui_gate_callback\n(ExecutionGate)"]
    question["_ui_question_callback\n(UserQuestion)"]

    CoTDisplay["CoT Display\n(OGhidraUI)"]
    WorkflowDiagram["WorkflowDiagram\n.set_current_stage()"]
    GateDialog["Gate Dialog\n(OGhidraUI)"]
    QuestionDialog["Question Dialog\n(OGhidraUI)"]

    Bridge -->|"_emit_cot()"| cot
    Bridge -->|"_emit_gate()"| gate
    Bridge --> question

    cot --> CoTDisplay
    cot --> WorkflowDiagram
    gate --> GateDialog
    question --> QuestionDialog
```

`_emit_cot` in `Bridge` is the central dispatch point. It accepts an `update_type` string (`'Cycle'`, `'Phase'`, `'Reasoning'`, `'Tool'`, `'Status'`, `'Gate'`, `'Memory'`) and a content string, prints to the terminal (unless suppressed), and invokes `_ui_cot_callback` if one is registered.

Sources: [src/bridge.py:364-389](), [src/bridge.py:200-214]()

---

### Smart Tool Buttons

The right panel contains a grid of pre-wired buttons that send fixed natural-language queries or trigger specific `Bridge` methods without requiring the user to type anything.

| Button Label | Operation |
|---|---|
| **Analyze Current Function** | Decompile + AI analysis of the function selected in Ghidra |
| **Rename Current Function** | AI-suggested rename for the currently selected function |
| **Rename All Functions** | Bulk rename loop over all functions (shows mode dialog: Full / Quick) |
| **Analyze Imports** | `list_imports` → AI analysis |
| **Analyze Strings** | `list_strings` → AI analysis |
| **Analyze Exports** | `list_exports` → AI analysis |
| **Generate Software Report** | Comprehensive report in MD / JSON / HTML format |
| **Load Vectors** | Build vector embedding store from analyzed functions |

Sources: [src/ui.py:1260-1320]()

---

### ServerConfigDialog

`ServerConfigDialog` is a `tk.Toplevel` modal dialog opened from **Tools → Server Configuration**. It allows switching between Ollama, Google Gemini, and custom OpenAI-compatible APIs.

**Diagram: ServerConfigDialog fields and config targets**

```mermaid
graph TD
    SCD["ServerConfigDialog\n(src/ui.py)"]

    PD["provider_var\n(StringVar: 'ollama', 'google', 'custom_api')"]
    OllamaF["ollama_frame\nbase_url, model,\nembedding_model"]
    ExtF["external_frame\nprovider, api_key,\nmodel, embedding_model"]
    CustomF["custom_api_frame\napi_url, api_key, model"]
    GhidraF["ghidra_frame\nbase_url"]

    BC["BridgeConfig\n(src/config.py)"]
    ENV[".env file\n(written by _update_env_file)"]

    SCD --> PD
    SCD --> OllamaF
    SCD --> ExtF
    SCD --> CustomF
    SCD --> GhidraF

    OllamaF -->|"config.ollama.*"| BC
    ExtF -->|"config.external.*"| BC
    CustomF -->|"config.custom_api.*"| BC
    GhidraF -->|"config.ghidra.*"| BC
    BC --> ENV

    SCD -->|"Test Connections button\n(_test_connections)"| Live["Live HTTP probe\n(/api/tags, /methods)"]
```

Key behaviors:
- **Provider Selection**: The provider dropdown switches visibility between configuration frames. [src/ui.py:106-125]()
- **Refresh Models**: Fetches available models from the Ollama `/api/tags` endpoint to repopulate dropdowns. [src/ui.py:315-345]()
- **Test Connections**: Runs HTTP probes against the configured URLs in a background thread. [src/ui.py:365-420]()
- **Persistence**: Writes changes to `BridgeConfig` and persists them to `.env`. [src/ui.py:430-460]()

Sources: [src/ui.py:63-468]()

---

### MemoryInfoPanel

`MemoryInfoPanel` renders live status for the CAG and RAG subsystems and exposes toggle controls directly in the left panel.

| Control | Function |
|---|---|
| **CAG status** | Shows enabled/disabled state for Cache-Augmented Generation |
| **Enable CAG** | Toggles `CAGManager` on/off via `cag_var` |
| **RAG status** | Shows vector store state and vector counts |
| **Vector controls** | Enable/disable and clear session vector embeddings |

Sources: [src/ui.py:1992-2026]()

---

## Interactive CLI

The interactive CLI is the alternative entry point, started with `--interactive`. It presents a `Query (or 'exit', 'help'...)` prompt and reads commands in a loop. Natural-language input that does not match a known command is passed directly to `Bridge.process_query()`.

### Available Commands

| Command | Arguments | Description |
|---|---|---|
| `health` | *(none)* | Check Ollama and GhidraMCP connectivity [main.py:64-73]() |
| `vector-store` | *(none)* | Inspect vector embedding counts and dimensions [main.py:118-150]() |
| `analyze-function` | `<name>` | Decompile and analyze a specific function [main.py:151-155]() |
| `enumerate-binary` | *(none)* | Run bulk renaming loop on the binary [main.py:156-157]() |
| `review-session` | *(none)* | Summarize current session history [main.py:158-160]() |
| `help` | *(none)* | Print command summary |
| `exit` / `quit` | *(none)* | Terminate the CLI loop [main.py:62-63]() |

### Example Session

```text
Ollama-GhidraMCP Bridge (Interactive Mode)
Default model: gemma2:27b

Query (or 'exit', 'help', 'health'...): health

=== Health Check ===
Ollama API: OK
GhidraMCP API: OK
====================

Query (or 'exit', 'help', 'health'...): analyze-function main
[Planning Phase: Create a plan for addressing the query]
...
```

Sources: [main.py:44-164]()

---

## Data Flow: Query Submission

**Diagram: Query lifecycle from UI to Bridge and back**

```mermaid
sequenceDiagram
    participant User
    participant OGhidraUI as "OGhidraUI / CLI"
    participant Thread as "background thread"
    participant Bridge as "Bridge.process_query()"
    participant CoT as "CoT Display / terminal"

    User->>OGhidraUI: "Submit query"
    OGhidraUI->>Thread: "spawn daemon thread"
    Thread->>Bridge: "process_query(user_query)"

    loop "Agentic loop"
        Bridge->>CoT: "_emit_cot(update_type, content)"
        Bridge->>Bridge: "execute_command(tool, params)"
    end

    Bridge-->>Thread: "final response string"
    Thread-->>OGhidraUI: "update AI response area"
    OGhidraUI-->>User: "Display response"
```

All query processing runs in a daemon thread to keep the Tkinter event loop responsive. The `_ui_cot_callback` registered by `OGhidraUI` is called from that thread; the callback must schedule UI updates on the main thread using `root.after()`.

Sources: [src/bridge.py:364-389](), [src/ui.py:1450-1480]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)
- [src/config.py](src/config.py)

</details>



This page is a complete reference for all configuration options in the OGhidra Python application. It covers the `BridgeConfig` Pydantic model hierarchy defined in [src/config.py](), the corresponding environment variables loaded from the `.env` file, and the `reload_llm_client` mechanism for applying runtime changes without restarting.

For guidance on *installing and first-run setup* of the `.env` file, see page [1.1](). For documentation on LLM provider selection (Ollama vs. Google Gemini), see page [3.4](). For the CAG and session memory feature flags, see pages [3.2]() and [3.3]().

---

## Configuration Architecture

All configuration is loaded at startup by `BridgeConfig`, a Pydantic `BaseSettings` model. It composes sub-configuration models for each external system, plus top-level fields controlling logging, LLM provider selection, and feature flags.

**Diagram: `BridgeConfig` sub-model hierarchy and consumer components**

```mermaid
graph TD
    env[".env file"]
    env -->|"pydantic_settings"| BridgeConfig["BridgeConfig\n(src/config.py)"]

    BridgeConfig --> OllamaConfig["OllamaConfig\n.ollama"]
    BridgeConfig --> GhidraMCPConfig["GhidraMCPConfig\n.ghidra"]
    BridgeConfig --> ExternalConfig["ExternalConfig\n.external"]
    BridgeConfig --> CustomAPIConfig["CustomAPIConfig\n.custom_api"]
    BridgeConfig --> top["Top-level fields\n.llm_provider\n.log_level\n.log_file"]

    OllamaConfig -->|"config=config.ollama"| OllamaClient["OllamaClient\n(src/ollama_client.py)"]
    ExternalConfig -->|"config=config.external"| ExternalClient["ExternalClient\n(src/external_client.py)"]
    GhidraMCPConfig -->|"config=config.ghidra"| GhidraMCPClient["GhidraMCPClient\n(src/ghidra_client.py)"]
    BridgeConfig -->|"Bridge.__init__"| Bridge["Bridge\n(src/bridge.py)"]
```

Sources: [src/config.py:28-280](), [src/bridge.py:66-225]()

---

**Diagram: `.env` variable-to-field mapping (selected critical paths)**

```mermaid
graph LR
    subgraph "OllamaConfig fields"
        OLLAMA_MODEL["OLLAMA_MODEL\n→ .model"]
        OLLAMA_BASE_URL["OLLAMA_BASE_URL\n→ .base_url"]
        CONTEXT_BUDGET["CONTEXT_BUDGET\n→ .context_budget"]
        EXECUTION_GATE_ENABLED["EXECUTION_GATE_ENABLED\n→ .execution_gate_enabled"]
        MAX_AGENTIC_CYCLES["MAX_AGENTIC_CYCLES\n→ .max_agentic_cycles"]
    end

    subgraph "GhidraMCPConfig fields"
        GHIDRA_BASE_URL["GHIDRA_BASE_URL\n→ .base_url"]
        GHIDRA_TIMEOUT["GHIDRA_TIMEOUT\n→ .timeout"]
    end

    subgraph "CustomAPIConfig fields"
        CUSTOM_API_URL["CUSTOM_API_URL\n→ .base_url"]
        CUSTOM_API_KEY["CUSTOM_API_KEY\n→ .api_key"]
        CUSTOM_API_MAX_TOKENS["CUSTOM_API_MAX_TOKENS\n→ .max_tokens"]
    end

    subgraph "BridgeConfig top-level"
        LLM_PROVIDER["LLM_PROVIDER\n→ .llm_provider"]
        CAG_ENABLED["CAG_ENABLED\n→ .cag_enabled"]
    end
```

Sources: [src/config.py:28-280](), [.env.example:9-170]()

---

## `OllamaConfig` Fields

Defined at [src/config.py:28-276](), consumed by `OllamaClient.__init__` at [src/ollama_client.py:147-191]().

### Connection

| Field | Env Variable | Default | Description |
|---|---|---|---|
| `base_url` | `OLLAMA_BASE_URL` | `http://localhost:11434` | Base URL of the Ollama HTTP API |
| `model` | `OLLAMA_MODEL` | `gemma3:27b` | Default LLM model name for generation |
| `embedding_model` | `OLLAMA_EMBEDDING_MODEL` | `nomic-embed-text` | Embedding model for RAG vector operations |
| `timeout` | `OLLAMA_TIMEOUT` | `120` | HTTP request timeout in seconds (1–600) |
| `request_delay` | `OLLAMA_REQUEST_DELAY` | `0.0` | Seconds to sleep before each request (rate limiting) |
| `max_retries` | `OLLAMA_MAX_RETRIES` | `3` | Retry attempts on 429/503/connection errors |

### Agentic Loop Control

| Field | Env Variable | Default | Constraints | Description |
|---|---|---|---|---|
| `max_execution_steps` | `MAX_EXECUTION_STEPS` | `10` | 1–50 | Max tool calls per execution phase (inner loop) |
| `execution_loop_enabled` | `EXECUTION_LOOP_ENABLED` | `true` | bool | Enable multi-tool execution per query |
| `max_agentic_cycles` | `MAX_AGENTIC_CYCLES` | `3` | 1–10 | Max Planning→Execution→Analysis cycles |
| `agentic_loop_enabled` | `AGENTIC_LOOP_ENABLED` | `true` | bool | Enable multi-cycle outer loop |

### Context Budget Management

These fields control how much of the LLM context window is reserved for tool results. All size limits scale proportionally with `CONTEXT_BUDGET`.

| Field | Env Variable | Default | Description |
|---|---|---|---|
| `context_budget` | `CONTEXT_BUDGET` | `80000` | Total context token budget (4000–2000000) |
| `context_budget_execution` | `CONTEXT_BUDGET_EXECUTION` | `0.5` | Fraction of budget for execution results (0.1–0.8) |
| `enable_result_summarization` | `ENABLE_RESULT_SUMMARIZATION` | `true` | Use LLM to summarize oversized results instead of truncating |
| `result_cache_enabled` | `RESULT_CACHE_ENABLED` | `true` | Cache full results and pass references to the AI |
| `tiered_context_enabled` | `TIERED_CONTEXT_ENABLED` | `true` | Use tiered context: full detail for recent steps, summaries for older |
| `max_detailed_steps` | `MAX_DETAILED_STEPS` | `10` | Steps kept at full detail (sliding window) |

### Execution Gate (Safety)

The `ExecutionGatekeeper` (at `src/execution_gate.py`) reads these fields from `OllamaConfig`.

| Field | Env Variable | Default | Description |
|---|---|---|---|
| `execution_gate_enabled` | `EXECUTION_GATE_ENABLED` | `true` | Master switch for execution gating |
| `gate_on_artifact` | `GATE_ON_ARTIFACT` | `true` | Pause when a critical artifact is found (IP, credential) |
| `gate_on_repetition` | `GATE_ON_REPETITION` | `true` | Pause on N identical consecutive tool calls (doom-loop) |
| `gate_repetition_threshold` | `GATE_REPETITION_THRESHOLD` | `3` | Number of identical calls before triggering (2–10) |

### LLM Interaction Logging

All logging fields are read by `OllamaClient.__init__` at [src/ollama_client.py:172-179]().

| Field | Env Variable | Default | Description |
|---|---|---|---|
| `llm_logging_enabled` | `LLM_LOGGING_ENABLED` | `true` | Master switch: log all LLM interactions to file |
| `llm_log_file` | `LLM_LOG_FILE` | `logs/llm_interactions.log` | Path to log file |
| `llm_log_format` | `LLM_LOG_FORMAT` | `json` | Log format: `json` or `text` |

Sources: [src/config.py:28-220](), [.env.example:79-165]()

---

## `GhidraMCPConfig` Fields

Consumed by `GhidraMCPClient.__init__` at [src/ghidra_client.py:23-65]().

| Field | Env Variable | Default | Description |
|---|---|---|---|
| `base_url` | `GHIDRA_BASE_URL` | `http://localhost:8080` | URL of the OGhidraMCP HTTP server |
| `timeout` | `GHIDRA_TIMEOUT` | `30` | HTTP request timeout in seconds |

Sources: [src/ghidra_client.py:23-65](), [.env.example:99-101]()

---

## `ExternalConfig` Fields

Consumed by `ExternalClient` when `LLM_PROVIDER=external`.

| Field | Env Variable | Default | Description |
|---|---|---|---|
| `provider` | `EXTERNAL_PROVIDER` | `google` | External provider name (e.g., `google`) |
| `api_key` | `EXTERNAL_API_KEY` | `""` | API key for the external provider |
| `model` | `EXTERNAL_MODEL` | `your-model-name` | Model identifier |

Sources: [src/config.py:222-235](), [.env.example:10-20]()

---

## `CustomAPIConfig` Fields

Used when `LLM_PROVIDER=custom_api` for OpenAI-compatible endpoints.

| Field | Env Variable | Default | Description |
|---|---|---|---|
| `base_url` | `CUSTOM_API_URL` | `""` | Endpoint URL |
| `api_key` | `CUSTOM_API_KEY` | `""` | API key |
| `max_tokens` | `CUSTOM_API_MAX_TOKENS` | `4096` | Output limit for the model |
| `adaptive_throttle_enabled` | `CUSTOM_API_ADAPTIVE_THROTTLE_ENABLED` | `true` | Auto-adjust delay on 429 errors |

Sources: [src/config.py:237-276](), [.env.example:32-67]()

---

## Runtime Reconfiguration via `reload_llm_client`

`Bridge.reload_llm_client` at [src/bridge.py:227-258]() allows the active LLM backend to be swapped at runtime without restarting the process. This is triggered by the GUI after saving settings.

**Diagram: `reload_llm_client` execution flow**

```mermaid
sequenceDiagram
    participant UI as "OGhidraUI\n(src/ui.py)"
    participant Dialog as "ServerConfigDialog\n._save()"
    participant Bridge as "Bridge\n.reload_llm_client()"
    participant OC as "OllamaClient / ExternalClient"

    UI->>Dialog: "User clicks Save"
    Dialog->>Dialog: "_update_env_file() — persist to .env"
    UI->>Bridge: "bridge.reload_llm_client()"
    Bridge->>Bridge: "Determine new provider type"
    alt "provider == custom_api"
        Bridge->>OC: "CustomAPIClient(config=config.custom_api)"
    else "provider == ollama"
        Bridge->>OC: "OllamaClient(config=config.ollama)"
    end
    Bridge->>Bridge: "Update client refs in sub-components"
```

Sources: [src/bridge.py:227-258](), [src/ui.py:375-430]()

After `reload_llm_client` returns, the following references are updated:
- `Bridge.ollama` — the active LLM client [src/bridge.py:246-250]()
- `Bridge.llm_config` — the active sub-config [src/bridge.py:252-256]()
- `GhidraMCPClient.ollama_client` — updated via `set_ollama_client` [src/bridge.py:257]()

The `_update_env_file` method at [src/ui.py:431-463]() reads the current `.env` file and updates matching `KEY=value` lines for persistence.

Sources: [src/bridge.py:227-258](), [src/ui.py:431-463]()

---

# Page: AI Features

# AI Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [src/cag/__init__.py](src/cag/__init__.py)
- [src/cag/manager.py](src/cag/manager.py)
- [src/session_utils.py](src/session_utils.py)

</details>



This page summarizes OGhidra's AI-specific subsystems: the three-phase agentic loop, Cache-Augmented Generation (CAG), session memory with vector search (RAG), LLM provider configuration, and supporting orchestration-safety systems. The `Bridge` class in `src/bridge.py` is the central coordinator of all of these.

For implementation details of the `Bridge` class itself, see [Bridge and Agentic Loop](#2.1). For `OllamaClient` internals, see [OllamaClient](#2.2). For the Ghidra HTTP endpoints the AI calls at runtime, see [HTTP API Reference](#4.2).

Child pages cover each AI feature in depth:
- [Multi-Phase Processing Pipeline](#3.1) — Detail the three-phase AI architecture: Planning, Execution, and Review.
- [Cache-Augmented Generation (CAG)](#3.2) — Explain the CAG system: Knowledge Cache, Session Cache, and token limits.
- [Session Memory and RAG](#3.3) — Document session history storage and vector embeddings via `OllamaClient.embed()`.
- [LLM Provider Configuration](#3.4) — Explain configuring local Ollama models and external providers like Google Gemini.
- [Malware Analysis and Security Workplans](#3.5) — Document specialized security analysis capabilities and malware pattern detection.

---

## Feature Overview

| Feature | Primary Code Entities | Key Config Flags | Detail |
|---|---|---|---|
| Multi-Phase Pipeline | `Bridge`, `OllamaClient.generate_with_phase()`, `ExecutionPhaseResults` | `agentic_loop_enabled`, `max_agentic_cycles` | [Multi-Phase Processing Pipeline](#3.1) |
| CAG | `CAGManager`, `GhidraKnowledgeCache` | `CAG_ENABLED`, `CAG_KNOWLEDGE_CACHE_ENABLED` | [Cache-Augmented Generation (CAG)](#3.2) |
| Session Memory / RAG | `MemoryManager`, `OllamaClient.embed()`, `SessionEmbedder` | `SESSION_HISTORY_ENABLED`, `SESSION_HISTORY_USE_VECTOR_EMBEDDINGS` | [Session Memory and RAG](#3.3) |
| LLM Providers | `OllamaClient`, `ExternalClient` | `LLM_PROVIDER`, `EXTERNAL_API_KEY`, `OLLAMA_MODEL` | [LLM Provider Configuration](#3.4) |
| Security Analysis | `CoverageTracker`, `LeadTracker`, `malware_patterns.py` | (Internal/Workplans) | [Malware Analysis and Security Workplans](#3.5) |
| Execution Gating | `ExecutionGatekeeper`, `ExecutionGate` | `execution_gate_enabled`, `gate_on_artifact` | §below |
| Context Management | `ContextManager` | `CONTEXT_BUDGET`, `tiered_context_enabled` | §below |
| Session Compaction | `SessionCompactor` | `compaction_enabled`, `compaction_threshold` | §below |

---

## AI Component Architecture

The diagram below maps high-level AI feature names to the specific Python classes and files that implement them.

**Diagram: AI Feature Components — Natural Language Concepts to Code Entities**

```mermaid
graph TD
    Bridge["Bridge (src/bridge.py)"]
    OllamaClient["OllamaClient (src/ollama_client.py)"]
    CAGManager["CAGManager (src/cag/manager.py)"]
    ContextManager["ContextManager (src/context_manager.py)"]
    SessionCompactor["SessionCompactor (src/session_compactor.py)"]
    MemoryManager["MemoryManager (src/memory_manager.py)"]
    ExecutionGatekeeper["ExecutionGatekeeper (src/execution_gate.py)"]
    LeadTracker["LeadTracker (src/lead_tracker.py)"]
    CoverageTracker["CoverageTracker (src/coverage_tracker.py)"]
    SessionEmbedder["SessionEmbedder (src/session_utils.py)"]

    Bridge -->|"LLM calls"| OllamaClient
    Bridge -->|"prompt augmentation"| CAGManager
    Bridge -->|"result sizing"| ContextManager
    Bridge -->|"context pruning"| SessionCompactor
    Bridge -->|"state management"| MemoryManager
    Bridge -->|"loop safety"| ExecutionGatekeeper
    Bridge -->|"investigation queue"| LeadTracker
    Bridge -->|"security checklist"| CoverageTracker
    CAGManager -->|"embeddings"| SessionEmbedder
    MemoryManager -->|"vector search"| SessionEmbedder
```

Sources: [src/bridge.py:16-16](), [src/cag/manager.py:18-24](), [src/session_utils.py:19-25](), [src/execution_gate.py:1-10](), [src/lead_tracker.py:1-10](), [src/coverage_tracker.py:1-10]()

---

## Multi-Phase Processing Pipeline

Each user query is processed in three sequential AI phases. This separation prevents hallucination: the LLM plans *what* to do, tools execute deterministically, and the LLM then synthesizes *only* verified results.

| Phase | LLM Call | Produces |
|---|---|---|
| Planning | `generate_with_phase(..., phase='planning')` | Ordered list of tool calls |
| Execution | `execute_command()` (no LLM) | `ExecutionPhaseResults` with tool results |
| Review | `generate_with_phase(..., phase='review')` | Final synthesized response |

Phase-specific behavior is driven by `Bridge._build_structured_prompt()` and passed to `OllamaClient.generate_with_phase()`.

**Diagram: Three-Phase Pipeline — Method-Level Data Flow**

```mermaid
sequenceDiagram
    participant UI as "OGhidraUI or CLI"
    participant Bridge as "Bridge"
    participant LLM as "OllamaClient"
    participant CAGMgr as "CAGManager"
    participant Ghidra as "GhidraMCPClient"

    UI->>Bridge: process_query(user_query)
    Bridge->>CAGMgr: enhance_prompt(query)
    CAGMgr-->>Bridge: Augmented Context
    Note over Bridge,LLM: Phase 1 — Planning
    Bridge->>LLM: generate_with_phase(phase='planning')
    LLM-->>Bridge: Tool List
    loop execute_command()
        Bridge->>Ghidra: HTTP call (decompile, etc.)
        Ghidra-->>Bridge: tool result
    end
    Note over Bridge,LLM: Phase 3 — Review
    Bridge->>LLM: generate_with_phase(phase='review')
    LLM-->>Bridge: synthesized final response
    Bridge-->>UI: response + CoT trace
```

For details, see [Multi-Phase Processing Pipeline](#3.1).

Sources: [main.py:25-30](), [src/cag/manager.py:80-91](), [src/ollama_client.py:407-431]()

---

## Cache-Augmented Generation (CAG)

CAG injects structured context directly into LLM prompts before each query. The `CAGManager` (in `src/cag/manager.py`) orchestrates this by selecting relevant snippets from the knowledge base and malware pattern library.

| Cache Type | Contents | Source |
|---|---|---|
| Knowledge Cache | Pre-loaded signatures, patterns, rules | `GhidraKnowledgeCache` |
| Pattern Alerts | Malware evasion/injection detections | `malware_patterns.py` |

The `CAGManager.enhance_prompt()` method [src/cag/manager.py:80-166]() handles token allocation per phase (e.g., 40% for planning, 50% for analysis).

For details, see [Cache-Augmented Generation (CAG)](#3.2).

Sources: [src/cag/manager.py:112-119](), [src/cag/manager.py:13-13](), [src/cag/__init__.py:8-12]()

---

## Session Memory and RAG

OGhidra uses `MemoryManager` and `SessionEmbedder` to maintain a searchable history of analysis.

- **Vector Search**: When `SESSION_HISTORY_USE_VECTOR_EMBEDDINGS` is enabled, `SessionEmbedder.embed_session()` [src/session_utils.py:75-110]() generates embeddings for `SessionRecord` objects using models like `nomic-embed-text`.
- **Semantic Retrieval**: Past tool results and summaries are retrieved based on cosine similarity to the current query.
- **Health Monitoring**: Vector store status (vector count, dimension) can be inspected via the `health` or `vector-store` commands in the CLI [main.py:75-116]().

For details, see [Session Memory and RAG](#3.3).

Sources: [src/session_utils.py:27-36](), [src/session_utils.py:75-110](), [main.py:118-150]()

---

## LLM Provider Configuration

The active LLM provider is selected at `Bridge` initialization.

| Provider | Configuration | Key Class |
|---|---|---|
| Local Ollama | `LLM_PROVIDER=ollama` | `OllamaClient` |
| External (Gemini) | `LLM_PROVIDER=external` | `ExternalClient` |

Users can pull specific models via the CLI (e.g., `ollama pull gemma3:27b`) as noted in the [README.md:152-161]().

For details, see [LLM Provider Configuration](#3.4).

Sources: [README.md:182-209](), [src/ollama_client.py:261-284]()

---

## Orchestration and Safety Systems

### Execution Gating
`ExecutionGatekeeper` is checked after tool calls to prevent infinite loops or redundant operations. It returns an `ExecutionGate` with signals like `CONTINUE`, `PAUSE`, or `ABORT`.
Sources: [src/execution_gate.py:1-10]()

### Context Manager and Session Compaction
`ContextManager` controls how tool results are presented to the LLM. When the `CONTEXT_BUDGET` is reached, `SessionCompactor` prunes or summarizes history to maintain performance.
Sources: [src/context_manager.py:1-10](), [src/session_compactor.py:1-10]()

### Malware Analysis and Security Workplans
OGhidra includes specialized logic for detecting PEB Walking, API Hashing, and Process Injection via the `malware_patterns` library.
Sources: [src/cag/manager.py:13-13](), [README.md:25-25]()

For details, see [Malware Analysis and Security Workplans](#3.5).

---

# Page: Multi-Phase Processing Pipeline

# Multi-Phase Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java](OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java)
- [src/bridge.py](src/bridge.py)
- [src/context_manager.py](src/context_manager.py)
- [src/coverage_tracker.py](src/coverage_tracker.py)
- [tests/test_coverage_tracker.py](tests/test_coverage_tracker.py)

</details>



## Purpose and Scope

This page describes the multi-phase AI processing pipeline that drives OGhidra's agentic reverse engineering workflows. It covers how a single user query is decomposed into a structured planning, execution, and analysis loop; how tools are dispatched to Ghidra; and how safety mechanisms prevent runaway or hallucinating agents.

For configuration of the LLM providers powering each phase, see [LLM Provider Configuration](#3.4). For how cached knowledge is injected into phase prompts, see [Cache-Augmented Generation (CAG)](#3.2). For session memory and RAG retrieval used during planning, see [Session Memory and RAG](#3.3).

---

## Architecture Overview

The pipeline is orchestrated by the `Bridge` class in [src/bridge.py]() and driven through the `OllamaClient` (or `ExternalClient`) for LLM calls and `GhidraMCPClient` for Ghidra tool calls.

**Diagram: Multi-Phase Pipeline — Sequence with Code Entities**

```mermaid
sequenceDiagram
    participant User
    participant Bridge as "Bridge (src/bridge.py)"
    participant CM as "ContextManager (src/context_manager.py)"
    participant CAG as "CAGManager (src/cag.py)"
    participant LLM as "OllamaClient.generate_with_phase()"
    participant EG as "ExecutionGatekeeper (src/execution_gate.py)"
    participant LT as "LeadTracker (src/lead_tracker.py)"
    participant Ghidra as "GhidraMCPClient (src/ghidra_client.py)"
    participant EPR as "ExecutionPhaseResults"

    User->>Bridge: "process_query(user_query)"

    loop "Outer Agentic Loop (max_agent_steps)"

        rect rgb(230, 230, 230)
            Note over Bridge,LLM: "Phase: planning"
            Bridge->>CAG: "get_context_for_phase('planning')"
            CAG-->>Bridge: "CAGContext"
            Bridge->>Bridge: "_build_structured_prompt(phase='planning')"
            Bridge->>LLM: "generate_with_phase(prompt, phase='planning')"
            LLM-->>Bridge: "Multi-step plan + tool list"
            Bridge->>LT: "add_leads(plan_steps)"
        end

        rect rgb(210, 210, 210)
            Note over Bridge,Ghidra: "Phase: execution (max_execution_steps)"
            loop "Inner Execution Loop"
                Bridge->>EG: "check_gate(tool_name, result)"
                EG-->>Bridge: "ExecutionSignal (CONTINUE / PAUSE / ABORT)"
                alt "CONTINUE"
                    Bridge->>Bridge: "execute_command(tool_name, params)"
                    Bridge->>Ghidra: "HTTP call (e.g. decompile_function, list_imports)"
                    Ghidra-->>Bridge: "Tool result"
                    Bridge->>CM: "process_result(tool_name, result)"
                    CM-->>Bridge: "Formatted/summarized result"
                    Bridge->>EPR: "add_execution(ToolExecution)"
                else "PAUSE"
                    Bridge-->>User: "_emit_gate(ExecutionGate)"
                end
            end
        end

        rect rgb(190, 190, 190)
            Note over Bridge,LLM: "Phase: analysis"
            Bridge->>LLM: "generate_with_phase(EPR.format_for_analysis(), phase='analysis')"
            LLM-->>Bridge: "CycleConclusions (findings, gaps, next_steps)"
        end

        Bridge->>Bridge: "Evaluate: goal_achieved?"
        alt "goal achieved or max_agent_steps reached"
            Bridge->>LLM: "generate_with_phase(results, phase='review')"
            LLM-->>Bridge: "Final synthesized response"
        end
    end

    Bridge-->>User: "Final response + CoT trace"
```

Sources: [src/bridge.py:72-146](), [src/bridge.py:364-383](), [src/context_manager.py:186-210](), [src/models/memory.py:24-33]()

---

## The Agentic Loop Structure

The pipeline has two nested loops:

| Loop | Config Field | Default | Purpose |
|------|-------------|---------|---------|
| **Outer** — full Planning→Execution→Analysis cycles | `max_agent_steps` | 5 | Re-plan when investigation gaps remain |
| **Inner** — tool executions per Execution phase | `max_execution_steps` | 10 | Execute the current plan's tool calls |

Both loops can be disabled independently via configuration flags. The `Bridge` tracks the current state using `self.current_loop_number` and `self.current_workflow_stage`.

**Diagram: Loop Nesting and Code Entities**

```mermaid
graph TD
    PQ["process_query()"] --> OL["Outer Agentic Loop\nmax_agent_steps"]
    OL --> PL["Phase: planning\n_build_structured_prompt(phase='planning')"]
    PL --> LLM1["OllamaClient.generate_with_phase()\nmodel_map['planning']"]
    LLM1 --> IL["Phase: execution\nInner Loop\nmax_execution_steps"]
    IL --> EC["execute_command(tool_name, params)"]
    EC --> GC["GhidraMCPClient\nHTTP calls"]
    GC --> EPR["ExecutionPhaseResults\nadd_execution(ToolExecution)"]
    EPR --> IL
    IL --> AN["Phase: analysis\n_build_structured_prompt(phase='analysis')"]
    AN --> LLM2["OllamaClient.generate_with_phase()\nmodel_map['analysis']"]
    LLM2 --> CC["CycleConclusions\nkey_findings, investigation_gaps"]
    CC --> EVAL{"goal_achieved?"}
    EVAL -->|"No, steps left"| OL
    EVAL -->|"Yes or limit reached"| RV["Phase: review\n_build_structured_prompt(phase='review')"]
    RV --> LLM3["OllamaClient.generate_with_phase()"]
    LLM3 --> RESP["Final Response"]
```

Sources: [src/bridge.py:73-101](), [src/bridge.py:133-146](), [src/models/memory.py:24-33]()

---

## Phase 1: Planning

### Prompt Construction

The `Bridge._build_structured_prompt()` method assembles a structured prompt for the planning phase:

- **System prompt**: Role definition, available tool list (derived from `ai_ghidra_capabilities.txt`), and phase-specific instructions.
- **User prompt**: Includes the current user goal, `AnalysisState` (what has already been done), CAG context from `CAGManager`, and relevant session history.

### Output

The LLM returns a multi-step investigation plan. This plan is stored in the `Bridge` state. The `LeadTracker` [src/lead_tracker.py:1-20]() ingests these as investigation leads with priority ordering to ensure high-value targets (like entry points or crypto functions) are analyzed first.

### Model Selection

If `model_map["planning"]` is non-empty in the configuration, `OllamaClient.generate_with_phase()` routes the planning prompt to a dedicated model. Otherwise the default model is used.

---

## Phase 2: Execution

### Inner Loop Mechanics

During execution, `Bridge.execute_command()` is called in a loop for each tool the plan specifies. Each call:

1. Checks `ExecutionGatekeeper` [src/execution_gate.py]() for safety signals.
2. Dispatches the tool call to `GhidraMCPClient` [src/ghidra_client.py]().
3. Passes the raw result to `ContextManager.process_result()` [src/context_manager.py:210-230]() for summarization or caching.
4. Records the result in `ExecutionPhaseResults.add_execution(ToolExecution)` [src/models/memory.py:268-270]().
5. Emits a chain-of-thought update via `Bridge._emit_cot()` [src/bridge.py:364-383]().

### ToolExecution Model

Each executed step is recorded as a `ToolExecution` Pydantic model [src/models/memory.py:66-85]():

| Field | Description |
|-------|-------------|
| `tool_name` | Name of the Ghidra tool invoked |
| `parameters` | Dict of parameter name→value |
| `result` | Raw or summarized output |
| `success` | Whether the call succeeded |
| `reasoning` | Optional LLM reasoning about why this tool was chosen |
| `timestamp` | Execution time |

### Deduplication and Repetition

The `Bridge` maintains a set of executed tools to prevent redundant calls. If a tool call with identical parameters has already been executed, it is skipped or handled according to the `gate_on_repetition` policy in `ExecutionGatekeeper`.

---

## Phase 3: Analysis and Review

### Analysis Phase

At the end of the execution inner loop, all `ToolExecution` records are assembled into a structured prompt. The `ContextManager` [src/context_manager.py:1-10]() applies tiered formatting:

- **Current loop results**: Full detail, up to `current_loop_max_chars` [src/bridge.py:143]().
- **Previous loop results**: Summarized, up to `prev_loop_max_chars` [src/bridge.py:144]().
- **Older loop results**: Minimal references, up to `older_loop_max_chars` [src/bridge.py:145]().

The LLM output is parsed into `CycleConclusions`, containing key findings, investigation gaps, and recommended next steps.

### Review Phase

Once the goal is achieved or cycles are exhausted, a final Review phase runs. This phase synthesizes all findings into a final human-readable response, ensuring all parts of the original query were addressed.

---

## Safety and Anti-Hallucination Mechanisms

**Diagram: Safety Layers in the Execution Loop**

```mermaid
graph LR
    EC["execute_command()"] --> EG["ExecutionGatekeeper\nsrc/execution_gate.py"]
    EG --> GA["gate_on_artifact\ndetects IP/credential strings"]
    EG --> GR["gate_on_repetition\ndoom-loop detection"]
    EG --> GH["gate_on_high_risk_tool\ndestructive ops"]
    GA --> SIG["ExecutionSignal\n.CONTINUE / .PAUSE / .ABORT"]
    GR --> SIG
    GH --> SIG
    SIG -->|"PAUSE"| EGT["ExecutionGate\nreason, trigger, context"]
    EGT --> CB["_emit_gate()\n→ UI Callback"]
    SIG -->|"CONTINUE"| TOOL["GhidraMCPClient tool call"]
```

Sources: [src/execution_gate.py:1-30](), [src/models/memory.py:420-448](), [src/bridge.py:385-389]()

### Coverage Tracker

The `CoverageTracker` [src/coverage_tracker.py:87-94]() maintains a `DEFAULT_CHECKLIST` [src/coverage_tracker.py:36-84]() of security investigation areas (e.g., `process_creation`, `crypto_operations`). It automatically marks areas as covered by scanning tool results for relevant APIs or strings via `auto_mark_from_result()` [src/coverage_tracker.py:125-167]().

### Context Budget Management

The `ContextBudget` class [src/context_manager.py:186-210]() enforces limits to prevent prompt overflow:
- **Result Cache**: `ResultCache` [src/context_manager.py:59-70]() stores full tool outputs and provides excerpts or summaries via `CachedResult.get_display_content()` [src/context_manager.py:47-56]().
- **Prioritization**: `ResultPriority` [src/context_manager.py:23-29]() ensures critical data like decompiled code is preserved over verbose lists.

Sources: [src/context_manager.py:23-56](), [src/context_manager.py:59-116](), [src/coverage_tracker.py:36-84](), [src/coverage_tracker.py:125-167]()

---

# Page: Cache-Augmented Generation (CAG)

# Cache-Augmented Generation (CAG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [src/cag/__init__.py](src/cag/__init__.py)
- [src/cag/knowledge/common_workflows.json](src/cag/knowledge/common_workflows.json)
- [src/cag/knowledge/function_signatures.json](src/cag/knowledge/function_signatures.json)
- [src/cag/knowledge_cache.py](src/cag/knowledge_cache.py)
- [src/cag/manager.py](src/cag/manager.py)
- [src/cag/vector_store.py](src/cag/vector_store.py)
- [src/session_utils.py](src/session_utils.py)

</details>



This page describes the Cache-Augmented Generation (CAG) subsystem: what it caches, how cached content is selected and injected into LLM prompts, and how to configure it.

For how CAG fits into the broader three-phase agentic loop (Planning → Execution → Review), see page [3.1](). For the session memory and vector-search system that also contributes context to prompts, see page [3.3]().

---

## What CAG Does

CAG is a prompt-enrichment mechanism. Before each LLM call, the `CAGManager` selects relevant pre-built context and appends it to the prompt. This allows the model to reason about Ghidra tool syntax, domain knowledge, and prior findings without re-deriving them from scratch each turn.

The system distinguishes between **Knowledge Cache** (static/domain knowledge) and **Session Cache** (dynamic analysis state).

| Cache Type | Source | Contains |
|---|---|---|
| **Knowledge Cache** | `src/cag/knowledge/*.json` | Function signatures, binary patterns, analysis rules, and common workflows. |
| **Session Cache** | `AnalysisState` in `src/models/memory.py` | Decompiled function output, rename history, and tool results from the current session. |
| **Malware Patterns** | `src/cag/malware_patterns.py` | Heuristics for PEB walking, API hashing, and anti-debugging. |

Sources: [src/cag/manager.py:80-108](), [src/cag/knowledge_cache.py:53-74](), [src/models/memory.py:88-119]()

---

## Architecture

The following diagram shows the components involved and how they are connected. The `CAGManager` serves as the orchestrator, integrating the `GhidraKnowledgeCache` and the `MemoryManager`.

**CAG Component Relationships**

```mermaid
graph TD
    Bridge["Bridge (src/bridge.py)"]
    CAGMgr["CAGManager (src/cag/manager.py)"]
    KCache["GhidraKnowledgeCache (src/cag/knowledge_cache.py)"]
    VStore["SimpleVectorStore (src/cag/vector_store.py)"]
    MemMgr["MemoryManager (src/memory_manager.py)"]
    Session["SessionMemory (src/models/memory.py)"]
    
    Bridge -->|"initializes"| CAGMgr
    CAGMgr -->|"manages"| KCache
    CAGMgr -->|"uses"| VStore
    CAGMgr -->|"wraps"| MemMgr
    CAGMgr -->|"references"| Session
    
    KCache -.->|"loads"| JSON["Knowledge JSONs (src/cag/knowledge/)"]
    VStore -.->|"uses"| Ollama["Ollama Embeddings"]
```

Sources: [src/cag/manager.py:18-67](), [src/cag/knowledge_cache.py:76-155](), [src/bridge.py:149-163]()

---

## Cache Types

### Knowledge Cache

The Knowledge Cache is populated from JSON files in `src/cag/knowledge/`. This data is indexed and can be retrieved via keyword matching or semantic search.

*   **Function Signatures**: Detailed descriptions of Ghidra tools (e.g., `decompile_function`, `list_imports`) including parameters and return types [src/cag/knowledge/function_signatures.json:1-171]().
*   **Common Workflows**: Step-by-step guides for reverse engineering tasks like "identifying crypto functions" or "reversing an algorithm" [src/cag/knowledge/common_workflows.json:1-13]().
*   **Binary Patterns & Rules**: Heuristics for recognizing code constructs [src/cag/knowledge_cache.py:31-51]().

The `GhidraKnowledgeCache` class handles preloading these files and formatting them for prompt injection [src/cag/knowledge_cache.py:157-186]().

### Session Cache

The Session Cache is built from `AnalysisState.cached_results`, stored in `SessionMemory.analysis_state`. It accumulates over the lifetime of a session.

| Field | Type | Tracks |
|---|---|---|
| `functions_decompiled` | `Set[str]` | Function names already decompiled |
| `functions_renamed` | `Dict[str, str]` | Old name → new name mappings |
| `cached_results` | `Dict[str, Any]` | Raw tool results keyed by command signature |

Sources: [src/models/memory.py:88-119](), [src/models/memory.py:455-534]()

---

## Prompt Injection Flow

The `CAGManager.enhance_prompt()` function is the primary entry point for generating context. It prioritizes information in the following order:
1.  **Malware Pattern Alerts**: Highest priority; prepended if matches are found [src/cag/manager.py:97-108]().
2.  **Relevant Knowledge**: Retrieved from the `vector_store` using either semantic or hybrid (keyword + semantic) search [src/cag/manager.py:110-166]().
3.  **Session Context**: Summaries of recent activity from `SessionMemory` [src/cag/manager.py:168-185]().

**Prompt Construction Sequence**

```mermaid
sequenceDiagram
    participant B as Bridge
    participant CM as CAGManager
    participant VS as SimpleVectorStore
    participant KC as GhidraKnowledgeCache

    B->>CM: enhance_prompt(query, phase, token_limit)
    
    Note over CM: Check Malware Patterns
    
    CM->>VS: search_hybrid(query)
    VS->>B: get_embeddings(query)
    B-->>VS: vector
    VS-->>CM: relevant_docs
    
    Note over CM: Format Knowledge Section
    
    CM->>KC: get_relevant_function_info(query)
    KC-->>CM: formatted_text
    
    CM-->>B: enhanced_context_string
```

Sources: [src/cag/manager.py:80-185](), [src/cag/vector_store.py:122-161]()

### Token Limit Configuration

CAG context is constrained by `CAG_TOKEN_LIMIT` (default: 2000). The `CAGManager` dynamically allocates this budget based on the current phase:
*   **Planning**: 40% of limit.
*   **Execution**: 30% of limit.
*   **Analysis**: 50% of limit.

Sources: [src/cag/manager.py:112-119]()

---

## Configuration

CAG is configured through environment variables read by `BridgeConfig`.

| `.env` Variable | Default | Description |
|---|---|---|
| `CAG_ENABLED` | `true` | Master switch for the CAG system [src/config.py:237](). |
| `CAG_KNOWLEDGE_CACHE_ENABLED` | `true` | Enables loading and injecting the Knowledge Cache [src/cag/manager.py:38](). |
| `CAG_TOKEN_LIMIT` | `2000` | Maximum tokens for CAG injection [src/cag/manager.py:80](). |
| `KNOWLEDGE_BASE_DIR` | `"knowledge_base"` | Directory for custom knowledge files [src/cag/manager.py:39](). |

Sources: [src/config.py:236-237](), [src/cag/manager.py:34-40]()

---

## Implementation Details

### Vector Store and Hybrid Search
The system uses `SimpleVectorStore` (in `src/cag/vector_store.py`) to manage document embeddings. If `faiss` is installed, it uses it for fast L2-normalized search; otherwise, it falls back to brute-force cosine similarity using `numpy` [src/cag/vector_store.py:76-100]().

The **Hybrid Search** feature combines:
1.  **Keyword Search**: A "grep-style" term frequency (TF) match [src/cag/vector_store.py:163-203]().
2.  **Semantic Search**: Vector similarity via Ollama embeddings [src/cag/vector_store.py:48-74]().

Results are merged and re-ranked using a configurable `keyword_weight` (default 0.4) [src/cag/vector_store.py:205-230]().

### Malware Pattern Detection
The `CAGManager` integrates with `src/cag/malware_patterns.py` to perform proactive scans. If patterns like "PEB Walking" or "Anti-Debugging" are detected in the current analysis context, an alert is injected into the very top of the next LLM prompt to ensure immediate model attention.

Sources: [src/cag/manager.py:95-108](), [src/cag/malware_patterns.py:13-30]()

---

## Relationship to Other AI Features

| Feature | Module | Provides to LLM |
|---|---|---|
| **CAG** | `src/cag/manager.py` | Tool syntax, domain knowledge, malware alerts, and session state. |
| **Session Memory / RAG** | `src/memory_manager.py` | Long-term retrieval of past session summaries via vector store. |
| **Multi-Phase Pipeline** | `src/bridge.py` | The structural loop (Planning → Execution → Review). |

CAG provides **contextual guidance** (how to use tools and what is currently known), while RAG provides **historical recall** (what was done in previous sessions).

Sources: [src/bridge.py:126-165](), [src/cag/manager.py:41-48]()

---

# Page: Session Memory and RAG

# Session Memory and RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [src/active_session.py](src/active_session.py)
- [src/cag/__init__.py](src/cag/__init__.py)
- [src/cag/malware_patterns.py](src/cag/malware_patterns.py)
- [src/enhanced_session_manager.py](src/enhanced_session_manager.py)
- [src/memory_manager.py](src/memory_manager.py)
- [src/memory_models.py](src/memory_models.py)
- [src/models/memory.py](src/models/memory.py)
- [src/rag_document_builder.py](src/rag_document_builder.py)
- [src/result_compactor.py](src/result_compactor.py)
- [src/session_store.py](src/session_store.py)
- [src/session_utils.py](src/session_utils.py)
- [src/vector_store.py](src/vector_store.py)

</details>



This page covers the session memory system in OGhidra: how conversation history is structured and stored, how vector embeddings are generated via `OllamaClient.embed()`, and how semantic search (Retrieval-Augmented Generation, RAG) retrieves relevant past analysis to inform the agentic loop.

---

## Overview

The session memory system serves two primary functions:

1.  **Conversational State Management**: Tracking user queries, AI plans, tool calls, and results within the current session.
2.  **Semantic Context Retrieval (RAG)**: Encoding past findings into dense vectors to allow the LLM to "remember" relevant information from earlier in the analysis or from previous sessions.

The system is composed of Pydantic models for data structure [src/memory_models.py:1-84](), a persistence layer for long-term storage [src/session_store.py:1-54](), and an active manager that coordinates with the `Bridge` [src/memory_manager.py:21-190]().

---

## Data Models

OGhidra uses structured Pydantic models to ensure type safety and consistent serialization of session data.

**Session Data Model Hierarchy:**

```mermaid
classDiagram
    class SessionRecord {
        +session_id: str
        +start_time: datetime
        +end_time: datetime
        +user_task_description: str
        +tool_calls: List~ToolCallRecord~
        +outcome: str
        +outcome_reason: str
        +session_summary: str
        +duration()
        +is_active()
    }

    class ToolCallRecord {
        +tool_name: str
        +parameters: Dict
        +timestamp: datetime
        +status: str
        +result_preview: str
    }

    class ConversationMessage {
        +role: MessageRole
        +content: str
        +timestamp: datetime
        +metadata: Dict
        +format_for_prompt()
    }

    class AnalysisState {
        +functions_decompiled: Set~str~
        +functions_renamed: Dict~str,str~
        +functions_analyzed: Set~str~
        +comments_added: Dict~str,str~
        +cached_results: Dict
        +format_for_prompt()
    }

    SessionRecord "1" --* "*" ToolCallRecord : tracks
    AnalysisState "1" --o "1" StructuredPrompt : context
    ConversationMessage "1" --* "1" StructuredPrompt : history
```

Sources: [src/memory_models.py:12-84](), [src/models/memory.py:33-157]()

### Key Classes

*   **`SessionRecord`**: The top-level container for a complete analysis session, including the user's task, all tool interactions, and the final outcome [src/memory_models.py:34-84]().
*   **`ToolCallRecord`**: A granular record of a specific tool execution, storing parameters and a `result_preview` for context [src/memory_models.py:12-31]().
*   **`AnalysisState`**: A specialized model that tracks Ghidra-specific state, such as which functions have been renamed or analyzed [src/models/memory.py:91-132]().

---

## Session Management and Persistence

The `MemoryManager` orchestrates the lifecycle of a session. It integrates `ActiveSessionManager` for the current live session and `SessionHistoryStore` for disk persistence.

**Session Lifecycle Data Flow:**

```mermaid
flowchart TD
    subgraph "Active Session Space"
        ASM["ActiveSessionManager"]
        SR["Current SessionRecord"]
    end

    subgraph "Storage Space"
        SHS["SessionHistoryStore"]
        JSONL[("session_history.jsonl")]
        SVS["SimpleVectorStore"]
        VDB[("Vector DB Files")]
    end

    ASM -- "manages" --> SR
    SR -- "save_session()" --> SHS
    SHS -- "append" --> JSONL
    SR -- "embed_session()" --> SVS
    SVS -- "persist" --> VDB
```

Sources: [src/memory_manager.py:21-60](), [src/active_session.py:12-136](), [src/session_store.py:13-54]()

### Session Persistence
Sessions are stored in a JSONL (JSON Lines) format at the path specified by `SESSION_HISTORY_STORAGE_PATH` [src/session_store.py:13-29](). This allows for efficient appending of new sessions without rewriting the entire history.

---

## Vector Embeddings and RAG

When `SESSION_HISTORY_USE_VECTOR_EMBEDDINGS` is enabled, OGhidra performs semantic search over past sessions.

### Embedding Generation
The `SessionEmbedder` converts a `SessionRecord` into a searchable vector. It constructs a text representation containing the task, tools used, and the summary [src/session_utils.py:38-73]().

**Embedding Process:**
1.  **Text Construction**: Summarizes the session into a structured text block.
2.  **Ollama Request**: Calls `Bridge.get_embeddings()` (which utilizes `OllamaClient.embed()`) [src/session_utils.py:85-97]().
3.  **Chunking & Averaging**: If the text is too long (exceeding `SAFE_EMBEDDING_CHARS`), `OllamaClient` chunks the text, generates multiple vectors, and averages them [src/ollama_client.py:32-134]().
4.  **Normalization**: The final vector is normalized to unit length for cosine similarity [src/session_utils.py:92-94]().

### Semantic Search
When a user submits a query, the `MemoryManager` generates a query embedding and retrieves the `top_k` most similar sessions from the `SimpleVectorStore` [src/memory_manager.py:157-190](). These results are injected into the LLM prompt as "Relevant Past Experience" [src/models/memory.py:134-158]().

---

## Configuration Flags

The behavior of the session and RAG system is controlled by `BridgeConfig` (via `.env`) [src/config.py:75-104]():

| Flag | Default | Description |
| :--- | :--- | :--- |
| `SESSION_HISTORY_ENABLED` | `True` | If false, no session data is recorded or stored. |
| `SESSION_HISTORY_USE_VECTOR_EMBEDDINGS` | `True` | Enables RAG capabilities via vector search. |
| `SESSION_HISTORY_AUTO_SUMMARIZE` | `True` | Triggers LLM summarization at the end of a session. |
| `SESSION_HISTORY_STORAGE_PATH` | `session_history.jsonl` | File path for session JSON records. |
| `SESSION_HISTORY_VECTOR_DB_PATH` | `vector_db` | Directory for vector store persistence. |

Sources: [src/config.py:75-104](), [src/memory_manager.py:37-53]()

---

## Implementation Detail: Result Compaction

To prevent prompt overflow while maintaining context, the `ResultCompactor` reduces verbose tool outputs before they are stored in session memory or injected into prompts [src/result_compactor.py:1-182]().

**Compaction Strategy:**
*   **Keyword Preservation**: Lines containing sensitive strings (e.g., `execve`, `socket`, `password`) are prioritized for retention [src/result_compactor.py:15-55]().
*   **Head/Tail Truncation**: Keeps the beginning and end of long outputs (like decompilation) [src/result_compactor.py:146-171]().
*   **Character Capping**: Enforces a strict `max_chars` limit (default 2000) [src/result_compactor.py:177-182]().

Sources: [src/result_compactor.py:58-182]()

---

# Page: LLM Provider Configuration

# LLM Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICE.md](NOTICE.md)
- [docs/enabled_tools.md](docs/enabled_tools.md)
- [docs/llm-logging.md](docs/llm-logging.md)
- [src/__init__.py](src/__init__.py)
- [src/_execution_agent_rank_method.py](src/_execution_agent_rank_method.py)
- [src/config.py](src/config.py)
- [src/custom_api_client.py](src/custom_api_client.py)
- [src/external_client.py](src/external_client.py)
- [src/ollama_client.py](src/ollama_client.py)
- [src/session_compactor.py](src/session_compactor.py)
- [tests/analyze_logs.py](tests/analyze_logs.py)
- [tests/read_log.py](tests/read_log.py)

</details>



This page documents how OGhidra selects and configures the LLM backend used by the `Bridge` class. It covers the three supported provider types (local Ollama, external Google Gemini, and OpenAI-compatible custom endpoints), the environment variables that control each, and phase-specific model overrides.

---

## Provider Selection

The `Bridge` class reads the `llm_provider` field from `BridgeConfig` at startup (and again on `reload_llm_client`) to decide which client class to instantiate.

**Provider Decision Diagram** — Bridge initialization logic

```mermaid
flowchart TD
    A["Bridge.__init__()"] --> B{"config.llm_provider"}
    B -->|"'ollama'"| C["OllamaClient(config=config.ollama)"]
    B -->|"'external'"| D["ExternalClient(config=config.external)"]
    B -->|"'custom'"| E["CustomAPIClient(config=config.custom)"]
    B -->|"'google' (alias)"| F["normalize to 'external'"]
    F --> D
    C --> G["self.ollama (generic LLM handle)"]
    D --> G
    E --> G
    G --> H["GhidraMCPClient(ollama_client=self.ollama)"]
    G --> I["ContextManager(ollama_client=self.ollama)"]
```

Sources: [src/bridge.py:86-105]()

The string `'google'` is accepted as an alias for `'external'` for backward compatibility. Internally, the provider is normalized to `'external'` before any client is constructed. [src/bridge.py:86-90]()

Set the active provider in your `.env` file:

```env
# Use local Ollama (default)
LLM_PROVIDER=ollama

# Use external API (Google Gemini)
LLM_PROVIDER=external

# Use OpenAI-compatible custom API
LLM_PROVIDER=custom
```

---

## Local Ollama Configuration

When `LLM_PROVIDER=ollama`, the `Bridge` constructs an `OllamaClient` from the `OllamaConfig` sub-model. [src/bridge.py:91-93]()

**OllamaConfig Environment Variables**

| Field | Env Variable | Default | Description |
|---|---|---|---|
| `base_url` | `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama API server URL |
| `model` | `OLLAMA_MODEL` | `gemma3:27b` | Default model for all phases |
| `embedding_model` | `OLLAMA_EMBEDDING_MODEL` | `nomic-embed-text` | Model used by `OllamaClient.embed()` |
| `timeout` | `OLLAMA_TIMEOUT` | `120` | Per-request timeout in seconds (1–600) |
| `temperature` | *(set in OllamaConfig)* | `0.7` | Sampling temperature |
| `max_tokens` | *(set in OllamaConfig)* | `2000` | Maximum tokens to generate |
| `request_delay` | `OLLAMA_REQUEST_DELAY` | `0.0` | Seconds to wait between requests |
| `max_retries` | `OLLAMA_MAX_RETRIES` | `3` | Retry attempts on 429/503/timeout |

Sources: [src/config.py:28-103](), [src/ollama_client.py:143-188]()

### Phase-Specific Model Overrides

`OllamaConfig` contains a `model_map` field — a dictionary mapping phase names to model strings. [src/config.py:261-276]() When `OllamaClient.generate_with_phase()` is called, it first looks up the phase in `model_map`. If the entry is non-empty, that model is used instead of `default_model`. [src/ollama_client.py:407-431]()

**Phase Model Resolution Diagram**

```mermaid
flowchart LR
    A["Bridge calls\nollama.generate_with_phase(prompt, phase='planning')"] --> B["OllamaClient.generate_with_phase()"]
    B --> C{"model_map.get(phase)\nnon-empty?"}
    C -->|"Yes"| D["Use phase-specific model\ne.g. 'deepseek-v3'"]
    C -->|"No / empty string"| E["Use self.default_model\n(OLLAMA_MODEL)"]
    D --> F["OllamaClient.generate()"]
    E --> F
```

Sources: [src/ollama_client.py:407-431](), [src/config.py:261-276]()

---

## External Provider Configuration (Google Gemini)

When `LLM_PROVIDER=external`, the `Bridge` constructs an `ExternalClient` from the `ExternalConfig` sub-model. [src/bridge.py:94-96]() Currently, only Google Gemini v1beta is implemented. [src/external_client.py:5-7]()

**ExternalConfig Environment Variables**

| Field | Env Variable | Default | Description |
|---|---|---|---|
| `provider` | `EXTERNAL_PROVIDER` | `google` | Backend type (only `google` supported) |
| `api_key` | `EXTERNAL_API_KEY` | *(none)* | API key for the external service |
| `model` | `EXTERNAL_MODEL` | `gemini-1.5-flash` | Model identifier |
| `embedding_model` | `EXTERNAL_EMBEDDING_MODEL` | `text-embedding-004` | Embedding model for RAG |

Sources: [src/external_client.py:31-78](), [src/ui.py:127-148]()

---

## Custom API Configuration (OpenAI-Compatible)

For enterprise endpoints or OpenAI proxies, use `LLM_PROVIDER=custom`. The `CustomAPIClient` handles OpenAI-compatible request/response formats and includes advanced throttling and adaptive pacing. [src/custom_api_client.py:37-110]()

**CustomAPIConfig Environment Variables**

| Field | Env Variable | Default | Description |
|---|---|---|---|
| `api_url` | `CUSTOM_API_URL` | *(none)* | Base URL for the OpenAI-compatible API |
| `api_key` | `CUSTOM_API_KEY` | *(none)* | Authentication key |
| `model` | `CUSTOM_API_MODEL` | *(none)* | Model name |
| `max_concurrency` | `CUSTOM_MAX_CONCURRENCY` | `1` | Max simultaneous requests |
| `adaptive_throttle_enabled` | `ADAPTIVE_THROTTLE` | `True` | Auto-adjust pacing based on rate limits |

Sources: [src/custom_api_client.py:80-110](), [src/config.py:321-360]()

---

## Configuration Class Relationships

**Config Class and Client Diagram**

```mermaid
classDiagram
    class BridgeConfig {
        +llm_provider: str
        +ollama: OllamaConfig
        +external: ExternalConfig
        +custom: CustomAPIConfig
    }

    class OllamaConfig {
        +base_url: AnyHttpUrl
        +model: str
        +model_map: Dict
    }

    class CustomAPIConfig {
        +api_url: AnyHttpUrl
        +api_key: str
        +max_concurrency: int
    }

    class OllamaClient {
        +generate(prompt, model, phase)
        +generate_with_phase(prompt, phase)
        +embed(text)
    }

    class CustomAPIClient {
        +generate(prompt, model, phase)
        +query(prompt, phase)
    }

    class Bridge {
        +ollama: Union[OllamaClient, ExternalClient, CustomAPIClient]
        +reload_llm_client()
    }

    BridgeConfig --> OllamaConfig : "ollama"
    BridgeConfig --> CustomAPIConfig : "custom"
    Bridge --> BridgeConfig : "reads"
    Bridge --> OllamaClient : "instantiates"
    Bridge --> CustomAPIClient : "instantiates"
```

Sources: [src/config.py:25-360](), [src/bridge.py:66-226]()

---

## LLM Interaction Logging

All providers support structured logging. These settings are configured in `.env` and handled by the respective client classes. [src/ollama_client.py:173-182](), [src/external_client.py:64-73](), [src/custom_api_client.py:70-78]()

| Env Variable | Default | Description |
|---|---|---|
| `LLM_LOGGING_ENABLED` | `true` | Enable/disable interaction logging |
| `LLM_LOG_FILE` | `logs/llm_interactions.log` | Log output path |
| `LLM_LOG_FORMAT` | `json` | Format: `json` or `text` |

Sources: [src/config.py:72-79](), [docs/llm-logging.md:5-24]()

When `LLM_LOG_FORMAT=json`, entries include `timestamp`, `interaction_type`, `model`, `tokens`, and `timing`. [docs/llm-logging.md:31-56]()

---

## Runtime Reconfiguration

`Bridge.reload_llm_client()` allows switching providers without restarting. This is invoked by the GUI after `ServerConfigDialog` saves new settings. [src/bridge.py:227-258](), [src/ui.py:375-428]()

**Reconfiguration Flow**
1. User changes provider in `ServerConfigDialog`. [src/ui.py:97-241]()
2. `ServerConfigDialog._save()` updates `.env` file. [src/ui.py:431-463]()
3. `OGhidraUI` calls `bridge.reload_llm_client()`. [src/ui.py:427]()
4. `Bridge` constructs a new client instance and updates its internal handles. [src/bridge.py:227-258]()

Sources: [src/bridge.py:227-258](), [src/ui.py:375-463]()

---

# Page: Malware Analysis and Security Workplans

# Malware Analysis and Security Workplans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OGhidraMCP/gradle_version.txt](OGhidraMCP/gradle_version.txt)
- [src/cag/malware_patterns.py](src/cag/malware_patterns.py)
- [src/cag/workplans/executable_loading_security.md](src/cag/workplans/executable_loading_security.md)
- [src/cag/workplans/malware_analysis_triage.md](src/cag/workplans/malware_analysis_triage.md)
- [src/cag/workplans/progressive_analysis.md](src/cag/workplans/progressive_analysis.md)
- [src/cag/workplans/windows_service_security.md](src/cag/workplans/windows_service_security.md)
- [src/coverage_tracker.py](src/coverage_tracker.py)
- [src/enhanced_session_manager.py](src/enhanced_session_manager.py)
- [src/result_compactor.py](src/result_compactor.py)
- [tests/test_coverage_tracker.py](tests/test_coverage_tracker.py)
- [tests/test_lead_tracker.py](tests/test_lead_tracker.py)

</details>



OGhidra provides specialized subsystems for automated and semi-automated security analysis. These capabilities include a pattern detection library for identifying common malware techniques, tracking mechanisms for ensuring comprehensive investigation coverage, and structured workplans that guide the AI through complex reverse engineering tasks.

## Malware Pattern Detection Library

The `malware_patterns.py` module provides a comprehensive pattern-matching engine that operates on both decompiled C code and assembly instructions [src/cag/malware_patterns.py:1-103](). It is designed to identify evasion, injection, persistence, and obfuscation techniques commonly found in malicious binaries.

### Detection Categories and Indicators

The library defines several high-severity patterns with specific weights for code and assembly indicators [src/cag/malware_patterns.py:116-206]().

| Category | Pattern Name | Key Indicators | MITRE ATT&CK |
| :--- | :--- | :--- | :--- |
| **Evasion** | PEB Walking | `FS:[0x30]`, `GS:[0x60]`, `InLoadOrderModuleList` | T1055.001 |
| **Evasion** | Dynamic API Resolution | `GetProcAddress`, `LoadLibrary`, Function Pointers | T1027 |
| **Injection** | Remote Process Injection | `VirtualAllocEx`, `WriteProcessMemory`, `CreateRemoteThread` | T1055 |
| **Injection** | Local Injection / Unpacking | `VirtualProtect`, `GetThreadContext`, `SetThreadContext` | T1055 |
| **Obfuscation** | API Hashing | `ROR`, `ROL` in loops near `GetProcAddress` | T1027 |
| **Obfuscation** | Stack Strings | Hex constants moved to consecutive stack offsets | T1027 |

### Implementation Logic

The `analyze_all_patterns` function iterates through defined patterns and calculates a cumulative weight based on regex matches in the provided code [src/cag/malware_patterns.py:37-42](). If the cumulative weight exceeds the defined `threshold`, a match is reported.

```mermaid
graph TD
    subgraph "Pattern Detection Flow"
    A["analyze_all_patterns(decompiled, assembly)"] --> B{"Iterate Patterns"}
    B --> C["PEB_WALKING_PATTERN"]
    B --> D["DYNAMIC_API_RESOLUTION_PATTERN"]
    B --> E["...Other Patterns"]
    
    C --> F["Match Regex Indicators"]
    F --> G["Sum Weights"]
    G --> H{"Sum >= Threshold?"}
    H -- "Yes" --> I["Add to Matches List"]
    H -- "No" --> J["Skip"]
    end
```

**Sources:** [src/cag/malware_patterns.py:116-206](), [src/cag/malware_patterns.py:37-42]()

---

## CoverageTracker: Security Checklist

The `CoverageTracker` class ensures that the AI does not overlook critical security areas during an investigation [src/coverage_tracker.py:14-18](). It maintains a checklist of investigation areas (e.g., `service_management`, `privilege_escalation`) and automatically marks them as "covered" when relevant APIs or strings appear in tool results [src/coverage_tracker.py:36-84]().

### Automatic Coverage Marking

The system uses `auto_mark_from_result` to scan tool outputs. If a result from `list_imports` contains `CreateServiceW`, the `service_management` area is marked as covered [src/coverage_tracker.py:125-167]().

| Area | Description | Trigger APIs / Strings |
| :--- | :--- | :--- |
| `service_management` | Windows service registration | `CreateServiceW`, `SYSTEM\CurrentControlSet\Services` |
| `process_creation` | Spawning and execution | `CreateProcessW`, `ShellExecuteW`, `cmd.exe` |
| `privilege_escalation` | Token manipulation | `AdjustTokenPrivileges`, `SeDebugPrivilege` |
| `registry_persistence` | Persistence mechanisms | `RegSetValueExW`, `RunOnce`, `HKLM` |

**Sources:** [src/coverage_tracker.py:36-84](), [src/coverage_tracker.py:125-167](), [tests/test_coverage_tracker.py:73-82]()

---

## LeadTracker: Investigation Queue

The `LeadTracker` manages a priority-ordered queue of "leads"—specific addresses or behaviors that require deeper analysis [src/lead_tracker.py](). It parses "Investigation Leads" sections from LLM responses and integrates them into the session context [tests/test_lead_tracker.py:39-53]().

### Lead Management Lifecycle

1.  **Discovery**: The AI identifies a suspicious call (e.g., `AdjustTokenPrivileges`) and adds it to the response under a `## Investigation Leads` header.
2.  **Parsing**: The `LeadTracker.parse_analysis_dump` method extracts the address and priority [tests/test_lead_tracker.py:46-51]().
3.  **Prioritization**: Leads are sorted: `HIGH` > `MEDIUM` > `LOW` [tests/test_lead_tracker.py:29-38]().
4.  **Prompt Injection**: The `format_for_prompt` method injects the pending leads into the next agentic loop iteration to ensure they are addressed [tests/test_lead_tracker.py:54-61]().

**Sources:** [tests/test_lead_tracker.py:29-38](), [tests/test_lead_tracker.py:39-53](), [tests/test_lead_tracker.py:54-61]()

---

## Security Workplan Templates

OGhidra includes built-in Markdown templates that define multi-step strategies for specific security tasks. These are utilized by the AI during the **Planning Phase** of the agentic loop.

### Malware Triage Workplan
Located at `src/cag/workplans/malware_analysis_triage.md`, this workplan guides the initial assessment:
- **Phase 1**: Gather basic info via `list_imports` and `list_functions` [src/cag/workplans/malware_analysis_triage.md:7-25]().
- **Phase 2**: Code review of high-priority functions using `analyze_function` [src/cag/workplans/malware_analysis_triage.md:27-51]().
- **Phase 3**: Synthesis of indicators [src/cag/workplans/malware_analysis_triage.md:52-56]().

### Progressive Analysis Workplan
Located at `src/cag/workplans/progressive_analysis.md`, this focuses on building long-term understanding:
- **Entry Point Analysis**: Tracing from `main` or `DllMain` [src/cag/workplans/progressive_analysis.md:5-40]().
- **Recursive Call Tree Analysis**: Systematically exploring function hierarchies [src/cag/workplans/progressive_analysis.md:116-156]().
- **Vulnerability Verification**: Mandatory checks for unsanitized inputs and hardcoded paths in critical APIs like `CreateProcess` [src/cag/workplans/progressive_analysis.md:194-219]().

### Specialized Analysis Workplans
- **Windows Service Security**: Specifically targets service entry points like `StartServiceCtrlDispatcher` [src/cag/workplans/windows_service_security.md:1-33]().
- **Executable Loading**: Focuses on dynamic library loading and process creation vectors [src/cag/workplans/executable_loading_security.md:1-32]().

**Sources:** [src/cag/workplans/malware_analysis_triage.md:1-61](), [src/cag/workplans/progressive_analysis.md:1-219](), [src/cag/workplans/windows_service_security.md:1-33](), [src/cag/workplans/executable_loading_security.md:1-32]()

---

## Data Flow: Security Analysis Loop

The following diagram illustrates how the security components interact during a session.

```mermaid
graph TD
    subgraph "Python Application Space"
        B["Bridge"]
        CT["CoverageTracker"]
        LT["LeadTracker"]
        MP["MalwarePatterns"]
        ESM["EnhancedSessionManager"]
    end

    subgraph "Ghidra / Plugin Space"
        MCP["OGhidraMCP"]
    end

    B -- "1. Tool Call" --> MCP
    MCP -- "2. Raw Result" --> B
    B -- "3. Update Coverage" --> CT
    CT -- "Scan Result" --> CT
    B -- "4. Parse Leads" --> LT
    B -- "5. Detect Patterns" --> MP
    MP -- "Matches" --> B
    B -- "6. Persist Session" --> ESM
    ESM -- "Store FunctionAnalysis" --> ESM
```

### Mapping Code Entities to Security Concepts

| Security Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Persistence** | `EnhancedSessionManager` | [src/enhanced_session_manager.py:61-65]() |
| **Lead Queue** | `LeadTracker` | [src/lead_tracker.py]() |
| **Checklist** | `CoverageTracker` | [src/coverage_tracker.py:87-94]() |
| **Result Filtering** | `ResultCompactor` | [src/result_compactor.py:66-70]() |
| **Pattern Matcher** | `analyze_all_patterns` | [src/cag/malware_patterns.py:37-42]() |

**Sources:** [src/enhanced_session_manager.py:61-65](), [src/coverage_tracker.py:87-94](), [src/result_compactor.py:66-70](), [src/cag/malware_patterns.py:37-42]()

---

# Page: OGhidraMCP Plugin

# OGhidraMCP Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OGhidraMCP/build.gradle](OGhidraMCP/build.gradle)
- [OGhidraMCP/extension.properties](OGhidraMCP/extension.properties)
- [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java](OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java)
- [OGhidraMCP/src/main/resources/META-INF/MANIFEST.MF](OGhidraMCP/src/main/resources/META-INF/MANIFEST.MF)
- [OGhidraMCP/src/main/resources/extension.properties](OGhidraMCP/src/main/resources/extension.properties)
- [src/context_manager.py](src/context_manager.py)

</details>



This page introduces the OGhidraMCP Ghidra plugin: what it is, how it is structured at a high level, and how it connects the OGhidra Python application to Ghidra's internal program model. For detailed documentation on specific aspects, see:

- [Plugin Architecture](#4.1)
- [HTTP API Reference](#4.2)
- [Multi-Instance Support](#4.3)
- [Building and Installing](#4.4)

---

## What It Is

The OGhidraMCP plugin is a Java Ghidra plugin that embeds a lightweight HTTP server inside a running Ghidra instance. It exposes Ghidra's internal program model — functions, memory, symbols, cross-references, and more — as a set of HTTP REST endpoints. The OGhidra Python application communicates with Ghidra exclusively through this HTTP interface.

The plugin is a modified fork of the original [LaurieWired/GhidraMCP](https://github.com/LaurieWired/GhidraMCP) project. The primary additions over the original are:

- A `read_bytes` endpoint for raw memory access [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:8-10]()
- Multi-instance port allocation (multiple Ghidra instances on different ports) [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:88-93]()

The single source file is [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1-14]().

---

## Plugin Identity

The plugin is declared with the `@PluginInfo` annotation and metadata in the manifest:

| Field | Value |
|---|---|
| Class | `GhidraMCPPlugin` [OGhidraMCP/src/main/resources/META-INF/MANIFEST.MF:2]() |
| Package | `com.lauriewired` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:15]() |
| Status | `PluginStatus.RELEASED` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:77]() |
| Category | `PluginCategoryNames.ANALYSIS` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:77]() |
| Default port | `8080` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:86]() |
| Dynamic port range | `8192–8201` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:91-92]() |

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:77-92](), [OGhidraMCP/src/main/resources/META-INF/MANIFEST.MF:1-7]()

---

## System Position

The plugin sits at the boundary between the Python application and Ghidra's internal data. The Python client `GhidraMCPClient` sends HTTP requests to the plugin, which translates them into calls against Ghidra's program APIs.

**Diagram: OGhidraMCP in the three-system topology**

```mermaid
graph LR
    PY["GhidraMCPClient\n(src/ghidra_client.py)"]
    PY -->|"HTTP REST\nlocalhost:8080 or 8192+"| PLUGIN["GhidraMCPPlugin\n(com.lauriewired)"]

    subgraph GhidraRuntime ["Ghidra Runtime"]
        PLUGIN --> PM["ProgramManager\n(getCurrentProgram)"]
        PLUGIN --> FM["FunctionManager"]
        PLUGIN --> ST["SymbolTable"]
        PLUGIN --> RM["ReferenceManager"]
        PLUGIN --> MEM["Memory"]
        PLUGIN --> CV["CodeViewerService\n(getCurrentAddress)"]
        PLUGIN --> DI["DecompInterface\n(decompileFunction)"]
    end
```

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:17-75]()

---

## HTTP Server Lifecycle

On plugin load, the constructor calls `startServer()`, which:

1. Reads the configured port from Ghidra Tool Options under the `GhidraMCP HTTP Server` category [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:99-103]().
2. Calls `findAvailablePort()` to find a free port, starting with `DEFAULT_PORT` (`8080`) and falling back to `DYNAMIC_PORT_START` (`8192`) through `8201` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:129]().
3. Registers the instance in the static `activeInstances` `ConcurrentHashMap<Integer, GhidraMCPPlugin>` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:132]().
4. Creates a `com.sun.net.httpserver.HttpServer` and registers all endpoint contexts [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:134-145]().

On plugin unload (`cleanup()`), the server is stopped and the instance is removed from `activeInstances`.

[OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:94-421]()

**Diagram: GhidraMCPPlugin startup sequence**

```mermaid
sequenceDiagram
    participant Ghidra
    participant PLUGIN as "GhidraMCPPlugin(tool)"
    participant OPTIONS as "tool.getOptions(\"GhidraMCP HTTP Server\")"
    participant PORT as "findAvailablePort(configuredPort)"
    participant MAP as "activeInstances (ConcurrentHashMap)"
    participant SERVER as "HttpServer"

    Ghidra->>PLUGIN: "construct"
    PLUGIN->>OPTIONS: "getInt(\"Server Port\", 8080)"
    OPTIONS-->>PLUGIN: "configuredPort"
    PLUGIN->>PORT: "findAvailablePort(configuredPort)"
    PORT-->>PLUGIN: "currentPort (8080 or 8192+)"
    PLUGIN->>MAP: "put(currentPort, this)"
    PLUGIN->>SERVER: "HttpServer.create(InetSocketAddress(currentPort))"
    PLUGIN->>SERVER: "createContext() for each endpoint"
    PLUGIN->>SERVER: "start()"
```

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:94-421]()

---

## Endpoint Surface Summary

All endpoints are registered in `startServer()`. The table below groups them by function. Full parameter and response documentation is in [HTTP API Reference](#4.2).

| Category | Endpoints |
|---|---|
| **Discovery** | `/plugin-version`, `/program` |
| **Listing / Read** | `/methods`, `/classes`, `/segments`, `/imports`, `/exports`, `/namespaces`, `/data`, `/strings` |
| **Decompile / Disassemble** | `/decompile`, `/decompile_function`, `/disassemble_function` |
| **Navigation** | `/get_current_address`, `/get_current_function`, `/get_function_by_address`, `/searchFunctions`, `/list_functions` |
| **Cross-References** | `/xrefs_to`, `/xrefs_from`, `/function_xrefs` |
| **Write / Rename** | `/renameFunction`, `/renameData`, `/renameVariable`, `/rename_function_by_address` |
| **Types / Prototypes** | `/set_function_prototype`, `/set_local_variable_type` |
| **Comments** | `/set_decompiler_comment`, `/set_disassembly_comment` |
| **Raw Bytes** | `/read_bytes` |

Listing endpoints accept `offset` and `limit` query parameters for pagination [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:158-161]().

[OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:136-408]()

---

## Key Internal Classes and Methods

**Diagram: GhidraMCPPlugin internal structure**

```mermaid
graph TD
    PLUGIN["GhidraMCPPlugin\nextends Plugin"]

    PLUGIN --> SS["startServer()\n- registers all HttpContexts\n- sets currentPort\n- starts server thread"]
    PLUGIN --> FAP["findAvailablePort(basePort)\n- checks DEFAULT_PORT=8080\n- falls back to DYNAMIC_PORT_START=8192+"]
    PLUGIN --> IPA["isPortAvailable(port)\n- checks activeInstances map\n- tries ServerSocket bind"]

    PLUGIN --> READ["Read methods\ngetAllFunctionNames()\ndecompileFunctionByName()\ndisassembleFunction()\nreadBytesFromAddress()\ngetXrefsTo() / getXrefsFrom()"]
    PLUGIN --> WRITE["Write methods\nrenameFunction()\nrenameDataAtAddress()\nrenameVariableInFunction()\nrenameFunctionByAddress()\nsetFunctionPrototype()\nsetLocalVariableType()\nsetDecompilerComment()"]

    PLUGIN --> PR["PrototypeResult (inner class)\n- success: boolean\n- errorMessage: String"]
    PLUGIN --> AI["activeInstances\nstatic ConcurrentHashMap\nInteger -> GhidraMCPPlugin"]

    WRITE --> SWING["SwingUtilities.invokeAndWait()\n(all write ops use this)"]
    SWING --> TX["program.startTransaction()\nprogram.endTransaction()"]
```

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:81-457]()

The `PrototypeResult` inner class is used to return both a success flag and a detailed error/warning message from `setFunctionPrototype()`. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1080-1096]()

All write operations (rename, comment, prototype, variable type) execute inside `SwingUtilities.invokeAndWait()` to comply with Ghidra's threading model, wrapped in a `program.startTransaction()` / `program.endTransaction()` pair. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:675-697]()

---

## Build Artifacts

| Artifact | Location |
|---|---|
| Compiled plugin JAR | `OGhidraMCP/build/libs/OGhidraMCP.jar` |
| Source distribution ZIP | `OGhidraMCP/build/tmp/src/OGhidraMCP-src-1.0.zip` |

The build is managed via Gradle, targeting Java 21 to match Ghidra 12 requirements [OGhidraMCP/build.gradle:30-34](). The JAR is installed into Ghidra via its Extension Manager. See [Building and Installing](#4.4) for full build instructions.

---

## Multi-Instance Support

Multiple Ghidra instances can run simultaneously. Each instance attempts to bind to `8080` first; if that port is occupied (either by another instance registered in `activeInstances` or by an OS-level socket check), it steps through `8192`, `8193`, … up to `8201`. The Python client has matching discovery logic to enumerate and switch between instances.

See [Multi-Instance Support](#4.3) for full details.

[OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:88-92](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:434-467]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OGhidraMCP/lib/.gitignore](OGhidraMCP/lib/.gitignore)
- [OGhidraMCP/src/assembly/ghidra-extension.xml](OGhidraMCP/src/assembly/ghidra-extension.xml)
- [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java](OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java)
- [OGhidraMCP/src/main/resources/META-INF/MANIFEST.MF](OGhidraMCP/src/main/resources/META-INF/MANIFEST.MF)
- [OGhidraMCP/src/test/java/com/lauriewired/AppTest.java](OGhidraMCP/src/test/java/com/lauriewired/AppTest.java)
- [src/context_manager.py](src/context_manager.py)

</details>



This page describes the internal structure of the `GhidraMCPPlugin` Java class: how it integrates with Ghidra's plugin lifecycle, which Ghidra services it consumes, how it drives decompilation, and the threading and transaction model it enforces for all write operations. For the HTTP endpoint reference (routes, parameters, response formats), see [HTTP API Reference](#4.2). For multi-instance port allocation, see [Multi-Instance Support](#4.3). For build and installation instructions, see [Building and Installing](#4.4).

---

## Class Overview

`GhidraMCPPlugin` is the single Java class that implements the entire plugin. It resides in [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:81-81]() and is compiled into `OGhidraMCP.jar`.

**Package:** `com.lauriewired`  
**Superclass:** `ghidra.framework.plugintool.Plugin`  
**Inner class:** `PrototypeResult` (private static) [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1080-1096]()

The class is annotated with `@PluginInfo` to declare its metadata to Ghidra:

[OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:77-80]()

| Annotation field | Value |
|---|---|
| `status` | `PluginStatus.RELEASED` |
| `packageName` | `ghidra.app.DeveloperPluginPackage.NAME` |
| `category` | `PluginCategoryNames.ANALYSIS` |
| `shortDescription` | `"OGhidraMCP - Extended HTTP server plugin"` |

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:77-111]()

---

## Plugin Lifecycle

**Plugin class structure and initialization:**

```mermaid
flowchart TD
    Ghidra["Ghidra\nPlugin Framework"]
    ctor["GhidraMCPPlugin(PluginTool tool)\nconstructor"]
    opts["tool.getOptions(OPTION_CATEGORY_NAME)\nregister PORT_OPTION_NAME"]
    startServer["startServer()"]
    findPort["findAvailablePort(configuredPort)"]
    register["activeInstances.put(port, this)"]
    httpCreate["HttpServer.create(InetSocketAddress)"]
    contexts["server.createContext(...)\nfor each endpoint"]
    thread["server.start()"]

    Ghidra -->|"instantiates"| ctor
    ctor --> opts
    ctor --> startServer
    startServer --> findPort
    findPort --> register
    register --> httpCreate
    httpCreate --> contexts
    contexts --> thread
```

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:94-111](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:113-421]()

The constructor registers a single configurable option (`Server Port`, default `8080`) under the `"GhidraMCP HTTP Server"` category in Ghidra's Tool Options [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:99-103](). It then immediately calls `startServer()`.

`startServer()` performs the following steps in order:

1. Reads the configured port from `tool.getOptions(OPTION_CATEGORY_NAME)` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:116-116]().
2. Stops any previously running `server` instance (for plugin reload scenarios) [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:119-126]().
3. Calls `findAvailablePort(configuredPort)` to determine the actual listen port [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:129-129]().
4. Registers `this` into `activeInstances` under that port [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:132-132]().
5. Creates a `com.sun.net.httpserver.HttpServer` bound to the selected port [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:134-134]().
6. Registers all HTTP contexts (endpoints) [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:139-418]().
7. Starts the HTTP server [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:420-420]().

---

## Field Summary

| Field | Type | Description |
|---|---|---|
| `server` | `HttpServer` | The embedded JDK HTTP server instance [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:83-83]() |
| `OPTION_CATEGORY_NAME` | `String` (static final) | Ghidra options category: `"GhidraMCP HTTP Server"` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:84-84]() |
| `PORT_OPTION_NAME` | `String` (static final) | Option key: `"Server Port"` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:85-85]() |
| `DEFAULT_PORT` | `int` (static final) | `8080` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:86-86]() |
| `activeInstances` | `Map<Integer, GhidraMCPPlugin>` (public static) | Registry of all running plugin instances, keyed by port [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:89-89]() |
| `currentPort` | `int` | The port this instance is actually listening on [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:90-90]() |
| `MAX_PORT_ATTEMPTS` | `int` (static final) | `10` — number of dynamic ports to try [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:91-91]() |
| `DYNAMIC_PORT_START` | `int` (static final) | `8192` — base of the dynamic port range [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:92-92]() |

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:83-92]()

---

## Ghidra Service Integration

The plugin depends on three Ghidra services, all accessed through the inherited `tool` reference.

**Service dependency map:**

```mermaid
graph LR
    plugin["GhidraMCPPlugin"]

    pm["ProgramManager\ntool.getService(ProgramManager.class)"]
    cv["CodeViewerService\ntool.getService(CodeViewerService.class)"]
    dtms["DataTypeManagerService\ntool.getService(DataTypeManagerService.class)"]

    prog["Program\n(current program model)"]
    loc["ProgramLocation\n(cursor position in UI)"]
    sig["FunctionSignatureParser\n(prototype parsing)"]

    plugin -->|"getCurrentProgram()"| pm
    pm --> prog
    plugin -->|"getCurrentAddress()\ngetCurrentFunction()"| cv
    cv --> loc
    plugin -->|"setFunctionPrototype()"| dtms
    dtms --> sig
```

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:893-926](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1227-1274]()

| Service | Used by | Purpose |
|---|---|---|
| `ProgramManager` | `getCurrentProgram()` | Retrieve the currently open `Program` object [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:893-898]() |
| `CodeViewerService` | `getCurrentAddress()`, `getCurrentFunction()` | Read the current cursor location from the Ghidra Code Browser [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:900-926]() |
| `DataTypeManagerService` | `parseFunctionSignatureAndApply()` | Resolve data types when parsing a function prototype string [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1227-1230]() |

---

## DecompInterface Usage

The plugin creates a new `DecompInterface` instance per decompilation call — there is no shared/cached decompiler instance. Each call to `decomp.openProgram(program)` initialises the decompiler for the given program.

**Methods that create a `DecompInterface`:**

| Method | Purpose |
|---|---|
| `decompileFunctionByName()` | Decompile by function name for the `/decompile` endpoint [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:731-778]() |
| `decompileFunctionByAddress()` | Decompile by address for the `/decompile_function` endpoint [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:651-668]() |
| `renameVariableInFunction()` | Decompile to obtain `HighFunction` and `LocalSymbolMap` before rename [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:786-815]() |
| `decompileFunction()` (private helper) | Used internally by `setLocalVariableType()` to obtain `HighFunction` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1382-1397]() |

The `DecompileResults` object returned by `decomp.decompileFunction(func, 30, new ConsoleTaskMonitor())` is checked with `result.decompileCompleted()` before use. The 30-second timeout is used for most calls; `decompileFunction()` (the helper) uses 60 seconds.

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:651-668](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:731-816](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:962-987](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1382-1397]()

---

## Write Operation Transaction Pattern

All methods that modify the Ghidra program database must:

1. Execute on the Swing event dispatch thread (EDT), enforced by `SwingUtilities.invokeAndWait()` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:676-676]().
2. Wrap the modification inside a Ghidra database transaction: `program.startTransaction(...)` / `program.endTransaction(tx, success)` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:680-692]().

This is required because Ghidra's program model is not thread-safe for writes, and all GUI/database mutations must happen on the EDT.

**Sequence diagram for a typical write operation (e.g., `renameFunction`):**

```mermaid
sequenceDiagram
    participant HTTP as "HTTP Handler Thread"
    participant Swing as "Swing EDT"
    participant Ghidra as "Ghidra Program DB"

    HTTP->>Swing: "SwingUtilities.invokeAndWait(Runnable)"
    Note over HTTP: "blocks until EDT completes"
    Swing->>Ghidra: "program.startTransaction(\"Rename function via HTTP\")"
    Ghidra-->>Swing: "transaction id (int tx)"
    Swing->>Ghidra: "func.setName(newName, SourceType.USER_DEFINED)"
    Swing->>Ghidra: "program.endTransaction(tx, success)"
    Ghidra-->>Swing: "committed"
    Swing-->>HTTP: "successFlag.get()"
```

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:670-697]()

An `AtomicBoolean successFlag` is used to pass the success result back from the EDT lambda to the calling thread, since Java lambdas cannot capture non-final mutable local variables [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:675-675]().

**All methods using this pattern:**

| Method | Transaction name |
|---|---|
| `renameFunction()` | `"Rename function via HTTP"` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:680-680]() |
| `renameDataAtAddress()` | `"Rename data"` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:710-710]() |
| `renameVariableInFunction()` | `"Rename variable"` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:797-797]() |
| `setCommentAtAddress()` | `transactionName` parameter [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1042-1042]() |
| `renameFunctionByAddress()` | `"Rename function by address"` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1115-1115]() |
| `setFunctionPrototype()` | `"Set function prototype"` (via helper) [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1164-1164]() |
| `setLocalVariableType()` | `"Set variable type"` (via helper) [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1290-1290]() |
| `addPrototypeComment()` | `"Add prototype comment"` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1411-1411]() |

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:670-729](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:786-815](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1034-1061](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1101-1143](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1150-1175](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1280-1301](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1402-1420]()

---

## PrototypeResult Inner Class

`PrototypeResult` is a `private static` inner class used exclusively as the return type of `setFunctionPrototype()`.

[OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1080-1096]()

```mermaid
classDiagram
    class PrototypeResult {
        -boolean success
        -String errorMessage
        +PrototypeResult(boolean success, String errorMessage)
        +isSuccess() boolean
        +getErrorMessage() String
    }

    class GhidraMCPPlugin {
        -PrototypeResult setFunctionPrototype(String functionAddrStr, String prototype)
        -void applyFunctionPrototype(Program, String, String, AtomicBoolean, StringBuilder)
        -void parseFunctionSignatureAndApply(Program, Address, String, AtomicBoolean, StringBuilder)
    }

    GhidraMCPPlugin --> PrototypeResult : "returns"
```

The reason for this class is that `setFunctionPrototype()` must communicate both a success flag and a diagnostic error/warning message string to the HTTP handler [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1175-1175](). The handler inspects `result.isSuccess()` and conditionally appends `result.getErrorMessage()` to the response body even on success (to expose warnings) [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1307-1326]().

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1080-1096](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1307-1326]()

---

## Key Read-Only Helper Methods

These methods do not require transactions or EDT dispatch since they are read-only:

| Method | Ghidra API Used | Description |
|---|---|---|
| `getAllFunctionNames()` | `program.getFunctionManager().getFunctions(true)` | Lists all function names [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:485-502]() |
| `getAllClassNames()` | `program.getSymbolTable().getAllSymbols(true)` | Lists non-global namespaces [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:504-518]() |
| `listSegments()` | `program.getMemory().getBlocks()` | Lists memory segments [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:520-530]() |
| `listImports()` | `program.getSymbolTable().getExternalSymbols()` | Lists imported symbols with xref counts [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:532-552]() |
| `listExports()` | `symbol.isExternalEntryPoint()` | Lists exported entry points [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:554-573]() |
| `searchFunctionsByName()` | `FunctionManager.getFunctions()` | Case-insensitive substring match [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:575-587]() |
| `getXrefsTo()` | `ReferenceManager.getReferencesTo(addr)` | Incoming cross-references [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:589-605]() |
| `getXrefsFrom()` | `ReferenceManager.getReferencesFrom(addr)` | Outgoing cross-references [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:607-623]() |
| `disassembleFunction()` | `Listing.getInstructions(start, true)` | Raw assembly for a function [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:625-645]() |
| `readBytesFromAddress()` | `program.getMemory().getBytes(addr, buf)` | Raw bytes in hex or base64 [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:990-1030]() |
| `getCurrentAddress()` | `CodeViewerService.getCurrentLocation()` | Active cursor address in Ghidra UI [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:900-911]() |
| `getCurrentFunction()` | `FunctionManager.getFunctionContaining(addr)` | Function at current cursor [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:913-926]() |

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:485-645](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:862-1030]()

---

## `checkFullCommit` Static Method

[OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:829-855]()

This `protected static` method is copied from Ghidra's internal `AbstractDecompilerAction`. It compares the `HighFunction`'s view of a function's parameter list against the `Function` object's parameter list [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:835-853](). If they differ, a full parameter commit via `HighFunctionDBUtil.commitParamsToDatabase()` is required before a variable rename, otherwise the rename alone suffices.

It is called in `renameVariableInFunction()` to decide whether to call `commitParamsToDatabase()` prior to `HighFunctionDBUtil.updateDBVariable()` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:806-811]().

---

## Pagination Utilities

All listing endpoints support `offset` and `limit` query parameters. Two private utility methods handle this uniformly:

- `paginateList(List<String> items, int offset, int limit)` — slices a `List<String>` and joins with newlines [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:469-475]().
- `paginateString(String text, int offset, int limit)` — slices a string by character offset. Used for decompiled output [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:477-483]().

`parseQueryParams(HttpExchange)` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:427-440]() and `parsePostParams(HttpExchange)` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:442-463]() parse URL query strings and `application/x-www-form-urlencoded` POST bodies respectively, returning `Map<String, String>`.

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:427-483]()

---

# Page: HTTP API Reference

# HTTP API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICE.md](NOTICE.md)
- [docs/enabled_tools.md](docs/enabled_tools.md)
- [docs/llm-logging.md](docs/llm-logging.md)
- [src/__init__.py](src/__init__.py)
- [src/cag/workplans/ghidra_tasks.md](src/cag/workplans/ghidra_tasks.md)
- [src/execution_gate.py](src/execution_gate.py)
- [src/ghidra_client.py](src/ghidra_client.py)
- [tests/test_bridge.py](tests/test_bridge.py)
- [tests/test_context_manager.py](tests/test_context_manager.py)
- [tests/test_extended_api.py](tests/test_extended_api.py)
- [tests/test_read_bytes.py](tests/test_read_bytes.py)

</details>



This page documents every HTTP endpoint exposed by the `GhidraMCPPlugin` Java class. It is intended for developers working on the Python client layer or integrating directly with the plugin's HTTP server. For details on the plugin's internal architecture and Ghidra lifecycle integration, see [Plugin Architecture](#4.1). For how the Python client wraps these endpoints, see [GhidraMCP Client](#2.3). For multi-instance port allocation, see [Multi-Instance Support](#4.3).

---

## Server Overview

The plugin (`GhidraMCPPlugin`) embeds a Java `com.sun.net.httpserver.HttpServer` that starts automatically when Ghidra loads the plugin. All endpoints are registered in `startServer()`.

[OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:113-421]()

| Property | Value |
|---|---|
| Default port | `8080` |
| Dynamic fallback range | `8192–8202` (10 attempts) |
| Transport | HTTP/1.1 (plain text, no TLS) |
| Request encoding | UTF-8 |
| Response encoding | UTF-8 |

**Response format rules:**

- **Read/listing endpoints** — plain text, newline-separated values. Parsed by the Python client via `.splitlines()`. [src/ghidra_client.py:145-145]()
- **Discovery endpoints** (`/plugin-version`, `/program`) — JSON, returned via `sendJsonResponse()`. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:139-155]()
- **Write/rename endpoints** — plain text success or failure string.
- **Error responses** — plain text string beginning with `"Error"` or `"Failed"`. [src/ghidra_client.py:147-147]()

---

## Common Patterns

### Pagination

All listing endpoints accept `offset` and `limit` as query parameters. Both default to `0` and `100` respectively if omitted. This is handled by the `parseIntOrDefault()` helper. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:157-163]()

```
GET /methods?offset=0&limit=50
```

### POST Parameter Encoding

Write operations use `application/x-www-form-urlencoded` POST bodies, parsed by `parsePostParams()`. A small number of endpoints (specifically `/decompile`) use a raw UTF-8 body for the function name, with pagination in query parameters. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:172-178]()

---

## Endpoint-to-Client Method Mapping

The following diagram maps each HTTP endpoint registered in `GhidraMCPPlugin` to its counterpart method in `GhidraMCPClient`.

**Diagram: HTTP Endpoints and Python Client Methods**

```mermaid
graph LR
  subgraph "GhidraMCPClient (src/ghidra_client.py)"
    m1["list_methods()"]
    m2["list_classes()"]
    m3["decompile_function(name)"]
    m4["decompile_function_by_address(address)"]
    m5["disassemble_function(address)"]
    m6["list_functions()"]
    m7["list_imports()"]
    m8["list_exports()"]
    m9["list_segments()"]
    m10["list_strings()"]
    m11["list_namespaces()"]
    m12["list_data_items()"]
    m13["search_functions_by_name(query)"]
    m14["get_function_by_address(address)"]
    m15["get_current_address()"]
    m16["get_current_function()"]
    m17["get_xrefs_to(address)"]
    m18["get_xrefs_from(address)"]
    m19["get_function_xrefs(name)"]
    m20["rename_function(old,new)"]
    m21["rename_function_by_address(addr,new)"]
    m22["rename_data(address,name)"]
    m23["rename_variable(fn,old,new)"]
    m24["set_decompiler_comment(addr,comment)"]
    m25["set_disassembly_comment(addr,comment)"]
    m26["set_function_prototype(addr,proto)"]
    m27["set_local_variable_type(addr,var,type)"]
    m28["read_bytes(address,length,format)"]
  end

  subgraph "GhidraMCPPlugin HTTP Endpoints"
    e1["GET /methods"]
    e2["GET /classes"]
    e3["POST /decompile"]
    e4["GET /decompile_function"]
    e5["GET /disassemble_function"]
    e6["GET /list_functions"]
    e7["GET /imports"]
    e8["GET /exports"]
    e9["GET /segments"]
    e10["GET /strings"]
    e11["GET /namespaces"]
    e12["GET /data"]
    e13["GET /searchFunctions"]
    e14["GET /get_function_by_address"]
    e15["GET /get_current_address"]
    e16["GET /get_current_function"]
    e17["GET /xrefs_to"]
    e18["GET /xrefs_from"]
    e19["GET /function_xrefs"]
    e20["POST /renameFunction"]
    e21["POST /rename_function_by_address"]
    e22["POST /renameData"]
    e23["POST /renameVariable"]
    e24["POST /set_decompiler_comment"]
    e25["POST /set_disassembly_comment"]
    e26["POST /set_function_prototype"]
    e27["POST /set_local_variable_type"]
    e28["GET /read_bytes"]
  end

  m1 --> e1
  m2 --> e2
  m3 --> e3
  m4 --> e4
  m5 --> e5
  m6 --> e6
  m7 --> e7
  m8 --> e8
  m9 --> e9
  m10 --> e10
  m11 --> e11
  m12 --> e12
  m13 --> e13
  m14 --> e14
  m15 --> e15
  m16 --> e16
  m17 --> e17
  m18 --> e18
  m19 --> e19
  m20 --> e20
  m21 --> e21
  m22 --> e22
  m23 --> e23
  m24 --> e24
  m25 --> e25
  m26 --> e26
  m27 --> e27
  m28 --> e28
```

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:136-408](), [src/ghidra_client.py:194-700]()

---

## Endpoint Categories

The following diagram groups all endpoints by functional category and shows which Ghidra internal APIs back them.

**Diagram: Endpoint Categories and Backing Ghidra APIs**

```mermaid
graph TD
  subgraph "Discovery"
    D1["GET /plugin-version"]
    D2["GET /program"]
  end
  subgraph "Listing and Read"
    L1["GET /methods → FunctionManager"]
    L2["GET /classes → SymbolTable"]
    L3["GET /segments → Memory"]
    L4["GET /imports → SymbolTable"]
    L5["GET /exports → SymbolTable"]
    L6["GET /namespaces → SymbolTable"]
    L7["GET /data → Listing"]
    L8["GET /strings → Listing"]
    L9["GET /list_functions → FunctionManager"]
    L10["GET /searchFunctions → FunctionManager"]
  end
  subgraph "Decompile and Disassemble"
    C1["POST /decompile → DecompInterface"]
    C2["GET /decompile_function → DecompInterface"]
    C3["GET /disassemble_function → PseudoDisassembler"]
  end
  subgraph "Navigation"
    N1["GET /get_current_address → CodeViewerService"]
    N2["GET /get_current_function → CodeViewerService"]
    N3["GET /get_function_by_address → FunctionManager"]
  end
  subgraph "Cross-References"
    X1["GET /xrefs_to → ReferenceManager"]
    X2["GET /xrefs_from → ReferenceManager"]
    X3["GET /function_xrefs → ReferenceManager"]
  end
  subgraph "Write and Rename"
    W1["POST /renameFunction → SwingUtilities.invokeAndWait"]
    W2["POST /rename_function_by_address → SwingUtilities.invokeAndWait"]
    W3["POST /renameData → SwingUtilities.invokeAndWait"]
    W4["POST /renameVariable → SetVariableNameCmd"]
  end
  subgraph "Types and Prototypes"
    T1["POST /set_function_prototype → HighFunctionDBUtil"]
    T2["POST /set_local_variable_type → DataTypeManager"]
  end
  subgraph "Comments"
    CM1["POST /set_decompiler_comment → Listing"]
    CM2["POST /set_disassembly_comment → Listing"]
  end
  subgraph "Raw Bytes"
    B1["GET /read_bytes → Memory"]
  end
```

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:136-408]()

---

## Discovery

These endpoints are used by the Python client for instance identification and compatibility detection.

### `GET /plugin-version`

Returns the plugin name and API version as JSON. Used by `instances_discover()` and `instances_list()` to confirm a port is running `OGhidraMCP`. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:139-143]()

**Response (JSON):**
```json
{
  "result": {
    "plugin_version": "Custom-OGhidraMCP",
    "api_version": "1.0"
  }
}
```

---

### `GET /program`

Returns the name and a composite program ID of the currently loaded binary. Used by `instances_list()` to display which binary each instance is analyzing. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:145-155]()

**Response (JSON):**
```json
{
  "result": {
    "name": "malware.exe",
    "programId": "MyProject:malware.exe"
  }
}
```

If no program is loaded, `result` is an empty object `{}`.

---

## Listing & Read

All listing endpoints accept `offset` and `limit` query parameters and return plain text, one item per line.

| Endpoint | Method | Parameters | Backing Internal Method |
|---|---|---|---|
| `/methods` | GET | `offset`, `limit` | `getAllFunctionNames()` |
| `/classes` | GET | `offset`, `limit` | `getAllClassNames()` |
| `/segments` | GET | `offset`, `limit` | `listSegments()` |
| `/imports` | GET | `offset`, `limit` | `listImports()` |
| `/exports` | GET | `offset`, `limit` | `listExports()` |
| `/namespaces` | GET | `offset`, `limit` | `listNamespaces()` |
| `/data` | GET | `offset`, `limit` | `listDefinedData()` |
| `/strings` | GET | `offset`, `limit`, `filter` | `listDefinedStrings()` |
| `/list_functions` | GET | `offset`, `limit` | `listFunctions()` |
| `/searchFunctions` | GET | `query`, `offset`, `limit` | `searchFunctionsByName()` |

[OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:158-244]()

### Notes

- **`/methods`** returns raw function names only (no addresses). Use `/list_functions` to get addresses alongside names. [docs/enabled_tools.md:38-39]()
- **`/classes`** iterates all symbols and collects the names of non-global parent namespaces, de-duplicated and sorted alphabetically. [docs/enabled_tools.md:41-42]()
- **`/imports`** returns each symbol with its name and address. The `listImports()` implementation additionally includes reference counts and caller names. [docs/enabled_tools.md:50-51]()
- **`/strings`** accepts an optional `filter` query parameter. When provided, only strings whose address or value contain the filter substring are returned. [docs/enabled_tools.md:44-46]()
- **`/searchFunctions`** requires a `query` parameter; requests with a missing query return an error. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:238-244]()

---

## Decompile / Disassemble

### `POST /decompile`

Decompiles a function identified by name. The function name is sent as the raw UTF-8 POST body. Pagination parameters are passed as query parameters. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:172-178]()

| Parameter | Location | Type | Description |
|---|---|---|---|
| function name | POST body (raw) | string | Name of the function to decompile |
| `offset` | query param | int | Line offset (default: 0) |
| `limit` | query param | int | Max lines to return (default: 100) |

**Response:** Plain text decompiled C code, one line per line.

In the Python client, this is called via `safe_post("decompile?offset=...&limit=...", name)`. [src/ghidra_client.py:220-238]()

---

### `GET /decompile_function`

Decompiles a function identified by its address. Uses `DecompInterface` internally. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:269-275]()

| Parameter | Type | Description |
|---|---|---|
| `address` | string | Hex address (e.g., `1800011a8` or `0x1800011a8`) |
| `offset` | int | Line offset (default: 0) |
| `limit` | int | Max lines to return (default: 100) |

**Response:** Plain text decompiled C code.

---

### `GET /disassemble_function`

Returns the assembly listing for a function at the given address. Uses `PseudoDisassembler`. Each line is formatted as `address: instruction ; comment`. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:277-281]()

| Parameter | Type | Description |
|---|---|---|
| `address` | string | Hex address (numerical only, e.g., `140003e50`) |

**Response:** Plain text assembly listing, one instruction per line.

---

## Navigation

These endpoints query state from the active Ghidra UI via `CodeViewerService` and `ProgramManager`.

### `GET /get_current_address`

Returns the address currently highlighted/selected in the Ghidra Code Browser. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:254-257]()

**Response:** Hex address string (e.g., `140003e50`), or an error string if no address is selected.

---

### `GET /get_current_function`

Returns the function currently selected in the Ghidra Code Browser. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:258-261]()

**Response:** `FunctionName @ Address` (e.g., `main @ 140001000`), parsed by the Python client's `analyze_function()` method. [src/ghidra_client.py:461-498]()

---

### `GET /get_function_by_address`

Looks up a function by its address in `FunctionManager`. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:248-252]()

| Parameter | Type | Description |
|---|---|---|
| `address` | string | Hex address of the function entry point |

**Response:** Function details as plain text.

---

## Cross-References

All three endpoints use `ReferenceManager` to resolve Ghidra cross-reference data and support pagination.

| Endpoint | Method | Description |
|---|---|---|
| `/xrefs_to` | GET | All references pointing **to** a given address (callers, data references) |
| `/xrefs_from` | GET | All references originating **from** a given address (callees) |
| `/function_xrefs` | GET | All references to a function looked up by **name** rather than address |

[OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:369-391]()

### Parameters

| Endpoint | Required Params | Optional Params |
|---|---|---|
| `/xrefs_to` | `address` | `offset`, `limit` |
| `/xrefs_from` | `address` | `offset`, `limit` |
| `/function_xrefs` | `name` | `offset`, `limit` |

**Response:** Plain text, one cross-reference per line.

The Python client exposes these as `get_xrefs_to()`, `get_xrefs_from()`, and `get_function_xrefs()` in `GhidraMCPClient`. [src/ghidra_client.py:382-420]()

---

## Write / Rename

Write operations modify the Ghidra program database. All write operations must execute on the Ghidra Swing/EDT thread and are wrapped in `SwingUtilities.invokeAndWait()` with a transaction guard.

### `POST /renameFunction`

Renames a function by its current name. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:180-185]()

| POST Field | Description |
|---|---|
| `oldName` | Current function name |
| `newName` | Desired new name |

**Response:** `"Renamed successfully"` or `"Rename failed"`.

---

### `POST /rename_function_by_address`

Renames a function identified by its entry-point address. Preferred over `/renameFunction` when the function name is unknown or auto-generated. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:299-305]()

| POST Field | Description |
|---|---|
| `function_address` | Numerical hex address (e.g., `1800011a8`) |
| `new_name` | Desired new name |

**Response:** `"Function renamed successfully"` or `"Failed to rename function"`.

---

### `POST /renameData`

Renames a data label at a specific address. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:187-191]()

| POST Field | Description |
|---|---|
| `address` | Data address |
| `newName` | New label name |

**Response:** `"Rename data attempted"` (always, regardless of outcome).

---

### `POST /renameVariable`

Renames a local variable within a function using `SetVariableNameCmd`. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:193-201]()

| POST Field | Description |
|---|---|
| `functionName` | Name of the containing function |
| `oldName` | Current variable name |
| `newName` | New variable name |

**Response:** Plain text result string from `renameVariableInFunction()`.

---

## Types & Prototypes

### `POST /set_function_prototype`

Sets the full type signature (return type, parameter names and types) for a function. Internally delegates to `HighFunctionDBUtil`. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:307-326]()

| POST Field | Description |
|---|---|
| `function_address` | Hex address of the function |
| `prototype` | C-style prototype string (e.g., `int main(int argc, char **argv)`) |

**Response:**

- On success: `"Function prototype set successfully"`.
- On failure: `"Failed to set function prototype: <error>"`.

---

### `POST /set_local_variable_type`

Changes the declared data type of a local variable within a function. Looks up the type in `DataTypeManager`. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:328-367]()

| POST Field | Description |
|---|---|
| `function_address` | Hex address of the function |
| `variable_name` | Name of the local variable |
| `new_type` | Data type name (e.g., `int`, `PDWORD`) |

**Response:** Diagnostic string detailing the outcome.

---

## Comments

### `POST /set_decompiler_comment`

Adds or updates a comment in the decompiler view (`CodeUnit.PRE_COMMENT`). [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:283-290]()

| POST Field | Description |
|---|---|
| `address` | Hex address where the comment is placed |
| `comment` | Comment text |

**Response:** `"Comment set successfully"` or `"Failed to set comment"`.

---

### `POST /set_disassembly_comment`

Adds or updates a comment in the assembly listing view (`CodeUnit.EOL_COMMENT`). [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:292-297]()

| POST Field | Description |
|---|---|
| `address` | Hex address where the comment is placed |
| `comment` | Comment text |

**Response:** `"Comment set successfully"` or `"Failed to set comment"`.

---

## Raw Bytes

### `GET /read_bytes`

Reads raw bytes from program memory. This endpoint supports hex dump and raw base64 formats. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:402-408]()

| Parameter | Type | Default | Description |
|---|---|---|---|
| `address` | string | (required) | Hex address |
| `length` | int | `16` | Number of bytes to read (max 4096) |
| `format` | string | `"hex"` | `"hex"` (annotated dump) or `"raw"` (base64) |

**Response:**

- `format=hex`: Multi-line hex dump with ASCII. [tests/test_read_bytes.py:45-50]()
- `format=raw`: Base64-encoded byte string. [tests/test_read_bytes.py:88-93]()

---

## Full Endpoint Summary

**Diagram: Complete API Surface by Category and HTTP Method**

```mermaid
graph LR
  subgraph "Discovery (JSON responses)"
    d1["GET /plugin-version"]
    d2["GET /program"]
  end
  subgraph "Listing and Read (plain text, paginated)"
    l1["GET /methods"]
    l2["GET /classes"]
    l3["GET /list_functions"]
    l4["GET /segments"]
    l5["GET /imports"]
    l6["GET /exports"]
    l7["GET /namespaces"]
    l8["GET /data"]
    l9["GET /strings"]
    l10["GET /searchFunctions"]
  end
  subgraph "Decompile and Disassemble"
    c1["POST /decompile"]
    c2["GET /decompile_function"]
    c3["GET /disassemble_function"]
  end
  subgraph "Navigation"
    n1["GET /get_current_address"]
    n2["GET /get_current_function"]
    n3["GET /get_function_by_address"]
  end
  subgraph "Cross-References"
    x1["GET /xrefs_to"]
    x2["GET /xrefs_from"]
    x3["GET /function_xrefs"]
  end
  subgraph "Write and Rename"
    w1["POST /renameFunction"]
    w2["POST /rename_function_by_address"]
    w3["POST /renameData"]
    w4["POST /renameVariable"]
  end
  subgraph "Types and Prototypes"
    t1["POST /set_function_prototype"]
    t2["POST /set_local_variable_type"]
  end
  subgraph "Comments"
    cm1["POST /set_decompiler_comment"]
    cm2["POST /set_disassembly_comment"]
  end
  subgraph "Raw Bytes"
    b1["GET /read_bytes"]
  end
```

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:136-408](), [src/ghidra_client.py:194-700]()

---

## Quick Reference Table

| Endpoint | Method | Key Parameters | Response Type |
|---|---|---|---|
| `/plugin-version` | GET | — | JSON |
| `/program` | GET | — | JSON |
| `/methods` | GET | `offset`, `limit` | plain text |
| `/classes` | GET | `offset`, `limit` | plain text |
| `/list_functions` | GET | `offset`, `limit` | plain text |
| `/segments` | GET | `offset`, `limit` | plain text |
| `/imports` | GET | `offset`, `limit` | plain text |
| `/exports` | GET | `offset`, `limit` | plain text |
| `/namespaces` | GET | `offset`, `limit` | plain text |
| `/data` | GET | `offset`, `limit` | plain text |
| `/strings` | GET | `offset`, `limit`, `filter` | plain text |
| `/searchFunctions` | GET | `query`, `offset`, `limit` | plain text |
| `/decompile` | POST | body=name, `offset`, `limit` | plain text |
| `/decompile_function` | GET | `address`, `offset`, `limit` | plain text |
| `/disassemble_function` | GET | `address` | plain text |
| `/get_current_address` | GET | — | plain text |
| `/get_current_function` | GET | — | plain text |
| `/get_function_by_address` | GET | `address` | plain text |
| `/xrefs_to` | GET | `address`, `offset`, `limit` | plain text |
| `/xrefs_from` | GET | `address`, `offset`, `limit` | plain text |
| `/function_xrefs` | GET | `name`, `offset`, `limit` | plain text |
| `/renameFunction` | POST | `oldName`, `newName` | plain text |
| `/rename_function_by_address` | POST | `function_address`, `new_name` | plain text |
| `/renameData` | POST | `address`, `newName` | plain text |
| `/renameVariable` | POST | `functionName`, `oldName`, `newName` | plain text |
| `/set_function_prototype` | POST | `function_address`, `prototype` | plain text |
| `/set_local_variable_type` | POST | `function_address`, `variable_name`, `new_type` | plain text |
| `/set_decompiler_comment` | POST | `address`, `comment` | plain text |
| `/set_disassembly_comment` | POST | `address`, `comment` | plain text |
| `/read_bytes` | GET | `address`, `length`, `format` | plain text |

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:136-421](), [src/ghidra_client.py:194-700]()

---

# Page: Multi-Instance Support

# Multi-Instance Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OGhidraMCP/build.gradle](OGhidraMCP/build.gradle)
- [OGhidraMCP/extension.properties](OGhidraMCP/extension.properties)
- [OGhidraMCP/src/main/resources/extension.properties](OGhidraMCP/src/main/resources/extension.properties)
- [src/cag/workplans/ghidra_tasks.md](src/cag/workplans/ghidra_tasks.md)
- [src/execution_gate.py](src/execution_gate.py)
- [src/ghidra_client.py](src/ghidra_client.py)
- [src/ghidra_mcp_client.py](src/ghidra_mcp_client.py)
- [tests/debug_scan.py](tests/debug_scan.py)

</details>



This page covers how OGhidraMCP manages simultaneous Ghidra instances, how the plugin allocates ports, how instances are tracked at runtime, and how the Python client discovers and switches between them.

For documentation of the full HTTP API surface exposed by each instance, see [4.2](). For how to build and install the plugin, see [4.4](). For how the Python client wraps these APIs and exposes instance management to the Bridge, see [2.3]().

---

## Overview

OGhidraMCP allows multiple Ghidra Code Browser windows to run concurrently, each serving its own HTTP API on a distinct port. This enables parallel binary analysis — for example, comparing a malware sample against a clean baseline, or processing a batch of files simultaneously.

Each running instance of `GhidraMCPPlugin` is self-contained: it owns its HTTP server, knows its port, and registers itself in a shared in-process map. The Python client can query any instance by port and switch targets at any time.

---

## Port Allocation

### Default and Dynamic Ports

| Priority | Port(s) | Condition |
|---|---|---|
| 1 | `8080` | Always tried first if configured to default |
| 2 | `8192–8201` | Used sequentially if 8080 is occupied |

The plugin defines these as constants in `GhidraMCPPlugin`:

- `DEFAULT_PORT = 8080` — [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:86]()
- `DYNAMIC_PORT_START = 8192` — [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:92]()
- `MAX_PORT_ATTEMPTS = 10` — [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:91]()

This gives a dynamic range of `8192` through `8201`, supporting up to 11 simultaneous instances (1 on 8080 + 10 on the dynamic range).

### `findAvailablePort` Logic

When a new Ghidra window loads the plugin, `startServer()` calls `findAvailablePort(configuredPort)` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:129]() to determine which port to bind.

**Port allocation flowchart:**

```mermaid
flowchart TD
    A["startServer() called"] --> B{"configuredPort != DEFAULT_PORT?"}
    B -- "Yes" --> C{"isPortAvailable(configuredPort)?"}
    C -- "Yes" --> G["Bind to configuredPort"]
    C -- "No" --> D["Warn, fall through to default logic"]
    B -- "No" --> D
    D --> E{"isPortAvailable(DEFAULT_PORT 8080)?"}
    E -- "Yes" --> F["Bind to 8080"]
    E -- "No" --> H["Loop: candidate = DYNAMIC_PORT_START + i\n(i = 0 to MAX_PORT_ATTEMPTS-1)"]
    H --> I{"isPortAvailable(candidate)?"}
    I -- "Yes" --> J["Bind to candidate"]
    I -- "No" --> K{"i < MAX_PORT_ATTEMPTS?"}
    K -- "Yes" --> H
    K -- "No" --> L["throw RuntimeException:\nno open port found"]
```

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:434-457]()

### `isPortAvailable` Check

`isPortAvailable(int port)` performs two checks [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:459-466]():

1. If `activeInstances.containsKey(port)` — rejects ports already owned by another plugin instance in the same JVM.
2. Attempts to open a `ServerSocket` on the port — rejects ports already bound by any OS process.

This two-step check prevents collisions both within a single Ghidra session (multiple plugins) and across separate Ghidra processes.

---

## Instance Registry: `activeInstances`

All running instances register themselves in a static `ConcurrentHashMap`:

```java
public static final Map<Integer, GhidraMCPPlugin> activeInstances = new ConcurrentHashMap<>();
```

[OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:89]()

| Lifecycle Event | Effect on `activeInstances` |
|---|---|
| Plugin loads (`startServer()`) | `activeInstances.put(currentPort, this)` |
| Plugin reloads (server restart) | Old port removed, new port added |
| Plugin unloads (`dispose()`) | `activeInstances.remove(currentPort)` |

Because this map is `static`, it is shared across all `GhidraMCPPlugin` instances within the same Ghidra JVM. This is what makes the `isPortAvailable` check reliable when multiple Code Browser windows are open within one Ghidra process.

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:89-92](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:119-133](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:2015-2027]()

---

## Discovery Endpoints

Each plugin instance exposes two endpoints specifically for instance discovery and identification. These are registered in `startServer()` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:139-155]():

| Endpoint | Method | Response Format | Purpose |
|---|---|---|---|
| `/plugin-version` | GET | JSON | Returns plugin name and API version |
| `/program` | GET | JSON | Returns the name and ID of the currently loaded binary |

These endpoints allow the Python client to probe a port range and determine: (a) whether a valid OGhidraMCP instance is listening, and (b) which binary that instance is analyzing.

---

## Java Plugin: Component Relationships

This diagram maps the class members involved in multi-instance support to their roles:

```mermaid
classDiagram
    class GhidraMCPPlugin {
        +static Map~Integer_GhidraMCPPlugin~ activeInstances
        -HttpServer server
        -int currentPort
        -static int DEFAULT_PORT
        -static int DYNAMIC_PORT_START
        -static int MAX_PORT_ATTEMPTS
        +GhidraMCPPlugin(PluginTool tool)
        -startServer()
        -findAvailablePort(int basePort) int
        -isPortAvailable(int port) boolean
        +dispose()
    }
    class HttpServer {
        +createContext(String path, HttpHandler handler)
        +start()
        +stop(int delay)
    }
    class ConcurrentHashMap {
        +put(int port, GhidraMCPPlugin instance)
        +remove(int port)
        +containsKey(int port) boolean
    }
    GhidraMCPPlugin --> HttpServer : "creates and owns"
    GhidraMCPPlugin --> ConcurrentHashMap : "registers in activeInstances"
```

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:81-111](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:2015-2027]()

---

## Python Client: Instance Management

The `GhidraMCPClient` class in `src/ghidra_client.py` handles instance discovery and switching on the Python side. It maintains an `active_instances` dictionary [src/ghidra_client.py:63]() mapping ports to instance info.

| CLI Command | `GhidraMCPClient` Method | Description |
|---|---|---|
| `instances_list` | `instances_list()` | Returns all known instances (port → program name) |
| `instances_discover` | `instances_discover(start_port, end_port)` | Probes a port range via `/plugin-version` and `/program` |
| `instances_use` | `instances_use(port)` | Switches the client's active base URL to the given port [src/ghidra_client.py:115-117]() |

Discovery works by iterating over a port range and making HTTP GET requests. If a port responds with a valid `plugin_version`, it is recorded. The client's `_get_base_url()` method dynamically selects the URL based on the `current_instance_port` [src/ghidra_client.py:113-117]().

Sources: [src/ghidra_client.py:62-80](), [src/ghidra_client.py:113-117]()

---

## End-to-End Flow: Multiple Instances Starting Up

```mermaid
sequenceDiagram
    participant G1 as "Ghidra Window 1"
    participant G2 as "Ghidra Window 2"
    participant G3 as "Ghidra Window 3"
    participant Map as "activeInstances (ConcurrentHashMap)"
    participant Python as "GhidraMCPClient"

    G1->>Map: findAvailablePort(8080) -> 8080 is free
    Map-->>G1: 8080
    G1->>Map: activeInstances.put(8080, this)
    Note over G1: HTTP server on :8080

    G2->>Map: findAvailablePort(8080) -> 8080 taken
    G2->>Map: isPortAvailable(8192) -> free
    Map-->>G2: 8192
    G2->>Map: activeInstances.put(8192, this)
    Note over G2: HTTP server on :8192

    G3->>Map: findAvailablePort(8080) -> 8080 taken
    G3->>Map: isPortAvailable(8192) -> taken
    G3->>Map: isPortAvailable(8193) -> free
    Map-->>G3: 8193
    G3->>Map: activeInstances.put(8193, this)
    Note over G3: HTTP server on :8193

    Python->>G1: GET :8080/plugin-version -> OK
    Python->>G1: GET :8080/program -> {name: "malware.exe"}
    Python->>G2: GET :8192/plugin-version -> OK
    Python->>G2: GET :8192/program -> {name: "benign.exe"}
    Python->>G3: GET :8193/plugin-version -> OK
    Python->>G3: GET :8193/program -> {name: "library.dll"}
    Note over Python: instances_list shows all 3
```

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:113-421](), [src/ghidra_client.py:86-112]()

---

## Cleanup and Disposal

When a Ghidra window is closed or the plugin is unloaded, `dispose()` is called [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:2015-2027](). It:

1. Removes the instance's port from `activeInstances`.
2. Calls `server.stop(1)` — allows 1 second for in-flight requests to complete before the socket is closed.
3. Nullifies the `server` reference.

This cleanup ensures the freed port becomes available to new Ghidra instances and that `isPortAvailable` gives accurate results.

---

## Configuration: Tool Options

The configured base port is stored in Ghidra's tool options under the category `"GhidraMCP HTTP Server"`, option name `"Server Port"`, defaulting to `8080`. It can be adjusted via `Edit → Tool Options → GhidraMCP HTTP Server` in the Ghidra GUI.

If the configured port is unavailable, `findAvailablePort` falls back to the dynamic range regardless of the configured value, and a warning is logged via `Msg.warn`.

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:84-103]()

---

## Acknowledgment

The multi-instance port allocation design is adapted from the [GhydraMCP](https://github.com/starsong/GhydraMCP) project by starsong and contributors, as noted in the plugin's file header [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1-14]() and the `findAvailablePort` Javadoc [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:423-433]().

---

# Page: Building and Installing

# Building and Installing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OGhidraMCP/build.gradle](OGhidraMCP/build.gradle)
- [OGhidraMCP/extension.properties](OGhidraMCP/extension.properties)
- [OGhidraMCP/gradle.properties.example](OGhidraMCP/gradle.properties.example)
- [OGhidraMCP/src/main/resources/META-INF/MANIFEST.MF](OGhidraMCP/src/main/resources/META-INF/MANIFEST.MF)
- [OGhidraMCP/src/main/resources/extension.properties](OGhidraMCP/src/main/resources/extension.properties)
- [build_ghidra_plugin.bat](build_ghidra_plugin.bat)
- [build_ghidra_plugin.sh](build_ghidra_plugin.sh)

</details>



This page covers how to build the OGhidraMCP Ghidra plugin from source using Gradle and how to install the resulting artifact into Ghidra's Extension Manager. It covers the Java plugin component. For documentation on running the Python application after the plugin is installed, see [Getting Started](#1.1). For the plugin's internal architecture, see [Plugin Architecture](#4.1).

---

## Overview

OGhidraMCP is a Ghidra extension written in Java. It must be compiled against a local Ghidra installation and loaded into Ghidra at runtime. The build system is Gradle, and Ghidra supplies its own `buildExtension.gradle` script that handles extension packaging conventions.

**Build outputs:**

| Artifact | Location | Purpose |
|---|---|---|
| `OGhidraMCP-12.0.3.zip` | `OGhidraMCP/dist/` | The installable extension zip |
| `OGhidraMCP.jar` | `OGhidraMCP/build/libs/` | The compiled extension JAR |

---

## Prerequisites

| Requirement | Version |
|---|---|
| Ghidra | 12.0.3 (target) |
| Java toolchain | Java 21 |
| Gradle | 8.x+ |

The build does **not** pull Ghidra from a remote repository. Instead, it reads Ghidra's JARs directly from a local Ghidra installation directory. This is enforced early in [OGhidraMCP/build.gradle:6-21]().

Sources: [OGhidraMCP/build.gradle:6-34](), [build_ghidra_plugin.sh:6-13]()

---

## Build Configuration

The entire build is defined in [OGhidraMCP/build.gradle]().

### Key configuration values

```groovy
version = "1.0"
ext.ghidraVersion = "12.0.3"
sourceCompatibility = JavaVersion.VERSION_21
targetCompatibility = JavaVersion.VERSION_21
```
[OGhidraMCP/build.gradle:27-34]()

### Locating the Ghidra installation

[OGhidraMCP/build.gradle:6-16]() resolves the Ghidra path in this priority order:

1. Gradle project property `GHIDRA_INSTALL_DIR`
2. Environment variable `GHIDRA_INSTALL_DIR`
3. Fallback string `<PATH_TO_GHIDRA_INSTALLATION>` (causes build failure)

The build scripts `build_ghidra_plugin.sh` and `build_ghidra_plugin.bat` automate this by attempting to read from Ghidra's `lastrun` file if the environment variable is missing [build_ghidra_plugin.sh:15-33](), [build_ghidra_plugin.bat:12-27]().

### Ghidra's extension build script

[OGhidraMCP/build.gradle:24]() applies Ghidra's own extension build script:

```groovy
apply from: new File(ghidraInstallDir, "support/buildExtension.gradle").absolutePath
```

This script (provided by Ghidra) handles the extension packaging format that Ghidra's Extension Manager expects, including the zip structure and manifest metadata defined in `extension.properties` [OGhidraMCP/extension.properties:1-7]().

Sources: [OGhidraMCP/build.gradle:1-34](), [OGhidraMCP/extension.properties:1-7]()

---

## Build Process

**Build configuration → artifact flow:**

```mermaid
flowchart TD
    ENV["GHIDRA_INSTALL_DIR\n(env var or project property)"]
    SH["build_ghidra_plugin.sh/.bat\n(Automated script)"]
    GPROP["gradle.properties\n(Generated)"]
    BG["build.gradle\n(OGhidraMCP/build.gradle)"]
    BGE["buildExtension.gradle\n(support/buildExtension.gradle\ninside Ghidra install)"]
    SRC["GhidraMCPPlugin.java\n(src/main/java/com/lauriewired/)"]
    CP["Ghidra JARs\n(classpath from $GHIDRA_INSTALL_DIR/Ghidra/**/lib/*.jar)"]
    GRADLE["Gradle\n(build tool)"]
    JAR["OGhidraMCP.jar\n(build/libs/)"]
    ZIP["OGhidraMCP-12.0.3.zip\n(dist/)"]

    ENV --> SH
    SH --> GPROP
    GPROP --> BG
    BG --> BGE
    BGE --> GRADLE
    SRC --> GRADLE
    CP --> GRADLE
    GRADLE --> JAR
    GRADLE --> ZIP
```

Sources: [OGhidraMCP/build.gradle:1-34](), [build_ghidra_plugin.sh:42-49](), [build_ghidra_plugin.bat:35-44]()

---

## Step-by-Step Build Instructions

### 1. Set `GHIDRA_INSTALL_DIR`

Set the environment variable to the root of your Ghidra 12.0.3 installation:

**Linux / macOS:**
```sh
export GHIDRA_INSTALL_DIR=/path/to/ghidra_12.0.3_PUBLIC
```

**Windows (PowerShell):**
```powershell
$env:GHIDRA_INSTALL_DIR = "C:\path\to\ghidra_12.0.3_PUBLIC"
```

### 2. Run the Build Script

The project provides helper scripts that handle path normalization and property generation.

**Linux / macOS:**
```sh
./build_ghidra_plugin.sh
```

**Windows:**
```cmd
build_ghidra_plugin.bat
```

These scripts create `OGhidraMCP/gradle.properties` with the correct path [build_ghidra_plugin.sh:42-43]() and execute `gradle buildExtension` [build_ghidra_plugin.sh:48]().

### 3. Locate the output

After a successful build, the installable extension zip will be inside `OGhidraMCP/dist/` [build_ghidra_plugin.sh:54]().

Sources: [build_ghidra_plugin.sh:1-55](), [build_ghidra_plugin.bat:1-58]()

---

## Installing into Ghidra

```mermaid
flowchart LR
    ZIP2["OGhidraMCP zip\n(OGhidraMCP/dist/)"]
    EM["Ghidra Extension Manager\n(File > Install Extensions)"]
    EXTDIR["Ghidra Extensions Directory\n($GHIDRA_INSTALL_DIR/Extensions/\nor ~/.ghidra/.ghidra_*/Extensions/)"]
    PLUGIN["com.lauriewired.GhidraMCPPlugin\n(loaded at Ghidra startup)"]
    HTTP["HttpServer\n(port 8080 or 8192-8202)"]

    ZIP2 -->|"Install via GUI"| EM
    EM --> EXTDIR
    EXTDIR -->|"Ghidra loads on next launch"| PLUGIN
    PLUGIN --> HTTP
```

**Installation steps:**

1. Open Ghidra.
2. Navigate to **File → Install Extensions…**
3. Click the **+** button and select the zip file from `OGhidraMCP/dist/`.
4. Restart Ghidra when prompted.
5. After restart, `GhidraMCPPlugin` (specified in `MANIFEST.MF`) will load automatically [OGhidraMCP/src/main/resources/META-INF/MANIFEST.MF:2]().

Sources: [OGhidraMCP/src/main/resources/META-INF/MANIFEST.MF:1-7](), [OGhidraMCP/extension.properties:1-7]()

---

## Build Artifact to Code Entity Mapping

```mermaid
flowchart TD
    BG2["build.gradle\nghidraVersion = 12.0.3\nJava = VERSION_21"]

    SRC2["GhidraMCPPlugin.java\npackage com.lauriewired\nPlugin-Class in MANIFEST.MF"]

    JAR2["OGhidraMCP.jar\nbuild/libs/OGhidraMCP.jar"]

    BGSCRIPT["buildExtension.gradle\n(Ghidra-supplied)\npackages extension"]

    ZIP3["OGhidraMCP-12.0.3.zip\ndist/"]

    LOADED["com.lauriewired.GhidraMCPPlugin\ninstantiated by Ghidra"]

    HTTPSVR["HttpServer\nstarted in Plugin lifecycle\nexposes HTTP API"]

    BG2 -->|"applies"| BGSCRIPT
    BG2 -->|"compiles"| SRC2
    SRC2 -->|"packaged into"| JAR2
    BGSCRIPT -->|"wraps JAR into"| ZIP3
    JAR2 -->|"Extension Manager installs"| LOADED
    LOADED -->|"creates"| HTTPSVR
```

Sources: [OGhidraMCP/build.gradle:1-34](), [OGhidraMCP/src/main/resources/META-INF/MANIFEST.MF:2-3](), [OGhidraMCP/extension.properties:1-7]()

---

## Common Build Issues

| Symptom | Cause | Fix |
|---|---|---|
| `Ghidra installation not found` | `GHIDRA_INSTALL_DIR` not set | Set the environment variable or ensure Ghidra has been run once to create the `lastrun` file [build_ghidra_plugin.sh:15-32](). |
| `ERROR: Build failed!` | Java version mismatch | Ensure `javac --version` returns Java 21 [build_ghidra_plugin.sh:9-10](). |
| Windows path errors | Backslash escaping in Gradle | The `.bat` script automatically converts `\` to `/` for `gradle.properties` [build_ghidra_plugin.bat:38-40](). |
| Plugin not loading | Version mismatch | Ensure `ghidraVersion` in `build.gradle` matches your installed Ghidra [OGhidraMCP/build.gradle:28](). |

Sources: [OGhidraMCP/build.gradle:6-21](), [build_ghidra_plugin.sh:15-32](), [build_ghidra_plugin.bat:38-40]()

---

# Page: Benchmark Framework

# Benchmark Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/README.md](benchmark/README.md)
- [benchmark/__init__.py](benchmark/__init__.py)
- [benchmark/metrics/__init__.py](benchmark/metrics/__init__.py)
- [benchmark/reports/__init__.py](benchmark/reports/__init__.py)
- [benchmark/runners/__init__.py](benchmark/runners/__init__.py)

</details>



The OGhidra Benchmark Framework is a research-oriented system designed to quantify how accurately an agentic AI can understand decompiled code. It operates by comparing AI-generated summaries of functions (derived from binary analysis in Ghidra) against "ground truth" summaries (derived directly from C/C++ source code) [benchmark/__init__.py:1-24]().

The framework addresses a core research question: *"Can an agentic AI, iteratively exploring a binary through Ghidra, achieve semantic understanding comparable to having the source code?"* [benchmark/README.md:126-131]().

## System Workflow

The benchmark follows a structured pipeline that bridges the gap between raw source code and binary analysis results.

Title: Benchmark Framework Workflow
```mermaid
graph TD
    subgraph "Source Space"
        A["C/C++ Source"] --> B["SourceParser"]
        B --> C["SummaryGenerator"]
        C --> D["Ground Truth Dataset"]
    end

    subgraph "Binary Space"
        E["Binary Executable"] --> F["GhidraMCP"]
        F --> G["OGhidraRunner"]
        D -.->|"Address Mapping"| G
    end

    subgraph "Evaluation Space"
        G --> H["SemanticEvaluator"]
        D --> H
        H --> I["ReportGenerator"]
    end

    [benchmark/ground_truth/source_parser.py] --> B
    [benchmark/ground_truth/summary_generator.py] --> C
    [benchmark/runners/oghidra_runner.py] --> G
    [benchmark/metrics/evaluator.py] --> H
    [benchmark/reports/report_generator.py] --> I
```
Sources: [benchmark/README.md:92-122](), [benchmark/runners/benchmark_runner.py:1-15]()

## Component Overview

The framework is divided into three primary subsystems, each handling a specific stage of the evaluation lifecycle.

### 1. Ground Truth Extraction
The extraction subsystem builds the reference dataset. It uses a `SourceParser` to extract function signatures and comments from C/C++ files, and a `SummaryGenerator` to create high-quality reference summaries from that source information [benchmark/README.md:65-68](). It also handles the critical task of mapping these source functions to their corresponding virtual addresses in the compiled binary via Ghidra [benchmark/README.md:107-108]().

For details, see [Ground Truth Extraction](#5.1).

### 2. Semantic Evaluation Metrics
The `SemanticEvaluator` orchestrates a multi-layered suite of metrics to compare generated summaries against reference summaries [benchmark/metrics/evaluator.py:15-16](). It combines traditional NLP metrics with modern embedding-based similarity to provide a holistic "Combined Score" [benchmark/README.md:21-30]().

| Metric | Role | File Reference |
| :--- | :--- | :--- |
| **BERTScore** | Contextual embedding similarity | [benchmark/metrics/bert_score.py]() |
| **SentenceBERT** | Fast cosine similarity | [benchmark/metrics/sentence_bert.py]() |
| **ROUGE-L** | Content coverage baseline | [benchmark/metrics/rouge.py]() |
| **LLM-as-Judge** | Qualitative quality assessment | [benchmark/metrics/llm_judge.py]() |

For details, see [Semantic Evaluation Metrics](#5.2).

### 3. Benchmark Runner and Reports
The `BenchmarkRunner` is the central orchestrator that executes the actual tests [benchmark/runners/benchmark_runner.py:9-10](). It utilizes the `OGhidraRunner` to drive the agentic loop through specific functions in the binary, collecting the AI's interpretations [benchmark/runners/oghidra_runner.py:10-15](). Once execution is complete, the `ReportGenerator` produces detailed statistical analysis in Markdown, HTML, CSV, and JSON formats [benchmark/reports/report_generator.py:8-12]().

For details, see [Benchmark Runner and Reports](#5.3).

## Data Flow: Source to Metrics

This diagram illustrates how code entities (functions) transition from the "Natural Language Space" of source comments to the "Code Entity Space" of binary addresses and finally into numerical scores.

Title: Entity Transformation Map
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        S_COMM["Source Comments"]
        REF_SUM["Reference Summary"]
    end

    subgraph "Code Entity Space"
        FUNC["FunctionNode"]
        ADDR["Binary Address"]
        DECOMP["Decompiled Code"]
    end

    subgraph "Metric Space"
        VEC["Embeddings"]
        SCORE["Combined Score"]
    end

    S_COMM -->|"SummaryGenerator"| REF_SUM
    FUNC -->|"SourceParser"| S_COMM
    FUNC -->|"Ghidra Mapping"| ADDR
    ADDR -->|"GhidraMCP"| DECOMP
    DECOMP -->|"OGhidraRunner"| GEN_SUM["Generated Summary"]
    
    REF_SUM -->|"SentenceBERT"| VEC
    GEN_SUM -->|"SentenceBERT"| VEC
    VEC -->|"Cosine Similarity"| SCORE
```
Sources: [benchmark/ground_truth/extractor.py:28-35](), [benchmark/metrics/__init__.py:8-12](), [benchmark/README.md:53-74]()

## CLI Usage
The framework provides a unified command-line interface via `benchmark.cli` for all major operations:
* `extract`: Build a ground truth dataset from a source repository [benchmark/README.md:35-40]().
* `run`: Execute the benchmark against a specific binary using OGhidra [benchmark/README.md:42-45]().
* `evaluate`: Perform a quick semantic comparison between two arbitrary text strings [benchmark/README.md:47-51]().

Sources: [benchmark/README.md:32-51](), [benchmark/cli.py]()

---

# Page: Ground Truth Extraction

# Ground Truth Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/ground_truth/__init__.py](benchmark/ground_truth/__init__.py)
- [benchmark/ground_truth/extractor.py](benchmark/ground_truth/extractor.py)
- [benchmark/ground_truth/source_parser.py](benchmark/ground_truth/source_parser.py)
- [benchmark/ground_truth/summary_generator.py](benchmark/ground_truth/summary_generator.py)

</details>



The Ground Truth Extraction subsystem is responsible for creating high-fidelity reference datasets from original C/C++ source code. These datasets serve as the "gold standard" against which OGhidra's AI-driven reverse engineering performance is measured. The system extracts structural data (signatures), documentation (comments), and behavioral summaries (LLM-generated) to create a comprehensive `GroundTruthDataset`.

### System Orchestration

The extraction process is orchestrated by the `GroundTruthExtractor` class, which coordinates file discovery, parsing, and summary generation.

**Data Flow: Source to Dataset**

1.  **Discovery**: The extractor scans the source directory for C/C++ files using configurable glob patterns [benchmark/ground_truth/extractor.py:178-186]().
2.  **Parsing**: The `SourceCodeParser` extracts function definitions, line numbers, and docstrings [benchmark/ground_truth/extractor.py:189-195]().
3.  **Summarization**: If enabled, the `SourceSummaryGenerator` uses an LLM to produce a behavioral description of the function based on its original source code [benchmark/ground_truth/extractor.py:202-209]().
4.  **Serialization**: The resulting data is encapsulated in a `GroundTruthDataset` and saved as a JSON file [benchmark/ground_truth/extractor.py:101-105]().

**Ground Truth Entity Mapping**

This diagram illustrates how source-level entities are mapped to the `FunctionGroundTruth` data structure.

| Entity Type | Source Entity | System Data Field |
| :--- | :--- | :--- |
| **Identity** | `void my_func(int x)` | `signature`, `function_name` |
| **Location** | `main.c` line 42 | `source_file`, `line_number` |
| **Documentation** | `/** Doxygen */` | `original_docstring` |
| **Implementation** | `{ ... body ... }` | `source_code` |
| **AI Reference** | LLM Interpretation | `llm_source_summary` |

**Sources:** [benchmark/ground_truth/extractor.py:28-60](), [benchmark/ground_truth/extractor.py:117-154]()

---

### Source Code Parsing

The `SourceCodeParser` uses regex-based extraction to identify function boundaries and associated metadata without requiring external dependencies like `libclang` [benchmark/ground_truth/source_parser.py:8-9]().

#### Implementation Details
*   **Function Detection**: Uses a multi-line regex (`function_def`) to capture return types, names, parameters, and balanced curly-brace bodies [benchmark/ground_truth/source_parser.py:39-53]().
*   **Comment Association**: The `_find_preceding_comment` method searches the 500 characters immediately preceding a function definition to locate Doxygen (`/**`, `///`) or standard C-style (`/*`) comments [benchmark/ground_truth/source_parser.py:184-212]().
*   **Heuristics**: The parser filters out C keywords (e.g., `if`, `while`, `struct`) that might match function patterns and calculates a simple `complexity_score` based on the function body [benchmark/ground_truth/source_parser.py:59-85](), [benchmark/ground_truth/source_parser.py:163]().

**Parser Internal Logic**

```mermaid
graph TD
    subgraph "SourceCodeParser.parse_file"
        A["Read file content"] --> B["PATTERNS['function_def'] search"]
        B --> C{"Is Keyword?"}
        C -- "Yes" --> B
        C -- "No" --> D["_find_preceding_comment"]
        D --> E["_estimate_complexity"]
        E --> F["_extract_tags"]
        F --> G["Create FunctionGroundTruth"]
    end
```

**Sources:** [benchmark/ground_truth/source_parser.py:22-56](), [benchmark/ground_truth/source_parser.py:132-182]()

---

### LLM Summary Generation

The `SourceSummaryGenerator` produces the "ideal" behavioral summary that the AI should ideally achieve when analyzing the decompiled version of the same function.

#### The Summary Prompt
The system uses the `SOURCE_SUMMARY_PROMPT` to instruct the LLM. It provides the function name, signature, original source code, and any extracted docstrings [benchmark/ground_truth/summary_generator.py:19-48](). The prompt specifically asks for:
1. Primary Purpose
2. Key Operations
3. Inputs/Outputs
4. Side Effects

#### Handling Large Functions
To stay within LLM context limits, the generator truncates source code at a configurable `max_source_chars` (default 4000) [benchmark/ground_truth/summary_generator.py:64-78]().

**Summary Generation Flow**

```mermaid
graph LR
    subgraph "SourceSummaryGenerator.generate_summary"
        A["FunctionGroundTruth Object"] --> B["Truncate source_code"]
        B --> C["Format SOURCE_SUMMARY_PROMPT"]
        C --> D["OllamaClient.generate"]
        D --> E["_clean_summary (Strip MD headers)"]
        E --> F["llm_source_summary"]
    end
```

**Sources:** [benchmark/ground_truth/summary_generator.py:51-80](), [benchmark/ground_truth/summary_generator.py:82-127]()

---

### Binary Mapping and Dataset Structure

Once the source is parsed and summaries are generated, the dataset can be augmented with binary-specific information.

#### Data Structures
*   **`FunctionGroundTruth`**: A dataclass containing identity, source artifacts, LLM summaries, and binary mapping fields like `binary_address` and `optimization_level` [benchmark/ground_truth/extractor.py:28-60]().
*   **`GroundTruthDataset`**: A container for the entire project, including metadata about the compiler, version, and aggregate statistics (e.g., `functions_with_docstrings`) [benchmark/ground_truth/extractor.py:64-114]().

#### Binary Mapping (Ghidra Integration)
The `binary_address` field is typically populated after the source code is compiled into a binary. During the benchmark run, OGhidra uses Ghidra's symbol table to map the `function_name` from the `FunctionGroundTruth` object to a specific virtual address in the loaded program [benchmark/ground_truth/extractor.py:45-49]().

**Dataset Schema Overview**

| Field | Description | Source |
| :--- | :--- | :--- |
| `name` | Dataset name | `GroundTruthDataset.name` |
| `functions` | List of function objects | `GroundTruthDataset.functions` |
| `source_project` | Path to original source | `GroundTruthDataset.source_project` |
| `total_functions` | Count of extracted entities | `GroundTruthDataset.total_functions` |

**Sources:** [benchmark/ground_truth/extractor.py:64-99](), [benchmark/ground_truth/extractor.py:145-169]()

---

# Page: Semantic Evaluation Metrics

# Semantic Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/__init__.py](benchmark/__init__.py)
- [benchmark/metrics/__init__.py](benchmark/metrics/__init__.py)
- [benchmark/metrics/bert_score.py](benchmark/metrics/bert_score.py)
- [benchmark/metrics/evaluator.py](benchmark/metrics/evaluator.py)
- [benchmark/metrics/llm_judge.py](benchmark/metrics/llm_judge.py)
- [benchmark/metrics/rouge.py](benchmark/metrics/rouge.py)
- [benchmark/metrics/sentence_bert.py](benchmark/metrics/sentence_bert.py)

</details>



The Semantic Evaluation system in OGhidra provides a unified framework for measuring the quality of AI-generated function summaries compared to ground truth documentation extracted from source code [benchmark/metrics/evaluator.py:1-16](). It employs a multi-layered approach combining traditional n-gram metrics, contextual embeddings, and qualitative LLM judgment to provide a comprehensive score of semantic understanding [benchmark/metrics/__init__.py:1-12]().

## SemanticEvaluator Orchestration

The `SemanticEvaluator` class serves as the central manager for all metric plugins [benchmark/metrics/evaluator.py:89-95](). It handles lazy initialization of heavy transformer models, manages GPU acceleration settings, and provides a unified `evaluate()` method for both single pairs and batch processing [benchmark/metrics/evaluator.py:102-125]().

### Lazy Initialization and Resource Management
To minimize startup overhead, metrics are only instantiated upon the first call to `_lazy_init()` [benchmark/metrics/evaluator.py:127-132](). This allows the system to remain functional even if specific dependencies (like `bert-score` or `sentence-transformers`) are missing, by gracefully logging warnings and excluding those metrics from the final score [benchmark/metrics/evaluator.py:133-165]().

### Metric Data Flow
The following diagram illustrates how the `SemanticEvaluator` bridges the "Natural Language Space" (summaries) with the metric calculation logic.

**Metric Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Reference Summary (Source)"]
        B["Generated Summary (Decompiled)"]
    end

    subgraph "SemanticEvaluator"
        C["evaluate()"]
        D["_lazy_init()"]
    end

    subgraph "Metric Plugins"
        E["BERTScoreMetric"]
        F["SentenceBERTMetric"]
        G["RougeMetric"]
        H["LLMJudgeMetric"]
    end

    A --> C
    B --> C
    C --> D
    D -.-> E
    D -.-> F
    D -.-> G
    D -.-> H
    
    E --> I["EvaluationResult"]
    F --> I
    G --> I
    H --> I
```
Sources: [benchmark/metrics/evaluator.py:89-132](), [benchmark/metrics/evaluator.py:171-205]()

---

## Metric Plugins

OGhidra utilizes four distinct metrics to capture different aspects of summary quality:

### 1. BERTScore (`bert_score_f1`)
Uses contextual embeddings from transformer models (defaulting to `roberta-large`) to compute similarity [benchmark/metrics/bert_score.py:19-32](). Unlike traditional overlap metrics, BERTScore can recognize paraphrases and semantic equivalence by comparing token-level embeddings [benchmark/metrics/bert_score.py:5-9]().
*   **Implementation:** `BERTScoreMetric` class [benchmark/metrics/bert_score.py:19]().
*   **Key Function:** `score(candidate, reference)` returns the F1 harmonic mean of precision and recall [benchmark/metrics/bert_score.py:68-90]().

### 2. SentenceBERT (`sbert_cosine`)
Generates dense vector embeddings for the entire summary and computes the cosine similarity [benchmark/metrics/sentence_bert.py:5-9](). It is significantly faster than BERTScore while maintaining high semantic accuracy [benchmark/metrics/sentence_bert.py:19-30]().
*   **Implementation:** `SentenceBERTMetric` class [benchmark/metrics/sentence_bert.py:19]().
*   **Default Model:** `all-MiniLM-L6-v2` [benchmark/metrics/sentence_bert.py:34]().

### 3. ROUGE-L (`rouge_l`)
Measures the Longest Common Subsequence (LCS) between the candidate and reference [benchmark/metrics/rouge.py:20-29](). This serves as a structural baseline to ensure the AI is covering the same technical content as the ground truth [benchmark/metrics/rouge.py:5-9]().
*   **Implementation:** `RougeMetric` class [benchmark/metrics/rouge.py:20]().

### 4. LLM-as-Judge (`llm_judge`)
Uses a large language model (via `OllamaClient`) to perform a qualitative assessment based on structured criteria: Semantic Accuracy, Completeness, Technical Precision, and Clarity [benchmark/metrics/llm_judge.py:21-54]().
*   **Implementation:** `LLMJudgeMetric` class [benchmark/metrics/llm_judge.py:71-82]().
*   **Scoring:** Ratings are collected on a 1-5 scale and normalized to a 0.0-1.0 range [benchmark/metrics/llm_judge.py:107-119]().

---

## Combined Scoring and Results

The evaluation results are encapsulated in the `EvaluationResult` dataclass [benchmark/metrics/evaluator.py:28-36](). This class calculates a final `combined_score` using a weighted average of the available metrics [benchmark/metrics/evaluator.py:39-40]().

### Weighting Logic
The default weighting favors embedding-based semantic similarity over literal text overlap:

| Metric | Weight | Rationale |
| :--- | :--- | :--- |
| **BERTScore** | 35% | High correlation with human semantic judgment. |
| **SentenceBERT** | 35% | Robust global semantic similarity. |
| **ROUGE-L** | 15% | Ensures structural and keyword coverage. |
| **LLM-Judge** | 15% | Provides nuanced qualitative correction. |

[benchmark/metrics/evaluator.py:41-46]()

### Data Structure Mapping
The following diagram bridges the `EvaluationResult` data structure to the code entities and metrics that populate it.

**Evaluation Result Entity Mapping**
```mermaid
classDiagram
    class EvaluationResult {
        +String function_id
        +String generated_summary
        +String reference_summary
        +Dict scores
        +float combined_score
        +to_dict()
    }

    class BaseMetric {
        <<interface>>
        +name() String
        +score(cand, ref) float
        +batch_score(cands, refs) List~float~
    }

    EvaluationResult "1" *-- "4" BaseMetric : scores
    BaseMetric <|-- BERTScoreMetric
    BaseMetric <|-- SentenceBERTMetric
    BaseMetric <|-- RougeMetric
    BaseMetric <|-- LLMJudgeMetric
```
Sources: [benchmark/metrics/evaluator.py:28-67](), [benchmark/metrics/evaluator.py:70-87]()

### Batch Processing
For performance, the `SemanticEvaluator` supports batch scoring via `evaluate_batch()` [benchmark/metrics/evaluator.py:211-218](). This method groups summaries and passes them to the vectorized implementations of the underlying metrics (e.g., `BERTScoreMetric.batch_score`), which significantly reduces GPU context switching and model inference time [benchmark/metrics/bert_score.py:92-115](), [benchmark/metrics/sentence_bert.py:95-118]().

Sources: [benchmark/metrics/evaluator.py:211-235](), [benchmark/metrics/bert_score.py:92-115](), [benchmark/metrics/sentence_bert.py:95-118]()

---

# Page: Benchmark Runner and Reports

# Benchmark Runner and Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/README.md](benchmark/README.md)
- [benchmark/cli.py](benchmark/cli.py)
- [benchmark/reports/__init__.py](benchmark/reports/__init__.py)
- [benchmark/reports/report_generator.py](benchmark/reports/report_generator.py)
- [benchmark/runners/__init__.py](benchmark/runners/__init__.py)
- [benchmark/runners/benchmark_runner.py](benchmark/runners/benchmark_runner.py)
- [benchmark/runners/oghidra_runner.py](benchmark/runners/oghidra_runner.py)

</details>



The Benchmark Runner is the central orchestration layer of the OGhidra benchmark framework. It coordinates the interaction between the ground truth datasets (derived from source code), the live OGhidra analysis engine (running against decompiled binaries), and the semantic evaluation metrics. The system is designed to answer a core research question: how closely does an AI's understanding of decompiled code match its understanding of the original source code?

## Benchmark Orchestration

The `BenchmarkRunner` class in `benchmark/runners/benchmark_runner.py` manages the end-to-end execution of a benchmark suite. It utilizes a `BenchmarkConfig` to define execution parameters and filters, then iterates through a `GroundTruthDataset` to generate and evaluate AI summaries.

### BenchmarkConfig Parameters
The `BenchmarkConfig` dataclass [benchmark/runners/benchmark_runner.py:25-44]() controls the behavior of the run:
*   **Evaluation Settings**: `include_context` (enables caller/callee analysis), `include_llm_judge` (toggles qualitative LLM scoring), and `use_gpu` (for local embedding models).
*   **Filtering**: `min_complexity` and `max_complexity` [benchmark/runners/benchmark_runner.py:37-38]() allow the runner to skip trivial or overly complex functions based on the dataset's complexity scores.
*   **Output**: `save_intermediate` ensures results are written to disk during the run to prevent data loss [benchmark/runners/benchmark_runner.py:42-43]().

### Data Flow: Runner Orchestration
The following diagram illustrates how `BenchmarkRunner` coordinates the `OGhidraRunner` for analysis and the `SemanticEvaluator` for scoring.

**Benchmark Execution Flow**
```mermaid
graph TD
    subgraph "BenchmarkRunner.run()"
        START["Start Run"] --> FILTER["_filter_functions()"]
        FILTER --> LOOP["For each FunctionGroundTruth"]
        
        subgraph "Per-Function Pipeline"
            LOOP --> OG_RUN["OGhidraRunner.analyze_function()"]
            OG_RUN --> EVAL["SemanticEvaluator.evaluate()"]
            EVAL --> RESULT["Create FunctionBenchmarkResult"]
        end
        
        RESULT --> COLLECT["Collect Results List"]
        COLLECT --> STATS["_compute_statistics()"]
        STATS --> SAVE["BenchmarkResults.save()"]
        SAVE --> END["End Run"]
    end

    subgraph "External Components"
        OG_RUN -.-> BRIDGE["Bridge (src/bridge.py)"]
        BRIDGE -.-> GHIDRA["Ghidra (via GhidraMCP)"]
        BRIDGE -.-> OLLAMA["Ollama (LLM)"]
        EVAL -.-> METRICS["BERTScore / SBERT / ROUGE"]
    end
```
Sources: [benchmark/runners/benchmark_runner.py:111-210](), [benchmark/runners/oghidra_runner.py:32-77]()

## OGhidra Analysis Integration

The `OGhidraRunner` [benchmark/runners/oghidra_runner.py:32-41]() serves as the "candidate generator." It interfaces with the `Bridge` to simulate how a human analyst might use OGhidra to understand a function.

### Context Gathering
If `include_context` is enabled, the runner performs a multi-step context collection [benchmark/runners/oghidra_runner.py:125-166]():
1.  **Callers**: Retrieves up to 3 Xrefs to the target function using `ghidra.get_xrefs_to()`.
2.  **Callees**: Retrieves up to 3 Xrefs from the target function using `ghidra.get_xrefs_from()`.
3.  **Decompilation**: Decompiles these related functions and includes the first 1,000 characters of each in the analysis prompt [benchmark/runners/oghidra_runner.py:141-157]().

### Analysis Prompting
The runner builds a specialized prompt that mirrors the OGhidra `enumerate-binary` format [benchmark/runners/oghidra_runner.py:182-201](). It provides the target function's decompiled code and any gathered contextual information to the LLM via `bridge.ollama.generate()`.

Sources: [benchmark/runners/oghidra_runner.py:63-124](), [benchmark/runners/oghidra_runner.py:182-201]()

## Statistical Aggregation and Results

Once all functions are analyzed, the `BenchmarkRunner` computes aggregate statistics to provide a high-level view of model performance.

### Metrics and Aggregates
The `_compute_statistics` method [benchmark/runners/benchmark_runner.py:265-310]() calculates:
*   **Semantic Scores**: Mean, standard deviation, median, min, and max for `BERTScore`, `SentenceBERT`, `ROUGE-L`, and `LLM-Judge`.
*   **Combined Score**: A weighted average of all active metrics.
*   **Name Accuracy**: The percentage of `suggested_name` values that exactly match the `ground_truth_name` [benchmark/runners/benchmark_runner.py:297-303]().
*   **Timing**: Average analysis time per function.

### Data Persistence
Results are encapsulated in the `BenchmarkResults` dataclass [benchmark/runners/benchmark_runner.py:72-90](), which supports serialization to a standardized JSON format via `to_dict()` [benchmark/runners/benchmark_runner.py:91-102]().

Sources: [benchmark/runners/benchmark_runner.py:47-110](), [benchmark/runners/benchmark_runner.py:265-310]()

## Report Generation

The `ReportGenerator` [benchmark/reports/report_generator.py:19-28]() transforms raw JSON results into human-readable and machine-processable formats.

| Format | Purpose | Key Features |
| :--- | :--- | :--- |
| **Markdown** | Documentation | Executive summary table, individual metric stats, and Top/Bottom 10 performance lists [benchmark/reports/report_generator.py:42-188](). |
| **HTML** | Interactive Review | Dark-themed dashboard with CSS-styled score cards, sortable tables, and interpretation guides [benchmark/reports/report_generator.py:190-205](). |
| **CSV** | Data Analysis | Flattened per-function scores suitable for spreadsheet software or further statistical processing. |
| **JSON** | Automation | Complete dump of the `BenchmarkResults` object for programmatic ingestion. |

Sources: [benchmark/reports/report_generator.py:1-205]()

## CLI Interface

The benchmark system is primarily accessed via the `benchmark.cli` module, which provides a unified interface for the entire lifecycle.

**CLI Command Structure**
```mermaid
graph LR
    CLI["python -m benchmark.cli"] --> EXTRACT["extract"]
    CLI --> RUN["run"]
    CLI --> EVAL["evaluate"]
    CLI --> REPORT["report"]

    EXTRACT -- "Source Parser" --> GT["Ground Truth JSON"]
    GT -- "BenchmarkRunner" --> RUN
    RUN -- "Bridge/Ghidra" --> RES["Results JSON"]
    RES -- "ReportGenerator" --> REPORT
    EVAL -- "SemanticEvaluator" --> OUT["Single Score"]
```

### Key Commands
*   **`extract`**: Invokes `GroundTruthExtractor` to parse C/C++ source and generate reference summaries [benchmark/cli.py:34-75]().
*   **`run`**: The main execution command. It initializes the `Bridge`, maps binary addresses if missing, and executes the `BenchmarkRunner` [benchmark/cli.py:78-148]().
*   **`evaluate`**: A utility for quick comparison of two arbitrary strings without requiring a full dataset or Ghidra connection [benchmark/cli.py:150-173]().
*   **`report`**: Re-generates reports from an existing `results.json` file [benchmark/cli.py:175-200]().

Sources: [benchmark/cli.py:1-200](), [benchmark/README.md:32-51]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/README.md](tests/README.md)
- [tests/__init__.py](tests/__init__.py)

</details>



The OGhidra testing infrastructure provides a multi-layered approach to verifying the integrity of the agentic loop, the stability of the Ghidra MCP connection, and the quality of LLM-generated analysis. The suite is divided between standard unit tests for core logic and specialized diagnostic utilities for analyzing performance and data quality.

### Overview of Testing Strategy

OGhidra's test suite ensures that the Python application can correctly orchestrate complex reverse engineering tasks. The infrastructure focuses on four primary areas:
1.  **Command Normalization**: Ensuring the `Bridge` correctly parses and executes `EXECUTE: tool_name(params)` patterns [tests/README.md:24-31]().
2.  **State Management**: Validating the `ContextBudget`, `ResultCache`, and session pruning logic.
3.  **Tool Reliability**: Verifying that all 27+ HTTP endpoints in the `GhidraMCPClient` function as expected against a live Ghidra instance [tests/README.md:19-23]().
4.  **Security Analysis**: Testing specialized detection algorithms for malware patterns and security checklists.

The testing environment utilizes synthetic code samples and generic memory addresses to ensure research safety [tests/README.md:5-14]().

### Testing Architecture and Entity Mapping

The following diagram maps the testing components to the core system entities they validate.

**Test-to-Entity Mapping**
```mermaid
graph TD
    subgraph "Testing Suite"
        TT["test_tool_calls.py"]
        TB["test_bridge.py"]
        TS["test_session_compactor.py"]
        TC["test_coverage_tracker.py"]
    end

    subgraph "Core System (src/)"
        GMC["GhidraMCPClient"]
        BR["Bridge"]
        SMC["SessionCompactor"]
        CVT["CoverageTracker"]
    end

    TT -- "Validates Endpoints" --> GMC
    TB -- "Tests Agentic Loop" --> BR
    TS -- "Tests Memory Pruning" --> SMC
    TC -- "Tests Security Checklist" --> CVT

    style TT stroke-dasharray: 5 5
    style TB stroke-dasharray: 5 5
    style TS stroke-dasharray: 5 5
    style TC stroke-dasharray: 5 5
```
Sources: [tests/README.md:37-38](), [tests/README.md:24-31]()

### Test Execution Flow

The testing infrastructure assumes a live connection to Ghidra, as the suite no longer supports a mock mode for tool execution [tests/README.md:32-33]().

**Tool Validation Flow**
```mermaid
sequenceDiagram
    participant T as test_tool_calls.py
    participant C as CommandParser
    participant G as GhidraMCPClient
    participant H as Ghidra HTTP API

    T->>C: Submit EXECUTE string
    C->>C: Regex Extraction
    C->>G: Invoke Method (e.g., list_strings)
    G->>H: HTTP Request (e.g., /list_strings)
    H-->>G: JSON Response
    G-->>T: Validated Object
```
Sources: [tests/README.md:24-31](), [tests/README.md:17-23]()

---

### [Unit Tests](#6.1)
The unit test suite, located in the `tests/` directory, provides comprehensive coverage of the application's internal logic. This includes testing the `Bridge` class for command normalization and implied action detection, verifying memory access via `test_read_bytes.py`, and ensuring the `ExecutionGatekeeper` correctly triggers safety gates. It also covers session management components like the `LeadTracker` priority queue and the `SessionCompactor` for pruning conversation history.

For details on running the suite and specific test cases, see [Unit Tests](#6.1).

### [Diagnostic and Analysis Utilities](#6.2)
Beyond standard unit tests, OGhidra includes a suite of diagnostic tools for performance tuning and data validation. These utilities allow developers to analyze LLM interaction logs for token usage and timing (`analyze_logs.py`), evaluate embedding model quality through similarity sweeps (`embedding_similarity_sweep.py`), and validate complex reverse engineering tasks like function pointer table detection.

For details on using these diagnostic scripts, see [Diagnostic and Analysis Utilities](#6.2).

---
**Sources:**
- [tests/README.md:1-65]()
- [tests/__init__.py:1-4]()

---

# Page: Unit Tests

# Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/coverage_tracker.py](src/coverage_tracker.py)
- [src/lead_tracker.py](src/lead_tracker.py)
- [tests/test_bridge.py](tests/test_bridge.py)
- [tests/test_command_normalization.py](tests/test_command_normalization.py)
- [tests/test_context_manager.py](tests/test_context_manager.py)
- [tests/test_coverage_tracker.py](tests/test_coverage_tracker.py)
- [tests/test_execution_gate.py](tests/test_execution_gate.py)
- [tests/test_extended_api.py](tests/test_extended_api.py)
- [tests/test_lead_tracker.py](tests/test_lead_tracker.py)
- [tests/test_read_bytes.py](tests/test_read_bytes.py)
- [tests/test_session_compactor.py](tests/test_session_compactor.py)
- [tests/test_summary_extraction.py](tests/test_summary_extraction.py)
- [tests/test_tool_calls.py](tests/test_tool_calls.py)
- [tests/test_user_question.py](tests/test_user_question.py)

</details>



The OGhidra unit test suite, located in the `tests/` directory, provides comprehensive verification of the agentic loop, context management, command parsing, and specialized security tracking components. The suite is designed to ensure reliability in the interaction between the Python bridge and the GhidraMCP plugin.

## Running the Suite

The suite is designed to be run using `pytest`. While some tests (like `test_read_bytes.py`) require a live Ghidra instance with the OGhidraMCP plugin active, the core logic tests use mocks to allow for standalone execution.

```bash
# Run all tests
pytest tests/

# Run a specific test file
pytest tests/test_bridge.py

# Run with stdout enabled for debugging
pytest -s tests/test_context_manager.py
```
Sources: [tests/test_read_bytes.py:12-14](), [tests/test_bridge.py:134-134]()

---

## Command Normalization and Parsing

The system employs robust normalization to bridge the gap between LLM-generated command strings and the strict Python/Ghidra API requirements.

### Bridge Normalization (`test_bridge.py`, `test_command_normalization.py`)
The `Bridge` class implements `_normalize_command_name` to handle common LLM variations:
*   **Case Conversion:** Automatically converts `camelCase` (common in Ghidra/Java) to `snake_case` (Python standard) using regex patterns `[tests/test_command_normalization.py:52-54]()`.
*   **Existence Checking:** If a converted `snake_case` name exists as a method on the `GhidraMCPClient`, it is preferred. If the original `camelCase` exists, it is preserved `[tests/test_bridge.py:111-124]()`.

### Parameter Standardization (`test_command_normalization.py`)
The `CommandParser` class handles data cleaning for tool arguments:
*   **Address Cleaning:** Removes `0x` and `FUN_` prefixes from hex strings to ensure compatibility with Ghidra's internal address representation `[tests/test_command_normalization.py:123-136]()`.
*   **Key Mapping:** Standardizes parameter keys (e.g., converting `function_address` or `functionAddress` to a uniform `address` format where required) `[tests/test_command_normalization.py:105-121]()`.

**Command Normalization Data Flow**
```mermaid
graph TD
    A["LLM Response Text"] --> B["CommandParser.extract_commands"]
    B --> C["Raw Command & Params"]
    C --> D["Bridge._normalize_command_name"]
    D --> E["CommandParser._validate_and_transform_params"]
    E --> F["GhidraMCPClient Call"]
    
    subgraph "Normalization Logic"
        D -- "camelCase -> snake_case" --> D
        E -- "Strip '0x' / 'FUN_'" --> E
        E -- "Key Standardization" --> E
    end
```
Sources: [tests/test_bridge.py:57-81](), [tests/test_command_normalization.py:39-136]()

---

## Context Management (`test_context_manager.py`)

The `ContextManager` ensures that the LLM's finite context window is utilized efficiently through budgeting and smart truncation.

### Key Components
*   **ContextBudget:** Tracks token usage across different categories: `system`, `execution`, `history`, and `response`. It uses a character-to-token estimation (approx. 4 chars per token) to prevent context overflow `[tests/test_context_manager.py:25-58]()`.
*   **ResultCache:** Stores full tool outputs and provides unique `result_id` references. This allows the system to pass small "excerpts" to the LLM while keeping the full data available for retrieval if needed `[tests/test_context_manager.py:61-96]()`.
*   **Smart Truncation:** Implements specialized truncation logic based on the tool type. For example, `list_functions` results are truncated by line, while `read_bytes` hex dumps are truncated at 16-byte boundaries `[tests/test_context_manager.py:147-182]()`.

**Context Management Entity Map**
```mermaid
classDiagram
    class ContextBudget {
        +total_budget: int
        +execution_fraction: float
        +add_usage(category, text)
        +can_fit(text, category) bool
    }
    class ResultCache {
        +max_cache_size: int
        +store(tool_name, params, result) ResultRecord
        +get(result_id) ResultRecord
    }
    class ContextManager {
        +process_result(tool, params, result)
        +get_full_result(result_id)
        -_smart_truncate(text, limit, tool)
    }
    ContextManager --> ContextBudget : uses
    ContextManager --> ResultCache : uses
```
Sources: [tests/test_context_manager.py:18-22](), [src/context_manager.py:1-112]()

---

## Safety and Control Infrastructure

### Execution Gatekeeper (`test_execution_gate.py`)
The `ExecutionGatekeeper` provides a safety mechanism that can pause the agentic loop.
*   **Artifact Detection:** Scans tool results for critical security patterns such as `SeTakeOwnershipPrivilege`, `WriteProcessMemory` (injection), or hardcoded C2 IP addresses `[tests/test_execution_gate.py:36-84]()`.
*   **Doom-Loop Detection:** Detects repetitive tool calls with identical parameters. If the same non-investigation tool (e.g., `rename_function`) is called repeatedly beyond a threshold (default 3), the gate triggers a `PAUSE` `[tests/test_execution_gate.py:113-147]()`.

### Session Compactor (`test_session_compactor.py`)
The `SessionCompactor` manages long-term session health.
*   **Threshold Detection:** Triggers when context usage exceeds a configured percentage (e.g., 75%) of the budget `[tests/test_session_compactor.py:52-73]()`.
*   **Pruning Strategy:** Deterministically replaces older tool outputs with `[PRUNED]` markers while protecting the most recent `N` results `[tests/test_session_compactor.py:92-115]()`.
*   **Compaction Strategy:** Optionally uses an LLM to summarize previous steps into a concise narrative, preserving semantic meaning while freeing up tokens `[tests/test_session_compactor.py:152-184]()`.

Sources: [tests/test_execution_gate.py:15-16](), [tests/test_session_compactor.py:15-16]()

---

## Security Analysis Trackers

OGhidra includes specialized trackers to ensure systematic binary analysis.

### Lead Tracker (`test_lead_tracker.py`)
The `LeadTracker` manages a prioritized queue of investigation targets.
*   **Priority Queue:** Sorts leads by `HIGH`, `MEDIUM`, and `LOW`. The system forces the AI to address `HIGH` priority leads before moving to new areas `[src/lead_tracker.py:66-70](), [tests/test_lead_tracker.py:29-38]()`.
*   **Analysis Parsing:** Automatically extracts leads from LLM responses using markdown patterns (e.g., `- [HIGH] 0x...`) `[src/lead_tracker.py:71-96](), [tests/test_lead_tracker.py:39-53]()`.

### Coverage Tracker (`test_coverage_tracker.py`)
The `CoverageTracker` maintains a security checklist (e.g., `service_management`, `privilege_escalation`, `network_comms`).
*   **Auto-Marking:** Automatically marks a category as "covered" if relevant APIs (like `CreateServiceW`) or strings appear in any tool result `[src/coverage_tracker.py:125-167](), [tests/test_coverage_tracker.py:73-115]()`.
*   **Checklist Injection:** The uncovered areas are injected into the agent's prompt to remind it of unexplored attack surfaces `[src/coverage_tracker.py:169-172](), [tests/test_coverage_tracker.py:140-145]()`.

Sources: [src/lead_tracker.py:31-38](), [src/coverage_tracker.py:36-84](), [tests/test_lead_tracker.py:5-7](), [tests/test_coverage_tracker.py:10-12]()

---

# Page: Diagnostic and Analysis Utilities

# Diagnostic and Analysis Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/_execution_agent_rank_method.py](src/_execution_agent_rank_method.py)
- [src/external_client.py](src/external_client.py)
- [src/ghidra_mcp_client.py](src/ghidra_mcp_client.py)
- [src/session_compactor.py](src/session_compactor.py)
- [tests/analyze_logs.py](tests/analyze_logs.py)
- [tests/debug_scan.py](tests/debug_scan.py)
- [tests/embedding_similarity_sweep.py](tests/embedding_similarity_sweep.py)
- [tests/read_log.py](tests/read_log.py)
- [tests/test_scan_function_pointer_tables.py](tests/test_scan_function_pointer_tables.py)
- [tests/verify_prompts.py](tests/verify_prompts.py)

</details>



The OGhidra codebase includes a suite of diagnostic and analysis utilities located in the `tests/` directory. These tools are designed to provide developers and security researchers with deep visibility into the system's internal operations, ranging from low-level LLM interaction logs to high-level algorithmic binary scanning.

## LLM Interaction Logging and Analysis

OGhidra implements a dedicated logging system for LLM interactions, capturing critical metadata such as token counts, finish reasons, and timing. This data is essential for debugging "empty response" issues or optimizing token usage.

### Log Parsers: `analyze_logs.py` and `read_log.py`

Two scripts are provided to process the JSONL-formatted logs generated by the `OllamaClient` and `ExternalClient`.

*   **`analyze_logs.py`**: Extracts the last 20 `generate` interactions and prints a statistical summary of the last 10. It focuses on `prompt_token_count`, `candidates_token_count`, and `finish_reason` [tests/analyze_logs.py:13-35]().
*   **`read_log.py`**: A qualitative analysis tool that attempts to extract and display the `REASONING` block from LLM responses [tests/read_log.py:22-33](). It also flags suspiciously short or empty responses that may indicate context window exhaustion [tests/read_log.py:36-37]().

### Prompt Validation: `verify_prompts.py`

The `TestPromptConstruction` class in `verify_prompts.py` ensures that the `Bridge` correctly constructs prompts for the multi-phase pipeline.

| Test Case | Purpose |
| :--- | :--- |
| `test_batching_instructions` | Verifies that "EXECUTE MULTIPLE TOOLS" instructions are present in the system prompt [tests/verify_prompts.py:25-34](). |
| `test_completed_steps_injection` | Ensures the last 3 tool executions are injected into the user prompt to prevent repetition [tests/verify_prompts.py:42-74](). |
| `test_knowledge_injection` | Confirms that extracted artifacts (e.g., network C2 IPs) are correctly injected into the prompt [tests/verify_prompts.py:76-87](). |

**Sources:** [tests/analyze_logs.py:1-36](), [tests/read_log.py:1-41](), [tests/verify_prompts.py:15-118]()

---

## Embedding and Similarity Evaluation

To optimize the RAG (Retrieval-Augmented Generation) and session memory features, OGhidra provides utilities to sweep across different embedding models.

### `embedding_similarity_sweep.py`

This utility evaluates the quality of Ollama embedding models by calculating the cosine similarity between user queries and function behavior summaries [tests/embedding_similarity_sweep.py:7-13]().

**Key Logic:**
1.  **Model Discovery**: Uses a heuristic (`looks_like_embedding_model`) to filter embedding-capable models from the Ollama `/api/tags` endpoint [tests/embedding_similarity_sweep.py:162-183]().
2.  **Text Chunking**: Implements `_chunk_text` to split large function bodies or summaries into manageable pieces for the embedding model [tests/embedding_similarity_sweep.py:38-74]().
3.  **Averaging**: If text is chunked, it uses `_average_embeddings` to produce a single representative vector [tests/embedding_similarity_sweep.py:77-90]().
4.  **Similarity Calculation**: Uses `numpy` to compute `cosine_similarity` between vectors [tests/embedding_similarity_sweep.py:93-98]().

**Data Flow: Natural Language to Vector Space**
The following diagram illustrates how the utility bridges raw analysis text into the mathematical space used for retrieval.

**Diagram: Embedding Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Session_JSON"] -- "analyzed_functions" --> B["behavior_summary"]
        C["User_Query"]
    end

    subgraph "Transformation_Logic"
        B --> D["_chunk_text"]
        D --> E["_embed_single"]
        E --> F["_average_embeddings"]
    end

    subgraph "Code_Entity_Space"
        F --> G["np.ndarray (Vector)"]
        C --> H["OllamaEmbedder.embed"]
        H --> I["np.ndarray (Vector)"]
        G & I --> J["cosine_similarity"]
    end
```
**Sources:** [tests/embedding_similarity_sweep.py:38-122](), [tests/embedding_similarity_sweep.py:162-201]()

---

## Binary Scanning and Table Detection

These utilities bypass the LLM to perform algorithmic discovery of structures within the Ghidra database, which can then be fed back into the agentic loop as context.

### `debug_scan.py`: Low-level Pointer Analysis

This script is used to diagnose why specific binary structures (like vtables) might be missed. It performs a raw scan of data segments.

1.  **Function Mapping**: Retrieves all functions via `GhidraMCPClient.list_functions` and builds a map of addresses to names [tests/debug_scan.py:23-39]().
2.  **Segment Filtering**: Identifies data segments while skipping code and resource sections [tests/debug_scan.py:63-72]().
3.  **Pointer Scanning**: Reads bytes in 4096-byte chunks using `GhidraMCPClient.read_bytes`, decodes them as 8-byte little-endian integers, and checks if they point to valid function entry points [tests/debug_scan.py:81-105]().
4.  **Table Detection**: Identifies "consecutive" pointers to find dispatch tables [tests/debug_scan.py:115-133]().

### `test_scan_function_pointer_tables.py`

This is the verification script for the `scan_function_pointer_tables` "Smart Tool". It validates that the `GhidraMCPClient` can algorithmically detect vtables without LLM intervention [tests/test_scan_function_pointer_tables.py:5-7]().

**Diagram: Binary Structure Discovery Flow**
```mermaid
graph LR
    subgraph "Ghidra_Client_Space"
        A["GhidraMCPClient"] -- "list_segments()" --> B["Segment_Map"]
        A -- "read_bytes(raw)" --> C["Binary_Data"]
    end

    subgraph "Detection_Logic"
        C --> D["struct.unpack('<Q')"]
        D --> E["Pointer_Validation"]
        E -- "consecutive?" --> F["Table_Candidate"]
    end

    subgraph "Code_Entity_Space"
        F --> G["FunctionNode / vtable"]
        G --> H["Bridge.session.add_knowledge"]
    end
```

**Sources:** [tests/debug_scan.py:19-133](), [tests/test_scan_function_pointer_tables.py:26-106]()

---

## Context Management Utilities

While not standalone scripts, the `SessionCompactor` and `_execution_agent_rank` logic are critical diagnostic-adjacent utilities used to manage the "Code Entity Space" within the LLM's context window.

### Session Compaction Strategies
The `SessionCompactor` manages context overflow through two methods:
1.  **`prune()`**: A deterministic approach that replaces old tool results with a `[PRUNED]` tag and a cache reference [src/session_compactor.py:109-157]().
2.  **`compact()`**: An LLM-driven approach that summarizes the entire session into a continuation prompt [src/session_compactor.py:166-191]().

### Result Ranking
The `_execution_agent_rank` method [src/_execution_agent_rank_method.py:6]() allows the LLM to filter large tool outputs (e.g., a list of 500 imports) down to the top 20 most relevant items based on security-critical criteria like crypto or network APIs [src/_execution_agent_rank_method.py:40-62]().

**Sources:** [src/session_compactor.py:36-191](), [src/_execution_agent_rank_method.py:1-101]()

---

# Page: Contributing and Legal

# Contributing and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [NOTICE.md](NOTICE.md)
- [docs/enabled_tools.md](docs/enabled_tools.md)
- [docs/llm-logging.md](docs/llm-logging.md)
- [src/__init__.py](src/__init__.py)
- [src/cag/workplans/knowledge_capture.md](src/cag/workplans/knowledge_capture.md)

</details>



This page covers the legal terms, organizational context, and community standards that govern participation in the OGhidra project. It applies to anyone using, modifying, distributing, or contributing to either the Python application or the OGhidraMCP Ghidra plugin.

- For full license terms, see [License](#7.1).
- For community standards and enforcement procedures, see [Code of Conduct](#7.2).

---

## Organizational Context

OGhidra was produced at **Lawrence Livermore National Laboratory (LLNL)** under the auspices of the **U.S. Department of Energy**, under Contract `DE-AC52-07NA27344` [NOTICE.md:1-2](). The copyright is held by **Lawrence Livermore National Security, LLC (LLNS)** [LICENSE:3]().

This has several practical implications for contributors and users:

- The software is government-sponsored work. Views and opinions of authors do not reflect those of the U.S. Government or LLNS [NOTICE.md:13-16]().
- References to commercial products in documentation or output do not imply endorsement by the U.S. Government or LLNS [NOTICE.md:10-13]().
- LLNS holds the authority to issue commercial licenses [LICENSE:24-26]().

Sources: [NOTICE.md:1-17](), [LICENSE:1-4]()

---

## Governance Document Map

The following diagram maps the governance concerns to the actual files in the repository.

**Governance File Structure**

```mermaid
graph TD
    repo["OGhidra Repository"]

    repo --> LICENSE["LICENSE\n(BSD 3-Clause + Commercial Alt)"]
    repo --> NOTICE["NOTICE.md\n(DOE / LLNL sponsorship context)"]
    repo --> COC["CODE_OF_CONDUCT.md\n(Community standards)"]

    LICENSE --> terms_nc["Non-Commercial Use\n(permitted with conditions)"]
    LICENSE --> terms_c["Commercial Use\n(requires separate written license)"]
    LICENSE --> contact["Contact: softwarelicensing@llnl.gov"]

    NOTICE --> sponsor["Sponsor: U.S. DOE"]
    NOTICE --> copyright["Copyright holder: LLNS"]
    NOTICE --> disclaimer["Liability Disclaimer"]

    COC --> standards["Acceptable / Unacceptable Behaviors"]
    COC --> enforcement["Enforcement via enochsurge@gmail.com"]
    COC --> attribution["Based on Contributor Covenant v1.4"]
```

Sources: [LICENSE:1-48](), [NOTICE.md:1-17](), [CODE_OF_CONDUCT.md:1-47]()

---

## License Summary

OGhidra is released under a **BSD 3-Clause license with a Commercial License alternative**. The key distinction is between non-commercial and commercial use [LICENSE:1-4]().

| Use Case | Permitted? | Conditions |
|---|---|---|
| Educational / academic research | Yes | Retain copyright notice and disclaimer [LICENSE:7-9]() |
| Personal / hobby use | Yes | Retain copyright notice and disclaimer [LICENSE:7-9]() |
| Non-profit internal use (employees/students) | Yes | No fee charged for access to the software [LICENSE:33-36]() |
| Governmental organization internal use | Yes | No fee charged for access to the software [LICENSE:33-36]() |
| Integration into a product for sale | **No** | Requires commercial license [LICENSE:28-31]() |
| Paid consulting or support services | **No** | Requires commercial license [LICENSE:28-31]() |
| Distributing monetized derivative works | **No** | Requires commercial license [LICENSE:28-31]() |

Redistribution in source or binary form requires:
1. Retention of the copyright notice, conditions list, and disclaimer [LICENSE:11-12]().
2. Reproduction of the copyright notice and disclaimer in accompanying documentation [LICENSE:14-16]().
3. No use of the LLNS name or contributor names to endorse derived products without written permission [LICENSE:18-20]().

The software is provided **"AS IS"** with no warranty of any kind. See the full disclaimer at [LICENSE:38-48]().

For full details, see [License](#7.1).

---

## License Decision Flow

**Use-Case Licensing Decision Tree**

```mermaid
flowchart TD
    Start["Intended use of OGhidra?"]

    Start --> Q1{"Is the use for\ncommercial advantage\nor monetary compensation?"}

    Q1 -->|"No"| NC["Non-Commercial Use\n(Permitted under BSD 3-Clause)"]
    Q1 -->|"Yes"| C["Commercial Use\n(Requires separate written license)"]

    NC --> R1["Retain copyright notice\nin source redistributions"]
    NC --> R2["Reproduce copyright notice\nin binary redistributions"]
    NC --> R3["Do not use LLNS name\nfor endorsement"]

    C --> Contact["Contact LLNS:\nsoftwarelicensing@llnl.gov"]

    subgraph Examples ["Commercial Use Examples (LICENSE lines 28-31)"]
        E1["Product or service for sale/subscription"]
        E2["Paid consulting or support using the software"]
        E3["Monetized derivative or larger works"]
    end

    C --> Examples
```

Sources: [LICENSE:4-36]()

---

## Code of Conduct Summary

The project community is governed by the standards in `CODE_OF_CONDUCT.md`, adapted from the **Contributor Covenant v1.4** [CODE_OF_CONDUCT.md:41-43]().

### Expected Behaviors

- Using welcoming and inclusive language [CODE_OF_CONDUCT.md:11]()
- Respecting differing viewpoints and experiences [CODE_OF_CONDUCT.md:12]()
- Accepting constructive criticism gracefully [CODE_OF_CONDUCT.md:13]()
- Focusing on what is best for the community [CODE_OF_CONDUCT.md:14]()
- Showing empathy toward other community members [CODE_OF_CONDUCT.md:15]()

### Unacceptable Behaviors

- Sexualized language or imagery; unwelcome sexual attention or advances [CODE_OF_CONDUCT.md:19]()
- Trolling, insulting or derogatory comments, personal or political attacks [CODE_OF_CONDUCT.md:20]()
- Public or private harassment [CODE_OF_CONDUCT.md:21]()
- Publishing others' private information without explicit permission [CODE_OF_CONDUCT.md:22]()
- Other conduct reasonably considered inappropriate in a professional setting [CODE_OF_CONDUCT.md:23]()

### Maintainer Responsibilities

Project maintainers are responsible for clarifying acceptable behavior standards and taking corrective action in response to violations [CODE_OF_CONDUCT.md:26-27](). Maintainers have the right to remove, edit, or reject contributions — including comments, commits, code, and issues — that violate this Code of Conduct [CODE_OF_CONDUCT.md:29-30]().

### Reporting

Incidents may be reported by contacting the project team at `enochsurge@gmail.com`. All reports are handled with confidentiality [CODE_OF_CONDUCT.md:36-37]().

For full details, see [Code of Conduct](#7.2).

---

## Scope of the Code of Conduct

The Code of Conduct applies in two contexts:

| Context | Applies? |
|---|---|
| Project spaces (issues, PRs, code review, wiki) | Yes [CODE_OF_CONDUCT.md:32]() |
| Public spaces when representing OGhidra | Yes [CODE_OF_CONDUCT.md:32-33]() |
| Personal spaces unrelated to the project | No |

Representation includes actions such as using an official project email address, posting via an official social media account, or acting as an appointed representative at an event [CODE_OF_CONDUCT.md:33-34]().

Sources: [CODE_OF_CONDUCT.md:31-34]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICE.md](NOTICE.md)
- [docs/enabled_tools.md](docs/enabled_tools.md)
- [docs/llm-logging.md](docs/llm-logging.md)
- [src/__init__.py](src/__init__.py)

</details>



This page documents the licensing terms that govern use, modification, and redistribution of the OGhidra project—including both the Python application and the OGhidraMCP Ghidra plugin. It covers the dual-license structure, definitions of commercial and non-commercial use, redistribution conditions, the warranty disclaimer, and the process for obtaining a commercial license.

For community conduct standards and organizational context, see **7.2 Code of Conduct**.

---

## Overview

OGhidra is distributed under a **BSD 3-Clause with Commercial License Alternative** structure. The full license text is located at [LICENSE:1-48]().

The copyright is held by **Lawrence Livermore National Security, LLC (LLNS)**, a U.S. Department of Energy contractor operating Lawrence Livermore National Laboratory under Contract DE-AC52-07NA27344, as stated in [NOTICE.md:1-2]().

### License Structure Diagram

```mermaid
graph TD
    subgraph "Legal_Framework"
        LICENSEfile["LICENSE\n(BSD 3-Clause + Commercial Alternative)"]
        NOTICEfile["NOTICE.md\n(U.S. DOE / LLNS sponsorship notice)"]
    end

    LICENSEfile --> Clause1["Clause 1: Source redistribution\n— retain copyright notice"]
    LICENSEfile --> Clause2["Clause 2: Binary redistribution\n— reproduce copyright notice in docs"]
    LICENSEfile --> Clause3["Clause 3: No endorsement\n— no use of holder/contributor names"]
    LICENSEfile --> Clause4["Clause 4: Commercial Use\n— requires separate written license from LLNS"]
    LICENSEfile --> Disclaimer["Warranty Disclaimer\n— AS IS, no implied warranties"]

    NOTICEfile --> GovNotice["U.S. Government Rights Notice\n— no warranty, no liability, no endorsement"]

    Clause4 --> CommContact["Contact: softwarelicensing@llnl.gov"]
```

**Sources:** [LICENSE:1-48](), [NOTICE.md:1-16]()

---

## Non-Commercial Use

The BSD 3-Clause terms apply **only to non-commercial use**. Permitted activities under this grant include [LICENSE:6-8]():

- Educational and academic research.
- Personal use.
- Other not-for-profit activities.

Non-commercial internal use by employees or students of a **non-profit, educational, or governmental organization** is explicitly not considered commercial, provided no fee is charged specifically for access to or use of the software [LICENSE:33-36]().

---

## Commercial Use

Any use for "commercial advantage or monetary compensation" requires a **separate, written commercial license** from LLNS [LICENSE:22-26]().

The license defines commercial use as including, but not limited to [LICENSE:28-31]():

| Category | Example |
|---|---|
| **Product/Service Integration** | Integrating the software into a product or service for sale or subscription. |
| **Paid Consulting** | Using the software to provide paid consulting or support services. |
| **Monetized Derivatives** | Distributing derivative works or larger works that are monetized in any way. |

**To obtain a commercial license:** Contact LLNS at `softwarelicensing@llnl.gov` [LICENSE:26]().

---

## Determining Your License Path

The following logic flow determines whether the standard BSD 3-Clause terms apply or if a commercial license must be negotiated with LLNS.

### Use-Case Decision Flow

```mermaid
flowchart TD
    Q1["Is the use for commercial advantage\nor monetary compensation?"]
    Q2["Is the user an employee or student\nof a non-profit, educational,\nor governmental organization?"]
    Q3["Is a fee charged specifically\nfor access to or use of OGhidra?"]

    NonCommercial["Non-Commercial BSD 3-Clause applies\n(LICENSE lines 5-36)"]
    CommercialLicense["Commercial License required\nContact: softwarelicensing@llnl.gov\n(LICENSE lines 22-26)"]

    Q1 -->|"No"| NonCommercial
    Q1 -->|"Yes"| Q2
    Q2 -->|"Yes"| Q3
    Q2 -->|"No"| CommercialLicense
    Q3 -->|"No"| NonCommercial
    Q3 -->|"Yes"| CommercialLicense
```

**Sources:** [LICENSE:22-36]()

---

## Redistribution Conditions

When redistributing OGhidra under the non-commercial BSD 3-Clause terms, all three standard BSD conditions apply [LICENSE:10-20]():

| Condition | Applies To | Requirement |
|---|---|---|
| **Clause 1** | Source code redistribution | Retain the copyright notice, this list of conditions, and the disclaimer [LICENSE:11-12](). |
| **Clause 2** | Binary redistribution | Reproduce the copyright notice, this list of conditions, and the disclaimer in the documentation and/or other materials provided with the distribution [LICENSE:14-16](). |
| **Clause 3** | All forms | Neither the name of the copyright holder nor the names of its contributors may be used to endorse or promote products derived from this software without specific prior written permission [LICENSE:18-20](). |

---

## Warranty Disclaimer

OGhidra is provided **"AS IS"** with no express or implied warranties. The full disclaimer covers [LICENSE:38-48]():

- Implied warranties of **merchantability** and **fitness for a particular purpose** are disclaimed [LICENSE:39-41]().
- The copyright holder and contributors are **not liable** for any direct, indirect, incidental, special, exemplary, or consequential damages (including procurement of substitute goods, loss of use, data, or profits) arising from use of the software under any theory of liability [LICENSE:41-48]().

---

## Government Notice

As recorded in [NOTICE.md:1-16](), OGhidra was produced under the auspices of the **U.S. Department of Energy** by **Lawrence Livermore National Laboratory** under Contract `DE-AC52-07NA27344` [NOTICE.md:1-2]().

The notice states that:
- Neither the U.S. Government nor LLNS makes any express or implied warranty regarding the software [NOTICE.md:5-6]().
- Neither the U.S. Government nor LLNS assumes legal liability for the accuracy, completeness, or usefulness of any information, apparatus, product, or process disclosed [NOTICE.md:6-9]().
- References to any specific commercial product, process, or service by trade name, trademark, or manufacturer do not necessarily constitute or imply endorsement, recommendation, or favoring by the U.S. Government or LLNS [NOTICE.md:10-13]().
- Views and opinions of authors do not necessarily state or reflect those of the U.S. Government or LLNS and shall not be used for advertising or product endorsement purposes [NOTICE.md:13-16]().

**Sources:** [NOTICE.md:1-16]()

---

## Summary

| Aspect | Detail |
|---|---|
| **License Identifier** | BSD 3-Clause with Commercial License Alternative |
| **Copyright Holder** | Lawrence Livermore National Security, LLC (LLNS) |
| **Copyright Year** | 2025 |
| **Non-Commercial Grant** | Permitted under BSD 3-Clause conditions |
| **Commercial Use** | Requires separate written agreement from LLNS |
| **Commercial License Contact** | `softwarelicensing@llnl.gov` |
| **Warranty** | Disclaimed ("AS IS") |
| **Primary License File** | `LICENSE` |
| **Government Notice File** | `NOTICE.md` |

**Sources:** [LICENSE:1-48](), [NOTICE.md:1-2]()

---

# Page: Code of Conduct

# Code of Conduct

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [NOTICE.md](NOTICE.md)
- [docs/enabled_tools.md](docs/enabled_tools.md)
- [docs/llm-logging.md](docs/llm-logging.md)
- [src/__init__.py](src/__init__.py)
- [src/cag/workplans/knowledge_capture.md](src/cag/workplans/knowledge_capture.md)

</details>



This page documents the community standards and organizational context that govern participation in the OGhidra project. It covers expected contributor behavior, maintainer responsibilities, the enforcement process, and the legal and institutional context under which the project was produced.

For licensing terms and dual-license structure, see [License](7.1). For general contribution guidelines, see [Contributing and Legal](7).

---

## Organizational Context

OGhidra was produced under the auspices of the U.S. Department of Energy (DOE) by Lawrence Livermore National Laboratory (LLNL) under Contract DE-AC52-07 NA27344 [NOTICE.md:1-2](). The institutional context and liability disclaimers are documented in [NOTICE.md:1-16]().

Key points from `NOTICE.md`:

| Item | Detail |
|------|--------|
| Producing institution | Lawrence Livermore National Laboratory (LLNL) [NOTICE.md:2]() |
| Contracting authority | U.S. Department of Energy (DOE) [NOTICE.md:1]() |
| Contract number | DE-AC52-07 NA27344 [NOTICE.md:2]() |
| Legal entity | Lawrence Livermore National Security, LLC (LLNS) [NOTICE.md:6]() |

The notice explicitly states that neither the U.S. Government nor LLNS, nor any of their employees, makes any warranty—expressed or implied—or assumes legal liability for the accuracy, completeness, or usefulness of any information, apparatus, product, or process disclosed [NOTICE.md:4-9](). Endorsements of commercial products mentioned in the codebase should not be inferred from any reference to trade names or manufacturers [NOTICE.md:10-13]().

Sources: [NOTICE.md:1-16]()

---

## Organizational Relationship Diagram

**Diagram: Institutional hierarchy and project governance**

```mermaid
graph TD
    DOE["U.S. Department of Energy\n(Contract DE-AC52-07 NA27344)"]
    LLNS["Lawrence Livermore National Security, LLC\n(LLNS)"]
    LLNL["Lawrence Livermore National Laboratory\n(LLNL)"]
    Project["OGhidra Project\n(github.com/llnl/OGhidra)"]
    Maintainers["Project Maintainers\n(CODE_OF_CONDUCT.md — Responsibilities)"]
    Contributors["Contributors\n(CODE_OF_CONDUCT.md — Standards)"]

    DOE -->|"sponsors"| LLNS
    LLNS -->|"operates"| LLNL
    LLNL -->|"produced"| Project
    Project -->|"governed by"| Maintainers
    Maintainers -->|"enforce standards for"| Contributors
```

Sources: [NOTICE.md:1-16](), [CODE_OF_CONDUCT.md:1-47]()

---

## Community Standards

The OGhidra community code of conduct is documented in [CODE_OF_CONDUCT.md:1-47]() and is adapted from the [Contributor Covenant](http://contributor-covenant.org), version 1.4.

### Expected Behaviors

The following behaviors contribute to a positive environment [CODE_OF_CONDUCT.md:9-15]():

- Using welcoming and inclusive language
- Being respectful of differing viewpoints and experiences
- Gracefully accepting constructive criticism
- Focusing on what is best for the community
- Showing empathy towards other community members

### Unacceptable Behaviors

The following behaviors are explicitly prohibited [CODE_OF_CONDUCT.md:17-23]():

| Behavior | Description |
|----------|-------------|
| Sexual content | Use of sexualized language or imagery; unwelcome sexual attention or advances |
| Harassment | Trolling, insulting or derogatory comments, personal or political attacks |
| Public/private harassment | Any form of harassment in any context |
| Doxxing | Publishing others' private information (physical or electronic address) without explicit permission |
| Professional misconduct | Any conduct reasonably considered inappropriate in a professional setting |

Sources: [CODE_OF_CONDUCT.md:9-23]()

---

## Maintainer Responsibilities

Project maintainers hold the following obligations [CODE_OF_CONDUCT.md:25-30]():

- **Clarify standards** — Define and communicate acceptable behavior to participants [CODE_OF_CONDUCT.md:27]().
- **Corrective action** — Take appropriate and fair action in response to unacceptable behavior [CODE_OF_CONDUCT.md:27]().
- **Content moderation** — Maintainers have the right and responsibility to remove, edit, or reject any contributions (comments, commits, code, wiki edits, issues) that violate this Code of Conduct [CODE_OF_CONDUCT.md:29]().
- **Contributor sanctions** — Maintainers may temporarily or permanently ban any contributor whose behavior is deemed inappropriate, threatening, offensive, or harmful [CODE_OF_CONDUCT.md:29-30]().

Sources: [CODE_OF_CONDUCT.md:25-30]()

---

## Scope of Application

The Code of Conduct applies in two contexts [CODE_OF_CONDUCT.md:31-34]():

1. **Project spaces** — Any contribution or interaction within the OGhidra repository or associated channels.
2. **Public representation** — When an individual is publicly representing the project, including use of official project email addresses, official social media accounts, or acting as an appointed representative at events [CODE_OF_CONDUCT.md:33-34]().

Sources: [CODE_OF_CONDUCT.md:31-34]()

---

## Enforcement and Reporting

**Diagram: Enforcement flow from report to resolution**

```mermaid
sequenceDiagram
    participant Reporter as "Reporter\n(Community Member)"
    participant Contact as "enochsurge@gmail.com\n(Project Team)"
    participant Team as "Project Maintainers\n(CODE_OF_CONDUCT.md — Enforcement)"

    Reporter->>Contact: "Reports abusive, harassing, or unacceptable behavior"
    Contact->>Team: "Forwards incident report (confidentially)"
    Team->>Team: "Reviews and investigates complaint"
    Team-->>Reporter: "Response appropriate to circumstances\n(identity kept confidential)"
    Team-->>Reporter: "Resolution outcome communicated"

    Note over Team: "Maintainers who fail to enforce\nthe CoC in good faith may face\ntemporary or permanent repercussions"
```

Key enforcement details from [CODE_OF_CONDUCT.md:35-40]():

| Aspect | Detail |
|--------|--------|
| Reporting contact | `enochsurge@gmail.com` [CODE_OF_CONDUCT.md:36]() |
| Complaint review | All complaints are reviewed and investigated [CODE_OF_CONDUCT.md:36]() |
| Reporter confidentiality | The project team is obligated to maintain confidentiality regarding the reporter [CODE_OF_CONDUCT.md:37]() |
| Maintainer accountability | Maintainers who fail to enforce the CoC in good faith may face repercussions from project leadership [CODE_OF_CONDUCT.md:39-40]() |

Sources: [CODE_OF_CONDUCT.md:35-40]()

---

## Attribution

The OGhidra Code of Conduct is adapted from the Contributor Covenant, version 1.4 [CODE_OF_CONDUCT.md:41-43](). The Contributor Covenant is a widely adopted standard for open source community governance.

Sources: [CODE_OF_CONDUCT.md:41-47]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java](OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java)
- [README.md](README.md)
- [benchmark/metrics/evaluator.py](benchmark/metrics/evaluator.py)
- [src/_execution_agent_rank_method.py](src/_execution_agent_rank_method.py)
- [src/active_session.py](src/active_session.py)
- [src/bridge.py](src/bridge.py)
- [src/context_manager.py](src/context_manager.py)
- [src/coverage_tracker.py](src/coverage_tracker.py)
- [src/external_client.py](src/external_client.py)
- [src/memory_models.py](src/memory_models.py)
- [src/session_compactor.py](src/session_compactor.py)
- [src/session_store.py](src/session_store.py)
- [tests/analyze_logs.py](tests/analyze_logs.py)
- [tests/read_log.py](tests/read_log.py)
- [tests/test_coverage_tracker.py](tests/test_coverage_tracker.py)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, and domain concepts used throughout OGhidra. It serves as a reference for onboarding engineers to understand how high-level concepts map to specific implementation details in the source code.

## Core System Concepts

### Agentic Loop
The iterative process where the system moves through planning, execution, and review phases. Unlike a simple request-response model, the Agentic Loop allows the AI to refine its plan based on actual data retrieved from Ghidra before providing a final answer.
*   **Implementation**: Controlled by the `Bridge` class in `src/bridge.py`.
*   **Sources**: [src/bridge.py:45-47](), [README.md:45-47]()

### Phase (Planning/Execution/Review)
The distinct stages of the processing pipeline. 
1.  **Planning**: The LLM generates a multi-step strategy.
2.  **Execution**: The system performs tool calls (e.g., decompilation, cross-reference lookups).
3.  **Review**: The LLM synthesizes results and determines if the task is complete or requires another loop.
*   **Implementation**: `OllamaClient.generate_with_phase` or `ExternalClient.generate` with the `phase` parameter.
*   **Sources**: [src/ollama_client.py:150-160](), [src/external_client.py:130-159](), [README.md:33-43]()

### Bridge
The central orchestrator of the Python application. It manages the lifecycle of a user query, coordinates between the LLM clients and the Ghidra client, and maintains the session state.
*   **Implementation**: `class Bridge` in `src/bridge.py`.
*   **Sources**: [src/bridge.py:64-115]()

### GhidraMCP
A Ghidra plugin that implements an HTTP server to expose Ghidra's internal Java API as a set of RESTful endpoints. It acts as the "Model Context Protocol" (MCP) layer for the binary analysis environment.
*   **Implementation**: `class GhidraMCPPlugin` in `OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java`.
*   **Sources**: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:81-111]()

---

## Context and Memory Management

### CAG (Cache-Augmented Generation)
A system that optimizes LLM performance by maintaining a local cache of Ghidra data (Knowledge Cache) and session history (Session Cache). This reduces redundant tool calls and helps stay within token limits.
*   **Implementation**: `CAGManager` class.
*   **Sources**: [src/bridge.py:160-168]()

### RAG (Retrieval-Augmented Generation)
The use of vector embeddings to search and retrieve relevant past analysis or documentation to inform the current prompt.
*   **Implementation**: Handled via `OllamaClient.embed()` and session history storage.
*   **Sources**: [src/ollama_client.py:280-300](), [README.md:155-156]()

### Context Budget
The maximum number of tokens or characters allocated for a single LLM request. The system dynamically partitions this budget between system prompts, history, and tool results.
*   **Implementation**: `class ContextBudget` in `src/context_manager.py`.
*   **Sources**: [src/context_manager.py:186-200]()

### Session Compactor
A utility that reduces the size of the conversation history by pruning less relevant messages or summarizing older interactions to fit within the `ContextBudget`.
*   **Implementation**: `class SessionCompactor` in `src/session_compactor.py`.
*   **Sources**: [src/bridge.py:36-37](), [src/bridge.py:149-156]()

### Smart Truncation / Tiered Context
A strategy where recent tool results are kept in full detail, while older results are either summarized or truncated to references (IDs).
*   **Implementation**: `ContextManager.get_display_content` with `detail_level`.
*   **Sources**: [src/context_manager.py:47-57](), [src/context_manager.py:135-146]()

### Result Cache
A storage mechanism for tool outputs that allows the system to refer back to previous data without re-executing expensive Ghidra operations.
*   **Implementation**: `class ResultCache` in `src/context_manager.py`.
*   **Sources**: [src/context_manager.py:59-71]()

---

## Analysis and Tracking

### LeadTracker
A system for managing "leads" or points of interest discovered during analysis (e.g., a suspicious string or a function called near a crypto API). It maintains a priority queue for the agent to investigate.
*   **Implementation**: `class LeadTracker` in `src/lead_tracker.py`.
*   **Sources**: [src/bridge.py:40](), [src/bridge.py:180-190]()

### CoverageTracker
A security-focused checklist that tracks which parts of a standard analysis workplan (like MITRE ATT&CK patterns) have been completed for a given binary.
*   **Implementation**: `class CoverageTracker` in `src/coverage_tracker.py`.
*   **Sources**: [src/bridge.py:39](), [src/bridge.py:180-190]()

### ExecutionGate
A safety and control mechanism that triggers specific actions or stops the loop based on events, such as a tool returning an error or a specific pattern being found.
*   **Implementation**: `class ExecutionGatekeeper` in `src/execution_gate.py`.
*   **Sources**: [src/bridge.py:32-34]()

### Ranking
The process of using the LLM to filter large tool outputs (e.g., a list of 500 functions) down to the most relevant items based on the current goal.
*   **Implementation**: `_execution_agent_rank` function.
*   **Sources**: [src/_execution_agent_rank_method.py:6-18]()

---

## Data Structures and Mapping

### Bridge Architecture: Code to Concept Mapping
The following diagram maps high-level system components to their respective classes and files in the codebase.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User)"
        U["User Query"]
    end

    subgraph "Python Logic Space (Bridge)"
        B["Bridge (src/bridge.py)"]
        CP["CommandParser (src/command_parser.py)"]
        CM["ContextManager (src/context_manager.py)"]
        SM["SessionMemory (src/models/memory.py)"]
    end

    subgraph "Ghidra Entity Space (Plugin)"
        GP["GhidraMCPPlugin (GhidraMCPPlugin.java)"]
        HE["HTTP Endpoints (/methods, /decompile)"]
    end

    U --> B
    B --> CP
    B --> CM
    B --> SM
    B -- "HTTP Requests" --> HE
    HE --> GP
```
*   **Sources**: [src/bridge.py:64-115](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:158-163]()

### Session Data Flow
The flow of data from a live session into persistent storage.

**Session Persistence Mapping**
```mermaid
graph LR
    subgraph "Runtime Objects"
        AS["ActiveSessionManager (src/active_session.py)"]
        SR["SessionRecord (src/memory_models.py)"]
        TR["ToolCallRecord (src/memory_models.py)"]
    end

    subgraph "Storage Layer"
        HS["SessionHistoryStore (src/session_store.py)"]
        JL["JSONL File (session_history.jsonl)"]
    end

    AS --> SR
    SR --> TR
    AS -- "save_session()" --> HS
    HS -- "model_dump_json()" --> JL
```
*   **Sources**: [src/active_session.py:12-15](), [src/memory_models.py:34-45](), [src/session_store.py:21-28]()

---

## Evaluation and Benchmarking

### SemanticEvaluator
The core engine for measuring the quality of AI-generated function summaries against ground truth.
*   **Implementation**: `class SemanticEvaluator` in `benchmark/metrics/evaluator.py`.
*   **Sources**: [benchmark/metrics/evaluator.py:89-101]()

### Combined Score
A weighted metric calculated as: 35% BERTScore + 35% SentenceBERT + 15% ROUGE-L + 15% LLM-as-Judge.
*   **Implementation**: `EvaluationResult.combined_score` property.
*   **Sources**: [benchmark/metrics/evaluator.py:39-56]()

### BERTScore / SentenceBERT / ROUGE-L
*   **BERTScore**: Uses contextual embeddings to find similarity.
*   **SentenceBERT (SBERT)**: Uses cosine similarity of sentence-level embeddings.
*   **ROUGE-L**: Measures the longest common subsequence between texts.
*   **Sources**: [benchmark/metrics/evaluator.py:134-155]()

### LLM-as-Judge
A method where a highly capable LLM (like GPT-4 or a large local model) acts as a qualitative evaluator of another model's output.
*   **Sources**: [benchmark/metrics/evaluator.py:157-164]()

---

## Security Domain Terms

*   **PEB Walking**: A technique used by malware to find the base address of system modules (like `kernel32.dll`) by traversing the Process Environment Block, avoiding the use of standard APIs like `GetModuleHandle`.
*   **API Hashing**: Obfuscating which system APIs a program uses by storing hashes of the function names instead of strings and resolving them at runtime.
*   **MITRE ATT&CK**: A globally accessible knowledge base of adversary tactics and techniques based on real-world observations.
*   **Smart Enumeration**: The automated process of identifying and categorizing binary features (strings, imports, functions) to build a queryable knowledge graph.
*   **Sources**: [README.md:25-26](), [src/_execution_agent_rank_method.py:50-53]()