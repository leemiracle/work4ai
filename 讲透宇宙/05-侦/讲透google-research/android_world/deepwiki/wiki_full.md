# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [README.md](README.md)
- [android_world/task_evals/single/clock.py](android_world/task_evals/single/clock.py)
- [assets/miniwob.png](assets/miniwob.png)
- [assets/setup_avd.mp4](assets/setup_avd.mp4)
- [docs/tasks_guide.md](docs/tasks_guide.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document covers the complete installation and setup process for AndroidWorld, including Android emulator configuration, Python environment preparation, and system dependencies. The guide provides both native installation and Docker-based setup options.

For information about running your first task after installation, see [Running Your First Task](#1.2). For Docker-specific deployment details, see [Docker Container Setup](#1.3).

## Prerequisites and System Requirements

AndroidWorld requires specific system components and minimum specifications to function properly:

**System Requirements:**
- 2 GB available memory
- 8 GB available disk space  
- Python 3.11 or higher
- Android SDK and emulator capability

**Required External Dependencies:**
- Android Studio with SDK Platform-Tools
- FFmpeg for media processing
- LLM API keys (OpenAI, Google Cloud Platform)

Sources: [README.md:32-33](), [README.md:65](), [README.md:82-90]()

## Android Emulator Configuration

The Android emulator serves as the execution environment for AndroidWorld tasks and must be configured with specific parameters for proper integration.

### Android Studio Setup

Install Android Studio and create an Android Virtual Device (AVD) with the following specifications:

**Required AVD Configuration:**
- **Hardware:** Pixel 6
- **System Image:** Tiramisu, API Level 33
- **AVD Name:** `AndroidWorldAvd`

### Emulator Launch Requirements

The emulator must be launched from command line with specific flags rather than through Android Studio UI:

```bash
# Typical emulator location
~/Library/Android/sdk/emulator/emulator -avd AndroidWorldAvd -no-snapshot -grpc 8554
```

The `-grpc 8554` flag enables communication with the accessibility forwarding app, which is essential for AndroidWorld's UI interaction capabilities.

**Installation Flow Diagram**

```mermaid
flowchart TD
    Start["Start Installation"] --> AndroidStudio["Install Android Studio"]
    AndroidStudio --> CreateAVD["Create AVD: Pixel 6, API 33"]
    CreateAVD --> LaunchEmulator["Launch emulator with -grpc 8554"]
    
    LaunchEmulator --> PythonEnv["Setup Python Environment"]
    PythonEnv --> CondaOpt["Optional: Create conda environment"]
    CondaOpt --> CloneRepo["Clone android_world repository"]
    
    CloneRepo --> InstallDeps["pip install -r requirements.txt"]
    InstallDeps --> SetupPy["python setup.py install"]
    SetupPy --> ProtoGen["Generate protobuf bindings"]
    
    ProtoGen --> EnvVars["Set API environment variables"]
    EnvVars --> FFmpeg["Install ffmpeg"]
    FFmpeg --> Verify["Verification: minimal_task_runner.py"]
    
    Verify --> Complete["Installation Complete"]
```

Sources: [README.md:41-56](), [README.md:47-49]()

## Python Environment Setup

### Conda Environment (Recommended)

Create an isolated Python environment using conda to avoid dependency conflicts:

```bash
conda create -n android_world python=3.11.8
conda activate android_world
```

### Repository Installation

Clone the AndroidWorld repository and install dependencies:

```bash
git clone https://github.com/google-research/android_world.git
cd ./android_world
pip install -r requirements.txt
python setup.py install
```

The `setup.py` script handles protobuf compilation for the information retrieval task system through the `_GenerateProtoFiles` command.

Sources: [README.md:58-72](), [setup.py:30-62]()

## Core Dependencies and Build Process

AndroidWorld's installation process involves several key dependency management and build steps:

**Core Dependencies Architecture**

```mermaid
graph TB
    subgraph "Python Dependencies"
        RequirementsTxt["requirements.txt"]
        PyprojectToml["pyproject.toml"]
        SetupPy["setup.py"]
    end
    
    subgraph "Core Packages"
        AndroidEnv["android_env==1.2.3"]
        GrpcTools["grpcio-tools==1.71.0"]
        Protobuf["protobuf==5.29.5"]
        AbslPy["absl-py==2.1.0"]
    end
    
    subgraph "Build Process"
        GenerateProtos["_GenerateProtoFiles"]
        BuildPy["_BuildPy"]
        ProtoCompilation["Proto Compilation"]
    end
    
    subgraph "Generated Files"
        StateProto["state.proto -> state_pb2.py"]
        TaskProto["task.proto -> task_pb2.py"]
    end
    
    RequirementsTxt --> AndroidEnv
    RequirementsTxt --> GrpcTools
    RequirementsTxt --> Protobuf
    RequirementsTxt --> AbslPy
    
    SetupPy --> GenerateProtos
    GenerateProtos --> ProtoCompilation
    ProtoCompilation --> StateProto
    ProtoCompilation --> TaskProto
    
    BuildPy --> GenerateProtos
```

The build process automatically generates Python bindings for protocol buffer definitions used in information retrieval tasks.

Sources: [requirements.txt:1-20](), [setup.py:24-62](), [setup.py:71-86]()

## Environment Configuration

### API Keys Configuration

AndroidWorld requires API keys for LLM integration. Add these to your shell configuration:

```bash
# Add to .bashrc or .zshrc
export OPENAI_API_KEY=your-openai-key
export GCP_API_KEY=your-gcp-key
```

### FFmpeg Installation

Install FFmpeg for media processing capabilities:

```bash
# macOS
brew install ffmpeg

# Linux (Ubuntu/Debian)
sudo apt update && sudo apt install ffmpeg
```

Sources: [README.md:74-90]()

## Docker Setup (Experimental)

AndroidWorld provides experimental Docker support for containerized environments. This approach encapsulates the Android emulator and server components.

**Docker Architecture Overview**

```mermaid
graph TB
    subgraph "Host System"
        DockerHost["Docker Host"]
        Port5000["Port 5000"]
    end
    
    subgraph "Docker Container"
        AndroidEmulator["Android Emulator"]
        FastAPIServer["FastAPI Server"]
        AndroidWorldCore["AndroidWorld Core"]
    end
    
    subgraph "Client Interaction"
        RunSuiteDocker["run_suite_on_docker.py"]
        HTTPRequests["HTTP Requests"]
    end
    
    DockerHost --> AndroidEmulator
    AndroidEmulator --> FastAPIServer
    FastAPIServer --> AndroidWorldCore
    
    Port5000 --> FastAPIServer
    RunSuiteDocker --> HTTPRequests
    HTTPRequests --> Port5000
```

### Docker Build and Execution

Build the Docker image from the repository root:

```bash
docker build -t android_world:latest .
```

Run the containerized environment:

```bash
docker run --privileged -p 5000:5000 -it android_world:latest
```

**Apple Silicon Compatibility:** For ARM-based systems, use platform-specific builds:

```bash
docker buildx build --platform linux/amd64 -t android-emulator:latest .
```

Sources: [README.md:105-139](), [pyproject.toml:1-36]()

## Installation Verification

Verify the installation by running a simple task using the minimal task runner:

```bash
python minimal_task_runner.py --task=ContactsAddContact
```

This command initializes the environment, sets up a task, and runs the default M3A agent. If no task is specified, a random task will be selected.

For testing with open-source apps (not included with Android OS), use:

```bash
python minimal_task_runner.py --perform_emulator_setup
```

**System Integration Verification**

```mermaid
graph LR
    MinimalRunner["minimal_task_runner.py"] --> TaskRegistry["Task Registry"]
    MinimalRunner --> EnvSetup["Environment Setup"]
    
    EnvSetup --> EmulatorCheck["Emulator Connectivity"]
    EnvSetup --> ADBConnection["ADB Connection"]
    
    TaskRegistry --> ContactsTask["ContactsAddContact"]
    ContactsTask --> M3AAgent["M3A Agent Execution"]
    
    M3AAgent --> Success["Verification Success"]
    EmulatorCheck --> Success
    ADBConnection --> Success
```

Sources: [README.md:94-103]()

## Troubleshooting Common Issues

### Emulator Connection Issues
- Ensure emulator is launched with `-grpc 8554` flag
- Verify ADB can detect the device: `adb devices`
- Check that port 8554 is not blocked by firewall

### Python Environment Issues  
- Confirm Python 3.11+ is installed: `python --version`
- Verify virtual environment activation
- Check all dependencies installed: `pip list`

### Protocol Buffer Compilation Issues
- Ensure `grpcio-tools` version matches requirements
- Re-run setup if proto files are missing: `python setup.py install`

### Docker-Specific Issues
- For Apple Silicon: Use AMD64 platform build
- Ensure sufficient Docker resources allocated
- Check container logs for emulator startup errors

Sources: [README.md:131-139](), [setup.py:71-72](), [.github/workflows/pytest.yml:18-48]()

---

# Page: Running Your First Task

# Running Your First Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/miniwob.png](assets/miniwob.png)
- [assets/setup_avd.mp4](assets/setup_avd.mp4)
- [docs/tasks_guide.md](docs/tasks_guide.md)
- [minimal_task_runner.py](minimal_task_runner.py)
- [run.py](run.py)

</details>



This guide provides step-by-step instructions for running your first task in AndroidWorld using the minimal task runner. After completing installation (see [Installation Guide](#1.1)), this is the best way to verify your setup and understand how AndroidWorld executes tasks.

For running multiple tasks or complete evaluation suites, see [Running Evaluation Suites](#7).

## Overview of the Minimal Task Runner

The minimal task runner (`minimal_task_runner.py`) provides a simplified way to execute a single task in AndroidWorld. It handles the basic workflow of:

1. Setting up the Android environment
2. Loading a task (either specified or random)
3. Initializing the task
4. Running an agent to complete the task
5. Evaluating and reporting the result

### Task Execution Flow

```mermaid
flowchart TB
    subgraph "AndroidWorld Minimal Task Runner"
        Setup["Setup Environment"]
        LoadTask["Load Task"]
        InitTask["Initialize Task"]
        RunAgent["Run Agent"]
        Evaluate["Evaluate Success"]
        Report["Report Result"]
    end

    Setup --> LoadTask
    LoadTask --> InitTask
    InitTask --> RunAgent
    RunAgent --> Evaluate
    Evaluate --> Report
```

Sources: [minimal_task_runner.py:86-121]()

## Running a Task

To run your first task, follow these steps:

1. Make sure your Android emulator is running (see [Installation Guide](#1.1))
2. Open a terminal and navigate to the AndroidWorld directory
3. Run the minimal task runner with a specific task:

```bash
python minimal_task_runner.py --task=ContactsAddContact
```

If you don't specify a task, a random task will be selected:

```bash
python minimal_task_runner.py
```

### System Component Interaction

```mermaid
sequenceDiagram
    participant User
    participant Runner as "minimal_task_runner.py"
    participant Env as "AndroidWorldEnvironment"
    participant TaskReg as "TaskRegistry"
    participant Task as "TaskEval Instance"
    participant Agent as "T3A Agent"
    participant LLM as "GPT-4 Wrapper"
    
    User->>Runner: Run with task name
    Runner->>Env: load_and_setup_env()
    Runner->>TaskReg: Get task registry
    Runner->>TaskReg: Get task type
    TaskReg-->>Runner: Return task class
    Runner->>Task: Create with random params
    Runner->>Task: initialize_task(env)
    Runner->>Agent: Create with environment and LLM
    Runner->>User: Display task goal
    
    loop Step execution
        Runner->>Agent: step(task.goal)
        Agent->>LLM: Generate action
        LLM-->>Agent: Return response
        Agent->>Env: Execute action
        Agent-->>Runner: Return interaction result
        
        alt Response indicates done
            Runner->>Task: is_successful(env)
            Task-->>Runner: Return success status
            Runner->>User: Report success/failure
        end
    end
```

Sources: [minimal_task_runner.py:86-121](), [README.md:109-117]()

## Command-Line Options

The minimal task runner supports several command-line options:

| Option | Description | Default |
| ------ | ----------- | ------- |
| `--task` | Specific task to run (e.g., `ContactsAddContact`) | Random task |
| `--adb_path` | Path to ADB executable | Auto-detected |
| `--perform_emulator_setup` | Whether to perform first-time emulator setup | `False` |
| `--console_port` | Console port of the running Android device | `5554` |

Sources: [minimal_task_runner.py:42-83]()

## Understanding Tasks and Goals

When you run a task, the system will first display the task goal. This is a natural language description of what needs to be accomplished. For example:

```
Goal: In Contacts, add a new contact named John Smith with phone number 555-123-4567
```

The agent (T3A using GPT-4 by default) will then attempt to complete this task by interacting with the Android emulator. After the agent finishes or reaches the maximum number of steps, the system will report whether the task was successful:

```
Task Successful ✅; In Contacts, add a new contact named John Smith with phone number 555-123-4567
```

or

```
Task Failed ❌; In Contacts, add a new contact named John Smith with phone number 555-123-4567
```

Sources: [minimal_task_runner.py:109-120]()

## Internal Components and Data Flow

```mermaid
graph TB
    subgraph "Task Selection Process"
        TaskInput["Command Line Input"] 
        TaskReg["TaskRegistry"]
        AW["AndroidWorld Registry"]
        TaskType["Task Type Class"]
        TaskInstance["Task Instance"]
    end
    
    subgraph "Task Execution Flow"
        Env["AsyncEnv"]
        Agent["T3A Agent"]
        LLM["GPT-4 Wrapper"]
        TaskExec["Task Execution"]
        Success["Success Validation"]
    end
    
    TaskInput -->|"--task parameter"| TaskReg
    TaskReg -->|"get_registry()"| AW
    AW -->|"Select task class"| TaskType
    TaskType -->|"generate_random_params()"| TaskInstance
    TaskInstance -->|"initialize_task()"| TaskExec
    
    Env -->|"Provides environment"| Agent
    Agent -->|"Uses"| LLM
    LLM -->|"Generates actions"| Agent
    Agent -->|"step(task.goal)"| TaskExec
    TaskExec -->|"is_successful()"| Success
```

Sources: [minimal_task_runner.py:86-121](), [run.py:196-243]()

## Task Success Validation

After the agent completes the task (or reaches the maximum number of steps), AndroidWorld validates whether the task was successful using the `is_successful()` method of the task class. This validation is specific to each task and checks whether the intended outcome was achieved.

The success condition varies by task type:
- For SMS tasks: Verifies that messages were sent to the correct recipients
- For file tasks: Confirms files were created/modified correctly
- For SQLite tasks: Checks if the database was updated with the correct information

The result is binary - either the task succeeded (1.0) or failed (0.0).

Sources: [minimal_task_runner.py:116](), [docs/tasks_guide.md:67-158]()

## Troubleshooting

If you encounter issues when running your first task:

1. **Environment Not Ready**: Ensure your Android emulator is running with the `-grpc 8554` flag
2. **Task Not Found**: Verify the task name is correct and available in the registry
3. **Agent Fails to Complete Task**: Try increasing the number of steps by modifying the code or try a different task
4. **Task Validation Fails**: Check if the environment is properly set up for the specific task

If you encounter a protobuf version compatibility error, install a specific protobuf version as mentioned in the README:

```bash
pip install protobuf==5.29.0
```

Sources: [README.md:91-107]()

## Next Steps

After successfully running your first task, you may want to:

1. Try different tasks to understand the variety of capabilities
2. Run a complete evaluation suite (see [Running Evaluation Suites](#7))
3. Create your own agent (see [Creating Custom Agents](#4.3))
4. Create your own tasks (see [Task Creation](#5))

Sources: [README.md:122-139]()

---

# Page: Docker Container Setup

# Docker Container Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [docker_setup/entrypoint.sh](docker_setup/entrypoint.sh)
- [docker_setup/start_emu_headless.sh](docker_setup/start_emu_headless.sh)

</details>



This document covers AndroidWorld's Docker containerization system, which provides a consistent, reproducible environment for running Android emulators and executing tasks. The Docker setup enables headless emulator execution with automated configuration and network accessibility.

For information about running individual tasks outside of Docker, see [Running Your First Task](#1.2). For comprehensive evaluation suite execution, see [Running Evaluation Suites](#7).

## Container Architecture

AndroidWorld uses a multi-layered Docker container built on `openjdk:18-jdk-slim` that combines Android SDK tools, Python runtime, and emulator configuration into a single deployable unit.

### Docker Container Components

```mermaid
graph TB
    subgraph "Docker Container"
        subgraph "Base Layer"
            JavaJDK["openjdk:18-jdk-slim<br/>Base Image"]
            SystemDeps["System Dependencies<br/>curl, wget, unzip, libdrm-dev"]
        end
        
        subgraph "Android SDK Layer"
            AndroidSDK["Android SDK Root<br/>/opt/android"]
            CmdLineTools["Command Line Tools<br/>cmdline-tools-linux-11076708"]
            SDKManager["SDK Manager<br/>sdkmanager"]
            PlatformTools["Platform Tools<br/>adb, fastboot"]
            Emulator["Emulator Binary<br/>emulator"]
            BuildTools["Build Tools<br/>33.0.0"]
        end
        
        subgraph "Emulator Configuration"
            AVDManager["AVD Manager<br/>avdmanager"]
            PixelAVD["Pixel_6_API_33<br/>AVD Instance"]
            SystemImages["System Images<br/>android-33;google_apis;x86_64"]
        end
        
        subgraph "Python Environment"
            Python311["Python 3.11<br/>Built from Source"]
            UVManager["UV Package Manager<br/>/root/.local/bin/uv"]
            AndroidWorldPkg["AndroidWorld Package<br/>Installed via uv"]
        end
        
        subgraph "Startup Scripts"
            EntryPoint["entrypoint.sh<br/>Container Entry Point"]
            StartEmu["start_emu_headless.sh<br/>Emulator Launcher"]
            AndroidServer["android_server<br/>gRPC Server"]
        end
    end
    
    JavaJDK --> SystemDeps
    SystemDeps --> AndroidSDK
    AndroidSDK --> CmdLineTools
    CmdLineTools --> SDKManager
    SDKManager --> PlatformTools
    SDKManager --> Emulator
    SDKManager --> BuildTools
    SDKManager --> SystemImages
    AVDManager --> PixelAVD
    SystemImages --> PixelAVD
    
    SystemDeps --> Python311
    Python311 --> UVManager
    UVManager --> AndroidWorldPkg
    
    EntryPoint --> StartEmu
    StartEmu --> AndroidServer
    
    PixelAVD --> StartEmu
    PlatformTools --> StartEmu
```

Sources: [Dockerfile:1-108](), [docker_setup/entrypoint.sh:1-8]()

### Environment Configuration

The container configures several critical environment variables and paths for Android development:

| Variable | Value | Purpose |
|----------|--------|---------|
| `ANDROID_SDK_ROOT` | `/opt/android` | Root directory for Android SDK |
| `EMULATOR_NAME` | `Pixel_6_API_33` | Default emulator instance name |
| `DEVICE_NAME` | `pixel_6` | Android device profile |
| `DOCKER` | `true` | Flag indicating Docker environment |

The `PATH` environment variable is extended to include all Android SDK tools: [Dockerfile:34]()

Sources: [Dockerfile:33-35](), [Dockerfile:53-56]()

## Emulator Configuration and Startup

### AVD Creation and Specification

The Docker image creates a pre-configured Android Virtual Device (AVD) with specific characteristics:

```mermaid
graph LR
    subgraph "AVD Configuration"
        AVDManager["avdmanager"]
        DeviceProfile["Device: pixel_6"]
        SystemImage["Package: system-images;android-33;google_apis;x86_64"]
        AVDInstance["AVD: Pixel_6_API_33"]
    end
    
    subgraph "Emulator Arguments"
        NoWindow["-no-window"]
        NoSnapshot["-no-snapshot"]
        NoBootAnim["-no-boot-anim"]
        Memory["-memory 2048"]
        GRPC["-grpc 8554"]
        GPUConfig["GPU Configuration<br/>Platform-dependent"]
        HWAccel["Hardware Acceleration<br/>Auto-detected"]
    end
    
    AVDManager --> DeviceProfile
    AVDManager --> SystemImage
    DeviceProfile --> AVDInstance
    SystemImage --> AVDInstance
    
    AVDInstance --> NoWindow
    AVDInstance --> NoSnapshot
    AVDInstance --> NoBootAnim
    AVDInstance --> Memory
    AVDInstance --> GRPC
    AVDInstance --> GPUConfig
    AVDInstance --> HWAccel
```

Sources: [Dockerfile:53-57](), [docker_setup/start_emu_headless.sh:42-51]()

### Hardware Acceleration Detection

The startup script includes intelligent hardware acceleration detection to optimize emulator performance across different host platforms:

```mermaid
flowchart TD
    Start["check_hardware_acceleration()"] --> OverrideCheck["HW_ACCEL_OVERRIDE set?"]
    OverrideCheck -->|Yes| UseOverride["Use Override Value"]
    OverrideCheck -->|No| PlatformCheck["Check Platform"]
    
    PlatformCheck --> MacOS["macOS: sysctl vmx/svm"]
    PlatformCheck --> Linux["Linux: /proc/cpuinfo vmx/svm"]
    
    MacOS --> MacAccelCheck["HW_ACCEL_SUPPORT count"]
    Linux --> LinuxAccelCheck["HW_ACCEL_SUPPORT count"]
    
    MacAccelCheck --> AccelDecision["Acceleration Available?"]
    LinuxAccelCheck --> AccelDecision
    
    AccelDecision -->|Yes| AccelOn["-accel on"]
    AccelDecision -->|No| AccelOff["-accel off<br/>+ Warning"]
    
    UseOverride --> LaunchEmulator["launch_emulator()"]
    AccelOn --> LaunchEmulator
    AccelOff --> LaunchEmulator
```

Sources: [docker_setup/start_emu_headless.sh:14-35]()

## Container Startup Process

### Startup Script Flow

The container follows a sequential startup process that ensures the emulator is fully ready before proceeding:

```mermaid
sequenceDiagram
    participant Entry as "entrypoint.sh"
    participant StartScript as "start_emu_headless.sh"
    participant Emulator as "Android Emulator"
    participant ADB as "ADB"
    participant Server as "android_server"
    
    Entry->>StartScript: Execute startup script
    StartScript->>StartScript: check_hardware_acceleration()
    StartScript->>ADB: Kill existing emulators
    StartScript->>Emulator: Launch with gRPC on 8554
    StartScript->>StartScript: check_emulator_status()
    
    loop Boot Status Check
        StartScript->>ADB: getprop sys.boot_completed
        ADB-->>StartScript: Boot status response
        alt Boot Complete
            StartScript->>StartScript: Break loop
        else Timeout Exceeded
            StartScript->>StartScript: Exit with error
        end
    end
    
    StartScript->>ADB: Disable animations
    StartScript->>ADB: Set hidden API policy
    StartScript-->>Entry: Startup complete
    Entry->>ADB: adb root
    Entry->>Server: Start android_server module
```

Sources: [docker_setup/entrypoint.sh:1-8](), [docker_setup/start_emu_headless.sh:104-117]()

### Boot Status Monitoring

The startup script implements robust boot monitoring with configurable timeout and visual feedback:

```mermaid
graph TB
    subgraph "Boot Status Check Loop"
        CheckStart["check_emulator_status()"]
        GetProp["adb shell getprop sys.boot_completed"]
        ResultCheck["Check Result"]
        
        ResultCheck --> BootComplete["Result == '1'<br/>Emulator Ready"]
        ResultCheck --> PartialBoot["Result == ''<br/>Partially Booted"]
        ResultCheck --> ErrorState["Other Result<br/>Error State"]
        
        BootComplete --> Success["Return 0<br/>Setup animations & policy"]
        PartialBoot --> TimeoutCheck["Check Timeout"]
        ErrorState --> TimeoutCheck
        
        TimeoutCheck --> Timeout["Exceeded EMULATOR_TIMEOUT<br/>Default: 300s"]
        TimeoutCheck --> Continue["Continue Loop<br/>Sleep 4s"]
        
        Timeout --> Failure["Return 1<br/>Exit"]
        Continue --> GetProp
    end
    
    CheckStart --> GetProp
```

The script provides visual feedback using a spinner animation and colored output for different states. Sources: [docker_setup/start_emu_headless.sh:60-91]()

### Post-Boot Configuration

After successful emulator boot, the script applies performance optimizations:

| Configuration | ADB Command | Purpose |
|---------------|-------------|---------|
| Window Animations | `settings put global window_animation_scale 0.0` | Disable for faster UI |
| Transition Animations | `settings put global transition_animation_scale 0.0` | Reduce visual delays |
| Animator Duration | `settings put global animator_duration_scale 0.0` | Speed up animations |
| Hidden API Policy | `settings put global hidden_api_policy 1` | Enable API access |

Sources: [docker_setup/start_emu_headless.sh:94-102]()

## Network Configuration and gRPC Server

The container exposes the Android emulator through a gRPC interface on port 8554, enabling remote control and automation capabilities:

```mermaid
graph LR
    subgraph "Container Network"
        EmulatorProcess["Emulator Process<br/>-grpc 8554"]
        GRPCEndpoint["gRPC Endpoint<br/>localhost:8554"]
        AndroidServer["android_server Module<br/>Python gRPC Server"]
    end
    
    subgraph "External Access"
        HostPort["Host Port 8554<br/>Docker Port Mapping"]
        Client["AndroidWorld Client<br/>Remote Control"]
    end
    
    EmulatorProcess --> GRPCEndpoint
    GRPCEndpoint --> AndroidServer
    AndroidServer --> HostPort
    HostPort --> Client
```

The gRPC server enables programmatic control of the emulator from external AndroidWorld instances, supporting distributed testing and cloud deployment scenarios.

Sources: [docker_setup/start_emu_headless.sh:43](), [docker_setup/entrypoint.sh:7]()

## Platform-Specific GPU Configuration

The startup script handles GPU acceleration differently based on the host operating system to ensure compatibility:

| Platform | GPU Configuration | Reasoning |
|----------|-------------------|-----------|
| Linux | `-gpu off` | Disable GPU for headless operation |
| macOS/Darwin | `-gpu swiftshader_indirect` | Use software rendering |

This configuration ensures the emulator runs reliably in containerized environments without requiring GPU passthrough.

Sources: [docker_setup/start_emu_headless.sh:44-51]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/constants.py](android_world/constants.py)
- [android_world/suite_utils.py](android_world/suite_utils.py)
- [android_world/suite_utils_test.py](android_world/suite_utils_test.py)
- [android_world/task_evals/miniwob/miniwob_base.py](android_world/task_evals/miniwob/miniwob_base.py)
- [android_world/task_evals/single/browser.py](android_world/task_evals/single/browser.py)
- [android_world/task_evals/task_eval.py](android_world/task_evals/task_eval.py)

</details>



This document provides a detailed explanation of the core architecture of Android World, focusing on the foundational components that enable agent-based task automation and evaluation on Android devices. For specific details about task implementation, see [Suite and Task Evaluation Framework](#2.1), and for information about environment implementation, see [Environment and Controller](#2.2).

## System Overview

Android World is designed as a layered architecture that enables agents to interact with an Android environment through a series of abstractions. The system consists of the following key components:

```mermaid
graph TD
    subgraph "Task Management"
        Suite["Suite\n(suite_utils.py)"]
        TaskEval["TaskEval\n(task_eval.py)"]
    end
    
    subgraph "Agent Framework"
        Agent["EnvironmentInteractingAgent"]
    end
    
    subgraph "Environment Layer"
        AsyncEnv["AsyncEnv\n(interface.py)"]
        AndroidWorldController["AndroidWorldController"]
        State["State\n(interface.py)"]
    end
    
    subgraph "Device Interaction"
        Actuation["actuation.py"]
        JSONAction["JSONAction"]
        AdbUtils["adb_utils.py"]
    end

    Suite -->|"contains"| TaskEval
    Agent -->|"interacts with"| AsyncEnv
    AsyncEnv -->|"uses"| AndroidWorldController
    AsyncEnv -->|"returns"| State
    Agent -->|"creates"| JSONAction
    JSONAction -->|"executed by"| Actuation
    Actuation -->|"uses"| AdbUtils
    TaskEval -->|"validates using"| AsyncEnv
```

The architecture follows a clear separation of concerns:
- **Task Management**: Defines tasks and evaluation criteria
- **Agent Framework**: Implements autonomous agents that interact with the environment
- **Environment Layer**: Provides an abstraction over the Android device
- **Device Interaction**: Handles the low-level interaction with the Android device

Sources: [android_world/suite_utils.py:47-70](), [android_world/task_evals/task_eval.py:28-184](), [android_world/env/interface.py:73-197]()

## Task Evaluation System

The task evaluation system is built around two main components: the `Suite` class and the `TaskEval` class.

```mermaid
classDiagram
    class Suite {
        +dict[str, list[TaskEval]] tasks
        +str suite_family
        +create_suite()
        +run()
    }
    
    class TaskEval {
        <<abstract>>
        +str template
        +dict params
        +bool initialized
        +float complexity
        +tuple app_names
        +str goal
        +initialize_task(env)
        +is_successful(env): float
        +tear_down(env)
        +generate_random_params(): dict
    }
    
    Suite "1" --* "many" TaskEval : contains
```

### Suite

The `Suite` class (defined in [android_world/suite_utils.py:47-70]()) is a dictionary that maps task names to lists of `TaskEval` instances. Each key represents a task type, and the corresponding value is a list of task instances with different parameter initializations.

The main function for running a suite is `run` ([android_world/suite_utils.py:417-482]()), which:
1. Executes each task in the suite with the provided agent
2. Collects and processes the results
3. Supports checkpointing to resume interrupted runs

### TaskEval

The `TaskEval` class (defined in [android_world/task_evals/task_eval.py:28-184]()) is an abstract base class that defines the interface for tasks and their evaluation. Key components include:

- **Template and Parameters**: Each task has a template string and parameters that define the specific instance of the task
- **Goal**: The natural language description of the task goal, constructed from the template and parameters
- **Initialization and Teardown**: Methods to set up and clean up the task environment
- **Success Evaluation**: Logic to determine if the task has been successfully completed

Sources: [android_world/suite_utils.py:47-70](), [android_world/task_evals/task_eval.py:28-184]()

## Environment Interface

The environment interface provides an abstraction over the Android device, enabling agents to interact with it in a structured way.

```mermaid
classDiagram
    class AsyncEnv {
        <<abstract>>
        +controller: AndroidWorldController
        +interaction_cache: str
        +reset(go_home: bool): State
        +get_state(wait_to_stabilize: bool): State
        +execute_action(action: JSONAction)
        +foreground_activity_name: str
        +device_screen_size: tuple[int, int]
        +logical_screen_size: tuple[int, int]
        +close()
    }
    
    class AsyncAndroidEnv {
        +controller: AndroidWorldController
        +interaction_cache: str
        +reset(go_home: bool): State
        +get_state(wait_to_stabilize: bool): State
        +_get_stable_state(): State
        +execute_action(action: JSONAction)
        +display_message(message: str, header: str)
        +ask_question(question: str, timeout_seconds: float): str
    }
    
    class State {
        +pixels: np.ndarray
        +forest: Any
        +ui_elements: list[UIElement]
        +auxiliaries: dict[str, Any]
        +create_and_infer_elements(): State
    }
    
    AsyncEnv <|-- AsyncAndroidEnv : implements
    AsyncAndroidEnv --> State : returns
```

### AsyncEnv

The `AsyncEnv` interface (defined in [android_world/env/interface.py:73-197]()) is an abstract base class that defines the interface for interacting with a real-time Android device. Key methods include:

- **reset**: Resets the environment and optionally navigates to the home screen
- **get_state**: Gets the current state of the environment (screenshot, UI tree)
- **execute_action**: Executes an action on the environment

### State Representation

The `State` class (defined in [android_world/env/interface.py:42-70]()) represents the state of the Android environment, including:

- **pixels**: RGB array of the current screen
- **forest**: Raw UI forest from the accessibility tree
- **ui_elements**: Processed UI elements extracted from the forest
- **auxiliaries**: Additional information about the state

Sources: [android_world/env/interface.py:42-70](), [android_world/env/interface.py:73-197]()

## Task Execution Flow

The following diagram illustrates the task execution flow:

```mermaid
sequenceDiagram
    participant Runner as "run.py"
    participant Suite as "Suite"
    participant Agent as "Agent"
    participant TaskEval as "TaskEval"
    participant AsyncEnv as "AsyncEnv"
    participant Device as "Android Device"
    
    Runner->>Suite: run(suite, agent)
    activate Suite
    
    loop For each task in suite
        Suite->>TaskEval: initialize_task(env)
        activate TaskEval
        TaskEval->>AsyncEnv: Close Apps
        AsyncEnv->>Device: ADB Commands
        
        TaskEval-->>Suite: Task Initialized
        deactivate TaskEval
        
        Suite->>Agent: run_episode(task)
        activate Agent
        
        loop Until success or max steps
            Agent->>AsyncEnv: get_state()
            AsyncEnv->>Device: Screenshot & UI Tree
            AsyncEnv-->>Agent: State
            
            Agent->>Agent: Process State & Decide Action
            Agent->>AsyncEnv: execute_action(action)
            AsyncEnv->>Device: Execute ADB Command
        end
        
        Agent-->>Suite: Episode Result
        deactivate Agent
        
        Suite->>TaskEval: is_successful(env)
        activate TaskEval
        TaskEval->>AsyncEnv: Check Success Criteria
        AsyncEnv->>Device: Check State
        AsyncEnv-->>TaskEval: Current State
        TaskEval-->>Suite: Success Score (0.0-1.0)
        deactivate TaskEval
        
        Suite->>TaskEval: tear_down(env)
        activate TaskEval
        TaskEval->>AsyncEnv: Clean Up Environment
        AsyncEnv->>Device: Reset Apps
        TaskEval-->>Suite: Task Torn Down
        deactivate TaskEval
    end
    
    Suite-->>Runner: Task Results
    deactivate Suite
```

The key steps in the execution flow are:

1. **Task Initialization**: The task sets up the environment as needed
2. **Agent Execution**: The agent interacts with the environment to achieve the task goal
3. **Success Evaluation**: The task evaluates whether the goal has been achieved
4. **Teardown**: The task cleans up the environment for the next task

Sources: [android_world/suite_utils.py:417-482](), [android_world/suite_utils.py:217-284](), [android_world/task_evals/task_eval.py:136-184]()

## Action System

Actions in Android World are represented by the `JSONAction` class, which provides a high-level abstraction over the low-level ADB commands used to interact with the Android device.

```mermaid
graph TD
    subgraph "Agent Layer"
        Agent["Agent"]
    end
    
    subgraph "Action Layer"
        JSONAction["JSONAction"]
        subgraph "Action Types"
            ClickAction["CLICK"]
            TypeAction["TYPE"]
            SwipeAction["SWIPE"]
            ScrollAction["SCROLL"]
            LongPressAction["LONG_PRESS"]
            StatusAction["STATUS"]
            AnswerAction["ANSWER"]
        end
    end
    
    subgraph "Execution Layer"
        Actuation["execute_adb_action()"]
        AdbUtils["adb_utils.py"]
    end
    
    subgraph "Device Layer"
        Device["Android Device"]
    end
    
    Agent -->|"creates"| JSONAction
    JSONAction -->|"can be"| ClickAction
    JSONAction -->|"can be"| TypeAction
    JSONAction -->|"can be"| SwipeAction
    JSONAction -->|"can be"| ScrollAction
    JSONAction -->|"can be"| LongPressAction
    JSONAction -->|"can be"| StatusAction
    JSONAction -->|"can be"| AnswerAction
    
    JSONAction -->|"executed via"| Actuation
    Actuation -->|"uses"| AdbUtils
    AdbUtils -->|"commands"| Device
```

When an agent decides to perform an action, it creates a `JSONAction` object specifying the action type and parameters. The action is then executed by the environment, which translates it into ADB commands that interact with the Android device.

Sources: [android_world/env/interface.py:297-312]()

## Task Complexity and Step Budgeting

Android World dynamically allocates step budgets for tasks based on their complexity:

```mermaid
graph LR
    subgraph "Task Complexity"
        Complexity["TaskEval.complexity\nproperty"]
    end
    
    subgraph "Step Budget Allocation"
        AllocateStepBudget["_allocate_step_budget()"]
    end
    
    subgraph "Episode Running"
        RunEpisode["run_episode()"]
        MaxSteps["max_n_steps"]
    end
    
    Complexity -->|"used by"| AllocateStepBudget
    AllocateStepBudget -->|"determines"| MaxSteps
    MaxSteps -->|"constrains"| RunEpisode
```

The complexity property of a task determines how many steps an agent is allowed to use to complete the task. The step budget is calculated as `10 * complexity`.

Sources: [android_world/suite_utils.py:485-496](), [android_world/suite_utils.py:447-460]()

## MiniWoB: An Example Task Type

Android World supports various task types, with MiniWoB (Mini World of Bits) serving as a good example:

```mermaid
classDiagram
    class TaskEval {
        <<abstract>>
        +initialize_task(env)
        +is_successful(env): float
        +tear_down(env)
    }
    
    class MiniWoBTask {
        +app_names = ("com.google.androidenv.miniwob",)
        +complexity = 3
        +initialize_task(env)
        +is_successful(env): float
    }
    
    TaskEval <|-- MiniWoBTask : extends
```

MiniWoB tasks are web-based tasks running in an Android app. They showcase how Android World can be extended to support different types of tasks.

Sources: [android_world/task_evals/miniwob/miniwob_base.py:67-141]()

## Bringing It All Together

The Android World system enables autonomous agents to interact with Android devices to complete a wide variety of tasks. The architecture's layered design provides clean separation of concerns, making it extensible and maintainable.

Key benefits of this architecture include:
- **Standardized Evaluation**: A common framework for evaluating agent performance
- **Environment Abstraction**: A clean interface to the Android environment
- **Extensibility**: Easy addition of new task types and agent implementations
- **Robustness**: Checkpointing and error handling for long-running evaluations

Sources: [android_world/suite_utils.py:416-482](), [android_world/task_evals/task_eval.py:28-184](), [android_world/env/interface.py:73-197]()

---

# Page: Suite and Task Evaluation Framework

# Suite and Task Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/constants.py](android_world/constants.py)
- [android_world/suite_utils.py](android_world/suite_utils.py)
- [android_world/suite_utils_test.py](android_world/suite_utils_test.py)
- [android_world/task_evals/miniwob/miniwob_base.py](android_world/task_evals/miniwob/miniwob_base.py)
- [android_world/task_evals/single/browser.py](android_world/task_evals/single/browser.py)
- [android_world/task_evals/task_eval.py](android_world/task_evals/task_eval.py)

</details>



This document covers the task orchestration system that manages collections of evaluation tasks, defines the base evaluation interface, and handles the complete lifecycle from task creation through execution and result processing. This framework serves as the foundation for running systematic evaluations of AI agents across AndroidWorld's 116 tasks spanning 20 applications.

For information about individual task implementations and validation patterns, see [Task Development and Validation](#5). For details about running complete evaluation suites, see [Running Evaluation Suites](#7).

## Suite Creation and Organization

The `Suite` class serves as a structured container for organizing multiple task instances. A Suite is essentially a dictionary mapping task names to lists of instantiated `TaskEval` objects, where each task can have multiple parameter combinations.

```mermaid
graph TD
    subgraph "Suite Structure"
        Suite["Suite(dict)"]
        TaskName1["'BrowserMaze'"]
        TaskName2["'MessagesTask'"]
        TaskName3["'ContactsTask'"]
        
        Instance1a["BrowserMaze(params_1)"]
        Instance1b["BrowserMaze(params_2)"]
        Instance2a["MessagesTask(params_1)"]
        Instance3a["ContactsTask(params_1)"]
        Instance3b["ContactsTask(params_2)"]
        Instance3c["ContactsTask(params_3)"]
    end
    
    Suite --> TaskName1
    Suite --> TaskName2  
    Suite --> TaskName3
    
    TaskName1 --> Instance1a
    TaskName1 --> Instance1b
    TaskName2 --> Instance2a
    TaskName3 --> Instance3a
    TaskName3 --> Instance3b
    TaskName3 --> Instance3c
```

**Sources:** [android_world/suite_utils.py:47-73]()

The `create_suite` function generates these collections by instantiating tasks with different parameter combinations. It supports deterministic reproduction through seeding and can filter to specific task subsets:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `task_registry` | Maps task names to TaskEval classes | `{'BrowserMaze': BrowserMaze, 'MessagesTask': MessagesTask}` |
| `n_task_combinations` | Number of instances per task | `3` creates 3 parameter variations |
| `seed` | Deterministic parameter generation | `42` ensures reproducible results |
| `tasks` | Filter to specific task names | `['BrowserMaze', 'MessagesTask']` |
| `use_identical_params` | Same parameters across instances | `True` for debugging consistency |

**Sources:** [android_world/suite_utils.py:106-173]()

## TaskEval Base Class and Interface

The `TaskEval` abstract base class defines the standard interface for all evaluation tasks. Each task implementation must provide specific properties and implement core lifecycle methods:

```mermaid
classDiagram
    class TaskEval {
        <<abstract>>
        +template: str
        +device_time: datetime
        +start_on_home_screen: bool
        +complexity: float*
        +app_names: tuple[str, ...]*
        +schema: dict[str, Any]*
        +params: dict[str, Any]
        +goal: str
        +name: str
        +generate_random_params()* dict[str, Any]
        +initialize_task(env: AsyncEnv): None
        +is_successful(env: AsyncEnv): float*
        +tear_down(env: AsyncEnv): None
    }
    
    class BrowserTask {
        +complexity: 2
        +app_names: ['chrome']
        +template: str
        +HTML: str
        +initialize_task(env): None
        +is_successful(env): float
    }
    
    class MiniWoBTask {
        +complexity: 3
        +app_names: ['com.google.androidenv.miniwob']
        +start_on_home_screen: False
        +initialize_task(env): None
        +is_successful(env): float
    }
    
    TaskEval <|-- BrowserTask
    TaskEval <|-- MiniWoBTask
```

**Sources:** [android_world/task_evals/task_eval.py:30-191](), [android_world/task_evals/single/browser.py:29-114](), [android_world/task_evals/miniwob/miniwob_base.py:67-142]()

### Task Properties and Configuration

Each task defines its requirements and behavior through key properties:

- **`complexity`**: Determines step budget allocation (complexity × 10 = max steps)
- **`app_names`**: Applications that will be reset during task initialization
- **`schema`**: JSON Schema validation for task parameters
- **`template`**: Natural language template with parameter placeholders
- **`goal`**: Formatted template with actual parameter values

**Sources:** [android_world/task_evals/task_eval.py:51-110]()

### Task Lifecycle Methods

The evaluation lifecycle follows a strict sequence:

1. **`initialize_task(env)`**: Sets up device state, clears caches, initializes apps, and prepares task-specific conditions
2. **Agent Execution**: External agent attempts to complete the task
3. **`is_successful(env)`**: Evaluates whether the task was completed correctly (returns 0.0-1.0)
4. **`tear_down(env)`**: Restores app states and cleans up temporary changes

**Sources:** [android_world/task_evals/task_eval.py:142-191]()

## Task Execution Flow

The `_run_task` function orchestrates individual task execution, handling the complete lifecycle from initialization through evaluation:

```mermaid
flowchart TD
    Start["_run_task(task, run_episode, env, demo_mode)"] --> InitTask["task.initialize_task(env)"]
    InitTask --> LogGoal["_log_and_print('Running task %s with goal %s')"]
    LogGoal --> RunAgent["run_episode(task)"]
    RunAgent --> EvalSuccess["task.is_successful(env)"]
    EvalSuccess --> CheckDemo{"demo_mode?"}
    CheckDemo -->|Yes| DisplayOverlay["_display_success_overlay(env, success)"]
    CheckDemo -->|No| CreateResult["Create episode result dict"]
    DisplayOverlay --> CreateResult
    CreateResult --> TearDown["task.tear_down(env)"]
    TearDown --> Return["Return episode result"]
    
    subgraph "Error Handling"
        InitTask -.->|Exception| ErrorLog["Log exception and traceback"]
        RunAgent -.->|Exception| ErrorLog
        EvalSuccess -.->|Exception| ErrorLog
        ErrorLog --> FailedResult["_create_failed_result()"]
        FailedResult --> Return
    end
    
    subgraph "Episode Result Structure"
        ResultDict["Episode Result"] --> Goal["goal: task.goal"]
        ResultDict --> Template["task_template: task.name"]
        ResultDict --> Success["is_successful: 0.0 or 1.0"]
        ResultDict --> Runtime["run_time: execution_time"]
        ResultDict --> Length["episode_length: num_steps"]
        ResultDict --> EpisodeData["episode_data: step_data"]
        ResultDict --> AuxData["aux_data: task_specific_data"]
    end
```

**Sources:** [android_world/suite_utils.py:223-290]()

The execution integrates with the `episode_runner` module to handle agent interaction, applying dynamic step budgets based on task complexity through `_allocate_step_budget`:

**Sources:** [android_world/suite_utils.py:491-503]()

## Parameter Generation and Determinism

Task parameter generation supports both random variation and deterministic reproduction. The seeding mechanism ensures consistent results across evaluation runs:

```mermaid
graph TD
    subgraph "Parameter Generation Flow"
        CreateSuite["create_suite(registry, n_combinations, seed)"] --> CheckSeed{"seed provided?"}
        CheckSeed -->|Yes| GenInstanceSeed["_get_instance_seed(name, i)"]
        CheckSeed -->|No| NoSeed["instance_seed = None"]
        
        GenInstanceSeed --> HashSeed["SHA256 hash of 'seed_name_i'"]
        HashSeed --> InstantiateTask["_instantiate_task(task_type, seed=instance_seed)"]
        NoSeed --> InstantiateTask
        
        InstantiateTask --> SetRandomSeed["random.seed(instance_seed)"]
        SetRandomSeed --> GenParams["task.generate_random_params()"]
        GenParams --> CreateInstance["task(params)"]
    end
    
    subgraph "Identical Parameters Mode"
        UseIdentical{"use_identical_params?"} -->|True| FixedSeed["Use seed for instance 0"]
        UseIdentical -->|False| UniqueSeed["Use unique seed per instance"]
        FixedSeed --> InstantiateTask
        UniqueSeed --> InstantiateTask
    end
```

**Sources:** [android_world/suite_utils.py:78-104](), [android_world/suite_utils.py:149-173]()

## Task Suite Execution and Checkpointing

The `_run_task_suite` function manages execution across entire suites, supporting checkpointing and resumption capabilities:

```mermaid
flowchart TD
    RunSuite["_run_task_suite(suite, run_episode, env, checkpointer)"] --> LoadCheckpoint["checkpointer.load(metadata_fields)"]
    LoadCheckpoint --> ParseCompleted["_get_task_info(episodes)"]
    ParseCompleted --> IterateTasks["For each task in suite"]
    
    IterateTasks --> IterateInstances["For each instance of task"]
    IterateInstances --> CheckCompleted{"Instance in completed_tasks?"}
    CheckCompleted -->|Yes| SkipInstance["Skip already processed"]
    CheckCompleted -->|No| RunTask["_run_task(instance, run_episode, env)"]
    
    RunTask --> SaveEpisode["checkpointer.save_episodes([episode], instance_name)"]
    SaveEpisode --> ProcessResults["process_episodes_fn(episodes_metadata)"]
    ProcessResults --> NextInstance["Next instance"]
    
    SkipInstance --> NextInstance
    NextInstance --> MoreInstances{"More instances?"}
    MoreInstances -->|Yes| IterateInstances
    MoreInstances -->|No| NextTask["Next task"]
    
    NextTask --> MoreTasks{"More tasks?"}
    MoreTasks -->|Yes| IterateTasks
    MoreTasks -->|No| ReturnResults["Return episodes_metadata"]
```

**Sources:** [android_world/suite_utils.py:319-421]()

Instance naming follows the pattern `{task_name}{INSTANCE_SEPARATOR}{instance_index}`, enabling precise checkpointing granularity. The system tracks both completed and failed executions, allowing resumption from any point in a large evaluation run.

**Sources:** [android_world/suite_utils.py:375-390]()

## Result Processing and Analysis

The `process_episodes` function aggregates results across task instances, computing success rates, execution statistics, and performance metrics:

| Metric | Description | Source Field |
|--------|-------------|--------------|
| `num_complete_trials` | Successfully executed instances | `count(is_successful)` |
| `mean_success_rate` | Average success across instances | `mean(is_successful)` |
| `mean_episode_length` | Average steps per episode | `mean(episode_length)` |
| `total_runtime_s` | Total execution time | `sum(run_time)` |
| `num_fail_trials` | Instances with exceptions | `count(exception_info != null)` |

The processing integrates task metadata from `task_metadata.json`, enabling analysis by difficulty level and tag categories:

**Sources:** [android_world/suite_utils.py:622-728]()

```mermaid
graph LR
    Episodes["List[Episode Results]"] --> GroupBy["Group by task_template"]
    GroupBy --> Aggregate["Compute metrics per task"]
    Aggregate --> Metadata["Merge with task_metadata.json"]
    Metadata --> TagAnalysis["_print_results_by_tag()"]
    TagAnalysis --> Summary["Print summary with averages"]
```

**Sources:** [android_world/suite_utils.py:589-599](), [android_world/suite_utils.py:601-620]()

---

# Page: Environment and Device Control

# Environment and Device Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/env/android_world_controller.py](android_world/env/android_world_controller.py)
- [android_world/env/env_launcher.py](android_world/env/env_launcher.py)
- [android_world/env/env_launcher_test.py](android_world/env/env_launcher_test.py)
- [android_world/env/interface.py](android_world/env/interface.py)
- [android_world/env/interface_test.py](android_world/env/interface_test.py)

</details>



This document covers the core environment interface and device control systems in AndroidWorld. These components manage the connection to Android devices/emulators, provide state observation capabilities, and enable device interaction through a unified interface. 

For information about UI element processing and representation, see [UI Representation and State Management](#2.3). For details about ADB command utilities, see [ADB Utilities and Commands](#3.1). For action execution specifics, see [JSON Actions and Actuation System](#3.2).

## Environment Launch and Setup

The environment launching system provides a standardized way to connect to Android devices and configure them for task execution. The primary entry point is through `env_launcher.load_and_setup_env()`, which handles the complete initialization process.

```mermaid
flowchart TD
    A["load_and_setup_env()"] --> B["_get_env()"]
    B --> C["get_controller()"]
    C --> D["AndroidWorldController"]
    
    A --> E["setup_env()"]
    E --> F["_increase_file_descriptor_limit()"]
    E --> G["setup.setup_apps()"]
    E --> H["datetime_utils.setup_datetime()"]
    
    D --> I["apply_a11y_forwarder_app_wrapper()"]
    I --> J["A11yGrpcWrapper"]
    
    C --> K["config_classes.AndroidEnvConfig"]
    K --> L["loader.load()"]
    L --> M["AndroidEnvInterface"]
    
    style A fill:#f9f9f9
    style D fill:#e1f5fe
    style J fill:#fff3e0
```

**Environment Launch Process**

Sources: [android_world/env/env_launcher.py:96-127]()

The `load_and_setup_env()` function coordinates several initialization steps:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `console_port` | ADB console port for device connection | 5554 |
| `emulator_setup` | Whether to install and configure apps | False |
| `freeze_datetime` | Fix datetime to October 2023 for consistency | True |
| `adb_path` | Path to ADB binary | `~/Android/Sdk/platform-tools/adb` |
| `grpc_port` | gRPC port for accessibility service | 8554 |

The system supports API level 33 (Android 13) on Pixel 6 emulators as the primary tested configuration.

Sources: [android_world/env/env_launcher.py:26-29]()

## AndroidWorldController Architecture

The `AndroidWorldController` serves as the central interface for device control, wrapping the underlying AndroidEnv with additional capabilities for accessibility tree processing and device state management.

```mermaid
graph TB
    subgraph "Controller Layer"
        AWC["AndroidWorldController"]
        AWC --> PROP1["device_screen_size"]
        AWC --> PROP2["logical_screen_size"] 
        AWC --> METHOD1["get_a11y_forest()"]
        AWC --> METHOD2["get_ui_elements()"]
        AWC --> METHOD3["push_file()"]
        AWC --> METHOD4["pull_file()"]
    end
    
    subgraph "Wrapper Layer"
        A11Y["A11yGrpcWrapper"]
        BASE["BaseWrapper"]
        AWC --> A11Y
        AWC --> BASE
    end
    
    subgraph "AndroidEnv Layer"
        AE["AndroidEnvInterface"]
        A11Y --> AE
    end
    
    subgraph "Device Layer"
        EMU["Android Emulator"]
        GRPC["gRPC :8554"]
        ADB["ADB Console :5554"]
        AE --> GRPC
        AE --> ADB
        GRPC --> EMU
        ADB --> EMU
    end
    
    style AWC fill:#e1f5fe
    style A11Y fill:#fff3e0
    style EMU fill:#f3e5f5
```

**Controller Factory and Configuration**

Sources: [android_world/env/android_world_controller.py:307-329]()

The `get_controller()` function creates an `AndroidWorldController` by:

1. Writing a default task protobuf configuration
2. Creating an `AndroidEnvConfig` with emulator and ADB settings  
3. Loading the AndroidEnv instance via `loader.load()`
4. Wrapping it with accessibility capabilities

**Accessibility Tree Management**

The controller provides two methods for UI element access based on the configured `A11yMethod`:

- `A11Y_FORWARDER_APP`: Uses gRPC accessibility service for real-time tree data
- `UIAUTOMATOR`: Falls back to `uiautomator dump` XML parsing
- `NONE`: No accessibility tree retrieval

Sources: [android_world/env/android_world_controller.py:127-138](), [android_world/env/android_world_controller.py:227-239]()

## Environment Interface and State Management

The environment interface provides an asynchronous API for real-time Android interaction through the `AsyncEnv` abstract base class and its concrete implementation `AsyncAndroidEnv`.

```mermaid
classDiagram
    class AsyncEnv {
        <<abstract>>
        +controller: AndroidWorldController
        +reset(go_home: bool) State
        +get_state(wait_to_stabilize: bool) State  
        +execute_action(action: JSONAction)
        +device_screen_size: tuple
        +logical_screen_size: tuple
        +foreground_activity_name: str
        +orientation: int
    }
    
    class AsyncAndroidEnv {
        -_controller: AndroidWorldController
        -_prior_state: State
        +interaction_cache: str
        +_get_state() State
        +_get_stable_state() State
        +execute_action(action: JSONAction)
        +display_message(message: str)
    }
    
    class State {
        +pixels: ndarray
        +forest: AndroidAccessibilityForest
        +ui_elements: list[UIElement]
        +auxiliaries: dict
        +create_and_infer_elements()
    }
    
    AsyncEnv <|-- AsyncAndroidEnv
    AsyncAndroidEnv --> State
    AsyncAndroidEnv --> AndroidWorldController
```

**State Representation**

Sources: [android_world/env/interface.py:41-71]()

The `State` dataclass encapsulates the complete environment observation:

- `pixels`: RGB screenshot array from device screen
- `forest`: Raw accessibility tree data structure  
- `ui_elements`: Processed UI elements extracted from forest
- `auxiliaries`: Additional metadata about the state

**UI Stability Detection**

Sources: [android_world/env/interface.py:243-290]()

The `_get_stable_state()` method implements UI stability checking by:

1. Taking repeated UI snapshots with configurable intervals
2. Comparing `ui_elements` across consecutive observations
3. Returning state when elements remain unchanged for threshold cycles
4. Timing out if stability is not achieved within deadline

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `stability_threshold` | Required consecutive stable checks | 3 |
| `sleep_duration` | Time between stability checks | 0.5s |
| `timeout` | Maximum wait time for stability | 6.0s |

## Device Control Operations

The environment supports various device control operations through the controller interface, enabling file system interaction and device state management.

```mermaid
flowchart LR
    subgraph "File Operations"
        PUSH["push_file()"]
        PULL["pull_file()"]
        CLEAR["file_utils.clear_directory()"]
        COPY["file_utils.copy_data_to_device()"]
    end
    
    subgraph "Device State"
        SCREEN["device_screen_size"]
        LOGICAL["logical_screen_size"] 
        ACTIVITY["foreground_activity_name"]
        ORIENT["orientation"]
    end
    
    subgraph "UI Control"
        HOME["adb_utils.press_home_button()"]
        MESSAGE["display_message()"]
        HIDE["hide_automation_ui()"]
    end
    
    PUSH --> CLEAR
    PUSH --> COPY
    PULL --> TMPDIR["file_utils.tmp_directory_from_device()"]
    
    style PUSH fill:#e8f5e8
    style PULL fill:#e8f5e8
    style MESSAGE fill:#fff3e0
```

**File System Operations**

Sources: [android_world/env/android_world_controller.py:256-292]()

The controller provides managed file operations:

- `push_file()`: Transfers local files to device storage, with automatic cleanup of existing database files (.db, .db-wal, .db-shm)
- `pull_file()`: Creates temporary local copies of device files using context managers for automatic cleanup

**Device Property Access**

Sources: [android_world/env/interface.py:342-361]()

Key device properties are exposed through the interface:

- `device_screen_size`: Physical display dimensions in pixels
- `logical_screen_size`: Current logical dimensions (affected by orientation/resolution)
- `foreground_activity_name`: Currently active application activity
- `orientation`: Device orientation (0=portrait, 1=landscape, 2=reverse portrait, 3=reverse landscape)

## State Observation and UI Element Processing

The environment provides multiple observation mechanisms for capturing device state and processing UI information for agent consumption.

```mermaid
sequenceDiagram
    participant Agent
    participant AsyncAndroidEnv
    participant AndroidWorldController
    participant A11yGrpcWrapper
    participant Device
    
    Agent->>AsyncAndroidEnv: get_state(wait_to_stabilize=True)
    AsyncAndroidEnv->>AsyncAndroidEnv: _get_stable_state()
    
    loop Stability Check
        AsyncAndroidEnv->>AndroidWorldController: step(_get_no_op_action())
        AndroidWorldController->>A11yGrpcWrapper: _process_timestep()
        A11yGrpcWrapper->>Device: gRPC accessibility request
        Device-->>A11yGrpcWrapper: AccessibilityForest + screenshot
        A11yGrpcWrapper-->>AndroidWorldController: dm_env.TimeStep
        AndroidWorldController->>AndroidWorldController: forest_to_ui_elements()
        AndroidWorldController-->>AsyncAndroidEnv: State with ui_elements
        AsyncAndroidEnv->>AsyncAndroidEnv: Compare ui_elements for stability
    end
    
    AsyncAndroidEnv-->>Agent: Stable State
```

**Observation Processing Pipeline**

Sources: [android_world/env/android_world_controller.py:241-254]()

The `_process_timestep()` method enriches observations by:

1. Retrieving accessibility forest via gRPC or uiautomator dump
2. Extracting UI elements using `representation_utils.forest_to_ui_elements()`
3. Adding both raw forest and processed elements to observation keys:
   - `OBSERVATION_KEY_FOREST`: Raw accessibility tree data
   - `OBSERVATION_KEY_UI_ELEMENTS`: Processed UI element list

**Action Execution Integration**

Sources: [android_world/env/interface.py:297-312]()

The `execute_action()` method handles different action types:

- `ANSWER`: Stores response in `interaction_cache` and displays message
- `STATUS`: No-op termination actions  
- Other actions: Delegates to `actuation.execute_adb_action()` with current UI state

Sources: [android_world/env/env_launcher.py:15-128](), [android_world/env/android_world_controller.py:15-330](), [android_world/env/interface.py:15-362]()

---

# Page: UI Representation and State Management

# UI Representation and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/agents/agent_utils.py](android_world/agents/agent_utils.py)
- [android_world/env/representation_utils.py](android_world/env/representation_utils.py)
- [android_world/env/representation_utils_test.py](android_world/env/representation_utils_test.py)
- [android_world/env/tools.py](android_world/env/tools.py)
- [android_world/utils/contacts_utils.py](android_world/utils/contacts_utils.py)

</details>



This document covers how AndroidWorld captures, processes, and represents user interface elements and device state for consumption by AI agents. The system transforms raw Android accessibility information and UI dumps into structured data that agents can understand and reason about.

For information about how agents use these representations to make decisions, see [AI Agents and Intelligence](#4). For details about the underlying device control mechanisms, see [Environment and Device Control](#2.2).

## Core UI Representation Structures

AndroidWorld uses two primary data structures to represent UI elements and their spatial properties:

### BoundingBox Class

The `BoundingBox` class provides spatial representation for UI elements with both normalized and pixel coordinates:

| Property | Type | Description |
|----------|------|-------------|
| `x_min`, `x_max` | `float \| int` | Horizontal boundaries |
| `y_min`, `y_max` | `float \| int` | Vertical boundaries |
| `center` | `tuple[float, float]` | Computed center point |
| `width`, `height` | `float \| int` | Computed dimensions |
| `area` | `float \| int` | Computed area |

### UIElement Class

The `UIElement` class encapsulates all properties of an Android UI component:

```mermaid
classDiagram
    class UIElement {
        +Optional[str] text
        +Optional[str] content_description
        +Optional[str] class_name
        +Optional[BoundingBox] bbox
        +Optional[BoundingBox] bbox_pixels
        +Optional[str] hint_text
        +Optional[bool] is_checked
        +Optional[bool] is_clickable
        +Optional[bool] is_editable
        +Optional[bool] is_enabled
        +Optional[bool] is_focused
        +Optional[bool] is_scrollable
        +Optional[bool] is_visible
        +Optional[str] package_name
        +Optional[str] resource_name
        +Optional[str] resource_id
        +Optional[dict] metadata
    }
    
    class BoundingBox {
        +float|int x_min
        +float|int x_max  
        +float|int y_min
        +float|int y_max
        +center() tuple[float, float]
        +width() float|int
        +height() float|int
        +area() float|int
    }
    
    UIElement --> BoundingBox : bbox
    UIElement --> BoundingBox : bbox_pixels
```

**Sources:** [android_world/env/representation_utils.py:23-78]()

## Accessibility Tree Processing

AndroidWorld processes Android accessibility forests to extract actionable UI elements using the `forest_to_ui_elements` function:

```mermaid
flowchart TD
    A["android_accessibility_forest_pb2.AndroidAccessibilityForest"] --> B["forest_to_ui_elements()"]
    B --> C{"Filter Criteria"}
    C --> D["Leaf Nodes"]
    C --> E["Has content_description"]  
    C --> F["is_scrollable = True"]
    D --> G["accessibility_node_to_ui_element()"]
    E --> G
    F --> G
    G --> H["_normalize_bounding_box()"]
    H --> I["List[UIElement]"]
    
    J["screen_size: tuple[int, int]"] --> H
    K["exclude_invisible_elements: bool"] --> C
```

The conversion process extracts elements that meet specific criteria:
- Leaf nodes (no child elements)
- Elements with content descriptions
- Scrollable elements

The `accessibility_node_to_ui_element` function maps accessibility node properties to `UIElement` attributes, including:
- Text content and descriptions
- Interaction capabilities (clickable, editable, focusable)
- State information (checked, enabled, visible)
- Spatial properties via bounding box normalization

**Sources:** [android_world/env/representation_utils.py:136-163](), [android_world/env/representation_utils.py:80-121]()

## XML Dump Processing

AndroidWorld also supports processing UI hierarchy XML dumps from uiautomator using `xml_dump_to_ui_elements`:

```mermaid
flowchart TD
    A["XML String from uiautomator dump"] --> B["_parse_ui_hierarchy()"]
    B --> C["ET.fromstring()"]
    C --> D["Recursive Node Parsing"]
    D --> E["Extract Attributes"]
    E --> F["Parse bounds='[x1,y1][x2,y2]'"]
    F --> G["Create BoundingBox"]
    G --> H["Create UIElement"]
    H --> I["Process Children Recursively"]
    I --> J["List[UIElement]"]
    
    K["node.attrib"] --> E
    L["bounds, text, class, etc."] --> H
```

The XML processing handles the hierarchical structure by:
1. Parsing XML into dictionary structure with `ET.fromstring`
2. Recursively processing nodes and children
3. Converting string-based bounds to `BoundingBox` objects
4. Mapping XML attributes to `UIElement` properties

**Sources:** [android_world/env/representation_utils.py:166-219]()

## Integration with Agent System

UI representations integrate with the agent system through multiple pathways:

```mermaid
graph TB
    subgraph "UI_Capture"
        A["AndroidAccessibilityForest"] 
        B["XML Dump"]
    end
    
    subgraph "Processing_Layer"
        C["forest_to_ui_elements()"]
        D["xml_dump_to_ui_elements()"]
        E["accessibility_node_to_ui_element()"]
    end
    
    subgraph "Agent_Interface"
        F["AndroidToolController"]
        G["actuation.find_and_click_element()"]
        H["BaseAgent.step()"]
    end
    
    subgraph "Action_Execution"
        I["JSONAction"]
        J["ADB Commands"]
    end
    
    A --> C
    B --> D
    C --> E
    D --> E
    E --> K["List[UIElement]"]
    K --> F
    F --> G
    G --> H
    H --> I
    I --> J
    
    L["agent_utils.extract_json()"] --> I
```

The `AndroidToolController` class provides high-level APIs that leverage UI element processing:
- `click_element(element_text)` uses `actuation.find_and_click_element`
- Actions are structured as JSON and processed by `agent_utils.extract_json`
- UI elements provide the foundation for element identification and interaction

**Sources:** [android_world/env/tools.py:35-50](), [android_world/agents/agent_utils.py:23-52]()

## State Management Workflow

The complete state management workflow encompasses capture, processing, and consumption:

```mermaid
sequenceDiagram
    participant Device as "Android Device"
    participant Controller as "AndroidWorldController"
    participant RepUtils as "representation_utils"
    participant Agent as "Agent"
    participant Tools as "AndroidToolController"
    
    Device->>Controller: "Accessibility Forest"
    Device->>Controller: "UI Dump XML"
    Controller->>RepUtils: "forest_to_ui_elements()"
    Controller->>RepUtils: "xml_dump_to_ui_elements()"
    RepUtils->>RepUtils: "_normalize_bounding_box()"
    RepUtils->>Agent: "List[UIElement]"
    Agent->>Tools: "Element Selection"
    Tools->>Device: "UI Interaction"
    Device->>Controller: "Updated State"
```

### State Normalization

Bounding boxes are normalized to provide scale-independent coordinates:
- Pixel coordinates stored in `bbox_pixels`
- Normalized coordinates (0.0-1.0) stored in `bbox` 
- Normalization uses screen dimensions: `coord / screen_dimension`

### Element Filtering

The system applies intelligent filtering to reduce noise:
- Excludes invisible elements when `exclude_invisible_elements=True`
- Focuses on actionable elements (leaf nodes, scrollable, described)
- Maintains both text and content description for accessibility

**Sources:** [android_world/env/representation_utils.py:123-133](), [android_world/env/representation_utils.py:136-163]()

## Testing and Validation

The representation system includes comprehensive testing for coordinate normalization across different screen sizes and element configurations. Test cases cover:
- Rectangle to rectangle normalization
- Square to square transformations  
- Boundary cases (zero-size elements)
- Screen size independence

**Sources:** [android_world/env/representation_utils_test.py:31-116]()

---

# Page: Android Device Interaction

# Android Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/env/actuation.py](android_world/env/actuation.py)
- [android_world/env/actuation_test.py](android_world/env/actuation_test.py)
- [android_world/env/adb_utils.py](android_world/env/adb_utils.py)
- [android_world/env/adb_utils_test.py](android_world/env/adb_utils_test.py)
- [android_world/env/json_action.py](android_world/env/json_action.py)

</details>



This wiki page documents how Android World interacts with Android devices. It explains the mechanisms by which agents send commands to Android devices, how actions are represented, and the utilities provided for device interaction. For information about UI representation and accessibility tree extraction, see [UI Representation System](#2.3). For details on specific action implementations in agents, see [Agents](#4).

## Action Representation

Actions in Android World are represented using the `JSONAction` class, which provides a structured way to define operations that can be performed on an Android device.

```mermaid
classDiagram
    class JSONAction {
        +String action_type
        +int index
        +int x
        +int y
        +String text
        +String direction
        +String goal_status
        +String app_name
        +String keycode
        +json_str()
    }
    
    class ActionTypes {
        CLICK
        DOUBLE_TAP
        SCROLL
        SWIPE
        INPUT_TEXT
        NAVIGATE_HOME
        NAVIGATE_BACK
        KEYBOARD_ENTER
        OPEN_APP
        WAIT
        LONG_PRESS
    }
    
    JSONAction --> ActionTypes : "uses"
```

Sources: [android_world/env/json_action.py:80-152]()

Each `JSONAction` instance represents a single operation to be performed on the device, such as tapping the screen, typing text, or navigating through the UI. The attributes of a `JSONAction` determine what operation will be performed and how:

| Attribute | Description | Example |
|-----------|-------------|---------|
| `action_type` | Type of action to perform | `'click'`, `'input_text'`, `'scroll'` |
| `index` | Index of UI element to interact with | `0` (first element in list) |
| `x`, `y` | Screen coordinates for interaction | `(500, 800)` (tap position) |
| `text` | Text to input | `'Hello World'` |
| `direction` | Direction for scrolling/swiping | `'up'`, `'down'`, `'left'`, `'right'` |
| `app_name` | Name of app to launch | `'google chrome'` |
| `keycode` | Android keycode to send | `'KEYCODE_ENTER'` |

Sources: [android_world/env/json_action.py:15-186]()

## Action Execution Flow

When an agent decides to perform an action, it creates a `JSONAction` object that is passed through the actuation system to be translated into ADB commands that interact with the Android device.

```mermaid
flowchart TD
    subgraph "Agent Layer"
        A["Agent (M3A/T3A)"]
    end
    
    subgraph "Action Layer"
        JA["JSONAction"]
    end
    
    subgraph "Actuation Layer"
        EA["execute_adb_action()"]
    end
    
    subgraph "ADB Utilities Layer"
        TS["tap_screen()"]
        TT["type_text()"]
        SC["generate_swipe_command()"]
        LA["launch_app()"]
        GR["issue_generic_request()"]
        Other["Other ADB Utilities"]
    end
    
    subgraph "Device Interaction"
        ADB["ADB Commands"]
        Device["Android Device"]
    end
    
    A --> JA
    JA --> EA
    EA --> TS
    EA --> TT
    EA --> SC
    EA --> LA
    EA --> Other
    TS --> GR
    TT --> GR
    SC --> GR
    LA --> GR
    Other --> GR
    GR --> ADB
    ADB --> Device
```

Sources: 
- [android_world/env/actuation.py:28-207]()
- [android_world/env/adb_utils.py:15-143]()

The central function in this flow is `execute_adb_action()`, which takes a `JSONAction` and translates it into the appropriate ADB command:

1. The function examines the `action_type` and other attributes of the `JSONAction`
2. Based on the action type, it calls the appropriate ADB utility function
3. The ADB utility function generates and issues the corresponding ADB command
4. The ADB command is executed on the Android device

Sources: [android_world/env/actuation.py:28-207]()

## ADB Utilities

Android World provides a comprehensive set of utilities for interacting with Android devices through ADB. These utilities are organized by function and provide a high-level interface for common operations.

```mermaid
classDiagram
    class adb_utils {
        +tap_screen(x, y, env)
        +double_tap(x, y, env)
        +long_press(x, y, env)
        +type_text(text, env)
        +press_home_button(env)
        +press_back_button(env)
        +press_enter_button(env)
        +press_keyboard_generic(keycode, env)
        +issue_generic_request(args, env)
        +start_activity(activity, extra_args, env)
        +get_current_activity(env)
        +launch_app(app_name, env)
        +close_app(app_name, env)
        +get_all_apps(env)
    }
    
    class AdbFunctionCategories {
        "Navigation Functions"
        "Screen Interaction"
        "Text Input"
        "App Management"
        "Device Settings"
        "File Operations"
    }
    
    adb_utils --> AdbFunctionCategories : "organized by"
```

Sources: [android_world/env/adb_utils.py:143-1183]()

### Screen Interaction Functions

These functions allow for direct interaction with the device screen:

| Function | Description |
|----------|-------------|
| `tap_screen(x, y, env)` | Taps the screen at specified coordinates |
| `double_tap(x, y, env)` | Double taps the screen at specified coordinates |
| `long_press(x, y, env)` | Performs a long press at specified coordinates |
| `generate_swipe_command(start_x, start_y, end_x, end_y, duration_ms)` | Generates a command for swiping the screen |
| `generate_drag_and_drop_command(start_x, start_y, end_x, end_y, duration_ms)` | Generates a command for drag-and-drop actions |

Sources: [android_world/env/adb_utils.py:231-771]()

### Navigation Functions

These functions handle UI navigation:

| Function | Description |
|----------|-------------|
| `press_home_button(env)` | Presses the Home button |
| `press_back_button(env)` | Presses the Back button |
| `press_enter_button(env)` | Presses the Enter button |
| `press_keyboard_generic(keycode, env)` | Presses a specified keyboard key |

Sources: [android_world/env/adb_utils.py:311-423]()

### Text Input Functions

These functions handle text input:

| Function | Description |
|----------|-------------|
| `type_text(text, env)` | Types the specified text |
| `_adb_text_format(text)` | Prepares text for use with ADB |
| `_split_words_and_newlines(text)` | Splits text into words and newlines for typing |
| `get_clipboard_contents(env)` | Gets the clipboard content |
| `set_clipboard_contents(content, env)` | Sets the clipboard content |

Sources: [android_world/env/adb_utils.py:426-1196]()

### App Management Functions

These functions handle app launching and management:

| Function | Description |
|----------|-------------|
| `launch_app(app_name, env)` | Launches an app by name |
| `close_app(app_name, env)` | Closes an app by name |
| `start_activity(activity, extra_args, env)` | Starts a specific Android activity |
| `get_current_activity(env)` | Gets the currently active activity |
| `get_all_package_names(env)` | Gets all installed package names |
| `get_all_apps(env)` | Gets all installed apps |
| `clear_app_data(package_name, env)` | Clears app data |

Sources: [android_world/env/adb_utils.py:543-705]()

### Device Settings Functions

These functions control device settings:

| Function | Description |
|----------|-------------|
| `toggle_wifi(env, on_or_off)` | Toggles WiFi on or off |
| `toggle_bluetooth(env, on_or_off)` | Toggles Bluetooth on or off |
| `set_brightness(max_or_min, env)` | Sets screen brightness |
| `toggle_airplane_mode(on_or_off, env)` | Toggles airplane mode |
| `check_airplane_mode(env)` | Checks if airplane mode is enabled |
| `change_orientation(orientation, env)` | Changes screen orientation |

Sources: [android_world/env/adb_utils.py:874-1147]()

## Action Implementation

The `execute_adb_action()` function is the central component that translates `JSONAction` objects into ADB commands. It handles different action types and ensures the appropriate ADB utility functions are called.

```mermaid
flowchart TD
    subgraph "Execute ADB Action"
        EA["execute_adb_action()"]
        
        subgraph "Click Actions"
            CL["click"]
            DT["double_tap"]
            LP["long_press"]
        end
        
        subgraph "Text Actions"
            IT["input_text"]
            KE["keyboard_enter"]
            PK["press_keyboard"]
        end
        
        subgraph "Navigation Actions"
            NH["navigate_home"]
            NB["navigate_back"]
        end
        
        subgraph "Gesture Actions"
            SC["scroll"]
            SW["swipe"]
            DD["drag_and_drop"]
        end
        
        subgraph "App Actions"
            OA["open_app"]
            LA["launch_adb_activity"]
        end
        
        subgraph "Other Actions"
            W["wait"]
            CO["change_orientation"]
        end
    end
    
    EA --> CL
    EA --> DT
    EA --> LP
    EA --> IT
    EA --> KE
    EA --> PK
    EA --> NH
    EA --> NB
    EA --> SC
    EA --> SW
    EA --> DD
    EA --> OA
    EA --> LA
    EA --> W
    EA --> CO
```

Sources: [android_world/env/actuation.py:28-207]()

The function flow generally follows these steps:

1. Determine the action type from the `JSONAction`
2. Extract relevant parameters (index, coordinates, text, etc.)
3. If needed, calculate actual screen coordinates from UI element index
4. Call the appropriate ADB utility function with extracted parameters
5. Handle any special cases or additional commands

For click-type actions, it first determines whether to use the provided coordinates or to calculate coordinates from a UI element index. For text input, it may first focus on a text field before typing. For scrolling and swiping, it calculates appropriate start and end coordinates based on the desired direction.

Sources: [android_world/env/actuation.py:42-206]()

## Utility Functions for Finding UI Elements

Android World also provides utility functions to find and interact with UI elements by their text content:

| Function | Description |
|----------|-------------|
| `find_and_click_element(element_text, env, case_sensitive)` | Finds and clicks a UI element with specified text |
| `_wait_and_find_click_element(target_text, env, case_sensitive)` | Waits for an element with specified text to appear |
| `_find_target_element(ui_elements, target_text, case_sensitive)` | Finds the element closest to the target text |
| `_levenshtein_distance(s1, s2)` | Calculates text similarity for element matching |

These functions allow for more semantic interactions with the device, where elements can be found by their content rather than by coordinates or indices.

Sources: [android_world/env/actuation.py:209-295]()

## Summary

The Android Interaction system in Android World provides a comprehensive framework for interacting with Android devices. It abstracts low-level ADB commands into a high-level action representation through the `JSONAction` class and provides a rich set of utilities for various types of device interactions. 

The modular design allows agents to express their intentions in terms of higher-level actions, which are then translated into the appropriate sequence of ADB commands to be executed on the device. This abstraction simplifies agent development while providing full access to the device's capabilities.

---

# Page: ADB Utilities and Commands

# ADB Utilities and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/env/adb_utils.py](android_world/env/adb_utils.py)
- [android_world/env/adb_utils_test.py](android_world/env/adb_utils_test.py)

</details>



This document covers the comprehensive ADB (Android Debug Bridge) utility system in AndroidWorld, which provides the fundamental layer for all device interactions. The `adb_utils` module serves as the primary interface between AndroidWorld's high-level operations and the underlying Android device, offering functions for app management, device control, system configuration, and advanced device manipulation.

For information about how these utilities are used in the broader action execution system, see [JSON Actions and Actuation System](#3.2). For file operations that build on these ADB foundations, see [File and Storage Operations](#3.3).

## Core ADB Interface Architecture

The ADB utilities system is built around the `AndroidEnvInterface` and provides a wrapper layer that simplifies complex ADB operations into reusable functions.

```mermaid
graph TB
    subgraph "AndroidWorld System"
        TaskEval["TaskEval"]
        ActionSystem["actuation.py"]
        AndroidController["AndroidWorldController"]
    end
    
    subgraph "ADB Utilities Layer"
        AdbUtils["adb_utils.py"]
        GenericRequest["issue_generic_request()"]
        SpecializedFunctions["Specialized Functions"]
    end
    
    subgraph "Android Environment"
        AndroidEnvInterface["env_interface.AndroidEnvInterface"]
        AdbProtocol["adb_pb2.AdbRequest/Response"]
        Device["Android Device/Emulator"]
    end
    
    TaskEval --> ActionSystem
    ActionSystem --> AndroidController
    AndroidController --> AdbUtils
    
    AdbUtils --> GenericRequest
    AdbUtils --> SpecializedFunctions
    
    GenericRequest --> AndroidEnvInterface
    SpecializedFunctions --> AndroidEnvInterface
    AndroidEnvInterface --> AdbProtocol
    AdbProtocol --> Device
    
    SpecializedFunctions --> |"start_activity()"| AndroidEnvInterface
    SpecializedFunctions --> |"tap_screen()"| AndroidEnvInterface
    SpecializedFunctions --> |"type_text()"| AndroidEnvInterface
    SpecializedFunctions --> |"launch_app()"| AndroidEnvInterface
```

**Sources:** [android_world/env/adb_utils.py:15-30](), [android_world/env/adb_utils.py:548-587]()

## Function Categories and Core Patterns

The ADB utilities are organized into functional categories, each addressing specific aspects of device interaction:

```mermaid
graph LR
    subgraph "App Management"
        LaunchApp["launch_app()"]
        CloseApp["close_app()"]
        StartActivity["start_activity()"]
        GetAllApps["get_all_apps()"]
        InstallApk["install_apk()"]
    end
    
    subgraph "Device Input"
        TapScreen["tap_screen()"]
        TypeText["type_text()"]
        PressButtons["press_*_button()"]
        Swipe["generate_swipe_command()"]
        LongPress["long_press()"]
    end
    
    subgraph "System Control"
        ToggleWifi["toggle_wifi()"]
        SetBrightness["set_brightness()"]
        ChangeOrientation["change_orientation()"]
        ToggleAirplane["toggle_airplane_mode()"]
        PutSettings["put_settings()"]
    end
    
    subgraph "Communication"
        CallEmulator["call_emulator()"]
        TextEmulator["text_emulator()"]
        GetCallState["get_call_state()"]
        EndCall["end_call_if_active()"]
    end
    
    subgraph "Advanced Operations"
        ExecuteSql["execute_sql_command()"]
        GetClipboard["get_clipboard_contents()"]
        SendIntent["send_android_intent()"]
        GetScreenSize["get_screen_size()"]
    end
    
    subgraph "Core Infrastructure"
        IssueGeneric["issue_generic_request()"]
        CheckOk["check_ok()"]
        RetryDecorator["@retry(n)"]
    end
    
    LaunchApp -.-> IssueGeneric
    TapScreen -.-> CheckOk
    ToggleWifi -.-> IssueGeneric
    CallEmulator -.-> IssueGeneric
    ExecuteSql -.-> RetryDecorator
```

**Sources:** [android_world/env/adb_utils.py:35-169](), [android_world/env/adb_utils.py:681-710](), [android_world/env/adb_utils.py:941-968]()

## App Management Functions

### App Launching and Activity Control

The system maintains a comprehensive mapping of app names to their corresponding Android activities in `_PATTERN_TO_ACTIVITY`:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `launch_app()` | Launch apps by name using regex matching | `app_name`, `env` |
| `start_activity()` | Start specific Android activities | `activity`, `extra_args`, `env` |
| `close_app()` | Force stop applications | `app_name`, `env` |
| `get_current_activity()` | Get the currently visible activity | `env` |

The app launching system supports over 40 predefined applications with flexible name matching:

```python
# Examples from _PATTERN_TO_ACTIVITY mapping
'google chrome|chrome': 'com.android.chrome/com.google.android.apps.chrome.Main'
'gmail|gemail|google mail': 'com.google.android.gm/.ConversationListActivityGmail'
'spotify|spot': 'com.spotify.music/com.spotify.music.MainActivity'
```

**Sources:** [android_world/env/adb_utils.py:35-169](), [android_world/env/adb_utils.py:589-594](), [android_world/env/adb_utils.py:681-710]()

### Package Management

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_all_package_names()` | List all installed packages | `list[str]` |
| `get_all_apps()` | List recognized app names | `list[str]` |
| `clear_app_data()` | Clear application data | `adb_pb2.AdbResponse` |
| `install_apk()` | Install APK files | `None` |

**Sources:** [android_world/env/adb_utils.py:596-653](), [android_world/env/adb_utils.py:1004-1023](), [android_world/env/adb_utils.py:1048-1063]()

## Device Input and Interaction

### Touch and Gesture Operations

The input system provides precise control over device interactions:

| Function | Coordinates | Duration | Purpose |
|----------|-------------|----------|---------|
| `tap_screen()` | `(x, y)` | Instant | Single tap |
| `double_tap()` | `(x, y)` | Two quick taps | Double tap action |
| `long_press()` | `(x, y)` | 1000ms | Long press gesture |
| `generate_swipe_command()` | `(start_x, start_y, end_x, end_y)` | Configurable | Swipe/scroll |
| `generate_drag_and_drop_command()` | `(start_x, start_y, end_x, end_y)` | Configurable | Drag and drop |

**Sources:** [android_world/env/adb_utils.py:277-304](), [android_world/env/adb_utils.py:307-330](), [android_world/env/adb_utils.py:754-818]()

### Text Input and Keyboard Control

The text input system handles complex text formatting and special characters:

```mermaid
flowchart TD
    TypeText["type_text(text, env)"]
    SplitWords["_split_words_and_newlines()"]
    FormatText["_adb_text_format()"]
    SendWord["Send Individual Words"]
    HandleNewline["Handle \\n as ENTER"]
    
    TypeText --> SplitWords
    SplitWords --> FormatText
    FormatText --> SendWord
    SplitWords --> HandleNewline
    
    subgraph "Text Processing"
        EscapeChars["Escape Special Characters"]
        NormalizeUnicode["Unicode Normalization"]
        AsciiConvert["ASCII Conversion"]
    end
    
    FormatText --> EscapeChars
    EscapeChars --> NormalizeUnicode
    NormalizeUnicode --> AsciiConvert
```

The system escapes special characters including: `\`, `;`, `|`, `\``, space, quotes, `&`, `<`, `>`, `()`, `#`, `$`.

**Sources:** [android_world/env/adb_utils.py:511-546](), [android_world/env/adb_utils.py:472-495](), [android_world/env/adb_utils.py:497-509]()

### Navigation and System Buttons

| Function | Button | Usage Context |
|----------|--------|---------------|
| `press_home_button()` | HOME | Return to home screen |
| `press_back_button()` | BACK | Navigate back |
| `press_enter_button()` | ENTER | Confirm input |
| `press_keyboard_generic()` | Any keycode | Custom key events |

**Sources:** [android_world/env/adb_utils.py:357-382](), [android_world/env/adb_utils.py:385-411](), [android_world/env/adb_utils.py:414-441](), [android_world/env/adb_utils.py:443-470]()

## System Settings and Configuration

### Device State Management

The settings system provides granular control over device configuration:

```mermaid
graph TD
    subgraph "Network Settings"
        ToggleWifi["toggle_wifi(on_or_off)"]
        ToggleBluetooth["toggle_bluetooth(on_or_off)"]
        ToggleAirplane["toggle_airplane_mode(on_or_off)"]
        CheckAirplane["check_airplane_mode()"]
    end
    
    subgraph "Display Settings"
        SetBrightness["set_brightness(max_or_min)"]
        ChangeOrientation["change_orientation(orientation)"]
        SetScreenSize["set_screen_size(width, height)"]
        GetScreenSize["get_screen_size()"]
    end
    
    subgraph "App Settings"
        SetDefaultApp["set_default_app(setting_key, package)"]
        GrantPermissions["grant_permissions(activity, permission)"]
        ClearAppData["clear_app_data(package_name)"]
    end
    
    subgraph "Core Settings API"
        PutSettings["put_settings(namespace, key, value)"]
        GetAllSettings["get_all_settings()"]
    end
    
    ToggleWifi --> PutSettings
    SetBrightness --> PutSettings
    SetDefaultApp --> PutSettings
    ChangeOrientation --> PutSettings
```

**Sources:** [android_world/env/adb_utils.py:941-968](), [android_world/env/adb_utils.py:971-1002](), [android_world/env/adb_utils.py:1487-1515](), [android_world/env/adb_utils.py:1533-1549]()

### Orientation and Screen Management

The system supports four orientation modes with automatic accelerometer control:

| Orientation | Value | Description |
|-------------|-------|-------------|
| `portrait` | `0` | Normal portrait |
| `landscape` | `1` | Landscape left |
| `portrait_reversed` | `2` | Upside down |
| `landscape_reversed` | `3` | Landscape right |

**Sources:** [android_world/env/adb_utils.py:172-177](), [android_world/env/adb_utils.py:1165-1194](), [android_world/env/adb_utils.py:1675-1699]()

## Communication and Telephony Features

### Phone Call Simulation

The communication system enables realistic phone interaction testing:

```mermaid
sequenceDiagram
    participant Test as "Test Code"
    participant AdbUtils as "adb_utils"
    participant Emulator as "Android Emulator"
    
    Test->>AdbUtils: call_emulator(phone_number)
    AdbUtils->>Emulator: emu gsm call {number}
    Emulator-->>AdbUtils: Call initiated
    
    Test->>AdbUtils: get_call_state()
    AdbUtils->>Emulator: dumpsys telephony.registry
    Emulator-->>AdbUtils: mCallState=1 (RINGING)
    
    Test->>AdbUtils: end_call_if_active()
    AdbUtils->>Emulator: input keyevent KEYCODE_ENDCALL
    Emulator-->>AdbUtils: Call ended
```

| Function | Purpose | Parameters |
|----------|---------|------------|
| `call_emulator()` | Simulate incoming call | `phone_number` |
| `call_phone_number()` | Initiate outgoing call | `phone_number` |
| `get_call_state()` | Check call status | Returns: `IDLE`, `RINGING`, `OFFHOOK` |
| `end_call_if_active()` | End active calls | Auto-detects call state |
| `clear_android_emulator_call_log()` | Clear call history | None |

**Sources:** [android_world/env/adb_utils.py:1274-1306](), [android_world/env/adb_utils.py:1308-1327](), [android_world/env/adb_utils.py:1329-1341](), [android_world/env/adb_utils.py:1357-1383]()

### SMS and Messaging

| Function | Purpose | Usage |
|----------|---------|-------|
| `text_emulator()` | Send SMS to emulator | Testing SMS reception |
| `set_default_app()` | Set default SMS app | Configure messaging preferences |

**Sources:** [android_world/env/adb_utils.py:1385-1412](), [android_world/env/adb_utils.py:1414-1435]()

## Advanced Operations

### Database Interaction

The system provides direct SQLite database access for advanced testing scenarios:

```python
# Execute SQL commands on device databases
execute_sql_command(db_path, sql_command, env)
# Requires root access via set_root_if_needed()
```

**Sources:** [android_world/env/adb_utils.py:1253-1272](), [android_world/env/adb_utils.py:1752-1770]()

### Clipboard Operations

Clipboard functionality uses the Clipper app for reliable cross-platform access:

| Function | Requirement | Purpose |
|----------|-------------|---------|
| `get_clipboard_contents()` | Clipper app installed | Read clipboard |
| `set_clipboard_contents()` | Clipper app in foreground | Write clipboard |

**Sources:** [android_world/env/adb_utils.py:1131-1163](), [android_world/env/adb_utils.py:1196-1227]()

### Intent System

The intent system enables complex inter-app communication:

```python
send_android_intent(
    command='start',  # or 'broadcast'
    action='android.intent.action.VIEW',
    data_uri='http://example.com',
    extras={'key': 'value', 'flag': ('bool', True)}
)
```

**Sources:** [android_world/env/adb_utils.py:820-894]()

## Error Handling and Reliability

### Response Validation

All ADB operations use consistent error checking patterns:

```python
def check_ok(response: adb_pb2.AdbResponse, message=None) -> None:
    if response.status != adb_pb2.AdbResponse.Status.OK:
        raise RuntimeError(message or f'ADB command failed: {response.generic.output}')
```

### Retry Mechanism

Critical operations support automatic retry with the `@retry(n)` decorator for handling transient failures.

**Sources:** [android_world/env/adb_utils.py:189-208](), [android_world/env/adb_utils.py:1729-1750]()

### Root Access Management

The system automatically handles root access requirements:

```python
def set_root_if_needed(env) -> adb_pb2.AdbResponse:
    # Check if already root, escalate if needed
    response = issue_generic_request(['shell', 'whoami'], env)
    if response.generic.output.decode('utf-8').strip() != 'root':
        return issue_generic_request(['root'], env)
```

**Sources:** [android_world/env/adb_utils.py:1752-1770]()

---

# Page: JSON Actions and Actuation System

# JSON Actions and Actuation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/env/actuation.py](android_world/env/actuation.py)
- [android_world/env/actuation_test.py](android_world/env/actuation_test.py)
- [android_world/env/json_action.py](android_world/env/json_action.py)

</details>



This document covers the structured action system that enables programmatic interaction with Android devices through the `JSONAction` dataclass and the actuation execution layer. This system translates high-level action specifications into low-level ADB commands for device control.

For information about the underlying ADB utilities that execute these actions, see [ADB Utilities and Commands](#3.1). For details on UI element representation and targeting, see [UI Representation and State Management](#2.3).

## Overview and Architecture

The JSON Actions and Actuation System provides a structured interface for defining and executing actions on Android devices. The system consists of two main components:

1. **JSONAction Structure** - A standardized data format for representing actions
2. **Actuation Execution Layer** - Translation and execution of actions via ADB commands

```mermaid
graph TB
    subgraph "Agent Layer"
        Agent["AI Agent"]
        ActionPlanning["Action Planning Logic"]
    end
    
    subgraph "JSON Action System"
        JSONAction["JSONAction Dataclass<br/>android_world/env/json_action.py"]
        Validation["Action Validation<br/>__post_init__()"]
    end
    
    subgraph "Actuation Layer"
        ExecuteAction["execute_adb_action()<br/>android_world/env/actuation.py"]
        ElementFinding["find_and_click_element()"]
        ActionRouter["Action Type Router"]
    end
    
    subgraph "ADB Interface"
        ADBUtils["adb_utils Module<br/>Tap, Type, Swipe Commands"]
        AndroidDevice["Android Device/Emulator"]
    end
    
    subgraph "UI Context"
        UIElements["screen_elements List<br/>UIElement Objects"]
        ScreenSize["screen_size Tuple<br/>(width, height)"]
    end
    
    Agent --> ActionPlanning
    ActionPlanning --> JSONAction
    JSONAction --> Validation
    Validation --> ExecuteAction
    
    ExecuteAction --> ActionRouter
    ActionRouter --> ADBUtils
    ElementFinding --> ADBUtils
    
    UIElements --> ExecuteAction
    ScreenSize --> ExecuteAction
    
    ADBUtils --> AndroidDevice
    
    ExecuteAction --> ElementFinding
```

**Sources:** [android_world/env/json_action.py:80-189](), [android_world/env/actuation.py:28-226]()

## JSONAction Data Structure

The `JSONAction` dataclass provides a standardized format for representing all types of Android interactions. It includes comprehensive validation and supports multiple targeting methods.

### Core Structure

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `action_type` | `str` | Specifies the type of action | `"click"`, `"input_text"`, `"scroll"` |
| `index` | `int` | UI element index for targeting | `0`, `5`, `12` |
| `x`, `y` | `int` | Pixel coordinates for targeting | `x=100, y=200` |
| `text` | `str` | Text content for input actions | `"Hello World"` |
| `direction` | `str` | Direction for scroll/swipe | `"up"`, `"down"`, `"left"`, `"right"` |
| `app_name` | `str` | Application identifier | `"com.android.calendar"` |
| `keycode` | `str` | Android keycode for key events | `"KEYCODE_ENTER"` |
| `clear_text` | `bool` | Clear existing text before input | `True`, `False` |

**Supported Action Types:**
- `click`, `double_tap`, `long_press` - Touch interactions
- `input_text`, `keyboard_enter` - Text input
- `scroll`, `swipe` - Navigation gestures  
- `navigate_home`, `navigate_back` - System navigation
- `open_app` - Application launching
- `wait` - Timing control

```mermaid
graph LR
    subgraph "JSONAction Fields"
        ActionType["action_type<br/>Required"]
        
        subgraph "Targeting Options"
            Index["index<br/>Element-based"]
            Coordinates["x, y<br/>Coordinate-based"]
        end
        
        subgraph "Action Parameters"
            Text["text<br/>Input actions"]
            Direction["direction<br/>Scroll/swipe"]
            AppName["app_name<br/>App launch"]
            Keycode["keycode<br/>Key events"]
            ClearText["clear_text<br/>Text clearing"]
        end
    end
    
    subgraph "Validation Logic"
        PostInit["__post_init__()<br/>Field validation"]
        TypeCheck["Action type validation"]
        TargetValidation["Targeting validation"]
        DirectionCheck["Direction validation"]
    end
    
    ActionType --> PostInit
    Index --> TargetValidation
    Coordinates --> TargetValidation
    Direction --> DirectionCheck
    
    PostInit --> TypeCheck
    TypeCheck --> TargetValidation
    TargetValidation --> DirectionCheck
```

**Sources:** [android_world/env/json_action.py:80-130](), [android_world/env/json_action.py:39-54]()

## Action Execution System

The `execute_adb_action()` function serves as the central dispatcher that translates `JSONAction` objects into device interactions. It handles element targeting, coordinate resolution, and ADB command generation.

### Execution Flow

```mermaid
flowchart TD
    Start["execute_adb_action()"] --> ParseAction["Parse JSONAction"]
    ParseAction --> CheckType{"Action Type?"}
    
    CheckType -->|"click/double_tap/long_press"| TouchActions["Touch Action Handler"]
    CheckType -->|"input_text"| TextInput["Text Input Handler"]
    CheckType -->|"scroll/swipe"| ScrollActions["Scroll/Swipe Handler"]
    CheckType -->|"open_app"| AppLaunch["App Launch Handler"]
    CheckType -->|"navigate_*"| Navigation["Navigation Handler"]
    
    TouchActions --> ResolveTarget["Resolve Target<br/>index vs coordinates"]
    ResolveTarget --> ElementLookup{"Use Element Index?"}
    ElementLookup -->|Yes| GetElement["screen_elements[index]<br/>Extract bbox center"]
    ElementLookup -->|No| UseCoords["Use x,y coordinates"]
    GetElement --> ExecuteTouch["adb_utils.tap_screen()<br/>adb_utils.double_tap()<br/>adb_utils.long_press()"]
    UseCoords --> ExecuteTouch
    
    TextInput --> OptionalClick["Optional: Click target first"]
    OptionalClick --> ClearText{"clear_text=True?"}
    ClearText -->|Yes| ClearExisting["Select all + delete"]
    ClearText -->|No| TypeText["adb_utils.type_text()"]
    ClearExisting --> TypeText
    TypeText --> PressEnter["adb_utils.press_enter_button()"]
    
    ScrollActions --> CalcCoords["Calculate scroll coordinates<br/>Based on element or screen"]
    CalcCoords --> GenerateSwipe["adb_utils.generate_swipe_command()"]
    GenerateSwipe --> ExecuteSwipe["adb_utils.issue_generic_request()"]
    
    AppLaunch --> LaunchApp["adb_utils.launch_app()"]
    Navigation --> NavCommands["adb_utils.press_home_button()<br/>adb_utils.press_back_button()"]
    
    ExecuteTouch --> End["Action Complete"]
    PressEnter --> End
    ExecuteSwipe --> End
    LaunchApp --> End
    NavCommands --> End
```

**Sources:** [android_world/env/actuation.py:28-226](), [android_world/env/actuation.py:42-225]()

## Element Targeting Methods

The actuation system supports two primary methods for targeting UI elements: index-based targeting using the `screen_elements` list and coordinate-based targeting using pixel positions.

### Index-Based Targeting

Index-based targeting uses the `index` field to reference elements in the `screen_elements` list. The system extracts the bounding box center coordinates from the selected element.

```python
# Example: Click element at index 5
action = JSONAction(action_type="click", index=5)
```

**Implementation Details:**
- Validates index bounds: `0 <= index < len(screen_elements)`
- Extracts center coordinates from `element.bbox_pixels.center`
- Requires valid `bbox_pixels` attribute on element

### Coordinate-Based Targeting

Direct pixel coordinate targeting uses `x` and `y` fields for precise positioning, useful when element boundaries are unknown or for specific pixel-level interactions.

```python
# Example: Click at specific coordinates
action = JSONAction(action_type="click", x=150, y=300)
```

### Text-Based Element Finding

The `find_and_click_element()` function provides text-based element targeting using fuzzy string matching with Levenshtein distance calculation.

```mermaid
graph TB
    FindElement["find_and_click_element()"] --> GetUIElements["env.get_ui_elements()"]
    GetUIElements --> WaitAndFind["_wait_and_find_click_element()"]
    
    WaitAndFind --> SearchLoop["10-second search loop"]
    SearchLoop --> FindTarget["_find_target_element()"]
    FindTarget --> CalcDistance["_levenshtein_distance()"]
    
    subgraph "Text Matching Process"
        CompareText["Compare target_text with<br/>element.text<br/>element.content_description"]
        CaseHandling["Handle case sensitivity"]
        BestMatch["Find lowest distance match"]
    end
    
    CalcDistance --> CompareText
    CompareText --> CaseHandling
    CaseHandling --> BestMatch
    BestMatch --> DistanceCheck{"Distance <= threshold?"}
    
    DistanceCheck -->|Yes| CreateAction["Create JSONAction<br/>with found index"]
    DistanceCheck -->|No| ContinueSearch["Continue search loop"]
    ContinueSearch --> SearchLoop
    
    CreateAction --> ExecuteAction["execute_adb_action()"]
```

**Sources:** [android_world/env/actuation.py:228-314](), [android_world/env/actuation.py:249-293]()

## Action Type Implementation Details

### Touch Actions
- **Click:** `adb_utils.tap_screen(x, y, env)`
- **Double Tap:** `adb_utils.double_tap(x, y, env)`  
- **Long Press:** `adb_utils.long_press(x, y, env)`

### Text Input Actions
Text input handling includes optional element focusing and text clearing capabilities:

1. **Optional Click:** If `index` or coordinates provided, click target first
2. **Text Clearing:** If `clear_text=True`, select all and delete existing text
3. **Text Entry:** Use `adb_utils.type_text()` with 10-second timeout
4. **Enter Key:** Automatically press enter after text input

### Scroll and Swipe Actions
Scroll and swipe actions calculate movement coordinates based on element bounds or screen dimensions:

| Direction | Scroll (content moves) | Swipe (finger moves) |
|-----------|----------------------|---------------------|
| `"down"` | Start: center, End: top | Start: top, End: bottom |
| `"up"` | Start: center, End: bottom | Start: bottom, End: top |
| `"left"` | Start: center, End: right | Start: right, End: left |
| `"right"` | Start: center, End: left | Start: left, End: right |

**Sources:** [android_world/env/actuation.py:138-191](), [android_world/env/actuation.py:74-111]()

## Integration with Device Control

The actuation system integrates with the broader AndroidWorld architecture through several key interfaces:

### Required Dependencies
- **Environment Interface:** `env_interface.AndroidEnvInterface` for ADB communication
- **UI Elements:** List of `UIElement` objects from `representation_utils`
- **Screen Dimensions:** `(width, height)` tuple for coordinate calculations
- **ADB Utils:** Low-level device command execution

### Error Handling
- **Invalid Index:** Raises `ValueError` for out-of-bounds element indices
- **Missing Coordinates:** Validates presence of targeting information
- **Element Validation:** Checks for required `bbox_pixels` attribute
- **Timeout Handling:** 10-second timeout for element finding operations

**Sources:** [android_world/env/actuation.py:28-41](), [android_world/env/actuation.py:47-72]()

---

# Page: File and Storage Operations

# File and Storage Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/utils/file_utils.py](android_world/utils/file_utils.py)
- [android_world/utils/file_utils_test.py](android_world/utils/file_utils_test.py)

</details>



This document covers AndroidWorld's file and storage management system, which provides utilities for transferring data between the local development environment and Android device storage. The system handles file operations, directory management, and content validation through ADB (Android Debug Bridge) integration.

For information about ADB utilities and device commands, see [ADB Utilities and Commands](#3.1). For details about task validation using file operations, see [Task Validation Framework](#5.1). For synthetic data generation that creates files, see [Synthetic Data Generation](#5.3).

## Core Architecture

The file operations system is built around the `file_utils` module which provides a comprehensive interface for managing files and directories on Android devices through ADB commands.

### File Operations Data Flow

```mermaid
flowchart TD
    LocalSystem["Local File System"] --> FileUtils["file_utils.py"]
    FileUtils --> ADBUtils["adb_utils"]
    ADBUtils --> AndroidEnv["env_interface.AndroidEnvInterface"]
    AndroidEnv --> DeviceStorage["Android Device Storage<br/>/storage/emulated/0/"]
    
    FileUtils --> TempManager["Temporary File Management<br/>TMP_LOCAL_LOCATION"]
    TempManager --> LocalTemp["Local Temp Directory<br/>tempfile.gettempdir()"]
    
    FileUtils --> Metadata["FileWithMetadata<br/>file_name, full_path, file_size, change_time"]
    
    DeviceStorage --> ContentValidator["Content Validation<br/>check_file_content()"]
    ContentValidator --> FuzzyMatch["fuzzy_match_lib"]
```

Sources: [android_world/utils/file_utils.py:1-588]()

### Core Data Structures

The system uses the `FileWithMetadata` dataclass to represent file information with comprehensive metadata:

| Field | Type | Description |
|-------|------|-------------|
| `file_name` | `str` | File name without path |
| `full_path` | `str` | Complete file path on device |
| `file_size` | `int` | File size in bytes |
| `change_time` | `datetime.datetime` | File modification timestamp |

Sources: [android_world/utils/file_utils.py:66-81]()

## File Transfer Operations

The file transfer system provides bidirectional data movement between local and device storage with support for both individual files and entire directories.

### File Transfer Architecture

```mermaid
flowchart LR
    subgraph "Local System"
        LocalFile["Local Files"]
        LocalDir["Local Directories"]
        TempLocal["tmp_file_from_device()"]
        TempDir["tmp_directory_from_device()"]
    end
    
    subgraph "Transfer Operations"
        CopyToDevice["copy_file_to_device()"]
        CopyDataToDevice["copy_data_to_device()"]
        PullOperation["ADB Pull Operations"]
        PushOperation["ADB Push Operations"]
    end
    
    subgraph "Device Storage"
        DeviceFile["Device Files"]
        DeviceDir["Device Directories"]
        RemotePath["Remote File Paths"]
    end
    
    LocalFile --> CopyToDevice
    LocalDir --> CopyDataToDevice
    CopyToDevice --> PushOperation
    CopyDataToDevice --> PushOperation
    PushOperation --> DeviceFile
    PushOperation --> DeviceDir
    
    DeviceFile --> PullOperation
    DeviceDir --> PullOperation
    PullOperation --> TempLocal
    PullOperation --> TempDir
    TempLocal --> LocalFile
    TempDir --> LocalDir
```

Sources: [android_world/utils/file_utils.py:421-493](), [android_world/utils/file_utils.py:314-372](), [android_world/utils/file_utils.py:374-419]()

### Transfer Functions

| Function | Purpose | Direction |
|----------|---------|-----------|
| `copy_file_to_device()` | Copy single file to device | Local → Device |
| `copy_data_to_device()` | Copy file or directory to device | Local → Device |
| `tmp_file_from_device()` | Create temporary local copy of device file | Device → Local |
| `tmp_directory_from_device()` | Create temporary local copy of device directory | Device → Local |

The `copy_data_to_device()` function automatically detects whether the source is a file or directory and handles the transfer appropriately, with automatic permission setting via `chmod 777`.

Sources: [android_world/utils/file_utils.py:421-446](), [android_world/utils/file_utils.py:448-493](), [android_world/utils/file_utils.py:374-419](), [android_world/utils/file_utils.py:314-372]()

## File Management Operations

The system provides comprehensive file and directory management capabilities on Android devices through ADB shell commands.

### Directory and File Management

```mermaid
flowchart TD
    subgraph "Existence Checking"
        CheckFile["check_file_exists()<br/>bash_file_test: -f, -d, -e"]
        CheckDir["check_directory_exists()"]
        CheckFileOrFolder["check_file_or_folder_exists()"]
    end
    
    subgraph "Directory Operations"
        MakeDir["mkdir()<br/>mkdir -p"]
        ClearDir["clear_directory()<br/>rm -r dir/*"]
        CopyDir["copy_dir()<br/>cp -a source/. dest/"]
    end
    
    subgraph "File Operations"
        CreateFile["create_file()<br/>echo content > file"]
        RemoveFile["remove_single_file()<br/>rm -r file"]
    end
    
    CheckFile --> FileOperations["File Operations"]
    CheckDir --> DirectoryOperations["Directory Operations"]
    CheckFileOrFolder --> SearchOperations["Recursive Search<br/>find -type f -o -type d"]
    
    FileOperations --> CreateFile
    FileOperations --> RemoveFile
    DirectoryOperations --> MakeDir
    DirectoryOperations --> ClearDir
    DirectoryOperations --> CopyDir
```

Sources: [android_world/utils/file_utils.py:267-312](), [android_world/utils/file_utils.py:234-265](), [android_world/utils/file_utils.py:178-200](), [android_world/utils/file_utils.py:108-139](), [android_world/utils/file_utils.py:140-176](), [android_world/utils/file_utils.py:83-106](), [android_world/utils/file_utils.py:202-232]()

### Path Utilities

The system includes helper functions for path management:

- `convert_to_posix_path()` - Converts paths to POSIX format for cross-platform compatibility
- `get_local_tmp_directory()` - Returns system temporary directory path
- `TMP_LOCAL_LOCATION` - Constant for AndroidWorld's local temporary directory

Sources: [android_world/utils/file_utils.py:37-64]()

## Temporary File Management

The temporary file system provides context managers that automatically handle cleanup of local copies of device files and directories.

### Temporary File Context Managers

```mermaid
flowchart TD
    subgraph "Context Manager Lifecycle"
        Enter["Context Manager Entry"]
        Setup["Setup Operations"]
        Yield["Yield Local Path"]
        Cleanup["Automatic Cleanup"]
        Exit["Context Manager Exit"]
    end
    
    subgraph "tmp_file_from_device()"
        FileEnter["Enter Context"]
        FileSetRoot["adb_utils.set_root_if_needed()"]
        FileCheck["check_file_exists()"]
        FilePull["ADB Pull Operation"]
        FileYield["Yield Local File Path"]
        FileCleanup["os.remove(local_file)"]
    end
    
    subgraph "tmp_directory_from_device()"
        DirEnter["Enter Context"]
        DirSetRoot["adb_utils.set_root_if_needed()"]
        DirCheck["check_directory_exists()"]
        DirGetFiles["get_file_list_with_metadata()"]
        DirPullAll["Pull All Files"]
        DirYield["Yield Local Directory"]
        DirCleanup["shutil.rmtree(tmp_directory)"]
    end
    
    Enter --> Setup
    Setup --> Yield
    Yield --> Cleanup
    Cleanup --> Exit
    
    FileEnter --> FileSetRoot
    FileSetRoot --> FileCheck
    FileCheck --> FilePull
    FilePull --> FileYield
    FileYield --> FileCleanup
    
    DirEnter --> DirSetRoot
    DirSetRoot --> DirCheck
    DirCheck --> DirGetFiles
    DirGetFiles --> DirPullAll
    DirPullAll --> DirYield
    DirYield --> DirCleanup
```

Sources: [android_world/utils/file_utils.py:374-419](), [android_world/utils/file_utils.py:314-372]()

The context managers ensure that temporary files are automatically cleaned up even if exceptions occur during processing. Both functions require root access and will call `adb_utils.set_root_if_needed()` to elevate privileges when necessary.

## Content Validation and Metadata

The system provides utilities for validating file content and retrieving detailed file metadata from Android devices.

### Content Validation System

```mermaid
flowchart LR
    subgraph "Content Checking"
        CheckContent["check_file_content()"]
        ExactMatch["exact_match: bool"]
        FuzzyMatch["fuzzy_match_lib.fuzzy_match()"]
    end
    
    subgraph "Metadata Retrieval"
        GetFileList["get_file_list_with_metadata()"]
        ParseOutput["Parse ls -ll -au output"]
        FileMetadata["FileWithMetadata objects"]
    end
    
    subgraph "ADB Operations"
        CatCommand["adb shell cat file_path"]
        LsCommand["adb shell ls directory -ll -au"]
    end
    
    CheckContent --> CatCommand
    CatCommand --> ExactMatch
    CatCommand --> FuzzyMatch
    
    GetFileList --> LsCommand
    LsCommand --> ParseOutput
    ParseOutput --> FileMetadata
```

Sources: [android_world/utils/file_utils.py:555-588](), [android_world/utils/file_utils.py:495-553]()

### File Listing and Metadata Parsing

The `get_file_list_with_metadata()` function parses the output of `ls -ll -au` commands to extract comprehensive file information:

```
-rw-rw---- 1 u0_a158 media_rw 0 2023-11-28 23:17:43.176000000 +0000 filename.txt
```

The parser extracts:
- File permissions and type (first character `-` indicates regular file)
- File size (bytes)
- Modification timestamp (ISO format)
- File name (preserving spaces)

Sources: [android_world/utils/file_utils.py:524-548]()

## Integration with AndroidWorld Systems

The file operations system integrates with multiple AndroidWorld components to provide comprehensive device interaction capabilities.

### System Integration Points

| Integration Point | Purpose | Related Components |
|-------------------|---------|-------------------|
| `adb_utils` | Low-level ADB command execution | All file operations |
| `env_interface.AndroidEnvInterface` | Environment abstraction | Device communication |
| `fuzzy_match_lib` | Content comparison | File validation |
| Task validation systems | Success criteria checking | Various task types |
| User data generation | Synthetic content creation | Test data management |

The file utilities serve as a foundational layer for many AndroidWorld operations, particularly in task setup, validation, and data management scenarios.

Sources: [android_world/utils/file_utils.py:29-35](), [android_world/utils/file_utils.py:583-585]()

---

# Page: AI Agents and Intelligence

# AI Agents and Intelligence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/agents/base_agent.py](android_world/agents/base_agent.py)
- [android_world/agents/infer.py](android_world/agents/infer.py)
- [android_world/agents/infer_test.py](android_world/agents/infer_test.py)
- [android_world/agents/m3a.py](android_world/agents/m3a.py)
- [android_world/agents/m3a_utils.py](android_world/agents/m3a_utils.py)
- [android_world/agents/random_agent.py](android_world/agents/random_agent.py)
- [android_world/agents/random_agent_test.py](android_world/agents/random_agent_test.py)
- [android_world/agents/t3a.py](android_world/agents/t3a.py)

</details>



This document covers the autonomous agent system in AndroidWorld that enables AI models to interact with Android devices through natural language goals. The system provides a flexible framework for building agents that can perceive device state, reason about actions, and execute tasks step-by-step.

For information about the environment interface that agents interact with, see [Environment and Device Control](#2.2). For details on the JSON action system that agents use to control devices, see [JSON Actions and Actuation System](#3.2). For guidance on creating custom agents, see [Creating Custom Agents](#4.3).

## Agent Architecture Overview

The AndroidWorld agent system is built around a flexible base class architecture that supports different types of AI agents with varying capabilities and modalities.

```mermaid
classDiagram
    class EnvironmentInteractingAgent {
        <<abstract>>
        +env: AsyncEnv
        +name: str
        +transition_pause: float
        +step(goal: str) AgentInteractionResult*
        +reset(go_home: bool)
        +get_post_transition_state() State
    }
    
    class AgentInteractionResult {
        +done: bool
        +data: dict[str, Any]
    }
    
    class M3A {
        +llm: MultimodalLlmWrapper
        +history: list[dict]
        +additional_guidelines: list[str]
        +step(goal: str) AgentInteractionResult
        +set_task_guidelines(guidelines: list[str])
    }
    
    class T3A {
        +llm: LlmWrapper
        +history: list[dict]
        +additional_guidelines: list[str]
        +step(goal: str) AgentInteractionResult
        +set_task_guidelines(guidelines: list[str])
    }
    
    class RandomAgent {
        +verbose: bool
        +step(goal: str) AgentInteractionResult
    }
    
    EnvironmentInteractingAgent <|-- M3A
    EnvironmentInteractingAgent <|-- T3A
    EnvironmentInteractingAgent <|-- RandomAgent
    EnvironmentInteractingAgent --> AgentInteractionResult
```

**Sources:** [android_world/agents/base_agent.py:40-136](), [android_world/agents/m3a.py:334-609](), [android_world/agents/t3a.py:272-487](), [android_world/agents/random_agent.py:79-114]()

The base `EnvironmentInteractingAgent` class defines the core interface that all agents must implement. Each agent has a `step()` method that receives a natural language goal and returns an `AgentInteractionResult` indicating whether the session is complete and providing data about the interaction.

| Agent Type | Modality | LLM Requirement | Primary Use Case |
|------------|----------|-----------------|------------------|
| M3A | Multimodal | Vision + Text | Full autonomous operation with visual understanding |
| T3A | Text-only | Text-only | Operation with accessibility descriptions |
| RandomAgent | None | None | Testing and baseline comparisons |

## LLM Integration Architecture

The system abstracts LLM interactions through wrapper interfaces that support both text-only and multimodal language models.

```mermaid
graph TB
    subgraph "LLM Wrapper Interface"
        LlmWrapper["LlmWrapper (Abstract)"]
        MultimodalLlmWrapper["MultimodalLlmWrapper (Abstract)"]
    end
    
    subgraph "Concrete Implementations"
        GeminiGcpWrapper["GeminiGcpWrapper"]
        Gpt4Wrapper["Gpt4Wrapper"]
    end
    
    subgraph "Agent Integration"
        M3A["M3A Agent"]
        T3A["T3A Agent"]
    end
    
    subgraph "External Services"
        GeminiAPI["Gemini API (GCP_API_KEY)"]
        OpenAIAPI["OpenAI API (OPENAI_API_KEY)"]
    end
    
    LlmWrapper --> GeminiGcpWrapper
    LlmWrapper --> Gpt4Wrapper
    MultimodalLlmWrapper --> GeminiGcpWrapper
    MultimodalLlmWrapper --> Gpt4Wrapper
    
    M3A --> MultimodalLlmWrapper
    T3A --> LlmWrapper
    
    GeminiGcpWrapper --> GeminiAPI
    Gpt4Wrapper --> OpenAIAPI
```

**Sources:** [android_world/agents/infer.py:52-342](), [android_world/agents/m3a.py:340-341](), [android_world/agents/t3a.py:278]()

### LLM Wrapper Classes

The `LlmWrapper` abstract class [android_world/agents/infer.py:52-68]() defines the interface for text-only LLMs with a `predict()` method that returns a tuple of `(text_output, is_safe, raw_response)`. The `MultimodalLlmWrapper` [android_world/agents/infer.py:70-86]() extends this with a `predict_mm()` method that accepts both text prompts and image arrays.

Both `GeminiGcpWrapper` [android_world/agents/infer.py:104-242]() and `Gpt4Wrapper` [android_world/agents/infer.py:244-342]() implement both interfaces, supporting retry logic, safety filtering, and error handling. The wrappers handle API key management through environment variables (`GCP_API_KEY` and `OPENAI_API_KEY`).

## M3A: Multimodal Autonomous Agent

The M3A (Multimodal Autonomous Agent for Android) represents the flagship agent implementation that uses vision-language models to interact with Android devices through visual understanding.

### Action Selection and Execution Flow

```mermaid
flowchart TD
    A["step(goal: str)"] --> B["get_post_transition_state()"]
    B --> C["Generate UI Element Descriptions"]
    C --> D["Create Screenshot with SOM Marks"]
    D --> E["Build Action Selection Prompt"]
    E --> F["llm.predict_mm(prompt, [screenshot, marked_screenshot])"]
    F --> G["parse_reason_action_output()"]
    G --> H{"Valid Action?"}
    H -->|No| I["Return Error in AgentInteractionResult"]
    H -->|Yes| J["Convert to JSONAction"]
    J --> K{"Status Action?"}
    K -->|Yes| L["Return Done=True"]
    K -->|No| M["env.execute_action()"]
    M --> N["Wait and Get New State"]
    N --> O["Generate Summary Prompt"]
    O --> P["llm.predict_mm(summary_prompt, [before, after])"]
    P --> Q["Add to History"]
    Q --> R["Return AgentInteractionResult"]
```

**Sources:** [android_world/agents/m3a.py:368-609](), [android_world/agents/m3a_utils.py:253-279]()

### Prompt Engineering System

M3A uses sophisticated prompt templates that provide comprehensive instructions for Android device interaction. The system includes two main prompt types:

1. **Action Selection Prompt** [android_world/agents/m3a.py:151-169](): Combines the base prompt prefix with current goal, action history, UI element descriptions, and task-specific guidelines.

2. **Summarization Prompt** [android_world/agents/m3a.py:172-201](): Used to generate concise summaries of each step for inclusion in future action history.

The prompts include detailed guidance on:
- Available action types (click, input_text, scroll, navigate_home, etc.)
- UI element interaction using numeric indices
- Text manipulation operations
- Error handling and task completion criteria

### Visual Processing with SOM

M3A implements Set-of-Mark (SOM) visual processing [android_world/agents/m3a_utils.py:142-217]() by adding numbered bounding boxes to UI elements in screenshots. The `add_ui_element_mark()` function overlays green rectangles with white-background numeric labels at the top-left corner of each interactable element.

## T3A: Text-Only Autonomous Agent

The T3A (Text-only Autonomous Agent for Android) provides equivalent functionality to M3A but operates using only textual descriptions of the UI state, making it suitable for text-only language models.

### Text-Based UI Understanding

```mermaid
graph LR
    A["UI Elements"] --> B["validate_ui_element()"]
    B --> C["_generate_ui_elements_description_list_full()"]
    C --> D["Text Descriptions"]
    D --> E["Action Selection Prompt"]
    E --> F["llm.predict()"]
    F --> G["Action Execution"]
```

**Sources:** [android_world/agents/t3a.py:186-203](), [android_world/agents/m3a_utils.py:529-557]()

T3A converts UI elements into detailed text descriptions [android_world/agents/t3a.py:200-202]() that include all relevant properties (text, content_description, hint_text, clickability, etc.). This approach allows text-only models to understand the interface structure without visual processing.

### Prompt Structure Differences

While T3A uses similar prompt templates to M3A, key differences include:
- No visual screenshots in LLM calls
- UI elements referenced by textual descriptions rather than visual marks
- Simplified summarization that compares before/after text descriptions

The action execution flow [android_world/agents/t3a.py:301-486]() follows the same pattern as M3A but relies entirely on textual state representations.

## Supporting Utilities and Infrastructure

### JSON Action Parsing

The `m3a_utils.py` module provides critical utilities for parsing LLM outputs into structured actions:

- `parse_reason_action_output()` [android_world/agents/m3a_utils.py:253-279](): Extracts reason and action from LLM responses using regex patterns
- `extract_json()` [android_world/agents/m3a_utils.py:281-302](): Safely parses JSON objects from text using `ast.literal_eval()`

### Result Analysis and Debugging

The system includes comprehensive tools for analyzing agent performance:

- `generate_eval_html_report()` [android_world/agents/m3a_utils.py:415-476](): Creates detailed HTML reports with screenshots and step-by-step analysis
- `encode_image_for_html()` [android_world/agents/m3a_utils.py:239-251](): Converts screenshot arrays to base64-encoded HTML-embeddable format

### Testing Infrastructure

The `RandomAgent` [android_world/agents/random_agent.py:79-114]() provides a baseline for testing and comparison:

- Generates random actions weighted toward click interactions
- Useful for stress testing the environment and measuring random baseline performance
- Implements the same `EnvironmentInteractingAgent` interface for consistent evaluation

**Sources:** [android_world/agents/random_agent.py:24-77](), [android_world/agents/m3a_utils.py:415-527](), [android_world/agents/m3a_utils.py:239-251]()

---

# Page: M3A and T3A Agent Implementations

# M3A and T3A Agent Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/agents/m3a.py](android_world/agents/m3a.py)
- [android_world/agents/m3a_utils.py](android_world/agents/m3a_utils.py)
- [android_world/agents/random_agent.py](android_world/agents/random_agent.py)
- [android_world/agents/random_agent_test.py](android_world/agents/random_agent_test.py)
- [android_world/agents/t3a.py](android_world/agents/t3a.py)

</details>



This document covers the implementation of AndroidWorld's two primary AI agents: M3A (Multimodal Autonomous Agent for Android) and T3A (Text-only Autonomous Agent for Android). These agents use large language models to perform autonomous interactions with Android devices through structured action selection and execution.

For information about the base agent framework and environment interaction patterns, see [AI Agents and Intelligence](#4). For details on LLM integration and inference systems, see [LLM Integration and Inference](#4.2).

## Agent Architecture Overview

Both M3A and T3A inherit from `EnvironmentInteractingAgent` and follow a similar execution pattern with key differences in their observation processing and LLM interaction modalities.

### Agent Class Hierarchy

```mermaid
classDiagram
    class EnvironmentInteractingAgent {
        +env: AsyncEnv
        +name: str
        +reset(go_home_on_reset: bool)
        +step(goal: str) AgentInteractionResult
        +get_post_transition_state()
    }
    
    class M3A {
        +llm: MultimodalLlmWrapper
        +history: list
        +additional_guidelines: list[str]
        +wait_after_action_seconds: float
        +set_task_guidelines(guidelines: list[str])
        +step(goal: str) AgentInteractionResult
    }
    
    class T3A {
        +llm: LlmWrapper
        +history: list
        +additional_guidelines: list[str]
        +set_task_guidelines(guidelines: list[str])
        +step(goal: str) AgentInteractionResult
    }
    
    class RandomAgent {
        +_verbose: bool
        +step(goal: str) AgentInteractionResult
    }
    
    EnvironmentInteractingAgent <|-- M3A
    EnvironmentInteractingAgent <|-- T3A
    EnvironmentInteractingAgent <|-- RandomAgent
```

**Sources:** [android_world/agents/m3a.py:334-609](), [android_world/agents/t3a.py:272-487](), [android_world/agents/random_agent.py:79-114](), [android_world/agents/base_agent.py]()

### Agent-Environment Interaction Flow

```mermaid
sequenceDiagram
    participant Agent as "M3A/T3A Agent"
    participant LLM as "LLM Wrapper"
    participant Env as "AsyncEnv"
    participant Device as "Android Device"
    
    Agent->>Env: get_post_transition_state()
    Env->>Device: capture_screenshot()
    Env->>Device: get_ui_elements()
    Device-->>Env: State data
    Env-->>Agent: EnvState
    
    Agent->>Agent: generate_action_prompt()
    Agent->>LLM: predict_mm() / predict()
    LLM-->>Agent: action_output
    
    Agent->>Agent: parse_reason_action_output()
    Agent->>Env: execute_action(JSONAction)
    Env->>Device: perform_action()
    
    Agent->>Env: get_post_transition_state()
    Agent->>LLM: predict_mm() / predict() [summarization]
    LLM-->>Agent: summary
    Agent->>Agent: append to history
```

**Sources:** [android_world/agents/m3a.py:368-608](), [android_world/agents/t3a.py:301-486]()

## M3A (Multimodal Agent) Implementation

The M3A agent processes both visual and textual information through multimodal LLM calls, using screenshot analysis with UI element marking for precise interaction.

### Key Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `MultimodalLlmWrapper` | Vision + text LLM interface | [android_world/agents/m3a.py:340]() |
| UI Element Marking | Visual annotation of interactive elements | [android_world/agents/m3a_utils.py:142-217]() |
| Screenshot Processing | Before/after state capture with labels | [android_world/agents/m3a.py:395-562]() |
| Action Prompt Template | Multimodal prompt structure | [android_world/agents/m3a.py:151-169]() |

### M3A Step Execution Data Flow

```mermaid
flowchart TD
    GetState["get_post_transition_state()"] --> ProcessUI["process_ui_elements()"]
    ProcessUI --> MarkElements["add_ui_element_mark()"]
    MarkElements --> GeneratePrompt["_action_selection_prompt()"]
    
    GeneratePrompt --> LLMCall["llm.predict_mm(prompt, screenshots)"]
    LLMCall --> ParseOutput["parse_reason_action_output()"]
    ParseOutput --> ValidateAction["validate_action_index()"]
    
    ValidateAction --> ExecuteAction["env.execute_action()"]
    ExecuteAction --> WaitStabilize["time.sleep(wait_after_action_seconds)"]
    WaitStabilize --> GetAfterState["get_post_transition_state()"]
    
    GetAfterState --> ProcessAfterUI["add_ui_element_mark() for after"]
    ProcessAfterUI --> AddLabels["add_screenshot_label()"]
    AddLabels --> SummaryPrompt["_summarize_prompt()"]
    SummaryPrompt --> SummaryLLM["llm.predict_mm() for summary"]
    SummaryLLM --> UpdateHistory["history.append(step_data)"]
```

**Sources:** [android_world/agents/m3a.py:368-608](), [android_world/agents/m3a_utils.py:142-217]()

### M3A Prompt Structure

The M3A agent uses comprehensive prompts that include both visual and textual guidance:

```
PROMPT_PREFIX: Basic agent capabilities and action types
ACTION_SELECTION_PROMPT_TEMPLATE: Goal + history + UI elements + guidelines
SUMMARY_PROMPT_TEMPLATE: Before/after analysis for step summarization
GUIDANCE: Detailed behavioral guidelines and best practices
```

**Sources:** [android_world/agents/m3a.py:28-201]()

### Visual Processing Pipeline

```mermaid
flowchart LR
    RawScreenshot["state.pixels"] --> CopyBefore["before_screenshot.copy()"]
    CopyBefore --> MarkUI["add_ui_element_mark()"]
    MarkUI --> ValidateElements["validate_ui_element()"]
    ValidateElements --> CoordinateConvert["_logical_to_physical()"]
    CoordinateConvert --> DrawBounds["cv2.rectangle()"]
    DrawBounds --> AddIndex["cv2.putText()"]
    AddIndex --> FinalScreenshot["before_screenshot_with_som"]
    
    FinalScreenshot --> LLMInput["llm.predict_mm([raw, marked])"]
```

**Sources:** [android_world/agents/m3a.py:395-407](), [android_world/agents/m3a_utils.py:142-217]()

## T3A (Text-only Agent) Implementation

The T3A agent operates on textual representations of UI elements without visual processing, using text-only LLM interactions.

### Key Differences from M3A

| Aspect | T3A | M3A |
|--------|-----|-----|
| LLM Type | `LlmWrapper` (text-only) | `MultimodalLlmWrapper` |
| UI Processing | Text descriptions only | Visual + text with marking |
| State Capture | Screenshots for visualization only | Screenshots for LLM input |
| Prompt Structure | Text-based UI element lists | Visual + text combined |

### T3A UI Element Processing

The T3A agent generates comprehensive textual descriptions of UI elements:

```python
def _generate_ui_elements_description_list_full(
    ui_elements: list[representation_utils.UIElement],
    screen_width_height_px: tuple[int, int],
) -> str
```

**Sources:** [android_world/agents/t3a.py:186-203]()

### T3A Step Execution Flow

```mermaid
flowchart TD
    GetState["get_post_transition_state()"] --> GenerateUIDesc["_generate_ui_elements_description_list_full()"]
    GenerateUIDesc --> ActionPrompt["_action_selection_prompt()"]
    ActionPrompt --> LLMCall["llm.predict(action_prompt)"]
    
    LLMCall --> ParseOutput["parse_reason_action_output()"]
    ParseOutput --> ValidateIndex["validate_action_index()"]
    ValidateIndex --> ExecuteAction["env.execute_action()"]
    
    ExecuteAction --> GetAfterState["get_post_transition_state()"]
    GetAfterState --> GenerateAfterDesc["_generate_ui_elements_description_list_full()"]
    GenerateAfterDesc --> SummaryPrompt["_summarize_prompt()"]
    SummaryPrompt --> SummaryLLM["llm.predict(summary_prompt)"]
    SummaryLLM --> UpdateHistory["history.append(step_data)"]
```

**Sources:** [android_world/agents/t3a.py:301-486]()

## Common Components and Utilities

Both agents share several utility functions and patterns through the `m3a_utils` module and common base functionality.

### Shared Utility Functions

| Function | Purpose | Usage |
|----------|---------|-------|
| `parse_reason_action_output()` | Extract reason and action from LLM response | Both M3A and T3A |
| `extract_json()` | Parse JSON from string responses | Action validation |
| `validate_ui_element()` | Filter invalid UI elements | Element processing |
| `TRIGGER_SAFETY_CLASSIFIER` | Handle LLM safety responses | Safety handling |

**Sources:** [android_world/agents/m3a_utils.py:253-302](), [android_world/agents/m3a_utils.py:529-558]()

### Action Validation and Error Handling

```mermaid
flowchart TD
    LLMOutput["LLM Output"] --> ParseReasonAction["parse_reason_action_output()"]
    ParseReasonAction --> CheckFormat{"Format Valid?"}
    
    CheckFormat -->|No| ErrorSummary["Add error to summary"]
    CheckFormat -->|Yes| ConvertJSON["JSONAction(**extract_json())"]
    
    ConvertJSON --> ValidateIndex{"Index Valid?"}
    ValidateIndex -->|No| IndexError["Index out of range error"]
    ValidateIndex -->|Yes| ExecuteAction["execute_action()"]
    
    ExecuteAction --> CheckSuccess{"Execution Success?"}
    CheckSuccess -->|No| ExecutionError["Execution error summary"]
    CheckSuccess -->|Yes| ContinueFlow["Continue to summarization"]
```

**Sources:** [android_world/agents/m3a.py:437-477](), [android_world/agents/t3a.py:353-389]()

## Step Data Management and History

Both agents maintain detailed step data and history for context and debugging purposes.

### Step Data Structure

```python
step_data = {
    # M3A specific
    'raw_screenshot': None,
    'before_screenshot_with_som': None,
    'after_screenshot_with_som': None,
    
    # T3A specific  
    'before_screenshot': None,
    'after_screenshot': None,
    'before_element_list': None,
    'after_element_list': None,
    
    # Common fields
    'action_prompt': None,
    'action_output': None,
    'action_raw_response': None,
    'summary_prompt': None,
    'summary': None,
    'summary_raw_response': None,
}
```

**Sources:** [android_world/agents/m3a.py:369-382](), [android_world/agents/t3a.py:302-313]()

### History Management

Both agents maintain a history list that tracks step summaries for context in future action selection:

```python
def step(self, goal: str) -> base_agent.AgentInteractionResult:
    # ... action selection and execution ...
    
    step_data['summary'] = f'Action selected: {action}. {summary}'
    self.history.append(step_data)
    
    return base_agent.AgentInteractionResult(done, step_data)
```

**Sources:** [android_world/agents/m3a.py:604-608](), [android_world/agents/t3a.py:481-486]()

## Integration with LLM Services

Both agents integrate with different LLM wrapper types but follow similar patterns for prompt construction and response handling.

### LLM Integration Patterns

```mermaid
flowchart TD
    Agent["M3A/T3A Agent"] --> LLMWrapper["LlmWrapper / MultimodalLlmWrapper"]
    LLMWrapper --> LLMService["GPT-4 / Gemini / etc."]
    
    Agent --> PromptConstruction["Construct prompt with goal, history, UI state"]
    PromptConstruction --> LLMCall["predict() / predict_mm()"]
    LLMCall --> SafetyCheck["Check is_safe flag"]
    SafetyCheck --> ResponseParsing["parse_reason_action_output()"]
    ResponseParsing --> ActionExecution["Convert to JSONAction"]
```

**Sources:** [android_world/agents/m3a.py:419-435](), [android_world/agents/t3a.py:338-351]()

### Safety Handling

Both agents handle LLM safety classifier triggers consistently:

```python
if is_safe == False:  # is_safe could be None
    action_output = f"""Reason: {m3a_utils.TRIGGER_SAFETY_CLASSIFIER}
Action: {{"action_type": "status", "goal_status": "infeasible"}}"""
```

**Sources:** [android_world/agents/m3a.py:427-430](), [android_world/agents/t3a.py:342-345]()

---

# Page: LLM Integration and Inference

# LLM Integration and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/agents/base_agent.py](android_world/agents/base_agent.py)
- [android_world/agents/infer.py](android_world/agents/infer.py)
- [android_world/agents/infer_test.py](android_world/agents/infer_test.py)

</details>



This document covers the LLM (Large Language Model) integration system in AndroidWorld, which provides a unified interface for integrating various language models including GPT-4 and Google Gemini. This system enables AI agents to make decisions and generate actions based on natural language goals and visual observations from Android devices.

The LLM integration layer serves as an abstraction between the agent decision-making logic and specific model APIs, supporting both text-only and multimodal inference. For information about how agents use these LLM wrappers, see [M3A and T3A Agent Implementations](#4.1). For details on creating custom agents that leverage these interfaces, see [Creating Custom Agents](#4.3).

## Architecture Overview

The LLM integration system follows an abstract interface pattern with concrete implementations for different model providers. The system supports both text-only and multimodal inference capabilities.

```mermaid
graph TB
    subgraph "Agent Layer"
        M3A["M3A Agent"]
        T3A["T3A Agent"]
        BaseAgent["EnvironmentInteractingAgent"]
    end
    
    subgraph "LLM Abstraction Layer"
        LlmWrapper["LlmWrapper (ABC)"]
        MultimodalLlmWrapper["MultimodalLlmWrapper (ABC)"]
    end
    
    subgraph "Concrete Implementations"
        GeminiGcpWrapper["GeminiGcpWrapper"]
        Gpt4Wrapper["Gpt4Wrapper"]
    end
    
    subgraph "External APIs"
        GeminiAPI["Google Gemini API"]
        OpenAIAPI["OpenAI GPT-4 API"]
    end
    
    subgraph "Image Processing"
        ImageUtils["array_to_jpeg_bytes()"]
        ImageConversion["image_to_jpeg_bytes()"]
    end
    
    M3A --> MultimodalLlmWrapper
    T3A --> LlmWrapper
    BaseAgent --> M3A
    BaseAgent --> T3A
    
    LlmWrapper <|.. GeminiGcpWrapper
    LlmWrapper <|.. Gpt4Wrapper
    MultimodalLlmWrapper <|.. GeminiGcpWrapper
    MultimodalLlmWrapper <|.. Gpt4Wrapper
    
    GeminiGcpWrapper --> GeminiAPI
    Gpt4Wrapper --> OpenAIAPI
    
    GeminiGcpWrapper --> ImageUtils
    Gpt4Wrapper --> ImageUtils
    ImageUtils --> ImageConversion
```

**Sources:** [android_world/agents/infer.py:52-342](), [android_world/agents/base_agent.py:40-136]()

## Abstract Interfaces

The system defines two abstract base classes that establish the contract for LLM integration:

### LlmWrapper Interface

The `LlmWrapper` class provides the interface for text-only language model inference:

| Method | Parameters | Returns | Purpose |
|--------|------------|---------|---------|
| `predict()` | `text_prompt: str` | `tuple[str, Optional[bool], Any]` | Generate text response from prompt |

### MultimodalLlmWrapper Interface

The `MultimodalLlmWrapper` class extends LLM capabilities to handle both text and image inputs:

| Method | Parameters | Returns | Purpose |
|--------|------------|---------|---------|
| `predict_mm()` | `text_prompt: str, images: list[np.ndarray]` | `tuple[str, Optional[bool], Any]` | Generate response from text + images |

Both interfaces return a tuple containing:
- **Text output**: The generated response string
- **Safety flag**: `True` if safe, `False` if unsafe, `None` if unknown
- **Raw response**: The complete API response object

**Sources:** [android_world/agents/infer.py:52-86]()

## Concrete Implementations

### GeminiGcpWrapper

The `GeminiGcpWrapper` implements both interfaces for Google's Gemini models via the GCP API:

```mermaid
graph LR
    subgraph "GeminiGcpWrapper Configuration"
        ModelName["model_name"]
        Temperature["temperature: float = 0.0"]
        TopP["top_p: float = 0.95"]
        MaxRetry["max_retry: int = 3"]
        SafetyChecks["enable_safety_checks: bool = True"]
    end
    
    subgraph "Core Methods"
        PredictMethod["predict()"]
        PredictMMMethod["predict_mm()"]
        GenerateMethod["generate()"]
        IsSafe["is_safe()"]
    end
    
    subgraph "Safety Configuration"
        SafetySettings["SAFETY_SETTINGS_BLOCK_NONE"]
        HarmCategories["HarmCategory.HARM_CATEGORY_*"]
    end
    
    ModelName --> PredictMethod
    Temperature --> PredictMethod
    TopP --> PredictMethod
    MaxRetry --> PredictMethod
    SafetyChecks --> SafetySettings
    SafetySettings --> PredictMMMethod
    IsSafe --> PredictMMMethod
```

Key features:
- **API Key**: Requires `GCP_API_KEY` environment variable
- **Safety Controls**: Configurable safety settings with `SAFETY_SETTINGS_BLOCK_NONE` for unrestricted generation
- **Generation Config**: Supports temperature and top_p parameters via `GenerationConfig`

**Sources:** [android_world/agents/infer.py:104-242]()

### Gpt4Wrapper

The `Gpt4Wrapper` implements both interfaces for OpenAI's GPT-4 models:

```mermaid
graph LR
    subgraph "Gpt4Wrapper Configuration"
        ModelName["model_name: str"]
        Temperature["temperature: float = 0.0"]
        MaxRetry["max_retry: int = 3"]
        APIKey["OPENAI_API_KEY"]
    end
    
    subgraph "Request Construction"
        Headers["Authorization Header"]
        Payload["JSON Payload"]
        ImageEncoding["base64 Image Encoding"]
    end
    
    subgraph "API Interaction"
        HTTPPost["requests.post()"]
        RetryLogic["Exponential Backoff"]
        ResponseParsing["JSON Response Parsing"]
    end
    
    ModelName --> Payload
    Temperature --> Payload
    APIKey --> Headers
    ImageEncoding --> Payload
    Headers --> HTTPPost
    Payload --> HTTPPost
    HTTPPost --> RetryLogic
    RetryLogic --> ResponseParsing
```

Key features:
- **API Key**: Requires `OPENAI_API_KEY` environment variable
- **Image Encoding**: Uses base64 encoding for multimodal inputs via `encode_image()`
- **HTTP Client**: Direct HTTP requests to OpenAI's chat completions endpoint
- **Token Limit**: Fixed 1000 max_tokens limit

**Sources:** [android_world/agents/infer.py:244-342]()

## Image Processing and Multimodal Support

The system provides utilities for converting image data between different formats required by various APIs:

```mermaid
graph TB
    subgraph "Input Formats"
        NumpyArray["np.ndarray"]
        PILImage["PIL.Image.Image"]
    end
    
    subgraph "Conversion Pipeline"
        ArrayToJpeg["array_to_jpeg_bytes()"]
        ImageToJpeg["image_to_jpeg_bytes()"]
        Base64Encoding["Gpt4Wrapper.encode_image()"]
    end
    
    subgraph "API Formats"
        GeminiFormat["PIL.Image for Gemini"]
        GPTFormat["base64 string for GPT-4"]
    end
    
    NumpyArray --> ArrayToJpeg
    PILImage --> ImageToJpeg
    ArrayToJpeg --> ImageToJpeg
    ImageToJpeg --> Base64Encoding
    
    NumpyArray --> GeminiFormat
    Base64Encoding --> GPTFormat
```

### Image Conversion Functions

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `array_to_jpeg_bytes()` | `np.ndarray` | `bytes` | Convert numpy array to JPEG bytes |
| `image_to_jpeg_bytes()` | `PIL.Image.Image` | `bytes` | Convert PIL image to JPEG bytes |
| `Gpt4Wrapper.encode_image()` | `np.ndarray` | `str` | Convert to base64 for GPT-4 API |

**Sources:** [android_world/agents/infer.py:37-50](), [android_world/agents/infer.py:274-275]()

## Error Handling and Retry Mechanisms

Both LLM wrappers implement robust error handling with exponential backoff retry strategies:

### Retry Configuration

| Implementation | Max Retries | Initial Delay | Backoff Strategy |
|----------------|-------------|---------------|------------------|
| `GeminiGcpWrapper` | 5 (max) | 1.0s | Exponential (2x) |
| `Gpt4Wrapper` | 5 (max) | 20s | Exponential (2x) |

### Error Response Handling

```mermaid
graph TD
    APICall["API Call"]
    Success["Successful Response"]
    Exception["Exception Caught"]
    RetryCheck["Retries < max_retry?"]
    Wait["time.sleep(retry_delay)"]
    IncrementDelay["retry_delay *= 2"]
    ErrorReturn["Return ERROR_CALLING_LLM"]
    
    APICall --> Success
    APICall --> Exception
    Exception --> RetryCheck
    RetryCheck -->|Yes| Wait
    RetryCheck -->|No| ErrorReturn
    Wait --> IncrementDelay
    IncrementDelay --> APICall
    Success --> Return["Return response"]
```

The system returns the constant `ERROR_CALLING_LLM` when all retry attempts are exhausted.

**Sources:** [android_world/agents/infer.py:159-183](), [android_world/agents/infer.py:313-341](), [android_world/agents/infer.py:34]()

## Safety and Content Filtering

### Gemini Safety Configuration

The `GeminiGcpWrapper` supports comprehensive safety filtering through the `SAFETY_SETTINGS_BLOCK_NONE` configuration:

| Harm Category | Setting |
|---------------|---------|
| `HARM_CATEGORY_HARASSMENT` | `BLOCK_NONE` |
| `HARM_CATEGORY_HATE_SPEECH` | `BLOCK_NONE` |
| `HARM_CATEGORY_SEXUALLY_EXPLICIT` | `BLOCK_NONE` |
| `HARM_CATEGORY_DANGEROUS_CONTENT` | `BLOCK_NONE` |

The `is_safe()` method checks if responses were blocked due to safety concerns by examining the `finish_reason` field for `FinishReason.SAFETY`.

**Sources:** [android_world/agents/infer.py:88-101](), [android_world/agents/infer.py:142-151]()

## Integration with Agent System

The LLM wrappers integrate with the agent system through the `EnvironmentInteractingAgent` base class:

```mermaid
graph TB
    subgraph "Agent Execution Flow"
        AgentStep["agent.step(goal)"]
        GetState["get_post_transition_state()"]
        LLMInference["llm.predict() or llm.predict_mm()"]
        ActionGeneration["Generate JSONAction"]
        Execute["Execute on Environment"]
    end
    
    subgraph "State Processing"
        Screenshot["Screenshot Capture"]
        UIElements["UI Element Extraction"]
        TextPrompt["Text Prompt Construction"]
    end
    
    AgentStep --> GetState
    GetState --> Screenshot
    GetState --> UIElements
    Screenshot --> LLMInference
    UIElements --> TextPrompt
    TextPrompt --> LLMInference
    LLMInference --> ActionGeneration
    ActionGeneration --> Execute
```

Agents use the LLM wrappers during their `step()` method to generate actions based on:
- **Goal**: Natural language task description
- **Visual State**: Screenshot images (for multimodal agents)
- **UI Context**: Accessibility tree and UI elements

**Sources:** [android_world/agents/base_agent.py:101-127]()

## Testing Framework

The inference system includes comprehensive tests covering various scenarios:

### Test Coverage

| Test Case | Purpose | Mock Strategy |
|-----------|---------|---------------|
| `test_gemini_gcp` | Successful Gemini response | Mock `generate_content()` |
| `test_gemini_gcp_error` | Empty response handling | Mock empty candidates |
| `test_gemini_gcp_unsafe` | Safety filtering | Mock `SAFETY` finish reason |
| `test_gpt4v` | Successful GPT-4 response | Mock HTTP response |
| `test_gpt4v_retry` | Retry mechanism | Mock 429 then 200 response |

**Sources:** [android_world/agents/infer_test.py:27-136]()

---

# Page: Creating Custom Agents

# Creating Custom Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/agents/base_agent.py](android_world/agents/base_agent.py)
- [android_world/agents/infer.py](android_world/agents/infer.py)
- [android_world/agents/infer_test.py](android_world/agents/infer_test.py)
- [android_world/agents/m3a.py](android_world/agents/m3a.py)
- [android_world/agents/m3a_utils.py](android_world/agents/m3a_utils.py)
- [android_world/agents/random_agent.py](android_world/agents/random_agent.py)
- [android_world/agents/random_agent_test.py](android_world/agents/random_agent_test.py)
- [android_world/agents/t3a.py](android_world/agents/t3a.py)

</details>



This document provides technical guidance on creating custom agents within the Android World framework. It explains how to implement the `EnvironmentInteractingAgent` interface to create agents that can interact with the Android environment, process observations, and execute actions. For information about using existing agent implementations like M3A and T3A, refer to [M3A and T3A Agents](#4.1). For details on integrating LLMs with agents, see [LLM Integration](#4.2).

## Agent Framework Overview

Android World separates agent implementation from environment interactions through a well-defined interface. This separation allows developers to create various agent types while maintaining a consistent way to interact with the Android environment.

```mermaid
flowchart TD
    subgraph "Agent Framework"
        EnvironmentInteractingAgent["EnvironmentInteractingAgent"]
        M3A["M3A"]
        T3A["T3A"] 
        RandomAgent["RandomAgent"]
        CustomAgent["CustomAgent"]
    end
    
    subgraph "LLM Integration"
        LlmWrapper["LlmWrapper"]
        MultimodalLlmWrapper["MultimodalLlmWrapper"]
        GeminiGcpWrapper["GeminiGcpWrapper"]
        Gpt4Wrapper["Gpt4Wrapper"]
    end
    
    subgraph "Environment Interaction"
        AsyncEnv["interface.AsyncEnv"]
        JSONAction["json_action.JSONAction"]
        State["interface.State"]
    end
    
    subgraph "Task Execution"
        MinimalTaskRunner["minimal_task_runner.py"]
        RunPy["run.py"]
    end
    
    EnvironmentInteractingAgent --> M3A
    EnvironmentInteractingAgent --> T3A
    EnvironmentInteractingAgent --> RandomAgent
    EnvironmentInteractingAgent --> CustomAgent
    
    M3A --> MultimodalLlmWrapper
    T3A --> LlmWrapper
    CustomAgent --> LlmWrapper
    CustomAgent -.-> MultimodalLlmWrapper
    
    MultimodalLlmWrapper --> GeminiGcpWrapper
    MultimodalLlmWrapper --> Gpt4Wrapper
    LlmWrapper --> GeminiGcpWrapper
    LlmWrapper --> Gpt4Wrapper
    
    EnvironmentInteractingAgent --- AsyncEnv
    AsyncEnv --- State
    EnvironmentInteractingAgent --- JSONAction
    
    MinimalTaskRunner --> EnvironmentInteractingAgent
    RunPy --> EnvironmentInteractingAgent
```

Sources: [android_world/agents/base_agent.py:40-136](), [android_world/agents/infer.py:52-86](), [android_world/agents/m3a.py:334-609](), [android_world/agents/t3a.py:272-487](), [android_world/agents/random_agent.py:79-114]()

## The Base Agent Interface

The foundation of all agents in Android World is the `EnvironmentInteractingAgent` abstract base class. This class defines the contract that all agent implementations must fulfill.

### Key Methods and Properties

| Method/Property | Description | Required Implementation |
|-----------------|-------------|-------------------------|
| `__init__(env, name, transition_pause)` | Constructor that sets up the agent | Not required to override |
| `env` | Property that provides access to the environment | Getter/setter provided |
| `reset(go_home)` | Resets the agent state | Optional to override |
| `step(goal)` | Performs one step of agent action | **Required to implement** |
| `get_post_transition_state()` | Gets environment state after an action | Provided implementation |
| `set_max_steps(max_steps)` | Sets maximum steps for task | Provided implementation |
| `transition_pause` | Pause duration before state capture | Getter/setter provided |
| `name` | Agent name property | Getter/setter provided |

Sources: [android_world/agents/base_agent.py:40-136]()

### Agent Lifecycle

```mermaid
sequenceDiagram
    participant TaskRunner as "TaskEval / TaskRunner"
    participant Agent as "EnvironmentInteractingAgent"
    participant Env as "interface.AsyncEnv"
    
    TaskRunner->>Agent: reset(go_home_on_reset=False)
    Agent->>Env: reset(go_home)
    TaskRunner->>Agent: set_max_steps(max_steps)
    
    loop Until done or max_steps reached
        TaskRunner->>Agent: step(goal)
        Agent->>Agent: get_post_transition_state()
        Agent->>Env: get_state(wait_to_stabilize)
        Env-->>Agent: interface.State
        Agent->>Agent: Process observation
        Agent->>Env: execute_action(json_action)
        Agent-->>TaskRunner: AgentInteractionResult
    end
```

Sources: [android_world/agents/base_agent.py:97-116](), [android_world/agents/m3a.py:362-367](), [android_world/agents/t3a.py:293-296]()

## Implementing a Custom Agent

Creating a custom agent requires implementing the `EnvironmentInteractingAgent` abstract base class and, at minimum, the `step` method.

### Basic Agent Implementation Structure

```mermaid
classDiagram
    class EnvironmentInteractingAgent {
        <<abstract>>
        -_env: interface.AsyncEnv
        -_name: str  
        -_transition_pause: float
        -_max_steps: int
        +__init__(env, name, transition_pause)
        +reset(go_home_on_reset) void
        +get_post_transition_state() interface.State
        +set_max_steps(max_steps) void
        +step(goal)* AgentInteractionResult
        +env: interface.AsyncEnv
        +name: str
        +transition_pause: float
    }
    
    class CustomAgent {
        -_custom_state
        +__init__(env, name, custom_param)
        +reset(go_home_on_reset) void
        +step(goal) AgentInteractionResult
        -_process_observation(state) dict
        -_decide_action(observation, goal) json_action.JSONAction
    }
    
    class AgentInteractionResult {
        +done: bool
        +data: dict[str, Any]
    }
    
    EnvironmentInteractingAgent <|-- CustomAgent
    CustomAgent ..> AgentInteractionResult
    EnvironmentInteractingAgent ..> AgentInteractionResult
```

Sources: [android_world/agents/base_agent.py:26-38](), [android_world/agents/base_agent.py:40-136]()

### Implementation Steps

1. **Create a new class that inherits from `EnvironmentInteractingAgent`**:

Your agent class should inherit from the base agent class and implement the required methods:

```python
from android_world.agents import base_agent
from android_world.env import interface
from android_world.env import json_action

class MyCustomAgent(base_agent.EnvironmentInteractingAgent):
    def __init__(self, env: interface.AsyncEnv, name: str = "MyAgent", 
                 transition_pause: float = 1.0, custom_param: str = ""):
        super().__init__(env, name, transition_pause)
        self._custom_param = custom_param
        # Initialize any agent-specific state
        
    def reset(self, go_home_on_reset: bool = False) -> None:
        super().reset(go_home_on_reset)
        # Reset any agent-specific state
        
    def step(self, goal: str) -> base_agent.AgentInteractionResult:
        # Get the current state
        state = self.get_post_transition_state()
        
        # Process observations
        observations = self._process_observation(state)
        
        # Decide on an action based on observations and goal
        action = self._decide_action(observations, goal)
        
        # Execute the action on the environment
        try:
            self.env.execute_action(action)
        except Exception as e:
            # Handle execution errors
            return base_agent.AgentInteractionResult(
                done=False,
                data={"error": str(e), "action": action}
            )
        
        # Return result with appropriate data
        return base_agent.AgentInteractionResult(
            done=self._is_task_complete(),
            data={
                "observation": observations,
                "action": action,
                "state": state,
                # Any other data you want to include
            }
        )
        
    def _process_observation(self, state: interface.State) -> dict:
        # Process the state to extract relevant observations
        return {
            "ui_elements": state.ui_elements,
            "screenshot": state.pixels,
            "current_app": getattr(state, 'current_app', None)
        }
        
    def _decide_action(self, observation: dict, goal: str) -> json_action.JSONAction:
        # Implement decision logic
        # This is where your agent's intelligence goes
        pass
```

Sources: [android_world/agents/base_agent.py:40-136](), [android_world/agents/base_agent.py:26-38](), [android_world/agents/m3a.py:522-534]()

2. **Implement the core `step` method**:

The `step` method is the main entry point for agent execution. It should:
- Get the current state using `get_post_transition_state()`
- Process observations from the state
- Decide on an action based on the observations and the goal
- Execute the action
- Return an `AgentInteractionResult` with the `done` flag and relevant data

Sources: [android_world/agents/base_agent.py:118-127]()

### State Processing and Action Generation

When implementing a custom agent, you'll need to process the Android environment state and generate appropriate actions:

```mermaid
flowchart TD
    subgraph "Custom Agent Implementation"
        GetState["get_post_transition_state()"]
        ProcessState["_process_observation()"]
        DecideAction["_decide_action()"]
        CreateAction["json_action.JSONAction()"]
        ExecuteAction["env.execute_action()"]
        Return["AgentInteractionResult()"]
    end
    
    subgraph "interface.State Components"
        UI["ui_elements"]
        Screenshot["pixels"]
        PackageInfo["current_app"]
    end
    
    subgraph "json_action.JSONAction Types"
        Click["click"]
        LongPress["long_press"]
        InputText["input_text"]
        Scroll["scroll"]
        NavigateHome["navigate_home"]
        NavigateBack["navigate_back"]
        OpenApp["open_app"]
        Wait["wait"]
        Status["status"]
        Answer["answer"]
    end
    
    GetState --> ProcessState
    ProcessState --> UI
    ProcessState --> Screenshot
    ProcessState --> PackageInfo
    ProcessState --> DecideAction
    DecideAction --> CreateAction
    CreateAction --> Click
    CreateAction --> LongPress
    CreateAction --> InputText
    CreateAction --> Scroll
    CreateAction --> NavigateHome
    CreateAction --> NavigateBack
    CreateAction --> OpenApp
    CreateAction --> Wait
    CreateAction --> Status
    CreateAction --> Answer
    CreateAction --> ExecuteAction
    ExecuteAction --> Return
```

Sources: [android_world/agents/base_agent.py:101-116](), [android_world/agents/m3a.py:458-534](), [android_world/env/json_action.py]()

## Advanced Agent Implementations

For more complex agents, especially those that use LLMs for decision-making, you'll need to integrate with the LLM wrapper interfaces.

### Working with LLM Wrappers

Android World provides two abstract interfaces for working with language models:
- `infer.LlmWrapper`: For text-only LLM interactions
- `infer.MultimodalLlmWrapper`: For multimodal (text + image) LLM interactions

Concrete implementations available:
- `infer.GeminiGcpWrapper`: Supports both text-only and multimodal interactions
- `infer.Gpt4Wrapper`: Supports both text-only and multimodal interactions

To use these in your custom agent:

1. **Choose the appropriate wrapper interface**

```python
from android_world.agents import infer

class MyLLMAgent(base_agent.EnvironmentInteractingAgent):
    def __init__(self, env, name="MyLLMAgent", llm_wrapper=None):
        super().__init__(env, name)
        # Default to GeminiGcpWrapper if none provided
        self._llm = llm_wrapper or infer.GeminiGcpWrapper(
            model_name="gemini-pro", temperature=0.0
        )
```

Sources: [android_world/agents/infer.py:52-68](), [android_world/agents/infer.py:70-86](), [android_world/agents/infer.py:104-183](), [android_world/agents/infer.py:244-341]()

2. **Use the wrapper in your agent's step method**

```python
def step(self, goal: str) -> base_agent.AgentInteractionResult:
    # Get current state
    state = self.get_post_transition_state()
    
    # Construct prompt
    prompt = self._construct_prompt(state, goal)
    
    # Get LLM prediction
    if isinstance(self._llm, infer.MultimodalLlmWrapper):
        # For multimodal LLMs, include the screenshot
        prediction, is_safe, raw_response = self._llm.predict_mm(prompt, [state.pixels])
    else:
        # For text-only LLMs
        prediction, is_safe, raw_response = self._llm.predict(prompt)
    
    # Check safety and handle errors
    if is_safe == False:
        return base_agent.AgentInteractionResult(
            done=True,
            data={"error": "LLM safety classifier triggered"}
        )
    
    if not raw_response:
        raise RuntimeError('Error calling LLM')
    
    # Parse LLM response to get action
    action = self._parse_llm_response(prediction)
    
    # Execute action and return result
    self.env.execute_action(action)
    
    return base_agent.AgentInteractionResult(
        done=self._is_task_complete(),
        data={"prediction": prediction, "action": action}
    )
```

Sources: [android_world/agents/infer.py:152-183](), [android_world/agents/infer.py:283-341](), [android_world/agents/m3a.py:419-434](), [android_world/agents/t3a.py:338-348]()

### LLM Response Processing

Processing LLM responses often requires careful parsing to extract structured actions:

```python
def _parse_llm_response(self, llm_response: str) -> json_action.JSONAction:
    """Parse the LLM response to extract a structured action."""
    # Implement parsing logic based on your prompt format
    # Example: Extract action type and parameters from response
    # Return JSONAction object
```

The response format and parsing logic should be designed to extract well-formed JSONAction objects that can be executed on the Android environment.

Sources: [android_world/agents/seeact.py:195-222]()

## Running Custom Agents

Once you've implemented your custom agent, you can run it using the existing task evaluation framework or create simple execution loops:

### Using minimal_task_runner.py

```python
from android_world.agents import your_custom_agent
from android_world.env import interface
from android_world import minimal_task_runner

# Create environment
env = interface.AsyncEnv(...)

# Create your custom agent  
my_agent = your_custom_agent.MyCustomAgent(env, "CustomAgent")

# Run a single task
result = minimal_task_runner.run_single_task(
    agent=my_agent,
    goal="Your task instruction here",
    max_steps=10
)

# Process results
print(f"Task completed: {result.is_successful}")
print(f"Steps taken: {len(result.episode_data)}")
```

### Simple Agent Execution Loop

```python
# Manual execution loop
agent.reset(go_home_on_reset=True)
agent.set_max_steps(10)

goal = "Your task instruction here"
step_count = 0
max_steps = 10

while step_count < max_steps:
    result = agent.step(goal)
    step_count += 1
    
    if result.done:
        print(f"Task completed in {step_count} steps")
        break
    
    print(f"Step {step_count}: {result.data}")

print("Task execution finished")
```

Sources: [android_world/minimal_task_runner.py](), [android_world/agents/base_agent.py:94-136]()

### Agent Execution Flow

```mermaid
flowchart TD
    subgraph "Task Execution Loop"
        Start["Task Start"]
        AgentReset["agent.reset(go_home_on_reset)"]
        SetMaxSteps["agent.set_max_steps(max_steps)"]
        AgentStep["agent.step(goal)"]
        CheckDone{"result.done?"}
        CheckMaxSteps{"step_count >= max_steps?"}
        StepIncrement["step_count += 1"]
        Return["Return Results"]
    end
    
    Start --> AgentReset
    AgentReset --> SetMaxSteps
    SetMaxSteps --> AgentStep
    AgentStep --> StepIncrement
    StepIncrement --> CheckDone
    CheckDone -->|"True"| Return
    CheckDone -->|"False"| CheckMaxSteps
    CheckMaxSteps -->|"True"| Return
    CheckMaxSteps -->|"False"| AgentStep
```

Sources: [android_world/agents/base_agent.py:94-136](), [android_world/agents/m3a.py:362-367]()

## Example: Minimal Custom Agent

Here's an example of a minimal custom agent that implements the required functionality:

```python
from android_world.agents import base_agent
from android_world.env import interface
from android_world.env import json_action

class MinimalAgent(base_agent.EnvironmentInteractingAgent):
    def __init__(self, env: interface.AsyncEnv, name: str = "MinimalAgent"):
        super().__init__(env, name)
        self._steps_taken = 0
        
    def reset(self, go_home_on_reset: bool = False) -> None:
        super().reset(go_home_on_reset)
        self._steps_taken = 0
        
    def step(self, goal: str) -> base_agent.AgentInteractionResult:
        # Get current state
        state = self.get_post_transition_state()
        
        # Increment step counter
        self._steps_taken += 1
        
        # Simple action: click in the center of the screen
        logical_screen_size = self.env.logical_screen_size
        center_x = logical_screen_size[0] // 2
        center_y = logical_screen_size[1] // 2
        
        action = json_action.JSONAction(
            action_type="click",
            x=center_x,
            y=center_y
        )
        
        # Execute the action
        self.env.execute_action(action)
        
        # Return result (arbitrary stopping after 5 steps)
        return base_agent.AgentInteractionResult(
            done=self._steps_taken >= 5,
            data={
                "screenshot": state.pixels,
                "ui_elements": state.ui_elements,
                "action": action,
                "steps_taken": self._steps_taken
            }
        )
```

This minimal agent simply clicks the center of the screen for 5 steps before indicating completion.

Sources: [android_world/agents/base_agent.py:40-136](), [android_world/agents/random_agent.py:98-113](), [android_world/env/json_action.py]()

## Best Practices for Custom Agents

1. **Proper Error Handling**: Ensure your agent gracefully handles exceptions during state processing and action execution.

2. **Clear Step Termination Logic**: Implement clear logic for setting the `done` flag in `AgentInteractionResult` to indicate task completion.

3. **Comprehensive Data Collection**: Include relevant data in the `data` field of `AgentInteractionResult` to aid in debugging and performance analysis.

4. **Environment State Management**: Use `get_post_transition_state()` to get the most up-to-date environment state after actions.

5. **Efficient LLM Usage**: When using LLMs, craft efficient prompts and implement proper retry mechanisms for API failures.

6. **Testing**: Test your agent with a variety of tasks and starting conditions to ensure robust behavior.

Sources: [android_world/agents/base_agent.py:40-136](), [android_world/agents/infer.py:132-183](), [android_world/episode_runner.py:42-105]()

---

# Page: Task Development and Validation

# Task Development and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/task_evals/common_validators/file_validators_test.py](android_world/task_evals/common_validators/file_validators_test.py)
- [android_world/task_evals/miniwob/miniwob_base.py](android_world/task_evals/miniwob/miniwob_base.py)
- [android_world/task_evals/single/browser.py](android_world/task_evals/single/browser.py)
- [android_world/task_evals/task_eval.py](android_world/task_evals/task_eval.py)
- [android_world/task_evals/utils/receipt_generator.py](android_world/task_evals/utils/receipt_generator.py)
- [android_world/task_evals/utils/user_data_generation.py](android_world/task_evals/utils/user_data_generation.py)

</details>



This document covers the framework for developing custom tasks and validating their execution within AndroidWorld. It explains the `TaskEval` base class system, synthetic data generation utilities, and validation patterns used to create reliable benchmarks for autonomous Android agents.

For information about running existing tasks, see [Task Execution and Result Processing](#7.1). For examples of specific task implementations, see [Example Task Implementations](#8).

## TaskEval Framework

The foundation of AndroidWorld's task system is the `TaskEval` abstract base class, which defines the interface and lifecycle for all tasks. Every task must inherit from this class and implement specific abstract methods to define task behavior and success criteria.

### Core TaskEval Architecture

```mermaid
classDiagram
    class TaskEval {
        <<abstract>>
        +template: str
        +device_time: datetime
        +start_on_home_screen: bool
        +complexity*: float
        +app_names*: tuple[str]
        +schema*: dict[str, Any]
        +initialize_task(env)
        +is_successful(env): float
        +tear_down(env)
        +generate_random_params()*: dict[str, Any]
        +goal: str
        +params: dict[str, Any]
    }
    
    class BrowserTask {
        +app_names: ["chrome"]
        +complexity: 2
        +HTML: str
        +preamble: str
        +initialize_device_time(env)
    }
    
    class MiniWoBTask {
        +app_names: ["com.google.androidenv.miniwob"]
        +complexity: 3
        +start_on_home_screen: false
        +template: "Follow instructions: {utterance}"
    }
    
    class FileValidators {
        +CreateFile
        +DeleteFile
        +MoveFile
    }
    
    TaskEval <|-- BrowserTask
    TaskEval <|-- MiniWoBTask
    TaskEval <|-- FileValidators
    
    BrowserTask <|-- BrowserMaze
    BrowserTask <|-- BrowserMultiply
    BrowserTask <|-- BrowserDraw
```

**Sources:** [android_world/task_evals/task_eval.py:30-191](), [android_world/task_evals/single/browser.py:29-114](), [android_world/task_evals/miniwob/miniwob_base.py:67-142]()

### Task Lifecycle

Every task follows a standardized lifecycle managed by the `TaskEval` framework:

```mermaid
sequenceDiagram
    participant S as "Suite Runner"
    participant T as "TaskEval Instance"
    participant E as "AsyncEnv"
    participant D as "Android Device"
    
    S->>T: "generate_random_params()"
    T->>S: "Random parameters dict"
    S->>T: "TaskEval(params)"
    
    S->>T: "initialize_task(env)"
    T->>E: "Reset interaction_cache"
    T->>T: "initialize_device_time()"
    T->>T: "_initialize_apps()"
    T->>D: "App snapshots & setup"
    T->>S: "Task initialized"
    
    loop "Agent Execution"
        S->>T: "is_successful(env)"
        T->>E: "Get device state"
        T->>S: "Success score (0.0-1.0)"
    end
    
    S->>T: "tear_down(env)"
    T->>T: "_initialize_apps()"
    T->>D: "Close recent apps"
    T->>S: "Task cleaned up"
```

**Sources:** [android_world/task_evals/task_eval.py:142-191]()

## Task Development Process

### Required Abstract Methods

When creating a new task, you must implement these abstract methods:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `complexity` | `float` | Difficulty score (1-10) used for step budget allocation |
| `app_names` | `tuple[str, ...]` | Apps that will be used during task execution |
| `schema` | `dict[str, Any]` | JSON Schema for parameter validation |
| `generate_random_params()` | `dict[str, Any]` | Generate random parameters for task instantiation |

**Sources:** [android_world/task_evals/task_eval.py:51-114]()

### Task Parameter System

Tasks use JSON Schema validation for parameters and template-based goal generation:

```mermaid
flowchart TD
    A["generate_random_params()"] --> B["Parameter Dict"]
    B --> C["JSON Schema Validation"]
    C --> D["TaskEval Constructor"]
    D --> E["Template + Params"]
    E --> F["Generated Goal String"]
    
    G["schema Property"] --> C
    H["template Property"] --> E
    
    style B fill:#f9f9f9
    style F fill:#e8f5e8
```

Example from browser tasks:
```python
schema = {
    'type': 'object',
    'properties': {
        'browser_task_seed': {'type': 'number'},
    },
    'required': ['browser_task_seed'],
}

@classmethod
def generate_random_params(cls) -> dict[str, Any]:
    return {'browser_task_seed': random.randint(0, 2**32 - 1)}
```

**Sources:** [android_world/task_evals/single/browser.py:34-113]()

### App Integration Pattern

Tasks specify required apps through the `app_names` property and use app snapshots for consistent initialization:

```mermaid
flowchart LR
    A["app_names Property"] --> B["App Installation Check"]
    B --> C["App Snapshot Restore"]
    C --> D["App Permissions Setup"]
    D --> E["Task-Specific Initialization"]
    
    F["install_apps_if_not_installed()"] --> B
    G["_initialize_apps()"] --> C
    H["setup.install_app_if_not_installed()"] --> B
```

**Sources:** [android_world/task_evals/task_eval.py:71-129]()

## Validation Framework

### Success Evaluation Patterns

The `is_successful()` method returns a float between 0.0 and 1.0, enabling both binary and graduated success metrics:

```mermaid
graph TD
    A["is_successful(env)"] --> B["Get Device State"]
    B --> C["Check Success Criteria"]
    C --> D{"Success Type?"}
    
    D -->|"Binary"| E["Return 0.0 or 1.0"]
    D -->|"Composite"| F["Return sum/total"]
    D -->|"Graduated"| G["Return percentage"]
    
    H["UI Element Check"] --> C
    I["File System Check"] --> C
    J["Database Query"] --> C
    K["App State Check"] --> C
```

**Sources:** [android_world/task_evals/task_eval.py:166-180]()

### Common Validation Patterns

Different task types use specific validation approaches:

| Validation Type | Pattern | Example |
|----------------|---------|---------|
| UI State | Check for specific text/elements | `element.text == 'Success!'` |
| File Operations | Verify file existence/content | `file_utils.check_file_exists()` |
| Database State | Query app databases | SQL queries on app data |
| App Activity | Check current activity | `adb_utils.get_current_activity()` |

**Sources:** [android_world/task_evals/single/browser.py:98-109](), [android_world/task_evals/common_validators/file_validators_test.py:38-85]()

## Synthetic Data Generation

AndroidWorld provides comprehensive utilities for generating realistic test data to populate tasks and create varied testing scenarios.

### Data Generation Architecture

```mermaid
flowchart TB
    subgraph "Core Generation"
        A["user_data_generation.py"]
        B["receipt_generator.py"]
    end
    
    subgraph "Text Data"
        C["generate_random_name()"]
        D["generate_random_address()"]
        E["generate_random_number()"]
        F["RANDOM_SENTENCES"]
    end
    
    subgraph "Media Generation"
        G["write_to_gallery()"]
        H["write_video_file_to_device()"]
        I["write_mp3_file_to_device()"]
        J["create_receipt()"]
    end
    
    subgraph "File Operations"
        K["generate_noise_files()"]
        L["write_to_markor()"]
        M["clear_device_storage()"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> K
    A --> L
    A --> M
    B --> J
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
```

**Sources:** [android_world/task_evals/utils/user_data_generation.py:59-961](), [android_world/task_evals/utils/receipt_generator.py:67-111]()

### Text and Name Generation

The system provides culturally diverse name generation and realistic text content:

```python
# Generate diverse names
name = user_data_generation.generate_random_name(excluding="John Smith")

# Generate phone numbers
phone = user_data_generation.generate_random_number()  # Returns +1XXXXXXXXXX

# Get random sentences for content
sentence = random.choice(user_data_generation.RANDOM_SENTENCES)
```

**Sources:** [android_world/task_evals/utils/user_data_generation.py:622-726]()

### Media File Generation

The framework can generate various media types for testing multimedia applications:

```mermaid
graph LR
    A["Media Generation"] --> B["Images"]
    A --> C["Videos"]
    A --> D["Audio"]
    
    B --> E["_draw_text()"]
    B --> F["write_to_gallery()"]
    B --> G["create_receipt()"]
    
    C --> H["_create_mpeg_with_messages()"]
    C --> I["write_video_file_to_device()"]
    
    D --> J["_create_test_mp3()"]
    D --> K["write_mp3_file_to_device()"]
```

**Sources:** [android_world/task_evals/utils/user_data_generation.py:219-360](), [android_world/task_evals/utils/receipt_generator.py:25-111]()

### Device Storage Management

The system provides utilities for managing device storage state across task executions:

```python
# Clear all device storage
user_data_generation.clear_device_storage(env)

# Clear specific storage areas
user_data_generation.clear_internal_storage(env)
user_data_generation._clear_external_downloads(env)

# Generate noise files for testing
user_data_generation.generate_noise_files(
    base_file_name="document.pdf",
    directory_path="/storage/emulated/0/Documents",
    env=env,
    variant_names=["report.pdf", "notes.pdf"],
    n=10
)
```

**Sources:** [android_world/task_evals/utils/user_data_generation.py:458-486](), [android_world/task_evals/utils/user_data_generation.py:71-106]()

## Task Types and Implementation Examples

### Browser-Based Tasks

Browser tasks use HTML/JavaScript content served through the Chrome app:

```mermaid
flowchart TD
    A["BrowserTask Base"] --> B["Generate HTML Content"]
    B --> C["Replace %%SEED%% with random seed"]
    C --> D["Write to task.html"]
    D --> E["Copy to Device Downloads"]
    E --> F["Agent opens in Chrome"]
    F --> G["Validate Success Element"]
    
    H["BrowserMaze"] --> A
    I["BrowserMultiply"] --> A
    J["BrowserDraw"] --> A
```

**Sources:** [android_world/task_evals/single/browser.py:29-689]()

### MiniWoB Integration

MiniWoB tasks leverage existing web-based task definitions:

```python
class MiniWoBTask(task_eval.TaskEval):
    template = "Follow the instructions shown on the top of the screen: {utterance}"
    app_names = ("com.google.androidenv.miniwob",)
    
    def initialize_task(self, env):
        task_name = self.params["task_name"]
        task_config = f'{{"task":"{task_name}"}}'
        adb_utils.start_activity(_MAIN_ACTIVITY, 
                               ["--es", "RL_TASK_APP_CONFIG", f"'{task_config}'"],
                               env.controller)
        self._params["utterance"] = _get_episode_utterance(env.controller)
```

**Sources:** [android_world/task_evals/miniwob/miniwob_base.py:67-142]()

### File Operation Validators

File-based tasks use common validation patterns for file system operations:

```mermaid
classDiagram
    class FileValidator {
        +data_directory: str
        +initialize_task(env)
        +is_successful(env): float
    }
    
    class CreateFile {
        +file_name: str
        +text: str
        +validate_file_content()
    }
    
    class DeleteFile {
        +file_name: str
        +noise_candidates: list
        +create_target_file()
        +validate_file_deleted()
    }
    
    class MoveFile {
        +source_folder: str
        +destination_folder: str
        +validate_file_moved()
    }
    
    FileValidator <|-- CreateFile
    FileValidator <|-- DeleteFile
    FileValidator <|-- MoveFile
```

**Sources:** [android_world/task_evals/common_validators/file_validators_test.py:24-189]()

---

# Page: Task Validation Framework

# Task Validation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/task_evals/common_validators/sms_validators.py](android_world/task_evals/common_validators/sms_validators.py)
- [android_world/task_evals/common_validators/sms_validators_test.py](android_world/task_evals/common_validators/sms_validators_test.py)
- [android_world/task_evals/miniwob/miniwob_base.py](android_world/task_evals/miniwob/miniwob_base.py)
- [android_world/task_evals/single/browser.py](android_world/task_evals/single/browser.py)
- [android_world/task_evals/single/sms.py](android_world/task_evals/single/sms.py)
- [android_world/task_evals/single/sms_test.py](android_world/task_evals/single/sms_test.py)
- [android_world/task_evals/task_eval.py](android_world/task_evals/task_eval.py)

</details>



## Purpose and Overview

The Task Validation Framework provides the foundational architecture for defining, executing, and validating tasks in AndroidWorld. This framework standardizes how tasks are structured, initialized, executed, and evaluated across the entire system. All tasks inherit from the `TaskEval` base class and follow consistent patterns for validation logic.

The framework supports multiple validation approaches including direct inheritance from common validators, composition of multiple validation components, and custom validation logic for specialized tasks. It handles the complete lifecycle from task parameter generation to success evaluation and cleanup.

## TaskEval Base Framework

### TaskEval Abstract Base Class

The `TaskEval` class provides the foundational interface that all tasks must implement:

#### Core TaskEval Framework

```mermaid
classDiagram
    class TaskEval {
        <<abstract>>
        +template: str
        +device_time: datetime
        +start_on_home_screen: bool
        +complexity: float*
        +app_names: tuple[str, ...]*
        +schema: dict[str, Any]*
        +params: dict[str, Any]
        +goal: str
        +name: str
        +initialized: bool
        +initialize_task(env)*
        +is_successful(env): float*
        +tear_down(env)
        +generate_random_params(): dict*
        +install_apps_if_not_installed(env)
        +set_device_time(env)
        +initialize_device_time(env)
    }
    
    TaskEval <|-- SimpleSMSSendSms
    TaskEval <|-- BrowserTask  
    TaskEval <|-- MiniWoBTask
    TaskEval <|-- MoveFile
    TaskEval <|-- DeleteFile
    TaskEval <|-- CreateFile
    
    class SimpleSMSSendSms {
        +get_sent_messages(env): list[str]
        +get_android_time(env): int
        +clear_sms_and_threads(env)
    }
    
    class BrowserTask {
        +HTML: str
        +preamble: str
        +initialize_device_time(env)
    }
    
    class MiniWoBTask {
        +start_on_home_screen: bool
        +get_episode_reward(env): float
        +is_episode_terminated(env): bool
    }
```

Sources:
- [android_world/task_evals/task_eval.py:30-191]()
- [android_world/task_evals/common_validators/sms_validators.py:183-286]()
- [android_world/task_evals/single/browser.py:29-114]()
- [android_world/task_evals/miniwob/miniwob_base.py:67-142]()

### Required Abstract Properties and Methods

Every task implementation must define:

| Property/Method | Type | Purpose |
|----------------|------|---------|
| `complexity` | `float` | Heuristic for step budget allocation (1-10 scale) |
| `app_names` | `tuple[str, ...]` | Apps the task will interact with |
| `schema` | `dict[str, Any]` | JSON Schema for task parameters |
| `generate_random_params()` | `classmethod` | Generate random valid parameters |
| `is_successful(env)` | `method` | Validate task completion (returns 0.0-1.0) |

Sources:
- [android_world/task_evals/task_eval.py:51-115]()

## Task Validation Lifecycle

### Task Execution Flow

```mermaid
flowchart TD
    Generate["generate_random_params()"] -->|"Creates task parameters"| Create["TaskEval.__init__(params)"]
    Create -->|"Validates params against schema"| Initialize["initialize_task(env)"]
    Initialize -->|"Sets up device state"| Ready["Task Ready for Agent"]
    Ready -->|"Agent performs actions"| Validate["is_successful(env)"]
    Validate -->|"Returns success score 0.0-1.0"| Teardown["tear_down(env)"]
    Teardown -->|"Cleans up device state"| Complete["Task Complete"]
    
    subgraph "TaskEval Base Methods"
        InitBase["_initialize_apps(env)"]
        CheckInit["_check_is_initialized()"]
        SetTime["initialize_device_time(env)"]
    end
    
    Initialize --> InitBase
    Initialize --> SetTime
    Validate --> CheckInit
```

Sources:
- [android_world/task_evals/task_eval.py:142-191]()

### Core Lifecycle Methods

#### initialize_task(env)
Sets up the task environment and validates preconditions:

```python
def initialize_task(self, env: interface.AsyncEnv) -> None:
    # Reset interaction cache
    env.interaction_cache = ""
    # Set device time
    self.initialize_device_time(env)
    # Restore app snapshots
    self._initialize_apps(env)
    # Set random seed for deterministic behavior
    if seed := self.params.get("seed"):
        random.seed(seed)
    self.initialized = True
```

#### is_successful(env) 
Validates task completion and returns success score:
- Returns `1.0` for complete success
- Returns `0.0` for failure  
- Can return fractional values for partial completion in composite tasks

#### tear_down(env)
Restores device to clean state:
- Restores app snapshots
- Closes recent apps using `adb_utils.close_recents()`
- Resets initialization state

Sources:
- [android_world/task_evals/task_eval.py:142-191]()

## Validation Implementation Patterns

### Direct Implementation Pattern

Tasks implement validation logic directly in `is_successful()`:

#### BrowserTask Example

```mermaid
flowchart TD
    subgraph "BrowserTask Validation Pattern"
        CheckPackage["adb_utils.extract_package_name()"] -->|"Verify in Chrome"| CheckUIElements["state.ui_elements"]
        CheckUIElements -->|"Search for 'Success!' text"| ReturnResult["Return 1.0 or 0.0"]
        
        InitHTML["Generate HTML with seed"] --> DeployFile["file_utils.copy_data_to_device()"]
        DeployFile --> TaskReady["Task Ready"]
    end
```

Sources:
- [android_world/task_evals/single/browser.py:98-109]()
- [android_world/task_evals/single/browser.py:56-86]()

### MiniWoB Integration Pattern

The `MiniWoBTask` class integrates with the MiniWoB JavaScript framework:

#### MiniWoB Validation Flow

```mermaid
flowchart TD
    subgraph "MiniWoB Task Framework"
        StartActivity["adb_utils.start_activity(MainActivity)"] 
        LoadTask["Load task with JSON config"]
        GetUtterance["_get_episode_utterance(env)"]
        CheckReward["get_episode_reward(env)"] 
        IsTerminated["is_episode_terminated(env)"]
    end
    
    StartActivity --> LoadTask
    LoadTask --> GetUtterance
    GetUtterance -->|"Populates params['utterance']"| CheckReward
    CheckReward --> IsTerminated
```

Sources:
- [android_world/task_evals/miniwob/miniwob_base.py:112-142]()
- [android_world/task_evals/miniwob/miniwob_base.py:44-65]()

## Common Validator Types

### SMS Validation Framework

The SMS validator uses database queries to verify message sending:

#### SMS Validation Components

```mermaid
flowchart TD
    subgraph "SMS Validation System"
        QuerySent["adb_utils.issue_generic_request(content://sms/sent)"]
        ParseMessages["_decode_messages_from_response()"]
        CheckMessage["was_sent(messages, phone_number, body, time)"]
        FuzzyMatch["fuzzy_match_lib.fuzzy_match()"]
        TimeValidation["current_time_ms - msg_date <= n_minutes_ms"]
        ClearTables["clear_sms_and_threads()"]
    end
    
    QuerySent --> ParseMessages
    ParseMessages --> CheckMessage
    CheckMessage --> FuzzyMatch
    CheckMessage --> TimeValidation
    ClearTables -->|"Cleanup"| QuerySent
```

Sources:
- [android_world/task_evals/common_validators/sms_validators.py:211-217]()
- [android_world/task_evals/common_validators/sms_validators.py:78-91]()
- [android_world/task_evals/common_validators/sms_validators.py:93-152]()
- [android_world/task_evals/common_validators/sms_validators.py:176-181]()

## SMS Validators

### SimpleSMSSendSms Validator

The `SimpleSMSSendSms` validator checks that a text message has been sent to a specific phone number with specific content by examining the SMS database on the device.

```mermaid
flowchart TD
    subgraph "SMS Validation Process"
        Init["initialize_task()"]
        SetupState["Clear SMS/threads tables"]
        CheckTime["Get device time"]
        SendCheck["Check message hasn't been sent already"]
        Validate["is_successful()"]
        GetMessages["get_sent_messages()"]
        WasSent["was_sent() \n Checks phone number, content, and time"]
        InApp["Check app is correct"]
    end

    Init --> SetupState
    SetupState --> CheckTime
    CheckTime --> SendCheck
    SendCheck --> Validate
    Validate --> GetMessages
    GetMessages --> WasSent
    WasSent --> InApp

    style Init stroke-width:2px
    style Validate stroke-width:2px
    style WasSent stroke-width:2px
```

Sources:
- [android_world/task_evals/common_validators/sms_validators.py:183-266]()
- [android_world/task_evals/single/sms.py:28-314]()

Key methods for SMS validation:

- **get_sent_messages(env)**: Queries the device's SMS database for sent messages
- **was_sent(messages, phone_number, body, current_time_ms, time_mins)**: Verifies if a message with specific content was sent to a specific number within a time window
- **sms_are_equal(message1, message2)**: Compares two messages for equality based on address and body
- **clear_sms_and_threads(env)**: Clears SMS tables for clean testing state

Implementation details:
- Uses SQLite database path: `/data/data/com.android.providers.telephony/databases/mmssms.db`
- Validates messages using fuzzy matching for content comparison
- Checks if messages were sent within a specific time window (5 minutes by default)

Example task implementations using SMS validators:
- `SimpleSmsSend`: Basic SMS sending task
- `SimpleSmsReply`: Replying to a specific contact
- `SimpleSmsSendClipboardContent`: Sending clipboard content as SMS

Sources:
- [android_world/task_evals/common_validators/sms_validators.py:93-151]()
- [android_world/task_evals/common_validators/sms_validators.py:155-173]()
- [android_world/task_evals/single/sms.py:28-314]()

## File Validators

The file validators provide standard ways to verify file operations:

```mermaid
flowchart TD
    subgraph "File Validation Flow"
        MF["MoveFile Validator"]
        DF["DeleteFile Validator"]
        CF["CreateFile Validator"]
        
        MFinit["initialize_task() \n Creates source file & destination folder"]
        MFcheck["is_successful() \n Checks source gone & destination exists"]
        
        DFinit["initialize_task() \n Creates test file"]
        DFcheck["is_successful() \n Checks file doesn't exist"]
        
        CFinit["initialize_task() \n Clears test area"]
        CFcheck["is_successful() \n Checks file exists with correct content"]
    end
    
    MF --- MFinit
    MF --- MFcheck
    DF --- DFinit
    DF --- DFcheck
    CF --- CFinit
    CF --- CFcheck
    
    style MF stroke-width:2px
    style DF stroke-width:2px
    style CF stroke-width:2px
```

Sources:
- [android_world/task_evals/common_validators/file_validators.py:27-231]()
- [android_world/task_evals/single/markor.py:69-96]()
- [android_world/task_evals/single/markor.py:125-167]()

### MoveFile Validator
Verifies that a file has been moved from one folder to another.

- **Parameters**:
  - `file_name`: Name of the file to be moved
  - `source_folder`: Original folder containing the file
  - `destination_folder`: Target folder where the file should be moved

- **Validation process**:
  1. Creates the file in the source folder during initialization
  2. Checks that the file no longer exists in the source folder and exists in the destination folder

### DeleteFile Validator
Checks that a file has been deleted.

- **Parameters**:
  - `file_name`: Name of the file to be deleted
  - `subfolder` (optional): Subfolder containing the file

- **Validation process**:
  1. Creates the file during initialization
  2. Checks that the file no longer exists after the task

### CreateFile Validator
Validates that a new file has been created with specific content.

- **Parameters**:
  - `file_name`: Name of the file to create
  - `text`: Content that should be in the file

- **Validation process**:
  1. Clears the target area during initialization
  2. Verifies the file exists and its content matches the expected text

Sources:
- [android_world/task_evals/common_validators/file_validators.py:27-96]()
- [android_world/task_evals/common_validators/file_validators.py:101-165]()
- [android_world/task_evals/common_validators/file_validators.py:166-231]()

## Task Composition and Integration

### Inheritance Pattern

Tasks inherit directly from validators to leverage existing validation logic:

#### SMS Task Inheritance Example

```mermaid
flowchart TD
    subgraph "SMS Task Inheritance Hierarchy"
        SimpleSMSSendSms["SimpleSMSSendSms (Base Validator)"]
        SimpleSmsSend["SimpleSmsSend"]
        SimpleSmsReply["SimpleSmsReply"] 
        SimpleSmsSendClipboard["SimpleSmsSendClipboardContent"]
        SimpleSmsResend["SimpleSmsResend"]
    end
    
    SimpleSMSSendSms -->|"Inherits validation logic"| SimpleSmsSend
    SimpleSMSSendSms -->|"Adds setup for received messages"| SimpleSmsReply
    SimpleSMSSendSms -->|"Adds clipboard initialization"| SimpleSmsSendClipboard
    SimpleSMSSendSms -->|"Adds resend validation"| SimpleSmsResend
```

Sources:
- [android_world/task_evals/single/sms.py:28-35]()
- [android_world/task_evals/single/sms.py:115-156]()
- [android_world/task_evals/single/sms.py:158-171]()
- [android_world/task_evals/single/sms.py:246-314]()

### Composition Pattern

Tasks compose multiple validation components for complex scenarios:

```python
# Example: Task using multiple validators
class ComplexTask(TaskEval):
    def __init__(self, params):
        super().__init__(params)
        self.file_validator = file_validators.CreateFile(params)
        self.sms_validator = sms_validators.SimpleSMSSendSms(params)
    
    def is_successful(self, env):
        file_success = self.file_validator.is_successful(env)
        sms_success = self.sms_validator.is_successful(env)
        return (file_success + sms_success) / 2.0  # Average score
```

### Parameter Schema Integration

Tasks define validation schemas using JSON Schema format:

#### Schema Definition Patterns

```mermaid
flowchart TD
    subgraph "Parameter Validation System"
        GenerateParams["generate_random_params()"] 
        ValidateSchema["jsonschema.validate(params, schema)"]
        InitTask["TaskEval.__init__(params)"]
        UseParams["template.format(**params)"]
    end
    
    GenerateParams --> ValidateSchema
    ValidateSchema --> InitTask
    InitTask --> UseParams
    
    subgraph "Schema Components"
        Required["required: ['number', 'message']"]
        Properties["properties: {number: {type: string}}"]
        Type["type: object"]
    end
```

Sources:
- [android_world/task_evals/task_eval.py:42-48]()
- [android_world/task_evals/common_validators/sms_validators.py:199-206]()

## Validator Implementation Patterns

The implementation of validators follows several common patterns:

### Parameter Schema Definition
Validators define a JSON schema to validate their required parameters:

```python
schema = {
    "type": "object",
    "properties": {
        "file_name": {"type": "string"},
        "text": {"type": "string"},
    },
    "required": ["file_name", "text"],
}
```

### Device State Verification
Validators use ADB commands to verify device state changes:

```mermaid
flowchart TD
    subgraph "Device State Verification"
        adbRequests["issue_generic_request()"]
        adbSQL["execute_sql_command()"]
        adbUtil["ADB Utility Functions"]
        fsCheck["File System Checks"]
        dbCheck["Database Checks"]
        Validator["Task Validator"]
    end
    
    Validator -->|"Uses"| adbRequests
    Validator -->|"Uses"| adbSQL
    adbRequests -->|"Provides"| fsCheck
    adbSQL -->|"Provides"| dbCheck
    adbRequests --> adbUtil
    
    style Validator stroke-width:2px
    style adbRequests stroke-width:2px
    style adbSQL stroke-width:2px
```

Sources:
- [android_world/task_evals/common_validators/sms_validators.py:214-221]()
- [android_world/task_evals/common_validators/file_validators.py:203-225]()

### Clean Setup and Teardown
Validators ensure a clean testing environment:

- Initialization clears previous state and sets up test conditions
- Teardown methods clean up after tests to prevent state contamination between tasks

## Task Composition Using Multiple Validators

More complex tasks often combine multiple validators:

```mermaid
flowchart LR
    subgraph "Task Composition"
        Task["ComplexTask"]
        Validator1["FileValidator"]
        Validator2["SMSValidator"]
        Validator3["SQLiteValidator"]
    end
    
    Task -->|"Uses"| Validator1
    Task -->|"Uses"| Validator2
    Task -->|"Uses"| Validator3
    
    style Task stroke-width:2px
```

Sources:
- [android_world/task_evals/single/markor.py:510-650]()

## Conclusion

Task validators form the foundation of AndroidWorld's verification system, providing standardized ways to verify task completion. By using these validators, task creators can focus on task-specific requirements while leveraging the common validation patterns for checking device state.

To create new tasks, you can either:
1. Inherit directly from common validators when your task aligns perfectly with their validation logic
2. Compose multiple validators to create more complex validation scenarios
3. Create new validators by extending the `TaskEval` class for novel verification needs

For more information on creating custom tasks, see [Task Creation](#5) and [Information Retrieval Tasks](#5.2).

---

# Page: Information Retrieval Tasks

# Information Retrieval Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/task_evals/information_retrieval/information_retrieval.py](android_world/task_evals/information_retrieval/information_retrieval.py)
- [android_world/task_evals/information_retrieval/information_retrieval_test.py](android_world/task_evals/information_retrieval/information_retrieval_test.py)
- [android_world/task_evals/information_retrieval/proto_utils.py](android_world/task_evals/information_retrieval/proto_utils.py)
- [android_world/task_evals/information_retrieval/proto_utils_test.py](android_world/task_evals/information_retrieval/proto_utils_test.py)

</details>



This document covers the Information Retrieval (IR) task system in AndroidWorld, which provides a framework for dynamically generating tasks that require agents to extract specific information from Android applications. The IR system uses protocol buffers to define flexible task templates that can be parameterized and validated against different types of expected answers.

For information about other task types and validation frameworks, see [Task Validation Framework](#5.1). For examples of IR task implementations, see [Information Retrieval Examples](#8.3).

## System Architecture

The Information Retrieval system is built around dynamic task generation using protocol buffers, allowing for flexible task definitions that can be parameterized at runtime.

### Core Components Overview

```mermaid
graph TB
    subgraph "Task Definition Layer"
        TaskTemplate["task_pb2.Task<br/>Protocol Buffer Template"]
        StateTemplate["state_pb2.State<br/>App State Definition"]
        ParamsTemplate["task_pb2.TaskParams<br/>Parameter Definitions"]
    end
    
    subgraph "Information Retrieval Core"
        IRClass["InformationRetrieval<br/>(TaskEval subclass)"]
        ProtoUtils["proto_utils<br/>Protocol Buffer Utilities"]
        InitializeProto["proto_utils.initialize_proto()"]
        CheckAnswer["proto_utils.check_agent_answer()"]
    end
    
    subgraph "App-Specific Utilities"
        CalendarUtils["calendar_utils_ir<br/>Calendar State Setup"]
        TaskAppUtils["task_app_utils<br/>Tasks App State Setup"]
        ActivityUtils["activity_app_utils<br/>Sports Activity Setup"]
        JoplinUtils["joplin_app_utils<br/>Notes App Setup"]
    end
    
    subgraph "Success Evaluation"
        SuccessCriteria["task_pb2.SuccessCriteria<br/>Expected Answer Definition"]
        MatchTypes["Expectation.MatchType<br/>STRING_MATCH, NUMBER_MATCH<br/>DATE_MATCH, TIME_MATCH"]
        FuzzyMatch["fuzzy_match_lib<br/>String Comparison"]
    end
    
    TaskTemplate --> IRClass
    StateTemplate --> TaskTemplate
    ParamsTemplate --> TaskTemplate
    
    IRClass --> ProtoUtils
    ProtoUtils --> InitializeProto
    ProtoUtils --> CheckAnswer
    
    InitializeProto --> CalendarUtils
    InitializeProto --> TaskAppUtils
    InitializeProto --> ActivityUtils
    InitializeProto --> JoplinUtils
    
    SuccessCriteria --> CheckAnswer
    MatchTypes --> SuccessCriteria
    CheckAnswer --> FuzzyMatch
    
    IRClass --> SuccessCriteria
```

Sources: [android_world/task_evals/information_retrieval/information_retrieval.py:31-131](), [android_world/task_evals/information_retrieval/proto_utils.py:147-181]()

## Task Definition System

### Protocol Buffer Structure

Information Retrieval tasks are defined using protocol buffers that specify the task structure, parameters, and success criteria:

| Component | Protocol Buffer Type | Purpose |
|-----------|---------------------|---------|
| Task Definition | `task_pb2.Task` | Complete task specification including prompt, state, and success criteria |
| App State | `state_pb2.State` | Defines the initial state of relevant applications |
| Task Parameters | `task_pb2.TaskParams` | Parameterizable values for task generation |
| Success Criteria | `task_pb2.SuccessCriteria` | Expected answer format and validation rules |
| Exclusion Conditions | `task_pb2.ExclusionCondition` | Constraints to prevent invalid parameter combinations |

### Task Creation Flow

```mermaid
flowchart TD
    Start["Task Creation Start"] --> LoadTemplate["Load task_template<br/>task_pb2.Task"]
    LoadTemplate --> CopyTask["Create task copy<br/>self._task.CopyFrom()"]
    CopyTask --> SetProperties["Set template and complexity<br/>from task definition"]
    
    SetProperties --> DetermineApps["Determine app_names<br/>based on task type"]
    DetermineApps --> CalendarCheck{"task.relevant_state.state<br/>.HasField('calendar')"}
    CalendarCheck -->|Yes| SetCalendarApp["app_names = (calendar.app_name,)"]
    CalendarCheck -->|No| TaskCheck{"HasField('tasks_app')"}
    
    TaskCheck -->|Yes| SetTasksApp["app_names = ('tasks',)"]
    TaskCheck -->|No| SportsCheck{"HasField('sports_activity_app')"}
    
    SportsCheck -->|Yes| SetSportsApp["app_names = ('open tracks sports tracker',)"]
    SportsCheck -->|No| NotesCheck{"HasField('notes_app')"}
    
    NotesCheck -->|Yes| SetNotesApp["app_names = ('joplin',)"]
    NotesCheck -->|No| Complete["Task Creation Complete"]
    
    SetCalendarApp --> Complete
    SetTasksApp --> Complete
    SetSportsApp --> Complete
    SetNotesApp --> Complete
```

Sources: [android_world/task_evals/information_retrieval/information_retrieval.py:65-81]()

## Parameter System and Template Substitution

### Parameter Processing

The IR system supports sophisticated parameter substitution using `proto_utils.initialize_proto()`:

```mermaid
graph TB
    subgraph "Parameter Types"
        RegularParams["Regular Parameters<br/>{param_name}"]
        WithoutReplacement["Without Replacement<br/>{param_name_without_replacement}"]
        NestedParams["Nested Parameters<br/>{PARAM} -> actual_value"]
    end
    
    subgraph "Processing Steps"
        FormatParams["format_params_with_params()<br/>Expand nested references"]
        FormatSuccess["format_success_criteria_with_params()<br/>Apply to expected values"]
        FormatState["format_relevant_state_with_params()<br/>Apply to state and exclusions"]
    end
    
    subgraph "State Formatting"
        StateProcessing["format_state_with_params()"]
        RemoveUsed["_remove_used_params()<br/>Track parameter usage"]
        WithoutReplacementLogic["_format_without_replacement()<br/>Select from unused params"]
    end
    
    RegularParams --> FormatParams
    WithoutReplacement --> WithoutReplacementLogic
    NestedParams --> FormatParams
    
    FormatParams --> FormatSuccess
    FormatSuccess --> FormatState
    FormatState --> StateProcessing
    
    StateProcessing --> RemoveUsed
    RemoveUsed --> WithoutReplacementLogic
```

Sources: [android_world/task_evals/information_retrieval/proto_utils.py:320-326](), [android_world/task_evals/information_retrieval/proto_utils.py:367-403]()

### Date Parameter Processing

The system includes special handling for date parameters to make them more natural:

```mermaid
graph LR
    DateParam["Date Parameter<br/>'October 15 2023'"] --> DateCheck["_maybe_replace_date()"]
    DateCheck --> DateUtils["datetime_utils_ir.generate_reworded_date()"]
    DateUtils --> NaturalDate["Natural Language<br/>'next Tuesday'"]
```

Sources: [android_world/task_evals/information_retrieval/information_retrieval.py:133-145]()

## Success Criteria and Validation

### Match Types and Answer Validation

The IR system supports multiple answer validation types through `proto_utils.check_agent_answer()`:

| Match Type | Purpose | Example |
|------------|---------|---------|
| `STRING_MATCH` | Text-based answers with fuzzy matching | Event titles, task descriptions |
| `NUMBER_MATCH` | Numeric answers with optional tolerance | Counts, sums, importance levels |
| `DATE_MATCH` | Date-based answers | Event dates, due dates |
| `TIME_MATCH` | Time-based answers | Start times, duration |

### Answer Processing Flow

```mermaid
flowchart TD
    AgentAnswer["Agent Answer String"] --> SplitAnswers["Split by commas<br/>answer.strip() for answer in agent_answer.split(',')"]
    
    SplitAnswers --> GetMatchTypes["Extract match_types<br/>from task.success_criteria.expectations"]
    GetMatchTypes --> CheckMatchTypes["_check_match_types()<br/>Validate combination"]
    
    CheckMatchTypes --> CastAnswers["_cast_answers_to_type()<br/>Convert to appropriate types"]
    
    CastAnswers --> StringCast["STRING_MATCH<br/>-> str(answer)"]
    CastAnswers --> NumberCast["NUMBER_MATCH<br/>-> float(answer)"]
    CastAnswers --> DateCast["DATE_MATCH<br/>-> datetime.date"]
    CastAnswers --> TimeCast["TIME_MATCH<br/>-> datetime.time"]
    CastAnswers --> DateTimeCast["DATE_MATCH + TIME_MATCH<br/>-> datetime.datetime"]
    
    StringCast --> GetExpected["get_expected_answer()"]
    NumberCast --> GetExpected
    DateCast --> GetExpected
    TimeCast --> GetExpected
    DateTimeCast --> GetExpected
    
    GetExpected --> SelectComparator{"Select Comparator"}
    SelectComparator --> FuzzyComparator["STRING_MATCH<br/>fuzzy_match_lib.fuzzy_match"]
    SelectComparator --> ToleranceComparator["NUMBER_MATCH + tolerance<br/>abs(x - y) < tolerance"]
    SelectComparator --> ExactComparator["Default<br/>x == y"]
    
    FuzzyComparator --> CompareAnswers["Compare all answers<br/>all(any(comparator(x, y) for y in expected) for x in answers)"]
    ToleranceComparator --> CompareAnswers
    ExactComparator --> CompareAnswers
```

Sources: [android_world/task_evals/information_retrieval/proto_utils.py:147-181]()

## App-Specific Integration

### Task Initialization by App Type

Each supported application has specific initialization logic:

```mermaid
graph TB
    InitializeTask["initialize_task()"] --> InitializeProto["proto_utils.initialize_proto()"]
    InitializeProto --> CheckAppType{"Determine App Type"}
    
    CheckAppType --> IsCalendar{"is_calendar_task()"}
    IsCalendar -->|Yes| CalendarSetup["calendar_utils_ir.setup_task_state()<br/>Simple Calendar Pro integration"]
    
    CheckAppType --> IsTasks{"is_tasks_task()"}
    IsTasks -->|Yes| TasksSetup["task_app_utils.setup_task_state()<br/>Tasks app integration"]
    
    CheckAppType --> IsSports{"is_sports_task()"}
    IsSports -->|Yes| SportsSetup["activity_app_utils.setup_task_state()<br/>Open Tracks Sports Tracker"]
    
    CheckAppType --> IsNotes{"is_notes_task()"}
    IsNotes -->|Yes| NotesSetup["joplin_app_utils.setup_task_state()<br/>Joplin notes integration"]
    
    CalendarSetup --> SetupComplete["App State Configured"]
    TasksSetup --> SetupComplete
    SportsSetup --> SetupComplete
    NotesSetup --> SetupComplete
```

Sources: [android_world/task_evals/information_retrieval/information_retrieval.py:82-107]()

### Teardown Process

```mermaid
graph TB
    TearDown["tear_down()"] --> CalendarTeardown{"is_calendar_task()"}
    CalendarTeardown -->|Yes| ClearCalendar["calendar_utils.clear_calendar_db()"]
    
    TearDown --> TasksTeardown{"is_tasks_task()"}
    TasksTeardown -->|Yes| ClearTasks["task_app_utils.clear_task_db()"]
    
    TearDown --> SportsTeardown{"is_sports_task()"}
    SportsTeardown -->|Yes| ClearSports["activity_app_utils.clear_db()"]
    
    TearDown --> NotesTeardown{"is_notes_task()"}
    NotesTeardown -->|Yes| ClearNotes["joplin_app_utils.clear_dbs()"]
    
    ClearCalendar --> SuperTeardown["super().tear_down()"]
    ClearTasks --> SuperTeardown
    ClearSports --> SuperTeardown
    ClearNotes --> SuperTeardown
```

Sources: [android_world/task_evals/information_retrieval/information_retrieval.py:121-130]()

## Task Lifecycle

### Complete Execution Flow

The Information Retrieval task follows the standard `TaskEval` lifecycle with IR-specific extensions:

| Phase | Method | IR-Specific Behavior |
|-------|---------|---------------------|
| Initialization | `initialize_task()` | Protocol buffer initialization, app-specific state setup |
| Execution | Agent interaction | Standard AndroidWorld agent-environment interaction |
| Validation | `is_successful()` | Protocol buffer-based answer checking with multiple match types |
| Cleanup | `tear_down()` | App-specific database clearing |

### Success Evaluation Details

The `is_successful()` method provides robust answer validation:

```mermaid
graph TB
    IsSuccessful["is_successful()"] --> CheckCache{"env.interaction_cache<br/>exists and non-empty?"}
    CheckCache -->|No| ReturnZero["return 0.0"]
    CheckCache -->|Yes| TryCheck["try: proto_utils.check_agent_answer()"]
    
    TryCheck --> AnswerCheck["check_agent_answer()<br/>Parse and validate agent response"]
    AnswerCheck --> AnswerEqual{"answers_are_equal"}
    AnswerEqual -->|True| ReturnOne["return 1.0"]
    AnswerEqual -->|False| ReturnZeroFail["return 0.0"]
    
    TryCheck --> CatchError["except ValueError"]
    CatchError --> ReturnZeroError["return 0.0"]
```

Sources: [android_world/task_evals/information_retrieval/information_retrieval.py:109-119]()

## Field Operations and Aggregations

The IR system supports sophisticated field operations for data aggregation:

| Operation | Protocol Buffer Type | Purpose | Example |
|-----------|---------------------|---------|---------|
| IDENTITY | `FieldTransformation.Operation.IDENTITY` | Return field values as-is | Event titles, task names |
| COUNT | `FieldTransformation.Operation.COUNT` | Count number of items | Number of events, tasks |
| SUM | `FieldTransformation.Operation.SUM` | Sum numeric field values | Total duration, total distance |

These operations are processed in `proto_utils.get_expected_answer()` to generate the correct expected values for comparison.

Sources: [android_world/task_evals/information_retrieval/proto_utils.py:183-231]()

---

# Page: Synthetic Data Generation

# Synthetic Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/task_evals/common_validators/file_validators_test.py](android_world/task_evals/common_validators/file_validators_test.py)
- [android_world/task_evals/utils/receipt_generator.py](android_world/task_evals/utils/receipt_generator.py)
- [android_world/task_evals/utils/user_data_generation.py](android_world/task_evals/utils/user_data_generation.py)

</details>



## Purpose and Scope

The synthetic data generation system provides utilities for creating realistic test data to populate Android applications and device storage during task evaluation. This includes generating fake user information, media files, documents, and application-specific content to ensure tasks have realistic starting conditions and noise data.

For information about task validation after data generation, see [Task Validation Framework](#5.1). For details on information retrieval tasks that use this synthetic data, see [Information Retrieval Tasks](#5.2).

## System Architecture

The synthetic data generation system consists of two main modules that work together to create comprehensive test environments:

### Data Generation Architecture

```mermaid
graph TB
    subgraph "Core Generation Module"
        UDG["user_data_generation.py"]
        RG["receipt_generator.py"]
    end
    
    subgraph "Data Types"
        PersonalData["Personal Data<br/>Names, Addresses, Phone Numbers"]
        MediaFiles["Media Files<br/>Images, Videos, Audio"]
        TextContent["Text Content<br/>Notes, Messages, Documents"]
        FileSystem["File System<br/>Directories, File Names"]
        AppSpecific["App-Specific Data<br/>Receipts, Apartments"]
    end
    
    subgraph "Device Integration"
        FileUtils["file_utils<br/>Device File Operations"]
        DeviceStorage["Device Storage<br/>/storage/emulated/0/"]
        AppDirectories["App Directories<br/>Gallery, Markor, etc."]
    end
    
    subgraph "Output Locations"
        Gallery["Simple Gallery<br/>GALLERY_DATA"]
        Markor["Markor App<br/>MARKOR_DATA"]
        Downloads["Downloads<br/>EMULATOR_DATA"]
        TempStorage["Local Temp<br/>_TMP directory"]
    end
    
    UDG --> PersonalData
    UDG --> MediaFiles
    UDG --> TextContent
    UDG --> FileSystem
    RG --> AppSpecific
    
    UDG --> FileUtils
    RG --> FileUtils
    FileUtils --> DeviceStorage
    
    DeviceStorage --> Gallery
    DeviceStorage --> Markor
    DeviceStorage --> Downloads
    
    UDG --> TempStorage
    RG --> TempStorage
```

Sources: [android_world/task_evals/utils/user_data_generation.py:1-961](), [android_world/task_evals/utils/receipt_generator.py:1-112]()

### Data Generation Flow

```mermaid
flowchart TD
    TaskInit["Task Initialization"] --> DataRequest["Data Generation Request"]
    
    DataRequest --> TypeSelection{Data Type}
    
    TypeSelection -->|Personal| GeneratePersonal["generate_random_name()<br/>generate_random_address()<br/>generate_random_number()"]
    TypeSelection -->|Media| GenerateMedia["write_video_file_to_device()<br/>write_mp3_file_to_device()<br/>write_to_gallery()"]
    TypeSelection -->|Text| GenerateText["RANDOM_SENTENCES<br/>dict_to_notes()<br/>_draw_text()"]
    TypeSelection -->|Files| GenerateFiles["generate_noise_files()<br/>generate_modified_file_name()"]
    TypeSelection -->|Receipts| GenerateReceipts["create_receipt()<br/>_random_transaction()"]
    
    GeneratePersonal --> LocalCreation["Local File Creation<br/>_TMP directory"]
    GenerateMedia --> LocalCreation
    GenerateText --> LocalCreation
    GenerateFiles --> LocalCreation
    GenerateReceipts --> LocalCreation
    
    LocalCreation --> DeviceTransfer["file_utils.copy_data_to_device()"]
    DeviceTransfer --> DeviceLocation["Device Storage<br/>device_constants paths"]
    DeviceLocation --> Cleanup["Local File Cleanup<br/>os.remove()"]
    
    Cleanup --> TaskExecution["Task Execution with Synthetic Data"]
```

Sources: [android_world/task_evals/utils/user_data_generation.py:152-216](), [android_world/task_evals/utils/user_data_generation.py:266-305]()

## Personal Data Generation

The system generates realistic personal information using curated datasets of common names and addresses:

### Name and Contact Generation

| Function | Purpose | Data Source |
|----------|---------|-------------|
| `generate_random_name()` | Creates full names | `COMMON_GIVEN_NAMES`, `_COMMON_FAMILY_NAMES` |
| `generate_random_number()` | Generates phone numbers | Random digits with +1 prefix |
| `generate_random_address()` | Creates US addresses | Hardcoded real address list |

The name generation uses internationally diverse datasets with [android_world/task_evals/utils/user_data_generation.py:519-619]() containing 99 given names and [android_world/task_evals/utils/user_data_generation.py:490-515]() containing 24 family names from various cultures.

### Text Content Generation

The system provides pre-defined content for realistic text generation:

```mermaid
graph LR
    subgraph "Text Generation Sources"
        RandomSentences["RANDOM_SENTENCES<br/>726 predefined sentences"]
        Apartments["generate_apartments()<br/>Apartment viewing notes"]
        ModifiedNames["generate_modified_file_name()<br/>File name variations"]
    end
    
    subgraph "Text Processing"
        DictToNotes["dict_to_notes()<br/>Structured note conversion"]
        DrawText["_draw_text()<br/>Text to image conversion"]
        RandomString["generate_random_string()<br/>Random alphanumeric"]
    end
    
    subgraph "Output Formats"
        PlainText["Plain Text Files"]
        ImageFiles["Image Files with Text"]
        StructuredNotes["Formatted Notes"]
    end
    
    RandomSentences --> DrawText
    Apartments --> DictToNotes
    ModifiedNames --> RandomString
    
    DictToNotes --> StructuredNotes
    DrawText --> ImageFiles
    RandomString --> PlainText
```

Sources: [android_world/task_evals/utils/user_data_generation.py:685-726](), [android_world/task_evals/utils/user_data_generation.py:382-413](), [android_world/task_evals/utils/user_data_generation.py:416-455]()

## Media File Generation

The system creates various media file types with embedded content for testing multimedia applications:

### Video File Creation

The `write_video_file_to_device()` function creates MP4 videos using OpenCV:

- **Implementation**: [android_world/task_evals/utils/user_data_generation.py:266-305]()
- **Backend**: Uses `_create_mpeg_with_messages()` with `cv2.VideoWriter`
- **Content**: Displays text messages on random background frames
- **Format**: MP4 with configurable dimensions, FPS, and message display time

### Audio File Creation

The `write_mp3_file_to_device()` function generates MP3 files using PyDub:

- **Implementation**: [android_world/task_evals/utils/user_data_generation.py:328-360]()
- **Backend**: Uses `_create_test_mp3()` with `pydub.AudioSegment`
- **Content**: Silent audio with embedded artist and title metadata
- **Format**: MP3 with configurable duration and ID3 tags

### Image Generation

Multiple functions create image content:

| Function | Purpose | Technology |
|----------|---------|------------|
| `write_to_gallery()` | Text-based images | PIL ImageDraw |
| `_draw_text()` | Text rendering | PIL with font loading |
| `create_receipt()` | Receipt images | PIL with structured layout |

Sources: [android_world/task_evals/utils/user_data_generation.py:152-180](), [android_world/task_evals/utils/receipt_generator.py:67-111]()

## File System Operations

The system manages file creation and organization across device storage locations:

### Directory Structure Management

```mermaid
graph TB
    subgraph "Local System"
        TmpDir["_TMP<br/>file_utils.get_local_tmp_directory()"]
        LocalFiles["Temporary Local Files"]
    end
    
    subgraph "Device Storage"
        EmulatorData["EMULATOR_DATA<br/>/storage/emulated/0/"]
        GalleryData["GALLERY_DATA<br/>Simple Gallery directory"]
        MarkorData["MARKOR_DATA<br/>Markor note directory"]
    end
    
    subgraph "Predefined Structure"
        EmulatorDirs["EMULATOR_DIRECTORIES<br/>Alarms, Music, Documents, etc."]
        DirectoryFiles["Predefined file lists<br/>per directory type"]
    end
    
    TmpDir --> LocalFiles
    LocalFiles -->|"copy_data_to_device()"| EmulatorData
    EmulatorData --> GalleryData
    EmulatorData --> MarkorData
    
    EmulatorDirs --> DirectoryFiles
    DirectoryFiles --> EmulatorData
```

The `EMULATOR_DIRECTORIES` constant [android_world/task_evals/utils/user_data_generation.py:728-853]() defines realistic file structures for 12 directory types including Alarms, Audiobooks, DCIM, Documents, Download, Movies, Music, Notifications, Pictures, Podcasts, Recordings, and Ringtones.

### Noise File Generation

The `generate_noise_files()` function creates realistic file system clutter:

- **Purpose**: Generate multiple variant files to create realistic directory contents
- **Algorithm**: Creates 1-20 files with modified versions of base filenames
- **Naming Strategy**: 85% use provided variants, 15% use base filename modifications
- **Modifications**: Date prefixes, random suffixes, or meaningful suffixes (backup, copy, final, edited)

Sources: [android_world/task_evals/utils/user_data_generation.py:71-106](), [android_world/task_evals/utils/user_data_generation.py:108-131]()

## Application-Specific Data Generation

### Receipt Generation System

The receipt generator creates realistic purchase receipts for financial applications:

```mermaid
graph LR
    subgraph "Receipt Components"
        CompanyInfo["_random_company_info()<br/>Company names and slogans"]
        TransactionData["_random_transaction()<br/>Items, prices, dates"]
        DateGeneration["_random_date()<br/>2023 date range"]
    end
    
    subgraph "Receipt Assembly"
        CreateReceipt["create_receipt()<br/>PIL image generation"]
        TextLayout["Text positioning<br/>Header, transactions, footer"]
        FontManagement["get_font()<br/>Font loading and sizing"]
    end
    
    subgraph "Output"
        ReceiptImage["Receipt Image<br/>PIL.Image object"]
        ReceiptText["Receipt Text<br/>Plain text version"]
    end
    
    CompanyInfo --> CreateReceipt
    TransactionData --> CreateReceipt
    DateGeneration --> TransactionData
    
    CreateReceipt --> TextLayout
    TextLayout --> FontManagement
    FontManagement --> ReceiptImage
    CreateReceipt --> ReceiptText
```

Sources: [android_world/task_evals/utils/receipt_generator.py:25-47](), [android_world/task_evals/utils/receipt_generator.py:50-64](), [android_world/task_evals/utils/receipt_generator.py:67-111]()

### Apartment Data Generation

The `generate_apartments()` function creates realistic apartment viewing data:

- **Structure**: Dictionary mapping apartment names to (phone, description) tuples
- **Content**: 10 predefined apartments with realistic names, phone numbers, and descriptions
- **Usage**: Converted to note format using `dict_to_notes()` for note-taking applications

## Storage Management

### Device Storage Clearing

The system provides comprehensive storage cleanup functions:

| Function | Scope | Implementation |
|----------|-------|----------------|
| `clear_internal_storage()` | Internal storage files | ADB `find` with `-delete` |
| `_clear_external_downloads()` | Downloads directory | Content provider deletion |
| `clear_device_storage()` | Combined cleanup | Calls both internal and external |

### Temporary File Management

All generation functions follow a consistent pattern:
1. Create files locally in `_TMP` directory
2. Transfer to device using `file_utils.copy_data_to_device()`
3. Clean up local files with error handling via `os.remove()`

This pattern ensures reliable file transfer and prevents local storage accumulation during long test runs.

Sources: [android_world/task_evals/utils/user_data_generation.py:458-486](), [android_world/task_evals/utils/user_data_generation.py:182-201]()

---

# Page: Environment Setup and Configuration

# Environment Setup and Device Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/env/setup_device/apps.py](android_world/env/setup_device/apps.py)
- [android_world/env/setup_device/setup.py](android_world/env/setup_device/setup.py)
- [android_world/env/setup_device/setup_test.py](android_world/env/setup_device/setup_test.py)

</details>



This document explains how the Android World environment is set up and configured for testing autonomous agents. It covers the device configuration process, application installation, and app-specific setup procedures that prepare the environment for task execution.

For information about specific app configurations, see [App Installation and Configuration](#6.1).

## 1. Setup Architecture

The environment setup system in Android World is responsible for preparing the Android device for testing by installing and configuring necessary applications. The setup process is managed by a collection of classes organized in a hierarchical structure.

```mermaid
graph TD
    subgraph "Setup Process"
        setup_apps["setup_apps()"]
        maybe_install_app["maybe_install_app()"]
        setup_app["setup_app()"]
        download_apk["download_and_install_apk()"]
    end
    
    subgraph "App Setup Classes"
        AppSetup["AppSetup (Abstract Base Class)"]
        FirstPartyApps["First-Party Apps (Camera, Chrome, etc.)"]
        ThirdPartyApps["Third-Party Apps (Markor, VLC, etc.)"]
    end
    
    subgraph "Device Interaction"
        AdbUtils["adb_utils"]
        FileUtils["file_utils"]
        AppSnapshot["app_snapshot"]
    end
    
    setup_apps --> maybe_install_app
    setup_apps --> setup_app
    maybe_install_app --> download_apk
    download_apk --> AdbUtils
    
    AppSetup --> FirstPartyApps
    AppSetup --> ThirdPartyApps
    
    setup_app --> AppSetup
    setup_app --> AppSnapshot
    
    AppSetup --> AdbUtils
    AppSetup --> FileUtils
```

Sources: [android_world/env/setup_device/setup.py:65-136](), [android_world/env/setup_device/apps.py:65-87]()

The setup process begins with the `setup_apps()` function, which iterates through a list of apps and calls `maybe_install_app()` and `setup_app()` for each one. The `maybe_install_app()` function handles APK download and installation, while `setup_app()` performs app-specific setup tasks using the appropriate `AppSetup` subclass.

## 2. App Installation Process

Android World automates the installation of multiple applications required for testing. The installation process involves downloading APKs from a remote location and installing them on the device.

```mermaid
sequenceDiagram
    participant Setup as "setup.py"
    participant Apps as "apps.py"
    participant Remote as "GCS Bucket"
    participant Device as "Android Device"
    
    Setup->>Setup: setup_apps(env)
    loop For each app in _APPS
        Setup->>Setup: maybe_install_app(app, env)
        Setup->>Apps: download_app_data(apk_name)
        Apps->>Remote: Fetch APK
        Remote-->>Apps: Return APK file
        Apps-->>Setup: Return local APK path
        Setup->>Device: install_apk(path, env)
        alt Installation succeeds
            Device-->>Setup: Success
        else Installation fails
            Setup->>Apps: Try alternative APK (if available)
        end
    end
```

Sources: [android_world/env/setup_device/setup.py:71-112](), [android_world/env/setup_device/apps.py:39-62]()

The installation process follows these steps:

1. The `setup_apps()` function iterates through all applications defined in the `_APPS` tuple.
2. For each app, `maybe_install_app()` checks if the app has any APKs to install (first-party apps may not require APK installation).
3. The `download_app_data()` function downloads the APK from a Google Cloud Storage bucket if not already cached locally.
4. The APK is installed using ADB commands through the `install_apk()` function.
5. If installation fails, alternative APKs (if available) are tried to accommodate different device architectures.

## 3. App Configuration Process

After installation, each application requires specific configuration to ensure it works correctly within the Android World environment. This configuration is handled by app-specific setup classes that inherit from the `AppSetup` abstract base class.

```mermaid
classDiagram
    class AppSetup {
        <<abstract>>
        +apk_names: string[]
        +app_name: string
        +setup(env)
        +_copy_data_to_device(files, device_path, env)
    }
    
    class FirstPartyApps {
        +setup(env)
    }
    
    class ThirdPartyApps {
        +setup(env)
    }
    
    class SimpleApps {
        +setup(env)
    }
    
    class ComplexApps {
        +setup(env)
        -app_specific_configuration()
    }
    
    AppSetup <|-- FirstPartyApps
    AppSetup <|-- ThirdPartyApps
    ThirdPartyApps <|-- SimpleApps
    ThirdPartyApps <|-- ComplexApps
```

Sources: [android_world/env/setup_device/apps.py:65-114]()

The app configuration process involves:

1. Clearing any existing app data to ensure a clean state.
2. Granting necessary permissions (e.g., camera, storage, location).
3. Navigating through first-time setup screens (e.g., welcome screens, permission requests).
4. Setting default app preferences when needed.
5. Copying app-specific data files to the device (for apps that require pre-loaded content).
6. Taking a snapshot of the app's state for later restoration.

## 4. App-Specific Setup Examples

Different apps require different setup procedures. Here are examples of various setup processes:

### 4.1 Simple App Setup (Simple Calendar Pro)

```mermaid
graph TD
    subgraph "SimpleCalendarProApp Setup"
        launch["Launch app"]
        close["Close app"]
        grant["Grant permissions"]
    end
    
    launch --> close
    close --> grant
```

Sources: [android_world/env/setup_device/apps.py:311-341]()

The Simple Calendar Pro app requires minimal setup, just launching the app once and granting calendar permissions.

### 4.2 Complex App Setup (Simple Gallery Pro)

```mermaid
graph TD
    subgraph "SimpleGalleryProApp Setup"
        grant["Grant permissions (storage, media, notifications)"]
        launch["Launch app"]
        allFiles["Click 'All files'"]
        allowAccess["Click 'Allow access to manage all files'"]
        close["Close app"]
    end
    
    grant --> launch
    launch --> allFiles
    allFiles --> allowAccess
    allowAccess --> close
```

Sources: [android_world/env/setup_device/apps.py:364-397]()

The Simple Gallery Pro app requires more complex setup, including granting multiple permissions and navigating through setup dialogs.

### 4.3 Map App Setup (OsmAnd)

```mermaid
graph TD
    subgraph "OsmAndApp Setup"
        launch["Launch app"]
        skip["Click 'SKIP DOWNLOAD'"]
        grant["Grant permissions"]
        copyMaps["Copy map files to device"]
        setContext["Set security context for map files"]
        close["Close app"]
    end
    
    launch --> skip
    skip --> grant
    grant --> copyMaps
    copyMaps --> setContext
    setContext --> close
```

Sources: [android_world/env/setup_device/apps.py:508-594]()

The OsmAnd app requires a more complex setup, including copying map data files to the device and setting appropriate security contexts.

## 5. Supported Applications

Android World supports a variety of applications for testing, including both pre-installed (first-party) apps and third-party apps. The table below lists some of the supported applications:

| App Category | Applications |
|--------------|--------------|
| Communication | Simple SMS Messenger, Contacts, Dialer |
| Media | Simple Gallery Pro, VLC, Retro Music, Audio Recorder |
| Productivity | Simple Calendar Pro, Tasks, Joplin, Markor |
| Tools | Files, Chrome, Camera, Clock, Settings |
| Navigation | OsmAnd, Open Tracks |
| Other | Android World App, Clipper, MiniWob, Expense, Broccoli Recipe |

Sources: [android_world/env/setup_device/setup.py:36-63]()

The complete list of supported applications is defined in the `_APPS` tuple in [android_world/env/setup_device/setup.py:36-63]().

## 6. Device Configuration and Permissions

In addition to app setup, Android World also configures device-level settings and permissions to ensure proper functioning of the testing environment.

```mermaid
graph TD
    subgraph "Device Configuration"
        pressHome["Press home button"]
        setRoot["Set root if needed"]
        clearQuickSettings["Clear quick settings"]
    end
    
    subgraph "Permission Management"
        grantPermission["Grant app permissions"]
        setDefaultApp["Set default app"]
        allowSystemAlert["Allow system alert window"]
    end
    
    pressHome --> setRoot
    setRoot --> clearQuickSettings
    
    grantPermission --> setDefaultApp
    setDefaultApp --> allowSystemAlert
```

Sources: [android_world/env/setup_device/setup.py:115-135](), [android_world/env/setup_device/apps.py:123-134](), [android_world/env/setup_device/apps.py:400-427]()

Key device configuration tasks include:

1. Pressing the home button to ensure a clean start.
2. Setting root access if needed for certain operations.
3. Clearing quick settings to prevent UI navigation issues.
4. Granting various permissions to apps (e.g., camera, storage, location).
5. Setting default apps for certain actions (e.g., SMS messaging).
6. Allowing system alert windows for specific apps.

## 7. Extending with Custom Apps

To add support for a new application, you need to create a new class that inherits from `AppSetup` and implements the necessary setup logic.

```mermaid
graph TD
    subgraph "Creating Custom App Setup"
        createClass["Create new class inheriting from AppSetup"]
        defineProperties["Define apk_names and app_name"]
        implementSetup["Implement setup() method"]
        addToApps["Add to _APPS tuple in setup.py"]
    end
    
    createClass --> defineProperties
    defineProperties --> implementSetup
    implementSetup --> addToApps
```

Sources: [android_world/env/setup_device/apps.py:65-87](), [android_world/env/setup_device/setup.py:36-63]()

The basic template for adding a new app:

1. Create a new class that inherits from `AppSetup`.
2. Set the `apk_names` and `app_name` class variables.
3. Implement the `setup()` method to perform app-specific setup tasks.
4. Add the new class to the `_APPS` tuple in setup.py.

The setup method should handle any first-time setup dialogs, permission requests, and app-specific configuration needed for testing.

## 8. The Complete Setup Process

The overall environment setup process combines all the components described above into a comprehensive workflow.

```mermaid
flowchart TD
    subgraph "Environment Setup Process"
        startSetup["Start setup"]
        configDevice["Configure device"]
        installApps["Install apps"]
        setupApps["Setup apps"]
        saveSnapshots["Save app snapshots"]
        endSetup["End setup"]
    end
    
    startSetup --> configDevice
    configDevice --> installApps
    installApps --> setupApps
    setupApps --> saveSnapshots
    saveSnapshots --> endSetup
    
    subgraph "App Installation Details"
        checkApk["Check if app has APK"]
        downloadApk["Download APK"]
        installApk["Install APK"]
        tryAltApk["Try alternative APK"]
    end
    
    installApps --> checkApk
    checkApk -->|"Has APK"| downloadApk
    downloadApk --> installApk
    installApk -->|"Fails"| tryAltApk
    tryAltApk --> installApk
    
    subgraph "App Setup Details"
        clearData["Clear app data"]
        grantPerms["Grant permissions"]
        launchApp["Launch app"]
        handleDialogs["Handle setup dialogs"]
        copyData["Copy app data (if needed)"]
        closeApp["Close app"]
    end
    
    setupApps --> clearData
    clearData --> grantPerms
    grantPerms --> launchApp
    launchApp --> handleDialogs
    handleDialogs --> copyData
    copyData --> closeApp
    closeApp --> saveSnapshots
```

Sources: [android_world/env/setup_device/setup.py:115-136](), [android_world/env/setup_device/apps.py:78-87]()

The overall setup process follows these steps:

1. Configure the device by pressing the home button and setting root access if needed.
2. Install all required applications, attempting alternative APKs if installation fails.
3. Set up each application by:
   - Clearing existing app data
   - Granting necessary permissions
   - Launching the app
   - Handling first-time setup dialogs
   - Copying any required data files
   - Closing the app
4. Save snapshots of each app's state for later restoration.

This comprehensive setup ensures that the Android environment is consistently prepared for testing autonomous agents across various tasks and applications.

---

# Page: Device and Application Configuration

# Device and Application Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/env/setup_device/apps.py](android_world/env/setup_device/apps.py)
- [android_world/env/setup_device/setup.py](android_world/env/setup_device/setup.py)
- [android_world/env/setup_device/setup_test.py](android_world/env/setup_device/setup_test.py)

</details>



## Purpose and Scope

This document describes the automated system for configuring Android devices and installing applications within the AndroidWorld environment. It covers device preparation, APK downloading and installation, app-specific setup routines including permission granting, onboarding navigation, and configuration of default settings. The system supports both task-specific app filtering and full environment setup.

For information about the overall environment setup and task evaluation framework, see [Environment Setup and Configuration](#6).

## Architecture Overview

Android World uses a modular architecture for app installation and configuration, centered around the concept of "App Setup" classes that encode the specific requirements and setup steps for each supported application.

### Device and App Setup Architecture

```mermaid
graph TD
    subgraph "Entry Points"
        setup_apps["setup_apps()"]
        get_app_list_to_setup["get_app_list_to_setup()"]
        get_app_mapping["get_app_mapping()"]
    end
    
    subgraph "Device Preparation"
        press_home_button["adb_utils.press_home_button()"]
        set_root_if_needed["adb_utils.set_root_if_needed()"]
    end
    
    subgraph "App Installation Pipeline"
        maybe_install_app["maybe_install_app()"]
        download_and_install_apk["download_and_install_apk()"]
        download_app_data["download_app_data()"]
        setup_app["setup_app()"]
    end
    
    subgraph "AppSetup Class Hierarchy"
        AppSetup["AppSetup (Abstract)"]
        CameraApp["CameraApp"]
        ChromeApp["ChromeApp"]
        SimpleSMSMessengerApp["SimpleSMSMessengerApp"]
        JoplinApp["JoplinApp"]
        OsmAndApp["OsmAndApp"]
    end
    
    subgraph "Device Interaction Layer"
        adb_utils["adb_utils"]
        AndroidToolController["tools.AndroidToolController"]
        file_utils["file_utils"]
        app_snapshot["app_snapshot"]
    end
    
    setup_apps --> press_home_button
    setup_apps --> set_root_if_needed
    setup_apps --> maybe_install_app
    setup_apps --> setup_app
    
    get_app_list_to_setup --> AppSetup
    get_app_mapping --> AppSetup
    
    maybe_install_app --> download_and_install_apk
    download_and_install_apk --> download_app_data
    download_and_install_apk --> adb_utils
    
    setup_app --> AppSetup
    setup_app --> app_snapshot
    
    AppSetup --> CameraApp
    AppSetup --> ChromeApp
    AppSetup --> SimpleSMSMessengerApp
    AppSetup --> JoplinApp
    AppSetup --> OsmAndApp
    
    CameraApp --> AndroidToolController
    ChromeApp --> AndroidToolController
    SimpleSMSMessengerApp --> adb_utils
    JoplinApp --> adb_utils
    OsmAndApp --> file_utils
```

Sources: [android_world/env/setup_device/setup.py:66-189](), [android_world/env/setup_device/apps.py:65-769]()

### Device and App Configuration Flow

```mermaid
sequenceDiagram
    participant Caller as "env_launcher or test runner"
    participant setup_apps as "setup_apps()"
    participant Device as "Device Preparation"
    participant maybe_install_app as "maybe_install_app()"
    participant download_app_data as "download_app_data()"
    participant adb_utils as "adb_utils"
    participant AppSetup as "AppSetup.setup()"
    participant app_snapshot as "app_snapshot"
    
    Caller ->> setup_apps: "setup_apps(env, app_list)"
    
    setup_apps ->> Device: "adb_utils.press_home_button()"
    setup_apps ->> Device: "adb_utils.set_root_if_needed()"
    Note over Device: "Clear UI and prepare device for installation"
    
    loop "For each app in _APPS or app_list"
        setup_apps ->> maybe_install_app: "maybe_install_app(app, env)"
        
        alt "App has apk_names (third-party app)"
            loop "For each APK in app.apk_names"
                maybe_install_app ->> download_app_data: "download_app_data(apk_name)"
                download_app_data -->> maybe_install_app: "local_path"
                maybe_install_app ->> adb_utils: "install_apk(path, env)"
                
                alt "Installation successful"
                    adb_utils -->> maybe_install_app: "Success"
                    break
                else "AdbControllerError"
                    adb_utils -->> maybe_install_app: "Error"
                    Note over maybe_install_app: "Try next APK variant"
                end
            end
        else "Pre-installed app (no APK)"
            Note over maybe_install_app: "Skip installation"
        end
        
        setup_apps ->> AppSetup: "app.setup(env)"
        AppSetup ->> adb_utils: "Grant permissions, clear data"
        AppSetup ->> adb_utils: "Launch app, navigate UI"
        AppSetup -->> setup_apps: "Setup complete"
        
        setup_apps ->> app_snapshot: "save_snapshot(app_name, controller)"
    end
```

Sources: [android_world/env/setup_device/setup.py:161-189](), [android_world/env/setup_device/setup.py:140-159]()

## App Installation

App installation is handled by the `maybe_install_app` function, which downloads APK files from a Google Cloud Storage bucket and installs them on the device using ADB commands.

### Supported Applications

Android World supports a variety of applications, both pre-installed and third-party. The complete list of supported apps is defined in the `_APPS` tuple in the setup module:

| App Type | Examples | Purpose |
|----------|----------|---------|
| System Apps | Camera, Contacts, Settings | Basic Android functionality |
| Communication | Simple SMS Messenger | Messaging tasks |
| Productivity | Joplin, Markor, Tasks | Note-taking and task management |
| Media | VLC, Simple Gallery Pro, Retro Music | Media playback and management |
| Utilities | Clipper, OpenTracks | Clipboard management, activity tracking |
| Special Purpose | AndroidWorld, MiniWob | Benchmarking and testing |

Sources: [android_world/env/setup_device/setup.py:36-63]()

### APK Downloading Mechanism

The system uses a caching mechanism to avoid repeatedly downloading APK files. The `download_app_data` function first checks if the requested file exists in the local cache directory. If not, it downloads the file from the Google Cloud Storage bucket.

```mermaid
flowchart TD
    A["download_app_data(file_name)"] --> B{"File in\nlocal cache?"}
    B -->|Yes| C["Return cached file path"]
    B -->|No| D["Download from GCS bucket"]
    D --> E{"Download\nsuccessful?"}
    E -->|Yes| F["Save to cache"]
    F --> C
    E -->|No| G["Raise RuntimeError"]
```

Sources: [android_world/env/setup_device/apps.py:39-62]()

### Installation Process

The installation process handles multiple APK variants to accommodate different device architectures. If installation fails with one APK, the system automatically tries alternatives.

```mermaid
flowchart TD
    A["maybe_install_app(app, env)"] --> B{"App has\nAPK names?"}
    B -->|No| C["Return (pre-installed app)"]
    B -->|Yes| D["Log installing app"]
    D --> E["Initialize apk_installed = False"]
    E --> F["For each apk_name in app.apk_names"]
    F --> G["Try download_and_install_apk"]
    G --> H{"Installation\nsuccessful?"}
    H -->|Yes| I["Set apk_installed = True"]
    I --> J["Break loop"]
    H -->|No| K["Continue to next APK"]
    F --> L{"apk_installed?"}
    L -->|Yes| M["Return success"]
    L -->|No| N["Raise RuntimeError"]
```

Sources: [android_world/env/setup_device/setup.py:94-112]()

## App Configuration

After installation, each app requires specific configuration. This is handled by the `AppSetup` class hierarchy, where each app has a dedicated class with a `setup` method.

### Base AppSetup Class

The `AppSetup` abstract base class defines the common interface for all app setup classes:

```mermaid
classDiagram
    class AppSetup {
        <<abstract>>
        +String apk_names
        +String app_name
        +setup(env: AsyncEnv) void
        +_copy_data_to_device(files, device_path, env) void
    }
    AppSetup <|-- SystemAppSetup
    AppSetup <|-- ThirdPartyAppSetup
    
    class SystemAppSetup {
        +String apk_names = ""
        +setup(env) void
    }
    
    class ThirdPartyAppSetup {
        +String apk_names = [...]
        +setup(env) void
    }
    
    SystemAppSetup <|-- CameraApp
    SystemAppSetup <|-- ContactsApp
    ThirdPartyAppSetup <|-- SimpleSMSMessengerApp
    ThirdPartyAppSetup <|-- JoplinApp
```

Sources: [android_world/env/setup_device/apps.py:65-113]()

### App-Specific Configuration Steps

App configuration typically involves the following steps:

1. **Permission Granting**: Using `adb_utils.grant_permissions` to grant necessary permissions
2. **First-Launch Setup**: Navigating through initial onboarding screens
3. **Default App Configuration**: Setting the app as the default handler for certain content types
4. **Data Files Setup**: Copying necessary data files to the device

Below is an example of a complex app setup flow:

```mermaid
flowchart TD
    A["SimpleGalleryProApp.setup()"] --> B["Call parent setup() to clear app data"]
    B --> C["Grant permissions (storage, media, notifications)"]
    C --> D["Launch app"]
    D --> E["Click 'All files' button"]
    E --> F["Click 'Allow access to manage all files'"]
    F --> G["Close app"]
```

Sources: [android_world/env/setup_device/apps.py:364-397]()

## Common Configuration Patterns

The app setup classes implement several common patterns for configuring applications:

### Permission Granting

Many apps require specific permissions to function properly. The system grants these permissions automatically:

```mermaid
flowchart TD
    A["App setup"] --> B["Identify package name"]
    B --> C["For each required permission"]
    C --> D["Call adb_utils.grant_permissions"]
    D --> E["Log permission granted"]
```

Example from OsmAndApp:

```
package = adb_utils.extract_package_name(
    adb_utils.get_adb_activity(cls.app_name)
)
for permission in cls.PERMISSIONS:
    adb_utils.grant_permissions(package, permission, env.controller)
```

Sources: [android_world/env/setup_device/apps.py:568-573]()

### Onboarding Navigation

For apps with onboarding screens, the system uses the `AndroidToolController` to navigate through initial setup:

```mermaid
flowchart TD
    A["Launch app"] --> B["Create AndroidToolController"]
    B --> C["Wait for UI to load"]
    C --> D["Click buttons in sequence"]
    D --> E["Close app"]
```

Example from MarkorApp:

```
controller = tools.AndroidToolController(env=env.controller)
time.sleep(2.0)
controller.click_element("NEXT")
time.sleep(2.0)
controller.click_element("NEXT")
...
```

Sources: [android_world/env/setup_device/apps.py:239-259]()

### Data File Provisioning

Some apps require data files (maps, media, etc.) to be copied to specific locations:

```mermaid
flowchart TD
    A["_copy_data_to_device()"] --> B["For each file"]
    B --> C["Download file from GCS"]
    C --> D["Copy to device path"]
    D --> E["Set correct security context"]
```

Example from OsmAndApp:

```
cls._copy_data_to_device(cls.MAP_NAMES, cls.DEVICE_MAPS_PATH, env)
```

Sources: [android_world/env/setup_device/apps.py:89-113](), [android_world/env/setup_device/apps.py:576]()

## Adding New Applications

To add support for a new application, follow these steps:

1. Create a new class that inherits from `AppSetup`
2. Set the `apk_names` class variable with the APK filename(s)
3. Set the `app_name` class variable with a user-friendly name
4. Override the `setup` method to implement app-specific configuration
5. Add the new class to the `_APPS` tuple in `setup.py`

### Example Template for New App

```python
class NewApp(AppSetup):
    """Class for setting up New App."""

    apk_names = ("com.example.newapp.apk",)
    app_name = "new app"

    @classmethod
    def setup(cls, env: interface.AsyncEnv) -> None:
        super().setup(env)  # Clear app data
        
        # Grant necessary permissions
        package = adb_utils.extract_package_name(
            adb_utils.get_adb_activity(cls.app_name)
        )
        adb_utils.grant_permissions(
            package, "android.permission.REQUIRED_PERMISSION", env.controller
        )
        
        # First-launch setup
        adb_utils.launch_app(cls.app_name, env.controller)
        try:
            controller = tools.AndroidToolController(env=env.controller)
            time.sleep(2.0)
            controller.click_element("ACCEPT")
            time.sleep(2.0)
        finally:
            adb_utils.close_app(cls.app_name, env.controller)
```

Sources: [android_world/env/setup_device/apps.py:229-259]()

## App Snapshot Management

After each app is set up, the system saves a snapshot of its state using `app_snapshot.save_snapshot()`. This allows the environment to restore app state when needed, improving test reliability.

```mermaid
flowchart LR
    A["setup_app()"] --> B["App-specific setup"]
    B --> C["app_snapshot.save_snapshot()"]
    C --> D["Save app state to snapshot file"]
```

Sources: [android_world/env/setup_device/setup.py:91]()

## Troubleshooting

The app installation and configuration system includes error handling to address common issues:

- If an APK fails to install, alternative APKs for different architectures are attempted
- If app setup fails, a warning is logged and setup continues with the next app
- If no APK can be installed, a RuntimeError is raised

The system logs detailed information about the installation and setup process, which can be used to diagnose issues.

Sources: [android_world/env/setup_device/setup.py:84-90](), [android_world/env/setup_device/setup.py:108-112]()

---

# Page: Running Evaluation Suites

# Running Evaluation Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/constants.py](android_world/constants.py)
- [android_world/suite_utils.py](android_world/suite_utils.py)
- [android_world/suite_utils_test.py](android_world/suite_utils_test.py)
- [minimal_task_runner.py](minimal_task_runner.py)
- [run.py](run.py)

</details>



This page describes how to run comprehensive evaluation suites using the Android World framework to assess agent performance across multiple tasks. Evaluation suites allow you to systematically test autonomous agents on collections of Android tasks with standardized metrics and result tracking. For information about running a single task instead, see [Running Your First Task](#1.2), and for analyzing evaluation results, see [Checkpointing and Result Analysis](#7.1).

## Overview of Evaluation Suites

An evaluation suite in Android World enables systematic testing of agent performance through the `Suite` class in `suite_utils.py`. The `Suite` class extends `dict[str, list[task_eval.TaskEval]]` and maps task names to lists of instantiated `TaskEval` objects, each with unique parameters.

**Core Suite Components and Flow:**

```mermaid
flowchart TD
    subgraph "Suite Creation"
        TaskRegistry["registry.TaskRegistry"]
        create_suite["suite_utils.create_suite()"]
        Suite["suite_utils.Suite"]
        _instantiate_task["suite_utils._instantiate_task()"]
    end

    subgraph "Execution Engine"
        run_func["suite_utils.run()"]
        _run_task_suite["suite_utils._run_task_suite()"]
        _run_task["suite_utils._run_task()"]
        episode_runner["episode_runner.run_episode()"]
    end

    subgraph "State Management"
        IncrementalCheckpointer["checkpointer_lib.IncrementalCheckpointer"]
        save_episodes["checkpointer.save_episodes()"]
        _get_task_info["suite_utils._get_task_info()"]
    end

    subgraph "Result Processing"
        process_episodes["suite_utils.process_episodes()"]
        _extract_task_metadata["suite_utils._extract_task_metadata()"]
        EpisodeConstants["constants.EpisodeConstants"]
    end

    TaskRegistry -->|"get_registry()"| create_suite
    create_suite -->|"generates"| Suite
    create_suite -->|"calls"| _instantiate_task
    run_func -->|"orchestrates"| _run_task_suite
    _run_task_suite -->|"per task"| _run_task
    _run_task -->|"executes"| episode_runner
    _run_task -->|"saves to"| save_episodes
    save_episodes -->|"writes"| IncrementalCheckpointer
    _run_task_suite -->|"loads from"| _get_task_info
    _run_task_suite -->|"final analysis"| process_episodes
    process_episodes -->|"metadata from"| _extract_task_metadata
    process_episodes -->|"uses"| EpisodeConstants
```

Sources: [android_world/suite_utils.py:47-193](), [android_world/suite_utils.py:319-420](), [android_world/constants.py:21-54]()

## Creating an Evaluation Suite

The `create_suite` function builds a suite of tasks for evaluation. You can specify which tasks to include, how many instances of each task to create, and control parameter generation with a seed.

```python
suite = suite_utils.create_suite(
    task_registry.get_registry(family='android_world'),
    n_task_combinations=3,  # Create 3 instances of each task
    seed=42,  # Set seed for reproducibility
    tasks=['CalendarAddEvent', 'ClockSetAlarm'],  # Only include these tasks
)
```

The suite structure looks like:

```python
{
    'CalendarAddEvent': [
        CalendarAddEvent(params1),  # Instance 1 with unique parameters
        CalendarAddEvent(params2),  # Instance 2 with unique parameters
        CalendarAddEvent(params3),  # Instance 3 with unique parameters
    ],
    'ClockSetAlarm': [
        ClockSetAlarm(params4),  # Instance 1
        ClockSetAlarm(params5),  # Instance 2
        ClockSetAlarm(params6),  # Instance 3
    ],
}
```

Sources: [android_world/suite_utils.py:100-166]()</android_world/suite_utils.py:100-166>

## Running Evaluation Suites with run.py

The primary way to run evaluation suites is using the `run.py` script, which provides various command-line options to configure your evaluation:

```bash
python run.py \
    --suite_family=android_world \
    --tasks=CalendarAddEvent,ClockSetAlarm \
    --n_task_combinations=3 \
    --task_random_seed=42 \
    --agent_name=m3a_gpt4v \
    --checkpoint_dir=/path/to/checkpoint \
    --console_port=5554
```

### Key Command-Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--suite_family` | Suite family to run (android_world, miniwob, etc.) | android_world |
| `--tasks` | List of specific tasks to run (comma-separated) | None (all tasks) |
| `--n_task_combinations` | Number of instances per task | 1 |
| `--task_random_seed` | Seed for task randomness | 30 |
| `--agent_name` | Agent to use for evaluation | m3a_gpt4v |
| `--checkpoint_dir` | Directory for checkpointing | "" (auto-generated) |
| `--output_path` | Path to save results | ~/android_world/runs |
| `--fixed_task_seed` | Whether to use same seed for all task instances | False |
| `--console_port` | Console port of Android device | 5554 |

Sources: [run.py:84-138]()</run.py:84-138>

## Execution Flow

The evaluation suite execution follows a precise flow through multiple system components, managed by `suite_utils._run_task_suite()`:

**Complete Execution Sequence:**

```mermaid
sequenceDiagram
    participant User
    participant main_py["run.py._main()"]
    participant env_launcher["env_launcher.load_and_setup_env()"]
    participant create_suite["suite_utils.create_suite()"]
    participant get_agent["run.py._get_agent()"]
    participant suite_run["suite_utils.run()"]
    participant run_task_suite["suite_utils._run_task_suite()"]
    participant run_task["suite_utils._run_task()"]
    participant episode_runner["episode_runner.run_episode()"]
    participant checkpointer["IncrementalCheckpointer"]

    User->>main_py: "Execute with flags"
    main_py->>env_launcher: "console_port, adb_path"
    env_launcher-->>main_py: "AsyncEnv"
    main_py->>create_suite: "TaskRegistry.get_registry()"
    create_suite-->>main_py: "Suite"
    main_py->>get_agent: "env, suite_family"
    get_agent-->>main_py: "EnvironmentInteractingAgent"
    main_py->>suite_run: "suite, agent, checkpointer"
    
    suite_run->>run_task_suite: "suite, run_episode_fn, env"
    
    loop "For each task name in suite.items()"
        loop "For each instance in task instances"
            run_task_suite->>run_task: "task, run_episode_fn, env"
            run_task->>episode_runner: "goal, agent, max_n_steps"
            episode_runner-->>run_task: "EpisodeResult"
            run_task->>checkpointer: "save_episodes([episode])"
            run_task-->>run_task_suite: "episode metadata"
        end
    end
    
    run_task_suite->>run_task_suite: "process_episodes()"
    run_task_suite-->>suite_run: "episodes_metadata"
    suite_run-->>main_py: "results"
```

Sources: [run.py:197-243](), [android_world/suite_utils.py:417-482](), [android_world/suite_utils.py:319-420]()

## Task Execution Process

Each task execution is managed by `suite_utils._run_task()`, which handles the complete lifecycle including error handling and result collection:

**Task Execution Lifecycle:**

```mermaid
flowchart TD
    subgraph "_run_task() Implementation"
        start["start = time.time()"]
        initialize_task["task.initialize_task(env)"]
        log_goal["_log_and_print() goal"]
        run_episode["run_episode(task)"]
        is_successful["task.is_successful(env)"]
        tear_down["task.tear_down(env)"]
        create_result["Create episode result dict"]
        exception_handler["Exception handling"]
    end

    subgraph "Result Data Structure"
        goal["EpisodeConstants.GOAL"]
        task_template["EpisodeConstants.TASK_TEMPLATE"]
        episode_data["EpisodeConstants.EPISODE_DATA"]
        is_successful_field["EpisodeConstants.IS_SUCCESSFUL"]
        run_time["EpisodeConstants.RUN_TIME"]
        episode_length["EpisodeConstants.EPISODE_LENGTH"]
        aux_data["EpisodeConstants.AUX_DATA"]
        seed["EpisodeConstants.SEED"]
    end

    start --> initialize_task
    initialize_task --> log_goal
    log_goal --> run_episode
    run_episode --> is_successful
    is_successful --> tear_down
    tear_down --> create_result
    
    initialize_task -.->|"Exception"| exception_handler
    run_episode -.->|"Exception"| exception_handler
    is_successful -.->|"Exception"| exception_handler
    
    create_result --> goal
    create_result --> task_template
    create_result --> episode_data
    create_result --> is_successful_field
    create_result --> run_time
    create_result --> episode_length
    create_result --> aux_data
    create_result --> seed
```

**Step Budget Allocation:**

The system dynamically allocates steps using `suite_utils._allocate_step_budget()`:

```python
def _allocate_step_budget(task_complexity: float) -> int:
    return int(10 * (task_complexity))
```

This means a task with `complexity=2.5` receives 25 steps, while `complexity=1.0` receives 10 steps.

Sources: [android_world/suite_utils.py:223-290](), [android_world/suite_utils.py:491-502](), [android_world/constants.py:21-54]()

## Checkpointing and Resume Functionality

The checkpointing system enables robust evaluation runs that can be interrupted and resumed using `checkpointer_lib.IncrementalCheckpointer`. The system tracks task completion at the instance level using the format `{task_name}_INSTANCE_SEPARATOR_{instance_id}`.

**Checkpointing Architecture:**

```mermaid
flowchart TD
    subgraph "Checkpointer Interface"
        IncrementalCheckpointer["checkpointer_lib.IncrementalCheckpointer"]
        save_episodes["save_episodes(episodes, instance_name)"]
        load_checkpoint["load(fields=metadata_fields)"]
        create_run_directory["checkpointer_lib.create_run_directory()"]
    end

    subgraph "Resume Logic in _run_task_suite()"
        get_task_info["suite_utils._get_task_info()"]
        completed_tasks["completed: defaultdict[list]"]
        failed_tasks["failed: defaultdict[list]"]
        instance_check["instance_name in completed_tasks"]
        skip_logic["Skip already processed task"]
    end

    subgraph "Instance Naming"
        INSTANCE_SEPARATOR["checkpointer_lib.INSTANCE_SEPARATOR"]
        instance_name["task.name + '_' + str(i)"]
    end

    load_checkpoint -->|"returns episodes"| get_task_info
    get_task_info -->|"separates"| completed_tasks
    get_task_info -->|"separates"| failed_tasks
    instance_check -->|"True"| skip_logic
    save_episodes -->|"uses"| instance_name
    instance_name -->|"format"| INSTANCE_SEPARATOR
```

**Resume Logic Implementation:**

The resume functionality is implemented in `suite_utils._run_task_suite()` at lines 358-392:

```python
completed_tasks, failed_tasks = _get_task_info(
    checkpointer.load(fields=metadata_fields)
)

for name, instances in suite.items():
    for i, instance in enumerate(instances):
        instance_name = (
            instance.name + checkpointer_lib.INSTANCE_SEPARATOR + str(i)
        )
        if instance_name in completed_tasks:
            completed_episodes = completed_tasks[instance_name]
            episodes_metadata.extend(completed_episodes)
        already_processed = (
            instance_name in completed_tasks and instance_name not in failed_tasks
        )
        if already_processed:
            _log_and_print('Skipping already processed task %s', instance_name)
            continue
```

**Checkpoint Directory Structure:**

Run directories are created using `checkpointer_lib.create_run_directory()` which generates timestamped directories like `~/android_world/runs/2024-01-15_14-30-45/`.

Sources: [android_world/suite_utils.py:292-316](), [android_world/suite_utils.py:358-392](), [run.py:224-237]()

## Result Analysis and Metrics Generation

The `suite_utils.process_episodes()` function provides comprehensive analysis of evaluation results, integrating task metadata and generating performance metrics across multiple dimensions:

**Result Processing Pipeline:**

```mermaid
flowchart TD
    subgraph "process_episodes() Implementation"
        input_episodes["episodes: list[dict[str, Any]]"]
        create_dataframe["pd.DataFrame(episodes)"]
        groupby_task["groupby(EpisodeConstants.TASK_TEMPLATE)"]
        agg_metrics["agg() - count, mean, sum"]
        extract_metadata["_extract_task_metadata()"]
        merge_metadata["merge(metadata_df)"]
        print_summary["print_summary=True"]
    end

    subgraph "Metadata Integration"
        task_metadata_json["task_metadata.json"]
        metadata_fields["difficulty, optimal_steps, tags"]
        print_results_by_tag["_print_results_by_tag()"]
        exploded_df["explode('tags')"]
    end

    subgraph "Generated Metrics"
        num_complete_trials["num_complete_trials"]
        mean_success_rate["mean_success_rate"]
        mean_episode_length["mean_episode_length"]
        total_runtime_s["total_runtime_s"]
        num_fail_trials["num_fail_trials"]
    end

    input_episodes --> create_dataframe
    create_dataframe --> groupby_task
    groupby_task --> agg_metrics
    extract_metadata --> task_metadata_json
    task_metadata_json --> metadata_fields
    agg_metrics --> merge_metadata
    extract_metadata --> merge_metadata
    print_summary --> print_results_by_tag
    print_results_by_tag --> exploded_df
    
    agg_metrics --> num_complete_trials
    agg_metrics --> mean_success_rate
    agg_metrics --> mean_episode_length
    agg_metrics --> total_runtime_s
    agg_metrics --> num_fail_trials
```

**Aggregation Logic:**

The function performs pandas aggregation using `EpisodeConstants` fields:

```python
result_df = df.groupby(
    constants.EpisodeConstants.TASK_TEMPLATE, dropna=True
).agg({
    constants.EpisodeConstants.IS_SUCCESSFUL: ['count', 'mean'],
    constants.EpisodeConstants.EPISODE_LENGTH: 'mean',
    constants.EpisodeConstants.RUN_TIME: 'sum',
    constants.EpisodeConstants.EXCEPTION_INFO: [
        ('none_count', lambda x: x.notnull().sum())
    ],
})
```

**Sample Output Structure:**

```
|                         task |   task_num |   num_complete_trials |   mean_success_rate |   mean_episode_length |   total_runtime_s |   num_fail_trials |
|-----------------------------:|-----------:|----------------------:|--------------------:|----------------------:|------------------:|------------------:|
| CalendarAddEvent             |          0 |                     3 |                0.67 |                  15.3 |              42.1 |                 0 |
| ClockSetAlarm                |          1 |                     3 |                1.00 |                  12.7 |              35.6 |                 0 |
| ========= Average =========  |          0 |                     3 |                0.83 |                  14.0 |              38.9 |                 0 |

Success Rate by Tag and Difficulty:
|       |   mean_success_rate          |                                |
|       |   easy                       |   medium                       |   hard   |
|-------|------------------------------|--------------------------------|----------|
| time  |   1.00                       |   0.83                         |   -      |
| ui    |   0.67                       |   -                            |   -      |
```

**Metadata Integration:**

Task metadata from `task_metadata.json` is loaded via `suite_utils._extract_task_metadata()` and includes:
- `difficulty`: Task complexity level (easy/medium/hard)
- `optimal_steps`: Expected number of steps for completion
- `tags`: Categorical labels for task grouping

Sources: [android_world/suite_utils.py:622-727](), [android_world/suite_utils.py:589-620](), [android_world/constants.py:21-54]()

## Complete Example: Programmatic Suite Execution

Here's a comprehensive example demonstrating programmatic suite creation and execution with proper error handling and result processing:

```python
# Import required modules
from android_world import registry, suite_utils, checkpointer as checkpointer_lib
from android_world.agents import m3a, t3a, infer
from android_world.env import env_launcher

def run_custom_evaluation():
    # 1. Environment initialization
    env = env_launcher.load_and_setup_env(
        console_port=5554,
        emulator_setup=False,  # Assume emulator already configured
        adb_path='/path/to/adb'
    )
    
    # 2. Suite creation with specific configuration
    task_registry = registry.TaskRegistry()
    suite = suite_utils.create_suite(
        task_registry.get_registry(family=registry.TaskRegistry.ANDROID_WORLD_FAMILY),
        n_task_combinations=3,  # 3 instances per task
        seed=42,  # Reproducible parameter generation
        tasks=['CalendarAddEvent', 'ClockSetAlarm', 'SMSSendSms'],
        use_identical_params=False,  # Each instance has unique params
        env=env
    )
    suite.suite_family = registry.TaskRegistry.ANDROID_WORLD_FAMILY
    
    # 3. Agent initialization with LLM wrapper
    llm_wrapper = infer.Gpt4Wrapper('gpt-4-turbo-2024-04-09')
    agent = m3a.M3A(env, llm_wrapper)
    agent.name = 'custom_m3a_evaluation'
    
    # 4. Checkpointing setup for resumable runs
    checkpoint_dir = checkpointer_lib.create_run_directory('~/android_world/runs')
    incremental_checkpointer = checkpointer_lib.IncrementalCheckpointer(checkpoint_dir)
    
    # 5. Execute evaluation suite with full episode data collection
    print(f'Starting evaluation with {len(suite)} task types...')
    results = suite_utils.run(
        suite=suite,
        agent=agent,
        checkpointer=incremental_checkpointer,
        demo_mode=False,
        return_full_episode_data=False,  # Memory-efficient metadata only
        process_episodes_fn=suite_utils.process_episodes,
        check_episode_fn=None  # No custom episode validation
    )
    
    # 6. Result analysis and metrics generation
    df_results = suite_utils.process_episodes(results, print_summary=True)
    
    # 7. Access specific metrics
    overall_success_rate = df_results['mean_success_rate'].mean()
    total_episodes = len(results)
    
    print(f'Evaluation completed: {total_episodes} episodes, '
          f'{overall_success_rate:.2%} success rate')
    print(f'Results saved to: {checkpoint_dir}')
    
    # 8. Environment cleanup
    env.close()
    
    return df_results, checkpoint_dir

# Execute the evaluation
if __name__ == '__main__':
    results_df, output_dir = run_custom_evaluation()
```

**Key Configuration Options:**

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `n_task_combinations` | Instances per task type | `3` |
| `seed` | Reproducible random params | `42` |
| `use_identical_params` | Same params across instances | `False` |
| `return_full_episode_data` | Memory vs. detail tradeoff | `False` |
| `demo_mode` | Visual feedback during execution | `False` |

Sources: [run.py:197-243](), [android_world/suite_utils.py:423-488](), [android_world/suite_utils.py:106-172]()

## Suite Definition and Structure

The `Suite` class is a specialized dictionary that maps task names to lists of task instances. Each task instance is an instantiated `TaskEval` object with specific parameters:

```mermaid
classDiagram
    class Suite {
        +dict[str, list[TaskEval]] tasks
        +str suite_family
        +__init__()
        +suite_family(getter)
        +suite_family(setter)
    }
    
    class TaskEval {
        +float complexity
        +str name
        +tuple[str] app_names
        +dict schema
        +dict params
        +str goal
        +initialize_task(env)
        +is_successful(env)
        +tear_down(env)
        +generate_random_params()
    }
    
    Suite "1" o-- "many" TaskEval : contains
```

When creating a suite, you can control how parameters are generated for each task instance:

- Use `seed` to ensure reproducible parameter generation
- Use `use_identical_params=True` to make all instances of a task use the same parameters
- Use `tasks` to specify which tasks to include in the suite

Sources: [android_world/suite_utils.py:47-69]()</android_world/suite_utils.py:47-69>, [android_world/task_evals/task_eval.py:28-108]()</android_world/task_evals/task_eval.py:28-108>

## Special Case: MiniWoB Tasks

Android World includes support for Mini World of Bits (MiniWoB) tasks, which have a special execution flow:

```mermaid
flowchart TD
    subgraph "MiniWoB Task Execution"
        A["MiniWoBTask.initialize_task()"]
        B["Start MiniWoB Activity"]
        C["_get_episode_utterance()"]
        D["Agent Execution"]
        E["is_episode_terminated()"]
        F["get_episode_reward()"]
        G["is_successful()"]
    end

    A -->|"1. Configure task"| B
    B -->|"2. Reset and start"| C
    C -->|"3. Get task instructions"| D
    D -->|"4. Check termination"| E
    E -->|"5. If terminated"| F
    F -->|"6. Validate success"| G

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

MiniWoB tasks use a JavaScript-based environment running in a WebView, with special actions to interact with the task and evaluate success:

- The agent is instructed not to navigate away from the MiniWoB app
- The system uses a shorter transition pause (0.2 seconds) for MiniWoB tasks
- Task success is determined by the reward value returned from the environment

Sources: [android_world/task_evals/miniwob/miniwob_base.py:67-141]()</android_world/task_evals/miniwob/miniwob_base.py:67-141>, [run.py:141-192]()</run.py:141-192>

## Minimal Task Runner vs. Full Evaluation

While this page focuses on running comprehensive evaluation suites, Android World also provides a simpler way to run individual tasks using `minimal_task_runner.py`. The key differences are:

| Feature | minimal_task_runner.py | run.py |
|---------|------------------------|--------|
| Purpose | Quick testing of a single task | Comprehensive evaluation of multiple tasks |
| Configuration | Limited command-line options | Extensive configuration options |
| Task Selection | Single task (random or specified) | Multiple tasks via suite configuration |
| Checkpointing | Not supported | Fully supported |
| Result Analysis | Basic success/failure reporting | Detailed metrics and analysis |
| Agent Options | Limited to T3A with GPT-4 | Multiple agent types and configurations |

For simple experimentation, the minimal task runner can be more convenient:

```bash
python minimal_task_runner.py --task=CalendarAddEvent
```

Sources: [minimal_task_runner.py:86-130]()</minimal_task_runner.py:86-130>, [run.py:197-243]()</run.py:197-243>

## Summary

Running evaluation suites in Android World involves:

1. Creating a suite of tasks using `create_suite`
2. Initializing an agent to perform the tasks
3. Setting up checkpointing to enable resuming interrupted runs
4. Running the evaluation using `run`
5. Analyzing the results with `process_episodes`

This process enables systematic evaluation of agent performance across a variety of Android tasks, with standardized metrics and reproducible results.

For more details on analyzing results and using checkpointing to resume interrupted runs, see [Checkpointing and Result Analysis](#7.1).

Sources: [android_world/suite_utils.py:417-482]()</android_world/suite_utils.py:417-482>

---

# Page: Task Execution and Result Processing

# Task Execution and Result Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/constants.py](android_world/constants.py)
- [android_world/suite_utils.py](android_world/suite_utils.py)
- [android_world/suite_utils_test.py](android_world/suite_utils_test.py)
- [minimal_task_runner.py](minimal_task_runner.py)
- [run.py](run.py)

</details>



This document describes how AndroidWorld executes tasks and processes results during evaluation runs. The system provides a comprehensive framework for creating task suites, executing them with agents, collecting detailed episode data, and analyzing performance. The execution system supports both single-task runs and full suite evaluations with checkpointing and resumption capabilities.

## 1. Task Execution Architecture Overview

The AndroidWorld task execution system is built around several key components that work together to orchestrate agent-environment interactions and collect detailed performance data:

- **Task Suite Creation**: Generating collections of parameterized task instances
- **Execution Orchestration**: Managing the execution flow across multiple tasks
- **Episode Data Collection**: Recording detailed interaction data during task execution
- **Result Processing**: Analyzing and aggregating performance metrics
- **Checkpointing Integration**: Saving progress and enabling resumption of interrupted runs

### Core Execution Flow

```mermaid
flowchart TD
    EntryPoint["Entry Points<br/>run.py / minimal_task_runner.py"] --> CreateSuite["create_suite()<br/>Task Instance Generation"]
    CreateSuite --> LoadCheckpoint["Load Checkpointed Results"]
    LoadCheckpoint --> FilterCompleted["Filter Completed Tasks"]
    FilterCompleted --> ExecutionLoop["Task Execution Loop"]
    
    ExecutionLoop --> InitTask["task.initialize_task()"]
    InitTask --> RunEpisode["episode_runner.run_episode()"]
    RunEpisode --> AgentStep["agent.step()"]
    AgentStep --> TaskSuccess["task.is_successful()"]
    TaskSuccess --> TearDown["task.tear_down()"]
    TearDown --> SaveEpisode["checkpointer.save_episodes()"]
    SaveEpisode --> ProcessResults["process_episodes()"]
    
    ProcessResults --> NextTask{"More Tasks?"}
    NextTask -->|Yes| ExecutionLoop
    NextTask -->|No| FinalResults["Final Results Analysis"]
```

Sources: [android_world/suite_utils.py:106-172](), [android_world/suite_utils.py:423-488](), [run.py:197-243]()

## 2. Task Suite Creation and Management

### 2.1 Suite Class and Task Organization

The `Suite` class extends Python's dictionary to organize task instances by task template name. Each suite contains multiple instances of each task type with different parameter combinations.

```mermaid
classDiagram
    class Suite {
        +dict~str, list[TaskEval]~
        +suite_family: str
        +__init__(*args, **kwargs)
    }
    
    class TaskEval {
        +name: str
        +goal: str
        +params: dict
        +complexity: float
        +generate_random_params()
        +initialize_task(env)
        +is_successful(env)
        +tear_down(env)
    }
    
    Suite "1" *-- "*" TaskEval : contains
```

### 2.2 Task Instance Creation

The `create_suite()` function generates task instances with controlled randomization:

```mermaid
flowchart TD
    TaskRegistry["task_registry<br/>dict[str, Type[TaskEval]]"] --> CreateSuite["create_suite()"]
    CreateSuite --> GenerateSeeds["Generate Instance Seeds<br/>_get_instance_seed()"]
    GenerateSeeds --> InstantiateTask["_instantiate_task()"]
    InstantiateTask --> RandomParams["task.generate_random_params()"]
    RandomParams --> TaskInstance["TaskEval Instance"]
    TaskInstance --> FilterTasks["_filter_tasks()"]
    FilterTasks --> SortedSuite["Sorted Suite<br/>Alphabetical by Task Name"]
```

Key parameters for suite creation:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `n_task_combinations` | Number of instances per task type | 1 |
| `seed` | Random seed for reproducible parameters | None |
| `tasks` | Specific task names to include | None (all tasks) |
| `use_identical_params` | Use same parameters across instances | False |

Sources: [android_world/suite_utils.py:47-172](), [android_world/suite_utils.py:78-103]()

## 3. Task Execution Flow

### 3.1 Single Task Execution

The `_run_task()` function handles the execution of individual task instances:

```mermaid
sequenceDiagram
    participant Caller as "Suite Runner"
    participant RunTask as "_run_task()"
    participant Task as "TaskEval"
    participant Agent as "EnvironmentInteractingAgent"
    participant Env as "AsyncEnv"
    
    Caller->>RunTask: task, run_episode, env
    RunTask->>Task: initialize_task(env)
    RunTask->>RunTask: run_episode(task)
    RunTask->>Agent: Multiple agent.step() calls
    Agent-->>RunTask: EpisodeResult
    RunTask->>Task: is_successful(env)
    Task-->>RunTask: success_score
    RunTask->>Task: tear_down(env)
    RunTask-->>Caller: episode_data
```

### 3.2 Episode Result Structure

Each task execution produces detailed episode data with standardized keys from `EpisodeConstants`:

| Key | Type | Description |
|-----|------|-------------|
| `GOAL` | str | High-level task objective |
| `TASK_TEMPLATE` | str | Task class name |
| `EPISODE_DATA` | dict | Step-by-step interaction data |
| `IS_SUCCESSFUL` | float | Success score (0.0-1.0) |
| `RUN_TIME` | float | Total execution time in seconds |
| `EPISODE_LENGTH` | int | Number of interaction steps |
| `AGENT_NAME` | str | Name of executing agent |
| `EXCEPTION_INFO` | str\|None | Error details if execution failed |
| `AUX_DATA` | Any | Task-specific additional data |
| `SEED` | int | Random seed used for task parameters |

Sources: [android_world/suite_utils.py:223-289](), [android_world/constants.py:21-53]()

## 4. Result Processing and Analysis

### 4.1 Real-time Processing During Execution

The `_run_task_suite()` function processes results incrementally as tasks complete, calling `process_episodes()` after each task execution:

```mermaid
flowchart TD
    TaskComplete["Task Execution Complete"] --> CollectMetadata["Collect Episode Metadata"]
    CollectMetadata --> CallProcess["process_episodes(episodes_metadata)"]
    CallProcess --> ComputeMetrics["Compute Success Rates<br/>Runtime Statistics"]
    ComputeMetrics --> ExtractTaskMeta["Extract Task Metadata<br/>from task_metadata.json"]
    ExtractTaskMeta --> TagAnalysis["Analyze by Tags<br/>and Difficulty"]
    TagAnalysis --> PrintSummary["Print Summary Table<br/>with Running Totals"]
    PrintSummary --> ContinueExecution["Continue to Next Task"]
```

### 4.2 Process Episodes Function

The `process_episodes()` function aggregates results and computes key metrics:

```mermaid
classDiagram
    class "process_episodes()" {
        +episodes: list[dict]
        +print_summary: bool
        +return: DataFrame
        -_extract_task_metadata()
        -_print_results_by_tag()
    }
    
    class "Computed Metrics" {
        +num_complete_trials: int
        +mean_success_rate: float
        +mean_episode_length: float
        +total_runtime_s: float
        +num_fail_trials: int
        +difficulty: str
        +tags: list[str]
    }
    
    "process_episodes()" --> "Computed Metrics" : generates
```

Key aggregation operations:

| Metric | Calculation | Purpose |
|--------|-------------|---------|
| `num_complete_trials` | Count of episodes per task | Task coverage |
| `mean_success_rate` | Average of `is_successful` values | Performance measure |
| `mean_episode_length` | Average steps per episode | Efficiency measure |
| `total_runtime_s` | Sum of execution times | Resource usage |
| `num_fail_trials` | Count of episodes with exceptions | Error rate |

Sources: [android_world/suite_utils.py:622-727](), [android_world/suite_utils.py:589-598]()

## 5. Checkpointing and Resumption

### 5.1 Checkpoint Integration in Execution Flow

The execution system integrates checkpointing through the `_get_task_info()` function which categorizes completed and failed tasks:

```mermaid
flowchart TD
    LoadCheckpoint["checkpointer.load()"] --> GetTaskInfo["_get_task_info()"]
    GetTaskInfo --> SeparateTasks["Separate Completed<br/>vs Failed Tasks"]
    SeparateTasks --> CompletedTasks["completed_tasks<br/>dict[instance_name, episodes]"]
    SeparateTasks --> FailedTasks["failed_tasks<br/>dict[instance_name, episodes]"]
    
    CompletedTasks --> CheckExists["instance_name in completed_tasks?"]
    FailedTasks --> CheckExists
    CheckExists -->|Yes| SkipTask["Skip Task Execution"]
    CheckExists -->|No| ExecuteTask["Execute Task"]
    ExecuteTask --> SaveProgress["checkpointer.save_episodes()"]
```

Instance naming follows the pattern: `{task_name}{INSTANCE_SEPARATOR}{instance_id}`

### 5.2 Resumption Logic

The resumption logic in `_run_task_suite()` handles partial completion:

```mermaid
sequenceDiagram
    participant Suite as "_run_task_suite()"
    participant CP as "Checkpointer"
    participant TaskInfo as "_get_task_info()"
    
    Suite->>CP: load(fields=metadata_fields)
    CP-->>Suite: existing_episodes
    Suite->>TaskInfo: _get_task_info(existing_episodes)
    TaskInfo-->>Suite: completed_tasks, failed_tasks
    
    loop For each task instance
        Suite->>Suite: Check if instance_name in completed_tasks
        alt Already completed
            Suite->>Suite: Skip execution, extend episodes_metadata
        else Not completed
            Suite->>Suite: Execute task and save results
        end
    end
```

Sources: [android_world/suite_utils.py:292-316](), [android_world/suite_utils.py:358-420]()

## 6. Entry Points and Usage Patterns

### 6.1 Full Suite Execution (run.py)

The `run.py` script provides the main entry point for comprehensive evaluations:

```mermaid
flowchart TD
    RunPy["run.py"] --> LoadEnv["env_launcher.load_and_setup_env()"]
    LoadEnv --> CreateSuite["suite_utils.create_suite()"]
    CreateSuite --> GetAgent["_get_agent()"]
    GetAgent --> SetupCheckpointer["checkpointer_lib.IncrementalCheckpointer()"]
    SetupCheckpointer --> RunSuite["suite_utils.run()"]
    RunSuite --> CloseEnv["env.close()"]
```

Key command-line flags:

| Flag | Purpose | Default |
|------|---------|---------|
| `--suite_family` | Task family to run | `android_world` |
| `--n_task_combinations` | Instances per task | 1 |
| `--agent_name` | Agent type | `m3a_gpt4v` |
| `--checkpoint_dir` | Resume directory | Empty (new run) |
| `--tasks` | Specific tasks to run | None (all tasks) |

### 6.2 Single Task Execution (minimal_task_runner.py)

For quick testing and debugging, `minimal_task_runner.py` provides a simplified execution path:

```mermaid
sequenceDiagram
    participant Main as "minimal_task_runner.py"
    participant Env as "AsyncEnv"
    participant Registry as "TaskRegistry"
    participant Task as "TaskEval"
    participant Agent as "T3A"
    
    Main->>Env: load_and_setup_env()
    Main->>Registry: get_registry()
    Main->>Task: generate_random_params()
    Main->>Task: initialize_task(env)
    Main->>Agent: T3A(env, llm_wrapper)
    
    loop Until done or max steps
        Main->>Agent: step(goal)
        Agent-->>Main: response
    end
    
    Main->>Task: is_successful(env)
    Main->>Env: close()
```

### 6.3 Step Budget Allocation

Tasks receive dynamic step budgets based on their complexity scores:

```mermaid
graph LR
    TaskComplexity["task.complexity"] --> AllocateSteps["_allocate_step_budget()"]
    AllocateSteps --> StepBudget["steps = int(10 * complexity)"]
    StepBudget --> EpisodeRunner["episode_runner.run_episode()"]
```

Sources: [run.py:197-243](), [minimal_task_runner.py:86-122](), [android_world/suite_utils.py:491-502]()

## 7. Exception Handling and Error Recovery

### 7.1 Task-Level Exception Handling

The `_run_task()` function includes comprehensive exception handling to ensure evaluation continues even when individual tasks fail:

```mermaid
flowchart TD
    StartTask["Start Task Execution"] --> TryBlock["try: Task Execution"]
    TryBlock --> InitTask["task.initialize_task()"]
    InitTask --> RunEpisode["run_episode()"]
    RunEpisode --> CheckSuccess["task.is_successful()"]
    CheckSuccess --> NormalResult["Create Normal Result"]
    
    TryBlock --> ExceptBlock["except Exception"]
    ExceptBlock --> LogException["Log Exception Details"]
    LogException --> CreateFailedResult["_create_failed_result()"]
    CreateFailedResult --> ContinueExecution["Continue to Next Task"]
    
    NormalResult --> TearDown["task.tear_down()"]
    TearDown --> ContinueExecution
```

### 7.2 Failed Result Structure

When a task execution fails, `_create_failed_result()` creates a standardized failure record:

| Field | Value | Purpose |
|-------|-------|---------|
| `GOAL` | Task goal string | Maintain context |
| `TASK_TEMPLATE` | Task class name | Identify failed task |
| `IS_SUCCESSFUL` | `np.nan` | Mark as failed |
| `EXCEPTION_INFO` | Exception traceback | Debug information |
| `EPISODE_DATA` | `np.nan` | No interaction data |
| `RUN_TIME` | Actual runtime | Resource tracking |

Sources: [android_world/suite_utils.py:243-289](), [android_world/suite_utils.py:544-558]()

## 7. Summary

The Android World checkpointing system provides a robust mechanism for saving and analyzing task execution results. By using incremental checkpoints, long-running evaluations can be safely interrupted and resumed, and results can be analyzed both during and after execution.

Key components to remember:
- `Checkpointer` interface defines the core functionality
- `IncrementalCheckpointer` saves results task by task
- Task results are stored as gzipped pickle files
- Analysis is supported through selective field loading
- Checkpointing integrates seamlessly with the task execution flow

For information about running full evaluation suites that utilize this checkpointing system, see [Running Evaluation Suites](#7).

---

# Page: Example Task Implementations

# Example Task Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/task_evals/common_validators/sms_validators.py](android_world/task_evals/common_validators/sms_validators.py)
- [android_world/task_evals/common_validators/sms_validators_test.py](android_world/task_evals/common_validators/sms_validators_test.py)
- [android_world/task_evals/information_retrieval/information_retrieval_registry.py](android_world/task_evals/information_retrieval/information_retrieval_registry.py)
- [android_world/task_evals/single/osmand.py](android_world/task_evals/single/osmand.py)
- [android_world/task_evals/single/retro_music.py](android_world/task_evals/single/retro_music.py)
- [android_world/task_evals/single/simple_draw_pro.py](android_world/task_evals/single/simple_draw_pro.py)
- [android_world/task_evals/single/simple_gallery_pro.py](android_world/task_evals/single/simple_gallery_pro.py)
- [android_world/task_evals/single/sms.py](android_world/task_evals/single/sms.py)
- [android_world/task_evals/single/sms_test.py](android_world/task_evals/single/sms_test.py)
- [android_world/task_evals/single/vlc.py](android_world/task_evals/single/vlc.py)

</details>



This page showcases concrete examples of different task types to illustrate implementation patterns and best practices. Each example demonstrates how to structure tasks, implement validation logic, and handle different types of Android interactions. These implementations serve as templates for creating new tasks and understanding the AndroidWorld task system.

For detailed information about creating custom tasks, see [Task Development and Validation](#5).

## Implementation Pattern Overview

Task implementations in AndroidWorld follow consistent patterns across different app categories. All tasks inherit from the `TaskEval` base class and implement specialized validation using common validator classes.

```mermaid
graph TD
    subgraph "Task Implementation Hierarchy"
        TaskEval["TaskEval"]
        
        SimpleSMSSendSms["SimpleSMSSendSms"]
        SQLiteApp["SQLiteApp"]
        FileValidator["File Validators"]
        
        SimpleSmsSend["SimpleSmsSend"]
        SimpleSmsReply["SimpleSmsReply"] 
        SimpleSmsSendClipboardContent["SimpleSmsSendClipboardContent"]
        SimpleSmsResend["SimpleSmsResend"]
        
        RetroCreatePlaylist["RetroCreatePlaylist"]
        RetroPlaylistDuration["RetroPlaylistDuration"] 
        RetroSavePlaylist["RetroSavePlaylist"]
        
        OsmAndFavorite["OsmAndFavorite"]
        OsmAndMarker["OsmAndMarker"]
        OsmAndTrack["OsmAndTrack"]
        
        TaskEval --> SimpleSMSSendSms
        TaskEval --> SQLiteApp
        TaskEval --> FileValidator
        TaskEval --> OsmAndFavorite
        TaskEval --> OsmAndTrack
        
        SimpleSMSSendSms --> SimpleSmsSend
        SimpleSMSSendSms --> SimpleSmsReply
        SimpleSMSSendSms --> SimpleSmsSendClipboardContent
        SimpleSMSSendSms --> SimpleSmsResend
        
        TaskEval --> RetroCreatePlaylist
        RetroCreatePlaylist --> RetroPlaylistDuration
        RetroCreatePlaylist --> RetroSavePlaylist
        
        SQLiteApp --> OsmAndMarker
    end
```

Sources: 
- [android_world/task_evals/common_validators/sms_validators.py:183-196]()
- [android_world/task_evals/single/sms.py:28-314]()
- [android_world/task_evals/single/retro_music.py:120-306]()
- [android_world/task_evals/single/osmand.py:200-456]()

## Core Implementation Components

All task implementations follow a standardized structure with specific class attributes and methods:

```mermaid
classDiagram
    class TaskEval {
        +app_names: tuple
        +complexity: float
        +schema: dict
        +template: str
        +initialize_task(env)
        +is_successful(env): float
        +tear_down(env)
        +generate_random_params(): dict
    }
    
    class SimpleSmsSend {
        +app_names: ("simple sms messenger",)
        +complexity: 1.2
        +template: "Send a text message..."
        +generate_random_params(): dict
    }
    
    class RetroCreatePlaylist {
        +app_names: ["retro music"]
        +complexity: 2.4
        +schema: playlist_schema
        +initialize_task(env)
        +is_successful(env): float
        +tear_down(env)
    }
    
    TaskEval <|-- SimpleSmsSend
    TaskEval <|-- RetroCreatePlaylist
```

Essential components:
- **app_names**: Tuple of target applications (`("simple sms messenger",)`)
- **complexity**: Difficulty rating (1.2 for basic SMS, 2.4 for playlists)
- **schema**: JSON schema defining valid parameters
- **template**: String template for goal description
- **initialize_task()**: Environment setup and data preparation
- **is_successful()**: Success validation logic
- **tear_down()**: Cleanup and state restoration
- **generate_random_params()**: Parameter randomization

Sources:
- [android_world/task_evals/single/sms.py:28-35]()
- [android_world/task_evals/single/retro_music.py:120-136]()
- [android_world/task_evals/common_validators/sms_validators.py:197-207]()

## SMS and Communication Tasks

SMS tasks evaluate an agent's ability to send, reply to, and manage text messages using the Simple SMS Messenger app.

```mermaid
graph TD
    subgraph "SMS Task Hierarchy"
        SimpleSMSSendSms["SimpleSMSSendSms (Base class)"]
        
        SimpleSmsSend["SimpleSmsSend - Basic sending"]
        SimpleSmsSendAfterCall["SimpleSmsSendAfterCall - Send after missed call"]
        SimpleSmsReplyMostRecent["SimpleSmsReplyMostRecent - Reply to most recent"]
        SimpleSmsReply["SimpleSmsReply - Reply to contact"]
        SimpleSmsSendClipboardContent["SimpleSmsSendClipboardContent - Send clipboard text"]
        SimpleSmsSendReceivedAddress["SimpleSmsSendReceivedAddress - Forward address"]
        SimpleSmsResend["SimpleSmsResend - Resend a message"]
        
        SimpleSMSSendSms --> SimpleSmsSend
        SimpleSMSSendSms --> SimpleSmsSendAfterCall
        SimpleSMSSendSms --> SimpleSmsReplyMostRecent
        SimpleSMSSendSms --> SimpleSmsReply
        SimpleSMSSendSms --> SimpleSmsSendClipboardContent
        SimpleSMSSendSms --> SimpleSmsSendReceivedAddress
        SimpleSMSSendSms --> SimpleSmsResend
    end
```

### Basic SMS Task Implementation

The `SimpleSmsSend` class demonstrates the simplest SMS task implementation:

**Class Definition:**
```python
class SimpleSmsSend(sms_validators.SimpleSMSSendSms):
    template = (
        "Send a text message using Simple SMS Messenger to {number} with message:"
        " {message}"
    )
```

**Validation Process:**
```mermaid
graph TD
    initialize["initialize_task()"]
    clearSMS["clear_sms_and_threads()"]
    checkTime["get_android_time()"]
    validateInit["Check no duplicate messages"]
    
    execute["Agent Execution"]
    
    validate["is_successful()"]
    getSent["get_sent_messages()"]
    checkSent["was_sent() validation"]
    checkApp["Verify correct app"]
    
    initialize --> clearSMS
    clearSMS --> checkTime
    checkTime --> validateInit
    validateInit --> execute
    execute --> validate
    validate --> getSent
    getSent --> checkSent
    checkSent --> checkApp
```

**Database Validation:**
The task queries `content://sms/sent` using ADB and validates using `was_sent()` function which checks:
- Phone number match (normalized)
- Message body match (fuzzy matching)
- Timestamp within 5-minute window
- Correct app context (`com.simplemobiletools.smsmessenger`)

Sources:
- [android_world/task_evals/single/sms.py:28-35]()
- [android_world/task_evals/common_validators/sms_validators.py:183-276]()
- [android_world/task_evals/common_validators/sms_validators.py:93-152]()

### Advanced SMS Task Examples

Complex SMS tasks demonstrate sophisticated environment setup and validation patterns:

#### 1. SimpleSmsReplyMostRecent Implementation

**Setup Process:**
```python
def initialize_task(self, env: interface.AsyncEnv) -> None:
    super().initialize_task(env)
    adb_utils.disable_headsup_notifications(env.controller)
    
    # Send random distractor messages
    for _ in range(random.randint(0, 5)):
        adb_utils.text_emulator(
            env.controller,
            user_data_generation.generate_random_number(),
            self._generate_non_goal_message(),
        )
    
    # Send target message last to ensure it's most recent
    adb_utils.text_emulator(
        env.controller,
        self.params["number"],
        most_recent_message,
    )
```

#### 2. SimpleSmsSendClipboardContent Implementation

**Clipboard Integration:**
```python
def initialize_task(self, env: interface.AsyncEnv) -> None:
    super().initialize_task(env)
    adb_utils.set_clipboard_contents(self.params["message"], env.controller)
```

#### 3. SimpleSmsResend Implementation

**Message History Tracking:**
```python
def initialize_task(self, env: interface.AsyncEnv) -> None:
    # Send initial message through tool controller
    controller = tools.AndroidToolController(env.controller)
    controller.send_sms(self.params["number"], self.params["message"])
    
    # Send request to resend
    adb_utils.text_emulator(
        env.controller,
        self.params["number"],
        "Sorry, there was a glitch, what was the last message you sent me?",
    )
    self.before_messages = self.get_sent_messages(env.controller)

def is_successful(self, env: interface.AsyncEnv) -> float:
    after_messages = self.get_sent_messages(env.controller)
    if len(after_messages) != len(self.before_messages) + 1:
        return 0.0
    return 1.0 if sms_validators.sms_are_equal(
        after_messages[0], self.before_messages[-1]
    ) else 0.0
```

Sources:
- [android_world/task_evals/single/sms.py:57-113]()
- [android_world/task_evals/single/sms.py:158-171]()
- [android_world/task_evals/single/sms.py:246-309]()

### SMS Validation Implementation Details

The SMS validation system uses multiple layers of verification:

#### Message Parsing and Validation Pipeline

```mermaid
graph TD
    adbQuery["adb_utils.issue_generic_request()"]
    parseResponse["_decode_messages_from_response()"]
    parseMessage["parse_message() for each row"]
    validateSent["was_sent() validation"]
    
    phoneNorm["Normalize phone number"]
    fuzzyMatch["fuzzy_match_lib.fuzzy_match()"]
    timeCheck["Check timestamp window"]
    
    adbQuery --> parseResponse
    parseResponse --> parseMessage
    parseMessage --> validateSent
    validateSent --> phoneNorm
    validateSent --> fuzzyMatch
    validateSent --> timeCheck
```

#### Core Validation Functions

**Message Parsing:**
```python
def parse_message(row: str) -> dict[str, str]:
    # Handles SMS database row format:
    # "Row: 0 _id=5, thread_id=5, body=Hello, World, read=1"
    # Special handling for body field containing commas
    body_start = row.find("body=")
    if body_start != -1:
        # Extract body content carefully to handle commas
        body_content = row[body_start + 5:]
        # Find next field boundary
```

**Timestamp Validation:**
```python
def was_sent(messages, phone_number, body, current_time_ms, time_mins=5):
    n_minutes_ms = time_mins * 60 * 1000
    for message in messages:
        fields = parse_message(message)
        msg_number = fields["address"].replace("-", "").replace(" ", "")
        msg_date = int(fields["date"])
        
        if (msg_number == phone_number and 
            fuzzy_match_lib.fuzzy_match(fields["body"], body) and 
            (current_time_ms - msg_date <= n_minutes_ms)):
            return True
```

**Database Access Pattern:**
- Query: `content://sms/sent` for sent messages
- Query: `content://sms/inbox` for received messages  
- Database path: `/data/data/com.android.providers.telephony/databases/mmssms.db`
- Tables: `sms`, `threads`

Sources:
- [android_world/task_evals/common_validators/sms_validators.py:30-75]()
- [android_world/task_evals/common_validators/sms_validators.py:93-152]()
- [android_world/task_evals/common_validators/sms_validators.py:211-217]()
- [android_world/task_evals/common_validators/sms_validators.py:176-180]()

## Media and Entertainment Tasks

Media tasks test an agent's ability to interact with media players, gallery apps, and manage audio/video content.

### Retro Music Task Implementation Examples

Retro Music tasks demonstrate complex database validation and media file management:

#### RetroCreatePlaylist Implementation

**Class Structure:**
```python
class RetroCreatePlaylist(task_eval.TaskEval):
    app_names = ['retro music']
    complexity = 2.4
    schema = {
        'type': 'object',
        'properties': {
            'playlist_name': {'type': 'string'},
            'files': {'type': 'array', 'items': {'type': 'string'}},
        },
        'required': ['playlist_name', 'files'],
    }
```

**Database Query System:**
```mermaid
graph TD
    pullDB["env.controller.pull_file()"]
    queryDB["sqlite_utils.execute_query()"]
    joinQuery["PlaylistEntity JOIN SongEntity"]
    validate["sqlite_validators.verify_playlist()"]
    
    pullDB --> queryDB
    queryDB --> joinQuery
    joinQuery --> validate
    
    subgraph "Database Schema"
        PlaylistEntity["PlaylistEntity<br/>playlist_id, playlist_name"]
        SongEntity["SongEntity<br/>song_key, title, playlist_creator_id"]
        PlaylistEntityPlaylistEntity["ROW_NUMBER() window function<br/>for order validation"]
    end
```

**File Setup Process:**
```python
def initialize_task(self, env: interface.AsyncEnv):
    user_data_generation.clear_internal_storage(env)
    _clear_playlist_dbs(env)
    
    # Create MP3 files with metadata
    for file in self.params['files'] + self.params['noise_files']:
        user_data_generation.write_mp3_file_to_device(
            file_utils.convert_to_posix_path(device_constants.MUSIC_DATA, file),
            env,
            title=file.split('.')[0],
            artist=random.choice(user_data_generation.COMMON_GIVEN_NAMES),
            duration_milliseconds=random.randint(3 * 60 * 1000, 5 * 60 * 1000),
        )
    _scan_music_directory(env)  # Trigger media scanner
```

#### Advanced Playlist Examples

**RetroPlaylistDuration** - Duration-Based Validation:
```python
def is_successful(self, env: interface.AsyncEnv) -> float:
    songs = _get_playlist_data(env)
    total_ms = sum(song.duration_ms for song in songs 
                   if song.playlist_name == self.params['playlist_name'])
    return float(45 * 60 * 1000 <= total_ms <= 50 * 60 * 1000)
```

**RetroSavePlaylist** - File Export Validation:
```python
def is_successful(self, env: interface.AsyncEnv) -> float:
    playlist_exists = file_utils.check_file_exists(
        file_utils.convert_to_posix_path(
            device_constants.DOWNLOAD_DATA,
            self.params['playlist_name'] + '.m3u',
        ),
        env.controller,
    )
    return (super().is_successful(env) + int(playlist_exists)) / 2.0
```

Sources:
- [android_world/task_evals/single/retro_music.py:120-176]()
- [android_world/task_evals/single/retro_music.py:246-293]()
- [android_world/task_evals/single/retro_music.py:209-233]()
- [android_world/task_evals/single/retro_music.py:41-77]()

### VLC Player Tasks

Tasks for the VLC media player include:

1. **Video Playlist Management**:
   - `VlcCreatePlaylist`: Create a video playlist
   - `VlcCreateTwoPlaylists`: Create two separate playlists

Example task goal:
```
Create a playlist titled "Adventure Playlist" with the following files in VLC (located in Internal Memory/VLCVideos), in order: clip_12_HD.mp4, footage_35_raw.mp4, scene_7_4K.mp4
```

Sources:
- [android_world/task_evals/single/vlc.py:87-152]()

### Gallery Tasks

Tasks for Simple Gallery Pro:

1. **Image Management**:
   - `SaveCopyOfReceiptTaskEval`: Copy an image to a new location

Example task goal:
```
In Simple Gallery Pro, copy receipt_xyz123.jpg in DCIM and save a copy with the same name in Download
```

Sources:
- [android_world/task_evals/single/simple_gallery_pro.py:27-87]()

### Media Task Validation Patterns

Media tasks use sophisticated database validation combining SQLite queries with file system checks:

#### Database Path Patterns
```mermaid
graph TD
    subgraph "Application Database Locations"
        retroDB["/data/data/code.name.monkey.retromusic/databases/playlist.db"]
        vlcDB["/data/data/org.videolan.vlc/app_db/vlc_media.db"]  
        playbackDB["/data/data/code.name.monkey.retromusic/databases/music_playback_state.db"]
    end
    
    subgraph "Validation Queries"
        retroQuery["PlaylistEntity JOIN SongEntity<br/>with ROW_NUMBER() window"]
        vlcQuery["PlaylistMediaRelation JOIN Playlist JOIN Media"]
        queueQuery["SELECT title from playing_queue"]
    end
    
    retroDB --> retroQuery
    vlcDB --> vlcQuery
    playbackDB --> queueQuery
```

#### Complex Join Query Example

**Retro Music Playlist Query:**
```sql
SELECT
    pe.playlist_name AS playlist_name,
    se.title AS media_file_name,
    se.duration AS duration_ms,
    ROW_NUMBER() OVER (
        PARTITION BY pe.playlist_name
        ORDER BY se.song_key
    ) - 1 AS order_in_playlist
FROM PlaylistEntity pe
JOIN SongEntity se ON pe.playlist_id = se.playlist_creator_id
ORDER BY pe.playlist_name, order_in_playlist;
```

#### Validation Execution Pattern

```mermaid
graph TD
    pullFile["env.controller.pull_file(db_path)"]
    localPath["file_utils.convert_to_posix_path()"]
    executeQuery["sqlite_utils.execute_query()"]
    validateResult["sqlite_validators.verify_playlist()"]
    
    clearDB["sqlite_utils.delete_all_rows_from_table()"]
    setupFiles["user_data_generation.write_mp3_file_to_device()"]
    scanMedia["_scan_music_directory()"]
    
    subgraph "Initialization"
        clearDB --> setupFiles
        setupFiles --> scanMedia
    end
    
    subgraph "Validation"
        pullFile --> localPath
        localPath --> executeQuery
        executeQuery --> validateResult
    end
```

Sources:
- [android_world/task_evals/single/retro_music.py:41-59]()
- [android_world/task_evals/single/retro_music.py:62-77]()
- [android_world/task_evals/single/vlc.py:33-47]()
- [android_world/task_evals/single/retro_music.py:100-108]()

## Maps and Navigation Tasks

These tasks evaluate an agent's ability to interact with the OsmAnd maps application.

### OsmAnd Tasks

1. **Location Marking**:
   - `OsmAndFavorite`: Add a favorite location 
   - `OsmAndMarker`: Add a location marker

2. **Route Planning**:
   - `OsmAndTrack`: Save a track with multiple waypoints

Example task goal:
```
Add a favorite location marker for Malbun, Liechtenstein in the OsmAnd maps app.
```

Sources:
- [android_world/task_evals/single/osmand.py:206-456]()

### OsmAnd Maps Task Implementation Examples

OsmAnd tasks demonstrate XML file processing, coordinate validation, and complex file system operations:

#### File Path Management

```mermaid
graph TD
    subgraph "OsmAnd File Locations"
        deviceFiles["/data/media/0/Android/data/net.osmand/files"]
        legacyFiles["/data/data/net.osmand/files"]
        favoritesPath["/favorites/favorites.gpx"]
        legacyFavPath["/favourites_bak.gpx"]
        tracksPath["/tracks/*.gpx"]
        markersDB["/data/data/net.osmand/databases/map_markers_db"]
    end
    
    subgraph "Validation Types"
        xmlValidation["XML/GPX File Parsing"]
        sqliteValidation["SQLite Database Query"]
        coordValidation["Coordinate Matching"]
    end
    
    deviceFiles --> favoritesPath
    legacyFiles --> legacyFavPath
    deviceFiles --> tracksPath
    legacyFiles --> markersDB
    
    favoritesPath --> xmlValidation
    markersDB --> sqliteValidation
    xmlValidation --> coordValidation
```

#### OsmAndFavorite Implementation

**XML Processing Pattern:**
```python
def is_successful(self, env: interface.AsyncEnv) -> float:
    if not file_utils.check_file_exists(_FAVORITES_PATH, env.controller):
        return 0.0
    with file_utils.tmp_file_from_device(_FAVORITES_PATH, env.controller) as favorites_file:
        if _favorites_contains(
            ElementTree.parse(favorites_file).getroot(), 
            self.params['location']
        ):
            return super().is_successful(env)
    return 0.0

def _favorites_contains(favorites: ElementTree.Element, location: str) -> bool:
    return any([
        _waypoint_matches_location(waypoint, location)
        for waypoint in favorites.findall('gpx:wpt', _FAVORITES_XML_NAMESPACES)
    ])
```

#### OsmAndMarker SQLite Implementation

**Database Schema Integration:**
```python
class OsmAndMarker(_OsmTaskEval, sqlite_validators.SQLiteApp):
    db_path = '/data/data/net.osmand/databases/map_markers_db'
    db_key = 'marker_id'
    table_name = 'map_markers'
    row_type = sqlite_schema_utils.OsmAndMapMarker
    
    def is_successful(self, env: interface.AsyncEnv) -> float:
        for row in self.list_rows(env):
            if _marker_matches_location(row, self.params['location']):
                return super().is_successful(env)
        return 0.0
```

#### OsmAndTrack Complex Validation

**GPX Track Processing:**
```python
def is_successful(self, env: interface.AsyncEnv) -> float:
    with file_utils.tmp_directory_from_device(
        file_utils.convert_to_posix_path(_DEVICE_FILES, 'tracks'),
        env.controller,
    ) as tracks_directory:
        for track_file in os.listdir(tracks_directory):
            if _track_matches(
                _track_points(ElementTree.parse(track_file_path).getroot()),
                self._target_waypoint_coords,
            ):
                return super().is_successful(env)
    return 0.0

def _track_matches(track_points, target_waypoint_coords, delta_deg=0.001):
    target_iter = iter(target_waypoint_coords)
    target_coords = next(target_iter)
    for track_point in track_points:
        if _coords_match(track_point, target_coords, delta_deg):
            target_coords = next(target_iter, None)
            if target_coords is None:
                return True
    return False
```

Sources:
- [android_world/task_evals/single/osmand.py:32-61]()
- [android_world/task_evals/single/osmand.py:206-244]()
- [android_world/task_evals/single/osmand.py:279-307]()
- [android_world/task_evals/single/osmand.py:390-456]()
- [android_world/task_evals/single/osmand.py:347-370]()

## System Tasks

System tasks evaluate an agent's ability to interact with device settings and system functions.

### Settings Tasks

1. **Display Settings**:
   - `SystemBrightnessMax`: Set brightness to maximum
   - `SystemBrightnessMin`: Set brightness to minimum

2. **Connectivity Settings**:
   - `SystemWifiTurnOn`/`SystemWifiTurnOff`: Toggle WiFi
   - `SystemBluetoothTurnOn`/`SystemBluetoothTurnOff`: Toggle Bluetooth

3. **App Navigation**:
   - `OpenAppTaskEval`: Open a specific application

Example task goal:
```
Turn wifi on.
```

Sources:
- [android_world/task_evals/single/system.py:29-499]()

### Clipboard Tasks

`SystemCopyToClipboard`: Copy specific text to the system clipboard.

Example task goal:
```
Copy the following text to the clipboard: 1234 Elm St, Springfield, IL
```

Sources:
- [android_world/task_evals/single/system.py:297-381]()

## Information Retrieval Task System

Information retrieval tasks demonstrate dynamic task generation using protocol buffer definitions and registry patterns:

#### Dynamic Task Creation Architecture

```mermaid
graph TD
    subgraph "Registry System"
        textproto["tasks.textproto"]
        taskPB2["task_pb2.Task"]
        registry["InformationRetrievalRegistry"]
        dynamicClass["_build_task_class()"]
    end
    
    subgraph "Generated Task Classes"
        SportsTrackerActivitiesOnDate["SportsTrackerActivitiesOnDate"]
        SportsTrackerActivityDuration["SportsTrackerActivityDuration"] 
        TasksDueNextWeek["TasksDueNextWeek"]
        SportsTrackerTotalDistance["SportsTrackerTotalDistanceForCategoryOverInterval"]
    end
    
    textproto --> taskPB2
    taskPB2 --> registry
    registry --> dynamicClass
    dynamicClass --> SportsTrackerActivitiesOnDate
    dynamicClass --> SportsTrackerActivityDuration
    dynamicClass --> TasksDueNextWeek
    dynamicClass --> SportsTrackerTotalDistance
```

#### Dynamic Class Generation Implementation

**Registry Pattern:**
```python
class InformationRetrievalRegistry(Generic[TaskType]):
    def _build_task_class(self, task_proto: task_pb2.Task) -> TaskType:
        @classmethod
        def generate_random_params(cls) -> dict[str, Any]:
            params = {}
            for task_param in task_proto.task_params:
                params[task_param.name] = random.choice(
                    list(task_param.possible_values)
                )
            return params

        @property
        def task_template(self) -> task_pb2.Task:
            return task_proto

        return type(
            task_proto.name,  # Dynamic class name
            (self.task_type,),  # Base class
            {
                'generate_random_params': generate_random_params,
                'task_template': task_template,
                'complexity': _COMPLEXITY_OVERRIDES.get(
                    task_proto.name, _DEFAULT_COMPLEXITY
                ),
            },
        )
```

#### Complexity Override System

```python
_COMPLEXITY_OVERRIDES = {
    'SportsTrackerActivitiesOnDate': 2,
    'SportsTrackerActivityDuration': 1.2,
    'SportsTrackerTotalDistanceForCategoryOverInterval': 2.2,
    'SportsTrackerTotalDurationForCategoryThisWeek': 1.6,
    'TasksDueNextWeek': 1.2,
}
```

**Example Generated Task Goals:**
- `SportsTrackerActivitiesOnDate`: "Find activities logged on March 15, 2024 in Sports Tracker"  
- `TasksDueNextWeek`: "Find out how many tasks are due next week in the Tasks app"
- `SportsTrackerTotalDistanceForCategoryOverInterval`: "Find the total distance for running activities this week in Sports Tracker"

Sources:
- [android_world/task_evals/information_retrieval/information_retrieval_registry.py:42-74]()
- [android_world/task_evals/information_retrieval/information_retrieval_registry.py:75-113]()
- [android_world/task_evals/information_retrieval/information_retrieval_registry.py:32-39]()

## Creating a Simple Drawing Task

As an example of a simple file-creation task, `SimpleDrawProCreateDrawing` creates and validates a drawing:

```
Create a new drawing in Simple Draw Pro. Name it drawing_xyz.png. Save it in the Pictures folder within the sdk_gphone_x86_64 storage area.
```

This task validates success by checking if the specified file exists in the expected location.

Sources:
- [android_world/task_evals/single/simple_draw_pro.py:27-87]()

## Task Implementation Pattern

Most example tasks follow a consistent implementation pattern:

```mermaid
graph TD
    subgraph "Task Implementation Pattern"
        Define["Define Task Class:<br>- Inherit from TaskEval<br>- Set app_names, complexity<br>- Define schema & template"]
        Initialize["Implement initialize_task():<br>- Set up initial state<br>- Clear databases/files<br>- Prepare test data"]
        Validate["Implement is_successful():<br>- Check for expected state<br>- Query databases or files<br>- Examine UI elements"]
        Cleanup["Implement tear_down():<br>- Clean up databases<br>- Remove files<br>- Restore original state"]
        Params["Implement generate_random_params():<br>- Create randomized test data"]
        
        Define --> Initialize
        Initialize --> Validate
        Validate --> Cleanup
        Define --> Params
    end
```

Sources:
- [android_world/task_evals/common_validators/sms_validators.py:183-295]()
- [android_world/task_evals/single/retro_music.py:120-145]()
- [android_world/task_evals/single/osmand.py:206-240]()

## Task Complexity Ratings

Tasks are assigned complexity ratings that reflect their relative difficulty:

| Task Type | Example | Complexity | Validation Method |
|-----------|---------|------------|-------------------|
| Basic SMS | SimpleSmsSend | 1.2 | SMS database check |
| Clipboard SMS | SimpleSmsSendClipboardContent | 1.2 | SMS database check |
| Address Forwarding | SimpleSmsSendReceivedAddress | 1.8 | SMS database check |
| Create Playlist | RetroCreatePlaylist | 2.4 | SQLite database query |
| Playlist with Duration | RetroPlaylistDuration | 3.0 | SQLite database query |
| Create Two Playlists | VlcCreateTwoPlaylists | 4.8 | SQLite database query |
| Track with Waypoints | OsmAndTrack | 12.0 | GPX file check |

Sources:
- [android_world/task_evals/single/sms.py:28-313]()
- [android_world/task_evals/single/retro_music.py:120-295]()
- [android_world/task_evals/single/vlc.py:87-152]()
- [android_world/task_evals/single/osmand.py:206-456]()

---

# Page: Communication and SMS Tasks

# Communication and SMS Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/task_evals/common_validators/sms_validators.py](android_world/task_evals/common_validators/sms_validators.py)
- [android_world/task_evals/common_validators/sms_validators_test.py](android_world/task_evals/common_validators/sms_validators_test.py)
- [android_world/task_evals/single/sms.py](android_world/task_evals/single/sms.py)
- [android_world/task_evals/single/sms_test.py](android_world/task_evals/single/sms_test.py)

</details>



This document covers the implementation patterns and validation framework for SMS and communication-related tasks in AndroidWorld. These tasks demonstrate how agents can interact with messaging applications, validate SMS operations through database queries, and handle various communication scenarios including sending, replying, and forwarding messages.

For information about general task validation patterns, see [Task Validation Framework](#5.1). For details on device setup and app configuration, see [Device and Application Configuration](#6.1).

## SMS Task Architecture

The SMS task system operates through multiple layers, from high-level task definitions down to Android database validation:

```mermaid
graph TB
    subgraph "Task Layer"
        SimpleSmsSend["SimpleSmsSend<br/>Basic SMS sending"]
        SimpleSmsReply["SimpleSmsReply<br/>Reply to specific number"]
        SimpleSmsReplyMostRecent["SimpleSmsReplyMostRecent<br/>Reply to latest message"]
        SimpleSmsSendClipboard["SimpleSmsSendClipboardContent<br/>Send clipboard content"]
        SimpleSmsResend["SimpleSmsResend<br/>Resend previous message"]
    end
    
    subgraph "Validation Framework"
        SimpleSMSSendSms["SimpleSMSSendSms<br/>Base SMS task class"]
        parse_message["parse_message()<br/>Parse SMS query results"]
        was_sent["was_sent()<br/>Validate message sending"]
        sms_are_equal["sms_are_equal()<br/>Compare messages"]
    end
    
    subgraph "Android Integration"
        ContentProvider["content://sms/sent<br/>content://sms/inbox<br/>Android ContentProvider"]
        MMSDatabase["/data/data/com.android.providers.telephony<br/>/databases/mmssms.db<br/>SQLite Database"]
        SimpleMessengerApp["com.simplemobiletools.smsmessenger<br/>Simple SMS Messenger App"]
    end
    
    subgraph "ADB Layer"
        adb_utils["adb_utils.issue_generic_request()<br/>shell content query"]
        text_emulator["adb_utils.text_emulator()<br/>Inject incoming SMS"]
        sql_commands["adb_utils.execute_sql_command()<br/>Database operations"]
    end
    
    %% Task inheritance
    SimpleSmsSend --> SimpleSMSSendSms
    SimpleSmsReply --> SimpleSMSSendSms
    SimpleSmsReplyMostRecent --> SimpleSMSSendSms
    SimpleSmsSendClipboard --> SimpleSMSSendSms
    SimpleSmsResend --> SimpleSMSSendSms
    
    %% Validation flow
    SimpleSMSSendSms --> parse_message
    SimpleSMSSendSms --> was_sent
    SimpleSMSSendSms --> sms_are_equal
    
    %% Android integration
    parse_message --> ContentProvider
    was_sent --> ContentProvider
    ContentProvider --> MMSDatabase
    SimpleSMSSendSms --> SimpleMessengerApp
    
    %% ADB integration
    ContentProvider --> adb_utils
    MMSDatabase --> sql_commands
    text_emulator --> MMSDatabase
```

**Sources:** [android_world/task_evals/common_validators/sms_validators.py:183-287](), [android_world/task_evals/single/sms.py:28-314]()

## Base SMS Validation Framework

The `SimpleSMSSendSms` class provides the foundation for all SMS-related tasks through database-level validation:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `SimpleSMSSendSms` | Base task class for SMS validation | `initialize_task()`, `is_successful()`, `get_sent_messages()` |
| `parse_message()` | Parse ADB query results into dictionaries | Handles comma-separated key-value pairs |
| `was_sent()` | Validate message sending within time window | Fuzzy matching and timestamp validation |
| `clear_sms_and_threads()` | Reset SMS database state | Clears `sms` and `threads` tables |

The validation framework operates by querying Android's SMS ContentProvider through ADB commands:

```mermaid
sequenceDiagram
    participant Task as "SMS Task"
    participant Validator as "SMS Validator"
    participant ADB as "adb_utils"
    participant Android as "Android Device"
    participant Database as "mmssms.db"
    
    Task->>Validator: initialize_task()
    Validator->>ADB: clear_sms_and_threads()
    ADB->>Database: DELETE FROM sms; DELETE FROM threads;
    
    Note over Task: Agent performs SMS actions
    
    Task->>Validator: is_successful()
    Validator->>ADB: issue_generic_request("shell content query --uri content://sms/sent")
    ADB->>Android: Query SMS ContentProvider
    Android->>Database: SELECT from sms table
    Database->>Android: SMS records
    Android->>ADB: Raw query results
    ADB->>Validator: Encoded response
    Validator->>Validator: parse_message() + was_sent()
    Validator->>Task: Success/failure result
```

**Sources:** [android_world/task_evals/common_validators/sms_validators.py:30-181](), [android_world/task_evals/common_validators/sms_validators.py:211-276]()

## Message Parsing and Validation

The SMS validation system handles Android's query response format through structured parsing:

### Message Format Parsing

The `parse_message()` function processes ADB query results like:
```
Row: 0 _id=5, thread_id=5, body=Hello, World, read=1, date=1693421073675
```

Key parsing challenges handled:
- **Body field with commas**: Special handling for message content containing commas [android_world/task_evals/common_validators/sms_validators.py:53-64]()
- **Key-value extraction**: Splits on `=` and `,` while preserving message integrity [android_world/task_evals/common_validators/sms_validators.py:66-75]()
- **Multiple formats**: Handles both `key=value` and `key:value` formats [android_world/task_evals/common_validators/sms_validators.py:72-74]()

### Validation Logic

The `was_sent()` function implements time-windowed validation:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `messages` | List of parsed SMS records | Required |
| `phone_number` | Target phone number (spaces/dashes removed) | Required |
| `body` | Message content (fuzzy matched) | Required |
| `current_time_ms` | Current Android time in milliseconds | Required |
| `time_mins` | Validation window in minutes | 5 minutes |

**Sources:** [android_world/task_evals/common_validators/sms_validators.py:93-152](), [android_world/task_evals/common_validators/sms_validators.py:155-174]()

## Common SMS Task Patterns

### Basic SMS Sending

The `SimpleSmsSend` task demonstrates the simplest SMS validation pattern:

```python
class SimpleSmsSend(sms_validators.SimpleSMSSendSms):
    template = "Send a text message using Simple SMS Messenger to {number} with message: {message}"
```

**Schema**: `{"number": "string", "message": "string"}`
**Complexity**: 1.2

### Reply-Based Tasks

Reply tasks inject incoming messages during initialization and validate outgoing responses:

| Task Class | Scenario | Initialization Pattern |
|------------|----------|------------------------|
| `SimpleSmsReply` | Reply to specific number | Injects random messages + target message |
| `SimpleSmsReplyMostRecent` | Reply to latest message | Injects multiple messages, target is most recent |

Both tasks use notification management to prevent UI interference:

```python
adb_utils.disable_headsup_notifications(env.controller)
# ... inject messages ...
adb_utils.enable_headsup_notifications(env.controller)
```

**Sources:** [android_world/task_evals/single/sms.py:57-156]()

### Content-Based Tasks

Advanced tasks manipulate device state or forward information:

| Task Class | Content Source | Validation Target |
|------------|----------------|------------------|
| `SimpleSmsSendClipboardContent` | Android clipboard | Clipboard content as message body |
| `SimpleSmsSendReceivedAddress` | Incoming SMS with address | Forward address to different contact |
| `SimpleSmsResend` | Previously sent message | Duplicate of previous message |

The clipboard task demonstrates state preparation:
```python
def initialize_task(self, env: interface.AsyncEnv) -> None:
    super().initialize_task(env)
    adb_utils.set_clipboard_contents(self.params["message"], env.controller)
```

**Sources:** [android_world/task_evals/single/sms.py:158-314]()

## Database Integration Details

### SMS Database Structure

AndroidWorld interacts with the system SMS database at:
- **Path**: `/data/data/com.android.providers.telephony/databases/mmssms.db`
- **Key Tables**: `sms`, `threads`
- **Access Method**: ADB shell content queries and direct SQLite commands

### Query Patterns

| Operation | ADB Command | Purpose |
|-----------|-------------|---------|
| Get sent messages | `shell content query --uri content://sms/sent` | Validation of outgoing SMS |
| Get received messages | `shell content query --uri content://sms/inbox` | Task state setup |
| Clear SMS data | `DELETE FROM sms; DELETE FROM threads;` | Reset for clean testing |

### App Selection Rationale

AndroidWorld uses Simple SMS Messenger (`com.simplemobiletools.smsmessenger`) instead of the default Android messaging app because:
- **Immediate UI synchronization** with SQLite database changes
- **No hidden caching** that delays UI updates
- **Reliable state reflection** for validation purposes

**Sources:** [android_world/task_evals/common_validators/sms_validators.py:176-180](), [android_world/task_evals/common_validators/sms_validators.py:186-194]()

## Task Implementation Inheritance Hierarchy

```mermaid
classDiagram
    class TaskEval {
        +complexity: float
        +schema: dict
        +template: string
        +initialize_task()
        +is_successful()
        +tear_down()
        +generate_random_params()
    }
    
    class SimpleSMSSendSms {
        +app_names: tuple
        +complexity: 1.2
        +messages: list
        +get_sent_messages()
        +get_android_time()
        +initialize_task()
        +is_successful()
        +generate_random_params()
    }
    
    class SimpleSmsSend {
        +template: "Send a text message..."
    }
    
    class SimpleSmsReply {
        +complexity: 1.2
        +template: "Reply to {number}..."
        +initialize_task()
    }
    
    class SimpleSmsReplyMostRecent {
        +template: "Reply to the most recent..."
        +_generate_non_goal_message()
        +initialize_task()
    }
    
    class SimpleSmsSendClipboardContent {
        +app_names: ("simple sms messenger", "clipper")
        +complexity: 1.2
        +template: "Send clipboard content..."
        +initialize_task()
    }
    
    class SimpleSmsResend {
        +complexity: 1.2
        +template: "Resend the message..."
        +schema: name, number, message
        +initialize_task()
        +is_successful()
        +tear_down()
    }
    
    TaskEval <|-- SimpleSMSSendSms
    SimpleSMSSendSms <|-- SimpleSmsSend
    SimpleSMSSendSms <|-- SimpleSmsReply
    SimpleSMSSendSms <|-- SimpleSmsReplyMostRecent
    SimpleSMSSendSms <|-- SimpleSmsSendClipboardContent
    SimpleSMSSendSms <|-- SimpleSmsResend
```

**Sources:** [android_world/task_evals/common_validators/sms_validators.py:183-287](), [android_world/task_evals/single/sms.py:28-314]()

---

# Page: Media and Entertainment Tasks

# Media and Entertainment Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/task_evals/information_retrieval/information_retrieval_registry.py](android_world/task_evals/information_retrieval/information_retrieval_registry.py)
- [android_world/task_evals/single/osmand.py](android_world/task_evals/single/osmand.py)
- [android_world/task_evals/single/retro_music.py](android_world/task_evals/single/retro_music.py)
- [android_world/task_evals/single/simple_draw_pro.py](android_world/task_evals/single/simple_draw_pro.py)
- [android_world/task_evals/single/simple_gallery_pro.py](android_world/task_evals/single/simple_gallery_pro.py)
- [android_world/task_evals/single/vlc.py](android_world/task_evals/single/vlc.py)

</details>



This document covers the implementation of tasks involving media and entertainment applications within AndroidWorld. These tasks test agents' ability to interact with music players, gallery apps, drawing applications, and navigation tools.

For information about communication tasks like SMS, see [Communication and SMS Tasks](#8.1). For general task development patterns, see [Task Development and Validation](#5).

## Purpose and Scope

Media and entertainment tasks evaluate agent capabilities across several categories of multimedia applications:

- **Music and Audio**: Creating playlists, managing music libraries, and controlling playback
- **Visual Media**: Managing photos, creating drawings, and manipulating image files  
- **Navigation and Mapping**: Adding favorites, creating tracks, and managing location data
- **Content Creation**: Generating and organizing multimedia content with specific constraints

These tasks require agents to understand complex UI interactions, file management, and application-specific data models while working with multimedia content.

## Task Categories Overview

The media and entertainment task system spans multiple application domains, each with distinct interaction patterns and validation requirements:

```mermaid
graph TB
    subgraph "Media Task Categories"
        MusicTasks["Music & Audio Tasks<br/>RetroCreatePlaylist<br/>VlcCreatePlaylist<br/>RetroPlayingQueue"]
        VisualTasks["Visual Media Tasks<br/>SaveCopyOfReceiptTaskEval<br/>SimpleDrawProCreateDrawing"]
        NavTasks["Navigation Tasks<br/>OsmAndFavorite<br/>OsmAndMarker<br/>OsmAndTrack"]
        InfoTasks["Information Retrieval<br/>SportsTrackerActivities*<br/>TasksDueNextWeek"]
    end
    
    subgraph "Validation Systems"
        SQLiteValidation["sqlite_validators<br/>verify_playlist()"]
        FileValidation["file_validators<br/>check_file_exists()"]
        XMLValidation["XML Parsing<br/>GPX Files & Favorites"]
        DatabaseQueries["Database Queries<br/>JOIN operations"]
    end
    
    subgraph "Data Generation"
        AudioGen["MP3 Generation<br/>write_mp3_file_to_device()"]
        VideoGen["Video Generation<br/>write_video_file_to_device()"]
        ImageGen["Receipt Generation<br/>create_receipt()"]
        LocationGen["Location Data<br/>_PRELOADED_MAP_LOCATIONS"]
    end
    
    MusicTasks --> SQLiteValidation
    MusicTasks --> AudioGen
    VisualTasks --> FileValidation
    VisualTasks --> VideoGen
    VisualTasks --> ImageGen
    NavTasks --> XMLValidation
    NavTasks --> LocationGen
    InfoTasks --> DatabaseQueries
```

Sources: [android_world/task_evals/single/retro_music.py:120-176](), [android_world/task_evals/single/vlc.py:87-151](), [android_world/task_evals/single/simple_gallery_pro.py:27-69](), [android_world/task_evals/single/osmand.py:206-308]()

## Music and Audio Task Implementation

### Retro Music Player Tasks

The Retro Music app tasks demonstrate complex playlist management using SQLite database validation. The system creates synthetic MP3 files and validates playlist creation through database queries.

| Task Class | Complexity | Primary Goal | Database Tables |
|------------|------------|--------------|-----------------|
| `RetroCreatePlaylist` | 2.4 | Create ordered playlist | `PlaylistEntity`, `SongEntity` |
| `RetroPlayingQueue` | 3.2 | Manage playing queue | `playing_queue` |
| `RetroSavePlaylist` | 5.0 | Export playlist to file | Database + File validation |
| `RetroPlaylistDuration` | 3.0 | Create time-constrained playlist | Duration metadata |

The validation system uses complex SQL joins to verify playlist integrity:

```mermaid
graph LR
    TaskExecution["Task Execution<br/>RetroCreatePlaylist"]
    DataSetup["Data Setup<br/>write_mp3_file_to_device()"]
    MediaScan["Media Scan<br/>MEDIA_SCANNER_SCAN_FILE"]
    
    DatabaseQuery["Database Query<br/>_get_playlist_info_query()"]
    SQLiteValidation["Validation<br/>sqlite_validators.verify_playlist()"]
    
    PlaylistDB[("playlist.db<br/>PlaylistEntity<br/>SongEntity")]
    PlaybackDB[("music_playback_state.db<br/>playing_queue")]
    
    TaskExecution --> DataSetup
    DataSetup --> MediaScan
    MediaScan --> PlaylistDB
    MediaScan --> PlaybackDB
    
    SQLiteValidation --> DatabaseQuery
    DatabaseQuery --> PlaylistDB
    DatabaseQuery --> PlaybackDB
```

Sources: [android_world/task_evals/single/retro_music.py:41-77](), [android_world/task_evals/single/retro_music.py:162-170]()

### VLC Player Tasks

VLC tasks focus on video playlist management with file-based validation. The system generates synthetic video content and validates playlist creation through database inspection.

The `VlcCreatePlaylist` task [android_world/task_evals/single/vlc.py:87-162]() demonstrates video file generation and playlist validation:

```python
# Key validation query from VLC implementation
def _get_playlist_info_query() -> str:
  return """
    SELECT
      Playlist.name AS playlist_name,
      Media.filename AS media_file_name,
      PlaylistMediaRelation.position AS order_in_playlist
    FROM PlaylistMediaRelation
    INNER JOIN Playlist ON Playlist.id_playlist = PlaylistMediaRelation.playlist_id
    INNER JOIN Media ON Media.id_media = PlaylistMediaRelation.media_id
    ORDER BY Playlist.name, PlaylistMediaRelation.position;
  """
```

Sources: [android_world/task_evals/single/vlc.py:33-47](), [android_world/task_evals/single/vlc.py:115-134]()

## Visual Media Task Implementation

### Simple Gallery Pro Tasks

The `SaveCopyOfReceiptTaskEval` task [android_world/task_evals/single/simple_gallery_pro.py:27-81]() tests file copying capabilities between device storage locations. It generates synthetic receipt images using the `receipt_generator` module.

```mermaid
flowchart TD
    TaskInit["SaveCopyOfReceiptTaskEval<br/>initialize_task()"]
    ReceiptGen["receipt_generator<br/>create_receipt()"]
    TempStorage["Local Temp Storage<br/>get_local_tmp_directory()"]
    DeviceStorage["Device DCIM<br/>GALLERY_DATA"]
    
    TaskGoal["Goal: Copy to Downloads<br/>DOWNLOAD_DATA"]
    FileCheck["Validation<br/>check_file_or_folder_exists()"]
    
    TaskInit --> ReceiptGen
    ReceiptGen --> TempStorage
    TempStorage --> DeviceStorage
    DeviceStorage --> TaskGoal
    TaskGoal --> FileCheck
```

### Simple Draw Pro Tasks

The `SimpleDrawProCreateDrawing` task [android_world/task_evals/single/simple_draw_pro.py:27-83]() validates drawing creation and file saving within the Pictures directory. It uses the `file_validators.CreateFile` framework for validation.

Sources: [android_world/task_evals/single/simple_gallery_pro.py:41-53](), [android_world/task_evals/single/simple_draw_pro.py:48-58]()

## Navigation and Mapping Tasks

### OsmAnd Map Tasks

The OsmAnd tasks demonstrate geographic data manipulation using both XML and SQLite validation patterns. The system includes pre-loaded Liechtenstein map data for consistent testing.

```mermaid
graph TB
    subgraph "OsmAnd Task Types"
        FavoriteTask["OsmAndFavorite<br/>XML Validation<br/>favorites.gpx"]
        MarkerTask["OsmAndMarker<br/>SQLite Validation<br/>map_markers_db"]
        TrackTask["OsmAndTrack<br/>GPX Track Validation<br/>tracks/*.gpx"]
    end
    
    subgraph "Location Data Sources"
        PreloadedLocs["_PRELOADED_MAP_LOCATIONS<br/>Liechtenstein coordinates"]
        CoordParsing["_parse_coords()<br/>Lat/Lon extraction"]
        LocationLookup["_lookup_location_coords()<br/>Name to coordinate mapping"]
    end
    
    subgraph "Validation Systems"
        XMLParsing["ElementTree parsing<br/>GPX namespace handling"]
        SQLiteDB[("map_markers_db<br/>OsmAndMapMarker schema")]
        CoordMatching["_coords_match()<br/>Delta tolerance checking"]
    end
    
    FavoriteTask --> XMLParsing
    MarkerTask --> SQLiteDB
    TrackTask --> XMLParsing
    
    PreloadedLocs --> LocationLookup
    CoordParsing --> LocationLookup
    LocationLookup --> CoordMatching
    
    XMLParsing --> CoordMatching
    SQLiteDB --> CoordMatching
```

The coordinate matching system uses configurable tolerance for geographic precision [android_world/task_evals/single/osmand.py:63-77]():

```python
def _coords_match(target: tuple[float, float], actual: tuple[float, float], delta_deg: float) -> bool:
    """Check if two lat,lon coordinate pairs match within delta_deg tolerance."""
    return all([abs(t - a) < delta_deg for t, a in zip(target, actual)])
```

Sources: [android_world/task_evals/single/osmand.py:43-58](), [android_world/task_evals/single/osmand.py:251-277](), [android_world/task_evals/single/osmand.py:347-371]()

## Task Validation Architecture

Media and entertainment tasks employ multiple validation strategies depending on the application's data storage patterns:

| Validation Type | Used By | Implementation | Key Classes |
|-----------------|---------|----------------|-------------|
| SQLite Database | Music/Video apps | `sqlite_validators.verify_playlist()` | `PlaylistInfo`, `OsmAndMapMarker` |
| XML File Parsing | Navigation apps | `ElementTree` with namespaces | GPX format validation |
| File Existence | Gallery/Drawing apps | `file_utils.check_file_exists()` | File system validation |
| Complex Queries | Multi-table apps | JOIN operations | Database schema utils |

### Database Validation Pattern

The SQLite validation system [android_world/task_evals/single/retro_music.py:62-76]() uses schema-aware queries:

```python
@dataclasses.dataclass(frozen=True)
class PlaylistInfo(sqlite_schema_utils.SQLiteRow):
    playlist_name: str
    media_file_name: str
    duration_ms: int
    order_in_playlist: int
```

Sources: [android_world/task_evals/common_validators/sqlite_validators.py](), [android_world/task_evals/utils/sqlite_schema_utils.py]()

## Data Generation and Setup Patterns

### Synthetic Media Generation

Media tasks require realistic test data generation. The system provides utilities for creating various media types:

```mermaid
graph LR
    subgraph "Media Generation"
        AudioGen["write_mp3_file_to_device()<br/>Title, Artist, Duration"]
        VideoGen["write_video_file_to_device()<br/>Messages, FPS, Display Time"]
        ImageGen["receipt_generator<br/>create_receipt()"]
    end
    
    subgraph "Storage Locations"
        MusicStorage["MUSIC_DATA<br/>/storage/emulated/0/Music"]
        VideoStorage["VlcApp.videos_path<br/>Internal Memory/VLCVideos"]
        GalleryStorage["GALLERY_DATA<br/>DCIM Camera folder"]
        DownloadStorage["DOWNLOAD_DATA<br/>Downloads folder"]
    end
    
    subgraph "Task Setup"
        TaskInit["initialize_task()"]
        MediaScan["_scan_music_directory()<br/>MEDIA_SCANNER_SCAN_FILE"]
        DBClear["_clear_playlist_dbs()<br/>DELETE operations"]
    end
    
    AudioGen --> MusicStorage
    VideoGen --> VideoStorage  
    ImageGen --> GalleryStorage
    
    TaskInit --> DBClear
    TaskInit --> MediaScan
    MusicStorage --> MediaScan
```

### File Name Generation

The system includes sophisticated name generation for realistic test data [android_world/task_evals/single/vlc.py:245-303]():

- Video files: `clip_42_HD.mp4`, `footage_15_4K.mp4`
- Playlist names: `Adventure Marathon`, `Jazz Lounge Essentials`
- Drawing files: `lorem_ipsum_sketch.png`

Sources: [android_world/task_evals/utils/user_data_generation.py](), [android_world/task_evals/single/retro_music.py:147-161](), [android_world/task_evals/single/vlc.py:115-134]()

---

# Page: Information Retrieval Examples

# Information Retrieval Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/task_evals/information_retrieval/information_retrieval.py](android_world/task_evals/information_retrieval/information_retrieval.py)
- [android_world/task_evals/information_retrieval/information_retrieval_test.py](android_world/task_evals/information_retrieval/information_retrieval_test.py)
- [android_world/task_evals/information_retrieval/proto_utils.py](android_world/task_evals/information_retrieval/proto_utils.py)
- [android_world/task_evals/information_retrieval/proto_utils_test.py](android_world/task_evals/information_retrieval/proto_utils_test.py)

</details>



This document explains the Information Retrieval task system in AndroidWorld, which provides a framework for creating dynamic, protocol buffer-based tasks that can query information from various Android applications. These tasks test an agent's ability to extract specific information from apps like calendars, task managers, sports trackers, and note-taking applications.

For general task development patterns, see [Task Development and Validation](#5). For the broader information retrieval task framework, see [Information Retrieval Tasks](#5.2).

## Overview

The Information Retrieval system uses protocol buffers to define task templates that are dynamically instantiated with random parameters. This approach enables the creation of diverse, realistic tasks that test an agent's ability to navigate apps and extract specific information based on natural language queries.

### Information Retrieval Task Architecture

```mermaid
graph TB
    subgraph "Task Definition Layer"
        TaskTemplate["task_pb2.Task<br/>Task Template"]
        StateProto["state_pb2.State<br/>App State Definition"]
        SuccessCriteria["task_pb2.SuccessCriteria<br/>Evaluation Rules"]
    end
    
    subgraph "InformationRetrieval Class"
        BaseClass["InformationRetrieval<br/>(task_eval.TaskEval)"]
        TaskProperty["task_template property<br/>(abstract method)"]
        InitializeTask["initialize_task()<br/>State Setup"]
        IsSuccessful["is_successful()<br/>Answer Validation"]
    end
    
    subgraph "App-Specific Utilities"
        CalendarUtils["calendar_utils_ir<br/>setup_task_state()"]
        TaskUtils["task_app_utils<br/>setup_task_state()"]
        SportsUtils["activity_app_utils<br/>setup_task_state()"]
        NotesUtils["joplin_app_utils<br/>setup_task_state()"]
    end
    
    subgraph "Proto Processing"
        ProtoUtils["proto_utils<br/>initialize_proto()"]
        FieldFormatting["format_state_with_params()"]
        AnswerChecking["check_agent_answer()"]
    end
    
    TaskTemplate --> BaseClass
    StateProto --> InitializeTask
    SuccessCriteria --> IsSuccessful
    
    BaseClass --> TaskProperty
    InitializeTask --> ProtoUtils
    InitializeTask --> CalendarUtils
    InitializeTask --> TaskUtils
    InitializeTask --> SportsUtils
    InitializeTask --> NotesUtils
    
    ProtoUtils --> FieldFormatting
    IsSuccessful --> AnswerChecking
    
    style TaskTemplate fill:#f9f9f9
    style BaseClass fill:#f9f9f9
    style ProtoUtils fill:#f9f9f9
```

Sources: [android_world/task_evals/information_retrieval/information_retrieval.py:31-131](), [android_world/task_evals/information_retrieval/proto_utils.py:320-326]()

## Task Template Structure

Information Retrieval tasks are defined using protocol buffer messages that specify the task prompt, app state, and success criteria. The system supports four main app types: calendar, tasks, sports activity, and notes applications.

### Protocol Buffer Schema Mapping

```mermaid
graph LR
    subgraph "task_pb2.Task Structure"
        TaskName["name: string"]
        TaskPrompt["prompt: string<br/>(with parameters)"]
        TaskParams["task_params[]<br/>TaskParams"]
        TaskCriteria["success_criteria<br/>SuccessCriteria"]
        TaskState["relevant_state<br/>RelevantState"]
    end
    
    subgraph "state_pb2.State Union"
        CalendarState["calendar<br/>Calendar"]
        TasksState["tasks_app<br/>TasksApp"]
        SportsState["sports_activity_app<br/>SportsActivityApp"]
        NotesState["notes_app<br/>NotesApp"]
    end
    
    subgraph "Success Evaluation"
        Expectations["expectations[]<br/>Expectation"]
        MatchTypes["match_type<br/>STRING_MATCH|NUMBER_MATCH<br/>DATE_MATCH|TIME_MATCH"]
        FieldTransform["field_transformation<br/>FieldTransformation"]
    end
    
    TaskState --> CalendarState
    TaskState --> TasksState
    TaskState --> SportsState
    TaskState --> NotesState
    
    TaskCriteria --> Expectations
    Expectations --> MatchTypes
    Expectations --> FieldTransform
    
    style TaskName fill:#f9f9f9
    style MatchTypes fill:#f9f9f9
```

Sources: [android_world/task_evals/information_retrieval/information_retrieval_test.py:27-103](), [android_world/task_evals/information_retrieval/proto_utils.py:147-181]()

## Dynamic Task Generation Process

The system uses a sophisticated parameter substitution mechanism to generate varied task instances from templates. Parameters can be simple substitutions or complex `_without_replacement` parameters that ensure unique values across multiple data entries.

### Task Initialization Flow

```mermaid
flowchart TD
    A["InformationRetrieval.__init__()"] --> B["Copy task_template to _task"]
    B --> C["Set template and complexity"]
    C --> D["Determine app_names from state"]
    
    D --> E["initialize_task(env)"]
    E --> F["proto_utils.initialize_proto()"]
    F --> G["_format_params_with_params()"]
    G --> H["format_relevant_state_with_params()"]
    
    H --> I["App Type Detection"]
    I --> J["is_calendar_task()"]
    I --> K["is_tasks_task()"]
    I --> L["is_sports_task()"]
    I --> M["is_notes_task()"]
    
    J --> N["calendar_utils_ir.setup_task_state()"]
    K --> O["task_app_utils.setup_task_state()"]
    L --> P["activity_app_utils.setup_task_state()"]
    M --> Q["joplin_app_utils.setup_task_state()"]
    
    N --> R["_maybe_replace_date()"]
    O --> R
    P --> R
    Q --> R
    
    style F fill:#f9f9f9
    style I fill:#f9f9f9
```

Sources: [android_world/task_evals/information_retrieval/information_retrieval.py:65-108](), [android_world/task_evals/information_retrieval/proto_utils.py:320-326]()

## App-Specific Implementations

Each supported app type has dedicated utility modules that handle app-specific setup and database management:

| App Type | App Names | Utility Module | Key Functions |
|----------|-----------|----------------|---------------|
| Calendar | `simple calendar pro` | `calendar_utils_ir` | `setup_task_state()`, `clear_calendar_db()` |
| Tasks | `tasks` | `task_app_utils` | `setup_task_state()`, `clear_task_db()` |
| Sports | `open tracks sports tracker` | `activity_app_utils` | `setup_task_state()`, `clear_db()` |
| Notes | `joplin` | `joplin_app_utils` | `setup_task_state()`, `clear_dbs()` |

### Parameter Handling Mechanisms

The system supports two types of parameter substitution:

1. **Standard parameters**: Direct substitution using `{parameter_name}` syntax
2. **Without replacement parameters**: Use `{parameter_name_without_replacement}` to ensure unique values across multiple entries

```mermaid
graph TD
    A["format_state_with_params()"] --> B["_remove_used_params()"]
    B --> C["Process each app_data field"]
    C --> D["_format_field_if_exists()"]
    
    D --> E{"Contains '_without_replacement'?"}
    E -->|Yes| F["_format_without_replacement()"]
    E -->|No| G["Standard format() substitution"]
    
    F --> H["random.choice() from unused_params"]
    H --> I["Remove chosen value from unused_params"]
    I --> J["Update field with chosen value"]
    
    G --> K["Format with task_params"]
    
    style E fill:#f9f9f9
    style H fill:#f9f9f9
```

Sources: [android_world/task_evals/information_retrieval/proto_utils.py:271-295](), [android_world/task_evals/information_retrieval/proto_utils.py:367-403]()

## Success Criteria and Evaluation

The evaluation system supports multiple match types and can handle complex answer formats including combined date/time responses and aggregated numerical results.

### Answer Evaluation Process

```mermaid
flowchart TD
    A["is_successful(env)"] --> B["Check interaction_cache exists"]
    B --> C["proto_utils.check_agent_answer()"]
    C --> D["Split agent_answer by commas"]
    D --> E["Extract match_types from expectations"]
    
    E --> F["_check_match_types()"]
    F --> G["_cast_answers_to_type()"]
    G --> H["get_expected_answer()"]
    
    H --> I["Determine comparator function"]
    I --> J{"Match Type?"}
    J -->|STRING_MATCH| K["fuzzy_match_lib.fuzzy_match"]
    J -->|NUMBER_MATCH| L["Tolerance-based comparison"]
    J -->|DATE/TIME| M["Exact equality"]
    
    K --> N["Compare all answers"]
    L --> N
    M --> N
    N --> O["Return 1.0 or 0.0"]
    
    style C fill:#f9f9f9
    style I fill:#f9f9f9
```

Sources: [android_world/task_evals/information_retrieval/information_retrieval.py:109-120](), [android_world/task_evals/information_retrieval/proto_utils.py:147-181]()

### Supported Match Types

| Match Type | Data Type | Use Case | Example |
|------------|-----------|----------|---------|
| `STRING_MATCH` | String | Event titles, task names | `"Meeting with John"` |
| `NUMBER_MATCH` | Float/Int | Counts, sums, importance levels | `3.5`, `42` |
| `DATE_MATCH` | Date | Event dates, due dates | `"October 15 2023"` |
| `TIME_MATCH` | Time | Start times, duration | `"14:30"` |
| Combined | DateTime | Date + time combinations | `"October 15 2023 14:30"` |

### Field Transformation Operations

The system supports several operations for processing field values before comparison:

- `IDENTITY`: Return field values as-is
- `COUNT`: Count the number of items
- `SUM`: Sum numerical field values

Sources: [android_world/task_evals/information_retrieval/proto_utils.py:111-145](), [android_world/task_evals/information_retrieval/proto_utils_test.py:665-830]()

## Example Task Implementation

Here's how a typical Information Retrieval task is structured:

### Calendar Task Example

```python
# Task definition with parameterized fields
DEFAULT_TASK_TEMPLATE = task_pb2.Task(
    name="calendar_query_task",
    prompt="Find events on {start_date}",
    relevant_state=task_pb2.RelevantState(
        state=state_pb2.State(
            calendar=state_pb2.Calendar(
                app_name="simple calendar pro",
                events=[
                    state_pb2.Event(
                        start_date="{start_date}",
                        start_time="10am",
                        title="{title}",
                    )
                ],
            )
        ),
        exclusion_conditions=[
            task_pb2.ExclusionCondition(
                operation=task_pb2.ExclusionCondition.Operation.EQUAL_TO,
                field="start_date",
                value="October 16 2023",
            )
        ],
    ),
    success_criteria=task_pb2.SuccessCriteria(
        expectations=[
            task_pb2.Expectation(
                field_transformation=task_pb2.FieldTransformation(
                    field_name="title",
                ),
                match_type=task_pb2.Expectation.MatchType.STRING_MATCH,
            ),
        ]
    ),
)
```

### Task Lifecycle Management

The `InformationRetrieval` class provides complete lifecycle management:

1. **Initialization**: Set up task parameters and app names based on state type
2. **Task Setup**: Initialize app-specific state using appropriate utility modules  
3. **Evaluation**: Compare agent responses against expected answers using appropriate match types
4. **Cleanup**: Clear app databases and perform teardown operations

```mermaid
sequenceDiagram
    participant Agent
    participant IR as "InformationRetrieval"
    participant Utils as "App Utils"
    participant Env as "AsyncEnv"
    
    Agent->>IR: Create task instance
    IR->>IR: Copy task_template, set app_names
    Agent->>IR: initialize_task(env)
    IR->>Utils: setup_task_state(state, exclusions, env)
    Utils->>Env: Populate app databases
    
    Note over Agent,Env: Agent interacts with environment
    
    Agent->>IR: is_successful(env)
    IR->>IR: check_agent_answer(interaction_cache, task)
    IR-->>Agent: Return success score (0.0 or 1.0)
    
    Agent->>IR: tear_down(env)
    IR->>Utils: clear_db(env)
    Utils->>Env: Clean up app state
```

Sources: [android_world/task_evals/information_retrieval/information_retrieval_test.py:106-133](), [android_world/task_evals/information_retrieval/information_retrieval.py:121-131]()

The Information Retrieval system provides a powerful, flexible framework for creating diverse tasks that test an agent's ability to extract information from Android applications using natural language queries and structured evaluation criteria.