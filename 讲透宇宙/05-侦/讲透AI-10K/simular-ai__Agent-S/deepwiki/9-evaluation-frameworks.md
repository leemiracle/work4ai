<!-- source: DeepWiki mcp.deepwiki.com · repo simular-ai/Agent-S · page 9 Evaluation Frameworks · fetched 2026-11-19 -->

# Evaluation Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/cli_app.py](gui_agents/s2/cli_app.py)
- [osworld_setup/s2/run.py](osworld_setup/s2/run.py)
- [osworld_setup/s3/run.py](osworld_setup/s3/run.py)

</details>



## Purpose and Scope

This document describes the evaluation infrastructure used to test Agent-S systems against benchmark environments like OSWorld and WindowsAgentArena. It covers the evaluation scripts, execution flow, parallel evaluation capabilities, result logging, and configuration parameters. For specific benchmark setup instructions, see [OSWorld Benchmark Integration](#9.1) and [WindowsAgentArena Setup](#9.2). For information about Azure deployment for parallel evaluation, see [Parallel Evaluation and Azure Deployment](#9.3).

## Evaluation Architecture Overview

The evaluation framework consists of three main components:

1. **Evaluation orchestration scripts** - Manage test execution, process distribution, and result collection.
2. **Single example execution functions** - Handle the core evaluation loop for individual tasks.
3. **Environment integration** - Interface with benchmark platforms (OSWorld, WindowsAgentArena).

The framework supports both single-environment and parallel multi-environment evaluation modes, with automatic task distribution and result aggregation.

**Evaluation Script Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        run["run.py<br/>Parallel Evaluation"]
        run_local["run_local.py<br/>Single Environment"]
        cli_app_s3["cli_app.py<br/>S3 Interactive CLI"]
        cli_app_s2["cli_app.py<br/>S2 Interactive CLI"]
    end
    
    subgraph "Execution Logic"
        lib_run_single["lib_run_single.py<br/>run_single_example"]
        run_agent_s3["run_agent<br/>S3 CLI loop"]
        run_agent_s2["run_agent<br/>S2 CLI loop"]
    end
    
    subgraph "Agent System"
        agent_s3["AgentS3<br/>predict"]
        agent_s2["AgentS2<br/>predict"]
        grounding_os["OSWorldACI<br/>Grounding"]
    end
    
    subgraph "Environment"
        desktop_env["DesktopEnv<br/>step, reset, evaluate"]
        controller["Controller<br/>start_recording, end_recording"]
        pyautogui["PyAutoGUI<br/>Direct execution"]
    end
    
    subgraph "Outputs"
        traj["traj.jsonl<br/>Action Trajectory"]
        result["result.txt<br/>Success Score"]
        screenshots["step_N.png<br/>Screenshots"]
        recording["recording.mp4<br/>Video"]
        logs["logs/<br/>Debug Logs"]
    end
    
    run --> lib_run_single
    run_local --> lib_run_single
    cli_app_s3 --> run_agent_s3
    cli_app_s2 --> run_agent_s2
    
    lib_run_single --> agent_s3
    lib_run_single --> agent_s2
    run_agent_s3 --> agent_s3
    run_agent_s2 --> agent_s2
    
    agent_s3 --> grounding_os
    agent_s2 --> grounding_os
    
    lib_run_single --> desktop_env
    run_agent_s3 --> pyautogui
    run_agent_s2 --> pyautogui
    
    desktop_env --> controller
    
    lib_run_single --> traj
    lib_run_single --> result
    lib_run_single --> screenshots
    
    run_agent_s3 --> logs
    run_agent_s2 --> logs
    
    controller --> recording
```

Sources: [osworld_setup/s2/run.py:1-218](), [osworld_setup/s3/run.py:1-133](), [gui_agents/s2/cli_app.py:1-216]()

## Interactive CLI Applications

In addition to benchmark evaluation scripts, the framework provides interactive CLI applications for testing agents locally on real desktop environments.

### CLI App Architecture

**CLI Application Flow**

```mermaid
graph TB
    subgraph "User Interface"
        main["main"]
        input["User Input Query"]
        permission["show_permission_dialog"]
        signal_h["signal_handler"]
    end
    
    subgraph "Agent Execution"
        run_agent_func["run_agent"]
        agent_predict["agent.predict"]
        exec_code["exec code"]
    end
    
    subgraph "Screen Capture"
        pyautogui_screenshot["pyautogui.screenshot"]
        scale["scale_screen_dimensions"]
    end
    
    subgraph "State Management"
        paused["Global paused flag"]
        get_char["get_char"]
    end
    
    subgraph "Logging"
        logger_setup["Logger Setup"]
        log_files["logs/normal, debug, sdebug"]
    end
    
    main --> input
    input --> run_agent_func
    
    run_agent_func --> paused
    paused -->|Check| pyautogui_screenshot
    pyautogui_screenshot --> scale
    scale --> agent_predict
    agent_predict --> permission
    permission --> exec_code
    exec_code --> run_agent_func
    
    signal_h --> paused
    paused --> get_char
    
    logger_setup --> log_files
    run_agent_func --> log_files
```

Sources: [gui_agents/s2/cli_app.py:20-216]()

### Pause/Resume Mechanism

The CLI apps implement a pause/resume mechanism via signal handlers to allow interactive debugging:

| Component | File Location | Description |
|-----------|---------------|-------------|
| `signal_handler()` | [gui_agents/s2/cli_app.py:48-83]() | Handles Ctrl+C for pause/resume |
| `paused` flag | [gui_agents/s2/cli_app.py:20]() | Global state for pause status |
| `get_char()` | [gui_agents/s2/cli_app.py:23-45]() | Platform-specific single char input |
| Check loops | [gui_agents/s2/cli_app.py:161, 178, 212]() | Pauses before action/observation |

The signal handler allows users to:
- Press Ctrl+C once to pause execution.
- Press Ctrl+C again to quit.
- Press Esc to resume execution.

Sources: [gui_agents/s2/cli_app.py:48-83, 161-213]()

### CLI Execution Loop

The `run_agent()` function implements the core execution loop using `pyautogui` for local interaction:

```python
def run_agent(agent, instruction: str, scaled_width: int, scaled_height: int):
    global paused
    obs = {}
    for step in range(15):
        while paused: time.sleep(0.1) # Check pause state
        
        screenshot = pyautogui.screenshot()
        screenshot = screenshot.resize((scaled_width, scaled_height), Image.LANCZOS)
        # ... process screenshot bytes ...
        
        info, code = agent.predict(instruction=instruction, observation=obs)
        
        if "done" in code[0].lower(): break
        
        while paused: time.sleep(0.1)
        exec(code[0]) # Execute action directly on host
```

Sources: [gui_agents/s2/cli_app.py:154-216]()

## Parallel Evaluation with Multiprocessing

The `osworld_setup/s3/run.py` script implements parallel evaluation across multiple environments using Python's `multiprocessing` module.

### Parallel Execution Flow

The system distributes tasks across multiple worker processes:

1. **Task Distribution**: `distribute_tasks()` converts test metadata into a list of `(domain, example_id)` tuples [osworld_setup/s3/run.py:56-61]().
2. **Queue Population**: Tasks are added to a `multiprocessing.Queue()` [osworld_setup/s3/run.py:139]().
3. **Worker Creation**: Worker processes are spawned, each running `run_env_tasks()` [osworld_setup/s3/run.py:80]().
4. **Environment Isolation**: Each worker instantiates its own `DesktopEnv`, `OSWorldACI`, and `AgentS3` [osworld_setup/s3/run.py:107-133]().
5. **Result Aggregation**: Workers append results to a shared `Manager().list()` for final reporting [osworld_setup/s3/run.py:172]().

Sources: [osworld_setup/s3/run.py:56-172]()

## Child Pages

For detailed information on specific evaluation components, refer to the following pages:

*   **[OSWorld Benchmark Integration](#9.1)**: Details on `DesktopEnv` setup and cross-platform task evaluation.
*   **[WindowsAgentArena Setup](#9.2)**: Comprehensive guide for VM configuration and Windows golden images.
*   **[Parallel Evaluation and Azure Deployment](#9.3)**: Infrastructure for scalable benchmarking using Azure and multi-process execution.
*   **[Evaluation Scripts and Result Processing](#9.4)**: Deep dive into `lib_run_single.py`, `traj.jsonl` logging, and result aggregation.

## Configuration Parameters

The evaluation scripts accept various configuration arguments for models and environments:

| Parameter | Type | Purpose | File Location |
|-----------|------|---------|---------------|
| `--model` | str | Main generation model (e.g., gpt-4o) | [osworld_setup/s2/run.py:96]() |
| `--grounding_model` | str | Model used for visual grounding | [osworld_setup/s2/run.py:128]() |
| `--path_to_vm` | str | Path to the VM image or identifier | [osworld_setup/s2/run.py:70]() |
| `--max_steps` | int | Maximum steps per task (default 15) | [osworld_setup/s2/run.py:86]() |
| `--action_space` | str | Type of action space (e.g., pyautogui) | [osworld_setup/s2/run.py:75]() |

Sources: [osworld_setup/s2/run.py:64-157]()

---

