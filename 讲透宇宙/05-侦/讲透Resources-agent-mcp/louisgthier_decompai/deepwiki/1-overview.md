<!-- source: DeepWiki mcp.deepwiki.com · repo louisgthier/decompai · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.py](src/main.py)

</details>



This document provides a high-level introduction to DecompAI, its architecture, and its core components. It is intended for developers, reverse engineers, and technical users who want to understand how the system works.

For detailed information about specific subsystems, see:
- Installation and setup instructions: [Getting Started](#2)
- Deep dive into the agent system: [LangGraph Agent System](#3.1)
- Tool documentation: [Binary Analysis Tools](#4)
- Docker execution architecture: [Sandboxed Execution](#5)

---

## What is DecompAI

DecompAI is an LLM-powered agent that automates binary analysis and decompilation workflows. It combines large language model reasoning with traditional reverse engineering tools (objdump, Ghidra, radare2) to help users understand, analyze, and decompile compiled binaries through a conversational interface.

The system implements a ReAct-style agent using LangGraph that can:
- Disassemble and analyze x86 Linux ELF binaries
- Decompile functions using Ghidra's headless analyzer
- Execute radare2 commands with stateful session management
- Write decompiled code to organized workspace files
- Maintain persistent analysis sessions keyed by binary hash

All tool execution happens in isolated Docker containers, providing security and reproducibility.

**Sources:** [README.md:1-36](), [src/main.py:1-52]()

---

## Core Components

DecompAI consists of four major subsystems:

| Component | Purpose | Key Code Entity |
|-----------|---------|-----------------|
| **Gradio Web UI** | User interface for binary upload and chat | `demo_block()` in [src/main.py:234-583]() |
| **LangGraph Agent** | Orchestrates LLM reasoning and tool execution | `graph` compiled from `StateGraph` in [src/main.py:199-220]() |
| **Tool System** | Binary analysis capabilities available to the agent | `all_tools` list in [src/main.py:44-51]() |
| **Docker Execution** | Sandboxed tool execution in isolated containers | `run_command_in_docker` in utils and `DockerizedBashProcess` |

**Sources:** [src/main.py:1-587](), high-level diagrams

---

## System Architecture

The following diagram shows how the major components interact, using actual code entities from the codebase:

```mermaid
graph TB
    subgraph Browser["User Browser"]
        UI["Gradio Interface<br/>Port 7860"]
    end
    
    subgraph AppContainer["decompai Container"]
        DemoBlock["demo_block()<br/>src/main.py:234"]
        ProcessRequest["process_request()<br/>src/main.py:415"]
        Graph["graph = create_react_agent()<br/>src/main.py:220"]
        CallModel["call_model()<br/>src/main.py:107"]
        ToolNode["tool_node = ToolNode(all_tools)<br/>src/main.py:53"]
        State["State TypedDict<br/>src/state.py"]
        Utils["src/utils"]
        Config["settings<br/>src/config.py"]
    end
    
    subgraph Tools["Tool Implementations"]
        DisasmTools["disassemble_binary<br/>disassemble_section<br/>disassemble_function"]
        GhidraTools["decompile_function_with_ghidra<br/>run_ghidra_post_script"]
        R2Tools["r2_stateful_shell<br/>r2_stateless_shell"]
        ShellTools["kali_stateful_shell<br/>SandboxedShellTool"]
        FileTools["ReadFileTool<br/>WriteFileTool<br/>ListDirectoryTool"]
    end
    
    subgraph Runners["Runner Containers<br/>kalilinux/kali-rolling"]
        Ghidra["Ghidra 11.3<br/>analyzeHeadless"]
        R2["radare2<br/>r2dec, r2ghidra"]
        Objdump["objdump<br/>+ arch variants"]
        Bash["Bash Shell"]
    end
    
    subgraph LLM["LLM Providers"]
        OpenAI["ChatOpenAI<br/>src/main.py:94"]
        Gemini["ChatGoogleGenerativeAI<br/>src/main.py:84"]
    end
    
    subgraph Storage["Persistent Storage"]
        Sessions["Session Directories<br/>ANALYSIS_SESSIONS_ROOT"]
        Workspace["agent_workspace/<br/>per session"]
    end
    
    UI -->|"HTTP"| DemoBlock
    DemoBlock -->|"file.upload()"| StartSession["start_session()<br/>src/main.py:275"]
    DemoBlock -->|"chat_interface"| ProcessRequest
    ProcessRequest -->|"graph.astream()"| Graph
    Graph -->|"invokes"| CallModel
    Graph -->|"invokes"| ToolNode
    CallModel -->|"model.ainvoke()"| OpenAI
    CallModel -->|"model.ainvoke()"| Gemini
    Graph <-->|"reads/updates"| State
    ToolNode -->|"executes"| Tools
    Tools --> DisasmTools
    Tools --> GhidraTools
    Tools --> R2Tools
    Tools --> ShellTools
    Tools --> FileTools
    DisasmTools -->|"calls"| Utils
    GhidraTools -->|"calls"| Utils
    R2Tools -->|"calls"| Utils
    Utils -->|"spawns"| Runners
    ShellTools -->|"spawns"| Runners
    Runners --> Ghidra
    Runners --> R2
    Runners --> Objdump
    Runners --> Bash
    StartSession -->|"create_session_for_binary()"| Sessions
    State -->|"save_state()<br/>load_state()"| Sessions
    FileTools -->|"reads/writes"| Workspace
    Sessions --> Workspace
    Config -.->|"configures"| Graph
    Config -.->|"configures"| CallModel
```

This architecture implements a Docker-in-Docker pattern where the main application container spawns ephemeral runner containers for tool execution. The `graph` object is a compiled LangGraph workflow that orchestrates the agent's reasoning loop.

**Sources:** [src/main.py:1-587](), high-level architecture diagram

---

## Key Workflows

### Binary Upload and Session Initialization

```mermaid
sequenceDiagram
    participant User
    participant start_session
    participant hash_file
    participant Sessions
    participant disassemble_binary
    participant tool_node
    
    User->>start_session: "Upload binary file"
    start_session->>hash_file: "Calculate SHA-256"
    hash_file-->>start_session: "session hash"
    start_session->>Sessions: "create_session_for_binary()"
    Sessions-->>start_session: "session_path"
    start_session->>disassemble_binary: "Disassemble binary"
    disassemble_binary-->>start_session: "disassembled_code.asm"
    start_session->>tool_node: "Invoke initial tools"
    tool_node-->>start_session: "Tool results"
    start_session->>Sessions: "save_state()"
    start_session-->>User: "Session ready"
```

The `start_session` function at [src/main.py:275-402]() handles binary upload. It computes a SHA-256 hash to create or restore a session directory, disassembles the binary using `utils.disassemble_binary()`, and populates the initial conversation history. For small binaries, the full disassembly is included; for large binaries, `summarize_assembly` is called instead.

**Sources:** [src/main.py:275-402](), session management diagram

### Agent Execution Loop

```mermaid
stateDiagram-v2
    [*] --> call_model
    call_model --> should_continue_or_feedback: "AIMessage"
    should_continue_or_feedback --> tool_node: "has tool_calls"
    should_continue_or_feedback --> request_feedback: "critical_step"
    should_continue_or_feedback --> [*]: "END"
    tool_node --> call_model: "ToolMessage"
    request_feedback --> call_model: "HumanMessage"
```

The agent workflow is defined in [src/main.py:199-220](). The `call_model` node invokes the LLM with the current message history. The `should_continue_or_feedback` function routes based on whether the AI's response contains `tool_calls`. Tool execution happens in the `tool_node`, which returns `ToolMessage` results that flow back to `call_model`.

The actual implementation uses `create_react_agent()` from LangGraph's prebuilt utilities, which handles this loop automatically.

**Sources:** [src/main.py:107-149](), [src/main.py:199-220](), LangGraph agent diagram

### Tool Execution Flow

```mermaid
graph LR
    Agent["graph.astream()"] -->|"tool_calls"| ToolNode["ToolNode(all_tools)"]
    ToolNode --> CustomTools["Custom Tools<br/>src/tools/"]
    ToolNode --> FileTools["FileManagementToolkit"]
    CustomTools --> Wrapper["create_tool_function()"]
    Wrapper --> InjectedState["InjectedState<br/>state parameter"]
    CustomTools --> Utils["utils functions"]
    Utils --> RunCommandInDocker["run_command_in_docker()"]
    RunCommandInDocker --> DockerClient["Docker API<br/>/var/run/docker.sock"]
    DockerClient --> RunnerContainer["kalilinux/kali-rolling"]
    FileTools --> AgentWorkspace["agent_workspace/<br/>session directory"]
```

Tools are bound to the LLM using `model.bind_tools(all_tools)` at [src/main.py:104](). Custom tools in [src/tools/]() use the `@tool` decorator with `InjectedState` to access the current state. The `create_tool_function` wrapper ensures state is properly injected. Most tools ultimately call `run_command_in_docker` from utils, which spawns ephemeral runner containers.

**Sources:** [src/main.py:44-53](), [src/tools/tools.py](), tool execution diagram

---

## Technology Stack

DecompAI is built on the following technologies:

| Technology | Purpose | Key Integration Point |
|------------|---------|----------------------|
| **LangGraph** | Agent workflow orchestration | `create_react_agent()` in [src/main.py:220]() |
| **LangChain** | LLM abstraction and tool binding | `ChatOpenAI`, `ChatGoogleGenerativeAI` in [src/main.py:74-104]() |
| **Gradio** | Web UI framework | `gr.Blocks()` in [src/main.py:585-587]() |
| **Docker** | Container execution via Docker-in-Docker | `/var/run/docker.sock` mount in docker-compose.yaml |
| **OpenAI API** | LLM provider (GPT-4, GPT-4o-mini) | Configured via `OPENAI_API_KEY` |
| **Google Gemini API** | LLM provider (Gemini 2.5 Pro/Flash) | Configured via `GEMINI_API_KEY` |
| **Ghidra 11.3** | Decompiler (headless mode) | Pre-installed in runner image |
| **radare2** | Reverse engineering framework | Pre-installed with r2dec, r2ghidra plugins |
| **objdump** | Disassembler | Multi-architecture variants in runner |
| **Kali Linux** | Base OS for runner containers | `kalilinux/kali-rolling` image |
| **pydantic-settings** | Configuration management | `settings` object in [src/config.py]() |
| **tiktoken** | Token counting for context management | `count_tokens()` in utils |

**Sources:** [src/main.py:1-39](), [README.md:28-36](), [README.md:49-71]()

---

## Message Flow and State Management

DecompAI uses LangChain's message types to structure conversation:

| Message Type | Role | Created By |
|--------------|------|------------|
| `HumanMessage` | User input | `process_request` when user sends a message |
| `AIMessage` | LLM response, may contain `tool_calls` | `call_model` after LLM invocation |
| `ToolMessage` | Tool execution result, has `tool_call_id` | `ToolNode` after tool execution |
| `SystemMessage` | System instructions | `start_session` with initial prompt |

The `State` TypedDict (defined in [src/state.py]()) flows through the entire graph and contains:

- `messages`: List of all conversation messages
- `binary_path`: Path to the uploaded binary
- `session_path`: Directory for this analysis session
- `model_name`: Selected LLM model
- `model_context_length`: Token limit for the model
- `r2_stateful_shell_history`: Command history for radare2 stateful mode
- `r2_stateful_shell_output_line_count`: Line counter for output filtering

State is persisted to `state.json` in the session directory using LangChain's `dumps()` and `loads()` serialization functions ([src/main.py:151-173]()).

**Sources:** [src/main.py:107-173](), [src/state.py](), message processing diagram

---

## Docker-in-Docker Architecture

The application runs in a container but spawns additional "runner" containers for tool execution. This is achieved by mounting the host's Docker socket into the application container:

```yaml
# docker-compose.yaml
volumes:
  - /var/run/docker.sock:/var/run/docker.sock
```

When a tool needs to execute (e.g., `disassemble_binary`), the flow is:

1. Tool invoked by `ToolNode`
2. Tool calls `utils.run_command_in_docker()`
3. Utility creates Docker client from `/var/run/docker.sock`
4. Spawns `kalilinux/kali-rolling` container with command
5. Mounts session workspace into runner
6. Executes command and returns output
7. Destroys ephemeral runner container

This pattern provides isolation, reproducibility, and access to pre-installed tools (Ghidra, radare2) without polluting the application container.

For interactive shells, `SandboxedShellTool` uses `DockerizedBashProcess` to maintain persistent containers across multiple commands.

**Sources:** [README.md:60-102](), Docker-in-Docker diagram, [src/tools/sandboxed_shell.py]()

---

## Session Persistence

Each uploaded binary gets a unique session identified by its SHA-256 hash:

```python
# From start_session
session_path = utils.create_session_for_binary(file)
# Creates: /tmp/decompai_analysis_sessions/<sha256_hash>/
```

The session directory contains:
- **Binary copy**: Original uploaded file
- **disassembled_code.asm**: Full disassembly output
- **state.json**: Serialized State object with message history
- **agent_workspace/**: Working directory for decompiled files
- **Ghidra projects**: `.gpr` and `.rep` files from Ghidra analysis

Re-uploading the same binary automatically restores the previous session via `load_state()` at [src/main.py:162-173]().

**Sources:** [src/main.py:151-197](), [src/main.py:275-402](), session management diagram

---

## Configuration

System configuration is managed through `pydantic-settings` in [src/config.py](). Key settings are loaded from environment variables:

| Environment Variable | Purpose | Default |
|---------------------|---------|---------|
| `LLM_MODEL` | Model selection (e.g., "gpt-4o-mini", "gemini-2.5-pro") | "gpt-4o-mini" |
| `OPENAI_API_KEY` | OpenAI API authentication | (required) |
| `GEMINI_API_KEY` | Google Gemini API authentication | (required for Gemini models) |
| `ANALYSIS_SESSIONS_ROOT` | Root directory for session storage | "/tmp/decompai_analysis_sessions" |
| `AGENT_WORKSPACE_NAME` | Workspace folder name per session | "agent_workspace" |
| `DECOMPAI_RUNNER_IMAGE` | Docker image for runner containers | Auto-detected |

The `settings` object is imported throughout the codebase for consistent configuration access.

**Sources:** [src/config.py](), [src/main.py:32](), [README.md:49-58]()

---

