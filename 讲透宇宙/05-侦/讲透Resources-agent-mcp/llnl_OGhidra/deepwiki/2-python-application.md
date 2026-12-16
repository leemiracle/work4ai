<!-- source: DeepWiki mcp.deepwiki.com · repo llnl/OGhidra · page 2 Python Application · fetched 2026-11-16 -->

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

