<!-- source: DeepWiki mcp.deepwiki.com · repo simular-ai/Agent-S · page 7 AgentS2.5 System · fetched 2026-11-13 -->

# AgentS2.5 System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s1/cli_app.py](gui_agents/s1/cli_app.py)
- [gui_agents/s2_5/agents/agent_s.py](gui_agents/s2_5/agents/agent_s.py)
- [gui_agents/s2_5/cli_app.py](gui_agents/s2_5/cli_app.py)
- [gui_agents/s2_5/core/engine.py](gui_agents/s2_5/core/engine.py)
- [gui_agents/s2_5/core/mllm.py](gui_agents/s2_5/core/mllm.py)
- [gui_agents/s2_5/utils/common_utils.py](gui_agents/s2_5/utils/common_utils.py)

</details>



## Purpose and Scope

This document describes **AgentS2.5**, a streamlined version of the Agent-S framework optimized for performance on the OSWorld benchmark. It replaces the hierarchical Manager-Worker architecture found in AgentS2 with a flat, single-agent design. AgentS2.5 achieved state-of-the-art results on OSWorld-Verified by reducing architectural complexity and inference overhead.

For details on the hierarchical architecture, see [AgentS2 System (Hierarchical)](#6). For the latest iteration featuring code execution and fact captioning, see [AgentS3 System (Current)](#3).

## System Overview

AgentS2.5 shifts from task decomposition to direct execution. By eliminating the Manager component and its associated Directed Acyclic Graph (DAG) planning, the system relies on a single `Worker` agent to handle both reasoning and action generation. This version also removes the complex Knowledge Base and memory systems (Episodic/Narrative) in favor of a fixed-length trajectory buffer.

### Key Simplifications from AgentS2

| Feature | AgentS2 | AgentS2.5 |
|---------|---------|-----------|
| **Architecture** | Manager-Worker Hierarchy | Flat Single Agent [gui_agents/s2_5/agents/agent_s.py:48-49]() |
| **Planning** | DAG-based decomposition | Direct action planning [gui_agents/s2_5/agents/agent_s.py:86-88]() |
| **Memory** | Episodic + Narrative Memory | Removed |
| **Trajectory** | Variable length | Fixed max length (`max_trajectory_length`) [gui_agents/s2_5/agents/agent_s.py:56]() |
| **Reflection** | Integrated in Worker | Optional via flag [gui_agents/s2_5/agents/agent_s.py:57]() |

Sources: [gui_agents/s2_5/agents/agent_s.py:48-82]()

## Architecture Overview

The following diagram illustrates the relationship between the CLI entry point, the main agent class, and the underlying worker and grounding components.

```mermaid
graph TB
    subgraph "AgentS2_5 System Space"
        CLI["cli_app.py<br/>(run_agent loop)"]
        Agent["AgentS2_5<br/>(Main Class)"]
        WorkerObj["Worker<br/>(Executor)"]
        Grounding["OSWorldACI<br/>(Grounding Agent)"]
    end
    
    subgraph "Code Entity Space"
        LMMAgent["LMMAgent<br/>(mllm.py)"]
        Engine["LMMEngine<br/>(engine.py)"]
        PyAuto["PyAutoGUI<br/>(Execution)"]
    end
    
    CLI -- "calls predict()" --> Agent
    Agent -- "delegates to" --> WorkerObj
    WorkerObj -- "uses" --> Grounding
    WorkerObj -- "calls get_response()" --> LMMAgent
    LMMAgent -- "wraps" --> Engine
    CLI -- "exec(code)" --> PyAuto
```

**Diagram: AgentS2.5 System Architecture**

Sources: [gui_agents/s2_5/cli_app.py:154-214](), [gui_agents/s2_5/agents/agent_s.py:74-82](), [gui_agents/s2_5/core/mllm.py:17-45]()

## Core Components

### AgentS2_5 Class
The `AgentS2_5` class, defined in `gui_agents/s2_5/agents/agent_s.py`, serves as the primary interface. It inherits from `UIAgent` [gui_agents/s2_5/agents/agent_s.py:11]() and manages a single `Worker` instance [gui_agents/s2_5/agents/agent_s.py:76]().

**Initialization Parameters:**
- `engine_params`: Configuration for the LLM [gui_agents/s2_5/agents/agent_s.py:62]().
- `grounding_agent`: Instance of `ACI` (typically `OSWorldACI`) [gui_agents/s2_5/agents/agent_s.py:63]().
- `max_trajectory_length`: Limits the number of previous steps/images sent to the LLM (default 8) [gui_agents/s2_5/agents/agent_s.py:70]().
- `enable_reflection`: Toggles the reflection mechanism within the worker [gui_agents/s2_5/agents/agent_s.py:71]().

For details, see [AgentS2_5 Architecture](#7.1).

### Worker and Reflection
The `Worker` class handles the actual generation of next actions [gui_agents/s2_5/agents/agent_s.py:86](). It maintains the visual trajectory and can optionally trigger a reflection step to evaluate past failures before proposing a new action.

For details, see [Worker Implementation in S2.5](#7.2).

### Grounding and ACI
AgentS2.5 uses `OSWorldACI` [gui_agents/s2_5/cli_app.py:14]() to translate high-level action descriptions into specific screen coordinates. This grounding agent is passed into the `AgentS2_5` constructor and utilized by the `Worker` to produce executable code.

Sources: [gui_agents/s2_5/agents/agent_s.py:51-82](), [gui_agents/s2_5/cli_app.py:339-353]()

## Execution Flow

The system operates in a loop within `cli_app.py`'s `run_agent` function [gui_agents/s2_5/cli_app.py:154]().

```mermaid
sequenceDiagram
    participant CLI as cli_app.py
    participant Agent as AgentS2_5
    participant Worker as Worker
    participant LLM as LMMAgent
    
    CLI->>CLI: pyautogui.screenshot()
    CLI->>Agent: predict(instruction, observation)
    Agent->>Worker: generate_next_action(instruction, obs)
    Worker->>LLM: get_response()
    LLM-->>Worker: Raw Action Text
    Worker-->>Agent: Action Code + Info
    Agent-->>CLI: (info, code)
    CLI->>CLI: exec(code[0])
```

**Diagram: S2.5 Prediction and Execution Flow**

Sources: [gui_agents/s2_5/cli_app.py:164-214](), [gui_agents/s2_5/agents/agent_s.py:84-94]()

### Code Execution and Utilities
- **Code Parsing**: The system uses `parse_single_code_from_string` to extract executable snippets from LLM responses [gui_agents/s2_5/utils/common_utils.py:44]().
- **Safety**: `call_llm_safe` provides a retry mechanism (up to 3 attempts) for LLM API calls [gui_agents/s2_5/utils/common_utils.py:7-26]().
- **Signal Handling**: A `signal_handler` allows users to pause the agent mid-execution using `Ctrl+C` and resume with `Esc` [gui_agents/s2_5/cli_app.py:48-87]().

Sources: [gui_agents/s2_5/utils/common_utils.py:1-107](), [gui_agents/s2_5/cli_app.py:48-87]()

## LLM Engine Abstraction
AgentS2.5 leverages a multi-provider engine architecture. The `LMMAgent` [gui_agents/s2_5/core/mllm.py:17]() dynamically instantiates specific engines based on `engine_type` (e.g., `openai`, `anthropic`, `gemini`, `vllm`) [gui_agents/s2_5/core/mllm.py:21-39]().

**Supported Engines:**
- `LMMEngineOpenAI` [gui_agents/s2_5/core/engine.py:19]()
- `LMMEngineAnthropic` [gui_agents/s2_5/core/engine.py:71]()
- `LMMEngineGemini` [gui_agents/s2_5/core/engine.py:151]()
- `LMMEnginevLLM` [gui_agents/s2_5/core/engine.py:255]()

Sources: [gui_agents/s2_5/core/mllm.py:17-45](), [gui_agents/s2_5/core/engine.py:1-300]()

---

