<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/ml-intern · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [agent/README.md](agent/README.md)
- [agent/core/__init__.py](agent/core/__init__.py)
- [configs/cli_agent_config.json](configs/cli_agent_config.json)
- [configs/frontend_agent_config.json](configs/frontend_agent_config.json)
- [tests/unit/test_cli_local_models.py](tests/unit/test_cli_local_models.py)

</details>



The `ml-intern` project is an autonomous machine learning engineering agent designed to research, implement, and ship high-quality ML code within the Hugging Face ecosystem. It provides deep integration with Hugging Face services—including Hub repositories, datasets, documentation, and cloud compute (HF Jobs)—to provide a "hands-on" engineering experience. [README.md:4]()

> [!IMPORTANT]
> **This repo is archived.** ML Intern has now moved to [HuggingChat](https://huggingface.co/chat/?mode=ml-intern), and you can use it there. [README.md:1-2]()

The system is built on an asynchronous, queue-based architecture that supports both a terminal-based CLI and a React-powered web interface. [agent/README.md:7-11]()

Sources: [README.md:1-4](), [agent/README.md:7-11]()

## System Purpose and Scope

`ml-intern` bridges the gap between high-level ML requests and low-level implementation. It is designed to autonomously handle the full lifecycle of an ML task:
1. **Research**: Exploring current documentation and papers using specialized tools.
2. **Plan**: Breaking down tasks and verifying resource availability (models, datasets, hardware).
3. **Implement**: Executing Python scripts or Docker containers on local or cloud infrastructure. [README.md:4]()

For installation, environment setup, and running the agent for the first time in both CLI and web modes, see [Getting Started](#1.1).

Sources: [README.md:4](), [agent/README.md:1-21]()

## High-Level Architecture

The system operates using a producer-consumer pattern. User inputs (submissions) are placed into a `submission_queue`, processed by the agent core via `agent_loop.py`, and resulting state changes or logs are emitted via an `event_queue` for the UI to render. [agent/README.md:7-11](), [agent/README.md:16-17]()

### Component Interaction Diagram
The following diagram illustrates how the core Python entities manage the flow from user input to tool execution, bridging Natural Language Space to Code Entity Space.

**Agent Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt / CLI Input"]
        B["Web Frontend (React)"]
    end

    subgraph "Code Entity Space"
        C["cli() / submission_loop (agent/agent_loop.py)"]
        D["Handlers.run_agent (agent/agent_loop.py)"]
        E["ContextManager (agent/context_manager/manager.py)"]
        F["ToolRouter (agent/core/tools.py)"]
    end

    subgraph "Hugging Face Ecosystem"
        G["HF Hub (Models/Datasets)"]
        H["HF Jobs (Compute)"]
        I["HF Spaces (Sandbox)"]
    end

    A -->|enqueue| C
    B -->|enqueue| C
    C -->|dispatch| D
    D -->|manage history| E
    D -->|execute| F
    F -->|API calls| G
    F -->|submit| H
    F -->|provision| I
```
Sources: [agent/README.md:7-11](), [agent/README.md:16-21](), [agent/core/__init__.py:6-12]()

For a deep dive into the end-to-end data flow, producer-consumer queue pattern, event types, and deployment modes, see [System Architecture](#1.2).

Sources: [agent/README.md:7-11](), [agent/README.md:16-21](), [agent/core/__init__.py:6-12]()

## Dual Interface Support

The project is interface-agnostic, supporting two primary modes of operation:

### 1. CLI Interface
The CLI provides a rich terminal experience. It supports:
* **Interactive Mode**: A chat environment with slash commands (e.g., `/undo`, `/model`, `/share-traces`). [README.md:4](), [README.md:4]()
* **Headless Mode**: Single-prompt execution for automated workflows. [README.md:4]()
* **Local vs Sandbox**: Can run tools locally or in a remote HF Space sandbox via `--sandbox-tools`. [README.md:4]()

### 2. Web Interface
The web interface consists of a FastAPI backend and a React frontend. [AGENTS.md:5-9]()
* **Backend**: Manages `AgentSession` instances and provides SSE (Server-Sent Events) for real-time streaming. [agent/README.md:17-17]()
* **Frontend**: A modern UI featuring hardware pricing, code editors, and visual plan tracking. [AGENTS.md:5-7]()

Sources: [README.md:4](), [AGENTS.md:5-9](), [agent/README.md:21]()

## Core Subsystems

| Subsystem | Primary Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **Agent Core** | Orchestrates the LLM loop, manages state, and executes tool calls. | `agent_loop.py`, `session.py` [agent/README.md:16-17]() |
| **Context Manager** | Maintains conversation history and assembles system prompts. | `context_manager/` [agent/README.md:19-19]() |
| **Tool System** | Routes agent requests to built-in tools or MCP servers. | `ToolRouter`, `create_builtin_tools` [agent/core/__init__.py:6-7]() |

### Tool Execution Flow
The agent interacts with the environment through a `ToolRouter` which maps LLM `tool_calls` to Python functions.

**Tool Call Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        A["LLM Response (litellm.acompletion)"]
    end

    subgraph "Code Entity Space"
        B["ToolSpec (agent/core/tools.py)"]
        C["ToolRouter.execute_tool"]
        D["create_builtin_tools (agent/core/tools.py)"]
    end

    A -->|JSON tool_call| C
    C -->|lookup| B
    B -->|call| D
```
Sources: [agent/core/__init__.py:6-12](), [agent/README.md:18-18]()

## Ecosystem Integration
`ml-intern` is optimized for the Hugging Face platform:
* **HF Jobs**: Tools to submit training tasks to cloud infrastructure. [README.md:4]()
* **Sandbox**: Provisioning ephemeral HF Spaces for isolated execution. [README.md:4]()
* **Trace Sharing**: Auto-uploading session trajectories to private HF datasets (e.g., `ml-intern-sessions`) for viewing in the Agent Trace Viewer. [README.md:4](), [configs/cli_agent_config.json:4-6]()
* **MCP**: Integration with `hf-mcp-server` for extended capabilities. [configs/cli_agent_config.json:16-21]()
* **Model Routing**: Defaulting to models like `GLM-5.2` via HF Inference Providers. [configs/cli_agent_config.json:2](), [tests/unit/test_cli_local_models.py:42-45]()

Sources: [README.md:4](), [configs/cli_agent_config.json:1-22](), [tests/unit/test_cli_local_models.py:42-45]()

## Project Status and Retirement

As noted in the repository archival notice, development has concluded and the project has transitioned to HuggingChat [README.md:1-2](). The hosted Space runs a retirement page via `backend/retired_main.py` [AGENTS.md:7](), while CLI workflows remain available locally. For details on the retirement path, archived code paths, and test coverage, see [Project Status and Retirement](#1.3).

Sources: [README.md:1-4](), [AGENTS.md:7]()

---

