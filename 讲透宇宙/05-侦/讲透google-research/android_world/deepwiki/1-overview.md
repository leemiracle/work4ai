<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/android_world · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/miniwob.png](assets/miniwob.png)
- [assets/setup_avd.mp4](assets/setup_avd.mp4)
- [docs/tasks_guide.md](docs/tasks_guide.md)

</details>



This document provides a comprehensive overview of AndroidWorld, an environment for building and benchmarking autonomous computer control agents that operate on Android devices. It covers the system's architecture, core components, and key capabilities for creating reproducible AI agent evaluations.

AndroidWorld enables researchers to develop and test AI agents that can autonomously interact with real Android applications through a structured task evaluation framework. For specific installation instructions, see [Installation and Setup](#1.1). For running individual tasks, see [Running Your First Task](#1.2). For containerized deployment, see [Docker Container Setup](#1.3).

## Purpose and Scope

AndroidWorld serves as a dynamic benchmarking environment that combines a live Android emulator with a comprehensive task evaluation system. The platform provides 116 hand-crafted tasks across 20 real-world applications, with dynamic parameter generation creating millions of unique task variations for robust agent testing.

The system architecture supports multiple agent types, from multimodal agents processing screenshots and UI elements to text-only agents working with structured representations. All interactions occur through a standardized interface that manages device state, action execution, and task validation.

Sources: [README.md:16-36]()

## System Architecture Overview

The following diagram illustrates AndroidWorld's core architecture, showing how code entities interact across different system layers:

**AndroidWorld Core Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        run_py["run.py"]
        minimal_task_runner["minimal_task_runner.py"]
        docker_entry["docker_entry.py"]
    end
    
    subgraph "Task Orchestration Layer"
        suite_utils["suite_utils"]
        TaskEval["task_eval.TaskEval"]
        task_registry["Task Registry<br/>116 Tasks"]
    end
    
    subgraph "Agent Layer"
        EnvironmentInteractingAgent["base_agent.EnvironmentInteractingAgent"]
        M3A["M3A Agent"]
        T3A["T3A Agent"]
        infer_py["infer.py<br/>LLM Integration"]
    end
    
    subgraph "Environment Interface"
        AsyncEnv["interface.AsyncEnv"]
        AndroidWorldController["AndroidWorldController"]
        env_launcher["env_launcher"]
    end
    
    subgraph "Action & Observation System"
        JSONAction["json_action.JSONAction"]
        actuation["actuation.py"]
        representation_utils["representation_utils"]
        tools["tools.AndroidToolController"]
    end
    
    subgraph "Device Interface"
        adb_utils["adb_utils"]
        file_utils["file_utils"]
        setup_device["setup_device"]
    end
    
    subgraph "Validation System"
        sqlite_validators["sqlite_validators"]
        file_validators["file_validators"]
        sms_validators["sms_validators"]
    end
    
    subgraph "Android Environment"
        android_device["Android Emulator<br/>Port 8554 gRPC"]
        apps["20 Applications<br/>SQLite + FileSystem"]
    end
    
    %% Entry point flows
    run_py --> suite_utils
    minimal_task_runner --> TaskEval
    docker_entry --> env_launcher
    
    %% Task orchestration flows
    suite_utils --> TaskEval
    suite_utils --> task_registry
    TaskEval --> sqlite_validators
    TaskEval --> file_validators
    TaskEval --> sms_validators
    
    %% Agent flows
    M3A --> EnvironmentInteractingAgent
    T3A --> EnvironmentInteractingAgent
    EnvironmentInteractingAgent --> infer_py
    EnvironmentInteractingAgent --> AsyncEnv
    
    %% Environment flows
    AsyncEnv --> AndroidWorldController
    AndroidWorldController --> env_launcher
    env_launcher --> setup_device
    
    %% Action execution flows
    EnvironmentInteractingAgent --> JSONAction
    JSONAction --> actuation
    actuation --> tools
    tools --> adb_utils
    
    %% Observation flows
    AsyncEnv --> representation_utils
    representation_utils --> AndroidWorldController
    
    %% Device interface flows
    adb_utils --> android_device
    file_utils --> adb_utils
    setup_device --> adb_utils
    
    %% Device to apps
    android_device --> apps
```

This architecture demonstrates the clear separation between agent intelligence, environment management, and device interaction layers. The `AsyncEnv` interface serves as the primary abstraction between agents and the Android environment, while `TaskEval` provides the framework for task definition and validation.

Sources: [README.md:16-36](), [run.py:147](), [android_world/agents/base_agent.py:39](), [android_world/env/json_action.py]()

## Core Component Systems

AndroidWorld consists of several interconnected systems that work together to provide a comprehensive agent evaluation platform:

| System | Primary Classes | Purpose |
|--------|----------------|---------|
| **Task System** | `TaskEval`, `suite_utils` | Task definition, parameter generation, validation |
| **Environment** | `AsyncEnv`, `AndroidWorldController` | Device state management, observation capture |
| **Agent Framework** | `EnvironmentInteractingAgent`, `M3A`, `T3A` | AI agent implementations and interfaces |
| **Action System** | `JSONAction`, `actuation`, `AndroidToolController` | Structured action execution on devices |
| **Validation** | `sqlite_validators`, `file_validators`, `sms_validators` | Task success verification |
| **Device Interface** | `adb_utils`, `file_utils`, `setup_device` | Low-level device interaction |

### Task Evaluation Framework

The task system centers around the `TaskEval` base class, which provides standardized methods for task initialization, execution monitoring, and success validation. Tasks inherit from specialized validators like `sqlite_validators.AddMultipleRows` for database operations or `file_validators.CreateFile` for file system interactions.

### Environment Management

The `AsyncEnv` interface abstracts device interactions, providing agents with consistent methods for capturing screenshots, retrieving UI elements, and executing actions. The `AndroidWorldController` manages the underlying device state and coordinates with the Android emulator through gRPC communication on port 8554.

### Agent Architecture

Agents implement the `EnvironmentInteractingAgent` interface, which defines the `step` method for action selection and execution. The system includes multimodal agents (`M3A`) that process screenshots and UI hierarchies, and text-only agents (`T3A`) that work with structured representations.

Sources: [android_world/agents/base_agent.py:39](), [android_world/task_evals/task_eval.py](), [README.md:94-99]()

## Task and Agent Interaction Flow

The following diagram shows how tasks and agents interact during execution, mapping to specific code entities:

**Task-Agent Execution Pipeline**

```mermaid
flowchart TD
    entry["run.py --agent_name=t3a_gpt4"]
    
    subgraph "Task Setup Phase"
        create_suite["suite_utils.create_suite()"]
        generate_params["TaskEval.generate_random_params()"]
        initialize_task["TaskEval.initialize_task(env)"]
    end
    
    subgraph "Agent Execution Loop"
        agent_step["EnvironmentInteractingAgent.step(env)"]
        get_observation["AsyncEnv.get_screenshot()<br/>AsyncEnv.get_ui_elements()"]
        llm_inference["infer.py.infer()<br/>GPT-4/Gemini"]
        create_action["JSONAction<br/>ActionType selection"]
        execute_action["actuation.execute_adb_action()"]
    end
    
    subgraph "Validation Phase"
        check_success["TaskEval.is_successful(env)"]
        validator_check["sqlite_validators.validate_rows_addition_integrity()<br/>file_validators.file_exists()"]
        tear_down["TaskEval.tear_down(env)"]
    end
    
    subgraph "Device Layer"
        adb_commands["adb_utils.execute_shell_command()"]
        device_state["Android Emulator<br/>Apps + Databases + Files"]
    end
    
    %% Main execution flow
    entry --> create_suite
    create_suite --> generate_params
    generate_params --> initialize_task
    initialize_task --> agent_step
    
    %% Agent decision loop
    agent_step --> get_observation
    get_observation --> llm_inference
    llm_inference --> create_action
    create_action --> execute_action
    execute_action --> adb_commands
    adb_commands --> device_state
    
    %% Loop continuation
    device_state --> get_observation
    agent_step --> check_success
    
    %% Validation and cleanup
    check_success --> validator_check
    validator_check --> tear_down
    
    %% Task completion condition
    check_success -->|"Task Complete"| tear_down
    check_success -->|"Continue"| agent_step
```

This pipeline shows the complete task execution cycle, from initial setup through iterative agent actions to final validation. Each step maps to specific classes and methods in the codebase, enabling developers to understand and extend the system.

Sources: [run.py:147](), [android_world/agents/base_agent.py:116](), [android_world/task_evals/task_eval.py](), [android_world/env/actuation.py]()

## Key Capabilities

### Dynamic Task Generation

AndroidWorld generates millions of unique task variations through parameterized task templates. The `generate_random_params` method in each `TaskEval` subclass creates random but realistic parameters like contact names, calendar events, or file contents.

### Multi-Modal Agent Support

The system supports both multimodal agents that process visual information (screenshots, UI elements) and text-only agents that work with structured representations. Both agent types use the same `AsyncEnv` interface for consistency.

### Robust Validation Framework

Task success validation occurs through specialized validator classes:
- `sqlite_validators` for database operations (SMS, calendar events, contacts)
- `file_validators` for file system operations (note creation, document editing)
- Custom validators for app-specific functionality

### Docker Integration

Experimental Docker support enables containerized execution through `docker_entry.py`, providing consistent environments across different host systems. The container runs a headless Android emulator accessible via FastAPI endpoints.

### Extensible Architecture

The modular design allows easy addition of new tasks, agents, and validation methods. New tasks inherit from `TaskEval` and implement app-specific validation logic, while new agents implement the `EnvironmentInteractingAgent` interface.

Sources: [README.md:25-35](), [README.md:105-140](), [docs/tasks_guide.md:66-156](), [android_world/agents/base_agent.py:186-191]()

---

