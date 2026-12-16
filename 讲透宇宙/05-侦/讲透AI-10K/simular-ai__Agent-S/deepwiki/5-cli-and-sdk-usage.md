<!-- source: DeepWiki mcp.deepwiki.com · repo simular-ai/Agent-S · page 5 CLI and SDK Usage · fetched 2026-11-19 -->

# CLI and SDK Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/cli_app.py](gui_agents/s2/cli_app.py)
- [gui_agents/s3/cli_app.py](gui_agents/s3/cli_app.py)
- [gui_agents/s3/utils/local_env.py](gui_agents/s3/utils/local_env.py)
- [osworld_setup/s2/run.py](osworld_setup/s2/run.py)

</details>



This document provides comprehensive guidance on using Agent-S through its command-line interface (CLI) and Python SDK. It covers the `agent_s` command-line tool and programmatic instantiation of agents for integration into custom applications.

For information about the underlying agent architectures, see [AgentS3 Architecture](#3.1), [AgentS2_5 Architecture](#7.1), and [AgentS2 Hierarchical Architecture](#6.1). For details on evaluation in benchmark environments, see [Evaluation Frameworks](#9).

## Overview of Usage Patterns

Agent-S provides two primary usage patterns:

1. **CLI Mode**: Interactive execution via the CLI application for ad-hoc task automation on local machines.
2. **SDK Mode**: Programmatic control via Python imports for integration into larger systems, custom evaluation frameworks, or production deployments.

Both modes share the same underlying infrastructure but differ in how observations are provided and how the execution loop is managed.

## CLI Execution Flow

The CLI application provides an interactive loop for executing tasks on the local machine using `pyautogui` for screen capture and action execution.

### CLI Architecture Diagram

```mermaid
graph TB
    subgraph "CLI Layer (gui_agents/s3/cli_app.py)"
        CLI["main()"]
        ArgParse["argparse.ArgumentParser"]
        RunAgent["run_agent() loop"]
    end
    
    subgraph "Logic Layer"
        OSWorldACI["OSWorldACI<br/>(gui_agents/s3/agents/grounding.py)"]
        AgentS3["AgentS3<br/>(gui_agents/s3/agents/agent_s.py)"]
        LocalEnv["LocalEnv<br/>(gui_agents/s3/utils/local_env.py)"]
    end
    
    subgraph "Execution Layer"
        PyAutoGUI["pyautogui.screenshot()"]
        PythonExec["exec(code)"]
        BashExec["LocalController.run_bash_script()"]
    end
    
    CLI --> ArgParse
    ArgParse --> AgentS3
    ArgParse --> OSWorldACI
    
    CLI --> RunAgent
    RunAgent --> PyAutoGUI
    RunAgent --> AgentS3
    AgentS3 --> OSWorldACI
    
    RunAgent --> PythonExec
    AgentS3 -.->|via CodeAgent| LocalEnv
    LocalEnv --> BashExec
```
**Sources:** [gui_agents/s3/cli_app.py:1-386](), [gui_agents/s3/utils/local_env.py:73-78]()

### CLI Parameter Categories

The CLI (defined in `gui_agents/s3/cli_app.py`) accepts parameters across several categories to configure the reasoning engine and grounding capabilities.

| Category | Key Parameters | Purpose |
|----------|------------|---------|
| **Main Engine** | `--provider`, `--model`, `--model_url` | Configures the LLM for high-level reasoning and planning [gui_agents/s3/cli_app.py:230-260]() |
| **Grounding** | `--ground_provider`, `--ground_model`, `--grounding_width` | Configures the vision model for UI element localization [gui_agents/s3/cli_app.py:262-297]() |
| **Environment** | `--enable_local_env`, `--max_trajectory_length` | Controls local code execution and agent memory [gui_agents/s3/cli_app.py:304-317]() |

**Sources:** [gui_agents/s3/cli_app.py:230-317]()

### CLI Execution Loop

The main execution loop is implemented in `run_agent()` [gui_agents/s3/cli_app.py:155-226](). It follows a fixed sequence for a maximum of 15 steps [gui_agents/s3/cli_app.py:160]():

1. **Capture**: Uses `pyautogui.screenshot()` to get the current screen [gui_agents/s3/cli_app.py:165]().
2. **Process**: Resizes the image using `scale_screen_dimensions` to fit model constraints [gui_agents/s3/cli_app.py:148-152]().
3. **Predict**: Calls `agent.predict()` to generate the next action [gui_agents/s3/cli_app.py:184]().
4. **Execute**: Runs the returned Python code via `exec()` [gui_agents/s3/cli_app.py:215]().

**Sources:** [gui_agents/s3/cli_app.py:148-226]()

For more details on CLI arguments and debugging, see [Command-Line Interface](#5.1).

## SDK Usage

The Python SDK allows programmatic control of Agent-S for custom applications.

### SDK Component Association

The following diagram maps SDK classes to their functional roles in the code entity space.

```mermaid
graph LR
    subgraph "Code Entity Space"
        AgentS3["class AgentS3<br/>(gui_agents/s3/agents/agent_s.py)"]
        OSWorldACI["class OSWorldACI<br/>(gui_agents/s3/agents/grounding.py)"]
        LocalEnv["class LocalEnv<br/>(gui_agents/s3/utils/local_env.py)"]
        LMMEngine["class LMMEngine<br/>(gui_agents/core/lmm_engine.py)"]
    end
    
    subgraph "Natural Language Space"
        Reasoning["'The Brain'<br/>Reasoning & Planning"]
        Grounding["'The Eyes'<br/>Visual Localization"]
        Execution["'The Hands'<br/>Code/OS Interaction"]
    end
    
    Reasoning --- AgentS3
    Grounding --- OSWorldACI
    Execution --- LocalEnv
    AgentS3 --> LMMEngine
    OSWorldACI --> LMMEngine
```
**Sources:** [gui_agents/s3/agents/agent_s.py:26-31](), [gui_agents/s3/agents/grounding.py:15-20](), [gui_agents/s3/utils/local_env.py:73-78]()

### Basic SDK Pattern

Programmatic usage typically involves configuring engine parameters and instantiating the `AgentS3` class.

```python
# Configuration dictionaries
engine_params = {
    "engine_type": "openai",
    "model": "gpt-4o"
}

# Grounding agent handles coordinate translation
grounding_agent = OSWorldACI(
    platform="linux",
    engine_params_for_generation=engine_params,
    engine_params_for_grounding=grounding_params,
    width=1920,
    height=1080
)

# Main agent orchestration
agent = AgentS3(
    engine_params=engine_params,
    grounding_agent=grounding_agent,
    platform="linux"
)
```

For a complete guide on SDK implementation, see [Python SDK](#5.2).

## Local Coding Environment

When `--enable_local_env` is active, the agent gains the ability to execute arbitrary code via the `LocalEnv` and `LocalController` classes [gui_agents/s3/utils/local_env.py:6-78]().

- **`run_bash_script`**: Executes shell commands using `/bin/bash -lc` with a 30-second timeout [gui_agents/s3/utils/local_env.py:13-20]().
- **`run_python_script`**: Executes Python code using the current interpreter [gui_agents/s3/utils/local_env.py:48-54]().

**Security Warning**: This feature allows the execution of arbitrary code and should only be used in trusted environments [gui_agents/s3/utils/local_env.py:8-11]().

**Sources:** [gui_agents/s3/utils/local_env.py:1-78]()

## Signal Handling and Debugging

The CLI includes a robust signal handling mechanism to allow developers to pause and inspect the agent's workflow.

- **`signal_handler`**: Intercepts `SIGINT` (Ctrl+C). If the workflow is not already paused, it sets a global `paused` flag [gui_agents/s3/cli_app.py:48-60]().
- **Interactive Pause**: While paused, the user can press `Esc` to resume or `Ctrl+C` again to exit [gui_agents/s3/cli_app.py:67-73]().
- **Permission Dialogs**: On macOS (`Darwin`) and Linux, the CLI can show GUI dialogs (using `osascript` or `zenity`) to request permission before executing sensitive actions [gui_agents/s3/cli_app.py:132-144]().

**Sources:** [gui_agents/s3/cli_app.py:48-88](), [gui_agents/s3/cli_app.py:132-144]()

For detailed debugging workflows, see [Signal Handling and Debugging](#5.4).

## Child Pages

- [Command-Line Interface](#5.1) — Document the agent_s CLI command, all command-line arguments, and interactive debugging features.
- [Python SDK](#5.2) — Show how to programmatically instantiate and use AgentS3, OSWorldACI, and related classes in Python scripts.
- [Configuration Parameters](#5.3) — Document all configuration options for agents, models, grounding parameters, and optional features across CLI and SDK.
- [Signal Handling and Debugging](#5.4) — Explain the pause/resume mechanism, signal handlers, permission dialogs, and debugging workflows.

---

