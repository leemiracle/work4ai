<!-- source: DeepWiki mcp.deepwiki.com · repo buzzer-re/Rikugan · page 1 Introduction · fetched 2026-11-16 -->

# Introduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.python-version](.python-version)
- [AGENTS.md](AGENTS.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [assets/clean_ctf.png](assets/clean_ctf.png)
- [ci-local.sh](ci-local.sh)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page provides a high-level overview of Rikugan: its purpose, architecture, capabilities, and deployment model. It covers what Rikugan is, how it integrates with reverse engineering tools, and the key systems that enable autonomous binary analysis.

For installation instructions and initial setup, see [Getting Started](#2). For detailed technical architecture and internal systems, see [Core Architecture](#3).

**Sources:** [README.md:1-105]()

---

## What is Rikugan?

Rikugan (六眼) is an **agentic LLM-powered reverse engineering companion** that embeds directly inside **IDA Pro 9.0+** and **Binary Ninja**. Unlike external MCP clients that interface with disassemblers, Rikugan is a native plugin with its own agent loop, in-process tool orchestration, and streaming UI that lives entirely within the host environment.

The system provides a **multi-tab chat interface** accessible via `Ctrl+Shift+I` where users interact with an AI agent that can:
- Navigate and analyze binaries using 60+ specialized tools
- Execute multi-step autonomous workflows through exploration mode
- Apply natural language patches to binaries
- Deobfuscate control flow flattening and opaque predicates
- Maintain persistent memory across analysis sessions

Rikugan is **not** a thin MCP wrapper—it implements a complete agent execution pipeline with context window management, mutation tracking for undo, streaming event propagation, and multi-provider LLM abstraction.

**Sources:** [README.md:1-42](), [AGENTS.md:1-10]()

---

## Multi-Host Deployment Architecture

Rikugan supports **both IDA Pro and Binary Ninja** through a shared core with host-specific adapters. The deployment model uses platform-specific entry points that bootstrap the common UI and agent infrastructure.

### Deployment Components

```mermaid
graph TB
    subgraph "Installation"
        Install["install.sh / install.ps1<br/>Platform Installers"]
        InstallIDA["install_ida.sh / install_ida.bat"]
        InstallBN["install_binaryninja.sh / install_binaryninja.bat"]
    end
    
    subgraph "Host Entry Points"
        IDAEntry["rikugan_plugin.py<br/>PLUGIN_ENTRY()"]
        BNEntry["rikugan_binaryninja.py<br/>Module Import Bootstrap"]
    end
    
    subgraph "Host Integration Layer"
        IDAPlugin["IDA: RikuganPlugin<br/>RikuganPlugmod"]
        BNPlugin["BN: RikuganSidebarWidget<br/>RikuganBinaryView"]
        
        IDAPanel["IDA: rikugan/ida/ui/panel.py<br/>PluginForm wrapper"]
        BNPanel["BN: rikugan/binja/ui/panel.py<br/>QWidget panel"]
    end
    
    subgraph "Shared Core"
        PanelCore["rikugan/ui/panel_core.py<br/>RikuganPanelCore"]
        SessionCtrl["rikugan/ui/session_controller_base.py<br/>SessionControllerBase"]
        AgentLoop["rikugan/agent/loop.py<br/>AgentLoop"]
        ToolRegistry["rikugan/tools/registry.py<br/>ToolRegistry"]
    end
    
    subgraph "Host-Specific Tools"
        IDATools["rikugan/tools/*<br/>IDA Tool Modules"]
        BNTools["rikugan/binja/tools/*<br/>BN Tool Modules"]
    end
    
    Install --> InstallIDA
    Install --> InstallBN
    
    InstallIDA --> IDAEntry
    InstallBN --> BNEntry
    
    IDAEntry --> IDAPlugin
    BNEntry --> BNPlugin
    
    IDAPlugin --> IDAPanel
    BNPlugin --> BNPanel
    
    IDAPanel --> PanelCore
    BNPanel --> PanelCore
    
    PanelCore --> SessionCtrl
    SessionCtrl --> AgentLoop
    AgentLoop --> ToolRegistry
    
    ToolRegistry --> IDATools
    ToolRegistry --> BNTools
```

| Host | Entry Point | Plugin Class | UI Panel | Tools Registry Factory |
|------|-------------|--------------|----------|----------------------|
| **IDA Pro** | `rikugan_plugin.py` | `RikuganPlugmod` | `rikugan/ida/ui/panel.py` | `rikugan/ida/tools/registry.py::create_default_registry()` |
| **Binary Ninja** | `rikugan_binaryninja.py` | `RikuganSidebarWidget` | `rikugan/binja/ui/panel.py` | `rikugan/binja/tools/registry.py::create_default_registry()` |

The shared core accounts for **~90% of the codebase**, with host-specific code limited to tool implementations and platform integration wrappers.

**Sources:** [AGENTS.md:9-134](), [README.md:11-25](), [install.sh:1-220]()

---

## Core Capabilities

### 60+ Specialized Tools

Rikugan provides domain-specific tools across multiple categories:

| Category | IDA Tools | Binary Ninja Tools | Examples |
|----------|-----------|-------------------|----------|
| **Navigation** | `jump_to`, `get_current_position` | `jump_to`, `get_current_function` | Address-based navigation |
| **Decompiler** | `decompile_function` (Hex-Rays) | `decompile_function` (HLIL) | Pseudocode generation |
| **Database** | `get_segments`, `get_imports`, `get_exports` | `get_sections`, `get_symbols` | Binary structure queries |
| **Cross-References** | `get_xrefs_to`, `get_xrefs_from` | `get_code_refs_to`, `get_data_refs_to` | Relationship traversal |
| **Annotations** | `rename_function`, `set_comment`, `set_type` | `set_function_name`, `set_user_comment` | User-defined metadata |
| **IL/Microcode** | `get_microcode`, `optimize_microcode` | `get_il`, `il_replace_expr`, `nop_instructions` | Low-level transformations |
| **Scripting** | `execute_python` (with approval) | `execute_python` (with approval) | Custom automation |

All tools are registered via the `@tool` decorator defined in [rikugan/tools/base.py]() and automatically generate JSON schemas for LLM function calling.

**Sources:** [README.md:42](), [AGENTS.md:64-134]()

### Exploration Mode

The `/explore` and `/modify` commands activate a **four-phase state machine** that spawns isolated subagents to analyze the binary in parallel:

```mermaid
stateDiagram-v2
    [*] --> EXPLORE
    EXPLORE --> PLAN: "exploration_report pseudo-tool"
    PLAN --> EXECUTE: "User approves plan"
    PLAN --> EXPLORE: "User rejects (regenerate)"
    EXECUTE --> SAVE: "Patches applied"
    SAVE --> [*]: "Verification complete"
    EXECUTE --> PLAN: "Execution failed"
    PLAN --> [*]: "User cancels"
```

**Phase breakdown:**

1. **EXPLORE** — Orchestrator spawns subagents via `spawn_subagent` pseudo-tool to analyze imports, exports, strings, and key functions in parallel
2. **PLAN** — Synthesizes exploration findings into a step-by-step patch plan; user approves or rejects
3. **EXECUTE** — Applies patches using mutation-tracked tools
4. **SAVE** — Verifies changes and updates persistent memory

Each subagent is an isolated `AgentLoop` instance managed by `SubagentRunner` ([rikugan/agent/subagent.py]()).

**Sources:** [README.md:44-60](), [AGENTS.md:15-19]()

### Persistent Memory and Session Management

- **RIKUGAN.md** — Markdown file stored alongside the database (IDB/BNDB) containing cross-session knowledge
- **Session auto-save** — Conversation history persisted per database file via `SessionHistory` ([rikugan/state/history.py]())
- **Multi-tab support** — Independent sessions in parallel via `SessionControllerBase` ([rikugan/ui/session_controller_base.py]())
- **Session forking** — Right-click tab → "Fork Session" to branch from a checkpoint

Each database file receives a unique `db_instance_id` (UUID) stored in IDA's netnode (`'$ rikugan'`) or Binary Ninja's metadata, enabling robust session-to-file association even when files are moved.

**Sources:** [README.md:62-64](), [AGENTS.md:179-187]()

### Skills and MCP Integration

- **12 built-in skills** — Domain-specific context and tools loaded from Markdown files with YAML frontmatter ([rikugan/skills/builtins/]())
- **Custom skill support** — User-created skills in `~/.idapro/rikugan/skills/` or `~/.binaryninja/rikugan/skills/`
- **MCP server integration** — External tool servers via Multi-Client Protocol, bridged into `ToolRegistry` ([rikugan/mcp/]())

Skills are activated via `/skill-slug` syntax and inject domain-specific context into the system prompt.

**Sources:** [README.md:64](), [AGENTS.md:100-116]()

---

## System Requirements

| Requirement | Details |
|-------------|---------|
| **Host Platform** | IDA Pro 9.0+ with Hex-Rays **or** Binary Ninja (UI mode) |
| **Python Version** | 3.10+ (3.10 recommended for IDA Pro due to Shiboken UAF) |
| **LLM Provider** | At least one of: Anthropic (Claude), OpenAI (GPT), Google (Gemini), MiniMax, Ollama, or OpenAI-compatible endpoint |
| **Operating System** | Windows, macOS, Linux |

### Python Version Warning (IDA Pro)

IDA Pro's Qt/PySide6 binding (Shiboken) has a known Use-After-Free bug triggered when Python > 3.10 imports C-extension modules during Qt signal dispatch. Rikugan mitigates this via:
- `importlib.import_module()` for all `ida_*` imports
- Re-entrancy guard on `builtins.__import__`

**Python 3.10 is the safest choice for IDA Pro.** See [upstream report](https://community.hex-rays.com/t/ida-9-3-b1-macos-arm64-uaf-crash/646).

**Sources:** [README.md:85-92](), [AGENTS.md:560-567]()

---

## Key System Components

The following diagram maps high-level concepts to their implementation in the codebase:

```mermaid
graph TB
    subgraph "User-Facing Concepts"
        Chat["Multi-Tab Chat Interface"]
        Commands["Slash Commands<br/>/explore /modify /plan"]
        Tools["60+ Tools<br/>Navigation, Decompiler, IL"]
        Memory["Persistent Memory<br/>RIKUGAN.md"]
    end
    
    subgraph "Core Implementation"
        PanelCore["rikugan/ui/panel_core.py<br/>RikuganPanelCore<br/>QTabWidget"]
        ChatView["rikugan/ui/chat_view.py<br/>ChatView<br/>Message Rendering"]
        
        LoopPy["rikugan/agent/loop.py<br/>AgentLoop.run()<br/>Generator-based Turn Cycle"]
        
        ToolReg["rikugan/tools/registry.py<br/>ToolRegistry<br/>execute(), register_module()"]
        ToolBase["rikugan/tools/base.py<br/>@tool decorator<br/>ToolDefinition"]
        
        MemFile["RIKUGAN.md<br/>Next to IDB/BNDB"]
        SaveMem["rikugan/agent/loop.py<br/>_handle_save_memory_tool()"]
    end
    
    subgraph "Command Processing"
        CmdDetect["rikugan/agent/loop.py:280-350<br/>Command Detection"]
        ExploreMode["rikugan/agent/exploration_mode.py<br/>ExplorationOrchestrator"]
        PlanMode["rikugan/agent/plan_mode.py<br/>PlanExecutor"]
    end
    
    Chat --> PanelCore
    Chat --> ChatView
    
    Commands --> CmdDetect
    CmdDetect --> ExploreMode
    CmdDetect --> PlanMode
    
    Tools --> ToolReg
    Tools --> ToolBase
    ToolReg --> LoopPy
    
    Memory --> MemFile
    Memory --> SaveMem
    SaveMem --> LoopPy
    
    PanelCore --> LoopPy
```

### Component Responsibilities

| Concept | Implementation | File Path | Primary Responsibility |
|---------|---------------|-----------|----------------------|
| **Agent Orchestration** | `AgentLoop` | [rikugan/agent/loop.py]() | Generator-based turn cycle, tool execution, streaming |
| **UI Framework** | `RikuganPanelCore` | [rikugan/ui/panel_core.py]() | Multi-tab chat, event routing, export |
| **Session Management** | `SessionControllerBase` | [rikugan/ui/session_controller_base.py]() | Multi-session state, fork, auto-save |
| **Tool System** | `ToolRegistry`, `@tool` | [rikugan/tools/registry.py](), [rikugan/tools/base.py]() | Tool registration, execution, schema generation |
| **LLM Abstraction** | `ProviderRegistry`, `LLMProvider` | [rikugan/providers/registry.py](), [rikugan/providers/base.py]() | Multi-provider support, streaming |
| **Context Management** | `ContextWindowManager` | [rikugan/agent/context_window.py]() | Token tracking, message compaction |
| **Mutation Tracking** | `MutationRecord`, `build_reverse_record` | [rikugan/agent/mutation.py]() | Reversible database changes, `/undo` |
| **Prompt Construction** | `build_system_prompt()` | [rikugan/agent/system_prompt.py]() | Host-specific prompts, context injection |

**Sources:** [AGENTS.md:336-355]()

---

## How It Works (Brief Overview)

### Agent Execution Pipeline

```mermaid
sequenceDiagram
    participant User
    participant UI as "RikuganPanelCore"
    participant Runner as "BackgroundAgentRunner"
    participant Loop as "AgentLoop.run()"
    participant LLM as "LLMProvider"
    participant Tools as "ToolRegistry"
    
    User->>UI: "Submit message"
    UI->>Runner: "start(message)"
    Runner->>Loop: "Yield TurnEvent stream"
    
    Loop->>Loop: "Parse commands (/explore, /plan)"
    Loop->>Loop: "build_system_prompt()"
    Loop->>LLM: "stream_chat_completion()"
    
    loop "Streaming Response"
        LLM-->>Loop: "TEXT_DELTA chunks"
        Loop-->>Runner: "Yield TEXT_DELTA"
        Runner-->>UI: "Event via queue"
        UI->>User: "Display streaming text"
        
        alt "Tool call detected"
            LLM-->>Loop: "Tool call chunk"
            Loop->>Tools: "execute(tool_name, args)"
            Tools-->>Loop: "Result"
            Loop-->>Runner: "Yield TOOL_RESULT"
            Runner-->>UI: "Event via queue"
            UI->>User: "Display tool execution"
        end
    end
    
    LLM-->>Loop: "Stream complete"
    Loop-->>Runner: "Yield TURN_END"
    Runner-->>UI: "Final events"
    UI->>User: "Display complete response"
```

**Key execution principles:**

1. **Generator-based turns** — `AgentLoop.run()` is a Python generator that yields `TurnEvent` objects ([rikugan/agent/turn.py:10-30]())
2. **Background thread execution** — `BackgroundAgentRunner` wraps the generator in a separate thread to prevent UI blocking
3. **Event queue communication** — Thread-safe `queue.Queue` (maxsize=500) bridges background thread to Qt UI thread
4. **IDA API marshalling** — `@idasync` decorator ([rikugan/core/thread_safety.py]()) ensures all IDA API calls execute on the main thread
5. **Streaming token display** — LLM responses stream token-by-token with tool calls intercepted and executed inline

**Sources:** [AGENTS.md:140-167]()

### Threading Model

| Thread | Components | Constraints |
|--------|-----------|-------------|
| **Main Thread** | All Qt widgets, IDA API calls | Required for IDA API (non-thread-safe), UI rendering |
| **Background Thread** | `AgentLoop`, LLM streaming, tool dispatch | Spawned by `BackgroundAgentRunner` |
| **Communication** | `queue.Queue` polled by `QTimer` (50ms) | No Qt signals across threads |

Binary Ninja's API is thread-safe and does not require marshalling, but the same architecture is used for consistency.

**Sources:** [AGENTS.md:440-443]()

---

## Recommended LLM Providers

| Provider | Model | Notes |
|----------|-------|-------|
| **Anthropic** | Claude Opus 4.6, Sonnet 4.6 | Best overall performance; OAuth + prompt caching support |
| **MiniMax** | M2.5, Highspeed | Comparable to Opus; generous limits, low cost |
| **Google** | Gemini 2.5 / 3 / 3.1 Pro | Solid results; higher hallucination rate |
| **OpenAI** | GPT-4 Turbo, GPT-4 | Supported via standard API |
| **Ollama** | Local models (LLAMA, Mistral) | Privacy-focused; experimental for RE tasks |

All providers implement the `LLMProvider` interface ([rikugan/providers/base.py]()) and are managed by `ProviderRegistry` ([rikugan/providers/registry.py]()).

**Sources:** [README.md:72-83]()

---

## Next Steps

- For installation instructions: [Getting Started](#2)
- For architecture deep-dive: [Core Architecture](#3)
- For UI usage guide: [User Interface Guide](#4)
- For tool development: [Tool System](#6)
- For security considerations: [Security](#8)

**Sources:** [README.md:1-105](), [AGENTS.md:1-582]()

---

