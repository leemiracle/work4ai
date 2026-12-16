<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/Open-AgentRL · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/README.md](OSWorld-main/README.md)
- [OSWorld-main/ROADMAP.md](OSWorld-main/ROADMAP.md)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to **OSWorld**, an open-source benchmarking system for evaluating multimodal agents in real computer environments. This page covers the system's purpose, high-level architecture, key components, and entry points for getting started. For detailed installation instructions, see [Installation and Setup](#2). For in-depth architectural details, see [System Architecture](#1.2).

## What is OSWorld?

OSWorld is a unified, real computer environment for multimodal agents capable of performing open-ended tasks in Ubuntu and Windows operating systems. The system provides a gym-like interface (`DesktopEnv`) that enables agents to interact with a real computer through mouse, keyboard, and control actions, while performing tasks that involve complex applications like web browsers, office suites, image editors, and code editors.

The framework addresses three fundamental requirements for agent benchmarking:

| Component | Capability |
|-----------|------------|
| **Environment** | Real Ubuntu/Windows VMs with standard applications (Chrome, LibreOffice, GIMP, VSCode, VLC) |
| **Interface** | Gym-compatible API with actions (mouse, keyboard) and observations (screenshots, accessibility trees) |
| **Evaluation** | Flexible metric system with application-specific getters for verifying task completion |

The system contains 369 benchmark tasks spanning web browsing, office productivity, image editing, code development, and system administration. OSWorld-Verified enables large-scale parallel evaluation on AWS infrastructure, reducing evaluation time to under 1 hour with sufficient parallelization.

**Sources**: [OSWorld-main/README.md:1-41]()

## System Architecture

OSWorld implements a layered architecture that provides abstraction over different VM providers while maintaining a consistent interface for agent interaction and evaluation.

### High-Level Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        USER["Researcher/Developer"]
        RUN_PY["run.py<br/>Single-threaded execution"]
        RUN_MULTIENV["run_multienv.py<br/>Parallel execution"]
        QUICKSTART["quickstart.py<br/>Minimal example"]
    end
    
    subgraph "Core Framework Layer"
        DESKTOP_ENV["desktop_env.desktop_env.DesktopEnv<br/>Gym interface: reset(), step(), evaluate()"]
        ACTION_SPACE["desktop_env.actions<br/>MOUSE_CLICK, KEYBOARD_TYPE, CONTROL"]
        EVAL_SYSTEM["desktop_env.evaluators<br/>Metrics & Getters"]
    end
    
    subgraph "Control Layer"
        PYTHON_CTRL["desktop_env.controllers.python.PythonController<br/>Command execution via HTTP"]
        SETUP_CTRL["desktop_env.controllers.setup.SetupController<br/>Environment configuration"]
        PROVIDER_MGR["desktop_env.providers<br/>VM lifecycle management"]
    end
    
    subgraph "Provider Layer"
        VMWARE["desktop_env.providers.vmware<br/>VMware Workstation Pro"]
        VIRTUALBOX["desktop_env.providers.virtualbox<br/>VirtualBox"]
        DOCKER["desktop_env.providers.docker<br/>Docker + KVM"]
        AWS["desktop_env.providers.aws<br/>AWS EC2"]
    end
    
    subgraph "VM Environment"
        VM["Virtual Machine<br/>Ubuntu 22.04 / Windows"]
        HTTP_SERVER["HTTP Server :5000<br/>Command execution endpoint"]
        CHROME_CDP["Chrome CDP :9222<br/>Browser automation"]
        VNC["VNC Server :5910<br/>Visual monitoring"]
    end
    
    USER -->|Executes| RUN_PY
    USER -->|Executes| RUN_MULTIENV
    USER -->|Executes| QUICKSTART
    
    RUN_PY -->|Initializes| DESKTOP_ENV
    RUN_MULTIENV -->|Creates pool of| DESKTOP_ENV
    QUICKSTART -->|Demonstrates| DESKTOP_ENV
    
    DESKTOP_ENV -->|Uses| ACTION_SPACE
    DESKTOP_ENV -->|Uses| EVAL_SYSTEM
    DESKTOP_ENV -->|Delegates to| PYTHON_CTRL
    DESKTOP_ENV -->|Delegates to| SETUP_CTRL
    DESKTOP_ENV -->|Manages via| PROVIDER_MGR
    
    PYTHON_CTRL -->|Sends commands to| HTTP_SERVER
    SETUP_CTRL -->|Configures| HTTP_SERVER
    
    PROVIDER_MGR -->|Creates/controls| VMWARE
    PROVIDER_MGR -->|Creates/controls| VIRTUALBOX
    PROVIDER_MGR -->|Creates/controls| DOCKER
    PROVIDER_MGR -->|Creates/controls| AWS
    
    VMWARE -->|Hosts| VM
    VIRTUALBOX -->|Hosts| VM
    DOCKER -->|Hosts| VM
    AWS -->|Hosts| VM
    
    VM -->|Runs| HTTP_SERVER
    VM -->|Runs| CHROME_CDP
    VM -->|Runs| VNC
    
    EVAL_SYSTEM -->|Queries state via| PYTHON_CTRL
```

### Component Responsibilities

| Component | Primary Responsibility | Key Files |
|-----------|----------------------|-----------|
| **DesktopEnv** | Gym-compatible interface for agent-environment interaction | [desktop_env/desktop_env.py]() |
| **PythonController** | Execute Python commands on VM via HTTP, capture results | [desktop_env/controllers/python.py]() |
| **SetupController** | Configure VM environment (download files, setup proxy, login) | [desktop_env/controllers/setup.py]() |
| **Action Space** | Define mouse, keyboard, and control actions | [desktop_env/actions.py]() |
| **Evaluators** | Metric functions and getters for assessing task completion | [desktop_env/evaluators/]() |
| **Provider Manager** | Abstract VM provider operations (start, stop, snapshot revert) | [desktop_env/providers/]() |
| **VM Providers** | Provider-specific implementations for VMware, VirtualBox, Docker, AWS | [desktop_env/providers/vmware/](), [desktop_env/providers/virtualbox/](), [desktop_env/providers/docker/](), [desktop_env/providers/aws/]() |

**Sources**: [OSWorld-main/README.md:42-104](), [OSWorld-main/desktop_env/desktop_env.py](), [OSWorld-main/desktop_env/controllers/python.py](), [OSWorld-main/desktop_env/controllers/setup.py]()

## Task Execution Pipeline

OSWorld implements a task execution loop that follows the standard gym interface pattern: `reset()`, `step()`, and `evaluate()`.

### Execution Sequence

```mermaid
sequenceDiagram
    participant AGENT["Agent Implementation"]
    participant DESKTOP_ENV["DesktopEnv"]
    participant PROVIDER["Provider Manager"]
    participant VM["Virtual Machine"]
    participant CTRL["PythonController"]
    participant EVAL["Evaluator"]
    
    AGENT->>DESKTOP_ENV: "reset(task_config)"
    DESKTOP_ENV->>PROVIDER: "revert_to_snapshot()"
    PROVIDER->>VM: "Restore snapshot state"
    VM-->>PROVIDER: "VM ready"
    
    DESKTOP_ENV->>CTRL: "setup_task_environment()"
    CTRL->>VM: "Download files, configure proxy, login"
    VM-->>CTRL: "Setup complete"
    CTRL->>VM: "Capture initial screenshot"
    VM-->>CTRL: "Screenshot + state"
    CTRL-->>DESKTOP_ENV: "Initial observation"
    DESKTOP_ENV-->>AGENT: "obs (screenshot, a11y_tree)"
    
    loop "Task execution (up to max_steps)"
        AGENT->>DESKTOP_ENV: "step(action)"
        note over DESKTOP_ENV: "action = {'action_type': 'CLICK',<br/>'x': 100, 'y': 200}"
        DESKTOP_ENV->>CTRL: "execute_action(action)"
        CTRL->>VM: "Send via HTTP :5000"
        VM-->>CTRL: "Execution result"
        CTRL->>VM: "Capture screenshot"
        VM-->>CTRL: "Screenshot + state"
        CTRL-->>DESKTOP_ENV: "Observation"
        DESKTOP_ENV-->>AGENT: "obs, reward, done, info"
    end
    
    AGENT->>DESKTOP_ENV: "evaluate()"
    DESKTOP_ENV->>EVAL: "run_evaluation_metrics()"
    EVAL->>CTRL: "get_result_state()"
    CTRL->>VM: "Query files/browser/system"
    VM-->>CTRL: "Result data"
    CTRL-->>EVAL: "Result state"
    EVAL->>EVAL: "Compare with expected state"
    EVAL-->>DESKTOP_ENV: "Score: 0.0 - 1.0"
    DESKTOP_ENV-->>AGENT: "Evaluation result"
```

### Task Configuration Structure

Tasks are defined in JSON format with the following components:

| Field | Purpose | Example |
|-------|---------|---------|
| `id` | Unique task identifier | `"os_001"` |
| `instruction` | Natural language task description | `"Open Chrome and navigate to example.com"` |
| `evaluator` | Evaluation configuration | `{"func": "check_include_exclude", ...}` |
| `setup` | Pre-execution setup configuration | File downloads, proxy settings, login credentials |
| `result_config` | Expected outcome specification | Expected files, browser state, application state |

**Sources**: [OSWorld-main/desktop_env/desktop_env.py](), [OSWorld-main/evaluation_examples/]()

## Action Space

OSWorld provides three categories of actions that agents can perform in the desktop environment.

### Available Actions

```mermaid
graph TB
    subgraph "Mouse Actions"
        MOUSE_CLICK["MOUSE_CLICK<br/>desktop_env.actions.python_actions.MouseClick"]
        MOUSE_MOVE["MOUSE_MOVE<br/>desktop_env.actions.python_actions.MouseMove"]
        MOUSE_DRAG["MOUSE_DRAG<br/>desktop_env.actions.python_actions.MouseDrag"]
        MOUSE_SCROLL["MOUSE_SCROLL<br/>desktop_env.actions.python_actions.MouseScroll"]
    end
    
    subgraph "Keyboard Actions"
        KEYBOARD_TYPE["KEYBOARD_TYPE<br/>desktop_env.actions.python_actions.KeyboardType"]
        KEYBOARD_PRESS["KEYBOARD_PRESS<br/>desktop_env.actions.python_actions.KeyPress"]
        KEYBOARD_HOTKEY["KEYBOARD_HOTKEY<br/>desktop_env.actions.python_actions.KeyCombo"]
    end
    
    subgraph "Control Actions"
        WAIT["WAIT<br/>desktop_env.actions.python_actions.Wait"]
        CURSOR_POSITION["CURSOR_POSITION<br/>desktop_env.actions.python_actions.CursorPosition"]
        SCREEN_CAPTURE["SCREEN_CAPTURE<br/>desktop_env.actions.python_actions.ScreenCapture"]
    end
    
    subgraph "High-Level Actions"
        OPEN_APP["open_application<br/>Launch application by name"]
        CLOSE_APP["close_application<br/>Terminate application"]
    end
```

### Action Format

Actions are passed as dictionaries to `DesktopEnv.step()`:

| Action Type | Required Parameters | Example |
|-------------|-------------------|---------|
| `MOUSE_CLICK` | `x`, `y`, `button` (left/right/middle) | `{"action_type": "MOUSE_CLICK", "x": 100, "y": 200, "button": "left"}` |
| `KEYBOARD_TYPE` | `text` | `{"action_type": "KEYBOARD_TYPE", "text": "hello world"}` |
| `KEYBOARD_PRESS` | `keys` (list) | `{"action_type": "KEYBOARD_PRESS", "keys": ["ctrl", "c"]}` |
| `WAIT` | `duration` (seconds) | `{"action_type": "WAIT", "duration": 2}` |

**Sources**: [OSWorld-main/desktop_env/actions.py]()

## Evaluation System

OSWorld implements a flexible evaluation framework that assesses task completion by comparing the VM's actual state against expected outcomes.

### Evaluation Architecture

```mermaid
graph TB
    subgraph "Task Configuration"
        TASK_CONFIG["Task Config JSON<br/>evaluation_examples/"]
        EVALUATOR_CONFIG["evaluator field<br/>Metric function name"]
        RESULT_CONFIG["result_config field<br/>Expected state specification"]
    end
    
    subgraph "Evaluation Components"
        METRIC_FUNCS["Metric Functions<br/>desktop_env.evaluators.metrics"]
        GETTER_FUNCS["Getter Functions<br/>desktop_env.evaluators.getters"]
    end
    
    subgraph "Getter Categories"
        CHROME_GETTERS["Chrome Getters<br/>desktop_env.evaluators.getters.chrome<br/>bookmarks, history, tabs, cookies"]
        FILE_GETTERS["File Getters<br/>desktop_env.evaluators.getters.file<br/>vm_file, cloud_file, cache_file"]
        APP_GETTERS["App Getters<br/>desktop_env.evaluators.getters.vlc<br/>desktop_env.evaluators.getters.gimp<br/>desktop_env.evaluators.getters.vscode"]
        SYSTEM_GETTERS["System Getters<br/>desktop_env.evaluators.getters.system<br/>screen_size, terminal, commands"]
    end
    
    subgraph "State Retrieval"
        PYTHON_CTRL["PythonController<br/>HTTP :5000 endpoint"]
        CHROME_CDP["Chrome CDP<br/>:9222 endpoint"]
        VM_FILESYSTEM["VM Filesystem<br/>File read/write"]
    end
    
    TASK_CONFIG --> EVALUATOR_CONFIG
    TASK_CONFIG --> RESULT_CONFIG
    
    EVALUATOR_CONFIG --> METRIC_FUNCS
    RESULT_CONFIG --> GETTER_FUNCS
    
    GETTER_FUNCS --> CHROME_GETTERS
    GETTER_FUNCS --> FILE_GETTERS
    GETTER_FUNCS --> APP_GETTERS
    GETTER_FUNCS --> SYSTEM_GETTERS
    
    CHROME_GETTERS --> CHROME_CDP
    CHROME_GETTERS --> VM_FILESYSTEM
    FILE_GETTERS --> PYTHON_CTRL
    APP_GETTERS --> PYTHON_CTRL
    SYSTEM_GETTERS --> PYTHON_CTRL
    
    CHROME_CDP --> VM_FILESYSTEM
    PYTHON_CTRL --> VM_FILESYSTEM
    
    GETTER_FUNCS -->|"Actual state"| METRIC_FUNCS
    RESULT_CONFIG -->|"Expected state"| METRIC_FUNCS
    METRIC_FUNCS -->|"Score: 0.0-1.0"| RESULT["Evaluation Result"]
```

### Evaluation Metrics

Common metric functions in [desktop_env/evaluators/metrics/]():

| Metric Function | Purpose | Return Value |
|----------------|---------|--------------|
| `check_include_exclude` | Verify presence/absence of elements | Binary (0.0 or 1.0) |
| `compare_table` | Compare tabular data structures | Normalized similarity |
| `string_match` | Exact or fuzzy string matching | Binary or similarity score |
| `file_existence` | Check if files exist at expected paths | Binary |

### Getter Functions

Getters retrieve state from different sources:

| Getter Category | Example Functions | Data Source |
|----------------|------------------|-------------|
| **Chrome** | `get_bookmarks()`, `get_history()`, `get_tabs()` | Chrome CDP + local config files |
| **File** | `get_vm_file()`, `get_cloud_file()` | VM filesystem via HTTP |
| **Application** | `get_vlc_playlist()`, `get_gimp_layers()` | App-specific config/database files |
| **System** | `get_terminal_output()`, `get_running_processes()` | System commands via PythonController |

**Sources**: [OSWorld-main/desktop_env/evaluators/](), [OSWorld-main/desktop_env/evaluators/getters/](), [OSWorld-main/desktop_env/evaluators/metrics/]()

## VM Provider Architecture

OSWorld supports multiple VM providers, enabling deployment across diverse infrastructure types.

### Provider Selection

```mermaid
graph TB
    INFRA_DECISION{"Infrastructure Type"}
    
    INFRA_DECISION -->|"Desktop/Laptop<br/>Bare Metal"| BARE_METAL["Bare Metal Providers"]
    INFRA_DECISION -->|"Server<br/>Virtualized Platform"| VIRTUALIZED["Virtualized Providers"]
    INFRA_DECISION -->|"Cloud<br/>Large Scale"| CLOUD["Cloud Providers"]
    
    subgraph "Bare Metal"
        VMWARE["VMware Workstation Pro<br/>desktop_env.providers.vmware<br/>vmrun CLI"]
        VIRTUALBOX["VirtualBox<br/>desktop_env.providers.virtualbox<br/>VBoxManage CLI"]
    end
    
    subgraph "Virtualized"
        DOCKER_KVM["Docker + KVM<br/>desktop_env.providers.docker<br/>Nested virtualization"]
        DOCKER_NO_KVM["Docker (no KVM)<br/>desktop_env.providers.docker<br/>Software emulation"]
    end
    
    subgraph "Cloud"
        AWS_PROVIDER["AWS Host-Client<br/>desktop_env.providers.aws<br/>EC2 + AMI"]
    end
    
    BARE_METAL --> VMWARE
    BARE_METAL --> VIRTUALBOX
    VIRTUALIZED --> DOCKER_KVM
    VIRTUALIZED --> DOCKER_NO_KVM
    CLOUD --> AWS_PROVIDER
    
    subgraph "Common Interface"
        PROVIDER_API["Provider API<br/>start(), stop(), revert_snapshot()"]
    end
    
    VMWARE -->|Implements| PROVIDER_API
    VIRTUALBOX -->|Implements| PROVIDER_API
    DOCKER_KVM -->|Implements| PROVIDER_API
    DOCKER_NO_KVM -->|Implements| PROVIDER_API
    AWS_PROVIDER -->|Implements| PROVIDER_API
```

### Provider Comparison

| Provider | Use Case | Prerequisites | Parallelism | VM Setup |
|----------|----------|--------------|-------------|----------|
| **VMware** | Desktop/laptop with license | VMware Workstation Pro, `vmrun` CLI | Multi-process | Manual download/configuration |
| **VirtualBox** | Desktop/laptop (free) | VirtualBox, `VBoxManage` CLI | Limited | Manual download/configuration |
| **Docker** | Virtualized servers | Docker, optional KVM | Multi-container | Automated via Docker image |
| **AWS** | Cloud-scale evaluation | AWS account, security group, AMI | Auto-scaling EC2 | Pre-configured AMI |

**Sources**: [OSWorld-main/README.md:42-104](), [OSWorld-main/desktop_env/providers/]()

## AWS Public Evaluation Infrastructure

OSWorld-Verified provides AWS infrastructure for large-scale parallel evaluation that can complete 369 tasks in under 1 hour.

### AWS Architecture

```mermaid
graph TB
    subgraph "AWS Cloud Infrastructure"
        subgraph "VPC (AWS_SUBNET_ID)"
            HOST["Host Instance<br/>t3.large / c4.8xlarge<br/>Task distribution<br/>Result aggregation"]
            
            subgraph "Client Pool"
                CLIENT1["Client Instance 1<br/>Pre-configured AMI<br/>osworld.service<br/>Automated execution"]
                CLIENT2["Client Instance 2<br/>Pre-configured AMI<br/>osworld.service<br/>Automated execution"]
                CLIENTN["Client Instance N<br/>Pre-configured AMI<br/>osworld.service<br/>Automated execution"]
            end
            
            SG["Security Group<br/>Ports: 22, 80, 5000,<br/>5910, 8006, 8080,<br/>8081, 9222"]
        end
    end
    
    subgraph "External Access"
        DEV["Developer"]
        WEB_MONITOR["Web Monitoring<br/>:8080"]
        VNC_ACCESS["VNC Viewer<br/>:5910"]
    end
    
    subgraph "External Services"
        AWS_API["AWS EC2 API<br/>Launch/terminate instances"]
        PROXY_SERVICE["DataImpulse Proxy<br/>US residential IPs"]
        GDRIVE_API["Google Drive API<br/>OAuth 2.0"]
    end
    
    DEV -->|SSH| HOST
    DEV -->|Browse| WEB_MONITOR
    DEV -->|Connect| VNC_ACCESS
    
    HOST -->|Distributes tasks| CLIENT1
    HOST -->|Distributes tasks| CLIENT2
    HOST -->|Distributes tasks| CLIENTN
    
    HOST -->|Manages via AWS_ACCESS_KEY| AWS_API
    AWS_API -->|Creates from AMI| CLIENT1
    AWS_API -->|Creates from AMI| CLIENT2
    AWS_API -->|Creates from AMI| CLIENTN
    
    SG -->|Protects| CLIENT1
    SG -->|Protects| CLIENT2
    SG -->|Protects| CLIENTN
    
    CLIENT1 -->|Proxy-enabled tasks| PROXY_SERVICE
    CLIENT2 -->|Proxy-enabled tasks| PROXY_SERVICE
    CLIENTN -->|Proxy-enabled tasks| PROXY_SERVICE
    
    CLIENT1 -->|Google Drive tasks| GDRIVE_API
    CLIENT2 -->|Google Drive tasks| GDRIVE_API
    CLIENTN -->|Google Drive tasks| GDRIVE_API
    
    WEB_MONITOR -->|Monitors| HOST
    VNC_ACCESS -->|Views execution| CLIENT1
    VNC_ACCESS -->|Views execution| CLIENT2
    VNC_ACCESS -->|Views execution| CLIENTN
    
    CLIENT1 -->|Uploads results| HOST
    CLIENT2 -->|Uploads results| HOST
    CLIENTN -->|Uploads results| HOST
```

The Host-Client architecture enables:
- **Parallel Execution**: Multiple client instances run tasks simultaneously
- **Auto-Scaling**: Host programmatically launches/terminates clients via AWS API
- **Monitoring**: Web interface on host tracks progress across all clients
- **Result Aggregation**: Host collects and consolidates results from all clients

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md](), [OSWorld-main/desktop_env/providers/aws/AWS_GUIDELINE.md]()

## Benchmark Tasks

OSWorld contains 369 benchmark tasks spanning multiple domains and applications.

### Task Distribution

| Domain | Applications | Example Tasks | Count |
|--------|-------------|---------------|-------|
| **Web Browsing** | Chrome | Navigate websites, manage bookmarks, fill forms, download files | ~100 |
| **Office Productivity** | LibreOffice Writer, Calc, Impress | Create documents, spreadsheets, presentations, formatting | ~80 |
| **Image Editing** | GIMP | Manipulate images, apply filters, adjust layers | ~40 |
| **Code Development** | VSCode, terminal | Write code, run programs, debug, version control | ~50 |
| **Media** | VLC | Play media, manage playlists, configure settings | ~30 |
| **System Administration** | File manager, system settings | File operations, configuration changes, software installation | ~69 |

### Task Properties

Each task in [evaluation_examples/]() contains:

| Component | Description |
|-----------|-------------|
| **Instruction** | Natural language task description for the agent |
| **Setup** | Pre-execution configuration (file downloads, logins, proxy) |
| **Evaluator** | Metric function and expected state specification |
| **Result Config** | Detailed specification of expected outcome |
| **Difficulty** | Estimated complexity level |

**Sources**: [OSWorld-main/README.md:35-37](), [OSWorld-main/evaluation_examples/]()

## Getting Started

To begin using OSWorld:

1. **Installation**: Choose a VM provider (VMware/VirtualBox for desktop, Docker for servers, AWS for cloud)
2. **Environment Setup**: Install dependencies and configure the provider
3. **Quick Start**: Run `quickstart.py` to verify the environment
4. **Agent Development**: Implement the agent interface or use baseline agents
5. **Task Execution**: Run experiments with `run.py` or `run_multienv.py`
6. **Evaluation**: Assess agent performance on benchmark tasks

For detailed instructions, see:
- [Quick Start](#1.1): Minimal example to verify setup
- [Installation and Setup](#2): Comprehensive installation guide for all providers
- [VM Provider Configuration](#2.2): Provider-specific setup instructions
- [Agent Development](#8): Implement custom agents for OSWorld tasks

**Sources**: [OSWorld-main/README.md:106-173]()

## Development and Contribution

Open-AgentRL is built on the `verl` framework and welcomes contributions. The project follows standard open-source development practices with CI/CD pipelines for quality assurance.

**Development Workflow**:
- Install verl in editable mode: `pip install -e .[test,vllm]` or `pip install -e .[test,sglang]`
- Use pre-commit hooks for code linting (ruff)
- Run CI test suites: GPU/CPU unit tests, vLLM/SGLang integration tests
- Update documentation for user-facing changes

For contribution guidelines, see [Development and Contributing](#5).

**Sources**: [CONTRIBUTING.md:1-90]()

## License

Open-AgentRL is released under the Apache License 2.0. See [License and Copyright](#6.3) for full details.

**Sources**: [CONTRIBUTING.md:82-84]()

---

