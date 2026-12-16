# Page: Overview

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

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/.envrc](OSWorld-main/.envrc)
- [OSWorld-main/.mise.toml](OSWorld-main/.mise.toml)
- [OSWorld-main/README.md](OSWorld-main/README.md)

</details>



This page provides step-by-step instructions for installing OSWorld, setting up a VM provider, and running your first desktop environment task. By the end of this guide, you will have a working OSWorld installation and will have successfully executed the quickstart example demonstrating basic environment interaction.

**Scope**: This page covers initial setup and a minimal working example. For detailed VM provider configuration, see [VM Provider Configuration](#2.2). For running benchmark evaluations, see [Task Execution](#4). For AWS large-scale evaluation, see [AWS Public Evaluation](#7).

## Prerequisites

Before beginning installation, ensure your system meets the following requirements:

| Requirement | Specification | Notes |
|-------------|--------------|-------|
| **Operating System** | Linux, macOS, or Windows | Ubuntu 20.04/22.04 recommended for Linux |
| **Python** | >= 3.10 | Python 3.12 recommended |
| **VM Provider** | VMware Workstation Pro, VirtualBox, Docker, or AWS | VMware recommended for desktop/laptop |
| **Storage** | 50GB+ free space | For VM images and task recordings |
| **Memory** | 16GB+ RAM | 32GB+ recommended for parallel execution |
| **Network** | Stable internet connection | Required for VM setup and some tasks |

**Sources**: [OSWorld-main/README.md:47-48](), [OSWorld-main/.mise.toml:1-6]()

## Installation Flow

The following diagram shows the OSWorld installation and setup process:

```mermaid
graph TB
    START[["Start Installation"]]
    
    CLONE["git clone<br/>OSWorld repository"]
    CD["cd OSWorld"]
    
    PYTHON_CHECK{"Python >= 3.10<br/>available?"}
    INSTALL_PYTHON["Install Python 3.12<br/>(recommended: mise/direnv)"]
    
    PIP_INSTALL["pip install -r<br/>requirements.txt"]
    
    subgraph "requirements.txt Dependencies"
        GYMNASIUM["gymnasium<br/>RL environment interface"]
        OPENCV["opencv-python<br/>Screenshot processing"]
        REQUESTS["requests<br/>HTTP communication"]
        LXML["lxml<br/>Accessibility tree parsing"]
        SELENIUM["selenium<br/>Browser automation"]
    end
    
    PROVIDER_CHOICE{"Choose VM<br/>Provider"}
    
    VMWARE["VMware Workstation Pro<br/>Install & configure vmrun"]
    VBOX["VirtualBox<br/>Install VBoxManage"]
    DOCKER["Docker<br/>Install Docker Engine"]
    AWS["AWS<br/>Configure credentials"]
    
    VERIFY_PROVIDER["Verify provider:<br/>vmrun -T ws list<br/>or docker ps"]
    
    RUN_QUICKSTART["python quickstart.py"]
    
    subgraph "quickstart.py Components"
        DESKTOPENV_INIT["DesktopEnv(...)"]
        ENV_RESET["env.reset()"]
        ENV_STEP["env.step(action)"]
        ENV_CLOSE["env.close()"]
    end
    
    SUCCESS{"Right-click<br/>executed?"}
    END[["Setup Complete"]]
    TROUBLESHOOT["Check logs and<br/>VM provider status"]
    
    START --> CLONE
    CLONE --> CD
    CD --> PYTHON_CHECK
    PYTHON_CHECK -->|No| INSTALL_PYTHON
    PYTHON_CHECK -->|Yes| PIP_INSTALL
    INSTALL_PYTHON --> PIP_INSTALL
    
    PIP_INSTALL --> GYMNASIUM
    PIP_INSTALL --> OPENCV
    PIP_INSTALL --> REQUESTS
    PIP_INSTALL --> LXML
    PIP_INSTALL --> SELENIUM
    
    GYMNASIUM --> PROVIDER_CHOICE
    OPENCV --> PROVIDER_CHOICE
    REQUESTS --> PROVIDER_CHOICE
    LXML --> PROVIDER_CHOICE
    SELENIUM --> PROVIDER_CHOICE
    
    PROVIDER_CHOICE -->|Desktop/Laptop| VMWARE
    PROVIDER_CHOICE -->|Desktop/Laptop| VBOX
    PROVIDER_CHOICE -->|Server| DOCKER
    PROVIDER_CHOICE -->|Cloud| AWS
    
    VMWARE --> VERIFY_PROVIDER
    VBOX --> VERIFY_PROVIDER
    DOCKER --> VERIFY_PROVIDER
    AWS --> VERIFY_PROVIDER
    
    VERIFY_PROVIDER --> RUN_QUICKSTART
    
    RUN_QUICKSTART --> DESKTOPENV_INIT
    DESKTOPENV_INIT --> ENV_RESET
    ENV_RESET --> ENV_STEP
    ENV_STEP --> ENV_CLOSE
    
    ENV_CLOSE --> SUCCESS
    SUCCESS -->|Yes| END
    SUCCESS -->|No| TROUBLESHOOT
    TROUBLESHOOT --> VERIFY_PROVIDER
```

**Sources**: [OSWorld-main/README.md:42-75](), [OSWorld-main/quickstart.py]()

## Step-by-Step Installation

### 1. Clone the Repository

```bash
git clone https://github.com/xlang-ai/OSWorld
cd OSWorld
```

This clones the OSWorld repository and navigates into the project root directory.

**Sources**: [OSWorld-main/README.md:49-53]()

### 2. Set Up Python Environment (Optional)

**Option A: Using mise + direnv (recommended for consistent environments)**

OSWorld provides configuration files for automated environment management:

```bash
# Install mise (if not already installed)
curl -sf https://mise.run | sh

# Activate mise for this directory
mise trust
mise install
```

This automatically creates a Python 3.12 virtual environment in `.venv` as specified in [OSWorld-main/.mise.toml:1-6]().

**Option B: Using Conda**

```bash
conda create -n osworld python=3.10
conda activate osworld
```

**Option C: Using system Python**

Ensure you have Python >= 3.10 installed:

```bash
python3 --version  # Should show >= 3.10
```

**Sources**: [OSWorld-main/.mise.toml:1-6](), [OSWorld-main/.envrc:1-6](), [OSWorld-main/README.md:47-48]()

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs the core OSWorld dependencies:
- `gymnasium`: Provides the gym-compatible environment interface
- `opencv-python`: Used for screenshot processing and image manipulation
- `requests`: HTTP client for communicating with VM services
- `lxml`: Parses accessibility trees from the desktop environment
- `selenium`: Automates browser interactions via Chrome DevTools Protocol
- `Pillow`: Image processing for observations
- `python-xlib`: X11 interaction for Linux desktop automation

**Alternative: Install as a package without benchmark tasks**

```bash
pip install desktop-env
```

This installs only the `desktop_env` package without evaluation examples, useful if you want to use OSWorld as a library in your own projects.

**Sources**: [OSWorld-main/README.md:60-66]()

### 4. Configure VM Provider

OSWorld requires a VM provider to host the desktop environment. Choose the option that best fits your infrastructure:

#### Option A: VMware Workstation Pro (Desktop/Laptop - Recommended)

1. **Install VMware Workstation Pro** (or VMware Fusion for Apple Silicon Macs)
   - Download from [VMware website](https://www.vmware.com/products/workstation-pro/workstation-pro-evaluation.html)
   - For detailed installation instructions, see [desktop_env/providers/vmware/INSTALL_VMWARE.md]()

2. **Configure the `vmrun` command**
   
   Add VMware to your PATH to enable command-line control:
   
   ```bash
   # For Linux
   export PATH="/usr/bin:$PATH"
   
   # For macOS
   export PATH="/Applications/VMware Fusion.app/Contents/Library:$PATH"
   
   # For Windows
   # Add C:\Program Files\VMware\VMware Workstation to system PATH
   ```

3. **Verify installation**
   
   ```bash
   vmrun -T ws list
   ```
   
   Expected output (empty list if no VMs are running):
   ```
   Total running VMs: 0
   ```

**Sources**: [OSWorld-main/README.md:68-72]()

#### Option B: VirtualBox (Alternative to VMware)

1. **Install VirtualBox**
   - Download from [virtualbox.org](https://www.virtualbox.org/)

2. **Verify installation**
   
   ```bash
   VBoxManage --version
   ```

**Note**: VirtualBox support has some limitations compared to VMware, including reduced parallelism capabilities and incomplete support for macOS on Apple chips.

**Sources**: [OSWorld-main/README.md:73]()

#### Option C: Docker (Server Environments)

For virtualized server environments or when you cannot use VMware/VirtualBox:

1. **Check KVM support** (Linux only, recommended for better performance)
   
   ```bash
   egrep -c '(vmx|svm)' /proc/cpuinfo
   ```
   
   If the output is greater than 0, your CPU supports KVM acceleration.

2. **Install Docker**
   - Desktop with GUI: [Install Docker Desktop](https://docs.docker.com/desktop/install/linux/)
   - Server without GUI: [Install Docker Engine](https://docs.docker.com/engine/install/)

3. **Verify Docker installation**
   
   ```bash
   docker --version
   docker ps
   ```

**Note**: When using Docker, specify `provider_name="docker"` when initializing `DesktopEnv`.

**Sources**: [OSWorld-main/README.md:77-95]()

#### Option D: AWS (Large-Scale Evaluation)

For parallel evaluation across multiple VMs:

```bash
# Configure AWS credentials
aws configure
```

You will need:
- AWS Access Key ID
- AWS Secret Access Key
- Default region (e.g., `us-east-1`)
- Subnet ID for VPC networking

For complete AWS setup instructions, see [Public Evaluation Guideline](#7).

**Sources**: [OSWorld-main/README.md:97-100](), [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md]()

## Running the Quick Start Example

The `quickstart.py` script demonstrates basic OSWorld functionality by executing a simple right-click action on the desktop.

### Quick Start Script Overview

```mermaid
graph TB
    START[["quickstart.py execution"]]
    
    ARGPARSE["argparse.ArgumentParser<br/>Parse --provider_name, --path_to_vm"]
    
    DESKTOPENV_INIT["DesktopEnv.__init__()<br/>Creates environment instance"]
    
    SETUP_CONTROLLER["SetupController<br/>Initializes VM connection"]
    
    PYTHON_CONTROLLER["PythonController<br/>Command execution interface"]
    
    VM_MANAGER["Provider-specific manager<br/>VMwareController/DockerController/etc"]
    
    ENV_RESET["env.reset()<br/>Reverts VM to snapshot<br/>Returns initial observation"]
    
    VM_SNAPSHOT["VM snapshot restoration<br/>Clean state for task"]
    
    HTTP_SERVER["VM HTTP Server :5000<br/>Command execution endpoint"]
    
    ACTION_DICT["action dict:<br/>{'action_type': 'CLICK',<br/>'button': 'right',<br/>'coordinate': [500, 500]}"]
    
    ENV_STEP["env.step(action)<br/>Executes action in VM"]
    
    CONTROLLER_EXEC["PythonController.execute_action()<br/>Sends HTTP request to VM"]
    
    VM_EXECUTE["VM executes pyautogui.click()<br/>at specified coordinate"]
    
    SCREENSHOT["VM captures screenshot<br/>Returns observation"]
    
    ENV_CLOSE["env.close()<br/>Cleanup resources"]
    
    END[["Script complete"]]
    
    START --> ARGPARSE
    ARGPARSE --> DESKTOPENV_INIT
    DESKTOPENV_INIT --> SETUP_CONTROLLER
    DESKTOPENV_INIT --> PYTHON_CONTROLLER
    DESKTOPENV_INIT --> VM_MANAGER
    
    SETUP_CONTROLLER --> ENV_RESET
    PYTHON_CONTROLLER --> ENV_RESET
    VM_MANAGER --> ENV_RESET
    
    ENV_RESET --> VM_SNAPSHOT
    VM_SNAPSHOT --> HTTP_SERVER
    HTTP_SERVER --> ACTION_DICT
    
    ACTION_DICT --> ENV_STEP
    ENV_STEP --> CONTROLLER_EXEC
    CONTROLLER_EXEC --> VM_EXECUTE
    VM_EXECUTE --> SCREENSHOT
    SCREENSHOT --> ENV_CLOSE
    ENV_CLOSE --> END
```

**Sources**: [OSWorld-main/quickstart.py](), [OSWorld-main/desktop_env/desktop_env.py]()

### Execute Quick Start

Run the quickstart script with default settings (uses VMware provider):

```bash
python quickstart.py
```

**For Docker provider:**

```bash
python quickstart.py --provider_name docker
```

**For custom VM path (VMware/VirtualBox):**

```bash
python quickstart.py --provider_name vmware --path_to_vm "/path/to/Ubuntu/Ubuntu.vmx"
```

**Sources**: [OSWorld-main/README.md:106-118]()

### Expected Output

During execution, you should see logs similar to:

```
[INFO] Initializing DesktopEnv with provider: vmware
[INFO] Setting up VM controller...
[INFO] VM controller initialized successfully
[INFO] Resetting environment...
[INFO] Reverting VM to snapshot 'init_state'...
[INFO] VM snapshot restored
[INFO] Waiting for VM services to be ready...
[INFO] HTTP server accessible at http://<vm_ip>:5000
[INFO] Initial observation captured (800x600 RGB screenshot)
[INFO] Executing action: CLICK (right button) at (500, 500)
[INFO] Action executed successfully
[INFO] Screenshot captured after action
[INFO] Closing environment...
[INFO] VM resources cleaned up
[INFO] ✓ Quick start completed successfully!
```

**Verification**: If you see the final success message and no error tracebacks, your OSWorld installation is working correctly. The script has successfully:
1. Initialized a `DesktopEnv` instance
2. Reset the VM to a clean snapshot
3. Connected to the VM's HTTP server
4. Executed a right-click action at coordinates (500, 500)
5. Captured a screenshot observation
6. Cleaned up resources

**Sources**: [OSWorld-main/quickstart.py](), [OSWorld-main/desktop_env/desktop_env.py]()

## Understanding Key Components

The quickstart script demonstrates core OSWorld components and their interactions:

### DesktopEnv Class

The `DesktopEnv` class ([desktop_env/desktop_env.py]()) provides a gym-compatible interface for desktop automation:

| Method | Description | Returns |
|--------|-------------|---------|
| `__init__(provider_name, path_to_vm, ...)` | Initializes environment with VM provider | `DesktopEnv` instance |
| `reset(task_config=None)` | Reverts VM to snapshot, performs setup | `observation` dict |
| `step(action)` | Executes action in VM | `(obs, reward, done, info)` tuple |
| `close()` | Cleans up VM resources | None |
| `evaluate()` | Runs task evaluation metrics | `float` score (0.0-1.0) |

**Sources**: [OSWorld-main/desktop_env/desktop_env.py]()

### VM Provider Hierarchy

```mermaid
graph TB
    DESKTOPENV["DesktopEnv<br/>Main environment interface"]
    
    PROVIDER_FACTORY["Provider Selection Logic<br/>Based on provider_name parameter"]
    
    VMWARE["VMwareController<br/>desktop_env/providers/vmware/"]
    VBOX["VirtualBoxController<br/>desktop_env/providers/virtualbox/"]
    DOCKER["DockerController<br/>desktop_env/providers/docker/"]
    AWS["AWSController<br/>desktop_env/providers/aws/"]
    
    VMRUN["vmrun CLI<br/>VM lifecycle operations"]
    VBOXMANAGE["VBoxManage CLI<br/>VM lifecycle operations"]
    DOCKER_API["Docker Python SDK<br/>Container management"]
    BOTO3["boto3 AWS SDK<br/>EC2 instance management"]
    
    VM_UBUNTU["Ubuntu 22.04 VM<br/>HTTP server :5000<br/>VNC :5910<br/>Chrome CDP :9222"]
    
    DESKTOPENV --> PROVIDER_FACTORY
    
    PROVIDER_FACTORY -->|provider_name='vmware'| VMWARE
    PROVIDER_FACTORY -->|provider_name='virtualbox'| VBOX
    PROVIDER_FACTORY -->|provider_name='docker'| DOCKER
    PROVIDER_FACTORY -->|provider_name='aws'| AWS
    
    VMWARE --> VMRUN
    VBOX --> VBOXMANAGE
    DOCKER --> DOCKER_API
    AWS --> BOTO3
    
    VMRUN --> VM_UBUNTU
    VBOXMANAGE --> VM_UBUNTU
    DOCKER_API --> VM_UBUNTU
    BOTO3 --> VM_UBUNTU
```

**Sources**: [OSWorld-main/desktop_env/desktop_env.py](), [OSWorld-main/desktop_env/providers/]()

### Action Space

The `step()` method accepts action dictionaries with the following structure:

| Action Type | Required Parameters | Example |
|-------------|-------------------|---------|
| `CLICK` | `button` (left/right/middle), `coordinate` [x, y] | `{'action_type': 'CLICK', 'button': 'left', 'coordinate': [100, 200]}` |
| `TYPE` | `text` (string to type) | `{'action_type': 'TYPE', 'text': 'Hello World'}` |
| `KEY_PRESS` | `key` (key name, e.g., 'enter', 'ctrl+c') | `{'action_type': 'KEY_PRESS', 'key': 'ctrl+s'}` |
| `MOVE_MOUSE` | `coordinate` [x, y] | `{'action_type': 'MOVE_MOUSE', 'coordinate': [500, 300]}` |
| `SCROLL` | `clicks` (positive=up, negative=down) | `{'action_type': 'SCROLL', 'clicks': 5}` |
| `DONE` | None | `{'action_type': 'DONE'}` |

**Sources**: [OSWorld-main/desktop_env/actions.py]()

## Verifying VM Setup

After running the quickstart successfully, you can verify your VM configuration by inspecting the services running inside the VM.

### Checking VM Services

The OSWorld VM runs several services that enable remote control:

| Service | Port | Purpose | Check Command |
|---------|------|---------|---------------|
| HTTP Server | 5000 | Command execution and file access | `curl http://<vm_ip>:5000/health` |
| VNC Server | 5910 | Visual desktop access | `vncviewer <vm_ip>:5910` |
| Chrome CDP | 9222 | Browser automation | `curl http://<vm_ip>:9222/json` |

### Accessing VM Console

**Via VNC** (for visual inspection):

```bash
# Install VNC viewer (if not already installed)
sudo apt-get install tigervnc-viewer  # Ubuntu/Debian
# or
brew install tigervnc-viewer  # macOS

# Connect to VM
vncviewer <vm_ip>:5910
```

**Via SSH** (for command-line access):

```bash
# Default credentials: user / password
ssh user@<vm_ip>
```

### Testing HTTP Server Manually

You can manually test the VM's HTTP server to verify action execution:

```bash
# Get VM IP address (varies by provider)
# For VMware: vmrun getGuestIPAddress path/to/vm.vmx
# For Docker: docker inspect <container_id> | grep IPAddress

# Test action execution endpoint
curl -X POST http://<vm_ip>:5000/execute \
  -H "Content-Type: application/json" \
  -d '{"action": "click", "params": {"button": "left", "x": 500, "y": 500}}'
```

**Expected response:**
```json
{
  "status": "success",
  "screenshot": "<base64_encoded_image>",
  "timestamp": "2025-01-15T10:30:00Z"
}
```

**Sources**: [OSWorld-main/desktop_env/controllers/python.py](), [OSWorld-main/desktop_env/desktop_env.py]()

## Task Execution Flow

The following diagram shows how agent actions flow through OSWorld to the VM:

```mermaid
graph TB
    AGENT["Agent Code<br/>(e.g., GPT-4 agent in mm_agents/)"]
    
    ACTION["Action Dictionary<br/>{'action_type': 'CLICK',<br/>'button': 'left',<br/>'coordinate': [x, y]}"]
    
    ENV_STEP["DesktopEnv.step(action)<br/>desktop_env/desktop_env.py"]
    
    ACTION_PARSE["parse_action(action)<br/>desktop_env/actions.py<br/>Validates action format"]
    
    CONTROLLER["PythonController.execute_action()<br/>desktop_env/controllers/python.py"]
    
    HTTP_REQUEST["requests.post()<br/>http://<vm_ip>:5000/execute"]
    
    VM_SERVER["HTTP Server in VM<br/>Flask app on port 5000"]
    
    PYAUTOGUI["pyautogui library<br/>Executes mouse/keyboard actions"]
    
    DESKTOP["Desktop Environment<br/>Ubuntu/Windows GUI"]
    
    SCREENSHOT["Screenshot Capture<br/>cv2.imencode()"]
    
    RESPONSE["HTTP Response<br/>{'status': 'success',<br/>'screenshot': '<base64>'}"]
    
    OBSERVATION["Observation Dictionary<br/>{'screenshot': numpy.array,<br/>'timestamp': datetime,<br/>'success': bool}"]
    
    AGENT_RETURN["Return to Agent<br/>(obs, reward, done, info)"]
    
    AGENT --> ACTION
    ACTION --> ENV_STEP
    ENV_STEP --> ACTION_PARSE
    ACTION_PARSE --> CONTROLLER
    CONTROLLER --> HTTP_REQUEST
    HTTP_REQUEST --> VM_SERVER
    VM_SERVER --> PYAUTOGUI
    PYAUTOGUI --> DESKTOP
    DESKTOP --> SCREENSHOT
    SCREENSHOT --> RESPONSE
    RESPONSE --> OBSERVATION
    OBSERVATION --> AGENT_RETURN
    AGENT_RETURN --> AGENT
```

**Sources**: [OSWorld-main/desktop_env/desktop_env.py](), [OSWorld-main/desktop_env/actions.py](), [OSWorld-main/desktop_env/controllers/python.py]()

## Running a Real Task

After verifying the quickstart, you can run a real benchmark task:

### Understanding Task Configuration

OSWorld tasks are defined in JSON files located in `evaluation_examples/`. Each task specifies:

| Field | Description | Example |
|-------|-------------|---------|
| `id` | Unique task identifier | `"chrome_1"` |
| `instruction` | Natural language task description | `"Open Chrome and navigate to google.com"` |
| `evaluator` | Evaluation metric and expected outcome | `{"func": "is_chrome_open", "expected": true}` |
| `setup` | Initial state configuration | `{"files": [...], "applications": [...]}` |
| `max_steps` | Maximum actions allowed | `15` |

**Sources**: [OSWorld-main/evaluation_examples/](), [OSWorld-main/desktop_env/evaluators/README.md]()

### Running a Single Task

```bash
python run.py \
    --provider_name vmware \
    --path_to_vm Ubuntu/Ubuntu.vmx \
    --headless \
    --observation_type screenshot \
    --model gpt-4o \
    --result_dir ./results \
    --test_task_id chrome_1
```

**Key parameters:**
- `--headless`: Run without displaying VNC window
- `--observation_type`: Type of observation (`screenshot`, `a11y_tree`, `screenshot_a11y_tree`)
- `--model`: Agent model to use (requires API key in environment)
- `--test_task_id`: Specific task to run (omit to run all tasks)

**Sources**: [OSWorld-main/README.md:141-153]()

### Parallel Task Execution

For faster evaluation across multiple environments:

```bash
python run_multienv.py \
    --provider_name docker \
    --headless \
    --observation_type screenshot \
    --model gpt-4o \
    --num_envs 10 \
    --result_dir ./results
```

This creates 10 parallel Docker environments and distributes tasks across them, significantly reducing total execution time.

**Sources**: [OSWorld-main/README.md:155-166]()

## Common Installation Issues

### Issue 1: VMware `vmrun` Not Found

**Symptom**: `FileNotFoundError: vmrun command not found`

**Solution**: Ensure VMware is installed and `vmrun` is in your PATH:

```bash
# Linux
which vmrun  # Should return /usr/bin/vmrun
export PATH="/usr/bin:$PATH"

# macOS
export PATH="/Applications/VMware Fusion.app/Contents/Library:$PATH"

# Verify
vmrun -T ws list
```

**Sources**: [OSWorld-main/README.md:68-72](), [OSWorld-main/desktop_env/providers/vmware/INSTALL_VMWARE.md]()

### Issue 2: VM Download Timeout

**Symptom**: `TimeoutError: VM download exceeded 300 seconds`

**Solution**: OSWorld automatically downloads VM images on first run. If your network is slow:

1. **Pre-download VM cache** (optional):
   ```bash
   # Download pre-configured files from Google Drive
   # See https://drive.google.com/file/d/1XlEy49otYDyBlA3O9NbR0BpPfr2TXgaD/view
   ```

2. **Increase timeout** in `desktop_env/desktop_env.py`

**Sources**: [OSWorld-main/README.md:37]()

### Issue 3: VM HTTP Server Not Responding

**Symptom**: `requests.exceptions.ConnectionError: Connection refused`

**Solution**: Check if VM services are running:

```bash
# For VMware
vmrun -T ws runProgramInGuest path/to/vm.vmx \
  /usr/bin/bash -c "systemctl status osworld-server"

# For Docker
docker exec <container_id> systemctl status osworld-server
```

If the service is not running, the VM image may be corrupted. Delete and re-download.

**Sources**: [OSWorld-main/desktop_env/controllers/python.py]()

### Issue 4: Docker Container Residue

**Symptom**: `docker: Error response from daemon: Conflict. The container name is already in use`

**Solution**: Clean up residual Docker containers:

```bash
# Stop all running containers
docker stop $(docker ps -q)

# Remove all containers
docker rm $(docker ps -a -q)
```

**Sources**: [OSWorld-main/README.md:95]()

### Issue 5: Chrome DevTools Protocol (CDP) Not Available

**Symptom**: `selenium.common.exceptions.WebDriverException: chrome not reachable`

**Solution**: Ensure Chrome is launched with remote debugging enabled in the VM:

```bash
google-chrome --remote-debugging-port=9222 --remote-debugging-address=0.0.0.0
```

This is automatically configured in OSWorld VMs, but may need manual setup for custom VMs.

**Sources**: [OSWorld-main/desktop_env/controllers/setup.py](), [OSWorld-main/desktop_env/evaluators/getters/chrome.py]()

## Directory Structure After Setup

After successful installation, your OSWorld directory structure should look like this:

```
OSWorld/
├── desktop_env/                    # Core environment package
│   ├── desktop_env.py             # Main DesktopEnv class
│   ├── actions.py                 # Action space definitions
│   ├── controllers/
│   │   ├── python.py              # PythonController for command execution
│   │   └── setup.py               # SetupController for environment config
│   ├── evaluators/
│   │   ├── metrics/               # Evaluation metric functions
│   │   └── getters/               # State getter functions
│   └── providers/
│       ├── vmware/                # VMware provider implementation
│       ├── virtualbox/            # VirtualBox provider
│       ├── docker/                # Docker provider
│       └── aws/                   # AWS provider
│
├── evaluation_examples/            # Benchmark task definitions
│   ├── examples/                  # Task JSON files
│   └── test_all/                  # Full test suite
│
├── mm_agents/                      # Agent implementations
│   ├── agent.py                   # Base agent interface
│   └── agents/                    # Specific agent implementations
│
├── results/                        # Execution results (created on first run)
│   ├── screenshots/               # Task screenshots
│   ├── videos/                    # Execution recordings
│   └── logs/                      # Detailed logs
│
├── .venv/                         # Python virtual environment (if using mise)
├── quickstart.py                  # Quick start verification script
├── run.py                         # Single-environment execution
├── run_multienv.py                # Parallel execution
├── show_result.py                 # Result analysis script
└── requirements.txt               # Python dependencies
```

## Next Steps

After completing this quick start guide, you can proceed to:

1. **[Cold-Start Supervised Fine-Tuning](#2.2)**: Learn about detailed SFT configuration, hyperparameter tuning, and checkpoint management

2. **[Agentic RL Training with GRPO-TCR](#2.3)**: Progress to reinforcement learning training with the GRPO-TCR algorithm

3. **[SandboxFusion Integration](#2.4)**: Set up code execution environment for agentic reasoning capabilities

4. **[Evaluation](#4)**: Evaluate your trained models on AIME, GPQA, and LiveCodeBench benchmarks

5. **[Container Environments](#3)**: Deploy in Docker containers for reproducible cloud-based training

**Sources**: [README.md:1-197](), [CONTRIBUTING.md:1-90]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/README.md](OSWorld-main/README.md)
- [OSWorld-main/desktop_env/controllers/python.py](OSWorld-main/desktop_env/controllers/python.py)
- [OSWorld-main/desktop_env/desktop_env.py](OSWorld-main/desktop_env/desktop_env.py)

</details>



This document describes the high-level architecture of OSWorld, including its layered design, core components, and how they interact to provide a gym-like interface for desktop automation and evaluation. For detailed information about specific subsystems, see [Desktop Environment](#3) for the core gym interface, [VM Providers](#6) for virtualization backends, and [Evaluation System](#5) for task assessment.

## Overview

OSWorld follows a layered architecture that separates concerns between the user-facing gym interface, VM control logic, and provider-specific virtualization implementations. The system is designed to be provider-agnostic, supporting multiple virtualization backends (VMware, VirtualBox, Docker, AWS) through a common abstraction layer.

The architecture consists of five primary layers:

1. **User Interface Layer**: Execution scripts and configuration
2. **Core Framework Layer**: `DesktopEnv` gym interface, action space, evaluation system
3. **VM Control Layer**: `PythonController` and `SetupController` for command execution
4. **VM Provider Layer**: Virtualization backend implementations
5. **VM Environment Layer**: Services running inside virtual machines

## Layered Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        UserScripts["Execution Scripts<br/>run.py, run_multienv.py<br/>quickstart.py"]
        TaskConfigs["Task Configurations<br/>evaluation_examples/*.json"]
    end
    
    subgraph "Core Framework Layer"
        DesktopEnv["DesktopEnv<br/>desktop_env/desktop_env.py<br/>reset(), step(), evaluate()"]
        ActionSpace["Action Space<br/>desktop_env/actions.py<br/>CLICK, TYPING, PRESS, etc."]
        EvalSystem["Evaluation System<br/>desktop_env/evaluators/<br/>metrics.py, getters/"]
    end
    
    subgraph "VM Control Layer"
        PythonController["PythonController<br/>controllers/python.py<br/>execute_action()<br/>get_screenshot()"]
        SetupController["SetupController<br/>controllers/setup.py<br/>setup()<br/>_proxy_setup()"]
    end
    
    subgraph "VM Provider Layer"
        ProviderFactory["create_vm_manager_and_provider()<br/>providers/__init__.py"]
        VMwareProvider["VMwareProvider<br/>providers/vmware/"]
        DockerProvider["DockerProvider<br/>providers/docker/"]
        AWSProvider["AWSProvider<br/>providers/aws/"]
        VBoxProvider["VirtualBoxProvider<br/>providers/virtualbox/"]
    end
    
    subgraph "VM Environment Services"
        HTTPServer["HTTP Server :5000<br/>vm_server.py<br/>/execute, /screenshot"]
        ChromeCDP["Chrome DevTools<br/>Protocol :9222"]
        VNCServer["VNC Server :5910"]
    end
    
    UserScripts -->|"Initializes"| DesktopEnv
    TaskConfigs -->|"Loaded by"| DesktopEnv
    DesktopEnv -->|"Uses"| ActionSpace
    DesktopEnv -->|"Uses"| EvalSystem
    DesktopEnv -->|"Delegates to"| PythonController
    DesktopEnv -->|"Delegates to"| SetupController
    DesktopEnv -->|"Creates via"| ProviderFactory
    
    ProviderFactory -->|"Returns"| VMwareProvider
    ProviderFactory -->|"Returns"| DockerProvider
    ProviderFactory -->|"Returns"| AWSProvider
    ProviderFactory -->|"Returns"| VBoxProvider
    
    PythonController -->|"HTTP POST/GET"| HTTPServer
    SetupController -->|"HTTP POST/GET"| HTTPServer
    EvalSystem -->|"Queries via"| PythonController
    
    VMwareProvider -->|"Controls"| HTTPServer
    DockerProvider -->|"Controls"| HTTPServer
    AWSProvider -->|"Controls"| HTTPServer
    VBoxProvider -->|"Controls"| HTTPServer
```

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:1-495](), [OSWorld-main/desktop_env/controllers/python.py:1-573](), [OSWorld-main/README.md:1-231]()

## Core Components

### DesktopEnv: The Gym Interface

The `DesktopEnv` class ([desktop_env/desktop_env.py:95-495]()) implements the OpenAI Gym interface and serves as the primary entry point for task execution. It orchestrates all subsystems and provides the standard `reset()`, `step()`, and `evaluate()` methods.

**Key Responsibilities:**
- VM lifecycle management (initialization, snapshot reversion)
- Task configuration and environment setup
- Action execution delegation
- Observation collection (screenshots, accessibility trees, terminal output)
- Evaluation coordination

**Core Methods:**

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `__init__()` | Initialize VM provider, controllers, and configuration | [95-196]() |
| `reset()` | Revert to snapshot, configure task environment | [242-304]() |
| `step()` | Execute action, return observation | [381-423]() |
| `evaluate()` | Run evaluation metrics on task completion | [425-488]() |
| `_get_obs()` | Collect current observation (screenshot, a11y tree, terminal) | [306-314]() |

**Configuration Parameters:**

```python
# Key initialization parameters (desktop_env.py:99-114)
provider_name: str       # "vmware", "virtualbox", "docker", "aws"
path_to_vm: str         # Path to VM or AMI identifier
snapshot_name: str      # Snapshot to revert to (default: "init_state")
action_space: str       # "pyautogui", "computer_13", "claude_computer_use"
screen_size: Tuple[int] # VM screen resolution
headless: bool          # Run VM without GUI
require_a11y_tree: bool # Include accessibility tree in observations
require_terminal: bool  # Include terminal output in observations
enable_proxy: bool      # Enable proxy configuration support
```

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:95-495]()

### Controllers: Command Execution Layer

The controller layer provides two specialized controllers for interacting with the VM environment.

#### PythonController

The `PythonController` class ([desktop_env/controllers/python.py:14-573]()) handles all runtime command execution and data retrieval from the VM via HTTP communication.

**Core Functionality:**

| Method | Purpose | HTTP Endpoint | Line Reference |
|--------|---------|---------------|----------------|
| `execute_python_command()` | Execute pyautogui commands | POST /execute | [136-163]() |
| `execute_action()` | Execute structured action dict | POST /execute | [241-407]() |
| `get_screenshot()` | Retrieve PNG/JPEG screenshot | GET /screenshot | [42-68]() |
| `get_accessibility_tree()` | Retrieve a11y tree JSON | GET /accessibility | [70-90]() |
| `get_terminal_output()` | Retrieve terminal output | GET /terminal | [92-112]() |
| `get_file()` | Download file from VM | POST /file | [114-134]() |
| `run_python_script()` | Execute Python script | POST /run_python | [165-187]() |
| `run_bash_script()` | Execute bash script | POST /run_bash_script | [189-239]() |

**Action Execution Flow:**

```mermaid
graph LR
    Action["Action Dict<br/>{action_type: 'CLICK'<br/>parameters: {x, y}}"]
    ExecuteAction["execute_action()<br/>python.py:241"]
    BuildCommand["Build pyautogui command<br/>python.py:255-407"]
    ExecutePython["execute_python_command()<br/>python.py:136"]
    HTTPPost["HTTP POST /execute<br/>vm_server.py"]
    PyAutoGUI["pyautogui library<br/>on VM"]
    
    Action --> ExecuteAction
    ExecuteAction --> BuildCommand
    BuildCommand --> ExecutePython
    ExecutePython --> HTTPPost
    HTTPPost --> PyAutoGUI
```

**Sources**: [OSWorld-main/desktop_env/controllers/python.py:14-573]()

#### SetupController

The `SetupController` class ([desktop_env/controllers/setup.py]()) manages task-specific environment configuration including file downloads, Chrome profile setup, and proxy configuration.

**Setup Operations:**

- Chrome profile initialization and login
- File downloads from URLs to VM filesystem  
- Google Drive file downloads with OAuth
- Proxy configuration (DataImpulse or custom)
- Application-specific configurations (VLC, GIMP, VSCode, etc.)

**Sources**: [OSWorld-main/desktop_env/controllers/setup.py]()

### Provider System

The provider system abstracts different virtualization backends through a common interface. The `create_vm_manager_and_provider()` factory function ([desktop_env/providers/__init__.py]()) instantiates the appropriate provider based on configuration.

**Provider Interface:**

```mermaid
graph TB
    ProviderInterface["Provider Interface<br/>providers/base.py"]
    
    VMwareProvider["VMwareProvider<br/>providers/vmware/<br/>vmrun CLI"]
    VBoxProvider["VirtualBoxProvider<br/>providers/virtualbox/<br/>VBoxManage CLI"]
    DockerProvider["DockerProvider<br/>providers/docker/<br/>docker CLI + KVM"]
    AWSProvider["AWSProvider<br/>providers/aws/<br/>boto3 EC2 API"]
    
    ProviderInterface -->|"implements"| VMwareProvider
    ProviderInterface -->|"implements"| VBoxProvider
    ProviderInterface -->|"implements"| DockerProvider
    ProviderInterface -->|"implements"| AWSProvider
    
    subgraph "Common Methods"
        StartEmulator["start_emulator(path, headless, os_type)"]
        StopEmulator["stop_emulator(path)"]
        RevertSnapshot["revert_to_snapshot(path, snapshot)"]
        GetIP["get_ip_address(path)"]
        SaveState["save_state(path, snapshot)"]
    end
    
    VMwareProvider -.->|"calls"| StartEmulator
    VMwareProvider -.->|"calls"| StopEmulator
    VMwareProvider -.->|"calls"| RevertSnapshot
```

**Provider Selection Logic:**

| Infrastructure Type | Provider | Use Case |
|-------------------|----------|----------|
| Desktop/Laptop (Bare Metal) | `vmware` or `virtualbox` | Local development and testing |
| Virtualized Server | `docker` | Server deployment with optional KVM acceleration |
| Cloud at Scale | `aws` | Large-scale parallel evaluation |

**Sources**: [OSWorld-main/README.md:42-103](), [OSWorld-main/desktop_env/providers/]()

### Action Space

OSWorld supports multiple action space formats to accommodate different agent implementations:

**Action Space Formats:**

| Format | Description | Usage Context |
|--------|-------------|---------------|
| `pyautogui` | Raw Python commands (e.g., `"pyautogui.click(100, 200)"`) | Default format, maximum flexibility |
| `computer_13` | Structured action dictionaries | Original OSWorld baseline |
| `claude_computer_use` | Claude-compatible format | Anthropic Claude agents |
| `autoglm_computer_use` | AutoGLM format | AutoGLM agents |

**Action Type Categories** ([desktop_env/actions.py]()):

1. **Mouse Actions**: `MOVE_TO`, `CLICK`, `RIGHT_CLICK`, `DOUBLE_CLICK`, `DRAG_TO`, `SCROLL`
2. **Keyboard Actions**: `TYPING`, `PRESS`, `KEY_DOWN`, `KEY_UP`, `HOTKEY`
3. **Control Actions**: `WAIT`, `FAIL`, `DONE`

**Example Action Execution:**

```python
# Structured action (computer_13 format)
action = {
    "action_type": "CLICK",
    "parameters": {"x": 100, "y": 200, "button": "left"}
}

# Raw PyAutoGUI command (pyautogui format)
action = "pyautogui.click(x=100, y=200, button='left')"
```

**PyAutoGUI Bug Handling:**

The system includes a fix for the PyAutoGUI '<' character bug ([desktop_env/desktop_env.py:26-92]()) that automatically converts `pyautogui.press('<')` to `pyautogui.hotkey("shift", ",")`.

**Sources**: [OSWorld-main/desktop_env/actions.py](), [OSWorld-main/desktop_env/desktop_env.py:26-92](), [OSWorld-main/desktop_env/controllers/python.py:241-407]()

## Evaluation System Architecture

The evaluation system provides a flexible, composable framework for assessing task completion through metric functions and getter functions.

```mermaid
graph TB
    TaskConfig["Task Config JSON<br/>evaluator: {func, result, expected}"]
    
    EvaluateMethod["DesktopEnv.evaluate()<br/>desktop_env.py:425"]
    
    GetterExec["Execute Getters<br/>getters/__init__.py"]
    
    ChromeGetters["Chrome Getters<br/>getters/chrome.py<br/>get_chrome_tabs()<br/>get_chrome_bookmarks()"]
    FileGetters["File Getters<br/>getters/file.py<br/>get_vm_file()<br/>get_cloud_file()"]
    AppGetters["App Getters<br/>getters/vlc.py<br/>getters/gimp.py"]
    SystemGetters["System Getters<br/>getters/system.py<br/>get_terminal_output()"]
    
    MetricExec["Execute Metrics<br/>evaluators/metrics.py"]
    
    CompareMetrics["Metric Functions<br/>string_match()<br/>compare_table()<br/>file_exist()"]
    
    Score["Final Score<br/>0.0 - 1.0"]
    
    TaskConfig --> EvaluateMethod
    EvaluateMethod --> GetterExec
    
    GetterExec --> ChromeGetters
    GetterExec --> FileGetters
    GetterExec --> AppGetters
    GetterExec --> SystemGetters
    
    ChromeGetters --> MetricExec
    FileGetters --> MetricExec
    AppGetters --> MetricExec
    SystemGetters --> MetricExec
    
    MetricExec --> CompareMetrics
    CompareMetrics --> Score
```

**Evaluation Flow:**

1. **Setup Postconfig** ([desktop_env/desktop_env.py:430-434]()): Execute any post-task setup operations
2. **Retrieve Result State** ([desktop_env/desktop_env.py:454-458]()): Call result getters to retrieve actual VM state
3. **Retrieve Expected State** ([desktop_env/desktop_env.py:460-463]()): Call expected getters if defined
4. **Compare with Metrics** ([desktop_env/desktop_env.py:462-486]()): Apply metric functions to compare states
5. **Aggregate Scores** ([desktop_env/desktop_env.py:473]()): Combine multiple metrics using conjunction (AND/OR)

**Metric Conjunction:**

- `"and"` (default): All metrics must succeed (returns average score)
- `"or"`: Any metric success is sufficient (returns max score)

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:425-488](), [OSWorld-main/desktop_env/evaluators/]()

## VM Environment Services

The VM environment runs several services to enable remote control and observation:

### Service Overview

```mermaid
graph LR
    VM["Ubuntu/Windows VM<br/>Virtual Machine Instance"]
    
    HTTPServer["HTTP Server<br/>vm_server.py<br/>Port: 5000"]
    ChromeCDP["Chrome DevTools Protocol<br/>Port: 9222"]
    VNCServer["VNC Server<br/>Port: 5910"]
    VLCServer["VLC HTTP Interface<br/>Port: 8080"]
    
    VM -->|"Runs"| HTTPServer
    VM -->|"Runs"| ChromeCDP
    VM -->|"Runs"| VNCServer
    VM -->|"Runs"| VLCServer
    
    PythonController2["PythonController<br/>controllers/python.py"]
    SetupController2["SetupController<br/>controllers/setup.py"]
    
    PythonController2 -->|"HTTP Requests"| HTTPServer
    SetupController2 -->|"HTTP Requests"| HTTPServer
    SetupController2 -->|"CDP Websocket"| ChromeCDP
```

### HTTP Server (Port 5000)

The HTTP server ([vm_server.py]()) running inside the VM provides endpoints for:

**Command Execution Endpoints:**

- `POST /execute` - Execute shell commands
- `POST /run_python` - Execute Python scripts
- `POST /run_bash_script` - Execute bash scripts

**Observation Endpoints:**

- `GET /screenshot` - Capture current screen with cursor
- `GET /accessibility` - Retrieve accessibility tree
- `GET /terminal` - Get terminal output
- `POST /screen_size` - Get screen dimensions
- `POST /window_size` - Get application window size

**File Operations:**

- `POST /file` - Download file from VM filesystem
- `POST /desktop_path` - Get desktop directory path
- `POST /list_directory` - List directory contents

**Recording:**

- `POST /start_recording` - Start screen recording
- `POST /end_recording` - Stop and download recording

**Sources**: [OSWorld-main/desktop_env/controllers/python.py:14-573]()

### Chrome DevTools Protocol (Port 9222)

Chrome browser runs with remote debugging enabled on port 9222, allowing:

- Tab and window manipulation
- Bookmark and history inspection
- Cookie and storage access
- Network request monitoring

Used by Chrome-specific getters in [desktop_env/evaluators/getters/chrome.py]().

**Sources**: [OSWorld-main/desktop_env/evaluators/getters/chrome.py]()

### VNC Server (Port 5910)

VNC server provides visual access for monitoring and debugging:

- Real-time screen viewing
- Manual intervention when needed
- Debugging failed task executions

**Sources**: [OSWorld-main/README.md:1-231]()

## Execution Flow

### Task Lifecycle

```mermaid
sequenceDiagram
    participant User as "User/Agent"
    participant Env as "DesktopEnv<br/>desktop_env.py"
    participant Provider as "VM Provider<br/>providers/"
    participant VM as "Virtual Machine"
    participant Controller as "PythonController<br/>controllers/python.py"
    
    User->>Env: reset(task_config)
    
    alt is_environment_used == True
        Env->>Provider: revert_to_snapshot(snapshot_name)
        Provider->>VM: Restore to clean state
        Env->>Provider: start_emulator()
        Provider->>VM: Power on VM
        VM-->>Provider: VM ready
        Provider-->>Env: vm_ip
    end
    
    Env->>Controller: Initialize(vm_ip, server_port)
    Env->>Env: setup_controller.setup(config)
    
    Note over Env,VM: Setup phase:<br/>- Download files<br/>- Configure proxy<br/>- Login to services
    
    Controller->>VM: HTTP POST /execute (setup commands)
    VM-->>Controller: Setup complete
    
    Controller->>VM: GET /screenshot
    VM-->>Controller: Initial screenshot
    
    Controller-->>Env: Initial observation
    Env-->>User: observation dict
    
    loop Task Execution
        User->>Env: step(action)
        Env->>Controller: execute_action(action)
        Controller->>VM: POST /execute (pyautogui command)
        VM-->>Controller: Command result
        
        Controller->>VM: GET /screenshot
        VM-->>Controller: Screenshot bytes
        
        alt require_a11y_tree
            Controller->>VM: GET /accessibility
            VM-->>Controller: Accessibility tree JSON
        end
        
        alt require_terminal
            Controller->>VM: GET /terminal
            VM-->>Controller: Terminal output
        end
        
        Controller-->>Env: Observation data
        Env-->>User: obs, reward, done, info
    end
    
    User->>Env: evaluate()
    Env->>Env: Run metric getters
    Env->>Controller: Execute getter commands
    Controller->>VM: Query state (files, browser, etc.)
    VM-->>Controller: Result state
    Controller-->>Env: Retrieved state
    Env->>Env: Compare with expected state
    Env-->>User: Score (0.0 - 1.0)
```

**Key Sequence Points:**

1. **Snapshot Reversion** ([desktop_env/desktop_env.py:267-272]()): Only performed if `is_environment_used == True`, optimizing performance for cloud providers
2. **Environment Setup** ([desktop_env/desktop_env.py:285]()): Task-specific configuration via `SetupController`
3. **Action Execution** ([desktop_env/desktop_env.py:381-423]()): Delegate to `PythonController`, mark environment as used
4. **Observation Collection** ([desktop_env/desktop_env.py:306-314]()): Gather screenshot, optional a11y tree, optional terminal
5. **Evaluation** ([desktop_env/desktop_env.py:425-488]()): Execute getters, apply metrics, return score

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:242-488](), [OSWorld-main/desktop_env/controllers/python.py:241-407]()

## Provider-Specific Architecture

### VMware/VirtualBox Providers

Bare metal providers use CLI tools for VM control:

- **VMware**: `vmrun` command ([providers/vmware/]())
- **VirtualBox**: `VBoxManage` command ([providers/virtualbox/]())

VMs are stored as `.vmx` (VMware) or `.vbox` (VirtualBox) files on the local filesystem.

**Sources**: [OSWorld-main/README.md:42-75]()

### Docker Provider

Docker provider ([providers/docker/]()) creates ephemeral containers that run QEMU/KVM:

- Container launches from pre-configured image
- Optional KVM acceleration on compatible hosts
- Ports mapped dynamically for HTTP/VNC/Chrome services
- Container destroyed after task completion

**Sources**: [OSWorld-main/README.md:77-96]()

### AWS Provider

AWS provider ([providers/aws/]()) implements host-client architecture:

- **Host Instance**: Manages task distribution, runs code
- **Client Instances**: Execute tasks in parallel, launched from pre-configured AMI
- Uses `boto3` EC2 API for instance lifecycle management
- Supports large-scale parallel evaluation (369 tasks in <1 hour)

For detailed AWS architecture, see [AWS Host-Client Architecture](#6.4) and [AWS Public Evaluation](#7).

**Sources**: [OSWorld-main/README.md:98-101](), [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md]()

## Environment State Management

The `is_environment_used` flag ([desktop_env/desktop_env.py:158-166]()) tracks whether the VM environment has been modified:

**State Tracking Logic:**

| Provider Type | Initial State | When Set to True |
|--------------|---------------|------------------|
| `docker`, `aws` | `False` (clean start) | After `setup()` or `step()` |
| `vmware`, `virtualbox` | `True` (assumes dirty) | Always `True` |

This optimization prevents unnecessary snapshot reversions for cloud providers, where creating new instances from AMI is the clean state mechanism.

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:158-166](), [OSWorld-main/desktop_env/desktop_env.py:267-276](), [OSWorld-main/desktop_env/desktop_env.py:385-386]()

## Network Configuration

### Proxy Support

OSWorld supports proxy configuration for tasks requiring specific geographic IPs or to bypass bot detection:

1. **Task-Level Control** ([desktop_env/desktop_env.py:259-265]()): Tasks specify `"proxy": true` in configuration
2. **System-Level Enable** ([desktop_env/desktop_env.py:112-134]()): Proxy must be enabled via `enable_proxy` parameter
3. **Setup Execution** ([desktop_env/desktop_env.py:281]()): `SetupController._proxy_setup()` configures proxy in VM

For proxy configuration details, see [Proxy Configuration](#2.3).

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:112-134](), [OSWorld-main/desktop_env/desktop_env.py:259-286](), [OSWorld-main/PROXY_GUIDELINE.md]()

### Port Allocation

| Service | Default Port | Provider-Specific |
|---------|-------------|-------------------|
| HTTP Server | 5000 | Docker: dynamic mapping |
| Chrome CDP | 9222 | Docker: dynamic mapping |
| VNC Server | 5910 | Docker: dynamic mapping |
| VLC HTTP | 8080 | Docker: dynamic mapping |

Port assignments stored in `DesktopEnv` instance ([desktop_env/desktop_env.py:147-211]()):

```python
self.server_port = 5000        # HTTP command server
self.chromium_port = 9222      # Chrome DevTools Protocol
self.vnc_port = 8006           # VNC for visual access
self.vlc_port = 8080           # VLC HTTP interface
```

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:147-211]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [OSWorld-main/README.md](OSWorld-main/README.md)

</details>



This document provides a comprehensive guide to installing OSWorld and configuring the required components. Installation involves setting up Python dependencies, selecting and configuring a VM provider (VMware, VirtualBox, Docker, or AWS), and optionally configuring proxy and Google account credentials for specific tasks.

For detailed instructions on specific configuration aspects, see:
- Environment setup with mise and direnv: [Environment Setup](#2.1)
- VM provider-specific configuration: [VM Provider Configuration](#2.2)
- Network proxy configuration: [Proxy Configuration](#2.3)
- Google OAuth2.0 and Drive access: [Google Account Setup](#2.4)

## Installation Overview

OSWorld supports multiple deployment scenarios based on your infrastructure. The installation process varies depending on whether you are running on bare metal hardware, virtualized servers, or cloud infrastructure.

```mermaid
graph TB
    Start["Installation Start"]
    CheckInfra{"Infrastructure Type?"}
    
    Start --> CheckInfra
    
    CheckInfra -->|"Desktop/Laptop<br/>Bare Metal"| BareMetal["Bare Metal Installation"]
    CheckInfra -->|"Virtualized Server<br/>KVM Available"| Virtualized["Docker Installation"]
    CheckInfra -->|"Cloud/Large Scale"| Cloud["AWS Installation"]
    
    BareMetal --> CheckLicense{"VMware License?"}
    CheckLicense -->|"Yes"| VMware["Install VMware<br/>Workstation Pro"]
    CheckLicense -->|"No"| VBox["Install VirtualBox"]
    
    Virtualized --> CheckKVM{"KVM Support?"}
    CheckKVM -->|"egrep vmx/svm > 0"| DockerKVM["Docker + KVM"]
    CheckKVM -->|"No KVM"| DockerNoKVM["Docker (No KVM)"]
    
    Cloud --> AWS["AWS Host-Client<br/>Architecture"]
    
    VMware --> CommonSetup["Common Setup"]
    VBox --> CommonSetup
    DockerKVM --> CommonSetup
    DockerNoKVM --> CommonSetup
    AWS --> CommonSetup
    
    CommonSetup --> CloneRepo["git clone<br/>xlang-ai/OSWorld"]
    CloneRepo --> InstallDeps["pip install -r<br/>requirements.txt"]
    InstallDeps --> OptionalConfig["Optional Configuration"]
    
    OptionalConfig --> ProxySetup["Proxy Setup<br/>(if needed)"]
    OptionalConfig --> GoogleSetup["Google OAuth<br/>(if needed)"]
    
    ProxySetup --> Verify["Verification"]
    GoogleSetup --> Verify
    
    Verify --> QuickStart["Run quickstart.py"]
```

**Sources**: [OSWorld-main/README.md:42-104]()

## System Requirements

OSWorld has different hardware and software requirements depending on the chosen VM provider.

| Component | Bare Metal (VMware/VirtualBox) | Docker | AWS |
|-----------|-------------------------------|--------|-----|
| **Operating System** | Linux, macOS, Windows | Linux (Ubuntu recommended) | Ubuntu 22.04 LTS (Host) |
| **Python Version** | >= 3.10 | >= 3.10 | >= 3.10 |
| **RAM** | 8GB+ (16GB recommended) | 8GB+ (16GB recommended) | 8GB+ per client instance |
| **Disk Space** | 50GB+ for VMs | 50GB+ for images | Varies by AMI size |
| **CPU** | Multi-core recommended | KVM-capable CPU (vmx/svm) | As needed for parallelization |
| **VM Provider** | VMware Workstation Pro or VirtualBox | Docker Engine or Desktop | AWS EC2 with proper IAM roles |
| **Network** | Internet access | Internet access | VPC with proper security groups |

**Sources**: [OSWorld-main/README.md:42-104]()

## Basic Installation Steps

### Step 1: Clone Repository and Install Dependencies

The core installation process is identical across all provider types. Begin by cloning the repository and installing Python dependencies.

```bash
# Clone the repository
git clone https://github.com/xlang-ai/OSWorld
cd OSWorld

# Optional: Create a Conda environment
conda create -n osworld python=3.10
conda activate osworld

# Install required dependencies
pip install -r requirements.txt
```

Alternatively, you can install the package without benchmark tasks:

```bash
pip install desktop-env
```

The [requirements.txt:1-50]() file contains all necessary Python packages including the `desktop-env` package which provides the core DesktopEnv interface.

**Sources**: [OSWorld-main/README.md:47-66]()

### Step 2: Python Dependency Structure

The following diagram illustrates the key Python packages installed and their relationships to OSWorld components:

```mermaid
graph TB
    subgraph "requirements.txt"
        DesktopEnv["desktop-env<br/>(Core Package)"]
        Gym["gymnasium<br/>(RL Interface)"]
        Pillow["Pillow<br/>(Image Processing)"]
        Requests["requests<br/>(HTTP Client)"]
        Selenium["selenium<br/>(Browser Control)"]
        OpenAI["openai<br/>(LLM Integration)"]
    end
    
    subgraph "Core Modules"
        DesktopEnvPy["desktop_env.py<br/>DesktopEnv class"]
        Controllers["controllers/<br/>PythonController"]
        Actions["actions.py<br/>Action definitions"]
        Evaluators["evaluators/<br/>Metrics & Getters"]
    end
    
    subgraph "Agent Layer"
        MMAgents["mm_agents/<br/>Agent implementations"]
        RunScript["run.py, run_multienv.py<br/>Execution scripts"]
    end
    
    DesktopEnv --> DesktopEnvPy
    Gym --> DesktopEnvPy
    Pillow --> Controllers
    Requests --> Controllers
    Selenium --> Evaluators
    OpenAI --> MMAgents
    
    DesktopEnvPy --> Controllers
    DesktopEnvPy --> Actions
    DesktopEnvPy --> Evaluators
    
    MMAgents --> RunScript
    DesktopEnvPy --> RunScript
```

**Sources**: [OSWorld-main/README.md:47-66]()

### Step 3: VM Provider Installation

After installing Python dependencies, you must install and configure a VM provider. The specific provider depends on your infrastructure:

#### VMware Workstation Pro (Bare Metal)

For desktop or laptop systems, VMware Workstation Pro is the recommended provider. On Apple Silicon, use VMware Fusion instead.

```bash
# Verify VMware installation
vmrun -T ws list
```

If the command executes successfully, VMware is properly configured. The `vmrun` command-line tool is used by the [desktop_env/providers/vmware/provider.py:1-200]() module to manage virtual machines.

**Installation Guide**: See [desktop_env/providers/vmware/INSTALL_VMWARE.md:1-100]() for detailed VMware installation instructions.

**Sources**: [OSWorld-main/README.md:68-75]()

#### VirtualBox (Alternative Bare Metal)

VirtualBox is supported as a free alternative to VMware, though some features like parallelism may be limited.

```bash
# Verify VirtualBox installation
VBoxManage --version
```

The [desktop_env/providers/virtualbox/provider.py:1-200]() module uses the `VBoxManage` CLI tool for VM management.

**Sources**: [OSWorld-main/README.md:73-75]()

#### Docker (Virtualized Servers)

For non-bare-metal servers or environments where VMware/VirtualBox are not suitable, Docker is recommended.

```bash
# Check KVM support (Linux only)
egrep -c '(vmx|svm)' /proc/cpuinfo
# If return value > 0, KVM is supported
```

Docker requires additional configuration when initializing `DesktopEnv`:
- Set `provider_name` parameter to `"docker"`
- Set `os_type` parameter to `"Ubuntu"` or `"Windows"`

**Important**: If experiments are interrupted abnormally, residual containers may remain. Clean them up with:
```bash
docker stop $(docker ps -q) && docker rm $(docker ps -a -q)
```

**Sources**: [OSWorld-main/README.md:77-96]()

#### AWS (Cloud Infrastructure)

AWS provides a Host-Client architecture for large-scale parallel evaluation, capable of completing 369 tasks in under one hour.

For AWS setup, refer to the comprehensive guides:
- [PUBLIC_EVALUATION_GUIDELINE.md:1-500]() for end-to-end setup
- [desktop_env/providers/aws/AWS_GUIDELINE.md:1-300]() for AWS-specific configuration

**Sources**: [OSWorld-main/README.md:98-101]()

## Post-Installation Verification

After installing dependencies and a VM provider, verify the installation using the quickstart script:

```mermaid
sequenceDiagram
    participant User
    participant QuickStart["quickstart.py"]
    participant DesktopEnv["DesktopEnv"]
    participant Provider["VM Provider<br/>(vmware/docker/aws)"]
    participant VM["Virtual Machine"]
    
    User->>QuickStart: "python quickstart.py<br/>--provider_name vmware"
    QuickStart->>DesktopEnv: "Initialize DesktopEnv<br/>(path_to_vm, provider_name)"
    DesktopEnv->>Provider: "start_vm()"
    Provider->>VM: "Power on VM"
    VM-->>Provider: "VM ready"
    Provider-->>DesktopEnv: "VM started"
    
    DesktopEnv->>DesktopEnv: "reset()"
    DesktopEnv->>VM: "Revert to snapshot"
    VM-->>DesktopEnv: "Snapshot restored"
    
    QuickStart->>DesktopEnv: "step(RIGHT_CLICK action)"
    DesktopEnv->>VM: "Execute right-click<br/>via PythonController"
    VM-->>DesktopEnv: "Action executed"
    DesktopEnv-->>QuickStart: "Observation returned"
    
    QuickStart->>QuickStart: "Verify success"
    QuickStart-->>User: "Installation verified ✓"
```

Run the quickstart script:

```bash
# Basic usage with default settings
python quickstart.py

# Customize provider and VM path
python quickstart.py --provider_name vmware --path_to_vm "path/to/your/vm.vmx"

# Docker example
python quickstart.py --provider_name docker --os_type Ubuntu
```

Successful execution indicates:
1. Environment creation succeeded
2. VM setup completed
3. Action execution works correctly
4. Observation capture is functional

You should observe a right-click action executed on the screen, confirming the installation is ready for use.

**Sources**: [OSWorld-main/README.md:106-117]()

## Optional Configurations

Several optional configurations may be required depending on which benchmark tasks you plan to run:

### Network Proxy Configuration

Some tasks require proxy configuration to access external services or avoid bot detection. This is particularly important if you are behind network restrictions or want to use residential IP addresses.

**Configuration Guide**: See [Proxy Configuration](#2.3) for detailed proxy setup instructions.

**Sources**: [OSWorld-main/README.md:198-201]()

### Google Account and OAuth2.0 Setup

Tasks involving Google Drive, Google Docs, or other Google services require OAuth2.0 credentials and properly configured Google accounts.

**Configuration Guide**: See [Google Account Setup](#2.4) for OAuth2.0 credential generation and account configuration.

**Sources**: [OSWorld-main/README.md:194-196]()

### VM Credentials

Default VM credentials vary by provider:

| Provider | Username | Password |
|----------|----------|----------|
| `vmware` | `user` | `password` |
| `virtualbox` | `user` | `password` |
| `docker` | `user` | `password` |
| `aws` | `user` | `osworld-public-evaluation` |

AWS uses a stronger default password to prevent attacks on cloud instances. When running experiments, pass the password via the `client_password` parameter to `DesktopEnv` and agent initialization.

**Important**: Some features like proxy setup require sudo privileges, which need the client VM password. Some OSWorld tasks also require agents to use sudo privileges for task completion.

**Sources**: [OSWorld-main/README.md:188-192]()

## File Path Reference Map

The following diagram maps installation-related concepts to actual file paths in the codebase:

```mermaid
graph TB
    subgraph "Installation Scripts"
        QuickStartPy["quickstart.py<br/>Verification script"]
        RunPy["run.py<br/>Single-env execution"]
        RunMultiPy["run_multienv.py<br/>Parallel execution"]
    end
    
    subgraph "Configuration Files"
        RequirementsTxt["requirements.txt<br/>Python dependencies"]
        MiseToml[".mise.toml<br/>Environment management"]
        Envrc[".envrc<br/>direnv configuration"]
    end
    
    subgraph "Core Environment"
        DesktopEnvPy["desktop_env/desktop_env.py<br/>DesktopEnv class"]
        ProvidersInit["desktop_env/providers/__init__.py<br/>Provider registry"]
    end
    
    subgraph "Provider Implementations"
        VMwareProvider["desktop_env/providers/vmware/provider.py<br/>VMwareProvider class"]
        VBoxProvider["desktop_env/providers/virtualbox/provider.py<br/>VirtualBoxProvider class"]
        DockerProvider["desktop_env/providers/docker/provider.py<br/>DockerProvider class"]
        AWSProvider["desktop_env/providers/aws/provider.py<br/>AWSProvider class"]
    end
    
    subgraph "Setup Documentation"
        ReadmeMd["README.md<br/>Main installation guide"]
        InstallVMware["desktop_env/providers/vmware/INSTALL_VMWARE.md<br/>VMware setup"]
        AWSGuide["desktop_env/providers/aws/AWS_GUIDELINE.md<br/>AWS configuration"]
        ProxyGuide["PROXY_GUIDELINE.md<br/>Proxy setup"]
        AccountGuide["ACCOUNT_GUIDELINE.md<br/>Google OAuth setup"]
    end
    
    RequirementsTxt --> DesktopEnvPy
    MiseToml --> QuickStartPy
    Envrc --> QuickStartPy
    
    DesktopEnvPy --> ProvidersInit
    ProvidersInit --> VMwareProvider
    ProvidersInit --> VBoxProvider
    ProvidersInit --> DockerProvider
    ProvidersInit --> AWSProvider
    
    QuickStartPy --> DesktopEnvPy
    RunPy --> DesktopEnvPy
    RunMultiPy --> DesktopEnvPy
    
    ReadmeMd -.->|"Documents"| QuickStartPy
    InstallVMware -.->|"Documents"| VMwareProvider
    AWSGuide -.->|"Documents"| AWSProvider
    ProxyGuide -.->|"Documents"| DesktopEnvPy
    AccountGuide -.->|"Documents"| DesktopEnvPy
```

**Sources**: [OSWorld-main/README.md:1-231](), [CONTRIBUTING.md:1-90]()

## Next Steps

After completing the installation:

1. **Run Verification**: Execute `quickstart.py` to ensure everything is working
2. **Configure VM Provider**: See [VM Provider Configuration](#2.2) for provider-specific settings
3. **Optional Setup**: Configure [Proxy](#2.3) and [Google accounts](#2.4) if needed
4. **Run First Task**: Follow the examples in the Quick Start guide to execute your first OSWorld task

For development workflow and environment management tools (mise, direnv, pre-commit), see [Environment Setup](#2.1).

**Sources**: [OSWorld-main/README.md:106-231]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [OSWorld-main/.envrc](OSWorld-main/.envrc)
- [OSWorld-main/.mise.toml](OSWorld-main/.mise.toml)
- [OSWorld-main/=](OSWorld-main/=)

</details>



## Purpose and Scope

This document explains how to set up the OSWorld development environment on your local machine. It covers the installation of required tools (`mise`, `direnv`), Python environment configuration, dependency installation, and code quality tools (pre-commit hooks).

For configuring VM providers (VMware, VirtualBox, Docker, AWS), see [VM Provider Configuration](#2.2). For network and proxy settings, see [Proxy Configuration](#2.3). For running your first OSWorld task, see [Quick Start](#1.1).

## Prerequisites

Before setting up the OSWorld environment, ensure your system meets these requirements:

| Requirement | Specification | Notes |
|-------------|--------------|-------|
| Operating System | Linux, macOS, or Windows (WSL2) | Development primarily tested on Linux |
| Python | 3.12 (managed by mise) | Automatically installed via mise |
| Disk Space | ~10 GB minimum | For dependencies and virtual environment |
| Internet Connection | Required | For downloading tools and dependencies |
| Shell | bash, zsh, or compatible | Required for direnv integration |

## Environment Setup Workflow

The OSWorld development environment uses a modern Python toolchain centered around `mise` (a runtime version manager) and `direnv` (an environment variable manager) to ensure consistent, isolated development environments.

**Environment Setup Flow Diagram**

```mermaid
graph TB
    Developer["Developer"]
    
    subgraph "Initial Setup"
        InstallDirenv["Install direnv"]
        CloneRepo["Clone OSWorld repository"]
        CdRepo["cd into repository"]
    end
    
    subgraph "Automated Setup via .envrc"
        Envrc[".envrc file"]
        MiseInstall["Install mise<br/>(~/.local/bin/mise)"]
        MiseTrust["mise trust"]
        MiseInstallPython["mise install -qy<br/>(Install Python 3.12)"]
        DirenvLoad["direnv_load mise direnv exec"]
    end
    
    subgraph "Python Environment"
        MiseToml[".mise.toml"]
        PythonVenv[".venv/<br/>(Virtual Environment)"]
        ActivateVenv["Auto-activate venv"]
    end
    
    subgraph "Dependency Installation"
        PipInstall["pip install -e .[test,vllm]<br/>or .[test,sglang]"]
        Dependencies["Install packages:<br/>verl, vllm/sglang, test deps"]
    end
    
    subgraph "Code Quality Setup"
        PreCommitInstall["pip install pre-commit"]
        PreCommitHooks["pre-commit install"]
        Hooks["Git hooks:<br/>ruff, autogen-trainer-cfg"]
    end
    
    Developer --> InstallDirenv
    InstallDirenv --> CloneRepo
    CloneRepo --> CdRepo
    
    CdRepo --> Envrc
    Envrc -->|Line 2| MiseInstall
    Envrc -->|Line 3| MiseTrust
    Envrc -->|Line 4| MiseInstallPython
    Envrc -->|Line 5| DirenvLoad
    
    MiseInstallPython --> MiseToml
    MiseToml -->|Specifies Python 3.12| PythonVenv
    DirenvLoad --> ActivateVenv
    PythonVenv --> ActivateVenv
    
    ActivateVenv --> PipInstall
    PipInstall --> Dependencies
    
    Dependencies --> PreCommitInstall
    PreCommitInstall --> PreCommitHooks
    PreCommitHooks --> Hooks
```

**Sources:**
- [OSWorld-main/.envrc:1-6]()
- [OSWorld-main/.mise.toml:1-6]()
- [CONTRIBUTING.md:20-38]()

## Installing direnv

`direnv` automatically loads environment variables when you enter a directory. OSWorld uses it to activate the Python virtual environment managed by `mise`.

### Installation by Platform

**Linux (Debian/Ubuntu):**
```bash
sudo apt-get update
sudo apt-get install direnv
```

**Linux (Fedora/RHEL):**
```bash
sudo dnf install direnv
```

**macOS (Homebrew):**
```bash
brew install direnv
```

**Other Methods:**
See the [direnv installation documentation](https://direnv.net/docs/installation.html) for alternative installation methods.

### Shell Integration

After installing `direnv`, add the hook to your shell configuration:

**bash (~/.bashrc):**
```bash
eval "$(direnv hook bash)"
```

**zsh (~/.zshrc):**
```bash
eval "$(direnv hook zsh)"
```

**fish (~/.config/fish/config.fish):**
```bash
direnv hook fish | source
```

Restart your shell or source the configuration file for changes to take effect.

**Sources:**
- [OSWorld-main/.envrc:1]()

## Cloning the Repository

Clone the OSWorld repository from GitHub:

```bash
git clone https://github.com/Gen-Verse/Open-AgentRL.git
cd Open-AgentRL
```

When you first enter the directory, `direnv` will detect the `.envrc` file and prompt you to allow it:

```
direnv: error .envrc is blocked. Run `direnv allow` to approve its content.
```

Run:
```bash
direnv allow
```

**Sources:**
- [OSWorld-main/.envrc:1-6]()

## Automated mise Installation

Once `direnv allow` is executed, the `.envrc` file automatically performs the following sequence:

1. **Check for mise installation** - If `~/.local/bin/mise` doesn't exist, downloads and installs mise
2. **Trust the configuration** - Runs `mise trust` to approve `.mise.toml`
3. **Install Python** - Executes `mise install -qy` to install Python 3.12
4. **Load environment** - Runs `mise direnv exec` to activate the virtual environment

**Tool Installation Sequence Diagram**

```mermaid
sequenceDiagram
    participant Shell
    participant Envrc as .envrc
    participant Mise as mise
    participant MiseToml as .mise.toml
    participant Venv as .venv
    
    Shell->>Envrc: cd into repository + direnv allow
    
    Envrc->>Envrc: Check ~/.local/bin/mise exists
    alt mise not installed
        Envrc->>Mise: curl https://mise.run | sh
        Mise-->>Envrc: Installed to ~/.local/bin/mise
    end
    
    Envrc->>Mise: mise trust
    Mise->>MiseToml: Read configuration
    MiseToml-->>Mise: tools: python = "3.12"<br/>env: venv path = ".venv"
    
    Envrc->>Mise: mise install -qy
    Mise->>Mise: Download Python 3.12
    Mise->>Venv: Create virtual environment at .venv
    Venv-->>Mise: Virtual environment created
    
    Envrc->>Mise: mise direnv exec
    Mise->>Shell: Export VIRTUAL_ENV=.venv<br/>PATH=.venv/bin:$PATH
    Shell-->>Envrc: Environment activated
    
    Note over Shell,Venv: Python 3.12 venv now active
```

**Sources:**
- [OSWorld-main/.envrc:2-5]()
- [OSWorld-main/.mise.toml:1-6]()

## Understanding .mise.toml Configuration

The `.mise.toml` file defines the development environment configuration:

```toml
[tools]
python = "3.12"

[env]
_.python.venv = { path = ".venv", create = true }
```

| Configuration | Value | Description |
|---------------|-------|-------------|
| `[tools]` → `python` | `"3.12"` | Specifies Python 3.12 as the required version |
| `[env]` → `_.python.venv.path` | `".venv"` | Virtual environment location in repository root |
| `[env]` → `_.python.venv.create` | `true` | Automatically create venv if it doesn't exist |

The virtual environment is created at `.venv/` in the repository root and is automatically activated when you `cd` into the directory.

**Sources:**
- [OSWorld-main/.mise.toml:1-6]()

## Installing Dependencies

OSWorld provides multiple installation options depending on which inference backend you plan to use.

### Installation Options

**Option 1: vLLM Backend (Recommended for GPU inference)**
```bash
pip install -e .[test,vllm]
```

**Option 2: SGLang Backend (Alternative GPU inference)**
```bash
pip install -e .[test,sglang]
```

**Option 3: Test Dependencies Only**
```bash
pip install -e .[test]
```

The `[test]` extra includes testing dependencies. The `[vllm]` or `[sglang]` extras add inference backend support.

**Dependency Groups Diagram**

```mermaid
graph LR
    subgraph "Base Installation"
        BaseCmd["pip install -e ."]
        CoreDeps["Core Dependencies:<br/>desktop_env, evaluators,<br/>gymnasium, numpy, etc."]
    end
    
    subgraph "Test Extra"
        TestCmd["pip install -e .[test]"]
        TestDeps["Test Dependencies:<br/>pytest, pytest-xdist,<br/>coverage, etc."]
    end
    
    subgraph "vLLM Extra"
        VllmCmd["pip install -e .[test,vllm]"]
        VllmDeps["vLLM Dependencies:<br/>vllm, torch,<br/>transformers, etc."]
    end
    
    subgraph "SGLang Extra"
        SglCmd["pip install -e .[test,sglang]"]
        SglDeps["SGLang Dependencies:<br/>sglang, flashinfer,<br/>triton, etc."]
    end
    
    BaseCmd --> CoreDeps
    TestCmd --> CoreDeps
    TestCmd --> TestDeps
    VllmCmd --> CoreDeps
    VllmCmd --> TestDeps
    VllmCmd --> VllmDeps
    SglCmd --> CoreDeps
    SglCmd --> TestDeps
    SglCmd --> SglDeps
```

**Sources:**
- [CONTRIBUTING.md:22]()

## Setting Up Code Quality Tools

OSWorld uses `pre-commit` hooks to enforce code quality and consistency. The hooks run automatically before each commit.

### Installing pre-commit

```bash
pip install pre-commit
pre-commit install
```

### Available Hooks

The project uses these pre-commit hooks:

| Hook ID | Purpose | Auto-fix |
|---------|---------|----------|
| `ruff` | Python linting and formatting | Yes |
| `autogen-trainer-cfg` | Generate trainer configuration files | Yes |

### Running Hooks Manually

**Run on staged changes:**
```bash
pre-commit run
```

**Run on all files:**
```bash
pre-commit run --all-files
```

**Run specific hook:**
```bash
pre-commit run --all-files --show-diff-on-failure --color=always ruff
pre-commit run --all-files --show-diff-on-failure --color=always autogen-trainer-cfg
```

**Pre-commit Workflow Diagram**

```mermaid
graph TB
    Developer["Developer edits code"]
    GitAdd["git add files"]
    GitCommit["git commit"]
    
    subgraph "Pre-commit Hooks"
        RuffCheck["ruff hook:<br/>Check formatting/linting"]
        RuffFix["Auto-fix issues"]
        AutogenCheck["autogen-trainer-cfg hook:<br/>Generate config files"]
        AutogenFix["Auto-generate configs"]
    end
    
    CommitSuccess["Commit succeeds"]
    CommitFail["Commit blocked<br/>(review and fix)"]
    
    Developer --> GitAdd
    GitAdd --> GitCommit
    GitCommit --> RuffCheck
    
    RuffCheck -->|Issues found| RuffFix
    RuffFix -->|Re-stage files| GitAdd
    RuffCheck -->|No issues| AutogenCheck
    
    AutogenCheck -->|Files need generation| AutogenFix
    AutogenFix -->|Re-stage files| GitAdd
    AutogenCheck -->|All valid| CommitSuccess
    
    RuffFix -->|Cannot auto-fix| CommitFail
    AutogenFix -->|Generation errors| CommitFail
```

**Sources:**
- [CONTRIBUTING.md:24-39]()

## Verifying the Installation

After completing the setup, verify your environment is configured correctly:

### Check Python Version

```bash
python --version
# Expected output: Python 3.12.x
```

### Check Virtual Environment

```bash
which python
# Expected output: /path/to/Open-AgentRL/.venv/bin/python
```

### Verify mise Configuration

```bash
mise list
# Expected output showing Python 3.12 installed
```

### Test Import

```bash
python -c "import desktop_env; print('OSWorld imported successfully')"
```

### Run Pre-commit Check

```bash
pre-commit run --all-files
```

If all commands succeed without errors, your environment is correctly configured.

**Sources:**
- [OSWorld-main/.mise.toml:1-6]()
- [CONTRIBUTING.md:26-38]()

## Environment Activation

The environment automatically activates when you `cd` into the repository directory and deactivates when you leave.

### Manual Activation (if needed)

If `direnv` is not working, manually activate the virtual environment:

```bash
source .venv/bin/activate
```

### Deactivation

Simply leave the directory (if using direnv) or run:

```bash
deactivate
```

## Common Issues

### direnv Not Activating

**Symptom:** Environment doesn't load when entering directory

**Solution:**
1. Verify direnv is installed: `which direnv`
2. Check shell hook is added to `.bashrc` or `.zshrc`
3. Run `direnv allow` in the repository directory

### mise Installation Fails

**Symptom:** Error downloading mise

**Solution:**
1. Install mise manually: `curl https://mise.run | sh`
2. Ensure `~/.local/bin` is in your `PATH`
3. Run `mise install` manually

### Python 3.12 Not Installing

**Symptom:** mise cannot install Python 3.12

**Solution:**
1. Install Python build dependencies for your OS
2. Check mise logs: `mise doctor`
3. Manually specify Python installation: `mise install python@3.12`

### Pre-commit Hooks Failing

**Symptom:** Hooks fail with import errors

**Solution:**
1. Ensure you're in the virtual environment: `which python`
2. Reinstall pre-commit: `pip install --force-reinstall pre-commit`
3. Reinstall hooks: `pre-commit uninstall && pre-commit install`

**Sources:**
- [OSWorld-main/.envrc:1-6]()
- [CONTRIBUTING.md:26-38]()

## Next Steps

With your development environment configured, you can proceed to:

1. **Configure VM Providers** - See [VM Provider Configuration](#2.2) to set up VMware, VirtualBox, Docker, or AWS
2. **Run Your First Task** - See [Quick Start](#1.1) for a simple example
3. **Explore the Codebase** - Review [System Architecture](#1.2) to understand OSWorld's components
4. **Contribute** - See [Contributing Guidelines](#9.3) for development workflows

**Sources:**
- [CONTRIBUTING.md:1-90]()

---

# Page: VM Provider Configuration

# VM Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/README.md](OSWorld-main/README.md)

</details>



## Purpose and Scope

This document details how to configure different VM (Virtual Machine) providers for OSWorld. It covers the installation requirements, configuration steps, and provider-specific settings for VMware, VirtualBox, Docker, and AWS. For information about proxy configuration within VMs, see [Proxy Configuration](#2.3). For AWS-specific large-scale evaluation setup, see [AWS Host-Client Architecture](#6.4) and [AWS Public Evaluation](#7).

The provider system enables OSWorld to run on diverse infrastructure, from local desktop machines to cloud-based parallel evaluation clusters. Each provider implements a common interface that abstracts VM lifecycle operations (start, stop, snapshot reversion) while handling provider-specific details internally.

## Supported Providers Overview

OSWorld supports four primary VM providers, each suited to different deployment scenarios:

| Provider | Infrastructure Type | KVM Support | Parallel Execution | Best For |
|----------|-------------------|-------------|-------------------|----------|
| VMware Workstation Pro | Bare metal (Desktop/Laptop) | Native | Yes | Local development, Mac (via VMware Fusion) |
| VirtualBox | Bare metal (Desktop/Laptop) | Native | Limited | Free alternative to VMware |
| Docker | Virtualized servers | Optional | Yes | Cloud servers, CI/CD pipelines |
| AWS | Cloud infrastructure | EC2 | Yes | Large-scale parallel evaluation |

**Sources:** [OSWorld-main/README.md:42-103]()

## Provider Selection Decision Flow

```mermaid
graph TB
    Start["Deployment Environment"]
    
    Start --> InfraCheck{"Infrastructure Type?"}
    
    InfraCheck -->|"Bare Metal<br/>(Desktop/Laptop)"| BareMetal["Bare Metal Providers"]
    InfraCheck -->|"Virtualized Server<br/>(Cloud VM)"| Virtualized["Virtualized Providers"]
    InfraCheck -->|"Large-Scale Evaluation<br/>(Many tasks)"| Cloud["Cloud Providers"]
    
    BareMetal --> MacCheck{"macOS on<br/>Apple Silicon?"}
    MacCheck -->|Yes| VMFusion["VMware Fusion<br/>provider_name: vmware"]
    MacCheck -->|No| LicenseCheck{"VMware<br/>license?"}
    
    LicenseCheck -->|Yes| VMWare["VMware Workstation Pro<br/>provider_name: vmware"]
    LicenseCheck -->|No| VBox["VirtualBox<br/>provider_name: virtualbox"]
    
    Virtualized --> KVMCheck{"KVM support?<br/>egrep -c '(vmx|svm)'<br/>/proc/cpuinfo > 0"}
    KVMCheck -->|Yes| DockerKVM["Docker + KVM<br/>provider_name: docker<br/>(faster)"]
    KVMCheck -->|No| DockerNoKVM["Docker without KVM<br/>provider_name: docker<br/>(slower)"]
    
    Cloud --> AWS["AWS EC2<br/>provider_name: aws<br/>Host-Client architecture"]
    
    VMFusion --> Config["Provider Configuration"]
    VMWare --> Config
    VBox --> Config
    DockerKVM --> Config
    DockerNoKVM --> Config
    AWS --> Config
```

**Sources:** [OSWorld-main/README.md:43-103]()

## VMware Workstation Pro Configuration

### Installation Requirements

VMware Workstation Pro (or VMware Fusion for macOS) must be installed with the `vmrun` command-line utility properly configured in your system PATH.

**Installation verification:**
```bash
vmrun -T ws list
```

Successful installation displays currently running virtual machines. If the command is not found, you need to add VMware's installation directory to your PATH environment variable.

### Configuration Parameters

When initializing `DesktopEnv` with VMware:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `provider_name` | `"vmware"` | Specifies VMware provider |
| `path_to_vm` | Path to `.vmx` file | VM configuration file path (e.g., `"Ubuntu/Ubuntu.vmx"`) |
| `client_password` | VM password | Default: `"password"` for Ubuntu VMs |

**Example initialization:**
```python
from desktop_env import DesktopEnv

env = DesktopEnv(
    provider_name="vmware",
    path_to_vm="Ubuntu/Ubuntu.vmx",
    client_password="password"
)
```

### VM File Structure

VMware VMs consist of multiple files in a directory:

```
Ubuntu/
├── Ubuntu.vmx          # VM configuration file (required for path_to_vm)
├── Ubuntu.vmdk         # Virtual disk file
├── Ubuntu.nvram        # BIOS settings
└── Ubuntu.vmsd         # Snapshot metadata
```

The `.vmx` file is the primary configuration file that must be specified in `path_to_vm`.

**Sources:** [OSWorld-main/README.md:68-75](), [OSWorld-main/README.md:143-153]()

## VirtualBox Configuration

### Installation and Setup

VirtualBox provides a free alternative to VMware. Install VirtualBox and verify the `VBoxManage` command is available:

```bash
VBoxManage --version
```

### Configuration Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `provider_name` | `"virtualbox"` | Specifies VirtualBox provider |
| `path_to_vm` | VM name or UUID | VirtualBox VM identifier |
| `client_password` | VM password | Default: `"password"` |

### Limitations

- **Parallel execution**: Less robust than VMware
- **macOS on Apple Silicon**: Not supported (no VirtualBox for ARM Macs)
- **Snapshot performance**: May be slower than VMware

**Example usage:**
```python
env = DesktopEnv(
    provider_name="virtualbox",
    path_to_vm="OSWorld-Ubuntu",
    client_password="password"
)
```

**Sources:** [OSWorld-main/README.md:73-74]()

## Docker Provider Configuration

### KVM Support Detection

Docker provides containerized VM execution, with optional KVM hardware acceleration. Check KVM availability:

```bash
egrep -c '(vmx|svm)' /proc/cpuinfo
```

A return value greater than zero indicates KVM support. Without KVM, VMs run in software emulation mode (significantly slower).

**Note:** macOS hosts generally do not support KVM and should use VMware instead.

### Docker Installation

For systems with GUI support:
- [Install Docker Desktop on Linux](https://docs.docker.com/desktop/install/linux/)
- [Install Docker Desktop on Windows](https://docs.docker.com/desktop/install/windows-install/)

For headless servers:
- [Install Docker Engine](https://docs.docker.com/engine/install/)

### Configuration Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `provider_name` | `"docker"` | Specifies Docker provider |
| `os_type` | `"Ubuntu"` or `"Windows"` | Operating system of VM image |
| `client_password` | VM password | Default: `"password"` |

**Example usage:**
```python
env = DesktopEnv(
    provider_name="docker",
    os_type="Ubuntu",
    client_password="password"
)
```

### Container Cleanup

Docker containers may persist after abnormal termination. Clean up residual containers:

```bash
docker stop $(docker ps -q) && docker rm $(docker ps -a -q)
```

### Parallel Execution Example

```bash
python run_multienv.py \
    --provider_name docker \
    --os_type Ubuntu \
    --headless \
    --observation_type screenshot \
    --model gpt-4o \
    --num_envs 10 \
    --client_password password
```

**Sources:** [OSWorld-main/README.md:77-95](), [OSWorld-main/README.md:155-166]()

## AWS Provider Configuration

### Overview

The AWS provider uses a Host-Client architecture designed for large-scale parallel evaluation. This provider enables completing all 369 benchmark tasks in under one hour through parallelization.

### Architecture Components

```mermaid
graph TB
    subgraph "AWS Configuration"
        Config["Configuration Files"]
        Credentials["AWS Credentials"]
    end
    
    subgraph "Host Instance"
        HostEC2["EC2 Instance<br/>(t3.large or c4.8xlarge)"]
        HostConfig["config.yaml<br/>AWS_ACCESS_KEY_ID<br/>AWS_SECRET_ACCESS_KEY<br/>AWS_REGION<br/>AWS_SUBNET_ID"]
    end
    
    subgraph "Client Instances"
        AMI["Pre-configured AMI<br/>osworld.service<br/>HTTP Server :5000<br/>VNC :5910"]
        Client1["Client Instance 1"]
        Client2["Client Instance 2"]
        ClientN["Client Instance N"]
    end
    
    Config --> HostConfig
    Credentials --> HostConfig
    
    HostEC2 --> HostConfig
    HostEC2 -->|"Launches via<br/>boto3 EC2 API"| Client1
    HostEC2 -->|"Launches via<br/>boto3 EC2 API"| Client2
    HostEC2 -->|"Launches via<br/>boto3 EC2 API"| ClientN
    
    AMI -->|"Image for"| Client1
    AMI -->|"Image for"| Client2
    AMI -->|"Image for"| ClientN
    
    HostConfig -.->|"AWS_SUBNET_ID"| VPC["VPC Networking"]
    VPC --> Client1
    VPC --> Client2
    VPC --> ClientN
```

### Configuration Requirements

The AWS provider requires the following environment variables or configuration file settings:

| Variable | Description | Example |
|----------|-------------|---------|
| `AWS_ACCESS_KEY_ID` | AWS access key with EC2 permissions | `"AKIA..."` |
| `AWS_SECRET_ACCESS_KEY` | AWS secret access key | `"..."` |
| `AWS_REGION` | AWS region for instances | `"us-east-1"` |
| `AWS_SUBNET_ID` | VPC subnet ID for instance networking | `"subnet-..."` |
| `AWS_SECURITY_GROUP_ID` | Security group with ports 22,80,5000,5910,8006,8080,8081,9222 | `"sg-..."` |
| `AWS_AMI_ID` | Pre-configured AMI with OSWorld environment | `"ami-..."` |

### Detailed Setup

For comprehensive AWS setup instructions including:
- Creating and configuring AMIs
- Security group configuration
- Host-Client deployment
- Parallel evaluation execution

See [Public Evaluation Guideline](#7) and [AWS Host-Client Architecture](#6.4).

**Sources:** [OSWorld-main/README.md:97-101](), [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md]()

## Common Configuration Elements

### VM Credentials

All providers use standardized credentials for local/development environments:

| Provider | Default Username | Default Password | Production Password |
|----------|-----------------|------------------|---------------------|
| `vmware` | `user` | `password` | Custom |
| `virtualbox` | `user` | `password` | Custom |
| `docker` | `user` | `password` | Custom |
| `aws` | `user` | `osworld-public-evaluation` | Custom |

AWS uses a stronger default password (`osworld-public-evaluation`) to prevent attacks due to weak passwords in cloud environments.

**Important:** The `client_password` parameter must be provided to:
- Enable proxy configuration (requires sudo privileges)
- Allow agents to execute privileged commands
- Support tasks requiring authentication

### VM Services Configuration

All VMs run standard services on consistent ports:

| Service | Port | Purpose |
|---------|------|---------|
| HTTP Server | 5000 | Command execution via `PythonController` |
| Chrome DevTools Protocol | 9222 | Browser automation and inspection |
| VNC Server | 5910 | Visual monitoring and debugging |

These services are automatically configured during VM setup and must be accessible from the host machine.

**Sources:** [OSWorld-main/README.md:188-192]()

## Provider Abstraction Layer

### Code Architecture

```mermaid
graph TB
    subgraph "desktop_env.desktop_env.DesktopEnv"
        DesktopEnvClass["DesktopEnv Class<br/>__init__(provider_name, ...)"]
        ResetMethod["reset() method"]
        StepMethod["step() method"]
    end
    
    subgraph "Provider Selection Logic"
        ProviderFactory["Provider Factory<br/>if provider_name == 'vmware':<br/>    create VMwareProvider<br/>elif provider_name == 'virtualbox':<br/>    create VirtualBoxProvider<br/>elif provider_name == 'docker':<br/>    create DockerProvider<br/>elif provider_name == 'aws':<br/>    create AWSProvider"]
    end
    
    subgraph "Provider Implementations"
        VMwareProvider["desktop_env.providers.vmware<br/>VMwareProvider<br/>- start()<br/>- stop()<br/>- revert_snapshot()"]
        
        VirtualBoxProvider["desktop_env.providers.virtualbox<br/>VirtualBoxProvider<br/>- start()<br/>- stop()<br/>- revert_snapshot()"]
        
        DockerProvider["desktop_env.providers.docker<br/>DockerProvider<br/>- start()<br/>- stop()<br/>- revert_snapshot()"]
        
        AWSProvider["desktop_env.providers.aws<br/>AWSProvider<br/>- start()<br/>- stop()<br/>- revert_snapshot()"]
    end
    
    subgraph "Common Provider Interface"
        Interface["BaseProvider Interface<br/>start() -> None<br/>stop() -> None<br/>revert_snapshot(snapshot_name) -> None<br/>get_vm_ip() -> str"]
    end
    
    DesktopEnvClass -->|"Instantiates based on<br/>provider_name parameter"| ProviderFactory
    
    ProviderFactory -->|"Creates"| VMwareProvider
    ProviderFactory -->|"Creates"| VirtualBoxProvider
    ProviderFactory -->|"Creates"| DockerProvider
    ProviderFactory -->|"Creates"| AWSProvider
    
    VMwareProvider -->|"Implements"| Interface
    VirtualBoxProvider -->|"Implements"| Interface
    DockerProvider -->|"Implements"| Interface
    AWSProvider -->|"Implements"| Interface
    
    ResetMethod -->|"Calls"| Interface
    StepMethod -->|"Uses"| Interface
    
    VMwareProvider -.->|"Uses"| vmrun["vmrun CLI<br/>vmrun -T ws start<br/>vmrun -T ws stop<br/>vmrun -T ws revertToSnapshot"]
    
    VirtualBoxProvider -.->|"Uses"| VBoxManage["VBoxManage CLI<br/>VBoxManage startvm<br/>VBoxManage controlvm<br/>VBoxManage snapshot"]
    
    DockerProvider -.->|"Uses"| Docker["docker CLI<br/>docker run<br/>docker stop<br/>docker rm"]
    
    AWSProvider -.->|"Uses"| boto3["boto3 EC2 API<br/>ec2.run_instances()<br/>ec2.terminate_instances()<br/>ec2.create_image()"]
```

### Provider Lifecycle Operations

All providers implement these core lifecycle methods:

1. **`start()`**: Starts or resumes the VM instance
2. **`stop()`**: Stops or pauses the VM instance  
3. **`revert_snapshot(snapshot_name)`**: Reverts VM to a named snapshot (critical for task isolation)
4. **`get_vm_ip()`**: Returns the VM's IP address for network communication

The `DesktopEnv` class uses these methods through the common interface, enabling provider-agnostic code in the rest of the system. Provider-specific implementation details (CLI commands, API calls, container management) are encapsulated within each provider class.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py](), [OSWorld-main/README.md:39]()

## Configuration File Examples

### VMware Configuration in run.py

```python
env = DesktopEnv(
    provider_name="vmware",
    path_to_vm="Ubuntu/Ubuntu.vmx",
    action_space="pyautogui",
    require_a11y_tree=False,
    require_terminal=False,
    headless=True,
    client_password="password"
)
```

### Docker Configuration in run_multienv.py

```python
env = DesktopEnv(
    provider_name="docker",
    os_type="Ubuntu",
    action_space="pyautogui",
    require_a11y_tree=False,
    require_terminal=False,
    headless=True,
    client_password="password"
)
```

### AWS Configuration (Host-Client Mode)

The AWS provider configuration is typically set through environment variables on the host instance:

```bash
export AWS_ACCESS_KEY_ID="AKIA..."
export AWS_SECRET_ACCESS_KEY="..."
export AWS_REGION="us-east-1"
export AWS_SUBNET_ID="subnet-..."
export AWS_SECURITY_GROUP_ID="sg-..."
export AWS_AMI_ID="ami-..."
```

These are loaded by the AWS provider during initialization.

**Sources:** [OSWorld-main/README.md:142-166](), [OSWorld-main/desktop_env/providers/aws/AWS_GUIDELINE.md]()

## Troubleshooting Provider Configuration

### VMware Issues

**Problem:** `vmrun: command not found`
- **Solution:** Add VMware installation directory to PATH (typically `/Applications/VMware Fusion.app/Contents/Library` on macOS or `C:\Program Files (x86)\VMware\VMware Workstation` on Windows)

**Problem:** VM fails to start
- **Solution:** Verify `.vmx` file path is correct and VMware has sufficient licenses

### VirtualBox Issues

**Problem:** `VBoxManage: command not found`
- **Solution:** Add VirtualBox installation directory to PATH

**Problem:** Slow snapshot operations
- **Solution:** Consider switching to VMware for better performance, or ensure VT-x/AMD-V is enabled in BIOS

### Docker Issues

**Problem:** Slow VM performance without KVM
- **Solution:** Verify KVM support with `egrep -c '(vmx|svm)' /proc/cpuinfo`. If unsupported, consider bare metal providers or AWS

**Problem:** Residual containers consuming resources
- **Solution:** Run cleanup command: `docker stop $(docker ps -q) && docker rm $(docker ps -a -q)`

### AWS Issues

**Problem:** Cannot launch client instances
- **Solution:** Verify AWS credentials, subnet ID, and security group configuration. Ensure IAM permissions include `ec2:RunInstances`, `ec2:TerminateInstances`, `ec2:DescribeInstances`

**Problem:** Client instances cannot communicate with host
- **Solution:** Verify all instances are in same VPC subnet and security group allows required ports

**Sources:** [OSWorld-main/README.md:68-95](), [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md]()

---

# Page: Proxy Configuration

# Proxy Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/PROXY_GUIDELINE.md](OSWorld-main/PROXY_GUIDELINE.md)

</details>



## Purpose and Scope

This page explains how to configure proxy settings for OSWorld virtual machines to enable network access for tasks requiring internet connectivity. Proxy configuration is essential when operating behind network restrictions (such as GFW) or when tasks require specific geographic IP addresses.

For information about VM provider setup, see [VM Provider Configuration](#2.2). For AWS-specific proxy configuration with DataImpulse, see [AWS Public Evaluation](#7).

**Sources:** [OSWorld-main/PROXY_GUIDELINE.md:1-180]()

---

## Overview

OSWorld tasks may require internet access for operations such as web browsing, cloud file downloads, or API interactions. When the host machine uses proxy software to access the internet, the VMs must be configured to route their traffic through the host's proxy. This involves two configuration steps:

1. **Host Configuration**: Make the proxy software accessible from the VM network
2. **VM Configuration**: Configure the VM's network settings to use the host proxy

The configuration differs based on the VM's operating system (Ubuntu vs Windows) and can be applied via GUI or command-line methods.

**Sources:** [OSWorld-main/PROXY_GUIDELINE.md:5-19]()

---

## Proxy Network Architecture

```mermaid
graph TB
    subgraph "Host Machine"
        ProxyApp["Proxy Software<br/>(e.g., Clash, V2Ray)"]
        LocalAddr["127.0.0.1:1080<br/>(Local Loopback)"]
        VMNetCard["VMware Network Card<br/>(e.g., vmnet8)<br/>192.168.108.1:1080"]
        PortForward["Port Forwarding<br/>(socat/netsh/ncat)"]
        
        ProxyApp -->|"Default Listen"| LocalAddr
        ProxyApp -.->|"Reconfigure"| VMNetCard
        LocalAddr -->|"Alternative"| PortForward
        PortForward --> VMNetCard
    end
    
    subgraph "Virtual Machine Network"
        VMInstance["VM Instance<br/>(Ubuntu/Windows)<br/>192.168.108.130"]
        GSettings["gsettings<br/>(Ubuntu)"]
        WinProxy["Windows Proxy<br/>Settings"]
        ChromeBrowser["Chrome Browser<br/>--proxy-server"]
        
        VMInstance --> GSettings
        VMInstance --> WinProxy
        VMInstance --> ChromeBrowser
    end
    
    subgraph "Internet"
        WebServices["Web Services<br/>APIs, Downloads"]
    end
    
    VMNetCard -->|"Proxy Traffic"| VMInstance
    GSettings -->|"System-wide<br/>Proxy"| VMNetCard
    WinProxy -->|"System-wide<br/>Proxy"| VMNetCard
    ChromeBrowser -->|"Browser-specific<br/>Proxy"| VMNetCard
    
    ProxyApp -->|"Forward to"| WebServices
    
    VMInstance -.->|"Network Segment<br/>192.168.108.0/24"| VMNetCard
```

**Proxy Traffic Flow Architecture**

This diagram illustrates the complete proxy setup. The host's proxy software must listen on the VMware network card IP (not just `127.0.0.1`) to be accessible from VMs. VMs in the same network segment (e.g., `192.168.108.0/24`) route their traffic through this host IP. The VM's system proxy settings or Chrome-specific flags direct traffic to the host proxy, which then forwards requests to the internet.

**Sources:** [OSWorld-main/PROXY_GUIDELINE.md:10-32]()

---

## Host Proxy Configuration

### Network Segment Identification

The host proxy must listen on an IP address accessible from the VM network. VMware virtual machines typically use network adapters named `vmnetX` (e.g., `vmnet8`) with IP addresses in the same subnet as VM guest IPs.

**Identifying VM IP Address:**

```bash
# Run on host machine
# Change 'ws' to 'fusion' for VMware Fusion
vmrun -T ws getGuestIPAddress /path/to/vmx/file
# Example output: 192.168.108.130
```

**Identifying Host Network IPs:**

| Operating System | Command | Purpose |
|-----------------|---------|---------|
| Linux (Ubuntu) | `ip a` | Display all network interfaces and IPs |
| Windows | `ipconfig` | Display all network adapter configurations |

Look for the VMware network adapter IP in the same `/24` subnet as the VM. For example, if VM IP is `192.168.108.130`, the host IP might be `192.168.108.1`.

**Sources:** [OSWorld-main/PROXY_GUIDELINE.md:21-32]()

### Direct Listening Configuration

The simplest approach is to reconfigure your proxy software to listen on the VMware network card IP or `0.0.0.0` (all interfaces).

**Example Configuration:**

```
Listening Address: 0.0.0.0 or 192.168.108.1
Listening Port: 1080 (or your proxy port)
```

**Sources:** [OSWorld-main/PROXY_GUIDELINE.md:34-36]()

### Port Forwarding (Alternative)

If your proxy software cannot change its listening address, use port forwarding to redirect traffic from the VMware network IP to localhost.

#### Linux (Ubuntu) - Using socat

```bash
# Forward 192.168.108.1:1080 to 127.0.0.1:1080
socat TCP-LISTEN:1080,bind=192.168.108.1,fork TCP:127.0.0.1:1080
```

#### Windows - Using netsh (Requires Admin)

```bat
netsh interface portproxy add v4tov4 ^
  listenaddress=192.168.108.1 ^
  listenport=1080 ^
  connectaddress=127.0.0.1 ^
  connectport=1080
```

#### Windows - Using ncat (Non-Admin)

```bat
# Requires Nmap installation
ncat -k -l 192.168.108.1 1080 --sh-exec "ncat 127.0.0.1 1080"
```

**Sources:** [OSWorld-main/PROXY_GUIDELINE.md:38-60]()

---

## VM Proxy Configuration

### Ubuntu VM Configuration

#### GUI Method

```mermaid
graph LR
    Settings["System Settings"] --> Network["Network Settings"]
    Network --> ProxyOption["Network Proxy"]
    ProxyOption --> Manual["Manual Mode"]
    Manual --> Config["Configure:<br/>HTTP: host_ip:port<br/>HTTPS: host_ip:port<br/>SOCKS: host_ip:port"]
```

**Configuration Steps:**

1. Open **System Settings** from the top-right menu
2. Navigate to **Network** settings
3. Click on **Network Proxy**
4. Select **Manual** mode
5. Configure proxy servers:
   - HTTP Proxy: `192.168.108.1` Port: `1080`
   - HTTPS Proxy: `192.168.108.1` Port: `1080`
   - SOCKS Proxy: `192.168.108.1` Port: `1080`

**Sources:** [OSWorld-main/PROXY_GUIDELINE.md:66-82]()

#### Command-Line Method (gsettings)

OSWorld can configure Ubuntu VM proxies programmatically using `gsettings`:

```bash
# Run inside VM or via vmrun
gsettings set org.gnome.system.proxy mode 'manual'
gsettings set org.gnome.system.proxy.http host 'xxx.xxx.xxx.xxx'
gsettings set org.gnome.system.proxy.http port xxxx
gsettings set org.gnome.system.proxy.https host 'xxx.xxx.xxx.xxx'
gsettings set org.gnome.system.proxy.https port xxxx
gsettings set org.gnome.system.proxy.socks host 'xxx.xxx.xxx.xxx'
gsettings set org.gnome.system.proxy.socks port xxxx
```

**Remote Execution via vmrun:**

```bash
# Run on host machine
vmrun -T ws runProgramInGuest /path/to/vmx/file \
  /usr/bin/gsettings set org.gnome.system.proxy mode 'manual'
```

This approach is useful for automated setup in the `SetupController` or during VM initialization without requiring VNC access.

**Sources:** [OSWorld-main/PROXY_GUIDELINE.md:84-107]()

### Windows VM Configuration

#### GUI Method

```mermaid
graph LR
    Settings["Windows Settings"] --> NetInternet["Network & Internet"]
    NetInternet --> Proxy["Proxy"]
    Proxy --> Toggle["Use a proxy server:<br/>ON"]
    Toggle --> Config["Configure:<br/>Address: host_ip<br/>Port: port"]
    Config --> Save["Save"]
```

**Configuration Steps:**

1. Open **Windows Settings**
2. Navigate to **Network & Internet**
3. Click on **Proxy**
4. Toggle **Use a proxy server** to **ON**
5. Enter proxy configuration:
   - Address: `192.168.108.1`
   - Port: `1080`
6. Click **Save**

**Note:** Windows only supports HTTP proxy configuration through this interface.

**Sources:** [OSWorld-main/PROXY_GUIDELINE.md:109-130]()

---

## Snapshot Management After Proxy Setup

```mermaid
sequenceDiagram
    participant User
    participant Host as "Host Machine"
    participant VM as "Virtual Machine"
    participant Snapshot as "Snapshot Storage"
    
    User->>VM: Configure proxy settings
    VM-->>User: Proxy configured
    User->>Host: Create new snapshot
    Host->>VM: Capture VM state
    VM-->>Host: State captured
    Host->>Snapshot: Save snapshot with proxy config
    
    Note over User,Snapshot: Update snapshot_name in code
    
    User->>Host: Start experiment
    Host->>Snapshot: Revert to proxy-enabled snapshot
    Snapshot-->>VM: Restore with proxy
    VM-->>Host: Ready with proxy
```

**Creating Snapshot After Proxy Configuration**

After configuring proxy settings, you must create a new snapshot to preserve this configuration for future task executions:

```bash
# Create snapshot using vmrun
vmrun -T ws snapshot /path/to/vmx/file snapshot_name
```

**Updating Snapshot Reference in Code:**

The default snapshot name must be updated in the DesktopEnv configuration:

```python
# Modify in desktop_env/envs/desktop_env.py, line 50
snapshot_name: str = "snapshot_name",  # Replace with your new snapshot name
```

Without creating a new snapshot, the proxy configuration will be lost when the VM reverts to the previous snapshot during `DesktopEnv.reset()`.

**Sources:** [OSWorld-main/PROXY_GUIDELINE.md:156-169]()

---

## Chrome Browser Proxy Integration

```mermaid
graph TB
    subgraph "Task Configuration Files"
        TaskJSON["Task JSON Files<br/>(evaluation_examples/)"]
        SetupConfig["setup_config"]
        ChromeCommand["command array"]
    end
    
    subgraph "Chrome Startup Parameters"
        BaseParams["--remote-debugging-port=1337"]
        ProxyParam["--proxy-server=host_IP:port"]
        FinalCommand["google-chrome<br/>--remote-debugging-port=1337<br/>--proxy-server=192.168.108.1:1080"]
    end
    
    subgraph "Execution"
        SetupController["SetupController"]
        PythonController["PythonController"]
        ChromeProcess["Chrome Browser Process"]
    end
    
    TaskJSON --> SetupConfig
    SetupConfig --> ChromeCommand
    ChromeCommand --> BaseParams
    ChromeCommand --> ProxyParam
    
    BaseParams --> FinalCommand
    ProxyParam --> FinalCommand
    
    SetupController --> PythonController
    PythonController -->|"Execute command"| ChromeProcess
    FinalCommand -->|"Launch with"| ChromeProcess
```

**Modifying Chrome Startup Commands**

Even with system-wide proxy settings, Chrome browser instances launched by OSWorld may need explicit proxy configuration. This is controlled through Chrome's `--proxy-server` command-line flag.

### Locating Chrome Startup Commands

Search for `"--remote-debugging-port=1337"` across the codebase to find all Chrome startup command definitions. These typically appear in task JSON files within `evaluation_examples/`.

**Example Modification:**

```json
// Before
{
  "command": ["google-chrome", "--remote-debugging-port=1337"]
}

// After
{
  "command": [
    "google-chrome",
    "--remote-debugging-port=1337",
    "--proxy-server=192.168.108.1:1080"
  ]
}
```

### Where Chrome Commands Appear

| Location | Purpose |
|----------|---------|
| Task JSON files (`evaluation_examples/`) | Per-task Chrome launch configurations |
| `SetupController` | Environment setup scripts that launch Chrome |
| Evaluator getter functions | Chrome instances for state inspection |

**Sources:** [OSWorld-main/PROXY_GUIDELINE.md:171-180]()

---

## Proxy Configuration Workflow

```mermaid
graph TB
    Start["Start Proxy<br/>Configuration"]
    
    CheckProxy{"Proxy software<br/>available?"}
    ConfigHost["Configure host proxy<br/>listening address"]
    PortForward["Setup port<br/>forwarding"]
    
    CheckOS{"VM OS?"}
    UbuntuGUI["Configure Ubuntu<br/>proxy via GUI"]
    UbuntuCLI["Configure Ubuntu<br/>proxy via gsettings"]
    WindowsGUI["Configure Windows<br/>proxy via GUI"]
    
    VerifyProxy["Test proxy in VM<br/>(open browser)"]
    ProxyWorks{"Proxy<br/>working?"}
    
    CreateSnapshot["Create new VM<br/>snapshot"]
    UpdateCode["Update snapshot_name<br/>in desktop_env.py"]
    UpdateChrome["Update Chrome commands<br/>in task configs"]
    
    Complete["Proxy configuration<br/>complete"]
    
    Start --> CheckProxy
    CheckProxy -->|"Can change<br/>listen address"| ConfigHost
    CheckProxy -->|"Cannot change"| PortForward
    
    ConfigHost --> CheckOS
    PortForward --> CheckOS
    
    CheckOS -->|"Ubuntu"| UbuntuGUI
    CheckOS -->|"Ubuntu<br/>(automated)"| UbuntuCLI
    CheckOS -->|"Windows"| WindowsGUI
    
    UbuntuGUI --> VerifyProxy
    UbuntuCLI --> VerifyProxy
    WindowsGUI --> VerifyProxy
    
    VerifyProxy --> ProxyWorks
    ProxyWorks -->|"No"| CheckOS
    ProxyWorks -->|"Yes"| CreateSnapshot
    
    CreateSnapshot --> UpdateCode
    UpdateCode --> UpdateChrome
    UpdateChrome --> Complete
```

**Complete Proxy Configuration Workflow**

This flowchart summarizes the complete proxy configuration process from host setup through VM configuration to code updates.

**Sources:** [OSWorld-main/PROXY_GUIDELINE.md:1-180]()

---

## Integration with OSWorld Components

### DesktopEnv Integration

The `DesktopEnv` class uses snapshots during `reset()` operations. The proxy configuration must be captured in the snapshot specified by the `snapshot_name` parameter:

**Configuration Location:** [desktop_env/envs/desktop_env.py:50]()

```python
snapshot_name: str = "your_proxy_snapshot_name"
```

### SetupController Integration

The `SetupController` performs task-specific environment setup, including network-dependent operations like file downloads. Proxy configuration ensures these operations succeed:

**Related Code:** [desktop_env/controllers/setup.py]()

### Task Execution Flow

```mermaid
sequenceDiagram
    participant Agent
    participant DesktopEnv
    participant VM as "VM with Proxy"
    participant Internet
    
    Agent->>DesktopEnv: reset(task_config)
    DesktopEnv->>VM: Revert to proxy-enabled snapshot
    VM-->>DesktopEnv: Ready
    
    DesktopEnv->>VM: Execute setup (download files)
    VM->>Internet: HTTP request via proxy
    Internet-->>VM: Files downloaded
    
    loop Task Execution
        Agent->>DesktopEnv: step(action)
        DesktopEnv->>VM: Execute action
        alt Network action (web browsing)
            VM->>Internet: Request via proxy
            Internet-->>VM: Response
        end
        VM-->>DesktopEnv: Observation
        DesktopEnv-->>Agent: obs, reward, done, info
    end
```

**Proxy-Enabled Task Execution**

This sequence shows how proxy configuration enables network-dependent tasks throughout the OSWorld execution pipeline.

**Sources:** [OSWorld-main/PROXY_GUIDELINE.md:1-180]()

---

## Verification and Testing

### Testing Proxy Connectivity

After configuring the proxy in the VM:

1. **Open Chrome in the VM**
   - Navigate to `https://www.google.com` or another blocked site
   - Verify the page loads successfully

2. **Check IP Address**
   - Visit `https://whatismyipaddress.com`
   - Verify the displayed IP matches your proxy's exit IP

3. **Test from Command Line**
   - In Ubuntu VM: `curl https://www.google.com`
   - Should return HTML content if proxy is working

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Connection timeout | Proxy not listening on VMnet IP | Reconfigure proxy listening address or setup port forwarding |
| Wrong IP displayed | System proxy not used by Chrome | Add `--proxy-server` flag to Chrome command |
| Proxy works in Chrome, fails elsewhere | Only Chrome configured | Configure system-wide proxy via `gsettings` or Windows settings |
| Configuration lost after reset | No snapshot created | Create and specify new snapshot in code |

**Sources:** [OSWorld-main/PROXY_GUIDELINE.md:82-130]()

---

## Summary

Proxy configuration for OSWorld VMs involves three key components:

1. **Host Configuration**: Make proxy accessible from VM network segment via direct listening or port forwarding
2. **VM Configuration**: Configure system-wide proxy (Ubuntu: `gsettings`, Windows: GUI) and Chrome-specific proxy flags
3. **Persistence**: Capture configuration in a snapshot and update references in code

After configuration, network-dependent tasks (web browsing, file downloads, API calls) will route through the proxy, enabling OSWorld to operate behind network restrictions or with specific geographic IP requirements.

**Sources:** [OSWorld-main/PROXY_GUIDELINE.md:1-180]()

---

# Page: Google Account Setup

# Google Account Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/ACCOUNT_GUIDELINE.md](OSWorld-main/ACCOUNT_GUIDELINE.md)

</details>



This document guides users through setting up Google accounts and OAuth2.0 credentials required for executing OSWorld tasks that interact with Google services and Google Drive. 

This setup is necessary for tasks that simulate real user interactions with Google applications in the virtual machine. For information about large-scale AWS deployments that also require Google credentials, see [AWS Public Evaluation](#7).

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:1-194]()

## Overview

### Why Google Accounts Are Required

OSWorld includes benchmark tasks that require interaction with Google services, specifically:
- Google Chrome browser login and synchronization
- Google Drive file operations (upload, download, sharing)
- Google account authentication flows

Due to the nature of these tasks, OSWorld requires real Google accounts with properly configured OAuth2.0 credentials. The system does not provide shared public test accounts to prevent:
- Environment reset conflicts from simultaneous usage
- Result evaluation inconsistencies
- Account lockouts from Google's security mechanisms

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:1-5]()

### Required Components

The complete Google account setup consists of three main components:

| Component | Purpose | File Location |
|-----------|---------|---------------|
| Google Account | Login credentials for Chrome browser | `evaluation_examples/settings/google/settings.json` |
| OAuth2.0 Client Secrets | Application credentials for API access | `evaluation_examples/settings/googledrive/client_secrets.json` |
| OAuth2.0 Credentials | User authorization tokens | `evaluation_examples/settings/googledrive/credentials.json` |

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:27-107]()

## Authentication Architecture

```mermaid
graph TB
    subgraph "OSWorld Task Execution"
        TaskConfig["Task Configuration<br/>evaluation_examples/examples/"]
        SetupController["SetupController<br/>desktop_env/controllers/setup.py"]
    end
    
    subgraph "Google Account Credentials"
        GoogleSettings["settings.json<br/>email + password"]
        ClientSecrets["client_secrets.json<br/>OAuth client ID + secret"]
        Credentials["credentials.json<br/>access + refresh tokens"]
    end
    
    subgraph "Google Services"
        ChromeBrowser["Chrome Browser Login"]
        GoogleDriveAPI["Google Drive API<br/>drive.googleapis.com"]
        OAuthConsent["OAuth Consent Screen"]
    end
    
    subgraph "Virtual Machine"
        VM["VM Instance<br/>HTTP Server :5000"]
        ChromeProcess["Chrome Process<br/>CDP :9222"]
    end
    
    TaskConfig -->|"Requires google/googledrive"| SetupController
    SetupController -->|"Reads credentials"| GoogleSettings
    SetupController -->|"Reads client secrets"| ClientSecrets
    SetupController -->|"Reads/generates tokens"| Credentials
    
    GoogleSettings -->|"Automated login"| ChromeBrowser
    ClientSecrets -->|"App authentication"| OAuthConsent
    Credentials -->|"API authorization"| GoogleDriveAPI
    
    SetupController -->|"Configures in"| VM
    ChromeBrowser -->|"Runs in"| ChromeProcess
    GoogleDriveAPI -->|"Accessed from"| VM
```

**Diagram:** Google Account Authentication Flow in OSWorld

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:27-115](), [OSWorld-main/desktop_env/controllers/setup.py]()

## Google Account Registration

### Creating a Test Account

OSWorld requires a dedicated blank Google account for testing purposes. Using an existing personal account is strongly discouraged to avoid workspace contamination.

**Registration requirements:**
1. No recovery email or phone number required
2. Ignore all security recommendations during setup
3. **Critical:** Disable 2-Step Verification to prevent phone verification prompts during automated login

### Disabling 2-Step Verification

Navigate to [Google Account Security Settings](https://myaccount.google.com/security) and turn off 2-Step Verification:

```
Settings → Security → 2-Step Verification → Turn off
```

This step is essential because the automated environment setup cannot handle phone verification code requests during Chrome login within the virtual machine.

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:14-25]()

### Configuring Account Credentials

After creating the account, configure the credentials file:

1. Copy template file:
   ```bash
   cp evaluation_examples/settings/google/settings.json.template \
      evaluation_examples/settings/google/settings.json
   ```

2. Edit `settings.json` with your credentials:
   ```json
   {
       "email": "your_google_account@gmail.com",
       "password": "your_google_account_password"
   }
   ```

This file is used by `SetupController` to perform automated Chrome browser login during task environment setup.

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:27-35]()

## Google Cloud Project Setup

### Creating the Project

Google Drive API access requires a Google Cloud Platform (GCP) project:

1. Navigate to [Google Cloud Project Creation](https://console.cloud.google.com/projectcreate)
2. Create a new project with any descriptive name
3. Note the project name/ID for subsequent steps

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:37-40]()

### Enabling Google Drive API

After project creation, enable the Google Drive API:

1. Visit [Google Drive API Console](https://console.cloud.google.com/apis/library/drive.googleapis.com)
2. Select your created project
3. Click "ENABLE" button
4. Wait for API activation (typically instantaneous)

The API enables programmatic access to Google Drive from within the virtual machine during task execution.

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:41-46]()

## OAuth2.0 Configuration

### OAuth Consent Screen Setup

```mermaid
flowchart TD
    Start["Navigate to OAuth consent screen"]
    UserType["Select User Type: External"]
    AppInfo["Configure App Information"]
    DevInfo["Configure Developer Information"]
    Scopes["Configure Scopes (leave blank)"]
    TestUsers["Add Test Users"]
    Publish["Publish App"]
    Complete["OAuth Consent Screen Ready"]
    
    Start --> UserType
    UserType --> AppInfo
    AppInfo --> DevInfo
    DevInfo --> Scopes
    Scopes --> TestUsers
    TestUsers --> Publish
    Publish --> Complete
    
    AppInfo -.->|"Required"| AppName["App name (any)"]
    AppInfo -.->|"Required"| SupportEmail["User support email<br/>(your Gmail)"]
    
    DevInfo -.->|"Required"| DevEmail["Developer email<br/>(your Gmail)"]
    
    TestUsers -.->|"Required"| TestEmail["Add your Gmail account"]
    
    Publish -.->|"Extends token lifetime"| TokenLifetime["Refresh token valid indefinitely<br/>(vs 7 days for unpublished apps)"]
```

**Diagram:** OAuth Consent Screen Configuration Flow

Navigate to [OAuth Consent Screen](https://console.cloud.google.com/apis/credentials/consent) and configure:

1. **User Type:** Select "External" and click "Create"
2. **App Information:**
   - App name: Any descriptive name (e.g., "DataAccess")
   - User support email: Your Gmail account
3. **Developer Information:**
   - Contact email: Your Gmail account
   - Leave other fields blank
4. **Scopes:** Leave blank and continue
5. **Test Users:** Click "+ ADD USERS" and add your Gmail account
6. **Publish App:** Critical step to extend refresh token lifetime beyond 7 days

**Important:** Publishing the app ensures the OAuth2.0 refresh token remains valid indefinitely. Unpublished apps have tokens that expire after 7 days, requiring re-authorization.

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:48-79]()

### Creating OAuth2.0 Client Credentials

Navigate to [Credentials Page](https://console.cloud.google.com/apis/credentials):

1. Click "CREATE CREDENTIALS" → "OAuth client ID"
2. Application type: Select "Desktop app"
3. Name: Any descriptive name
4. Click "CREATE"
5. Download the generated JSON file

The downloaded file (named like `client_secret_xxxxx.json`) contains the OAuth client ID and secret needed for API authentication.

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:82-95]()

## File Structure and Placement

### Credential File Organization

```mermaid
graph TB
    subgraph "OSWorld Repository Root"
        EvalExamples["evaluation_examples/"]
    end
    
    subgraph "Settings Directory"
        Settings["settings/"]
    end
    
    subgraph "Google Settings"
        GoogleDir["google/"]
        SettingsJSON["settings.json<br/>(email + password)"]
        SettingsTemplate["settings.json.template<br/>(template file)"]
    end
    
    subgraph "Google Drive Settings"
        GDriveDir["googledrive/"]
        ClientSecrets["client_secrets.json<br/>(OAuth client ID + secret)"]
        Credentials["credentials.json<br/>(access + refresh tokens)"]
        SettingsYML["settings.yml<br/>(configuration)"]
    end
    
    EvalExamples --> Settings
    Settings --> GoogleDir
    Settings --> GDriveDir
    
    GoogleDir --> SettingsJSON
    GoogleDir --> SettingsTemplate
    
    GDriveDir --> ClientSecrets
    GDriveDir --> Credentials
    GDriveDir --> SettingsYML
    
    SettingsJSON -.->|"Used by"| SetupController["SetupController<br/>Chrome login"]
    ClientSecrets -.->|"Used by"| OAuthFlow["OAuth Flow<br/>Initial authorization"]
    Credentials -.->|"Used by"| DriveAPI["Google Drive API<br/>Task execution"]
```

**Diagram:** Credential File Structure and Usage

Place credential files in the following locations:

```
evaluation_examples/
├── settings/
│   ├── google/
│   │   ├── settings.json              # Email + password (created from template)
│   │   └── settings.json.template     # Template file (provided)
│   └── googledrive/
│       ├── client_secrets.json        # OAuth client credentials (downloaded from GCP)
│       ├── credentials.json           # OAuth tokens (auto-generated or manual)
│       └── settings.yml               # Configuration file (provided)
```

**File descriptions:**

| File | Source | Content | Purpose |
|------|--------|---------|---------|
| `settings.json` | User-created from template | Email and password | Chrome browser automated login |
| `client_secrets.json` | Downloaded from GCP console | OAuth client ID and secret | OAuth2.0 application credentials |
| `credentials.json` | Auto-generated or manual | Access and refresh tokens | Authorized API access tokens |

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:96-107]()

## First-Time Authorization Flow

### Interactive Authorization

During the first execution of a Google Drive task, OSWorld initiates an OAuth2.0 authorization flow:

```mermaid
sequenceDiagram
    participant Task as Task Execution
    participant Setup as SetupController
    participant OAuth as OAuth Flow
    participant Browser as Local Browser
    participant Google as Google OAuth Server
    participant VM as Virtual Machine
    
    Task->>Setup: Initialize Google Drive task
    Setup->>OAuth: Check for credentials.json
    OAuth-->>Setup: Not found
    Setup->>OAuth: Start authorization flow
    OAuth->>Browser: Open authorization URL
    Browser->>Google: Navigate to consent screen
    
    Note over Browser,Google: User manually authorizes in unsafe mode
    
    Google-->>Browser: Authorization code
    Browser->>OAuth: Return authorization code
    OAuth->>Google: Exchange code for tokens
    Google-->>OAuth: Access + refresh tokens
    OAuth->>Setup: Save to credentials.json
    Setup->>VM: Configure task with credentials
    VM-->>Task: Task ready
```

**Diagram:** First-Time OAuth2.0 Authorization Sequence

**Authorization steps:**

1. OSWorld displays an authorization URL in the console
2. Open the URL in a browser
3. **Important:** Click "Advanced" → "Go to [App Name] (unsafe)" to bypass the unverified app warning
4. Log in with the Gmail account specified in `settings.json`
5. Review and accept the requested permissions
6. Wait for the "The authentication flow has completed." message

After successful authorization, the `credentials.json` file is automatically created and contains the access and refresh tokens for subsequent task executions.

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:109-114]()

### Token Refresh Mechanism

The generated `credentials.json` contains:
- **Access Token:** Short-lived token for immediate API requests (expires in 1 hour)
- **Refresh Token:** Long-lived token for obtaining new access tokens (valid indefinitely if app is published)

OSWorld automatically handles token refresh during task execution when the access token expires.

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:75]()

## Public Evaluation Setup

### Pre-Authorization for AWS Deployments

When using AWS public evaluation infrastructure (see [AWS Public Evaluation](#7)), interactive authorization cannot be performed on headless EC2 instances. Instead, generate `credentials.json` locally and upload it to the AWS host.

```mermaid
flowchart LR
    subgraph "Local Machine"
        Script["Authorization Script<br/>Python + google-auth-oauthlib"]
        Browser["Browser Window<br/>OAuth consent"]
        LocalCreds["credentials.json<br/>(generated)"]
    end
    
    subgraph "AWS Host Instance"
        HostDir["OSWorld/evaluation_examples/<br/>settings/googledrive/"]
        HostCreds["credentials.json<br/>(uploaded)"]
    end
    
    subgraph "AWS Client Instances"
        Client1["Client 1<br/>Executes tasks"]
        Client2["Client 2<br/>Executes tasks"]
    end
    
    Script -->|"Opens"| Browser
    Browser -->|"Authorizes"| Script
    Script -->|"Generates"| LocalCreds
    LocalCreds -->|"SCP/Upload"| HostDir
    HostDir --> HostCreds
    HostCreds -.->|"Distributed to"| Client1
    HostCreds -.->|"Distributed to"| Client2
```

**Diagram:** Pre-Authorization Flow for AWS Public Evaluation

### Generating Credentials Locally

Run this Python script on your local machine (requires `google-auth-oauthlib` and `google-auth`):

```python
from google_auth_oauthlib.flow import InstalledAppFlow
import json

SCOPES = ['https://www.googleapis.com/auth/drive']

flow = InstalledAppFlow.from_client_secrets_file(
    'client_secrets.json',
    scopes=SCOPES
)

credentials = flow.run_local_server(port=0)

with open('credentials.json', 'w') as f:
    f.write(credentials.to_json())

print("OAuth2 credentials have been saved to credentials.json.")
```

The script:
1. Opens a browser window for interactive authorization
2. Requests Google Drive API access scope
3. Saves the resulting tokens to `credentials.json`

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:117-146]()

### Uploading to AWS Host

Transfer the generated `credentials.json` to the AWS host instance:

```bash
scp credentials.json user@aws-host-ip:OSWorld/evaluation_examples/settings/googledrive/
```

The AWS host distributes this file to all client instances during task execution setup.

**Final directory structure on AWS host:**

```
evaluation_examples/
├── settings/
│   ├── google/
│   │   ├── settings.json
│   │   └── settings.json.template
│   └── googledrive/
│       ├── client_secrets.json
│       ├── credentials.json        # Pre-generated locally
│       └── settings.yml
```

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:148-169]()

## Troubleshooting Common Issues

### Phone Verification Code Required

**Symptom:** Google requests phone number and verification code during VM login.

```mermaid
flowchart TD
    Login["VM attempts Chrome login"]
    Check{Google detects<br/>new device/IP?}
    PhonePrompt["Phone verification prompt"]
    EnterPhone["Enter any phone number"]
    EnterCode["Enter verification code"]
    Remember["Google remembers device"]
    Success["Login successful"]
    Restart["Restart task"]
    
    Login --> Check
    Check -->|"Yes (first time)"| PhonePrompt
    Check -->|"No (remembered)"| Success
    PhonePrompt --> EnterPhone
    EnterPhone --> EnterCode
    EnterCode --> Remember
    Remember --> Success
    Success --> Restart
```

**Diagram:** Phone Verification Resolution Flow

**Cause:** Google detects login from new IP address or device, typically on first usage.

**Resolution:**
1. When prompted, enter any valid phone number
2. Receive and enter the verification code
3. Google should remember this device/IP for future logins
4. Restart the task execution

**Note:** This works because 2-Step Verification is disabled and no recovery phone is configured.

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:176-184]()

### Identity Verification Lockout

**Symptom:** Google displays identity verification page without phone verification option.

**Cause:** Frequent IP or device changes trigger Google's security mechanisms, marking the account as potentially compromised.

**Resolution:**
1. Log in from the device where the account was originally registered
2. Reset the account password
3. Update the password in `evaluation_examples/settings/google/settings.json`
4. Avoid frequent IP/device changes

**Prevention recommendations:**
- Use consistent VM provider and network configuration
- Minimize environment resets that change apparent device fingerprints
- Consider using proxy configuration for stable IP addresses (see [Proxy Configuration](#2.3))

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:186-194]()

### Token Expiration Issues

**Symptom:** Google Drive API tasks fail with authentication errors after 7 days.

**Cause:** OAuth app is not published, limiting refresh token lifetime to 7 days.

**Resolution:**
1. Navigate to [OAuth Consent Screen](https://console.cloud.google.com/apis/credentials/consent)
2. Click "PUBLISH APP" button
3. Re-run the authorization flow to generate new `credentials.json`
4. Future tokens will have indefinite lifetime

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:75-79]()

## Security Considerations

### Account Isolation

**Why dedicated accounts are required:**
- Environment reset operations may clear browser state and cached data
- Parallel task execution can cause synchronization conflicts
- Task evaluation compares against expected states that assume clean environments
- Personal Google accounts may contain data that interferes with benchmark tasks

### Credential Storage

**Security practices:**
- Store `settings.json` and `client_secrets.json` in `.gitignore`
- Never commit credential files to version control
- Use separate credentials for development vs. production evaluation
- Rotate credentials if exposed or compromised

### Network Security

Google may flag accounts for:
- Rapid IP address changes
- Login patterns inconsistent with typical usage
- Automated browser interactions

Consider using stable proxy configuration (see [Proxy Configuration](#2.3)) to reduce account lockout risk.

**Sources:** [OSWorld-main/ACCOUNT_GUIDELINE.md:1-194]()

---

# Page: Desktop Environment

# Desktop Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/desktop_env/__init__.py](OSWorld-main/desktop_env/__init__.py)
- [OSWorld-main/desktop_env/desktop_env.py](OSWorld-main/desktop_env/desktop_env.py)

</details>



The Desktop Environment is the core system that provides a Gymnasium-compatible interface for desktop automation tasks in OSWorld. It abstracts the complexity of VM management, action execution, and task evaluation into a unified environment that agents can interact with using standard reinforcement learning APIs.

For detailed information about specific aspects of the Desktop Environment:
- For the gym-compatible API methods and configuration options, see [DesktopEnv Interface](#3.1)
- For available actions agents can perform, see [Action Space](#3.2)
- For command execution and environment setup, see [Controllers](#3.3)
- For observation data structures, see [Observation Types](#3.4)

## System Purpose

The DesktopEnv class ([desktop_env/desktop_env.py:95-495]()) serves as the primary interface between agents and virtual machine environments. It provides:

- **Gym Interface**: Standard `reset()`, `step()`, `evaluate()`, `close()`, and `render()` methods
- **VM Abstraction**: Provider-agnostic control of VMware, VirtualBox, Docker, and AWS instances
- **Task Management**: Automated environment setup, file downloads, and configuration
- **Evaluation System**: Flexible metric-based assessment of task completion

**Sources**: [desktop_env/desktop_env.py:95-131]()

## DesktopEnv Class Structure

The following diagram shows the main components and methods of the DesktopEnv class:

```mermaid
classDiagram
    class DesktopEnv {
        +String provider_name
        +String path_to_vm
        +String snapshot_name
        +String action_space
        +PythonController controller
        +SetupController setup_controller
        +VMProvider provider
        +VMManager manager
        
        +reset(task_config) Dict
        +step(action, pause) Tuple
        +evaluate() float
        +close() void
        +render(mode) array
        
        -_start_emulator() void
        -_revert_to_snapshot() void
        -_get_obs() Dict
        -_set_task_info(task_config) void
        -_set_evaluator_info(task_config) void
    }
    
    class PythonController {
        +execute_action(action)
        +execute_python_command(command)
        +get_screenshot()
        +get_accessibility_tree()
        +get_terminal_output()
    }
    
    class SetupController {
        +setup(config, use_proxy)
        +reset_cache_dir(cache_dir)
        -_proxy_setup(password)
    }
    
    class VMProvider {
        +start_emulator(path, headless, os_type)
        +stop_emulator(path)
        +revert_to_snapshot(path, snapshot)
        +get_ip_address(path)
    }
    
    class VMManager {
        +get_vm_path(os_type, region, screen_size)
        +add_vm(path, region)
        +delete_vm(path, region)
        +occupy_vm(path, pid, region)
    }
    
    DesktopEnv --> PythonController
    DesktopEnv --> SetupController
    DesktopEnv --> VMProvider
    DesktopEnv --> VMManager
```

**Sources**: [desktop_env/desktop_env.py:95-495]()

## Initialization Flow

The initialization process establishes connections to the VM and sets up controllers:

```mermaid
sequenceDiagram
    participant User
    participant DesktopEnv
    participant create_vm_manager_and_provider
    participant VMProvider
    participant VM
    participant PythonController
    participant SetupController
    
    User->>DesktopEnv: __init__(provider_name, path_to_vm, ...)
    DesktopEnv->>create_vm_manager_and_provider: create_vm_manager_and_provider(provider_name, region, use_proxy=False)
    create_vm_manager_and_provider-->>DesktopEnv: manager, provider
    
    DesktopEnv->>DesktopEnv: _start_emulator()
    DesktopEnv->>VMProvider: start_emulator(path_to_vm, headless, os_type)
    VMProvider->>VM: Power on VM
    VM-->>VMProvider: VM running
    
    DesktopEnv->>VMProvider: get_ip_address(path_to_vm)
    VMProvider-->>DesktopEnv: vm_ip:server_port:chromium_port:vnc_port:vlc_port
    
    DesktopEnv->>PythonController: new(vm_ip, server_port)
    PythonController-->>DesktopEnv: controller
    
    DesktopEnv->>SetupController: new(vm_ip, server_port, chromium_port, ...)
    SetupController-->>DesktopEnv: setup_controller
    
    DesktopEnv-->>User: DesktopEnv instance
```

**Sources**: [desktop_env/desktop_env.py:99-221]()

## Configuration Parameters

The DesktopEnv class accepts multiple configuration parameters during initialization:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `provider_name` | str | `"vmware"` | VM provider: `"vmware"`, `"virtualbox"`, `"docker"`, `"aws"` |
| `region` | str | None | Cloud region for AWS/GCP/Azure providers |
| `path_to_vm` | str | None | Path to VM file (`.vmx` for VMware, VM ID for Docker/AWS) |
| `snapshot_name` | str | `"init_state"` | Snapshot to revert to on reset |
| `action_space` | str | `"pyautogui"` | Action format: `"pyautogui"`, `"computer_13"`, `"claude_computer_use"`, `"autoglm_computer_use"` |
| `cache_dir` | str | `"cache"` | Directory for task-related file caching |
| `screen_size` | Tuple[int] | `(1920, 1080)` | VM screen resolution (width, height) |
| `headless` | bool | False | Run VM without GUI |
| `require_a11y_tree` | bool | True | Include accessibility tree in observations |
| `require_terminal` | bool | False | Include terminal output in observations |
| `os_type` | str | `"Ubuntu"` | Operating system type |
| `enable_proxy` | bool | False | Enable proxy support for network tasks |
| `client_password` | str | `""` | VM user password (auto-set for AWS) |

**Sources**: [desktop_env/desktop_env.py:99-142]()

## Task Execution Lifecycle

The complete task execution lifecycle follows this pattern:

```mermaid
stateDiagram-v2
    [*] --> Initialized: DesktopEnv.__init__()
    Initialized --> Ready: reset(task_config)
    
    state Ready {
        [*] --> CheckEnvironmentUsed
        CheckEnvironmentUsed --> RevertSnapshot: is_environment_used=True
        CheckEnvironmentUsed --> SkipRevert: is_environment_used=False
        RevertSnapshot --> StartEmulator
        SkipRevert --> SetupTask
        StartEmulator --> SetupTask
        SetupTask --> ProxySetup: task.proxy=True
        SetupTask --> FileDownloads: task.proxy=False
        ProxySetup --> FileDownloads
        FileDownloads --> ApplicationLogin
        ApplicationLogin --> GetObservation
        GetObservation --> [*]
    }
    
    Ready --> Executing: step(action)
    
    state Executing {
        [*] --> ExecuteAction
        ExecuteAction --> PauseWait
        PauseWait --> CaptureObservation
        CaptureObservation --> CheckDone
        CheckDone --> [*]: return obs, reward, done, info
    }
    
    Executing --> Ready: done=False
    Executing --> Evaluating: done=True
    
    state Evaluating {
        [*] --> RunPostconfig
        RunPostconfig --> GetResultState
        GetResultState --> GetExpectedState
        GetExpectedState --> CompareMetrics
        CompareMetrics --> [*]: return score
    }
    
    Evaluating --> Ready: reset()
    Ready --> [*]: close()
```

**Sources**: [desktop_env/desktop_env.py:242-304](), [desktop_env/desktop_env.py:381-423](), [desktop_env/desktop_env.py:425-488]()

## Core Components

### VM Provider and Manager

The DesktopEnv delegates VM lifecycle management to provider-specific implementations:

```mermaid
graph TB
    DesktopEnv["DesktopEnv<br/>(desktop_env.py:95)"]
    
    create_vm_func["create_vm_manager_and_provider()<br/>(providers/__init__.py)"]
    
    manager["VMManager<br/>Tracks available VMs"]
    
    subgraph "Provider Implementations"
        vmware["VMwareProvider<br/>(providers/vmware/)"]
        vbox["VirtualBoxProvider<br/>(providers/virtualbox/)"]
        docker["DockerProvider<br/>(providers/docker/)"]
        aws["AWSProvider<br/>(providers/aws/)"]
    end
    
    DesktopEnv -->|"calls"| create_vm_func
    create_vm_func -->|"returns"| manager
    create_vm_func -->|"returns"| vmware
    create_vm_func -->|"returns"| vbox
    create_vm_func -->|"returns"| docker
    create_vm_func -->|"returns"| aws
    
    DesktopEnv -.->|"self.manager"| manager
    DesktopEnv -.->|"self.provider"| vmware
    DesktopEnv -.->|"self.provider"| vbox
    DesktopEnv -.->|"self.provider"| docker
    DesktopEnv -.->|"self.provider"| aws
```

**Sources**: [desktop_env/desktop_env.py:154](), [desktop_env/desktop_env.py:198-221]()

### Controllers

Two controller types handle different aspects of VM interaction:

```mermaid
graph LR
    DesktopEnv["DesktopEnv"]
    
    subgraph "Controllers"
        PythonController["PythonController<br/>(controllers/python.py)"]
        SetupController["SetupController<br/>(controllers/setup.py)"]
    end
    
    subgraph "PythonController Responsibilities"
        exec_action["execute_action()"]
        exec_python["execute_python_command()"]
        get_screenshot["get_screenshot()"]
        get_a11y["get_accessibility_tree()"]
        get_terminal["get_terminal_output()"]
    end
    
    subgraph "SetupController Responsibilities"
        setup["setup(config, use_proxy)"]
        proxy_setup["_proxy_setup()"]
        reset_cache["reset_cache_dir()"]
    end
    
    DesktopEnv -->|"self.controller"| PythonController
    DesktopEnv -->|"self.setup_controller"| SetupController
    
    PythonController --> exec_action
    PythonController --> exec_python
    PythonController --> get_screenshot
    PythonController --> get_a11y
    PythonController --> get_terminal
    
    SetupController --> setup
    SetupController --> proxy_setup
    SetupController --> reset_cache
```

**Sources**: [desktop_env/desktop_env.py:212-213]()

### Evaluators

The evaluation system uses a modular architecture with metrics and getters:

```mermaid
graph TB
    DesktopEnv["DesktopEnv.evaluate()<br/>(desktop_env.py:425)"]
    
    subgraph "Evaluator Configuration"
        task_config["task_config['evaluator']"]
        func["func: metric function name(s)"]
        result_cfg["result: getter config(s)"]
        expected_cfg["expected: getter config(s)"]
        options["options: metric parameters"]
        conj["conj: 'and'/'or' for multiple metrics"]
    end
    
    subgraph "Runtime Objects"
        metric["self.metric<br/>Metric function(s)"]
        result_getter["self.result_getter<br/>Getter function(s)"]
        expected_getter["self.expected_getter<br/>Getter function(s)"]
        metric_options["self.metric_options<br/>Metric parameters"]
    end
    
    subgraph "Evaluation Modules"
        metrics_module["metrics module<br/>(evaluators/metrics.py)"]
        getters_module["getters module<br/>(evaluators/getters/)"]
    end
    
    task_config --> func
    task_config --> result_cfg
    task_config --> expected_cfg
    task_config --> options
    task_config --> conj
    
    func -->|"getattr(metrics, func)"| metrics_module
    result_cfg -->|"getattr(getters, 'get_'+type)"| getters_module
    expected_cfg -->|"getattr(getters, 'get_'+type)"| getters_module
    
    metrics_module --> metric
    getters_module --> result_getter
    getters_module --> expected_getter
    options --> metric_options
    
    DesktopEnv --> metric
    DesktopEnv --> result_getter
    DesktopEnv --> expected_getter
    DesktopEnv --> metric_options
```

**Sources**: [desktop_env/desktop_env.py:334-379](), [desktop_env/desktop_env.py:425-488]()

## Environment State Management

The DesktopEnv tracks whether the environment has been modified to optimize snapshot operations:

```mermaid
stateDiagram-v2
    [*] --> DetermineInitialState
    
    DetermineInitialState --> Used: provider in {vmware, virtualbox}
    DetermineInitialState --> Unused: provider in {docker, aws, gcp, azure}
    
    Used --> CheckReset: reset() called
    Unused --> CheckReset: reset() called
    
    state CheckReset {
        [*] --> RevertRequired: is_environment_used=True
        [*] --> SkipRevert: is_environment_used=False
        
        RevertRequired --> ExecuteRevert
        ExecuteRevert --> SetUnused: is_environment_used=False
        
        SkipRevert --> SetupTask
        SetUnused --> SetupTask
        
        SetupTask --> MarkUsed: config not empty
        SetupTask --> StayUnused: config empty
    }
    
    CheckReset --> StepCalled: reset complete
    
    StepCalled --> MarkUsedOnStep: step() called
    MarkUsedOnStep --> Used: is_environment_used=True
    
    Used --> [*]: close()
```

The optimization logic:
- **Cloud providers** (Docker, AWS): Start clean, only revert if `is_environment_used=True`
- **Desktop providers** (VMware, VirtualBox): Start dirty, always revert on first reset

**Sources**: [desktop_env/desktop_env.py:161-167](), [desktop_env/desktop_env.py:267-276](), [desktop_env/desktop_env.py:386]()

## Proxy Configuration

Tasks requiring network access can optionally use proxy servers:

```mermaid
flowchart TD
    reset["reset(task_config)"]
    
    check_system["enable_proxy<br/>system-level flag"]
    check_task["task_config.proxy<br/>task-level requirement"]
    
    decide{"enable_proxy AND<br/>task_config.proxy"}
    
    update_flag["current_use_proxy = True"]
    skip_proxy["current_use_proxy = False<br/>(log warning if task requires)"]
    
    proxy_setup["setup_controller._proxy_setup()"]
    regular_setup["setup_controller.setup()"]
    
    reset --> check_system
    reset --> check_task
    check_system --> decide
    check_task --> decide
    
    decide -->|"Yes"| update_flag
    decide -->|"No"| skip_proxy
    
    update_flag --> proxy_setup
    skip_proxy --> regular_setup
    proxy_setup --> regular_setup
```

Key implementation details:
- System-level: `enable_proxy` parameter in `__init__()` ([desktop_env/desktop_env.py:134]())
- Task-level: `task_config["proxy"]` flag in task JSON
- Both must be True for proxy to activate ([desktop_env/desktop_env.py:259-261]())
- Proxy setup modifies network configuration before task setup ([desktop_env/desktop_env.py:279-281]())

**Sources**: [desktop_env/desktop_env.py:112](), [desktop_env/desktop_env.py:134](), [desktop_env/desktop_env.py:259-285]()

## Port Configuration

The DesktopEnv communicates with the VM through multiple ports for different services:

| Port | Default | Service | Purpose |
|------|---------|---------|---------|
| `server_port` | 5000 | HTTP Server | Command execution, file operations |
| `chromium_port` | 9222 | Chrome DevTools Protocol | Browser automation, state inspection |
| `vnc_port` | 8006 | VNC Server | Remote desktop access |
| `vlc_port` | 8080 | VLC HTTP Interface | Media player control |

For Docker providers, these ports are dynamically assigned and parsed from the VM IP string ([desktop_env/desktop_env.py:207-211]()):

```python
vm_ip_ports = self.provider.get_ip_address(self.path_to_vm).split(':')
self.vm_ip = vm_ip_ports[0]
if len(vm_ip_ports) > 1:
    self.server_port = int(vm_ip_ports[1])
    self.chromium_port = int(vm_ip_ports[2])
    self.vnc_port = int(vm_ip_ports[3])
    self.vlc_port = int(vm_ip_ports[4])
```

**Sources**: [desktop_env/desktop_env.py:147-151](), [desktop_env/desktop_env.py:204-211]()

## Action Space Conversion

The DesktopEnv supports multiple action space formats through a bug-fixing layer:

```mermaid
graph LR
    agent["Agent Action"]
    
    check_space{"action_space"}
    
    computer_13["computer_13<br/>Structured format"]
    pyautogui_format["pyautogui/claude_computer_use<br/>Python command strings"]
    
    fix_bug["_fix_pyautogui_less_than_bug()<br/>(desktop_env.py:26-92)"]
    
    execute_action["controller.execute_action()"]
    execute_python["controller.execute_python_command()"]
    
    agent --> check_space
    
    check_space -->|"computer_13"| computer_13
    check_space -->|"pyautogui"| pyautogui_format
    check_space -->|"claude_computer_use"| pyautogui_format
    
    computer_13 --> execute_action
    pyautogui_format --> fix_bug
    fix_bug --> execute_python
```

The `_fix_pyautogui_less_than_bug()` function addresses a known PyAutoGUI issue where the `<` character is incorrectly typed as `>`. It converts:
- `pyautogui.press('<')` → `pyautogui.hotkey("shift", ",")`
- `pyautogui.typewrite('a<b')` → `pyautogui.typewrite('a'); pyautogui.hotkey("shift", ","); pyautogui.typewrite('b')`

**Sources**: [desktop_env/desktop_env.py:26-92](), [desktop_env/desktop_env.py:188](), [desktop_env/desktop_env.py:403-418]()

## Observation Structure

The `_get_obs()` method returns a dictionary with multiple observation types:

```python
{
    "screenshot": np.ndarray,          # Always included
    "accessibility_tree": dict | None,  # If require_a11y_tree=True
    "terminal": str | None,             # If require_terminal=True
    "instruction": str                  # Current task instruction
}
```

**Sources**: [desktop_env/desktop_env.py:306-314]()

## Error Handling and Retries

The reset method implements retry logic for robust environment setup:

```mermaid
flowchart TD
    reset_start["reset(task_config)"]
    init_retry["attempt = 0"]
    
    retry_loop{"attempt < MAX_RETRIES<br/>(5)"}
    
    revert["Revert to snapshot"]
    start_emu["Start emulator"]
    setup["setup_controller.setup()"]
    
    check_success{"setup success?"}
    
    mark_used["is_environment_used = True"]
    return_obs["Return observation"]
    
    log_error["Log error"]
    sleep["Sleep 5 seconds"]
    increment["attempt++"]
    
    reset_start --> init_retry
    init_retry --> retry_loop
    
    retry_loop -->|"Yes"| revert
    retry_loop -->|"No"| return_obs
    
    revert --> start_emu
    start_emu --> setup
    setup --> check_success
    
    check_success -->|"True"| mark_used
    mark_used --> return_obs
    
    check_success -->|"False"| log_error
    log_error --> sleep
    sleep --> increment
    increment --> retry_loop
```

**Sources**: [desktop_env/desktop_env.py:22](), [desktop_env/desktop_env.py:252-301]()

---

# Page: DesktopEnv Interface

# DesktopEnv Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/desktop_env/desktop_env.py](OSWorld-main/desktop_env/desktop_env.py)

</details>



## Purpose and Scope

The `DesktopEnv` interface is the core gym-compatible environment class that provides the primary API for interacting with OSWorld's desktop automation system. This page documents the `DesktopEnv` class, its initialization parameters, lifecycle methods (`reset`, `step`, `evaluate`), observation system, and task configuration mechanisms.

For information about specific actions that can be executed within this environment, see [Action Space](#3.2). For details on the underlying controllers that execute commands, see [Controllers](#3.3). For task configuration file formats, see [Task Configuration](#4.1).

## Overview

The `DesktopEnv` class [desktop_env/desktop_env.py:95-495]() implements the OpenAI Gym interface to provide a standardized environment for desktop automation tasks. It orchestrates the interaction between:

- **VM Providers**: Managing virtual machine lifecycle (start, stop, snapshot operations)
- **Controllers**: Executing commands and retrieving observations from the VM
- **Evaluators**: Assessing task completion based on configurable metrics
- **Action Spaces**: Supporting multiple action formats (pyautogui, computer_13, claude_computer_use, autoglm_computer_use)

```mermaid
graph TB
    subgraph "DesktopEnv Class"
        DesktopEnv["DesktopEnv<br/>(gym.Env)"]
        Init["__init__()"]
        Reset["reset()"]
        Step["step()"]
        Evaluate["evaluate()"]
        Close["close()"]
    end
    
    subgraph "VM Management"
        Manager["vm_manager"]
        Provider["provider<br/>(VMware/Docker/AWS/VirtualBox)"]
        StartEmulator["_start_emulator()"]
        RevertSnapshot["_revert_to_snapshot()"]
    end
    
    subgraph "Command Execution"
        PythonController["PythonController"]
        SetupController["SetupController"]
        ExecuteAction["execute_action()"]
        ExecutePython["execute_python_command()"]
    end
    
    subgraph "Observation & State"
        GetObs["_get_obs()"]
        Screenshot["get_screenshot()"]
        A11yTree["get_accessibility_tree()"]
        Terminal["get_terminal_output()"]
    end
    
    subgraph "Task & Evaluation"
        SetTaskInfo["_set_task_info()"]
        SetEvaluator["_set_evaluator_info()"]
        Metrics["metrics module"]
        Getters["getters module"]
    end
    
    Init --> Manager
    Init --> Provider
    Init --> StartEmulator
    
    Reset --> RevertSnapshot
    Reset --> SetTaskInfo
    Reset --> SetupController
    Reset --> GetObs
    
    Step --> ExecuteAction
    Step --> ExecutePython
    Step --> GetObs
    
    Evaluate --> Getters
    Evaluate --> Metrics
    
    Close --> Provider
    
    StartEmulator --> Provider
    StartEmulator --> PythonController
    StartEmulator --> SetupController
    
    GetObs --> Screenshot
    GetObs --> A11yTree
    GetObs --> Terminal
    
    SetTaskInfo --> SetEvaluator
    SetEvaluator --> Metrics
    SetEvaluator --> Getters
    
    ExecuteAction --> PythonController
    ExecutePython --> PythonController
```

**Sources**: [desktop_env/desktop_env.py:95-495]()

## Class Initialization

The `DesktopEnv` constructor [desktop_env/desktop_env.py:99-196]() initializes the environment with configuration parameters and starts the virtual machine.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `provider_name` | str | `"vmware"` | VM provider: `"vmware"`, `"virtualbox"`, `"docker"`, `"aws"` |
| `region` | str | `None` | Region for cloud providers (e.g., `"us-east-1"` for AWS) |
| `path_to_vm` | str | `None` | Path to VM file (`.vmx` for VMware) or instance identifier |
| `snapshot_name` | str | `"init_state"` | Snapshot name to revert to on reset |
| `action_space` | str | `"pyautogui"` | Action format: `"pyautogui"`, `"computer_13"`, `"claude_computer_use"`, `"autoglm_computer_use"` |
| `cache_dir` | str | `"cache"` | Directory for caching task-related files |
| `screen_size` | Tuple[int, int] | `(1920, 1080)` | VM screen resolution (width, height) |
| `headless` | bool | `False` | Run VM without GUI display |
| `require_a11y_tree` | bool | `True` | Include accessibility tree in observations |
| `require_terminal` | bool | `False` | Include terminal output in observations |
| `os_type` | str | `"Ubuntu"` | Operating system type (`"Ubuntu"` or `"Windows"`) |
| `enable_proxy` | bool | `False` | Enable proxy support for network tasks |
| `client_password` | str | `""` | VM password (defaults vary by provider) |

### Initialization Sequence

```mermaid
sequenceDiagram
    participant User
    participant DesktopEnv
    participant ProviderFactory["create_vm_manager_and_provider()"]
    participant Manager["vm_manager"]
    participant Provider["provider"]
    participant PythonController
    participant SetupController
    
    User->>DesktopEnv: "__init__(provider_name, path_to_vm, ...)"
    DesktopEnv->>DesktopEnv: "Set configuration parameters"
    DesktopEnv->>ProviderFactory: "create_vm_manager_and_provider(provider_name, region)"
    ProviderFactory-->>DesktopEnv: "manager, provider"
    
    DesktopEnv->>DesktopEnv: "Determine path_to_vm"
    Note over DesktopEnv: "Use provided path or<br/>manager.get_vm_path()"
    
    DesktopEnv->>DesktopEnv: "_start_emulator()"
    DesktopEnv->>Provider: "start_emulator(path_to_vm, headless, os_type)"
    Provider-->>DesktopEnv: "VM started"
    
    DesktopEnv->>Provider: "get_ip_address(path_to_vm)"
    Provider-->>DesktopEnv: "vm_ip:ports"
    
    DesktopEnv->>PythonController: "PythonController(vm_ip, server_port)"
    PythonController-->>DesktopEnv: "controller"
    
    DesktopEnv->>SetupController: "SetupController(vm_ip, ports, ...)"
    SetupController-->>DesktopEnv: "setup_controller"
    
    DesktopEnv-->>User: "env initialized"
```

### Environment Usage Tracking

The environment maintains an `is_environment_used` flag [desktop_env/desktop_env.py:158-166]() to optimize snapshot revert operations:

- **Cloud providers** (docker, aws, gcp, azure, aliyun, volcengine): Initialize as `False` (clean state)
- **Local providers** (vmware, virtualbox): Initialize as `True` (potentially dirty state)

This flag is set to `True` when:
- `step()` is called [desktop_env/desktop_env.py:386]()
- `reset()` successfully completes setup with non-empty config [desktop_env/desktop_env.py:288-289]()
- `evaluate()` executes postconfig setup [desktop_env/desktop_env.py:433-434]()

**Sources**: [desktop_env/desktop_env.py:99-221]()

## Lifecycle Methods

### reset()

The `reset()` method [desktop_env/desktop_env.py:242-304]() prepares the environment for a new task episode.

```mermaid
graph TB
    Reset["reset(task_config)"]
    UpdateCounters["Increment trajectory counter<br/>Reset step counter<br/>Clear action history"]
    CheckUsed{"is_environment_used?"}
    RevertSnapshot["_revert_to_snapshot()"]
    StartEmulator["_start_emulator()"]
    CheckProxy{"Task requires proxy<br/>AND proxy enabled?"}
    ProxySetup["setup_controller._proxy_setup()"]
    SetTask["_set_task_info(task_config)"]
    ResetCache["setup_controller.reset_cache_dir()"]
    Setup["setup_controller.setup(config)"]
    CheckSuccess{"Setup successful?"}
    Retry["Retry (up to MAX_RETRIES=5)"]
    GetObs["_get_obs()"]
    ReturnObs["Return observation dict"]
    
    Reset --> UpdateCounters
    UpdateCounters --> CheckUsed
    CheckUsed -->|Yes| RevertSnapshot
    CheckUsed -->|No| CheckProxy
    RevertSnapshot --> StartEmulator
    StartEmulator --> CheckProxy
    CheckProxy -->|Yes| ProxySetup
    CheckProxy -->|No| SetTask
    ProxySetup --> SetTask
    SetTask --> ResetCache
    ResetCache --> Setup
    Setup --> CheckSuccess
    CheckSuccess -->|No| Retry
    CheckSuccess -->|Yes| GetObs
    Retry --> CheckUsed
    GetObs --> ReturnObs
```

**Method Signature:**
```python
def reset(self, task_config: Optional[Dict[str, Any]] = None, seed=None, options=None) -> Dict[str, Any]
```

**Parameters:**
- `task_config`: Dictionary containing task specification (see [Task Configuration](#4.1))
- `seed`: Random seed (currently unused)
- `options`: Additional options (currently unused)

**Returns:** Observation dictionary with keys:
- `screenshot`: PNG image bytes
- `accessibility_tree`: Accessibility tree string (if `require_a11y_tree=True`)
- `terminal`: Terminal output string (if `require_terminal=True`)
- `instruction`: Task instruction string

**Key Behaviors:**
1. Increments trajectory counter and resets step counter [desktop_env/desktop_env.py:248-250]()
2. Only reverts to snapshot if environment has been used [desktop_env/desktop_env.py:267-276]()
3. Configures proxy if task requires it and proxy is enabled [desktop_env/desktop_env.py:279-281]()
4. Retries setup up to `MAX_RETRIES=5` times on failure [desktop_env/desktop_env.py:252-300]()

**Sources**: [desktop_env/desktop_env.py:242-314]()

### step()

The `step()` method [desktop_env/desktop_env.py:381-423]() executes an action and returns the resulting observation.

```mermaid
graph LR
    Step["step(action, pause=2)"]
    Increment["Increment step counter<br/>Append to action_history<br/>Mark environment as used"]
    CheckSpecial{"Special action?<br/>WAIT/FAIL/DONE"}
    HandleSpecial["Handle special action"]
    CheckSpace{"action_space type?"}
    Computer13["controller.execute_action(action)"]
    PyAutoGUI["Fix < bug<br/>controller.execute_python_command()"]
    Pause["time.sleep(pause)"]
    GetObs["_get_obs()"]
    Return["Return (obs, reward, done, info)"]
    
    Step --> Increment
    Increment --> CheckSpecial
    CheckSpecial -->|Yes| HandleSpecial
    CheckSpecial -->|No| CheckSpace
    HandleSpecial --> Pause
    CheckSpace -->|computer_13| Computer13
    CheckSpace -->|pyautogui/claude| PyAutoGUI
    Computer13 --> Pause
    PyAutoGUI --> Pause
    Pause --> GetObs
    GetObs --> Return
```

**Method Signature:**
```python
def step(self, action, pause=2) -> Tuple[Dict[str, Any], float, bool, Dict[str, Any]]
```

**Parameters:**
- `action`: Action to execute (format depends on `action_space`)
  - For `"pyautogui"`: Python command string or dict with `command` key
  - For `"computer_13"`: Action dictionary with `action_type` field
  - Special actions: `"WAIT"`, `"FAIL"`, `"DONE"`
- `pause`: Seconds to wait after action execution (default: 2)

**Returns:** Tuple of (observation, reward, done, info)
- `observation`: Same as `reset()` return value
- `reward`: Always 0 (not currently used)
- `done`: `True` if `"FAIL"` or `"DONE"` action
- `info`: Dictionary with `"fail"` or `"done"` key if applicable

**PyAutoGUI '<' Bug Fix:**

The environment automatically fixes the PyAutoGUI bug where typing `'<'` produces `'>'` instead [desktop_env/desktop_env.py:26-92](). The fix converts:
- `pyautogui.press('<')` → `pyautogui.hotkey("shift", ",")`
- `pyautogui.typewrite('a<b')` → `pyautogui.typewrite('a'); pyautogui.hotkey("shift", ","); pyautogui.typewrite('b')`

**Sources**: [desktop_env/desktop_env.py:26-92](), [desktop_env/desktop_env.py:381-423]()

### evaluate()

The `evaluate()` method [desktop_env/desktop_env.py:425-488]() assesses whether the task was completed successfully.

```mermaid
graph TB
    Evaluate["evaluate()"]
    PostConfig["Execute postconfig setup"]
    CheckInfeasible{"evaluator.func<br/>== 'infeasible'?"}
    CheckFail1{"Last action<br/>== FAIL?"}
    Return1["Return 1"]
    Return0["Return 0"]
    CheckFail2{"Last action<br/>== FAIL?"}
    CheckMulti{"Multiple metrics?"}
    
    SingleMetric["Single Metric Evaluation"]
    GetResult1["result_getter(env, config)"]
    GetExpected1["expected_getter(env, config)"]
    CallMetric1["metric(result, expected, options)"]
    ReturnScore1["Return score"]
    
    MultiMetric["Multiple Metrics Evaluation"]
    LoopMetrics["For each metric:"]
    GetResult2["result_getter[i](env, config[i])"]
    GetExpected2["expected_getter[i](env, config[i])"]
    CallMetric2["metric[i](result, expected, options[i])"]
    CheckConj{"metric_conj?"}
    AndLogic["AND: Return 0 if any metric is 0"]
    OrLogic["OR: Return 1 if any metric is 1"]
    AggregateAnd["Return average of all metrics"]
    AggregateOr["Return max of all metrics"]
    
    Evaluate --> PostConfig
    PostConfig --> CheckInfeasible
    CheckInfeasible -->|Yes| CheckFail1
    CheckInfeasible -->|No| CheckFail2
    CheckFail1 -->|Yes| Return1
    CheckFail1 -->|No| Return0
    CheckFail2 -->|Yes| Return0
    CheckFail2 -->|No| CheckMulti
    
    CheckMulti -->|No| SingleMetric
    CheckMulti -->|Yes| MultiMetric
    
    SingleMetric --> GetResult1
    GetResult1 --> GetExpected1
    GetExpected1 --> CallMetric1
    CallMetric1 --> ReturnScore1
    
    MultiMetric --> LoopMetrics
    LoopMetrics --> GetResult2
    GetResult2 --> GetExpected2
    GetExpected2 --> CallMetric2
    CallMetric2 --> CheckConj
    CheckConj -->|AND| AndLogic
    CheckConj -->|OR| OrLogic
    AndLogic --> AggregateAnd
    OrLogic --> AggregateOr
```

**Evaluation Process:**

1. **Post-configuration setup** [desktop_env/desktop_env.py:430-431](): Execute any post-task setup commands (e.g., closing applications)

2. **Infeasibility check** [desktop_env/desktop_env.py:436-443](): For tasks marked as infeasible, return 1 if agent called `FAIL`, otherwise 0

3. **Metric evaluation**:
   - **Single metric** [desktop_env/desktop_env.py:474-488](): Retrieve result state, optionally retrieve expected state, compute metric score
   - **Multiple metrics** [desktop_env/desktop_env.py:445-473](): Evaluate each metric, aggregate using conjunction:
     - `"and"`: Return 0 immediately if any metric is 0, otherwise return average
     - `"or"`: Return 1 immediately if any metric is 1, otherwise return maximum

**Return Value:** Float between 0.0 (failure) and 1.0 (success)

**Sources**: [desktop_env/desktop_env.py:425-488]()

### close()

The `close()` method [desktop_env/desktop_env.py:238-240]() cleanly shuts down the virtual machine.

```python
def close(self):
    self.provider.stop_emulator(self.path_to_vm)
```

**Sources**: [desktop_env/desktop_env.py:238-240]()

## Observation System

The `_get_obs()` method [desktop_env/desktop_env.py:306-314]() constructs observation dictionaries returned by `reset()` and `step()`.

### Observation Dictionary Structure

```mermaid
graph LR
    GetObs["_get_obs()"]
    Screenshot["controller.get_screenshot()"]
    A11yTree["controller.get_accessibility_tree()"]
    Terminal["controller.get_terminal_output()"]
    Instruction["self.instruction"]
    
    ObsDict["Observation Dictionary"]
    
    GetObs --> Screenshot
    GetObs --> A11yTree
    GetObs --> Terminal
    GetObs --> Instruction
    
    Screenshot --> ObsDict
    A11yTree -->|if require_a11y_tree| ObsDict
    Terminal -->|if require_terminal| ObsDict
    Instruction --> ObsDict
    
    ObsDict --> ReturnObs["{'screenshot': bytes,<br/>'accessibility_tree': str | None,<br/>'terminal': str | None,<br/>'instruction': str}"]
```

| Observation Key | Type | Condition | Description |
|----------------|------|-----------|-------------|
| `screenshot` | bytes | Always | PNG image of current screen state |
| `accessibility_tree` | str or None | `require_a11y_tree=True` | Hierarchical UI element tree |
| `terminal` | str or None | `require_terminal=True` | Terminal output text |
| `instruction` | str | Always | Natural language task instruction |

**Sources**: [desktop_env/desktop_env.py:306-314]()

### VM Properties

The environment exposes VM properties through read-only properties:

```python
@property
def vm_platform(self):
    return self.controller.get_vm_platform()

@property
def vm_screen_size(self):
    return self.controller.get_vm_screen_size()
```

- `vm_platform` [desktop_env/desktop_env.py:316-318](): Returns `"ubuntu"` or `"windows"`
- `vm_screen_size` [desktop_env/desktop_env.py:320-322](): Returns `(width, height)` tuple

**Sources**: [desktop_env/desktop_env.py:316-322]()

## Task Configuration

Task configuration is set via `reset(task_config)` and processed by `_set_task_info()` [desktop_env/desktop_env.py:324-332]() and `_set_evaluator_info()` [desktop_env/desktop_env.py:334-379]().

### Task Configuration Structure

```python
task_config = {
    "id": str,                    # Unique task identifier
    "instruction": str,           # Natural language instruction
    "config": List[Dict],         # Setup configuration steps
    "proxy": bool,                # Whether task requires proxy
    "evaluator": {                # Evaluation specification
        "func": str or List[str],       # Metric function name(s)
        "conj": str,                     # "and" or "or" (for multiple metrics)
        "result": Dict or List[Dict],   # Result getter config(s)
        "expected": Dict or List[Dict], # Expected getter config(s) (optional)
        "options": Dict or List[Dict],  # Metric options (optional)
        "postconfig": List[Dict]         # Post-evaluation setup (optional)
    }
}
```

### Evaluator Processing

```mermaid
graph TB
    SetEvalInfo["_set_evaluator_info(task_config)"]
    ParseFunc["Parse func field"]
    CheckList{"func is list?"}
    SingleFunc["self.metric = getattr(metrics, func)"]
    MultiFunc["self.metric = [getattr(metrics, f) for f in func]"]
    
    ParseResult["Parse result field"]
    CreateResultGetter["self.result_getter = getter functions"]
    
    ParseExpected["Parse expected field (if exists)"]
    CreateExpectedGetter["self.expected_getter = getter functions"]
    
    ParseOptions["Parse options field (if exists)"]
    CreateOptions["self.metric_options = option dicts"]
    
    Validate["Assert lengths match if lists"]
    
    SetEvalInfo --> ParseFunc
    ParseFunc --> CheckList
    CheckList -->|No| SingleFunc
    CheckList -->|Yes| MultiFunc
    SingleFunc --> ParseResult
    MultiFunc --> ParseResult
    
    ParseResult --> CreateResultGetter
    CreateResultGetter --> ParseExpected
    ParseExpected --> CreateExpectedGetter
    CreateExpectedGetter --> ParseOptions
    ParseOptions --> CreateOptions
    CreateOptions --> Validate
```

**Metric Function Resolution** [desktop_env/desktop_env.py:345-347]():
```python
self.metric = [getattr(metrics, func) for func in self.evaluator["func"]] \
    if isinstance(self.evaluator["func"], list) \
    else getattr(metrics, self.evaluator["func"])
```

**Result Getter Resolution** [desktop_env/desktop_env.py:349-357]():
```python
self.result_getter = [getattr(getters, "get_{:}".format(res["type"])) for res in self.evaluator["result"]] \
    if isinstance(self.evaluator["result"], list) \
    else getattr(getters, "get_{:}".format(self.evaluator["result"]["type"]))
```

**Expected Getter Resolution** [desktop_env/desktop_env.py:359-367]():
```python
self.expected_getter = [getattr(getters, "get_{:}".format(exp["type"])) if exp else None for exp in self.evaluator["expected"]] \
    if isinstance(self.evaluator["expected"], list) \
    else getattr(getters, "get_{:}".format(self.evaluator["expected"]["type"]))
```

**Sources**: [desktop_env/desktop_env.py:324-379]()

## Action Execution

Actions are executed differently based on the configured `action_space` [desktop_env/desktop_env.py:188-189]().

### Action Space Dispatch

| Action Space | Execution Path | Format |
|--------------|----------------|--------|
| `"computer_13"` | `controller.execute_action(action)` | Structured action dictionary |
| `"pyautogui"` | `controller.execute_python_command(command)` | Python command string |
| `"claude_computer_use"` | `controller.execute_python_command(command)` | Python command string |
| `"autoglm_computer_use"` | `controller.execute_python_command(command)` | Python command string |

**Execution Flow** [desktop_env/desktop_env.py:403-419]():

```mermaid
graph TB
    Step["step(action)"]
    CheckSpecial{"Special action?<br/>WAIT/FAIL/DONE"}
    HandleSpecial["Handle control action"]
    CheckSpace{"action_space?"}
    
    Computer13Path["'computer_13'"]
    ExecuteAction["controller.execute_action(action)"]
    
    PyAutoGUIPath["'pyautogui' or<br/>'claude_computer_use'"]
    CheckType{"action type?"}
    StringAction["action is str"]
    DictAction["action is dict"]
    
    FixBug1["fixed = _fix_pyautogui_less_than_bug(action)"]
    FixBug2["fixed = _fix_pyautogui_less_than_bug(action['command'])"]
    
    ExecutePython1["controller.execute_python_command(fixed)"]
    ExecutePython2["controller.execute_python_command(fixed)"]
    
    Step --> CheckSpecial
    CheckSpecial -->|Yes| HandleSpecial
    CheckSpecial -->|No| CheckSpace
    CheckSpace --> Computer13Path
    CheckSpace --> PyAutoGUIPath
    
    Computer13Path --> ExecuteAction
    
    PyAutoGUIPath --> CheckType
    CheckType --> StringAction
    CheckType --> DictAction
    
    StringAction --> FixBug1
    DictAction --> FixBug2
    
    FixBug1 --> ExecutePython1
    FixBug2 --> ExecutePython2
```

**Sources**: [desktop_env/desktop_env.py:381-423]()

## VM Management and Provider Integration

### Provider Initialization

The environment creates a VM manager and provider during initialization [desktop_env/desktop_env.py:152-154]():

```python
self.manager, self.provider = create_vm_manager_and_provider(
    provider_name, 
    region, 
    use_proxy=False
)
```

### Snapshot Management

**Revert to Snapshot** [desktop_env/desktop_env.py:222-232]():

```python
def _revert_to_snapshot(self):
    path_to_vm = self.provider.revert_to_snapshot(self.path_to_vm, self.snapshot_name)
    if path_to_vm and not path_to_vm == self.path_to_vm:
        # For cloud providers, path may change after revert
        self.manager.delete_vm(self.path_to_vm, self.region)
        self.manager.add_vm(path_to_vm, self.region)
        self.manager.occupy_vm(path_to_vm, os.getpid(), self.region)
        self.path_to_vm = path_to_vm
```

**Save State** [desktop_env/desktop_env.py:234-236]():

```python
def _save_state(self, snapshot_name=None):
    self.provider.save_state(self.path_to_vm, snapshot_name)
```

### Network Ports

The environment uses multiple network ports for different services:

| Port Variable | Default | Purpose |
|---------------|---------|---------|
| `server_port` | 5000 | HTTP server for command execution |
| `chromium_port` | 9222 | Chrome DevTools Protocol |
| `vnc_port` | 8006 | VNC remote desktop |
| `vlc_port` | 8080 | VLC media player HTTP interface |

For Docker provider, these ports are dynamically assigned and retrieved from the provider [desktop_env/desktop_env.py:207-211]().

**Sources**: [desktop_env/desktop_env.py:147-154](), [desktop_env/desktop_env.py:198-221](), [desktop_env/desktop_env.py:222-236]()

## Proxy Configuration

Proxy support is controlled by two settings:

1. **System-level**: `enable_proxy` constructor parameter [desktop_env/desktop_env.py:112]()
2. **Task-level**: `"proxy": true` in task config [desktop_env/desktop_env.py:259-261]()

**Proxy Logic** [desktop_env/desktop_env.py:257-281]():

```mermaid
graph TB
    Reset["reset(task_config)"]
    CheckSystemProxy{"self.enable_proxy?"}
    SystemDisabled["Log: Proxy disabled at system level"]
    CheckTaskProxy{"task_config['proxy']?"}
    DetermineProxy["task_use_proxy = True"]
    NoProxy["task_use_proxy = False"]
    CheckChange{"task_use_proxy !=<br/>self.current_use_proxy?"}
    UpdateFlag["self.current_use_proxy = task_use_proxy"]
    Setup["setup_controller._proxy_setup()"]
    Continue["Continue with task setup"]
    
    Reset --> CheckSystemProxy
    CheckSystemProxy -->|No| CheckTaskProxy
    CheckSystemProxy -->|Yes| CheckTaskProxy
    CheckTaskProxy -->|No| NoProxy
    CheckTaskProxy -->|Yes AND enable_proxy| DetermineProxy
    CheckTaskProxy -->|Yes AND NOT enable_proxy| SystemDisabled
    SystemDisabled --> NoProxy
    DetermineProxy --> CheckChange
    NoProxy --> Continue
    CheckChange -->|Yes| UpdateFlag
    CheckChange -->|No| Continue
    UpdateFlag --> Setup
    Setup --> Continue
```

**Sources**: [desktop_env/desktop_env.py:257-285]()

## Render Method

The `render()` method [desktop_env/desktop_env.py:490-494]() provides gym-compatible rendering:

```python
def render(self, mode='rgb_array'):
    if mode == 'rgb_array':
        return self.controller.get_screenshot()
    else:
        raise ValueError('Unsupported render mode: {}'.format(mode))
```

Only `'rgb_array'` mode is supported, returning the screenshot as a NumPy array.

**Sources**: [desktop_env/desktop_env.py:490-494]()

---

# Page: Action Space

# Action Space

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/desktop_env/actions.py](OSWorld-main/desktop_env/actions.py)
- [OSWorld-main/desktop_env/desktop_env.py](OSWorld-main/desktop_env/desktop_env.py)

</details>



## Purpose and Scope

This document describes the action space available to agents operating in OSWorld's desktop environment. The action space defines all possible actions an agent can perform, including mouse operations, keyboard inputs, and control commands. For information about how these actions are executed by controllers, see [Controllers](#3.3). For details on different action space format representations used by various agents, see [Action Spaces](#8.3).

**Sources:** [OSWorld-main/desktop_env/actions.py:1-204]()

---

## Overview

The action space in OSWorld provides a comprehensive set of low-level desktop automation primitives that agents can use to interact with the virtual machine environment. Actions are defined in a structured format that specifies their type, parameters, and constraints. The system supports multiple action space representations to accommodate different agent implementations while maintaining a unified execution backend.

The action space is defined in [OSWorld-main/desktop_env/actions.py:6-203]() as the `ACTION_SPACE` constant, which contains 16 distinct action types organized into three categories: mouse actions, keyboard actions, and control actions.

**Sources:** [OSWorld-main/desktop_env/actions.py:6-203](), [OSWorld-main/desktop_env/desktop_env.py:188-189]()

---

## Action Space Formats

OSWorld supports four action space format representations, configured via the `action_space` parameter when initializing `DesktopEnv`:

| Format | Description | Primary Use |
|--------|-------------|-------------|
| `pyautogui` | Python code strings using PyAutoGUI library | Direct Python command execution |
| `computer_13` | Structured dictionary format with 13 action types | Structured action representation |
| `claude_computer_use` | Compatible with Claude's computer use API | Claude agent integration |
| `autoglm_computer_use` | Compatible with AutoGLM's computer use format | AutoGLM agent integration |

The format is validated during initialization and determines how actions are processed in the `step()` method.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:188-189](), [OSWorld-main/desktop_env/desktop_env.py:403-419]()

---

## Action Categories

### Mouse Actions

Mouse actions enable cursor movement, clicking, dragging, and scrolling operations. All position-based actions use absolute screen coordinates within the range `[0, X_MAX)` × `[0, Y_MAX)`.

```mermaid
graph TB
    subgraph MouseActions["Mouse Action Types"]
        MOVE_TO["MOVE_TO<br/>Move cursor to (x,y)"]
        CLICK["CLICK<br/>Click at position<br/>Optional: button, x, y, num_clicks"]
        RIGHT_CLICK["RIGHT_CLICK<br/>Right click at position<br/>Optional: x, y"]
        DOUBLE_CLICK["DOUBLE_CLICK<br/>Double click at position<br/>Optional: x, y"]
        DRAG_TO["DRAG_TO<br/>Drag to (x,y)<br/>with button pressed"]
        SCROLL["SCROLL<br/>Scroll by (dx,dy)"]
        MOUSE_DOWN["MOUSE_DOWN<br/>Press button<br/>Optional: button"]
        MOUSE_UP["MOUSE_UP<br/>Release button<br/>Optional: button"]
    end
    
    subgraph Parameters["Common Parameters"]
        XY["x, y: float<br/>Range: [0, X_MAX) × [0, Y_MAX)"]
        Button["button: str<br/>Values: 'left', 'right', 'middle'"]
        Scroll_["dx, dy: int<br/>Scroll offset"]
    end
    
    MOVE_TO --> XY
    CLICK --> XY
    CLICK --> Button
    RIGHT_CLICK --> XY
    DOUBLE_CLICK --> XY
    DRAG_TO --> XY
    SCROLL --> Scroll_
    MOUSE_DOWN --> Button
    MOUSE_UP --> Button
```

#### Action Definitions

**MOVE_TO** [OSWorld-main/desktop_env/actions.py:7-22]()
- Moves the cursor to the specified absolute coordinates
- Required parameters: `x` (float), `y` (float)

**CLICK** [OSWorld-main/desktop_env/actions.py:23-48]()
- Performs a mouse click
- Optional parameters:
  - `button` (str): "left" (default), "right", or "middle"
  - `x`, `y` (float): Click position (uses current position if not specified)
  - `num_clicks` (int): Number of clicks (1, 2, or 3)

**RIGHT_CLICK** [OSWorld-main/desktop_env/actions.py:71-86]()
- Performs a right-click operation
- Optional parameters: `x`, `y` (float) for click position

**DOUBLE_CLICK** [OSWorld-main/desktop_env/actions.py:87-102]()
- Performs a double-click operation
- Optional parameters: `x`, `y` (float) for click position

**DRAG_TO** [OSWorld-main/desktop_env/actions.py:103-118]()
- Drags the cursor to a new position with the left button pressed
- Required parameters: `x` (float), `y` (float)

**SCROLL** [OSWorld-main/desktop_env/actions.py:119-134]()
- Scrolls the mouse wheel
- Required parameters: `dx` (int), `dy` (int) for horizontal and vertical scroll

**MOUSE_DOWN** [OSWorld-main/desktop_env/actions.py:49-59]()
- Presses a mouse button without releasing
- Optional parameter: `button` (str): "left" (default), "right", or "middle"

**MOUSE_UP** [OSWorld-main/desktop_env/actions.py:60-70]()
- Releases a mouse button
- Optional parameter: `button` (str): "left" (default), "right", or "middle"

**Sources:** [OSWorld-main/desktop_env/actions.py:7-134]()

---

### Keyboard Actions

Keyboard actions provide text input and key press functionality. The system supports a comprehensive set of keyboard keys including alphanumeric characters, special characters, function keys, and modifier keys.

```mermaid
graph TB
    subgraph KeyboardActions["Keyboard Action Types"]
        TYPING["TYPING<br/>Type text string"]
        PRESS["PRESS<br/>Press and release key"]
        KEY_DOWN["KEY_DOWN<br/>Press key"]
        KEY_UP["KEY_UP<br/>Release key"]
        HOTKEY["HOTKEY<br/>Press key combination"]
    end
    
    subgraph KeyTypes["Valid Key Types"]
        Alphanumeric["Alphanumeric<br/>a-z, 0-9"]
        Special["Special Characters<br/>!, @, #, etc."]
        Function["Function Keys<br/>f1-f24"]
        Modifiers["Modifiers<br/>ctrl, shift, alt"]
        Navigation["Navigation<br/>up, down, left, right"]
        System["System Keys<br/>enter, esc, tab, etc."]
    end
    
    TYPING --> Text["text: str<br/>Any string"]
    PRESS --> KeyTypes
    KEY_DOWN --> KeyTypes
    KEY_UP --> KeyTypes
    HOTKEY --> KeyList["keys: list<br/>Combination of keys"]
    
    KeyList --> KeyTypes
```

#### Action Definitions

**TYPING** [OSWorld-main/desktop_env/actions.py:135-145]()
- Types a text string
- Required parameter: `text` (str): The text to type

**PRESS** [OSWorld-main/desktop_env/actions.py:146-156]()
- Presses a key and immediately releases it
- Required parameter: `key` (str): A key from `KEYBOARD_KEYS`

**KEY_DOWN** [OSWorld-main/desktop_env/actions.py:157-167]()
- Presses a key without releasing
- Required parameter: `key` (str): A key from `KEYBOARD_KEYS`

**KEY_UP** [OSWorld-main/desktop_env/actions.py:168-178]()
- Releases a previously pressed key
- Required parameter: `key` (str): A key from `KEYBOARD_KEYS`

**HOTKEY** [OSWorld-main/desktop_env/actions.py:179-189]()
- Presses a combination of keys simultaneously (e.g., Ctrl+C)
- Required parameter: `keys` (list): List of keys from `KEYBOARD_KEYS`

**Sources:** [OSWorld-main/desktop_env/actions.py:135-189]()

---

### Control Actions

Control actions provide high-level task flow management, allowing agents to signal task completion, failure, or request waiting periods.

```mermaid
graph LR
    subgraph ControlActions["Control Action Types"]
        WAIT["WAIT<br/>Pause execution"]
        FAIL["FAIL<br/>Signal task failure"]
        DONE["DONE<br/>Signal task completion"]
    end
    
    subgraph Effects["Action Effects"]
        WaitEffect["Applies pause delay"]
        FailEffect["Sets done=True<br/>info={'fail': True}"]
        DoneEffect["Sets done=True<br/>info={'done': True}"]
    end
    
    WAIT --> WaitEffect
    FAIL --> FailEffect
    DONE --> DoneEffect
```

#### Action Definitions

**WAIT** [OSWorld-main/desktop_env/actions.py:192-194]()
- Pauses execution until the next action
- No parameters required
- Applies the default pause duration (2 seconds by default)

**FAIL** [OSWorld-main/desktop_env/actions.py:195-198]()
- Signals that the task cannot be completed
- No parameters required
- Sets episode termination flag and marks as failure

**DONE** [OSWorld-main/desktop_env/actions.py:199-202]()
- Signals that the task has been successfully completed
- No parameters required
- Sets episode termination flag and marks as done

**Sources:** [OSWorld-main/desktop_env/actions.py:192-202](), [OSWorld-main/desktop_env/desktop_env.py:393-401]()

---

## Action Definition Structure

Each action in the `ACTION_SPACE` list is defined as a dictionary with the following structure:

```mermaid
graph TB
    ActionDict["Action Dictionary"]
    
    ActionDict --> ActionType["action_type: str<br/>Unique identifier"]
    ActionDict --> Note["note: str<br/>Human-readable description"]
    ActionDict --> Parameters["parameters: dict<br/>Parameter definitions"]
    
    Parameters --> ParamName["Parameter name<br/>(e.g., 'x', 'y', 'text')"]
    
    ParamName --> Type["type: Python type<br/>(int, float, str, list)"]
    ParamName --> Range["range: list or None<br/>Valid values"]
    ParamName --> Optional["optional: bool<br/>Required or optional"]
    
    style ActionDict fill:#f9f9f9,stroke:#333
    style Parameters fill:#f9f9f9,stroke:#333
    style ParamName fill:#f9f9f9,stroke:#333
```

**Example Structure:**

```python
{
    "action_type": "CLICK",
    "note": "click the left button if the button not specified...",
    "parameters": {
        "button": {
            "type": str,
            "range": ["left", "right", "middle"],
            "optional": True,
        },
        "x": {
            "type": float,
            "range": [0, X_MAX],
            "optional": True,
        },
        # ... more parameters
    }
}
```

This structured definition allows for:
- Runtime validation of action parameters
- Generation of action space documentation
- Conversion between different action space formats
- Type checking and constraint enforcement

**Sources:** [OSWorld-main/desktop_env/actions.py:6-203]()

---

## Screen Coordinate System

The action space uses absolute screen coordinates for all position-based mouse actions. The coordinate system is defined by two constants at the module level:

| Constant | Default Value | Description |
|----------|---------------|-------------|
| `X_MAX` | 1920 | Maximum horizontal screen coordinate (width) |
| `Y_MAX` | 1080 | Maximum vertical screen coordinate (height) |

**Coordinate System:**
- Origin (0, 0) is at the top-left corner of the screen
- X-axis increases from left to right: `[0, X_MAX)`
- Y-axis increases from top to bottom: `[0, Y_MAX)`
- All coordinates are floating-point values for sub-pixel precision

**Note:** The comment at [OSWorld-main/desktop_env/actions.py:1]() indicates these are TODO items to be dynamically retrieved from the VM's actual screen resolution. Currently, they default to 1920×1080 but can be overridden via environment variables `SCREEN_WIDTH` and `SCREEN_HEIGHT` when initializing `DesktopEnv` [OSWorld-main/desktop_env/desktop_env.py:107]().

**Sources:** [OSWorld-main/desktop_env/actions.py:1-2](), [OSWorld-main/desktop_env/desktop_env.py:107]()

---

## Keyboard Keys

The `KEYBOARD_KEYS` constant [OSWorld-main/desktop_env/actions.py:4]() defines all valid keyboard keys that can be used with keyboard actions. The list includes:

**Character Keys:**
- Alphanumeric: `'a'` through `'z'`, `'0'` through `'9'`
- Special characters: `'!'`, `'@'`, `'#'`, `'$'`, `'%'`, `'&'`, `'*'`, etc.
- Punctuation: `','`, `'.'`, `'/'`, `':'`, `';'`, `'?'`, etc.

**Modifier Keys:**
- `'shift'`, `'shiftleft'`, `'shiftright'`
- `'ctrl'`, `'ctrlleft'`, `'ctrlright'`
- `'alt'`, `'altleft'`, `'altright'`
- `'win'`, `'winleft'`, `'winright'`

**Function Keys:**
- `'f1'` through `'f24'`

**Navigation Keys:**
- Arrow keys: `'up'`, `'down'`, `'left'`, `'right'`
- `'home'`, `'end'`, `'pageup'`, `'pagedown'`

**Special Keys:**
- `'enter'`, `'return'`, `'tab'`, `'backspace'`, `'delete'`
- `'esc'`, `'escape'`, `'space'`
- `'capslock'`, `'numlock'`, `'scrolllock'`

**System Keys:**
- Media controls: `'volumeup'`, `'volumedown'`, `'volumemute'`
- Browser controls: `'browserback'`, `'browserforward'`, `'browserhome'`
- `'printscreen'`, `'pause'`, `'sleep'`

The complete list contains approximately 200 keys, providing comprehensive keyboard coverage for desktop automation tasks.

**Sources:** [OSWorld-main/desktop_env/actions.py:4]()

---

## Action Execution Flow

Actions are executed through the `DesktopEnv.step()` method, which processes different action formats and delegates execution to the appropriate controller.

```mermaid
sequenceDiagram
    participant Agent
    participant DesktopEnv
    participant Validator["Action Validator<br/>(implicit)"]
    participant Controller["PythonController"]
    participant VM["Virtual Machine"]
    
    Agent->>DesktopEnv: step(action, pause=2)
    DesktopEnv->>DesktopEnv: Increment _step_no
    DesktopEnv->>DesktopEnv: Append to action_history
    DesktopEnv->>DesktopEnv: Mark is_environment_used=True
    
    alt Control Actions (WAIT, FAIL, DONE)
        DesktopEnv->>DesktopEnv: Handle special action
        Note over DesktopEnv: WAIT: sleep(pause)<br/>FAIL: done=True, info={'fail':True}<br/>DONE: done=True, info={'done':True}
    end
    
    alt action_space == "computer_13"
        DesktopEnv->>Controller: execute_action(action)
        Controller->>VM: Execute structured action
    else action_space == "pyautogui" or "claude_computer_use"
        DesktopEnv->>DesktopEnv: _fix_pyautogui_less_than_bug(command)
        DesktopEnv->>Controller: execute_python_command(fixed_command)
        Controller->>VM: Execute Python code
    end
    
    VM-->>Controller: Action executed
    Controller-->>DesktopEnv: Action complete
    
    DesktopEnv->>DesktopEnv: sleep(pause)
    DesktopEnv->>DesktopEnv: _get_obs()
    DesktopEnv-->>Agent: observation, reward, done, info
```

### Execution Process

1. **Action Reception** [OSWorld-main/desktop_env/desktop_env.py:381-383]()
   - Increment step counter
   - Append action to history
   - Mark environment as used

2. **Control Action Handling** [OSWorld-main/desktop_env/desktop_env.py:393-401]()
   - Special handling for WAIT, FAIL, DONE actions
   - Set termination flags and info dictionaries

3. **Format-Specific Execution** [OSWorld-main/desktop_env/desktop_env.py:403-419]()
   - **computer_13**: Direct action dictionary execution via `controller.execute_action()`
   - **pyautogui/claude_computer_use**: Python command string execution via `controller.execute_python_command()`

4. **PyAutoGUI Bug Fix** [OSWorld-main/desktop_env/desktop_env.py:413-418]()
   - Apply `_fix_pyautogui_less_than_bug()` to fix '<' character issue
   - Handles both string and dictionary action formats

5. **Pause and Observation** [OSWorld-main/desktop_env/desktop_env.py:420-422]()
   - Apply pause delay (default 2 seconds)
   - Capture and return observation

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:381-423]()

---

## PyAutoGUI Bug Fix

The system includes a workaround for a known PyAutoGUI bug where typing the `<` character produces `>` instead. This issue is documented in [PyAutoGUI issue #198](https://github.com/asweigart/pyautogui/issues/198) and [OSWorld issue #257](https://github.com/xlang-ai/OSWorld/issues/257).

### Fix Implementation

The `_fix_pyautogui_less_than_bug()` function [OSWorld-main/desktop_env/desktop_env.py:26-92]() automatically transforms problematic commands:

**Transformation Strategy:**

```mermaid
graph TB
    Input["Input Command<br/>with '<' character"]
    
    Input --> PressPattern["Pattern: pyautogui.press('<')"]
    Input --> TypewritePattern["Pattern: pyautogui.typewrite('...<...')"]
    
    PressPattern --> PressReplace["Replace with:<br/>pyautogui.hotkey('shift', ',')"]
    
    TypewritePattern --> Split["Split string by '<'"]
    Split --> Rebuild["Rebuild as sequence:<br/>1. typewrite(part1)<br/>2. hotkey('shift', ',')<br/>3. typewrite(part2)<br/>..."]
    
    PressReplace --> Output["Fixed Command"]
    Rebuild --> Output
```

**Pattern Matching:**

1. **Press Pattern** [OSWorld-main/desktop_env/desktop_env.py:42-49]()
   - Matches: `pyautogui.press('<')` or `pyautogui.press('\u003c')`
   - Replaces with: `pyautogui.hotkey("shift", ",")`

2. **Typewrite Pattern** [OSWorld-main/desktop_env/desktop_env.py:52-90]()
   - Matches: `pyautogui.typewrite('...<...')`
   - Splits string by `<` characters
   - Reconstructs as sequence of typewrite and hotkey calls
   - Handles Unicode escape sequences (`\u003c`)

**Example Transformation:**

```python
# Before fix
pyautogui.typewrite('x<y')

# After fix
pyautogui.typewrite('x'); pyautogui.hotkey("shift", ","); pyautogui.typewrite('y')
```

The fix is automatically applied during action execution in the `step()` method [OSWorld-main/desktop_env/desktop_env.py:413-418]() for both string and dictionary action formats.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:26-92](), [OSWorld-main/desktop_env/desktop_env.py:413-418]()

---

## Action Space Configuration

When initializing `DesktopEnv`, the action space format is specified via the `action_space` parameter:

```python
env = DesktopEnv(
    action_space="pyautogui",  # or "computer_13", "claude_computer_use", "autoglm_computer_use"
    # ... other parameters
)
```

The configuration affects:
- How actions are validated
- How actions are parsed and executed
- Which action formats agents must produce

For details on implementing agents that work with different action space formats, see [Agent Interface](#8.1). For a comprehensive reference of all actions with usage examples, see [Action Space Reference](#10.1).

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:105](), [OSWorld-main/desktop_env/desktop_env.py:188-189]()

---

# Page: Controllers

# Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/desktop_env/controllers/__init__.py](OSWorld-main/desktop_env/controllers/__init__.py)
- [OSWorld-main/desktop_env/controllers/python.py](OSWorld-main/desktop_env/controllers/python.py)
- [OSWorld-main/desktop_env/controllers/setup.py](OSWorld-main/desktop_env/controllers/setup.py)

</details>



This document describes the controller components in OSWorld that handle communication with and control of the virtual machine environment. Controllers serve as the interface layer between the DesktopEnv orchestrator and the VM, managing action execution, observation retrieval, and environment setup.

For information about the action space available to controllers, see [Action Space](#3.2). For details about observation types returned by controllers, see [Observation Types](#3.4). For the DesktopEnv interface that uses these controllers, see [DesktopEnv Interface](#3.1).

## Overview

OSWorld provides two primary controller classes that interact with the VM through HTTP endpoints:

| Controller | Purpose | Primary Use Case |
|------------|---------|------------------|
| `PythonController` | Action execution and observation retrieval | During task execution loop |
| `SetupController` | Environment configuration and initialization | During environment reset |

Both controllers communicate with an HTTP server running on the VM (default port 5000) and use retry logic to handle transient network issues.

**Sources:** [OSWorld-main/desktop_env/controllers/python.py:1-573](), [OSWorld-main/desktop_env/controllers/setup.py:1-941]()

## Controller Architecture

```mermaid
graph TB
    subgraph "DesktopEnv Layer"
        DesktopEnv["DesktopEnv"]
    end
    
    subgraph "Controller Layer"
        PythonController["PythonController<br/>desktop_env/controllers/python.py"]
        SetupController["SetupController<br/>desktop_env/controllers/setup.py"]
    end
    
    subgraph "VM HTTP Server :5000"
        ExecuteEndpoint["/execute<br/>Command execution"]
        ScreenshotEndpoint["/screenshot<br/>Screenshot capture"]
        AccessibilityEndpoint["/accessibility<br/>A11y tree"]
        TerminalEndpoint["/terminal<br/>Terminal output"]
        FileEndpoint["/file<br/>File download"]
        SetupEndpoints["/setup/*<br/>Setup operations"]
        RunPythonEndpoint["/run_python<br/>Python script"]
        RunBashEndpoint["/run_bash_script<br/>Bash script"]
    end
    
    subgraph "VM Services"
        PyAutoGUI["PyAutoGUI<br/>Desktop automation"]
        ChromeCDP["Chrome CDP :9222<br/>Browser control"]
        FileSystem["File System"]
    end
    
    DesktopEnv -->|"reset()"| SetupController
    DesktopEnv -->|"step(), observe()"| PythonController
    
    PythonController -->|"execute_action()"| ExecuteEndpoint
    PythonController -->|"get_screenshot()"| ScreenshotEndpoint
    PythonController -->|"get_accessibility_tree()"| AccessibilityEndpoint
    PythonController -->|"get_terminal_output()"| TerminalEndpoint
    PythonController -->|"get_file()"| FileEndpoint
    PythonController -->|"run_python_script()"| RunPythonEndpoint
    PythonController -->|"run_bash_script()"| RunBashEndpoint
    
    SetupController -->|"setup()"| SetupEndpoints
    SetupController -->|"Chrome operations"| ChromeCDP
    
    ExecuteEndpoint --> PyAutoGUI
    ScreenshotEndpoint --> PyAutoGUI
    SetupEndpoints --> FileSystem
    SetupEndpoints --> PyAutoGUI
```

**Sources:** [OSWorld-main/desktop_env/controllers/python.py:14-23](), [OSWorld-main/desktop_env/controllers/setup.py:41-53]()

## PythonController

### Initialization and Configuration

The `PythonController` class is initialized with VM connection parameters and a package prefix for command execution:

```python
PythonController(
    vm_ip: str,
    server_port: int,
    pkgs_prefix: str = "import pyautogui; import time; pyautogui.FAILSAFE = False; {command}"
)
```

**Key attributes:**
- `vm_ip`: IP address of the VM
- `http_server`: Formatted URL `http://{vm_ip}:{server_port}`
- `pkgs_prefix`: Python imports and setup code prepended to each command
- `retry_times`: Number of retries for failed requests (default: 3)
- `retry_interval`: Seconds between retries (default: 5)

**Sources:** [OSWorld-main/desktop_env/controllers/python.py:14-22]()

### Action Execution

The `execute_action()` method translates high-level action dictionaries into pyautogui commands that are executed on the VM:

```mermaid
graph LR
    ActionDict["Action Dictionary<br/>{action_type, parameters}"]
    ExecuteAction["execute_action()"]
    CommandGen["Command Generation<br/>Pyautogui code"]
    ExecutePython["execute_python_command()"]
    HTTPPost["HTTP POST /execute"]
    PyAutoGUI["PyAutoGUI on VM"]
    
    ActionDict --> ExecuteAction
    ExecuteAction --> CommandGen
    CommandGen --> ExecutePython
    ExecutePython --> HTTPPost
    HTTPPost --> PyAutoGUI
```

**Supported action types:**

| Action Type | Parameters | Generated Command |
|-------------|------------|-------------------|
| `MOVE_TO` | `x`, `y` | `pyautogui.moveTo(x, y, duration, tween)` |
| `CLICK` | `button`, `x`, `y`, `num_clicks` (optional) | `pyautogui.click(button, x, y, clicks)` |
| `MOUSE_DOWN` | `button` (optional) | `pyautogui.mouseDown(button)` |
| `MOUSE_UP` | `button` (optional) | `pyautogui.mouseUp(button)` |
| `RIGHT_CLICK` | `x`, `y` (optional) | `pyautogui.rightClick(x, y)` |
| `DOUBLE_CLICK` | `x`, `y` (optional) | `pyautogui.doubleClick(x, y)` |
| `DRAG_TO` | `x`, `y` | `pyautogui.dragTo(x, y, duration, button)` |
| `SCROLL` | `dx`, `dy` | `pyautogui.hscroll(dx); pyautogui.vscroll(dy)` |
| `TYPING` | `text` | `pyautogui.typewrite(text)` |
| `PRESS` | `key` | `pyautogui.press(key)` |
| `KEY_DOWN` | `key` | `pyautogui.keyDown(key)` |
| `KEY_UP` | `key` | `pyautogui.keyUp(key)` |
| `HOTKEY` | `keys` (list) | `pyautogui.hotkey(key1, key2, ...)` |

Mouse movements include randomized easing functions and durations for more natural interaction patterns.

**Sources:** [OSWorld-main/desktop_env/controllers/python.py:241-407]()

### Observation Retrieval

The controller provides methods for retrieving different types of observations from the VM:

#### Screenshot Capture

```python
get_screenshot() -> Optional[bytes]
```

Returns PNG or JPEG screenshot bytes with cursor visible. Includes validation of image magic bytes to ensure valid image data.

**Sources:** [OSWorld-main/desktop_env/controllers/python.py:42-68]()

#### Accessibility Tree

```python
get_accessibility_tree() -> Optional[str]
```

Returns JSON string containing the accessibility tree structure of visible UI elements. Used for agents that need structured UI information.

**Sources:** [OSWorld-main/desktop_env/controllers/python.py:70-90]()

#### Terminal Output

```python
get_terminal_output() -> Optional[str]
```

Returns current terminal output for tasks involving command-line interactions.

**Sources:** [OSWorld-main/desktop_env/controllers/python.py:92-112]()

#### File Retrieval

```python
get_file(file_path: str) -> Optional[bytes]
```

Downloads a file from the VM for evaluation purposes. Used by file-based getters to verify task results.

**Sources:** [OSWorld-main/desktop_env/controllers/python.py:114-134]()

### Script Execution

The controller provides two methods for executing scripts on the VM:

#### Python Script Execution

```python
run_python_script(script: str) -> Optional[Dict[str, Any]]
```

Executes Python code on the VM and returns:
- `status`: "success" or "error"
- `output`: Script stdout
- `error`: Script stderr
- `message`: Status message

**Sources:** [OSWorld-main/desktop_env/controllers/python.py:165-187]()

#### Bash Script Execution

```python
run_bash_script(
    script: str, 
    timeout: int = 30,
    working_dir: Optional[str] = None
) -> Optional[Dict[str, Any]]
```

Executes bash scripts with configurable timeout and working directory. Returns:
- `status`: "success" or "error"
- `output`: Script stdout
- `error`: Script stderr
- `returncode`: Exit code

**Sources:** [OSWorld-main/desktop_env/controllers/python.py:189-239]()

### Recording Capabilities

The controller supports screen recording for task execution:

```python
start_recording()  # Begin recording
end_recording(dest: str)  # Stop and save video to dest
```

**Sources:** [OSWorld-main/desktop_env/controllers/python.py:410-454]()

### VM Information Retrieval

The controller provides methods to query VM state:

| Method | Returns | Purpose |
|--------|---------|---------|
| `get_vm_platform()` | Platform name | OS detection (Windows/Linux/Darwin) |
| `get_vm_screen_size()` | `{width, height}` | Screen dimensions |
| `get_vm_window_size(app_class_name)` | `{width, height}` | Specific window dimensions |
| `get_vm_wallpaper()` | Image bytes | Current wallpaper |
| `get_vm_desktop_path()` | Path string | Desktop directory path |
| `get_vm_directory_tree(path)` | Directory structure | File listing |

**Sources:** [OSWorld-main/desktop_env/controllers/python.py:457-572]()

## SetupController

### Initialization and Configuration

The `SetupController` class handles environment preparation with configuration for multiple VM services:

```python
SetupController(
    vm_ip: str,
    server_port: int = 5000,
    chromium_port: int = 9222,
    vlc_port: int = 8080,
    cache_dir: str = "cache",
    client_password: str = "",
    screen_width: int = 1920,
    screen_height: int = 1080
)
```

**Key attributes:**
- `http_server_setup_root`: Base URL for setup endpoints (`http://{vm_ip}:{server_port}/setup`)
- `chromium_port`: Chrome DevTools Protocol port
- `cache_dir`: Local directory for caching downloaded files
- `use_proxy`: Whether to use proxy for network operations
- `client_password`: VM user password for sudo operations

**Sources:** [OSWorld-main/desktop_env/controllers/setup.py:41-56]()

### Setup Workflow

The `setup()` method processes a configuration list to prepare the VM environment:

```mermaid
graph TD
    ConfigList["Setup Config List<br/>[{type, parameters}, ...]"]
    CheckConnection["Connection Check<br/>Max 20 retries"]
    IterateConfigs["Iterate Config Items"]
    GetSetupFunc["Get _{type}_setup method"]
    ExecuteSetup["Execute setup(**parameters)"]
    NextConfig{"More configs?"}
    Complete["Setup Complete"]
    
    ConfigList --> CheckConnection
    CheckConnection -->|"Connected"| IterateConfigs
    CheckConnection -->|"Failed"| Error["Return False"]
    IterateConfigs --> GetSetupFunc
    GetSetupFunc --> ExecuteSetup
    ExecuteSetup --> NextConfig
    NextConfig -->|"Yes"| IterateConfigs
    NextConfig -->|"No"| Complete
```

Each configuration item's `type` field maps to a method `_{type}_setup()` that is called with the corresponding `parameters`.

**Sources:** [OSWorld-main/desktop_env/controllers/setup.py:58-107]()

### File Operations

#### Download Setup

```python
_download_setup(files: List[Dict[str, str]])
```

Downloads files from URLs to the VM with local caching:
- Downloads to local cache using UUID-based filenames
- Uploads cached files to VM at specified paths
- Supports resumable downloads with retry logic
- Uses proxy if configured via `download_proxy` environment variable

**Configuration:**
```json
{
  "type": "download",
  "parameters": {
    "files": [
      {"url": "https://...", "path": "/home/user/file.txt"}
    ]
  }
}
```

**Sources:** [OSWorld-main/desktop_env/controllers/setup.py:109-202]()

#### Upload Setup

```python
_upload_file_setup(files: List[Dict[str, str]])
```

Uploads files from local filesystem to VM with retry logic and exponential backoff.

**Configuration:**
```json
{
  "type": "upload_file",
  "parameters": {
    "files": [
      {"local_path": "./local/file.txt", "path": "/home/user/file.txt"}
    ]
  }
}
```

**Sources:** [OSWorld-main/desktop_env/controllers/setup.py:204-273]()

### Application Management

#### Open Setup

```python
_open_setup(path: str)
```

Opens a file or application using the default program. Server-side operation can take up to 30 minutes for large files.

**Sources:** [OSWorld-main/desktop_env/controllers/setup.py:297-315]()

#### Launch Setup

```python
_launch_setup(command: Union[str, List[str]], shell: bool = False)
```

Launches an application or command. Automatically adds proxy configuration for Chrome if `use_proxy` is enabled.

**Sources:** [OSWorld-main/desktop_env/controllers/setup.py:317-339]()

#### Execute Setup

```python
_execute_setup(
    command: List[str],
    stdout: str = "",
    stderr: str = "",
    shell: bool = False,
    until: Optional[Dict[str, Any]] = None
)
```

Executes commands with optional blocking until conditions are met:
- `until["returncode"]`: Block until specific return code
- `until["stdout"]`: Block until substring appears in stdout
- `until["stderr"]`: Block until substring appears in stderr

Supports screen dimension placeholders: `{SCREEN_WIDTH}`, `{SCREEN_HEIGHT}`, `{SCREEN_WIDTH_HALF}`, `{SCREEN_HEIGHT_HALF}`, `{CLIENT_PASSWORD}`

**Sources:** [OSWorld-main/desktop_env/controllers/setup.py:341-418]()

#### Execute with Verification

```python
_execute_with_verification_setup(
    command: List[str],
    verification: Dict[str, Any] = None,
    max_wait_time: int = 10,
    check_interval: float = 1.0,
    shell: bool = False
)
```

Executes commands with post-execution verification:
- `verification["window_exists"]`: Verify window appears
- `verification["command_success"]`: Verify command succeeds

**Sources:** [OSWorld-main/desktop_env/controllers/setup.py:420-469]()

#### Window Management

```python
_activate_window_setup(window_name: str, strict: bool = False, by_class: bool = False)
_close_window_setup(window_name: str, strict: bool = False, by_class: bool = False)
```

Activates or closes windows by name or class. Used to ensure specific windows are focused before task execution.

**Sources:** [OSWorld-main/desktop_env/controllers/setup.py:490-526]()

### Network Configuration

#### Proxy Setup

```python
_proxy_setup(client_password: str = "")
```

Configures system-wide proxy using a proxy pool:

```mermaid
graph TB
    ProxyPool["Global Proxy Pool<br/>ProxyInfo objects"]
    GetProxy["get_next_proxy()"]
    ConfigTinyproxy["Configure Tinyproxy<br/>Port 18888"]
    SetEnvVars["Set Environment Variables<br/>http_proxy, https_proxy"]
    LaunchProxy["Launch tinyproxy -d"]
    MarkSuccess["mark_proxy_success()"]
    
    ProxyPool --> GetProxy
    GetProxy --> ConfigTinyproxy
    ConfigTinyproxy --> SetEnvVars
    SetEnvVars --> LaunchProxy
    LaunchProxy --> MarkSuccess
    MarkSuccess -->|"Failed"| GetProxy
```

The proxy configuration:
1. Retrieves proxy from global pool (initialized from `PROXY_CONFIG_FILE`)
2. Installs and configures `tinyproxy` as local proxy server on port 18888
3. Sets upstream proxy to selected proxy from pool
4. Configures environment variables for system-wide proxy
5. Marks proxy as success/failure for pool management

**Sources:** [OSWorld-main/desktop_env/controllers/setup.py:530-596]()

### Browser Operations

#### Chrome Tab Management

```python
_chrome_open_tabs_setup(urls_to_open: List[str])
_chrome_close_tabs_setup(urls_to_close: List[str])
```

Opens or closes Chrome tabs using Playwright's Chrome DevTools Protocol connection. Connects to Chrome on port 9222 with retry logic (up to 15 attempts).

**Open tabs workflow:**
1. Connect to Chrome via CDP at `http://{vm_ip}:9222`
2. Use existing browser context (default profile)
3. Create new pages for each URL
4. Close default empty tab after first URL loads

**Close tabs workflow:**
1. Connect to Chrome via CDP
2. Iterate through open pages
3. Compare URLs using `compare_urls()` utility
4. Close matching tabs

**Sources:** [OSWorld-main/desktop_env/controllers/setup.py:599-688]()

#### Browse History Setup

```python
_update_browse_history_setup(**config)
```

Injects fake browsing history into Chrome's History database:
1. Downloads empty history database template from HuggingFace
2. Populates with specified URLs, titles, and timestamps
3. Uploads modified database to VM's Chrome profile directory
4. Adjusts file permissions

History items specify:
- `url`: URL to add to history
- `title`: Page title
- `visit_time_from_now_in_seconds`: Relative timestamp

**Sources:** [OSWorld-main/desktop_env/controllers/setup.py:834-940]()

### External Service Integration

#### Google Drive Setup

```python
_googledrive_setup(**config)
```

Manages Google Drive state using PyDrive:

**Supported operations:**

| Operation | Parameters | Description |
|-----------|------------|-------------|
| `delete` | `query`, `trash` | Delete files/folders matching query |
| `mkdirs` | `path` | Create directory structure |
| `upload` | `url`, `path` | Download file and upload to Drive |

Uses OAuth2 credentials from `settings_file` (default: `evaluation_examples/settings/googledrive/settings.yml`).

**Sources:** [OSWorld-main/desktop_env/controllers/setup.py:691-772]()

#### Login Setup

```python
_login_setup(**config)
```

Automates login to web services using Playwright:

**Supported platforms:**
- `googledrive`: Logs into Google Drive with email/password from settings file

Login workflow:
1. Opens service URL in new Chrome tab via CDP
2. Fills email field and clicks next
3. Waits for password field
4. Fills password and submits
5. Waits for page load

**Sources:** [OSWorld-main/desktop_env/controllers/setup.py:774-832]()

### Additional Setup Methods

#### Other Setup Types

| Method | Purpose |
|--------|---------|
| `_change_wallpaper_setup(path)` | Sets VM wallpaper |
| `_sleep_setup(seconds)` | Pauses setup execution |
| `_command_setup(command)` | Alias for `_execute_setup()` |

**Sources:** [OSWorld-main/desktop_env/controllers/setup.py:275-475]()

## HTTP Communication Protocol

Both controllers communicate with the VM through a standardized HTTP protocol:

```mermaid
graph LR
    subgraph "Controller (Host)"
        Method["Controller Method"]
        Payload["JSON Payload"]
        HTTPRequest["HTTP POST/GET"]
        RetryLoop["Retry Loop<br/>3 attempts, 5s interval"]
    end
    
    subgraph "VM HTTP Server :5000"
        Endpoint["Endpoint Handler"]
        Execute["Execute Operation"]
        Response["JSON/Binary Response"]
    end
    
    Method --> Payload
    Payload --> HTTPRequest
    HTTPRequest --> RetryLoop
    RetryLoop -->|"Request"| Endpoint
    Endpoint --> Execute
    Execute --> Response
    Response -->|"Success"| Method
    Response -->|"Error"| RetryLoop
    RetryLoop -->|"Max retries"| Error["Return None/Error"]
```

**Common endpoints:**

| Endpoint | Method | Purpose | Response |
|----------|--------|---------|----------|
| `/execute` | POST | Execute command | `{output, error, returncode}` |
| `/screenshot` | GET | Get screenshot | Binary image data |
| `/accessibility` | GET | Get accessibility tree | `{AT: json_string}` |
| `/terminal` | GET | Get terminal output | `{output: string}` |
| `/file` | POST | Download file | Binary file data |
| `/run_python` | POST | Run Python script | `{status, output, error}` |
| `/run_bash_script` | POST | Run bash script | `{status, output, error, returncode}` |
| `/setup/upload` | POST | Upload file | Status message |
| `/setup/open_file` | POST | Open file | Status message |
| `/setup/launch` | POST | Launch application | Status message |
| `/setup/execute` | POST | Execute command | `{output, error, returncode}` |
| `/setup/activate_window` | POST | Activate window | Status message |
| `/setup/close_window` | POST | Close window | Status message |

**Sources:** [OSWorld-main/desktop_env/controllers/python.py:14-572](), [OSWorld-main/desktop_env/controllers/setup.py:41-941]()

## Error Handling and Retry Logic

Both controllers implement consistent error handling patterns:

### Retry Configuration

- **Default retries:** 3 attempts for PythonController, 20 for SetupController connection check
- **Retry interval:** 5 seconds between attempts
- **Timeout values:** 
  - Standard requests: 10 seconds (GET), 90 seconds (command execution)
  - File uploads: 600 seconds (10 minutes)
  - File opens: 1810 seconds (30 minutes)

### Error Handling Patterns

1. **Network errors:** Caught as `requests.exceptions.RequestException`, logged, and retried
2. **Timeout errors:** Special handling for `requests.exceptions.ReadTimeout`, typically breaks retry loop
3. **Invalid responses:** Validation of response format (e.g., image magic bytes) before accepting
4. **Status codes:** Non-200 status codes logged as errors and trigger retry

**Example retry loop:**
```python
for attempt in range(self.retry_times):
    try:
        response = requests.post(url, data=payload, timeout=timeout)
        if response.status_code == 200:
            return response.json()
        else:
            logger.error(f"Failed. Status code: {response.status_code}")
    except requests.exceptions.RequestException as e:
        logger.error(f"Error occurred: {e}")
    time.sleep(self.retry_interval)
return None
```

**Sources:** [OSWorld-main/desktop_env/controllers/python.py:42-572](), [OSWorld-main/desktop_env/controllers/setup.py:74-107]()

---

# Page: Observation Types

# Observation Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/desktop_env/controllers/python.py](OSWorld-main/desktop_env/controllers/python.py)
- [OSWorld-main/desktop_env/desktop_env.py](OSWorld-main/desktop_env/desktop_env.py)

</details>



This document describes the observation types available in OSWorld's desktop environment. Observations provide agents with information about the current state of the virtual machine, including visual data (screenshots), structured UI information (accessibility trees), and command-line output (terminal). For information about how observations are used within the DesktopEnv interface, see [DesktopEnv Interface](#3.1). For details about controllers that retrieve these observations, see [Controllers](#3.3).

## Overview

The OSWorld environment provides multimodal observations to agents through the `PythonController` class, which communicates with an HTTP server running inside the VM on port 5000. Each observation type is retrieved through dedicated HTTP endpoints and includes built-in retry logic for reliability.

```mermaid
graph TB
    subgraph "Agent Interaction"
        Agent["Agent"]
        DesktopEnv["DesktopEnv"]
    end
    
    subgraph "Observation Retrieval"
        GetObs["_get_obs()"]
        PythonController["PythonController"]
    end
    
    subgraph "HTTP Endpoints (VM Port 5000)"
        ScreenshotEndpoint["/screenshot"]
        AccessibilityEndpoint["/accessibility"]
        TerminalEndpoint["/terminal"]
        FileEndpoint["/file"]
    end
    
    subgraph "VM State"
        Display["Display State"]
        A11yTree["Accessibility Tree"]
        TerminalBuffer["Terminal Buffer"]
        FileSystem["File System"]
    end
    
    Agent -->|"reset() / step()"| DesktopEnv
    DesktopEnv -->|"calls"| GetObs
    GetObs -->|"get_screenshot()"| PythonController
    GetObs -->|"get_accessibility_tree()"| PythonController
    GetObs -->|"get_terminal_output()"| PythonController
    
    PythonController -->|"HTTP GET"| ScreenshotEndpoint
    PythonController -->|"HTTP GET"| AccessibilityEndpoint
    PythonController -->|"HTTP GET"| TerminalEndpoint
    PythonController -->|"HTTP POST"| FileEndpoint
    
    ScreenshotEndpoint -->|"reads"| Display
    AccessibilityEndpoint -->|"reads"| A11yTree
    TerminalEndpoint -->|"reads"| TerminalBuffer
    FileEndpoint -->|"reads"| FileSystem
```

**Sources:** [desktop_env/desktop_env.py:306-314](), [desktop_env/controllers/python.py:14-23]()

## Observation Structure

The `_get_obs()` method in `DesktopEnv` packages observations into a dictionary returned to the agent after `reset()` and `step()` calls. The structure includes optional fields based on environment configuration.

```mermaid
graph LR
    GetObs["_get_obs()"]
    ObsDict["Observation Dictionary"]
    
    Screenshot["screenshot: bytes"]
    A11yTree["accessibility_tree: str | None"]
    Terminal["terminal: str | None"]
    Instruction["instruction: str"]
    
    GetObs -->|"constructs"| ObsDict
    ObsDict -->|"always"| Screenshot
    ObsDict -->|"if require_a11y_tree=True"| A11yTree
    ObsDict -->|"if require_terminal=True"| Terminal
    ObsDict -->|"always"| Instruction
```

| Field | Type | Always Present | Configuration Flag | Description |
|-------|------|----------------|-------------------|-------------|
| `screenshot` | `bytes` | Yes | N/A | PNG or JPEG image of the VM screen |
| `accessibility_tree` | `str \| None` | No | `require_a11y_tree` | UI hierarchy in text format |
| `terminal` | `str \| None` | No | `require_terminal` | Output from terminal session |
| `instruction` | `str` | Yes | N/A | Task instruction text |

**Sources:** [desktop_env/desktop_env.py:306-314](), [desktop_env/desktop_env.py:109-110]()

## Screenshot Observations

Screenshots provide visual observations of the VM's display state, captured with the cursor visible. The `get_screenshot()` method retrieves PNG or JPEG image data from the VM.

### Retrieval Process

The screenshot retrieval process includes validation to ensure the returned data contains valid image bytes:

```mermaid
sequenceDiagram
    participant Controller as PythonController
    participant HTTP as HTTP Server (VM:5000)
    participant Validation as _is_valid_image_response()
    
    loop Retry up to 3 times
        Controller->>HTTP: GET /screenshot
        HTTP-->>Controller: Status 200 + image bytes
        Controller->>Validation: Check magic bytes
        alt Valid PNG (0x89504E470D0A1A0A)
            Validation-->>Controller: True
            Controller-->>Controller: Return image bytes
        else Valid JPEG (0xFFD8FF)
            Validation-->>Controller: True
            Controller-->>Controller: Return image bytes
        else Invalid format
            Validation-->>Controller: False
            Controller->>Controller: Wait 5s, retry
        end
    end
    
    alt All retries failed
        Controller-->>Controller: Return None
    end
```

### Implementation Details

The `get_screenshot()` method uses magic byte validation to ensure image integrity:

- **PNG validation**: Checks for magic bytes `b"\x89PNG\r\n\x1a\n"` (8 bytes)
- **JPEG validation**: Checks for magic bytes `b"\xff\xd8\xff"` (3 bytes)
- **Fallback validation**: Accepts if `Content-Type` header indicates image format
- **Retry logic**: 3 attempts with 5-second intervals between retries
- **Timeout**: 10-second HTTP timeout per request

| Parameter | Value | Purpose |
|-----------|-------|---------|
| HTTP Method | GET | Read-only operation |
| Endpoint | `/screenshot` | Server route |
| Timeout | 10 seconds | Per-request limit |
| Retry Attempts | 3 | Maximum retries |
| Retry Interval | 5 seconds | Delay between attempts |

**Sources:** [desktop_env/controllers/python.py:42-68](), [desktop_env/controllers/python.py:24-40]()

## Accessibility Tree Observations

The accessibility tree provides a structured, text-based representation of the UI hierarchy. This observation type is only available when `require_a11y_tree=True` is set during environment initialization.

### Data Format

The accessibility tree is returned as a JSON string containing the `"AT"` field. The exact structure depends on the UI framework and operating system:

```mermaid
graph TB
    A11yEndpoint["/accessibility Endpoint"]
    JSONResponse["JSON Response"]
    ATField["AT Field (string)"]
    TreeStructure["UI Hierarchy Tree"]
    
    A11yEndpoint -->|"returns"| JSONResponse
    JSONResponse -->|"contains"| ATField
    ATField -->|"represents"| TreeStructure
    
    TreeStructure -->|"includes"| WindowNodes["Window Nodes"]
    TreeStructure -->|"includes"| ControlNodes["Control Nodes"]
    TreeStructure -->|"includes"| TextNodes["Text Nodes"]
```

### Retrieval Process

The `get_accessibility_tree()` method retrieves and extracts the accessibility tree data:

1. Sends HTTP GET request to `/accessibility` endpoint
2. Receives JSON response with status 200
3. Extracts the `"AT"` field from the JSON
4. Returns the accessibility tree string
5. On failure, retries up to 3 times with 5-second intervals
6. Returns `None` if all attempts fail

**Sources:** [desktop_env/controllers/python.py:70-90]()

## Terminal Output Observations

Terminal output captures the text buffer from a terminal session running in the VM. This observation type is only available when `require_terminal=True` is set during environment initialization.

### Retrieval Process

The `get_terminal_output()` method follows a similar pattern to other observation getters:

```mermaid
graph LR
    GetTerminal["get_terminal_output()"]
    HTTPRequest["HTTP GET /terminal"]
    JSONResponse["JSON Response"]
    OutputField["output field"]
    
    GetTerminal -->|"sends"| HTTPRequest
    HTTPRequest -->|"returns"| JSONResponse
    JSONResponse -->|"extracts"| OutputField
    OutputField -->|"returns as string or None"| GetTerminal
```

The terminal output represents the current state of the terminal buffer, which may include:
- Command prompts
- Command output
- Error messages
- Program output from running processes

**Configuration Note**: Terminal observations are disabled by default (`require_terminal=False`) to reduce overhead when not needed.

**Sources:** [desktop_env/controllers/python.py:92-112]()

## Additional VM Information

Beyond the core observation types, `PythonController` provides methods for retrieving supplementary VM state information:

### VM Metadata

| Method | Endpoint | Return Type | Description |
|--------|----------|-------------|-------------|
| `get_vm_platform()` | `/execute` | `str` | Operating system type (Linux, Windows) |
| `get_vm_screen_size()` | `/screen_size` | `dict` | Screen dimensions (width, height) |
| `get_vm_window_size(app_class_name)` | `/window_size` | `dict` | Application window dimensions |
| `get_vm_wallpaper()` | `/wallpaper` | `bytes` | Desktop wallpaper image |
| `get_vm_desktop_path()` | `/desktop_path` | `str` | Path to desktop directory |

### File Retrieval

The `get_file(file_path)` method retrieves arbitrary files from the VM filesystem:

```mermaid
graph LR
    GetFile["get_file(file_path)"]
    HTTPPost["HTTP POST /file"]
    FileContent["File Bytes"]
    
    GetFile -->|"sends path parameter"| HTTPPost
    HTTPPost -->|"returns on success"| FileContent
    FileContent -->|"bytes or None"| GetFile
```

**Parameters:**
- `file_path` (str): Absolute or relative path to file in VM

**Returns:** 
- `bytes`: File content on success
- `None`: If file not found or retrieval fails after 3 retries

**Sources:** [desktop_env/controllers/python.py:114-134](), [desktop_env/controllers/python.py:457-483](), [desktop_env/controllers/python.py:485-505]()

## Directory Tree Retrieval

The `get_vm_directory_tree(path)` method retrieves a hierarchical representation of directory contents:

```mermaid
graph TB
    Method["get_vm_directory_tree(path)"]
    Endpoint["/list_directory"]
    Response["JSON Response"]
    DirTree["directory_tree field"]
    
    Method -->|"HTTP POST with path"| Endpoint
    Endpoint -->|"returns"| Response
    Response -->|"contains"| DirTree
    DirTree -->|"dict structure"| Method
```

**Parameters:**
- `path` (str): Directory path to list

**Returns:**
- `dict`: Nested dictionary representing directory structure
- `None`: If directory not accessible or retrieval fails

**Sources:** [desktop_env/controllers/python.py:551-572]()

## Retry and Error Handling

All observation retrieval methods implement consistent retry logic to handle transient network issues and VM state transitions:

### Retry Configuration

```mermaid
graph TB
    Start["Observation Request"]
    Attempt["Attempt Request"]
    Check{"Success?"}
    RetryCheck{"Attempts < 3?"}
    Wait["Wait 5 seconds"]
    Success["Return Data"]
    Failure["Log Error, Return None"]
    
    Start --> Attempt
    Attempt --> Check
    Check -->|"Yes"| Success
    Check -->|"No"| RetryCheck
    RetryCheck -->|"Yes"| Wait
    Wait --> Attempt
    RetryCheck -->|"No"| Failure
```

| Property | Value | Location |
|----------|-------|----------|
| Maximum Retries | 3 | `self.retry_times` |
| Retry Interval | 5 seconds | `self.retry_interval` |
| HTTP Timeout | 10-90 seconds | Varies by endpoint |
| Logging Level | INFO/ERROR | Per operation |

**Sources:** [desktop_env/controllers/python.py:21-22](), [desktop_env/controllers/python.py:47-65]()

## Usage Example

The following illustrates how observations are retrieved during a typical environment interaction:

```python
# During environment initialization
env = DesktopEnv(
    require_a11y_tree=True,   # Enable accessibility tree
    require_terminal=True      # Enable terminal output
)

# After reset() or step()
observation = env.reset(task_config)

# observation is a dictionary:
{
    "screenshot": b'\x89PNG\r\n\x1a\n...',  # PNG bytes
    "accessibility_tree": "Window(title=...)...",  # Tree string
    "terminal": "user@vm:~$ ls\nfile1.txt\n...",  # Terminal text
    "instruction": "Open the file manager..."  # Task instruction
}
```

The observation dictionary is constructed by `_get_obs()` which calls the appropriate `PythonController` methods based on configuration flags set during initialization.

**Sources:** [desktop_env/desktop_env.py:306-314](), [desktop_env/desktop_env.py:99-114]()

---

# Page: Task Execution

# Task Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/README.md](OSWorld-main/README.md)
- [OSWorld-main/desktop_env/desktop_env.py](OSWorld-main/desktop_env/desktop_env.py)

</details>



This document explains how to execute tasks in OSWorld, covering the complete task execution lifecycle from environment initialization through action execution and evaluation. Task execution follows a standard reinforcement learning pattern with `reset()`, `step()`, and `evaluate()` methods provided by the `DesktopEnv` gym interface.

For details on defining task configurations, see [Task Configuration](#4.1). For evaluation specifics, see [Evaluation System](#5). For VM provider setup, see [VM Providers](#6).

## Task Execution Lifecycle

OSWorld tasks follow a three-phase execution cycle implemented in the `DesktopEnv` class:

1. **Reset Phase**: Initialize or restore VM state and configure task environment
2. **Execution Phase**: Execute agent actions in a loop until completion or max steps
3. **Evaluation Phase**: Assess task completion by comparing result state to expected outcomes

### Reset-Step-Evaluate Flow

```mermaid
sequenceDiagram
    participant Agent
    participant DesktopEnv
    participant Provider
    participant SetupController
    participant PythonController
    participant VM

    Note over Agent,VM: RESET PHASE
    Agent->>DesktopEnv: reset(task_config)
    DesktopEnv->>DesktopEnv: _set_task_info(task_config)
    
    alt is_environment_used == True
        DesktopEnv->>Provider: revert_to_snapshot(snapshot_name)
        Provider->>VM: Restore to "init_state"
        VM-->>Provider: State restored
        DesktopEnv->>Provider: start_emulator()
        Provider->>VM: Power on
        DesktopEnv->>DesktopEnv: _start_emulator()
    else is_environment_used == False
        Note over DesktopEnv: Skip snapshot revert (optimization)
    end
    
    DesktopEnv->>SetupController: setup(config, use_proxy)
    SetupController->>VM: Download files, configure proxy, login
    VM-->>SetupController: Setup complete
    
    DesktopEnv->>DesktopEnv: _get_obs()
    DesktopEnv->>PythonController: get_screenshot()
    PythonController->>VM: HTTP :5000 /screenshot
    VM-->>PythonController: screenshot.png
    DesktopEnv-->>Agent: observation

    Note over Agent,VM: EXECUTION PHASE
    loop until done or max_steps
        Agent->>DesktopEnv: step(action)
        DesktopEnv->>DesktopEnv: _step_no += 1
        
        alt action_space == "pyautogui"
            DesktopEnv->>DesktopEnv: _fix_pyautogui_less_than_bug()
            DesktopEnv->>PythonController: execute_python_command(fixed_command)
        else action_space == "computer_13"
            DesktopEnv->>PythonController: execute_action(action)
        end
        
        PythonController->>VM: HTTP :5000 /execute
        VM-->>PythonController: execution result
        
        DesktopEnv->>DesktopEnv: _get_obs()
        DesktopEnv-->>Agent: obs, reward, done, info
    end

    Note over Agent,VM: EVALUATION PHASE
    Agent->>DesktopEnv: evaluate()
    DesktopEnv->>SetupController: setup(postconfig)
    DesktopEnv->>DesktopEnv: result_getter(self, config)
    DesktopEnv->>PythonController: Query VM state
    PythonController->>VM: HTTP :5000 (various endpoints)
    VM-->>PythonController: state data
    PythonController-->>DesktopEnv: result_state
    
    opt expected_getter exists
        DesktopEnv->>DesktopEnv: expected_getter(self, config)
        DesktopEnv-->>DesktopEnv: expected_state
    end
    
    DesktopEnv->>DesktopEnv: metric(result_state, expected_state)
    DesktopEnv-->>Agent: score (0.0 - 1.0)
```

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:242-304](), [OSWorld-main/desktop_env/desktop_env.py:381-423](), [OSWorld-main/desktop_env/desktop_env.py:425-488]()

### Reset Phase Implementation

The `reset()` method in `DesktopEnv` initializes the environment for a new task:

| Operation | Description | Code Reference |
|-----------|-------------|----------------|
| Counter Reset | Increments `_traj_no`, resets `_step_no`, clears `action_history` | [desktop_env.py:248-250]() |
| Snapshot Optimization | Checks `is_environment_used` flag to skip unnecessary snapshot reverts | [desktop_env.py:267-276]() |
| Snapshot Revert | Calls `_revert_to_snapshot()` if environment has been modified | [desktop_env.py:222-232]() |
| Emulator Start | Invokes `_start_emulator()` to power on VM and initialize controllers | [desktop_env.py:198-220]() |
| Proxy Configuration | Sets up proxy if `task_config["proxy"]` is True and `enable_proxy` is enabled | [desktop_env.py:279-281]() |
| Task Setup | Calls `SetupController.setup()` with task config | [desktop_env.py:285]() |
| Observation Return | Calls `_get_obs()` to capture initial state | [desktop_env.py:303-304]() |

The `is_environment_used` flag optimization is critical for cloud providers:

```python
# Provider-specific initialization
if self.provider_name in {"docker", "aws", "gcp", "azure", "aliyun", "volcengine"}:
    self.is_environment_used = False  # Clean state on start
elif self.provider_name in {"vmware", "virtualbox"}:
    self.is_environment_used = True   # Dirty state on start
```

This prevents unnecessary snapshot operations on AWS/Docker where instances start clean, reducing reset time from ~30 seconds to ~5 seconds per task.

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:161-166](), [OSWorld-main/desktop_env/desktop_env.py:256-276]()

### Step Phase Implementation

The `step()` method executes agent actions and returns observations:

```mermaid
graph TB
    step["step(action, pause=2)"]
    step --> increment["_step_no += 1"]
    increment --> mark_used["is_environment_used = True"]
    mark_used --> record["action_history.append(action)"]
    record --> check_special{"action in ['WAIT', 'FAIL', 'DONE']?"}
    
    check_special -->|Yes| handle_special["Handle special action"]
    handle_special --> wait_check{"action == 'WAIT'?"}
    wait_check -->|Yes| sleep["time.sleep(pause)"]
    wait_check -->|No| fail_check{"action == 'FAIL'?"}
    fail_check -->|Yes| set_fail["done=True, info={'fail': True}"]
    fail_check -->|No| set_done["done=True, info={'done': True}"]
    
    check_special -->|No| check_space{"action_space?"}
    
    check_space -->|"computer_13"| exec_action["controller.execute_action(action)"]
    check_space -->|"pyautogui"| fix_bug["_fix_pyautogui_less_than_bug(action)"]
    check_space -->|"claude_computer_use"| fix_bug
    
    fix_bug --> exec_python["controller.execute_python_command(fixed_command)"]
    
    exec_action --> pause["time.sleep(pause)"]
    exec_python --> pause
    sleep --> pause
    set_fail --> pause
    set_done --> pause
    
    pause --> get_obs["_get_obs()"]
    get_obs --> return["return obs, reward, done, info"]
```

The `_fix_pyautogui_less_than_bug()` function addresses a known PyAutoGUI issue where typing '<' produces '>' instead:

- Converts `pyautogui.press('<')` to `pyautogui.hotkey("shift", ",")`
- Splits `pyautogui.typewrite()` calls containing '<' into multiple operations
- Handles Unicode escapes like `\u003c`

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:381-423](), [OSWorld-main/desktop_env/desktop_env.py:26-92]()

### Evaluate Phase Implementation

The `evaluate()` method compares VM state against expected outcomes:

```mermaid
graph TB
    evaluate["evaluate()"]
    evaluate --> postconfig["setup_controller.setup(postconfig)"]
    postconfig --> check_infeasible{"evaluator['func'] == 'infeasible'?"}
    
    check_infeasible -->|Yes| check_fail_1{"action_history[-1] == 'FAIL'?"}
    check_fail_1 -->|Yes| return_1["return 1"]
    check_fail_1 -->|No| return_0a["return 0"]
    
    check_infeasible -->|No| check_fail_2{"action_history[-1] == 'FAIL'?"}
    check_fail_2 -->|Yes| return_0b["return 0"]
    check_fail_2 -->|No| check_multiple{"type(metric) == list?"}
    
    check_multiple -->|Yes| loop_metrics["for idx, metric in enumerate(self.metric)"]
    loop_metrics --> get_result["result_state = result_getter[idx](self, config)"]
    get_result --> check_expected{"expected_getter[idx]?"}
    check_expected -->|Yes| get_expected["expected_state = expected_getter[idx](self, config)"]
    check_expected -->|No| call_metric_no_exp["metric(result_state, **options)"]
    get_expected --> call_metric["metric(result_state, expected_state, **options)"]
    
    call_metric --> check_conj{"metric_conj?"}
    call_metric_no_exp --> check_conj
    check_conj -->|"and" & metric==0| return_0c["return 0"]
    check_conj -->|"or" & metric==1| return_1b["return 1"]
    check_conj -->|else| append["results.append(metric)"]
    
    append --> check_more{"More metrics?"}
    check_more -->|Yes| loop_metrics
    check_more -->|No| aggregate{"metric_conj?"}
    aggregate -->|"and"| avg["return sum(results)/len(results)"]
    aggregate -->|"or"| max["return max(results)"]
    
    check_multiple -->|No| single_result["result_state = result_getter(self, config)"]
    single_result --> single_expected{"expected_getter?"}
    single_expected -->|Yes| single_exp["expected_state = expected_getter(self, config)"]
    single_expected -->|No| single_metric_no_exp["return metric(result_state, **options)"]
    single_exp --> single_metric["return metric(result_state, expected_state, **options)"]
```

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:425-488]()

## Single Environment Execution

Single-threaded task execution uses `run.py`, which executes tasks sequentially in a single VM instance.

### run.py Workflow

```mermaid
graph TB
    start["run.py"]
    start --> parse["argparse: Parse CLI arguments"]
    parse --> init_env["DesktopEnv(provider_name, path_to_vm, ...)"]
    init_env --> init_agent["Initialize Agent (e.g., GPT4VAgent)"]
    init_agent --> load_tasks["Load task configs from evaluation_examples/"]
    
    load_tasks --> loop_tasks["for task_config in task_configs"]
    loop_tasks --> reset["obs = env.reset(task_config)"]
    reset --> loop_steps["for step in range(max_steps)"]
    
    loop_steps --> agent_predict["action = agent.predict(obs, task_instruction)"]
    agent_predict --> env_step["obs, reward, done, info = env.step(action)"]
    env_step --> save_trajectory["Save screenshot, action to result_dir"]
    save_trajectory --> check_done{"done?"}
    
    check_done -->|Yes| evaluate["score = env.evaluate()"]
    check_done -->|No| check_max{"step >= max_steps?"}
    check_max -->|Yes| evaluate
    check_max -->|No| loop_steps
    
    evaluate --> save_result["Save score, trajectory to results/"]
    save_result --> check_more{"More tasks?"}
    check_more -->|Yes| loop_tasks
    check_more -->|No| close["env.close()"]
    close --> end["Exit"]
```

**Example command** (from README.md):

```bash
python run.py \
    --provider_name vmware \
    --path_to_vm Ubuntu/Ubuntu.vmx \
    --headless \
    --observation_type screenshot \
    --model gpt-4o \
    --sleep_after_execution 3 \
    --max_steps 15 \
    --result_dir ./results \
    --client_password password
```

**Key Parameters**:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--provider_name` | VM provider: vmware, virtualbox, docker, aws | vmware |
| `--path_to_vm` | Path to VM file (.vmx for VMware) | Auto-selected |
| `--headless` | Run VM without GUI | False |
| `--observation_type` | screenshot, a11y_tree, terminal | screenshot |
| `--model` | Agent model (gpt-4o, claude-3-5-sonnet, etc.) | gpt-4o |
| `--max_steps` | Maximum steps per task | 15 |
| `--sleep_after_execution` | Pause duration after each action (seconds) | 3 |
| `--result_dir` | Directory for results | ./results |

**Sources**: [OSWorld-main/README.md:141-153]()

## Parallel Environment Execution

Multi-threaded task execution uses `run_multienv.py`, which executes tasks in parallel across multiple VM instances.

### run_multienv.py Workflow

```mermaid
graph TB
    start["run_multienv.py"]
    start --> parse["argparse: Parse CLI arguments + num_envs"]
    parse --> load_tasks["Load all task configs"]
    load_tasks --> init_pool["Initialize process pool with num_envs workers"]
    
    init_pool --> worker_init["Each worker: Initialize DesktopEnv + Agent"]
    worker_init --> distribute["Distribute tasks across workers"]
    
    distribute --> parallel["Execute tasks in parallel"]
    parallel --> worker1["Worker 1: Task subset 1"]
    parallel --> worker2["Worker 2: Task subset 2"]
    parallel --> workerN["Worker N: Task subset N"]
    
    worker1 --> exec1["for task in subset:<br/>reset() → step loop → evaluate()"]
    worker2 --> exec2["for task in subset:<br/>reset() → step loop → evaluate()"]
    workerN --> execN["for task in subset:<br/>reset() → step loop → evaluate()"]
    
    exec1 --> results1["Save to result_dir/worker_1/"]
    exec2 --> results2["Save to result_dir/worker_2/"]
    execN --> resultsN["Save to result_dir/worker_N/"]
    
    results1 --> aggregate["Aggregate all results"]
    results2 --> aggregate
    resultsN --> aggregate
    
    aggregate --> cleanup["Close all environments"]
    cleanup --> end["Exit"]
```

**Example command** (from README.md):

```bash
python run_multienv.py \
    --provider_name docker \
    --headless \
    --observation_type screenshot \
    --model gpt-4o \
    --sleep_after_execution 3 \
    --max_steps 15 \
    --num_envs 10 \
    --client_password password
```

**Parallelization Benefits**:

| Configuration | Total Tasks | Time (Single) | Time (Parallel) | Speedup |
|---------------|-------------|---------------|-----------------|---------|
| 1 environment | 369 tasks | ~18 hours | N/A | 1x |
| 10 environments | 369 tasks | N/A | ~2 hours | ~9x |
| 50 environments | 369 tasks | N/A | <1 hour | ~18x |

**Provider Compatibility**:

- **vmware/virtualbox**: Limited parallelization (depends on host resources)
- **docker**: Good parallelization (depends on host CPU/memory)
- **aws**: Excellent parallelization (can launch 50+ client instances)

**Sources**: [OSWorld-main/README.md:155-166](), [OSWorld-main/README.md:98-100]()

## Action Execution Pipeline

The action execution pipeline transforms high-level agent actions into VM commands.

### Action Space Transformation

```mermaid
graph LR
    subgraph "Agent Output"
        agent_action["Agent action<br/>(text or dict)"]
    end
    
    subgraph "Action Space Processing"
        check_space{"action_space?"}
        agent_action --> check_space
        
        check_space -->|"computer_13"| computer13["Structured action dict:<br/>{action_type: 'CLICK',<br/>coordinate: [x, y]}"]
        check_space -->|"pyautogui"| pyautogui["PyAutoGUI command string:<br/>'pyautogui.click(100, 200)'"]
        check_space -->|"claude_computer_use"| claude["Claude format:<br/>{action: 'mouse_move',<br/>coordinate: [x, y]}"]
    end
    
    subgraph "Bug Fixes"
        pyautogui --> fix_bug["_fix_pyautogui_less_than_bug()<br/>Converts '<' to hotkey('shift', ',')"]
        claude --> fix_bug
        computer13 --> no_fix["No preprocessing needed"]
    end
    
    subgraph "Controller Dispatch"
        fix_bug --> exec_python["PythonController.execute_python_command()"]
        no_fix --> exec_action["PythonController.execute_action()"]
    end
    
    subgraph "VM Execution"
        exec_python --> http1["HTTP POST to VM:5000/execute<br/>body: {'code': 'pyautogui.click(...)'}"]
        exec_action --> http2["HTTP POST to VM:5000/execute<br/>body: {'action': {...}}"]
        
        http1 --> vm_exec1["VM: exec(code)"]
        http2 --> vm_exec2["VM: parse & execute action"]
    end
    
    subgraph "Result"
        vm_exec1 --> result["Action executed on desktop"]
        vm_exec2 --> result
    end
```

**Action Space Comparison**:

| Action Space | Format | Example | Use Case |
|--------------|--------|---------|----------|
| `computer_13` | Structured dict | `{"action_type": "CLICK", "coordinate": [x, y]}` | Discrete action set for RL agents |
| `pyautogui` | Python code string | `"pyautogui.click(100, 200)"` | Direct PyAutoGUI commands for flexibility |
| `claude_computer_use` | Claude API format | `{"action": "mouse_move", "coordinate": [x, y]}` | Claude-specific computer use API |
| `autoglm_computer_use` | AutoGLM format | `{"type": "click", "position": [x, y]}` | AutoGLM-specific format |

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:403-419](), [OSWorld-main/desktop_env/desktop_env.py:188]()

### Controller Communication

```mermaid
sequenceDiagram
    participant DesktopEnv
    participant PythonController
    participant HTTP["HTTP Client<br/>(requests)"]
    participant Server["VM HTTP Server<br/>:5000"]
    participant PyAutoGUI

    Note over DesktopEnv,PyAutoGUI: Example: Execute Click Action
    
    DesktopEnv->>DesktopEnv: step("pyautogui.click(500, 300)")
    DesktopEnv->>DesktopEnv: _fix_pyautogui_less_than_bug()
    DesktopEnv->>PythonController: execute_python_command("pyautogui.click(500, 300)")
    
    PythonController->>HTTP: POST http://vm_ip:5000/execute
    Note over PythonController,HTTP: body = {"code": "pyautogui.click(500, 300)"}
    
    HTTP->>Server: HTTP POST /execute
    Server->>Server: Parse request body
    Server->>PyAutoGUI: exec(code) in VM context
    PyAutoGUI->>PyAutoGUI: Click at (500, 300)
    
    PyAutoGUI-->>Server: Execution complete
    Server-->>HTTP: 200 OK + result
    HTTP-->>PythonController: response
    PythonController-->>DesktopEnv: Action executed
```

The `PythonController` communicates with the VM through an HTTP server running on port 5000 inside the VM. This server:
- Receives action commands as HTTP POST requests
- Executes PyAutoGUI commands in the VM's Python environment
- Returns execution results and any errors

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:212]()

## Observation Collection

After each action execution, `_get_obs()` collects observations from the VM:

### Observation Components

```mermaid
graph TB
    get_obs["_get_obs()"]
    
    get_obs --> screenshot["controller.get_screenshot()"]
    get_obs --> check_a11y{"require_a11y_tree?"}
    get_obs --> check_term{"require_terminal?"}
    
    screenshot --> http_screenshot["HTTP GET vm_ip:5000/screenshot"]
    http_screenshot --> png["Returns: PNG image bytes"]
    
    check_a11y -->|True| a11y["controller.get_accessibility_tree()"]
    check_a11y -->|False| none_a11y["None"]
    a11y --> http_a11y["HTTP GET vm_ip:5000/accessibility_tree"]
    http_a11y --> json_tree["Returns: JSON accessibility tree"]
    
    check_term -->|True| terminal["controller.get_terminal_output()"]
    check_term -->|False| none_term["None"]
    terminal --> http_term["HTTP GET vm_ip:5000/terminal"]
    http_term --> text["Returns: Terminal text output"]
    
    png --> construct["Construct observation dict"]
    json_tree --> construct
    none_a11y --> construct
    text --> construct
    none_term --> construct
    
    construct --> add_instruction["Add instruction from task_config"]
    add_instruction --> return_obs["return {<br/>  'screenshot': ...,<br/>  'accessibility_tree': ...,<br/>  'terminal': ...,<br/>  'instruction': ...<br/>}"]
```

**Observation Dictionary Structure**:

```python
{
    "screenshot": np.ndarray,           # RGB image array (H x W x 3)
    "accessibility_tree": dict | None,  # UI element hierarchy with properties
    "terminal": str | None,             # Last N lines of terminal output
    "instruction": str                  # Task instruction text
}
```

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:306-314]()

## Episode Management and State Tracking

The `DesktopEnv` maintains episode state through several counters and flags:

### Episode State Variables

| Variable | Type | Purpose | Reset Timing |
|----------|------|---------|--------------|
| `_traj_no` | int | Trajectory/episode counter | Incremented on each `reset()` |
| `_step_no` | int | Step counter within episode | Reset to 0 on each `reset()` |
| `action_history` | List[Dict] | Record of all actions in episode | Cleared on each `reset()` |
| `is_environment_used` | bool | Tracks if VM state has been modified | Set on `step()` and `setup()` |
| `task_id` | str | Current task identifier | Set on `reset()` with task_config |
| `cache_dir` | str | Task-specific cache directory | Set on `reset()` |
| `instruction` | str | Current task instruction | Set on `reset()` |

### State Tracking Flow

```mermaid
stateDiagram-v2
    [*] --> Initialized: __init__()
    Initialized --> Ready: First reset()
    
    Ready --> Executing: step() called
    Executing --> Executing: step() called
    Executing --> Completed: done=True
    Executing --> MaxSteps: step >= max_steps
    
    Completed --> Evaluating: evaluate()
    MaxSteps --> Evaluating: evaluate()
    
    Evaluating --> Ready: reset() with new task
    Ready --> Ready: reset() with new task
    
    note right of Initialized
        _traj_no = -1
        _step_no = 0
        is_environment_used = False/True
        (depends on provider)
    end note
    
    note right of Ready
        _traj_no += 1
        _step_no = 0
        action_history = []
        is_environment_used = False
        (after snapshot revert)
    end note
    
    note right of Executing
        _step_no += 1
        is_environment_used = True
        action_history.append(action)
    end note
```

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:193-195](), [OSWorld-main/desktop_env/desktop_env.py:247-250](), [OSWorld-main/desktop_env/desktop_env.py:382-386]()

## Error Handling and Retries

The environment implements retry logic for setup failures:

```mermaid
graph TB
    reset_start["reset(task_config)"]
    reset_start --> attempt_0["attempt = 0"]
    attempt_0 --> loop_check{"attempt < MAX_RETRIES?"}
    
    loop_check -->|Yes| revert_check{"is_environment_used?"}
    revert_check -->|Yes| revert["Revert to snapshot & restart emulator"]
    revert_check -->|No| skip_revert["Skip revert (optimization)"]
    
    revert --> proxy_check{"task requires proxy?"}
    skip_revert --> proxy_check
    proxy_check -->|Yes| proxy_setup["setup_controller._proxy_setup()"]
    proxy_check -->|No| setup["setup_controller.setup(config)"]
    proxy_setup --> setup
    
    setup --> success_check{"setup success?"}
    success_check -->|Yes| mark_used["is_environment_used = True"]
    mark_used --> return_obs["return _get_obs()"]
    
    success_check -->|No| log_error["Log error"]
    log_error --> increment["attempt += 1"]
    increment --> sleep["time.sleep(5)"]
    sleep --> loop_check
    
    loop_check -->|No| max_retries["MAX_RETRIES exceeded"]
    max_retries --> partial_setup["Continue with partial setup"]
    partial_setup --> return_obs
```

The `MAX_RETRIES` constant is set to 5, allowing the environment to retry setup operations (file downloads, browser logins, application configurations) up to 5 times before continuing with potentially incomplete setup.

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:22](), [OSWorld-main/desktop_env/desktop_env.py:252-300]()

## Special Actions

OSWorld supports three special actions that control episode flow:

| Action | Behavior | Use Case |
|--------|----------|----------|
| `WAIT` | Pauses for specified duration without executing commands | Agent needs time for UI rendering |
| `FAIL` | Sets `done=True`, `info={"fail": True}` | Agent recognizes task is infeasible or failed |
| `DONE` | Sets `done=True`, `info={"done": True}` | Agent believes task is complete |

These special actions can be returned as strings or as dictionaries with `action_type` field:

```python
# String format
action = "WAIT"

# Dictionary format
action = {"action_type": "DONE"}
```

The `evaluate()` method handles these specially:
- If `evaluator["func"] == "infeasible"` and last action is `FAIL`, returns score 1.0
- If `evaluator["func"] != "infeasible"` and last action is `FAIL`, returns score 0.0
- Otherwise, proceeds with normal evaluation logic

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:393-401](), [OSWorld-main/desktop_env/desktop_env.py:436-443]()

## Result Storage

Task execution results are saved to the configured `result_dir`:

```
results/
├── <task_id_1>/
│   ├── trajectory/
│   │   ├── step_0.png
│   │   ├── step_1.png
│   │   └── ...
│   ├── actions.json
│   ├── score.json
│   └── metadata.json
├── <task_id_2>/
│   └── ...
└── summary.json
```

Each task directory contains:
- **trajectory/**: Screenshots at each step
- **actions.json**: Sequence of actions executed
- **score.json**: Evaluation score and metrics
- **metadata.json**: Task configuration, timestamps, agent info

Use `show_result.py` to analyze results:

```bash
python show_result.py
```

**Sources**: [OSWorld-main/README.md:168-172]()

---

# Page: Task Configuration

# Task Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/desktop_env/controllers/setup.py](OSWorld-main/desktop_env/controllers/setup.py)
- [OSWorld-main/desktop_env/desktop_env.py](OSWorld-main/desktop_env/desktop_env.py)

</details>



Task configurations in OSWorld define the complete specification of a benchmark task, including the initial environment setup, task instruction, and evaluation criteria. Each task is represented as a JSON configuration file that controls how the environment is prepared, what the agent should accomplish, and how success is measured.

For information about how tasks are executed and evaluated, see [Task Execution](#4) and [Evaluation System](#5).

---

## Purpose and Structure

Task configurations serve three primary functions:
1. **Environment Setup**: Specify operations to prepare the VM (file downloads, application launches, proxy configuration)
2. **Task Definition**: Provide the natural language instruction for the agent
3. **Success Evaluation**: Define metrics and getters to assess task completion

The task configuration is loaded in [`desktop_env.py:324-376`]() through the `_set_task_info()` and `_set_evaluator_info()` methods.

**Sources:**
- OSWorld-main/desktop_env/desktop_env.py:324-376

---

## Task Configuration Schema

```mermaid
graph TB
    TaskConfig["Task Configuration JSON"]
    
    TaskConfig --> ID["id: str<br/>Unique task identifier"]
    TaskConfig --> Instruction["instruction: str<br/>Natural language task description"]
    TaskConfig --> Config["config: List[Dict]<br/>Setup operations"]
    TaskConfig --> Evaluator["evaluator: Dict<br/>Evaluation specification"]
    TaskConfig --> Proxy["proxy: bool<br/>Requires proxy (optional)"]
    
    Config --> SetupOp1["Setup Operation 1<br/>{type, parameters}"]
    Config --> SetupOp2["Setup Operation 2<br/>{type, parameters}"]
    Config --> SetupOpN["Setup Operation N<br/>{type, parameters}"]
    
    Evaluator --> EvalFunc["func: str | List[str]<br/>Metric function(s)"]
    Evaluator --> EvalResult["result: Dict | List[Dict]<br/>Result getter config(s)"]
    Evaluator --> EvalExpected["expected: Dict | List[Dict]<br/>Expected getter config(s)"]
    Evaluator --> EvalOptions["options: Dict | List[Dict]<br/>Metric options"]
    Evaluator --> EvalConj["conj: str<br/>and/or for multiple metrics"]
    Evaluator --> PostConfig["postconfig: List[Dict]<br/>Pre-evaluation setup"]
```

**Sources:**
- OSWorld-main/desktop_env/desktop_env.py:324-332 (task info loading)
- OSWorld-main/desktop_env/desktop_env.py:334-376 (evaluator info loading)

---

## Core Task Properties

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `id` | `str` | Yes | Unique identifier for the task (e.g., "chrome_1", "gimp_5") |
| `instruction` | `str` | Yes | Natural language instruction describing what the agent should accomplish |
| `config` | `List[Dict[str, Any]]` | No | List of setup operations to prepare the environment before task execution |
| `evaluator` | `Dict[str, Any]` | Yes | Configuration defining how to evaluate task success |
| `proxy` | `bool` | No | Whether the task requires proxy configuration (default: `False`) |

**Sources:**
- OSWorld-main/desktop_env/desktop_env.py:326-332

---

## Setup Configuration

The `config` field contains a list of setup operations executed sequentially by `SetupController` before the agent begins the task. Each operation is a dictionary with `type` and `parameters` fields.

### Setup Operation Dispatch Mechanism

```mermaid
graph TB
    SetupController["SetupController.setup()"]
    
    SetupController --> Loop["For each config in list"]
    Loop --> ExtractType["Extract config['type']"]
    Loop --> ExtractParams["Extract config['parameters']"]
    
    ExtractType --> BuildFunctionName["Function name = '_{type}_setup'"]
    BuildFunctionName --> GetAttr["getattr(self, function_name)"]
    GetAttr --> CallFunction["Call function(**parameters)"]
    
    CallFunction --> DownloadSetup["_download_setup()"]
    CallFunction --> UploadFileSetup["_upload_file_setup()"]
    CallFunction --> LaunchSetup["_launch_setup()"]
    CallFunction --> ExecuteSetup["_execute_setup()"]
    CallFunction --> OpenSetup["_open_setup()"]
    CallFunction --> ProxySetup["_proxy_setup()"]
    CallFunction --> ChromeOpenTabsSetup["_chrome_open_tabs_setup()"]
    CallFunction --> GoogleDriveSetup["_googledrive_setup()"]
    CallFunction --> LoginSetup["_login_setup()"]
    CallFunction --> OtherSetup["... other setup methods"]
```

**Sources:**
- OSWorld-main/desktop_env/controllers/setup.py:87-107

---

## Setup Operation Types

### File Operations

#### `download`
Downloads files from URLs and uploads them to the VM.

```json
{
  "type": "download",
  "parameters": {
    "files": [
      {
        "url": "https://example.com/file.pdf",
        "path": "/home/user/Documents/file.pdf"
      }
    ]
  }
}
```

**Implementation:** [`setup.py:109-203`]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `files` | `List[Dict[str, str]]` | List of files to download, each with `url` and `path` |

Files are cached locally (using UUID based on URL) to avoid repeated downloads. The method includes retry logic (3 attempts) and progress logging.

#### `upload_file`
Uploads files from the local machine to the VM.

```json
{
  "type": "upload_file",
  "parameters": {
    "files": [
      {
        "local_path": "/path/on/host/file.txt",
        "path": "/home/user/Documents/file.txt"
      }
    ]
  }
}
```

**Implementation:** [`setup.py:204-273`]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `files` | `List[Dict[str, str]]` | List of files to upload, each with `local_path` and `path` |

Includes exponential backoff retry logic and explicit timeout handling (10s connect, 600s read).

**Sources:**
- OSWorld-main/desktop_env/controllers/setup.py:109-273

---

### Application and Window Operations

#### `launch`
Launches an application or command without waiting for completion.

```json
{
  "type": "launch",
  "parameters": {
    "command": ["google-chrome"],
    "shell": false
  }
}
```

**Implementation:** [`setup.py:317-340`]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `command` | `str` or `List[str]` | Required | Command to launch |
| `shell` | `bool` | `False` | Whether to execute in shell |

Automatically appends proxy server flag to Chrome commands when proxy is enabled.

#### `execute`
Executes a command and optionally waits for specific conditions.

```json
{
  "type": "execute",
  "parameters": {
    "command": ["xdotool", "search", "--name", "Firefox"],
    "stdout": "output.txt",
    "stderr": "error.txt",
    "shell": false,
    "until": {
      "returncode": 0
    }
  }
}
```

**Implementation:** [`setup.py:341-419`]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `command` | `List[str]` | Required | Command to execute |
| `stdout` | `str` | `""` | File to save stdout to cache directory |
| `stderr` | `str` | `""` | File to save stderr to cache directory |
| `shell` | `bool` | `False` | Whether to use shell |
| `until` | `Dict[str, Any]` | `{}` | Condition to wait for (supports `returncode`, `stdout`, `stderr` keys) |

Supports placeholder replacements: `{CLIENT_PASSWORD}`, `{SCREEN_WIDTH}`, `{SCREEN_HEIGHT}`, `{SCREEN_WIDTH_HALF}`, `{SCREEN_HEIGHT_HALF}`.

#### `open`
Opens a file using the default application.

```json
{
  "type": "open",
  "parameters": {
    "path": "/home/user/Documents/document.pdf"
  }
}
```

**Implementation:** [`setup.py:297-316`]()

#### `activate_window`
Brings a window to the foreground.

```json
{
  "type": "activate_window",
  "parameters": {
    "window_name": "Firefox",
    "strict": false,
    "by_class": false
  }
}
```

**Implementation:** [`setup.py:490-508`]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `window_name` | `str` | Required | Name or class of window to activate |
| `strict` | `bool` | `False` | Exact match vs substring match |
| `by_class` | `bool` | `False` | Match by window class instead of title |

#### `close_window`
Closes a window.

```json
{
  "type": "close_window",
  "parameters": {
    "window_name": "Firefox",
    "strict": false,
    "by_class": false
  }
}
```

**Implementation:** [`setup.py:509-527`]()

**Sources:**
- OSWorld-main/desktop_env/controllers/setup.py:297-527

---

### Browser Operations

#### `chrome_open_tabs`
Opens multiple URLs in Chrome tabs.

```json
{
  "type": "chrome_open_tabs",
  "parameters": {
    "urls_to_open": [
      "https://www.google.com",
      "https://www.github.com"
    ]
  }
}
```

**Implementation:** [`setup.py:600-648`]()

Uses Playwright to connect to Chrome via Chrome DevTools Protocol (CDP) on port specified by `chromium_port` (default: 9222). Includes retry logic (15 attempts with 5s intervals) for connection establishment. Automatically closes the default blank tab after opening the first URL.

#### `chrome_close_tabs`
Closes Chrome tabs matching specified URLs.

```json
{
  "type": "chrome_close_tabs",
  "parameters": {
    "urls_to_close": [
      "https://www.google.com"
    ]
  }
}
```

**Implementation:** [`setup.py:649-688`]()

Uses URL comparison logic via `compare_urls()` to match tabs even if URLs differ slightly.

**Sources:**
- OSWorld-main/desktop_env/controllers/setup.py:600-688

---

### Network and Authentication

#### `proxy`
Configures system-wide proxy using the global proxy pool.

```json
{
  "type": "proxy",
  "parameters": {
    "client_password": "password"
  }
}
```

**Implementation:** [`setup.py:530-597`]()

Sets up a local `tinyproxy` instance on port 18888 that forwards requests to a proxy from the global proxy pool. Configures system environment variables (`http_proxy`, `https_proxy`, `HTTP_PROXY`, `HTTPS_PROXY`).

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `client_password` | `str` | `""` | Password for sudo operations (defaults to `"password"` or `"osworld-public-evaluation"` for AWS) |

**Sources:**
- OSWorld-main/desktop_env/controllers/setup.py:530-597

#### `login`
Automates login to web platforms.

```json
{
  "type": "login",
  "parameters": {
    "platform": "googledrive",
    "settings_file": "evaluation_examples/settings/googledrive/credentials.json"
  }
}
```

**Implementation:** [`setup.py:774-832`]()

Currently supports `googledrive` platform. Uses Playwright to automate login flow:
1. Opens the platform URL in Chrome
2. Fills email and password fields
3. Clicks next/submit buttons
4. Waits for page load

| Parameter | Type | Description |
|-----------|------|-------------|
| `platform` | `str` | Platform to login to (currently only `"googledrive"` supported) |
| `settings_file` | `str` | Path to JSON file containing `email` and `password` fields |

**Sources:**
- OSWorld-main/desktop_env/controllers/setup.py:774-832

---

### Cloud Service Operations

#### `googledrive`
Manages Google Drive files and folders.

```json
{
  "type": "googledrive",
  "parameters": {
    "settings_file": "evaluation_examples/settings/googledrive/settings.yml",
    "operation": ["delete", "mkdirs", "upload"],
    "args": [
      {
        "query": "trashed = false",
        "trash": true
      },
      {
        "path": ["Documents", "Work"]
      },
      {
        "url": "https://example.com/file.pdf",
        "path": ["Documents", "file.pdf"]
      }
    ]
  }
}
```

**Implementation:** [`setup.py:691-772`]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `settings_file` | `str` | Path to PyDrive settings file for OAuth2.0 authentication |
| `operation` | `List[str]` | List of operations: `"delete"`, `"mkdirs"`, `"upload"` |
| `args` | `List[Dict[str, Any]]` | Parameters for each operation (parallel arrays) |

**Operation-specific arguments:**

| Operation | Arguments | Description |
|-----------|-----------|-------------|
| `delete` | `query` (str), `trash` (bool) | Query pattern to search files/folders; whether to trash or permanently delete |
| `mkdirs` | `path` (List[str]) | Path components to create folder hierarchy |
| `upload` | `url` (str), `path` (List[str]) | Download from URL and upload to Google Drive path |

Uses PyDrive library with Google Drive API. Operations are executed sequentially in the order specified.

**Sources:**
- OSWorld-main/desktop_env/controllers/setup.py:691-772

---

### Utility Operations

#### `sleep`
Pauses execution for a specified duration.

```json
{
  "type": "sleep",
  "parameters": {
    "seconds": 5.0
  }
}
```

**Implementation:** [`setup.py:474-475`]()

#### `change_wallpaper`
Changes the desktop wallpaper.

```json
{
  "type": "change_wallpaper",
  "parameters": {
    "path": "/home/user/Pictures/wallpaper.jpg"
  }
}
```

**Implementation:** [`setup.py:275-293`]()

#### `update_browse_history`
Updates Chrome browsing history with fake entries.

```json
{
  "type": "update_browse_history",
  "parameters": {
    "history": [
      {
        "url": "https://www.example.com",
        "title": "Example Domain",
        "visit_time_from_now_in_seconds": 3600
      }
    ]
  }
}
```

**Implementation:** [`setup.py:834-940`]()

Downloads an empty Chrome history SQLite database, inserts history records, and uploads it to the appropriate Chrome profile location (platform-specific).

| Parameter | Type | Description |
|-----------|------|-------------|
| `history` | `List[Dict]` | List of history entries with `url`, `title`, and `visit_time_from_now_in_seconds` |

**Sources:**
- OSWorld-main/desktop_env/controllers/setup.py:474-940

---

## Setup Execution Flow

```mermaid
sequenceDiagram
    participant DesktopEnv
    participant SetupController
    participant HTTPServer["VM HTTP Server :5000"]
    participant ChromeCDP["Chrome CDP :9222"]
    participant VM["VM Filesystem"]
    
    DesktopEnv->>DesktopEnv: reset(task_config)
    DesktopEnv->>DesktopEnv: _set_task_info(task_config)
    Note over DesktopEnv: Extract config list from task_config
    
    DesktopEnv->>SetupController: setup(config_list, use_proxy)
    
    loop For each setup operation
        SetupController->>SetupController: Extract type & parameters
        SetupController->>SetupController: Build method name: _{type}_setup
        
        alt download
            SetupController->>SetupController: Download to cache (if not cached)
            SetupController->>HTTPServer: POST /setup/upload (file_path, file_data)
            HTTPServer->>VM: Write file to path
            
        else launch / execute
            SetupController->>HTTPServer: POST /setup/launch or /execute (command, shell)
            HTTPServer->>VM: Launch process / Execute command
            
        else chrome_open_tabs
            SetupController->>ChromeCDP: Connect via Playwright CDP
            SetupController->>ChromeCDP: Create new pages and navigate
            
        else googledrive
            SetupController->>SetupController: Authenticate with PyDrive
            SetupController->>GoogleDriveAPI: Delete / Create / Upload files
            
        else proxy
            SetupController->>HTTPServer: Execute proxy configuration commands
            HTTPServer->>VM: Install tinyproxy, configure environment
        end
        
        Note over SetupController: Mark is_environment_used = True
    end
    
    SetupController-->>DesktopEnv: Setup complete
```

**Sources:**
- OSWorld-main/desktop_env/desktop_env.py:242-304
- OSWorld-main/desktop_env/controllers/setup.py:58-107

---

## Evaluator Configuration

The `evaluator` field defines how task success is measured. It specifies metric functions, getter functions to retrieve state, and optional post-evaluation setup.

### Evaluator Structure

```mermaid
graph TB
    Evaluator["evaluator: Dict"]
    
    Evaluator --> Func["func: str | List[str]<br/>Metric function name(s)"]
    Evaluator --> Result["result: Dict | List[Dict]<br/>Result getter config(s)"]
    Evaluator --> Expected["expected: Dict | List[Dict]<br/>Expected getter config(s) (optional)"]
    Evaluator --> Options["options: Dict | List[Dict]<br/>Metric options (optional)"]
    Evaluator --> Conj["conj: str<br/>and / or (for multiple metrics)"]
    Evaluator --> PostConfig["postconfig: List[Dict]<br/>Setup before evaluation (optional)"]
    
    Func --> MetricModule["desktop_env.evaluators.metrics"]
    Result --> GetterModule["desktop_env.evaluators.getters"]
    Expected --> GetterModule
    
    MetricModule --> MetricFunc["string_match<br/>compare_table<br/>check_include_exclude<br/>..."]
    GetterModule --> GetterFunc["get_vm_file<br/>get_chrome_bookmarks<br/>get_gimp_layer_count<br/>..."]
```

**Sources:**
- OSWorld-main/desktop_env/desktop_env.py:334-376

---

## Evaluator Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `func` | `str` or `List[str]` | Yes | Name(s) of metric function(s) from `desktop_env.evaluators.metrics` |
| `result` | `Dict` or `List[Dict]` | Yes* | Getter configuration(s) to retrieve actual state (*unless `func` is `"infeasible"`) |
| `expected` | `Dict` or `List[Dict]` | No | Getter configuration(s) to retrieve expected state |
| `options` | `Dict` or `List[Dict]` | No | Additional options passed to metric function(s) |
| `conj` | `str` | No | Conjunction for multiple metrics: `"and"` (default) or `"or"` |
| `postconfig` | `List[Dict]` | No | Setup operations to run before evaluation |

**Sources:**
- OSWorld-main/desktop_env/desktop_env.py:336-376

---

## Evaluator Examples

### Single Metric with File Comparison

```json
{
  "evaluator": {
    "func": "string_match",
    "result": {
      "type": "vm_file",
      "path": "/home/user/output.txt"
    },
    "expected": {
      "type": "local_file",
      "path": "evaluation_examples/expected/output.txt"
    },
    "options": {
      "ignore_case": true
    }
  }
}
```

This evaluator:
1. Calls `get_vm_file()` to retrieve `/home/user/output.txt` from the VM
2. Calls `get_local_file()` to retrieve the expected file from the host
3. Compares them using `string_match()` metric with case-insensitive matching
4. Returns a score between 0.0 and 1.0

### Multiple Metrics with AND Conjunction

```json
{
  "evaluator": {
    "func": ["check_include_exclude", "string_match"],
    "conj": "and",
    "result": [
      {
        "type": "chrome_bookmarks"
      },
      {
        "type": "vm_file",
        "path": "/home/user/notes.txt"
      }
    ],
    "expected": [
      null,
      {
        "type": "local_file",
        "path": "evaluation_examples/expected/notes.txt"
      }
    ],
    "options": [
      {
        "include": [{"title": "GitHub"}],
        "exclude": []
      },
      {}
    ]
  }
}
```

This evaluator:
1. **Metric 1**: Uses `get_chrome_bookmarks()` and checks that a bookmark with title "GitHub" exists (no expected state needed)
2. **Metric 2**: Uses `get_vm_file()` and `get_local_file()` to compare notes.txt
3. Returns 1.0 only if **both** metrics succeed (due to `"conj": "and"`)

### Infeasible Task

```json
{
  "evaluator": {
    "func": "infeasible"
  }
}
```

For tasks marked as infeasible, the evaluation returns 1.0 if the agent's last action is `"FAIL"`, otherwise 0.0.

**Sources:**
- OSWorld-main/desktop_env/desktop_env.py:425-488

---

## Getter Configuration Structure

Each getter configuration specifies the type and parameters for retrieving state from the VM.

```json
{
  "type": "getter_name",
  "parameter1": "value1",
  "parameter2": "value2"
}
```

The `type` field maps to a getter function: `get_{type}()` in the `desktop_env.evaluators.getters` module.

Common getter types:

| Type | Function | Purpose |
|------|----------|---------|
| `vm_file` | `get_vm_file()` | Retrieve file content from VM |
| `local_file` | `get_local_file()` | Retrieve file from host machine |
| `cache_file` | `get_cache_file()` | Retrieve file from task cache directory |
| `chrome_bookmarks` | `get_chrome_bookmarks()` | Get Chrome bookmarks |
| `chrome_tabs` | `get_chrome_tabs()` | Get open Chrome tabs |
| `gimp_layer_count` | `get_gimp_layer_count()` | Get number of GIMP layers |
| `vlc_playlist` | `get_vlc_playlist()` | Get VLC playlist |

For comprehensive documentation of getter functions, see [Metrics and Getters](#5.2).

**Sources:**
- OSWorld-main/desktop_env/evaluators/getters/__init__.py
- OSWorld-main/desktop_env/desktop_env.py:349-367

---

## Task Configuration Loading and Execution

```mermaid
graph TB
    TaskConfigJSON["Task Config JSON File"]
    
    TaskConfigJSON --> ResetMethod["DesktopEnv.reset(task_config)"]
    
    ResetMethod --> CheckProxy["Check proxy requirement<br/>task_config.get('proxy', False)"]
    CheckProxy --> ProxySetup{"enable_proxy<br/>& task requires proxy?"}
    ProxySetup -->|Yes| CallProxySetup["SetupController._proxy_setup()"]
    ProxySetup -->|No| SetTaskInfo["_set_task_info(task_config)"]
    CallProxySetup --> SetTaskInfo
    
    SetTaskInfo --> ExtractTaskID["self.task_id = task_config['id']"]
    SetTaskInfo --> ExtractInstruction["self.instruction = task_config['instruction']"]
    SetTaskInfo --> ExtractConfig["self.config = task_config['config']"]
    SetTaskInfo --> SetEvaluatorInfo["_set_evaluator_info(task_config)"]
    
    SetEvaluatorInfo --> ExtractEvaluator["self.evaluator = task_config['evaluator']"]
    SetEvaluatorInfo --> LoadMetric["self.metric = getattr(metrics, func)"]
    SetEvaluatorInfo --> LoadResultGetter["self.result_getter = getattr(getters, 'get_{type}')"]
    SetEvaluatorInfo --> LoadExpectedGetter["self.expected_getter = getattr(getters, 'get_{type}')"]
    SetEvaluatorInfo --> LoadOptions["self.metric_options = evaluator['options']"]
    
    SetTaskInfo --> CallSetup["SetupController.setup(self.config)"]
    CallSetup --> ExecuteSetupOps["Execute each setup operation"]
    ExecuteSetupOps --> MarkUsed["self.is_environment_used = True"]
    MarkUsed --> ReturnObs["Return initial observation"]
```

**Sources:**
- OSWorld-main/desktop_env/desktop_env.py:242-304
- OSWorld-main/desktop_env/desktop_env.py:324-376

---

## Task Configuration File Locations

Task configuration files are typically stored in the `evaluation_examples` directory:

```
evaluation_examples/
├── examples/
│   ├── chrome/
│   │   ├── chrome_1.json
│   │   ├── chrome_2.json
│   │   └── ...
│   ├── gimp/
│   │   ├── gimp_1.json
│   │   └── ...
│   ├── libreoffice/
│   │   ├── libreoffice_calc_1.json
│   │   ├── libreoffice_writer_1.json
│   │   └── ...
│   └── ...
└── settings/
    ├── googledrive/
    │   ├── settings.yml
    │   └── credentials.json
    └── proxy/
        └── dataimpulse.json
```

Task configs are loaded by passing the file path or dictionary to `DesktopEnv.reset()`.

**Sources:**
- OSWorld-main/desktop_env/desktop_env.py:242

---

## Proxy Configuration in Tasks

Tasks that require external network access or specific geographic locations can specify `"proxy": true` in the task configuration. This triggers proxy setup when the system-level proxy is enabled.

```json
{
  "id": "chrome_proxy_1",
  "instruction": "Visit a US-only website",
  "proxy": true,
  "config": [
    {
      "type": "launch",
      "parameters": {
        "command": ["google-chrome"]
      }
    }
  ],
  "evaluator": {
    "func": "string_match",
    "result": {...}
  }
}
```

Proxy behavior:
1. System-level setting: `enable_proxy` parameter in `DesktopEnv.__init__()` (default: `False`)
2. Task-level setting: `proxy` field in task config (default: `False`)
3. Actual proxy usage: `task_proxy AND enable_proxy`

If `enable_proxy=False`, all tasks run without proxy regardless of task config.

**Sources:**
- OSWorld-main/desktop_env/desktop_env.py:112-134
- OSWorld-main/desktop_env/desktop_env.py:257-286
- OSWorld-main/desktop_env/controllers/setup.py:530-597

---

## Environment Usage Tracking

The `DesktopEnv` class tracks whether the environment has been modified (`is_environment_used`) to optimize snapshot revert operations:

- **Cloud providers** (Docker, AWS, GCP, Azure): Start clean, set to `False`
- **Local providers** (VMware, VirtualBox): Start dirty, set to `True`

The flag is set to `True` when:
- `setup()` is called with non-empty config list ([`desktop_env.py:288-289`]())
- `step()` is called ([`desktop_env.py:386`]())
- `evaluate()` is called with non-empty postconfig ([`desktop_env.py:434`]())

The flag is checked during `reset()` to determine if snapshot revert is needed ([`desktop_env.py:267-276`]()), significantly reducing setup time for cloud providers where snapshot operations are expensive.

**Sources:**
- OSWorld-main/desktop_env/desktop_env.py:159-167
- OSWorld-main/desktop_env/desktop_env.py:267-289
- OSWorld-main/desktop_env/desktop_env.py:386
- OSWorld-main/desktop_env/desktop_env.py:434

---

## Post-Evaluation Configuration

The optional `postconfig` field in the evaluator allows running setup operations immediately before evaluation. This is useful for tasks where the final state needs preparation before measurement.

```json
{
  "evaluator": {
    "func": "check_include_exclude",
    "result": {
      "type": "chrome_bookmarks"
    },
    "options": {
      "include": [{"title": "Important Page"}]
    },
    "postconfig": [
      {
        "type": "execute",
        "parameters": {
          "command": ["sync"],
          "shell": true
        }
      }
    ]
  }
}
```

Post-config operations are executed in [`desktop_env.py:430-434`]() before retrieving result state. Common uses include:
- Syncing file system changes to disk
- Closing applications to flush state
- Waiting for background processes to complete

**Sources:**
- OSWorld-main/desktop_env/desktop_env.py:430-434

---

# Page: Single Environment Execution

# Single Environment Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/README.md](OSWorld-main/README.md)
- [OSWorld-main/desktop_env/desktop_env.py](OSWorld-main/desktop_env/desktop_env.py)

</details>



This page documents how to execute OSWorld tasks using single-threaded execution with the `run.py` script. This approach runs one task at a time in a single VM instance, making it ideal for debugging, development, and small-scale experiments.

For parallel execution across multiple environments, see [Parallel Execution](#4.3). For details on task configuration format, see [Task Configuration](#4.1). For the underlying environment interface, see [DesktopEnv Interface](#3.1).

## Overview

Single environment execution uses the `run.py` script to execute tasks sequentially in a single VM instance. This approach provides:

- **Simplified debugging**: Easier to trace execution and identify issues
- **Resource efficiency**: Uses only one VM instance at a time
- **Development workflow**: Ideal for testing agents and task definitions
- **Complete observability**: Full access to logs, screenshots, and recordings

The execution flow follows the standard gym interface pattern: initialize environment → reset with task config → execute action steps → evaluate results.

**Sources:** [OSWorld-main/README.md:141-153](), [OSWorld-main/desktop_env/desktop_env.py:95-98]()

## Command Line Interface

The `run.py` script accepts numerous parameters to configure the execution environment, agent behavior, and output settings.

### Basic Usage

```bash
python run.py \
    --provider_name vmware \
    --path_to_vm Ubuntu/Ubuntu.vmx \
    --headless \
    --observation_type screenshot \
    --model gpt-4o \
    --sleep_after_execution 3 \
    --max_steps 15 \
    --result_dir ./results \
    --client_password password
```

**Sources:** [OSWorld-main/README.md:141-153]()

### Parameter Categories

The following table organizes `run.py` parameters by category:

| Category | Parameter | Type | Description |
|----------|-----------|------|-------------|
| **VM Provider** | `--provider_name` | str | Virtualization provider: `vmware`, `virtualbox`, `docker`, `aws` |
| | `--path_to_vm` | str | Path to VM file (`.vmx` for VMware, `.vbox` for VirtualBox) |
| | `--region` | str | Region for cloud providers (e.g., `us-east-1` for AWS) |
| | `--os_type` | str | Operating system: `Ubuntu` or `Windows` |
| | `--headless` | flag | Run VM without GUI display |
| | `--client_password` | str | VM user password (default: `password` for local, `osworld-public-evaluation` for AWS) |
| **Observation** | `--observation_type` | str | Observation format: `screenshot`, `a11y_tree`, `screenshot_a11y_tree` |
| | `--screen_width` | int | VM screen width in pixels (default: 1920) |
| | `--screen_height` | int | VM screen height in pixels (default: 1080) |
| **Agent** | `--model` | str | Agent model identifier (e.g., `gpt-4o`, `claude-3-5-sonnet`) |
| | `--action_space` | str | Action format: `pyautogui`, `computer_13`, `claude_computer_use`, `autoglm_computer_use` |
| | `--max_steps` | int | Maximum action steps per task (default: 15) |
| | `--sleep_after_execution` | float | Pause duration after each action in seconds |
| **Task Selection** | `--test_all_meta_path` | str | Path to JSON file listing tasks to execute |
| | `--filter_tasks` | str | Comma-separated task IDs to execute |
| **Output** | `--result_dir` | str | Directory for saving results (screenshots, videos, logs) |
| | `--snapshot_name` | str | VM snapshot name to revert to (default: `init_state`) |
| **Network** | `--enable_proxy` | flag | Enable proxy support for tasks requiring it |

**Sources:** [OSWorld-main/README.md:141-166](), [OSWorld-main/desktop_env/desktop_env.py:99-130]()

## Execution Architecture

The following diagram shows how `run.py` orchestrates single-threaded task execution:

```mermaid
graph TB
    subgraph "run.py Script"
        CLI["Command Line Arguments"]
        TaskLoader["Task Loader<br/>Load task configs from JSON"]
        AgentFactory["Agent Factory<br/>Instantiate agent with model"]
        EnvFactory["Environment Factory<br/>Create DesktopEnv instance"]
        ExecutionLoop["Execution Loop<br/>For each task"]
        ResultWriter["Result Writer<br/>Save screenshots, actions, videos"]
    end
    
    subgraph "DesktopEnv Instance"
        Reset["reset(task_config)<br/>Setup task environment"]
        Step["step(action)<br/>Execute agent actions"]
        Evaluate["evaluate()<br/>Compute success metric"]
    end
    
    subgraph "Agent"
        Predict["predict(observation)<br/>Generate next action"]
    end
    
    subgraph "VM Instance"
        VMProvider["VM Provider<br/>vmware/docker/aws"]
        Controller["PythonController<br/>Execute commands"]
        SetupController["SetupController<br/>Configure environment"]
    end
    
    CLI --> TaskLoader
    CLI --> AgentFactory
    CLI --> EnvFactory
    
    TaskLoader --> ExecutionLoop
    AgentFactory --> ExecutionLoop
    EnvFactory --> ExecutionLoop
    
    ExecutionLoop --> Reset
    Reset --> SetupController
    SetupController --> Controller
    
    ExecutionLoop --> Step
    Step --> Predict
    Predict --> Controller
    
    ExecutionLoop --> Evaluate
    Evaluate --> Controller
    
    ExecutionLoop --> ResultWriter
    
    EnvFactory --> Reset
    Reset --> VMProvider
    Step --> VMProvider
    Evaluate --> VMProvider
```

**Sources:** [OSWorld-main/README.md:141-153](), [OSWorld-main/desktop_env/desktop_env.py:242-304](), [OSWorld-main/desktop_env/desktop_env.py:381-423]()

## Task Execution Lifecycle

Each task execution follows a standard lifecycle managed by the gym-like interface:

```mermaid
sequenceDiagram
    participant RunScript as run.py
    participant Env as DesktopEnv
    participant Provider as VM Provider
    participant Setup as SetupController
    participant Ctrl as PythonController
    participant Agent as Agent
    
    RunScript->>Env: Initialize(provider, vm_path, config)
    Env->>Provider: start_emulator()
    Provider-->>Env: VM ready with IP
    Env->>Ctrl: Create controller with VM IP
    
    loop For each task
        RunScript->>Env: reset(task_config)
        
        alt Environment needs snapshot revert
            Env->>Provider: revert_to_snapshot(snapshot_name)
            Provider-->>Env: Snapshot restored
            Env->>Provider: start_emulator()
        end
        
        Env->>Setup: setup(config, use_proxy)
        Setup->>Ctrl: Download files, configure proxy
        Ctrl-->>Setup: Setup complete
        Setup-->>Env: Environment ready
        Env-->>RunScript: observation (screenshot, a11y_tree, etc)
        
        loop Until max_steps or done
            RunScript->>Agent: predict(observation)
            Agent-->>RunScript: action
            RunScript->>Env: step(action, pause)
            Env->>Ctrl: execute_python_command(action)
            Ctrl-->>Env: Action executed
            Env->>Ctrl: get_screenshot(), get_accessibility_tree()
            Ctrl-->>Env: observation data
            Env-->>RunScript: observation, reward, done, info
            RunScript->>RunScript: Save screenshot to result_dir
        end
        
        RunScript->>Env: evaluate()
        Env->>Ctrl: Run getters for result state
        Ctrl-->>Env: Result data
        Env->>Env: Compare with expected state
        Env-->>RunScript: success_score (0.0-1.0)
        
        RunScript->>RunScript: Save video, trajectory, score
    end
```

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:242-304](), [OSWorld-main/desktop_env/desktop_env.py:381-423](), [OSWorld-main/desktop_env/desktop_env.py:425-488]()

## Environment Initialization

The `DesktopEnv` class in [desktop_env/desktop_env.py:95-221]() handles all environment setup:

### Provider and VM Setup

```python
# Initialization flow in DesktopEnv.__init__()
```

Key initialization steps:

1. **Provider Creation**: [desktop_env/desktop_env.py:154]() creates the VM manager and provider based on `provider_name`
2. **Password Configuration**: [desktop_env/desktop_env.py:135-141]() sets default passwords (`password` for local, `osworld-public-evaluation` for AWS)
3. **Port Configuration**: [desktop_env/desktop_env.py:147-151]() sets default ports for HTTP server (5000), Chrome DevTools (9222), VNC (8006), VLC (8080)
4. **VM Path Resolution**: [desktop_env/desktop_env.py:169-173]() resolves VM path from argument or provider defaults
5. **Emulator Start**: [desktop_env/desktop_env.py:184]() calls `_start_emulator()` to power on VM and create controllers

### Environment State Tracking

The environment tracks whether it has been modified to optimize snapshot operations:

| Provider Type | Initial State | Reason |
|---------------|---------------|---------|
| `docker`, `aws`, `gcp`, `azure` | `is_environment_used = False` | Cloud/container providers start from clean state |
| `vmware`, `virtualbox` | `is_environment_used = True` | Desktop providers may have persistent state |

This optimization ([desktop_env/desktop_env.py:161-166]()) is especially important for AWS, where snapshot operations are costly.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:99-221]()

## Task Reset and Setup

The `reset()` method ([desktop_env/desktop_env.py:242-304]()) prepares the environment for a new task:

### Reset Flow

1. **Counter Management**: [desktop_env/desktop_env.py:247-250]() increments trajectory number and resets step counter
2. **Proxy Configuration**: [desktop_env/desktop_env.py:257-265]() checks if task requires proxy and if proxy is enabled at system level
3. **Snapshot Revert**: [desktop_env/desktop_env.py:267-276]() reverts to clean snapshot only if environment was modified
4. **Task Info Setup**: [desktop_env/desktop_env.py:282]() calls `_set_task_info()` to configure task-specific settings
5. **Environment Setup**: [desktop_env/desktop_env.py:284-290]() executes setup controller operations (file downloads, proxy, logins)
6. **Retry Logic**: [desktop_env/desktop_env.py:252-300]() retries up to `MAX_RETRIES` (5) times if setup fails

### Setup Operations

The `SetupController` ([desktop_env/controllers/setup.py]()) performs:

- File downloads from URLs
- Google Drive file downloads (requires OAuth2.0 credentials)
- Chrome browser configuration (bookmarks, history, login sessions)
- Application-specific setup (VSCode extensions, GIMP preferences)
- Proxy configuration if `enable_proxy=True` and task requires it

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:242-304](), [OSWorld-main/desktop_env/desktop_env.py:324-332]()

## Action Execution

The `step()` method ([desktop_env/desktop_env.py:381-423]()) executes agent actions:

### Action Processing

1. **Special Actions**: [desktop_env/desktop_env.py:393-401]() handles `WAIT`, `FAIL`, `DONE` actions
   - `WAIT`: Pauses for specified duration
   - `FAIL`: Marks task as failed and terminates
   - `DONE`: Marks task as complete and terminates

2. **Action Space Translation**: [desktop_env/desktop_env.py:403-418]() processes actions based on `action_space`:
   - `computer_13`: Structured action dictionary with predefined action types
   - `pyautogui`: Raw Python commands using PyAutoGUI library
   - `claude_computer_use`: Similar to PyAutoGUI with Claude-specific formatting
   - `autoglm_computer_use`: AutoGLM-specific action format

3. **PyAutoGUI Bug Fix**: [desktop_env/desktop_env.py:413-418]() applies `_fix_pyautogui_less_than_bug()` to handle the known issue where typing `<` produces `>` instead

4. **Command Execution**: Actions are executed via `PythonController.execute_python_command()` which sends commands to the VM's HTTP server

5. **Observation Collection**: [desktop_env/desktop_env.py:420-421]() captures screenshot, accessibility tree, and terminal output after action

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:381-423](), [OSWorld-main/desktop_env/desktop_env.py:26-92]()

## Result Evaluation

The `evaluate()` method ([desktop_env/desktop_env.py:425-488]()) computes task success:

### Evaluation Process

```mermaid
graph TB
    EvalStart["evaluate() called"]
    PostConfig["Execute postconfig setup<br/>(optional cleanup/finalization)"]
    CheckInfeasible{"evaluator.func<br/>== 'infeasible'?"}
    CheckFail{"Last action<br/>== 'FAIL'?"}
    
    MultiMetric{"Multiple<br/>metrics?"}
    
    subgraph "Single Metric Evaluation"
        GetResult1["result_getter(env, config)<br/>Retrieve actual state"]
        GetExpected1["expected_getter(env, config)<br/>Retrieve expected state"]
        CompareMetric1["metric(result, expected, options)<br/>Compute similarity"]
    end
    
    subgraph "Multiple Metric Evaluation"
        LoopMetrics["For each metric"]
        GetResult2["result_getter[i](env, config)<br/>Retrieve actual state"]
        GetExpected2["expected_getter[i](env, config)<br/>Retrieve expected state"]
        CompareMetric2["metric[i](result, expected, options)<br/>Compute similarity"]
        CheckConj{"metric_conj<br/>== 'and'?"}
        AndLogic["If any metric == 0.0: return 0<br/>Else: return average"]
        OrLogic["If any metric == 1.0: return 1<br/>Else: return max"]
    end
    
    EvalStart --> PostConfig
    PostConfig --> CheckInfeasible
    
    CheckInfeasible -->|Yes| CheckFail
    CheckFail -->|Yes| Return1["return 1.0"]
    CheckFail -->|No| Return0["return 0.0"]
    
    CheckInfeasible -->|No| MultiMetric
    
    MultiMetric -->|No| GetResult1
    GetResult1 --> GetExpected1
    GetExpected1 --> CompareMetric1
    CompareMetric1 --> ReturnScore["return score"]
    
    MultiMetric -->|Yes| LoopMetrics
    LoopMetrics --> GetResult2
    GetResult2 --> GetExpected2
    GetExpected2 --> CompareMetric2
    CompareMetric2 --> CheckConj
    CheckConj -->|Yes| AndLogic
    CheckConj -->|No| OrLogic
    AndLogic --> ReturnScore
    OrLogic --> ReturnScore
```

### Evaluation Components

The evaluation system uses three main components defined in [desktop_env/desktop_env.py:334-379]():

1. **Metrics** ([desktop_env/evaluators/metrics.py]()): Functions that compare actual vs expected states
   - `string_match`: Exact string comparison
   - `is_url_equal`: URL comparison ignoring protocol/trailing slashes
   - `compare_table`: Table structure and content comparison
   - Custom metrics for specific task types

2. **Result Getters** ([desktop_env/evaluators/getters/]()): Functions that retrieve actual VM state
   - Chrome getters: bookmarks, history, tabs, downloads
   - File getters: VM files, Google Drive files
   - Application getters: VSCode, GIMP, VLC, LibreOffice states
   - System getters: screen size, terminal output, process lists

3. **Expected Getters** ([desktop_env/evaluators/getters/]()): Functions that retrieve expected states (often from cache files)

### Multiple Metric Conjunction

When a task has multiple evaluation criteria ([desktop_env/desktop_env.py:445-473]()):

- **AND conjunction** (`metric_conj: "and"`): All metrics must pass (average score)
- **OR conjunction** (`metric_conj: "or"`): At least one metric must pass (max score)

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:425-488](), [OSWorld-main/desktop_env/desktop_env.py:334-379]()

## Results and Output

### Directory Structure

The `result_dir` contains organized output for each task execution:

```
results/
├── task_id_1/
│   ├── trajectory_0/
│   │   ├── screenshots/
│   │   │   ├── step_0.png
│   │   │   ├── step_1.png
│   │   │   └── ...
│   │   ├── actions.json
│   │   ├── trajectory.mp4
│   │   └── metadata.json
│   └── evaluation.json
├── task_id_2/
│   └── ...
└── summary.json
```

### Output Files

| File | Description |
|------|-------------|
| `screenshots/step_N.png` | Screenshot captured after each action |
| `actions.json` | List of all actions executed with timestamps |
| `trajectory.mp4` | Video recording of task execution (if recording enabled) |
| `metadata.json` | Task configuration, agent parameters, execution time |
| `evaluation.json` | Evaluation score, metric results, getter outputs |
| `summary.json` | Aggregate statistics across all executed tasks |

### Viewing Results

Use the `show_result.py` script to analyze results:

```bash
python show_result.py
```

This script provides:
- Success rate statistics
- Per-task evaluation scores
- Failed task analysis
- Average steps per task
- Execution time statistics

**Sources:** [OSWorld-main/README.md:168-172]()

## Common Configuration Patterns

### Development and Debugging

For iterative development with full visibility:

```bash
python run.py \
    --provider_name vmware \
    --path_to_vm Ubuntu/Ubuntu.vmx \
    --headless false \  # Show VM GUI for debugging
    --observation_type screenshot_a11y_tree \  # Full observations
    --max_steps 30 \  # More steps for exploration
    --sleep_after_execution 5 \  # Longer pause to observe actions
    --result_dir ./debug_results
```

### Quick Testing

For rapid iteration on small task subsets:

```bash
python run.py \
    --provider_name docker \  # Faster startup than VMware
    --os_type Ubuntu \
    --headless \
    --observation_type screenshot \
    --max_steps 10 \
    --filter_tasks "task_001,task_002,task_003"
```

### Production Evaluation

For benchmarking on official task set:

```bash
python run.py \
    --provider_name aws \
    --region us-east-1 \
    --os_type Ubuntu \
    --headless \
    --observation_type screenshot \
    --model gpt-4o \
    --max_steps 15 \
    --sleep_after_execution 3 \
    --enable_proxy \  # Enable for tasks requiring proxy
    --result_dir ./official_results
```

**Sources:** [OSWorld-main/README.md:141-166]()

## Provider-Specific Considerations

### VMware and VirtualBox

- Requires `vmrun` or `VBoxManage` command-line tools installed
- VM must be pre-configured with snapshot named `init_state`
- Path to VM must be absolute path to `.vmx` or `.vbox` file
- Environment state persists between tasks (requires snapshot revert)
- See [VMware Workstation Pro](#6.1) and [VirtualBox](#6.2) for setup details

### Docker

- Automatically downloads and manages VM images
- No manual VM setup required
- Supports KVM acceleration on compatible hosts
- Faster startup than VMware/VirtualBox
- Environment always starts clean (no snapshot needed)
- See [Docker with KVM](#6.3) for setup details

### AWS

- Uses host-client architecture for single environment execution
- Requires AWS credentials and security group configuration
- VM instances are ephemeral (launched on-demand)
- More expensive per task but enables parallelization
- See [AWS Host-Client Architecture](#6.4) for setup details

**Sources:** [OSWorld-main/README.md:43-103](), [OSWorld-main/desktop_env/desktop_env.py:161-166]()

## Troubleshooting

### Environment Setup Failures

If `reset()` fails repeatedly:

1. **Check VM connectivity**: Verify HTTP server on port 5000 is accessible
2. **Verify credentials**: Ensure `client_password` matches VM user password
3. **Inspect logs**: Look for setup controller errors in console output
4. **Manual verification**: SSH into VM and test commands manually
5. **Increase retries**: Modify `MAX_RETRIES` in [desktop_env/desktop_env.py:22]()

### Action Execution Issues

If actions fail to execute properly:

1. **Check action space**: Verify `action_space` parameter matches agent output format
2. **Test PyAutoGUI**: Run simple commands like `pyautogui.moveTo(100, 100)` in VM
3. **Inspect controller logs**: Enable debug logging for PythonController
4. **Verify screen size**: Ensure coordinates are within VM screen bounds

### Evaluation Failures

If `evaluate()` returns unexpected scores:

1. **Check getter output**: Print result_state to verify data retrieval
2. **Verify expected state**: Check if expected getter loads correct reference data
3. **Test metric manually**: Call metric function directly with sample data
4. **Review task config**: Ensure evaluator config matches actual task requirements

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:252-300](), [OSWorld-main/desktop_env/desktop_env.py:425-488]()

---

# Page: Parallel Execution

# Parallel Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md](OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md)
- [OSWorld-main/README.md](OSWorld-main/README.md)

</details>



## Purpose and Scope

This document explains OSWorld's parallel execution capabilities, which enable running multiple benchmark tasks simultaneously across multiple virtual machine instances. Parallel execution dramatically reduces evaluation time - with sufficient parallelization, the complete 369-task benchmark can be completed in under one hour.

For single-threaded task execution, see [Single Environment Execution](#4.2). For task configuration details, see [Task Configuration](#4.1). For monitoring parallel execution progress, see [Recording and Monitoring](#4.4).

**Sources:** [OSWorld-main/README.md:155-166](), [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:1-11]()

---

## Run Script Architecture

Parallel execution is enabled through `run_multienv.py` and its agent-specific variants (e.g., `run_multienv_openaicua.py`, `run_multienv_claude.py`). These scripts extend the single-environment execution model by managing multiple `DesktopEnv` instances concurrently.

### Script Variants

| Script Pattern | Purpose | Example |
|----------------|---------|---------|
| `run_multienv.py` | Generic parallel execution for custom agents | Base implementation |
| `run_multienv_openaicua.py` | OpenAI Computer Use Agent evaluation | GPT-4o, computer-use-preview |
| `run_multienv_claude.py` | Anthropic Claude evaluation | claude-4-sonnet via AWS Bedrock |
| `run_multienv_xxx.py` | Agent-specific implementations | Located in root directory |

**Sources:** [OSWorld-main/README.md:155-166](), [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:268-298]()

---

## Parallelization Model

### Task Distribution Flow

```mermaid
sequenceDiagram
    participant Script as "run_multienv.py"
    participant TaskQueue as "Task Queue"
    participant Pool as "Process Pool"
    participant Env1 as "DesktopEnv 1<br/>(VM Instance 1)"
    participant Env2 as "DesktopEnv 2<br/>(VM Instance 2)"
    participant EnvN as "DesktopEnv N<br/>(VM Instance N)"
    
    Script->>TaskQueue: "Load all tasks from<br/>test_all.json"
    Script->>Pool: "Initialize with --num_envs"
    
    Pool->>Env1: "Create VM instance 1"
    Pool->>Env2: "Create VM instance 2"
    Pool->>EnvN: "Create VM instance N"
    
    loop "Until all tasks complete"
        TaskQueue->>Env1: "Assign next task"
        TaskQueue->>Env2: "Assign next task"
        TaskQueue->>EnvN: "Assign next task"
        
        Env1->>Env1: "reset() → setup → step() loop → evaluate()"
        Env2->>Env2: "reset() → setup → step() loop → evaluate()"
        EnvN->>EnvN: "reset() → setup → step() loop → evaluate()"
        
        Env1->>TaskQueue: "Task result + metrics"
        Env2->>TaskQueue: "Task result + metrics"
        EnvN->>TaskQueue: "Task result + metrics"
    end
    
    Pool->>Script: "All tasks complete"
    Script->>Script: "Aggregate results"
```

**Diagram: Parallel Task Distribution and Execution**

Each `DesktopEnv` instance manages an independent VM and processes tasks sequentially from the shared task queue. When an environment completes a task, it immediately requests the next available task, ensuring efficient resource utilization.

**Sources:** [OSWorld-main/README.md:155-166](), [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:2-10]()

---

## Basic Usage

### Command Structure

```bash
python run_multienv.py \
    --provider_name <provider> \
    --headless \
    --observation_type screenshot \
    --model <model_name> \
    --max_steps 15 \
    --num_envs 10 \
    --result_dir ./results \
    --client_password <password>
```

### Critical Parameters

| Parameter | Description | Typical Values | Impact |
|-----------|-------------|----------------|--------|
| `--num_envs` | Number of parallel VM instances | 1-50+ | Controls parallelism degree |
| `--provider_name` | VM provider for hosting | `vmware`, `docker`, `aws` | Determines infrastructure type |
| `--max_steps` | Maximum steps per task | 15-50 | Task timeout control |
| `--result_dir` | Output directory for results | `./results` | Where trajectories are saved |
| `--test_all_meta_path` | Task list JSON file | `evaluation_examples/test_all.json` | Defines task queue |
| `--client_password` | VM user password | Provider-dependent | Required for sudo operations |
| `--headless` | Run VMs without GUI | Flag (present/absent) | Reduces resource usage |

**Sources:** [OSWorld-main/README.md:155-166](), [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:300-306]()

---

## Provider-Specific Parallel Support

### VMware Workstation Pro

VMware supports parallel execution on bare metal machines with sufficient CPU cores and memory. Each VM instance requires:
- 2+ CPU cores
- 4GB+ RAM
- Independent snapshot management

```bash
python run_multienv.py \
    --provider_name vmware \
    --path_to_vm Ubuntu/Ubuntu.vmx \
    --num_envs 5 \
    --headless
```

**Limitations:** License-dependent concurrent VM limits; resource-intensive on single host.

**Sources:** [OSWorld-main/README.md:42-76]()

### Docker with KVM

Docker provider enables efficient parallelization on virtualized servers with KVM acceleration:

```bash
python run_multienv.py \
    --provider_name docker \
    --os_type Ubuntu \
    --num_envs 10 \
    --headless
```

**Advantages:**
- Lightweight container-based VM management
- KVM acceleration for near-native performance
- No license restrictions
- Better resource isolation

**KVM Check:**
```bash
egrep -c '(vmx|svm)' /proc/cpuinfo
# Returns >0 if KVM supported
```

**Sources:** [OSWorld-main/README.md:77-96]()

### AWS Host-Client Architecture

For large-scale parallel evaluation, OSWorld supports AWS EC2 with a specialized Host-Client architecture.

**Sources:** [OSWorld-main/README.md:97-101](), [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:1-11]()

---

## AWS Host-Client Architecture

### Architecture Overview

```mermaid
graph TB
    subgraph "Host Instance"
        HostVM["Host EC2 Instance<br/>t3.large or c4.8xlarge"]
        RunScript["run_multienv_xxx.py<br/>--num_envs N"]
        TaskQueue["Task Queue<br/>from test_all.json"]
        ProviderMgr["AWS Provider Manager<br/>desktop_env/providers/aws/"]
        MonitorSvc["Web Monitor<br/>:8080"]
    end
    
    subgraph "AWS Infrastructure"
        EC2API["EC2 API<br/>LaunchInstances<br/>TerminateInstances"]
        AMI["Pre-configured AMI<br/>IMAGE_ID_MAP"]
        SecurityGroup["Security Group<br/>AWS_SECURITY_GROUP_ID"]
        VPC["VPC Subnet<br/>AWS_SUBNET_ID"]
    end
    
    subgraph "Client Instances (Auto-scaled)"
        Client1["Client 1<br/>osworld.service<br/>HTTP :5000<br/>VNC :5910"]
        Client2["Client 2<br/>osworld.service<br/>HTTP :5000<br/>VNC :5910"]
        ClientN["Client N<br/>osworld.service<br/>HTTP :5000<br/>VNC :5910"]
    end
    
    RunScript-->|"Creates N workers"| ProviderMgr
    ProviderMgr-->|"Reads credentials"| EC2API
    ProviderMgr-->|"Uses"| AMI
    
    EC2API-->|"Launches in"| VPC
    EC2API-->|"Applies"| SecurityGroup
    EC2API-->|"Creates from"| AMI
    
    EC2API-->|"Provisions"| Client1
    EC2API-->|"Provisions"| Client2
    EC2API-->|"Provisions"| ClientN
    
    TaskQueue-->|"Distributes tasks"| Client1
    TaskQueue-->|"Distributes tasks"| Client2
    TaskQueue-->|"Distributes tasks"| ClientN
    
    Client1-->|"Results"| HostVM
    Client2-->|"Results"| HostVM
    ClientN-->|"Results"| HostVM
    
    MonitorSvc-->|"Tracks"| Client1
    MonitorSvc-->|"Tracks"| Client2
    MonitorSvc-->|"Tracks"| ClientN
```

**Diagram: AWS Host-Client Parallel Execution Architecture**

### Component Responsibilities

| Component | File Location | Responsibility |
|-----------|---------------|----------------|
| Host Instance | N/A (EC2) | Runs `run_multienv_xxx.py`, manages task distribution |
| AWS Provider Manager | [desktop_env/providers/aws/manager.py]() | Programmatic EC2 instance lifecycle management |
| Client AMI | IMAGE_ID_MAP | Pre-configured Ubuntu 22.04 with osworld.service |
| osworld.service | [desktop_env/server/]() | HTTP server for receiving commands |
| Security Group | AWS_SECURITY_GROUP_ID | Network access control (ports 22, 80, 5000, 5910, 9222, etc.) |

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:1-11](), [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:107-128]()

### Pre-configured AMI Regions

```mermaid
graph LR
    ImageMap["IMAGE_ID_MAP<br/>desktop_env/providers/aws/manager.py"]
    
    USEast["us-east-1<br/>ami-0d23263edb96951d8<br/>1920x1080"]
    APEast["ap-east-1<br/>ami-0c092a5b8be4116f5<br/>1920x1080"]
    
    ImageMap-->USEast
    ImageMap-->APEast
    
    USEast-->|"Contains"| Services1["HTTP :5000<br/>VNC :5910<br/>Chrome CDP :9222<br/>osworld.service"]
    APEast-->|"Contains"| Services2["HTTP :5000<br/>VNC :5910<br/>Chrome CDP :9222<br/>osworld.service"]
```

**Diagram: AWS AMI Distribution**

The `IMAGE_ID_MAP` dictionary in the AWS provider manager maps regions to pre-configured AMI IDs. Each AMI includes the complete OSWorld client environment with all necessary services pre-installed.

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:111-123]()

### Required Environment Variables

Before running parallel evaluation on AWS, configure these environment variables on the host instance:

```bash
# AWS Credentials
export AWS_ACCESS_KEY_ID="your_access_key"
export AWS_SECRET_ACCESS_KEY="your_secret_access_key"
export AWS_REGION="us-east-1"  # or ap-east-1

# Infrastructure Configuration
export AWS_SECURITY_GROUP_ID="sg-xxxx"  # From Step 1.3
export AWS_SUBNET_ID="subnet-xxxx"      # From Step 1.3
```

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:253-264]()

### Security Group Configuration

The AWS Security Group must permit these ports for OSWorld operation:

#### Inbound Rules

| Port | Protocol | Source | Purpose |
|------|----------|--------|---------|
| 22 | TCP | 0.0.0.0/0 | SSH access |
| 80 | TCP | 172.31.0.0/16 | HTTP traffic (internal) |
| 5000 | TCP | 172.31.0.0/16 | OSWorld backend service |
| 5910 | TCP | 0.0.0.0/0 | NoVNC visualization |
| 8006 | TCP | 172.31.0.0/16 | VNC service |
| 8080 | TCP | 172.31.0.0/16 | VLC service |
| 8081 | TCP | 172.31.0.0/16 | Additional service |
| 9222 | TCP | 172.31.0.0/16 | Chrome DevTools Protocol |

**Critical:** Port configuration must exactly match these specifications to prevent task failures due to connection issues.

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:130-157]()

---

## Running Large-Scale Evaluations

### AWS Parallel Execution Example

```bash
# OpenAI Computer Use Agent (5 parallel environments)
python run_multienv_openaicua.py \
    --headless \
    --observation_type screenshot \
    --model computer-use-preview \
    --result_dir ./results_operator \
    --test_all_meta_path evaluation_examples/test_all.json \
    --region us-east-1 \
    --max_steps 50 \
    --num_envs 5 \
    --client_password osworld-public-evaluation

# Anthropic Claude via AWS Bedrock (10 parallel environments)
python run_multienv_claude.py \
    --headless \
    --observation_type screenshot \
    --action_space claude_computer_use \
    --model claude-4-sonnet-20250514 \
    --result_dir ./results_claude \
    --test_all_meta_path evaluation_examples/test_all.json \
    --max_steps 50 \
    --num_envs 10 \
    --provider_name aws \
    --client_password osworld-public-evaluation
```

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:268-298]()

### Instance Type Recommendations

| Parallel Environments | Host Instance Type | vCPUs | Memory | Notes |
|------------------------|-------------------|-------|--------|-------|
| < 5 | t3.medium | 2 | 4GB | Budget option |
| 5-15 | t3.large | 2 | 8GB | Standard evaluation |
| 15+ | c4.8xlarge | 36 | 60GB | Large-scale evaluation |

**Rationale:** The host manages task distribution, monitoring, and result aggregation. Client instances handle actual task execution, so host requirements scale with parallelism degree.

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:18-20]()

---

## Resource Management

### Memory and CPU Considerations

Each `DesktopEnv` instance requires:
- **CPU:** 2 cores minimum per VM
- **Memory:** 4GB minimum per VM
- **Storage:** 20GB per VM snapshot
- **Network:** Stable connection for HTTP/VNC/CDP communication

### Calculating Total Resources

```
Total CPU Cores = num_envs × 2 (minimum)
Total Memory = num_envs × 4GB (minimum)
Total Storage = num_envs × 20GB (snapshots) + result_dir size
```

### Provider-Specific Limits

| Provider | Typical Max Parallel | Limiting Factor |
|----------|---------------------|-----------------|
| VMware Workstation Pro | 5-10 | License, host resources |
| VirtualBox | 3-8 | Host resources |
| Docker (KVM) | 10-20 | CPU cores, memory |
| Docker (no KVM) | 5-10 | CPU overhead without acceleration |
| AWS | 50+ | AWS account limits, cost |

**Sources:** [OSWorld-main/README.md:42-104]()

---

## Task Queue Management

### Task Loading

```mermaid
graph TB
    MetaFile["test_all.json<br/>evaluation_examples/"]
    
    TaskList["Task List<br/>[task1, task2, ..., task369]"]
    
    Queue["Shared Task Queue"]
    
    Worker1["Worker 1<br/>DesktopEnv instance"]
    Worker2["Worker 2<br/>DesktopEnv instance"]
    WorkerN["Worker N<br/>DesktopEnv instance"]
    
    MetaFile-->|"Parse JSON"| TaskList
    TaskList-->|"Initialize"| Queue
    
    Queue-->|"pop() task when ready"| Worker1
    Queue-->|"pop() task when ready"| Worker2
    Queue-->|"pop() task when ready"| WorkerN
    
    Worker1-->|"Complete → request next"| Queue
    Worker2-->|"Complete → request next"| Queue
    WorkerN-->|"Complete → request next"| Queue
```

**Diagram: Task Queue Distribution Mechanism**

The `run_multienv.py` script loads all tasks from the metadata file and maintains a shared queue. Workers (parallel `DesktopEnv` instances) consume tasks from the queue until depleted, ensuring balanced workload distribution.

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:268-298]()

### Result Aggregation

Each worker writes results to the configured `--result_dir` with this structure:

```
results/
├── task_id_1/
│   ├── trajectory.json
│   ├── screenshots/
│   └── recording.mp4
├── task_id_2/
│   └── ...
└── summary.json
```

After completion, run result analysis:

```bash
python show_result.py
```

**Sources:** [OSWorld-main/README.md:168-172]()

---

## Monitoring Parallel Execution

### Web Monitoring Interface

The host instance provides a web-based monitoring tool on port 8080:

```bash
# On host instance
cd monitor
pip install -r requirements.txt
python main.py

# Access via browser
# http://<host-public-ip>:8080
```

The monitor displays:
- Active worker status
- Task completion progress
- Real-time performance metrics
- Error logs

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:314-330]()

### VNC Access to Client Instances

For debugging, access individual client VMs via VNC:

```
http://<client-public-ip>:5910/vnc.html
Password: osworld-public-evaluation (AWS default)
         or custom client_password
```

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:333-336]()

---

## Performance Optimization

### Parallelization Efficiency

Time to complete 369 tasks:

| Configuration | Time | Speedup |
|---------------|------|---------|
| Single environment | ~92 hours | 1× |
| 5 parallel environments | ~18 hours | 5× |
| 15 parallel environments | ~6 hours | 15× |
| 50 parallel environments | **< 1 hour** | **>90×** |

**Note:** Speedup is near-linear up to resource limits. Diminishing returns occur when task distribution becomes unbalanced (some tasks take significantly longer than others).

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:2-3]()

### Cost Considerations (AWS)

Typical AWS costs for complete benchmark evaluation:

| Instance Type | Hourly Cost | Parallel Envs | Total Time | Total Cost |
|---------------|-------------|---------------|------------|------------|
| t3.large (host) + t3.medium (clients) | ~$0.50/env/hr | 5 | 18 hours | ~$45 |
| t3.large (host) + t3.medium (clients) | ~$0.50/env/hr | 15 | 6 hours | ~$45 |
| c4.8xlarge (host) + c4.large (clients) | ~$1.50/env/hr | 50 | 1 hour | ~$75 |

**Recommendation:** Use higher parallelism for faster results; total cost remains relatively constant due to reduced wall-clock time.

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:18-25]()

---

## Common Issues and Solutions

### Insufficient Resources

**Symptom:** VM creation failures, slow performance
**Solution:** Reduce `--num_envs` or upgrade host instance type

### Network Connectivity

**Symptom:** Tasks fail with connection errors
**Solution:** Verify Security Group rules match specifications in [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:137-157]()

### Task Distribution Imbalance

**Symptom:** Some workers finish early, others run long tasks
**Solution:** This is expected; queue automatically rebalances. Consider task ordering optimization for minor improvements.

### AWS Instance Launch Failures

**Symptom:** "Insufficient capacity" or quota errors
**Solution:** 
- Request quota increase via AWS Support
- Try different region (us-east-1 or ap-east-1)
- Reduce `--num_envs`

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:344-345]()

---

## Summary

Parallel execution in OSWorld provides:

1. **Linear Scalability:** Near-linear speedup with increased parallelism
2. **Provider Flexibility:** Support for VMware, Docker, and AWS
3. **Production-Ready Infrastructure:** AWS Host-Client architecture for large-scale evaluation
4. **Monitoring Tools:** Web interface and VNC access for debugging
5. **Cost Efficiency:** Complete benchmark evaluation in under 1 hour with sufficient resources

For detailed AWS deployment instructions, see [AWS Public Evaluation](#7). For monitoring tools, see [Recording and Monitoring](#4.4).

**Sources:** [OSWorld-main/README.md:155-172](), [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:1-345]()

---

# Page: Recording and Monitoring

# Recording and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md](OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md)
- [OSWorld-main/desktop_env/controllers/python.py](OSWorld-main/desktop_env/controllers/python.py)

</details>



## Purpose and Scope

This document covers the recording and monitoring capabilities in OSWorld that enable observation and analysis of task execution. These features allow developers and researchers to track execution progress, debug agent behavior, and collect visual evidence of task outcomes.

**Scope of this document:**
- Video recording of task execution via HTTP server endpoints
- Web-based monitoring dashboard for tracking parallel experiments
- VNC remote desktop access for real-time visual inspection

**Related documentation:**
- For task execution workflows, see [Task Execution](#4)
- For AWS infrastructure setup, see [AWS Public Evaluation](#7)
- For the HTTP server implementation, refer to the server code in `desktop_env/server/`

## Monitoring Architecture Overview

OSWorld provides three complementary monitoring mechanisms that operate at different levels of granularity and real-time access.

```mermaid
graph TB
    subgraph "Monitoring Systems"
        VideoRec["Video Recording System<br/>PythonController.start_recording()<br/>PythonController.end_recording()"]
        WebMonitor["Web Monitoring Dashboard<br/>monitor/main.py<br/>Port 8080"]
        VNCAccess["VNC Remote Access<br/>Port 5910<br/>NoVNC Interface"]
    end
    
    subgraph "VM Environment"
        HTTPServer["HTTP Server :5000<br/>/start_recording<br/>/end_recording"]
        RecordingService["Screen Recording Process<br/>FFmpeg/scrot"]
        VNCServer["VNC Server :5910<br/>x11vnc/TigerVNC"]
        Desktop["Desktop Environment<br/>X11 Display"]
    end
    
    subgraph "Host/Client"
        DesktopEnv["DesktopEnv"]
        Controller["PythonController"]
        MonitorWeb["Web Browser :8080"]
        VNCClient["Web Browser :5910/vnc.html"]
    end
    
    subgraph "Output Storage"
        VideoFile["Video Files<br/>.mp4 recordings"]
        Logs["Execution Logs<br/>trajectories, results"]
        Screenshots["Screenshots<br/>observation images"]
    end
    
    DesktopEnv -->|Controls| Controller
    Controller -->|HTTP POST| VideoRec
    VideoRec -->|"/start_recording<br/>/end_recording"| HTTPServer
    HTTPServer -->|Manages| RecordingService
    RecordingService -->|Captures| Desktop
    HTTPServer -->|Returns video| VideoFile
    
    MonitorWeb -->|Views| WebMonitor
    WebMonitor -->|Reads| Logs
    WebMonitor -->|Displays| Screenshots
    
    VNCClient -->|Connects to| VNCAccess
    VNCAccess -->|Streams| VNCServer
    VNCServer -->|Shares| Desktop
```

**Sources:**
- [desktop_env/controllers/python.py:410-454]()
- [PUBLIC_EVALUATION_GUIDELINE.md:314-336]()

## Video Recording

### Overview

The video recording system captures screen activity during task execution, allowing post-hoc analysis of agent behavior and task outcomes. Recording is controlled via the `PythonController` class, which communicates with the VM's HTTP server to start and stop screen capture.

### API Methods

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|--------------|
| `start_recording()` | Initiates screen recording on the VM | None | None (logs success/failure) |
| `end_recording(dest)` | Stops recording and saves video file | `dest`: Local file path for saving | None (writes video to `dest`) |

### Recording Flow

```mermaid
sequenceDiagram
    participant Agent
    participant DesktopEnv
    participant PythonController
    participant HTTPServer
    participant FFmpeg
    participant FileSystem
    
    Agent->>DesktopEnv: Begin task execution
    DesktopEnv->>PythonController: start_recording()
    PythonController->>HTTPServer: POST /start_recording
    HTTPServer->>FFmpeg: Start screen capture process
    FFmpeg->>FFmpeg: Record display to buffer
    HTTPServer-->>PythonController: 200 OK
    PythonController-->>DesktopEnv: Recording started
    
    Note over Agent,FFmpeg: Task execution proceeds...
    
    Agent->>DesktopEnv: Complete task
    DesktopEnv->>PythonController: end_recording(dest="/path/to/video.mp4")
    PythonController->>HTTPServer: POST /end_recording
    HTTPServer->>FFmpeg: Stop capture, finalize video
    FFmpeg->>HTTPServer: Return video data
    HTTPServer-->>PythonController: 200 OK + video stream
    PythonController->>FileSystem: Write chunks to dest file
    FileSystem-->>PythonController: File saved
    PythonController-->>DesktopEnv: Recording complete
```

**Sources:**
- [desktop_env/controllers/python.py:410-429]() (start_recording method)
- [desktop_env/controllers/python.py:431-454]() (end_recording method)

### Implementation Details

The recording implementation uses a retry mechanism with configurable attempts and intervals:

```python
# From PythonController.__init__
self.retry_times = 3
self.retry_interval = 5  # seconds
```

**Start Recording Process:**
1. Sends POST request to `http://{vm_ip}:{server_port}/start_recording`
2. Retries up to 3 times with 5-second intervals on failure
3. Logs success or error messages via Python's logging system

**End Recording Process:**
1. Sends POST request to `http://{vm_ip}:{server_port}/end_recording`
2. Receives video data as chunked HTTP response
3. Writes chunks to destination file in 8192-byte blocks
4. Retries on failure using same retry configuration

### Usage Example

Recording is typically integrated into the task execution loop:

```python
# Pseudocode for typical usage
controller = PythonController(vm_ip=vm_ip, server_port=5000)

# Start recording before task execution
controller.start_recording()

# Execute task actions
for action in task_actions:
    controller.execute_action(action)

# Stop recording and save
controller.end_recording(dest="./recordings/task_123.mp4")
```

**Sources:**
- [desktop_env/controllers/python.py:410-454]()

## Web Monitoring Dashboard

### Overview

The web monitoring dashboard provides real-time visibility into parallel task execution across multiple VM environments. It displays execution progress, task status, screenshots, and detailed logs through a web interface accessible on port 8080.

### Architecture

```mermaid
graph TB
    subgraph "Host Instance"
        WebServer["Monitor Web Server<br/>monitor/main.py<br/>Port 8080"]
        FileWatcher["File System Watcher<br/>Monitors result_dir"]
    end
    
    subgraph "Result Directory Structure"
        ResultDir["result_dir/"]
        TaskDirs["task_id_1/<br/>task_id_2/<br/>..."]
        Trajectories["trajectories.jsonl<br/>Action sequences"]
        ResultJSON["result.json<br/>Evaluation scores"]
        ScreenshotPNG["screenshots/*.png<br/>Observations"]
    end
    
    subgraph "Client Browsers"
        Browser1["Browser: Overview Page<br/>Task grid view"]
        Browser2["Browser: Task Detail<br/>Trajectory viewer"]
    end
    
    ResultDir --> TaskDirs
    TaskDirs --> Trajectories
    TaskDirs --> ResultJSON
    TaskDirs --> ScreenshotPNG
    
    FileWatcher -->|Scans| ResultDir
    FileWatcher -->|Parses| Trajectories
    FileWatcher -->|Parses| ResultJSON
    FileWatcher -->|Serves| ScreenshotPNG
    
    WebServer -->|Renders| Browser1
    WebServer -->|Renders| Browser2
    Browser1 -->|Requests data| WebServer
    Browser2 -->|Requests data| WebServer
    
    WebServer <--> FileWatcher
```

**Sources:**
- [PUBLIC_EVALUATION_GUIDELINE.md:314-330]()

### Setup and Access

**Installation:**
```bash
cd monitor
pip install -r requirements.txt
python main.py
```

**Access URL:**
```
http://<host-public-ip>:8080
```

For AWS deployments, the host instance's public IP can be found in the EC2 console instance details.

### Features

The monitoring dashboard provides:

| Feature | Description |
|---------|-------------|
| **Task Grid View** | Overview of all tasks showing status (running, completed, failed) |
| **Progress Tracking** | Real-time updates as tasks execute across parallel environments |
| **Screenshot Display** | Visual snapshots of task execution at each step |
| **Trajectory Viewer** | Detailed action sequences and observations |
| **Result Aggregation** | Evaluation scores and success metrics |
| **Log Access** | Error messages and execution details |

### Security Configuration

For AWS deployments, ensure port 8080 is accessible in the security group:

| Type | Protocol | Port | Source | Description |
|------|----------|------|--------|-------------|
| Custom TCP | TCP | 8080 | Your IP/0.0.0.0/0 | Monitor web interface |

**Sources:**
- [PUBLIC_EVALUATION_GUIDELINE.md:27-29]()
- [PUBLIC_EVALUATION_GUIDELINE.md:314-330]()

## VNC Remote Access

### Overview

VNC (Virtual Network Computing) provides real-time remote desktop access to VM environments, enabling visual inspection of task execution as it occurs. This is particularly useful for debugging agent behavior and understanding failure modes.

### Access Configuration

```mermaid
graph LR
    subgraph "User Machine"
        WebBrowser["Web Browser"]
    end
    
    subgraph "VM Instance"
        NoVNC["NoVNC Web Interface<br/>Port 5910"]
        VNCServer["VNC Server Process<br/>x11vnc/TigerVNC"]
        X11["X11 Display :0<br/>Desktop Session"]
        Password["VNC Password<br/>osworld-public-evaluation"]
    end
    
    WebBrowser -->|"http://<vm-ip>:5910/vnc.html"| NoVNC
    NoVNC -->|WebSocket| VNCServer
    NoVNC -.->|Requires| Password
    VNCServer -->|Streams| X11
    
    X11 -.->|Displays| Applications["Running Applications<br/>Chrome, Terminal, etc."]
```

**Sources:**
- [PUBLIC_EVALUATION_GUIDELINE.md:333-336]()

### Connection Details

**Access URL:**
```
http://<client-public-ip>:5910/vnc.html
```

**Default Credentials:**
- Password: `osworld-public-evaluation`

**Port Requirements:**

| Type | Protocol | Port | Source | Description |
|------|----------|------|--------|-------------|
| Custom TCP | TCP | 5910 | 0.0.0.0/0 | NoVNC visualization port |
| Custom TCP | TCP | 8006 | 172.31.0.0/16 | VNC service port |

### Use Cases

VNC access is valuable for:

1. **Live Debugging**: Observe agent actions as they execute in real-time
2. **Failure Analysis**: See the exact state when tasks fail
3. **Behavior Verification**: Confirm that actions produce expected visual results
4. **Manual Intervention**: Interact with the VM if needed for setup or debugging
5. **Training Data Collection**: Watch execution to understand task requirements

### Security Considerations

- VNC exposes the desktop environment over the network
- Default password is set in pre-configured AMIs
- For production use, consider:
  - Restricting source IPs in security group rules
  - Using SSH tunneling for VNC connections
  - Changing default passwords
  - Enabling VNC encryption

**Sources:**
- [PUBLIC_EVALUATION_GUIDELINE.md:333-336]()
- [PUBLIC_EVALUATION_GUIDELINE.md:130-156]() (Security group configuration)

## Integration with Task Execution

### Recording in Parallel Execution

When running parallel evaluations using `run_multienv_*.py` scripts, recording and monitoring work across all environments simultaneously:

```mermaid
graph TB
    subgraph "Host Orchestration"
        RunScript["run_multienv_xxx.py<br/>--num_envs N"]
        Monitor["Web Monitor :8080<br/>Aggregates all results"]
    end
    
    subgraph "Parallel VM Environments"
        VM1["Client VM 1<br/>HTTP :5000<br/>VNC :5910"]
        VM2["Client VM 2<br/>HTTP :5000<br/>VNC :5910"]
        VMN["Client VM N<br/>HTTP :5000<br/>VNC :5910"]
    end
    
    subgraph "Recording Outputs"
        Videos["Video Recordings<br/>task_1.mp4, task_2.mp4, ..."]
        Results["Result Directory<br/>trajectories, scores, logs"]
    end
    
    RunScript -->|Launches| VM1
    RunScript -->|Launches| VM2
    RunScript -->|Launches| VMN
    
    VM1 -->|Saves to| Videos
    VM2 -->|Saves to| Videos
    VMN -->|Saves to| Videos
    
    VM1 -->|Writes to| Results
    VM2 -->|Writes to| Results
    VMN -->|Writes to| Results
    
    Results -->|Read by| Monitor
    
    User["User Browser"] -->|"Views :8080"| Monitor
    User -->|"VNC :5910"| VM1
    User -->|"VNC :5910"| VM2
    User -->|"VNC :5910"| VMN
```

**Sources:**
- [PUBLIC_EVALUATION_GUIDELINE.md:266-298]() (Parallel execution examples)
- [PUBLIC_EVALUATION_GUIDELINE.md:314-336]() (Monitoring and VNC)

### Typical Workflow

A complete monitoring workflow during evaluation:

1. **Pre-execution**: Start web monitoring dashboard
   ```bash
   cd monitor && python main.py
   ```

2. **Launch evaluation**: Start parallel execution with recording enabled
   ```bash
   python run_multienv_xxx.py --num_envs 5 --result_dir ./results
   ```

3. **Monitor progress**: 
   - View `http://<host-ip>:8080` for overall progress
   - Access VNC at `http://<client-ip>:5910/vnc.html` for specific VM inspection

4. **Post-execution**: 
   - Review recorded videos in result directories
   - Analyze trajectories and logs via web interface
   - Download results for further analysis

### Result Directory Structure

The monitoring dashboard and video recordings organize outputs as follows:

```
result_dir/
├── task_id_1/
│   ├── trajectories.jsonl          # Action-observation sequence
│   ├── result.json                  # Evaluation scores
│   ├── screenshots/
│   │   ├── step_0.png
│   │   ├── step_1.png
│   │   └── ...
│   └── recording.mp4                # Optional video recording
├── task_id_2/
│   └── ...
└── summary.json                     # Aggregate statistics
```

**Sources:**
- [PUBLIC_EVALUATION_GUIDELINE.md:311-330]()

## Error Handling and Troubleshooting

### Common Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Recording fails to start | Error logs in PythonController | Verify HTTP server is running on port 5000 |
| Web monitor shows no data | Empty dashboard | Check `result_dir` path and file permissions |
| VNC connection refused | Cannot access port 5910 | Verify security group allows port 5910 |
| VNC password rejected | Authentication failure | Confirm password is `osworld-public-evaluation` |
| Monitor port conflict | Cannot start on 8080 | Change port in monitor/main.py or kill conflicting process |

### Retry Mechanism

All PythonController monitoring methods implement automatic retry:

- **Retry count**: 3 attempts (configurable via `self.retry_times`)
- **Retry interval**: 5 seconds between attempts (configurable via `self.retry_interval`)
- **Logging**: Each retry attempt is logged for debugging

This is implemented in:
- [desktop_env/controllers/python.py:410-429]() (start_recording)
- [desktop_env/controllers/python.py:431-454]() (end_recording)

### Debugging Tips

1. **Check HTTP server connectivity**:
   ```bash
   curl http://<vm-ip>:5000/screenshot
   ```

2. **Verify VNC server is running**:
   ```bash
   ssh ubuntu@<vm-ip> "ps aux | grep vnc"
   ```

3. **Monitor logs in real-time**:
   ```bash
   tail -f results/*/trajectories.jsonl
   ```

4. **Test recording manually**:
   ```python
   from desktop_env.controllers.python import PythonController
   controller = PythonController(vm_ip="<vm-ip>", server_port=5000)
   controller.start_recording()
   # ... perform actions ...
   controller.end_recording("test.mp4")
   ```

**Sources:**
- [desktop_env/controllers/python.py:410-454]()
- [PUBLIC_EVALUATION_GUIDELINE.md:130-156]() (Security configuration)

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/desktop_env/desktop_env.py](OSWorld-main/desktop_env/desktop_env.py)
- [OSWorld-main/desktop_env/evaluators/README.md](OSWorld-main/desktop_env/evaluators/README.md)
- [OSWorld-main/desktop_env/evaluators/__init__.py](OSWorld-main/desktop_env/evaluators/__init__.py)

</details>



The Evaluation System in OSWorld provides a flexible, modular framework for assessing whether desktop automation tasks have been successfully completed. Unlike traditional benchmarks that rely on final answer verification, OSWorld's evaluation system must verify complex state changes across the entire desktop environment including file systems, browser state, application configurations, and system settings.

## Overview

The evaluation framework consists of three primary components: **metric functions** that define how to compare actual and expected states, **getter functions** that retrieve state from various sources in the VM, and **task configurations** that compose these components into complete evaluators. Each task specifies its own evaluation logic by selecting appropriate metrics and getters from the available library.

### High-Level Evaluation Architecture

```mermaid
graph TB
    subgraph "Task Configuration"
        TaskConfig["task_config JSON<br/>evaluator field"]
        MetricSpec["metric function(s)<br/>func field"]
        GetterSpec["getter function(s)<br/>result/expected fields"]
        OptionsSpec["metric options<br/>options field"]
    end
    
    subgraph "Evaluation Execution"
        DesktopEnvEvaluate["DesktopEnv.evaluate()"]
        PostConfig["postconfig setup<br/>optional pre-evaluation tasks"]
        GetterExecution["Execute getters<br/>retrieve VM state"]
        MetricExecution["Execute metrics<br/>compare states"]
    end
    
    subgraph "State Retrieval Layer"
        PythonController["PythonController<br/>VM command execution"]
        ChromeGetter["Chrome getters<br/>browser state"]
        FileGetter["File getters<br/>filesystem state"]
        AppGetter["Application getters<br/>app-specific state"]
        SystemGetter["System getters<br/>system state"]
    end
    
    subgraph "Data Sources in VM"
        ChromeData["Chrome DevTools Protocol<br/>:9222 + local files"]
        FileSystem["File System<br/>via HTTP :5000"]
        AppConfigs["Application Configs<br/>preferences, databases"]
        SystemState["System State<br/>commands, processes"]
    end
    
    subgraph "Evaluation Output"
        Score["Score: 0.0 - 1.0<br/>float or aggregated"]
    end
    
    TaskConfig --> DesktopEnvEvaluate
    MetricSpec --> DesktopEnvEvaluate
    GetterSpec --> DesktopEnvEvaluate
    OptionsSpec --> DesktopEnvEvaluate
    
    DesktopEnvEvaluate --> PostConfig
    PostConfig --> GetterExecution
    GetterExecution --> ChromeGetter
    GetterExecution --> FileGetter
    GetterExecution --> AppGetter
    GetterExecution --> SystemGetter
    
    ChromeGetter --> PythonController
    FileGetter --> PythonController
    AppGetter --> PythonController
    SystemGetter --> PythonController
    
    PythonController --> ChromeData
    PythonController --> FileSystem
    PythonController --> AppConfigs
    PythonController --> SystemState
    
    GetterExecution --> MetricExecution
    MetricExecution --> Score
```

**Sources**: [desktop_env/desktop_env.py:425-488](), [desktop_env/evaluators/README.md:1-11]()
</thinking>

The evaluation workflow begins when `DesktopEnv.evaluate()` is called after an agent completes a task. The system first executes any postconfig setup operations, then invokes getter functions to retrieve the actual state from the VM, compares this state against expected values using metric functions, and finally produces a normalized score between 0.0 and 1.0.

**Sources**: [desktop_env/desktop_env.py:425-488]()

## Evaluation Workflow

The evaluation process is invoked after an agent completes a task by calling `DesktopEnv.evaluate()`. The method orchestrates the complete verification workflow, from retrieving VM state to computing the final score.

### Evaluation Method Flow

```mermaid
sequenceDiagram
    participant Agent
    participant DesktopEnv
    participant SetupController
    participant Getters
    participant PythonController
    participant VM
    participant Metrics
    
    Agent->>DesktopEnv: evaluate()
    
    Note over DesktopEnv: Check for special actions
    alt Last action is FAIL
        DesktopEnv->>DesktopEnv: Return 0 (unless infeasible task)
    end
    
    DesktopEnv->>SetupController: setup(postconfig)
    SetupController->>VM: Execute post-evaluation setup
    VM-->>SetupController: Setup complete
    
    loop For each metric
        DesktopEnv->>Getters: result_getter(env, config)
        Getters->>PythonController: Request VM state
        PythonController->>VM: Query via HTTP :5000 or CDP :9222
        VM-->>PythonController: State data
        PythonController-->>Getters: Parsed state
        Getters-->>DesktopEnv: result_state
        
        alt Expected state defined
            DesktopEnv->>Getters: expected_getter(env, config)
            Getters-->>DesktopEnv: expected_state
        end
        
        DesktopEnv->>Metrics: metric(result, expected, options)
        Metrics-->>DesktopEnv: score (0.0-1.0)
    end
    
    Note over DesktopEnv: Aggregate multiple metrics<br/>using conjunction (and/or)
    
    DesktopEnv-->>Agent: Final score (0.0-1.0)
```

**Sources**: [desktop_env/desktop_env.py:425-488]()

### Evaluation Configuration in Task JSON

Each task defines its evaluation logic in the task configuration JSON file. The evaluator configuration specifies which metrics and getters to use:

```json
{
  "evaluator": {
    "func": "string_match",
    "result": {
      "type": "chrome_bookmark_url",
      "keyword": "github"
    },
    "expected": {
      "type": "exact_match",
      "value": "https://github.com/"
    },
    "options": {
      "ignore_case": true
    }
  }
}
```

**Evaluator Fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `func` | `str` or `list[str]` | Yes | Metric function name(s) from `desktop_env.evaluators.metrics` |
| `result` | `dict` or `list[dict]` | Yes | Getter configuration(s) for retrieving actual state |
| `expected` | `dict` or `list[dict]` | No | Getter configuration(s) for expected state (if metric requires comparison) |
| `options` | `dict` or `list[dict]` | No | Additional options passed to metric function |
| `conj` | `str` ("and" or "or") | No | How to combine multiple metrics (default: "and") |
| `postconfig` | `list[dict]` | No | Setup operations to run before evaluation |

**Sources**: [desktop_env/desktop_env.py:334-379]()

### Multiple Metrics Evaluation

Tasks can specify multiple metrics that must all pass (conjunction "and") or any one pass (conjunction "or"). When using multiple metrics, all fields must be lists of the same length:

```json
{
  "evaluator": {
    "func": ["string_match", "file_exists"],
    "conj": "and",
    "result": [
      {"type": "chrome_bookmark_url", "keyword": "example"},
      {"type": "vm_file", "path": "/home/user/document.txt"}
    ],
    "expected": [
      {"type": "exact_match", "value": "https://example.com"},
      null
    ],
    "options": [
      {"ignore_case": true},
      {}
    ]
  }
}
```

With `conj: "and"`, all metrics must return 1.0 for the evaluation to pass. With `conj: "or"`, any metric returning 1.0 causes the evaluation to pass. For "and" conjunction, the final score is the average of all metric scores. For "or" conjunction, the final score is the maximum.

**Sources**: [desktop_env/desktop_env.py:445-473]()

### Special Evaluation Cases

The evaluation system handles several special cases:

**Infeasible Tasks**: If `func` is `"infeasible"`, the task expects the agent to recognize it cannot be completed. The evaluation returns 1.0 if the last action is `"FAIL"`, otherwise 0.

**Early Termination**: If the last action is `"FAIL"` for normal tasks, evaluation returns 0 without executing getters.

**Postconfig Setup**: The `postconfig` field allows tasks to perform additional setup before evaluation, such as closing applications, navigating to specific pages, or triggering background processes to complete.

**Sources**: [desktop_env/desktop_env.py:430-443]()

## Getter Functions

Getter functions retrieve state from the VM environment to enable verification. The `desktop_env.evaluators.getters` module provides a comprehensive library of getters organized by category. Each getter is invoked with the `DesktopEnv` instance and a configuration dictionary.

### Getter Architecture

```mermaid
graph TB
    subgraph "Getter Invocation"
        EvaluateMethod["DesktopEnv.evaluate()"]
        GetterConfig["Getter Config<br/>type + parameters"]
    end
    
    subgraph "Getter Registry"
        GettersModule["desktop_env.evaluators.getters"]
        ChromeGetters["get_chrome_*<br/>Browser state"]
        FileGetters["get_vm_file<br/>get_cache_file<br/>get_cloud_file"]
        SystemGetters["get_screen_size<br/>get_terminal<br/>get_execute_command_result"]
        AppGetters["get_vlc_*<br/>get_vscode_*<br/>get_libreoffice_*<br/>get_gimp_*"]
    end
    
    subgraph "PythonController Interface"
        PythonController["PythonController<br/>VM command execution"]
        HTTPEndpoint["HTTP Server :5000<br/>File access, commands"]
        CDPEndpoint["Chrome DevTools Protocol :9222<br/>Browser automation"]
    end
    
    subgraph "VM State Sources"
        FileSystem["File System<br/>/home/user, /tmp, etc."]
        ChromeState["Chrome Local State<br/>~/.config/google-chrome/"]
        AppState["Application State<br/>Config files, databases"]
        SystemCommands["System Commands<br/>Execution results"]
    end
    
    EvaluateMethod --> GetterConfig
    GetterConfig --> GettersModule
    
    GettersModule --> ChromeGetters
    GettersModule --> FileGetters
    GettersModule --> SystemGetters
    GettersModule --> AppGetters
    
    ChromeGetters --> PythonController
    FileGetters --> PythonController
    SystemGetters --> PythonController
    AppGetters --> PythonController
    
    PythonController --> HTTPEndpoint
    PythonController --> CDPEndpoint
    
    HTTPEndpoint --> FileSystem
    HTTPEndpoint --> SystemCommands
    CDPEndpoint --> ChromeState
    ChromeGetters --> ChromeState
    FileGetters --> FileSystem
    SystemGetters --> SystemCommands
    AppGetters --> AppState
```

**Sources**: [desktop_env/evaluators/getters/__init__.py:1-6](), [desktop_env/desktop_env.py:349-357]()

### Getter Categories

The getter library is organized into four primary categories:

| Category | Prefix | Purpose | Example Getters |
|----------|--------|---------|-----------------|
| **Chrome** | `get_chrome_*` | Browser state: bookmarks, history, tabs, cookies | `get_chrome_bookmark_url`, `get_chrome_tabs` |
| **File** | `get_*_file` | File system access across VM, cache, and cloud | `get_vm_file`, `get_cache_file`, `get_cloud_file` |
| **System** | `get_*` | System state and command execution | `get_screen_size`, `get_execute_command_result` |
| **Application** | `get_app_*` | Application-specific state | `get_vlc_playlist`, `get_vscode_extensions` |

Each getter function follows the signature:
```python
def get_<getter_name>(env: gym.Env, config: Dict[str, Any]) -> Any
```

The `config` parameter contains getter-specific configuration, such as file paths, keywords for filtering, or application-specific parameters.

**Sources**: [desktop_env/evaluators/getters/__init__.py:1-6]()

### Common Getter Patterns

**File Getters**: Retrieve file contents from various locations:
- `get_vm_file`: Reads file from VM filesystem via HTTP server
- `get_cache_file`: Reads file from local cache directory
- `get_cloud_file`: Downloads file from cloud storage (e.g., Google Drive)

Configuration example:
```json
{
  "type": "vm_file",
  "path": "/home/user/document.txt",
  "encoding": "utf-8"
}
```

**Chrome Getters**: Access browser state through multiple methods:
- Chrome DevTools Protocol (CDP) for active session data
- Local Chrome configuration files for persistent state

Configuration example:
```json
{
  "type": "chrome_bookmark_url",
  "keyword": "github",
  "subfolder": "Bookmarks Bar"
}
```

**System Command Getters**: Execute commands and return results:

Configuration example:
```json
{
  "type": "execute_command_result",
  "command": "ls -la /home/user",
  "timeout": 10
}
```

**Sources**: [desktop_env/evaluators/README.md:82-167]()

## Metric Functions

Metric functions compare actual and expected states to determine task success. The `desktop_env.evaluators.metrics` module provides a library of comparison functions that return scores between 0.0 (failure) and 1.0 (success).

### Metric Function Interface

All metric functions follow one of two signatures:

```python
# Binary comparison with expected value
def metric_name(result: Any, expected: Any, **options) -> float:
    pass

# Unary verification without expected value
def metric_name(result: Any, **options) -> float:
    pass
```

The `result` parameter contains the actual state retrieved by getters, `expected` contains the expected state (if applicable), and `options` contains metric-specific configuration.

### Common Metric Functions

| Metric Function | Purpose | Returns | Typical Use Cases |
|-----------------|---------|---------|-------------------|
| `string_match` | Compare text strings with optional fuzzy matching | 1.0 if match, 0.0 otherwise | File contents, command outputs |
| `file_exists` | Check if file exists at path | 1.0 if exists, 0.0 otherwise | File creation tasks |
| `compare_table` | Compare spreadsheet/table data with flexible rules | 0.0-1.0 based on match percentage | LibreOffice Calc tasks |
| `url_match` | Compare URLs with protocol/domain flexibility | 1.0 if match, 0.0 otherwise | Browser navigation tasks |
| `list_contains` | Check if list contains expected items | 0.0-1.0 based on coverage | Bookmark lists, playlist contents |
| `exact_match` | Exact equality comparison | 1.0 if equal, 0.0 otherwise | Numeric values, precise strings |

**Sources**: [desktop_env/evaluators/README.md:56-80]()

### Metric Options

Most metrics accept options that customize comparison behavior:

**string_match options:**
- `ignore_case`: Case-insensitive comparison (default: False)
- `fuzzy`: Enable fuzzy string matching (default: False)
- `threshold`: Fuzzy match threshold 0.0-1.0 (default: 0.8)

**compare_table options:**
- `rules`: List of comparison rules for table verification
- `sheet_idx`: Which sheet to extract from workbook
- Rules can specify exact matches, pattern matches, or computed comparisons

**list_contains options:**
- `partial`: Allow partial list matching (default: False)
- `order_matters`: Require exact ordering (default: False)

**Sources**: [desktop_env/evaluators/README.md:56-80]()

### Complex Metric: compare_table

The `compare_table` metric enables sophisticated verification of spreadsheet data for LibreOffice Calc tasks. It accepts two file paths and a list of rules that define how to compare different aspects of the spreadsheet.

**Rule Types:**

| Rule Type | Purpose | Configuration |
|-----------|---------|---------------|
| `sheet_data` | Compare internal cell values via pandas | `sheet_idx`, `tolerance` for numeric comparison |
| `sheet_print` | Compare displayed cell values via CSV export | `sheet_idx`, requires CSV file download |
| `sheet_count` | Verify number of sheets | `expected_count` |
| `cell_value` | Check specific cell value | `cell_address`, `expected_value`, matching method |
| `formula` | Verify cell formula | `cell_address`, `expected_formula` |

Example rule configuration:
```json
{
  "type": "sheet_data",
  "sheet_idx": "RI0",
  "tolerance": 0.01
}
```

The `sheet_idx` notation supports:
- `RIx`: x-th sheet from result file (0-indexed)
- `RNname`: Sheet named "name" from result file
- `EIx`: x-th sheet from expected file
- `ENname`: Sheet named "name" from expected file

**Sources**: [desktop_env/evaluators/README.md:56-80]()

## Metrics and Experiment Tracking

The evaluation infrastructure integrates with Weights & Biases (wandb) for real-time metrics logging and experiment tracking. This enables monitoring of both in-training evaluation (during RL training) and final evaluation runs.

### Weights & Biases Integration

```mermaid
graph TB
    subgraph "Evaluation Sources"
        MATH_EVAL["Math/Science Evaluation<br/>avg@32, pass@32, maj@32"]
        CODE_EVAL["Code Evaluation<br/>LiveCodeBench metrics"]
        TRAINING_EVAL["In-Training Evaluation<br/>Every 10 RL steps"]
    end
    
    subgraph "Metrics Aggregation"
        PER_PROBLEM["Per-Problem Metrics<br/>Individual correctness"]
        PER_BENCHMARK["Per-Benchmark Metrics<br/>AIME2024, AIME2025, GPQA"]
        AGGREGATE["Aggregate Metrics<br/>Cross-benchmark averages"]
    end
    
    subgraph "Weights & Biases"
        WANDB_PROJECT["W&B Project<br/>Experiment organization"]
        DASHBOARDS["Real-Time Dashboards<br/>Metrics visualization"]
        COMPARISON["Cross-Run Comparison<br/>Model performance"]
    end
    
    MATH_EVAL --> PER_PROBLEM
    CODE_EVAL --> PER_PROBLEM
    TRAINING_EVAL --> PER_PROBLEM
    
    PER_PROBLEM --> PER_BENCHMARK
    PER_BENCHMARK --> AGGREGATE
    
    PER_PROBLEM --> WANDB_PROJECT
    PER_BENCHMARK --> WANDB_PROJECT
    AGGREGATE --> WANDB_PROJECT
    
    WANDB_PROJECT --> DASHBOARDS
    WANDB_PROJECT --> COMPARISON
```

**Sources**: [README.md:122](), [README.md:138]()

### Metrics Dashboard

The Weights & Biases dashboard displays hierarchical metrics:

**Per-Problem Metrics:**
- Individual problem correctness (binary)
- Problem-specific sampling statistics
- Tool usage patterns (for agentic problems)

**Per-Benchmark Metrics:**
- Benchmark-level aggregate scores
- Distribution of correctness across problems
- Sampling metric comparisons (avg@32 vs pass@32 vs maj@32)

**Cross-Benchmark Metrics:**
- Overall performance trends
- Domain-specific performance (math vs science vs code)
- Training progression (in-training evaluation)

### In-Training Evaluation

During RL training with [recipe/demystify/grpo_tcr_qwen3_4b.sh]() or [recipe/demystify/grpo_tcr_qwen2_7b.sh](), benchmarks are evaluated every 10 training steps. This enables:

- Real-time monitoring of model improvements
- Early detection of performance degradation
- Checkpoint selection based on benchmark performance
- Correlation analysis between training metrics and evaluation performance

**Sources**: [README.md:111](), [README.md:122]()

### Results Interpretation

The evaluation system produces multiple complementary metrics that should be interpreted together:

| Metric Type | Key Indicators | Interpretation |
|-------------|----------------|----------------|
| **Sampling Metrics** | avg@32, pass@32, maj@32 | Consistency (avg), capability (pass), reliability (maj) |
| **Code Execution** | Test pass rates | Functional correctness of generated code |
| **Training Curves** | Per-step evaluation | Learning dynamics and optimal checkpoint selection |

High `pass@32` with low `maj@32` indicates the model can solve problems but lacks consistency. High `avg@32` indicates reliable performance across attempts. Code execution metrics directly measure functional correctness against test cases.

**Sources**: [README.md:138]()

### Published Results

The evaluation infrastructure was used to generate results reported in the research paper. Key findings for DemyAgent-4B:

| Benchmark | Score | Metric |
|-----------|-------|--------|
| AIME2024 | 72.6 | pass@32 |
| AIME2025 | 70.0 | pass@32 |
| GPQA-Diamond | 58.5 | pass@32 |
| LiveCodeBench-v6 | 26.8 | Official evaluation |

These results demonstrate that the evaluation infrastructure successfully measures agentic reasoning capabilities across diverse domains. Despite having only 4B parameters, DemyAgent-4B achieves competitive or superior performance compared to larger models (14B-32B parameters).

**Sources**: [README.md:150-174]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/desktop_env/desktop_env.py](OSWorld-main/desktop_env/desktop_env.py)
- [OSWorld-main/desktop_env/evaluators/__init__.py](OSWorld-main/desktop_env/evaluators/__init__.py)

</details>



## Purpose and Scope

The Evaluation Framework is the core system responsible for assessing whether an agent successfully completes a task in OSWorld. It provides a flexible, composable architecture for defining task success criteria using **metric functions** and **getter functions**. After an agent finishes executing actions, the framework retrieves the actual state of the VM using getters, compares it against expected outcomes using metrics, and produces a normalized score between 0.0 (failure) and 1.0 (success).

This page covers the evaluation framework's architecture, configuration, and execution flow. For details on specific metric and getter implementations, see [Metrics and Getters](#5.2). For application-specific evaluators, see [Application-Specific Evaluators](#5.3). For information on running tasks and collecting evaluation results, see [Task Execution](#4).

## Evaluation Lifecycle

The evaluation process occurs at the end of a task execution sequence, after the agent signals completion or reaches the maximum step limit:

```mermaid
sequenceDiagram
    participant Agent
    participant DesktopEnv
    participant SetupController
    participant Getters
    participant Metrics
    participant VM
    
    Agent->>DesktopEnv: reset(task_config)
    DesktopEnv-->>Agent: observation
    
    loop Task Execution
        Agent->>DesktopEnv: step(action)
        DesktopEnv-->>Agent: observation, reward, done, info
    end
    
    Agent->>DesktopEnv: evaluate()
    
    opt Postconfig Setup
        DesktopEnv->>SetupController: setup(postconfig)
        SetupController->>VM: Configure for evaluation
    end
    
    DesktopEnv->>Getters: get_result_state(env, config)
    Getters->>VM: Query state
    VM-->>Getters: actual_state
    Getters-->>DesktopEnv: result_state
    
    opt Expected State Required
        DesktopEnv->>Getters: get_expected_state(env, config)
        Getters-->>DesktopEnv: expected_state
    end
    
    DesktopEnv->>Metrics: metric(result, expected, options)
    Metrics-->>DesktopEnv: score (0.0-1.0)
    
    DesktopEnv-->>Agent: final_score
```

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:425-488]()

## Core Components

The evaluation framework consists of three primary components that work together to assess task completion:

### Component Architecture

```mermaid
graph TB
    subgraph "Evaluation Configuration (JSON)"
        TaskConfig["Task Config<br/>{evaluator: {...}}"]
    end
    
    subgraph "Component Definitions"
        MetricType["Metric Type<br/>Callable[[Any, Any], float]"]
        GetterType["Getter Type<br/>Callable[[Env, Dict], Any]"]
    end
    
    subgraph "Metric Functions (metrics module)"
        StringMatch["string_match(result, expected, options)"]
        CompareTable["compare_table(result, expected, options)"]
        IsURL["is_url(result, options)"]
        CustomMetrics["Custom Metrics..."]
    end
    
    subgraph "Getter Functions (getters module)"
        ChromeGetters["Chrome Getters<br/>get_chromium_bookmarks<br/>get_chromium_history<br/>get_chromium_tabs"]
        FileGetters["File Getters<br/>get_vm_file<br/>get_cloud_file<br/>get_cache_file"]
        SystemGetters["System Getters<br/>get_vm_command_line<br/>get_vm_terminal_output"]
        AppGetters["Application Getters<br/>get_vlc_state<br/>get_gimp_state"]
    end
    
    TaskConfig-->|"func field"| MetricType
    TaskConfig-->|"result/expected fields"| GetterType
    
    MetricType-->StringMatch
    MetricType-->CompareTable
    MetricType-->IsURL
    MetricType-->CustomMetrics
    
    GetterType-->ChromeGetters
    GetterType-->FileGetters
    GetterType-->SystemGetters
    GetterType-->AppGetters
    
    StringMatch-->|produces| Score["Score: 0.0-1.0"]
    CompareTable-->|produces| Score
    IsURL-->|produces| Score
    CustomMetrics-->|produces| Score
```

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:19-20](), [OSWorld-main/desktop_env/desktop_env.py:334-379]()

### Metric Functions

Metric functions compare actual results against expected outcomes or validate results against criteria. They are defined as callables with the signature:

```python
Metric = Callable[[Any, Any], float]
```

Metrics receive:
- **result_state**: The actual state retrieved from the VM
- **expected_state** (optional): The expected state for comparison
- **options**: Additional parameters for the metric

Metrics return a float score between 0.0 (complete failure) and 1.0 (complete success), with partial credit possible for some metrics.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:19]()

### Getter Functions

Getter functions retrieve specific state information from the VM environment. They are defined as callables with the signature:

```python
Getter = Callable[[gym.Env, Dict[str, Any]], Any]
```

Getters receive:
- **env**: The `DesktopEnv` instance providing access to VM state
- **config**: Configuration dictionary specifying what to retrieve

Getters return the requested state data in a format appropriate for the metric function that will consume it.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:20]()

## Evaluation Configuration

Tasks define their evaluation criteria in the `evaluator` field of their configuration JSON. The evaluator specification supports both simple single-metric evaluations and complex multi-metric compositions.

### Configuration Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `func` | `str` or `List[str]` | Yes | Metric function name(s) from the `metrics` module |
| `result` | `Dict` or `List[Dict]` | Yes* | Configuration for result getter(s) |
| `expected` | `Dict` or `List[Dict]` | No | Configuration for expected state getter(s) |
| `options` | `Dict` or `List[Dict]` | No | Additional options passed to metric(s) |
| `conj` | `str` ("and"/"or") | No | Conjunction for combining multiple metrics (default: "and") |
| `postconfig` | `List[Dict]` | No | Setup operations to execute before evaluation |

*Empty list allowed for metrics that don't require getters (e.g., `infeasible` tasks)

### Single Metric Example

```json
{
  "evaluator": {
    "func": "string_match",
    "result": {
      "type": "vm_file",
      "path": "~/Documents/output.txt"
    },
    "expected": {
      "type": "cache_file", 
      "path": "expected_output.txt"
    },
    "options": {
      "ignore_case": true
    }
  }
}
```

### Multiple Metrics Example

```json
{
  "evaluator": {
    "func": ["string_match", "is_url"],
    "conj": "and",
    "result": [
      {"type": "chromium_history"},
      {"type": "chromium_tabs"}
    ],
    "expected": [
      {"type": "cache_file", "path": "expected_history.json"},
      null
    ],
    "options": [
      {"ignore_case": false},
      {"protocol": "https"}
    ]
  }
}
```

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:334-379]()

## Evaluator Initialization

The `DesktopEnv` class parses the evaluator configuration during task setup and resolves string references to actual function objects:

```mermaid
graph TB
    TaskConfig["Task Config JSON"]-->SetEvaluatorInfo["_set_evaluator_info()"]
    
    SetEvaluatorInfo-->ParseFunc["Parse 'func' field"]
    SetEvaluatorInfo-->ParseResult["Parse 'result' field"]
    SetEvaluatorInfo-->ParseExpected["Parse 'expected' field"]
    SetEvaluatorInfo-->ParseOptions["Parse 'options' field"]
    
    ParseFunc-->|"getattr(metrics, func)"| MetricObj["self.metric<br/>(Metric or List[Metric])"]
    ParseResult-->|"getattr(getters, 'get_' + type)"| ResultGetterObj["self.result_getter<br/>(Getter or List[Getter])"]
    ParseExpected-->|"getattr(getters, 'get_' + type)"| ExpectedGetterObj["self.expected_getter<br/>(Getter or List[Getter])"]
    ParseOptions-->OptionsObj["self.metric_options<br/>(Dict or List[Dict])"]
    
    MetricObj-->Validation["Validate lengths match<br/>for list configurations"]
    ResultGetterObj-->Validation
    ExpectedGetterObj-->Validation
    OptionsObj-->Validation
```

The initialization process:

1. **Resolves function names to callables**: Uses `getattr()` on the `metrics` and `getters` modules
2. **Handles single vs. list configurations**: Normalizes to consistent list format internally
3. **Creates None placeholders**: For optional fields (expected, options) when not provided
4. **Validates consistency**: Ensures all lists have the same length for multi-metric evaluations

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:334-379]()

### Function Resolution

The framework dynamically resolves function names to actual callable objects:

- **Metric functions**: `getattr(metrics, evaluator["func"])`
- **Result getters**: `getattr(getters, f"get_{result['type']}")`
- **Expected getters**: `getattr(getters, f"get_{expected['type']}")`

This convention requires that:
- All metric functions are defined in `desktop_env.evaluators.metrics`
- All getter functions follow the naming pattern `get_<type>` in `desktop_env.evaluators.getters`

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:345-366]()

## Evaluation Execution

The evaluation process is triggered by calling the `evaluate()` method on the `DesktopEnv` instance:

```mermaid
graph TB
    Start["evaluate() called"]-->Postconfig{"postconfig<br/>exists?"}
    
    Postconfig-->|Yes| RunPostconfig["setup_controller.setup(postconfig)"]
    Postconfig-->|No| CheckInfeasible
    RunPostconfig-->MarkUsed["Mark environment as used"]
    MarkUsed-->CheckInfeasible
    
    CheckInfeasible{"evaluator['func']<br/>== 'infeasible'?"}
    CheckInfeasible-->|Yes| CheckFail{"Last action<br/>== 'FAIL'?"}
    CheckFail-->|Yes| Return1["return 1.0"]
    CheckFail-->|No| Return0A["return 0.0"]
    
    CheckInfeasible-->|No| CheckFailNormal{"Last action<br/>== 'FAIL'?"}
    CheckFailNormal-->|Yes| Return0B["return 0.0"]
    CheckFailNormal-->|No| CheckMultiple{"Multiple<br/>metrics?"}
    
    CheckMultiple-->|Yes| LoopMetrics["Loop through metrics"]
    CheckMultiple-->|No| SingleEval["Execute single metric evaluation"]
    
    LoopMetrics-->GetResult["result_getter[i](env, config)"]
    GetResult-->NeedExpected{"expected<br/>defined?"}
    NeedExpected-->|Yes| GetExpected["expected_getter[i](env, config)"]
    NeedExpected-->|No| CallMetricNoExp["metric[i](result, **options)"]
    GetExpected-->CallMetric["metric[i](result, expected, **options)"]
    
    CallMetric-->CheckConj{"conjunction"}
    CallMetricNoExp-->CheckConj
    CheckConj-->|"and" & score==0| ReturnEarly0["return 0.0"]
    CheckConj-->|"or" & score==1| ReturnEarly1["return 1.0"]
    CheckConj-->|otherwise| AppendResult["Append score to results"]
    AppendResult-->MoreMetrics{"More metrics?"}
    MoreMetrics-->|Yes| LoopMetrics
    MoreMetrics-->|No| Aggregate{"Aggregate results"}
    
    Aggregate-->|"and"| ReturnAvg["return average(results)"]
    Aggregate-->|"or"| ReturnMax["return max(results)"]
    
    SingleEval-->GetResultSingle["result_getter(env, config)"]
    GetResultSingle-->NeedExpectedSingle{"expected<br/>defined?"}
    NeedExpectedSingle-->|Yes| GetExpectedSingle["expected_getter(env, config)"]
    NeedExpectedSingle-->|No| CallMetricSingle["metric(result, **options)"]
    GetExpectedSingle-->CallMetricSingleExp["metric(result, expected, **options)"]
    CallMetricSingle-->ReturnScore["return score"]
    CallMetricSingleExp-->ReturnScore
```

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:425-488]()

### Execution Steps

1. **Postconfig Setup** [430-434](): If defined, executes setup operations before evaluation (e.g., closing windows, saving files)

2. **Infeasible Task Check** [436-443](): Special handling for tasks marked as "infeasible" - returns 1.0 if agent signaled FAIL, else 0.0

3. **Early Failure Check** [442-443](): For normal tasks, returns 0.0 immediately if agent signaled FAIL

4. **State Retrieval** [452-461](): 
   - Calls result getter to retrieve actual VM state
   - Calls expected getter (if defined) to retrieve expected state
   - Handles `FileNotFoundError` exceptions

5. **Metric Evaluation** [462-471]():
   - Calls metric function with result, expected (if provided), and options
   - For multi-metric evaluations, may short-circuit based on conjunction

6. **Score Aggregation** [473]():
   - **AND conjunction**: Returns average of all metric scores
   - **OR conjunction**: Returns maximum of all metric scores

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:425-488]()

### Error Handling

The evaluation framework includes robust error handling:

| Error Condition | Behavior | Score Returned |
|----------------|----------|----------------|
| File not found during getter execution | Log error, continue or short-circuit | 0.0 (if AND conjunction) or continue (if OR conjunction) |
| Getter exception | Exception propagates | N/A (execution halted) |
| Metric returns invalid score | No validation (trust metric implementation) | As returned |

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:455-458](), [OSWorld-main/desktop_env/desktop_env.py:478-480]()

## Multi-Metric Evaluation

The framework supports evaluating multiple success criteria simultaneously with configurable logic for combining results:

### Conjunction Logic

```mermaid
graph TB
    subgraph "AND Conjunction (all must succeed)"
        ANDStart["Start evaluation"]-->ANDLoop["Evaluate each metric"]
        ANDLoop-->ANDCheck{"Score == 0.0?"}
        ANDCheck-->|Yes| ANDEarly["Return 0.0 immediately"]
        ANDCheck-->|No| ANDNext{"More metrics?"}
        ANDNext-->|Yes| ANDLoop
        ANDNext-->|No| ANDAverage["Return average(scores)"]
    end
    
    subgraph "OR Conjunction (any can succeed)"
        ORStart["Start evaluation"]-->ORLoop["Evaluate each metric"]
        ORLoop-->ORCheck{"Score == 1.0?"}
        ORCheck-->|Yes| OREarly["Return 1.0 immediately"]
        ORCheck-->|No| ORNext{"More metrics?"}
        ORNext-->|Yes| ORLoop
        ORNext-->|No| ORMax["Return max(scores)"]
    end
```

### AND Conjunction

Used when **all criteria must be satisfied**. Examples:
- File must exist AND contain correct content
- Bookmark must be added AND in correct folder
- Browser must be open AND on correct page

Scoring: Returns the **average** of all metric scores. Short-circuits to 0.0 if any metric returns 0.0.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:466-471](), [OSWorld-main/desktop_env/desktop_env.py:473]()

### OR Conjunction  

Used when **any criterion can satisfy** the task. Examples:
- File exists in location A OR location B
- Browser shows page URL OR page title matches
- Output matches format A OR format B

Scoring: Returns the **maximum** of all metric scores. Short-circuits to 1.0 if any metric returns 1.0.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:468-471](), [OSWorld-main/desktop_env/desktop_env.py:473]()

### List Alignment

When using multiple metrics, all configuration lists must align:

```python
# All lists must have the same length
assert (not isinstance(self.evaluator["func"], list)
        or (len(self.metric) == len(self.result_getter) == 
            len(self.expected_getter) == len(self.metric_options)))
```

If a metric doesn't need an expected state or options, include `null` or `{}` as a placeholder in the list.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:377-379]()

## Special Cases

### Infeasible Tasks

Tasks marked with `"func": "infeasible"` represent scenarios where the correct action is to recognize the task cannot be completed:

- **Success (score 1.0)**: Agent signals `FAIL` action
- **Failure (score 0.0)**: Agent attempts the task or signals any other completion

```python
if self.evaluator['func'] == "infeasible":
    if len(self.action_history) > 0 and self.action_history[-1] == "FAIL":
        return 1
    else:
        return 0
```

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:436-440]()

### No Result Getter

Some metrics don't require state retrieval and can evaluate based solely on agent behavior:

```json
{
  "evaluator": {
    "func": "infeasible",
    "result": [],
    "expected": []
  }
}
```

In this case, `result_getter` is set to a list of `None` values or a single `None`.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:349-357]()

### Postconfig Operations

Some evaluations require preparation before state retrieval:

```json
{
  "evaluator": {
    "postconfig": [
      {"type": "close_all_windows"},
      {"type": "save_document", "app": "libreoffice"}
    ],
    "func": "compare_table",
    "result": {"type": "vm_file", "path": "~/output.ods"}
  }
}
```

Postconfig operations are executed via `SetupController.setup()` before any getters are invoked.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:430-434]()

## Integration with DesktopEnv

The evaluation framework integrates tightly with the `DesktopEnv` class lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Initialized: __init__()
    Initialized --> TaskConfigured: reset(task_config)
    
    TaskConfigured --> TaskConfigured: step(action)
    
    TaskConfigured --> Evaluated: evaluate()
    
    state TaskConfigured {
        [*] --> ParseConfig: _set_task_info()
        ParseConfig --> SetEvaluator: _set_evaluator_info()
        SetEvaluator --> Ready
    }
    
    state Evaluated {
        [*] --> Postconfig: Run postconfig
        Postconfig --> GetState: Execute getters
        GetState --> Compare: Execute metrics
        Compare --> Score: Calculate score
        Score --> [*]
    }
    
    Evaluated --> TaskConfigured: reset(new_task)
    Evaluated --> [*]: close()
```

Key integration points:

1. **Initialization**: Evaluator info is parsed and validated during `reset()` call
2. **State Access**: Getters receive the `DesktopEnv` instance to access `controller` and VM state
3. **Action History**: The `action_history` list tracks all actions for special case evaluation
4. **Environment Usage**: Postconfig execution marks the environment as "used" for snapshot optimization

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:242-304](), [OSWorld-main/desktop_env/desktop_env.py:324-332](), [OSWorld-main/desktop_env/desktop_env.py:425-488]()

## Type System

The evaluation framework uses Python type hints for clarity and type safety:

```python
from typing import Callable, Any, Dict

Metric = Callable[[Any, Any], float]
Getter = Callable[[gym.Env, Dict[str, Any]], Any]
```

**Metric Type**:
- Input: Two `Any` parameters (result and expected)
- Output: `float` score (conventionally 0.0 to 1.0)

**Getter Type**:
- Input: `gym.Env` instance and configuration `Dict`
- Output: `Any` (depends on specific getter implementation)

These type aliases appear throughout the codebase to ensure consistent interfaces.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:19-20]()

## Summary

The Evaluation Framework provides a flexible, composable system for assessing task completion in OSWorld:

| Component | Purpose | Key Classes/Functions |
|-----------|---------|----------------------|
| Metrics | Define success criteria and scoring logic | `metrics.*` functions |
| Getters | Retrieve VM state for comparison | `getters.get_*` functions |
| Configuration | Specify evaluation requirements per task | Task JSON `evaluator` field |
| Execution | Orchestrate evaluation process | `DesktopEnv.evaluate()` |

The framework's modularity enables:
- **Reusable components**: Getters and metrics can be combined for different tasks
- **Complex criteria**: Multi-metric evaluations with AND/OR logic
- **Extensibility**: New metrics and getters can be added without modifying core code
- **Precise scoring**: Partial credit through normalized 0.0-1.0 scores

For implementation details of specific metrics and getters, see [Metrics and Getters](#5.2) and [Application-Specific Evaluators](#5.3).

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:14](), [OSWorld-main/desktop_env/desktop_env.py:19-20](), [OSWorld-main/desktop_env/desktop_env.py:334-379](), [OSWorld-main/desktop_env/desktop_env.py:425-488]()

---

# Page: Metrics and Getters

# Metrics and Getters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/desktop_env/evaluators/__init__.py](OSWorld-main/desktop_env/evaluators/__init__.py)
- [OSWorld-main/desktop_env/evaluators/getters/__init__.py](OSWorld-main/desktop_env/evaluators/getters/__init__.py)

</details>



This page documents the metric functions and getter functions that form the core of OSWorld's evaluation system. Metrics define how to compare expected outcomes against actual results, while getters retrieve the actual state from the VM after task execution. Together, these components enable flexible, modular evaluation of agent performance.

For information about the overall evaluation framework and how metrics/getters fit into the task execution pipeline, see [Evaluation Framework](#5.1). For application-specific getter implementations and their usage, see [Application-Specific Evaluators](#5.3).

## Overview

The evaluation system in OSWorld operates through a two-stage process:

1. **Getters** retrieve the actual state from the VM (e.g., browser bookmarks, file contents, system configurations)
2. **Metrics** compare the retrieved actual state against the expected state defined in task configuration

This separation allows task authors to compose complex evaluation logic by combining reusable getter functions with appropriate metric comparison functions.

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:1-43]()

## Metrics

Metrics are comparison functions that take an expected value and an actual value, then return a normalized score between 0.0 (complete failure) and 1.0 (perfect success). Metric functions implement the logic for determining whether an agent successfully completed a task.

### Metric Function Interface

While the specific metric implementations vary, all metrics follow a common pattern:

```python
def metric_function(expected: Any, actual: Any) -> float:
    """
    Compare expected and actual values.
    
    Args:
        expected: The expected state from task configuration
        actual: The actual state retrieved by getter functions
        
    Returns:
        Score between 0.0 and 1.0
    """
```

### Common Metric Types

| Metric Type | Purpose | Example Use Case |
|------------|---------|------------------|
| String Match | Exact or fuzzy string comparison | Verify file names, terminal output |
| Table Comparison | Compare tabular data structures | Validate spreadsheet contents |
| Set Comparison | Compare collections ignoring order | Check browser bookmarks, tabs |
| Numeric Range | Verify values within acceptable bounds | Screen resolution, file sizes |
| Boolean Check | Binary success/failure conditions | Feature enabled/disabled states |
| Regular Expression | Pattern matching in text | URL patterns, formatted strings |

**Sources:** [OSWorld-main/desktop_env/evaluators/__init__.py:1-6]()

## Getters

Getters are functions that retrieve specific state information from the VM. Each getter knows how to access a particular data source (browser state, file system, application configuration) and returns the data in a structured format suitable for metric comparison.

### Getter Organization

```mermaid
graph TB
    GetterRegistry["Getter Registry<br/>(evaluators/getters/__init__.py)"]
    
    GetterRegistry --> ChromeGetters["Chrome Getters<br/>(chrome.py)"]
    GetterRegistry --> FileGetters["File Getters<br/>(file.py)"]
    GetterRegistry --> GeneralGetters["General Getters<br/>(general.py)"]
    GetterRegistry --> AppGetters["Application Getters"]
    GetterRegistry --> InfoGetters["System Info Getters<br/>(info.py)"]
    GetterRegistry --> MiscGetters["Miscellaneous Getters<br/>(misc.py)"]
    
    AppGetters --> GimpGetters["GIMP<br/>(gimp.py)"]
    AppGetters --> ImpressGetters["LibreOffice Impress<br/>(impress.py)"]
    AppGetters --> VLCGetters["VLC<br/>(vlc.py)"]
    AppGetters --> VSCodeGetters["VSCode<br/>(vscode.py)"]
    AppGetters --> CalcGetters["Calc<br/>(calc.py)"]
    
    ChromeGetters -.->|"get_bookmarks()"| BookmarksData["Browser Bookmarks"]
    ChromeGetters -.->|"get_history()"| HistoryData["Browser History"]
    ChromeGetters -.->|"get_open_tabs_info()"| TabsData["Open Tabs"]
    
    FileGetters -.->|"get_vm_file()"| VMFiles["VM File System"]
    FileGetters -.->|"get_cloud_file()"| CloudFiles["Cloud Storage"]
    
    GeneralGetters -.->|"get_vm_command_line()"| CommandOutput["Command Results"]
    GeneralGetters -.->|"get_vm_terminal_output()"| TerminalOutput["Terminal Buffer"]
```

**Getter Organization by Category**

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:1-43]()

### Getter Function Interface

All getter functions receive access to the VM controller and task configuration, allowing them to execute commands, access files, and retrieve state:

```python
def getter_function(
    controller: PythonController,
    config: Dict[str, Any]
) -> Any:
    """
    Retrieve specific state from the VM.
    
    Args:
        controller: PythonController instance for VM interaction
        config: Task-specific configuration parameters
        
    Returns:
        Retrieved state in appropriate format
    """
```

## Chrome Getters

Chrome getters retrieve browser state through a combination of Chrome DevTools Protocol (CDP) access and direct file system queries of Chrome's configuration files.

### Browser State Getters

```mermaid
graph LR
    subgraph "Chrome Getter Functions"
        GetBookmarks["get_bookmarks()"]
        GetHistory["get_history()"]
        GetTabs["get_open_tabs_info()"]
        GetActiveTab["get_active_tab_info()"]
        GetCookies["get_cookie_data()"]
        GetSearchEngine["get_default_search_engine()"]
        GetExtensions["get_find_installed_extension_name()"]
        GetExperiments["get_enabled_experiments()"]
    end
    
    subgraph "Data Sources"
        CDP["Chrome DevTools Protocol<br/>:9222"]
        BookmarksFile["Bookmarks JSON<br/>~/.config/google-chrome"]
        PrefsFile["Preferences JSON<br/>~/.config/google-chrome"]
        HistoryDB["History SQLite<br/>~/.config/google-chrome"]
    end
    
    GetBookmarks -->|"Reads"| BookmarksFile
    GetHistory -->|"Queries"| HistoryDB
    GetTabs -->|"CDP"| CDP
    GetActiveTab -->|"CDP"| CDP
    GetCookies -->|"Reads"| PrefsFile
    GetSearchEngine -->|"Reads"| PrefsFile
    GetExtensions -->|"Filesystem scan"| PrefsFile
    GetExperiments -->|"Reads"| PrefsFile
```

**Chrome Getter Data Sources**

### Available Chrome Getters

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_bookmarks()` | Retrieve all browser bookmarks | List of bookmark URLs/titles |
| `get_history()` | Get browsing history entries | List of visited URLs with timestamps |
| `get_open_tabs_info()` | List all open tabs across windows | List of tab URLs/titles |
| `get_active_tab_info()` | Get currently active tab details | Dict with URL, title, content |
| `get_active_tab_html_parse()` | Parse HTML of active tab | Parsed HTML structure |
| `get_active_tab_url_parse()` | Extract components from active URL | Dict with URL parts |
| `get_cookie_data()` | Retrieve browser cookies | List of cookie objects |
| `get_default_search_engine()` | Get configured search engine | String (e.g., "Google", "DuckDuckGo") |
| `get_chrome_language()` | Get browser language setting | String (e.g., "en-US") |
| `get_chrome_font_size()` | Get default font size | Integer |
| `get_profile_name()` | Get Chrome profile name | String |
| `get_enabled_experiments()` | List enabled experimental flags | List of flag names |
| `get_find_installed_extension_name()` | Find installed extensions | List of extension names |
| `get_enable_do_not_track()` | Check Do Not Track setting | Boolean |
| `get_enable_enhanced_safety_browsing()` | Check enhanced safe browsing | Boolean |
| `get_enable_safe_browsing()` | Check safe browsing setting | Boolean |
| `get_new_startup_page()` | Get startup page configuration | String or List |
| `get_page_info()` | Get information from specific webpage | Dict with page data |
| `get_number_of_search_results()` | Count search results on page | Integer |

### Page Content Analysis Getters

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_info_from_website()` | Extract structured data from website | Dict with extracted fields |
| `get_url_dashPart()` | Extract URL path segments | List of path components |
| `get_url_path_parse()` | Parse URL components | Dict with scheme, host, path, etc. |
| `get_macys_product_url_parse()` | Parse Macy's product URLs | Dict with product details |
| `get_gotoRecreationPage_and_get_html_content()` | Navigate and extract HTML | String (HTML content) |
| `get_active_url_from_accessTree()` | Get URL from accessibility tree | String (URL) |

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:1-32]()

## File Getters

File getters retrieve file contents and metadata from various storage locations.

### File Getter Functions

```mermaid
graph TB
    subgraph "File Getter Functions"
        GetVMFile["get_vm_file(path)"]
        GetCloudFile["get_cloud_file(service, path)"]
        GetCacheFile["get_cache_file(path)"]
        GetContent["get_content_from_vm_file(path)"]
    end
    
    subgraph "Storage Locations"
        VMFileSystem["VM File System<br/>Accessed via HTTP :5000"]
        GoogleDrive["Google Drive<br/>OAuth2 API Access"]
        LocalCache["Local Cache Directory<br/>Temporary Downloads"]
    end
    
    subgraph "Access Methods"
        HTTPServer["HTTP Server<br/>PythonController"]
        DriveAPI["Google Drive API<br/>Authenticated Requests"]
        DirectRead["Direct File Read<br/>Local Filesystem"]
    end
    
    GetVMFile --> HTTPServer
    GetCloudFile --> DriveAPI
    GetCacheFile --> DirectRead
    GetContent --> HTTPServer
    
    HTTPServer --> VMFileSystem
    DriveAPI --> GoogleDrive
    DirectRead --> LocalCache
```

**File Getter Access Patterns**

| Function | Purpose | Parameters |
|----------|---------|------------|
| `get_vm_file(path)` | Retrieve file from VM filesystem | `path`: Absolute or relative file path |
| `get_cloud_file(service, path)` | Download file from cloud storage | `service`: "gdrive", `path`: Cloud file path |
| `get_cache_file(path)` | Read file from local cache | `path`: Cache file path |
| `get_content_from_vm_file(path)` | Read text content from VM file | `path`: File path in VM |

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:33]()

## General System Getters

General getters retrieve command-line output, terminal state, and system command results.

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_vm_command_line(command)` | Execute command and return stdout | String (command output) |
| `get_vm_terminal_output()` | Get current terminal buffer contents | String (terminal text) |
| `get_vm_command_error(command)` | Execute command and return stderr | String (error output) |

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:34]()

## System Information Getters

Info getters retrieve system configuration and display properties.

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_vm_screen_size()` | Get current screen resolution | Tuple (width, height) |
| `get_vm_window_size(window_name)` | Get specific window dimensions | Tuple (width, height) |
| `get_vm_wallpaper()` | Get current desktop wallpaper path | String (file path) |
| `get_list_directory(path)` | List files in directory | List of file names |

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:37]()

## Application-Specific Getters

Application-specific getters retrieve configuration and state from desktop applications.

### GIMP Getters

| Function | Purpose |
|----------|---------|
| `get_gimp_config_file()` | Retrieve GIMP configuration settings |

### LibreOffice Impress Getters

| Function | Purpose |
|----------|---------|
| `get_audio_in_slide(slide_num)` | Check for audio files in presentation slide |
| `get_background_image_in_slide(slide_num)` | Get background image of specific slide |

### VLC Getters

| Function | Purpose |
|----------|---------|
| `get_vlc_playing_info()` | Get currently playing media information |
| `get_vlc_config()` | Retrieve VLC player configuration |
| `get_default_video_player()` | Get system default video player application |

### VSCode Getters

| Function | Purpose |
|----------|---------|
| `get_vscode_config()` | Retrieve VSCode editor settings and configuration |

### Calc/Spreadsheet Getters

| Function | Purpose |
|----------|---------|
| `get_conference_city_in_order()` | Extract ordered city list from conference spreadsheet |

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:35-42]()

## Miscellaneous Getters

Miscellaneous getters provide utility functions for complex evaluation scenarios.

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_rule(rule_config)` | Apply custom evaluation rule logic | Varies by rule |
| `get_accessibility_tree()` | Get UI accessibility tree structure | Dict (tree structure) |
| `get_rule_relativeTime(config)` | Evaluate time-based rules | Boolean or numeric |
| `get_time_diff_range(start, end)` | Calculate time difference with tolerance | Boolean (within range) |
| `get_replay()` | Retrieve action replay information | List of actions |

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:38-39]()

## Getter Usage in Task Configuration

Getters are specified in task configuration files to define what state should be retrieved for evaluation. The evaluation system automatically invokes the specified getters and passes their results to the corresponding metric functions.

### Task Configuration Example

```yaml
evaluator:
  func: string_match
  result:
    type: getter_function
    name: get_vm_file
    args:
      path: "/home/user/documents/report.txt"
  expected:
    type: static
    value: "Expected file contents"
```

In this example:
1. The task specifies the `get_vm_file` getter to retrieve file contents
2. The `string_match` metric compares the retrieved content against expected value
3. The metric returns a score (0.0-1.0) based on similarity

### Multi-Getter Evaluation

Complex tasks may use multiple getters to validate different aspects:

```yaml
evaluator:
  func: combined_evaluation
  checks:
    - name: bookmark_check
      getter: get_bookmarks
      metric: set_contains
      expected: ["https://example.com"]
    - name: file_check
      getter: get_vm_file
      metric: file_exists
      expected: "/home/user/output.csv"
    - name: config_check
      getter: get_chrome_language
      metric: exact_match
      expected: "en-US"
```

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:1-43]()

## Getter and Metric Data Flow

```mermaid
sequenceDiagram
    participant TaskConfig as "Task Config"
    participant Evaluator as "Evaluator"
    participant Getter as "Getter Function"
    participant Controller as "PythonController"
    participant VM as "Virtual Machine"
    participant Metric as "Metric Function"
    
    TaskConfig->>Evaluator: "Evaluation specification"
    Evaluator->>Getter: "invoke(controller, config)"
    Getter->>Controller: "execute_command()"
    Controller->>VM: "HTTP request :5000"
    VM-->>Controller: "Command output/file data"
    Controller-->>Getter: "Raw data"
    Getter->>Getter: "Parse and structure data"
    Getter-->>Evaluator: "Actual state"
    
    TaskConfig->>Evaluator: "Expected state"
    Evaluator->>Metric: "compare(expected, actual)"
    Metric->>Metric: "Apply comparison logic"
    Metric-->>Evaluator: "Score (0.0 - 1.0)"
    Evaluator-->>TaskConfig: "Evaluation result"
```

**Complete Evaluation Data Flow**

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:1-43]()

## Google Drive Integration

Several getters support Google Drive file access for tasks involving cloud storage:

| Function | Purpose |
|----------|---------|
| `get_googledrive_file(file_id)` | Download file from Google Drive using OAuth2 credentials |
| `get_cloud_file("gdrive", path)` | Generic cloud file getter with Google Drive support |

These getters require proper OAuth2.0 configuration as described in [Google Account Setup](#2.4).

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:15]()

## PDF and Document Getters

| Function | Purpose |
|----------|---------|
| `get_pdf_from_url(url)` | Download and extract text from PDF at URL |
| `get_shortcuts_on_desktop()` | List desktop shortcut files |

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:6-7]()

## Extending Getters and Metrics

To add new getter functions:

1. Create getter function in appropriate module under `desktop_env/evaluators/getters/`
2. Import and register in `desktop_env/evaluators/getters/__init__.py`
3. Document parameters and return type
4. Ensure function signature matches `(controller, config) -> Any`

To add new metric functions:

1. Create metric function in `desktop_env/evaluators/`
2. Register in `desktop_env/evaluators/__init__.py`
3. Implement comparison logic returning float between 0.0 and 1.0
4. Document expected input formats

**Sources:** [OSWorld-main/desktop_env/evaluators/__init__.py:1-6](), [OSWorld-main/desktop_env/evaluators/getters/__init__.py:1-43]()

---

# Page: Application-Specific Evaluators

# Application-Specific Evaluators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/desktop_env/evaluators/README.md](OSWorld-main/desktop_env/evaluators/README.md)
- [OSWorld-main/desktop_env/evaluators/getters/calc.py](OSWorld-main/desktop_env/evaluators/getters/calc.py)
- [OSWorld-main/desktop_env/evaluators/getters/chrome.py](OSWorld-main/desktop_env/evaluators/getters/chrome.py)

</details>



**Purpose and Scope**: This page documents the application-specific evaluators and getter functions that extract state information from various desktop applications for task evaluation. These evaluators enable OSWorld to verify task completion by inspecting application configuration files, APIs, and runtime state. For the general evaluation framework architecture, see [5.1](#5.1). For core metric and getter functions, see [5.2](#5.2).

## Overview

Application-specific evaluators extend the base evaluation system to support desktop applications including Chrome/Chromium, LibreOffice suite (Calc, Writer, Impress), VLC Media Player, GIMP, and VSCode. Each application requires specialized getter functions that understand its configuration files, APIs, or UI state representation.

### Getter Organization by Application

```mermaid
graph TB
    subgraph Applications["Application Categories"]
        Chrome["Chrome/Chromium<br/>chrome.py"]
        LibreOffice["LibreOffice Suite<br/>calc.py"]
        VLC["VLC Media Player"]
        GIMP["GIMP"]
        VSCode["VSCode (TODO)"]
    end
    
    subgraph Mechanisms["Access Mechanisms"]
        FileAccess["File-Based<br/>Read config/data files"]
        APIAccess["API-Based<br/>Chrome CDP, VLC HTTP"]
        PlaywrightAccess["Playwright<br/>Browser automation"]
        AccessTree["Accessibility Tree<br/>UI state extraction"]
    end
    
    Chrome --> FileAccess
    Chrome --> APIAccess
    Chrome --> PlaywrightAccess
    Chrome --> AccessTree
    
    LibreOffice --> FileAccess
    VLC --> APIAccess
    GIMP --> FileAccess
    VSCode --> FileAccess
```

**Sources**: [desktop_env/evaluators/getters/chrome.py:1-2402](), [desktop_env/evaluators/getters/calc.py:1-16](), [desktop_env/evaluators/README.md:1-225]()

## Chrome/Chromium Evaluators

Chrome evaluators are the most comprehensive, providing access to browser state, content, and configuration through multiple mechanisms. The implementation resides in [desktop_env/evaluators/getters/chrome.py:1-2402]().

### Setup Requirements

Chrome must be configured for remote debugging to enable Playwright-based getters:

**Command Line Flag**:
```bash
google-chrome --remote-debugging-port=9222
```

**Required Dependencies**:
- `playwright` - Browser automation library
- `pydrive` - Google Drive API integration
- `lxml` - HTML/XML parsing

**Sources**: [desktop_env/evaluators/README.md:82-167]()

### Chrome Getter Architecture

```mermaid
graph TB
    subgraph FileBased["File-Based Getters"]
        Preferences["Preferences<br/>~/.config/google-chrome/Default/Preferences"]
        LocalState["Local State<br/>~/.config/google-chrome/Local State"]
        Bookmarks["Bookmarks<br/>Default/Bookmarks"]
        History["History Database<br/>Default/History"]
        Cookies["Cookies Database<br/>Default/Cookies"]
    end
    
    subgraph PlaywrightBased["Playwright-Based Getters"]
        CDP["Chrome DevTools Protocol<br/>:9222"]
        get_page_info["get_page_info"]
        get_open_tabs_info["get_open_tabs_info"]
        get_active_tab_info["get_active_tab_info"]
        get_info_from_website["get_info_from_website"]
        get_pdf_from_url["get_pdf_from_url"]
    end
    
    subgraph Hybrid["Hybrid Getters"]
        AccessibilityTree["Accessibility Tree<br/>via controller"]
        get_active_url_from_accessTree["get_active_url_from_accessTree"]
        get_active_tab_html_parse["get_active_tab_html_parse"]
    end
    
    Preferences --> get_default_search_engine
    Preferences --> get_profile_name
    Preferences --> get_chrome_font_size
    Preferences --> get_enable_do_not_track
    Preferences --> get_enable_safe_browsing
    
    LocalState --> get_enabled_experiments
    LocalState --> get_chrome_language
    
    Bookmarks --> get_bookmarks
    History --> get_history
    Cookies --> get_cookie_data
    
    CDP --> get_page_info
    CDP --> get_open_tabs_info
    CDP --> get_active_tab_info
    CDP --> get_info_from_website
    CDP --> get_pdf_from_url
    
    AccessibilityTree --> get_active_url_from_accessTree
    get_active_url_from_accessTree --> get_active_tab_html_parse
```

**Sources**: [desktop_env/evaluators/getters/chrome.py:200-463](), [desktop_env/evaluators/getters/chrome.py:538-869](), [desktop_env/evaluators/getters/chrome.py:710-779]()

### File-Based Chrome Getters

These getters read Chrome configuration files directly from the VM filesystem via `env.controller.get_file()`.

| Function Name | Configuration File | Return Type | Description |
|--------------|-------------------|-------------|-------------|
| `get_default_search_engine` | `Default/Preferences` | `str` | Default search engine name (e.g., "Google", "DuckDuckGo") |
| `get_profile_name` | `Default/Preferences` | `str` | Chrome profile name |
| `get_chrome_font_size` | `Default/Preferences` | `dict` | Font size settings: `default_font_size`, `default_fixed_font_size`, `minimum_font_size` |
| `get_bookmarks` | `Default/Bookmarks` | `dict` | Complete bookmark tree structure from `roots` key |
| `get_history` | `Default/History` | `list[tuple]` | List of (url, title, last_visit_time) tuples |
| `get_cookie_data` | `Default/Cookies` | `list[tuple]` | SQLite rows from cookies table |
| `get_enabled_experiments` | `Local State` | `list[str]` | List of enabled chrome://flags experiments |
| `get_chrome_language` | `Local State` | `str` | Chrome UI language code (e.g., "en-US") |

**Cross-Platform Path Resolution**: All file-based getters automatically detect `env.vm_platform` and adjust paths:

- **Linux (x86)**: `~/.config/google-chrome/`
- **Linux (ARM)**: `~/snap/chromium/common/chromium/`
- **Windows**: `%LOCALAPPDATA%\Google\Chrome\User Data\`
- **macOS**: `~/Library/Application Support/Google/Chrome/`

**Sources**: [desktop_env/evaluators/getters/chrome.py:200-232](), [desktop_env/evaluators/getters/chrome.py:234-276](), [desktop_env/evaluators/getters/chrome.py:278-317](), [desktop_env/evaluators/getters/chrome.py:319-463](), [desktop_env/evaluators/getters/chrome.py:465-492]()

### Playwright-Based Chrome Getters

These getters connect to Chrome via Chrome DevTools Protocol (CDP) on port 9222 using Playwright's `connect_over_cdp()`.

#### `get_info_from_website`

Extracts structured information from web pages using CSS selectors.

**Function Signature**: [desktop_env/evaluators/getters/chrome.py:39-197]()

**Configuration Schema**:
```json
{
    "url": "https://example.com",
    "infos": [
        {
            "action": "inner_text",
            "selector": ".price-tag"
        },
        {
            "action": "attribute",
            "selector": "img.product-image",
            "attribute": "src"
        },
        {
            "action": "click_and_inner_text",
            "selector": ["a.details-link", "span.full-description"]
        }
    ],
    "backups": ["default_value"]
}
```

**Supported Actions**:
- `inner_text` - Extract text content via `element.inner_text()`
- `attribute` - Extract attribute value via `element.get_attribute()`
- `click_and_inner_text` - Click through selector chain, extract text from final element
- `click_and_attribute` - Click through selector chain, extract attribute from final element

**Error Handling**: Returns `config["backups"]` if extraction fails or times out.

**Sources**: [desktop_env/evaluators/getters/chrome.py:39-197]()

#### `get_page_info`

Retrieves title, URL, and HTML content of a specific page.

**Function Signature**: [desktop_env/evaluators/getters/chrome.py:538-621]()

**Configuration**:
```json
{
    "url": "https://example.com"
}
```

**Returns**:
```json
{
    "title": "Page Title",
    "url": "https://example.com",
    "content": "<html>...</html>"
}
```

**Connection Fallback**: If CDP connection fails, automatically launches Chrome with `--remote-debugging-port=1337` and retries.

**Sources**: [desktop_env/evaluators/getters/chrome.py:538-621]()

#### `get_open_tabs_info`

Returns information about all open browser tabs across all contexts.

**Function Signature**: [desktop_env/evaluators/getters/chrome.py:623-708]()

**Returns**:
```python
[
    {"title": "Tab 1 Title", "url": "https://tab1.com"},
    {"title": "Tab 2 Title", "url": "https://tab2.com"}
]
```

**Timeout Configuration**: Default 30 seconds, 2 retry attempts. Returns empty list `[]` if all retries fail.

**Sources**: [desktop_env/evaluators/getters/chrome.py:623-708]()

#### `get_pdf_from_url`

Generates and saves a PDF screenshot of a web page.

**Function Signature**: [desktop_env/evaluators/getters/chrome.py:871-982]()

**Configuration**:
```json
{
    "path": "https://example.com",
    "dest": "output.pdf"
}
```

**Behavior**: Navigates to URL, waits for `networkidle`, generates PDF via `page.pdf()`. PDF saved to `os.path.join(env.cache_dir, config["dest"])`.

**Fallback**: Creates empty PDF file if all retry attempts fail.

**Sources**: [desktop_env/evaluators/getters/chrome.py:871-982]()

### Accessibility Tree-Based Getters

These getters extract information from the browser's accessibility tree, which is more reliable than Playwright when tabs are rapidly changing or when the browser instance is unstable.

#### `get_active_url_from_accessTree`

Extracts the active tab URL from Chrome's address bar via accessibility tree.

**Function Signature**: [desktop_env/evaluators/getters/chrome.py:710-779]()

**CSS Selectors** (architecture-dependent):
- **ARM**: `application[name=Chromium] entry[name=Address\ and\ search\ bar]`
- **x86**: `application[name=Google\ Chrome] entry[name=Address\ and\ search\ bar]`

**Configuration**:
```json
{
    "goto_prefix": "https://"
}
```

**Returns**: URL string with prefix prepended (e.g., `"https://example.com"`)

**Sources**: [desktop_env/evaluators/getters/chrome.py:710-779]()

#### `get_active_tab_info`

Combines accessibility tree URL extraction with Playwright page loading to get comprehensive active tab information.

**Function Signature**: [desktop_env/evaluators/getters/chrome.py:781-869]()

**Warning**: This function **reloads** the target URL. May navigate to a different page if cookies/cache affect routing.

**Returns**:
```json
{
    "title": "Active Tab Title",
    "url": "https://active-tab.com",
    "content": "<html>...</html>"
}
```

**Sources**: [desktop_env/evaluators/getters/chrome.py:781-869]()

#### `get_active_tab_html_parse`

Parses HTML content of the active tab to extract specific elements based on flexible configuration.

**Function Signature**: [desktop_env/evaluators/getters/chrome.py:1487-1949]()

**Configuration Categories**:

```mermaid
graph TB
    Config["get_active_tab_html_parse"]
    
    Config --> ClassCategory["category: class"]
    Config --> LabelCategory["category: label"]
    Config --> XPathCategory["category: xpath"]
    Config --> InputCategory["category: input"]
    Config --> ClassURLCategory["category: class&url"]
    
    ClassCategory --> class_singleObject["class_singleObject<br/>{className: returnKey}"]
    ClassCategory --> class_multiObject["class_multiObject<br/>{className: {index: returnKey}}"]
    ClassCategory --> class_multiObject_search_exist["class_multiObject_search_exist<br/>{className: [expectedTexts, is_other_exist]}"]
    
    LabelCategory --> labelObject["labelObject<br/>{labelText: returnKey}"]
    
    XPathCategory --> xpathObject["xpathObject<br/>{xpathExpr: returnKey}"]
    
    InputCategory --> inputObject["inputObject<br/>{xpathToInput: returnKey}"]
    
    ClassURLCategory --> class_multiObject_url["class_multiObject +<br/>url_include_expected"]
```

**Example Configuration (Class Category)**:
```json
{
    "category": "class",
    "class_singleObject": {
        "product-price": "price"
    },
    "class_multiObject": {
        "review-text": {
            "0": "first_review",
            "1": "second_review"
        }
    },
    "class_multiObject_search_exist": {
        "feature-badge": ["WiFi", "Bluetooth", "USB-C", "is_other_exist"]
    }
}
```

**Example Configuration (XPath Category)**:
```json
{
    "category": "xpath",
    "xpathObject": {
        "//div[@id='price']/span": "product_price",
        "//h1[@class='title']": "product_title"
    }
}
```

**Returns**: Dictionary mapping configured keys to extracted text content or boolean existence flags.

**Sources**: [desktop_env/evaluators/getters/chrome.py:1487-1949]()

### Google Drive Integration

#### `get_googledrive_file`

Downloads files from Google Drive using OAuth2.0 authentication via PyDrive.

**Function Signature**: [desktop_env/evaluators/getters/chrome.py:1174-1239]()

**Configuration Options**:

| Key | Type | Description |
|-----|------|-------------|
| `settings_file` | `str` | Path to PyDrive settings YAML (default: `evaluation_examples/settings/googledrive/settings.yml`) |
| `query` | `list[str]` | Google Drive search queries for single file |
| `path` | `list[str]` | Path components as list (e.g., `["folder", "subfolder", "file.txt"]`) |
| `query_list` | `list[list[str]]` | Multiple queries for batch download |
| `path_list` | `list[list[str]]` | Multiple paths for batch download |
| `dest` | `str` or `list[str]` | Destination filename(s) relative to `env.cache_dir` |

**Query Format** (Google Drive API search syntax):
```python
[
    "title = 'folder' and mimeType = 'application/vnd.google-apps.folder' and trashed = false",
    "title = 'file.txt' and trashed = false"
]
```

**Path-Based Example**:
```json
{
    "path": ["Reports", "2024", "January", "sales.xlsx"],
    "dest": "sales.xlsx"
}
```

**Returns**: Local filepath or list of filepaths. Returns `None` if download fails.

**Sources**: [desktop_env/evaluators/getters/chrome.py:1174-1239]()

### URL Parsing Getters

```mermaid
graph TB
    AccessTree["get_active_url_from_accessTree<br/>Extract active tab URL"]
    
    AccessTree --> URLParse["get_active_tab_url_parse<br/>Parse query parameters"]
    AccessTree --> DashPart["get_url_dashPart<br/>Extract path segment"]
    AccessTree --> MacysParse["get_macys_product_url_parse<br/>Parse Macy's product attributes"]
    
    URLParse --> QueryDict["{param1: value1, param2: value2}"]
    DashPart --> PathSegment["string or {key: segment}"]
    MacysParse --> ProductAttrs["{mens_clothing, shirts, size, ...}"]
```

**Sources**: [desktop_env/evaluators/getters/chrome.py:2258-2402]()

#### `get_active_tab_url_parse`

Parses query parameters from the active tab URL.

**Function Signature**: [desktop_env/evaluators/getters/chrome.py:2258-2289]()

**Configuration**:
```json
{
    "parse_keys": ["q", "page", "filter"],
    "replace": {"q": "query"},
    "split_list": true
}
```

**Example URL**: `https://example.com/search?q=laptop&page=2&filter=electronics,sale`

**Returns**:
```json
{
    "query": "laptop",
    "page": "2",
    "filter": ["electronics", "sale"]
}
```

**Sources**: [desktop_env/evaluators/getters/chrome.py:2258-2289]()

#### `get_url_dashPart`

Extracts a specific segment from a dash-separated URL path.

**Function Signature**: [desktop_env/evaluators/getters/chrome.py:2291-2332]()

**Configuration**:
```json
{
    "partIndex": 3,
    "needDeleteId": true,
    "returnType": "json",
    "key": "product_id"
}
```

**Example URL**: `https://example.com/shop/products/item123/details?id=xyz`

**Returns** (for `partIndex=3`):
```json
{
    "product_id": "item123"
}
```

**Sources**: [desktop_env/evaluators/getters/chrome.py:2291-2332]()

#### `get_macys_product_url_parse`

Specialized parser for Macy's e-commerce product URLs.

**Function Signature**: [desktop_env/evaluators/getters/chrome.py:2334-2393]()

**Extracted Attributes**:
- `mens_clothing` - Boolean if "mens-clothing" in path
- `shirts` - Boolean if "shirts" in path or `Product_department` value
- `short_sleeve` - Boolean if "short-sleeve" in path or `Sleeve_length` value
- `Men_regular_size_t` - Size information from path key-value pairs
- `Price_discount_range` - Discount range (special handling for "50_PERCENT_ off & more")

**Returns**: Dictionary with extracted attributes, `None` for missing fields.

**Sources**: [desktop_env/evaluators/getters/chrome.py:2334-2393]()

### Chrome Settings Getters

Functions that check Chrome privacy, security, and startup settings by reading the `Preferences` file.

| Function Name | Configuration File | Return Type | Description |
|--------------|-------------------|-------------|-------------|
| `get_enable_do_not_track` | `Default/Preferences` | `"true"/"false"` | Do Not Track setting status |
| `get_enable_enhanced_safety_browsing` | `Default/Preferences` | `"true"/"false"` | Enhanced Safe Browsing enabled |
| `get_enable_safe_browsing` | `Default/Preferences` | `"true"/"false"` | Safe Browsing enabled (enhanced OR standard) |
| `get_new_startup_page` | `Default/Preferences` | `"true"/"false"` | Opens with fresh new tab on startup |
| `get_data_delete_automacally` | `Default/Preferences` | `"true"/"false"` | Auto-delete browsing data mode enabled |

**Sources**: [desktop_env/evaluators/getters/chrome.py:1241-1485]()

### Chrome Extension Getters

Functions for verifying installed Chrome extensions.

| Function Name | Return Type | Description |
|--------------|-------------|-------------|
| `get_extensions_installed_from_shop` | `list[dict]` | List of manifest.json data for each installed extension |
| `get_find_unpacked_extension_path` | `list[str]` | List of filesystem paths for all extensions (unpacked or from store) |
| `get_find_installed_extension_name` | `list[str]` | List of extension names from manifest `name` field |

**Implementation Details**:
- `get_extensions_installed_from_shop` iterates through `Default/Extensions/` directory, reading `manifest.json` from version subdirectories
- `get_find_unpacked_extension_path` extracts `path` field from `extensions.settings` in `Preferences`
- `get_find_installed_extension_name` extracts `manifest.name` field from `extensions.settings`

**Sources**: [desktop_env/evaluators/getters/chrome.py:495-533](), [desktop_env/evaluators/getters/chrome.py:1379-1451]()

### Special-Purpose Chrome Getters

#### `get_gotoRecreationPage_and_get_html_content`

Specialized getter for automating search and navigation on recreation.gov website.

**Function Signature**: [desktop_env/evaluators/getters/chrome.py:1951-2256]()

**Workflow**:
1. Navigate to `https://www.recreation.gov/`
2. Fill search input `#hero-search-input` with "Diamond"
3. Click search button `.nav-search-button`
4. Wait for search results
5. Click first result `.search-result-highlight--success` (opens popup)
6. In popup, click `.next-available` button
7. Extract content based on config

**Configuration**:
```json
{
    "selector": "class",
    "class": "availability-date",
    "order": 0
}
```

**Returns**:
```json
{
    "expected": {
        "availability-date": "May 15, 2024"
    }
}
```

**Error Handling**: Returns `{"expected": {"error": "__EVALUATION_FAILED__"}}` if navigation or extraction fails after 3 retry attempts.

**Sources**: [desktop_env/evaluators/getters/chrome.py:1951-2256]()

## LibreOffice Evaluators

LibreOffice evaluators support tasks involving Calc (spreadsheets), Writer (documents), and Impress (presentations). Primary implementation is in [desktop_env/evaluators/getters/calc.py:1-16]() with additional evaluation logic in metric functions.

### Setup Requirements

**Important Configuration**: Disable "save" dialog popups by opening LibreOffice, then enabling "no pop-up when Ctrl+S" in settings.

**LibreOffice Impress**:
```bash
pip install python-pptx
```

**LibreOffice Writer**:
```bash
pip install python-docx odfpy
```

**LibreOffice Calc**:
```bash
pip install openpyxl pandas lxml xmltodict
```

**Sources**: [desktop_env/evaluators/README.md:11-40]()

### LibreOffice Calc Evaluators

#### CSV Generation from XLSX

LibreOffice Calc's command-line interface can convert XLSX files to CSV for evaluation purposes.

**Command**:
```bash
libreoffice --convert-to "csv:Text - txt - csv (StarCalc):44,34,UTF8,,,,false,true,true,false,false,1" \
    --out-dir /home/user /home/user/abc.xlsx
```

**Parameters**:
- `44` - Field separator (ASCII 44 = comma)
- `34` - Text delimiter (ASCII 34 = quote)
- `UTF8` - Character encoding
- Final `1` - Sheet number to export (1-indexed)

**Output**: Generates `abc-Sheet1.csv` in specified output directory.

**Sources**: [desktop_env/evaluators/README.md:42-55]()

#### `compare_table` Metric

Primary evaluation metric for spreadsheet tasks, defined in the metrics module (not in getters).

**Configuration Structure**:
```json
{
    "type": "compare_table",
    "file0": "result.xlsx",
    "file1": "expected.xlsx",
    "options": [
        {
            "type": "sheet_data",
            "sheet_idx0": "RI0",
            "sheet_idx1": "EN0"
        }
    ]
}
```

**Sheet Index Format**:
- First letter: `R` (result file) or `E` (expected file)
- Second letter: `I` (index, 0-based) or `N` (sheet name)
- Remainder: Sheet number or name
- Examples: `"RI0"` (result, 1st sheet), `"ENSheet2"` (expected, sheet named "Sheet2")

**Comparison Types**:

| Type | Mechanism | Use Case |
|------|-----------|----------|
| `sheet_data` | Compare internal cell values via pandas DataFrame | Compare actual data values |
| `sheet_print` | Compare displayed values via CSV export | Compare formatted/displayed values |

**Additional Rule Fields**: Many comparison rules support structures like `{"method": "eq", "ref": "value"}`, evaluated by `utils._match_value_to_rule` function.

**Sources**: [desktop_env/evaluators/README.md:56-81]()

#### `get_conference_city_in_order`

Reads a CSV file and extracts all values from a specific column in order.

**Function Signature**: [desktop_env/evaluators/getters/calc.py:4-16]()

**Configuration**:
```json
{
    "csv_path": "/path/to/conferences.csv"
}
```

**Implementation**: Uses Python's `csv.reader`, skips header row, extracts column index 2 (3rd column, 0-indexed).

**Returns**: `list[str]` of column values.

**Sources**: [desktop_env/evaluators/getters/calc.py:1-16]()

### LibreOffice Writer Evaluators

LibreOffice Writer evaluation uses `python-docx` for `.docx` files and `odfpy` for `.odt` files.

**Capabilities**:
- Document structure extraction
- Text content verification
- Formatting validation
- Metadata inspection

**Note**: Specific getter implementations are not included in the provided source files. Evaluators read document files using the installed libraries and compare against expected structures.

**Sources**: [desktop_env/evaluators/README.md:24-29]()

### LibreOffice Impress Evaluators

LibreOffice Impress evaluation uses `python-pptx` to read presentation files.

**Capabilities**:
- Presentation structure verification
- Slide content extraction
- Formatting and layout validation

**Note**: Specific getter implementations are not included in the provided source files. Evaluators read presentation files using `python-pptx` API.

**Sources**: [desktop_env/evaluators/README.md:17-21]()

## VLC Media Player Evaluators

VLC evaluators access the VLC HTTP interface for playback state, playlist information, and media file verification.

### Setup Requirements

**Enable VLC HTTP Interface**:
1. Open VLC → **Tools** → **Preferences**
2. At bottom left, select **All** (Show settings)
3. Navigate to **Interface** → **Main interfaces**
4. Check **Web** checkbox
5. Navigate to **Interface** → **Main interfaces** → **Lua** → **Lua HTTP**
6. Set password field to `password`
7. Click **Save** and restart VLC

**HTTP Interface Access**: `http://localhost:8080` (requires authentication with configured password)

**Evaluation Dependencies**:
```bash
pip install opencv-python-headless Pillow imagehash
```

These libraries support image comparison for visual verification of video playback states.

**Sources**: [desktop_env/evaluators/README.md:169-222]()

### VLC Bug Fix: MP3 Conversion

**Issue**: MP3 files created via VLC's Media → Convert/Save feature on Ubuntu may be 0 bytes due to codec selection bug.

**Fix**:
1. Open VLC
2. Navigate to **Media** → **Convert/Save**
3. Select files, click **Convert/Save**
4. In profile settings, select **Audio - MP3** profile
5. Edit profile: Change **Audio codec** from "MP3" to "MPEG Audio"
6. Save profile

**Sources**: [desktop_env/evaluators/README.md:171-175]()

### VLC HTTP API Endpoints

The VLC HTTP interface provides REST endpoints for querying and controlling playback:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/requests/status.json` | GET | Current playback status, position, duration |
| `/requests/playlist.json` | GET | Playlist contents and current item |
| `/requests/status.json?command=pl_play&id=<id>` | GET | Control playback (play specific item) |
| `/requests/status.json?command=pl_pause` | GET | Pause/resume playback |

**Note**: Specific VLC getter implementations are not included in the provided source files, but evaluators would use these endpoints via HTTP requests to verify playback state.

**Sources**: [desktop_env/evaluators/README.md:176-210]()

## GIMP Evaluators

GIMP evaluators verify image editing tasks by reading GIMP configuration files and comparing output images.

### Setup Requirement

**Configuration**: When GIMP displays the image loading pop-up dialog, click **Keep** to prevent interruptions during evaluation.

### Image Comparison Methods

GIMP evaluators can verify image edits using:

1. **Hash-Based Comparison**: Use `imagehash` library to compute perceptual hashes and detect significant differences while allowing for minor variations
2. **Pixel-Level Comparison**: Use `opencv-python-headless` and `Pillow` to compare images pixel-by-pixel for exact matching
3. **Configuration File Verification**: Read GIMP configuration files (e.g., `~/.config/GIMP/2.10/`) to verify settings

**Dependencies**:
```bash
pip install opencv-python-headless Pillow imagehash
```

**Sources**: [desktop_env/evaluators/README.md:223-225]()

## VSCode Evaluators

**Status**: VSCode evaluators are marked as "todo" in the current implementation.

**Expected Functionality**: VSCode evaluators would verify:
- Workspace configuration (`.vscode/settings.json`)
- Installed extensions (`~/.vscode/extensions/`)
- Opened files and folders
- Editor settings and preferences

**Sources**: [desktop_env/evaluators/README.md:11-12]()

## Error Handling Patterns

All application-specific getters implement consistent error handling strategies to ensure robust evaluation.

### Retry Logic with Configurable Timeouts

```mermaid
graph LR
    Attempt1["Attempt 1<br/>timeout: 60s"]
    Attempt2["Attempt 2<br/>timeout: 60s<br/>delay: 5s"]
    Attempt3["Attempt 3<br/>timeout: 60s<br/>delay: 5s"]
    Fallback["Return Fallback<br/>empty list/dict or<br/>config['backups']"]
    Success["Return Result"]
    
    Attempt1 -->|Success| Success
    Attempt1 -->|Timeout/Error| Attempt2
    Attempt2 -->|Success| Success
    Attempt2 -->|Timeout/Error| Attempt3
    Attempt3 -->|Success| Success
    Attempt3 -->|Timeout/Error| Fallback
```

**Common Timeout Values**:
- Page navigation: 60,000ms (60 seconds)
- Tab information: 30,000ms (30 seconds)
- Settings pages: 30,000ms (30 seconds)
- Search results: 45,000ms (45 seconds)
- Recreation.gov workflow: 60,000ms (60 seconds)

**Sources**: [desktop_env/evaluators/getters/chrome.py:546-620](), [desktop_env/evaluators/getters/chrome.py:890-981](), [desktop_env/evaluators/getters/chrome.py:1969-2255]()

### Fallback Mechanisms

| Scenario | Fallback Strategy |
|----------|-------------------|
| Chrome not running | Launch Chrome with `--remote-debugging-port=1337` and retry |
| Configuration file not found | Return empty or default value |
| Network timeout | Use `config["backups"]` if provided |
| Element not found in HTML | Return empty string `""` |
| Page closed during operation | Skip page and log warning |
| PDF generation fails | Create empty PDF file `%PDF-1.4\n%EOF\n` |

**Example**: `get_info_from_website` accepts optional `backups` field that is returned if all extraction attempts fail.

**Sources**: [desktop_env/evaluators/getters/chrome.py:39-197](), [desktop_env/evaluators/getters/chrome.py:871-982]()

### Cross-Platform Path Handling

All file-based getters detect the operating system via `env.vm_platform` and construct appropriate file paths.

**Path Resolution Pattern**:
```python
os_type = env.vm_platform
if os_type == 'Windows':
    path = env.controller.execute_python_command(
        "import os; print(os.path.join(os.getenv('LOCALAPPDATA'), 'Google\\Chrome\\User Data\\Default\\Preferences'))")
elif os_type == 'Darwin':
    path = env.controller.execute_python_command(
        "import os; print(os.path.join(os.getenv('HOME'), 'Library/Application Support/Google/Chrome/Default/Preferences'))")
elif os_type == 'Linux':
    if "arm" in platform.machine():
        path = "~/snap/chromium/common/chromium/Default/Preferences"
    else:
        path = "~/.config/google-chrome/Default/Preferences"
```

**Supported Platforms**:
- Windows 10/11
- macOS (Darwin)
- Ubuntu Linux x86_64
- Ubuntu Linux ARM (Chromium snap package)

**Sources**: [desktop_env/evaluators/getters/chrome.py:201-219](), [desktop_env/evaluators/getters/chrome.py:240-257]()

## Integration with Evaluation Framework

Application-specific getters integrate with OSWorld's evaluation framework through task configuration files.

```mermaid
graph TB
    TaskJSON["Task Configuration JSON<br/>evaluation_examples/examples/"]
    
    TaskJSON --> ResultField["result field"]
    ResultField --> Getters["getters: list"]
    
    Getters --> ChromeGetter["type: chrome_bookmarks<br/>function: get_bookmarks<br/>config: {dest: bookmarks.json}"]
    Getters --> CalcGetter["type: csv_column<br/>function: get_conference_city_in_order<br/>config: {csv_path: /path/to/file.csv}"]
    Getters --> FileGetter["type: vm_file<br/>function: get_vm_file<br/>config: {path: /home/user/output.txt}"]
    
    ChromeGetter --> GettersModule["desktop_env/evaluators/getters/__init__.py"]
    CalcGetter --> GettersModule
    FileGetter --> GettersModule
    
    GettersModule --> ChromePy["chrome.py<br/>get_bookmarks(env, config)"]
    GettersModule --> CalcPy["calc.py<br/>get_conference_city_in_order(env, config)"]
    
    ChromePy --> Controller["env.controller<br/>PythonController"]
    CalcPy --> Controller
    
    Controller --> VMFile["VM Filesystem<br/>HTTP :5000"]
    
    ChromePy --> ResultState["Result State<br/>{bookmarks: {...}}"]
    CalcPy --> ResultState
    
    ResultState --> Metric["Metric Function<br/>e.g., string_match"]
    Metric --> Score["Score: 0.0 - 1.0"]
```

**Getter Configuration Format in Task JSON**:
```json
{
    "result": {
        "type": "chrome_bookmarks",
        "config": {
            "dest": "bookmarks.json"
        }
    }
}
```

**Sources**: [desktop_env/evaluators/getters/chrome.py:1-37](), [desktop_env/evaluators/getters/calc.py:1-16]()

## Best Practices

### Getter Configuration Design

1. **Specify Timeout Values**: Override default timeouts for slow-loading pages or complex operations using Playwright's `set_default_timeout()`
2. **Provide Backup Data**: Include `backups` field in configs for web scraping tasks that may fail due to network issues or page changes
3. **Use Stable Selectors**: Prefer IDs, data attributes, or specific XPath expressions over generic class names that may change
4. **Test Cross-Platform**: Verify getter behavior on Windows, macOS, and Linux (x86 and ARM) before deployment

### Error Recovery

1. **Log Extensively**: All getters include detailed logging at `INFO` and `DEBUG` levels with `[FUNCTION_NAME]` prefixes for troubleshooting
2. **Graceful Degradation**: Return empty values (`""`, `[]`, `{}`) rather than raising exceptions to allow evaluation to continue
3. **Retry with Backoff**: Implement retry logic with increasing delays (5 seconds) for transient failures
4. **Validate Inputs**: Check config parameters and convert types (e.g., `int(config["partIndex"])`) before attempting operations

**Sources**: [desktop_env/evaluators/getters/chrome.py:56-196](), [desktop_env/evaluators/getters/chrome.py:546-620]()

### Performance Optimization

1. **Reuse Browser Connections**: Connect to existing Chrome instance via `connect_over_cdp()` rather than launching new browser processes
2. **Minimize Page Loads**: Extract multiple pieces of information from a single page visit using complex `get_active_tab_html_parse` configs
3. **Cache File Reads**: Store retrieved files in `env.cache_dir` to avoid redundant VM filesystem access
4. **Parallel Execution**: Design getters to be thread-safe for parallel evaluation across multiple VM instances

**Sources**: [desktop_env/evaluators/getters/chrome.py:70-96](), [desktop_env/evaluators/getters/chrome.py:1487-1949]()

---

# Page: VM Providers

# VM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/README.md](OSWorld-main/README.md)

</details>



## Purpose and Scope

This document describes the VM provider system in OSWorld, which abstracts virtualization platform management to enable desktop environment control across different infrastructure types. VM providers handle the lifecycle of virtual machine instances including creation, snapshot management, network configuration, and cleanup operations.

For detailed configuration instructions for specific providers, see:
- VMware Workstation Pro: [6.1](#6.1)
- VirtualBox: [6.2](#6.2)
- Docker with KVM: [6.3](#6.3)
- AWS Host-Client Architecture: [6.4](#6.4)

For information about how VM providers integrate with the broader DesktopEnv system, see [System Architecture](#1.2).

---

## Provider Architecture

The VM provider system implements a plugin architecture where each provider offers a uniform interface for managing virtual machines across different virtualization technologies. The `DesktopEnv` class interacts with providers through a consistent API, allowing seamless switching between VMware, VirtualBox, Docker, and AWS without changing agent code.

### Provider Integration with DesktopEnv

```mermaid
graph TB
    DesktopEnv["DesktopEnv<br/>(desktop_env.py)"]
    ProviderFactory["Provider Selection Logic<br/>Based on provider_name parameter"]
    
    subgraph "Provider Implementations"
        VMwareProvider["VMware Provider<br/>providers/vmware/"]
        VBoxProvider["VirtualBox Provider<br/>providers/virtualbox/"]
        DockerProvider["Docker Provider<br/>providers/docker/"]
        AWSProvider["AWS Provider<br/>providers/aws/"]
    end
    
    subgraph "Common Provider Operations"
        StartVM["start_vm()"]
        StopVM["stop_vm()"]
        RevertSnapshot["revert_to_snapshot()"]
        GetVMState["get_vm_status()"]
        ConfigureNetwork["configure_network()"]
    end
    
    subgraph "VM Instance Services"
        HTTPServer["HTTP Server :5000<br/>Command Execution"]
        VNCServer["VNC Server :5910<br/>Display Access"]
        ChromeDebug["Chrome CDP :9222<br/>Browser Control"]
    end
    
    DesktopEnv -->|"Initializes with<br/>provider_name"| ProviderFactory
    
    ProviderFactory -->|"provider_name='vmware'"| VMwareProvider
    ProviderFactory -->|"provider_name='virtualbox'"| VBoxProvider
    ProviderFactory -->|"provider_name='docker'"| DockerProvider
    ProviderFactory -->|"provider_name='aws'"| AWSProvider
    
    VMwareProvider -->|Implements| StartVM
    VBoxProvider -->|Implements| StartVM
    DockerProvider -->|Implements| StartVM
    AWSProvider -->|Implements| StartVM
    
    VMwareProvider -->|Implements| StopVM
    VBoxProvider -->|Implements| StopVM
    DockerProvider -->|Implements| StopVM
    AWSProvider -->|Implements| StopVM
    
    VMwareProvider -->|Implements| RevertSnapshot
    VBoxProvider -->|Implements| RevertSnapshot
    DockerProvider -->|Implements| RevertSnapshot
    AWSProvider -->|Implements| RevertSnapshot
    
    StartVM -->|Launches| HTTPServer
    StartVM -->|Launches| VNCServer
    StartVM -->|Launches| ChromeDebug
```

**Sources**: 
- [OSWorld-main/README.md:43-103]()
- [OSWorld-main/desktop_env/desktop_env.py]()

---

## Provider Selection Decision Tree

OSWorld supports multiple VM providers to accommodate different deployment scenarios. The choice of provider depends on infrastructure capabilities, performance requirements, and scale of evaluation.

```mermaid
graph TB
    Start["Select VM Provider"]
    
    InfraCheck{"Infrastructure Type?"}
    Start --> InfraCheck
    
    BareMetal["Bare Metal<br/>(Desktop/Laptop)"]
    Virtualized["Virtualized Server<br/>(Cloud VM)"]
    CloudScale["Large-Scale Cloud<br/>(Parallel Evaluation)"]
    
    InfraCheck -->|"Physical machine"| BareMetal
    InfraCheck -->|"VM/Container host"| Virtualized
    InfraCheck -->|"AWS infrastructure"| CloudScale
    
    LicenseCheck{"VMware License?"}
    BareMetal --> LicenseCheck
    
    VMware["Use VMware<br/>Workstation Pro<br/>or Fusion"]
    VBox["Use VirtualBox"]
    
    LicenseCheck -->|"Yes"| VMware
    LicenseCheck -->|"No"| VBox
    
    KVMCheck{"KVM Support?<br/>egrep -c vmx|svm<br/>/proc/cpuinfo > 0"}
    Virtualized --> KVMCheck
    
    DockerKVM["Use Docker<br/>with KVM"]
    DockerNoKVM["Use Docker<br/>without KVM<br/>(slower)"]
    
    KVMCheck -->|"Yes"| DockerKVM
    KVMCheck -->|"No"| DockerNoKVM
    
    AWS["Use AWS<br/>Host-Client<br/>Architecture"]
    CloudScale --> AWS
    
    VMware -->|"Configure"| VMwareConfig["vmrun CLI<br/>path_to_vm parameter"]
    VBox -->|"Configure"| VBoxConfig["VBoxManage CLI<br/>path_to_vm parameter"]
    DockerKVM -->|"Configure"| DockerConfig["Docker image<br/>os_type parameter"]
    DockerNoKVM -->|"Configure"| DockerConfig
    AWS -->|"Configure"| AWSConfig["AWS credentials<br/>AMI configuration"]
```

**Sources**:
- [OSWorld-main/README.md:43-103]()

---

## Provider Comparison

The following table summarizes the key characteristics and use cases for each provider:

| Feature | VMware | VirtualBox | Docker + KVM | Docker (No KVM) | AWS |
|---------|---------|------------|--------------|-----------------|-----|
| **Platform** | Bare metal | Bare metal | Virtualized server | Any server | Cloud |
| **License** | Commercial | Open source | Open source | Open source | Pay-per-use |
| **Performance** | Excellent | Good | Good | Limited | Excellent |
| **Setup Complexity** | Medium | Low | Medium | Low | High |
| **Parallel Execution** | Limited | Limited | Good | Good | Excellent |
| **Snapshot Support** | Full | Full | Container-based | Container-based | AMI-based |
| **GUI Access** | Native | Native | VNC | VNC | VNC |
| **Apple Silicon Support** | VMware Fusion | Limited | No | No | N/A |
| **Best For** | Development | Testing | CI/CD | Experimentation | Large-scale evaluation |
| **Provider Name** | `vmware` | `virtualbox` | `docker` | `docker` | `aws` |

**Sources**:
- [OSWorld-main/README.md:43-103]()

---

## Common Provider Interface

All VM providers implement a consistent interface that enables the `DesktopEnv` to manage virtual machines uniformly. While implementation details vary by provider, the following operations are standardized:

### Core Provider Methods

```mermaid
classDiagram
    class BaseProvider {
        +initialize(config)
        +start_vm()
        +stop_vm()
        +revert_to_snapshot(snapshot_name)
        +get_vm_status()
        +get_vm_ip()
        +configure_network()
        +cleanup()
    }
    
    class VMwareProvider {
        +vmrun_path: str
        +vm_path: str
        +execute_vmrun_command()
    }
    
    class VirtualBoxProvider {
        +vboxmanage_path: str
        +vm_name: str
        +execute_vboxmanage_command()
    }
    
    class DockerProvider {
        +container_id: str
        +image_name: str
        +kvm_enabled: bool
        +execute_docker_command()
    }
    
    class AWSProvider {
        +instance_id: str
        +ami_id: str
        +region: str
        +execute_aws_command()
    }
    
    BaseProvider <|-- VMwareProvider
    BaseProvider <|-- VirtualBoxProvider
    BaseProvider <|-- DockerProvider
    BaseProvider <|-- AWSProvider
```

### Initialization Parameters

Each provider is initialized through the `DesktopEnv` constructor with provider-specific parameters:

**Common Parameters:**
- `provider_name`: String identifier (`"vmware"`, `"virtualbox"`, `"docker"`, `"aws"`)
- `os_type`: Operating system type (`"Ubuntu"` or `"Windows"`)
- `client_password`: VM user password for privileged operations

**Provider-Specific Parameters:**

| Provider | Required Parameters | Optional Parameters |
|----------|---------------------|---------------------|
| VMware | `path_to_vm` | `snapshot_name` |
| VirtualBox | `path_to_vm` | `snapshot_name` |
| Docker | `os_type` | None (images auto-pulled) |
| AWS | `aws_access_key_id`, `aws_secret_access_key`, `aws_ami_id`, `aws_subnet_id` | `aws_instance_type`, `aws_security_group` |

**Sources**:
- [OSWorld-main/desktop_env/desktop_env.py]()
- [OSWorld-main/README.md:92-96]()

---

## Provider Lifecycle Management

The VM provider manages the complete lifecycle of a virtual machine instance during task execution. Understanding this lifecycle is essential for debugging issues and optimizing performance.

### VM Lifecycle States

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    
    Uninitialized --> Starting: start_vm()
    Starting --> Running: VM boots<br/>Services start
    
    Running --> Suspended: stop_vm(suspend=True)
    Suspended --> Running: start_vm()
    
    Running --> PoweredOff: stop_vm()
    PoweredOff --> Starting: start_vm()
    
    Running --> Reverting: revert_to_snapshot()
    Reverting --> Running: Snapshot restored<br/>Services restart
    
    PoweredOff --> [*]: cleanup()
    Running --> [*]: cleanup()
    
    note right of Running
        HTTP Server :5000 active
        VNC Server :5910 active
        Chrome CDP :9222 active
    end note
    
    note right of Reverting
        Restores VM to clean state
        Preserves VM configuration
        Network state reset
    end note
```

### Provider Lifecycle Operations

**Initialization Phase** (during `DesktopEnv.reset()`):
1. Provider validates configuration parameters
2. VM instance is identified or created
3. Network configuration is applied
4. VM is started if not already running
5. Connection to HTTP server is established
6. Services are verified (HTTP :5000, VNC :5910, Chrome :9222)

**Snapshot Reversion** (during `DesktopEnv.reset()` with existing VM):
1. Provider issues snapshot revert command
2. VM state is restored to named snapshot (default: `"init_state"`)
3. All services restart automatically
4. Network connectivity is re-established
5. Environment waits for services to become available

**Cleanup Phase** (during `DesktopEnv.close()`):
1. Running tasks are terminated
2. VM is optionally stopped based on configuration
3. Temporary resources are released
4. Provider connections are closed

**Sources**:
- [OSWorld-main/desktop_env/desktop_env.py]()

---

## Network and Service Configuration

All VM providers must ensure that the VM instance has the following network services properly configured and accessible:

### Required Services

| Service | Port | Purpose | Provider Responsibility |
|---------|------|---------|------------------------|
| HTTP Server | 5000 | Command execution via REST API | Must start automatically on VM boot |
| VNC Server | 5910 | Remote display access for monitoring | Must be configured during VM setup |
| Chrome CDP | 9222 | Browser automation and inspection | Started by browser with remote debugging flags |

### Network Configuration Methods

**VMware/VirtualBox:**
- Uses bridged or NAT networking
- Provider configures VM network adapter
- Services accessible via VM IP address
- Requires `vmrun` or `VBoxManage` to query IP

**Docker:**
- Uses port mapping from container to host
- `-p 5000:5000 -p 5910:5910 -p 9222:9222`
- Services accessible via localhost
- Simplified network configuration

**AWS:**
- Uses VPC subnet configuration
- Security group rules allow required ports
- Services accessible via EC2 instance public/private IP
- Provider manages security group configuration

**Sources**:
- [OSWorld-main/README.md:43-103]()
- [OSWorld-main/PROXY_GUIDELINE.md]()

---

## Snapshot Management

Snapshots are critical for maintaining reproducible environments across task executions. Each provider implements snapshot management differently but provides consistent behavior:

### Snapshot Operations by Provider

**VMware** ([desktop_env/providers/vmware/]()):
- Uses `vmrun snapshot` and `vmrun revertToSnapshot`
- Snapshots stored in VM directory as `.vmsd` files
- Default snapshot name: `"init_state"`
- Fast snapshot reversion (seconds)

**VirtualBox** ([desktop_env/providers/virtualbox/]()):
- Uses `VBoxManage snapshot`
- Snapshots stored in VM folder
- Supports snapshot hierarchies
- Reversion time varies by snapshot size

**Docker** ([desktop_env/providers/docker/]()):
- No traditional snapshots
- Uses container restart from base image
- State persistence through volume mounts if needed
- Fast container recreation

**AWS** ([desktop_env/providers/aws/]()):
- Uses pre-configured AMIs as "snapshots"
- New instances launched from AMI
- Slower initialization (minutes)
- Ideal for parallel execution

### Snapshot Best Practices

1. **Initial State Setup**: Create the `"init_state"` snapshot with:
   - All required applications installed
   - Services configured to start on boot
   - Clean browser state with empty history
   - No user data or preferences

2. **Task-Specific Setup**: After reverting to `"init_state"`:
   - `SetupController` downloads task-specific files
   - Configures proxy if needed
   - Performs application-specific initialization
   - Does not modify the snapshot itself

3. **Snapshot Naming**: 
   - Use consistent naming across providers
   - Default: `"init_state"`
   - Configurable via `snapshot_name` parameter

**Sources**:
- [OSWorld-main/desktop_env/controllers/setup.py]()
- [OSWorld-main/desktop_env/desktop_env.py]()

---

## Provider Configuration in Code

The provider selection and configuration occurs during `DesktopEnv` initialization. The following code pattern is used across all execution scripts:

### Basic Provider Configuration

```python
# Example from run.py
env = DesktopEnv(
    provider_name="vmware",  # or "virtualbox", "docker", "aws"
    path_to_vm="Ubuntu/Ubuntu.vmx",  # VMware/VirtualBox only
    snapshot_name="init_state",
    headless=True,
    cache_dir="./cache",
    client_password="password"
)
```

### Provider-Specific Configuration Examples

**VMware Configuration:**
```python
env = DesktopEnv(
    provider_name="vmware",
    path_to_vm="/path/to/Ubuntu.vmx",
    snapshot_name="init_state",
    headless=False,  # Show GUI
    client_password="password"
)
```

**Docker Configuration:**
```python
env = DesktopEnv(
    provider_name="docker",
    os_type="Ubuntu",  # or "Windows"
    headless=True,  # Always true for Docker
    client_password="password"
)
```

**AWS Configuration:**
```python
env = DesktopEnv(
    provider_name="aws",
    aws_access_key_id="AKIA...",
    aws_secret_access_key="...",
    aws_ami_id="ami-...",
    aws_subnet_id="subnet-...",
    aws_security_group="sg-...",
    client_password="osworld-public-evaluation"
)
```

**Sources**:
- [OSWorld-main/run.py]()
- [OSWorld-main/run_multienv.py]()
- [OSWorld-main/desktop_env/desktop_env.py]()

---

## Multi-Environment Parallel Execution

Providers support parallel execution with varying capabilities. The `run_multienv.py` script manages multiple `DesktopEnv` instances simultaneously:

### Parallelization Support

```mermaid
graph TB
    MainScript["run_multienv.py<br/>num_envs parameter"]
    
    subgraph "Provider Parallelization"
        VMwarePar["VMware: Limited<br/>Host resource constraints"]
        VBoxPar["VirtualBox: Limited<br/>Host resource constraints"]
        DockerPar["Docker: Good<br/>Container isolation"]
        AWSPar["AWS: Excellent<br/>Independent instances"]
    end
    
    subgraph "Environment Instances"
        Env1["DesktopEnv[0]<br/>VM Instance 1"]
        Env2["DesktopEnv[1]<br/>VM Instance 2"]
        EnvN["DesktopEnv[N]<br/>VM Instance N"]
    end
    
    MainScript -->|Spawns| VMwarePar
    MainScript -->|Spawns| VBoxPar
    MainScript -->|Spawns| DockerPar
    MainScript -->|Spawns| AWSPar
    
    VMwarePar -->|Creates| Env1
    DockerPar -->|Creates| Env2
    AWSPar -->|Creates| EnvN
    
    Env1 -->|"Executes<br/>different tasks"| TaskQueue["Task Queue"]
    Env2 -->|"Executes<br/>different tasks"| TaskQueue
    EnvN -->|"Executes<br/>different tasks"| TaskQueue
```

### Parallel Execution Considerations

**VMware/VirtualBox:**
- Each environment requires a separate VM file
- Resource intensive (CPU, memory, disk)
- Typically limited to 2-4 parallel environments
- Same host machine required

**Docker:**
- Each environment is an isolated container
- Lighter resource usage than full VMs
- Can run 10+ parallel environments on a server
- Automatic cleanup of stopped containers

**AWS:**
- Each environment is a separate EC2 instance
- Virtually unlimited parallelization
- Requires proper IAM permissions
- Higher cost but fastest total execution time
- Host-Client architecture with task distribution

**Sources**:
- [OSWorld-main/run_multienv.py]()
- [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md]()
- [OSWorld-main/README.md:98-101]()

---

## Error Handling and Debugging

Each provider implements error handling for common failure scenarios:

### Common Provider Errors

| Error Type | VMware/VBox | Docker | AWS | Recovery |
|------------|-------------|--------|-----|----------|
| VM not found | Invalid path | Image pull failure | Invalid AMI ID | Verify configuration |
| VM already running | vmrun error | Container exists | Instance running | Use existing or stop first |
| Network failure | IP not found | Port conflict | Security group | Check network settings |
| Snapshot missing | Snapshot not found | N/A | Invalid AMI | Create snapshot |
| Service timeout | HTTP server down | Container not ready | Instance initializing | Increase timeout |
| Permission denied | File permissions | Docker daemon | IAM policy | Fix permissions |

### Debugging Provider Issues

**Check Provider Status:**
```bash
# VMware
vmrun list

# VirtualBox
VBoxManage list runningvms

# Docker
docker ps

# AWS
aws ec2 describe-instances --instance-ids i-xxxxx
```

**Verify Service Availability:**
- HTTP Server: `curl http://<vm-ip>:5000/health`
- VNC: Connect with VNC client to `<vm-ip>:5910`
- Chrome: `curl http://<vm-ip>:9222/json`

**Common Solutions:**
1. Verify VM/container is running
2. Check network connectivity
3. Ensure services started automatically
4. Review VM/container logs
5. Verify snapshot exists (VMware/VBox)
6. Check security group rules (AWS)

**Sources**:
- [OSWorld-main/README.md:68-72]()
- [OSWorld-main/README.md:95]()

---

## Provider Extension

OSWorld's provider system is designed for extensibility. Adding a new provider requires implementing the common provider interface and handling provider-specific virtualization APIs.

### Adding a New Provider

**Required Steps:**
1. Create provider directory: `desktop_env/providers/<new_provider>/`
2. Implement provider class with required methods
3. Add provider selection logic to `DesktopEnv`
4. Document configuration requirements
5. Add tests for provider operations
6. Update README with setup instructions

**Provider Implementation Requirements:**
- VM lifecycle management (start, stop, revert)
- Network configuration and IP resolution
- Service availability verification
- Snapshot/state management
- Error handling and cleanup

**Current Extension Work:**
The OSWorld team is actively working on supporting additional providers as mentioned in [OSWorld-main/README.md:102-103]():
- Azure support
- Additional cloud platforms
- Container orchestration systems (k8s)

**Sources**:
- [OSWorld-main/README.md:39]()
- [OSWorld-main/README.md:102-103]()

---

## Summary

VM providers are the foundation of OSWorld's cross-platform compatibility. By abstracting virtualization platform differences behind a common interface, OSWorld enables researchers to:

- Develop agents locally using VMware or VirtualBox
- Test at scale using Docker on virtualized servers
- Evaluate in production using AWS with massive parallelization
- Switch providers without changing agent code

For detailed setup instructions for each provider, see the respective child pages ([6.1](#6.1) through [6.4](#6.4)).

**Sources**:
- [OSWorld-main/README.md:1-231]()
- [OSWorld-main/desktop_env/desktop_env.py]()

---

# Page: VMware Workstation Pro

# VMware Workstation Pro

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/README.md](OSWorld-main/README.md)
- [OSWorld-main/desktop_env/desktop_env.py](OSWorld-main/desktop_env/desktop_env.py)

</details>



## Purpose and Scope

This page documents the VMware Workstation Pro provider for OSWorld, which enables desktop automation tasks to run on virtual machines managed by VMware's desktop virtualization platform. VMware is the default and recommended provider for **bare metal machines** (desktops, laptops, non-virtualized servers) and offers robust snapshot management, reliable VM control, and native graphical performance.

For **virtualized server environments**, see [Docker with KVM](#6.3). For **large-scale cloud evaluations**, see [AWS Host-Client Architecture](#6.4). For an alternative desktop provider, see [VirtualBox](#6.2).

**Sources**: [OSWorld-main/README.md:43-76]()

---

## Architecture Overview

The VMware provider integrates with OSWorld through the provider abstraction layer, enabling DesktopEnv to control virtual machines via the `vmrun` command-line interface. This architecture allows OSWorld to remain provider-agnostic while leveraging VMware's snapshot and VM management capabilities.

### VMware in OSWorld Architecture

```mermaid
graph TB
    subgraph "DesktopEnv Layer"
        DesktopEnv["DesktopEnv<br/>(desktop_env.py)"]
    end
    
    subgraph "Provider Abstraction"
        CreateProvider["create_vm_manager_and_provider()"]
        VMManager["VM Manager<br/>VM Path Registry"]
        VMwareProvider["VMware Provider<br/>vmrun CLI Wrapper"]
    end
    
    subgraph "VMware Layer"
        VMrunCLI["vmrun Command<br/>-T ws"]
        VMwareWS["VMware Workstation Pro"]
    end
    
    subgraph "Virtual Machine"
        VMXFile[".vmx Configuration"]
        VMInstance["VM Instance<br/>Ubuntu/Windows"]
        Snapshot["Snapshots<br/>(init_state)"]
    end
    
    subgraph "VM Services"
        HTTPServer["HTTP Server :5000"]
        ChromeDebug["Chrome CDP :9222"]
        VNCServer["VNC :8006"]
    end
    
    DesktopEnv -->|"provider_name='vmware'"| CreateProvider
    CreateProvider -->|Initializes| VMManager
    CreateProvider -->|Initializes| VMwareProvider
    
    VMwareProvider -->|Executes| VMrunCLI
    VMrunCLI -->|Controls| VMwareWS
    VMwareWS -->|Manages| VMXFile
    VMwareWS -->|Hosts| VMInstance
    VMwareWS -->|Manages| Snapshot
    
    VMInstance -->|Runs| HTTPServer
    VMInstance -->|Runs| ChromeDebug
    VMInstance -->|Runs| VNCServer
    
    DesktopEnv -->|"get_ip_address()"| VMwareProvider
    DesktopEnv -->|"start_emulator()"| VMwareProvider
    DesktopEnv -->|"revert_to_snapshot()"| VMwareProvider
```

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:99-154](), [OSWorld-main/README.md:43-76]()

---

## Installation and Configuration

### Prerequisites

VMware Workstation Pro requires a valid license for commercial use, though evaluation versions are available. For Apple Silicon Macs, VMware Fusion is required instead of Workstation Pro.

### Installation Steps

1. **Download and Install VMware**
   - **Linux/Windows**: [VMware Workstation Pro](https://www.vmware.com/products/workstation-pro/workstation-pro-evaluation.html)
   - **macOS (Apple Silicon)**: [VMware Fusion](https://support.broadcom.com/group/ecx/productdownloads?subfamily=VMware+Fusion)

2. **Configure vmrun Command**

   The `vmrun` command-line tool must be accessible in your system's PATH. For detailed installation instructions specific to your platform, refer to the VMware installation guide.

3. **Verify Installation**

   Test that `vmrun` is properly configured:
   ```bash
   vmrun -T ws list
   ```
   
   Successful output shows currently running virtual machines (may be empty if none are running).

### OSWorld Integration

After installing VMware, OSWorld's setup script will automatically download and configure the necessary virtual machine images:

```bash
# Clone and setup OSWorld
git clone https://github.com/xlang-ai/OSWorld
cd OSWorld
pip install -r requirements.txt

# VMware is the default provider - no additional configuration needed
# The VM will be automatically downloaded on first use
```

**Sources**: [OSWorld-main/README.md:67-75]()

---

## VMware Provider Implementation

### Provider Initialization

The VMware provider is created through the `create_vm_manager_and_provider()` factory function, which instantiates both the VM manager (for path registry) and the VMware-specific provider implementation.

```mermaid
graph LR
    subgraph "Initialization Flow"
        Init["DesktopEnv.__init__()"]
        Factory["create_vm_manager_and_provider()"]
        Manager["VM Manager Instance"]
        Provider["VMware Provider Instance"]
    end
    
    subgraph "Configuration"
        ProviderName["provider_name='vmware'"]
        Region["region=None"]
        UseProxy["use_proxy=False"]
        PathToVM["path_to_vm or auto-detect"]
    end
    
    Init -->|"Line 154"| Factory
    Factory -->|"Returns tuple"| Manager
    Factory -->|"Returns tuple"| Provider
    
    ProviderName --> Factory
    Region --> Factory
    UseProxy --> Factory
    
    Manager -->|"get_vm_path()"| PathToVM
```

The initialization occurs at [desktop_env/desktop_env.py:154]():

```python
self.manager, self.provider = create_vm_manager_and_provider(
    provider_name, region, use_proxy=False
)
```

### Provider State Management

VMware VMs are tracked as **always used** because they persist state between runs, unlike cloud providers that start fresh:

| Provider Type | Initial State | Reason |
|--------------|---------------|---------|
| `vmware`, `virtualbox` | `is_environment_used = True` | Emulator starts from dirty state |
| `docker`, `aws`, `gcp`, `azure` | `is_environment_used = False` | Emulator starts from clean state |

This distinction is implemented at [desktop_env/desktop_env.py:161-166]():

```python
if self.provider_name in {"docker", "aws", "gcp", "azure", "aliyun", "volcengine"}:
    self.is_environment_used = False
elif self.provider_name in {"vmware", "virtualbox"}:
    self.is_environment_used = True
```

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:99-166]()

---

## VM Lifecycle Management

### Start, Stop, and Snapshot Operations

The VMware provider implements core lifecycle operations through the `vmrun` CLI. DesktopEnv delegates these operations to the provider interface.

```mermaid
sequenceDiagram
    participant DE as DesktopEnv
    participant Prov as VMwareProvider
    participant vmrun as vmrun CLI
    participant VM as VMware VM
    
    Note over DE,VM: Environment Initialization
    DE->>Prov: start_emulator(path_to_vm, headless, os_type)
    Prov->>vmrun: vmrun -T ws start path/to/vm.vmx [nogui]
    vmrun->>VM: Power on VM
    VM-->>vmrun: VM started
    Prov->>vmrun: vmrun -T ws getGuestIPAddress path/to/vm.vmx
    vmrun-->>Prov: VM IP address
    Prov-->>DE: VM running at IP
    
    Note over DE,VM: Task Reset
    DE->>Prov: revert_to_snapshot(path_to_vm, "init_state")
    Prov->>vmrun: vmrun -T ws revertToSnapshot path/to/vm.vmx "init_state"
    vmrun->>VM: Revert to snapshot
    VM-->>vmrun: Snapshot restored
    Prov-->>DE: path_to_vm (unchanged for VMware)
    
    Note over DE,VM: Environment Cleanup
    DE->>Prov: stop_emulator(path_to_vm)
    Prov->>vmrun: vmrun -T ws stop path/to/vm.vmx
    vmrun->>VM: Power off VM
    VM-->>vmrun: VM stopped
```

### Key Lifecycle Methods

The provider interface defines three primary operations called by DesktopEnv:

| Method | Called From | Purpose |
|--------|-------------|---------|
| `start_emulator(path_to_vm, headless, os_type)` | [desktop_env.py:201]() | Power on the VM, optionally in headless mode |
| `get_ip_address(path_to_vm)` | [desktop_env.py:204]() | Retrieve VM's IP address for controller connection |
| `revert_to_snapshot(path_to_vm, snapshot_name)` | [desktop_env.py:225]() | Restore VM to a clean state snapshot |
| `stop_emulator(path_to_vm)` | [desktop_env.py:240]() | Power off the VM |
| `save_state(path_to_vm, snapshot_name)` | [desktop_env.py:236]() | Save current VM state to a named snapshot |

### Headless Mode

The `headless` parameter controls whether the VM GUI is displayed:
- `headless=False`: VMware displays the VM window (default for development)
- `headless=True`: VM runs without GUI (`nogui` flag passed to `vmrun`)

Headless mode is commonly used for automated evaluations and parallel execution scenarios.

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:198-240]()

---

## Path Management and VM Discovery

### VM Path Resolution

VMware requires the absolute path to a `.vmx` configuration file. OSWorld provides flexible path resolution:

```mermaid
graph TD
    PathInput["Path Input"]
    Explicit["Explicit path_to_vm provided?"]
    Expand["os.path.abspath()<br/>os.path.expandvars()<br/>os.path.expanduser()"]
    AutoDetect["manager.get_vm_path()"]
    PathResolved["Resolved .vmx path"]
    
    PathInput --> Explicit
    Explicit -->|Yes| Expand
    Explicit -->|No| AutoDetect
    Expand --> PathResolved
    AutoDetect --> PathResolved
    
    AutoDetect -.->|Parameters| OSType["os_type='Ubuntu'/'Windows'"]
    AutoDetect -.->|Parameters| Region["region (unused for VMware)"]
    AutoDetect -.->|Parameters| ScreenSize["screen_size=(1920, 1080)"]
```

Path resolution logic at [desktop_env/desktop_env.py:169-173]():

```python
if path_to_vm:
    self.path_to_vm = os.path.abspath(os.path.expandvars(os.path.expanduser(path_to_vm))) \
        if provider_name in {"vmware", "virtualbox"} else path_to_vm
else:
    self.path_to_vm = self.manager.get_vm_path(os_type=self.os_type, region=region, screen_size=(self.screen_width, self.screen_height))
```

### VM File Structure

A typical VMware VM consists of:
- **`.vmx` file**: VM configuration (hardware, network, snapshots)
- **`.vmdk` files**: Virtual disk files containing OS and data
- **`.vmsd` file**: Snapshot metadata
- **`.vmss` files**: Suspended state snapshots
- **`.nvram` file**: BIOS/UEFI settings

OSWorld references only the `.vmx` file; VMware handles the other files automatically.

### Usage Examples

```python
# Example 1: Auto-detect VM path (recommended)
env = DesktopEnv(
    provider_name="vmware",
    os_type="Ubuntu",
    headless=True
)

# Example 2: Explicit path
env = DesktopEnv(
    provider_name="vmware",
    path_to_vm="/home/user/VMs/Ubuntu/Ubuntu.vmx",
    headless=False
)

# Example 3: With environment variables
# export VM_PATH="$HOME/vmware/Ubuntu/Ubuntu.vmx"
env = DesktopEnv(
    provider_name="vmware",
    path_to_vm="$VM_PATH"
)
```

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:169-173](), [OSWorld-main/README.md:110-153]()

---

## Network Configuration

### IP Address Detection

After starting a VM, the VMware provider queries the guest OS IP address using `vmrun getGuestIPAddress`. This IP is used to establish HTTP connections to the VM's internal services.

```mermaid
graph TB
    subgraph "Network Detection Flow"
        Start["provider.start_emulator()"]
        GetIP["provider.get_ip_address()"]
        ParseIP["Parse IP:Port"]
        ControllerInit["Initialize Controllers"]
    end
    
    subgraph "VM Network Services"
        IP["VM IP Address<br/>(e.g., 192.168.x.x)"]
        ServerPort["HTTP Server<br/>:5000"]
        ChromePort["Chrome CDP<br/>:9222"]
        VNCPort["VNC Server<br/>:8006"]
        VLCPort["VLC HTTP<br/>:8080"]
    end
    
    Start -->|"Line 201"| GetIP
    GetIP -->|"vmrun getGuestIPAddress"| IP
    GetIP -->|"Line 204"| ParseIP
    ParseIP -->|Default ports| ServerPort
    ParseIP -->|Default ports| ChromePort
    ParseIP -->|Default ports| VNCPort
    ParseIP -->|Default ports| VLCPort
    ParseIP -->|"Line 212-213"| ControllerInit
```

Network initialization at [desktop_env/desktop_env.py:204-213]():

```python
vm_ip_ports = self.provider.get_ip_address(self.path_to_vm).split(':')
self.vm_ip = vm_ip_ports[0]
# Get the ports from the virtual machine (for Docker provider only)
if len(vm_ip_ports) > 1:
    self.server_port = int(vm_ip_ports[1])
    self.chromium_port = int(vm_ip_ports[2])
    self.vnc_port = int(vm_ip_ports[3])
    self.vlc_port = int(vm_ip_ports[4])
self.controller = PythonController(vm_ip=self.vm_ip, server_port=self.server_port)
self.setup_controller = SetupController(vm_ip=self.vm_ip, server_port=self.server_port, chromium_port=self.chromium_port, vlc_port=self.vlc_port, cache_dir=self.cache_dir_base, client_password=self.client_password, screen_width=self.screen_width, screen_height=self.screen_height)
```

### Default Ports

| Service | Port | Purpose |
|---------|------|---------|
| HTTP Server | 5000 | Python command execution, file operations |
| Chrome DevTools Protocol | 9222 | Browser automation and inspection |
| VNC Server | 8006 | Remote desktop viewing |
| VLC HTTP Interface | 8080 | Media player control |

**Note**: Unlike the Docker provider which dynamically assigns ports, VMware uses fixed port numbers inside the guest OS.

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:147-213]()

---

## Snapshot Management

### Snapshot Workflow

Snapshots enable OSWorld to reset VMs to clean states between tasks, ensuring task isolation and reproducibility.

```mermaid
graph TB
    subgraph "Snapshot States"
        InitState["init_state Snapshot<br/>(Clean OS + Prerequisites)"]
        DirtyState["Current VM State<br/>(After Task Execution)"]
        CustomState["Custom Snapshot<br/>(Optional)"]
    end
    
    subgraph "Snapshot Operations"
        Revert["revert_to_snapshot()"]
        Save["save_state()"]
    end
    
    subgraph "Task Lifecycle"
        Reset["env.reset(task_config)"]
        Step["env.step(action)"]
        Evaluate["env.evaluate()"]
    end
    
    DirtyState -->|"Line 269"| Revert
    Revert -->|Restore| InitState
    InitState -->|Power on| DirtyState
    
    DirtyState -->|Optional| Save
    Save -->|Create| CustomState
    
    Reset -->|Triggers if used| Revert
    Step -->|Marks as used| DirtyState
    Evaluate -->|Marks as used| DirtyState
```

### Snapshot Optimization

OSWorld optimizes snapshot operations by tracking environment usage:

```python
# Environment usage tracking (desktop_env.py:161-166, 268-276)
if self.is_environment_used:
    logger.info("Environment has been used, reverting to snapshot {}...".format(self.snapshot_name))
    self._revert_to_snapshot()
    self._start_emulator()
    self.is_environment_used = False
else:
    logger.info("Environment is clean, skipping snapshot revert (provider: {}).".format(self.provider_name))
```

This optimization is particularly important for VMware, which has slower snapshot operations compared to cloud providers. However, since VMware VMs always start with `is_environment_used = True`, the first `reset()` will always trigger a snapshot revert.

### Snapshot Requirements

VMware VMs must have at least one snapshot named `init_state` (configurable via `snapshot_name` parameter). This snapshot should contain:
- Clean OS installation (Ubuntu 22.04 or Windows)
- OSWorld server components installed and configured
- Chrome browser with remote debugging enabled
- VNC server configured
- Any prerequisite software for tasks

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:104, 222-276]()

---

## Configuration Parameters

### DesktopEnv VMware Parameters

When initializing DesktopEnv with VMware as the provider:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `provider_name` | `str` | `"vmware"` | Must be `"vmware"` to use this provider |
| `path_to_vm` | `str` | `None` | Path to `.vmx` file; auto-detected if not provided |
| `snapshot_name` | `str` | `"init_state"` | Name of snapshot to revert to on reset |
| `headless` | `bool` | `False` | Whether to run VM without GUI |
| `os_type` | `str` | `"Ubuntu"` | OS type: `"Ubuntu"` or `"Windows"` |
| `region` | `str` | `None` | Unused for VMware (used by cloud providers) |
| `screen_size` | `tuple` | `(1920, 1080)` | VM screen resolution |
| `client_password` | `str` | `"password"` | VM user password for sudo operations |

### Configuration Example

```python
from desktop_env.desktop_env import DesktopEnv

# Comprehensive VMware configuration
env = DesktopEnv(
    provider_name="vmware",
    path_to_vm="~/VMs/Ubuntu/Ubuntu.vmx",
    snapshot_name="init_state",
    action_space="pyautogui",
    cache_dir="./cache",
    screen_size=(1920, 1080),
    headless=True,
    require_a11y_tree=True,
    require_terminal=False,
    os_type="Ubuntu",
    enable_proxy=False,
    client_password="password"
)

# Reset to a task
task_config = {
    "id": "task_001",
    "instruction": "Open Firefox and navigate to example.com",
    "config": [],
    "evaluator": {"func": "chrome_history", ...}
}
obs = env.reset(task_config)

# Execute actions
obs, reward, done, info = env.step("pyautogui.click(100, 200)")

# Clean up
env.close()
```

**Sources**: [OSWorld-main/desktop_env/desktop_env.py:99-141](), [OSWorld-main/README.md:141-153]()

---

## Parallel Execution

### Multi-Environment Support

VMware supports running multiple VM instances in parallel, enabling faster benchmark evaluation. Each instance operates independently with its own VM path and process.

```mermaid
graph TB
    subgraph "Multi-Environment Orchestration"
        RunMultienv["run_multienv.py<br/>--num_envs 10"]
        ProcessPool["Process Pool"]
    end
    
    subgraph "Environment 1"
        Env1["DesktopEnv<br/>provider=vmware"]
        VM1["Ubuntu1.vmx"]
        Tasks1["Task Subset 1"]
    end
    
    subgraph "Environment 2"
        Env2["DesktopEnv<br/>provider=vmware"]
        VM2["Ubuntu2.vmx"]
        Tasks2["Task Subset 2"]
    end
    
    subgraph "Environment N"
        EnvN["DesktopEnv<br/>provider=vmware"]
        VMN["UbuntuN.vmx"]
        TasksN["Task Subset N"]
    end
    
    RunMultienv -->|Spawn| ProcessPool
    ProcessPool -->|Process 1| Env1
    ProcessPool -->|Process 2| Env2
    ProcessPool -->|Process N| EnvN
    
    Env1 --> VM1
    Env2 --> VM2
    EnvN --> VMN
    
    Tasks1 --> Env1
    Tasks2 --> Env2
    TasksN --> EnvN
```

### Running Parallel Evaluations

```bash
# Parallel execution with VMware (10 environments)
python run_multienv.py \
    --provider_name vmware \
    --headless \
    --observation_type screenshot \
    --model gpt-4o \
    --max_steps 15 \
    --num_envs 10 \
    --client_password password
```

**Note**: Each parallel environment requires its own VM copy with unique `.vmx` file. Ensure sufficient disk space and system resources (RAM, CPU cores) for the desired number of parallel instances.

**Sources**: [OSWorld-main/README.md:155-166]()

---

## Limitations and Considerations

### Platform Limitations

| Limitation | Impact | Workaround |
|------------|--------|------------|
| **License Required** | VMware Workstation Pro requires purchase for commercial use | Use evaluation version for testing; consider VirtualBox for open-source alternative |
| **macOS Compatibility** | Apple Silicon requires VMware Fusion, not Workstation Pro | Install VMware Fusion on Apple Silicon Macs |
| **Resource Intensive** | Each VM requires significant RAM (4GB+) and disk space (20GB+) | Limit parallel instances based on available resources |
| **Snapshot Speed** | Snapshot operations slower than cloud providers | Optimize by minimizing unnecessary resets |
| **Fixed IP Assignment** | VM IP address may change after snapshot revert | OSWorld handles this automatically via `get_ip_address()` |

### Performance Considerations

1. **Headless Mode**: Using `headless=True` reduces GPU overhead but may affect applications requiring GPU acceleration
2. **Disk I/O**: Snapshot operations involve significant disk I/O; use SSD storage for better performance
3. **Memory Allocation**: Configure VMs with appropriate memory in `.vmx` file (4GB minimum, 8GB recommended)
4. **CPU Cores**: Allocate 2+ CPU cores per VM for responsive performance

### Best Practices

- **Snapshot Hygiene**: Maintain clean `init_state` snapshots; avoid accumulating unnecessary snapshots
- **VM Naming**: Use descriptive VM names when running parallel instances (e.g., `Ubuntu_1.vmx`, `Ubuntu_2.vmx`)
- **Network Configuration**: Ensure VMware network adapters (VMnet) are properly configured for internet access
- **Proxy Support**: Enable `enable_proxy=True` and configure proxy settings if tasks require specific network configurations
- **Monitoring**: Use VNC port (8006) to visually monitor VM execution when debugging

**Sources**: [OSWorld-main/README.md:73, 86](), [OSWorld-main/desktop_env/desktop_env.py:161-166]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `vmrun: command not found` | VMware installation incomplete or PATH not configured | Verify VMware installation; add vmrun to system PATH |
| `Error: The virtual machine is not found` | Incorrect `.vmx` path | Check path with `ls -l path/to/vm.vmx`; use absolute paths |
| `Snapshot 'init_state' not found` | VM missing required snapshot | Create snapshot in VMware GUI or specify existing snapshot name |
| `Cannot connect to VM` | VM networking issue or services not running | Check VM network adapter; verify HTTP server running on port 5000 |
| `VM hangs during startup` | Insufficient resources or corrupt VM state | Increase VM memory allocation; delete and restore from clean backup |

### Verification Commands

```bash
# Check vmrun is accessible
vmrun -T ws list

# Verify VM path exists
ls -l ~/VMs/Ubuntu/Ubuntu.vmx

# List available snapshots
vmrun -T ws listSnapshots ~/VMs/Ubuntu/Ubuntu.vmx

# Test VM start manually
vmrun -T ws start ~/VMs/Ubuntu/Ubuntu.vmx nogui

# Get VM IP address
vmrun -T ws getGuestIPAddress ~/VMs/Ubuntu/Ubuntu.vmx

# Stop VM manually
vmrun -T ws stop ~/VMs/Ubuntu/Ubuntu.vmx
```

**Sources**: [OSWorld-main/README.md:68-72]()

---

# Page: VirtualBox

# VirtualBox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/README.md](OSWorld-main/README.md)

</details>



## Purpose and Scope

This document describes the VirtualBox provider implementation for OSWorld, which enables running desktop automation tasks using VirtualBox as the virtualization platform. VirtualBox serves as an alternative to VMware Workstation Pro for users who prefer open-source solutions or do not have VMware licenses.

For information about other VM providers, see [VMware Workstation Pro](#6.1), [Docker with KVM](#6.3), and [AWS Host-Client Architecture](#6.4). For general VM provider configuration, see [VM Provider Configuration](#2.2).

**Note**: While VirtualBox is supported, it has limitations compared to VMware, including reduced support for parallelism and limited macOS compatibility on Apple Silicon chips.

---

## Overview

VirtualBox is an open-source virtualization platform that OSWorld supports as a bare metal provider for desktop and laptop deployments. The VirtualBox provider implementation uses the `VBoxManage` command-line interface to control virtual machine lifecycle operations.

### Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Platform Type** | Bare Metal Provider |
| **License** | Open Source (GPL) |
| **Command Interface** | `VBoxManage` CLI |
| **Deployment Target** | Desktop, Laptop, Bare Metal Machines |
| **OS Support** | Ubuntu 22.04 (primary), Windows (limited) |
| **Parallelism** | Limited compared to VMware |
| **Apple Silicon** | Not well-supported for macOS VMs |

**Sources**: [OSWorld-main/README.md:43-73]()

---

## Installation and Prerequisites

### VirtualBox Installation

VirtualBox must be installed and properly configured on the host system before using it as an OSWorld provider.

#### Installation Steps

1. **Download VirtualBox**: Obtain the latest version of VirtualBox from the official website for your operating system.

2. **Verify Installation**: After installation, verify that the `VBoxManage` command is accessible from the command line:

```bash
VBoxManage --version
```

A successful installation will display the VirtualBox version number.

3. **List Virtual Machines**: Verify that VirtualBox can enumerate VMs:

```bash
VBoxManage list vms
```

This command should list all registered virtual machines without errors.

### System Requirements

| Requirement | Specification |
|------------|---------------|
| **VirtualBox Version** | Latest stable version recommended |
| **Host OS** | Windows, Linux, macOS (x86_64) |
| **Python Version** | >= 3.10 |
| **VBoxManage CLI** | Must be in system PATH |
| **VM Image** | Ubuntu 22.04 OVA or VMX format |

**Sources**: [OSWorld-main/README.md:67-73]()

---

## Provider Architecture

### VirtualBox Provider Structure

```mermaid
graph TB
    subgraph "OSWorld Core"
        DesktopEnv["DesktopEnv<br/>desktop_env.py"]
        ProviderManager["Provider Manager"]
    end
    
    subgraph "VirtualBox Provider Implementation"
        VBoxProvider["VirtualBox Provider Class"]
        VBoxManageCLI["VBoxManage CLI Wrapper"]
        VMLifecycle["VM Lifecycle Methods"]
        SnapshotMgmt["Snapshot Management"]
    end
    
    subgraph "VBoxManage Operations"
        StartVM["startvm<br/>--type headless"]
        ControlVM["controlvm<br/>poweroff/reset"]
        Snapshot["snapshot<br/>restore"]
        ListVMs["list vms/runningvms"]
    end
    
    subgraph "VM Instance"
        VBoxVM["VirtualBox VM"]
        HTTPServer["HTTP Server :5000"]
        VNCServer["VNC Server :5910"]
        ChromeCDP["Chrome CDP :9222"]
    end
    
    DesktopEnv -->|Initializes| ProviderManager
    ProviderManager -->|provider_name='virtualbox'| VBoxProvider
    
    VBoxProvider -->|Implements| VMLifecycle
    VBoxProvider -->|Uses| VBoxManageCLI
    VBoxProvider -->|Manages| SnapshotMgmt
    
    VBoxManageCLI -->|Executes| StartVM
    VBoxManageCLI -->|Executes| ControlVM
    VBoxManageCLI -->|Executes| Snapshot
    VBoxManageCLI -->|Executes| ListVMs
    
    StartVM -->|Launches| VBoxVM
    ControlVM -->|Controls| VBoxVM
    Snapshot -->|Restores| VBoxVM
    
    VBoxVM -->|Runs| HTTPServer
    VBoxVM -->|Runs| VNCServer
    VBoxVM -->|Runs| ChromeCDP
```

**Sources**: [OSWorld-main/README.md:43-76](), Architecture diagrams (Diagram 1, Diagram 3)

### Provider API Implementation

The VirtualBox provider implements the standard provider interface that all OSWorld VM providers must support:

```mermaid
graph LR
    subgraph "Standard Provider Interface"
        StartMethod["start()<br/>Launch VM"]
        StopMethod["stop()<br/>Shutdown VM"]
        RevertMethod["revert_snapshot()<br/>Restore to snapshot"]
        GetStatusMethod["get_status()<br/>Query VM state"]
    end
    
    subgraph "VirtualBox Implementation"
        VBoxStart["VBoxManage startvm"]
        VBoxStop["VBoxManage controlvm poweroff"]
        VBoxRevert["VBoxManage snapshot restore"]
        VBoxList["VBoxManage list runningvms"]
    end
    
    StartMethod -->|Calls| VBoxStart
    StopMethod -->|Calls| VBoxStop
    RevertMethod -->|Calls| VBoxRevert
    GetStatusMethod -->|Calls| VBoxList
```

**Sources**: Architecture diagrams (Diagram 1, Diagram 3)

---

## Configuration

### Provider Selection

To use VirtualBox as the VM provider, specify `virtualbox` as the `provider_name` when initializing `DesktopEnv` or running execution scripts.

#### Configuration Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `provider_name` | string | Provider identifier | N/A (required) |
| `path_to_vm` | string | Path to VM configuration file (.vbox or .ovf) | N/A (required) |
| `snapshot_name` | string | Name of snapshot to revert to | `"init_state"` |
| `headless` | boolean | Run VM without GUI | `False` |
| `client_password` | string | VM user password | `"password"` |

### VM Path Formats

VirtualBox accepts multiple VM path formats:

1. **VirtualBox Machine File (.vbox)**:
   ```
   /path/to/vm/Ubuntu.vbox
   ```

2. **Virtual Machine Name** (if registered):
   ```
   Ubuntu
   ```

3. **OVF/OVA Package** (for initial import):
   ```
   /path/to/vm/Ubuntu.ova
   ```

**Sources**: [OSWorld-main/README.md:140-153]()

---

## Usage Examples

### Basic Initialization

#### Example 1: Python Script with VirtualBox

```python
# Initialize DesktopEnv with VirtualBox provider
# See: desktop_env/desktop_env.py

from desktop_env import DesktopEnv

env = DesktopEnv(
    provider_name="virtualbox",
    path_to_vm="/path/to/Ubuntu/Ubuntu.vbox",
    snapshot_name="init_state",
    headless=True,
    client_password="password"
)

# Reset environment (reverts to snapshot)
obs = env.reset()

# Execute actions
action = {"action_type": "CLICK", "x": 100, "y": 100}
obs, reward, done, info = env.step(action)

# Clean up
env.close()
```

#### Example 2: Command-Line Execution

```bash
# Single-threaded execution with VirtualBox
python run.py \
    --provider_name virtualbox \
    --path_to_vm /path/to/Ubuntu/Ubuntu.vbox \
    --headless \
    --observation_type screenshot \
    --model gpt-4o \
    --sleep_after_execution 3 \
    --max_steps 15 \
    --result_dir ./results \
    --client_password password
```

**Sources**: [OSWorld-main/README.md:140-153]()

#### Example 3: Quick Start

```bash
# Run quick start with VirtualBox provider
python quickstart.py \
    --provider_name virtualbox \
    --path_to_vm "/path/to/Ubuntu/Ubuntu.vbox"
```

**Sources**: [OSWorld-main/README.md:106-117]()

### Parallel Execution Limitations

Unlike VMware and Docker providers, VirtualBox has limited support for parallel execution. The following features may not work reliably:

```bash
# Parallel execution (NOT RECOMMENDED for VirtualBox)
python run_multienv.py \
    --provider_name virtualbox \
    --num_envs 10 \
    # ... other parameters
```

⚠️ **Warning**: Running multiple VirtualBox VMs in parallel may cause stability issues. For parallel execution, consider using VMware or Docker providers instead.

**Sources**: [OSWorld-main/README.md:73-75](), [OSWorld-main/README.md:155-166]()

---

## VM Lifecycle Management

### VM State Transitions

```mermaid
stateDiagram-v2
    [*] --> Stopped: VM Not Running
    
    Stopped --> Starting: VBoxManage startvm
    Starting --> Running: VM Boot Complete
    
    Running --> Executing: Execute Actions
    Executing --> Running: Action Complete
    
    Running --> Reverting: VBoxManage snapshot restore
    Reverting --> Running: Snapshot Restored
    
    Running --> Stopping: VBoxManage controlvm poweroff
    Stopping --> Stopped: VM Shutdown
    
    Stopped --> [*]: Provider Cleanup
```

### Snapshot Management

VirtualBox snapshots enable rapid environment resets between tasks. Each task execution begins with a snapshot restore operation.

#### Snapshot Operations

| Operation | VBoxManage Command | Purpose |
|-----------|-------------------|---------|
| **Create Snapshot** | `snapshot <vm> take <name>` | Save current VM state |
| **Restore Snapshot** | `snapshot <vm> restore <name>` | Revert to saved state |
| **List Snapshots** | `snapshot <vm> list` | Enumerate available snapshots |
| **Delete Snapshot** | `snapshot <vm> delete <name>` | Remove snapshot |

The OSWorld framework expects a snapshot named `"init_state"` (or as specified by `snapshot_name`) to exist for each VM.

**Sources**: Architecture diagrams (Diagram 2), [OSWorld-main/README.md:43-76]()

---

## VM Communication

### Service Endpoints

Once a VirtualBox VM is running, OSWorld communicates with it through multiple service endpoints:

```mermaid
graph TB
    subgraph "Host System"
        DesktopEnv["DesktopEnv"]
        PythonController["PythonController"]
        SetupController["SetupController"]
    end
    
    subgraph "VirtualBox VM (Guest)"
        HTTPServer["HTTP Server<br/>Port 5000<br/>Command execution"]
        VNCServer["VNC Server<br/>Port 5910<br/>Screen access"]
        ChromeCDP["Chrome DevTools Protocol<br/>Port 9222<br/>Browser automation"]
    end
    
    PythonController -->|"HTTP POST /execute"| HTTPServer
    SetupController -->|"HTTP POST /setup"| HTTPServer
    DesktopEnv -->|"VNC Protocol"| VNCServer
    DesktopEnv -->|"CDP WebSocket"| ChromeCDP
    
    HTTPServer -->|"Execute commands"| GuestOS["Guest OS Shell"]
    VNCServer -->|"Capture screenshots"| GuestDisplay["Guest Display"]
    ChromeCDP -->|"Control browser"| ChromeBrowser["Chrome Browser"]
```

### Network Configuration

VirtualBox VMs typically use one of the following network modes:

| Network Mode | Description | Use Case |
|--------------|-------------|----------|
| **NAT** | VM shares host IP via NAT | Default, simple setup |
| **Bridged Adapter** | VM gets IP on host network | Full network access, requires network permissions |
| **Host-Only Network** | VM communicates only with host | Isolated testing |
| **Internal Network** | VMs communicate with each other | Multi-VM scenarios |

For OSWorld tasks, **NAT** or **Bridged Adapter** modes are recommended to ensure the VM can access external services.

**Sources**: Architecture diagrams (Diagram 1)

---

## Limitations and Considerations

### Known Limitations

#### 1. Parallelism Support

VirtualBox has limited support for running multiple VMs in parallel compared to VMware:

- **Single VM**: Works reliably
- **Multiple VMs (2-3)**: May work but can cause system instability
- **Large-scale parallel (10+)**: Not recommended

**Recommendation**: For parallel execution, use VMware or Docker providers.

#### 2. macOS on Apple Silicon

VirtualBox does not support running macOS VMs on Apple Silicon (M1/M2/M3) processors:

- **Intel Macs**: macOS VMs supported
- **Apple Silicon**: Not supported
- **Alternative**: Use VMware Fusion for macOS on Apple Silicon

#### 3. Performance

VirtualBox may have lower performance compared to VMware, particularly for:

- Graphics-intensive applications
- I/O operations
- Nested virtualization scenarios

#### 4. Snapshot Restore Speed

Snapshot restoration in VirtualBox can be slower than VMware, affecting:

- Time between task executions
- Overall benchmark throughput
- Large-scale evaluation efficiency

**Sources**: [OSWorld-main/README.md:73-75]()

### Comparison with Other Providers

```mermaid
graph TB
    subgraph "Provider Comparison Matrix"
        Features["Feature Set"]
        
        subgraph "VMware"
            VMParallel["✓ Excellent Parallelism"]
            VMPerf["✓ High Performance"]
            VMApple["✓ Apple Silicon Support"]
            VMLicense["✗ Requires License"]
        end
        
        subgraph "VirtualBox"
            VBParallel["⚠ Limited Parallelism"]
            VBPerf["⚠ Moderate Performance"]
            VBApple["✗ No Apple Silicon"]
            VBLicense["✓ Open Source"]
        end
        
        subgraph "Docker"
            DockerParallel["✓ Excellent Parallelism"]
            DockerPerf["✓ High Performance with KVM"]
            DockerApple["⚠ macOS: No KVM"]
            DockerLicense["✓ Open Source"]
        end
    end
    
    Features --> VMware
    Features --> VirtualBox
    Features --> Docker
```

| Feature | VMware | VirtualBox | Docker |
|---------|--------|------------|--------|
| **Parallelism** | Excellent | Limited | Excellent |
| **Performance** | High | Moderate | High (with KVM) |
| **Apple Silicon** | Supported | Not supported | No KVM |
| **License** | Commercial | Open Source | Open Source |
| **Setup Complexity** | Moderate | Low | Moderate |
| **Best Use Case** | Production, Large-scale | Development, Testing | Server, Cloud |

**Sources**: [OSWorld-main/README.md:43-103](), Architecture diagrams (Diagram 3)

---

## Troubleshooting

### Common Issues

#### Issue 1: VBoxManage Not Found

**Symptom**: Command not found or PATH issues

**Solution**:
1. Verify VirtualBox installation
2. Add VirtualBox installation directory to system PATH
3. On Windows: Add `C:\Program Files\Oracle\VirtualBox` to PATH
4. On Linux: Ensure `/usr/bin` contains `VBoxManage`
5. On macOS: Add `/usr/local/bin` or `/Applications/VirtualBox.app/Contents/MacOS` to PATH

#### Issue 2: VM Won't Start

**Symptom**: VM fails to launch or hangs during startup

**Solution**:
1. Check VirtualBox logs: `VBoxManage showvminfo <vm> --log 0`
2. Verify VM configuration file integrity
3. Ensure no other hypervisor is running (e.g., VMware, Hyper-V)
4. Check system virtualization support: `VBoxManage list hostinfo`
5. Try starting VM manually through VirtualBox GUI to diagnose

#### Issue 3: Snapshot Restoration Fails

**Symptom**: Snapshot restore command fails or VM state corrupted

**Solution**:
1. List available snapshots: `VBoxManage snapshot <vm> list`
2. Verify `init_state` snapshot exists
3. If missing, create snapshot: `VBoxManage snapshot <vm> take init_state`
4. Check snapshot integrity through VirtualBox GUI
5. Consider recreating VM if snapshots are corrupted

#### Issue 4: Network Connectivity Issues

**Symptom**: VM cannot access external services or host cannot connect to VM

**Solution**:
1. Verify network adapter settings: `VBoxManage showvminfo <vm>`
2. Try different network modes (NAT vs Bridged)
3. Check firewall settings on host
4. Ensure port forwarding is configured if using NAT
5. Test with simple ping to verify basic connectivity

#### Issue 5: Performance Degradation

**Symptom**: VM runs slowly or becomes unresponsive

**Solution**:
1. Increase VM resources (CPU cores, RAM)
2. Enable hardware virtualization in BIOS/UEFI
3. Check host system resource usage
4. Consider using VMware or Docker for better performance
5. Close unnecessary host applications

**Sources**: Inferred from general VirtualBox usage patterns and OSWorld provider requirements

---

## Advanced Configuration

### Custom VM Setup

For users creating custom VirtualBox VMs for OSWorld:

#### Required VM Configuration

1. **Operating System**: Ubuntu 22.04 (recommended) or Windows
2. **User Account**: `user` with password `password` (or custom with `client_password`)
3. **Snapshot**: Create `init_state` snapshot after setup
4. **Services**: Ensure HTTP server, VNC server, and Chrome CDP are running
5. **Network**: Configure for external access (NAT or Bridged)

#### Service Installation

The VM must have the following services installed and configured to start automatically:

| Service | Port | Purpose |
|---------|------|---------|
| HTTP Server | 5000 | Command execution interface |
| VNC Server | 5910 | Screen capture and control |
| Chrome CDP | 9222 | Browser automation |

**Sources**: Architecture diagrams (Diagram 1), [OSWorld-main/README.md:188-192]()

### Provider-Specific Environment Variables

When using VirtualBox, the following environment variables may be useful:

```bash
# Set VirtualBox home directory
export VBOX_USER_HOME=/path/to/vbox/config

# Specify VBoxManage path explicitly
export VBOX_MANAGE=/path/to/VBoxManage

# Enable VirtualBox logging
export VBOX_LOG=all
export VBOX_LOG_DEST=file:/path/to/logfile
```

---

## Integration with OSWorld Components

### Desktop Environment Integration

```mermaid
sequenceDiagram
    participant User
    participant DesktopEnv
    participant VBoxProvider
    participant VBoxManage
    participant VM
    
    User->>DesktopEnv: reset(task_config)
    DesktopEnv->>VBoxProvider: revert_snapshot("init_state")
    VBoxProvider->>VBoxManage: snapshot restore init_state
    VBoxManage->>VM: Restore VM state
    VM-->>VBoxManage: State restored
    VBoxManage-->>VBoxProvider: Success
    
    VBoxProvider->>VBoxManage: startvm --type headless
    VBoxManage->>VM: Start VM
    VM-->>VBoxManage: VM running
    VBoxManage-->>VBoxProvider: VM started
    VBoxProvider-->>DesktopEnv: VM ready
    
    DesktopEnv->>VM: Setup task environment
    VM-->>DesktopEnv: Setup complete
    DesktopEnv-->>User: Initial observation
    
    User->>DesktopEnv: step(action)
    DesktopEnv->>VM: Execute action
    VM-->>DesktopEnv: Observation
    DesktopEnv-->>User: obs, reward, done, info
```

**Sources**: Architecture diagrams (Diagram 2), [OSWorld-main/README.md:140-172]()

---

## Summary

VirtualBox provides a viable open-source alternative to VMware for OSWorld deployments, particularly suited for:

- **Development and Testing**: Individual developers exploring OSWorld
- **License-Free Environments**: Organizations preferring open-source solutions
- **Single-Task Execution**: Running one task at a time without parallelism needs
- **Learning and Experimentation**: Understanding OSWorld architecture before scaling

However, for production deployments, large-scale evaluations, or scenarios requiring high parallelism, consider using [VMware Workstation Pro](#6.1), [Docker with KVM](#6.3), or [AWS Host-Client Architecture](#6.4).

**Sources**: [OSWorld-main/README.md:43-103](), Architecture diagrams (Diagram 3)

---

# Page: Docker with KVM

# Docker with KVM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/README.md](OSWorld-main/README.md)

</details>



This document explains how to use Docker as a VM provider for OSWorld on virtualized server environments. Docker provides containerized VM hosting with optional KVM acceleration for improved performance.

**Scope**: This page covers Docker provider setup, KVM support verification, configuration, and container lifecycle management. For bare metal VMware/VirtualBox setup, see [VMware Workstation Pro](#6.1) and [VirtualBox](#6.2). For cloud-based parallel evaluation, see [AWS Host-Client Architecture](#6.4).

## Purpose and Use Cases

The Docker provider is designed for the following scenarios:

| Scenario | Description | KVM Support |
|----------|-------------|-------------|
| **Virtualized Servers** | AWS EC2, Azure VMs, or other cloud instances where VMware/VirtualBox cannot run | Depends on host |
| **Containerized Infrastructure** | Kubernetes clusters or Docker Swarm deployments | Varies |
| **CI/CD Pipelines** | Automated testing and evaluation workflows | Usually unavailable |
| **Development Environments** | Lightweight VM hosting without full hypervisor installation | Recommended |

**Key Trade-off**: Docker with KVM provides near-native performance, while Docker without KVM runs slower but works on more platforms.

Sources: [OSWorld-main/README.md:77-95]()

## KVM Support Detection

### Checking KVM Availability

KVM (Kernel-based Virtual Machine) acceleration requires CPU virtualization extensions (Intel VT-x or AMD-V) and kernel support.

**Detection Command**:
```bash
egrep -c '(vmx|svm)' /proc/cpuinfo
```

**Interpretation**:
- **Return value > 0**: CPU supports virtualization, KVM likely available
- **Return value = 0**: No CPU virtualization support, run without KVM
- **`vmx`**: Intel VT-x virtualization extension
- **`svm`**: AMD-V virtualization extension

```mermaid
graph TB
    Start["Host Machine"]
    Check["egrep -c '(vmx|svm)' /proc/cpuinfo"]
    CountCheck{Return > 0?}
    KVMAvailable["KVM Available<br/>High Performance"]
    NoKVM["No KVM<br/>Slower Performance"]
    InstallDocker["Install Docker<br/>Engine or Desktop"]
    ConfigDocker["Configure Docker<br/>provider_name=docker"]
    
    Start --> Check
    Check --> CountCheck
    CountCheck -->|Yes| KVMAvailable
    CountCheck -->|No| NoKVM
    KVMAvailable --> InstallDocker
    NoKVM --> InstallDocker
    InstallDocker --> ConfigDocker
```

**Performance Implications**:

| Configuration | Performance | Typical Use Case |
|---------------|-------------|------------------|
| Docker + KVM | Near-native | Production evaluation, development |
| Docker without KVM | 2-10x slower | CI/CD, compatibility testing |

**Platform Limitations**: macOS hosts generally do not support KVM. Use [VMware Workstation Pro](#6.1) for macOS deployments.

Sources: [OSWorld-main/README.md:80-86]()

## Installation

### Docker Desktop vs Docker Engine

Choose the appropriate installation based on your host system:

| Installation Type | Platform | GUI Support | Use Case |
|-------------------|----------|-------------|----------|
| **Docker Desktop** | Linux, Windows with GUI | Yes | Development machines with display |
| **Docker Engine** | Linux headless servers | No | Production servers, cloud instances |

**Docker Desktop Installation**:
- Linux: [Install Docker Desktop on Linux](https://docs.docker.com/desktop/install/linux/)
- Windows: [Install Docker Desktop on Windows](https://docs.docker.com/desktop/install/windows-install/)

**Docker Engine Installation**:
- Headless servers: [Install Docker Engine](https://docs.docker.com/engine/install/)

**Post-Installation Verification**:
```bash
# Check Docker is running
docker --version
docker ps

# Verify container creation
docker run hello-world
```

Sources: [OSWorld-main/README.md:88-89]()

## Configuration

### DesktopEnv Initialization Parameters

When using the Docker provider, specify these parameters when initializing `DesktopEnv`:

```python
from desktop_env import DesktopEnv

env = DesktopEnv(
    provider_name="docker",           # Required: Use Docker provider
    os_type="Ubuntu",                 # Required: "Ubuntu" or "Windows"
    # ... other parameters
)
```

**Required Parameters**:

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `provider_name` | `str` | `"docker"` | Activates Docker provider implementation |
| `os_type` | `str` | `"Ubuntu"`, `"Windows"` | Operating system for the VM container |

**Configuration Architecture**:

```mermaid
graph LR
    subgraph "User Configuration"
        ConfigParams["provider_name='docker'<br/>os_type='Ubuntu/Windows'"]
    end
    
    subgraph "DesktopEnv Initialization"
        DesktopEnv["DesktopEnv.__init__()"]
        ProviderFactory["Provider Selection Logic"]
    end
    
    subgraph "Provider Layer"
        DockerProvider["Docker Provider<br/>Implementation"]
        ContainerManager["Container Lifecycle<br/>Manager"]
    end
    
    subgraph "Docker Runtime"
        DockerDaemon["Docker Daemon"]
        VMContainer["VM Container<br/>Ubuntu/Windows Image"]
    end
    
    ConfigParams --> DesktopEnv
    DesktopEnv --> ProviderFactory
    ProviderFactory -->|provider_name=='docker'| DockerProvider
    DockerProvider --> ContainerManager
    ContainerManager --> DockerDaemon
    DockerDaemon --> VMContainer
```

**Example Initialization**:

```python
# Ubuntu with Docker provider
ubuntu_env = DesktopEnv(
    provider_name="docker",
    os_type="Ubuntu",
    headless=True,
    client_password="password"
)

# Windows with Docker provider
windows_env = DesktopEnv(
    provider_name="docker",
    os_type="Windows",
    headless=False,
    client_password="password"
)
```

Sources: [OSWorld-main/README.md:92-95]()

## Container Lifecycle Management

### Normal Operation Flow

```mermaid
sequenceDiagram
    participant User
    participant DesktopEnv
    participant DockerProvider
    participant DockerDaemon
    participant Container
    
    User->>DesktopEnv: env = DesktopEnv(provider_name="docker")
    DesktopEnv->>DockerProvider: Initialize provider
    DockerProvider->>DockerDaemon: Pull VM image (if needed)
    DockerDaemon-->>DockerProvider: Image ready
    
    User->>DesktopEnv: env.reset(task_config)
    DesktopEnv->>DockerProvider: Start container
    DockerProvider->>DockerDaemon: docker run <image>
    DockerDaemon->>Container: Create and start
    Container-->>DockerDaemon: Running
    DockerDaemon-->>DockerProvider: Container ID
    DockerProvider-->>DesktopEnv: Environment ready
    
    loop Task Execution
        User->>DesktopEnv: env.step(action)
        DesktopEnv->>Container: Execute action
        Container-->>DesktopEnv: Observation
    end
    
    User->>DesktopEnv: env.close()
    DesktopEnv->>DockerProvider: Cleanup
    DockerProvider->>DockerDaemon: docker stop <container_id>
    DockerDaemon->>Container: Stop container
    DockerProvider->>DockerDaemon: docker rm <container_id>
    DockerDaemon->>Container: Remove container
```

### Container Cleanup

**Automatic Cleanup**: Normally handled by `DesktopEnv.close()` or context managers.

**Manual Cleanup** (required after abnormal termination):

If an experiment is interrupted abnormally (e.g., SIGINT, SIGTERM, system crash), residual containers may remain running and consume system resources.

**Detection**:
```bash
# List all running containers
docker ps

# List all containers (including stopped)
docker ps -a
```

**Cleanup Command**:
```bash
# Stop all running containers and remove all containers
docker stop $(docker ps -q) && docker rm $(docker ps -a -q)
```

**Component Breakdown**:
- `docker ps -q`: Lists container IDs of running containers
- `docker stop $(...)`: Stops all running containers
- `docker ps -a -q`: Lists container IDs of all containers (including stopped)
- `docker rm $(...)`: Removes all containers

**Impact of Residual Containers**:

| Issue | Impact | Detection |
|-------|--------|-----------|
| **Memory Consumption** | Each container reserves allocated memory | `docker stats` |
| **Disk Usage** | Container filesystems accumulate | `docker system df` |
| **Port Conflicts** | Cannot bind to already-used ports | `docker ps` shows port mappings |
| **Performance Degradation** | System slowdown over time | High CPU/memory usage |

Sources: [OSWorld-main/README.md:95]()

## Docker Provider Architecture

### Provider Implementation Structure

```mermaid
graph TB
    subgraph "Provider Interface"
        ProviderAPI["Base Provider API<br/>start()<br/>stop()<br/>revert_snapshot()<br/>execute_command()"]
    end
    
    subgraph "Docker Provider Implementation"
        DockerProvider["DockerProvider Class"]
        ImageManager["Docker Image<br/>Management"]
        ContainerControl["Container<br/>Control Logic"]
        NetworkSetup["Network<br/>Configuration"]
    end
    
    subgraph "Docker Runtime Services"
        DockerEngine["Docker Engine API"]
        ImageRegistry["Image Registry<br/>OSWorld Images"]
    end
    
    subgraph "Container Environment"
        VMContainer["VM Container"]
        HTTPServer["HTTP Server :5000<br/>Command Execution"]
        VNCServer["VNC Server :5910<br/>Display Access"]
        ChromeCDP["Chrome CDP :9222<br/>Browser Automation"]
    end
    
    ProviderAPI -->|Implements| DockerProvider
    DockerProvider --> ImageManager
    DockerProvider --> ContainerControl
    DockerProvider --> NetworkSetup
    
    ImageManager --> DockerEngine
    ContainerControl --> DockerEngine
    NetworkSetup --> DockerEngine
    
    ImageManager --> ImageRegistry
    DockerEngine --> VMContainer
    
    VMContainer --> HTTPServer
    VMContainer --> VNCServer
    VMContainer --> ChromeCDP
```

### Container Networking

**Port Mappings**:

| Host Port | Container Port | Service | Purpose |
|-----------|----------------|---------|---------|
| Dynamic | 5000 | HTTP Server | Command execution API |
| Dynamic | 5910 | VNC Server | Remote desktop access |
| Dynamic | 9222 | Chrome DevTools | Browser automation |
| Dynamic | 8006 | Web Monitor | Task monitoring (optional) |

**Network Modes**:
- **Bridge**: Default, containers get internal IPs
- **Host**: Container uses host network stack (better performance, less isolation)

Sources: [OSWorld-main/README.md:77-95]()

## Running Experiments with Docker

### Single Environment Execution

Using the deprecated `run.py` with Docker provider:

```bash
python run.py \
    --provider_name docker \
    --os_type Ubuntu \
    --headless \
    --observation_type screenshot \
    --model gpt-4o \
    --max_steps 15 \
    --client_password password
```

### Parallel Execution

Using `run_multienv.py` for concurrent task execution:

```bash
python run_multienv.py \
    --provider_name docker \
    --os_type Ubuntu \
    --headless \
    --observation_type screenshot \
    --model gpt-4o \
    --max_steps 15 \
    --num_envs 10 \
    --client_password password
```

**Parallel Execution Flow**:

```mermaid
graph TB
    subgraph "Main Process"
        MainScript["run_multienv.py"]
        EnvPool["Environment Pool<br/>num_envs=10"]
    end
    
    subgraph "Docker Containers"
        Container1["Container 1<br/>Task Queue"]
        Container2["Container 2<br/>Task Queue"]
        Container3["Container 3<br/>Task Queue"]
        ContainerN["Container N<br/>Task Queue"]
    end
    
    subgraph "Docker Host"
        DockerDaemon["Docker Daemon<br/>Resource Manager"]
        ResourceLimits["CPU/Memory<br/>Allocation"]
    end
    
    MainScript --> EnvPool
    EnvPool --> Container1
    EnvPool --> Container2
    EnvPool --> Container3
    EnvPool --> ContainerN
    
    Container1 --> DockerDaemon
    Container2 --> DockerDaemon
    Container3 --> DockerDaemon
    ContainerN --> DockerDaemon
    
    DockerDaemon --> ResourceLimits
```

**Parallelization Considerations**:

| Factor | Recommendation | Reason |
|--------|----------------|--------|
| **num_envs** | ≤ CPU cores / 2 | Each container needs significant CPU |
| **Memory** | ≥ 4GB per container | Ubuntu VM baseline requirement |
| **Disk I/O** | Use SSD storage | Heavy read/write during task execution |
| **Network** | Stable connection | Task downloads and proxy configuration |

Sources: [OSWorld-main/README.md:155-166]()

## Authentication and Credentials

### VM Credentials

**Default Credentials** for Docker provider:

| Field | Value | Configurable |
|-------|-------|--------------|
| Username | `user` | No |
| Password | `password` | Yes, via `client_password` |

**Password Configuration**:
```python
env = DesktopEnv(
    provider_name="docker",
    os_type="Ubuntu",
    client_password="your_password"  # Must match VM configuration
)
```

**Usage Requirements**:
- **Sudo Operations**: Proxy setup, system configuration changes
- **Task Execution**: Some OSWorld tasks require sudo privileges
- **Setup Controller**: Environment initialization steps

Sources: [OSWorld-main/README.md:188-192]()

## Performance Characteristics

### KVM vs Non-KVM Comparison

```mermaid
graph LR
    subgraph "Docker + KVM"
        KVMPath["CPU Virtualization<br/>Extensions Enabled"]
        KVMPerf["Near-Native<br/>Performance"]
        KVMUse["Recommended for<br/>Production"]
    end
    
    subgraph "Docker without KVM"
        NoKVMPath["Software<br/>Emulation"]
        NoKVMPerf["2-10x Slower<br/>Performance"]
        NoKVMUse["CI/CD or<br/>Compatibility Only"]
    end
    
    KVMPath --> KVMPerf
    KVMPerf --> KVMUse
    
    NoKVMPath --> NoKVMPerf
    NoKVMPerf --> NoKVMUse
```

**Benchmark Metrics**:

| Operation | Docker + KVM | Docker no KVM | Impact |
|-----------|--------------|---------------|--------|
| **VM Boot** | 10-15s | 30-60s | Slower startup |
| **Action Execution** | <100ms | 200-500ms | Laggy interaction |
| **Screenshot Capture** | 50-100ms | 150-400ms | Slower observation |
| **Task Completion** | Baseline | 2-5x longer | Evaluation time |

Sources: [OSWorld-main/README.md:80-86]()

## Troubleshooting

### Common Issues

| Issue | Symptoms | Solution |
|-------|----------|----------|
| **Container won't start** | `docker run` fails | Check image availability, disk space |
| **Permission denied** | Cannot access Docker daemon | Add user to `docker` group: `sudo usermod -aG docker $USER` |
| **Port conflicts** | Service binding errors | Change port mappings or stop conflicting services |
| **Out of memory** | Container killed | Reduce `num_envs` or increase system memory |
| **Residual containers** | High resource usage | Run cleanup: `docker stop $(docker ps -q) && docker rm $(docker ps -a -q)` |
| **No KVM support** | Slow performance | Verify CPU virtualization in BIOS, use bare metal provider |

### Diagnostic Commands

```bash
# Check Docker installation
docker --version
docker info

# Inspect resource usage
docker stats

# View container logs
docker logs <container_id>

# Check disk usage
docker system df

# Verify KVM support
egrep -c '(vmx|svm)' /proc/cpuinfo
lsmod | grep kvm
```

### Container Logs Access

```bash
# Get container ID
docker ps

# View real-time logs
docker logs -f <container_id>

# Export logs to file
docker logs <container_id> > container.log 2>&1
```

Sources: [OSWorld-main/README.md:95]()

## Integration with OSWorld Components

### Provider Selection Logic

The Docker provider integrates into OSWorld's multi-provider architecture through the provider selection mechanism in `DesktopEnv`:

```mermaid
graph TB
    subgraph "DesktopEnv Initialization"
        Init["DesktopEnv.__init__(...)"]
        ProviderParam["provider_name parameter"]
    end
    
    subgraph "Provider Factory"
        Factory["Provider Selection"]
        Decision{provider_name?}
    end
    
    subgraph "Provider Implementations"
        VMware["VMware Provider"]
        VirtualBox["VirtualBox Provider"]
        Docker["Docker Provider"]
        AWS["AWS Provider"]
    end
    
    Init --> ProviderParam
    ProviderParam --> Factory
    Factory --> Decision
    
    Decision -->|"vmware"| VMware
    Decision -->|"virtualbox"| VirtualBox
    Decision -->|"docker"| Docker
    Decision -->|"aws"| AWS
```

### Compatibility with Other Components

| Component | Docker Provider Support | Notes |
|-----------|------------------------|-------|
| **PythonController** | Full | HTTP API communication via port 5000 |
| **SetupController** | Full | Task setup, file downloads, proxy config |
| **Evaluation System** | Full | All getters and metrics supported |
| **Parallel Execution** | Full | `run_multienv.py` compatible |
| **Recording** | Full | Video and screenshot capture |
| **VNC Access** | Full | Port 5910 for visual debugging |

Sources: [OSWorld-main/README.md:77-95]()

---

# Page: AWS Host-Client Architecture

# AWS Host-Client Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md](OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md)
- [OSWorld-main/README.md](OSWorld-main/README.md)

</details>



## Purpose and Scope

This document describes the AWS provider's host-client architecture for OSWorld, which enables large-scale parallel evaluation of benchmark tasks using EC2 instances. Unlike other VM providers (VMware, VirtualBox, Docker) that run locally or on single servers, the AWS provider implements a distributed architecture where a central host instance manages multiple client EC2 instances running tasks in parallel. This architecture can reduce evaluation time for the full OSWorld benchmark (369 tasks) to under one hour through parallelization.

For general VM provider configuration, see [VM Provider Configuration](#2.2). For step-by-step AWS setup instructions, see [AWS Infrastructure Setup](#7.1).

## Architecture Overview

The AWS provider implements a host-client pattern that differs fundamentally from other VM providers:

**Host-Client Architecture Pattern**

```mermaid
graph TB
    subgraph "Developer_Workspace"
        Dev["Developer Machine"]
    end
    
    subgraph "AWS_VPC[VPC with AWS_SUBNET_ID]"
        Host["Host Instance<br/>t3.large/c4.8xlarge<br/>OSWorld Code<br/>Task Distribution"]
        
        subgraph "Client_Pool[Auto-scaled Client Instances]"
            C1["Client 1<br/>Pre-configured AMI<br/>osworld.service<br/>:5000, :5910, :9222"]
            C2["Client 2<br/>Pre-configured AMI<br/>osworld.service<br/>:5000, :5910, :9222"]
            CN["Client N<br/>Pre-configured AMI<br/>osworld.service<br/>:5000, :5910, :9222"]
        end
        
        SG["Security Group<br/>AWS_SECURITY_GROUP_ID"]
    end
    
    subgraph "AWS_Services"
        EC2API["EC2 API<br/>LaunchInstances<br/>TerminateInstances"]
        AMIStore["AMI Repository<br/>IMAGE_ID_MAP"]
    end
    
    Dev -->|"SSH :22"| Host
    Dev -->|"Monitor :8080"| Host
    Dev -->|"Direct VNC :5910"| C1
    Dev -->|"Direct VNC :5910"| C2
    
    Host -->|"AWS_ACCESS_KEY_ID<br/>AWS_SECRET_ACCESS_KEY"| EC2API
    Host -->|"Distributes Tasks"| C1
    Host -->|"Distributes Tasks"| C2
    Host -->|"Distributes Tasks"| CN
    
    EC2API -->|"Launch from AMI"| C1
    EC2API -->|"Launch from AMI"| C2
    EC2API -->|"Launch from AMI"| CN
    
    AMIStore -->|"Region-specific Images"| EC2API
    
    SG -->|"Port Access Control"| C1
    SG -->|"Port Access Control"| C2
    SG -->|"Port Access Control"| CN
    
    C1 -->|"Results"| Host
    C2 -->|"Results"| Host
    CN -->|"Results"| Host
```

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:1-11](), [OSWorld-main/README.md:98-100]()

## Host Instance

The host instance serves as the central controller for the AWS evaluation infrastructure. It runs the OSWorld codebase and orchestrates task distribution across client instances.

### Host Responsibilities

| Responsibility | Implementation |
|---------------|----------------|
| Code Repository | Hosts the complete OSWorld repository with agent implementations |
| Task Management | Distributes tasks from `test_all.json` to available client instances |
| VM Lifecycle | Uses AWS API to launch and terminate client instances programmatically |
| Result Aggregation | Collects execution results from all client instances |
| Monitoring | Runs web monitoring service on port 8080 |
| Configuration | Stores credentials, proxy settings, and evaluation parameters |

### Instance Type Selection

The host instance type should be selected based on parallelization requirements:

| Parallel Environments (`--num_envs`) | Recommended Instance Type | vCPUs | Memory |
|--------------------------------------|---------------------------|-------|--------|
| < 5 | t3.medium | 2 | 4 GB |
| < 15 | t3.large | 2 | 8 GB |
| ≥ 15 | c4.8xlarge | 36 | 60 GB |

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:18-20]()

### Host Environment Setup

The host instance requires standard OSWorld installation with additional AWS-specific environment variables:

```bash
# Core AWS credentials
export AWS_ACCESS_KEY_ID="your_access_key"
export AWS_SECRET_ACCESS_KEY="your_secret_access_key"
export AWS_REGION="us-east-1"  # or other supported region

# Network configuration
export AWS_SECURITY_GROUP_ID="sg-xxxx"  # Client security group
export AWS_SUBNET_ID="subnet-xxxx"       # VPC subnet for clients
```

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:254-264]()

## Client Instances

Client instances are EC2 instances launched from pre-configured AMIs that execute individual benchmark tasks. Each client is ephemeral and can be automatically scaled based on workload.

### Pre-configured AMI Images

The AWS provider uses region-specific pre-configured AMIs stored in `IMAGE_ID_MAP`:

```python
# From desktop_env/providers/aws/manager.py
IMAGE_ID_MAP = {
    "us-east-1": {
        (1920, 1080): "ami-0d23263edb96951d8"
    },
    "ap-east-1": {
        (1920, 1080): "ami-0c092a5b8be4116f5"
    }
}
```

These AMIs include:
- **Operating System:** Ubuntu 22.04 with desktop environment
- **OSWorld Server:** Pre-installed server components (HTTP server, VNC, Chrome with CDP)
- **Service Daemon:** `osworld.service` systemd unit that starts server components on boot
- **Network Configuration:** Pre-configured for proxy support and security group rules
- **Default Credentials:** Username: `osworld-public-evaluation`, Password: `osworld-public-evaluation`

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:111-128]()

### Client Service Architecture

Each client instance runs three critical services:

| Service | Port | Protocol | Purpose |
|---------|------|----------|---------|
| HTTP Server | 5000 | HTTP | Backend API for command execution and file operations |
| VNC Server | 5910 | VNC/HTTP | Remote desktop access via noVNC web interface |
| Chrome DevTools | 9222 | HTTP/WebSocket | Chrome automation and debugging |

Additional ports for internal communication:

| Port | Purpose |
|------|---------|
| 8006 | VNC service port |
| 8080 | VLC service port |
| 8081 | Additional service port |

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:130-149]()

## Network Architecture

### VPC and Subnet Configuration

All AWS instances (host and clients) must reside in the same VPC subnet to enable direct communication:

```mermaid
graph TB
    subgraph VPC["VPC (Virtual Private Cloud)"]
        subgraph Subnet["Subnet (AWS_SUBNET_ID)<br/>CIDR: 172.31.0.0/16"]
            Host["Host Instance<br/>Private IP: 172.31.x.x<br/>Public IP: Elastic/Auto-assigned"]
            
            C1["Client 1<br/>Private IP: 172.31.x.x<br/>Public IP: Auto-assigned"]
            C2["Client 2<br/>Private IP: 172.31.x.x<br/>Public IP: Auto-assigned"]
            CN["Client N<br/>Private IP: 172.31.x.x<br/>Public IP: Auto-assigned"]
        end
        
        IGW["Internet Gateway"]
    end
    
    Internet["Internet"]
    
    Host -.->|"Internal: 172.31.0.0/16"| C1
    Host -.->|"Internal: 172.31.0.0/16"| C2
    Host -.->|"Internal: 172.31.0.0/16"| CN
    
    C1 -->|"Public Traffic"| IGW
    C2 -->|"Public Traffic"| IGW
    CN -->|"Public Traffic"| IGW
    Host -->|"Public Traffic"| IGW
    
    IGW <--> Internet
    
    Internet -.->|"SSH :22<br/>Monitor :8080"| Host
    Internet -.->|"VNC :5910"| C1
    Internet -.->|"VNC :5910"| C2
```

The subnet configuration enables:
- **Internal Communication:** Clients communicate with host using private IPs (172.31.0.0/16)
- **External Access:** Clients access internet resources (proxy, Google Drive API) via Internet Gateway
- **Developer Access:** SSH to host, web monitoring (:8080), direct VNC to clients (:5910)

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:158-169]()

### Security Group Configuration

The `AWS_SECURITY_GROUP_ID` defines firewall rules for client instances:

**Inbound Rules (8 required)**

```mermaid
graph LR
    subgraph External["External Sources"]
        DevSSH["Developer<br/>0.0.0.0/0"]
        DevVNC["Developer<br/>0.0.0.0/0"]
    end
    
    subgraph Internal["Internal VPC<br/>172.31.0.0/16"]
        Host["Host Instance"]
    end
    
    subgraph Client["Client Instance<br/>Security Group"]
        Port22["SSH :22"]
        Port80["HTTP :80"]
        Port5000["Backend :5000"]
        Port5910["VNC :5910"]
        Port8006["VNC Svc :8006"]
        Port8080["VLC :8080"]
        Port8081["Aux :8081"]
        Port9222["CDP :9222"]
    end
    
    DevSSH -->|"SSH"| Port22
    DevVNC -->|"noVNC Web"| Port5910
    
    Host -->|"HTTP"| Port80
    Host -->|"Commands/Files"| Port5000
    Host -->|"VNC Control"| Port8006
    Host -->|"VLC Control"| Port8080
    Host -->|"Auxiliary"| Port8081
    Host -->|"Chrome Automation"| Port9222
```

**Outbound Rules**

All outbound traffic is allowed (0.0.0.0/0) to enable:
- Package installation and updates
- Proxy service access (DataImpulse)
- Google Drive API and OAuth2.0
- Web scraping and browser-based tasks

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:137-156]()

## AWS Provider Implementation

### Provider Manager Class

The AWS provider is implemented in the provider manager located at `desktop_env/providers/aws/manager.py`. This manager extends the base provider interface to implement AWS-specific VM lifecycle operations.

**Key Provider Operations**

```mermaid
graph TB
    DesktopEnv["DesktopEnv<br/>desktop_env.py"]
    
    ProviderMgr["AWSProviderManager<br/>providers/aws/manager.py"]
    
    EC2Client["boto3.client('ec2')<br/>AWS SDK"]
    
    subgraph "Lifecycle_Methods"
        Start["start()<br/>Launch EC2 instance"]
        Stop["stop()<br/>Terminate instance"]
        Revert["revert_snapshot()<br/>Stop + Launch new"]
    end
    
    subgraph "Config"
        EnvVars["Environment Variables<br/>AWS_ACCESS_KEY_ID<br/>AWS_SECRET_ACCESS_KEY<br/>AWS_REGION<br/>AWS_SECURITY_GROUP_ID<br/>AWS_SUBNET_ID"]
        ImageMap["IMAGE_ID_MAP<br/>Region → AMI mapping"]
    end
    
    DesktopEnv -->|"Initializes provider_name='aws'"| ProviderMgr
    ProviderMgr -->|"Uses"| EC2Client
    ProviderMgr -->|"Implements"| Start
    ProviderMgr -->|"Implements"| Stop
    ProviderMgr -->|"Implements"| Revert
    
    EnvVars -->|"Configures"| ProviderMgr
    ImageMap -->|"Selects AMI"| ProviderMgr
    
    Start -->|"run_instances()"| EC2Client
    Stop -->|"terminate_instances()"| EC2Client
    Revert -->|"terminate + run_instances()"| EC2Client
```

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:111-128]()

### VM Snapshot and State Management

Unlike VMware/VirtualBox which use VM snapshots, AWS implements "snapshot" behavior through instance termination and re-launch:

| Operation | VMware/VirtualBox | AWS |
|-----------|-------------------|-----|
| **Save State** | VM snapshot creation | Not used (AMI is immutable) |
| **Revert** | Restore to saved snapshot | Terminate instance + Launch new from AMI |
| **State Isolation** | Snapshot filesystem | Fresh instance from clean AMI |
| **Speed** | Fast (seconds) | Slower (1-2 minutes for instance boot) |

This design ensures complete state isolation between tasks but has higher overhead per reset.

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:3-10]()

## Task Execution Flow

### Parallel Execution with AWS

The typical execution flow for AWS-based evaluation:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Host as "Host Instance<br/>run_multienv.py"
    participant AWS as "AWS EC2 API"
    participant C1 as "Client 1"
    participant C2 as "Client 2"
    
    Dev->>Host: python run_multienv.py<br/>--provider_name aws<br/>--num_envs 5
    
    Host->>Host: Load tasks from<br/>test_all.json
    Host->>Host: Read AWS credentials<br/>from environment
    
    Host->>AWS: run_instances()<br/>ImageId=IMAGE_ID_MAP[region]<br/>SecurityGroupIds=[AWS_SECURITY_GROUP_ID]<br/>SubnetId=AWS_SUBNET_ID
    
    AWS->>C1: Launch instance<br/>from AMI
    AWS->>C2: Launch instance<br/>from AMI
    
    C1->>C1: Boot Ubuntu<br/>Start osworld.service
    C2->>C2: Boot Ubuntu<br/>Start osworld.service
    
    C1-->>Host: HTTP :5000 ready<br/>VNC :5910 ready
    C2-->>Host: HTTP :5000 ready<br/>VNC :5910 ready
    
    Host->>C1: Assign Task 1<br/>via DesktopEnv
    Host->>C2: Assign Task 2<br/>via DesktopEnv
    
    loop Task Execution
        C1->>C1: Execute actions<br/>Capture observations
        C2->>C2: Execute actions<br/>Capture observations
    end
    
    C1-->>Host: Task 1 results
    C2-->>Host: Task 2 results
    
    Host->>AWS: terminate_instances()<br/>[C1, C2]
    
    AWS->>C1: Terminate
    AWS->>C2: Terminate
    
    Host->>Host: Aggregate results<br/>to result_dir
    Host-->>Dev: Evaluation complete
```

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:267-298]()

### Example Execution Command

```bash
python run_multienv_openaicua.py \
    --headless \
    --observation_type screenshot \
    --model computer-use-preview \
    --result_dir ./results_operator \
    --test_all_meta_path evaluation_examples/test_all.json \
    --region us-east-1 \
    --max_steps 50 \
    --num_envs 5 \
    --client_password osworld-public-evaluation
```

Key parameters for AWS:
- `--region`: AWS region containing AMI (must match `IMAGE_ID_MAP`)
- `--num_envs`: Number of parallel client instances to launch
- `--client_password`: Client VM password (default: `osworld-public-evaluation`)
- Provider defaults to `aws` when AWS credentials are configured

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:270-284]()

## Credentials and Access Control

### AWS Access Credentials

The host instance requires programmatic AWS access:

**Credential Types**

```mermaid
graph TB
    subgraph "Credential_Sources"
        Root["Root Account Access Keys<br/>(Not Recommended)"]
        IAM["IAM User Access Keys<br/>(Recommended)"]
        Role["IAM Role<br/>(Best Practice for EC2)"]
    end
    
    subgraph "Credential_Configuration"
        EnvVars["Environment Variables<br/>AWS_ACCESS_KEY_ID<br/>AWS_SECRET_ACCESS_KEY"]
        CredsFile["~/.aws/credentials<br/>[default] profile"]
        EC2Meta["EC2 Instance Metadata<br/>(IAM Role)"]
    end
    
    subgraph "Required_Permissions"
        EC2Perms["EC2 Permissions:<br/>ec2:RunInstances<br/>ec2:TerminateInstances<br/>ec2:DescribeInstances<br/>ec2:DescribeImages"]
    end
    
    Root -.->|"Avoid"| EnvVars
    IAM -->|"Access Keys"| EnvVars
    IAM -->|"Access Keys"| CredsFile
    Role -->|"Automatic"| EC2Meta
    
    EnvVars -->|"Requires"| EC2Perms
    CredsFile -->|"Requires"| EC2Perms
    EC2Meta -->|"Has"| EC2Perms
```

**Recommended Credential Hierarchy:**

1. **IAM Role on EC2 (Best):** Attach IAM role to host instance with EC2 permissions
2. **IAM User Keys (Good):** Create dedicated IAM user with minimal EC2 permissions
3. **Root Account Keys (Avoid):** Security risk; not recommended for production

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:172-199]()

### Client VM Credentials

Client instances use fixed credentials for consistency:

- **Username:** `osworld-public-evaluation`
- **Password:** `osworld-public-evaluation`
- **Purpose:** Prevent weak password attacks, enable sudo operations

The password is required for:
- Proxy configuration requiring `sudo` privileges
- Task execution requiring elevated permissions
- VNC access authentication

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:336](), [OSWorld-main/README.md:189-192]()

## Monitoring and Debugging

### Web Monitoring Interface

The host instance runs a monitoring service on port 8080:

```mermaid
graph LR
    Dev["Developer Browser"]
    Monitor["Monitor Service<br/>monitor/main.py<br/>Host :8080"]
    
    subgraph "Monitored_Data"
        Tasks["Task Status<br/>Running/Completed"]
        Clients["Client List<br/>Instance IDs"]
        Results["Result Summary<br/>Success/Failure"]
        Logs["Execution Logs"]
    end
    
    Dev -->|"HTTP"| Monitor
    Monitor -->|"Displays"| Tasks
    Monitor -->|"Displays"| Clients
    Monitor -->|"Displays"| Results
    Monitor -->|"Displays"| Logs
```

Access via: `http://<host-public-ip>:8080`

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:314-330]()

### Direct VNC Access

Each client instance provides noVNC web access on port 5910:

- **URL:** `http://<client-public-ip>:5910/vnc.html`
- **Password:** `osworld-public-evaluation`
- **Purpose:** Real-time observation of agent actions and screen state
- **Use Case:** Debugging task failures, verifying agent behavior

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:333-336]()

## Cost and Performance Considerations

### Instance Costs

Typical AWS costs for evaluation:

| Component | Instance Type | Cost/Hour (us-east-1) | Purpose |
|-----------|---------------|----------------------|---------|
| Host | t3.large | $0.0832 | 5-15 parallel envs |
| Host | c4.8xlarge | $1.591 | >15 parallel envs |
| Client | t3.medium | $0.0416 | Single task execution |

**Example:** 369 tasks with 15 parallel clients (~1 hour):
- Host (t3.large): 1 hour × $0.0832 = $0.08
- Clients (t3.medium): 15 instances × 1 hour × $0.0416 = $0.62
- **Total:** ~$0.70

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:2]()

### Performance Benchmarks

| Configuration | Parallel Envs | Time for 369 Tasks | Cost Estimate |
|---------------|---------------|-------------------|---------------|
| Sequential | 1 | ~18 hours | $0.75 |
| Low Parallelism | 5 | ~4 hours | $0.83 |
| Medium Parallelism | 15 | ~1 hour | $0.70 |
| High Parallelism | 30 | ~30 minutes | $0.62 |

Optimal configuration balances time and cost based on requirements.

**Sources:** [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:2]()

## Comparison with Other Providers

### Provider Architecture Comparison

| Feature | VMware/VirtualBox | Docker | AWS |
|---------|-------------------|--------|-----|
| **Deployment** | Local desktop/laptop | Single server | Cloud multi-node |
| **Scaling** | Limited by host resources | Limited by host resources | Elastic (hundreds) |
| **Parallelism** | 1-5 environments | 1-20 environments | 5-100+ environments |
| **State Management** | VM snapshots (fast) | Container snapshots (fast) | Instance termination (slower) |
| **Network** | Local/bridged | Docker network | VPC with security groups |
| **Cost** | One-time license | Free (infrastructure cost) | Pay-per-hour |
| **Setup Complexity** | Medium | Low | High |
| **Best For** | Development, small-scale | CI/CD, medium-scale | Production, large-scale |

**Sources:** [OSWorld-main/README.md:43-103]()

### Use Case Recommendations

**Use AWS Provider When:**
- Running full benchmark evaluation (369 tasks)
- Time-sensitive evaluation needed (<1 hour)
- Training infrastructure requiring parallel environments
- Team evaluation with shared infrastructure
- Reproducing official benchmark results

**Use Other Providers When:**
- Development and debugging (VMware/VirtualBox)
- CI/CD integration (Docker)
- Limited budget (Docker/local)
- Simpler setup required (local providers)

**Sources:** [OSWorld-main/README.md:98-99](), [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:1-2]()

---

# Page: AWS Public Evaluation

# AWS Public Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md](OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md)

</details>



## Purpose and Scope

This page documents the AWS-based public evaluation platform for large-scale parallel execution of OSWorld benchmark tasks. The platform uses a Host-Client architecture where a central host instance manages multiple client instances that execute tasks in parallel, enabling completion of the full 369-task benchmark in under one hour with sufficient parallelization.

For general task execution information, see page 4. For VM provider configuration basics, see page 6. For non-AWS deployment options, see pages 6.1 (VMware), 6.2 (VirtualBox), and 6.3 (Docker with KVM).
</thinking>

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:1-11]()

## AWS Deployment Overview

Open-AgentRL supports two primary AWS deployment patterns:

1. **SageMaker Training Jobs**: Managed training using SageMaker Deep Learning Containers with pre-installed frameworks
2. **EC2 with EFA**: Self-managed EC2 instances (p4d.24xlarge, p5.48xlarge) with EFA networking for multi-node distributed training

Both patterns leverage specialized container builds that extend the base verl images with AWS-specific drivers and optimizations.

## Container Architecture for AWS

The AWS deployment strategy uses a layered container architecture that adds AWS-specific components on top of the base verl framework:

```mermaid
graph TB
    subgraph "Base Layer"
        AWS_DLC["AWS DLC Base<br/>763104351884.dkr.ecr.us-east-1.amazonaws.com/<br/>huggingface-pytorch-training:2.1.0<br/>Python 3.10, CUDA 12.1"]
        VERL_BASE["verlai/verl:app-verl0.5-sglang0.4.6.post5-mcore0.12.2"]
    end
    
    subgraph "AWS SageMaker Path"
        UNINSTALL_NV["Uninstall NV-PyTorch Fork<br/>pytorch-quantization<br/>torch-tensorrt<br/>transformer_engine"]
        INSTALL_TORCH["Install PyTorch 2.6.0<br/>vLLM 0.8.2<br/>flash-attn 2.7.4.post1"]
        INSTALL_VERL_SM["pip install verl[vllm] -U"]
        SAGEMAKER_IMAGE["SageMaker DLC Container<br/>Ready for training jobs"]
    end
    
    subgraph "EFA Extension Path"
        INSTALL_EFA["Install EFA Driver 1.40.0<br/>libfabric<br/>linux-image-generic"]
        INSTALL_OFI["Build AWS OFI NCCL 1.14.2<br/>--with-libfabric=/opt/amazon/efa<br/>--enable-platform-aws"]
        CONFIG_ENV["Configure Environment<br/>OMPI_MCA_pml=^cm,ucx<br/>FI_EFA_USE_HUGE_PAGE=0"]
        EFA_IMAGE["EFA-Enabled Container<br/>Ready for EC2 deployment"]
    end
    
    AWS_DLC --> UNINSTALL_NV
    UNINSTALL_NV --> INSTALL_TORCH
    INSTALL_TORCH --> INSTALL_VERL_SM
    INSTALL_VERL_SM --> SAGEMAKER_IMAGE
    
    VERL_BASE --> INSTALL_EFA
    INSTALL_EFA --> INSTALL_OFI
    INSTALL_OFI --> CONFIG_ENV
    CONFIG_ENV --> EFA_IMAGE
    
    SAGEMAKER_IMAGE -.can add.-> INSTALL_EFA
```

**Sources**: [docker/Dockerfile.ngc.vllm0.8.sagemaker:1-47](), [docker/Dockerfile.extention.awsefa:1-56]()

### SageMaker DLC Base Image

The SageMaker container starts from AWS's official Deep Learning Container base image, which provides a pre-configured environment:

| Component | Version | Purpose |
|-----------|---------|---------|
| Base Image | `763104351884.dkr.ecr.us-east-1.amazonaws.com/huggingface-pytorch-training:2.1.0` | AWS-maintained PyTorch environment |
| Python | 3.10 | Runtime environment |
| CUDA | 12.1 | GPU compute toolkit |
| Ubuntu | 20.04 | Operating system |

The build process removes incompatible NVIDIA-forked packages before installing compatible versions:

**Removed packages**: [docker/Dockerfile.ngc.vllm0.8.sagemaker:5-7]()
- `pytorch-quantization`
- `pytorch-triton`
- `torch-tensorrt`
- `transformer_engine` (replaced with compatible version)
- `flash_attn` (replaced with 2.7.4.post1)
- `apex`
- `megatron-core`

**Sources**: [docker/Dockerfile.ngc.vllm0.8.sagemaker:1-7]()

### EFA Extension Base Image

The EFA extension container starts from a verl application image and adds AWS networking components:

**Base image**: `verlai/verl:app-verl0.5-sglang0.4.6.post5-mcore0.12.2` [docker/Dockerfile.extention.awsefa:3]()

This approach allows the EFA extensions to be added to any verl application image, providing flexibility for different inference engines (vLLM vs SGLang) and verl versions.

**Sources**: [docker/Dockerfile.extention.awsefa:1-3]()

## Framework Installation Matrix

The following table shows the key framework versions installed in AWS containers:

| Framework | SageMaker DLC | EFA Extension | Notes |
|-----------|---------------|---------------|-------|
| PyTorch | 2.6.0 | Inherited from base | [docker/Dockerfile.ngc.vllm0.8.sagemaker:27]() |
| vLLM | 0.8.2 | Inherited from base | SageMaker-specific version |
| flash-attn | 2.7.4.post1 | Inherited from base | [docker/Dockerfile.ngc.vllm0.8.sagemaker:34]() |
| verl | Latest (pip install) | 0.5 | [docker/Dockerfile.ngc.vllm0.8.sagemaker:42]() |
| transformers | ≥4.49.0 | Inherited from base | [docker/Dockerfile.ngc.vllm0.8.sagemaker:28]() |
| EFA Driver | N/A | 1.40.0 | [docker/Dockerfile.extention.awsefa:10]() |
| AWS OFI NCCL | N/A | 1.14.2 | [docker/Dockerfile.extention.awsefa:11]() |

**Sources**: [docker/Dockerfile.ngc.vllm0.8.sagemaker:27-42](), [docker/Dockerfile.extention.awsefa:8-11]()

## AWS EFA Networking Architecture

Elastic Fabric Adapter (EFA) provides low-latency, high-throughput networking for multi-node distributed training on AWS EC2 instances. The integration involves three key components:

```mermaid
graph TB
    subgraph "Application Layer"
        VERL["verl Framework<br/>Distributed RL Training"]
        RAY["Ray<br/>Multi-node Coordination"]
    end
    
    subgraph "Communication Layer"
        NCCL["NCCL 2.25.1-1<br/>Collective Operations"]
        OFI_NCCL["AWS OFI NCCL 1.14.2<br/>libfabric plugin<br/>/opt/amazon/efa/lib/libnccl-net.so"]
    end
    
    subgraph "Fabric Layer"
        LIBFABRIC["Libfabric<br/>/opt/amazon/efa/lib/libfabric.so"]
        EFA_DRIVER["EFA Driver 1.40.0<br/>Kernel module bypass"]
    end
    
    subgraph "Hardware Layer"
        EFA_NIC["EFA Network Interface<br/>100 Gbps bandwidth<br/>Single-digit microsecond latency"]
    end
    
    VERL --> RAY
    RAY --> NCCL
    NCCL --> OFI_NCCL
    OFI_NCCL --> LIBFABRIC
    LIBFABRIC --> EFA_DRIVER
    EFA_DRIVER --> EFA_NIC
```

**Sources**: [docker/Dockerfile.extention.awsefa:8-51]()

### EFA Driver Installation Process

The EFA driver installation is automated through the `efa_installer.sh` script:

**Installation command**: [docker/Dockerfile.extention.awsefa:17-23]()
```bash
curl -O https://efa-installer.amazonaws.com/aws-efa-installer-${EFA_INSTALLER_VERSION}.tar.gz
tar -xf aws-efa-installer-${EFA_INSTALLER_VERSION}.tar.gz
cd aws-efa-installer
./efa_installer.sh -y -g --skip-kmod --skip-limit-conf --no-verify
```

**Key installation flags**:
- `-y`: Non-interactive installation
- `-g`: Install GPU-optimized libfabric
- `--skip-kmod`: Skip kernel module installation (handled by container host)
- `--skip-limit-conf`: Skip system limit configuration
- `--no-verify`: Skip package signature verification

**Sources**: [docker/Dockerfile.extention.awsefa:17-23]()

### AWS OFI NCCL Plugin Build

The AWS OFI NCCL plugin enables NCCL to communicate over libfabric, which provides the interface to EFA:

**Build configuration**: [docker/Dockerfile.extention.awsefa:26-39]()
```bash
./configure --prefix=/opt/amazon/efa \
    --with-libfabric=/opt/amazon/efa \
    --with-cuda=/usr/local/cuda \
    --enable-platform-aws \
    --with-mpi=/opt/amazon/openmpi
```

This configuration links the plugin to:
- EFA libfabric installation at `/opt/amazon/efa`
- CUDA toolkit at `/usr/local/cuda`
- AWS OpenMPI at `/opt/amazon/openmpi`

**Sources**: [docker/Dockerfile.extention.awsefa:26-39]()

## Environment Configuration

AWS deployments require specific environment variables to optimize networking and avoid conflicts with container networking:

### SageMaker Environment Variables

| Variable | Value | Purpose |
|----------|-------|---------|
| `MAX_JOBS` | 32 | Parallel compilation jobs [docker/Dockerfile.ngc.vllm0.8.sagemaker:10]() |
| `VLLM_WORKER_MULTIPROC_METHOD` | spawn | Process spawning method [docker/Dockerfile.ngc.vllm0.8.sagemaker:11]() |
| `HF_HUB_ENABLE_HF_TRANSFER` | 1 | Fast HuggingFace downloads [docker/Dockerfile.ngc.vllm0.8.sagemaker:14]() |
| `DEBIAN_FRONTEND` | noninteractive | Unattended package installation [docker/Dockerfile.ngc.vllm0.8.sagemaker:12]() |

**Sources**: [docker/Dockerfile.ngc.vllm0.8.sagemaker:10-14]()

### EFA Environment Variables

The EFA extension configures multiple environment variables for optimal networking performance:

**NCCL Configuration**: [docker/Dockerfile.extention.awsefa:8-13]()
```bash
NCCL_VERSION=2.25.1-1
FI_EFA_SET_CUDA_SYNC_MEMOPS=0
FI_PROVIDER=efa
```

**OpenMPI Configuration**: [docker/Dockerfile.extention.awsefa:46-49]()
```bash
OMPI_MCA_pml=^cm,ucx          # Exclude certain point-to-point layers
OMPI_MCA_btl=tcp,self         # Use TCP and loopback byte transport
OMPI_MCA_btl_tcp_if_exclude=lo,docker0,veth_def_agent
OPAL_PREFIX=/opt/amazon/openmpi
```

**Network Interface Configuration**: [docker/Dockerfile.extention.awsefa:50-51]()
```bash
NCCL_SOCKET_IFNAME=^docker,lo,veth_def_agent  # Exclude virtual interfaces
FI_EFA_USE_HUGE_PAGE=0                        # Disable huge pages (for compatibility)
```

These variables ensure that NCCL and MPI:
1. Use the physical EFA network interface (not Docker bridge or loopback)
2. Avoid virtual container networking interfaces
3. Configure memory operations appropriately for GPU-to-GPU transfers

**Sources**: [docker/Dockerfile.extention.awsefa:8-51]()

## Deployment Workflow

The following diagram shows the complete workflow for deploying training jobs on AWS:

```mermaid
graph TB
    subgraph "Container Registry"
        ECR["AWS ECR<br/>Store custom images<br/>763104351884.dkr.ecr.us-east-1.amazonaws.com"]
    end
    
    subgraph "Build Process"
        DOCKERFILE_SM["Dockerfile.ngc.vllm0.8.sagemaker<br/>Build SageMaker image"]
        DOCKERFILE_EFA["Dockerfile.extention.awsefa<br/>Build EFA extension"]
        BUILD_SM["docker build -t sm-verl:latest"]
        BUILD_EFA["docker build -t verl:awsefa"]
        PUSH["docker push to ECR"]
    end
    
    subgraph "Deployment Targets"
        SAGEMAKER["SageMaker Training Job<br/>Managed infrastructure<br/>Automatic logging to S3"]
        EC2_EFA["EC2 Cluster with EFA<br/>p4d.24xlarge or p5.48xlarge<br/>Multi-node setup"]
    end
    
    subgraph "Training Execution"
        DOCKER_RUN["docker run --ipc=host --privileged<br/>--gpus all --network=host<br/>--shm-size=1800gb"]
        VERL_TRAIN["verl Training Script<br/>Ray cluster coordination"]
    end
    
    DOCKERFILE_SM --> BUILD_SM
    DOCKERFILE_EFA --> BUILD_EFA
    BUILD_SM --> PUSH
    BUILD_EFA --> PUSH
    PUSH --> ECR
    
    ECR --> SAGEMAKER
    ECR --> EC2_EFA
    
    EC2_EFA --> DOCKER_RUN
    DOCKER_RUN --> VERL_TRAIN
```

**Sources**: [docker/Dockerfile.extention.awsefa:53-55](), [docker/Dockerfile.ngc.vllm0.8.sagemaker:1-47]()

### Docker Run Configuration for EFA

When deploying on EC2 instances with EFA, the container must be run with specific flags to access EFA interfaces and GPUs:

**Example command**: [docker/Dockerfile.extention.awsefa:55]()
```bash
docker run \
    --ipc=host \
    --privileged \
    --name verldev \
    --gpus all \
    --network=host \
    --shm-size=1800gb \
    -itd verl:awsefa
```

**Flag explanations**:
- `--ipc=host`: Share host IPC namespace for NCCL shared memory
- `--privileged`: Allow access to EFA network devices
- `--gpus all`: Expose all GPUs to container
- `--network=host`: Use host networking (required for EFA)
- `--shm-size=1800gb`: Large shared memory for model weights and gradients

**Sources**: [docker/Dockerfile.extention.awsefa:55]()

## Library Paths and Linking

The EFA installation modifies the dynamic linker configuration to ensure proper library loading:

**ld.so.conf updates**: [docker/Dockerfile.extention.awsefa:42-44]()
```bash
echo "/usr/local/lib" >> /etc/ld.so.conf.d/local.conf
echo "/opt/amazon/openmpi/lib" >> /etc/ld.so.conf.d/efa.conf
ldconfig
```

This configuration ensures:
1. `/usr/local/lib` is searched for custom-built libraries
2. `/opt/amazon/openmpi/lib` is searched for MPI libraries
3. `/opt/amazon/efa/lib` contains libfabric and OFI NCCL plugin

The complete library search path for NCCL over EFA:
```
/opt/amazon/efa/lib/libnccl-net.so → AWS OFI NCCL plugin
/opt/amazon/efa/lib/libfabric.so → Libfabric
/opt/amazon/openmpi/lib/libmpi.so → OpenMPI
```

**Sources**: [docker/Dockerfile.extention.awsefa:26-44]()

## Performance Considerations

AWS-specific optimizations improve training performance:

| Optimization | Impact | Configuration |
|-------------|--------|---------------|
| EFA bandwidth | 100 Gbps inter-node | Enabled via EFA driver |
| NCCL over EFA | Single-digit μs latency | `FI_PROVIDER=efa` |
| Huge pages disabled | Container compatibility | `FI_EFA_USE_HUGE_PAGE=0` |
| Host IPC | Reduced NCCL overhead | `--ipc=host` flag |
| Large shm | Support large models | `--shm-size=1800gb` |
| Network interface exclusion | Avoid routing conflicts | `NCCL_SOCKET_IFNAME` |

**Sources**: [docker/Dockerfile.extention.awsefa:46-51](), [docker/Dockerfile.extention.awsefa:55]()

## Version Compatibility Matrix

The AWS containers maintain specific version compatibility requirements:

| Component | SageMaker Version | EFA Version | Compatibility Notes |
|-----------|------------------|-------------|---------------------|
| EFA Installer | N/A | 1.40.0 | Latest stable release |
| AWS OFI NCCL | N/A | 1.14.2 | Compatible with EFA 1.40.0 |
| NCCL | Inherited | 2.25.1-1 | Must match NCCL version in base image |
| CUDA | 12.1 | 12.x | Must match host driver version |
| Python | 3.10 | 3.x | SageMaker requires 3.10+ |

**Sources**: [docker/Dockerfile.ngc.vllm0.8.sagemaker:2](), [docker/Dockerfile.extention.awsefa:8-11]()

---

# Page: AWS Infrastructure Setup

# AWS Infrastructure Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md](OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md)

</details>



This document guides you through the foundational AWS infrastructure required for OSWorld's large-scale parallel evaluation system. It covers creating and configuring the host instance, security groups, VPC networking, and access credentials. For information about configuring software on these instances, see [Host and Client Configuration](#7.2). For running evaluations, see [Running Large-Scale Evaluations](#7.3).

## Overview

OSWorld's AWS infrastructure follows a Host-Client architecture where a central host instance manages multiple client VM instances that execute tasks in parallel. All components must be properly configured within the same VPC subnet with appropriate security group rules to enable communication between hosts and clients.

The infrastructure consists of:
- **Host Instance**: Central controller (t3.medium to c4.8xlarge) running OSWorld code and managing client lifecycle
- **Client Instances**: Worker nodes launched from pre-configured AMIs executing tasks via `osworld.service`
- **VPC and Subnet**: Network isolation layer (`AWS_SUBNET_ID`)
- **Security Group**: Port access control (`AWS_SECURITY_GROUP_ID`)
- **Access Credentials**: IAM credentials for programmatic EC2 management

## AWS Infrastructure Architecture

The following diagram shows how AWS infrastructure components relate to OSWorld's code entities:

```mermaid
graph TB
    subgraph "AWS Cloud - VPC (AWS_SUBNET_ID)"
        Host["Host EC2 Instance<br/>Ubuntu 24.04 LTS<br/>t3.medium - c4.8xlarge"]
        
        subgraph "Client Auto-Scaling"
            ClientAMI["Pre-configured AMI<br/>IMAGE_ID_MAP<br/>manager.py:114-122"]
            Client1["Client Instance 1<br/>osworld.service<br/>Port 5000, 5910, 9222"]
            Client2["Client Instance 2<br/>osworld.service<br/>Port 5000, 5910, 9222"]
            ClientN["Client Instance N<br/>osworld.service<br/>Port 5000, 5910, 9222"]
        end
        
        SG["Security Group<br/>AWS_SECURITY_GROUP_ID<br/>8 Inbound Rules<br/>1 Outbound Rule"]
    end
    
    subgraph "AWS EC2 API"
        EC2Control["EC2 Control Plane<br/>Launch/Terminate<br/>via AWS_ACCESS_KEY_ID<br/>AWS_SECRET_ACCESS_KEY"]
    end
    
    subgraph "Environment Variables"
        EnvVars["AWS_ACCESS_KEY_ID<br/>AWS_SECRET_ACCESS_KEY<br/>AWS_REGION<br/>AWS_SECURITY_GROUP_ID<br/>AWS_SUBNET_ID"]
    end
    
    Host -->|"Manages via"| EC2Control
    EC2Control -->|"Launches from"| ClientAMI
    ClientAMI -->|"Creates"| Client1
    ClientAMI -->|"Creates"| Client2
    ClientAMI -->|"Creates"| ClientN
    
    SG -->|"Protects"| Host
    SG -->|"Protects"| Client1
    SG -->|"Protects"| Client2
    SG -->|"Protects"| ClientN
    
    EnvVars -->|"Configures"| Host
    EnvVars -->|"Authenticates to"| EC2Control
    
    Host -.->|"Task Distribution<br/>172.31.0.0/16"| Client1
    Host -.->|"Task Distribution<br/>172.31.0.0/16"| Client2
    Host -.->|"Task Distribution<br/>172.31.0.0/16"| ClientN
```

**Sources:** 
- [PUBLIC_EVALUATION_GUIDELINE.md:1-128]()
- [desktop_env/providers/aws/manager.py:114-122]()

## Host Instance Setup

### Instance Type Selection

The host instance requirements scale with the number of parallel client environments:

| Parallel Environments | Recommended Instance Type | vCPUs | Memory |
|----------------------|---------------------------|-------|---------|
| < 5 (`--num_envs` < 5) | t3.medium | 2 | 4 GB |
| < 15 (`--num_envs` < 15) | t3.large | 2 | 8 GB |
| ≥ 15 (`--num_envs` ≥ 15) | c4.8xlarge | 36 | 60 GB |

### AMI and Storage Configuration

- **AMI**: Ubuntu Server 24.04 LTS (HVM), SSD Volume Type
- **Storage**: Minimum 50 GB, scale based on planned experiments and result storage
- **Monitoring Port**: Port 8080 for web monitoring service (optional but recommended)

### SSH Key Management

1. During instance launch, create a new key pair (e.g., `osworld-host-key.pem`)
2. Download and secure the key:
   ```bash
   chmod 400 /path/to/osworld-host-key.pem
   ```
3. Connect via SSH:
   ```bash
   ssh -i /path/to/osworld-host-key.pem ubuntu@<host-public-dns>
   ```

**Sources:**
- [PUBLIC_EVALUATION_GUIDELINE.md:17-81]()

## Security Group Configuration

The security group (`AWS_SECURITY_GROUP_ID`) controls network access to both host and client instances. OSWorld requires specific port configurations for its various services.

### Security Group Rules Diagram

```mermaid
graph LR
    subgraph "External Access (0.0.0.0/0)"
        SSH["SSH Client<br/>Port 22"]
        VNC["VNC Browser<br/>Port 5910"]
    end
    
    subgraph "Security Group Rules"
        InboundPublic["Public Inbound<br/>SSH: 22<br/>VNC: 5910"]
        InboundVPC["VPC Inbound<br/>172.31.0.0/16<br/>HTTP: 80<br/>Backend: 5000<br/>VNC Service: 8006<br/>VLC: 8080<br/>Service: 8081<br/>Chrome CDP: 9222"]
        OutboundAll["Outbound All<br/>0.0.0.0/0"]
    end
    
    subgraph "Instance Services"
        SSHService["SSH Daemon<br/>22"]
        HTTPServer["HTTP Server<br/>5000"]
        VNCServer["VNC/NoVNC<br/>5910, 8006"]
        ChromeCDP["Chrome CDP<br/>9222"]
        VLCService["VLC Service<br/>8080"]
        OtherService["Other Services<br/>80, 8081"]
    end
    
    SSH -->|"Allowed"| InboundPublic
    VNC -->|"Allowed"| InboundPublic
    InboundPublic --> SSHService
    InboundPublic --> VNCServer
    
    InboundVPC --> HTTPServer
    InboundVPC --> VNCServer
    InboundVPC --> ChromeCDP
    InboundVPC --> VLCService
    InboundVPC --> OtherService
    
    OutboundAll -->|"All Protocols"| Internet["Internet<br/>0.0.0.0/0"]
```

### Required Inbound Rules

| Type | Protocol | Port Range | Source | Purpose |
|------|----------|------------|--------|---------|
| SSH | TCP | 22 | 0.0.0.0/0 | SSH access for administration |
| HTTP | TCP | 80 | 172.31.0.0/16 | HTTP traffic within VPC |
| Custom TCP | TCP | 5000 | 172.31.0.0/16 | OSWorld backend service (PythonController) |
| Custom TCP | TCP | 5910 | 0.0.0.0/0 | NoVNC web-based visualization |
| Custom TCP | TCP | 8006 | 172.31.0.0/16 | VNC service port |
| Custom TCP | TCP | 8080 | 172.31.0.0/16 | VLC service and monitoring |
| Custom TCP | TCP | 8081 | 172.31.0.0/16 | Additional service port |
| Custom TCP | TCP | 9222 | 172.31.0.0/16 | Chrome DevTools Protocol |

### Required Outbound Rules

| Type | Protocol | Port Range | Destination | Purpose |
|------|----------|------------|-------------|---------|
| All traffic | All | All | 0.0.0.0/0 | Unrestricted outbound (proxy, API calls, downloads) |

**Important**: Port 5000 enables communication between the host and `PythonController` on client instances. Port 9222 is required for Chrome automation tasks. Port 5910 allows direct VNC observation during execution. Misconfiguration will cause task failures.

**Sources:**
- [PUBLIC_EVALUATION_GUIDELINE.md:130-157]()

## VPC and Subnet Configuration

Both host and client instances must reside in the same VPC subnet to enable internal communication on the 172.31.0.0/16 network.

### Network Topology

```mermaid
graph TB
    subgraph "AWS VPC"
        subgraph "Subnet (AWS_SUBNET_ID)"
            HostVM["Host Instance<br/>Private: 172.31.x.x<br/>Public: Elastic IP"]
            
            subgraph "Client Fleet"
                C1["Client 1<br/>172.31.x.x"]
                C2["Client 2<br/>172.31.x.x"]
                CN["Client N<br/>172.31.x.x"]
            end
        end
        
        IGW["Internet Gateway"]
        RouteTable["Route Table"]
    end
    
    External["External Access<br/>Developer SSH/VNC"]
    
    HostVM -->|"Internal 172.31.0.0/16"| C1
    HostVM -->|"Internal 172.31.0.0/16"| C2
    HostVM -->|"Internal 172.31.0.0/16"| CN
    
    HostVM --> IGW
    C1 --> IGW
    C2 --> IGW
    CN --> IGW
    
    IGW --> RouteTable
    RouteTable --> External
```

### Configuration Steps

1. **Launch Host Instance**: During host instance creation in the EC2 console, note the automatically assigned VPC and Subnet
2. **Record Subnet ID**: Navigate to the instance details → Network tab → find **Subnet ID** (format: `subnet-xxxxxxxxx`)
3. **Set Environment Variable**: Export `AWS_SUBNET_ID` on the host machine before launching clients

The subnet configuration ensures:
- Internal communication between host and clients on 172.31.0.0/16
- Security group rules for ports 5000, 9222, etc., apply to this internal network
- Client instances launched programmatically inherit the same subnet

**Sources:**
- [PUBLIC_EVALUATION_GUIDELINE.md:158-169]()

## AWS Access Credentials

Programmatic client instance management requires AWS access credentials with EC2 permissions.

### Credential Generation

```mermaid
graph TB
    subgraph "AWS Console"
        Account["AWS Account<br/>Top-right dropdown"]
        SecurityCreds["Security Credentials"]
        AccessKeySection["Access Keys Section"]
        
        IAMUsers["IAM Service<br/>Users"]
        UserSelect["Select/Create User"]
        UserSecCreds["User Security Credentials"]
    end
    
    subgraph "Credential Output"
        AccessKey["AWS_ACCESS_KEY_ID<br/>(20 chars alphanumeric)"]
        SecretKey["AWS_SECRET_ACCESS_KEY<br/>(40 chars base64)"]
    end
    
    subgraph "Host Environment"
        EnvExport["export AWS_ACCESS_KEY_ID=...<br/>export AWS_SECRET_ACCESS_KEY=...<br/>export AWS_REGION=..."]
    end
    
    subgraph "Code Usage"
        ManagerPy["desktop_env/providers/aws/manager.py<br/>boto3.client('ec2')<br/>Uses env credentials"]
    end
    
    Account --> SecurityCreds
    SecurityCreds --> AccessKeySection
    AccessKeySection -->|"Create Access Key"| AccessKey
    AccessKeySection -->|"Create Access Key"| SecretKey
    
    Account -.->|"Alternative (Recommended)"| IAMUsers
    IAMUsers --> UserSelect
    UserSelect --> UserSecCreds
    UserSecCreds -->|"Create Access Key"| AccessKey
    UserSecCreds -->|"Create Access Key"| SecretKey
    
    AccessKey --> EnvExport
    SecretKey --> EnvExport
    EnvExport --> ManagerPy
```

### Generation Methods

**Method 1: Root Account (Quick but less secure)**
1. Click account dropdown (top-right corner) → **Security Credentials**
2. Navigate to **Access keys** section
3. Click **Create access key**
4. Download or copy the Access Key ID and Secret Access Key

**Method 2: IAM User (Recommended for production)**
1. Navigate to **IAM** → **Users**
2. Select existing user or create new IAM user with EC2 permissions
3. Go to **Security credentials** tab
4. Click **Create access key**
5. Choose use case: "Command Line Interface (CLI)"
6. Download credentials

**Security Best Practices:**
- Use IAM users with minimal required permissions (EC2 launch, terminate, describe)
- Never commit credentials to version control
- Rotate access keys regularly
- Consider IAM roles for production environments

**Sources:**
- [PUBLIC_EVALUATION_GUIDELINE.md:171-199]()

## Pre-configured Client AMIs

OSWorld provides pre-configured AMI images in different regions, eliminating the need for manual client setup.

### AMI Configuration Map

The available AMIs are defined in the provider manager:

```
IMAGE_ID_MAP = {
    "us-east-1": {
        (1920, 1080): "ami-0d23263edb96951d8"
    },
    "ap-east-1": {
        (1920, 1080): "ami-0c092a5b8be4116f5"
    }
}
```

These AMIs include:
- Ubuntu 22.04 with desktop environment
- Pre-installed OSWorld server components
- `osworld.service` systemd service
- HTTP server (port 5000)
- VNC server (port 5910)
- Chrome with remote debugging (port 9222)
- All required dependencies and configurations

If you need AMIs in additional regions, contact the OSWorld team for migration assistance.

**Sources:**
- [PUBLIC_EVALUATION_GUIDELINE.md:107-128]()
- [desktop_env/providers/aws/manager.py:114-122]()

## Environment Variables Configuration

All AWS infrastructure parameters must be exported as environment variables on the host instance before launching evaluations.

### Required Environment Variables

```bash
# AWS Authentication
export AWS_ACCESS_KEY_ID="AKIA..."          # From IAM/Security Credentials
export AWS_SECRET_ACCESS_KEY="..."         # From IAM/Security Credentials

# AWS Region
export AWS_REGION="us-east-1"              # Must match AMI region

# Network Configuration
export AWS_SECURITY_GROUP_ID="sg-xxxx"     # From Security Group setup
export AWS_SUBNET_ID="subnet-xxxx"         # From VPC configuration
```

### Environment Variables Data Flow

```mermaid
graph LR
    subgraph "Infrastructure Setup"
        EC2Console["EC2 Console<br/>Instance Launch"]
        SecurityGroup["Security Group<br/>Configuration"]
        VPCConfig["VPC Network<br/>Configuration"]
        IAMCreds["IAM Access Keys<br/>Generation"]
    end
    
    subgraph "Environment Variables"
        AccessKeyID["AWS_ACCESS_KEY_ID"]
        SecretKey["AWS_SECRET_ACCESS_KEY"]
        Region["AWS_REGION"]
        SecurityGroupID["AWS_SECURITY_GROUP_ID"]
        SubnetID["AWS_SUBNET_ID"]
    end
    
    subgraph "Code Components"
        Manager["desktop_env/providers/aws/manager.py"]
        AWSProvider["AWSHostClientProvider"]
        Boto3["boto3.client('ec2')"]
    end
    
    IAMCreds -->|"Exported to"| AccessKeyID
    IAMCreds -->|"Exported to"| SecretKey
    EC2Console -->|"Default/Selected"| Region
    SecurityGroup -->|"Record ID"| SecurityGroupID
    VPCConfig -->|"Record ID"| SubnetID
    
    AccessKeyID --> Manager
    SecretKey --> Manager
    Region --> Manager
    SecurityGroupID --> Manager
    SubnetID --> Manager
    
    Manager --> AWSProvider
    AWSProvider -->|"Authenticates with"| Boto3
    Boto3 -->|"Launches Instances in"| SubnetID
    Boto3 -->|"Applies"| SecurityGroupID
```

### Variable Validation

The AWS provider validates these environment variables during initialization. Missing or invalid values will cause client launch failures with clear error messages.

**Optional Environment Variables:**
```bash
export OPENAI_API_KEY_CUA="..."           # For OpenAI agents
export ANTHROPIC_API_KEY="..."            # For Anthropic agents
export DASHSCOPE_API_KEY="..."            # For Qwen agents
```

**Sources:**
- [PUBLIC_EVALUATION_GUIDELINE.md:252-264]()

## Instance Connectivity Verification

After infrastructure setup, verify connectivity before launching evaluations:

### Verification Checklist

1. **SSH Access**
   ```bash
   ssh -i osworld-host-key.pem ubuntu@<host-public-dns>
   ```
   Expected: Successful connection to host instance

2. **Environment Variables**
   ```bash
   echo $AWS_ACCESS_KEY_ID
   echo $AWS_SECURITY_GROUP_ID
   echo $AWS_SUBNET_ID
   ```
   Expected: All variables display correct values

3. **Security Group Rules**
   - Verify 8 inbound rules configured
   - Confirm VPC CIDR (172.31.0.0/16) for internal ports
   - Check 0.0.0.0/0 access for SSH (22) and VNC (5910)

4. **VPC Configuration**
   - Host and clients in same subnet
   - Internet Gateway attached for external access

**Next Steps:** With infrastructure configured, proceed to [Host and Client Configuration](#7.2) to set up OSWorld software, proxy settings, and Google Drive integration.

**Sources:**
- [PUBLIC_EVALUATION_GUIDELINE.md:34-81]()

---

# Page: Host and Client Configuration

# Host and Client Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md](OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md)

</details>



This page documents the configuration of host and client instances in the AWS-based public evaluation architecture. It covers the software setup on the host instance, the pre-configured AMI client images, environment variables, and integration with external services (Google Drive, proxy providers).

For information about creating the underlying AWS infrastructure (EC2 instances, security groups, VPCs), see [AWS Infrastructure Setup](#7.1). For details on executing evaluations across multiple clients, see [Running Large-Scale Evaluations](#7.3).

---

## Overview of Host-Client Architecture

The AWS public evaluation system uses a Host-Client pattern where a central host instance orchestrates task execution across multiple ephemeral client instances.

### Architecture Components

```mermaid
graph TB
    subgraph "Host Instance"
        HostOS["Ubuntu 24.04 LTS"]
        OSWorldCode["OSWorld Repository<br/>run_multienv_*.py"]
        PythonEnv["Python ≥3.10<br/>requirements.txt"]
        EnvVars["Environment Variables<br/>AWS_*, API Keys"]
        ProxyConfig["evaluation_examples/settings/proxy/<br/>dataimpulse.json"]
        GDriveConfig["credentials.json<br/>OAuth2.0 Tokens"]
        MonitorTool["monitor/<br/>Web UI :8080"]
    end
    
    subgraph "Provider Manager Code"
        AWSManager["desktop_env/providers/aws/manager.py"]
        ImageIDMap["IMAGE_ID_MAP<br/>Region → AMI mappings"]
    end
    
    subgraph "Client Instance (Ephemeral)"
        ClientAMI["Pre-configured AMI<br/>ami-0d23263edb96951d8"]
        UbuntuClient["Ubuntu 22.04"]
        OSWorldService["osworld.service<br/>systemd service"]
        HTTPServer["server/app.py :5000"]
        VNCServer["x11vnc :5910<br/>NoVNC :5910/vnc.html"]
        ChromeCDP["Chrome :9222<br/>DevTools Protocol"]
        ClientSetup["Desktop Apps<br/>LibreOffice, GIMP, VLC, etc."]
    end
    
    HostOS --> OSWorldCode
    OSWorldCode --> PythonEnv
    OSWorldCode --> EnvVars
    OSWorldCode --> ProxyConfig
    OSWorldCode --> GDriveConfig
    OSWorldCode --> MonitorTool
    
    OSWorldCode --> AWSManager
    AWSManager --> ImageIDMap
    
    EnvVars -.->|"AWS_ACCESS_KEY_ID<br/>AWS_SECRET_ACCESS_KEY"| AWSManager
    EnvVars -.->|"AWS_SECURITY_GROUP_ID<br/>AWS_SUBNET_ID"| AWSManager
    
    AWSManager -->|"Launches via EC2 API"| ClientAMI
    
    ClientAMI --> UbuntuClient
    UbuntuClient --> OSWorldService
    OSWorldService --> HTTPServer
    UbuntuClient --> VNCServer
    UbuntuClient --> ChromeCDP
    UbuntuClient --> ClientSetup
    
    OSWorldCode -->|"Commands via HTTP :5000"| HTTPServer
    MonitorTool -->|"Observes"| OSWorldCode
```

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:1-127](), [OSWorld-main/desktop_env/providers/aws/manager.py]()

---

## Host Instance Configuration

### Software Stack Setup

The host instance serves as the control plane for executing OSWorld evaluations. It must be configured with the OSWorld codebase and all necessary dependencies.

#### Installation Steps

| Step | Action | Command/File |
|------|--------|--------------|
| 1 | Clone repository | `git clone https://github.com/xlang-ai/OSWorld` |
| 2 | Navigate to directory | `cd OSWorld` |
| 3 | Optional: Create conda env | `conda create -n osworld python=3.10` |
| 4 | Install dependencies | `pip install -r requirements.txt` |

**Python Version Requirement**: Python ≥ 3.10

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:84-99]()

#### Dependency Installation Issues

Common installation issues can be resolved using `apt install` for system-level dependencies. The guide suggests using AI-assisted debugging tools for environment-specific issues.

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:101-103]()

### Instance Type Recommendations

The host instance type should be selected based on the desired parallelization level:

| Parallel Environments (`--num_envs`) | Recommended Instance Type | vCPUs | Memory |
|--------------------------------------|---------------------------|-------|--------|
| < 5 | `t3.medium` | 2 | 4 GiB |
| < 15 | `t3.large` | 2 | 8 GiB |
| ≥ 15 | `c4.8xlarge` | 36 | 60 GiB |

**Storage**: Minimum 50GB recommended, adjusted based on number of planned experiments.

**AMI**: Ubuntu Server 24.04 LTS (HVM), SSD Volume Type recommended.

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:18-25]()

---

## Client Instance AMI Configuration

### Pre-configured AMI Images

OSWorld provides pre-configured AMI images that include all necessary software and services. These images eliminate the need for manual client setup.

#### AMI Regional Distribution

```mermaid
graph LR
    subgraph "desktop_env/providers/aws/manager.py"
        ImageIDMap["IMAGE_ID_MAP dictionary"]
    end
    
    subgraph "us-east-1 Region"
        USEastAMI["ami-0d23263edb96951d8<br/>Resolution: 1920x1080"]
    end
    
    subgraph "ap-east-1 Region"
        APEastAMI["ami-0c092a5b8be4116f5<br/>Resolution: 1920x1080"]
    end
    
    ImageIDMap -->|"us-east-1: (1920, 1080)"| USEastAMI
    ImageIDMap -->|"ap-east-1: (1920, 1080)"| APEastAMI
```

The `IMAGE_ID_MAP` in [desktop_env/providers/aws/manager.py:114-122]() maps AWS regions and screen resolutions to specific AMI IDs.

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:111-123](), [OSWorld-main/desktop_env/providers/aws/manager.py]()

### Client AMI Contents

Each pre-configured client AMI includes:

| Component | Description | Port/Location |
|-----------|-------------|---------------|
| `osworld.service` | Systemd service that executes commands from host | N/A |
| HTTP Server | Backend service for command execution | :5000 |
| x11vnc | VNC server for remote desktop access | :5910 |
| NoVNC | Browser-based VNC client | :5910/vnc.html |
| Chrome with CDP | Browser with DevTools Protocol enabled | :9222 |
| Desktop Applications | LibreOffice, GIMP, VLC, VSCode, etc. | N/A |

**Default VNC Password**: `osworld-public-evaluation` (configured in AMI to prevent unauthorized access)

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:9-10](), [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:334-336]()

### Service Architecture on Client

```mermaid
graph TB
    subgraph "Client Instance Boot"
        Systemd["systemd"]
    end
    
    subgraph "OSWorld Service Stack"
        OSWorldService["osworld.service<br/>Auto-starts on boot"]
        ServerApp["desktop_env/server/app.py<br/>Flask HTTP server"]
    end
    
    subgraph "Supporting Services"
        X11VNC["x11vnc<br/>Display :0 → :5910"]
        NoVNC["NoVNC<br/>WebSocket bridge"]
        Chrome["google-chrome<br/>--remote-debugging-port=9222"]
    end
    
    subgraph "Service Ports"
        Port5000["TCP :5000<br/>HTTP API"]
        Port5910["TCP :5910<br/>VNC/NoVNC"]
        Port9222["TCP :9222<br/>Chrome CDP"]
    end
    
    Systemd -->|"Starts"| OSWorldService
    OSWorldService --> ServerApp
    
    Systemd -.->|"Also manages"| X11VNC
    Systemd -.->|"Also manages"| NoVNC
    Systemd -.->|"Also manages"| Chrome
    
    ServerApp --> Port5000
    X11VNC --> Port5910
    NoVNC --> Port5910
    Chrome --> Port9222
```

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:9-10](), [OSWorld-main/desktop_env/server]()

### Customizing AMI Images

To add functionality to client images or reconfigure from scratch, refer to the server configuration files and instructions at [desktop_env/server/]().

For migration of AMIs to additional regions, contact the OSWorld team.

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:125-127]()

---

## Environment Variable Configuration

### Required Environment Variables

The host instance requires specific environment variables to interact with AWS and launch client instances programmatically.

#### AWS Credentials and Configuration

```mermaid
graph TB
    subgraph "Environment Variables (Host)"
        AWSAccessKey["AWS_ACCESS_KEY_ID"]
        AWSSecretKey["AWS_SECRET_ACCESS_KEY"]
        AWSRegion["AWS_REGION<br/>default: us-east-1"]
        AWSSecurityGroup["AWS_SECURITY_GROUP_ID"]
        AWSSubnet["AWS_SUBNET_ID"]
    end
    
    subgraph "AWS Provider Manager"
        AWSManager["desktop_env/providers/aws/manager.py"]
        EC2Client["boto3.client('ec2')"]
    end
    
    subgraph "Client Instance Launch"
        RunInstances["run_instances()<br/>API call"]
        InstanceConfig["Configuration:<br/>- AMI from IMAGE_ID_MAP<br/>- SecurityGroupIds<br/>- SubnetId<br/>- InstanceType"]
    end
    
    AWSAccessKey -->|"Authentication"| EC2Client
    AWSSecretKey -->|"Authentication"| EC2Client
    AWSRegion -->|"Endpoint selection"| EC2Client
    
    EC2Client --> AWSManager
    AWSManager --> RunInstances
    
    AWSSecurityGroup -->|"SecurityGroupIds"| InstanceConfig
    AWSSubnet -->|"SubnetId"| InstanceConfig
    
    RunInstances --> InstanceConfig
```

**Export Commands**:

```bash
export AWS_ACCESS_KEY_ID="your_access_key"
export AWS_SECRET_ACCESS_KEY="your_security_access_key"
export AWS_REGION="your_aws_region"  # e.g., us-east-1
export AWS_SECURITY_GROUP_ID="sg-xxxx"
export AWS_SUBNET_ID="subnet-xxxx"
```

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:254-264]()

#### API Keys for Agent Models (Optional)

Depending on the agent implementation being evaluated, additional API keys may be required:

| Environment Variable | Provider | Used By |
|---------------------|----------|---------|
| `OPENAI_API_KEY_CUA` | OpenAI | `run_multienv_openaicua.py` |
| `ANTHROPIC_API_KEY` | Anthropic | `run_multienv_claude.py` |
| `DASHSCOPE_API_KEY` | Alibaba Qwen | Qwen-based agents |
| `DOUBAO_API_KEY`, `DOUBAO_API_URL` | ByteDance | ByteDance UI_TARS agents |

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:255-259]()

### Obtaining AWS Credentials

AWS access keys can be obtained through two methods:

#### Method 1: Root Account Security Credentials

1. Click **Security Credentials** from account dropdown (top-right corner)
2. Navigate to **Access keys** section
3. Click **"Create access key"**
4. Download Access Key ID and Secret Access Key

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:172-183]()

#### Method 2: IAM User (Recommended)

1. Navigate to **IAM** in AWS Console
2. Click **Users** → select username or create new IAM user
3. Go to **Security credentials** tab
4. Click **Create access key**
5. Choose use case (e.g., "Command Line Interface (CLI)")
6. Download/copy Access Key ID and Secret Access Key

**Note**: For production environments, IAM roles are preferred over access keys when possible. Create dedicated IAM users with minimal required permissions rather than using root account credentials.

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:186-197]()

---

## Google Drive Integration

### Purpose

Google Drive integration is required for the 8 tasks in OSWorld that involve Google Drive file operations. This integration uses OAuth2.0 authentication.

### Configuration Location

Credentials must be placed at the OSWorld repository root as `credentials.json`.

### Setup Process

Follow the detailed instructions in [ACCOUNT_GUIDELINE](ACCOUNT_GUIDELINE.md), specifically the section "Generating `credentials.json` for Public Eval".

### Optional During Development

This integration can be skipped during the debugging stage, as it affects only a small subset of tasks. However, it is required for complete public evaluation.

**Note**: Google's policy changes have made this setup increasingly complex.

```mermaid
graph TB
    subgraph "Google Cloud Console"
        GCPProject["Create GCP Project"]
        EnableAPI["Enable Google Drive API"]
        OAuthConsent["Configure OAuth Consent Screen"]
        CreateCreds["Create OAuth2.0 Credentials"]
        DownloadJSON["Download credentials.json"]
    end
    
    subgraph "Host Instance"
        CredFile["credentials.json<br/>at repository root"]
        OSWorldCode["OSWorld task execution"]
    end
    
    subgraph "Client Instance"
        GDriveTasks["8 Google Drive tasks"]
        APIRequests["Google Drive API calls"]
    end
    
    GCPProject --> EnableAPI
    EnableAPI --> OAuthConsent
    OAuthConsent --> CreateCreds
    CreateCreds --> DownloadJSON
    
    DownloadJSON --> CredFile
    
    CredFile -.->|"Copied to clients"| OSWorldCode
    OSWorldCode --> GDriveTasks
    GDriveTasks --> APIRequests
```

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:206-213]()

---

## Proxy Configuration

### Purpose and Scope

Proxy configuration enables OSWorld tasks that require specific geographic IP addresses (primarily US residential IPs) or tasks that are sensitive to the execution environment's network identity.

### Proxy Provider: DataImpulse

OSWorld uses DataImpulse as the recommended proxy provider for residential IP addresses.

#### Setup Steps

| Step | Action | Details |
|------|--------|---------|
| 1 | Register | Create account at [DataImpulse](https://dataimpulse.com/) |
| 2 | Purchase package | US residential IP package (~$1 per 1GB) |
| 3 | Configure credentials | Edit `evaluation_examples/settings/proxy/dataimpulse.json` |

#### Configuration File Structure

File: `evaluation_examples/settings/proxy/dataimpulse.json`

```json
[
    {
        "host": "gw.dataimpulse.com",
        "port": 823,
        "username": "your_username",
        "password": "your_password",
        "protocol": "http",
        "provider": "dataimpulse",
        "type": "residential",
        "country": "US",
        "note": "Dataimpulse Residential Proxy"
    }
]
```

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:215-236]()

### Proxy Integration with DesktopEnv

```mermaid
graph TB
    subgraph "Task Configuration"
        TaskJSON["Task config.json<br/>proxy: true"]
    end
    
    subgraph "DesktopEnv Initialization"
        DesktopEnvInit["DesktopEnv(...,<br/>enable_proxy=True)"]
        ProxyLoader["Load proxy config from<br/>evaluation_examples/settings/proxy/"]
    end
    
    subgraph "Task Execution"
        ProxySensitive["Proxy-sensitive tasks<br/>(Chrome domain)"]
        NonProxySensitive["Non-proxy tasks"]
    end
    
    subgraph "Network Configuration"
        ProxyWrap["Apply proxy wrapper"]
        DirectAccess["Direct network access"]
    end
    
    TaskJSON -->|"Task metadata"| DesktopEnvInit
    DesktopEnvInit --> ProxyLoader
    
    ProxyLoader --> ProxySensitive
    ProxyLoader --> NonProxySensitive
    
    ProxySensitive --> ProxyWrap
    NonProxySensitive --> DirectAccess
    
    ProxyWrap -.->|"Routes through"| DataImpulse["DataImpulse<br/>gw.dataimpulse.com:823"]
```

**Automatic Proxy Application**: OSWorld automatically applies proxy configuration to tasks marked with `"proxy": true` in their JSON configuration when `enable_proxy=True` in DesktopEnv initialization. Other tasks are unaffected.

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:237-248]()

### Disabling Proxy

To disable proxy functionality entirely, set `enable_proxy=False` in the experiment script:

```python
env = DesktopEnv(
    ...
    enable_proxy=False,
    ...
)
```

**Warning**: Disabling proxy will cause some Chrome domain tasks to fail.

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:239-250]()

---

## Configuration Workflow

### Complete Setup Process

```mermaid
sequenceDiagram
    participant Admin as Administrator
    participant Host as Host Instance
    participant AWS as AWS EC2 API
    participant Client as Client Instance
    
    Note over Admin,Client: Phase 1: Host Setup
    Admin->>Host: SSH connection
    Admin->>Host: Clone OSWorld repo
    Admin->>Host: Install dependencies (pip install -r requirements.txt)
    Admin->>Host: Configure proxy (dataimpulse.json)
    Admin->>Host: Add Google credentials (credentials.json)
    Admin->>Host: Export environment variables
    
    Note over Admin,Client: Phase 2: Verify Configuration
    Admin->>Host: Check environment variables (echo $AWS_*)
    Admin->>Host: Verify proxy config exists
    Admin->>Host: Test AWS credentials
    
    Note over Admin,Client: Phase 3: Client Launch Test
    Host->>AWS: Authenticate (AWS_ACCESS_KEY_ID)
    AWS-->>Host: Authentication confirmed
    Host->>AWS: run_instances() with AMI from IMAGE_ID_MAP
    AWS->>Client: Launch instance in AWS_SUBNET_ID
    AWS->>Client: Apply AWS_SECURITY_GROUP_ID
    Client->>Client: Boot and start osworld.service
    Client-->>Host: Services ready (HTTP :5000, VNC :5910, CDP :9222)
    
    Note over Admin,Client: Phase 4: Validation
    Admin->>Client: Test VNC access (:5910/vnc.html)
    Admin->>Client: Test HTTP service (:5000/health)
    Host->>Client: Execute test command
    Client-->>Host: Command result
```

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:84-264]()

---

## Troubleshooting

### Common Configuration Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Missing AWS credentials | "Unable to locate credentials" error | Verify `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` are exported |
| Wrong region | "AMI not found" error | Ensure `AWS_REGION` matches available IMAGE_ID_MAP keys |
| Security group misconfigured | Client unreachable | Verify security group includes all required ports (see [AWS Infrastructure Setup](#7.1)) |
| Subnet mismatch | Instances in different VPCs | Ensure host and clients use same `AWS_SUBNET_ID` |
| Proxy configuration missing | Chrome tasks fail | Check `evaluation_examples/settings/proxy/dataimpulse.json` exists and is valid |
| Google Drive tasks fail | OAuth errors | Verify `credentials.json` at repository root |

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:101-103](), [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:237-250]()

---

## Related Configuration Files

### Host Instance Files

| File Path | Purpose |
|-----------|---------|
| `requirements.txt` | Python dependencies |
| `credentials.json` | Google OAuth2.0 credentials |
| `evaluation_examples/settings/proxy/dataimpulse.json` | Proxy configuration |
| `run_multienv_*.py` | Execution scripts for different agents |
| `desktop_env/providers/aws/manager.py` | AWS provider implementation and IMAGE_ID_MAP |

### Client Instance Files (in AMI)

| File Path | Purpose |
|-----------|---------|
| `/etc/systemd/system/osworld.service` | Systemd service definition |
| `desktop_env/server/app.py` | HTTP server implementation |
| Chrome configuration | DevTools Protocol enabled on :9222 |
| x11vnc configuration | VNC server configuration |

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:1-127](), [OSWorld-main/desktop_env/providers/aws/manager.py]()

---

# Page: Running Large-Scale Evaluations

# Running Large-Scale Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md](OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md)
- [OSWorld-main/README.md](OSWorld-main/README.md)

</details>



This document explains how to execute large-scale parallel evaluations on AWS infrastructure once the host instance, client AMIs, and network configuration have been completed. For infrastructure setup, see [AWS Infrastructure Setup](#7.1). For host and client configuration, see [Host and Client Configuration](#7.2). For monitoring running evaluations, see [Monitoring and Results](#7.4).

## Purpose and Scope

This page covers the execution mechanics of running OSWorld benchmark evaluations across multiple AWS EC2 client instances in parallel. This includes setting required environment variables, launching `run_multienv_xxx.py` scripts with appropriate parameters, understanding task distribution, and configuring parallelism levels. The content assumes AWS infrastructure is already configured per [#7.1](#7.1) and [#7.2](#7.2).

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:1-345]()

---

## Prerequisites and Environment Variables

Before executing large-scale evaluations, several environment variables must be configured on the host instance. These variables enable the AWS provider to programmatically launch and manage client instances.

### Required AWS Environment Variables

The following environment variables must be exported in the host machine's shell environment:

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `AWS_ACCESS_KEY_ID` | AWS access credentials for EC2 API | From IAM user or root account |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key for authentication | Corresponding secret key |
| `AWS_REGION` | AWS region where clients will launch | `us-east-1`, `ap-east-1` |
| `AWS_SECURITY_GROUP_ID` | Security group for client instances | `sg-xxxxxxxxxxxx` |
| `AWS_SUBNET_ID` | Subnet for VPC network isolation | `subnet-xxxxxxxxxxxx` |

```bash
# AWS credentials configuration
export AWS_ACCESS_KEY_ID="your_access_key"
export AWS_SECRET_ACCESS_KEY="your_security_access_key"
export AWS_REGION="us-east-1"  # Optional, defaults to us-east-1
export AWS_SECURITY_GROUP_ID="sg-xxxx"  # From section 7.1
export AWS_SUBNET_ID="subnet-xxxx"  # From section 7.1
```

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:253-264]()

### Optional API Keys for Agents

Depending on which agent baseline you're evaluating, you may need to configure additional API keys:

```bash
# OpenAI agents (e.g., GPT-4o, computer-use-preview)
export OPENAI_API_KEY_CUA="your_openai_api_key"

# Anthropic agents (e.g., Claude)
export ANTHROPIC_API_KEY="your_anthropic_api_key"

# Alibaba Qwen agents
export DASHSCOPE_API_KEY="your_dashscope_api_key"

# ByteDance Doubao agents
export DOUBAO_API_KEY="your_doubao_api_key"
export DOUBAO_API_URL="your_doubao_api_url"
```

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:255-259]()

### Google Drive and Proxy Configuration

Some tasks require Google Drive access and residential proxy configuration. These should be configured before starting evaluations:

- **Google Drive**: Follow [ACCOUNT_GUIDELINE.md](#2.4) to generate `credentials.json`. Approximately 8 tasks require this configuration.
- **Proxy Setup**: Register at DataImpulse and configure `evaluation_examples/settings/proxy/dataimpulse.json` with your credentials. Tasks requiring proxy are pre-marked in their configuration files.

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:206-250]()

---

## Parallel Execution Architecture

The large-scale evaluation system uses a host-client architecture where the host instance programmatically launches client instances, distributes tasks, and aggregates results.

### Host-Client Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant RunMultienv["run_multienv_xxx.py"]
    participant TaskPool["Task Queue/Pool"]
    participant AWSManager["AWS Provider Manager"]
    participant EC2API["EC2 API"]
    participant Client1["Client Instance 1"]
    participant Client2["Client Instance 2"]
    participant ClientN["Client Instance N"]
    
    User->>RunMultienv: "Execute with --num_envs N"
    RunMultienv->>TaskPool: "Load tasks from test_all.json"
    RunMultienv->>AWSManager: "Initialize AWS provider"
    AWSManager->>EC2API: "Read AWS_ACCESS_KEY_ID, AWS_REGION, etc."
    
    par Launch Clients in Parallel
        AWSManager->>EC2API: "launch_instance(AMI, security_group, subnet)"
        EC2API->>Client1: "Create from pre-configured AMI"
        AWSManager->>EC2API: "launch_instance(AMI, security_group, subnet)"
        EC2API->>Client2: "Create from pre-configured AMI"
        AWSManager->>EC2API: "launch_instance(AMI, security_group, subnet)"
        EC2API->>ClientN: "Create from pre-configured AMI"
    end
    
    par Execute Tasks in Parallel
        RunMultienv->>Client1: "Assign task batch 1"
        Client1->>Client1: "Execute tasks, save results"
        RunMultienv->>Client2: "Assign task batch 2"
        Client2->>Client2: "Execute tasks, save results"
        RunMultienv->>ClientN: "Assign task batch N"
        ClientN->>ClientN: "Execute tasks, save results"
    end
    
    Client1-->>RunMultienv: "Results directory"
    Client2-->>RunMultienv: "Results directory"
    ClientN-->>RunMultienv: "Results directory"
    
    RunMultienv->>AWSManager: "Terminate clients (optional)"
    AWSManager->>EC2API: "terminate_instances([Client1, Client2, ClientN])"
    RunMultienv-->>User: "Aggregated results in result_dir"
```

**Diagram: Large-Scale Evaluation Execution Flow**

This diagram illustrates how `run_multienv_xxx.py` orchestrates parallel task execution. The script initializes the AWS provider manager which reads environment variables to authenticate with EC2 API. Client instances are launched in parallel from pre-configured AMIs specified in `IMAGE_ID_MAP`. Tasks from `test_all.json` are distributed across clients, which execute independently and save results to the host's result directory.

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:266-310](), [OSWorld-main/README.md:92-166]()

---

## Execution Commands and Parameters

The `run_multienv_xxx.py` scripts are agent-specific variants that configure the appropriate agent implementation. The suffix (`openaicua`, `claude`, etc.) determines which agent baseline to evaluate.

### OpenAI Computer Use Agent Example

```bash
python run_multienv_openaicua.py \
    --headless \
    --observation_type screenshot \
    --model computer-use-preview \
    --result_dir ./results_operator \
    --test_all_meta_path evaluation_examples/test_all.json \
    --region us-east-1 \
    --max_steps 50 \
    --num_envs 5 \
    --client_password osworld-public-evaluation
```

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:270-284]()

### Anthropic Claude Agent Example

```bash
python run_multienv_claude.py \
    --headless \
    --observation_type screenshot \
    --action_space claude_computer_use \
    --model claude-4-sonnet-20250514 \
    --result_dir ./results_claude \
    --test_all_meta_path evaluation_examples/test_all.json \
    --max_steps 50 \
    --num_envs 5 \
    --provider_name aws \
    --client_password osworld-public-evaluation
```

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:286-298]()

### Key Parameter Descriptions

| Parameter | Type | Description | Typical Values |
|-----------|------|-------------|----------------|
| `--headless` | flag | Run without GUI (required for AWS) | Always include for AWS |
| `--observation_type` | string | Type of observation provided to agent | `screenshot`, `a11y_tree`, `screenshot_a11y_tree` |
| `--model` | string | Model identifier for the agent | `gpt-4o`, `computer-use-preview`, `claude-4-sonnet-20250514` |
| `--action_space` | string | Action format for the agent | `pyautogui`, `computer_13`, `claude_computer_use` |
| `--result_dir` | path | Directory where results are saved | `./results_operator`, `./results_claude` |
| `--test_all_meta_path` | path | Path to task metadata JSON | `evaluation_examples/test_all.json` |
| `--region` | string | AWS region for client instances | `us-east-1`, `ap-east-1` |
| `--max_steps` | integer | Maximum steps per task | `15`, `50` (typical range) |
| `--num_envs` | integer | Number of parallel client instances | `5`, `10`, `15` (depends on quotas) |
| `--provider_name` | string | VM provider implementation | `aws` |
| `--client_password` | string | Password for client VM authentication | `osworld-public-evaluation` |

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:300-310]()

---

## Task Distribution and Parallelism

### Task Metadata and Distribution

Tasks are defined in `evaluation_examples/test_all.json`, which contains metadata for all 369 benchmark tasks. Each task entry specifies:

- Task ID and domain (e.g., Chrome, LibreOffice, OS, etc.)
- Setup configuration (files to download, logins required)
- Evaluation configuration (metrics and getters)
- Expected results for scoring

```mermaid
graph LR
    TestAllJSON["test_all.json<br/>369 tasks"]
    
    subgraph "Task Distribution Logic"
        TaskQueue["Task Queue"]
        Scheduler["Task Scheduler"]
    end
    
    subgraph "Client Pool (num_envs)"
        Client1["Client 1<br/>DesktopEnv + Agent"]
        Client2["Client 2<br/>DesktopEnv + Agent"]
        Client3["Client 3<br/>DesktopEnv + Agent"]
        ClientN["Client N<br/>DesktopEnv + Agent"]
    end
    
    subgraph "Result Aggregation"
        ResultDir1["result_dir/<br/>task_001/"]
        ResultDir2["result_dir/<br/>task_002/"]
        ResultDirN["result_dir/<br/>task_369/"]
    end
    
    TestAllJSON -->|"Load all task configs"| TaskQueue
    TaskQueue -->|"Distribute evenly"| Scheduler
    
    Scheduler -->|"Assign tasks"| Client1
    Scheduler -->|"Assign tasks"| Client2
    Scheduler -->|"Assign tasks"| Client3
    Scheduler -->|"Assign tasks"| ClientN
    
    Client1 -->|"Save results"| ResultDir1
    Client2 -->|"Save results"| ResultDir2
    ClientN -->|"Save results"| ResultDirN
```

**Diagram: Task Distribution to Parallel Clients**

The task distribution mechanism loads all task configurations from `test_all.json` into a queue. The scheduler distributes tasks evenly across the number of client instances specified by `--num_envs`. Each client runs a complete `DesktopEnv` instance with the configured agent, executes assigned tasks sequentially, and saves results to subdirectories under `result_dir`.

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:280-305]()

### Scaling Considerations

The number of parallel environments (`--num_envs`) affects both evaluation speed and resource costs:

| num_envs | Host Instance Type | Evaluation Time (369 tasks) | AWS Cost Estimate |
|----------|-------------------|----------------------------|-------------------|
| 1 | t3.medium | ~18 hours | ~$0.50/hour |
| 5 | t3.large | ~4 hours | ~$0.25/hour (host) + instance costs |
| 10 | c4.8xlarge | ~2 hours | ~$1.60/hour (host) + instance costs |
| 15+ | c4.8xlarge | < 1 hour | ~$1.60/hour (host) + instance costs |

**Recommendations**:
- `num_envs < 5`: `t3.medium` host is sufficient
- `num_envs < 15`: `t3.large` host recommended
- `num_envs >= 15`: Use `c4.8xlarge` for adequate vCPU and memory

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:18-21](), [OSWorld-main/README.md:98-99]()

---

## AWS Provider Integration

### Provider Manager and AMI Selection

The AWS provider manager handles instance lifecycle operations and AMI selection based on region and screen resolution requirements.

```mermaid
graph TB
    subgraph "run_multienv_xxx.py Initialization"
        InitArgs["Command Line Args<br/>--provider_name=aws<br/>--region=us-east-1"]
        DesktopEnvInit["DesktopEnv.__init__()"]
    end
    
    subgraph "AWS Provider Manager"
        ProviderManager["desktop_env/providers/aws/manager.py<br/>AWSHostProvider"]
        ImageMap["IMAGE_ID_MAP<br/>{region: {resolution: ami_id}}"]
        EnvVars["Environment Variables<br/>AWS_ACCESS_KEY_ID<br/>AWS_SECRET_ACCESS_KEY<br/>AWS_SECURITY_GROUP_ID<br/>AWS_SUBNET_ID"]
    end
    
    subgraph "EC2 Operations"
        LaunchInstance["launch_instance()<br/>Create EC2 from AMI"]
        WaitReady["wait_until_ready()<br/>Check osworld.service"]
        RevertSnapshot["revert_to_snapshot()<br/>Stop/Start instance"]
        Terminate["terminate()<br/>Delete instance"]
    end
    
    subgraph "Client Instance"
        EC2["EC2 Instance<br/>Pre-configured Ubuntu"]
        OSWorldService["osworld.service<br/>HTTP :5000"]
        VNCServer["VNC Server<br/>:5910"]
        ChromeCDP["Chrome CDP<br/>:9222"]
    end
    
    InitArgs -->|"Pass to"| DesktopEnvInit
    DesktopEnvInit -->|"Create provider_name='aws'"| ProviderManager
    ProviderManager -->|"Read credentials"| EnvVars
    ProviderManager -->|"Select AMI by region"| ImageMap
    
    ImageMap -->|"us-east-1: ami-0d23263edb96951d8<br/>ap-east-1: ami-0c092a5b8be4116f5"| LaunchInstance
    EnvVars -->|"Authenticate EC2 API"| LaunchInstance
    
    LaunchInstance -->|"Creates"| EC2
    EC2 -->|"Auto-starts"| OSWorldService
    EC2 -->|"Auto-starts"| VNCServer
    EC2 -->|"Auto-starts"| ChromeCDP
    
    LaunchInstance --> WaitReady
    WaitReady -->|"Health check"| OSWorldService
    
    ProviderManager -.->|"Between tasks"| RevertSnapshot
    ProviderManager -.->|"After evaluation"| Terminate
```

**Diagram: AWS Provider Architecture and Instance Lifecycle**

This diagram shows how the AWS provider manager (`desktop_env/providers/aws/manager.py`) integrates with the execution scripts. The `IMAGE_ID_MAP` maps AWS regions to pre-configured AMI IDs. When `DesktopEnv` initializes with `provider_name="aws"`, it reads credentials from environment variables, selects the appropriate AMI, and launches EC2 instances via `launch_instance()`. Each client runs `osworld.service` for command execution, VNC for visualization, and Chrome with remote debugging enabled.

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:111-128](), [OSWorld-main/desktop_env/providers/aws/manager.py:114-122]()

### Pre-configured AMI Regions

The system maintains pre-configured AMIs in specific AWS regions:

```python
# From desktop_env/providers/aws/manager.py
IMAGE_ID_MAP = {
    "us-east-1": {
        (1920, 1080): "ami-0d23263edb96951d8"
    },
    "ap-east-1": {
        (1920, 1080): "ami-0c092a5b8be4116f5"
    }
}
```

If you need additional regions, contact the OSWorld team to migrate images. Each AMI contains:
- Pre-installed OSWorld client environment
- `osworld.service` systemd service for remote command execution
- VNC server configured on port 5910
- Chrome with remote debugging enabled on port 9222
- Pre-downloaded application packages and dependencies

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:111-128]()

---

## Execution Workflow Details

### Complete Evaluation Lifecycle

```mermaid
sequenceDiagram
    participant Host as "Host Instance<br/>run_multienv_xxx.py"
    participant AWS as "AWS Provider Manager"
    participant EC2 as "EC2 API"
    participant Client as "Client Instance"
    participant DesktopEnv as "DesktopEnv<br/>on Client"
    participant Agent as "Agent Baseline"
    
    Note over Host: Export environment variables
    Host->>Host: "Load test_all.json tasks"
    Host->>AWS: "Initialize provider with credentials"
    AWS->>EC2: "Validate credentials and region"
    
    loop For each parallel environment (num_envs)
        Host->>AWS: "launch_instance(AMI, sg, subnet)"
        AWS->>EC2: "RunInstances API call"
        EC2->>Client: "Create from ami-0d23263edb96951d8"
        Client->>Client: "Start osworld.service"
        AWS->>Client: "wait_until_ready() - check port 5000"
        Client-->>AWS: "Service healthy"
    end
    
    loop For each task in assigned batch
        Host->>DesktopEnv: "reset(task_config)"
        DesktopEnv->>Client: "Revert to clean snapshot"
        DesktopEnv->>Client: "Setup task (download files, login)"
        Client-->>DesktopEnv: "Initial observation"
        
        loop Up to max_steps
            Host->>Agent: "predict_action(observation)"
            Agent-->>Host: "action"
            Host->>DesktopEnv: "step(action)"
            DesktopEnv->>Client: "Execute via HTTP :5000"
            Client->>Client: "Perform action (click, type, etc.)"
            Client->>Client: "Capture screenshot/state"
            Client-->>DesktopEnv: "Next observation"
            DesktopEnv-->>Host: "obs, reward, done, info"
        end
        
        Host->>DesktopEnv: "evaluate()"
        DesktopEnv->>Client: "Run getters, compare results"
        Client-->>DesktopEnv: "Evaluation score"
        DesktopEnv-->>Host: "Save to result_dir/task_id/"
    end
    
    Host->>AWS: "terminate_instances()"
    AWS->>EC2: "TerminateInstances API call"
    EC2->>Client: "Shutdown and delete"
```

**Diagram: Complete Task Execution Sequence on AWS**

This sequence diagram details the complete lifecycle of a large-scale evaluation run. After environment variable setup and task loading, the host launches client instances in parallel through the AWS provider. Each client executes its assigned task batch: for each task, `DesktopEnv.reset()` reverts to a clean snapshot and performs setup, then the agent loop executes actions via `step()` until completion or `max_steps` is reached. The `evaluate()` method runs task-specific getters and metrics to produce a score. Results are saved to the host's result directory, and clients are optionally terminated after completion.

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:266-310]()

---

## Error Handling and Recovery

### Common Execution Issues

| Issue | Symptoms | Resolution |
|-------|----------|------------|
| Missing environment variables | `KeyError` or authentication errors | Verify all AWS environment variables are exported |
| AMI not available in region | `InvalidAMIID.NotFound` | Switch to supported region (`us-east-1`, `ap-east-1`) or request AMI migration |
| Security group misconfiguration | Connection timeout to port 5000 | Verify security group rules match [#7.1](#7.1) requirements |
| Subnet connectivity issues | Instances launch but unreachable | Ensure `AWS_SUBNET_ID` matches host instance's subnet |
| Client instance quota limits | `InstanceLimitExceeded` | Request quota increase or reduce `--num_envs` |
| Proxy configuration errors | Tasks fail with network errors | Verify `dataimpulse.json` credentials |
| Google Drive authentication | OAuth errors for GDrive tasks | Complete `credentials.json` setup per [#2.4](#2.4) |

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:130-157](), [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:206-250]()

### Interrupted Execution Recovery

If execution is interrupted (e.g., SSH disconnection, Ctrl+C), client instances may remain running and incur costs:

1. **List running instances**:
```bash
aws ec2 describe-instances \
    --filters "Name=instance-state-name,Values=running" \
    --query "Reservations[].Instances[].[InstanceId,LaunchTime]"
```

2. **Terminate orphaned instances**:
```bash
aws ec2 terminate-instances --instance-ids i-xxxxx i-yyyyy
```

3. **Resume evaluation from saved results**:
The system saves results incrementally. Completed task results remain in `result_dir`. Re-run the script with the same `result_dir` to skip completed tasks (depending on implementation).

**Sources**: [OSWorld-main/README.md:95]()

---

## Performance Optimization

### Maximizing Evaluation Throughput

To achieve the fastest evaluation times (< 1 hour for all 369 tasks):

1. **Use high-parallelism configuration**:
```bash
python run_multienv_xxx.py \
    --num_envs 20 \
    --max_steps 50 \
    --headless \
    # ... other parameters
```

2. **Provision adequate host resources**:
   - `c4.8xlarge` instance type for `num_envs >= 15`
   - Monitor CPU and memory usage during execution
   - Ensure sufficient network bandwidth for parallel client communication

3. **Pre-download evaluation cache**:
   - Download pre-cached files from [Google Drive cache](https://drive.google.com/file/d/1XlEy49otYDyBlA3O9NbR0BpPfr2TXgaD/view?usp=drive_link)
   - Place in appropriate locations to avoid repeated downloads by clients

4. **Select optimal AWS region**:
   - Choose region with lowest latency to host instance
   - Currently supported: `us-east-1` (default), `ap-east-1`

**Sources**: [OSWorld-main/README.md:98-99](), [OSWorld-main/README.md:37]()

### Cost Optimization

To minimize AWS costs while running evaluations:

1. **Terminate instances after completion**:
   - Ensure cleanup logic runs even if script errors
   - Use try-finally blocks or signal handlers

2. **Use spot instances** (advanced):
   - Modify AWS provider to request spot instances
   - Implement interruption handling

3. **Run during off-peak hours**:
   - Lower spot instance prices
   - Better AWS service availability

4. **Batch multiple experiments**:
   - Reuse launched clients for multiple agent configurations
   - Modify scripts to support agent switching without teardown

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:18-21]()

---

## Result Collection and Verification

### Result Directory Structure

After execution completes, results are saved to the specified `result_dir`:

```
results_operator/
├── task_001/
│   ├── screenshots/
│   │   ├── step_00.png
│   │   ├── step_01.png
│   │   └── ...
│   ├── actions.json
│   ├── evaluation.json
│   └── video.mp4
├── task_002/
│   └── ...
└── summary.json
```

Each task subdirectory contains:
- **screenshots/**: Step-by-step screenshots of agent actions
- **actions.json**: Sequence of actions taken by the agent
- **evaluation.json**: Task evaluation results and scores
- **video.mp4**: Video recording of the entire task execution

**Sources**: [OSWorld-main/README.md:168-169]()

### Computing Aggregate Results

Use the provided `show_result.py` script to compute aggregate metrics:

```bash
python show_result.py --result_dir ./results_operator
```

This analyzes all task results and produces:
- Overall success rate across all tasks
- Success rates by domain (Chrome, LibreOffice, OS, etc.)
- Average steps to completion
- Task-level success/failure breakdown

**Sources**: [OSWorld-main/README.md:170-172]()

### Verification for Leaderboard Submission

For verified leaderboard submission, results must be validated by the OSWorld team:

1. **Schedule validation meeting**: Contact maintainers (tianbaoxiexxx@gmail.com, yuanmengqi732@gmail.com)
2. **Provide implementation**: Share agent code and configuration
3. **Run on maintainer infrastructure**: Team reruns evaluation on their AWS setup
4. **Disclosure requirements**: Provide technical report explaining agent approach

Alternatively, trusted institutions can share monitoring data and trajectories directly.

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:339-344](), [OSWorld-main/README.md:181-184]()

---

## Integration with Monitoring Tools

During execution, you can monitor progress using the web-based monitoring tool. See [Monitoring and Results](#7.4) for detailed instructions on:

- Launching the monitoring web service on port 8080
- Viewing real-time task execution status
- Accessing VNC for live client observation
- Debugging failed tasks interactively

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:311-337]()

---

# Page: Monitoring and Results

# Monitoring and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md](OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md)

</details>



## Purpose and Scope

This document explains how to monitor running evaluations and collect results in the AWS public evaluation infrastructure. It covers the web-based monitoring tool, VNC remote desktop access for visual inspection, and the structure of result data collected from parallel task executions.

For information about setting up the AWS infrastructure, see [7.1](#7.1). For running evaluations, see [7.3](#7.3).

## Web Monitoring Tool

### Overview

OSWorld provides a web-based monitoring tool that displays real-time status of parallel task executions across multiple client instances. The tool runs on the host instance and serves a dashboard on port 8080.

```mermaid
graph TB
    subgraph "Host Instance"
        MonitorApp["monitor/main.py<br/>Flask Application"]
        ResultDir["Result Directory<br/>--result_dir"]
    end
    
    subgraph "Client Instances"
        Client1["Client 1<br/>Task Execution"]
        Client2["Client 2<br/>Task Execution"]
        ClientN["Client N<br/>Task Execution"]
    end
    
    subgraph "User Access"
        Browser["Web Browser<br/>http://host-ip:8080"]
    end
    
    Client1 -->|"Writes logs & results"| ResultDir
    Client2 -->|"Writes logs & results"| ResultDir
    ClientN -->|"Writes logs & results"| ResultDir
    
    MonitorApp -->|"Reads & parses"| ResultDir
    Browser -->|"HTTP requests"| MonitorApp
    MonitorApp -->|"Real-time updates"| Browser
```

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:315-331]()

### Installation and Setup

The monitoring tool requires separate dependencies from the main OSWorld package:

```bash
cd monitor
pip install -r requirements.txt
python main.py
```

The Flask application starts on port 8080 by default. This port must be open in the host instance's security group configuration to enable browser access.

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:315-319]()

### Accessing the Dashboard

Access the monitoring interface by navigating to the host instance's public IP address on port 8080:

```
http://<host-public-ip>:8080
```

The dashboard provides:
- Overview of all parallel environments and their current tasks
- Task execution status (running, completed, failed)
- Real-time logs and error messages
- Progress tracking across the entire evaluation run
- Historical task results

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:321-330]()

### Dashboard Features

The monitoring interface displays:

| Feature | Description |
|---------|-------------|
| Environment Status | Current state of each parallel environment (idle, running, error) |
| Task Progress | Number of completed vs. total tasks |
| Task Details | Individual task execution logs and screenshots |
| Error Reporting | Failed tasks with error messages and stack traces |
| Time Tracking | Execution time per task and overall runtime |

The dashboard automatically refreshes to show current execution state without manual page reloads.

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:315-331]()

## VNC Remote Desktop Access

### Connection Details

Each client instance runs a VNC server pre-configured for remote desktop access. This allows visual inspection of task execution in real-time.

```mermaid
graph LR
    subgraph "User Machine"
        Browser2["Web Browser"]
    end
    
    subgraph "Client Instance"
        VNCServer["VNC Server<br/>:5910"]
        NoVNC["noVNC Web Interface<br/>/vnc.html"]
        Desktop["Desktop Environment<br/>Ubuntu GUI"]
        OSWorldService["osworld.service<br/>Task Execution"]
    end
    
    Browser2 -->|"http://client-ip:5910/vnc.html"| NoVNC
    NoVNC -->|"VNC Protocol"| VNCServer
    VNCServer -->|"Screen capture"| Desktop
    OSWorldService -->|"Performs actions"| Desktop
```

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:333-337]()

### Accessing VNC

To access a client instance's desktop:

1. Obtain the client instance's public IP address from the AWS EC2 console
2. Navigate to: `http://<client-public-ip>:5910/vnc.html`
3. Enter the default password: `osworld-public-evaluation`

The VNC interface provides a full view of the Ubuntu desktop where tasks are executing. You can observe:
- Mouse and keyboard actions performed by the agent
- Application windows opening and closing
- Browser navigation and form interactions
- File system operations
- Error dialogs and system notifications

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:333-337]()

### Security Configuration

VNC access requires port 5910 to be open in the security group configuration:

| Type | Protocol | Port | Source | Description |
|------|----------|------|--------|-------------|
| Custom TCP | TCP | 5910 | 0.0.0.0/0 | NoVNC visualization port |

The password `osworld-public-evaluation` is pre-configured in the client AMI to prevent unauthorized access while allowing legitimate monitoring.

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:130-149](), [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:336]()

## Results Collection

### Result Directory Structure

Task execution results are stored in the directory specified by the `--result_dir` parameter when launching evaluations. The structure follows a hierarchical organization:

```mermaid
graph TB
    ResultDir["result_dir/<br/>(specified in --result_dir)"]
    
    ResultDir --> TaskDir1["task_id_1/<br/>Individual task results"]
    ResultDir --> TaskDir2["task_id_2/<br/>Individual task results"]
    ResultDir --> TaskDirN["task_id_N/<br/>Individual task results"]
    
    TaskDir1 --> Screenshots1["screenshots/<br/>Step-by-step images"]
    TaskDir1 --> Logs1["logs.txt<br/>Execution logs"]
    TaskDir1 --> Result1["result.json<br/>Evaluation outcome"]
    TaskDir1 --> Trajectory1["trajectory.json<br/>Action sequence"]
    
    TaskDir2 --> Screenshots2["screenshots/<br/>Step-by-step images"]
    TaskDir2 --> Logs2["logs.txt<br/>Execution logs"]
    TaskDir2 --> Result2["result.json<br/>Evaluation outcome"]
    TaskDir2 --> Trajectory2["trajectory.json<br/>Action sequence"]
```

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:279-306]()

### Result Files

Each task directory contains:

| File | Content | Purpose |
|------|---------|---------|
| `result.json` | Evaluation metrics, success score (0.0-1.0), task metadata | Final assessment of task completion |
| `trajectory.json` | Sequence of agent actions, observations, reasoning | Reproducibility and analysis |
| `logs.txt` | Execution logs, errors, system messages | Debugging failed tasks |
| `screenshots/` | Directory of PNG images captured at each step | Visual verification of agent behavior |

The `result.json` file follows this structure:

```json
{
  "task_id": "string",
  "success": 0.0-1.0,
  "evaluator": "evaluator_name",
  "expected": { ... },
  "actual": { ... },
  "error": "error_message_if_failed"
}
```

The `trajectory.json` captures the complete agent execution:

```json
{
  "steps": [
    {
      "action": "CLICK",
      "parameters": { "x": 100, "y": 200 },
      "observation": "screenshot_path",
      "reasoning": "agent_thought_process"
    }
  ]
}
```

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:266-306]()

### Parallel Execution Results

When running with `--num_envs` > 1, results are collected from all parallel client instances and aggregated into the result directory. Each client instance writes its results independently, with task assignment managed by the host instance's execution script.

```mermaid
sequenceDiagram
    participant Host as "run_multienv_xxx.py<br/>Host Instance"
    participant Client1 as "Client Instance 1<br/>osworld.service"
    participant Client2 as "Client Instance 2<br/>osworld.service"
    participant ResultDir as "Result Directory<br/>--result_dir"
    
    Host->>Client1: Assign task_1
    Host->>Client2: Assign task_2
    
    Client1->>Client1: Execute task_1
    Client2->>Client2: Execute task_2
    
    Client1->>ResultDir: Write task_1/result.json
    Client1->>ResultDir: Write task_1/trajectory.json
    Client1->>ResultDir: Write task_1/screenshots/
    
    Client2->>ResultDir: Write task_2/result.json
    Client2->>ResultDir: Write task_2/trajectory.json
    Client2->>ResultDir: Write task_2/screenshots/
    
    Host->>Client1: Assign task_3
    Host->>Client2: Assign task_4
    
    Note over Host,ResultDir: Process repeats until all tasks complete
```

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:266-310]()

## Result Analysis

### Success Metrics

OSWorld evaluates tasks using a normalized success score from 0.0 (complete failure) to 1.0 (complete success). The evaluation system compares actual VM state against expected outcomes defined in task configurations.

The evaluation process:

1. Task execution completes (reaches max_steps or agent signals completion)
2. `DesktopEnv.evaluate()` is called
3. Getter functions retrieve actual VM state
4. Metric functions compare actual vs. expected state
5. Normalized score is computed and saved to `result.json`

For details on the evaluation system, see [5.1](#5.1) and [5.2](#5.2).

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:266-306]()

### Interpreting Results

| Score Range | Interpretation | Common Causes |
|-------------|---------------|---------------|
| 1.0 | Complete success | Task completed correctly |
| 0.5-0.99 | Partial success | Some evaluation criteria met, others failed |
| 0.01-0.49 | Minimal progress | Agent took some correct actions but didn't complete task |
| 0.0 | Complete failure | Task not completed, or evaluation failed |

Examine the following files for debugging:

1. **logs.txt**: Check for Python exceptions, connection errors, or timeout messages
2. **trajectory.json**: Review the sequence of actions to identify where the agent went wrong
3. **screenshots/**: Visually inspect what the agent saw and did at each step
4. **result.json**: Compare `expected` vs. `actual` state to see what evaluation criteria failed

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:266-310]()

### Common Failure Patterns

```mermaid
graph TD
    Failure["Task Failure<br/>Score < 0.5"]
    
    Failure -->|"Check logs"| ErrorType{Error Type}
    
    ErrorType -->|"ConnectionError"| NetworkIssue["Network/Proxy Issue<br/>- Verify proxy config<br/>- Check security group<br/>- Verify AWS_SUBNET_ID"]
    ErrorType -->|"TimeoutError"| Timeout["Action Timeout<br/>- Increase --max_steps<br/>- Check VM performance<br/>- Review action sequence"]
    ErrorType -->|"EvaluationError"| EvalFail["Evaluation Failed<br/>- Check getter functions<br/>- Verify expected state<br/>- Review result.json"]
    ErrorType -->|"AgentError"| AgentIssue["Agent Logic Issue<br/>- Review trajectory.json<br/>- Inspect screenshots<br/>- Check agent reasoning"]
    
    NetworkIssue --> Fix1["Fix: Update proxy settings<br/>See proxy_dataimpulse.json"]
    Timeout --> Fix2["Fix: Adjust max_steps<br/>or optimize agent"]
    EvalFail --> Fix3["Fix: Update task config<br/>See evaluation_examples/"]
    AgentIssue --> Fix4["Fix: Improve agent prompt<br/>or action selection"]
```

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:237-251]()

### Aggregating Results

To compute overall performance across all tasks:

1. Parse each `result.json` file in the result directory
2. Extract the `success` score for each task
3. Compute aggregate metrics:
   - **Mean Success Rate**: Average of all success scores
   - **Success@1**: Percentage of tasks with score ≥ 0.99
   - **Failure Rate**: Percentage of tasks with score = 0.0

Example aggregation logic:

```python
import json
from pathlib import Path

def aggregate_results(result_dir: str):
    scores = []
    for task_dir in Path(result_dir).iterdir():
        if task_dir.is_dir():
            result_file = task_dir / "result.json"
            if result_file.exists():
                with open(result_file) as f:
                    data = json.load(f)
                    scores.append(data["success"])
    
    return {
        "mean_success": sum(scores) / len(scores),
        "success_at_1": sum(1 for s in scores if s >= 0.99) / len(scores),
        "failure_rate": sum(1 for s in scores if s == 0.0) / len(scores),
        "total_tasks": len(scores)
    }
```

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:266-310]()

### Leaderboard Submission

To submit results to the OSWorld leaderboard:

1. Complete evaluation run and verify all results are collected
2. Prepare result summary with aggregate metrics
3. Contact leaderboard maintainers:
   - Email: tianbaoxiexxx@gmail.com, yuanmengqi732@gmail.com
   - Open a pull request with results
4. For verified leaderboard placement:
   - Schedule a meeting to run code on maintainer infrastructure
   - Or share monitoring dashboard and trajectories if from trusted institution

**Sources**: [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md:339-344]()

---

# Page: Agent Development

# Agent Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/README.md](OSWorld-main/README.md)
- [OSWorld-main/desktop_env/desktop_env.py](OSWorld-main/desktop_env/desktop_env.py)

</details>



## Purpose and Scope

This document guides developers through implementing custom agents for OSWorld benchmark tasks. It covers the agent interface requirements, action space selection, and integration with the OSWorld execution framework. For details on the environment interface that agents interact with, see [Desktop Environment](#3). For information on running large-scale evaluations of your agent, see [AWS Public Evaluation](#7).

---

## Agent-Environment Interaction Model

OSWorld follows the standard reinforcement learning paradigm where agents interact with the `DesktopEnv` environment through a gym-compatible interface. The interaction follows this lifecycle:

```mermaid
sequenceDiagram
    participant Agent
    participant DesktopEnv
    participant Controller
    participant VM
    
    Agent->>DesktopEnv: reset(task_config)
    DesktopEnv->>VM: Revert snapshot & setup
    VM-->>DesktopEnv: observation
    DesktopEnv-->>Agent: observation
    
    loop Until done or max_steps
        Agent->>Agent: Process observation
        Agent->>Agent: Generate action
        Agent->>DesktopEnv: step(action)
        DesktopEnv->>Controller: Execute action
        Controller->>VM: Perform desktop operation
        VM-->>Controller: New state
        Controller-->>DesktopEnv: observation
        DesktopEnv-->>Agent: observation, reward, done, info
    end
    
    Agent->>DesktopEnv: evaluate()
    DesktopEnv-->>Agent: score (0.0-1.0)
```

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:242-304](), [OSWorld-main/desktop_env/desktop_env.py:381-423](), [OSWorld-main/desktop_env/desktop_env.py:425-488]()

---

## Observation Space

Agents receive observations containing the current state of the desktop environment. The observation structure is defined in `DesktopEnv._get_obs()`:

| Field | Type | Description | Configuration |
|-------|------|-------------|---------------|
| `screenshot` | PIL.Image / np.ndarray | Screenshot of the VM desktop | Always included |
| `accessibility_tree` | str / dict | Accessibility tree (a11y) of GUI elements | Controlled by `require_a11y_tree` |
| `terminal` | str | Terminal output (for CLI tasks) | Controlled by `require_terminal` |
| `instruction` | str | Natural language task instruction | Always included |

The observation configuration is set during `DesktopEnv` initialization:

```python
env = DesktopEnv(
    provider_name="vmware",
    path_to_vm="Ubuntu/Ubuntu.vmx",
    require_a11y_tree=True,   # Enable accessibility tree
    require_terminal=False,    # Disable terminal output
    # ... other parameters
)
```

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:306-314](), [OSWorld-main/desktop_env/desktop_env.py:99-114]()

---

## Action Space Types

OSWorld supports four action space formats, each with different characteristics suited for different agent architectures:

```mermaid
graph TD
    ActionSpace["Action Space Selection"]
    
    ActionSpace --> PyAutoGUI["pyautogui"]
    ActionSpace --> Computer13["computer_13"]
    ActionSpace --> ClaudeUse["claude_computer_use"]
    ActionSpace --> AutoGLM["autoglm_computer_use"]
    
    PyAutoGUI --> PyAutoGUIDesc["Python code strings<br/>e.g., 'pyautogui.click(100, 200)'"]
    Computer13 --> Computer13Desc["Structured actions<br/>13 discrete action types"]
    ClaudeUse --> ClaudeUseDesc["Claude-compatible format<br/>Similar to pyautogui"]
    AutoGLM --> AutoGLMDesc["AutoGLM-compatible format<br/>Specialized for AutoGLM agents"]
    
    PyAutoGUIDesc --> Execution["DesktopEnv.step()"]
    Computer13Desc --> Execution
    ClaudeUseDesc --> Execution
    AutoGLMDesc --> Execution
    
    Execution --> Controller["PythonController.execute_action()<br/>or execute_python_command()"]
```

### Action Space Comparison

| Action Space | Format | Execution Method | Use Case |
|--------------|--------|------------------|----------|
| `pyautogui` | Python code strings | `execute_python_command()` | LLM agents that generate code |
| `computer_13` | Structured dict | `execute_action()` | Agents with discrete action sets |
| `claude_computer_use` | Python code strings | `execute_python_command()` | Anthropic Claude agents |
| `autoglm_computer_use` | Specialized format | `execute_python_command()` | AutoGLM model agents |

The action space is specified during environment initialization:

```python
env = DesktopEnv(
    action_space="pyautogui",  # or "computer_13", "claude_computer_use", "autoglm_computer_use"
    # ... other parameters
)
```

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:188-189](), [OSWorld-main/desktop_env/desktop_env.py:403-419](), [OSWorld-main/README.md:129-172]()

---

## Action Execution Flow

The execution flow differs based on the selected action space:

```mermaid
graph TB
    StepCall["agent calls env.step(action)"]
    
    StepCall --> CheckSpecial{"Is action in<br/>['WAIT', 'FAIL', 'DONE']?"}
    
    CheckSpecial -->|Yes| HandleSpecial["Handle special action:<br/>- WAIT: sleep(pause)<br/>- FAIL: set done=True, info={'fail': True}<br/>- DONE: set done=True, info={'done': True}"]
    
    CheckSpecial -->|No| CheckActionSpace{"Check action_space"}
    
    CheckActionSpace -->|"computer_13"| ExecuteAction["controller.execute_action(action)"]
    
    CheckActionSpace -->|"pyautogui" or<br/>"claude_computer_use"| CheckType{"action type?"}
    
    CheckType -->|str| FixBug["_fix_pyautogui_less_than_bug(action)"]
    CheckType -->|dict| FixBugDict["_fix_pyautogui_less_than_bug(action['command'])"]
    
    FixBug --> ExecutePython["controller.execute_python_command(fixed_command)"]
    FixBugDict --> ExecutePython
    
    HandleSpecial --> Sleep["time.sleep(pause)"]
    ExecuteAction --> Sleep
    ExecutePython --> Sleep
    
    Sleep --> GetObs["observation = _get_obs()"]
    GetObs --> Return["return observation, reward, done, info"]
```

**Important:** The `_fix_pyautogui_less_than_bug()` function automatically fixes a known PyAutoGUI issue where typing '<' produces '>' instead. This fix is applied transparently to all `pyautogui` and `claude_computer_use` actions.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:381-423](), [OSWorld-main/desktop_env/desktop_env.py:26-92]()

---

## Agent Interface Requirements

While OSWorld does not enforce a strict abstract base class for agents, the execution scripts (`run.py` and `run_multienv.py`) expect agents to follow a specific interface pattern. Agents must implement the following:

### Required Methods

```python
class CustomAgent:
    def __init__(self, *args, **kwargs):
        """Initialize agent with model configuration, API keys, etc."""
        pass
    
    def predict(self, instruction: str, obs: Dict[str, Any]) -> Union[str, Dict[str, Any]]:
        """
        Generate next action based on instruction and current observation.
        
        Args:
            instruction: Natural language task instruction
            obs: Observation dict containing screenshot, accessibility_tree, terminal, instruction
            
        Returns:
            Action in the format compatible with the configured action_space:
            - For pyautogui/claude_computer_use: str (Python code) or dict with 'command' key
            - For computer_13: dict with action structure
            - Special actions: 'WAIT', 'FAIL', 'DONE' strings
        """
        pass
    
    def reset(self, *args, **kwargs):
        """Reset agent state for new task (e.g., clear conversation history)."""
        pass
```

### Integration with Execution Scripts

The execution scripts instantiate and run agents as follows:

```python
# Example from run.py pattern
from mm_agents.your_agent import YourAgent

agent = YourAgent(
    model_name="gpt-4o",
    action_space="pyautogui",
    observation_type="screenshot",
    max_tokens=1500
)

env = DesktopEnv(
    provider_name="vmware",
    path_to_vm="Ubuntu/Ubuntu.vmx",
    action_space="pyautogui",
    # ...
)

obs = env.reset(task_config)

for step in range(max_steps):
    action = agent.predict(instruction=obs['instruction'], obs=obs)
    obs, reward, done, info = env.step(action)
    
    if done:
        break

score = env.evaluate()
```

**Sources:** [OSWorld-main/README.md:129-178](), [OSWorld-main/README.md:176-178]()

---

## Baseline Agent Examples

OSWorld includes baseline agent implementations in the `mm_agents/` directory. These serve as reference implementations:

| Agent Type | Model | Action Space | Key Features |
|------------|-------|--------------|--------------|
| GPT-4o baseline | OpenAI GPT-4o | `pyautogui` | Screenshot-based, generates Python code |
| Claude baseline | Anthropic Claude | `claude_computer_use` | Computer use optimized |
| AutoGLM baseline | AutoGLM | `autoglm_computer_use` | Specialized for AutoGLM architecture |

### Example: GPT-4o Agent Configuration

```bash
# Set API credentials
export OPENAI_API_KEY='your-api-key'
export OPENAI_BASE_URL='https://api.openai.com'  # Optional

# Run with screenshot observation
python run_multienv.py \
    --provider_name vmware \
    --headless \
    --observation_type screenshot \
    --model gpt-4o \
    --sleep_after_execution 3 \
    --max_steps 15 \
    --num_envs 10
```

**Sources:** [OSWorld-main/README.md:129-172](), [OSWorld-main/README.md:120-127]()

---

## Action Space Details

### PyAutoGUI Action Space

The `pyautogui` action space accepts Python code strings that use the PyAutoGUI library. Agents generate code that will be executed in the VM environment.

**Example actions:**
```python
# Click at coordinates
"pyautogui.click(500, 300)"

# Type text
"pyautogui.typewrite('Hello World')"

# Keyboard shortcuts
"pyautogui.hotkey('ctrl', 'c')"

# Mouse drag
"pyautogui.drag(100, 0, duration=0.5)"

# Move mouse
"pyautogui.moveTo(800, 400)"
```

**Special consideration:** The '<' character bug is automatically fixed by `_fix_pyautogui_less_than_bug()`, converting '<' to `hotkey("shift", ",")` calls.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:406-419](), [OSWorld-main/desktop_env/desktop_env.py:26-92]()

### Computer_13 Action Space

The `computer_13` action space uses structured dictionary actions representing 13 discrete action types. This is executed via `controller.execute_action()`.

**Example action structure:**
```python
{
    "action_type": "CLICK",
    "x": 500,
    "y": 300
}
```

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:403-405]()

### Special Actions

All action spaces support three special string actions:

| Action | Behavior | Use Case |
|--------|----------|----------|
| `'WAIT'` | Sleep for `pause` seconds (default 2s) | Wait for UI updates or network requests |
| `'FAIL'` | Mark task as failed, terminate episode | Agent determines task is infeasible |
| `'DONE'` | Mark task as complete, terminate episode | Agent believes task is finished |

These actions are handled before action space-specific execution logic.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:393-401]()

---

## Implementation Checklist

When implementing a custom agent for OSWorld, ensure the following:

### 1. Interface Implementation
- [ ] Implement `__init__()` with necessary configuration parameters
- [ ] Implement `predict(instruction, obs)` returning actions in correct format
- [ ] Implement `reset()` to clear agent state between tasks
- [ ] Handle all observation types (screenshot, accessibility_tree, terminal, instruction)

### 2. Action Space Compatibility
- [ ] Choose appropriate action space for your agent architecture
- [ ] Generate actions in the correct format for chosen action space
- [ ] Handle special actions ('WAIT', 'FAIL', 'DONE') appropriately
- [ ] For `pyautogui` actions: ensure valid Python code syntax

### 3. Error Handling
- [ ] Handle environment failures gracefully
- [ ] Implement timeouts and retry logic if needed
- [ ] Log errors and unexpected states for debugging
- [ ] Handle API rate limits for LLM-based agents

### 4. State Management
- [ ] Maintain conversation/action history if needed
- [ ] Clear state properly in `reset()` method
- [ ] Handle multi-step reasoning across observations
- [ ] Track task completion status

### 5. Integration Testing
- [ ] Test with single environment execution (`run.py` pattern)
- [ ] Test with parallel execution (`run_multienv.py` pattern)
- [ ] Verify action execution on actual VM
- [ ] Test evaluation scoring with sample tasks

**Sources:** [OSWorld-main/README.md:174-178]()

---

## Environment Configuration for Agents

Agents should be aware of the following `DesktopEnv` configuration options that affect behavior:

### Key Configuration Parameters

```python
env = DesktopEnv(
    # VM Provider Configuration
    provider_name="vmware",           # "vmware", "virtualbox", "docker", "aws"
    path_to_vm="Ubuntu/Ubuntu.vmx",   # Path to VM or VM identifier
    snapshot_name="init_state",       # Snapshot to revert to
    
    # Action Space Configuration
    action_space="pyautogui",         # Action format expected by agent
    
    # Observation Configuration
    require_a11y_tree=True,           # Include accessibility tree in obs
    require_terminal=False,           # Include terminal output in obs
    
    # Display Configuration
    screen_size=(1920, 1080),         # VM screen resolution
    headless=False,                   # Run VM without GUI
    
    # System Configuration
    os_type="Ubuntu",                 # "Ubuntu" or "Windows"
    enable_proxy=False,               # Enable proxy for network tasks
    client_password="password",       # VM user password
)
```

### Password Configuration

The VM password must be provided for certain tasks that require sudo privileges. Default passwords:

| Provider | Default Password |
|----------|------------------|
| `vmware`, `virtualbox`, `docker` | `password` |
| `aws` | `osworld-public-evaluation` |

Some agents may need the password to perform privileged operations. Pass it to both `DesktopEnv` and the agent if supported:

```python
client_password = "password"

env = DesktopEnv(client_password=client_password, ...)
agent = CustomAgent(client_password=client_password, ...)
```

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:99-142](), [OSWorld-main/README.md:188-193]()

---

## Debugging and Testing

### VNC Access for Visual Debugging

During agent development, visual observation of agent actions is crucial. Enable VNC access:

```python
env = DesktopEnv(
    provider_name="vmware",
    headless=False,  # Disable headless mode for VNC access
    # ...
)
```

For AWS deployments, VNC is available on port 5910 for direct observation of agent execution.

### Logging

OSWorld uses Python's `logging` module. Configure logging level to debug agent-environment interactions:

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("desktopenv.env")
```

The environment logs:
- VM operations (reset, snapshot revert, start/stop)
- Action execution details
- Setup operations
- Evaluation results

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:17](), [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md]()

### Single-Task Testing

Test agents on individual tasks before running full evaluations:

```python
# Test specific task
task_config = {
    "id": "task_001",
    "instruction": "Open Firefox and navigate to google.com",
    "config": [...],
    "evaluator": {...}
}

env = DesktopEnv(...)
agent = CustomAgent(...)

obs = env.reset(task_config)
for step in range(15):
    action = agent.predict(obs['instruction'], obs)
    obs, reward, done, info = env.step(action)
    if done:
        break

score = env.evaluate()
print(f"Task score: {score}")
```

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:242-304](), [OSWorld-main/desktop_env/desktop_env.py:425-488]()

---

## Advanced: Custom Action Spaces

To implement a custom action space:

1. **Add action space identifier** to the assertion in `DesktopEnv.__init__()`:
   ```python
   assert action_space in ["computer_13", "pyautogui", "claude_computer_use", "autoglm_computer_use", "custom_space"]
   ```

2. **Add execution logic** in `DesktopEnv.step()`:
   ```python
   elif self.action_space == "custom_space":
       # Custom action execution logic
       self.controller.custom_execute(action)
   ```

3. **Implement controller method** in `PythonController` if needed:
   ```python
   def custom_execute(self, action):
       # Parse custom action format
       # Execute on VM
       pass
   ```

This requires modifying the core OSWorld codebase and is typically only needed for specialized agent architectures.

**Sources:** [OSWorld-main/desktop_env/desktop_env.py:188-189](), [OSWorld-main/desktop_env/desktop_env.py:403-419]()

---

## Next Steps

- **8.1 Agent Interface**: Detailed documentation of the agent interface contract
- **8.2 Baseline Agents**: In-depth analysis of included baseline agent implementations
- **8.3 Action Spaces**: Complete reference for all action space formats and their usage

For executing agents at scale, see [Parallel Execution](#4.3) and [AWS Public Evaluation](#7).

---

# Page: Agent Interface

# Agent Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/README.md](OSWorld-main/README.md)
- [OSWorld-main/desktop_env/desktop_env.py](OSWorld-main/desktop_env/desktop_env.py)

</details>



## Purpose and Scope

This document specifies the interface that custom agents must implement to work with the OSWorld benchmarking framework. It describes the contract between agents and the `DesktopEnv` environment, including observation formats, action formats, and the execution lifecycle.

For information about specific baseline agent implementations, see [Baseline Agents](#8.2). For details about the different action space formats, see [Action Spaces](#8.3). For the environment-side action space documentation, see [Action Space](#3.2).

## Interface Overview

Agents in OSWorld interact with the desktop environment through a standard gym-like interface provided by the `DesktopEnv` class. The agent does not need to inherit from a specific base class, but must be able to:

1. Receive observations from the environment in a specified format
2. Generate actions in a format compatible with the configured action space
3. Handle the task completion lifecycle (initialization, execution, termination)

```mermaid
graph TB
    Agent["Agent Implementation"]
    DesktopEnv["DesktopEnv<br/>(desktop_env.py)"]
    
    subgraph "Agent Responsibilities"
        ProcessObs["Process Observation<br/>screenshot, a11y_tree, terminal, instruction"]
        DecideAction["Decide Next Action<br/>based on task and observation"]
        FormatAction["Format Action<br/>pyautogui/computer_13/claude/autoglm"]
    end
    
    subgraph "Environment Responsibilities"
        ExecuteAction["Execute Action<br/>via PythonController"]
        CaptureObs["Capture Observation<br/>screenshot, state"]
        EvaluateTask["Evaluate Task<br/>via evaluator system"]
    end
    
    DesktopEnv -->|"reset() → observation"| ProcessObs
    ProcessObs --> DecideAction
    DecideAction --> FormatAction
    FormatAction -->|"step(action)"| ExecuteAction
    ExecuteAction --> CaptureObs
    CaptureObs -->|"→ observation"| ProcessObs
    
    Agent -->|"evaluate()"| EvaluateTask
    EvaluateTask -->|"→ score [0.0-1.0]"| Agent
```

**Sources:**
- [OSWorld-main/desktop_env/desktop_env.py:95-494]()
- [OSWorld-main/README.md:120-178]()

## Observation Format

The environment provides observations through the `_get_obs()` method, returning a dictionary with the following structure:

### Observation Dictionary Structure

| Field | Type | Description | Required | Control Parameter |
|-------|------|-------------|----------|-------------------|
| `screenshot` | `numpy.ndarray` | RGB screenshot of the VM desktop | Always | N/A |
| `accessibility_tree` | `str` or `None` | Accessibility tree representation of UI elements | Optional | `require_a11y_tree=True` |
| `terminal` | `str` or `None` | Terminal output from the VM | Optional | `require_terminal=True` |
| `instruction` | `str` | Task instruction text | Always | N/A |

```mermaid
graph LR
    subgraph "DesktopEnv._get_obs()"
        GetScreenshot["controller.get_screenshot()"]
        GetA11y["controller.get_accessibility_tree()"]
        GetTerminal["controller.get_terminal_output()"]
        GetInstruction["self.instruction"]
    end
    
    subgraph "Observation Dictionary"
        Screenshot["screenshot:<br/>numpy.ndarray"]
        A11yTree["accessibility_tree:<br/>str or None"]
        Terminal["terminal:<br/>str or None"]
        Instruction["instruction:<br/>str"]
    end
    
    GetScreenshot --> Screenshot
    GetA11y --> A11yTree
    GetTerminal --> Terminal
    GetInstruction --> Instruction
    
    Screenshot --> Agent["Agent receives<br/>observation dict"]
    A11yTree --> Agent
    Terminal --> Agent
    Instruction --> Agent
```

The `screenshot` field contains a numpy array representing the current state of the VM desktop. The `accessibility_tree` field, when enabled, provides a structured representation of UI elements that can help agents understand the screen layout. The `terminal` field captures terminal output for command-line tasks.

**Sources:**
- [OSWorld-main/desktop_env/desktop_env.py:306-314]()
- [OSWorld-main/desktop_env/desktop_env.py:109-110]()

## Action Format

Agents must produce actions in one of four supported formats, determined by the `action_space` parameter passed to `DesktopEnv`:

### Action Space Types

```mermaid
graph TB
    ActionSpace["action_space parameter<br/>(line 188)"]
    
    ActionSpace -->|"'pyautogui'"| PyAutoGUI["PyAutoGUI Format<br/>Python command strings"]
    ActionSpace -->|"'computer_13'"| Computer13["Computer_13 Format<br/>Structured action dicts"]
    ActionSpace -->|"'claude_computer_use'"| Claude["Claude Computer Use<br/>Similar to pyautogui"]
    ActionSpace -->|"'autoglm_computer_use'"| AutoGLM["AutoGLM Computer Use<br/>Custom format"]
    
    PyAutoGUI --> Example1["Example:<br/>'pyautogui.click(100, 200)'<br/>'pyautogui.typewrite(\"hello\")'"]
    Computer13 --> Example2["Example:<br/>{'action_type': 'CLICK', 'x': 100, 'y': 200}"]
    Claude --> Example3["Example:<br/>{'command': 'pyautogui.press(\"enter\")'}"]
```

### PyAutoGUI Action Format

When `action_space="pyautogui"` or `action_space="claude_computer_use"`, actions can be:

1. **String format**: A Python command string using PyAutoGUI functions
   ```python
   "pyautogui.click(960, 540)"
   "pyautogui.typewrite('Hello World')"
   "pyautogui.hotkey('ctrl', 'c')"
   ```

2. **Dictionary format**: For Claude-style actions
   ```python
   {"command": "pyautogui.moveTo(100, 100)"}
   ```

3. **Special actions**: String literals for control flow
   - `"WAIT"` - Pause execution
   - `"FAIL"` - Mark task as failed
   - `"DONE"` - Mark task as complete

**Important:** The environment automatically fixes the PyAutoGUI `<` character bug (see [_fix_pyautogui_less_than_bug]() at [desktop_env.py:26-92]()) by converting `press('<')` to `hotkey("shift", ",")`.

### Computer_13 Action Format

When `action_space="computer_13"`, actions must be dictionaries with an `action_type` field:

```python
{"action_type": "CLICK", "x": 100, "y": 200}
{"action_type": "TYPE", "text": "example"}
{"action_type": "KEY", "key": "Enter"}
```

The complete action space is defined in the environment's action handling system.

**Sources:**
- [OSWorld-main/desktop_env/desktop_env.py:188-189]()
- [OSWorld-main/desktop_env/desktop_env.py:381-423]()
- [OSWorld-main/desktop_env/desktop_env.py:26-92]()

## Agent Execution Lifecycle

### Sequence Diagram

```mermaid
sequenceDiagram
    participant Script as "run.py / run_multienv.py"
    participant Agent as "Agent Instance"
    participant Env as "DesktopEnv"
    participant Controller as "PythonController"
    participant VM as "Virtual Machine"
    
    Script->>Env: __init__(provider_name, action_space, ...)
    Env->>VM: Start emulator
    VM-->>Env: VM ready
    
    Script->>Env: reset(task_config)
    Env->>VM: Revert to snapshot (if used)
    Env->>Controller: setup(config)
    Controller->>VM: Download files, configure
    VM-->>Controller: Setup complete
    Env-->>Script: observation
    
    Script->>Agent: Initialize with observation
    
    loop Task Execution (max_steps)
        Agent->>Agent: Process observation
        Agent->>Agent: Decide action
        Agent-->>Script: action
        Script->>Env: step(action)
        Env->>Controller: execute_action(action) or execute_python_command(action)
        Controller->>VM: Send command via HTTP
        VM-->>Controller: Execution result
        Controller->>VM: Capture screenshot
        VM-->>Controller: Screenshot data
        Env-->>Script: observation, reward, done, info
        Script->>Agent: Update with new observation
        
        alt Action is DONE or FAIL
            break Task Terminated
            end
        end
    end
    
    Script->>Env: evaluate()
    Env->>Controller: Run evaluation getters
    Controller->>VM: Query state
    VM-->>Controller: State data
    Env->>Env: Compare with expected
    Env-->>Script: score [0.0-1.0]
```

**Sources:**
- [OSWorld-main/desktop_env/desktop_env.py:242-304]()
- [OSWorld-main/desktop_env/desktop_env.py:381-423]()
- [OSWorld-main/desktop_env/desktop_env.py:425-488]()

### Phase 1: Environment Initialization

The execution script creates a `DesktopEnv` instance with configuration parameters:

```python
env = DesktopEnv(
    provider_name="vmware",           # VM provider
    path_to_vm="path/to/vm.vmx",     # VM path
    action_space="pyautogui",         # Action format
    headless=False,                   # Display mode
    require_a11y_tree=True,           # Include accessibility tree
    require_terminal=False,           # Include terminal output
    client_password="password"        # VM password
)
```

The environment initialization process ([desktop_env.py:99-196]()):
1. Creates VM manager and provider based on `provider_name`
2. Determines VM path if not provided
3. Starts the emulator via `_start_emulator()`
4. Initializes `PythonController` and `SetupController`

### Phase 2: Task Reset

Before each task, the script calls `reset(task_config)`:

```python
task_config = {
    "id": "task_001",
    "instruction": "Open Firefox and navigate to example.com",
    "config": [...],              # Setup configurations
    "evaluator": {...},           # Evaluation specification
    "proxy": False                # Proxy requirement
}

observation = env.reset(task_config)
```

The reset process ([desktop_env.py:242-304]()):
1. Increments trajectory counter (`_traj_no`)
2. Resets step counter (`_step_no = 0`)
3. Clears action history
4. Reverts VM to snapshot (if `is_environment_used == True`)
5. Executes task setup via `SetupController`
6. Returns initial observation

### Phase 3: Action Execution Loop

The agent iteratively processes observations and generates actions:

```python
for step in range(max_steps):
    # Agent processes observation and decides action
    action = agent.get_action(observation)
    
    # Environment executes action
    observation, reward, done, info = env.step(action, pause=3)
    
    if done:
        break
```

The step process ([desktop_env.py:381-423]()):
1. Increments step counter
2. Appends action to history
3. Marks environment as used (`is_environment_used = True`)
4. Handles special actions (`WAIT`, `FAIL`, `DONE`)
5. Executes action based on `action_space`:
   - `computer_13`: Calls `controller.execute_action(action)`
   - `pyautogui`/`claude_computer_use`: Calls `controller.execute_python_command(action)`
6. Pauses for specified duration
7. Captures and returns new observation

### Phase 4: Task Evaluation

After task completion, the script calls `evaluate()`:

```python
score = env.evaluate()  # Returns float [0.0, 1.0]
```

The evaluation process ([desktop_env.py:425-488]()):
1. Executes any post-configuration setup
2. Handles special case for "infeasible" tasks
3. Retrieves result state using getter functions
4. Retrieves expected state (if specified)
5. Compares using metric functions
6. Returns normalized score

**Sources:**
- [OSWorld-main/desktop_env/desktop_env.py:99-196]()
- [OSWorld-main/desktop_env/desktop_env.py:242-304]()
- [OSWorld-main/desktop_env/desktop_env.py:381-423]()
- [OSWorld-main/desktop_env/desktop_env.py:425-488]()

## Integration with Execution Scripts

Agents are integrated through the `run.py` and `run_multienv.py` scripts:

### Single Environment Execution

```mermaid
graph TB
    RunScript["run.py"]
    
    subgraph "Script Responsibilities"
        ParseArgs["Parse command-line arguments<br/>--model, --action_space, etc."]
        LoadTasks["Load task configurations<br/>from evaluation_examples/"]
        CreateEnv["Create DesktopEnv instance"]
        InitAgent["Initialize agent with model"]
        ExecuteLoop["Execute task loop<br/>reset → step → evaluate"]
        SaveResults["Save results to result_dir"]
    end
    
    RunScript --> ParseArgs
    ParseArgs --> LoadTasks
    LoadTasks --> CreateEnv
    CreateEnv --> InitAgent
    InitAgent --> ExecuteLoop
    ExecuteLoop --> SaveResults
```

Example invocation:
```bash
python run.py \
    --provider_name vmware \
    --path_to_vm Ubuntu/Ubuntu.vmx \
    --model gpt-4o \
    --action_space pyautogui \
    --observation_type screenshot \
    --max_steps 15 \
    --result_dir ./results
```

### Parallel Execution

For parallel execution across multiple environments:

```bash
python run_multienv.py \
    --provider_name docker \
    --model gpt-4o \
    --action_space pyautogui \
    --num_envs 10 \
    --max_steps 15
```

The `run_multienv.py` script manages multiple `DesktopEnv` instances and distributes tasks across them for faster evaluation.

**Sources:**
- [OSWorld-main/README.md:141-166]()

## Implementation Requirements

### Minimal Agent Implementation

An agent must implement the following capabilities:

1. **Observation Processing**: Parse the observation dictionary and extract relevant information
   ```python
   def process_observation(self, observation):
       screenshot = observation["screenshot"]
       instruction = observation["instruction"]
       a11y_tree = observation.get("accessibility_tree")
       # Process and extract features
   ```

2. **Action Generation**: Produce actions in the configured action space format
   ```python
   def get_action(self, observation):
       # Decide on action
       if self.action_space == "pyautogui":
           return "pyautogui.click(100, 200)"
       elif self.action_space == "computer_13":
           return {"action_type": "CLICK", "x": 100, "y": 200}
   ```

3. **Task Termination**: Decide when to emit `DONE` or `FAIL` actions
   ```python
   def should_terminate(self, observation, step_count):
       if self.task_complete(observation):
           return "DONE"
       elif self.task_impossible(observation):
           return "FAIL"
       return None
   ```

### Configuration Parameters

Agents should accept configuration parameters that match the environment setup:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `model` | `str` | Model identifier (e.g., "gpt-4o") |
| `action_space` | `str` | Action format to use |
| `max_steps` | `int` | Maximum steps per task |
| `screen_width` | `int` | VM screen width |
| `screen_height` | `int` | VM screen height |
| `client_password` | `str` | VM password (for sudo operations) |

### Error Handling

Agents should handle various error conditions:

- **Invalid actions**: The environment will log errors but continue execution
- **Screenshot failures**: The observation may contain error indicators
- **Task setup failures**: The environment will retry setup up to `MAX_RETRIES` times
- **Network issues**: Tasks may time out or fail; agents should detect and handle appropriately

**Sources:**
- [OSWorld-main/desktop_env/desktop_env.py:22]()
- [OSWorld-main/desktop_env/desktop_env.py:381-423]()

## Environment Properties

Agents can query environment properties through the `DesktopEnv` interface:

```python
# Get VM platform information
platform = env.vm_platform

# Get VM screen dimensions
screen_size = env.vm_screen_size  # Returns (width, height)
```

These properties are exposed as read-only attributes:
- `vm_platform` ([desktop_env.py:317-318]()): Returns the VM's operating system platform
- `vm_screen_size` ([desktop_env.py:320-322]()): Returns the VM's screen resolution

**Sources:**
- [OSWorld-main/desktop_env/desktop_env.py:317-322]()

## Best Practices

### Action Selection

1. **Use appropriate action space**: Choose `computer_13` for structured actions or `pyautogui` for flexible command strings
2. **Handle screen coordinates**: Account for the VM screen size when specifying click coordinates
3. **Add appropriate delays**: Use `WAIT` actions or the `pause` parameter in `step()` to allow UI updates
4. **Verify action success**: Check subsequent observations to confirm actions completed successfully

### Observation Utilization

1. **Leverage accessibility trees**: When `require_a11y_tree=True`, use the structured UI information for better action selection
2. **Parse instructions carefully**: Task instructions may contain specific requirements or constraints
3. **Monitor terminal output**: For command-line tasks, use `require_terminal=True` to track execution status

### Task Completion

1. **Emit `DONE` explicitly**: When the task is complete, return `"DONE"` to signal success
2. **Use `FAIL` appropriately**: If the task is impossible or stuck, emit `"FAIL"` to avoid wasting steps
3. **Respect max_steps**: Design agents to complete tasks within the step budget

**Sources:**
- [OSWorld-main/desktop_env/desktop_env.py:381-423]()
- [OSWorld-main/desktop_env/desktop_env.py:306-314]()

---

# Page: Baseline Agents

# Baseline Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/README.md](OSWorld-main/README.md)

</details>



## Purpose and Scope

This document describes the baseline agent implementations provided with OSWorld for benchmarking multimodal agents on desktop automation tasks. These baseline agents serve as reference implementations and performance benchmarks for the OSWorld evaluation framework.

For information about the agent interface requirements that all agents must implement, see [Agent Interface](#8.1). For details about the different action space formats that agents can use, see [Action Spaces](#8.3).

---

## Overview of Baseline Agents

OSWorld includes several baseline agent implementations that demonstrate different approaches to multimodal desktop automation. These agents are primarily based on large language models (LLMs) and vision-language models (VLMs) with varying capabilities in processing visual observations and generating actions.

### Supported Baseline Agents

| Agent Model | Primary Capability | Observation Types | Action Space | API Provider |
|------------|-------------------|-------------------|--------------|--------------|
| GPT-4o | Vision-language understanding | Screenshot, accessibility tree | PyAutoGUI, Computer-13 | OpenAI |
| Claude (Anthropic) | Computer use API | Screenshot | Claude Computer Use | Anthropic |
| AutoGLM | Computer control | Screenshot | AutoGLM Computer Use | Custom |
| Other OpenAI Models | Text + vision (varies) | Screenshot, accessibility tree | PyAutoGUI | OpenAI |

**Sources:**
- [OSWorld-main/README.md:121-166]()

---

## Baseline Agent Architecture

```mermaid
graph TB
    subgraph "OSWorld Environment"
        DesktopEnv["DesktopEnv<br/>(Gym Interface)"]
        ObsProvider["Observation Provider<br/>Screenshot, A11y Tree"]
        ActionExecutor["Action Executor<br/>PythonController"]
    end
    
    subgraph "Agent Implementation"
        AgentBase["BaseAgent<br/>(mm_agents/)"]
        PromptBuilder["Prompt Builder<br/>System + Task Context"]
        ActionParser["Action Parser<br/>Text → Action Space"]
    end
    
    subgraph "Model Backends"
        OpenAI["OpenAI API<br/>GPT-4o, GPT-4V"]
        Anthropic["Anthropic API<br/>Claude"]
        Custom["Custom Backends<br/>AutoGLM"]
    end
    
    subgraph "Configuration"
        EnvVars["Environment Variables<br/>OPENAI_API_KEY<br/>OPENAI_BASE_URL"]
        CLIArgs["CLI Arguments<br/>--model<br/>--observation_type<br/>--max_steps"]
    end
    
    DesktopEnv -->|"reset(), step()"| AgentBase
    ObsProvider -->|"obs dict"| PromptBuilder
    AgentBase -->|"predict()"| PromptBuilder
    PromptBuilder -->|"API request"| OpenAI
    PromptBuilder -->|"API request"| Anthropic
    PromptBuilder -->|"API request"| Custom
    
    OpenAI -->|"response"| ActionParser
    Anthropic -->|"response"| ActionParser
    Custom -->|"response"| ActionParser
    
    ActionParser -->|"parsed action"| ActionExecutor
    ActionExecutor -->|"execution result"| DesktopEnv
    
    EnvVars -->|"configure"| OpenAI
    CLIArgs -->|"configure"| AgentBase
```

**Diagram: Baseline Agent Architecture**

This diagram illustrates how baseline agents integrate with the OSWorld environment. Agents receive observations from DesktopEnv, build prompts incorporating task context, send requests to model backends (OpenAI, Anthropic, or custom), parse the responses into executable actions, and return them to the environment for execution.

**Sources:**
- [OSWorld-main/README.md:129-166]()

---

## GPT-4o Baseline Agent

The GPT-4o baseline agent is the primary reference implementation used in the OSWorld paper. It leverages OpenAI's GPT-4o model for vision-language understanding and action generation.

### Configuration

The GPT-4o agent requires two environment variables:

| Environment Variable | Description | Required | Default |
|---------------------|-------------|----------|---------|
| `OPENAI_API_KEY` | OpenAI API authentication key | Yes | None |
| `OPENAI_BASE_URL` | Custom OpenAI-compatible API endpoint | No | `https://api.openai.com` |

**Setting environment variables:**

```bash
export OPENAI_API_KEY='your-api-key-here'
export OPENAI_BASE_URL='http://your-custom-endpoint.com/v1'  # Optional
```

### Command-Line Configuration

```bash
python run_multienv.py \
    --provider_name docker \
    --headless \
    --observation_type screenshot \
    --model gpt-4o \
    --sleep_after_execution 3 \
    --max_steps 15 \
    --num_envs 10 \
    --client_password password
```

| Argument | Description | Example Value |
|----------|-------------|---------------|
| `--model` | Model identifier for the baseline agent | `gpt-4o` |
| `--observation_type` | Type of observation to provide to agent | `screenshot`, `accessibility_tree` |
| `--max_steps` | Maximum steps per task episode | `15` |
| `--sleep_after_execution` | Delay in seconds after each action | `3` |
| `--headless` | Run without GUI display | Flag (boolean) |

### Observation Processing

The GPT-4o agent processes observations differently based on the `--observation_type` parameter:

- **Screenshot mode**: Provides the agent with visual screenshots of the desktop environment, leveraging GPT-4o's vision capabilities
- **Accessibility tree mode**: Provides structured accessibility information alongside screenshots for enhanced understanding of UI elements

**Sources:**
- [OSWorld-main/README.md:129-153]()

---

## Claude Baseline Agent

The Claude baseline agent uses Anthropic's Claude models with their computer use API, which is specifically designed for desktop automation tasks.

### Action Space Format

Claude agents use the `claude_computer_use` action space format, which is compatible with Anthropic's native computer use API. This format differs from the PyAutoGUI format used by GPT-4o.

### Configuration Requirements

Similar to GPT-4o, the Claude agent requires API credentials configured through environment variables or agent initialization parameters. Refer to [Action Spaces](#8.3) for detailed information about the Claude computer use action format.

**Sources:**
- [OSWorld-main/README.md:121-166]()

---

## Running Baseline Agents

### Single-Environment Execution (Deprecated)

The single-threaded execution mode using `run.py` is deprecated but still supported:

```bash
python run.py \
    --provider_name vmware \
    --path_to_vm Ubuntu/Ubuntu.vmx \
    --headless \
    --observation_type screenshot \
    --model gpt-4o \
    --sleep_after_execution 3 \
    --max_steps 15 \
    --result_dir ./results \
    --client_password password
```

### Parallel Execution (Recommended)

The recommended approach uses `run_multienv.py` for parallel task execution across multiple environment instances:

```bash
python run_multienv.py \
    --provider_name docker \
    --headless \
    --observation_type screenshot \
    --model gpt-4o \
    --sleep_after_execution 3 \
    --max_steps 15 \
    --num_envs 10 \
    --client_password password
```

The `--num_envs` parameter controls parallelism by specifying the number of concurrent environment instances.

**Sources:**
- [OSWorld-main/README.md:141-166]()

---

## Execution Flow Diagram

```mermaid
sequenceDiagram
    participant Script as "run_multienv.py"
    participant Agent as "Baseline Agent<br/>(e.g., GPT-4o)"
    participant API as "Model API<br/>(OpenAI/Anthropic)"
    participant Env as "DesktopEnv"
    participant VM as "VM Instance"
    
    Script->>Agent: "Initialize with config<br/>(model, observation_type)"
    Script->>Env: "reset(task_config)"
    Env->>VM: "Revert to snapshot"
    VM-->>Env: "Ready"
    Env-->>Script: "initial_obs"
    
    loop "max_steps iterations"
        Script->>Agent: "predict(obs, task)"
        Agent->>Agent: "Build prompt from obs + task"
        Agent->>API: "API request with prompt"
        API-->>Agent: "Model response"
        Agent->>Agent: "Parse response to action"
        Agent-->>Script: "action"
        Script->>Env: "step(action)"
        Env->>VM: "Execute action via PythonController"
        VM-->>Env: "New state"
        Env-->>Script: "obs, reward, done, info"
        
        alt "done or max_steps reached"
            Script->>Env: "evaluate()"
            Env-->>Script: "evaluation result"
        end
    end
    
    Script->>Script: "Save results to result_dir"
```

**Diagram: Baseline Agent Execution Flow**

This sequence diagram shows how baseline agents execute tasks. The script initializes the agent with configuration, resets the environment, then enters a loop where the agent predicts actions based on observations, the environment executes them, and new observations are returned. After completion, the environment evaluates task success.

**Sources:**
- [OSWorld-main/README.md:141-172]()

---

## Result Storage and Analysis

### Result Directory Structure

Baseline agent execution produces results in the specified `result_dir` (default: `./results`):

```
results/
├── screenshots/           # Screenshots at each step
├── actions/              # Recorded actions taken
├── videos/               # Video recordings of task execution
└── evaluation_results/   # Final evaluation scores
```

### Viewing Results

After execution completes, analyze results using:

```bash
python show_result.py
```

This script processes the result directory and displays evaluation metrics, success rates, and trajectory information.

**Sources:**
- [OSWorld-main/README.md:168-172]()

---

## Configuration Requirements for Tasks

### Google Account Tasks

Some tasks in the OSWorld benchmark require Google account access and OAuth2.0 configuration. Baseline agents cannot complete these tasks without proper setup.

**Configuration:** See [Google Account Setup](#2.4) for detailed OAuth2.0 credential configuration instructions.

### Proxy Configuration

Certain tasks may require proxy settings, particularly when accessing websites with geographic restrictions or bot detection mechanisms.

**Configuration:** See [Proxy Configuration](#2.3) for proxy setup guidelines.

### Impact on Evaluation

Missing configurations result in failed task execution and lower evaluation scores. Ensure all required configurations are in place before running comprehensive benchmarks.

**Sources:**
- [OSWorld-main/README.md:122-127]()

---

## Implementation Location

The baseline agent implementations are located in the `mm_agents/` directory. For detailed information about implementing custom agents that conform to the agent interface, see [Agent Interface](#8.1).

To integrate a custom agent with the OSWorld benchmark:

1. Implement the agent interface as documented in [Agent Interface](#8.1)
2. Import your custom agent in [run.py]() or [run_multienv.py]()
3. Execute the benchmark with your agent using the command-line interface

**Sources:**
- [OSWorld-main/README.md:176-178]()

---

## Performance Considerations

### Step Execution Delay

The `--sleep_after_execution` parameter introduces a delay after each action execution. This is important for:

- Allowing the VM to stabilize after UI changes
- Ensuring screenshots capture the correct state
- Preventing race conditions in action execution

Typical values range from 2-5 seconds depending on VM performance.

### Maximum Steps

The `--max_steps` parameter limits the number of actions an agent can take per task. The baseline configuration uses 15 steps, which is sufficient for most OSWorld tasks while preventing infinite loops.

### Parallel Environment Scaling

When using `run_multienv.py`, the `--num_envs` parameter should be tuned based on:

- Available system resources (CPU, RAM)
- VM provider capabilities
- Network bandwidth for API calls

For AWS deployments, parallel execution can reduce evaluation time to under 1 hour for the full benchmark.

**Sources:**
- [OSWorld-main/README.md:141-166]()

---

# Page: Action Spaces

# Action Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/desktop_env/actions.py](OSWorld-main/desktop_env/actions.py)
- [OSWorld-main/desktop_env/desktop_env.py](OSWorld-main/desktop_env/desktop_env.py)

</details>



This document describes the different action space formats supported by OSWorld and the core actions agents can perform in desktop environments. Action spaces define how agents specify operations like mouse movements, clicks, keyboard input, and control commands.

For information about the agent interface that uses these action spaces, see [Agent Interface](#8.1). For details about how actions are executed on the VM, see [Controllers](#3.3).

## Purpose and Scope

OSWorld supports multiple action space formats to accommodate different agent architectures and API conventions. Each format represents the same underlying capabilities but uses different syntax and parameter structures. This page documents:

- The four supported action space formats (`pyautogui`, `computer_13`, `claude_computer_use`, `autoglm_computer_use`)
- The complete set of available actions for desktop automation
- Action parameters, types, and valid ranges
- Special handling for action execution

## Action Space Formats

OSWorld supports four action space formats, configured via the `action_space` parameter in [DesktopEnv initialization](OSWorld-main/desktop_env/desktop_env.py:105)().

| Format | Description | Execution Method | Use Case |
|--------|-------------|------------------|----------|
| `pyautogui` | Python command strings using PyAutoGUI library | Execute as Python code via [PythonController](OSWorld-main/desktop_env/desktop_env.py:414)() | Flexible, programmatic control; default format |
| `computer_13` | Structured action dictionary format | Direct action execution via [controller.execute_action](OSWorld-main/desktop_env/desktop_env.py:405)() | Constrained action space for research |
| `claude_computer_use` | Anthropic Claude's computer use format | Converted to Python commands | Claude API compatibility |
| `autoglm_computer_use` | AutoGLM's computer use format | Converted to Python commands | AutoGLM compatibility |

```mermaid
graph TB
    Agent["Agent Implementation"]
    
    subgraph "Action Space Format Selection"
        PyAutoGUI["pyautogui<br/>Python command strings"]
        Computer13["computer_13<br/>Action dictionaries"]
        Claude["claude_computer_use<br/>Claude format"]
        AutoGLM["autoglm_computer_use<br/>AutoGLM format"]
    end
    
    subgraph "DesktopEnv.step()"
        StepMethod["step(action, pause=2)"]
        ActionSpaceCheck{"self.action_space"}
        SpecialActions{"Special action?<br/>WAIT/FAIL/DONE"}
    end
    
    subgraph "Execution Layer"
        ExecuteAction["controller.execute_action()"]
        ExecutePython["controller.execute_python_command()"]
        BugFix["_fix_pyautogui_less_than_bug()"]
    end
    
    subgraph "VM Layer"
        HTTPServer["HTTP Server :5000"]
        VMExecution["PyAutoGUI execution<br/>on VM"]
    end
    
    Agent -->|Selects format| PyAutoGUI
    Agent -->|Selects format| Computer13
    Agent -->|Selects format| Claude
    Agent -->|Selects format| AutoGLM
    
    PyAutoGUI -->|String commands| StepMethod
    Computer13 -->|Dict actions| StepMethod
    Claude -->|Converted to strings| StepMethod
    AutoGLM -->|Converted to strings| StepMethod
    
    StepMethod --> SpecialActions
    SpecialActions -->|Yes| ExecuteAction
    SpecialActions -->|No| ActionSpaceCheck
    
    ActionSpaceCheck -->|computer_13| ExecuteAction
    ActionSpaceCheck -->|pyautogui or claude| BugFix
    
    BugFix --> ExecutePython
    
    ExecuteAction --> HTTPServer
    ExecutePython --> HTTPServer
    
    HTTPServer --> VMExecution
```

**Diagram: Action Space Format Flow**

**Sources:** [desktop_env/desktop_env.py:381-423](), [desktop_env/desktop_env.py:188]()

## Core Action Definitions

The complete action space is defined in [ACTION_SPACE](OSWorld-main/desktop_env/actions.py:6-203)(). Each action type specifies parameters with types, valid ranges, and optionality.

### Mouse Actions

Mouse actions control cursor movement and button operations. Coordinates use pixel positions on the screen with origin at top-left.

```mermaid
graph LR
    subgraph "Mouse Movement"
        MOVE_TO["MOVE_TO<br/>x: float [0, X_MAX]<br/>y: float [0, Y_MAX]"]
        DRAG_TO["DRAG_TO<br/>x: float [0, X_MAX]<br/>y: float [0, Y_MAX]"]
    end
    
    subgraph "Mouse Buttons"
        CLICK["CLICK<br/>button: str [left, right, middle]<br/>x, y: optional<br/>num_clicks: int [1, 2, 3]"]
        RIGHT_CLICK["RIGHT_CLICK<br/>x, y: optional"]
        DOUBLE_CLICK["DOUBLE_CLICK<br/>x, y: optional"]
        MOUSE_DOWN["MOUSE_DOWN<br/>button: optional"]
        MOUSE_UP["MOUSE_UP<br/>button: optional"]
    end
    
    subgraph "Mouse Wheel"
        SCROLL["SCROLL<br/>dx: int<br/>dy: int"]
    end
```

**Diagram: Mouse Action Types**

#### Mouse Action Reference

| Action | Parameters | Description |
|--------|-----------|-------------|
| `MOVE_TO` | `x` (float, required), `y` (float, required) | Move cursor to absolute coordinates |
| `CLICK` | `button` (str, optional), `x` (float, optional), `y` (float, optional), `num_clicks` (int, optional) | Click at current or specified position. Default: left button, 1 click |
| `RIGHT_CLICK` | `x` (float, optional), `y` (float, optional) | Right-click at current or specified position |
| `DOUBLE_CLICK` | `x` (float, optional), `y` (float, optional) | Double-click at current or specified position |
| `MOUSE_DOWN` | `button` (str, optional) | Press mouse button without release. Default: left button |
| `MOUSE_UP` | `button` (str, optional) | Release mouse button. Default: left button |
| `DRAG_TO` | `x` (float, required), `y` (float, required) | Drag cursor to coordinates with left button pressed |
| `SCROLL` | `dx` (int, required), `dy` (int, required) | Scroll mouse wheel horizontally (dx) and vertically (dy) |

**Sources:** [desktop_env/actions.py:7-134]()

### Keyboard Actions

Keyboard actions handle text input and key presses. Valid keys are defined in [KEYBOARD_KEYS](OSWorld-main/desktop_env/actions.py:4)(), including standard characters, function keys, modifiers, and special keys.

```mermaid
graph TB
    subgraph "Text Input"
        TYPING["TYPING<br/>text: str"]
    end
    
    subgraph "Single Key Operations"
        PRESS["PRESS<br/>key: str from KEYBOARD_KEYS"]
        KEY_DOWN["KEY_DOWN<br/>key: str from KEYBOARD_KEYS"]
        KEY_UP["KEY_UP<br/>key: str from KEYBOARD_KEYS"]
    end
    
    subgraph "Key Combinations"
        HOTKEY["HOTKEY<br/>keys: list of KEYBOARD_KEYS"]
    end
    
    KEYBOARD_KEYS["KEYBOARD_KEYS List<br/>Standard chars: a-z, 0-9, symbols<br/>Modifiers: ctrl, shift, alt<br/>Function: f1-f24<br/>Navigation: up, down, left, right<br/>Special: enter, tab, esc, etc."]
    
    PRESS -.->|Validates| KEYBOARD_KEYS
    KEY_DOWN -.->|Validates| KEYBOARD_KEYS
    KEY_UP -.->|Validates| KEYBOARD_KEYS
    HOTKEY -.->|Validates each| KEYBOARD_KEYS
```

**Diagram: Keyboard Action Types**

#### Keyboard Action Reference

| Action | Parameters | Description |
|--------|-----------|-------------|
| `TYPING` | `text` (str, required) | Type a string of text |
| `PRESS` | `key` (str, required) | Press and release a single key |
| `KEY_DOWN` | `key` (str, required) | Press a key without releasing |
| `KEY_UP` | `key` (str, required) | Release a key |
| `HOTKEY` | `keys` (list, required) | Press multiple keys simultaneously (e.g., Ctrl+C) |

#### Keyboard Keys Coverage

The [KEYBOARD_KEYS](OSWorld-main/desktop_env/actions.py:4)() list includes:
- **Standard characters:** `a-z`, `0-9`, punctuation, symbols
- **Modifiers:** `ctrl`, `alt`, `shift`, `win`, `command`, `option` (with left/right variants)
- **Function keys:** `f1` through `f24`
- **Navigation:** `up`, `down`, `left`, `right`, `home`, `end`, `pageup`, `pagedown`
- **Editing:** `backspace`, `delete`, `insert`, `enter`, `tab`, `esc`
- **Special:** `capslock`, `numlock`, `scrolllock`, `printscreen`, `pause`
- **Media:** `volumeup`, `volumedown`, `volumemute`, `playpause`, `nexttrack`, `prevtrack`
- **Browser:** `browserback`, `browserforward`, `browserhome`, `browserrefresh`, `browsersearch`

**Sources:** [desktop_env/actions.py:135-189]()

### Control Actions

Control actions manage task execution flow and do not interact with the desktop directly.

```mermaid
graph LR
    subgraph "Control Actions"
        WAIT["WAIT<br/>No parameters<br/>Pause execution"]
        FAIL["FAIL<br/>No parameters<br/>Mark task as failed"]
        DONE["DONE<br/>No parameters<br/>Mark task as complete"]
    end
    
    subgraph "Step Method Handling"
        SpecialCheck{"Is WAIT/FAIL/DONE?"}
        WAITHandler["time.sleep(pause)"]
        FAILHandler["done=True, info={'fail': True}"]
        DONEHandler["done=True, info={'done': True}"]
    end
    
    WAIT -->|Detected by| SpecialCheck
    FAIL -->|Detected by| SpecialCheck
    DONE -->|Detected by| SpecialCheck
    
    SpecialCheck -->|WAIT| WAITHandler
    SpecialCheck -->|FAIL| FAILHandler
    SpecialCheck -->|DONE| DONEHandler
```

**Diagram: Control Action Handling**

| Action | Effect | Use Case |
|--------|--------|----------|
| `WAIT` | Pause for specified duration (default 2 seconds) | Wait for UI updates or animations |
| `FAIL` | Set `done=True`, `info={"fail": True}` | Signal task cannot be completed |
| `DONE` | Set `done=True`, `info={"done": True}` | Signal task completion |

**Sources:** [desktop_env/actions.py:191-202](), [desktop_env/desktop_env.py:393-401]()

## Screen Coordinates

Screen coordinates use pixel positions with configurable resolution. The default resolution is 1920×1080, settable via environment variables `SCREEN_WIDTH` and `SCREEN_HEIGHT`.

```mermaid
graph TB
    subgraph "Screen Coordinate System"
        Origin["Origin (0, 0)<br/>Top-left corner"]
        XMax["X_MAX = 1920<br/>(default)"]
        YMax["Y_MAX = 1080<br/>(default)"]
        BottomRight["Bottom-right<br/>(1920, 1080)"]
    end
    
    subgraph "Configuration"
        EnvVars["Environment Variables<br/>SCREEN_WIDTH<br/>SCREEN_HEIGHT"]
        DesktopEnvInit["DesktopEnv.__init__()<br/>screen_size parameter"]
    end
    
    EnvVars -->|Sets| XMax
    EnvVars -->|Sets| YMax
    DesktopEnvInit -->|Overrides| XMax
    DesktopEnvInit -->|Overrides| YMax
    
    Origin -->|X axis increases| XMax
    Origin -->|Y axis increases| YMax
    XMax -->|Corner| BottomRight
    YMax -->|Corner| BottomRight
```

**Diagram: Screen Coordinate System**

The coordinate bounds are defined in [X_MAX and Y_MAX](OSWorld-main/desktop_env/actions.py:1-2)(). All mouse actions with `x` and `y` parameters accept float values within these ranges.

**Sources:** [desktop_env/actions.py:1-2](), [desktop_env/desktop_env.py:107]()

## Action Execution

The execution path depends on the configured action space format.

### computer_13 Format

For `computer_13` format, actions are passed directly to [controller.execute_action()](OSWorld-main/desktop_env/desktop_env.py:405)().

```python
# Example computer_13 action
action = {
    "action_type": "CLICK",
    "x": 100.0,
    "y": 200.0,
    "button": "left",
    "num_clicks": 1
}
```

### pyautogui and claude_computer_use Formats

For `pyautogui` and `claude_computer_use` formats, actions are Python command strings executed via [controller.execute_python_command()](OSWorld-main/desktop_env/desktop_env.py:414-418)() after applying the PyAutoGUI bug fix.

```python
# Example pyautogui action (string)
action = "pyautogui.click(100, 200)"

# Example pyautogui action (dict with command field)
action = {
    "command": "pyautogui.typewrite('Hello, World!')"
}
```

**Sources:** [desktop_env/desktop_env.py:403-419]()

## PyAutoGUI Bug Fix

OSWorld includes a workaround for a known PyAutoGUI bug where typing the `<` character produces `>` instead. The fix is implemented in [_fix_pyautogui_less_than_bug()](OSWorld-main/desktop_env/desktop_env.py:26-92)().

### Bug Details

- **Issue:** PyAutoGUI incorrectly maps `<` to `>` when typing
- **References:** 
  - [PyAutoGUI Issue #198](https://github.com/asweigart/pyautogui/issues/198)
  - [OSWorld Issue #257](https://github.com/xlang-ai/OSWorld/issues/257)

### Fix Implementation

The function automatically transforms problematic code patterns:

```mermaid
graph TB
    subgraph "Input Patterns"
        Press["pyautogui.press('<')"]
        TypeWrite["pyautogui.typewrite('text<more')"]
        UnicodeEscape["pyautogui.typewrite('\\u003c')"]
    end
    
    subgraph "Transformation"
        FixFunction["_fix_pyautogui_less_than_bug()"]
    end
    
    subgraph "Output Patterns"
        PressFixed["pyautogui.hotkey('shift', ',')"]
        TypeWriteFixed["pyautogui.typewrite('text');<br/>pyautogui.hotkey('shift', ',');<br/>pyautogui.typewrite('more')"]
        UnicodeFixed["Decoded to < then fixed"]
    end
    
    Press -->|Regex match| FixFunction
    TypeWrite -->|String split| FixFunction
    UnicodeEscape -->|Unicode decode| FixFunction
    
    FixFunction -->|Replace| PressFixed
    FixFunction -->|Split & rebuild| TypeWriteFixed
    FixFunction -->|Decode & fix| UnicodeFixed
```

**Diagram: PyAutoGUI Bug Fix Transformation**

### Transformation Examples

| Original | Transformed |
|----------|-------------|
| `pyautogui.press('<')` | `pyautogui.hotkey("shift", ",")` |
| `pyautogui.typewrite('<html>')` | `pyautogui.hotkey("shift", ","); pyautogui.typewrite('html>')` |
| `pyautogui.typewrite('a<b<c')` | `pyautogui.typewrite('a'); pyautogui.hotkey("shift", ","); pyautogui.typewrite('b'); pyautogui.hotkey("shift", ","); pyautogui.typewrite('c')` |

The fix is automatically applied before execution for both string and dictionary action formats in [step()](OSWorld-main/desktop_env/desktop_env.py:413-418)().

**Sources:** [desktop_env/desktop_env.py:26-92](), [desktop_env/desktop_env.py:413-418]()

## Action Space Selection

The action space is specified during [DesktopEnv initialization](OSWorld-main/desktop_env/desktop_env.py:105)():

```python
env = DesktopEnv(
    provider_name="vmware",
    path_to_vm="/path/to/vm.vmx",
    action_space="pyautogui",  # or "computer_13", "claude_computer_use", "autoglm_computer_use"
    # ... other parameters
)
```

The action space must be one of the four supported formats, validated by the [assertion](OSWorld-main/desktop_env/desktop_env.py:188)():

```python
assert action_space in ["computer_13", "pyautogui", "claude_computer_use", "autoglm_computer_use"]
```

**Sources:** [desktop_env/desktop_env.py:99-189]()

## Action History Tracking

The environment maintains an action history for evaluation purposes. Each action passed to [step()](OSWorld-main/desktop_env/desktop_env.py:383)() is appended to `self.action_history`, which is checked during [evaluation](OSWorld-main/desktop_env/desktop_env.py:437-443)() for special handling of `FAIL` actions.

```mermaid
graph LR
    subgraph "Action Flow"
        StepCall["step(action)"]
        AppendHistory["action_history.append(action)"]
        Execute["Execute action on VM"]
    end
    
    subgraph "Evaluation"
        EvaluateCall["evaluate()"]
        CheckLastAction{"Last action == FAIL?"}
        InfeasibleCheck{"evaluator.func == 'infeasible'?"}
        ReturnOne["Return 1"]
        ReturnZero["Return 0"]
        NormalEval["Normal evaluation"]
    end
    
    StepCall --> AppendHistory
    AppendHistory --> Execute
    
    EvaluateCall --> CheckLastAction
    CheckLastAction -->|Yes| InfeasibleCheck
    CheckLastAction -->|No| NormalEval
    
    InfeasibleCheck -->|Yes| ReturnOne
    InfeasibleCheck -->|No| ReturnZero
```

**Diagram: Action History and Evaluation**

**Sources:** [desktop_env/desktop_env.py:381-383](), [desktop_env/desktop_env.py:436-443]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [OSWorld-main/CONTRIBUTION.md](OSWorld-main/CONTRIBUTION.md)

</details>



This document provides an overview of the development workflow and contribution process for OSWorld. It covers how to set up a development environment, maintain code quality, and contribute to the project through bug reports, feature implementations, new tasks, or agent baselines.

For detailed information on specific aspects of development:
- For environment setup and tooling, see [Development Environment](#9.1)
- For code quality standards and test execution, see [Code Quality and Testing](#9.2)
- For the contribution process and guidelines, see [Contributing Guidelines](#9.3)
- For documentation building and updates, see [Documentation](#9.4)

## Contribution Philosophy

OSWorld welcomes contributions from developers of all experience levels. Contributions can include:
- **Bug Reports**: Identifying and documenting unexpected behaviors or errors
- **Feature Implementations**: Adding new capabilities to the core framework
- **Task Contributions**: Expanding the benchmark with new evaluation tasks
- **Agent Baselines**: Implementing new agent models for comparison
- **Documentation**: Improving clarity and completeness of technical documentation
- **Code Reviews**: Reviewing pull requests from other contributors

**Sources**: Diagram 6 from high-level system architecture

## Repository Structure

The OSWorld codebase is organized into distinct functional areas, each serving a specific purpose in the system architecture.

### Core Repository Layout

```mermaid
graph TB
    Root["OSWorld Repository Root"]
    
    DesktopEnv["desktop_env/<br/>Core Framework"]
    Evaluators["desktop_env/evaluators/<br/>Evaluation System"]
    Controllers["desktop_env/controllers/<br/>VM Command Execution"]
    Providers["desktop_env/providers/<br/>VM Provider Implementations"]
    
    EvalExamples["evaluation_examples/<br/>Task Definitions"]
    MMAgents["mm_agents/<br/>Agent Implementations"]
    
    Config[".mise.toml, .envrc<br/>Environment Configuration"]
    PreCommit[".pre-commit-config.yaml<br/>Code Quality Hooks"]
    CI[".github/workflows/<br/>CI Test Suites"]
    
    Docs["docs/<br/>Documentation"]
    
    Root --> DesktopEnv
    Root --> EvalExamples
    Root --> MMAgents
    Root --> Config
    Root --> PreCommit
    Root --> CI
    Root --> Docs
    
    DesktopEnv --> Evaluators
    DesktopEnv --> Controllers
    DesktopEnv --> Providers
    
    Evaluators --> Getters["getters/<br/>State Retrieval Functions"]
    Evaluators --> Metrics["metrics/<br/>Comparison Functions"]
    
    Controllers --> PythonController["python.py<br/>PythonController"]
    Controllers --> SetupController["setup.py<br/>SetupController"]
    
    Providers --> VMware["vmware.py"]
    Providers --> VirtualBox["virtualbox.py"]
    Providers --> Docker["docker.py"]
    Providers --> AWS["aws.py"]
```

**Sources**: Diagram 1 (Overall OSWorld System Architecture), Diagram 6 (Development and Contribution Workflow)

### Key Directories and Components

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `desktop_env/` | Core framework implementing gym interface | `desktop_env.py`, `actions.py` |
| `desktop_env/controllers/` | VM command execution and setup | `python.py`, `setup.py` |
| `desktop_env/providers/` | VM provider implementations | `vmware.py`, `virtualbox.py`, `docker.py`, `aws.py` |
| `desktop_env/evaluators/` | Evaluation metrics and getters | `getters/__init__.py`, various getter modules |
| `evaluation_examples/` | Benchmark task definitions | JSON files with task configurations |
| `mm_agents/` | Agent implementation baselines | Agent classes implementing the agent interface |
| `.github/workflows/` | CI/CD pipeline definitions | `gpu_unit_tests.yml`, `cpu_unit_tests.yml`, `vllm.yml`, `sglang.yml` |

**Sources**: Diagram 1 (Overall OSWorld System Architecture), CONTRIBUTING.md (from verl example)

## Development Workflow Overview

The standard development workflow follows these stages:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Fork as "Forked Repository"
    participant Local as "Local Environment"
    participant PreCommit as "Pre-commit Hooks"
    participant CI as "GitHub Actions CI"
    participant Main as "Main Repository"
    
    Dev->>Fork: Fork repository
    Dev->>Local: Clone fork locally
    Dev->>Local: Install mise + direnv
    Local->>Local: Setup Python 3.12 venv
    Dev->>Local: pip install -e .[test,vllm]
    Dev->>PreCommit: Install pre-commit hooks
    
    loop Development Cycle
        Dev->>Local: Make code changes
        Dev->>Local: Run tests locally
        Dev->>PreCommit: Run pre-commit checks
        PreCommit->>PreCommit: ruff linting
        PreCommit->>PreCommit: autogen-trainer-cfg
        PreCommit-->>Dev: Pass/Fail
    end
    
    Dev->>Fork: Push changes to branch
    Dev->>Main: Create Pull Request
    Main->>CI: Trigger test workflows
    CI->>CI: GPU unit tests
    CI->>CI: CPU unit tests
    CI->>CI: vLLM tests
    CI->>CI: SGLang tests
    CI-->>Main: Test results
    Main->>Main: Code review
    Main->>Main: Merge PR
```

**Sources**: CONTRIBUTING.md (verl example structure), Diagram 6 (Development and Contribution Workflow)

## Issue Labels and Navigation

OSWorld uses GitHub issue labels to categorize and prioritize work. These labels help contributors find appropriate issues based on their experience level and interest areas.

### Issue Label System

| Label | Purpose | Target Audience |
|-------|---------|-----------------|
| `good first issue` | Beginner-friendly issues with limited scope | New contributors |
| `call for contribution` | Community-requested features or tasks | All contributors |
| `RFC` | Request for Comments on architectural decisions | Experienced developers |
| `roadmap` | Future development plans and strategic initiatives | Project maintainers and stakeholders |
| `bug` | Confirmed bugs requiring fixes | Bug fixers |
| `enhancement` | New features or improvements | Feature developers |
| `documentation` | Documentation improvements needed | Technical writers |

**Finding Issues to Contribute**:
- Browse [good first issues](https://github.com/Gen-Verse/Open-AgentRL/issues?q=is%3Aissue+state%3Aopen+label%3A%22good+first+issue%22) for entry-level contributions
- Check [call for contribution](https://github.com/Gen-Verse/Open-AgentRL/issues?q=is%3Aissue+state%3Aopen+label%3A%22call+for+contribution%22) for community-requested work
- Review [RFC issues](https://github.com/Gen-Verse/Open-AgentRL/issues?q=is%3Aissue+state%3Aopen+label%3ARFC) for architectural discussions
- Examine [roadmap issues](https://github.com/Gen-Verse/Open-AgentRL/issues?q=state%3Aopen+label%3A%22roadmap%22) for long-term planning

**Sources**: CONTRIBUTING.md (verl example), Diagram 6 (Development and Contribution Workflow)

## Contribution Types

### Code Contributions

Code contributions can target different areas of the system:

```mermaid
graph LR
    ContribTypes["Contribution<br/>Types"]
    
    CoreFramework["Core Framework<br/>desktop_env/"]
    Evaluators["Evaluation System<br/>evaluators/"]
    Providers["VM Providers<br/>providers/"]
    Agents["Agent Baselines<br/>mm_agents/"]
    Tasks["Benchmark Tasks<br/>evaluation_examples/"]
    
    ContribTypes --> CoreFramework
    ContribTypes --> Evaluators
    ContribTypes --> Providers
    ContribTypes --> Agents
    ContribTypes --> Tasks
    
    CoreFramework --> DesktopEnvPy["desktop_env.py<br/>DesktopEnv class"]
    CoreFramework --> ActionsPy["actions.py<br/>Action definitions"]
    
    Evaluators --> NewGetters["New getter functions<br/>getters/"]
    Evaluators --> NewMetrics["New metric functions<br/>metrics/"]
    
    Providers --> ProviderImpl["New provider class<br/>Implements provider API"]
    
    Agents --> AgentImpl["New agent class<br/>Implements agent interface"]
    
    Tasks --> TaskJSON["New task JSON<br/>Config + evaluator"]
```

**Sources**: Diagram 6 (Development and Contribution Workflow), Diagram 1 (Overall OSWorld System Architecture)

#### Core Framework Contributions

Contributions to `desktop_env/` involve:
- Enhancing `DesktopEnv` class functionality [desktop_env/desktop_env.py]()
- Adding new action types to `actions.py` [desktop_env/actions.py]()
- Improving controller implementations in `desktop_env/controllers/` [desktop_env/controllers/python.py](), [desktop_env/controllers/setup.py]()

#### Evaluation System Contributions

Contributions to `desktop_env/evaluators/` include:
- New getter functions for retrieving VM state [desktop_env/evaluators/getters/]()
- New metric functions for comparing expected vs actual state [desktop_env/evaluators/metrics/]()
- Application-specific evaluators [desktop_env/evaluators/getters/chrome.py](), [desktop_env/evaluators/getters/vlc.py]()

See [Metrics and Getters](#5.2) for detailed information on implementing evaluation components.

#### VM Provider Contributions

Adding support for new VM providers requires implementing the provider API in `desktop_env/providers/`:
- `start()`: Launch VM instance
- `stop()`: Shutdown VM instance
- `revert_snapshot()`: Restore VM to clean state
- Configuration management for provider-specific settings

See [VM Providers](#6) for existing provider implementations.

#### Agent Implementation Contributions

New agent baselines in `mm_agents/` must:
- Implement the agent interface documented in [Agent Interface](#8.1)
- Support at least one action space format ([Action Spaces](#8.3))
- Include configuration for model parameters and inference settings

See [Baseline Agents](#8.2) for reference implementations.

#### Benchmark Task Contributions

New tasks in `evaluation_examples/` require:
- Task configuration JSON with setup instructions
- Evaluator specification with metric and getter functions
- Expected state definition for result comparison
- Documentation of task requirements and assumptions

See [Task Configuration](#4.1) for task definition format.

**Sources**: Diagram 4 (Evaluation System Architecture), Diagram 1 (Overall OSWorld System Architecture)

### Non-Code Contributions

Non-code contributions are equally valuable:

- **Bug Reports**: Detailed issue reports with reproduction steps, expected vs actual behavior, environment details
- **Feature Requests**: Proposals for new capabilities with use cases and rationale
- **Documentation**: Improvements to README files, wiki pages, API documentation, tutorials
- **Code Reviews**: Feedback on pull requests, testing of proposed changes
- **Community Support**: Answering questions, helping other users troubleshoot issues

**Sources**: CONTRIBUTING.md (verl example)

## Development Toolchain

OSWorld uses a standardized toolchain to ensure consistency across development environments:

### Environment Management

- **mise**: Version management for Python and other dependencies [.mise.toml]()
- **direnv**: Automatic environment activation [.envrc]()
- **Python 3.12**: Required Python version
- **Virtual environment**: Isolated dependency installation

### Code Quality Tools

- **pre-commit**: Git hook framework for automated checks [.pre-commit-config.yaml]()
- **ruff**: Fast Python linter and formatter
- **autogen-trainer-cfg**: Automatic configuration file generation

### Testing Infrastructure

- **pytest**: Test framework
- **GitHub Actions**: CI/CD platform running:
  - GPU unit tests [.github/workflows/gpu_unit_tests.yml]()
  - CPU unit tests [.github/workflows/cpu_unit_tests.yml]()
  - vLLM integration tests [.github/workflows/vllm.yml]()
  - SGLang integration tests [.github/workflows/sgl.yml]()

See [Development Environment](#9.1) for detailed setup instructions and [Code Quality and Testing](#9.2) for usage guidelines.

**Sources**: Diagram 6 (Development and Contribution Workflow), CONTRIBUTING.md (verl example)

## Quick Start for Contributors

### Initial Setup

1. **Fork and Clone**:
   ```bash
   # Fork repository on GitHub
   git clone https://github.com/YOUR_USERNAME/Open-AgentRL.git
   cd Open-AgentRL
   ```

2. **Environment Setup**:
   ```bash
   # Install mise and direnv
   # Follow instructions in Development Environment section
   
   # Install dependencies
   pip install -e .[test,vllm]
   # or
   pip install -e .[test,sglang]
   ```

3. **Pre-commit Installation**:
   ```bash
   pip install pre-commit
   pre-commit install
   ```

4. **Verify Setup**:
   ```bash
   # Run pre-commit on all files
   pre-commit run --all-files
   
   # Run tests (requires VM provider configured)
   pytest tests/
   ```

### Making Changes

1. **Create Feature Branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Implement Changes**:
   - Edit relevant files in `desktop_env/`, `mm_agents/`, or `evaluation_examples/`
   - Follow code style guidelines
   - Add or update tests

3. **Run Quality Checks**:
   ```bash
   # Run pre-commit hooks
   pre-commit run
   
   # Run specific hook
   pre-commit run --all-files ruff
   ```

4. **Commit and Push**:
   ```bash
   git add .
   git commit -m "feat: add new feature"
   git push origin feature/your-feature-name
   ```

5. **Create Pull Request**:
   - Navigate to GitHub and create PR from your branch
   - Fill out PR template
   - Wait for CI checks to pass
   - Address code review feedback

**Sources**: CONTRIBUTING.md (verl example), Diagram 6 (Development and Contribution Workflow)

## Pull Request Guidelines

### PR Title Format

Follow conventional commit format:
- `feat: add new getter for Firefox bookmarks`
- `fix: resolve snapshot revert issue in VMware provider`
- `docs: update installation instructions`
- `test: add integration test for parallel execution`
- `refactor: simplify action space conversion`

### PR Checklist

Before submitting a pull request:

- [ ] Code follows pre-commit lint rules (ruff passes)
- [ ] All existing tests pass
- [ ] New tests added for new functionality
- [ ] Documentation updated for user-facing changes
- [ ] CHANGELOG.md updated (if applicable)
- [ ] PR description explains motivation and changes
- [ ] Related issues linked in PR description

### Review Process

1. **Automated Checks**: GitHub Actions CI runs all test suites
2. **Maintainer Review**: Core maintainers review code quality, architecture, and functionality
3. **Community Feedback**: Other contributors may provide feedback
4. **Revisions**: Address feedback and push updates
5. **Approval**: Maintainer approves PR
6. **Merge**: PR merged into main branch

**Sources**: CONTRIBUTING.md (verl example)

## Getting Help

Resources for contributors:

- **Issues**: Search existing issues or create new ones for questions
- **Discussions**: Use GitHub Discussions for general questions and design discussions
- **Pull Requests**: Review existing PRs to understand code review standards
- **Documentation**: Read the complete wiki for technical details
- **Code**: Browse the codebase to understand implementation patterns

## License and Copyright

All contributions are subject to the Apache License 2.0. By submitting a pull request, you agree that your contributions will be licensed under the same license as the project.

See [License and Copyright](#10.4) for complete license details.

**Sources**: CONTRIBUTING.md (verl example)

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [OSWorld-main/.envrc](OSWorld-main/.envrc)
- [OSWorld-main/.mise.toml](OSWorld-main/.mise.toml)

</details>



## Purpose and Scope

This page covers the setup of a local development environment for contributing to OSWorld. It includes instructions for configuring the Python environment using `mise` and `direnv`, installing dependencies, and preparing VM providers for development. For VM provider configuration details, see [VM Provider Configuration](#2.2). For code quality tools and testing workflows, see [Code Quality and Testing](#9.2). For contribution guidelines, see [Contributing Guidelines](#9.3).

**Sources:** [OSWorld-main/.envrc:1-6](), [OSWorld-main/.mise.toml:1-6]()
</thinking>

---

## Prerequisites

Before setting up your development environment, ensure you have the following:

| Requirement | Version/Details | Notes |
|-------------|----------------|-------|
| **Python** | 3.12 | Exact version required by mise configuration |
| **Git** | Latest stable | For repository cloning and version control |
| **curl** | Latest | Required for mise installation |
| **direnv** | Latest | Optional but recommended for automatic environment activation |
| **VM Provider** | VMware/VirtualBox/Docker | At least one provider for testing (see [VM Provider Configuration](#2.2)) |

**Sources:** [OSWorld-main/.mise.toml:1-6]()

---

## Prerequisites

Before setting up your development environment, ensure you have the following:

| Requirement | Version/Details | Notes |
|-------------|----------------|-------|
| **Python** | 3.10 or higher | Required for verl and dependencies |
| **Git** | Latest stable | For repository cloning and version control |
| **CUDA Toolkit** | 11.8+ or 12.1+ | Required for NVIDIA GPU support (see [Hardware Requirements](#6.2)) |
| **pip** | Latest | Python package manager |
| **Build tools** | gcc, g++, make | Required for compiling native extensions |
| **GPU** | NVIDIA A100/H100 or AMD MI250X/MI300X | See [Hardware Requirements](#6.2) for details |

**Sources:** [CONTRIBUTING.md:20-23]()

---

## Development Workflow Overview

```mermaid
graph TB
    CLONE["git clone OSWorld"]
    ENVRC["cd OSWorld<br/>direnv allow"]
    
    MISE_INSTALL["mise installs:<br/>Python 3.12<br/>.venv creation"]
    
    DEPS["pip install -r requirements.txt<br/>pip install -e ."]
    
    VM_SETUP["Configure VM Provider:<br/>VMware/VirtualBox/Docker"]
    
    PRECOMMIT["pip install pre-commit<br/>pre-commit install"]
    
    DEVELOP["Edit code in:<br/>desktop_env/,<br/>evaluation_examples/,<br/>mm_agents/"]
    
    LINT["pre-commit run<br/>--all-files"]
    
    TEST_LOCAL["python run.py<br/>--headless<br/>Test single task"]
    
    PR["git push<br/>Create Pull Request"]
    
    CLONE --> ENVRC
    ENVRC --> MISE_INSTALL
    MISE_INSTALL --> DEPS
    DEPS --> VM_SETUP
    VM_SETUP --> PRECOMMIT
    PRECOMMIT --> DEVELOP
    DEVELOP --> LINT
    LINT --> TEST_LOCAL
    TEST_LOCAL --> PR
```

**Diagram: Development workflow for OSWorld from repository clone to pull request**

The workflow begins with repository cloning and automatic environment setup via `direnv`. The `mise` tool manages Python installation and virtual environment creation. After dependency installation and VM provider configuration, developers can modify OSWorld components and validate changes locally before submitting pull requests.

**Sources:** [OSWorld-main/.envrc:1-6](), [OSWorld-main/.mise.toml:1-6]()

---

## Automated Environment Setup with mise and direnv

### Environment Management Architecture

OSWorld uses `mise` (formerly rtx) and `direnv` for automated, reproducible development environment setup:

```mermaid
graph TB
    DIRENV["direnv<br/>(Shell integration)"]
    ENVRC[".envrc file<br/>(Environment trigger)"]
    MISE["mise<br/>(Tool version manager)"]
    MISE_TOML[".mise.toml<br/>(Tool configuration)"]
    
    PYTHON["Python 3.12<br/>(Installed by mise)"]
    VENV[".venv/<br/>(Virtual environment)"]
    
    DEPS["requirements.txt<br/>desktop_env dependencies"]
    
    SHELL["cd OSWorld/<br/>(Directory entry)"]
    
    SHELL --> DIRENV
    DIRENV --> ENVRC
    ENVRC --> MISE
    MISE --> MISE_TOML
    MISE_TOML --> PYTHON
    MISE_TOML --> VENV
    VENV --> DEPS
```

**Diagram: Automated environment activation flow using mise and direnv**

When you `cd` into the OSWorld directory, `direnv` automatically detects [.envrc:1-6]() and triggers `mise`. The `mise` tool reads [.mise.toml:1-6]() to install Python 3.12 and create a virtual environment at `.venv/`. This ensures all developers use consistent tooling without manual configuration.

**Sources:** [OSWorld-main/.envrc:1-6](), [OSWorld-main/.mise.toml:1-6]()

### Initial Setup

#### Step 1: Install direnv (Optional but Recommended)

```bash
# macOS
brew install direnv

# Ubuntu/Debian
sudo apt install direnv

# Add to your shell rc file (~/.bashrc, ~/.zshrc, etc.)
eval "$(direnv hook bash)"  # for bash
eval "$(direnv hook zsh)"   # for zsh
```

#### Step 2: Clone Repository

```bash
git clone https://github.com/Gen-Verse/Open-AgentRL.git
cd OSWorld-main
```

#### Step 3: Automatic mise Installation and Configuration

If using `direnv`:

```bash
# Allow direnv to execute .envrc
direnv allow

# mise is automatically installed to ~/.local/bin/mise
# Python 3.12 is automatically installed
# .venv is automatically created
```

The [.envrc:1-6]() file performs these operations:
1. Watches [.mise.toml:1-6]() for configuration changes
2. Downloads and installs `mise` to `~/.local/bin/mise` if not present
3. Trusts the configuration automatically
4. Installs Python 3.12 and creates `.venv/`
5. Activates the virtual environment

**Sources:** [OSWorld-main/.envrc:1-6]()

#### Step 4: Manual Setup (Without direnv)

If not using `direnv`, install `mise` manually:

```bash
# Install mise
curl -sf https://mise.run | sh

# Add to PATH (add to ~/.bashrc or ~/.zshrc)
export PATH="$HOME/.local/bin:$PATH"

# Install Python 3.12 and create venv
mise install
mise direnv activate

# Activate virtual environment manually
source .venv/bin/activate
```

**Sources:** [OSWorld-main/.envrc:2-5]()

### Configuration Files

#### .mise.toml Configuration

```toml
[tools]
python = "3.12"

[env]
_.python.venv = { path = ".venv", create = true }
```

This configuration:
- Specifies Python 3.12 as the required version
- Creates a virtual environment at `.venv/`
- Automatically activates the environment when in the directory

**Sources:** [OSWorld-main/.mise.toml:1-6]()

#### .envrc Configuration

```bash
watch_file .mise.toml
[[ -e ~/.local/bin/mise ]] || (curl -sf https://mise.run | MISE_QUIET=1 sh)
~/.local/bin/mise trust 2> /dev/null
~/.local/bin/mise install -qy
direnv_load ~/.local/bin/mise direnv exec
```

This script:
- Watches [.mise.toml:1-6]() for changes and reloads when modified
- Installs `mise` silently if not present
- Trusts the configuration automatically
- Installs required tools quietly
- Loads the mise-managed environment into the current shell

**Sources:** [OSWorld-main/.envrc:1-6]()

---

## Installing OSWorld Dependencies

### Repository Structure

```mermaid
graph TB
    OSWORLD["OSWorld Repository"]
    
    DESKTOP_ENV["desktop_env/<br/>Core DesktopEnv framework"]
    CONTROLLERS["desktop_env/controllers/<br/>PythonController, SetupController"]
    EVALUATORS["desktop_env/evaluators/<br/>Metrics and getters"]
    PROVIDERS["desktop_env/providers/<br/>VM provider implementations"]
    
    EXAMPLES["evaluation_examples/<br/>Task definitions"]
    AGENTS["mm_agents/<br/>Agent implementations"]
    
    SCRIPTS["run.py, run_multienv.py<br/>Execution scripts"]
    
    OSWORLD --> DESKTOP_ENV
    DESKTOP_ENV --> CONTROLLERS
    DESKTOP_ENV --> EVALUATORS
    DESKTOP_ENV --> PROVIDERS
    
    OSWORLD --> EXAMPLES
    OSWORLD --> AGENTS
    OSWORLD --> SCRIPTS
```

**Diagram: OSWorld repository structure with key development directories**

**Sources:** High-level system diagrams

### Installation Commands

After environment setup, install OSWorld and its dependencies:

```bash
# Ensure you're in the virtual environment
# (automatic with direnv, or run: source .venv/bin/activate)

# Install core dependencies
pip install -r requirements.txt

# Install OSWorld in editable mode
pip install -e .

# Install development dependencies (testing, linting)
pip install pre-commit pytest ruff

# Install optional dependencies for specific providers
pip install docker  # For Docker provider
pip install boto3   # For AWS provider
```

### Core Dependencies

OSWorld requires the following key packages:

| Dependency | Purpose | Version Constraints |
|------------|---------|-------------------|
| **gymnasium** | Gym interface for `DesktopEnv` | Latest stable |
| **Pillow** | Screenshot processing | Latest stable |
| **requests** | HTTP communication with VM | Latest stable |
| **websocket-client** | Chrome DevTools Protocol | Latest stable |
| **pydantic** | Configuration validation | v2.x |
| **python-dotenv** | Environment variable management | Latest stable |

For VM-specific dependencies, see [VM Provider Configuration](#2.2).

**Sources:** High-level system diagrams

---

## Pre-commit Hooks Configuration

### Installing Pre-commit

Pre-commit hooks enforce code quality standards automatically before each commit:

```bash
# Install pre-commit package (if not already installed)
pip install pre-commit

# Install git hooks in your local repository
pre-commit install
```

After installation, hooks run automatically on `git commit`. If OSWorld includes a `.pre-commit-config.yaml`, the hooks are defined there.

**Sources:** [CONTRIBUTING.md:24-39]()

### Running Pre-commit Manually

```mermaid
graph TB
    STAGED["git add files"]
    
    RUN_STAGED["pre-commit run<br/>(staged files only)"]
    RUN_ALL["pre-commit run --all-files<br/>(entire repository)"]
    RUN_SPECIFIC["pre-commit run<br/>--all-files<br/>HOOK_ID"]
    
    HOOK_RUFF["ruff:<br/>Python linting<br/>and formatting"]
    HOOK_TRAILING["trailing-whitespace:<br/>Remove trailing spaces"]
    HOOK_YAML["check-yaml:<br/>Validate YAML syntax"]
    
    PASS["✓ All checks passed<br/>Ready to commit"]
    FAIL["✗ Failures detected<br/>Review output"]
    FIX["Auto-fix applied or<br/>manual fix required"]
    
    STAGED --> RUN_STAGED
    STAGED --> RUN_ALL
    STAGED --> RUN_SPECIFIC
    
    RUN_STAGED --> HOOK_RUFF
    RUN_STAGED --> HOOK_TRAILING
    RUN_STAGED --> HOOK_YAML
    
    RUN_ALL --> HOOK_RUFF
    RUN_ALL --> HOOK_TRAILING
    RUN_ALL --> HOOK_YAML
    
    RUN_SPECIFIC --> HOOK_RUFF
    
    HOOK_RUFF --> PASS
    HOOK_RUFF --> FAIL
    HOOK_TRAILING --> PASS
    HOOK_TRAILING --> FAIL
    HOOK_YAML --> PASS
    HOOK_YAML --> FAIL
    
    FAIL --> FIX
    FIX --> RUN_STAGED
```

**Diagram: Pre-commit hook execution flow for code quality validation**

**Sources:** [CONTRIBUTING.md:28-39]()

### Pre-commit Hook Commands

| Command | Purpose | When to Use |
|---------|---------|-------------|
| `pre-commit run` | Check staged files only | Quick validation before commit |
| `pre-commit run --all-files` | Check entire repository | Before creating a PR, after major changes |
| `pre-commit run --all-files --show-diff-on-failure ruff` | Run specific hook with diff output | Debug specific linting issues |
| `pre-commit autoupdate` | Update hooks to latest versions | Periodically to stay current |
| `pre-commit clean` | Clear pre-commit cache | Resolve cache-related issues |

### Common Pre-commit Hooks

Pre-commit hooks typically used in Python projects like OSWorld:

- **ruff**: Fast Python linter and formatter
- **trailing-whitespace**: Removes trailing whitespace from lines
- **end-of-file-fixer**: Ensures files end with a newline
- **check-yaml**: Validates YAML file syntax
- **check-json**: Validates JSON file syntax
- **mixed-line-ending**: Detects mixed line endings

**Sources:** [CONTRIBUTING.md:36-39]()

---

## Verifying Your Installation

### Testing DesktopEnv Setup

After installation, verify your setup by testing the core `DesktopEnv` interface:

```bash
# Test Python environment
python -c "import gymnasium; import desktop_env; print('OSWorld installed successfully')"

# Verify VM provider is accessible
# For VMware:
vmrun list

# For VirtualBox:
VBoxManage list vms

# For Docker:
docker ps
```

### Running a Test Task

Execute a simple task to verify end-to-end functionality:

```bash
# Run a basic task in headless mode
python run.py \
    --path_to_vm /path/to/vm \
    --provider vmware \
    --headless \
    --observation_type screenshot \
    --model test \
    --test_config_path evaluation_examples/test_basic.json

# Expected output: Task execution with screenshots and results
```

**Sources:** High-level system diagrams

### Component-Level Verification

```mermaid
graph TB
    VERIFY_ENV["Verify Environment:<br/>python -c 'import desktop_env'"]
    
    VERIFY_PROVIDER["Verify VM Provider:<br/>vmrun/VBoxManage/docker"]
    
    VERIFY_CONTROLLER["Test PythonController:<br/>python desktop_env/controllers/python.py"]
    
    VERIFY_EVAL["Test Evaluators:<br/>python -c 'from desktop_env.evaluators import *'"]
    
    RUN_TASK["Run Test Task:<br/>python run.py --test_config"]
    
    SUCCESS["✓ Development environment ready"]
    FAIL["✗ Review error messages<br/>Check dependencies/VM setup"]
    
    VERIFY_ENV --> VERIFY_PROVIDER
    VERIFY_PROVIDER --> VERIFY_CONTROLLER
    VERIFY_CONTROLLER --> VERIFY_EVAL
    VERIFY_EVAL --> RUN_TASK
    
    RUN_TASK --> SUCCESS
    RUN_TASK --> FAIL
```

**Diagram: Component verification steps for OSWorld installation**

**Sources:** High-level system diagrams

---

## Common Setup Issues

### Issue: mise Not Installing Automatically

**Symptom:** `direnv` does not trigger `mise` installation

**Solution:**
```bash
# Manually install mise
curl -sf https://mise.run | sh

# Add to PATH
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc

# Run mise install manually
mise install
```

**Sources:** [OSWorld-main/.envrc:2]()

### Issue: Python Version Mismatch

**Symptom:** Wrong Python version activated, or Python 3.12 not found

**Solution:**
```bash
# Verify mise is managing Python
mise current

# Force reinstall Python 3.12
mise install python@3.12

# Verify correct version
python --version  # Should show Python 3.12.x
```

**Sources:** [OSWorld-main/.mise.toml:2]()

### Issue: Virtual Environment Not Activating

**Symptom:** `.venv` not created or not activated automatically

**Solution:**
```bash
# Without direnv, activate manually
source .venv/bin/activate

# If .venv doesn't exist, create it
python -m venv .venv

# Or let mise recreate it
rm -rf .venv
mise install
```

**Sources:** [OSWorld-main/.mise.toml:5-6]()

### Issue: VM Provider Not Found

**Symptom:** `DesktopEnv` cannot find VMware/VirtualBox/Docker

**Solution:**
1. For VMware: Ensure `vmrun` is in PATH
   ```bash
   export PATH="/Applications/VMware Fusion.app/Contents/Library:$PATH"  # macOS
   ```
2. For VirtualBox: Ensure `VBoxManage` is in PATH
   ```bash
   export PATH="/usr/local/bin:$PATH"
   ```
3. For Docker: Ensure Docker daemon is running
   ```bash
   sudo systemctl start docker  # Linux
   ```

See [VM Provider Configuration](#2.2) for detailed setup instructions.

**Sources:** High-level system diagrams

### Issue: Import Errors After Installation

**Symptom:** `ModuleNotFoundError: No module named 'desktop_env'`

**Solution:**
1. Verify installation: `pip list | grep desktop-env`
2. Reinstall in editable mode: `pip install -e .`
3. Check virtual environment is activated: `which python` should point to `.venv/bin/python`

### Issue: Pre-commit Hook Failures

**Symptom:** `ruff` or other hooks fail on commit

**Solution:**
```bash
# Run hooks manually to see detailed errors
pre-commit run --all-files --show-diff-on-failure

# Update pre-commit hooks to latest versions
pre-commit autoupdate

# Clear pre-commit cache if needed
pre-commit clean
```

**Sources:** [CONTRIBUTING.md:28-39]()

---

## Development Environment Variants

### VM Provider-Specific Setups

Different VM providers require different development configurations:

| Provider | Development Machine | Configuration Required |
|----------|-------------------|----------------------|
| **VMware Workstation Pro** | Windows/Linux desktop | VMware license, `vmrun` CLI access |
| **VirtualBox** | Cross-platform | VirtualBox installation, `VBoxManage` CLI |
| **Docker + KVM** | Linux server | Docker, KVM kernel module, nested virtualization |
| **AWS EC2** | Cloud infrastructure | AWS credentials, security groups, AMI access |

See [VM Provider Configuration](#2.2) for detailed setup instructions for each provider.

**Sources:** High-level system diagrams

### Headless vs. GUI Development

#### Headless Mode (Server/CI)

For server-based or automated development:

```bash
# Configure VM for headless operation
python run.py \
    --headless \
    --observation_type screenshot \
    --provider docker
```

Headless mode captures screenshots without displaying the VM GUI, suitable for:
- Server deployments without X11
- CI/CD pipelines
- Large-scale parallel evaluations

#### GUI Mode (Local Development)

For local development with visual feedback:

```bash
# Run with VM window visible
python run.py \
    --provider vmware \
    --observation_type screenshot
```

GUI mode displays the VM window, allowing:
- Visual debugging of agent actions
- Manual intervention during development
- Observation of task execution in real-time

**Sources:** High-level system diagrams

### Minimal Setup for Documentation/Configuration Changes

For documentation-only or configuration changes:

```bash
# Clone repository
git clone https://github.com/Gen-Verse/Open-AgentRL.git
cd OSWorld-main

# Use mise for environment
direnv allow

# Install only core dependencies (no VM providers)
pip install -r requirements-core.txt

# Install pre-commit for code quality
pip install pre-commit
pre-commit install
```

This minimal setup allows:
- Editing task configurations in `evaluation_examples/`
- Updating documentation
- Modifying evaluator getters and metrics
- Running pre-commit hooks

No VM provider is required for these changes.

**Sources:** [OSWorld-main/.envrc:1-6](), [OSWorld-main/.mise.toml:1-6]()

---

## Next Steps

After completing your development environment setup:

1. **Familiarize yourself with the codebase:** Review [System Architecture](#1.2) to understand component relationships
2. **Configure code quality tools:** See [Code Quality and Testing](#5.2) for detailed linting and testing procedures
3. **Learn the contribution workflow:** Review [Pull Request Guidelines](#5.4) before submitting changes
4. **Find issues to work on:** Check the repository's [good first issues](https://github.com/volcengine/verl/issues?q=is%3Aissue%20state%3Aopen%20label%3A%22good%20first%20issue%22) and [calls for contribution](https://github.com/volcengine/verl/issues?q=is%3Aissue%20state%3Aopen%20label%3A%22call%20for%20contribution%22)

**Sources:** [CONTRIBUTING.md:12-17]()

---

# Page: Code Quality and Testing

# Code Quality and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [OSWorld-main/.gitignore](OSWorld-main/.gitignore)

</details>



This document describes the code quality and testing infrastructure for the Open-AgentRL codebase. It covers linting, formatting, pre-commit hooks, continuous integration (CI) workflows, and guidelines for adding and maintaining tests. The goal is to ensure that all code contributions are reliable, maintainable, and consistent with project standards.

For information about setting up your development environment, see [Development Environment Setup](#5.1). For documentation build and update procedures, see [Documentation](#5.3). For pull request requirements and review process, see [Pull Request Guidelines](#5.4).

---

## Purpose and Scope

This page provides:

- An overview of code linting and formatting tools used in the project.
- Instructions for setting up and using pre-commit hooks.
- A description of the automated test infrastructure, including CI workflows for GPU, CPU, vLLM, and SGLang.
- Guidelines for adding new tests and ensuring code quality in contributions.

It does not cover documentation build processes or the full development environment setup.

**Sources:**  
[CONTRIBUTING.md:24-41]()

---

## Linting, Formatting, and Pre-commit Hooks

The Open-AgentRL codebase enforces code style and quality using pre-commit hooks. The primary tools are:

- **ruff**: For Python linting and formatting.
- **autogen-trainer-cfg**: For configuration file consistency.

Pre-commit hooks are required for all contributors to maintain code consistency and catch issues before code is committed.

### Setting Up Pre-commit

To install and activate pre-commit hooks:

```bash
pip install pre-commit
pre-commit install
```

You can run all hooks on staged changes or the entire repository:

```bash
pre-commit run
pre-commit run --all-files
```

To run a specific hook (e.g., `ruff`):

```bash
pre-commit run --all-files --show-diff-on-failure --color=always ruff
```

### Linting and Formatting Workflow Diagram

**Diagram: Linting and Pre-commit Hook Workflow**

```mermaid
flowchart TB
    "Developer"["Developer"] --> "pre-commit"["pre-commit"]
    "pre-commit" --> "ruff"["ruff (Python linter)"]
    "pre-commit" --> "autogen-trainer-cfg"["autogen-trainer-cfg"]
    "ruff" --> "Git Commit"["Git Commit"]
    "autogen-trainer-cfg" --> "Git Commit"
```

**Sources:**  
[CONTRIBUTING.md:24-39]()

---

## Continuous Integration (CI) Testing

Automated tests are run on every pull request and push using GitHub Actions. The CI system covers:

- GPU unit tests
- CPU unit tests
- vLLM-specific tests
- SGLang-specific tests

Each test suite is defined in a separate workflow YAML file under `.github/workflows/`.

### CI Workflows and Coverage

| Workflow Name         | File Location                                 | Coverage Area         |
|---------------------- |---------------------------------------------- |---------------------- |
| GPU Unit Tests        | `.github/workflows/gpu_unit_tests.yml`        | GPU-based code paths  |
| CPU Unit Tests        | `.github/workflows/cpu_unit_tests.yml`        | CPU-based code paths  |
| vLLM Tests            | `.github/workflows/vllm.yml`                  | vLLM integration      |
| SGLang Tests          | `.github/workflows/sgl.yml`                   | SGLang integration    |

### CI Workflow Structure Diagram

**Diagram: CI Workflow and Test Coverage**

```mermaid
flowchart TB
    "GitHub Actions"["GitHub Actions"] --> "gpu_unit_tests.yml"["gpu_unit_tests.yml"]
    "GitHub Actions" --> "cpu_unit_tests.yml"["cpu_unit_tests.yml"]
    "GitHub Actions" --> "vllm.yml"["vllm.yml"]
    "GitHub Actions" --> "sgl.yml"["sgl.yml"]
    "gpu_unit_tests.yml" --> "GPU Test Suite"["GPU Test Suite"]
    "cpu_unit_tests.yml" --> "CPU Test Suite"["CPU Test Suite"]
    "vllm.yml" --> "vLLM Test Suite"["vLLM Test Suite"]
    "sgl.yml" --> "SGLang Test Suite"["SGLang Test Suite"]
```

**Sources:**  
[CONTRIBUTING.md:41-47]()

---

## Adding and Maintaining Tests

When contributing new features or bug fixes, contributors are expected to add or update tests as appropriate. The process is as follows:

1. Identify the relevant CI workflow YAML file (e.g., `ppo_trainer`, `sft_trainer`).
2. Ensure the new or modified code paths are included in the `paths` section of the workflow.
3. Minimize the workload of test scripts to keep CI fast and reliable.
4. Follow examples from existing test scripts.

### Test Addition Process Table

| Step | Action                                                                                 |
|------|----------------------------------------------------------------------------------------|
| 1    | Find the relevant workflow YAML file for your feature                                  |
| 2    | Add or update path patterns in the `paths` section                                     |
| 3    | Write or update test scripts, keeping them minimal and focused                         |
| 4    | Verify that tests pass locally and in CI                                               |

**Sources:**  
[CONTRIBUTING.md:49-56]()

---

## Bridging System Names to Code Entities

The following diagrams map the natural language names of the testing and quality assurance systems to their concrete code entities and workflow files.

### Diagram: Code Quality System Mapping

```mermaid
flowchart TB
    "Pre-commit Hooks"["Pre-commit Hooks"] -->|"Configured in"| ".pre-commit-config.yaml"[".pre-commit-config.yaml"]
    "Python Linting"["Python Linting"] -->|"ruff"| "ruff"["ruff"]
    "Trainer Config Consistency"["Trainer Config Consistency"] -->|"autogen-trainer-cfg"| "autogen-trainer-cfg"["autogen-trainer-cfg"]
    "CI Workflows"["CI Workflows"] -->|"GPU Tests"| "gpu_unit_tests.yml"[".github/workflows/gpu_unit_tests.yml"]
    "CI Workflows" -->|"CPU Tests"| "cpu_unit_tests.yml"[".github/workflows/cpu_unit_tests.yml"]
    "CI Workflows" -->|"vLLM Tests"| "vllm.yml"[".github/workflows/vllm.yml"]
    "CI Workflows" -->|"SGLang Tests"| "sgl.yml"[".github/workflows/sgl.yml"]
    "Documentation"["Documentation"] -->|"See"| "CONTRIBUTING.md"["CONTRIBUTING.md"]
```

**Sources:**  
[CONTRIBUTING.md:24-56]()

---

### Diagram: Contributor Workflow from Code Change to CI

```mermaid
flowchart TD
    "Developer"["Developer"] -->|"Makes code changes"| "Local Repo"["Local Repo"]
    "Local Repo" -->|"Runs pre-commit hooks"| "pre-commit"["pre-commit"]
    "pre-commit" -->|"Checks with ruff, autogen-trainer-cfg"| "Staged Changes"["Staged Changes"]
    "Staged Changes" -->|"Pushes to GitHub"| "GitHub Repo"["GitHub Repo"]
    "GitHub Repo" -->|"Triggers"| "GitHub Actions"["GitHub Actions"]
    "GitHub Actions" -->|"Runs workflows"| "CI Workflows"[".github/workflows/*"]
    "CI Workflows" -->|"Reports status"| "Pull Request"["Pull Request"]
```

**Sources:**  
[CONTRIBUTING.md:24-56]()

---

## Summary

- Code quality is enforced through pre-commit hooks (notably `ruff` for linting).
- All code is tested via CI workflows on GitHub Actions, covering GPU, CPU, vLLM, and SGLang.
- Contributors must ensure new code is linted, formatted, and covered by tests.
- Test addition and maintenance are integral to the contribution process.

For further details on the development workflow, see [Development and Contributing](#5).

**Sources:**  
[CONTRIBUTING.md:24-81]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [OSWorld-main/CONTRIBUTION.md](OSWorld-main/CONTRIBUTION.md)

</details>



This page explains the contribution process for OSWorld, including how to find issues, submit pull requests, and participate in code reviews. It covers different types of contributions (code, documentation, tasks, agents) and the workflow from issue identification to merged PR.

For setting up your development environment, see [Development Environment](#9.1). For code quality tools and testing procedures, see [Code Quality and Testing](#9.2). For documentation authoring, see [Documentation](#9.4).

---

## Purpose and Scope

OSWorld welcomes contributions from the community to improve the desktop automation benchmark, expand task coverage, implement new agent baselines, and enhance the core framework. This guide provides the processes and best practices for contributing to the project.

**Contribution areas include:**

- **Core Framework**: Enhancements to `desktop_env/`, controllers, action spaces, and providers
- **Evaluation System**: New metrics, getters, and application-specific evaluators in `desktop_env/evaluators/`
- **Benchmark Tasks**: Additional task definitions in `evaluation_examples/`
- **Agent Implementations**: New baseline agents in `mm_agents/`
- **Documentation**: Improvements to guides, API references, and examples
- **Bug Reports**: Issue reports with reproduction steps and environment details

---

## Contribution Workflow

The following diagram illustrates the complete contribution lifecycle from issue identification to merged pull request:

```mermaid
graph TB
    subgraph "Issue Discovery"
        Browse["Browse GitHub Issues"]
        Labels["Filter by Labels"]
        GoodFirst["good first issue"]
        CallForContrib["call for contribution"]
        RFC["RFC - Design Discussions"]
        Roadmap["roadmap - Future Plans"]
    end
    
    subgraph "Development Process"
        Fork["Fork Repository"]
        Clone["Clone Fork Locally"]
        Branch["Create Feature Branch"]
        Develop["Implement Changes"]
        PreCommit["Run pre-commit Hooks"]
        LocalTest["Run Local Tests"]
    end
    
    subgraph "Submission"
        Push["Push to Fork"]
        PR["Create Pull Request"]
        FillTemplate["Complete PR Template"]
        LinkIssue["Link Related Issue"]
    end
    
    subgraph "Review Cycle"
        CI["GitHub Actions CI"]
        UnitTests["Unit Tests (GPU/CPU)"]
        IntegrationTests["Integration Tests (vLLM/SGLang)"]
        CodeReview["Maintainer Code Review"]
        RequestChanges["Request Changes"]
        Approve["Approve PR"]
    end
    
    subgraph "Merge"
        MergeCommit["Merge to Main"]
        CloseIssue["Close Linked Issue"]
        UpdateDocs["Update Documentation"]
    end
    
    Browse --> Labels
    Labels --> GoodFirst
    Labels --> CallForContrib
    Labels --> RFC
    Labels --> Roadmap
    
    GoodFirst --> Fork
    CallForContrib --> Fork
    RFC --> Fork
    Roadmap --> Fork
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Develop
    Develop --> PreCommit
    PreCommit --> LocalTest
    LocalTest --> Push
    
    Push --> PR
    PR --> FillTemplate
    FillTemplate --> LinkIssue
    
    LinkIssue --> CI
    CI --> UnitTests
    CI --> IntegrationTests
    CI --> CodeReview
    
    CodeReview -->|Changes Needed| RequestChanges
    RequestChanges --> Develop
    
    CodeReview -->|Approved| Approve
    UnitTests -->|Pass| Approve
    IntegrationTests -->|Pass| Approve
    
    Approve --> MergeCommit
    MergeCommit --> CloseIssue
    MergeCommit --> UpdateDocs
```

**Sources:**
- Diagram 6 from high-level architecture (Development and Contribution Workflow)
- CONTRIBUTING.md:1-90

---

## Finding Issues to Contribute

OSWorld uses GitHub issue labels to categorize contribution opportunities by difficulty and type:

### Issue Label Categories

| Label | Purpose | Ideal For |
|-------|---------|-----------|
| `good first issue` | Beginner-friendly tasks with clear scope | New contributors, first-time open source participants |
| `call for contribution` | Community-requested features or improvements | Contributors looking for high-impact work |
| `RFC` | Request for Comments on design proposals | Contributors interested in architecture discussions |
| `roadmap` | Long-term strategic initiatives | Contributors planning extended involvement |
| `bug` | Confirmed bugs requiring fixes | Contributors familiar with the affected component |
| `enhancement` | New features or improvements | Contributors with specific domain expertise |
| `documentation` | Documentation gaps or improvements | Writers, technical documentation specialists |
| `task-contribution` | New benchmark task proposals | Domain experts, task authors |
| `agent-baseline` | New agent implementation requests | ML researchers, agent developers |

### Searching for Issues

**Good first issues:**
```
https://github.com/Gen-Verse/Open-AgentRL/issues?q=is%3Aissue+state%3Aopen+label%3A%22good+first+issue%22
```

**Calls for contribution:**
```
https://github.com/Gen-Verse/Open-AgentRL/issues?q=is%3Aissue+state%3Aopen+label%3A%22call+for+contribution%22
```

**RFCs (architecture discussions):**
```
https://github.com/Gen-Verse/Open-AgentRL/issues?q=is%3Aissue+state%3Aopen+label%3ARFC
```

**Roadmap items:**
```
https://github.com/Gen-Verse/Open-AgentRL/issues?q=is%3Aissue+state%3Aopen+label%3Aroadmap
```

**Sources:**
- CONTRIBUTING.md:12-17

---

## Types of Contributions

### Code Contributions

#### Core Framework (`desktop_env/`)

Contributions to the core framework typically involve:

- **Action Space Enhancements**: New action types in [desktop_env/actions.py]()
- **Controller Improvements**: Extensions to [desktop_env/controllers/python.py]() or [desktop_env/controllers/setup.py]()
- **Provider Support**: New VM providers in `desktop_env/providers/`
- **Observation Types**: Additional observation formats in the DesktopEnv interface

```mermaid
graph LR
    subgraph "Core Framework Components"
        DesktopEnv["DesktopEnv<br/>(desktop_env/desktop_env.py)"]
        Actions["Action Space<br/>(desktop_env/actions.py)"]
        PythonController["PythonController<br/>(controllers/python.py)"]
        SetupController["SetupController<br/>(controllers/setup.py)"]
        Providers["Providers<br/>(providers/*.py)"]
    end
    
    ContribAction["New Action Type"] --> Actions
    ContribController["Controller Extension"] --> PythonController
    ContribController --> SetupController
    ContribProvider["New VM Provider"] --> Providers
    ContribObservation["Observation Type"] --> DesktopEnv
    
    Actions --> DesktopEnv
    PythonController --> DesktopEnv
    SetupController --> DesktopEnv
    Providers --> DesktopEnv
```

**Requirements:**
- Pre-commit hooks must pass (see [Code Quality and Testing](#9.2))
- Unit tests for new functionality
- Documentation updates in relevant wiki pages

**Sources:**
- desktop_env/desktop_env.py
- desktop_env/actions.py
- desktop_env/controllers/python.py
- desktop_env/controllers/setup.py

#### Evaluation System (`desktop_env/evaluators/`)

Contributions to the evaluation system include:

- **Metrics**: New comparison functions in [desktop_env/evaluators/metrics/]()
- **Getters**: State retrieval functions organized by category:
  - Chrome getters: [desktop_env/evaluators/getters/chrome.py]()
  - File getters: [desktop_env/evaluators/getters/file.py]()
  - Application-specific getters: [desktop_env/evaluators/getters/\<app\>.py]()
  - System getters: [desktop_env/evaluators/getters/system.py]()

```mermaid
graph TB
    subgraph "Evaluator Components"
        Metrics["Metric Functions<br/>(evaluators/metrics/)"]
        Getters["Getter Functions<br/>(evaluators/getters/)"]
    end
    
    subgraph "Getter Categories"
        Chrome["chrome.py<br/>Bookmarks, History, Tabs"]
        File["file.py<br/>VM Files, Cloud Files"]
        Apps["Application Getters<br/>vlc.py, gimp.py, vscode.py"]
        System["system.py<br/>Commands, Screen Size"]
    end
    
    ContribMetric["New Metric Function"] --> Metrics
    ContribGetter["New Getter"] --> Getters
    
    Getters --> Chrome
    Getters --> File
    Getters --> Apps
    Getters --> System
    
    Metrics -.-> TaskConfig["Task Configuration<br/>(evaluation_examples/)"]
    Chrome -.-> TaskConfig
    File -.-> TaskConfig
    Apps -.-> TaskConfig
    System -.-> TaskConfig
```

**Requirements:**
- Follow the getter function signature pattern
- Register new getters in [desktop_env/evaluators/getters/\_\_init\_\_.py]()
- Add metric functions to [desktop_env/evaluators/metrics/\_\_init\_\_.py]()
- Include example task configuration using the new evaluator

**Sources:**
- desktop_env/evaluators/getters/chrome.py
- desktop_env/evaluators/getters/file.py
- desktop_env/evaluators/metrics/

### Benchmark Task Contributions

New benchmark tasks expand OSWorld's coverage. Task contributions require:

1. **Task Definition JSON**: Create configuration file in `evaluation_examples/`
2. **Setup Configuration**: Define file downloads, proxy requirements, initial state
3. **Evaluator Configuration**: Specify metrics and getters for success measurement
4. **Expected State**: Document the ground truth outcome

#### Task Configuration Structure

```mermaid
graph TB
    subgraph "Task Configuration File"
        TaskID["id: unique identifier"]
        Instruction["instruction: natural language task"]
        Setup["setup: files, proxy, credentials"]
        Evaluator["evaluator: metric + getters"]
        ResultConfig["result: expected state"]
    end
    
    subgraph "Setup Configuration"
        Files["files: download URLs"]
        Proxy["need_proxy: true/false"]
        Credentials["credential: account info"]
    end
    
    subgraph "Evaluator Configuration"
        Metric["metric: comparison function"]
        GetterList["getters: state retrieval"]
        ExpectedState["expected: ground truth"]
    end
    
    TaskID --> TaskConfig["Task JSON File<br/>(evaluation_examples/)"]
    Instruction --> TaskConfig
    Setup --> TaskConfig
    Evaluator --> TaskConfig
    ResultConfig --> TaskConfig
    
    Setup --> Files
    Setup --> Proxy
    Setup --> Credentials
    
    Evaluator --> Metric
    Evaluator --> GetterList
    Evaluator --> ExpectedState
```

**Example Task Contribution Checklist:**

- [ ] Task ID follows naming convention (domain_application_subtask)
- [ ] Instruction is clear and unambiguous
- [ ] Setup files are hosted on accessible URLs (Google Drive preferred)
- [ ] Evaluator uses existing metrics/getters or provides new ones
- [ ] Expected state is validated on clean VM
- [ ] Task runs successfully with baseline agent
- [ ] Documentation added to evaluation_examples/README.md

**Sources:**
- evaluation_examples/ directory structure
- desktop_env/evaluators/README.md

### Agent Baseline Contributions

New agent implementations provide additional baselines for comparison:

1. **Agent Implementation**: Create agent class in `mm_agents/`
2. **Action Space Adapter**: Implement action format conversion if needed
3. **Configuration**: Add agent-specific configuration files
4. **Evaluation Scripts**: Ensure agent works with `run.py` and `run_multienv.py`

```mermaid
graph LR
    subgraph "Agent Implementation"
        AgentClass["Agent Class<br/>(mm_agents/<agent_name>/)"]
        ActionAdapter["Action Space Adapter<br/>(action format conversion)"]
        Config["Agent Configuration<br/>(config files)"]
    end
    
    subgraph "Integration Points"
        RunScript["run.py"]
        MultiEnvScript["run_multienv.py"]
        DesktopEnv["DesktopEnv Interface"]
    end
    
    AgentClass --> ActionAdapter
    ActionAdapter --> DesktopEnv
    Config --> AgentClass
    
    RunScript --> AgentClass
    MultiEnvScript --> AgentClass
    
    DesktopEnv -.->|observations| AgentClass
    AgentClass -.->|actions| DesktopEnv
```

**Agent Interface Requirements:**

- Must accept observations from DesktopEnv (screenshots, accessibility trees, etc.)
- Must output actions in a supported format (pyautogui, computer_13, claude_computer_use, autoglm_computer_use)
- Should support configuration via command-line arguments or config files
- Must handle action space conversion if using custom format

**Sources:**
- mm_agents/ directory
- desktop_env/actions.py (action space formats)

### Documentation Contributions

Documentation improvements help users and contributors understand OSWorld:

- **Wiki Pages**: Corrections or expansions to existing pages
- **API References**: Documentation strings in code
- **Example Notebooks**: Jupyter notebooks demonstrating usage
- **Guides**: Step-by-step tutorials for specific workflows

For documentation building and preview, see [Documentation](#9.4).

**Sources:**
- CONTRIBUTING.md:57-72

---

## Pull Request Process

### Creating a Pull Request

1. **Fork the repository** to your GitHub account
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/Open-AgentRL.git
   cd Open-AgentRL
   ```

3. **Create a feature branch**:
   ```bash
   git checkout -b feature/descriptive-name
   ```

4. **Implement your changes** following code quality guidelines

5. **Run pre-commit hooks**:
   ```bash
   pre-commit run --all-files
   ```

6. **Run relevant tests** (see [Code Quality and Testing](#9.2))

7. **Commit with descriptive message**:
   ```bash
   git commit -m "feat: add Chrome extension getter for evaluators"
   ```

8. **Push to your fork**:
   ```bash
   git push origin feature/descriptive-name
   ```

9. **Create Pull Request** on GitHub

**Sources:**
- CONTRIBUTING.md:74-81

### Pull Request Template

When creating a PR, complete the pull request template:

**Title Format:**
- `feat:` for new features
- `fix:` for bug fixes
- `docs:` for documentation changes
- `refactor:` for code restructuring
- `test:` for test additions/modifications
- `chore:` for maintenance tasks

**PR Description Sections:**

| Section | Required Content |
|---------|------------------|
| **Summary** | Brief description of changes |
| **Motivation** | Why this change is needed (link to issue) |
| **Changes** | Detailed list of modifications |
| **Testing** | How changes were tested |
| **Checklist** | Pre-commit passed, tests added, docs updated |

**Example PR Description:**

```markdown
## Summary
Adds new Chrome extension getter for retrieving installed extensions and their configurations.

## Motivation
Closes #123. Many benchmark tasks require verifying Chrome extension installation and configuration.

## Changes
- Added `get_chrome_extensions()` to desktop_env/evaluators/getters/chrome.py
- Registered getter in desktop_env/evaluators/getters/__init__.py
- Added unit test in tests/test_chrome_getters.py
- Updated wiki page 5.3 with new getter documentation

## Testing
- [ ] Pre-commit hooks pass
- [ ] Unit tests added and passing
- [ ] Tested on Ubuntu 22.04 VM with Chrome installed
- [ ] Validated with example task

## Checklist
- [x] Pre-commit hooks pass
- [x] Tests added
- [x] Documentation updated
- [x] Linked to issue #123
```

**Sources:**
- CONTRIBUTING.md:74-81

### Automated Checks

All pull requests trigger GitHub Actions CI workflows:

```mermaid
graph TB
    PR["Pull Request Created"]
    
    subgraph "Automated Checks"
        PreCommitCI["Pre-commit CI<br/>(ruff, autogen-trainer-cfg)"]
        UnitTestsGPU["GPU Unit Tests<br/>(.github/workflows/gpu_unit_tests.yml)"]
        UnitTestsCPU["CPU Unit Tests<br/>(.github/workflows/cpu_unit_tests.yml)"]
        VLLMTests["vLLM Tests<br/>(.github/workflows/vllm.yml)"]
        SGLangTests["SGLang Tests<br/>(.github/workflows/sgl.yml)"]
    end
    
    subgraph "Check Results"
        AllPass["All Checks Pass"]
        SomeFail["Some Checks Fail"]
    end
    
    PR --> PreCommitCI
    PR --> UnitTestsGPU
    PR --> UnitTestsCPU
    PR --> VLLMTests
    PR --> SGLangTests
    
    PreCommitCI --> AllPass
    UnitTestsGPU --> AllPass
    UnitTestsCPU --> AllPass
    VLLMTests --> AllPass
    SGLangTests --> AllPass
    
    PreCommitCI --> SomeFail
    UnitTestsGPU --> SomeFail
    UnitTestsCPU --> SomeFail
    VLLMTests --> SomeFail
    SGLangTests --> SomeFail
    
    AllPass --> ReadyForReview["Ready for Code Review"]
    SomeFail --> FixRequired["Author Fixes Required"]
    FixRequired --> PR
```

**CI Workflow Files:**

- GPU Unit Tests: [.github/workflows/gpu_unit_tests.yml]()
- CPU Unit Tests: [.github/workflows/cpu_unit_tests.yml]()
- vLLM Tests: [.github/workflows/vllm.yml]()
- SGLang Tests: [.github/workflows/sgl.yml]()

**Sources:**
- CONTRIBUTING.md:42-47

---

## Code Review Guidelines

### For Contributors

When your PR is under review:

1. **Respond promptly** to review comments
2. **Ask for clarification** if feedback is unclear
3. **Make requested changes** in new commits (don't force-push during review)
4. **Re-request review** after addressing all comments
5. **Be open to feedback** - reviews improve code quality

### For Reviewers

When reviewing PRs:

1. **Check functional correctness**: Does the code work as intended?
2. **Verify test coverage**: Are new features tested?
3. **Assess code quality**: Is it readable and maintainable?
4. **Review documentation**: Are changes documented?
5. **Test locally** for complex changes
6. **Provide constructive feedback** with specific suggestions

**Review Checklist:**

- [ ] Code follows project conventions
- [ ] Pre-commit hooks pass
- [ ] Tests cover new functionality
- [ ] Documentation updated
- [ ] No unnecessary dependencies added
- [ ] Performance impact considered
- [ ] Security implications reviewed
- [ ] Breaking changes clearly noted

**Sources:**
- CONTRIBUTING.md:74-81

---

## Adding CI Tests

When contributing new features, add corresponding CI tests to ensure regressions are caught:

### CI Test Addition Process

```mermaid
graph TB
    Feature["New Feature Implemented"]
    
    subgraph "Identify Workflow"
        FindWorkflow["Find Relevant Workflow File"]
        PPOTrainer[".github/workflows/ppo_trainer.yml"]
        PPOMegatron[".github/workflows/ppo_megatron_trainer.yml"]
        SFTTrainer[".github/workflows/sft_trainer.yml"]
        VLLM[".github/workflows/vllm.yml"]
        SGLang[".github/workflows/sgl.yml"]
    end
    
    subgraph "Update Workflow"
        AddPaths["Add Path Patterns<br/>to 'paths:' section"]
        MinimizeTest["Create Minimal Test Script"]
        ConfigTest["Update Test Configurations"]
    end
    
    subgraph "Validation"
        PushPR["Push to PR Branch"]
        CIRuns["GitHub Actions Runs Tests"]
        CIPasses["All Tests Pass"]
        CIFails["Some Tests Fail"]
    end
    
    Feature --> FindWorkflow
    FindWorkflow --> PPOTrainer
    FindWorkflow --> PPOMegatron
    FindWorkflow --> SFTTrainer
    FindWorkflow --> VLLM
    FindWorkflow --> SGLang
    
    PPOTrainer --> AddPaths
    PPOMegatron --> AddPaths
    SFTTrainer --> AddPaths
    VLLM --> AddPaths
    SGLang --> AddPaths
    
    AddPaths --> MinimizeTest
    MinimizeTest --> ConfigTest
    ConfigTest --> PushPR
    
    PushPR --> CIRuns
    CIRuns --> CIPasses
    CIRuns --> CIFails
    
    CIFails --> MinimizeTest
    CIPasses --> MergePR["PR Ready for Merge"]
```

**Steps:**

1. **Find relevant workflow**: Identify which workflow file corresponds to your feature (e.g., `ppo_trainer`, `sft_trainer`, `vllm`, `sglang`)

2. **Add path patterns**: Update the `paths:` section if your changes aren't already covered
   ```yaml
   on:
     push:
       paths:
         - 'desktop_env/evaluators/**'  # Add new patterns
         - 'tests/test_evaluators.py'
   ```

3. **Minimize test workload**: Create lightweight test scripts that validate core functionality without excessive runtime

4. **Reference existing scripts**: See existing workflow files for examples of minimal test configurations

**Sources:**
- CONTRIBUTING.md:49-56
- .github/workflows/gpu_unit_tests.yml
- .github/workflows/cpu_unit_tests.yml
- .github/workflows/vllm.yml
- .github/workflows/sgl.yml

---

## Community and Communication

### Reporting Issues

When reporting bugs or requesting features:

1. **Search existing issues** to avoid duplicates
2. **Use issue templates** if available
3. **Provide complete information**:
   - OSWorld version
   - Operating system and version
   - VM provider (VMware, VirtualBox, Docker, AWS)
   - Python version
   - Reproduction steps
   - Expected vs. actual behavior
   - Error messages and stack traces

**Good Issue Example:**

```markdown
**Environment:**
- OSWorld version: main branch (commit abc123)
- OS: Ubuntu 22.04
- VM Provider: Docker with KVM
- Python: 3.12

**Bug Description:**
Chrome getter `get_chrome_bookmarks()` fails when bookmarks file is missing.

**Reproduction Steps:**
1. Initialize fresh VM without Chrome usage
2. Call `get_chrome_bookmarks()` in task evaluator
3. Observer FileNotFoundError

**Expected Behavior:**
Should return empty list when bookmarks file doesn't exist

**Actual Behavior:**
```
FileNotFoundError: [Errno 2] No such file or directory: '/home/user/.config/google-chrome/Default/Bookmarks'
```

**Proposed Solution:**
Add file existence check before attempting to read bookmarks
```

**Sources:**
- CONTRIBUTING.md:1-11

### Communication Channels

- **GitHub Issues**: Bug reports, feature requests, task proposals
- **Pull Requests**: Code contributions and review discussions
- **Discussions**: General questions, design discussions (if enabled)

### Recognition

Contributors are recognized in several ways:

- Listed in CONTRIBUTORS.md (if maintained)
- Mentioned in release notes for significant contributions
- GitHub contributor statistics
- Community acknowledgment in README.md

**Sources:**
- CONTRIBUTING.md:86-89

---

## License

All contributions to OSWorld are made under the Apache License 2.0. By submitting a pull request, you agree to license your contribution under the same terms. See [License and Copyright](#10.4) for full license details.

**Sources:**
- CONTRIBUTING.md:82-84
- LICENSE file

---

# Page: Documentation

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page describes the documentation system and workflow for the Open-AgentRL codebase. It covers how to build, preview, and update the documentation using Sphinx, as well as requirements for documentation contributions. This page is intended for developers and contributors who need to maintain or extend the documentation. For information about code quality, testing, and pre-commit hooks, see [Code Quality and Testing](#5.2). For pull request requirements, see [Pull Request Guidelines](#5.4).

---

## Purpose and Scope

The documentation system in Open-AgentRL ensures that all user-facing features, APIs, and workflows are clearly described and kept up to date. This includes:

- Building and previewing documentation locally.
- Required dependencies for documentation builds.
- Contributor responsibilities for documentation updates.
- The relationship between documentation and the codebase.

This page does **not** cover the content of the documentation itself, but rather the process and tooling for maintaining it.

**Sources:**  
[CONTRIBUTING.md:57-73]()

---

## Documentation Build Workflow

The Open-AgentRL documentation is built using [Sphinx](https://www.sphinx-doc.org/), a Python documentation generator. The documentation source files are located in the repository and are built into HTML for local preview or publication.

### Build Steps

To build and preview the documentation locally, follow these steps:

1. **Ensure the codebase is installed in editable mode:**
   ```bash
   pip install -e .[test]
   ```
2. **Install documentation dependencies:**
   ```bash
   pip install -r requirements-docs.txt
   ```
3. **Generate the HTML documentation:**
   ```bash
   make clean
   make html
   ```
4. **Preview the documentation locally:**
   ```bash
   python -m http.server -d _build/html/
   ```
   Open your browser at [http://localhost:8000](http://localhost:8000) to view the documentation.

#### Table: Documentation Build Commands

| Step                | Command                                      | Purpose                                 |
|---------------------|----------------------------------------------|-----------------------------------------|
| Install codebase    | `pip install -e .[test]`                     | Editable install for local development  |
| Install doc deps    | `pip install -r requirements-docs.txt`        | Installs Sphinx and doc tools           |
| Clean build dir     | `make clean`                                 | Removes previous build artifacts        |
| Build HTML docs     | `make html`                                  | Generates HTML documentation            |
| Preview locally     | `python -m http.server -d _build/html/`      | Serves docs at http://localhost:8000    |

**Sources:**  
[CONTRIBUTING.md:57-73]()

---

## Contributor Responsibilities

All contributors are required to update the documentation for any user-facing changes. This ensures that the documentation remains accurate and useful for all users.

- **When to update documentation:**  
  - When adding new features or APIs.
  - When changing existing behavior or configuration.
  - When deprecating or removing features.

- **Where to update:**  
  - Update relevant `.rst` or `.md` files in the documentation source directory.
  - Ensure that new or changed code is reflected in the documentation.

- **Documentation in Pull Requests:**  
  - All pull requests must include documentation updates for user-facing changes.
  - If documentation is not applicable, provide a justification in the PR description.

**Sources:**  
[CONTRIBUTING.md:8-9, 79]()

---

## Documentation System: Code-to-Docs Mapping

The documentation system is tightly integrated with the codebase. The following diagram shows how documentation build commands and requirements map to specific files and scripts in the repository.

### Diagram: "Documentation Build System and Code Entities"

```mermaid
flowchart TB
    subgraph "DocumentationSource"
        DOCS_RST["*.rst/.md files"]
        REQ_DOCS["requirements-docs.txt"]
        MAKEFILE["Makefile"]
    end

    subgraph "PythonEnvironment"
        VENV["venv / conda env"]
        VERL_EDIT["pip install -e .[test]"]
    end

    subgraph "BuildProcess"
        MAKE_CLEAN["make clean"]
        MAKE_HTML["make html"]
        HTTP_SERVER["python -m http.server -d _build/html/"]
    end

    DOCS_RST --> MAKE_HTML
    REQ_DOCS --> VENV
    VENV --> VERL_EDIT
    VERL_EDIT --> MAKE_HTML
    MAKEFILE --> MAKE_CLEAN
    MAKEFILE --> MAKE_HTML
    MAKE_HTML --> HTTP_SERVER
```

**Sources:**  
[CONTRIBUTING.md:57-73]()

---

## Bridging Natural Language and Code Entities

The following diagram illustrates how documentation requirements and update responsibilities are enforced in the development workflow, mapping natural language requirements to code-level actions and files.

### Diagram: "Documentation Update Enforcement in Development Workflow"

```mermaid
flowchart TD
    PR["Pull Request"]
    DOC_UPDATE["Update docs for user-facing changes"]
    CODE_CHANGE["Code changes (features, APIs, configs)"]
    DOC_FILES["*.rst/.md files"]
    CI_CHECKS["Pre-commit & CI checks"]
    REVIEW["Code Review"]

    CODE_CHANGE --> DOC_UPDATE
    DOC_UPDATE --> DOC_FILES
    PR --> DOC_UPDATE
    PR --> CI_CHECKS
    CI_CHECKS --> REVIEW
    DOC_FILES --> REVIEW
    REVIEW -->|Requires| DOC_UPDATE
```

**Sources:**  
[CONTRIBUTING.md:8-9, 77-80]()

---

## Previewing Documentation Locally

After building the documentation, you can preview it in your browser. This is useful for verifying formatting, navigation, and content before submitting changes.

- Run: `python -m http.server -d _build/html/`
- Open: [http://localhost:8000](http://localhost:8000)

This step is required before submitting documentation changes to ensure correctness.

**Sources:**  
[CONTRIBUTING.md:69-72]()

---

## Summary Table: Documentation Maintenance Responsibilities

| Action                                 | Responsible Party | When Required                |
|-----------------------------------------|------------------|------------------------------|
| Update docs for user-facing changes     | Contributor      | Every PR with user changes   |
| Build and preview docs locally          | Contributor      | Before submitting PR         |
| Ensure docs build without errors        | Contributor      | Before code review           |
| Review doc updates in PRs               | Reviewer         | During code review           |

**Sources:**  
[CONTRIBUTING.md:8-9, 77-80]()

---

## Additional Resources

- For code linting, testing, and CI integration, see [Code Quality and Testing](#5.2).
- For pull request process and review checklist, see [Pull Request Guidelines](#5.4).
- For development environment setup, see [Development Environment Setup](#5.1).

---

**Sources for this page:**  
[CONTRIBUTING.md:8-9, 57-73, 77-80]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/desktop_env/actions.py](OSWorld-main/desktop_env/actions.py)
- [OSWorld-main/desktop_env/evaluators/getters/__init__.py](OSWorld-main/desktop_env/evaluators/getters/__init__.py)

</details>



This page provides authoritative reference documentation for the Open-AgentRL codebase. It covers core dependencies, hardware requirements, and licensing information, with direct mapping to code entities and files. This page is intended for users and developers who need precise technical details about the system’s components, their roles, and legal terms.

- For a high-level system overview, see [Overview](#1).
- For detailed guides on installation, training, and evaluation workflows, see [Quick Start](#1.1), [Training Workflows](#2), and [Evaluation](#4).
- For a comprehensive list and explanation of core dependencies, see [Core Dependencies](#6.1).
- For hardware and compute requirements, see [Hardware Requirements](#6.2).
- For licensing and copyright, see [License and Copyright](#6.3).

---

## Purpose and Scope

This document serves as a technical reference for:

- The core software and hardware dependencies required by Open-AgentRL.
- The mapping between high-level system components and their code-level representations.
- The legal terms under which the codebase is distributed.

It does **not** provide step-by-step usage instructions or development workflow guidance; for those, see [Development and Contributing](#5).

---

## 1. Core System Dependencies

Open-AgentRL integrates multiple frameworks and libraries for reinforcement learning, distributed training, inference, and optimization. The following table summarizes the main dependencies, their roles, and typical code locations.

| Dependency           | Role/Functionality                                 | Key Code Entities / Files                |
|----------------------|----------------------------------------------------|------------------------------------------|
| `verl`               | RL orchestration, policy optimization, reward      | `verl/`, `verl.model_merger`, `verl.utils.reward_score` |
| `vllm`               | High-throughput LLM inference                      | Dockerfiles, `verl` integration          |
| `sglang`             | Structured/constrained generation                  | Dockerfiles, `verl` integration          |
| `torch` (PyTorch)    | Core tensor computation, FSDP, model training      | Training scripts, Dockerfiles            |
| `flash-attn`         | Memory-efficient attention kernels                 | Dockerfiles, `verl` integration          |
| `TransformerEngine`  | FP8, fused ops, attention optimizations            | Dockerfiles, `verl` integration          |
| `Megatron-Core`      | Tensor/pipeline/3D parallelism                     | Dockerfiles, `verl` integration          |
| `Ray`                | Distributed execution, resource management         | Dockerfiles, `verl` integration          |
| `datasets`           | Data loading, preprocessing                        | Training scripts, Dockerfiles            |
| `peft`               | Parameter-efficient fine-tuning (LoRA, adapters)   | Training scripts, Dockerfiles            |
| `Weights & Biases`   | Experiment tracking, metrics visualization         | Training scripts, Dockerfiles            |
| `SandboxFusion`      | Safe code execution for agentic RL and evaluation  | `verl` integration, evaluation scripts   |

**Sources:**  
- [LICENSE:1-203]()  
- [Notice.txt:1-1]()  
- docker/README.md  
- docker/Dockerfile.ngc.vllm  
- docker/Dockerfile.rocm  
- docker/Dockerfile.ngc.vllm0.8.sagemaker  
- docker/Dockerfile.extention.awsefa  

---

### Diagram 1: "System Dependency Mapping to Code Entities"

```mermaid
flowchart TB
    "verl"["verl/"]
    "verl.model_merger"["verl.model_merger"]
    "verl.utils.reward_score"["verl.utils.reward_score"]
    "vllm"["vllm (Dockerfile.ngc.vllm)"]
    "sglang"["sglang (Dockerfile.ngc.vllm)"]
    "torch"["torch (PyTorch)"]
    "flash-attn"["flash-attn (Dockerfile.ngc.vllm)"]
    "TransformerEngine"["TransformerEngine (Dockerfile.ngc.vllm)"]
    "Megatron-Core"["Megatron-Core (Dockerfile.ngc.vllm)"]
    "Ray"["Ray (Dockerfile.ngc.vllm)"]
    "datasets"["datasets (training scripts)"]
    "peft"["peft (training scripts)"]
    "WANDB"["Weights & Biases (training scripts)"]
    "SandboxFusion"["SandboxFusion (verl integration)"]

    "verl" --> "verl.model_merger"
    "verl" --> "verl.utils.reward_score"
    "verl" --> "vllm"
    "verl" --> "sglang"
    "verl" --> "torch"
    "verl" --> "flash-attn"
    "verl" --> "TransformerEngine"
    "verl" --> "Megatron-Core"
    "verl" --> "Ray"
    "verl" --> "datasets"
    "verl" --> "peft"
    "verl" --> "WANDB"
    "verl" --> "SandboxFusion"
```

**Sources:**  
- [LICENSE:1-203]()  
- docker/README.md  
- docker/Dockerfile.ngc.vllm  

---

## 2. Hardware and Platform Requirements

Open-AgentRL is designed for high-performance training and inference on both NVIDIA and AMD GPU architectures, as well as for deployment in cloud environments such as AWS.

### Supported GPU Architectures

| Vendor   | Model         | Architecture | Required Toolchain | Notes                        |
|----------|--------------|--------------|--------------------|------------------------------|
| NVIDIA   | A100         | Ampere       | CUDA 11.x/12.x     | Compute Capability 8.0       |
| NVIDIA   | H100         | Hopper       | CUDA 12.x          | Compute Capability 9.0, FP8  |
| AMD      | MI250X       | CDNA2        | ROCm 5.x/6.x       | gfx90a, NUMA optimizations   |
| AMD      | MI300X       | CDNA3        | ROCm 6.x           | gfx942, FP8, NUMA            |

### Platform-Specific Features

| Feature                | NVIDIA (A100/H100) | AMD (MI250X/MI300X) | AWS (SageMaker/EFA) |
|------------------------|--------------------|---------------------|---------------------|
| Precision Support      | FP16, BF16, FP8    | FP16, BF16, FP8     | FP16, BF16, FP8     |
| Memory Optimization    | PagedAttention     | NUMA, FSDP Sharding | Huge Pages, EFA     |
| Distributed Training   | NCCL, FSDP         | RCCL, FSDP          | EFA NCCL, FSDP      |

### Minimum Compute and Memory

- **GPU Memory:** 80GB per GPU recommended for 4B+ parameter models.
- **CPU:** Sufficient for data loading and orchestration; NUMA-aware for AMD.
- **Storage:** High-speed SSD recommended for dataset and checkpoint storage.
- **Networking:** 100Gbps+ for multi-node distributed training.

**Sources:**  
- docker/Dockerfile.ngc.vllm  
- docker/Dockerfile.rocm  
- docker/Dockerfile.ngc.vllm0.8.sagemaker  
- docker/Dockerfile.extention.awsefa  

---

### Diagram 2: "Hardware and Platform Support Matrix"

```mermaid
flowchart LR
    "NVIDIA_A100"["NVIDIA A100 (CUDA 11.x/12.x)"]
    "NVIDIA_H100"["NVIDIA H100 (CUDA 12.x)"]
    "AMD_MI250X"["AMD MI250X (ROCm 5.x/6.x)"]
    "AMD_MI300X"["AMD MI300X (ROCm 6.x)"]
    "AWS_SageMaker"["AWS SageMaker (EFA)"]

    "NVIDIA_A100" -->|"FP16, BF16"| "PagedAttention"
    "NVIDIA_H100" -->|"FP8"| "PagedAttention"
    "AMD_MI250X" -->|"NUMA"| "FSDP_Sharding"
    "AMD_MI300X" -->|"FP8, NUMA"| "FSDP_Sharding"
    "AWS_SageMaker" -->|"EFA, HugePages"| "FSDP_Sharding"
```

**Sources:**  
- docker/Dockerfile.ngc.vllm  
- docker/Dockerfile.rocm  
- docker/Dockerfile.ngc.vllm0.8.sagemaker  
- docker/Dockerfile.extention.awsefa  

---

## 3. License and Copyright

Open-AgentRL is distributed under the Apache License, Version 2.0. This license permits use, modification, and distribution under defined terms.

### Key License Terms

- **Permissive Use:** You may use, modify, and distribute the code, including for commercial purposes, provided you comply with the license terms.
- **Attribution:** You must retain the copyright notice and license.
- **Patent Grant:** Contributors grant a patent license for their contributions.
- **No Warranty:** The software is provided "as is", without warranty.

### Copyright

- Copyright 2023-2024 Bytedance Ltd. and/or its affiliates.

### License Files

- The full license text is available in [LICENSE:1-203]().
- Copyright notice is in [Notice.txt:1-1]().

**Sources:**  
- [LICENSE:1-203]()  
- [Notice.txt:1-1]()  

---

### Diagram 3: "Legal Entity and License File Mapping"

```mermaid
flowchart TB
    "Open-AgentRL"["Open-AgentRL"]
    "LICENSE"["LICENSE"]
    "Notice"["Notice.txt"]
    "Apache2"["Apache License 2.0"]
    "Bytedance"["Bytedance Ltd. and/or its affiliates"]

    "Open-AgentRL" --> "LICENSE"
    "Open-AgentRL" --> "Notice"
    "LICENSE" --> "Apache2"
    "Notice" --> "Bytedance"
```

**Sources:**  
- [LICENSE:1-203]()  
- [Notice.txt:1-1]()  

---

## 4. Bridging System Names to Code Entities

The following diagram illustrates how high-level system components map to specific code entities and files, enabling users to quickly locate relevant implementation details.

### Diagram 4: "System-to-Code Entity Bridge"

```mermaid
flowchart TD
    "SupervisedFineTuning"["Supervised Fine-Tuning"]
    "AgenticRLTraining"["Agentic RL Training"]
    "ModelMerger"["Model Merger"]
    "RewardScoring"["Reward Scoring"]
    "SandboxFusion"["SandboxFusion"]
    "Evaluation"["Evaluation"]

    "verl.model_merger"["verl.model_merger"]
    "verl.utils.reward_score"["verl.utils.reward_score"]
    "verl"["verl/"]
    "eval_scripts"["eval_qwen3_4b_aime_gpqa.sh, eval_qwen3_4b_livecodebench.sh"]

    "SupervisedFineTuning" --> "verl"
    "AgenticRLTraining" --> "verl"
    "ModelMerger" --> "verl.model_merger"
    "RewardScoring" --> "verl.utils.reward_score"
    "SandboxFusion" --> "verl"
    "Evaluation" --> "eval_scripts"
```

**Sources:**  
- [LICENSE:1-203]()  
- docker/README.md  

---

## 5. Further Reading

- For a detailed breakdown of each dependency and its role, see [Core Dependencies](#6.1).
- For hardware and compute details, see [Hardware Requirements](#6.2).
- For legal and licensing details, see [License and Copyright](#6.3).

---

**End of Reference Documentation**

---

# Page: Action Space Reference

# Action Space Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/desktop_env/actions.py](OSWorld-main/desktop_env/actions.py)

</details>



## Purpose and Scope

This document provides a comprehensive reference for all actions available in the OSWorld action space. Each action is documented with its parameters, types, ranges, and usage constraints. This reference is intended for agent developers who need to implement action execution logic.

For a conceptual overview of how actions are used in the desktop environment, see [Action Space](#3.2). For information about different action space formats and representations used by various agents, see [Action Spaces](#8.3).

## Action Space Overview

The OSWorld action space is defined in [desktop_env/actions.py:6-203]() as a structured list of action definitions. Actions are organized into three categories:

```mermaid
graph TB
    ActionSpace["ACTION_SPACE<br/>(desktop_env/actions.py)"]
    
    MouseActions["Mouse Actions<br/>8 actions"]
    KeyboardActions["Keyboard Actions<br/>5 actions"]
    ControlActions["Control Actions<br/>3 actions"]
    
    ActionSpace --> MouseActions
    ActionSpace --> KeyboardActions
    ActionSpace --> ControlActions
    
    MouseActions --> MOVE_TO["MOVE_TO"]
    MouseActions --> CLICK["CLICK"]
    MouseActions --> MOUSE_DOWN["MOUSE_DOWN"]
    MouseActions --> MOUSE_UP["MOUSE_UP"]
    MouseActions --> RIGHT_CLICK["RIGHT_CLICK"]
    MouseActions --> DOUBLE_CLICK["DOUBLE_CLICK"]
    MouseActions --> DRAG_TO["DRAG_TO"]
    MouseActions --> SCROLL["SCROLL"]
    
    KeyboardActions --> TYPING["TYPING"]
    KeyboardActions --> PRESS["PRESS"]
    KeyboardActions --> KEY_DOWN["KEY_DOWN"]
    KeyboardActions --> KEY_UP["KEY_UP"]
    KeyboardActions --> HOTKEY["HOTKEY"]
    
    ControlActions --> WAIT["WAIT"]
    ControlActions --> FAIL["FAIL"]
    ControlActions --> DONE["DONE"]
```

**Sources:** [desktop_env/actions.py:6-203]()

## Coordinate System

The action space uses a pixel-based coordinate system with the origin (0, 0) at the top-left corner of the screen.

| Constant | Value | Description |
|----------|-------|-------------|
| `X_MAX` | 1920 | Maximum horizontal coordinate (pixels) |
| `Y_MAX` | 1080 | Maximum vertical coordinate (pixels) |

**Note:** These constants are hardcoded and should be adjusted based on the actual screen resolution of the VM. See [desktop_env/actions.py:1-2]().

```mermaid
graph LR
    subgraph "Screen Coordinate System"
        Origin["(0, 0)<br/>Top-Left"]
        XMax["(1920, 0)<br/>Top-Right"]
        YMax["(0, 1080)<br/>Bottom-Left"]
        MaxMax["(1920, 1080)<br/>Bottom-Right"]
        
        Origin -.->|"X increases →"| XMax
        Origin -.->|"Y increases ↓"| YMax
    end
```

**Sources:** [desktop_env/actions.py:1-2]()

## Mouse Actions

### MOVE_TO

Move the cursor to the specified position.

| Parameter | Type | Range | Optional | Description |
|-----------|------|-------|----------|-------------|
| `x` | `float` | [0, 1920] | No | Horizontal coordinate |
| `y` | `float` | [0, 1080] | No | Vertical coordinate |

**Definition:** [desktop_env/actions.py:7-22]()

### CLICK

Click a mouse button at a specified or current position.

| Parameter | Type | Range | Optional | Description |
|-----------|------|-------|----------|-------------|
| `button` | `str` | ["left", "right", "middle"] | Yes | Mouse button to click (default: "left") |
| `x` | `float` | [0, 1920] | Yes | Horizontal coordinate (default: current position) |
| `y` | `float` | [0, 1080] | Yes | Vertical coordinate (default: current position) |
| `num_clicks` | `int` | [1, 2, 3] | Yes | Number of clicks (default: 1) |

**Behavior:**
- If `button` is not specified, clicks the left button
- If `x` and `y` are not specified, clicks at the current cursor position
- If `x` and `y` are specified, moves to that position and clicks

**Definition:** [desktop_env/actions.py:23-48]()

### MOUSE_DOWN

Press and hold a mouse button without releasing it.

| Parameter | Type | Range | Optional | Description |
|-----------|------|-------|----------|-------------|
| `button` | `str` | ["left", "right", "middle"] | Yes | Mouse button to press (default: "left") |

**Definition:** [desktop_env/actions.py:49-59]()

### MOUSE_UP

Release a previously pressed mouse button.

| Parameter | Type | Range | Optional | Description |
|-----------|------|-------|----------|-------------|
| `button` | `str` | ["left", "right", "middle"] | Yes | Mouse button to release (default: "left") |

**Definition:** [desktop_env/actions.py:60-70]()

### RIGHT_CLICK

Perform a right-click at a specified or current position.

| Parameter | Type | Range | Optional | Description |
|-----------|------|-------|----------|-------------|
| `x` | `float` | [0, 1920] | Yes | Horizontal coordinate (default: current position) |
| `y` | `float` | [0, 1080] | Yes | Vertical coordinate (default: current position) |

**Definition:** [desktop_env/actions.py:71-86]()

### DOUBLE_CLICK

Perform a double-click at a specified or current position.

| Parameter | Type | Range | Optional | Description |
|-----------|------|-------|----------|-------------|
| `x` | `float` | [0, 1920] | Yes | Horizontal coordinate (default: current position) |
| `y` | `float` | [0, 1080] | Yes | Vertical coordinate (default: current position) |

**Definition:** [desktop_env/actions.py:87-102]()

### DRAG_TO

Drag the cursor to a specified position with the left button pressed.

| Parameter | Type | Range | Optional | Description |
|-----------|------|-------|----------|-------------|
| `x` | `float` | [0, 1920] | No | Target horizontal coordinate |
| `y` | `float` | [0, 1080] | No | Target vertical coordinate |

**Behavior:** This action moves the cursor from its current position to the target position while holding down the left mouse button. Useful for drag-and-drop operations and selecting text.

**Definition:** [desktop_env/actions.py:103-118]()

### SCROLL

Scroll the mouse wheel horizontally and/or vertically.

| Parameter | Type | Range | Optional | Description |
|-----------|------|-------|----------|-------------|
| `dx` | `int` | Any integer | No | Horizontal scroll amount (positive = right, negative = left) |
| `dy` | `int` | Any integer | No | Vertical scroll amount (positive = down, negative = up) |

**Note:** The scroll direction and magnitude depend on the system's scroll settings. Typical scroll operations use values between -10 and 10.

**Definition:** [desktop_env/actions.py:119-134]()

**Sources:** [desktop_env/actions.py:7-134]()

## Keyboard Actions

### TYPING

Type a string of text as if typed on a keyboard.

| Parameter | Type | Range | Optional | Description |
|-----------|------|-------|----------|-------------|
| `text` | `str` | Any string | No | Text to type |

**Behavior:** Types the specified text character by character. This action respects the current keyboard focus and cursor position.

**Definition:** [desktop_env/actions.py:135-145]()

### PRESS

Press and immediately release a single key.

| Parameter | Type | Range | Optional | Description |
|-----------|------|-------|----------|-------------|
| `key` | `str` | KEYBOARD_KEYS | No | Key to press (see [Keyboard Keys Reference](#keyboard-keys-reference)) |

**Definition:** [desktop_env/actions.py:146-156]()

### KEY_DOWN

Press and hold a key without releasing it.

| Parameter | Type | Range | Optional | Description |
|-----------|------|-------|----------|-------------|
| `key` | `str` | KEYBOARD_KEYS | No | Key to press down (see [Keyboard Keys Reference](#keyboard-keys-reference)) |

**Behavior:** Use this in combination with `KEY_UP` to hold keys for extended periods or to implement custom key combinations.

**Definition:** [desktop_env/actions.py:157-167]()

### KEY_UP

Release a previously pressed key.

| Parameter | Type | Range | Optional | Description |
|-----------|------|-------|----------|-------------|
| `key` | `str` | KEYBOARD_KEYS | No | Key to release (see [Keyboard Keys Reference](#keyboard-keys-reference)) |

**Definition:** [desktop_env/actions.py:168-178]()

### HOTKEY

Press a combination of keys simultaneously.

| Parameter | Type | Range | Optional | Description |
|-----------|------|-------|----------|-------------|
| `keys` | `list` | List of KEYBOARD_KEYS | No | List of keys to press together |

**Examples:**
- `["ctrl", "c"]` - Copy
- `["ctrl", "v"]` - Paste
- `["ctrl", "shift", "esc"]` - Open Task Manager
- `["alt", "tab"]` - Switch windows

**Definition:** [desktop_env/actions.py:179-189]()

**Sources:** [desktop_env/actions.py:135-189]()

## Control Actions

Control actions manage task execution flow and do not interact with the desktop environment directly.

### WAIT

Wait until the next action without performing any operation.

**Parameters:** None

**Behavior:** Causes the agent to pause execution. This is useful when the agent needs to wait for UI updates, animations, or asynchronous operations to complete before proceeding.

**Definition:** [desktop_env/actions.py:191-194]()

### FAIL

Signal that the task cannot be performed.

**Parameters:** None

**Behavior:** Indicates that the agent has determined the task is impossible or cannot be completed with the available actions and environment state. This terminates the current task execution.

**Definition:** [desktop_env/actions.py:195-198]()

### DONE

Signal that the task has been completed successfully.

**Parameters:** None

**Behavior:** Indicates that the agent believes the task has been completed. The environment will then run evaluation to verify task success.

**Definition:** [desktop_env/actions.py:199-202]()

**Sources:** [desktop_env/actions.py:191-202]()

## Keyboard Keys Reference

The following keys are valid for use with `PRESS`, `KEY_DOWN`, `KEY_UP`, and in the `keys` list for `HOTKEY` actions. This list is defined in [desktop_env/actions.py:4]() as the `KEYBOARD_KEYS` constant.

```mermaid
graph TB
    KEYBOARD_KEYS["KEYBOARD_KEYS constant"]
    
    Printable["Printable Characters<br/>94 keys"]
    ModifierKeys["Modifier Keys<br/>23 keys"]
    FunctionKeys["Function Keys<br/>24 keys"]
    NavigationKeys["Navigation Keys<br/>20 keys"]
    SpecialKeys["Special Keys<br/>50+ keys"]
    
    KEYBOARD_KEYS --> Printable
    KEYBOARD_KEYS --> ModifierKeys
    KEYBOARD_KEYS --> FunctionKeys
    KEYBOARD_KEYS --> NavigationKeys
    KEYBOARD_KEYS --> SpecialKeys
    
    Printable --> PrintableEx["a-z, 0-9, symbols<br/>!, @, #, $, %, etc."]
    ModifierKeys --> ModifierEx["ctrl, alt, shift<br/>win, command, option"]
    FunctionKeys --> FunctionEx["f1-f24"]
    NavigationKeys --> NavEx["up, down, left, right<br/>home, end, pageup, pagedown"]
    SpecialKeys --> SpecialEx["enter, backspace, delete<br/>tab, esc, space, etc."]
```

### Printable Characters

| Category | Keys |
|----------|------|
| Lowercase Letters | `a` `b` `c` `d` `e` `f` `g` `h` `i` `j` `k` `l` `m` `n` `o` `p` `q` `r` `s` `t` `u` `v` `w` `x` `y` `z` |
| Digits | `0` `1` `2` `3` `4` `5` `6` `7` `8` `9` |
| Common Symbols | `space` `!` `"` `#` `$` `%` `&` `'` `(` `)` `*` `+` `,` `-` `.` `/` `:` `;` `<` `=` `>` `?` `@` `[` `\` `]` `^` `_` `` ` `` `{` `|` `}` `~` |
| Whitespace | `\t` (tab) `\n` (newline) `\r` (carriage return) `space` |

### Modifier Keys

| Category | Keys |
|----------|------|
| Control | `ctrl` `ctrlleft` `ctrlright` |
| Alt | `alt` `altleft` `altright` |
| Shift | `shift` `shiftleft` `shiftright` |
| Windows/Command | `win` `winleft` `winright` `command` |
| Option (macOS) | `option` `optionleft` `optionright` |
| Function | `fn` |
| Other | `apps` `capslock` |

### Function Keys

`f1` `f2` `f3` `f4` `f5` `f6` `f7` `f8` `f9` `f10` `f11` `f12` `f13` `f14` `f15` `f16` `f17` `f18` `f19` `f20` `f21` `f22` `f23` `f24`

### Navigation Keys

| Category | Keys |
|----------|------|
| Arrow Keys | `up` `down` `left` `right` |
| Page Navigation | `pageup` `pagedown` `pgup` `pgdn` |
| Line Navigation | `home` `end` |
| Editing | `insert` `delete` `del` `backspace` |

### Special Keys

| Category | Keys |
|----------|------|
| Entry | `enter` `return` `tab` |
| Escape | `esc` `escape` |
| System | `pause` `printscreen` `prntscrn` `prtsc` `prtscr` `print` `scrolllock` |
| Numpad | `num0` `num1` `num2` `num3` `num4` `num5` `num6` `num7` `num8` `num9` `numlock` `decimal` `divide` `multiply` `subtract` `add` `separator` `clear` |
| Media | `volumeup` `volumedown` `volumemute` `playpause` `nexttrack` `prevtrack` `stop` |
| Browser | `browserback` `browserforward` `browserhome` `browserrefresh` `browsersearch` `browserstop` `browserfavorites` |
| Application Launcher | `launchapp1` `launchapp2` `launchmail` `launchmediaselect` |
| IME/Language | `accept` `convert` `nonconvert` `final` `hanguel` `hangul` `hanja` `junja` `kana` `kanji` `modechange` |
| Miscellaneous | `execute` `help` `select` `sleep` `yen` |

**Sources:** [desktop_env/actions.py:4]()

## Action Space Structure

The action space is implemented as a Python list where each element is a dictionary defining an action. The structure follows this pattern:

```python
{
    "action_type": str,        # Unique identifier for the action
    "note": str,               # Human-readable description
    "parameters": {            # Optional; present for actions with parameters
        "param_name": {
            "type": type,      # Python type (float, int, str, list)
            "range": value,    # Valid range/options (list, tuple, or None)
            "optional": bool   # Whether parameter is required
        }
    }
}
```

```mermaid
graph LR
    ActionDict["Action Dictionary"]
    ActionType["action_type: str"]
    Note["note: str"]
    Params["parameters: dict"]
    
    ActionDict --> ActionType
    ActionDict --> Note
    ActionDict --> Params
    
    Params --> ParamDict["Parameter Dictionary"]
    ParamDict --> Type["type: type"]
    ParamDict --> Range["range: list/tuple/None"]
    ParamDict --> Optional["optional: bool"]
    
    ActionType -.->|"e.g."| ATExample["'CLICK', 'TYPING', 'PRESS'"]
    Note -.->|"e.g."| NoteExample["'click at position'"]
    Type -.->|"e.g."| TypeExample["float, int, str, list"]
    Range -.->|"e.g."| RangeExample["[0, 1920], ['left', 'right']"]
    Optional -.->|"e.g."| OptExample["True, False"]
```

**Sources:** [desktop_env/actions.py:6-203]()

## Usage Examples

### Mouse Operations

**Moving and clicking at a specific position:**
```python
# Move to position (500, 300)
{"action_type": "MOVE_TO", "x": 500.0, "y": 300.0}

# Click at position (500, 300)
{"action_type": "CLICK", "x": 500.0, "y": 300.0}

# Right-click at current position
{"action_type": "RIGHT_CLICK"}

# Double-click at position (100, 200)
{"action_type": "DOUBLE_CLICK", "x": 100.0, "y": 200.0}
```

**Drag and drop:**
```python
# Move to start position
{"action_type": "MOVE_TO", "x": 100.0, "y": 100.0}

# Drag to end position
{"action_type": "DRAG_TO", "x": 500.0, "y": 500.0}
```

**Scrolling:**
```python
# Scroll down by 5 units
{"action_type": "SCROLL", "dx": 0, "dy": 5}

# Scroll up by 3 units
{"action_type": "SCROLL", "dx": 0, "dy": -3}
```

### Keyboard Operations

**Typing text:**
```python
{"action_type": "TYPING", "text": "Hello, World!"}
```

**Pressing single keys:**
```python
# Press Enter
{"action_type": "PRESS", "key": "enter"}

# Press Escape
{"action_type": "PRESS", "key": "esc"}
```

**Keyboard shortcuts:**
```python
# Ctrl+C (Copy)
{"action_type": "HOTKEY", "keys": ["ctrl", "c"]}

# Ctrl+V (Paste)
{"action_type": "HOTKEY", "keys": ["ctrl", "v"]}

# Ctrl+Shift+T (Reopen closed tab)
{"action_type": "HOTKEY", "keys": ["ctrl", "shift", "t"]}

# Alt+F4 (Close window)
{"action_type": "HOTKEY", "keys": ["alt", "f4"]}
```

### Control Operations

**Task flow control:**
```python
# Wait for UI to update
{"action_type": "WAIT"}

# Signal task completion
{"action_type": "DONE"}

# Signal task failure
{"action_type": "FAIL"}
```

**Sources:** [desktop_env/actions.py:6-203]()

## Implementation Notes

### Parameter Validation

Agents and controllers should validate action parameters according to the specifications in the action space definition:

1. **Required parameters:** Must be present when `optional` is `False`
2. **Type checking:** Parameters must match the specified `type`
3. **Range validation:** Parameters must fall within the specified `range` when provided
4. **Optional parameters:** Use default behavior when omitted

### Coordinate Boundaries

Coordinate parameters (`x`, `y`) should be clamped or validated against the screen boundaries:
- Minimum: (0, 0)
- Maximum: (1920, 1080)

Actions with out-of-bounds coordinates may fail or be clamped by the underlying controller implementation.

### Key Name Normalization

Keyboard key names should be normalized to lowercase before matching against `KEYBOARD_KEYS`. The list includes all valid key names that PyAutoGUI and similar automation libraries recognize.

**Sources:** [desktop_env/actions.py:1-203]()

---

# Page: Getter Functions Reference

# Getter Functions Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/desktop_env/evaluators/getters/__init__.py](OSWorld-main/desktop_env/evaluators/getters/__init__.py)
- [OSWorld-main/desktop_env/evaluators/getters/calc.py](OSWorld-main/desktop_env/evaluators/getters/calc.py)
- [OSWorld-main/desktop_env/evaluators/getters/chrome.py](OSWorld-main/desktop_env/evaluators/getters/chrome.py)

</details>



## Purpose and Scope

This page provides a comprehensive reference for all **getter functions** available in OSWorld's evaluation system. Getter functions are responsible for retrieving actual state information from the VM environment during task evaluation. They query various data sources including browser state, file systems, application configurations, and system state to extract the information needed for comparison with expected results.

For information about how getters integrate with the overall evaluation framework, see [Evaluation Framework](#5.1). For documentation on metric functions that use getter results for comparison, see [Metrics and Getters](#5.2). For application-specific evaluation workflows, see [Application-Specific Evaluators](#5.3).

## Overview of Getter Functions

Getter functions serve as data extraction interfaces between the evaluation system and the VM environment. Each getter function:
- Accepts an `env` parameter (the DesktopEnv instance) and a `config` dictionary
- Retrieves specific state information from the VM via `env.controller`
- Returns structured data (strings, lists, dictionaries, or file paths)
- Handles errors gracefully with fallback values or None returns

Getters are invoked during the evaluation phase after task completion to determine whether the agent successfully achieved the desired outcome.

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:1-43]()

## Getter Categories and Organization

```mermaid
graph TB
    subgraph "Getter Function Categories"
        Chrome["Chrome Getters<br/>(32 functions)"]
        File["File Getters<br/>(4 functions)"]
        System["System Getters<br/>(3 functions)"]
        Info["Info Getters<br/>(4 functions)"]
        Misc["Misc Getters<br/>(4 functions)"]
        GIMP["GIMP Getters<br/>(1 function)"]
        Impress["Impress Getters<br/>(2 functions)"]
        VLC["VLC Getters<br/>(3 functions)"]
        VSCode["VSCode Getters<br/>(1 function)"]
        Calc["Calc Getters<br/>(1 function)"]
    end
    
    subgraph "Data Sources"
        BrowserFiles["Browser Config Files<br/>Preferences, Bookmarks, History"]
        ChromeCDP["Chrome DevTools Protocol<br/>:9222"]
        VMFiles["VM File System<br/>HTTP :5000"]
        AppConfigs["Application Configs<br/>Settings, Databases"]
        SystemCmds["System Commands<br/>Terminal, Processes"]
        AccessTree["Accessibility Tree<br/>UI State"]
    end
    
    Chrome -->|Reads| BrowserFiles
    Chrome -->|Connects via| ChromeCDP
    File -->|Accesses| VMFiles
    GIMP -->|Reads| AppConfigs
    Impress -->|Reads| AppConfigs
    VLC -->|Reads| AppConfigs
    VSCode -->|Reads| AppConfigs
    Calc -->|Reads| VMFiles
    System -->|Executes| SystemCmds
    Info -->|Queries| SystemCmds
    Misc -->|Parses| AccessTree
    
    subgraph "Environment Controller"
        PythonController["PythonController<br/>env.controller"]
    end
    
    BrowserFiles -.Via.-> PythonController
    VMFiles -.Via.-> PythonController
    AppConfigs -.Via.-> PythonController
    SystemCmds -.Via.-> PythonController
    AccessTree -.Via.-> PythonController
```

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:1-43]()

## Chrome Getters

Chrome getters retrieve information from Google Chrome/Chromium browser state. They are divided into two categories: **file-based getters** that read Chrome configuration files, and **CDP-based getters** that use Chrome DevTools Protocol via Playwright.

### File-Based Chrome Getters

These functions read Chrome configuration and database files from standard locations, supporting Windows, macOS, and Linux platforms.

| Function Name | Purpose | Config Parameters | Return Type |
|---------------|---------|-------------------|-------------|
| `get_default_search_engine` | Get default search engine | None | `str` (e.g., "Google") |
| `get_cookie_data` | Extract cookies from Cookies DB | `dest`: cache filename | `list` of cookie tuples |
| `get_bookmarks` | Get all bookmarks | None | `dict` with bookmark hierarchy |
| `get_history` | Get browsing history | `dest`: cache filename | `list` of (url, title, time) |
| `get_enabled_experiments` | Get enabled Chrome flags | None | `list` of experiment names |
| `get_chrome_language` | Get Chrome UI language | None | `str` (e.g., "en-US") |
| `get_chrome_font_size` | Get font size settings | None | `dict` with size keys |
| `get_profile_name` | Get Chrome profile name | None | `str` or None |
| `get_enable_do_not_track` | Check DNT setting | None | `"true"` or `"false"` |
| `get_enable_enhanced_safety_browsing` | Check enhanced safe browsing | None | `"true"` or `"false"` |
| `get_enable_safe_browsing` | Check safe browsing status | None | `"true"` or `"false"` |
| `get_new_startup_page` | Check startup page mode | None | `"true"` or `"false"` |
| `get_find_unpacked_extension_path` | Get unpacked extension paths | None | `list` of paths |
| `get_find_installed_extension_name` | Get installed extension names | None | `list` of names |
| `get_data_delete_automatically` | Check auto-delete mode | None | `"true"` or `"false"` |
| `get_shortcuts_on_desktop` | Get desktop shortcut files | None | `dict` {filename: content} |

**File Path Resolution Pattern:**
All file-based Chrome getters follow this pattern to locate Chrome directories across platforms:

```
Windows: %LOCALAPPDATA%\Google\Chrome\User Data\Default\
macOS:   ~/Library/Application Support/Google/Chrome/Default/
Linux:   ~/.config/google-chrome/Default/
ARM:     ~/snap/chromium/common/chromium/Default/
```

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/chrome.py:200-232](), [OSWorld-main/desktop_env/evaluators/getters/chrome.py:234-276](), [OSWorld-main/desktop_env/evaluators/getters/chrome.py:465-492]()

### CDP-Based Chrome Getters

These functions use Playwright to connect to Chrome via CDP (Chrome DevTools Protocol) on port 9222 to interact with live browser sessions.

| Function Name | Purpose | Config Parameters | Return Type |
|---------------|---------|-------------------|-------------|
| `get_page_info` | Get page title/URL/content | `url`: target URL | `dict` {title, url, content} |
| `get_open_tabs_info` | Get info for all open tabs | None | `list` of {title, url} dicts |
| `get_active_tab_info` | Get active tab full info | `goto_prefix`: URL prefix (optional) | `dict` {title, url, content} |
| `get_active_tab_html_parse` | Parse HTML elements from active tab | See detailed config below | `dict` with extracted values |
| `get_active_tab_url_parse` | Parse URL query parameters | `parse_keys`: list of keys<br/>`replace`: key mapping (optional)<br/>`split_list`: bool (optional) | `dict` with extracted params |
| `get_active_url_from_accessTree` | Get active tab URL from accessibility tree | `goto_prefix`: URL prefix (optional) | `str` URL |
| `get_pdf_from_url` | Download page as PDF | `path`: URL<br/>`dest`: local filename | `str` file path |
| `get_info_from_website` | Extract info from website | `url`: target URL<br/>`infos`: list of extraction specs<br/>`backups`: fallback values | `list` of extracted values |
| `get_number_of_search_results` | Count search results | None (hardcoded Google) | `int` count |
| `get_url_dashPart` | Extract URL path segment | `partIndex`: segment index<br/>`needDeleteId`: bool (optional)<br/>`returnType`: "string" or "json"<br/>`key`: return key (for json) | `str` or `dict` |
| `get_macys_product_url_parse` | Parse Macy's product URL | `parse_keys`: list of keys | `dict` with product attributes |
| `get_url_path_parse` | Alias for `get_macys_product_url_parse` | Same as above | Same as above |
| `get_gotoRecreationPage_and_get_html_content` | Navigate recreation.gov and extract | `selector`: "class"<br/>`class`: class name<br/>`order`: element index (optional) | `dict` {"expected": {...}} |

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/chrome.py:538-621](), [OSWorld-main/desktop_env/evaluators/getters/chrome.py:623-708](), [OSWorld-main/desktop_env/evaluators/getters/chrome.py:781-869]()

### HTML Parsing Configuration for `get_active_tab_html_parse`

The `get_active_tab_html_parse` function supports complex HTML element extraction with the following configuration structure:

```python
config = {
    "category": "class" | "label" | "xpath" | "input" | "class&url",
    
    # For category="class"
    "class_singleObject": {
        "className": "returnKey"
    },
    "class_multiObject": {
        "className": {
            "0": "returnKey1",  # element at index 0
            "1": "returnKey2"   # element at index 1
        }
    },
    "class_multiObject_child": {...},  # direct text nodes only
    "class_multiObject_only_child": {...},  # only child h3 elements
    "class_multiObject_search_exist": {
        "className": ["expected1", "expected2", "is_other_exist"]
    },
    
    # For category="label"
    "labelObject": {
        "labelText": "returnKey"
    },
    
    # For category="xpath"
    "xpathObject": {
        "/html/body/div[1]/span": "returnKey"
    },
    
    # For category="input"
    "inputObject": {
        "//input[@name='email']": "returnKey"
    },
    
    # For category="class&url"
    "url_include_expected": ["keyword1", "keyword2"],
    "url_include_expected_multichoice": {
        "urlKeyword": "returnKey"
    }
}
```

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/chrome.py:1487-1949]()

### Website Info Extraction Configuration for `get_info_from_website`

```python
config = {
    "url": "https://example.com",
    "infos": [
        {
            "action": "inner_text",
            "selector": "div.product-name"
        },
        {
            "action": "attribute",
            "selector": "img.product-image",
            "attribute": "src"
        },
        {
            "action": "click_and_inner_text",
            "selector": ["button.expand", "div.detail"]  # clicks first, extracts from last
        },
        {
            "action": "click_and_attribute",
            "selector": ["a.link", "img"],
            "attribute": "href"
        }
    ],
    "backups": ["fallback1", "fallback2"]  # returned on error
}
```

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/chrome.py:39-197]()

### Google Drive Getter

| Function Name | Purpose | Config Parameters | Return Type |
|---------------|---------|-------------------|-------------|
| `get_googledrive_file` | Download file(s) from Google Drive | `settings_file`: OAuth settings path<br/>`query` or `path`: file location<br/>`query_list` or `path_list`: multiple files<br/>`dest`: local filename(s) | `str` or `list` of paths |

**Configuration examples:**

```python
# Single file by path
config = {
    "path": ["folder", "subfolder", "file.txt"],
    "dest": "downloaded_file.txt"
}

# Multiple files by query
config = {
    "query_list": [
        ["title='report.pdf' and trashed=false"],
        ["title='data.csv' and trashed=false"]
    ],
    "dest": ["report.pdf", "data.csv"]
}
```

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/chrome.py:1174-1239]()

## File Getters

File getters retrieve files or file contents from the VM file system via the HTTP server (port 5000).

| Function Name | Purpose | Config Parameters | Return Type |
|---------------|---------|-------------------|-------------|
| `get_vm_file` | Download file from VM | `path`: VM file path<br/>`dest`: local filename | `str` file path |
| `get_cloud_file` | Download file from VM (alias) | Same as `get_vm_file` | `str` file path |
| `get_cache_file` | Get cached file path | `dest`: cache filename | `str` file path |
| `get_content_from_vm_file` | Read file content as string | `path`: VM file path | `str` content |

These functions use `env.controller.get_file(vm_path)` to retrieve file contents via the PythonController.

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:33]()

## System and General Getters

These getters retrieve system-level information and command execution results.

| Function Name | Purpose | Config Parameters | Return Type |
|---------------|---------|-------------------|-------------|
| `get_vm_command_line` | Execute command and get output | `command`: shell command string | `str` output |
| `get_vm_terminal_output` | Get last terminal output | None | `str` terminal content |
| `get_vm_command_error` | Get command error output | `command`: shell command string | `str` stderr output |

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:34]()

## Info Getters

Info getters query system information and directory structures.

| Function Name | Purpose | Config Parameters | Return Type |
|---------------|---------|-------------------|-------------|
| `get_vm_screen_size` | Get screen dimensions | None | `tuple` (width, height) |
| `get_vm_window_size` | Get window dimensions | `window_name`: name of window | `tuple` (width, height) |
| `get_vm_wallpaper` | Get wallpaper file path | None | `str` path |
| `get_list_directory` | List directory contents | `path`: directory path | `list` of file/dir names |

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:37]()

## Misc Getters

Miscellaneous getters for rules, accessibility trees, and time utilities.

| Function Name | Purpose | Config Parameters | Return Type |
|---------------|---------|-------------------|-------------|
| `get_rule` | Get evaluation rule | `rule_name`: name of rule | Rule object |
| `get_accessibility_tree` | Get UI accessibility tree | `xpath`: optional filter<br/>`selectors`: optional CSS selectors | XML string |
| `get_rule_relativeTime` | Get time-relative rule | `time_offset`: offset in seconds | Rule object |
| `get_time_diff_range` | Calculate time difference range | `start_time`: reference time<br/>`tolerance`: acceptable range | Time range object |

The accessibility tree getter retrieves the UI structure from the VM's accessibility API, which is particularly useful for verifying UI state changes.

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:38]()

## Replay Getter

| Function Name | Purpose | Config Parameters | Return Type |
|---------------|---------|-------------------|-------------|
| `get_replay` | Get recorded action replay | `replay_id`: ID of replay session | Replay data object |

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:39]()

## Application-Specific Getters

### GIMP Getters

| Function Name | Purpose | Config Parameters | Return Type |
|---------------|---------|-------------------|-------------|
| `get_gimp_config_file` | Read GIMP configuration | `config_file`: relative path to config | `str` file content |

GIMP config files are typically located in `~/.config/GIMP/2.10/` on Linux.

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:35]()

### Impress (LibreOffice) Getters

| Function Name | Purpose | Config Parameters | Return Type |
|---------------|---------|-------------------|-------------|
| `get_audio_in_slide` | Check if slide contains audio | `presentation_path`: path to .odp file<br/>`slide_number`: slide index | `bool` |
| `get_background_image_in_slide` | Get slide background image | `presentation_path`: path to .odp file<br/>`slide_number`: slide index | `str` image data or None |

These getters extract presentation files (ODP format) from the VM and analyze their XML structure.

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:36]()

### VLC Getters

| Function Name | Purpose | Config Parameters | Return Type |
|---------------|---------|-------------------|-------------|
| `get_vlc_playing_info` | Get currently playing media info | None | `dict` {title, path, position} |
| `get_vlc_config` | Read VLC configuration | `config_key`: specific config key | Value (type varies) |
| `get_default_video_player` | Get system default video player | None | `str` application name |

VLC configuration is read from `~/.config/vlc/vlcrc` on Linux.

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:40]()

### VSCode Getters

| Function Name | Purpose | Config Parameters | Return Type |
|---------------|---------|-------------------|-------------|
| `get_vscode_config` | Read VSCode settings | `config_key`: settings key<br/>`scope`: "user" or "workspace" | Value (type varies) |

VSCode settings are read from `~/.config/Code/User/settings.json` (user scope) or workspace `.vscode/settings.json`.

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:41]()

### Calc (LibreOffice) Getters

| Function Name | Purpose | Config Parameters | Return Type |
|---------------|---------|-------------------|-------------|
| `get_conference_city_in_order` | Extract cities from CSV column | `csv_path`: path to CSV file | `list` of city names |

This getter reads a CSV file and extracts all values from the third column (index 2) in row order, skipping the header.

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/calc.py:1-16]()

## Getter Invocation Pattern

```mermaid
sequenceDiagram
    participant TaskConfig
    participant Evaluator
    participant GetterFunction
    participant PythonController
    participant VMEnvironment
    
    TaskConfig->>Evaluator: result_config with getter specs
    Evaluator->>GetterFunction: Call getter(env, config)
    GetterFunction->>PythonController: Request data
    
    alt File-based getter
        PythonController->>VMEnvironment: HTTP GET /get_file
        VMEnvironment-->>PythonController: File content
    else Command-based getter
        PythonController->>VMEnvironment: HTTP POST /execute
        VMEnvironment-->>PythonController: Command output
    else CDP-based getter
        PythonController->>VMEnvironment: CDP connection :9222
        VMEnvironment-->>PythonController: Browser state
    end
    
    PythonController-->>GetterFunction: Raw data
    GetterFunction->>GetterFunction: Parse and structure data
    GetterFunction-->>Evaluator: Structured result
    Evaluator->>Evaluator: Compare with expected
    Evaluator-->>TaskConfig: Evaluation score
```

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/chrome.py:39-197](), [OSWorld-main/desktop_env/evaluators/getters/__init__.py:1-43]()

## Common Configuration Patterns

### Pattern 1: Simple File Download

```python
config = {
    "path": "/home/user/document.txt",
    "dest": "downloaded_document.txt"
}
result = get_vm_file(env, config)
# Returns: "/path/to/cache/downloaded_document.txt"
```

### Pattern 2: Chrome Configuration Extraction

```python
config = {}  # No config needed for most Chrome getters
bookmarks = get_bookmarks(env, config)
# Returns: {"roots": {"bookmark_bar": {"children": [...]}}}
```

### Pattern 3: HTML Element Extraction

```python
config = {
    "category": "xpath",
    "xpathObject": {
        "//h1[@class='title']": "page_title",
        "//div[@id='price']": "product_price"
    }
}
result = get_active_tab_html_parse(env, config)
# Returns: {"page_title": "Example Product", "product_price": "$19.99"}
```

### Pattern 4: URL Parameter Parsing

```python
config = {
    "parse_keys": ["product_id", "category"],
    "replace": {"product_id": "id"},
    "split_list": False
}
result = get_active_tab_url_parse(env, config)
# Returns: {"id": "12345", "category": "electronics"}
```

### Pattern 5: Website Navigation and Extraction

```python
config = {
    "url": "https://example.com/products",
    "infos": [
        {
            "action": "inner_text",
            "selector": ".product-name"
        },
        {
            "action": "click_and_attribute",
            "selector": ["button.details", "a.buy-link"],
            "attribute": "href"
        }
    ],
    "backups": ["Unknown", ""]
}
result = get_info_from_website(env, config)
# Returns: ["Product Name", "https://example.com/buy/12345"]
```

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/chrome.py:1-2402](), [OSWorld-main/desktop_env/evaluators/getters/calc.py:1-16]()

## Error Handling and Fallbacks

Getter functions implement several error handling strategies:

1. **Graceful Degradation**: Return empty strings, empty lists, or None instead of raising exceptions
2. **Backup Values**: Many getters accept `backups` config parameter for fallback values
3. **Retry Logic**: CDP-based getters implement retry with exponential backoff
4. **Platform Detection**: File-based getters automatically detect OS and adjust paths
5. **Timeout Management**: Network-based getters use configurable timeouts (typically 30-60 seconds)
6. **Browser Recovery**: CDP getters can start a new browser instance if connection fails

Example error handling patterns:

```python
# Pattern 1: Return default on error
try:
    data = env.controller.get_file(path)
    return json.loads(data)
except Exception as e:
    logger.error(f"Error: {e}")
    return {}  # Empty dict as default

# Pattern 2: Use backup values
try:
    result = extract_data()
    return result
except Exception as e:
    return config.get('backups', None)

# Pattern 3: Retry with timeout
for attempt in range(max_retries):
    try:
        page.goto(url, timeout=timeout_ms)
        return page.content()
    except Exception as e:
        if attempt < max_retries - 1:
            time.sleep(3)
        else:
            return ""
```

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/chrome.py:189-196](), [OSWorld-main/desktop_env/evaluators/getters/chrome.py:546-620]()

## Platform-Specific Considerations

### Linux (Default)
- Chrome path: `~/.config/google-chrome/Default/`
- File separators: `/`
- Default for most development and testing

### Linux ARM (Chromium)
- Chrome path: `~/snap/chromium/common/chromium/Default/`
- Uses Chromium instead of Chrome
- Detected via `platform.machine()` containing "arm"

### Windows
- Chrome path: `%LOCALAPPDATA%\Google\Chrome\User Data\Default\`
- File separators: `\` (must be escaped in strings)
- Path resolution via `os.path.join()`

### macOS
- Chrome path: `~/Library/Application Support/Google/Chrome/Default/`
- File separators: `/`
- Similar to Linux but different Chrome location

All file-based getters automatically detect the platform using `env.vm_platform` and construct appropriate paths.

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/chrome.py:200-232](), [OSWorld-main/desktop_env/evaluators/getters/chrome.py:465-492]()

## Integration with Evaluation Metrics

Getters provide the "actual state" data that metric functions compare against "expected state" to compute evaluation scores:

```mermaid
graph LR
    subgraph "Task Configuration"
        ExpectedState["Expected State<br/>from task config"]
        GetterSpecs["Getter Specifications<br/>result_config"]
    end
    
    subgraph "Evaluation Execution"
        Getter["Getter Function<br/>e.g., get_bookmarks()"]
        ActualState["Actual State<br/>retrieved from VM"]
        Metric["Metric Function<br/>e.g., match_bookmarks()"]
        Score["Score: 0.0 - 1.0"]
    end
    
    GetterSpecs -->|invoke| Getter
    Getter -->|returns| ActualState
    ExpectedState -->|compare| Metric
    ActualState -->|compare| Metric
    Metric -->|produces| Score
```

Example evaluation configuration using getters:

```python
{
    "evaluator": "string_match",
    "result": {
        "type": "vm_chrome_get_bookmarks",
        "path": "/home/user/.config/google-chrome/Default/Bookmarks"
    },
    "expected": {
        "bookmark_bar": {
            "children": [
                {"name": "GitHub", "url": "https://github.com"}
            ]
        }
    }
}
```

The `"type": "vm_chrome_get_bookmarks"` maps to `get_bookmarks()` getter function, which retrieves bookmarks from the VM. The metric function then compares the actual bookmarks against the expected structure.

**Sources:** [OSWorld-main/desktop_env/evaluators/getters/__init__.py:1-43]()

---

# Page: Dependencies and Requirements

# Core Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [OSWorld-main/=](OSWorld-main/=)
- [OSWorld-main/README.md](OSWorld-main/README.md)

</details>



This document provides a comprehensive reference for the core dependencies of the Open-AgentRL codebase. It explains the major frameworks, libraries, and system components that underpin the training, inference, and evaluation workflows. The focus is on the roles, integration points, and technical responsibilities of each dependency, with direct mapping to code entities and configuration files.

For hardware requirements, see [Hardware Requirements](#6.2). For licensing and legal information, see [License and Copyright](#6.3).

---

## Purpose and Scope

This page is intended for developers, researchers, and maintainers who need to understand:

- Which frameworks and libraries are essential for Open-AgentRL.
- How these dependencies interact within the system.
- Where to find the relevant code and configuration for each dependency.

This page does **not** cover container build instructions (see [Container Environments](#3)), nor does it provide hardware-specific setup (see [Hardware Requirements](#6.2)).

---

## Overview of Core Dependencies

Open-AgentRL is built on a modular stack of open-source and custom frameworks. The following table summarizes the primary dependencies, their roles, and typical code locations:

| Dependency           | Role/Responsibility                                 | Key Code/Config Locations                |
|----------------------|-----------------------------------------------------|------------------------------------------|
| `verl`               | RL orchestration, distributed training, reward logic| `verl/`, `verl/model_merger`, `verl/utils/reward_score` |
| `vllm`               | High-throughput LLM inference engine                | Dockerfiles, `verl` integration          |
| `sglang`             | Structured/constrained LLM inference                | Dockerfiles, `verl` integration          |
| `PyTorch`            | Core tensor and model training framework            | All training/inference code              |
| `flash-attn`         | Memory-efficient attention kernels                  | Dockerfiles, used by vLLM/sglang         |
| `TransformerEngine`  | FP8/fused ops, transformer optimizations            | Dockerfiles, used by FSDP/Megatron       |
| `Megatron-Core`      | Tensor/pipeline/3D parallelism for LLMs             | Dockerfiles, `verl` integration          |
| `Ray`                | Distributed execution and resource management       | Dockerfiles, `verl` integration          |
| `datasets`           | Data loading and preprocessing                      | Dockerfiles, training scripts            |
| `peft`               | Parameter-efficient fine-tuning (LoRA, adapters)    | Dockerfiles, training scripts            |
| `wandb`              | Experiment tracking and metrics visualization       | Dockerfiles, training/eval scripts       |
| `SandboxFusion`      | Secure code execution for agentic RL                | `verl/utils/reward_score/livecodebench/code_math.py`, config files |

**Sources:**  
[README.md](), [docker/Dockerfile.rocm](), [CONTRIBUTING.md]()

---

## System Dependency Architecture

### Diagram: Core Frameworks and Their Responsibilities

```mermaid
graph TB
    subgraph "RL_Orchestration"
        "verl[verl (package)]"
        "verl_utils[verl.utils.reward_score]"
        "verl_model_merger[verl.model_merger]"
    end

    subgraph "Inference_Engines"
        "vllm[vllm (package)]"
        "sglang[sglang (package)]"
    end

    subgraph "Training_Frameworks"
        "pytorch[torch (PyTorch)]"
        "fsdp[torch.distributed.fsdp]"
        "megatron[megatron-core]"
    end

    subgraph "Optimization_Libraries"
        "flashattn[flash-attn]"
        "transformerengine[TransformerEngine]"
        "apex[apex]"
        "liger[liger-kernel]"
    end

    subgraph "Data_Utilities"
        "datasets[datasets]"
        "peft[peft]"
        "accelerate[accelerate]"
    end

    subgraph "External_Services"
        "wandb[wandb]"
        "sandboxfusion[SandboxFusion]"
    end

    "verl" --> "verl_utils"
    "verl" --> "verl_model_merger"
    "verl" --> "vllm"
    "verl" --> "sglang"
    "verl" --> "pytorch"
    "verl" --> "fsdp"
    "verl" --> "megatron"
    "verl" --> "datasets"
    "verl" --> "wandb"
    "verl" --> "sandboxfusion"

    "vllm" --> "flashattn"
    "vllm" --> "transformerengine"
    "vllm" --> "pytorch"

    "sglang" --> "flashattn"
    "sglang" --> "transformerengine"
    "sglang" --> "pytorch"

    "fsdp" --> "transformerengine"
    "fsdp" --> "apex"
    "megatron" --> "transformerengine"
    "megatron" --> "apex"

    "datasets" --> "peft"
    "datasets" --> "accelerate"
```

**Sources:**  
[README.md](), [docker/Dockerfile.rocm]()

---

## Dependency-to-Code Mapping

### Diagram: Bridging System Names to Code Entities

```mermaid
flowchart TD
    "verl[verl (Python package)]" -->|"main RL logic"| "verl/utils/reward_score/"
    "verl" -->|"model merging"| "verl/model_merger/"
    "verl" -->|"training scripts"| "recipe/demystify/"
    "verl" -->|"reward config"| "verl/utils/reward_score/livecodebench/code_math.py"

    "vllm[vllm]" -->|"inference backend"| "docker/Dockerfile.rocm"
    "sglang[sglang]" -->|"inference backend"| "docker/Dockerfile.rocm"

    "megatron-core" -->|"parallelism"| "docker/Dockerfile.rocm"
    "flash-attn" -->|"attention kernels"| "docker/Dockerfile.rocm"
    "TransformerEngine" -->|"FP8/fused ops"| "docker/Dockerfile.rocm"
    "apex" -->|"mixed precision"| "docker/Dockerfile.rocm"
    "liger-kernel" -->|"custom kernels"| "docker/Dockerfile.rocm"

    "datasets" -->|"data loading"| "docker/Dockerfile.rocm"
    "peft" -->|"efficient tuning"| "docker/Dockerfile.rocm"
    "wandb" -->|"experiment tracking"| "docker/Dockerfile.rocm"
    "SandboxFusion" -->|"code execution"| "verl/utils/reward_score/livecodebench/code_math.py"
```

**Sources:**  
[README.md](), [docker/Dockerfile.rocm]()

---

## Dependency Details

### 1. `verl` (Volcano Engine RL)

- **Role:** Central RL framework for policy optimization, distributed training, and reward computation.
- **Key Code:**  
  - RL logic: `verl/`
  - Reward scoring: `verl/utils/reward_score/`
  - Model merging: `verl/model_merger/`
- **Integration:** Orchestrates training, evaluation, and connects to inference engines and external services.

**Sources:**  
[README.md](), [docker/Dockerfile.rocm]()

---

### 2. Inference Engines: `vllm` and `sglang`

- **Role:** Provide high-throughput and structured LLM inference, respectively.
- **Key Code:**  
  - vLLM: `docker/Dockerfile.rocm` (install and config), used in `verl` training/eval scripts.
  - SGLang: `docker/Dockerfile.rocm` (install and config), used in `verl` for structured generation.
- **Integration:** Selectable as inference backend in training and evaluation.

**Sources:**  
[README.md](), [docker/Dockerfile.rocm]()

---

### 3. Training and Optimization Libraries

| Library              | Role/Responsibility                        | Code Location/Config         |
|----------------------|--------------------------------------------|-----------------------------|
| `torch` (PyTorch)    | Core tensor/model framework                | All training/inference code  |
| `torch.distributed.fsdp` | Fully sharded data parallelism         | Used in `verl` and model merger |
| `megatron-core`      | Tensor/pipeline/3D parallelism             | `docker/Dockerfile.rocm`     |
| `flash-attn`         | Efficient attention kernels                | `docker/Dockerfile.rocm`     |
| `TransformerEngine`  | FP8/fused ops, transformer optimizations   | `docker/Dockerfile.rocm`     |
| `apex`               | Mixed precision, distributed utilities     | `docker/Dockerfile.rocm`     |
| `liger-kernel`       | Custom CUDA/ROCm kernels                   | `docker/Dockerfile.rocm`     |

**Sources:**  
[README.md](), [docker/Dockerfile.rocm]()

---

### 4. Distributed Execution: `Ray`

- **Role:** Multi-node coordination, resource management, distributed execution.
- **Key Code:**  
  - Installed and configured in `docker/Dockerfile.rocm`
  - Used by `verl` for distributed RL and evaluation.

**Sources:**  
[docker/Dockerfile.rocm]()

---

### 5. Data and Model Utilities

| Library      | Role/Responsibility                | Code Location/Config         |
|--------------|------------------------------------|-----------------------------|
| `datasets`   | Data loading and preprocessing     | `docker/Dockerfile.rocm`     |
| `peft`       | Parameter-efficient fine-tuning    | `docker/Dockerfile.rocm`     |
| `accelerate` | Training simplification, device mgmt| `docker/Dockerfile.rocm`    |

**Sources:**  
[docker/Dockerfile.rocm]()

---

### 6. Experiment Tracking: `wandb`

- **Role:** Real-time experiment tracking, metrics visualization, dashboarding.
- **Key Code:**  
  - Installed in `docker/Dockerfile.rocm`
  - Used in training and evaluation scripts for logging.

**Sources:**  
[README.md](), [docker/Dockerfile.rocm]()

---

### 7. Secure Code Execution: `SandboxFusion`

- **Role:** Provides a secure, isolated environment for code execution during agentic RL and code evaluation.
- **Key Code:**  
  - API endpoint configuration: `recipe/demystify/sandbox_fusion_tool_config.yaml`
  - Reward scoring integration: `verl/utils/reward_score/livecodebench/code_math.py`
- **Integration:** Required for code-based tasks in RL and evaluation.

**Sources:**  
[README.md](), [docker/Dockerfile.rocm]()

---

## Example: Dependency Installation in Docker

The following excerpt from `docker/Dockerfile.rocm` demonstrates how core dependencies are installed and configured for AMD ROCm environments:

| Dependency           | Installation/Config Example (Dockerfile) |
|----------------------|------------------------------------------|
| `TransformerEngine`  | `git clone` and `pip install .`          |
| `vllm`               | `git clone` and `python3 setup.py install`|
| `sglang`             | `git clone` and `python -m pip install`  |
| `megatron-core`      | `git clone` and `pip install -e .`       |
| `apex`               | `git clone` and `python setup.py install`|
| `ray`                | `pip install "ray[data,train,tune,serve]>=2.47.0"` |
| `datasets`, `peft`, `wandb` | `pip install ...`                |

**Sources:**  
[docker/Dockerfile.rocm]()

---

## Summary Table: Core Dependencies and Their Roles

| Name                | Category         | Main Role(s)                                   | Example Code Location(s)                |
|---------------------|------------------|------------------------------------------------|-----------------------------------------|
| `verl`              | RL Framework     | RL orchestration, reward, distributed training | `verl/`, `verl/utils/reward_score/`     |
| `vllm`              | Inference Engine | Fast LLM inference (PagedAttention)            | Dockerfile, `verl` integration          |
| `sglang`            | Inference Engine | Structured/constrained LLM inference           | Dockerfile, `verl` integration          |
| `torch`             | Training         | Core tensor/model framework                    | All training code                       |
| `flash-attn`        | Optimization     | Efficient attention kernels                    | Dockerfile, used by vLLM/sglang         |
| `TransformerEngine` | Optimization     | FP8/fused ops, transformer optimizations       | Dockerfile, FSDP/Megatron integration   |
| `megatron-core`     | Training         | Parallelism (tensor/pipeline/3D)               | Dockerfile, `verl` integration          |
| `apex`              | Optimization     | Mixed precision, distributed utilities         | Dockerfile                              |
| `liger-kernel`      | Optimization     | Custom CUDA/ROCm kernels                       | Dockerfile                              |
| `ray`               | Distributed      | Multi-node coordination, resource mgmt         | Dockerfile, `verl` integration          |
| `datasets`          | Data             | Data loading, preprocessing                    | Dockerfile, training scripts            |
| `peft`              | Model Utility    | Parameter-efficient fine-tuning                | Dockerfile, training scripts            |
| `wandb`             | Tracking         | Experiment tracking, metrics                   | Dockerfile, training/eval scripts       |
| `SandboxFusion`     | External Service | Secure code execution for agentic RL           | `verl/utils/reward_score/livecodebench/code_math.py` |

**Sources:**  
[README.md](), [docker/Dockerfile.rocm](), [CONTRIBUTING.md]()

---

## Additional Notes

- All dependencies are installed and version-pinned in the Dockerfiles for reproducibility.
- The system is designed to support both NVIDIA (CUDA) and AMD (ROCm) GPU environments, with conditional dependency installation and configuration.
- For a full list of optional and development dependencies, see the `requirements.txt` and `requirements-docs.txt` files in the repository.

---

**Sources:**  
[README.md](), [docker/Dockerfile.rocm](), [CONTRIBUTING.md]()

---

# Page: License and Copyright

# License and Copyright

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Notice.txt](Notice.txt)
- [OSWorld-main/LICENSE](OSWorld-main/LICENSE)

</details>



This page documents the licensing terms and copyright information for the Open-AgentRL codebase. It provides a reference for understanding the Apache License 2.0 terms that govern use, modification, and redistribution of the software.

For information about contributing code to the project, see [Contributing Guidelines](#9.3). For dependencies and their licenses, see [Dependencies and Requirements](#10.3).

## Overview

The Open-AgentRL codebase consists of two main components with distinct copyright holders but identical licensing terms:

| Component | Copyright Holder | License | File Path |
|-----------|-----------------|---------|-----------|
| Gen-Verse/Open-AgentRL | Bytedance Ltd. and/or its affiliates (2023-2024) | Apache License 2.0 | [LICENSE:1-203]() |
| OSWorld | XLANG NLP Lab (2024) | Apache License 2.0 | [OSWorld-main/LICENSE:1-202]() |

Both components are licensed under the Apache License, Version 2.0, January 2004, available at http://www.apache.org/licenses/.

**Sources**: [LICENSE:1-203](), [Notice.txt:1](), [OSWorld-main/LICENSE:1-202]()

## License Structure

```mermaid
graph TB
    Root["Open-AgentRL Repository"]
    RootLicense["LICENSE<br/>(Apache 2.0)"]
    Notice["Notice.txt<br/>(Bytedance Copyright)"]
    OSWorld["OSWorld-main/"]
    OSWorldLicense["OSWorld-main/LICENSE<br/>(Apache 2.0)"]
    
    Root --> RootLicense
    Root --> Notice
    Root --> OSWorld
    OSWorld --> OSWorldLicense
    
    RootLicense --> ApacheLicense["Apache License 2.0<br/>January 2004"]
    OSWorldLicense --> ApacheLicense
    
    ApacheLicense --> Terms["Terms and Conditions<br/>Sections 1-9"]
    ApacheLicense --> Appendix["Appendix<br/>How to Apply"]
    
    Terms --> Definitions["1. Definitions"]
    Terms --> CopyrightGrant["2. Grant of Copyright License"]
    Terms --> PatentGrant["3. Grant of Patent License"]
    Terms --> Redistribution["4. Redistribution"]
    Terms --> Contributions["5. Submission of Contributions"]
    Terms --> Trademarks["6. Trademarks"]
    Terms --> Warranty["7. Disclaimer of Warranty"]
    Terms --> Liability["8. Limitation of Liability"]
    Terms --> AdditionalLiability["9. Accepting Warranty or Additional Liability"]
```

**Sources**: [LICENSE:1-203](), [OSWorld-main/LICENSE:1-202]()

## Copyright Information

### Primary Copyright Holders

The codebase has two copyright notices:

1. **Open-AgentRL Component**: Copyright 2023-2024 Bytedance Ltd. and/or its affiliates
2. **OSWorld Component**: Copyright 2024 XLANG NLP Lab

The copyright notice for the Open-AgentRL component is specified in [Notice.txt:1](), while the OSWorld copyright is embedded in [OSWorld-main/LICENSE:189]().

**Sources**: [Notice.txt:1](), [OSWorld-main/LICENSE:189]()

## Key License Definitions

The Apache License 2.0 defines several key terms that govern its interpretation:

| Term | Definition (License Section) |
|------|------------------------------|
| License | Terms and conditions for use, reproduction, and distribution ([LICENSE:10-11]()) |
| Licensor | Copyright owner or entity authorized to grant the License ([LICENSE:13-14]()) |
| You/Your | Individual or Legal Entity exercising permissions ([LICENSE:24-25]()) |
| Source form | Preferred form for making modifications (code, documentation, config) ([LICENSE:27-29]()) |
| Object form | Result of mechanical transformation (compiled code, generated docs) ([LICENSE:31-34]()) |
| Work | Work of authorship in Source or Object form ([LICENSE:36-39]()) |
| Derivative Works | Work based on or derived from the Work ([LICENSE:41-47]()) |
| Contribution | Work submitted for inclusion by copyright owner or authorized entity ([LICENSE:49-61]()) |
| Contributor | Licensor and any individual/entity whose Contribution is incorporated ([LICENSE:63-65]()) |

**Sources**: [LICENSE:8-65]()

## Permissions Granted

```mermaid
graph LR
    ApacheLicense["Apache License 2.0"]
    
    ApacheLicense --> CopyrightGrant["Copyright License<br/>Section 2"]
    ApacheLicense --> PatentGrant["Patent License<br/>Section 3"]
    
    CopyrightGrant --> Reproduce["Reproduce"]
    CopyrightGrant --> PrepareDerivatives["Prepare Derivative Works"]
    CopyrightGrant --> Display["Publicly Display"]
    CopyrightGrant --> Perform["Publicly Perform"]
    CopyrightGrant --> Sublicense["Sublicense"]
    CopyrightGrant --> Distribute["Distribute"]
    
    PatentGrant --> Make["Make"]
    PatentGrant --> HaveMade["Have Made"]
    PatentGrant --> Use["Use"]
    PatentGrant --> Sell["Offer to Sell/Sell"]
    PatentGrant --> Import["Import"]
    PatentGrant --> Transfer["Transfer"]
    
    Reproduce --> SourceOrObject["Source or Object Form"]
    PrepareDerivatives --> SourceOrObject
    Display --> SourceOrObject
    Perform --> SourceOrObject
    Sublicense --> SourceOrObject
    Distribute --> SourceOrObject
    
    CopyrightGrant --> Scope["Scope:<br/>Perpetual, Worldwide,<br/>Non-exclusive, No-charge,<br/>Royalty-free, Irrevocable"]
    PatentGrant --> Scope
```

### Copyright License (Section 2)

Each Contributor grants a **perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable** copyright license to:

- Reproduce the Work
- Prepare Derivative Works
- Publicly display the Work
- Publicly perform the Work
- Sublicense the Work
- Distribute the Work and Derivative Works in Source or Object form

**Sources**: [LICENSE:67-72]()

### Patent License (Section 3)

Each Contributor grants a **perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable** (except as stated) patent license to:

- Make, have made, use, offer to sell, sell, import, and transfer the Work
- Applies only to patent claims necessarily infringed by Contributions

**Patent Termination Clause**: If you institute patent litigation alleging that the Work or a Contribution constitutes patent infringement, all patent licenses granted to you terminate as of the litigation filing date.

**Sources**: [LICENSE:74-88]()

## Redistribution Requirements

```mermaid
sequenceDiagram
    participant You as "You (Redistributor)"
    participant Work as "Work/Derivative Works"
    participant Recipients as "Recipients"
    participant SourceFiles as "Modified Source Files"
    participant NoticeFile as "NOTICE File"
    
    Note over You,Recipients: Redistribution Flow (Section 4)
    
    You->>Recipients: Provide copy of Apache License 2.0
    Note right of Recipients: Requirement (a)<br/>[LICENSE:94-96]
    
    You->>SourceFiles: Add prominent notices stating changes
    Note right of SourceFiles: Requirement (b)<br/>[LICENSE:98-99]
    
    You->>Work: Retain copyright, patent, trademark notices
    Note right of Work: Requirement (c)<br/>[LICENSE:101-105]
    
    alt If NOTICE file exists
        You->>NoticeFile: Include readable copy in Derivative Works
        Note right of NoticeFile: Requirement (d)<br/>[LICENSE:107-122]
        NoticeFile->>Recipients: As NOTICE file, in Source, or in display
    end
    
    opt Add your own copyright
        You->>Work: Add copyright statement to modifications
        Note right of Work: Permitted if compliant<br/>[LICENSE:124-129]
    end
```

When redistributing the Work or Derivative Works, you must meet these conditions:

### Required Actions

| Requirement | Description | Reference |
|-------------|-------------|-----------|
| Include License | Provide copy of Apache License 2.0 to recipients | [LICENSE:94-96]() |
| Mark Modifications | Add prominent notices to modified files stating changes | [LICENSE:98-99]() |
| Retain Notices | Keep all copyright, patent, trademark, attribution notices from Source | [LICENSE:101-105]() |
| Include NOTICE | If Work includes NOTICE file, include readable copy in Derivative Works | [LICENSE:107-122]() |

### Optional Actions

- Add your own copyright statement to modifications
- Provide additional/different license terms for your modifications
- Provided your use complies with the License conditions

**Sources**: [LICENSE:90-129]()

## Submission of Contributions

```mermaid
graph TB
    Contributor["Contributor"]
    Contribution["Contribution"]
    Licensor["Licensor (Project Maintainers)"]
    
    Contributor -->|Submits| Contribution
    Contribution -->|Under| LicenseTerms["Apache License 2.0 Terms<br/>Section 5"]
    
    LicenseTerms -->|Default unless| ExplicitStatement["Explicit Statement Otherwise"]
    LicenseTerms -->|Or| SeparateAgreement["Separate License Agreement"]
    
    Contribution -->|Incorporated into| Work["The Work"]
    Licensor -->|Manages| Work
    
    ExplicitStatement -.->|Overrides default| LicenseTerms
    SeparateAgreement -.->|Supersedes| LicenseTerms
```

Any Contribution intentionally submitted for inclusion in the Work is **automatically under Apache License 2.0 terms** unless:

1. You explicitly state otherwise, OR
2. You have executed a separate license agreement with the Licensor

This applies to:
- Code contributions
- Documentation
- Configuration files
- Any other work of authorship

**Sources**: [LICENSE:131-137]()

## Trademarks

The License **does not grant permission** to use:
- Trade names
- Trademarks
- Service marks
- Product names of the Licensor

**Exception**: Use is allowed for reasonable and customary purposes in:
- Describing the origin of the Work
- Reproducing the content of the NOTICE file

**Sources**: [LICENSE:139-142]()

## Warranty and Liability

### Disclaimer of Warranty (Section 7)

```mermaid
graph TB
    Work["The Work"]
    Basis["AS IS BASIS"]
    
    Work -->|Provided on| Basis
    
    Basis -->|No warranties of| Title["TITLE"]
    Basis -->|No warranties of| NonInfringement["NON-INFRINGEMENT"]
    Basis -->|No warranties of| Merchantability["MERCHANTABILITY"]
    Basis -->|No warranties of| FitnessForPurpose["FITNESS FOR A PARTICULAR PURPOSE"]
    
    Basis -->|Express or Implied| WarrantyTypes["Any Warranties"]
    
    Responsibility["You are solely responsible for:"]
    Responsibility -->|1| DetermineUse["Determining appropriateness<br/>of using/redistributing"]
    Responsibility -->|2| AssumeRisks["Assuming any risks"]
```

The Work is provided **"AS IS"** without warranties or conditions of any kind, including:
- Title
- Non-infringement
- Merchantability
- Fitness for a particular purpose

**You are solely responsible for**:
- Determining appropriateness of using or redistributing the Work
- Assuming any risks associated with exercising License permissions

**Sources**: [LICENSE:144-152]()

### Limitation of Liability (Section 8)

Contributors shall **not be liable** for damages including:
- Direct, indirect, special, incidental, or consequential damages
- Loss of goodwill
- Work stoppage
- Computer failure or malfunction
- Any and all other commercial damages or losses

This applies under any legal theory (tort, negligence, contract) unless:
- Required by applicable law (deliberate and grossly negligent acts)
- Agreed to in writing

**Sources**: [LICENSE:154-164]()

## Patent License Provisions

```mermaid
graph TB
    PatentLicense["Patent License<br/>Section 3"]
    
    PatentLicense -->|Grants rights to| PatentClaims["Patent Claims"]
    PatentClaims -->|Scope| NecessarilyInfringed["Necessarily infringed by<br/>Contribution alone or<br/>with Work combination"]
    
    PatentLicense -->|Can be terminated if| PatentLitigation["Patent Litigation Instituted"]
    
    PatentLitigation -->|Against| AnyEntity["Any Entity"]
    PatentLitigation -->|Alleging| DirectInfringement["Direct Infringement"]
    PatentLitigation -->|Alleging| ContributoryInfringement["Contributory Infringement"]
    
    PatentLitigation -->|Result| Termination["All Patent Licenses<br/>Granted to You Terminate"]
    Termination -->|Effective date| LitigationFiled["Date Litigation Filed"]
    
    PatentLicense -->|Includes claims| ClaimTypes["Make, Have Made, Use,<br/>Offer to Sell, Sell,<br/>Import, Transfer"]
```

The patent license includes specific termination provisions:

### Patent Claim Scope
- Applies only to patent claims licensable by the Contributor
- Claims must be necessarily infringed by their Contribution(s)
- Infringement may be by Contribution alone or combined with the Work

### Termination Trigger
Patent licenses **terminate immediately** if you:
1. Institute patent litigation against any entity
2. Alleging the Work or a Contribution constitutes direct or contributory patent infringement
3. Including cross-claims or counterclaims in a lawsuit

Termination is effective as of the date the litigation is filed.

**Sources**: [LICENSE:74-88]()

## Accepting Additional Liability (Section 9)

When redistributing, you may choose to:
- Offer acceptance of support, warranty, indemnity, or other liability obligations
- Charge a fee for these services

**Requirements if accepting such obligations**:
1. Act only on your own behalf and sole responsibility
2. Not on behalf of any other Contributor
3. Agree to indemnify, defend, and hold each Contributor harmless
4. For any liability incurred or claims asserted against such Contributor

**Sources**: [LICENSE:166-175]()

## Applying the License to Your Work

The License provides an appendix with boilerplate notice for applying Apache License 2.0:

```
Copyright [yyyy] [name of copyright owner]

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

**Implementation in this codebase**:
- Open-AgentRL: Copyright 2023-2024 Bytedance Ltd. and/or its affiliates ([Notice.txt:1]())
- OSWorld: Copyright 2024 XLANG NLP Lab ([OSWorld-main/LICENSE:189]())

**Sources**: [LICENSE:179-202](), [OSWorld-main/LICENSE:179-201]()

## Compliance Checklist

```mermaid
graph TB
    Start["Using or Redistributing<br/>Open-AgentRL/OSWorld"]
    
    Start -->|Are you modifying?| Modifying{Modifying<br/>Source?}
    
    Modifying -->|Yes| AddNotices["Add prominent notices<br/>to modified files<br/>[LICENSE:98-99]"]
    Modifying -->|No| IncludeLicense
    
    AddNotices --> RetainNotices["Retain all copyright,<br/>patent, trademark notices<br/>[LICENSE:101-105]"]
    
    RetainNotices --> IncludeLicense["Include copy of<br/>Apache License 2.0<br/>[LICENSE:94-96]"]
    
    IncludeLicense --> CheckNotice{NOTICE file<br/>exists?}
    
    CheckNotice -->|Yes| IncludeNotice["Include readable copy<br/>of NOTICE<br/>[LICENSE:107-122]"]
    CheckNotice -->|No| OptionalCopyright
    
    IncludeNotice --> OptionalCopyright{Adding own<br/>copyright?}
    
    OptionalCopyright -->|Yes| AddCopyright["Add copyright statement<br/>to modifications<br/>[LICENSE:124-129]"]
    OptionalCopyright -->|No| Compliant
    
    AddCopyright --> Compliant["Compliant<br/>Distribution"]
    
    Compliant --> NoWarranty["Remember: AS IS,<br/>No Warranty<br/>[LICENSE:144-152]"]
    NoWarranty --> NoLiability["No Liability<br/>[LICENSE:154-164]"]
```

Use this checklist to ensure compliance when using or redistributing the codebase:

| Step | Action | Required | Reference |
|------|--------|----------|-----------|
| 1 | Include copy of Apache License 2.0 | ✓ Yes | [LICENSE:94-96]() |
| 2 | Add prominent notices to modified files | ✓ If modifying | [LICENSE:98-99]() |
| 3 | Retain all copyright, patent, trademark notices | ✓ Yes | [LICENSE:101-105]() |
| 4 | Include NOTICE file if present | ✓ If exists | [LICENSE:107-122]() |
| 5 | Add your own copyright statement | Optional | [LICENSE:124-129]() |
| 6 | Acknowledge AS IS basis, no warranty | Awareness | [LICENSE:144-152]() |
| 7 | Acknowledge limitation of liability | Awareness | [LICENSE:154-164]() |
| 8 | Ensure no patent litigation | ✓ Yes | [LICENSE:74-88]() |

**Sources**: [LICENSE:90-175]()

## Summary

The Open-AgentRL codebase is licensed under the **Apache License 2.0**, which:

- **Permits** free use, modification, distribution, sublicensing
- **Requires** including the license, marking modifications, retaining notices
- **Provides** explicit patent license grants with termination clause
- **Disclaims** all warranties and limits liability
- **Allows** commercial use and modification with proper attribution

Copyright is held by:
- Bytedance Ltd. and/or its affiliates (2023-2024) for Open-AgentRL
- XLANG NLP Lab (2024) for OSWorld

The full license text is available at [LICENSE:1-203]() and [OSWorld-main/LICENSE:1-202]().

**Sources**: [LICENSE:1-203](), [Notice.txt:1](), [OSWorld-main/LICENSE:1-202]()