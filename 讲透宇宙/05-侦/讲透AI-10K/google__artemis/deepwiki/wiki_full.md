# Page: Artemis Overview

# Artemis Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docs/assets/androidworld_benchmark_comparison.png](docs/assets/androidworld_benchmark_comparison.png)
- [docs/assets/androidworld_leaderboard.png](docs/assets/androidworld_leaderboard.png)
- [docs/assets/artemis-banner-cn.png](docs/assets/artemis-banner-cn.png)
- [docs/assets/artemis-banner-en.png](docs/assets/artemis-banner-en.png)
- [docs/assets/artemis-banner-raw.jpg](docs/assets/artemis-banner-raw.jpg)
- [docs/assets/artemis-banner.png](docs/assets/artemis-banner.png)
- [docs/assets/artemis_architecture_diagram.png](docs/assets/artemis_architecture_diagram.png)
- [docs/assets/generate_banner.py](docs/assets/generate_banner.py)
- [docs/assets/workflow-1-prompt.png](docs/assets/workflow-1-prompt.png)
- [docs/assets/workflow-2-plan.png](docs/assets/workflow-2-plan.png)
- [docs/assets/workflow-3-exec.png](docs/assets/workflow-3-exec.png)
- [docs/assets/workflow-4-report.png](docs/assets/workflow-4-report.png)

</details>



Artemis is an autonomous mobile automation framework designed to let AI assistants and test suites operate real Android devices with human-like perception and decision-making [README.md:6-7](). It bridges the gap between high-level natural language intent and low-level device manipulation, achieving a 99%+ task completion rate on the industry-standard **AndroidWorld** benchmark [README.md:24-24](), [README.md:41-41]().

## Key Capabilities

*   **Cross-App Automation**: Artemis executes testing workflows and everyday tasks on Android based on natural language instructions [README.md:36-36](). It uses a multi-agent system to decompose complex, cross-app tasks (e.g., "Set a route in Maps and then play music on YouTube") into executable steps [README.md:31-32]().
*   **Multimodal Targeting**: The framework employs a "Dynamic-First, Coordinate-Fallback" engine, prioritizing element indices when available and falling back to coordinate and visual locating for custom interfaces. This ensures resilience against UI changes and resolution drift [README.md:37-37]().
*   **Self-Healing Execution**: A proprietary **Safety Net** mechanism monitors for interfering system popups or notification obstructions, automatically clearing them to maintain execution flow [README_CN.md:40-40]().
*   **Optimistic Pipeline**: To reduce latency, Artemis uses an asynchronous pipeline that decouples heavy LLM reasoning from device interactions, enabling step execution in as little as 3–5 seconds [README.md:39-39]().
*   **IDE Integration (MCP)**: Through the **Model Context Protocol (MCP)**, Artemis allows developers to drive physical devices directly from AI-powered IDEs like Antigravity, Claude Code, Cursor, and Windsurf [README.md:38-38](), [README.md:114-114]().

## System Architecture

Artemis is organized into several distinct layers, ranging from high-level agent orchestration to low-level hardware communication.

### Natural Language to Code Mapping

The following diagram illustrates how high-level concepts map to specific code entities within the Artemis framework.

**Entity Mapping: Intent to Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["'Check my battery level'"]
        Intent["Natural Language Intent"]
    end

    subgraph "Code Entity Space"
        AgentClass["Agent (sdk/artemis/agent.py)"]
        Pipeline["Pipeline (core/runtime/pipeline.py)"]
        Context["ArtemisContext (core/runtime/context.py)"]
        GraphRunner["GraphRunner (core/agents/pro/graph.py)"]
        ReactiveRunner["ReactiveRunner (core/agents/flash/runner.py)"]
        UnifiedController["UnifiedMobileController (core/device/controller.py)"]
    end

    Task --> AgentClass
    AgentClass --> Pipeline
    Pipeline --> Context
    Context --> GraphRunner
    Context --> ReactiveRunner
    GraphRunner --> UnifiedController
    ReactiveRunner --> UnifiedController
```
Sources: [sdk/artemis/agent.py:1-50](), [core/runtime/pipeline.py:1-40](), [core/runtime/context.py:1-30](), [core/agents/pro/graph.py:1-25](), [core/agents/flash/runner.py:1-25](), [core/device/controller.py:1-30]()

### Core Subsystems Relationship

The framework's internal flow is managed by the `Pipeline`, which coordinates between the AI agents and the physical device layer.

**Artemis Subsystem Interconnect**
```mermaid
graph LR
    subgraph "Interface Layer"
        CLI["CLI (artemis run)"]
        SDK["Python SDK (Agent.run)"]
        MCP["MCP Server (mcp_server/)"]
    end

    subgraph "Orchestration"
        Pipeline["Pipeline"]
        DataEngine["DataEngine (SQLite)"]
    end

    subgraph "Intelligence (Agents)"
        Flash["Flash Mode (Reactive)"]
        Pro["Pro Mode (LangGraph)"]
    end

    subgraph "Device Control"
        Driver["AndroidAdbDriver"]
        UIAuto["UIAutomatorClient"]
    end

    CLI & SDK & MCP --> Pipeline
    Pipeline <--> Flash & Pro
    Pipeline --> DataEngine
    Flash & Pro --> Driver
    Driver --> UIAuto
```
Sources: [README.md:105-108](), [core/runtime/pipeline.py:50-100](), [core/data_engine/engine.py:1-30](), [core/device/driver/android_adb.py:1-40]()

## Supported Interfaces

Artemis provides multiple ways to interact with its automation engine:

| Interface | Primary Use Case | Key Code Entry Point |
| :--- | :--- | :--- |
| **CLI** | Manual task execution and debugging | `artemis/cli/main.py` |
| **Python SDK** | Integrating Artemis into custom scripts | `sdk/artemis/agent.py` |
| **Web UI** | Real-time monitoring and trace replay | `admin_console/server.py` |
| **MCP Server** | Driving devices from AI-powered IDEs | `mcp_server/server.py` |

## Getting Started

To begin using Artemis, you must have an Android device with USB Debugging enabled or an emulator running. The framework provides a one-click setup script (`start.sh` or `start.bat`) that handles all toolchain dependencies including ADB, scrcpy, FFmpeg, and Python (`uv`) [README.md:78-81]().

For detailed setup instructions, see **[Getting Started & Installation](#1.1)**.

## Configuration

Artemis behavior, including model selection (Gemini, Claude, GPT-4o) and agent parameters, is controlled via the `artemis.jsonc` file [README.md:23-23]().

For a full reference of settings, see **[Configuration Reference](#1.2)**.

---
**Child Sections:**
*   [Getting Started & Installation](#1.1)
*   [Configuration Reference](#1.2)

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [artemis/config/constants.py](artemis/config/constants.py)
- [artemis/config/settings.py](artemis/config/settings.py)
- [artemis/interfaces/cli/commands/doctor.py](artemis/interfaces/cli/commands/doctor.py)
- [artemis/interfaces/cli/commands/run.py](artemis/interfaces/cli/commands/run.py)
- [artemis/utils/visualization.py](artemis/utils/visualization.py)
- [scripts/check_dependency_sources.py](scripts/check_dependency_sources.py)
- [scripts/install_deps.ps1](scripts/install_deps.ps1)
- [scripts/install_deps.sh](scripts/install_deps.sh)
- [scripts/start.ps1](scripts/start.ps1)
- [start.sh](start.sh)
- [tests/unit/test_bootstrap_scripts_encoding.py](tests/unit/test_bootstrap_scripts_encoding.py)
- [uv.lock](uv.lock)

</details>



This guide provides step-by-step instructions for setting up the Artemis autonomous mobile automation framework. Artemis relies on a specific toolchain of system dependencies (ADB, scrcpy, FFmpeg) and a Python runtime managed by `uv`.

## Prerequisites

Artemis requires the following system-level tools to interact with Android devices and process visual data:

| Tool | Purpose | Required |
| :--- | :--- | :--- |
| **ADB** | Android Debug Bridge for device communication and shell access. | Yes |
| **scrcpy** | Real-time screen mirroring and high-speed frame capture. | Yes |
| **FFmpeg** | Video encoding, trimming, and segment management for visual analysis. | Yes |
| **uv** | Fast Python package and project manager. | Yes |
| **Node.js** | Required for compiling the Showcase UI (Angular). | Optional (for UI) |

### Automated Installation Scripts

The repository provides "Smart Installer" scripts that detect your OS and attempt to install missing toolchains using system package managers (WinGet, Homebrew, apt, dnf, or pacman) [scripts/install_deps.sh:176-290](), [scripts/install_deps.ps1:145-300]().

*   **Windows:** Run `powershell ./scripts/install_deps.ps1`
*   **macOS/Linux:** Run `bash ./scripts/install_deps.sh`

These scripts also handle the installation of `uv` [scripts/install_deps.sh:119-124]() and synchronization of Python dependencies [scripts/install_deps.sh:321-325]().

**Sources:** [scripts/install_deps.sh:1-424](), [scripts/install_deps.ps1:1-520]()

---

## Environment Configuration (`.env`)

Artemis uses environment variables for LLM credentials and device settings. An `.env.example` file is provided in the root directory.

### Key Environment Variables

| Variable | Description | Default |
| :--- | :--- | :--- |
| `GEMINI_API_KEY` | API key for Google Gemini models (Recommended). | - |
| `OPENAI_API_KEY` | API key for OpenAI models. | - |
| `ANTHROPIC_API_KEY` | API key for Anthropic models. | - |
| `ADB_DEVICE_SERIAL` | Specific device ID to target (auto-detected if empty). | - |
| `ARTEMIS_DEFAULT_PROFILE` | Default execution strategy (`flash` or `pro`). | `flash` |
| `ARTEMIS_KEEP_DEVICE_AWAKE` | Whether to maintain a wake lock on the device. | `true` |

The `Settings` class [artemis/config/settings.py:92-153]() loads these variables, with a `model_validator` [artemis/config/settings.py:155-184]() to normalize Google API keys and filter out placeholder values.

**Sources:** [.env.example:1-32](), [artemis/config/settings.py:92-184]()

---

## Setup & First Run

### 1. The `artemis init` Wizard
For first-time setup, Artemis includes an interactive CLI wizard that helps configure API keys, detects connected Android devices, and generates the `.env` file [artemis/interfaces/cli/commands/init.py:27-135]().

```bash
uv run artemis init
```

### 2. Launching the Showcase UI
The `start.sh` (Linux/macOS) or `start.ps1` (Windows) scripts provide a unified entry point that ensures dependencies are synced, builds the Angular frontend if necessary, and launches the Admin Console [start.sh:292-355](), [scripts/start.ps1:290-357]().

```bash
# macOS/Linux
./start.sh

# Windows
./scripts/start.ps1
```

### 3. System Verification (`artemis doctor`)
Use the `doctor` command to verify your environment. It inspects the Python runtime, ADB connectivity, RSA authentication keys, and LLM configuration [artemis/interfaces/cli/commands/doctor.py:46-57]().

```bash
uv run artemis doctor
```
If issues like corrupted ADB keys are found, you can use the `--fix` flag to automatically repair them [artemis/interfaces/cli/commands/doctor.py:118-125]().

**Sources:** [artemis/interfaces/cli/commands/init.py:27-183](), [artemis/interfaces/cli/commands/doctor.py:38-140](), [start.sh:1-423](), [scripts/start.ps1:1-500]()

---

## Installation Data Flow

The following diagram illustrates how the installation scripts and CLI commands interact with the system and the `ToolchainResolver` to prepare the environment.

### Setup Process Flow
```mermaid
graph TD
    subgraph "User Interaction"
        User["User runs ./start.sh or ./scripts/start.ps1"]
    end

    subgraph "Bootstrap Scripts"
        StartScript["start.sh / start.ps1"]
        InstallDepsScript["scripts/install_deps.sh / scripts/install_deps.ps1"]
    end

    subgraph "Core Artemis Components"
        ToolchainResolver["artemis.toolchain.ToolchainResolver"]
        Settings["artemis.config.settings.Settings"]
        InitCommand["artemis.interfaces.cli.commands.init.init_command"]
        DoctorCommand["artemis.interfaces.cli.commands.doctor.doctor_command"]
        EnvFile[".env File"]
        PythonEnv["Python Virtual Environment (uv)"]
        SystemTools["System Tools (ADB, scrcpy, FFmpeg)"]
    end

    User --> StartScript
    StartScript --> InstallDepsScript
    InstallDepsScript -->|"Installs uv"| PythonEnv
    InstallDepsScript -->|"Installs/Verifies"| SystemTools
    InstallDepsScript -->|"Syncs Python deps"| PythonEnv
    StartScript -->|"Loads"| Settings
    StartScript -->|"Calls (if needed)"| InitCommand
    InitCommand -->|"Creates/Updates"| EnvFile
    Settings -->|"Reads"| EnvFile
    StartScript -->|"Calls"| DoctorCommand
    DoctorCommand -->|"Verifies"| SystemTools
    DoctorCommand -->|"Verifies"| Settings
    DoctorCommand -->|"Verifies"| PythonEnv
    ToolchainResolver -->|"Locates"| SystemTools
```
**Sources:** [scripts/install_deps.sh:119-124](), [scripts/install_deps.sh:149-290](), [scripts/install_deps.sh:321-325](), [scripts/install_deps.ps1:110-290](), [scripts/install_deps.ps1:320-324](), [artemis/config/settings.py:50-54](), [artemis/interfaces/cli/commands/init.py:108-135](), [artemis/interfaces/cli/commands/doctor.py:83-114]()

---

## Readiness & Diagnostics

Artemis uses a `ReadinessEngine` to provide real-time status updates in the Showcase UI. This engine executes modular probes to ensure the system is ready for task execution.

### Readiness Probe Logic
```mermaid
graph LR
    subgraph "Readiness Probes"
        AdbProbe["AdbDeviceProbe"]
        ToolProbe["ToolchainProbe"]
        LLMProbe["LLMCredentialsProbe"]
        OCRProbe["VisionOCRProbe"]
        PythonProbe["PythonRuntimeProbe"]
        SystemConfigProbe["SystemConfigProbe"]
    end

    subgraph "Artemis System"
        RE["ReadinessEngine"]
        Report["SystemReadinessReport"]
    end

    AdbProbe --> RE
    ToolProbe --> RE
    LLMProbe --> RE
    OCRProbe --> RE
    PythonProbe --> RE
    SystemConfigProbe --> RE
    RE --> Report
    Report -->|"Rendered in"| HomeUI["apps/showcase_ui/.../home.component"]
```
**Sources:** [artemis/interfaces/cli/commands/doctor.py:59-200](), [apps/showcase_ui/src/app/pages/home/home.component.scss:17-100]()

### Manual Verification Checklist
1.  **ADB Connectivity:** Run `adb devices`. You should see your device listed as `device`. If it says `unauthorized`, check the phone screen for the USB debugging prompt [artemis/interfaces/cli/commands/doctor.py:190-192]().
2.  **Toolchain Resolution:** The `ToolchainResolver` must be able to locate `scrcpy` and `ffmpeg` in the system PATH or standard installation directories [artemis/toolchain:34]().
3.  **UI Build:** Ensure `apps/showcase_ui/dist/` contains the compiled Angular application. The `start` scripts will attempt to build this using `npm run build` if missing [start.sh:300-335]().

**Sources:** [artemis/interfaces/cli/commands/doctor.py:83-114](), [start.sh:292-355]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [artemis/agents/operator/operator.json](artemis/agents/operator/operator.json)
- [artemis/agents/operator/operator.py](artemis/agents/operator/operator.py)
- [artemis/agents/operator/prompts.py](artemis/agents/operator/prompts.py)
- [artemis/config/agent.py](artemis/config/agent.py)
- [artemis/config/constants.py](artemis/config/constants.py)
- [artemis/config/llm.py](artemis/config/llm.py)
- [artemis/config/output.py](artemis/config/output.py)
- [artemis/config/settings.py](artemis/config/settings.py)
- [artemis/interfaces/cli/commands/run.py](artemis/interfaces/cli/commands/run.py)
- [artemis/resources/config/artemis.jsonc](artemis/resources/config/artemis.jsonc)
- [tests/unit/agents/test_operator.py](tests/unit/agents/test_operator.py)
- [tests/unit/agents/test_operator_transcript.py](tests/unit/agents/test_operator_transcript.py)
- [tests/unit/test_unified_controller_video.py](tests/unit/test_unified_controller_video.py)
- [tests/unit/utils/test_task_tree.py](tests/unit/utils/test_task_tree.py)

</details>



Artemis utilizes a multi-layered configuration system designed to handle everything from low-level environment variables and platform-specific paths to high-level agent behaviors and Large Language Model (LLM) routing. The system is built for flexibility, allowing global defaults to be overridden by specific agent nodes or per-execution requirements.

## Configuration Architecture Overview

The configuration is partitioned into four primary domains:
1.  **Environment Variables**: Low-level overrides for ports, API keys, and base directories [artemis/config/constants.py:20-75]().
2.  **Path Resolution**: A platform-agnostic layer that locates tools (ADB, scrcpy) and manages workspace storage (traces, databases) [artemis/config/paths.py:15-36]().
3.  **LLM Routing (`artemis.jsonc`)**: The central registry for model providers, fallback chains, and specific model settings for agent nodes like the `planner` or `operator` [artemis/resources/config/artemis.jsonc:1-126]().
4.  **Agent & Runtime Settings**: Feature flags and hyperparameters for the dual-profile execution strategy (Flash vs. Pro) [artemis/config/agent.py:15-30]().

### Configuration Flow Diagram
The following diagram illustrates how configuration is resolved from the environment down to specific agent nodes.

"Configuration Resolution Flow"
```mermaid
graph TD
    subgraph "External Inputs"
        ENV["Environment Variables (.env)"]
        CLI["CLI Flags / SDK Args"]
    end

    subgraph "Resolution Engine"
        PR["Paths Resolver (paths.py)"]
        CR["Config Resolver (get_config_path)"]
        LC["LLM Config Loader (initialize_llm_config)"]
    end

    subgraph "Configuration Entities"
        S["Settings (Singleton)"]
        AC["AgentGlobalConfig (Pydantic)"]
        LLMC["LLMConfig (Provider/Model)"]
    end

    ENV --> PR
    ENV --> LC
    CLI --> S
    PR --> CR
    CR --> AC
    LC --> LLMC

    AC --> |"Used by"| PRUNNER["ProProfileConfig"]
    AC --> |"Used by"| FRUNNER["FlashProfileConfig"]
    LLMC --> |"Used by"| ROUTER["ModelRouter"]
```
Sources: [artemis/config/paths.py:127-171](), [artemis/config/llm.py:90-102](), [artemis/config/agent.py:202-212]()

---

## 1. Global & Agent Configuration (`artemis.jsonc`)

The `artemis.jsonc` file is the primary configuration entry point for model selection and agent behavior. It uses a hierarchical structure where nodes inherit from a global `default` section unless explicitly overridden.

### Model Presets and Nodes
Artemis allows defining `presets` for quick switching between different model providers (Google, OpenAI, Anthropic) [artemis/resources/config/artemis.jsonc:23-49]().

| Section | Purpose | Key Code Entities |
| :--- | :--- | :--- |
| `default` | Global fallback for all LLM calls. | `LLMConfig` [artemis/config/llm.py:145]() |
| `presets` | Named configurations (e.g., `cost-saving`). | `LLMConfigUtils` [artemis/config/llm.py:135]() |
| `nodes` | Per-agent overrides (e.g., `planner`, `operator`). | `AgentNode` [artemis/config/constants.py:134-152]() |

### Node-Specific Configuration
Specific nodes can be tuned for different "thinking levels" or specialized models. For example, the `object_detector` node often requires specialized Robotics/ER models for spatial grounding [artemis/resources/config/artemis.jsonc:72-82]().

Sources: [artemis/resources/config/artemis.jsonc:1-126](), [artemis/config/constants.py:134-152]()

---

## 2. Runtime & Path Management

Artemis maintains a structured workspace for persistence and inter-process communication (IPC).

### Directory Structure
The `get_app_dir()` function determines the base directory for all Artemis data based on the platform and environment variables [artemis/config/paths.py:48-57]().

| Directory / File | Code Symbol | Description |
| :--- | :--- | :--- |
| `traces/` | `get_traces_dir()` | Stores screenshots, logs, and video recordings. |
| `data_engine.db` | `DATA_ENGINE_DB_FILENAME` [artemis/config/constants.py:89]() | SQLite database for task telemetry. |
| `.artemis_ipc_port` | `IPC_PORT_FILENAME` [artemis/config/constants.py:90]() | Synchronizes the API port between the server and CLI. |
| `.artemis_paused` | `PAUSE_FILENAME` [artemis/config/constants.py:93]() | Signal file used by the pause-resume mechanism. |

### IPC and Lifecycle Coordination
The `runtime.py` module manages the synchronization of the IPC port and Language Server (LS) address across different processes [artemis/config/runtime.py:15-35]().

- **`read_ipc_port()`**: Attempts to find the active port via environment variables, local files, or the admin console status endpoint [artemis/config/runtime.py:38-77]().
- **`cleanup_temp_dir()`**: Purges expired screenshots and recording segments to prevent disk exhaustion [artemis/config/runtime.py:157-183]().

Sources: [artemis/config/paths.py:48-125](), [artemis/config/runtime.py:38-183](), [artemis/config/constants.py:89-93]()

---

## 3. Environment Variables Reference

Environment variables provide the highest level of override and are typically stored in a `.env` file. The `Settings` class [artemis/config/settings.py:92]() loads these variables, with `load_dotenv` [artemis/config/settings.py:51]() handling `.env` file parsing. API keys are validated and normalized by `fallback_api_keys` [artemis/config/settings.py:155]().

### Core System Variables
- `ARTEMIS_APP_DIR`: Overrides the default application data directory [artemis/config/constants.py:24]().
- `ARTEMIS_DEBUG`: Enables verbose logging and debug modes [artemis/config/constants.py:76]().
- `ARTEMIS_IPC_PORT`: Explicitly sets the port for the internal action server [artemis/config/constants.py:39]().
- `ARTEMIS_DEFAULT_PROFILE`: Sets the default execution profile (`flash` or `pro`) [artemis/config/constants.py:70](), [artemis/config/settings.py:125]().
- `ARTEMIS_HIERARCHY_BACKEND`: Specifies the UI hierarchy backend (`auto`, `helper`, `uiautomator`) [artemis/config/constants.py:50](), [artemis/config/settings.py:118]().
- `ARTEMIS_HELPER_AUTO_INSTALL`: Controls automatic installation of the Accessibility Helper APK [artemis/config/constants.py:53](), [artemis/config/settings.py:121]().

### LLM & Provider Keys
Artemis supports multiple providers, each requiring specific keys [artemis/config/constants.py:56-66]():
- `GOOGLE_API_KEY` / `GEMINI_API_KEY` [artemis/config/constants.py:57-58]()
- `OPENAI_API_KEY` [artemis/config/constants.py:61]()
- `ANTHROPIC_API_KEY` [artemis/config/constants.py:63]()
- `OPEN_ROUTER_API_KEY` [artemis/config/constants.py:65]()
- `XAI_API_KEY` [artemis/config/constants.py:66]()
- `OCR_API_KEY` / `VISION_API_KEY` [artemis/config/constants.py:59-60]()

### Device & ADB Settings
- `ADB_DEVICE_SERIAL`: Targets a specific Android device [artemis/config/constants.py:44]().
- `ADB_HOST` / `ADB_PORT`: Configures connection to a remote ADB server [artemis/config/constants.py:46-47]().
- `ARTEMIS_KEEP_DEVICE_AWAKE`: Controls whether Artemis attempts to keep the device screen awake [artemis/config/settings.py:113]().

Sources: [artemis/config/constants.py:20-79](), [artemis/config/settings.py:1-191](), [.env.example:1-32]()

---

## 4. Feature Flags and Agent Hyperparameters

Agent behaviors are governed by Pydantic models in `agent.py`, which map directly to the `agent` block in `artemis.jsonc`.

### Dual-Profile Configuration
Artemis operates in two primary modes: **Flash** (reactive) and **Pro** (graph-based).

"Agent Configuration Precedence"
```mermaid
classDiagram
    class AgentGlobalConfig {
        +FlashProfileConfig flash
        +ProProfileConfig pro
        +VideoAnalyzerConfig video_analyzer
        +PlannerValidationConfig planner_validation
        +CommitteeConfig committee
        +CheckerConfig checker
        +MemoryConfig memory
        +OutputConfig output
        +ExplorerConfig explorer
    }
    class FlashProfileConfig {
        +int max_turns
        +StepSummarizerConfig step_summarizer
    }
    class ProProfileConfig {
        +ExplorerConfig explorer
        +CheckerConfig checker
        +CommitteeConfig committee
    }
    class VideoAnalyzerConfig {
        +bool enabled
        +float chunk_size_seconds
        +int max_split_depth
        +int circuit_breaker_threshold
        +VideoProcessing processing
    }
    class PlannerValidationConfig {
        +bool enabled
    }
    class CommitteeConfig {
        +bool enabled
        +int debate_rounds
    }
    class CheckerConfig {
        +bool enabled
        +bool midway_checks
        +bool final_check
        +int max_iterations
        +int final_check_max_attempts
    }
    class MemoryConfig {
        +TranscriptConfig transcript
    }
    class OutputConfig {
        +bool enable_outputter
        +bool force_synthesis
    }
    class ExplorerConfig {
        +ExplorerVersion version
        +bool caching
    }

    AgentGlobalConfig *-- FlashProfileConfig
    AgentGlobalConfig *-- ProProfileConfig
    AgentGlobalConfig *-- VideoAnalyzerConfig
    AgentGlobalConfig *-- PlannerValidationConfig
    AgentGlobalConfig *-- CommitteeConfig
    AgentGlobalConfig *-- CheckerConfig
    AgentGlobalConfig *-- MemoryConfig
    AgentGlobalConfig *-- OutputConfig
    AgentGlobalConfig *-- ExplorerConfig
```

### Key Parameters
- **Video Analyzer (`VideoAnalyzerConfig`)**: Controls `chunk_size_seconds` (default 60s), `circuit_breaker_threshold` (default 3), and `processing` mode (`auto`, `agentic`, `static`) for temporal analysis [artemis/config/agent.py:36-136](). The `enabled` field [artemis/config/agent.py:39]() can be `None` for auto-detection based on `scrcpy` and `ffmpeg` availability.
- **Planner Validation (`PlannerValidationConfig`)**: Enables or disables asynchronous validation of milestone changes by a lightweight planner [artemis/config/agent.py:143-153]().
- **Committee (`CommitteeConfig`)**: Equips the `OperatorNode` with the `ask_committee` tool and sets the number of `debate_rounds` [artemis/config/agent.py:156-169]().
- **Checker (`CheckerConfig`)**: Configures plan-driven checkpoint verification, including `midway_checks`, `final_check`, `max_iterations` for LLM reasoning, and `final_check_max_attempts` [artemis/config/agent.py:172-203]().
- **Memory (`MemoryConfig`)**: Contains `TranscriptConfig` for managing the transcript ledger, including `enabled` status and `scrub_depth` [artemis/config/agent.py:253-266]().
- **Output (`OutputConfig`)**: Manages structured output formatting, `enable_outputter` for post-execution synthesis, and `force_synthesis` [artemis/config/output.py:35-73]().
- **Explorer (`ExplorerConfig`)**: Defines the `version` (`flash`, `pro`, `ultra`) and `caching` behavior for the Explorer sub-agent [artemis/config/agent.py:270-286]().

Sources: [artemis/config/agent.py:35-286](), [artemis/resources/config/artemis.jsonc:131-166](), [artemis/config/output.py:35-73]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/agents/planner/planner.py](artemis/agents/planner/planner.py)
- [artemis/config/__init__.py](artemis/config/__init__.py)
- [artemis/context.py](artemis/context.py)
- [artemis/controllers/platform_specific_commands_controller.py](artemis/controllers/platform_specific_commands_controller.py)
- [artemis/graph/graph.py](artemis/graph/graph.py)
- [artemis/sdk/builders/agent_config_builder.py](artemis/sdk/builders/agent_config_builder.py)
- [artemis/sdk/builders/task_request_builder.py](artemis/sdk/builders/task_request_builder.py)
- [artemis/sdk/types/agent.py](artemis/sdk/types/agent.py)
- [artemis/sdk/types/task.py](artemis/sdk/types/task.py)
- [artemis/utils/task_tree.py](artemis/utils/task_tree.py)
- [config/artemis.jsonc](config/artemis.jsonc)
- [tests/unit/agents/test_outputter.py](tests/unit/agents/test_outputter.py)
- [tests/unit/test_config_package.py](tests/unit/test_config_package.py)

</details>



Artemis is built on a decoupled, multi-layered architecture designed to bridge the gap between high-level natural language objectives and low-level Android device interactions. The system centers around a unified execution context and a dual-profile strategy that allows for both rapid reactive execution and complex, long-horizon planning.

## System Overview

The following diagram illustrates the high-level flow from a task request to device execution, showing how the core components interact.

### High-Level Component Interaction
```mermaid
graph TD
    subgraph "Interface Layer"
        [SDK_Agent] --> [Pipeline_execute]
        [Admin_Console_API] --> [TaskQueueService]
        [TaskQueueService] --> [Pipeline_execute]
    end

    subgraph "Core Orchestration"
        [Pipeline_execute] --> [ArtemisContext_init]
        [ArtemisContext_init] --> [Runner_Selection]
        [Runner_Selection] -- "profile='flash'" --> [ReactiveRunner]
        [Runner_Selection] -- "profile='pro'" --> [GraphRunner]
    end

    subgraph "Execution & State"
        [ReactiveRunner] --> [UnifiedMobileController]
        [GraphRunner] --> [LangGraph_State]
        [LangGraph_State] --> [OperatorNode]
        [OperatorNode] --> [UnifiedMobileController]
        [UnifiedMobileController] --> [AndroidDeviceDriver]
    end

    subgraph "Persistence & Telemetry"
        [ArtemisContext_init] --> [DataEngine]
        [DataEngine] --> [StorageManager_SQLite]
        [DataEngine] --> [IPC_Socket_Stream]
    end

    [IPC_Socket_Stream] -.-> [Showcase_UI_SSE]
```
**Sources:** [artemis/engine/pipeline.py:31-95](), [artemis/context.py:147-220](), [apps/admin_console/routers/tasks.py:69-127]()

---

## ArtemisContext & Execution State

The `ArtemisContext` is the central dependency-injection object that persists throughout the lifecycle of a task. It manages the connection to the device, LLM configurations, and the `DataEngine`.

*   **Dependency Injection**: Holds references to the `AdbClient`, `UIAutomatorClient`, and the `UnifiedMobileController` [artemis/context.py:187-190]().
*   **Lifecycle Management**: Handles the setup and teardown of background tasks, such as video recording and async planners, using `__aenter__` and `__aexit__` patterns [artemis/context.py:300-365]().
*   **ExecutionSetup**: A sub-structure that defines specific behaviors for a run, such as whether the `Outputter` is enabled or if `SafetyNet` should be active [artemis/context.py:98-132]().

For details, see [ArtemisContext & Execution State](#2.2).

**Sources:** [artemis/context.py:179-365]()

---

## Dual-Profile Strategy

Artemis supports two distinct execution profiles via the `Pipeline` class [artemis/engine/pipeline.py:35-43](). These profiles are configured through `AgentConfig` and `AgentProfile` objects, which define the LLM configurations and specific behaviors for each mode [artemis/sdk/types/agent.py:96-145](), [artemis/sdk/types/task.py:51-64]().

| Profile | Runner Class | Logic Style | Use Case |
| :--- | :--- | :--- | :--- |
| **Flash** | `ReactiveRunner` | Single-loop reactive | Fast, simple tasks; low token cost. |
| **Pro** | `GraphRunner` | Multi-agent LangGraph | Complex, multi-step goals; self-healing. |

### Runner Selection Logic
The `Pipeline.create_runner` method determines which architecture to instantiate based on the `profile` string provided during the task request [artemis/engine/pipeline.py:35-43](). The `AgentConfigBuilder` is used to construct the `AgentConfig` which includes the `FlashProfileConfig` and `ProProfileConfig` [artemis/sdk/builders/agent_config_builder.py:104-106]().

For details, see [Execution Pipeline & Profiles](#2.1).

**Sources:** [artemis/engine/pipeline.py:31-95](), [artemis/agents/flash/flash_runner.md:1-41](), [artemis/sdk/types/agent.py:96-145](), [artemis/sdk/types/task.py:51-64](), [artemis/sdk/builders/agent_config_builder.py:104-106]()

---

## The Execution Pipeline

The execution pipeline follows a structured sequence:
1.  **Initialization**: `ArtemisContext` is established and the `DeviceExecutionLock` is acquired to ensure exclusive access to the hardware [artemis/runtime/device_lock.py:72-82]().
2.  **Runner Loop**: The selected runner (Flash or Pro) enters a loop of `Observe -> Reason -> Act`.
3.  **Perception**: The `UIAutomatorClient` captures XML hierarchies while the driver takes screenshots [artemis/mcp/adb_server.py:146-165]().
4.  **Synthesis**: Upon completion, the `Pipeline` may invoke the `Outputter` to generate a structured summary of the execution history [artemis/engine/pipeline.py:65-92]().

### Perception to Action Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        [Goal] --> [Reasoning_Thought]
        [Reasoning_Thought] --> [Tool_Call_Intent]
    end

    subgraph "Code Entity Space"
        [Tool_Call_Intent] --> [McpActionExecutor]
        [McpActionExecutor] --> [AdbActuator_tap]
        [AdbActuator_tap] --> [AndroidAdbDriver_shell]
        [AndroidAdbDriver_shell] --> [ADB_Binary]
    end

    [UIAutomatorClient_get_screen_data] -.-> [Reasoning_Thought]
```
**Sources:** [artemis/agents/operator/operator.py:117-139](), [artemis/mcp/adb_server.py:185-200](), [artemis/engine/pipeline.py:84-92]()

---

## DataEngine & Persistence

The `DataEngine` serves as the system's "black box recorder." It records every step, screenshot, and LLM interaction into a SQLite database managed by the `StorageManager` [artemis/data_engine/engine.py:52-67](). The `ArtemisContext` holds a reference to the `DataEngine` [artemis/context.py:196]().

*   **Trace Recording**: Every action is wrapped in a `TraceSpan` to allow for deep inspection and replay [artemis/data_engine/trace.py:29-37](). The `execution_check_node` in the Pro graph records steps into the `DataEngine` [artemis/graph/graph.py:125-174]().
*   **Real-time Streaming**: Uses an IPC socket to stream events (logs, screenshots, status updates) to the Admin Console for real-time visualization in the Web UI [artemis/data_engine/engine.py:85-92]().
*   **Fault Tolerance**: Implements a retry and backoff mechanism for the IPC connection to ensure telemetry isn't lost if the UI server restarts [artemis/data_engine/engine.py:116-145]().

For details, see [DataEngine & Telemetry](#2.3).

**Sources:** [artemis/data_engine/engine.py:52-145](), [tests/unit/data_engine/test_engine.py:23-52](), [artemis/context.py:196](), [artemis/data_engine/trace.py:29-37](), [artemis/graph/graph.py:125-174]()

---

## Memory, History & Plan Grammar

Artemis incorporates a sophisticated memory subsystem to manage the agent's understanding of past interactions and the current task plan. This includes a transcript ledger for detailed history, mechanisms for chunking and compressing this history, and tools for recall and replay. The `task_tree` utility formats actions for historical context [artemis/utils/task_tree.py:44-151](). The `plan_grammar` defines the structured format for `task_plan.md` files, which include `verify` and `assert` lines used by the `PlannerNode` and `Checker` [artemis/utils/plan_grammar.py:50-54](), [artemis/agents/planner/planner.py:60-82]().

For details, see [Memory, History & Plan Grammar](#2.4).

**Sources:** [artemis/utils/task_tree.py:44-151](), [artemis/utils/plan_grammar.py:50-54](), [artemis/agents/planner/planner.py:60-82]()

---

# Page: Execution Pipeline & Profiles

# Execution Pipeline & Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/agents/flash/runner.py](artemis/agents/flash/runner.py)
- [artemis/agents/hopper/hopper.md](artemis/agents/hopper/hopper.md)
- [artemis/agents/hopper/hopper.py](artemis/agents/hopper/hopper.py)
- [artemis/agents/outputter/outputter.py](artemis/agents/outputter/outputter.py)
- [artemis/agents/planner/planner.py](artemis/agents/planner/planner.py)
- [artemis/clients/adb_tunnel.py](artemis/clients/adb_tunnel.py)
- [artemis/config/__init__.py](artemis/config/__init__.py)
- [artemis/controllers/device_controller.py](artemis/controllers/device_controller.py)
- [artemis/graph/graph.py](artemis/graph/graph.py)
- [artemis/mcp/action_executor.py](artemis/mcp/action_executor.py)
- [artemis/mcp/action_manifest.py](artemis/mcp/action_manifest.py)
- [artemis/utils/task_tree.py](artemis/utils/task_tree.py)
- [config/artemis.jsonc](config/artemis.jsonc)
- [mcp_server/background/task_runner.py](mcp_server/background/task_runner.py)
- [mcp_server/tools/inspect_trace.py](mcp_server/tools/inspect_trace.py)
- [tests/unit/agents/test_outputter.py](tests/unit/agents/test_outputter.py)
- [tests/unit/test_config_package.py](tests/unit/test_config_package.py)

</details>



The Artemis execution pipeline is the central orchestration layer that manages the lifecycle of an autonomous task, from initial submission to final result synthesis. It abstracts the complexity of device allocation, runner selection (Flash vs. Pro), and post-execution data processing.

## Pipeline Architecture

The `Pipeline` class serves as the entry point for all task executions within the Artemis core [artemis/engine/pipeline.py:31-32](). It handles the instantiation of runners based on the requested profile and manages the transition between execution and output generation.

### Execution Flow

When a task is submitted (via the SDK, CLI, or Web UI), the following flow occurs:

1.  **Context Initialization**: An `ExecutionContext` is created to hold the task goal and device metadata [artemis/engine/pipeline.py:57]().
2.  **Runner Selection**: The `Pipeline.create_runner` factory instantiates either a `ReactiveRunner` (Flash) or a `GraphRunner` (Pro) based on the `profile` parameter [artemis/engine/pipeline.py:35-43]().
3.  **Task Execution**: The selected runner's `run()` method is invoked, which enters the agentic loop [artemis/engine/pipeline.py:63]().
4.  **Output Synthesis**: Once the runner completes, the `Pipeline` optionally triggers the **Outputter** to synthesize a structured summary of the execution steps [artemis/engine/pipeline.py:66-92]().

### Diagram: Task Submission to Execution
This diagram maps the high-level request entities to the internal code classes responsible for execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Goal["User Goal (e.g., 'Order a coffee')"]
    end

    subgraph "Code Entity Space"
        RunReq["RunRequest (apps/admin_console/schemas/task_schema.py)"]
        TQS["task_queue_service (apps/admin_console/services/task_queue_service.py)"]
        PL["Pipeline (artemis/engine/pipeline.py)"]
        CTX["ArtemisContext (artemis/context.py)"]
        
        RR["ReactiveRunner (artemis/agents/flash/runner.py)"]
        GR["GraphRunner (artemis/graph/graph.py)"]
    end

    Goal --> RunReq
    RunReq --> TQS
    TQS --> PL
    PL --> CTX
    PL -- "profile='flash'" --> RR
    PL -- "profile='pro'" --> GR
```
**Sources:** [artemis/engine/pipeline.py:31-95](), [apps/admin_console/routers/tasks.py:69-127](), [artemis/context.py:147-184](), [artemis/agents/flash/runner.py:139](), [artemis/graph/graph.py:27]()

---

## Profile Comparison: Flash vs. Pro

Artemis utilizes a dual-profile strategy to balance speed and reliability.

| Feature | Flash Profile (Reactive) | Pro Profile (Graph-based) |
| :--- | :--- | :--- |
| **Runner Class** | `ReactiveRunner` / `FlashRunner` | `GraphRunner` |
| **Logic Core** | Linear Reactive Loop [artemis/agents/flash/runner.py:107]() | LangGraph State Machine [artemis/graph/graph.py:27]() |
| **Speed** | High (Low latency, minimal overhead) | Moderate (Higher reasoning overhead) |
| **Self-Healing** | Limited to LLM reasoning | Multi-agent Failure Analysis & Recovery |
| **Planning** | Implicit (Turn-by-turn) | Explicit (PlannerNode, `task_plan.md`) |
| **Best For** | Simple UI tasks, linear flows | Complex, multi-step, error-prone tasks |

### Flash Profile (ReactiveRunner)
The Flash profile uses the `FlashRunner` (aliased as `ReactiveRunner` in the pipeline) to execute a fast observation-reasoning-action loop [artemis/agents/flash/runner.py:107](). It is designed for high-performance interaction using models like Gemini Flash.

*   **Context Compression**: To maintain speed, it prunes intermediate screenshots from the message history, keeping only the latest visual state [artemis/agents/flash/runner.py:102-104]().
*   **Tooling**: It uses a specialized set of tools including `click_sequence` for handling transient UI elements [artemis/agents/flash/runner.py:89]().
*   **Prompting**: Uses a markdown-based system prompt that emphasizes efficient milestone decomposition [artemis/agents/flash/flash_runner.md:1-11]().
*   **Step Summarizer**: The `VisualStepSummarizer` [artemis/agents/flash/runner.py:163]() runs in the background to compress visual context, replacing images with high-density summaries [artemis/config/__init__.py:226](). This helps manage token usage without blocking the main execution flow.

### Pro Profile (GraphRunner)
The Pro profile leverages `GraphRunner`, which orchestrates a complex multi-agent graph. It includes specialized nodes for planning, operation, and validation.

*   **State Management**: Uses a persistent `State` object to track history, subgoals, and agent communications [artemis/graph/state.py:27]().
*   **Agent Nodes**: The `GraphRunner` integrates various agent nodes such as `PlannerNode` [artemis/graph/graph.py:34](), `OperatorNode` [artemis/graph/graph.py:32](), `ValidatorNode` [artemis/graph/graph.py:38](), and `SummarizerNode` [artemis/graph/graph.py:36]().
*   **Loop Detection**: Includes safeguards to detect and break infinite loops where a sub-agent is called repeatedly without progress [artemis/graph/graph.py:19](). This is often handled by the `PlannerNode` which validates plan changes [artemis/agents/planner/planner.py:148-155]().
*   **Checkpoints**: The graph manages checkpoints for subgoals, allowing for verification and potential re-planning [artemis/graph/graph.py:40-61]().

**Sources:** [artemis/engine/pipeline.py:41-43](), [artemis/agents/flash/runner.py:65-100](), [artemis/graph/graph.py:27-61](), [artemis/config/__init__.py:226](), [artemis/agents/planner/planner.py:148-155]()

---

## Execution State & Data Flow

As a task flows through the pipeline, the `ArtemisContext` tracks all runtime dependencies, including device controllers and data persistence engines.

### Diagram: Internal Data Flow & Actuation
This diagram shows how the `Pipeline` interacts with the `ArtemisContext` and `UnifiedMobileController` to perform actions.

```mermaid
sequenceDiagram
    participant P as Pipeline
    participant R as BaseRunner (Flash/Pro)
    participant AC as ArtemisContext
    participant UMC as UnifiedMobileController
    participant AE as McpActionExecutor
    participant DE as DataEngine

    P->>AC: Initialize Context
    P->>R: run(goal)
    loop Agent Loop
        R->>UMC: get_screen_data()
        UMC-->>R: ScreenDataResponse (screenshot_b64, elements, width, height)
        R->>R: LLM Reasoning (e.g., FlashRunner.llm.ainvoke)
        R->>AE: execute_action(action_manifest)
        AE->>UMC: tap/swipe/input_text/launch_app etc.
        UMC-->>AE: ActionResult (success/failure)
        AE-->>R: ToolMessage (action_result)
        R->>DE: record_step(pre_screenshot_bytes, ui_tree, ocr_result, action_taken, ...)
    end
    R-->>P: ExecutionContextState
    P->>P: Outputter Synthesis (outputter.py)
```
**Sources:** [artemis/engine/pipeline.py:57-63](), [artemis/context.py:147-184](), [artemis/agents/flash/runner.py:121-143](), [artemis/mcp/action_executor.py:100-105](), [artemis/controllers/device_controller.py:186-197](), [artemis/graph/graph.py:158-174](), [artemis/agents/outputter/outputter.py:53-58]()

### Concurrency and Locking
Artemis prevents conflicting actions on the same device using the `DeviceExecutionLock` [artemis/runtime/device_lock.py:72]().
*   **Per-Device Mutex**: Ensures only one task is active on a specific `device_id` at a time [artemis/runtime/device_lock.py:75]().
*   **PID Awareness**: The lock is PID-aware to prevent stale locks from blocking execution if a process crashes [artemis/runtime/device_lock.py:79-82]().

### Outputter Synthesis
After the runner completes, the `Pipeline` performs post-processing. If `enable_outputter` is set, it aggregates the `ExecutionContextState.steps` into a final `structured_output` [artemis/engine/pipeline.py:84-91](). The `Outputter` agent [artemis/agents/outputter/outputter.py:53]() is responsible for synthesizing the execution trace into a final report, verifying the initial goal, and extracting relevant information. It uses the `task_plan.md` and historical steps to build a comprehensive report [artemis/agents/outputter/outputter.py:61-92](). The `format_action_clean` utility [artemis/utils/task_tree.py:44]() helps in presenting actions in a human-readable format.

**Sources:** [artemis/engine/pipeline.py:66-95](), [artemis/runtime/device_lock.py:15-82](), [artemis/context.py:162-168](), [artemis/agents/outputter/outputter.py:53-92](), [artemis/utils/task_tree.py:44]()

---

# Page: ArtemisContext & Execution State

# ArtemisContext & Execution State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/context.py](artemis/context.py)
- [artemis/controllers/platform_specific_commands_controller.py](artemis/controllers/platform_specific_commands_controller.py)
- [artemis/graph/checkpoints.py](artemis/graph/checkpoints.py)
- [artemis/sdk/builders/agent_config_builder.py](artemis/sdk/builders/agent_config_builder.py)
- [artemis/sdk/builders/task_request_builder.py](artemis/sdk/builders/task_request_builder.py)
- [artemis/sdk/types/agent.py](artemis/sdk/types/agent.py)
- [artemis/sdk/types/task.py](artemis/sdk/types/task.py)
- [tests/unit/agents/test_planner_node.py](tests/unit/agents/test_planner_node.py)
- [tests/unit/graph/test_checkpoints.py](tests/unit/graph/test_checkpoints.py)

</details>



This page provides a deep dive into the state management and dependency injection architecture of Artemis. It covers the `ArtemisContext`, the execution lifecycle, and the state objects used to coordinate between agents in the Pro mode graph.

## ArtemisContext

`ArtemisContext` is the central dependency-injection and state-management object in Artemis. It is defined in [artemis/context.py:179-200](). It follows a context manager pattern to handle the lifecycle of background tasks, device connections, and MCP (Model Context Protocol) sessions.

### Key Components

| Component | Class / Type | Description |
| :--- | :--- | :--- |
| **Device** | `DeviceContext` | Hardware metadata (resolution, platform, ID). |
| **Execution Setup** | `ExecutionSetup` | Task-specific flags (video tools, checker iterations, thresholds). |
| **Data Engine** | `DataEngine` | Persistence layer for traces, screenshots, and logs. |
| **Background Tasks** | `list[asyncio.Task]` | Registry for non-blocking operations like video processing or telemetry. |
| **ADB Clients** | `adb_client`, `ui_adb_client` | ADB client instances for device communication. |
| **ADB Task Registry** | `adb_task_registry` | Per-task registry for ADB background tasks. |

### Lifecycle & Background Task Management
The `ArtemisContext` manages the graceful shutdown of asynchronous operations. When exiting the context via `__aexit__`, it attempts to drain all registered `background_tasks` within a configurable `background_task_grace_period_seconds` [artemis/context.py:198-199](). If tasks remain pending after the grace period, they are forcibly cancelled to prevent resource leaks [artemis/context.py:221-230]().

**Sources:** [artemis/context.py:179-230]()

---

## Device & Execution State

State in Artemis is split between hardware-specific metadata and runtime configuration.

### DeviceContext
Stores the physical properties of the target device.
- **`host_platform`**: The OS running Artemis (e.g., DARWIN, LINUX) [artemis/context.py:81]().
- **`mobile_platform`**: Currently defaults to `ANDROID` [artemis/context.py:82]().
- **`device_width` / `device_height`**: Used for coordinate normalization (0-1000 scale) [artemis/context.py:84-85]().

### ExecutionSetup
Defines the behavior of the agent for a specific task run.
- **`traces_path`**: Path to save execution traces [artemis/context.py:101]().
- **`trace_name`**: Name of the current trace [artemis/context.py:102]().
- **`enable_remote_tracing`**: Flag to enable remote tracing [artemis/context.py:103]().
- **`app_lock_status`**: Tracks if the agent is restricted to a specific package [artemis/context.py:104]().
- **`video_recording_tools_enabled`**: Detected at runtime via `detect_video_tools_enabled` [artemis/context.py:110]().
- **Agent Toggles**: Includes `disable_checker`, `disable_midway_checks`, `disable_final_check`, `disable_planner_validation`, `enable_committee`, and `disable_outputter` [artemis/context.py:111-131]().
- **Checker Configuration**: `checker_max_iterations`, `final_check_max_attempts`, `checkpoint_max_repairs`, `max_concurrent_checkpoints`, `checkpoint_timeout`, `settlement_timeout`, `assert_failure_policy` [artemis/context.py:119-125]().
- **Explorer Configuration**: `explorer` and `explorer_versions` [artemis/context.py:132-133]().

**Sources:** [artemis/context.py:75-177](), [artemis/sdk/builders/agent_config_builder.py:92-104]()

---

## Pro Graph State (LangGraph)

In the Pro profile, the execution state is managed via a LangGraph `State` object. This object is passed between nodes (Planner, Operator, Validator, etc.) to maintain continuity.

### System Mapping: Code Entity Space

The following diagram bridges the high-level graph concepts to the specific code entities defined in the `OperatorNode`.

**Diagram: Operator Node State Integration**
```mermaid
graph TD
    subgraph "LangGraph State Object"
        A["State (artemis.graph.state.State)"]
    end

    subgraph "OperatorNode (artemis.agents.operator.operator.OperatorNode)"
        B["_check_infinite_loop()"]
        C["_get_history_and_plan()"]
        D["_get_verification_chat_rounds()"]
        E["_available_device_actions()"]
    end

    subgraph "External Context & Data"
        F["ArtemisContext (artemis.context.ArtemisContext)"]
        G["DataEngine (artemis.data_engine.engine.DataEngine)"]
        H["Task Plan (task_plan.md)"]
    end

    A --> B
    F --> B
    G --> C
    H --> C
    G --> D
    F --> E
```
**Sources:** [artemis/agents/operator/operator.py:99-205](), [artemis/graph/state.py]()

---

## Data Flow: Perception to Action

The `OperatorNode` uses the `ArtemisContext` to assemble the prompt and determine available tools based on the current device capabilities.

### Execution State Flow
1.  **State Inspection**: The `OperatorNode` checks for infinite loops by inspecting `state.subagent_calls` [artemis/agents/operator/operator.py:141-154]().
2.  **History Assembly**: It retrieves the agent-friendly step history and the current `task_plan.md` from the `DataEngine` [artemis/agents/operator/operator.py:155-170]().
3.  **Capability Discovery**: It queries the `actuator` (via `ArtemisContext`) to determine which physical actions (click, swipe, etc.) are supported by the current backend [artemis/agents/operator/operator.py:117-139]().
4.  **Prompt Building**: The `PromptBuilder` uses `Jinja2` templates to inject the goal, sub-goal, and history into the LLM context [artemis/agents/operator/prompt_builder.py:58-71]().

**Diagram: Context-Aware Tool Resolution**
```mermaid
sequenceDiagram
    participant O as "OperatorNode (artemis.agents.operator.operator.OperatorNode)"
    participant C as "ArtemisContext (artemis.context.ArtemisContext)"
    participant A as "Actuator (AdbActuator)"
    participant PB as "PromptBuilder (artemis.agents.operator.prompt_builder.PromptBuilder)"

    O->>C: Access ctx.actuator
    C->>A: capabilities()
    A-->>O: Return REQUIRED_ACTIONS | OPTIONAL_ACTIONS
    O->>PB: build_system_message(available_tools)
    PB->>PB: apply_operator_prompt_contract()
    PB-->>O: Rendered System Message
```
**Sources:** [artemis/agents/operator/operator.py:117-139](), [artemis/agents/operator/prompt_builder.py:41-56](), [artemis/agents/operator/prompts.py:139-153]()

---

## Tool Protocols & Memory

The execution state is also influenced by how tools are invoked. Artemis enforces a strict protocol between **Pre-Decision Tools** and **Turn-Ending Actions**.

### Pre-Decision vs. Turn-Ending
- **Pre-Decision Tools**: `ask_explorer`, `ask_diagnoser`, `video_analyzer`, and memory tools (`read_note`, `save_note`) [artemis/agents/operator/prompts.py:54-59](). These are executed immediately to provide context.
- **Turn-Ending Actions**: Physical interactions like `click`, `swipe`, or `input_text` [artemis/agents/operator/prompts.py:72-80]().
- **The Iron Rule**: A Turn-Ending Action cannot be submitted in the same tool-call list as a Pre-Decision Tool that returns information needed for the decision [artemis/agents/operator/prompts.py:142-149]().

### Short-Term Memory
Because the system prunes old intermediate screenshots to optimize speed, the agent is instructed to explicitly verbalize critical information (like verification codes or titles) into its text reasoning or notes to ensure they persist across turns [artemis/agents/flash/flash_runner.md:33-35]().

**Sources:** [artemis/agents/operator/prompts.py:42-89](), [artemis/agents/flash/flash_runner.md:31-35]()

---

# Page: DataEngine & Telemetry

# DataEngine & Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/admin_console/routers/media.py](apps/admin_console/routers/media.py)
- [apps/showcase_ui/src/app/components/floating-video-player/floating-video-player.component.html](apps/showcase_ui/src/app/components/floating-video-player/floating-video-player.component.html)
- [apps/showcase_ui/src/app/components/floating-video-player/floating-video-player.component.scss](apps/showcase_ui/src/app/components/floating-video-player/floating-video-player.component.scss)
- [apps/showcase_ui/src/app/components/floating-video-player/floating-video-player.component.ts](apps/showcase_ui/src/app/components/floating-video-player/floating-video-player.component.ts)
- [apps/showcase_ui/src/app/utils/action-formatter.util.spec.ts](apps/showcase_ui/src/app/utils/action-formatter.util.spec.ts)
- [artemis/agents/flash/context_compressor.py](artemis/agents/flash/context_compressor.py)
- [artemis/agents/flash/summarizer.py](artemis/agents/flash/summarizer.py)
- [artemis/data_engine/engine.py](artemis/data_engine/engine.py)
- [artemis/data_engine/storage.py](artemis/data_engine/storage.py)
- [artemis/runtime/trace_store.py](artemis/runtime/trace_store.py)
- [tests/unit/agents/test_flash_step_summarizer.py](tests/unit/agents/test_flash_step_summarizer.py)
- [tests/unit/data_engine/test_engine.py](tests/unit/data_engine/test_engine.py)

</details>



The **DataEngine** is the central persistence and real-time telemetry subsystem of Artemis. It manages a SQLite-backed data warehouse for long-term storage of execution traces, screenshots, and session metadata, while simultaneously providing a low-latency IPC (Inter-Process Communication) bridge for streaming events to the Admin Console and Showcase UI.

## Overview and Data Flow

The DataEngine acts as a sink for all runtime information generated during task execution. It handles two primary data paths:
1.  **Persistence Path**: Offloads heavy I/O operations (SQLite writes, filesystem image storage) to background tasks to prevent blocking the agent's execution loop [artemis/data_engine/engine.py:77-83]().
2.  **Streaming Path**: Forwards real-time events (LLM tokens, step updates, tool calls) via a newline-delimited JSON IPC socket to the UI server [artemis/data_engine/engine.py:147-156]().

### System Entity Mapping

The following diagram bridges the high-level concepts of sessions and steps to the specific classes and database tables that implement them.

**Diagram: Entity Relationship and Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Session["Task Session"]
        Step["Execution Step"]
        Trace["Telemetry Trace"]
        Media["Screenshots/Video"]
    end

    subgraph "Code Entity Space (artemis/data_engine/models.py)"
        SessionModel["SessionMetadata"]
        StepModel["StepRecord"]
        TraceModel["TraceRecord"]
        ImageModel["ImageRecord"]
        VideoModel["VideoRecordingRecord"]
    end

    subgraph "Persistence Space (SQLite Tables)"
        T_Sessions[("sessions table")]
        T_Steps[("steps table")]
        T_Traces[("traces table")]
        T_Images[("images table")]
        T_Video[("video_recordings table")]
    end

    Session --> SessionModel --> T_Sessions
    Step --> StepModel --> T_Steps
    Trace --> TraceModel --> T_Traces
    Media --> ImageModel --> T_Images
    Media --> VideoModel --> T_Video
```
**Sources:** [artemis/data_engine/models.py:21-98](), [artemis/data_engine/storage.py:91-218]()

---

## Core Components

### DataEngine
The `DataEngine` class is the primary interface for recording telemetry. It is initialized within the `ArtemisContext` [artemis/data_engine/engine.py:55-67]().

*   **Session Management**: `start_session()` generates a new UUID and initializes the directory structure for traces [artemis/data_engine/engine.py:203-233]().
*   **Step Recording**: `record_step()` captures the state before and after an action, including screenshots and UI hierarchy [artemis/data_engine/engine.py:355-397]().
*   **Trace Offloading**: To maintain low latency, methods like `update_step_action` and `record_trace` dispatch their storage work to `asyncio` tasks [artemis/data_engine/engine.py:447-460](), [tests/unit/data_engine/test_latency_optimizations_deep.py:90-126]().

### StorageManager
The `StorageManager` encapsulates all direct interactions with the SQLite database and the filesystem [artemis/data_engine/storage.py:63-69]().
*   **WAL Mode**: It enables Write-Ahead Logging (`PRAGMA journal_mode=WAL`) to support concurrent reads and writes from multiple processes (e.g., the agent and the Admin Console) [artemis/data_engine/storage.py:104]().
*   **Image Deduplication**: Images are stored by their SHA-256 hash. `get_or_create_image()` prevents redundant storage of identical screenshots [artemis/data_engine/engine.py:266-304]().
*   **Schema Management**: The `_init_db` method defines and updates the SQLite schema for `sessions`, `images`, `steps`, `traces`, `failed_outputs`, `history_chunks`, `background_tasks`, and `video_recordings` tables [artemis/data_engine/storage.py:101-218]().

### IPC Socket Streaming
Real-time telemetry is achieved through a TCP socket bridge.
*   **Port Discovery**: The engine reads the `ARTEMIS_IPC_PORT` from a shared file or environment variable to find the active UI server [artemis/data_engine/engine.py:94-114]().
*   **Resilience**: If the UI server restarts, the engine automatically attempts to reconnect using exponential backoff to avoid stalling the agent [artemis/data_engine/engine.py:122-145](). This includes handling `OSError` for connection resets and falling back to refreshed port files [tests/unit/data_engine/test_engine.py:23-78]().
*   **Event Types**: Common events include `llm_stream` (token chunks), `step_updated`, and `trace_recorded` [artemis/data_engine/engine.py:448-450](), [tests/unit/data_engine/test_engine.py:43-50]().

**Sources:** [artemis/data_engine/engine.py:52-173](), [artemis/data_engine/storage.py:63-90](), [artemis/data_engine/storage.py:101-218](), [tests/unit/data_engine/test_engine.py:23-78]()

---

## Data Flow: Step Execution & Telemetry

This diagram illustrates how a single action performed by the agent results in both persistent storage and real-time UI updates.

**Diagram: Step Telemetry Pipeline**
```mermaid
sequenceDiagram
    participant A as Agent Node
    participant E as DataEngine
    participant S as StorageManager
    participant IPC as IPC Socket
    participant DB as SQLite (data_engine.db)

    A->>E: record_step(pre_screenshot, summary)
    E->>E: Generate SHA-256 hash
    E-->>IPC: send_ipc_event("step_created")
    
    rect gray
    Note over E, DB: Background Task
    E->>S: create_image(pre_screenshot)
    S->>DB: INSERT INTO images
    E->>S: create_step(step_record)
    S->>DB: INSERT INTO steps
    end

    A->>E: update_step_action(action_json)
    E-->>IPC: send_ipc_event("step_updated")
    
    rect gray
    Note over E, DB: Background Task
    E->>S: update_step(step_id, action_taken)
    S->>DB: UPDATE steps SET action_taken = ...
    end
```
**Sources:** [artemis/data_engine/engine.py:355-460](), [tests/unit/data_engine/test_latency_optimizations_deep.py:90-143]()

---

## LangChain Integration

The `DataEngineCallbackHandler` integrates the DataEngine with LangChain's callback system, allowing automatic capture of LLM interactions without manual instrumentation in the agent nodes.

| Function | Event Captured | Telemetry Action |
| :--- | :--- | :--- |
| `on_llm_start` | LLM prompt/metadata | Creates a `TraceRecord` of type `llm_call` [artemis/data_engine/engine.py:848-868]() |
| `on_llm_new_token` | Incremental token | Streams `llm_stream` event via IPC for real-time UI display [artemis/data_engine/engine.py:870-879]() |
| `on_tool_start` | Tool call arguments | Records a trace of type `tool_call` [artemis/data_engine/engine.py:908-922]() |
| `on_chain_error` | Exceptions in graph | Records a trace with `status="error"` and the traceback [artemis/data_engine/engine.py:900-906]() |

**Sources:** [artemis/data_engine/engine.py:833-952]()

---

## Media and Video Persistence

The DataEngine coordinates with the `AndroidAdbDriver` to track video recordings.
1.  **Recording Lifecycle**: When a session starts, a `VideoRecordingRecord` is created with status `recording` [artemis/data_engine/storage.py:209-218]().
2.  **Finalization**: Upon task completion, the recording is finalized. The `MediaService` in the Admin Console ensures the resulting file (often `.mkv` or `.webm` from scrcpy) is converted to a browser-playable `.mp4` if necessary [apps/admin_console/services/media_service.py:32-68]().
3.  **Indexing**: The `SessionRepository` provides maps of session IDs to their finalized local video paths for the UI to consume [apps/admin_console/database/repositories/session_repository.py:47-64]().
4.  **UI Playback**: The `FloatingVideoPlayerComponent` in the Showcase UI handles displaying live device streams and recorded session videos. It manages playback state, seeks, and displays step replay frames, dynamically switching between video and step-by-step image views [apps/showcase_ui/src/app/components/floating-video-player/floating-video-player.component.ts:55-104](). It also handles drawing action coordinates on image overlays for step replay [apps/showcase_ui/src/app/components/floating-video-player/floating-video-player.component.ts:33]().

**Sources:** [apps/admin_console/services/media_service.py:32-95](), [apps/admin_console/database/repositories/session_repository.py:66-126](), [artemis/data_engine/models.py:82-98](), [apps/showcase_ui/src/app/components/floating-video-player/floating-video-player.component.ts:55-104](), [apps/showcase_ui/src/app/components/floating-video-player/floating-video-player.component.ts:33]()

---

# Page: Memory, History & Plan Grammar

# Memory, History & Plan Grammar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/showcase_ui/src/app/pages/home/home.component.scss](apps/showcase_ui/src/app/pages/home/home.component.scss)
- [apps/showcase_ui/src/app/utils/image-overlay.util.spec.ts](apps/showcase_ui/src/app/utils/image-overlay.util.spec.ts)
- [apps/showcase_ui/src/app/utils/image-overlay.util.ts](apps/showcase_ui/src/app/utils/image-overlay.util.ts)
- [artemis/agents/planner/planner.py](artemis/agents/planner/planner.py)
- [artemis/config/__init__.py](artemis/config/__init__.py)
- [artemis/graph/graph.py](artemis/graph/graph.py)
- [artemis/memory/chunking.py](artemis/memory/chunking.py)
- [artemis/memory/transcript.py](artemis/memory/transcript.py)
- [artemis/utils/plan_grammar.py](artemis/utils/plan_grammar.py)
- [artemis/utils/task_tree.py](artemis/utils/task_tree.py)
- [config/artemis.jsonc](config/artemis.jsonc)
- [tests/unit/agents/test_outputter.py](tests/unit/agents/test_outputter.py)
- [tests/unit/memory/test_history_chunking.py](tests/unit/memory/test_history_chunking.py)
- [tests/unit/test_config_package.py](tests/unit/test_config_package.py)

</details>



This page details Artemis's memory subsystem, covering how interaction history is recorded, chunked, compressed, and recalled. It also explains the grammar used for `task_plan.md` files, which guides the agent's execution and verification processes.

## Transcript Ledger

The `TranscriptLedger` [artemis/memory/transcript.py:49-50]() is a central component for managing the session's message history. It organizes messages into four conceptual regions:

*   **S (Stable Prefix)**: Static system messages, byte-identical throughout the session.
*   **F (Frozen History)**: Restored history and compressed chunks.
*   **A (Active Window)**: Raw, append-only per-turn messages. Each committed turn adds its observation, AI messages (tool calls, native thinking), tool messages, and the turn's result.
*   **T (Current Tail)**: Messages built fresh each turn by the operator, which only enter the active window upon turn commitment.

The ledger ensures that messages are never removed or reordered, preserving the integrity of tool-call/response pairs. Timestamps within the transcript use a session-start offset (`T+mm:ss`) for consistency [artemis/memory/transcript.py:98-101]().

The `render_turn_transcript` function [artemis/memory/transcript.py:146-156]() provides a mechanical plain-text rendering of a committed turn's messages, preserving all text blocks, native thinking, tool calls, and tool results. Image blocks are represented by `SCREENSHOT_PLACEHOLDER` [artemis/memory/transcript.py:106]().

### Ephemeral Blocks

Certain content blocks within `HumanMessage`s are marked as ephemeral using the `EPHEMERAL_BLOCKS_KEY` [artemis/memory/transcript.py:84-85]() in `additional_kwargs`. These blocks, such as reminders or per-turn notices, are only relevant for the turn they were built for and are deleted by the scrub edge during history compression, preventing them from reaching the frozen region or chunk capsules [artemis/memory/transcript.py:84-96]().

Sources:
* [artemis/memory/transcript.py:49-50]()
* [artemis/memory/transcript.py:98-101]()
* [artemis/memory/transcript.py:146-156]()
* [artemis/memory/transcript.py:84-85]()
* [artemis/memory/transcript.py:84-96]()

## History Chunking and Compression

Artemis employs a sophisticated history chunking and compression mechanism to manage the growing context window for LLMs. This process is handled by the `HistoryChunkManager` [artemis/memory/chunking.py:175-189]().

### Chunk Structure

Each compressed chunk maintains three bands of information [artemis/memory/chunking.py:15-16]():

1.  **Synopsis and Effects**: A high-level summary of what was done and its impact.
2.  **Interval Summaries**: Summaries of specific intervals within the chunk.
3.  **Per-step Action Ledger**: A mechanical, never-elided record of each action taken.

### Compression Triggers

Chunk boundaries are determined by several factors [artemis/memory/chunking.py:17-18]():

*   **Milestone Changes**: Detected by changes in the `subgoal_hash` [artemis/graph/graph.py:177-177]() of executed steps.
*   **Segment Size**: The number of steps within a segment.
*   **Token Limits**: Soft and hard token limits for the context window.

When a chunk is ready, a capsule is generated in the background. Original messages remain in context until their capsule is ready. If capsule generation fails, the full source text is retained for retry [artemis/memory/chunking.py:20-22]().

### Compression Levels

Artemis uses a multi-level compression strategy:

*   **L2 (Chunk Blocks)**: Ready chunks replace raw turns as ordinary L2 blocks.
*   **L3 (Recall-Only Periods)**: If L2 compression is insufficient to bring the context under the hard token limit, all closed chunks (including pending ones) are force-swapped, and the entire frozen region folds into a recall-only era. This era is represented by a period paragraph and a minimal per-step index (step number, session offset, action phrase) [artemis/memory/chunking.py:22-29]().

The `_notify_history_chunker` function [artemis/graph/graph.py:111-122]() is used to send best-effort events to the `HistoryChunkManager` for history compression.

### Action Ledger

The `build_action_ledger` function [artemis/memory/chunking.py:143-169]() assembles the mechanical per-step action ledger (Band ③). This ledger is 1:1, never elided, and does not involve an LLM. It includes:

*   Step number and session offset (`T+mm:ss`) [artemis/memory/chunking.py:128-132]().
*   A semantic action phrase derived from `format_actions_clean` [artemis/memory/chunking.py:116-122]().
*   The result phrase from `_result_phrase` [artemis/memory/chunking.py:99-114]().
*   Verbatim user-injected instruction lines, if any, which are never evicted [artemis/memory/chunking.py:135-140]().

The `format_action_clean` function [artemis/utils/task_tree.py:44-151]() is responsible for formatting action objects into human-readable strings for the action ledger. It handles various action types like `tap`, `input_text`, `swipe`, `press_key`, and `launch_app`, extracting relevant details such as target labels, coordinates, text values, and app names.

**History Chunking and Compression Flow**
```mermaid
graph TD
    A[ArtemisContext] --> B{_notify_history_chunker};
    B -- "on_step_stamped(step_id, subgoal_hash)" --> C[HistoryChunkManager];
    C -- "Monitors subgoal_hash changes" --> D{Milestone Change Detected?};
    D -- Yes --> E[Close Current Segment];
    E -- "Generate Capsule (StepMemoryService)" --> F[Submit Capsule Job];
    F -- "Capsule Ready" --> G[Replace Raw Turns with L2 Chunk Block];
    G -- "Context Token Limit Exceeded?" --> H{Hard Limit Reached?};
    H -- Yes --> I[Force-Swap All Chunks];
    I --> J[Fold into L3 Recall-Only Era];
    J -- "Period Paragraph + Minimal Index" --> K[Frozen History (F)];
    K -- "Rendered by build_history_for" --> L[LLM Context];
    C -- "Monitors segment size, token limits" --> E;
    M[DataEngine] -- "record_step" --> N[Step Records];
    N -- "get_agent_friendly_steps" --> C;
    O[TranscriptLedger] -- "Active Window (A)" --> C;
    P[format_action_clean] --> Q[Action Ledger (Band ③)];
    Q --> C;

    subgraph "History Management"
        C
        F
        G
        I
        J
        K
        O
        Q
    end

    subgraph "Data Persistence"
        M
        N
    end

    subgraph "LLM Interaction"
        L
    end
```
Sources:
* [artemis/memory/chunking.py:175-189]()
* [artemis/memory/chunking.py:15-16]()
* [artemis/memory/chunking.py:17-18]()
* [artemis/memory/chunking.py:20-22]()
* [artemis/memory/chunking.py:22-29]()
* [artemis/graph/graph.py:111-122]()
* [artemis/memory/chunking.py:143-169]()
* [artemis/memory/chunking.py:128-132]()
* [artemis/memory/chunking.py:116-122]()
* [artemis/memory/chunking.py:99-114]()
* [artemis/memory/chunking.py:135-140]()
* [artemis/utils/task_tree.py:44-151]()
* [artemis/graph/graph.py:177-177]()

## Recall and Replay Tools

Artemis provides tools for recalling and replaying historical steps, allowing agents to access past interactions and observations.

The `build_history_for` function [artemis/agents/planner/planner.py:178-183]() is used to construct a history string for agents, leveraging the `DataEngine` to retrieve agent-friendly steps. This history can be used by agents like the Planner for context.

The `search_history` and `replay_steps` tools are mentioned as ways to access step-level ledger information, especially for extreme-layer recall-only periods [artemis/memory/chunking.py:59-62](). These tools allow for detailed inspection of past actions and observations.

Sources:
* [artemis/agents/planner/planner.py:178-183]()
* [artemis/memory/chunking.py:59-62]()

## `task_tree` History Formatting

The `artemis.utils.task_tree` module provides utilities for formatting historical actions and results into clean, human-readable strings.

The `format_action_clean` function [artemis/utils/task_tree.py:44-151]() is crucial for presenting agent actions in a concise and understandable manner within the history. It intelligently parses action dictionaries, handling various action types and their arguments to generate descriptive phrases. For example, it can distinguish between single taps, double taps, long presses, and directional swipes, and format input text actions with their target labels.

The `_target_label` helper function [artemis/utils/task_tree.py:35-42]() extracts the target label for an action, prioritizing observed text over self-described target descriptions, and marking self-described targets with `(self-described)`. This helps in understanding whether the agent interacted with an element based on its visible text or its internal description.

Sources:
* [artemis/utils/task_tree.py:44-151]()
* [artemis/utils/task_tree.py:35-42]()

## Plan Grammar

The `artemis.utils.plan_grammar` module defines the "machine channel" grammar for `task_plan.md` files. This grammar allows the Artemis harness to deterministically interpret and act upon the plan, while the "semantic channel" (free text) is interpreted by LLM agents [artemis/utils/plan_grammar.py:15-31]().

### Core Components

The plan grammar revolves around checkbox lines, which represent subgoals or tasks. Each `PlanItem` [artemis/utils/plan_grammar.py:81-116]() has:

*   `indent`: Its indentation level, indicating hierarchy.
*   `status`: A single character representing its state (` `, `/`, `x`, `!`) [artemis/utils/plan_grammar.py:42-46]().
*   `text`: The descriptive text of the subgoal.
*   `line_no`: The original line number.

Key regular expressions define the structure:

*   `CHECKBOX_LINE_RE` [artemis/utils/plan_grammar.py:51-53]() matches standard checkbox lines.
*   `CHECK_LINE_RE` [artemis/utils/plan_grammar.py:61-63]() matches `verify:` and `assert:` lines, which are used for checkpoint verification.
*   `FINDING_LINE_RE` [artemis/utils/plan_grammar.py:72-72]() matches system-authored finding lines, which are not read back by the harness.

### Check Items

`CheckItem`s [artemis/utils/plan_grammar.py:119-137]() represent verification or assertion points within the plan:

*   `kind`: Either `verify` (triggers repair on failure) or `assert` (records failure as a test result).
*   `when`: Specifies when the check should occur (`on_complete` for subgoal completion, `at_end` for task exit).
*   `text`: The description of the check.
*   `parent_key`: The hash of the parent subgoal, if applicable.

### Plan Snapshot

The `parse_plan` function [artemis/utils/plan_grammar.py:309-310]() generates a `PlanSnapshot` [artemis/utils/plan_grammar.py:140-144](), which is a read-only view of the plan. This snapshot is used by the harness for deterministic decisions, such as termination, loop protection, and validation triggers.

The `validate_plan_format` function [artemis/agents/planner/planner.py:60-82]() ensures that a freshly written plan adheres to the machine-channel grammar, preventing agents from generating malformed plans.

The `render_plan_grammar_spec` function [artemis/utils/plan_grammar.py:490-491]() generates a description of the plan grammar that is injected into agent prompts, ensuring consistency between what the code enforces and what the agents are taught.

**Plan Grammar Flow**
```mermaid
graph TD
    A[task_plan.md] --> B{parse_plan};
    B -- "Lines" --> C[CHECKBOX_LINE_RE];
    B -- "Lines" --> D[CHECK_LINE_RE];
    B -- "Lines" --> E[FINDING_LINE_RE];
    C -- "Matches" --> F[PlanItem];
    D -- "Matches" --> G[CheckItem];
    F --> H[PlanSnapshot];
    G --> H;
    H -- "Read-only view" --> I[Harness Code];
    I -- "Deterministic Decisions" --> J[Execution Pipeline];
    K[PlannerNode] -- "Generates/Modifies task_plan.md" --> A;
    K -- "Calls validate_plan_format" --> L{Plan Format Valid?};
    L -- No --> M[Reject Plan Change];
    L -- Yes --> A;
    N[render_plan_grammar_spec] --> O[Agent Prompts];
    O --> K;

    subgraph "Plan Parsing"
        B
        C
        D
        E
        F
        G
        H
    end

    subgraph "Plan Validation"
        L
        M
    end

    subgraph "Agent Interaction"
        K
        N
        O
    end
```
Sources:
* [artemis/utils/plan_grammar.py:15-31]()
* [artemis/utils/plan_grammar.py:81-116]()
* [artemis/utils/plan_grammar.py:42-46]()
* [artemis/utils/plan_grammar.py:51-53]()
* [artemis/utils/plan_grammar.py:61-63]()
* [artemis/utils/plan_grammar.py:72-72]()
* [artemis/utils/plan_grammar.py:119-137]()
* [artemis/utils/plan_grammar.py:309-310]()
* [artemis/utils/plan_grammar.py:140-144]()
* [artemis/agents/planner/planner.py:60-82]()
* [artemis/utils/plan_grammar.py:490-491]()

---

# Page: Agent System (Pro Mode Graph)

# Agent System (Pro Mode Graph)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/agents/operator/operator.json](artemis/agents/operator/operator.json)
- [artemis/agents/operator/operator.py](artemis/agents/operator/operator.py)
- [artemis/agents/operator/prompts.py](artemis/agents/operator/prompts.py)
- [artemis/agents/planner/planner.py](artemis/agents/planner/planner.py)
- [artemis/config/__init__.py](artemis/config/__init__.py)
- [artemis/config/agent.py](artemis/config/agent.py)
- [artemis/graph/graph.py](artemis/graph/graph.py)
- [artemis/utils/task_tree.py](artemis/utils/task_tree.py)
- [config/artemis.jsonc](config/artemis.jsonc)
- [tests/unit/agents/test_operator.py](tests/unit/agents/test_operator.py)
- [tests/unit/agents/test_operator_transcript.py](tests/unit/agents/test_operator_transcript.py)
- [tests/unit/agents/test_outputter.py](tests/unit/agents/test_outputter.py)
- [tests/unit/test_config_package.py](tests/unit/test_config_package.py)
- [tests/unit/test_unified_controller_video.py](tests/unit/test_unified_controller_video.py)
- [tests/unit/utils/test_task_tree.py](tests/unit/utils/test_task_tree.py)

</details>



The **Pro Mode** in Artemis is a multi-agent orchestration system built on **LangGraph**. Unlike the reactive Flash Mode, Pro Mode employs a stateful graph that enables long-horizon task completion through goal decomposition, visual verification, and specialized sub-agent collaboration.

## Overview of the Pro Graph

The Pro graph manages complex tasks by separating high-level planning from low-level device interaction. It maintains a persistent `State` object [artemis/graph/state.py:1]() that tracks the execution history, task plan, and current device observations.

### System Architecture: Natural Language to Code Entities

The following diagram illustrates how high-level agent roles map to specific classes and nodes within the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space (Agent Roles)"
        Planner["'The Architect' (Planner)"]
        Operator["'The Executor' (Operator)"]
        Validator["'The Gatekeeper' (Validator)"]
        Specialists["'The Experts' (Sub-agents)"]
    end

    subgraph "Code Entity Space (System Implementation)"
        PlannerNode["PlannerNode [artemis/agents/planner/planner.py]"]
        OperatorNode["OperatorNode [artemis/agents/operator/operator.py]"]
        ValidatorNode["ValidatorNode [artemis/agents/validator/validator.py]"]
        SubAgents["Explorer, VideoAnalyzer, Diagnoser [artemis/agents/specialists/]"]
    end

    Planner -.-> PlannerNode
    Operator -.-> OperatorNode
    Validator -.-> ValidatorNode
    Specialists -.-> SubAgents
```
**Sources:** [artemis/agents/planner/planner.py:22-25](), [artemis/agents/operator/operator.py:99-105](), [artemis/agents/validator/validator.py:20-22]()

## Core Graph Nodes

The Pro graph is composed of several primary nodes that collaborate in a cyclic loop to drive the device toward a goal.

### 1. Planner & Operator Nodes
The **PlannerNode** is responsible for macro-level strategy. It decomposes the user's goal into a structured `task_plan.md` and validates milestones as they are completed. The **OperatorNode** acts as the primary executor, perceiving the screen via screenshots and UI XML to select the next physical action (tap, swipe, etc.) or call a specialist sub-agent.
*   For details, see [Planner & Operator Nodes](#3.1).

### 2. Validator, Checker & Safety Net
Before any action is sent to the device, the **ValidatorNode** performs a pre-action check to ensure the tool call is syntactically correct and safe. The **Checker** runs asynchronously to verify subgoal completion using visual and temporal data, while the **Safety Net** monitors for system dialogs or app crashes that require recovery.
*   For details, see [Validator, Checker & Safety Net](#3.2).

### 3. Specialist Sub-Agents
The Operator can delegate specific complex tasks to sub-agents. For example, the `Explorer` handles visual grounding (finding coordinates), while the `VideoAnalyzer` performs temporal analysis of screen recordings to detect transient UI elements that a single screenshot might miss.
*   For details, see [Specialist Sub-Agents](#3.3).

## Collaboration Flow

The graph follows a structured lifecycle for every "turn" in the execution. The `artemis.graph.graph.py` file defines the LangGraph state machine, including the `execution_check_node` [artemis/graph/graph.py:125-126]() which records each step in the `DataEngine` [artemis/graph/graph.py:158-174](). The `OperatorNode` [artemis/agents/operator/operator.py:106]() is central to this loop, building prompts and invoking LLMs to decide on actions.

```mermaid
graph TD
    subgraph "LangGraph State Machine (artemis/graph/graph.py)"
        Start[START] --> PerceptionNode
        PerceptionNode --> OperatorNode
        OperatorNode --> ToolInvocationRouter
        ToolInvocationRouter -- "Tool Call" --> ToolExecutionNode
        ToolExecutionNode --> ExecutionCheckNode
        ExecutionCheckNode --> PlannerNode
        PlannerNode --> EndRouter
        EndRouter -- "Continue" --> PerceptionNode
        EndRouter -- "Finish" --> END[END]
    end

    subgraph "Key Nodes and Their Roles"
        PerceptionNode["PerceptionNode (perception_node)"]
        OperatorNode["OperatorNode (artemis/agents/operator/operator.py)"]
        ToolInvocationRouter["ToolInvocationRouter (decides which tool to call)"]
        ToolExecutionNode["ToolExecutionNode (invokes selected tool)"]
        ExecutionCheckNode["ExecutionCheckNode (execution_check_node)"]
        PlannerNode["PlannerNode (artemis/agents/planner/planner.py)"]
        EndRouter["EndRouter (decides to continue or end)"]
    end

    PerceptionNode -- "Screen Data" --> OperatorNode
    OperatorNode -- "Action/Tool Call" --> ToolInvocationRouter
    ToolExecutionNode -- "Tool Result" --> ExecutionCheckNode
    ExecutionCheckNode -- "Step Recorded" --> PlannerNode
    PlannerNode -- "Updated Plan" --> EndRouter

    style Start fill:#f9f,stroke:#333,stroke-width:2px
    style END fill:#f9f,stroke:#333,stroke-width:2px
```
**Sources:** [artemis/graph/graph.py:26-27](), [artemis/graph/graph.py:62](), [artemis/graph/graph.py:125-126](), [artemis/agents/operator/operator.py:106](), [artemis/agents/planner/planner.py:22]()

## Comparison: Pro vs. Flash Mode

While Pro mode uses a full graph for reasoning, Artemis also supports a **Flash Mode** (`ReactiveRunner`) for simpler, faster tasks. The `artemis.config.agent.py` file defines the configurations for both profiles, including `ProProfileConfig` and `FlashProfileConfig` [artemis/config/agent.py:32-33]().

| Feature | Pro Mode (GraphRunner) | Flash Mode (ReactiveRunner) |
| :--- | :--- | :--- |
| **Architecture** | LangGraph State Machine | Reactive Loop |
| **Planning** | Explicit `task_plan.md` | Inline milestones |
| **Verification** | Async `Checker` + `VideoAnalyzer` | Visual Step Summarizer |
| **Recovery** | `FailureAnalyzer` + `SafetyNet` | Basic retries |
| **Speed** | Slower (High reasoning) | Faster (Low latency) |

*   For details on the reactive implementation, see [Flash Mode (ReactiveRunner)](#3.4).

**Sources:** [artemis/config/agent.py:32-33](), [artemis/config/artemis.jsonc:133-152]()

---

# Page: Planner & Operator Nodes

# Planner & Operator Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/agents/operator/operator.json](artemis/agents/operator/operator.json)
- [artemis/agents/operator/operator.py](artemis/agents/operator/operator.py)
- [artemis/agents/operator/prompts.py](artemis/agents/operator/prompts.py)
- [artemis/agents/planner/planner.py](artemis/agents/planner/planner.py)
- [artemis/config/__init__.py](artemis/config/__init__.py)
- [artemis/config/agent.py](artemis/config/agent.py)
- [artemis/graph/graph.py](artemis/graph/graph.py)
- [artemis/utils/task_tree.py](artemis/utils/task_tree.py)
- [config/artemis.jsonc](config/artemis.jsonc)
- [tests/unit/agents/test_operator.py](tests/unit/agents/test_operator.py)
- [tests/unit/agents/test_operator_plan_ledger.py](tests/unit/agents/test_operator_plan_ledger.py)
- [tests/unit/agents/test_operator_prompts.py](tests/unit/agents/test_operator_prompts.py)
- [tests/unit/agents/test_operator_transcript.py](tests/unit/agents/test_operator_transcript.py)
- [tests/unit/agents/test_outputter.py](tests/unit/agents/test_outputter.py)
- [tests/unit/test_config_package.py](tests/unit/test_config_package.py)
- [tests/unit/test_unified_controller_video.py](tests/unit/test_unified_controller_video.py)
- [tests/unit/utils/test_task_tree.py](tests/unit/utils/test_task_tree.py)

</details>



The **PlannerNode** and **OperatorNode** are the primary decision-making components of the Artemis Pro Mode graph. While the Planner focuses on high-level goal decomposition and milestone management, the Operator handles real-time perception and physical interaction with the Android device.

## PlannerNode

The `PlannerNode` is responsible for long-horizon task management. It decomposes the user's natural language goal into a structured plan, validates progress against milestones, and ensures the agent does not drift from its primary objective.

### Implementation Details
The Planner manages a `task_plan.md` file within the session directory, which serves as the "source of truth" for the agent's current progress [artemis/agents/planner/planner.py:159-160](). It uses an asynchronous validation mechanism to verify if milestones have been reached without blocking the main execution loop [artemis/agents/planner/planner.py:148-155]().

### Key Functions
*   **Plan Decomposition**: Breaks down complex goals into discrete, verifiable milestones.
*   **Milestone Validation**: Periodically checks the execution history and current screen state to mark milestones as `completed` or `failed`.
*   **Mutation Guards**: Prevents the agent from entering infinite loops by monitoring sub-agent call frequency [artemis/graph/graph.py:19-20]().

### Data Flow: Planning to Execution
The following diagram illustrates how the Planner's high-level strategy is translated into the Operator's execution context.

**Planner to Operator Coordination**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserGoal["User Goal (e.g., 'Order a latte')"]
        TaskPlan["task_plan.md (Milestones)"]
    end

    subgraph "Code Entity Space"
        Planner["PlannerNode (artemis/agents/planner/planner.py)"]
        StateObj["State (artemis/graph/state.py)"]
        Operator["OperatorNode (artemis/agents/operator/operator.py)"]
        DataEngine["DataEngine (artemis/data_engine/data_engine.py)"]
    end

    UserGoal --> Planner
    Planner -->|Decompose| TaskPlan
    TaskPlan -->|Stored via| DataEngine
    DataEngine -->|Load Plan| StateObj
    StateObj -->|Context for Action| Operator
    Operator -->|Step Result| DataEngine
    DataEngine -->|History| Planner
    Planner -->|Update Milestone| TaskPlan
```
Sources: [artemis/agents/planner/planner.py:1-457](), [artemis/agents/operator/operator.py:1-1398](), [artemis/graph/state.py:1-50](), [artemis/context.py:1-40]()

---

## OperatorNode

The `OperatorNode` is the "brain" of the active turn. It perceives the current screen (via screenshots and XML hierarchies) and selects the most appropriate tool to move the task forward [artemis/agents/operator/operator.py:137-143]().

### Prompt Building & Assembly
The Operator uses a sophisticated `PromptBuilder` that dynamically assembles instructions based on tool availability. This ensures the LLM never sees instructions for tools that are not supported by the current device actuator [artemis/agents/operator/prompts.py:117-144]().

*   **System Message**: Assembled using `apply_operator_prompt_contract`, which gates instruction segments based on the `available_tools` set [artemis/agents/operator/prompts.py:117-144]().
*   **Human Message**: Contains the `goal`, `active_subgoal`, `current_turn`, and a truncated `history` [artemis/agents/operator/prompts.py:147-175]().

### Tool Classification
The Operator distinguishes between two types of tools to prevent race conditions and invalid states:
1.  **Pre-Decision Exploratory Tools**: Used for gathering information (e.g., `ask_explorer`, `ask_diagnoser`, `run_adb_command`) [artemis/agents/operator/operator.py:60-72]().
2.  **Turn-Ending Actions**: Physical interactions that change the device state (e.g., `click`, `swipe`, `input_text`) [artemis/agents/operator/prompts.py:83-91]().

### Perception & Action Loop
The Operator follows a strict cognitive protocol: **Observation -> Reasoning -> Execution**. It is prohibited from invoking tools silently; it must first output natural language reasoning [artemis/agents/operator/prompts.py:147-175]().

**Operator Perception-Action Pipeline**
```mermaid
graph LR
    subgraph "Perception (Code Entities)"
        SD[("ScreenData (XML/PNG)")]
        PB["PromptBuilder (artemis/agents/operator/prompts.py)"]
        AC["ArtemisContext (artemis/context.py)"]
    end

    subgraph "Reasoning (LLM)"
        MR["ModelRouter (artemis/config/llm.py)"]
    end

    subgraph "Action (Code Entities)"
        AS["ActionSession (artemis/mcp/action_server.py)"]
        Actuator["AdbActuator / UnifiedMobileController (artemis/controllers/unified_controller.py)"]
    end

    SD --> PB
    AC --> PB
    PB -->|System/Human Messages| MR
    MR -->|Tool Call| AS
    AS -->|Execute| Actuator
    Actuator -->|Result| SD
```
Sources: [artemis/agents/operator/operator.py:106-114](), [artemis/agents/operator/prompts.py:147-175](), [artemis/context.py:1-40](), [artemis/config/llm.py:1-114]()

---

## Safety & Loop Detection

To ensure robustness, the Operator implements several guards:

| Guard Type | Implementation | Purpose |
| :--- | :--- | :--- |
| **Infinite Loop Detection** | `_check_infinite_loop` (implicitly via `unwritten_action_streak`) | Detects and mitigates repetitive, non-progressing actions. The `unwritten_action_streak` function in `artemis/agents/operator/prompts.py` helps identify if the agent is stuck in a loop of actions without generating new reasoning. [artemis/agents/operator/prompts.py:90]() |
| **Tool Calling Iron Rule** | `_tool_calling_rule` | Prevents mixing Turn-Ending actions with exploratory tools in a single turn [artemis/agents/operator/prompts.py:139-149](). |
| **Stagnation Prevention** | Prompt-level logic | Instructs the agent to pivot if the screen does not change after two identical actions [artemis/agents/operator/prompts.py:147-175](). |
| **Actuator Capabilities** | `_available_device_actions` | Queries the `actuator.capabilities()` to filter available tools dynamically [artemis/agents/operator/operator.py:162-180](). |

### Async Planner Validation
The `ArtemisContext` maintains a `planner_task` [artemis/context.py:164](). This allows the Planner to analyze long-term progress in the background while the Operator continues to interact with the UI. If the Planner detects a milestone failure or a deviation from the goal, it can inject instructions or trigger a re-plan via the shared `State`. The `run_async_planner_validation` function is responsible for this background check, providing advisory feedback to the Operator if concerns are found [artemis/agents/planner/planner.py:148-155](). This validation can be enabled or disabled via the `PlannerValidationConfig` [artemis/config/agent.py:140-153]().

Sources: [artemis/context.py:1-40](), [artemis/agents/operator/prompts.py:90](), [artemis/agents/operator/prompts.py:139-149](), [artemis/agents/operator/prompts.py:147-175](), [artemis/agents/operator/operator.py:162-180](), [artemis/agents/planner/planner.py:148-155](), [artemis/config/agent.py:140-153]()

---

# Page: Validator, Checker & Safety Net

# Validator, Checker & Safety Net

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/agents/checker/checker.py](artemis/agents/checker/checker.py)
- [artemis/agents/validator/action_execution.py](artemis/agents/validator/action_execution.py)
- [artemis/agents/validator/execution_loop.py](artemis/agents/validator/execution_loop.py)
- [artemis/agents/validator/pixel_safety_net.md](artemis/agents/validator/pixel_safety_net.md)
- [artemis/agents/validator/precondition_pixel.py](artemis/agents/validator/precondition_pixel.py)
- [artemis/agents/validator/precondition_xml.py](artemis/agents/validator/precondition_xml.py)
- [artemis/agents/validator/validator.py](artemis/agents/validator/validator.py)
- [artemis/graph/checkpoints.py](artemis/graph/checkpoints.py)
- [tests/unit/agents/test_planner_node.py](tests/unit/agents/test_planner_node.py)
- [tests/unit/agents/test_precondition_pixel_target.py](tests/unit/agents/test_precondition_pixel_target.py)
- [tests/unit/agents/test_validator.py](tests/unit/agents/test_validator.py)
- [tests/unit/graph/test_checkpoints.py](tests/unit/graph/test_checkpoints.py)

</details>



This page documents the verification and execution layer of the Artemis Pro graph. It covers the **ValidatorNode**, which executes and verifies actions; the **FailureAnalyzer**, which performs autonomous self-healing; and the **SafetyNet** mechanisms that handle unexpected system dialogs and UI state drifts.

## Overview of the Validation Layer

The validation layer bridges the gap between the Operator's high-level decisions and the physical execution on the Android device. It ensures that every action taken results in the expected UI transition and provides a recovery loop when actions fail or the UI becomes unresponsive.

### Logic Flow and Code Mapping
The following diagram maps the conceptual validation flow to the specific classes and functions in the codebase.

**Diagram: Validation & Recovery Logic**
```mermaid
graph TD
    subgraph "Natural Language Space (Intent)"
        Decision["'Tap the Login Button'"]
    end

    subgraph "Code Entity Space (Execution & Validation)"
        VN["ValidatorNode (artemis/agents/validator/validator.py)"]
        AS["ActionSession (artemis/mcp/action_session.py)"]
        EL["execution_loop.run_validation_loop (artemis/agents/validator/execution_loop.py)"]
        AE["action_execution.exec_action (artemis/agents/validator/action_execution.py)"]
        PX["precondition_xml.validate_action_precondition (artemis/agents/validator/precondition_xml.py)"]
        PP["precondition_pixel.validate_action_precondition_pixel (artemis/agents/validator/precondition_pixel.py)"]
        FA["FailureAnalyzer (artemis/agents/validator/failure_analyzer.py)"]
        
        VN -- "1. Call _execute_validation_loop" --> EL
        EL -- "2. Parse Decisions" --> AE
        EL -- "3. Run Precondition Gate" --> PX
        PX -- "XML Bypass/Failure" --> PP
        EL -- "4. Execute Action" --> AE
        AE -- "5. Call Tool" --> AS
        AS -- "6. Execute Device Command" --> AE
        EL -- "7. Action Failed" --> FA
        FA -- "8. Open Incident" --> EL
    end

    Decision -.-> VN
```
Sources: [artemis/agents/validator/validator.py:107-107](), [artemis/agents/validator/execution_loop.py:170-178](), [artemis/agents/validator/action_execution.py:35-43](), [artemis/agents/validator/action_execution.py:67-98](), [artemis/agents/validator/precondition_xml.py:55-93](), [artemis/agents/validator/precondition_pixel.py:200-200]()

---

## ValidatorNode

The `ValidatorNode` is the primary execution engine for the Pro graph. Despite its name, it is responsible for the full lifecycle of a single action step.

### Key Responsibilities
1.  **Decision Parsing**: Converts the Operator's structured JSON strings into executable action items using `action_execution.parse_decisions` [artemis/agents/validator/validator.py:91-92]().
2.  **Action Execution**: Dispatches actions to the device via the `ActionSession` using `action_execution.exec_action` [artemis/agents/validator/validator.py:149-152]().
3.  **Pre-action Validation (Safety Net)**: Ensures the target is still present and valid before execution, delegating to `precondition_xml` and `precondition_pixel` [artemis/agents/validator/validator.py:154-160]().
4.  **Failure Handling**: Orchestrates the response to execution failures, including opening incidents for the Operator to resolve [artemis/agents/validator/execution_loop.py:28-32]().

The `ValidatorNode` itself acts as a facade, delegating core responsibilities to specialized modules like `action_execution`, `execution_loop`, `precondition_xml`, and `precondition_pixel` [artemis/agents/validator/validator.py:17-25](). The main entry point is its `__call__` method, which wraps the `execution_loop.run_validation_loop` [artemis/agents/validator/validator.py:105-107]().

### Action Execution Flow
The `_execute_validation_loop` function in `execution_loop.py` orchestrates the action execution. It distinguishes between "vetted single actions" and "fast-action bursts" [artemis/agents/validator/execution_loop.py:17-27]().

**Diagram: ValidatorNode Internal Flow**
```mermaid
graph TD
    VN["ValidatorNode.__call__"] --> EL["execution_loop.run_validation_loop"]
    EL --> Parse["action_execution.parse_decisions"]
    Parse --> Decisions{Decisions parsed?}
    Decisions -- "No / Error" --> ReportFailure["Report Failure"]
    Decisions -- "Yes" --> ActionCount{Number of Actions?}

    ActionCount -- "Single Action" --> VettedFlow["Vetted Single Action Flow"]
    ActionCount -- "Multiple Actions (Burst)" --> BurstFlow["Fast-Action Burst Flow"]

    subgraph "Vetted Single Action Flow"
        VettedFlow --> InitialScreenshot["action_execution.read_initial_screenshot"]
        InitialScreenshot --> PreconditionGate["_run_precondition_gate"]
        PreconditionGate --> XMLPrecondition["precondition_xml.validate_action_precondition"]
        XMLPrecondition -- "XML Bypassed/Failed" --> PixelPrecondition["precondition_pixel.validate_action_precondition_pixel"]
        PixelPrecondition -- "Passed" --> AttemptExecution["_attempt_local_execution"]
        PixelPrecondition -- "Failed" --> OpenSafetyNetIncident["Open SafetyNet Incident"]
        XMLPrecondition -- "Passed" --> AttemptExecution
        AttemptExecution --> ExecAction["action_execution.exec_action"]
        ExecAction --> ActionSession["ActionSession.call"]
        ActionSession --> ActionOutcome{Action Success?}
        ActionOutcome -- "Success" --> CapturePostScreenshot["_capture_live_screenshot"]
        ActionOutcome -- "Failure" --> OpenExecIncident["Open Execution Incident"]
        CapturePostScreenshot --> ELReturn["Return Result"]
    end

    subgraph "Fast-Action Burst Flow"
        BurstFlow --> BurstExecLoop["Loop through actions"]
        BurstExecLoop --> ExecAction
        ExecAction --> ActionSession
        ActionSession --> BurstActionOutcome{Action Success?}
        BurstActionOutcome -- "Success" --> NextAction["Continue to next action"]
        BurstActionOutcome -- "Failure" --> AbortBurst["Abort Burst, Open Incident"]
        AbortBurst --> ELReturn
    end
```
Sources: [artemis/agents/validator/validator.py:105-107](), [artemis/agents/validator/execution_loop.py:17-27](), [artemis/agents/validator/execution_loop.py:170-178](), [artemis/agents/validator/execution_loop.py:77-97](), [artemis/agents/validator/execution_loop.py:130-158](), [artemis/agents/validator/action_execution.py:35-43](), [artemis/agents/validator/action_execution.py:46-64](), [artemis/agents/validator/action_execution.py:67-98](), [artemis/agents/validator/precondition_xml.py:55-93](), [artemis/agents/validator/precondition_pixel.py:200-200]()

---

## Checker

The `Checker` is an independent, zero-side-effect verdict agent responsible for verifying subgoals and the overall task completion. It operates in two main modes:
*   **Checkpoint Checks**: Audits a completed subgoal's `on_complete` check items against evidence anchored at completion time. It deliberately has no live-screen access [artemis/agents/checker/checker.py:19-23]().
*   **Final Checks**: Audits the user's original goal and all declared check items at task exit, with the final screen state available [artemis/agents/checker/checker.py:24-26]().

The `Checker` only reads from step history, notes, and an enumerated table of read-only device probes. It performs no device actions, note writes, or sub-agent calls [artemis/agents/checker/checker.py:28-29]().

### Check Items and Verdicts
The `Checker` processes `CheckItem` objects, which can be of `verify` or `assert` kind [artemis/graph/checkpoints.py:49-50](). It produces `CheckVerdict` objects, which include the item text, kind, status (`passed`, `failed`, `inconclusive`), evidence, and a suggestion for failed `verify` items [artemis/agents/checker/checker.py:79-97]().

The `verdicts_allow_release` function determines if the task can be released based on the verdicts: all `verify` verdicts must be `passed` or `inconclusive`. `assert` failures never block release [artemis/agents/checker/checker.py:110-118]().

### Read-Only Device Probes
The `Checker` uses a set of predefined, safe device probes to gather evidence. These probes are strictly read-only and have regex-validated parameters to prevent arbitrary command injection [artemis/agents/checker/checker.py:121-175](). Examples include:
*   `alarms`: `dumpsys alarm`
*   `battery`: `dumpsys battery`
*   `foreground`: `dumpsys activity activities`
*   `setting`: `settings get <namespace> <key>`
*   `content`: `content query --uri <uri>`

### OCR & XML Fusion in Checker
For final checks, the `Checker` can leverage `fuse_ocr_with_xml` to get a comprehensive view of the screen state. This combines the structured UI hierarchy with text extracted via OCR, providing a more robust basis for verification, especially for elements that might not be fully described in the XML [artemis/agents/checker/checker.py:63-68]().

**Diagram: Checker Data Flow**
```mermaid
graph TD
    subgraph "Input"
        State["LangGraph State"]
        Plan["task_plan.md (Check Items)"]
        History["Step History"]
        Notes["Notes"]
    end

    subgraph "Checker Agent (artemis/agents/checker/checker.py)"
        Checker["Checker (run_checkpoint_check / run_final_check)"]
        ProbeTools["Read-Only Device Probes"]
        HistoryTools["History Tools"]
        NoteTools["Read Note Tool"]
        OCRXMLFusion["fuse_ocr_with_xml"]
        LLM["LLM (for verdict generation)"]
    end

    subgraph "Output"
        CheckReport["CheckReport (Verdicts)"]
        Ledger["check_ledger.jsonl"]
        RunOutcome["run_outcome.json"]
    end

    State --> Checker
    Plan --> Checker
    History --> Checker
    Notes --> Checker

    Checker --> ProbeTools
    Checker --> HistoryTools
    Checker --> NoteTools
    Checker --> OCRXMLFusion
    Checker --> LLM

    ProbeTools --> Device["Android Device (read-only)"]
    HistoryTools --> History
    NoteTools --> Notes
    OCRXMLFusion --> Device

    LLM --> CheckReport
    CheckReport --> Ledger
    CheckReport --> RunOutcome
```
Sources: [artemis/agents/checker/checker.py:19-26](), [artemis/agents/checker/checker.py:28-29](), [artemis/agents/checker/checker.py:79-97](), [artemis/agents/checker/checker.py:110-118](), [artemis/agents/checker/checker.py:121-175](), [artemis/agents/checker/checker.py:63-68](), [artemis/graph/checkpoints.py:49-50]()

---

## SafetyNet & Pre-Touch Pixel Guard

Artemis implements several "Safety Net" features to ensure the agent doesn't get stuck in infinite loops or system-level traps. These mechanisms are primarily integrated into the `ValidatorNode`'s pre-execution checks.

### Pre-Touch Pixel Guard
The `precondition_pixel` module implements a pixel-level safety net. Before an action is executed, it compares a cropped image of the target area from the decision-time screenshot (`Image 1`) with a fresh live screenshot (`Image 2`). An LLM (VLM) is used to determine if the intended target is still present, visible, and interactive [artemis/agents/validator/precondition_pixel.py:15-21]().

The VLM is given a detailed description of the target, categorized by its provenance:
*   `Kind: specific UI control`: Target has a label, resource ID, class, or bounds [artemis/agents/validator/precondition_pixel.py:83-94]().
*   `Kind: described target`: Operator provided a description for a coordinate-only target [artemis/agents/validator/precondition_pixel.py:96-97]().
*   `Kind: coordinates only`: No target metadata, only coordinates [artemis/agents/validator/precondition_pixel.py:99-102]().

The VLM then applies specific rules based on the target kind to decide if the action can proceed [artemis/agents/validator/pixel_safety_net.md:6-11]().

### System Dialog Auto-Recovery
While not explicitly detailed in the provided files, the `FailureAnalyzer` is designed to handle various incident types, including those that might arise from unexpected system dialogs or UI states. The `ValidationErrorCategory` enum includes `XML_BYPASSED` and `PIXEL_BYPASSED`, which can indicate situations where the UI hierarchy or visual state is not as expected, potentially due to system overlays [artemis/agents/validator/categories.py](). The `FailureAnalyzer` can then use its tools, such as `ASK_EXPLORER_TOOL`, to diagnose and potentially recover from such situations.

### OCR & XML Fusion
The `fuse_ocr_with_xml` utility is crucial for robust UI understanding. It combines the structured data from the UI hierarchy (XML) with the visual text extracted via OCR. This fusion provides a more complete and accurate representation of the screen, which is then used by agents like the `Checker` and potentially by the `FailureAnalyzer` for better context during recovery [artemis/utils/ocr_xml_fusion.py:68-68]().

**Diagram: Pre-Touch Pixel Guard Flow**
```mermaid
graph TD
    OperatorDecision["Operator Decision (Action + Target)"] --> ValidatorNode["ValidatorNode"]
    ValidatorNode --> PreconditionGate["_run_precondition_gate (execution_loop.py)"]

    PreconditionGate -- "Action is pixel-validated" --> PixelValidation["precondition_pixel.validate_action_precondition_pixel"]

    PixelValidation --> GetLLM["_init_llm_and_prompt (precondition_pixel.py)"]
    PixelValidation --> BuildMessages["_build_messages (precondition_pixel.py)"]

    BuildMessages --> DescribeTarget["_describe_target (precondition_pixel.py)"]
    BuildMessages --> OrigCrop["Crop Original Screenshot (Image 1)"]
    BuildMessages --> LiveCrop["Crop Live Screenshot (Image 2)"]

    DescribeTarget --> TargetKind{Target Kind?}
    TargetKind -- "Specific UI Control" --> Rule1["Rule 1: Exact control visible?"]
    TargetKind -- "Described Target" --> Rule2["Rule 2: Operator's belief vs. Image 1"]
    TargetKind -- "Coordinates Only" --> Rule3["Rule 3: Image 1 shows control or surface?"]

    Rule1 & Rule2 & Rule3 --> VLM["VLM (pixel_safety_net.md)"]
    VLM --> Verdict{is_present: boolean, confidence: float}

    Verdict -- "is_present: true" --> ActionProceeds["Action Proceeds"]
    Verdict -- "is_present: false" --> OpenSafetyNetIncident["Open SafetyNet Incident"]

    PreconditionGate -- "Action is XML-validated" --> XMLValidation["precondition_xml.validate_action_precondition"]
    XMLValidation -- "XML Bypassed" --> PixelValidation
    XMLValidation -- "XML Passed" --> ActionProceeds
    XMLValidation -- "XML Failed" --> PixelValidation
```
Sources: [artemis/agents/validator/precondition_pixel.py:15-21](), [artemis/agents/validator/precondition_pixel.py:57-66](), [artemis/agents/validator/precondition_pixel.py:69-103](), [artemis/agents/validator/precondition_pixel.py:106-148](), [artemis/agents/validator/pixel_safety_net.md:6-11](), [artemis/agents/validator/execution_loop.py:77-97](), [artemis/agents/validator/precondition_xml.py:55-93]()

---

## Implementation Details

### Validator Polling Logic
The `_attempt_local_execution` function in `execution_loop.py` handles the execution of a single action with a short retry loop. It calls `node._exec_action` (which delegates to `action_execution.exec_action`) and logs attempts [artemis/agents/validator/execution_loop.py:130-158]().

### Failure Analysis Tools
The `FailureAnalyzer` uses a multi-model approach to repair incidents. It has access to a specialized toolset, including `ASK_EXPLORER_TOOL` for visual grounding and `CLICK_SEQUENCE_TOOL` for bypassing UI issues [artemis/agents/validator/tool_declarations.py:37-38](). The `FailureAnalyzer`'s `__call__` method orchestrates the repair process, attempting to resolve the incident and return a `repair` action [artemis/agents/validator/failure_analyzer.py:225-230]().

### XML Precondition Logic
The `precondition_xml.validate_action_precondition` function attempts to fetch the live UI hierarchy and compare the target element's properties (text, resource ID, class, bounds) with the original decision. It includes logic for coordinate self-healing for small drifts and categorizes failures [artemis/agents/validator/precondition_xml.py:55-93](). If the XML hierarchy fetch times out or is invalid, it explicitly falls back to pixel-based validation [artemis/agents/validator/precondition_xml.py:126-144]().

Sources: [artemis/agents/validator/execution_loop.py:130-158](), [artemis/agents/validator/failure_analyzer.py:225-230](), [artemis/agents/validator/tool_declarations.py:37-38](), [artemis/agents/validator/precondition_xml.py:55-93](), [artemis/agents/validator/precondition_xml.py:126-144]()

---

# Page: Specialist Sub-Agents

# Specialist Sub-Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/agents/explorer/explorer.py](artemis/agents/explorer/explorer.py)
- [artemis/agents/explorer/native_runner.py](artemis/agents/explorer/native_runner.py)
- [artemis/agents/explorer/perception_tools.py](artemis/agents/explorer/perception_tools.py)
- [artemis/agents/explorer/run_setup.py](artemis/agents/explorer/run_setup.py)
- [artemis/agents/explorer/tool_declarations.py](artemis/agents/explorer/tool_declarations.py)
- [artemis/agents/explorer/universal_runner.py](artemis/agents/explorer/universal_runner.py)
- [artemis/agents/hopper/hopper.md](artemis/agents/hopper/hopper.md)
- [artemis/agents/hopper/hopper.py](artemis/agents/hopper/hopper.py)
- [artemis/agents/log_analyzer/log_analyzer.py](artemis/agents/log_analyzer/log_analyzer.py)
- [artemis/agents/outputter/outputter.py](artemis/agents/outputter/outputter.py)
- [artemis/agents/video_analyzer/audio_native.py](artemis/agents/video_analyzer/audio_native.py)
- [artemis/agents/video_analyzer/chunk_conversation.py](artemis/agents/video_analyzer/chunk_conversation.py)
- [artemis/agents/video_analyzer/chunk_native.py](artemis/agents/video_analyzer/chunk_native.py)
- [artemis/agents/video_analyzer/gemini_files.py](artemis/agents/video_analyzer/gemini_files.py)
- [artemis/agents/video_analyzer/native_coordinator.py](artemis/agents/video_analyzer/native_coordinator.py)
- [artemis/agents/video_analyzer/universal_engine.py](artemis/agents/video_analyzer/universal_engine.py)
- [artemis/agents/video_analyzer/universal_tools.py](artemis/agents/video_analyzer/universal_tools.py)
- [artemis/agents/video_analyzer/video_analyzer.py](artemis/agents/video_analyzer/video_analyzer.py)
- [artemis/clients/adb_tunnel.py](artemis/clients/adb_tunnel.py)
- [artemis/controllers/device_controller.py](artemis/controllers/device_controller.py)
- [artemis/llm/reliability.py](artemis/llm/reliability.py)
- [tests/unit/agents/test_explorer.py](tests/unit/agents/test_explorer.py)
- [tests/unit/agents/test_explorer_universal.py](tests/unit/agents/test_explorer_universal.py)
- [tests/unit/agents/test_video_reliability.py](tests/unit/agents/test_video_reliability.py)
- [tests/unit/test_llm_reliability.py](tests/unit/test_llm_reliability.py)

</details>



Specialist sub-agents are specialized LLM-powered nodes or tools within the Pro mode LangGraph that perform high-precision tasks such as visual grounding, temporal video analysis, and diagnostic reasoning. Unlike the **Planner** or **Operator**, which manage high-level logic, these sub-agents are invoked as tools to provide the primary agents with specific, processed environmental data.

## Sub-Agent Orchestration

The `OperatorNode` [artemis/agents/operator/operator.py:99-106]() interacts with these specialists through a tool-calling protocol. To prevent recursion issues, the system implements an infinite loop detector that raises a `RuntimeError` if the same sub-agent is called three times consecutively [artemis/agents/operator/operator.py:141-153]().

### Sub-Agent Inventory
| Sub-Agent | Role | Key Function/Tool |
| :--- | :--- | :--- |
| **Explorer** | Visual grounding and coordinate resolution. | `ask_explorer` |
| **VideoAnalyzer** | Temporal analysis of recorded screen footage. | `video_analyzer` |
| **Summarizer** | Summarizes long-horizon history. | `summarize_history` |
| **Outputter** | Final task synthesis and artifact generation. | `outputter` |
| **Diagnoser** | Root cause analysis for UI stagnation or errors. | `ask_diagnoser` |
| **HistoryAnalyzer** | Analyzes past attempts to prevent repetition. | `search_history`, `replay_steps` |
| **Hopper** | Extracts specific data from unstructured text. | `hopper` |
| **ImageProcessor** | Performs pixel-level image transformations. | `ask_image_processor` |
| **LogAnalyzer** | Analyzes device logs for specific patterns or errors. | `read_logs`, `search_logs` |
| **ObjectDetector** | Locates elements, shapes, and more using a vision-language model. | `detect_objects` |

**Sources:** [artemis/agents/operator/operator.py:71-81](), [artemis/agents/operator/operator.py:141-153](), [artemis/agents/outputter/outputter.py:53-58](), [artemis/agents/hopper/hopper.py:59-65](), [artemis/agents/log_analyzer/log_analyzer.py:79-82](), [artemis/agents/explorer/tool_declarations.py:60-81]()

---

## Explorer (Visual Grounding)

The `Explorer` agent [artemis/agents/explorer/explorer.py:68-70]() is responsible for mapping natural language descriptions of UI elements to precise screen coordinates. It is used when the standard UI hierarchy (XML) is missing information or when the Operator needs to confirm the visual presence of an element. The `Explorer` can operate in two modes:
*   **Flash Mode**: A one-shot object detection without a reasoning loop, primarily using `_run_object_detection` [artemis/agents/explorer/run_setup.py:111-149]().
*   **Pro/Ultra Mode**: Involves a reasoning loop, either via a universal LangChain ChatModel (`_run_universal`) [artemis/agents/explorer/universal_runner.py:79-89]() or a native Gemini SDK (`_run_native`) [artemis/agents/explorer/native_runner.py:200-210]().

### Data Flow: Grounding Request
1.  **Operator** invokes `ask_explorer` with a description (e.g., "the small blue 'x' at the top right").
2.  **Explorer** receives the current screenshot and the description.
3.  **Explorer** returns normalized `[x, y]` coordinates in a `0-1000` scale [artemis/agents/explorer/geometry.py:37-40]().

### Key Components
*   `PerceptionToolsMixin`: Provides methods for perception tools like `exec_ask_perception_tool`, `exec_detect_objects`, `exec_get_ocr_list`, and `exec_inspect_region` [artemis/agents/explorer/perception_tools.py]().
*   `RunSetupMixin`: Handles initial setup, including image record resolution, screen dimensions, fused hierarchy, and in-memory screen index [artemis/agents/explorer/run_setup.py]().
*   `UniversalRunnerMixin`: Implements the LangChain-based reasoning loop for universal models [artemis/agents/explorer/universal_runner.py]().
*   `NativeRunnerMixin`: Implements the native Gemini SDK reasoning loop [artemis/agents/explorer/native_runner.py]().
*   `ScreenIndex`: A queryable snapshot of the screen, mapping labels to `ScreenElement` objects [artemis/agents/explorer/screen_index.py:30-30]().

**Sources:** [artemis/agents/operator/prompts.py:54-59](), [artemis/agents/explorer/explorer.py:68-70](), [artemis/agents/explorer/run_setup.py:111-149](), [artemis/agents/explorer/universal_runner.py:79-89](), [artemis/agents/explorer/native_runner.py:200-210](), [artemis/agents/explorer/geometry.py:37-40](), [artemis/agents/explorer/perception_tools.py](), [artemis/agents/explorer/run_setup.py](), [artemis/agents/explorer/universal_runner.py](), [artemis/agents/explorer/native_runner.py](), [artemis/agents/explorer/screen_index.py:30-30]()

---

## VideoAnalyzer (Temporal Analysis)

The `VideoAnalyzer` [artemis/agents/video_analyzer/video_analyzer.py:149-151]() provides the agent with "hindsight" by analyzing video segments recorded during execution. This is critical for detecting transient UI states (like toast messages) that appear and disappear between discrete screenshots.

### Implementation Details
The analyzer operates on segments managed by the `UnifiedMobileController` [artemis/controllers/unified_controller.py:60-66](). It uses `ffmpeg` to normalize various screen orientations into a consistent MP4 canvas for the LLM [artemis/utils/video.py:192-208](). The `VideoAnalyzer` supports different video processing modes (`static` or `agentic`) and dynamically adjusts chunk sizes [artemis/agents/video_analyzer/video_analyzer.py:172-173]().

### Circuit Breaker & Blackboard
To manage resource consumption and state:
*   **Video Blackboard**: A shared storage in `ArtemisContext` (`_video_blackboard`) that persists temporal observations [artemis/context.py:174-174]().
*   **Circuit Breaker**: The `_video_circuit_breaker` in `ArtemisContext` prevents the agent from entering expensive video analysis loops if the model repeatedly fails to find information [artemis/context.py:175-175]().
*   `_invoke_with_retry`: Handles retries for model coordination calls, classifying failures and applying retry policies [artemis/agents/video_analyzer/video_analyzer.py:101-147]().

### Video Processing Pipeline
The pipeline ensures that even if the device rotates during a task, the specialist receives a continuous, decodable video stream.

```mermaid
graph TD
    A["UnifiedMobileController"] -- "Captures" --> B["scrcpy (.mkv segments)"]
    B --> C{"Orientation Change?"}
    C -- "Yes" --> D["Start New Segment"]
    C -- "No" --> E["Continue Segment"]
    D --> F["RecordingSession"]
    E --> F
    F -- "Tool Call: video_analyzer" --> G["render_timeline_clip()"]
    G --> H["normalize_recording_to_mp4()"]
    H --> I["Specialist LLM (Temporal Analysis)"]
```
**Sources:** [artemis/utils/video.py:99-125](), [artemis/utils/video.py:192-208](), [artemis/controllers/unified_controller.py:60-66](), [artemis/context.py:174-175](), [artemis/agents/video_analyzer/video_analyzer.py:149-151](), [artemis/agents/video_analyzer/video_analyzer.py:172-173](), [artemis/agents/video_analyzer/video_analyzer.py:101-147]()

---

## Summarizer

The `Summarizer` is responsible for context compression, especially for long-horizon history. It condenses past interactions and observations into a concise summary, allowing the main agents to maintain a relevant context window without exceeding token limits. This is typically handled by the `VisualStepSummarizer` in Flash mode [artemis/agents/flash/flash_runner.py:100-100]() and similar mechanisms in Pro mode.

**Sources:** [artemis/agents/flash/flash_runner.py:100-100]()

---

## Outputter

The `Outputter` agent [artemis/agents/outputter/outputter.py:53-58]() is the final step in the Pro mode graph, responsible for synthesizing the task's outcome and generating a final report. Its core principles are strict evidence-based reporting and avoiding jargon in the final answer.

### Data Flow
1.  **Input**: Receives the `ArtemisContext`, `OutputConfig`, and the current `State` of the graph, including the `initial_goal` and `operator_raw_data` [artemis/agents/outputter/outputter.py:53-58]().
2.  **History Retrieval**: Fetches agent-friendly steps and the current `task_plan.md` from the `DataEngine` to build a comprehensive `plan_and_history` [artemis/agents/outputter/outputter.py:61-95]().
3.  **LLM Invocation**: Constructs a `SystemMessage` and `HumanMessage` with the task goal, history, and current screenshot, then invokes an LLM to generate the final output [artemis/agents/outputter/outputter.py:96-150]().
4.  **Tool Usage**: Can use tools like `search_history`, `replay_steps`, `get_step_screenshot`, `video_analyzer`, and `save_note`/`update_note` for verification and persistent storage of important information [artemis/agents/outputter/outputter.py:115-129]().

**Sources:** [artemis/agents/outputter/outputter.py:53-58](), [artemis/agents/outputter/outputter.py:61-95](), [artemis/agents/outputter/outputter.py:96-150](), [artemis/agents/outputter/outputter.py:115-129]()

---

## Diagnoser

The `Diagnoser` is triggered when the `OperatorNode` detects **stagnation**—defined as two consecutive turns where the screen state or XML shows no substantial change [artemis/agents/flash/flash_runner.md:26-27]().

### Diagnostic Logic
1.  **Input**: Receives the last three state transitions, the intended action, and the failure log.
2.  **Analysis**: Evaluates if the issue is a **Time-Sensitive Task** (e.g., a menu auto-dismissing before the tap arrives) or a **System Block** (e.g., an ANR dialog) [artemis/agents/flash/flash_runner.md:19-21]().
3.  **Recommendation**: Suggests strategies like `click_sequence` for chained taps or `wait_for_delay` for stabilizing transitions [artemis/agents/flash/flash_runner.md:21-22]().

**Sources:** [artemis/agents/flash/flash_runner.md:19-27](), [artemis/agents/operator/operator.py:71-81]()

---

## HistoryAnalyzer

The `HistoryAnalyzer` is a specialist sub-agent that leverages the recorded execution history to inform future decisions and prevent repetitive actions. It provides tools to search and replay past steps.

### Key Tools
*   `get_history_tools`: Provides tools like `search_history` and `replay_steps` to query and retrieve details from the execution history [artemis/tools/history.py:28-30]().
*   `build_history_for`: Used by agents like the `Outputter` to construct a relevant history context for LLM prompts [artemis/memory/context_policy.py:100-100]().

**Sources:** [artemis/tools/history.py:28-30](), [artemis/memory/context_policy.py:100-100]()

---

## Hopper

The `Hopper` agent [artemis/agents/hopper/hopper.py:59-65]() is designed to extract specific, relevant information from large batches of unstructured text data. It ensures that extracted data is kept exactly as-is, without reformatting.

### Functionality
*   **Input**: Takes a `request` (what to look for) and `data` (the text to search within) [artemis/agents/hopper/hopper.py:62-63]().
*   **Output**: Returns a `HopperOutput` Pydantic model indicating if the data was `found`, the `output` (extracted data), and a `reason` for its decision [artemis/agents/hopper/hopper.py:49-57]().
*   **Rules**: Follows strict rules for searching, such as searching the entire input, preferring direct matches, and returning `null` for ambiguous cases [artemis/agents/hopper/hopper.md:15-20]().
*   **LLM Invocation**: Uses an LLM with structured output to perform the extraction [artemis/agents/hopper/hopper.py:75-76]().

**Sources:** [artemis/agents/hopper/hopper.py:59-65](), [artemis/agents/hopper/hopper.py:62-63](), [artemis/agents/hopper/hopper.py:49-57](), [artemis/agents/hopper/hopper.md:15-20](), [artemis/agents/hopper/hopper.py:75-76]()

---

## ImageProcessor

The `ImageProcessor` is a transformation tool exposed to agents like `Explorer` for pixel-level image manipulation. It allows agents to request specific modifications or analyses on images.

### Key Tool
*   `ask_image_processor`: Takes an `instruction` and a `target_image_id` to perform operations on an image within the `Explorer`'s image pool [artemis/agents/explorer/tool_declarations.py:98-113]().

**Sources:** [artemis/agents/explorer/tool_declarations.py:98-113]()

---

## LogAnalyzer

The `LogAnalyzer` node [artemis/agents/log_analyzer/log_analyzer.py:79-82]() is responsible for reading and searching device logs to diagnose issues or find specific events. It includes caching mechanisms to optimize performance.

### Functionality
*   **Tools**: Exposes `read_logs` to fetch raw logs and `search_logs` to find specific patterns within them [artemis/tools/mobile/read_logs.py](), [artemis/tools/mobile/search_logs.py]().
*   **Caching**: Wraps log tools with caching logic (`_wrap_with_caching`) to store raw logs and search results, preventing redundant calls to the device [artemis/agents/log_analyzer/log_analyzer.py:85-167]().
*   **Local Search**: If raw logs are cached, `search_logs` can perform local searches using `search_and_merge_logs` without re-fetching from the device [artemis/agents/log_analyzer/log_analyzer.py:125-131]().

**Sources:** [artemis/agents/log_analyzer/log_analyzer.py:79-82](), [artemis/tools/mobile/read_logs.py](), [artemis/tools/mobile/search_logs.py](), [artemis/agents/log_analyzer/log_analyzer.py:85-167](), [artemis/agents/log_analyzer/log_analyzer.py:125-131]()

---

## ObjectDetector

The `ObjectDetector` is a vision-language model tool used to locate elements and shapes on the screen. It is particularly utilized by the `Explorer` agent in Flash mode for one-shot detection.

### Key Tool
*   `detect_objects`: Takes a list of `queries` and a `target_image_id` to identify and return normalized coordinates of detected objects [artemis/agents/explorer/tool_declarations.py:60-81]().
*   `_run_object_detection`: The internal function used by `Explorer` in Flash mode to execute object detection [artemis/agents/explorer/run_setup.py:122-128]().

**Sources:** [artemis/agents/explorer/tool_declarations.py:60-81](), [artemis/agents/explorer/run_setup.py:122-128]()

---

## Code-to-Entity Mapping

This diagram maps the conceptual "Specialist Sub-Agents" to the specific Python classes and tool definitions in the `artemis` codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        VisualGrounding["Visual Grounding"]
        TemporalAnalysis["Temporal Analysis"]
        RootCause["Root Cause Analysis"]
        HistoryAnalysis["History Analysis"]
        DataExtraction["Data Extraction"]
        ImageProcessing["Image Processing"]
        LogAnalysis["Log Analysis"]
        ObjectDetection["Object Detection"]
        TaskSynthesis["Task Synthesis"]
    end

    subgraph "Code Entity Space (artemis/agents/)"
        ExplorerAgent["Explorer (artemis/agents/explorer/explorer.py)"]
        VideoAnalyzerAgent["VideoAnalyzer (artemis/agents/video_analyzer/video_analyzer.py)"]
        DiagnoserAgent["Diagnoser (artemis/agents/diagnoser/diagnoser.py)"]
        HistoryAnalyzerAgent["HistoryAnalyzer (artemis/tools/history.py)"]
        HopperAgent["Hopper (artemis/agents/hopper/hopper.py)"]
        ImageProcessorTool["ImageProcessor (via ask_image_processor tool)"]
        LogAnalyzerNode["LogAnalyzerNode (artemis/agents/log_analyzer/log_analyzer.py)"]
        ObjectDetectorTool["ObjectDetector (via detect_objects tool)"]
        OutputterAgent["Outputter (artemis/agents/outputter/outputter.py)"]
        Operator["OperatorNode (artemis/agents/operator/operator.py)"]
    end

    subgraph "Support Infrastructure"
        UC["UnifiedMobileController (artemis/controllers/unified_controller.py)"]
        RS["RecordingSession (artemis/utils/video.py)"]
        DE["DataEngine (artemis/data_engine/data_engine.py)"]
    end

    VisualGrounding -.-> ExplorerAgent
    TemporalAnalysis -.-> VideoAnalyzerAgent
    RootCause -.-> DiagnoserAgent
    HistoryAnalysis -.-> HistoryAnalyzerAgent
    DataExtraction -.-> HopperAgent
    ImageProcessing -.-> ImageProcessorTool
    LogAnalysis -.-> LogAnalyzerNode
    ObjectDetection -.-> ObjectDetectorTool
    TaskSynthesis -.-> OutputterAgent

    Operator -- "Invokes ask_explorer" --> ExplorerAgent
    Operator -- "Invokes video_analyzer" --> VideoAnalyzerAgent
    Operator -- "Invokes ask_diagnoser" --> DiagnoserAgent
    Operator -- "Invokes search_history/replay_steps" --> HistoryAnalyzerAgent
    Operator -- "Invokes hopper" --> HopperAgent
    Operator -- "Invokes ask_image_processor" --> ImageProcessorTool
    Operator -- "Invokes read_logs/search_logs" --> LogAnalyzerNode
    Operator -- "Invokes detect_objects" --> ObjectDetectorTool
    Operator -- "Invokes outputter" --> OutputterAgent

    VideoAnalyzerAgent -- "Requests Video" --> UC
    UC -- "Manages" --> RS
    HistoryAnalyzerAgent -- "Queries" --> DE
    OutputterAgent -- "Queries" --> DE
    LogAnalyzerNode -- "Fetches" --> UC
```

**Sources:** [artemis/agents/operator/operator.py:99-110](), [artemis/controllers/unified_controller.py:60-75](), [artemis/utils/video.py:99-105](), [artemis/agents/explorer/explorer.py](), [artemis/agents/video_analyzer/video_analyzer.py](), [artemis/agents/diagnoser/diagnoser.py](), [artemis/tools/history.py](), [artemis/agents/hopper/hopper.py](), [artemis/agents/explorer/tool_declarations.py:98-113](), [artemis/agents/log_analyzer/log_analyzer.py](), [artemis/agents/explorer/tool_declarations.py:60-81](), [artemis/agents/outputter/outputter.py]()

---

## Prompt Assembly & Tool Gating

Specialist agents are only exposed to the `Operator` if their required tools are available in the current execution environment. The `artemis/agents/prompt_assembly.py` module handles this dynamic injection.

*   **`render_tool_enum`**: Re-renders tool lists (e.g., `click`, `video_analyzer`) based on the actually-available set [artemis/agents/prompt_assembly.py:36-40]().
*   **`gate_segment`**: Only includes instruction blocks for a specialist (like the VideoAnalyzer's temporal rules) if the tool is functional in the current `ArtemisContext` [artemis/agents/prompt_assembly.py:64-68]().

**Sources:** [artemis/agents/prompt_assembly.py:36-68](), [artemis/agents/operator/prompts.py:54-59]()

---

# Page: Flash Mode (ReactiveRunner)

# Flash Mode (ReactiveRunner)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/agents/flash/context_compressor.py](artemis/agents/flash/context_compressor.py)
- [artemis/agents/flash/runner.py](artemis/agents/flash/runner.py)
- [artemis/agents/flash/summarizer.py](artemis/agents/flash/summarizer.py)
- [artemis/data_engine/storage.py](artemis/data_engine/storage.py)
- [artemis/mcp/action_executor.py](artemis/mcp/action_executor.py)
- [artemis/mcp/action_manifest.py](artemis/mcp/action_manifest.py)
- [mcp_server/background/task_runner.py](mcp_server/background/task_runner.py)
- [mcp_server/tools/inspect_trace.py](mcp_server/tools/inspect_trace.py)
- [tests/unit/agents/test_flash_step_summarizer.py](tests/unit/agents/test_flash_step_summarizer.py)

</details>



Flash Mode, implemented via the `FlashRunner` class, is Artemis's high-speed, reactive execution profile designed for autonomous mobile automation. Unlike the Pro mode, which uses a complex LangGraph-based multi-agent system, Flash Mode utilizes a tight observation-reasoning-execution loop. It is optimized for low latency, reduced token consumption, and rapid task completion across multiple VLM providers [artemis/agents/flash/runner.py:15-19]().

## Core Architecture & Reactive Loop

The `FlashRunner` operates by continuously polling the device state and dispatching actions through a single LLM context. It bypasses the heavy planning and validation overhead of the Pro graph in favor of a "reactive" approach where the model adapts to the live screen in real-time [artemis/agents/flash/runner.py:140-142]().

### Execution Flow

The `run` method in `FlashRunner` follows a standardized lifecycle for each turn:

1.  **Context Initialization**: Retrieves the "operator" LLM from the `ModelRouter` and prepares tool declarations [artemis/agents/flash/runner.py:166-171]().
2.  **Initial Perception**: Captures the current screenshot and UI XML hierarchy using `capture_screenshot_and_parse_ui` [artemis/agents/flash/runner.py:200-202]().
3.  **Instruction Injection**: Checks for real-time human-in-the-loop instructions via `_check_injected_instruction_file` [artemis/agents/flash/runner.py:203-204]().
4.  **Context Compression**: Before each LLM call, it prunes historical binary data (screenshots) to maintain a lean context window [artemis/agents/flash/runner.py:210-212]().
5.  **LLM Dispatch**: Sends the current state, goal, and history to the VLM.
6.  **Action Execution**: Parses tool calls and executes them via the `McpActionExecutor` [artemis/agents/flash/runner.py:228-230]().
7.  **Step Summarization**: (Optional) Generates a visual summary of the turn to preserve context without keeping raw images [artemis/agents/flash/runner.py:270-273]().

### System Entity Map: Reactive Loop to Code

The following diagram maps the logical stages of the Flash reactive loop to the specific code entities that handle them.

**Diagram: Flash Execution Logic to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Goal["User Objective (Goal)"]
        Reasoning["LLM Reasoning Chain"]
    end

    subgraph "Code Entity Space"
        Runner["FlashRunner (runner.py)"]
        Controller["UnifiedMobileController (unified_controller.py)"]
        Executor["McpActionExecutor (action_executor.py)"]
        Compressor["ScrubEdgeCompressor (context_compressor.py)"]
        Summarizer["VisualStepSummarizer (summarizer.py)"]
    end

    Goal --> Runner
    Runner -->|1. Capture| Controller
    Controller -->|2. UI Data| Runner
    Runner -->|3. Prune History| Compressor
    Runner -->|4. Generate Action| Reasoning
    Reasoning -->|5. Execute Tool| Executor
    Executor -->|6. Result| Runner
    Runner -->|7. Summarize| Summarizer
```
Sources: [artemis/agents/flash/runner.py:140-142](), [artemis/agents/flash/runner.py:166-275](), [artemis/mcp/action_executor.py:1-31]()

## Key Components

### VisualStepSummarizer
To prevent context window bloat while maintaining a memory of past actions, Flash Mode employs the `VisualStepSummarizer`. It takes the "before" screenshot, the action taken, and the "after" screenshot to produce a concise text-based summary of the transition [artemis/agents/flash/summarizer.py:15-20](). This allows the `FlashRunner` to discard large image buffers from previous turns while retaining the semantic history [artemis/agents/flash/runner.py:270-275](). The summarizer operates asynchronously, dispatching summary generation tasks and caching results [tests/unit/agents/test_flash_step_summarizer.py:42-60](). It also includes robust retry mechanisms for summary generation [tests/unit/agents/test_flash_step_summarizer.py:75-107]().

Sources: [artemis/agents/flash/summarizer.py:15-20](), [artemis/agents/flash/runner.py:270-275](), [tests/unit/agents/test_flash_step_summarizer.py:42-60](), [tests/unit/agents/test_flash_step_summarizer.py:75-107]()

### Context Compression
The `ScrubEdgeCompressor` is critical for managing the conversation history in both Flash and Pro modes. It maintains two "scrub edges" over the observation history:
1.  **Text Edge**: At a configurable depth (default 1), heavy text blocks (like the UI element list) and ephemeral blocks (reminders, hints) are removed. This ensures that only the live observation carries an indexed element list, preventing stale indices from being used [artemis/agents/flash/context_compressor.py:70-77]().
2.  **Screenshot Edge**: At a configurable depth, the raw image block is replaced by its visual summary. If a summary is pending, the image is kept for a grace period; otherwise, a placeholder is used. Once the image is resolved, the message is frozen [artemis/agents/flash/context_compressor.py:78-88]().

This mechanism ensures that the context window remains lean, reducing token usage and improving inference speed, while still preserving a meaningful history of interactions.

Sources: [artemis/agents/flash/context_compressor.py:15-25](), [artemis/agents/flash/context_compressor.py:65-107]()

### Tool Declarations
Flash Mode uses a specific subset of tools. The `McpActionExecutor` routes agent tool calls through the unified action MCP session [artemis/mcp/action_executor.py:86-87](). The available tools are categorized into:
*   **Required Actions**: Tools a backend *must* implement, such as `click_sequence`, which is crucial for atomic chained execution to handle time-sensitive UI elements [artemis/mcp/action_manifest.py:68-72]().
*   **Optional Actions**: Tools a backend *may* implement, like `click`, `long_press`, `input_text`, `swipe`, etc. If not implemented, they disappear from declarations and prompts [artemis/mcp/action_manifest.py:76-82]().
*   **Backend-Independent Tools**: Tools that are not device control, such as `read_note`, `list_notes`, `ask_explorer`, `video_analyzer`, and `report_task_status` [artemis/mcp/action_manifest.py:113-131]().

The `FlashRunner` specifically declares tools like `ASK_EXPLORER_TOOL`, `CLICK_SEQUENCE_TOOL`, `REPORT_TASK_STATUS_TOOL`, and others from `VALIDATOR_TOOLS_DECLARATION` [artemis/agents/flash/runner.py:59-66]().

Sources: [artemis/agents/flash/runner.py:59-66](), [artemis/mcp/action_executor.py:86-87](), [artemis/mcp/action_manifest.py:68-72](), [artemis/mcp/action_manifest.py:76-82](), [artemis/mcp/action_manifest.py:113-131]()

## Multi-Provider LLM Dispatch

Flash Mode is designed to be provider-agnostic. It uses the `RobustChatModelWrapper` and `get_llm` utility to dispatch requests to various backends:
*   **Google Gemini**: Primary for native multimodal performance.
*   **OpenAI (GPT-4o/o3)**: Supported.
*   **Anthropic (Claude 3.5/3.7)**: Supported.
*   **OpenRouter endpoints**: Supported.

The runner initializes the LLM using `get_llm(ctx, name="operator")` or `get_google_llm`, which pulls configuration from `artemis.jsonc` [artemis/agents/flash/runner.py:166-171]().

Sources: [artemis/agents/flash/runner.py:15-19](), [artemis/agents/flash/runner.py:166-171](), [artemis/services/llm.py:83-89]()

## Flash vs. Pro Comparison

| Feature | Flash Mode (`FlashRunner`) | Pro Mode (`GraphRunner`) |
| :--- | :--- | :--- |
| **Architecture** | Linear Reactive Loop | LangGraph Multi-Agent State Machine |
| **Speed** | Ultra-Fast (minimal overhead) | Slower (deliberative planning/validation) |
| **Token Usage** | Aggressive pruning/compression | High (maintains detailed history/state) |
| **Self-Healing** | Reactive (retry based on new screen) | Structural (FailureAnalyzer + Planner) |
| **Validation** | Minimal (relies on VLM perception) | Multi-stage (Checker + Validator nodes) |
| **Tooling** | Unified Actuator (MCP) | Specialist Sub-agents (Explorer, etc.) |

Sources: [artemis/agents/flash/runner.py:15-20](), [artemis/agents/operator/prompts.py:1-10](), [artemis/context.py:125-130]()

## Implementation Detail: The Cognitive Protocol

The `FlashRunner` enforces a "Cognitive Protocol" via its system prompt. This protocol requires the model to:
1.  **Reason First**: Output a natural language explanation before any tool call to improve action accuracy.
2.  **Milestone Decomposition**: Decompose the goal into visual milestones only in the first turn.
3.  **Handle State Drift**: Acknowledge that the device state evolves during inference (3-7 second delay) and adapt rather than erroring on minor UI changes.

The prompt is built every turn from a `TranscriptLedger`, which includes a byte-stable system prefix, committed earlier turns (with old UI lists stripped and screenshots resolved to visual summaries), and a fresh tail carrying the current observation [artemis/agents/flash/runner.py:20-38](). Ephemeral notices (reasoning reminders, no-tool-call nudges, final-turn warnings) are marked for deletion once they leave the recent window [artemis/agents/flash/runner.py:32-37]().

Sources: [artemis/agents/flash/runner.py:20-38]()

**Diagram: Data Flow within FlashRunner.run()**
```mermaid
sequenceDiagram
    participant R as FlashRunner
    participant C as UnifiedMobileController
    participant LLM as VLM (Gemini/GPT-4o)
    participant E as McpActionExecutor
    participant S as VisualStepSummarizer

    R->>C: capture_screenshot_and_parse_ui()
    C-->>R: img_bytes, xml_list
    R->>R: _compressor.scrub_messages()
    R->>LLM: invoke_llm_with_timeout_message(messages + tools)
    LLM-->>R: Reasoning + ToolCall(click/swipe/etc)
    R->>E: execute(tool_call)
    E->>C: physical_action()
    C-->>E: ActionResult
    E-->>R: ToolMessage
    R->>S: dispatch(before, after, action)
```
Sources: [artemis/agents/flash/runner.py:166-275](), [artemis/agents/flash/summarizer.py:140-142](), [artemis/mcp/action_executor.py:116-124]()

---

# Page: Agent Tool Catalog

# Agent Tool Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/tools/committee_tool.py](artemis/tools/committee_tool.py)
- [artemis/tools/diagnostic_tool.py](artemis/tools/diagnostic_tool.py)
- [artemis/tools/explorer_tool.py](artemis/tools/explorer_tool.py)
- [artemis/tools/image_processor_tool.py](artemis/tools/image_processor_tool.py)
- [artemis/tools/log_tool.py](artemis/tools/log_tool.py)
- [artemis/tools/mobile/launch_app.py](artemis/tools/mobile/launch_app.py)
- [artemis/tools/mobile/read_hierarchy.py](artemis/tools/mobile/read_hierarchy.py)
- [artemis/tools/object_detection_tool.py](artemis/tools/object_detection_tool.py)
- [artemis/tools/scratchpad.py](artemis/tools/scratchpad.py)
- [artemis/tools/tool_wrapper.py](artemis/tools/tool_wrapper.py)
- [artemis/tools/types.py](artemis/tools/types.py)
- [artemis/tools/utils.py](artemis/tools/utils.py)
- [artemis/tools/video_tool.py](artemis/tools/video_tool.py)
- [artemis/tools/wait_tool.py](artemis/tools/wait_tool.py)

</details>



This page provides a comprehensive reference for the tools exposed to agents within the Artemis framework, primarily located in the `artemis/tools/` directory. These tools enable agents to interact with the mobile device, analyze its state, manage information, and collaborate. Each tool is described in terms of its purpose, implementation details, key functions, and how it integrates into the agent ecosystem.

## Tool Wrapper Plumbing

The `ToolWrapper` and `CompositeToolWrapper` classes in `artemis/tools/tool_wrapper.py` provide a standardized mechanism for integrating tools into the Artemis agent system. They encapsulate the tool's factory function, success/failure callbacks, and availability checks, ensuring consistent handling across different agent types (e.g., LangChain-based agents, FlashRunner).

The `invoke_tool_with_injection` function [artemis/tools/tool_wrapper.py:54-171]() is crucial for executing LangChain tools. It automatically injects `State` and `tool_call_id` arguments into the tool's `execute` method if the tool's signature expects them, using `Annotated` types. This allows tools to access the current agent state and their unique call identifier without explicit passing by the agent. It also records tool execution traces in the `DataEngine` [artemis/tools/tool_wrapper.py:106-162]().

```mermaid
graph TD
    A[Agent] -->|Calls tool with args| B{invoke_tool_with_injection}
    B --> C{Inspect Tool Signature}
    C -->|Injects State, ToolCallId| D[Prepare final_args]
    D --> E{Execute Tool's func/coroutine}
    E -->|Records trace (running)| F[DataEngine.record_trace]
    E --> G{Tool Execution}
    G -->|Result/Error| H[Process Result]
    H -->|Records trace (success/failed)| F
    H --> I[Return Tool Output]
    F --> J[TraceSpan]
```
**Diagram 1: Tool Invocation Flow**

Sources:
* [artemis/tools/tool_wrapper.py:37-52]()
* [artemis/tools/tool_wrapper.py:54-171]()

## Explorer Tool

The `explorer_tool` (`AskExplorerTool`) [artemis/tools/explorer_tool.py:95-100]() is designed to locate UI elements on the mobile screen using the `Explorer` sub-agent. It abstracts away the underlying Explorer tier (Flash, Pro, Ultra) from the calling agent.

The core logic resides in the `locate` function [artemis/tools/explorer_tool.py:200-200](), which runs the configured Explorer tier and parses its output into an `ExplorerOutcome` [artemis/tools/explorer_tool.py:144-162]() object. `ExplorerOutcome` contains a list of `ExplorerCandidate` [artemis/tools/explorer_tool.py:127-141]() objects, each representing a located element with its label, coordinates, description, and optional normalized bounds.

After location, `register_candidates` [artemis/tools/explorer_tool.py:300-300]() appends these candidates to the agent's indexed element list, making them actionable by index. The results can then be presented to the agent via `render_text` or `render_operator_blocks` [artemis/tools/explorer_tool.py:390-390]().

```mermaid
graph TD
    A[Agent] -->|ask_explorer(query, context_feedback)| B[AskExplorerTool.execute]
    B --> C{resolve_explorer_version}
    C --> D[Explorer (Flash/Pro/Ultra)]
    D -->|Locates elements| E[ExplorerOutcome]
    E --> F[register_candidates]
    F --> G[Agent's Indexed Element List]
    G --> H[render_text / render_operator_blocks]
    H --> A
```
**Diagram 2: Explorer Tool Workflow**

Sources:
* [artemis/tools/explorer_tool.py:15-29]()
* [artemis/tools/explorer_tool.py:95-100]()
* [artemis/tools/explorer_tool.py:127-141]()
* [artemis/tools/explorer_tool.py:144-162]()
* [artemis/tools/explorer_tool.py:200-200]()
* [artemis/tools/explorer_tool.py:300-300]()
* [artemis/tools/explorer_tool.py:390-390]()

## Committee Tool

The `committee_tool` (`AskCommitteeTool`) [artemis/tools/committee_tool.py:80-89]() facilitates multi-agent deliberation and failure recovery. When invoked, it summons a "committee" of sub-agents to debate and resolve complex issues, guided by an `avatar_directive` [artemis/tools/committee_tool.py:67-70]().

The `_execute_committee` function [artemis/tools/committee_tool.py:121-125]() orchestrates the debate. It initializes a "blackboard" (a markdown file) with the user's goal and the avatar's directive [artemis/tools/committee_tool.py:151-162](). It also gathers historical context, including agent steps and the `task_plan.md` [artemis/tools/committee_tool.py:165-179](), and captures the latest screenshot for multimodal input [artemis/tools/committee_tool.py:138-147](). The committee then engages in a debate loop, writing their thoughts and conclusions to the blackboard.

```mermaid
graph TD
    A[Agent] -->|ask_committee(avatar_directive)| B[AskCommitteeTool.execute]
    B --> C[_execute_committee]
    C --> D[Initialize Blackboard (blackboard_*.md)]
    D --> E[Capture Latest Screenshot]
    D --> F[Gather History (steps, task_plan.md)]
    C --> G{Committee Debate Loop}
    G --> H[Sub-agents (e.g., Diagnoser, LogAnalyzer, VideoAnalyzer)]
    H -->|Write to Blackboard| D
    G --> I[Synthesize Recommendation]
    I --> A
```
**Diagram 3: Committee Tool Workflow**

Sources:
* [artemis/tools/committee_tool.py:67-70]()
* [artemis/tools/committee_tool.py:80-89]()
* [artemis/tools/committee_tool.py:121-125]()
* [artemis/tools/committee_tool.py:138-147]()
* [artemis/tools/committee_tool.py:151-162]()
* [artemis/tools/committee_tool.py:165-179]()

## Diagnostic Tool

The `diagnostic_tool` (`AskDiagnoserTool`) [artemis/tools/diagnostic_tool.py:67-84]() is used to invoke the `Diagnoser` sub-agent for deep system log and video inspection. Its primary purpose is to pinpoint root causes of failures, screen freezes, or unexpected UI behavior when visual observation alone is insufficient.

The `_run_diagnoser_logic` function [artemis/tools/diagnostic_tool.py:50-65]() instantiates the `Diagnoser` agent and executes its `run` method with the provided `query`. The `Diagnoser` then analyzes system logs (ADB) and video recordings, especially focusing on specified time ranges, to provide insights.

Sources:
* [artemis/tools/diagnostic_tool.py:50-65]()
* [artemis/tools/diagnostic_tool.py:67-84]()

## Log Tool

The `log_tool` (`AnalyzeLogsTool`) [artemis/tools/log_tool.py:49-62]() allows agents to analyze Android system logs using a dedicated `LogAnalyzerNode` sub-agent. This tool is useful for investigating failures, checking for specific error messages, or understanding system events.

The `execute` method [artemis/tools/log_tool.py:65-90]() of `AnalyzeLogsTool` instantiates a `LogAnalyzerNode` [artemis/tools/log_tool.py:88]() and calls its `run` method with a `specific_query` [artemis/tools/log_tool.py:41-46](). The `LogAnalyzerNode` then processes the logs to answer the agent's query.

Sources:
* [artemis/tools/log_tool.py:41-46]()
* [artemis/tools/log_tool.py:49-62]()
* [artemis/tools/log_tool.py:65-90]()
* [artemis/tools/log_tool.py:88]()

## Object Detection Tool

The `object_detection_tool` (`ObjectDetectionTool`) [artemis/tools/object_detection_tool.py:120-140]() enables agents to visually detect specific elements or icons within a mobile screen image. This is particularly useful for finding coordinates of UI elements like buttons, icons, or text fields.

The `_run_object_detection_logic` function [artemis/tools/object_detection_tool.py:80-118]() is the core of this tool. It takes an `image_path` (or uses the `latest_screenshot` from the `State`) and a list of `queries` [artemis/tools/object_detection_tool.py:49-52](). It then calls the `_run_object_detection` function [artemis/tools/object_detection_tool.py:27-28]() from the `object_detector` agent to perform the detection. The results, typically JSON containing bounding box information, are returned to the agent.

Sources:
* [artemis/tools/object_detection_tool.py:27-28]()
* [artemis/tools/object_detection_tool.py:49-52]()
* [artemis/tools/object_detection_tool.py:80-118]()
* [artemis/tools/object_detection_tool.py:120-140]()

## Image Processor Tool

The `image_processor_tool` (`AskImageProcessorTool`) [artemis/tools/image_processor_tool.py:58-70]() allows agents to perform complex image transformations or modifications by invoking the `ImageProcessor` sub-agent.

The `_run_image_processor_logic` function [artemis/tools/image_processor_tool.py:100-117]() is responsible for executing the image processing. It takes an `instruction` [artemis/tools/image_processor_tool.py:39-44]() describing the desired transformation and a `target_image_id` [artemis/tools/image_processor_tool.py:45-52]() (or the `latest_screenshot`). It then delegates to the `ImageProcessor` agent to perform the instructed operations.

Sources:
* [artemis/tools/image_processor_tool.py:39-44]()
* [artemis/tools/image_processor_tool.py:45-52]()
* [artemis/tools/image_processor_tool.py:58-70]()
* [artemis/tools/image_processor_tool.py:100-117]()

## Scratchpad/Notes Tools

The scratchpad tools provide agents with persistent memory capabilities, allowing them to save, append, update, and read notes. These tools are implemented in `artemis/tools/scratchpad.py`.

*   **`save_note` (`SaveNoteTool`)** [artemis/tools/scratchpad.py:98-106()]: Saves content to a note identified by a `key`.
*   **`append_note` (`AppendNoteTool`)** [artemis/tools/scratchpad.py:177-185()]: Appends content to an existing note.
*   **`update_note` (`UpdateNoteTool`)** [artemis/tools/scratchpad.py:258-266()]: Replaces a `target` string with a `replacement` string within a note.
*   **`read_note` (`ReadNoteTool`)** [artemis/tools/scratchpad.py:339-347()]: Reads the content of a note, optionally specifying `start_line` and `end_line`.
*   **`list_notes` (`ListNotesTool`)** [artemis/tools/scratchpad.py:418-426()]: Lists all available notes.

These tools interact with the filesystem to manage markdown files in a designated notes directory, typically within the `DataEngine`'s base directory [artemis/tools/scratchpad.py:141-149]().

Sources:
* [artemis/tools/scratchpad.py:98-106]()
* [artemis/tools/scratchpad.py:141-149]()
* [artemis/tools/scratchpad.py:177-185]()
* [artemis/tools/scratchpad.py:258-266]()
* [artemis/tools/scratchpad.py:339-347]()
* [artemis/tools/scratchpad.py:418-426]()

## Video Tool

The `video_tool` (`VideoAnalyzerTool`) [artemis/tools/video_tool.py:113-132]() allows agents to analyze specific time ranges of the continuous video recording of the execution session. This is particularly useful for understanding dynamic UI changes, watching media, or diagnosing issues that occur between static screenshots.

The `execute` method [artemis/tools/video_tool.py:136-158]() of `VideoAnalyzerTool` takes a `time_description` and a `purpose` [artemis/tools/video_tool.py:43-60](). It then instantiates a `VideoAnalyzer` agent [artemis/tools/video_tool.py:163]() and calls its `run` method to perform the analysis. The tool's description highlights its utility for overcoming the limitations of discrete screenshots [artemis/tools/video_tool.py:64-83]().

Sources:
* [artemis/tools/video_tool.py:43-60]()
* [artemis/tools/video_tool.py:64-83]()
* [artemis/tools/video_tool.py:113-132]()
* [artemis/tools/video_tool.py:136-158]()
* [artemis/tools/video_tool.py:163]()

## Wait Tool

The `wait_tool` (`WaitForDelayTool`) [artemis/tools/wait_tool.py:37-45]() allows agents to pause execution for a specified duration. This is essential for scenarios where the agent needs to wait for an application to load, an animation to complete, or a background process to finish before proceeding with further actions.

The `execute` method [artemis/tools/wait_tool.py:48-66]() takes a `delay_seconds` argument [artemis/tools/wait_tool.py:28-33]() and uses `asyncio.sleep` to pause the execution.

Sources:
* [artemis/tools/wait_tool.py:28-33]()
* [artemis/tools/wait_tool.py:37-45]()
* [artemis/tools/wait_tool.py:48-66]()

## Mobile Tools

Artemis provides specific tools for interacting with mobile devices:

### Launch App

The `launch_app` tool (`LaunchAppTool`) [artemis/tools/mobile/launch_app.py:110-118]() enables agents to find and launch applications on the device using their natural language names.

The `find_package` function [artemis/tools/mobile/launch_app.py:53-106]() attempts to resolve the natural language `app_name` to an Android package name, utilizing a cache and the `hopper` agent for fuzzy matching against installed packages. The `execute` method [artemis/tools/mobile/launch_app.py:121-172]() then uses `launch_app_with_retries` [artemis/utils/app_launch_utils.py:19-19]() to launch the identified package.

Sources:
* [artemis/tools/mobile/launch_app.py:53-106]()
* [artemis/tools/mobile/launch_app.py:110-118]()
* [artemis/tools/mobile/launch_app.py:121-172]()
* [artemis/utils/app_launch_utils.py:19-19]()

### Read Hierarchy

The `read_hierarchy` tool (`GetUiHierarchyTool`) [artemis/tools/mobile/read_hierarchy.py:47-56]() retrieves the current screen's UI hierarchy in XML format. This is a diagnostic tool that provides a detailed structural representation of the UI elements, which is faster and more stable than traditional `uiautomator dump` commands.

The `execute` method [artemis/tools/mobile/read_hierarchy.py:59-90]() accesses the `ArtemisContext`'s `ui_adb_client` to get the hierarchy [artemis/tools/mobile/read_hierarchy.py:69-73]() or falls back to the `driver`'s `get_screen_data` or `get_ui_hierarchy` methods [artemis/tools/mobile/read_hierarchy.py:74-84]().

Sources:
* [artemis/tools/mobile/read_hierarchy.py:47-56]()
* [artemis/tools/mobile/read_hierarchy.py:59-90]()
* [artemis/tools/mobile/read_hierarchy.py:69-73]()
* [artemis/tools/mobile/read_hierarchy.py:74-84]()

## History Tools

History tools (e.g., `get_history_tools` [artemis/tools/history.py:100-100]()) provide agents with access to past interactions and observations. These tools are crucial for maintaining context, understanding previous actions, and enabling self-correction. They typically interact with the `DataEngine` to retrieve and summarize historical steps and traces.

Sources:
* [artemis/tools/history.py:100-100]()

## Utility Functions in `artemis/tools/utils.py`

The `artemis/tools/utils.py` file contains several utility functions used by various tools, particularly those interacting with the UI hierarchy:

*   **`find_element_by_text`** [artemis/tools/utils.py:45-92()]: Recursively searches for a UI element by its text content within a UI hierarchy.
*   **`tap_bottom_right_of_element`** [artemis/tools/utils.py:95-106()]: Taps the bottom-right corner of a given element's bounds.
*   **`move_cursor_to_end_if_bounds`** [artemis/tools/utils.py:110-158()]: Attempts to move the text cursor to the end of an input field by tapping its bottom-right corner, using resource ID, bounds, or text for targeting.
*   **`focus_element_if_needed`** [artemis/tools/utils.py:161-196()]: Ensures a target element is focused, with sanity checks to prevent misidentification.

These functions are fundamental for enabling precise and robust UI interactions for agents.

Sources:
* [artemis/tools/utils.py:45-92]()
* [artemis/tools/utils.py:95-106]()
* [artemis/tools/utils.py:110-158]()
* [artemis/tools/utils.py:161-196]()

---

# Page: Android Device Layer

# Android Device Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/clients/ui_automator_client.py](artemis/clients/ui_automator_client.py)
- [artemis/drivers/factory.py](artemis/drivers/factory.py)
- [artemis/sdk/agent.py](artemis/sdk/agent.py)
- [artemis/utils/logger.py](artemis/utils/logger.py)

</details>



The **Android Device Layer** is the foundational subsystem responsible for physical and logical interaction with Android hardware or emulators. It provides a multi-tiered abstraction—from raw ADB shell commands to high-level UI element manipulation and continuous video stream management.

This layer ensures that the Artemis agents can perceive the screen, inject touch/keyboard events, and recover from system-level interruptions (like ANRs or system dialogs) without needing to understand the underlying protocol complexities.

## Driver & Controller Stack

Artemis uses a hierarchical approach to device interaction, separating low-level protocol handling from high-level automation logic.

*   **`BaseDeviceDriver`**: The abstract interface defining core capabilities like `tap`, `swipe`, `get_screen_data`, and `start_video_recording`.
*   **`AndroidAdbDriver`**: The primary implementation using `adbutils` and `UIAutomator2`. It handles raw ADB communication and coordinates between different capture methods [artemis/drivers/android/adb_driver.py:72-73]().
*   **`AndroidDeviceController`**: Orchestrates complex sequences, such as clipboard-based text injection to bypass IME limitations and managing recording sessions [artemis/controllers/android_controller.py:62-62]().
*   **`UnifiedMobileController`**: A high-level facade used by the agents to perform actions without worrying about the specific driver implementation [artemis/controllers/unified_controller.py:60-60]().
*   **`MockDeviceDriver`**: Used for testing and development, simulating device interactions without a physical device [artemis/drivers/mock/mock_driver.py:26-26]().
*   **Driver Factory**: The `create_driver` function in `artemis/drivers/factory.py` is responsible for instantiating the correct driver based on the `ArtemisContext` [artemis/drivers/factory.py:34-72]().

For details, see [Device Drivers & Controllers](#4.1).

### Natural Language to Code Entity Mapping: Actions
The following diagram illustrates how high-level intent is translated into specific code entities within the driver stack.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Tap the Search button'"]
        B["'Type Hello World'"]
    end

    subgraph "Code Entity Space"
        direction LR
        U["UnifiedMobileController.tap_element()"]
        C["AndroidDeviceController.input_text()"]
        D["AndroidAdbDriver.tap()"]
        E["adb shell input tap"]
        F["UIAutomatorClient.set_clipboard()"]
    end

    A --> U
    B --> C
    U --> D
    D --> E
    C --> F
    C -.->|"fallback"| E
```
**Sources:** [artemis/controllers/unified_controller.py:136-156](), [artemis/controllers/android_controller.py:159-191](), [artemis/drivers/android/adb_driver.py:228-245]()

---

## UIAutomator Client & Screen Data Pipeline

The **`UIAutomatorClient`** is the primary engine for "seeing" the device. It retrieves both the visual state (screenshot) and the structural state (XML hierarchy) of the current screen [artemis/clients/ui_automator_client.py:15-20]().

Key features include:
*   **Hierarchy Flattening**: Converts complex nested XML into a flat list of searchable elements [artemis/clients/ui_automator_client.py:76-95](). The `_parse_hierarchy_xml_to_elements` function handles this conversion [artemis/clients/ui_automator_client.py:80-160]().
*   **FastInputIME**: Uses a custom IME for high-speed text entry and special character handling.
*   **Conflict Resolution**: Automatically detects and handles conflicts with other automation tools like Maestro, specifically by checking for and uninstalling `dev.mobile.maestro` [artemis/clients/ui_automator_client.py:172-222]().
*   **`UIAutomatorScreenData`**: A Pydantic model representing the structured screen data, including base64 encoded screenshot, hierarchy XML, and flattened elements [artemis/clients/ui_automator_client.py:68-78]().

For details, see [UIAutomator Client & Screen Data Pipeline](#4.2).

---

## Video Recording & Segment Management

Artemis maintains a continuous video record of every task using `scrcpy`. Because Android `screenrecord` has a 3-minute limit and `scrcpy` recordings can break on screen rotation, Artemis implements a **Segment Management** system [artemis/utils/video.py:38-42]().

*   **`RecordingSession`**: Tracks active `scrcpy` processes and their associated metadata [artemis/utils/video.py:99-125]().
*   **Orientation Locking**: Uses `--capture-orientation=@` to ensure segments are recorded in their natural orientation [artemis/utils/video.py:50-78]().
*   **Normalization**: Uses FFmpeg to stitch disparate segments (portrait and landscape) into a single, browser-compatible MP4 for the UI and `VideoAnalyzer` [artemis/utils/video.py:192-208]().

For details, see [Video Recording & Segment Management](#4.3).

### Code Entity Mapping: Video Pipeline
This diagram bridges the visual recording concepts to the internal classes and utilities.

```mermaid
graph LR
    subgraph "Physical Device"
        S["Screen Stream"]
    end

    subgraph "Artemis Recording Logic"
        SC["build_scrcpy_record_command"]
        RS["RecordingSession"]
        NV["normalize_recording_to_mp4"]
    end

    subgraph "Data Storage"
        VRR["VideoRecordingRecord (DB)"]
        MP4["Final .mp4 File"]
    end

    S --> SC
    SC --> RS
    RS --> NV
    NV --> MP4
    NV --> VRR
```
**Sources:** [artemis/utils/video.py:50-78](), [artemis/utils/video.py:99-125](), [artemis/controllers/android_controller.py:42-42]()

---

## Device Runtime & Concurrency

To support multiple agents running on multiple devices simultaneously, Artemis manages a sophisticated runtime environment.

*   **`DevicePool`**: Discovers and allocates available ADB devices.
*   **`DeviceExecutionLock`**: A filesystem-based FIFO mutex that prevents multiple tasks from sending conflicting commands to the same serial number.
*   **`AwakeService`**: Ensures the device screen does not timeout during long-running autonomous tasks [artemis/runtime/awake_service.py]().
*   **Concurrency Modes**: Artemis supports different concurrency modes, configurable via `AgentConfig` [artemis/sdk/agent.py:166-167]().

For details, see [Device Runtime & Concurrency](#4.4).

---

## Accessibility Helper & ADB Tunneling

Artemis utilizes an on-device Android application, the **Artemis Accessibility Helper APK**, to enhance interaction capabilities. This helper provides advanced features beyond standard ADB and UIAutomator2, such as precise gesture control and direct access to the view hierarchy.

*   **Artemis Accessibility Service**: A Java-based Android service that runs on the device, providing functionalities like `HierarchyDumper` and `GestureController`.
*   **`AccessibilityClient`**: A Python client that communicates with the on-device helper.
*   **ADB Tunneling**: Communication between the Python client and the Java service is established over an ADB tunnel, typically using `adb forward tcp:local_port tcp:remote_port` to create a loopback connection.

For details, see [Accessibility Helper & ADB Tunneling](#4.5).

---

## Related Child Pages
*   [Device Drivers & Controllers](#4.1)
*   [UIAutomator Client & Screen Data Pipeline](#4.2)
*   [Video Recording & Segment Management](#4.3)
*   [Device Runtime & Concurrency](#4.4)
*   [Accessibility Helper & ADB Tunneling](#4.5)

---

# Page: Device Drivers & Controllers

# Device Drivers & Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/agents/hopper/hopper.md](artemis/agents/hopper/hopper.md)
- [artemis/agents/hopper/hopper.py](artemis/agents/hopper/hopper.py)
- [artemis/agents/outputter/outputter.py](artemis/agents/outputter/outputter.py)
- [artemis/clients/adb_tunnel.py](artemis/clients/adb_tunnel.py)
- [artemis/controllers/device_controller.py](artemis/controllers/device_controller.py)
- [artemis/controllers/unified_controller.py](artemis/controllers/unified_controller.py)
- [artemis/drivers/android/adb_driver.py](artemis/drivers/android/adb_driver.py)
- [artemis/drivers/factory.py](artemis/drivers/factory.py)
- [artemis/utils/media.py](artemis/utils/media.py)
- [artemis/utils/video.py](artemis/utils/video.py)

</details>



This section provides a technical deep dive into the Artemis device abstraction layer. Artemis uses a tiered architecture to communicate with mobile devices, separating low-level protocol implementations (Drivers) from high-level orchestration logic (Controllers). This design enables support for physical Android devices, emulators, and mock environments for testing.

## Base Architecture & Interfaces

Artemis defines a strict interface for device interaction to ensure that higher-level agents (Flash and Pro) remain platform-agnostic.

### BaseDeviceDriver
The `BaseDeviceDriver` is the fundamental abstract base class that defines the contract for all device interactions. It specifies methods for input (tap, swipe, text), screen capture, and app lifecycle management.

| Method | Description |
| :--- | :--- |
| `connect()` / `disconnect()` | Lifecycle management for device sessions. |
| `get_screen_data()` | Returns a `ScreenData` object containing screenshot and UI hierarchy. |
| `tap(x, y)` | Performs a single point touch. |
| `swipe(x1, y1, x2, y2)` | Performs a drag gesture between two points. |
| `input_text(text)` | Injects text into the focused element. |
| `press_key(keycode)` | Sends hardware/system key events (Home, Back, etc.). |

Sources:
- `BaseDeviceDriver` definition: [artemis/drivers/base.py:28-144]()
- `ScreenData` model: [artemis/drivers/base.py:151-163]()

### UnifiedMobileController
The `UnifiedMobileController` serves as a high-level wrapper around drivers, providing a unified interface for mobile device interactions. While drivers handle the "how" (e.g., ADB commands), the controller handles the "what" (logical actions like tapping elements or performing swipes). It also orchestrates video recording.

The `UnifiedMobileController` initializes with an `ArtemisContext` and obtains a `BaseDeviceDriver` instance via the driver factory. It exposes methods for various interactions, delegating the actual execution to the underlying driver.

Key methods include:
- `tap_at(x, y, ...)`: Taps at specific coordinates. [artemis/controllers/unified_controller.py:101-120]()
- `tap_percentage(x_percent, y_percent, ...)`: Taps at percentage-based coordinates. [artemis/controllers/unified_controller.py:121-137]()
- `tap_element(resource_id, text, ...)`: Taps a UI element identified by resource ID or text. [artemis/controllers/unified_controller.py:138-159]()
- `swipe_coords(...)`, `swipe_percentage(...)`, `swipe_request(...)`: Various methods for performing swipe gestures. [artemis/controllers/unified_controller.py:160-193]()
- `start_video_recording(...)`, `stop_video_recording(...)`: Manages the lifecycle of video recording sessions. [artemis/controllers/unified_controller.py:250-300]()
- `get_video_clip(...)`: Extracts a specific segment from a recorded video. [artemis/controllers/unified_controller.py:700-740]()

Sources:
- `UnifiedMobileController` class: [artemis/controllers/unified_controller.py:64-884]()
- `TapOutput` model: [artemis/controllers/types.py:37]()

## AndroidAdbDriver Implementation

The `AndroidAdbDriver` is the primary production driver for Android devices. It utilizes `adbutils` for shell command execution and `UIAutomatorClient` for advanced screen perception.

### Input Execution
Input commands are primarily executed via ADB shell commands to minimize latency:
- **Taps:** Executed via `input tap x y` [artemis/drivers/android/adb_driver.py:246-248]().
- **Multi-taps:** Optimized by chaining commands with `&& sleep` to avoid shell spawning overhead [artemis/drivers/android/adb_driver.py:252-255]().
- **Key Events:** Maps string constants (e.g., "back") to Android integer keycodes (e.g., 4) [artemis/drivers/android/adb_driver.py:38-47]().
- **Text Input:** Uses `adb shell input text` after escaping special characters. [artemis/drivers/android/adb_driver.py:260-262]()

### Screen Data Pipeline
The driver implements a multi-stage fallback mechanism for capturing the device state:
1. **Direct UIAutomatorClient:** Attempts to get both screenshot and XML in a single call via `_ui_adb_client.get_screen_data()` [artemis/drivers/android/adb_driver.py:133-158](). This method is preferred as it can provide both data types efficiently.
2. **ADB Screenshot Fallback:** If the UI client fails or doesn't provide a screenshot, it falls back to `self.device.screenshot()` using `adbutils`. [artemis/drivers/android/adb_driver.py:161-170]()
3. **Hierarchy Parsing:** XML hierarchies are parsed into a flat list of element dictionaries using `_parse_hierarchy_xml_to_elements` from `UIAutomatorClient`. [artemis/drivers/android/adb_driver.py:150-152]()

### Video Recording
The driver manages `scrcpy` processes for real-time video capture. It builds recording commands that include output path, format, and video bit rate. The `build_scrcpy_record_command` utility function is used for this purpose. [artemis/drivers/android/adb_driver.py:31-32]()

Sources:
- `AndroidAdbDriver` class: [artemis/drivers/android/adb_driver.py:72-507]()
- ADB Keycode Mapping: [artemis/drivers/android/adb_driver.py:38-47]()
- Screenshot Logic: [artemis/drivers/android/adb_driver.py:121-176]()
- `_escape_for_adb_text` function: [artemis/drivers/android/adb_driver.py:50-69]()
- `build_scrcpy_record_command` function: [artemis/utils/video.py:61-89]()

## AndroidDeviceController Logic

The `AndroidDeviceController` provides orchestration logic that sits above the raw driver.

### Intelligent Text Input
The controller implements a tiered strategy for text input to ensure reliability across different keyboard states and character sets:
1. **Tier 1 (Clipboard):** Attempts to set the device clipboard and send `KEYCODE_PASTE` (279). This is the most reliable method for multiline text and special characters. [artemis/controllers/android_controller.py:168-183]()
2. **Tier 2 (ADB Fallback):** If clipboard injection fails, it uses `adb shell input text`, escaping special characters to prevent shell injection. [artemis/controllers/android_controller.py:192-206]()

### System Orchestration
The controller handles high-level Android interactions:
- **App Management:** Launching and stopping packages via `monkey` or `am force-stop`. [artemis/controllers/android_controller.py:218-239]()
- **Keyboard Dismissal:** Specifically handles the "Back" key logic to close soft keyboards. [artemis/controllers/android_controller.py:241-248]()

Sources:
- `AndroidDeviceController` class: [artemis/controllers/android_controller.py:62-248]()
- Input Text Tiers: [artemis/controllers/android_controller.py:159-206]()

## Driver Factory

The `artemis.drivers.factory` module is responsible for instantiating the correct `BaseDeviceDriver` based on the current `ArtemisContext` and environment variables.

The `create_driver` function determines which driver to use:
1. **Cloud Mode:** If `ARTEMIS_CLOUD_MODE` is set, it uses `RemoteAdbClient` and `RemoteUIAutomatorClient` for cloud-based device interaction. [artemis/drivers/factory.py:39-47]()
2. **Mock Mode:** If `ARTEMIS_MOCK_DRIVER` is set or the device context specifies "mock" platform, it returns a `MockDeviceDriver`. [artemis/drivers/factory.py:50-58]()
3. **Default Android:** Otherwise, it defaults to `AndroidAdbDriver`, initializing `AdbClient` if not already present in the context. [artemis/drivers/factory.py:61-72]()

The `get_driver` function provides a cached accessor to ensure only one driver instance is created per context. [artemis/drivers/factory.py:75-80]()

### Driver Factory Logic
```mermaid
graph TD
    A[get_driver(ctx)] --> B{Is _active_driver in ctx?};
    B -- Yes --> C[Return ctx._active_driver];
    B -- No --> D[create_driver(ctx)];
    D --> E{ARTEMIS_CLOUD_MODE == "1"?};
    E -- Yes --> F[Instantiate RemoteAdbClient/RemoteUIAutomatorClient];
    E -- No --> G{ctx.device.mobile_platform == "mock" OR ARTEMIS_MOCK_DRIVER == "1"?};
    G -- Yes --> H[Instantiate MockDeviceDriver];
    G -- No --> I[Instantiate AndroidAdbDriver];
    I --> J[Initialize AdbClient if None];
    H --> K[Set ctx._active_driver = driver];
    F --> K;
    J --> K;
    K --> C;
```
Sources:
- `create_driver` function: [artemis/drivers/factory.py:34-72]()
- `get_driver` function: [artemis/drivers/factory.py:75-80]()
- `MockDeviceDriver` usage: [artemis/drivers/factory.py:50-58]()
- `AndroidAdbDriver` usage: [artemis/drivers/factory.py:61-72]()

## Data Flow: Natural Language to Code Entity Space

The following diagrams illustrate how high-level system concepts map to specific code entities and how data flows through the driver stack.

### Entity Mapping: Perception & Action
This diagram bridges the conceptual "Device Interaction" to the specific classes and methods that handle them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'What is on the screen?'"]
        B["'Tap the Login button'"]
        C["'Type my password'"]
        D["'Start video recording'"]
    end

    subgraph "Code Entity Space (artemis.drivers & artemis.controllers)"
        A --> ADG["AndroidAdbDriver.get_screen_data()"]
        ADG --> UCG["UIAutomatorClient.get_screen_data()"]
        UCG --> UFS["UIAutomatorScreenData (Model)"]
        
        B --> UCT["UnifiedMobileController.tap_element()"]
        UCT --> ADT["AndroidAdbDriver.tap()"]
        ADT --> ADB_TAP["adbutils.AdbDevice.shell('input tap...')"]
        
        C --> UCI["UnifiedMobileController.input_text()"]
        UCI --> ADI["AndroidAdbDriver.input_text()"]
        ADI --> ADB_TEXT["adbutils.AdbDevice.shell('input text...')"]
        
        D --> UCSR["UnifiedMobileController.start_video_recording()"]
        UCSR --> ADSR["AndroidAdbDriver.start_video_recording()"]
        ADSR --> BSCR["build_scrcpy_record_command()"]
        BSCR --> SCRCPY_PROC["asyncio.subprocess.Process (scrcpy)"]
    end
```
Sources:
- `get_screen_data`: [artemis/drivers/android/adb_driver.py:121-122]()
- `UIAutomatorScreenData`: [artemis/clients/ui_automator_client.py:64-73]()
- `UnifiedMobileController.tap_element`: [artemis/controllers/unified_controller.py:138-159]()
- `AndroidAdbDriver.tap`: [artemis/drivers/android/adb_driver.py:246-248]()
- `UnifiedMobileController.input_text`: [artemis/controllers/unified_controller.py:200-209]()
- `AndroidAdbDriver.input_text`: [artemis/drivers/android/adb_driver.py:260-262]()
- `UnifiedMobileController.start_video_recording`: [artemis/controllers/unified_controller.py:250-300]()
- `AndroidAdbDriver.start_video_recording`: [artemis/drivers/android/adb_driver.py:310-320]()
- `build_scrcpy_record_command`: [artemis/utils/video.py:61-89]()

### Data Flow: Screen Perception Pipeline
This diagram tracks how raw device pixels and XML are transformed into structured data used by the agents.

```mermaid
graph LR
    subgraph "Device Layer"
        P["Physical Device / Emulator"]
    end

    subgraph "Driver Layer (AndroidAdbDriver)"
        SC["Capture Screenshot (PNG)"]
        XML["Dump Hierarchy (XML)"]
    end

    subgraph "Client Layer (UIAutomatorClient)"
        PARSE["_parse_hierarchy_xml_to_elements"]
        B64["base64.b64encode"]
    end

    subgraph "Data Models"
        SDR["ScreenDataResponse Object"]
    end

    P -- "ADB Protocol" --> SC
    P -- "UIAutomator2 Protocol" --> XML
    XML --> PARSE
    SC --> B64
    PARSE --> SDR
    B64 --> SDR
```
Sources:
- XML Parsing: [artemis/clients/ui_automator_client.py:76-156]()
- Base64 Conversion: [artemis/drivers/android/adb_driver.py:167-168]()
- Driver Orchestration: [artemis/drivers/android/adb_driver.py:121-209]()
- `ScreenDataResponse` model: [artemis/controllers/device_controller.py:45-54]()

## Mocking for Testing

For unit testing and CI environments, Artemis provides a `MockDeviceDriver`. This implementation simulates a device without requiring a physical connection or ADB.

- **Action History:** Every call to `tap`, `swipe`, or `input_text` is recorded in an internal `action_history` list for assertion. [artemis/drivers/mock/mock_driver.py:100-101]()
- **State Simulation:** It returns a static 1x1 pixel PNG by default to satisfy vision-based components during tests. [artemis/drivers/mock/mock_driver.py:130-131]()
- **Element Discovery:** Supports mocking `find_element` by returning predefined coordinates and bounds. [artemis/drivers/mock/mock_driver.py:180-181]()

Sources:
- `MockDeviceDriver` class: [artemis/drivers/mock/mock_driver.py:27-198]()
- Mock Driver `action_history`: [artemis/drivers/mock/mock_driver.py:100-101]()
- Mock `get_screen_data`: [artemis/drivers/mock/mock_driver.py:128-131]()
- Mock `find_element`: [artemis/drivers/mock/mock_driver.py:179-181]()

---

# Page: UIAutomator Client & Screen Data Pipeline

# UIAutomator Client & Screen Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/clients/screen_client_factory.py](artemis/clients/screen_client_factory.py)
- [artemis/clients/ui_automator_client.py](artemis/clients/ui_automator_client.py)
- [artemis/drivers/android/hierarchy.py](artemis/drivers/android/hierarchy.py)
- [artemis/sdk/agent.py](artemis/sdk/agent.py)
- [artemis/utils/logger.py](artemis/utils/logger.py)
- [artemis/utils/ui_hierarchy.py](artemis/utils/ui_hierarchy.py)
- [tests/unit/utils/test_ui_hierarchy.py](tests/unit/utils/test_ui_hierarchy.py)

</details>



The UIAutomator Client and Screen Data Pipeline form the perception backbone of Artemis. This subsystem is responsible for extracting structural (XML) and visual (Screenshot) data from Android devices, ensuring the device remains awake during operations, and handling conflicts with external automation frameworks like Maestro.

## UIAutomatorClient Overview

The `UIAutomatorClient` class provides a high-level interface to the `uiautomator2` library, specialized for Artemis's requirements. It manages the connection lifecycle, ensures the device is in a ready state, and provides a unified method for retrieving comprehensive screen data.

### Connection Lifecycle & Conflict Detection
Before establishing a connection, the client performs several safety checks:
1.  **Maestro Conflict Detection**: Maestro and UIAutomator2 often conflict because they both attempt to control the Android `AccessibilityService`. The client checks for the `dev.mobile.maestro` package and uninstalls it if found to prevent connection hangs [artemis/clients/ui_automator_client.py:47-48](), [artemis/clients/ui_automator_client.py:231-255]().
2.  **Awake Service Enrollment**: Upon connection, the client calls `ensure_device_awake()` to enroll the device in a heartbeat strategy, preventing the screen from dimming or sleeping during task execution [artemis/clients/ui_automator_client.py:274-278]().
3.  **Lazy Connection**: The client maintains a `_device` instance, which is instantiated only when needed via `_ensure_connected()` [artemis/clients/ui_automator_client.py:260-288]().

### Screen Data Pipeline Diagram
The following diagram bridges the **Natural Language Space** (Perception) to the **Code Entity Space** (`UIAutomatorClient`).

```mermaid
graph TD
    subgraph "Perception Layer"
        A["get_screen_data()"] --> B["_ensure_connected()"]
        B --> C["_ensure_maestro_not_installed()"]
        B --> D["ensure_device_awake()"]
    end

    subgraph "Data Extraction"
        E["u2.Device.dump_hierarchy()"] --> F["_parse_hierarchy_xml_to_elements()"]
        G["u2.Device.screenshot()"] --> H["_pil_to_base64()"]
    end

    F --> I["UIAutomatorScreenData"]
    H --> I
    
    subgraph "Models"
        I["UIAutomatorScreenData Class"]
        J["ScreenDataResponse Class"]
    end

    I --> K["AndroidDeviceController.get_screen_data()"]
    K --> J
```
**Sources:** [artemis/clients/ui_automator_client.py:290-320](), [artemis/controllers/android_controller.py:133-147](), [artemis/drivers/android/adb_driver.py:121-159]()

## Screen Client Factory

The `create_screen_client` function in `artemis/clients/screen_client_factory.py` is responsible for selecting the appropriate UI hierarchy backend based on configuration. It supports three modes: `auto`, `helper`, and `uiautomator` [artemis/clients/screen_client_factory.py:104-128]().

### Backend Resolution and Fallback
The `FallbackScreenClient` class provides a robust mechanism for screen data retrieval, prioritizing the Accessibility Helper and falling back to UIAutomator2 if the helper fails [artemis/clients/screen_client_factory.py:130-161]().

```mermaid
graph TD
    A[create_screen_client(device_id, backend_type)] --> B{resolve_backend(backend_type)}
    B -- "auto" --> C[FallbackScreenClient]
    B -- "helper" --> D[AccessibilityClient]
    B -- "uiautomator" --> E[UIAutomatorClient]

    C -- "Helper fails" --> F[UIAutomatorClient (fallback)]
    C -- "Helper recovers" --> D
    D -- "get_screen_data()" --> G[AccessibilityClient.get_screen_data()]
    E -- "get_screen_data()" --> H[UIAutomatorClient.get_screen_data()]
    F -- "get_screen_data()" --> H

    subgraph "FallbackScreenClient Logic"
        C --> C1{Is Helper down?}
        C1 -- Yes, and retry_after elapsed --> C2[Try Helper]
        C1 -- No, or retry_after not elapsed --> C3[Use UIAutomatorClient]
        C2 -- HelperUnavailable --> C4[Mark Helper down, use UIAutomatorClient]
        C2 -- Success --> C5[Use Helper]
        C3 --> H
        C4 --> H
        C5 --> G
    end
```
**Sources:** [artemis/clients/screen_client_factory.py:104-128](), [artemis/clients/screen_client_factory.py:130-161](), [artemis/clients/screen_client_factory.py:200-240]()

## Screen Data Models

Artemis uses structured Pydantic models to pass screen information across the pipeline.

| Model | Source | Purpose |
| :--- | :--- | :--- |
| `UIAutomatorScreenData` | `ui_automator_client.py` | Raw output from the UIAutomator2 client, including base64 image, raw XML, and flattened elements [artemis/clients/ui_automator_client.py:68-73](). |
| `ScreenData` | `drivers/base.py` | Abstract driver-level representation of screen state. |
| `ScreenDataResponse` | `controllers/types.py` | The final schema returned by the `MobileDeviceController` to the Agent nodes. |
| `ElementBounds` | `artemis/utils/ui_hierarchy.py` | Pydantic model representing the bounding box of a UI element [artemis/utils/ui_hierarchy.py:130-136](). |
| `Point` | `artemis/utils/ui_hierarchy.py` | Pydantic model representing an (x, y) coordinate [artemis/utils/ui_hierarchy.py:124-127](). |

**Sources:** [artemis/clients/ui_automator_client.py:68-73](), [artemis/utils/ui_hierarchy.py:124-127](), [artemis/utils/ui_hierarchy.py:130-136]()

## Hierarchy Parsing and Flattening

Android's UI hierarchy is natively a nested XML structure. Artemis flattens this into a list of dictionaries to simplify processing for LLM context and filtering.

### XML Processing Logic
The function `_parse_hierarchy_xml_to_elements` recursively traverses the XML tree and extracts key attributes for every node [artemis/clients/ui_automator_client.py:76-159]():
*   **Identification**: `resource-id`, `class`, `package`.
*   **Content**: `text`, `content-desc` (mapped to `accessibilityText`).
*   **Geometry**: `bounds` string is parsed into a `parsed_bounds` dictionary containing `left`, `top`, `right`, and `bottom` [artemis/clients/ui_automator_client.py:123-130]().
*   **State**: `checkable`, `checked`, `clickable`, `enabled`, `focusable`, `focused`, `scrollable`, `long-clickable`, `password`, `selected` [artemis/clients/ui_automator_client.py:137-148]().

A separate `parse_ui_hierarchy` function in `artemis/drivers/android/hierarchy.py` also processes XML, extracting a simplified set of attributes including `text`, `resource_id`, `class`, `clickable`, `bounds`, and `center` [artemis/drivers/android/hierarchy.py:25-59](). This function filters out zero-area nodes [artemis/drivers/android/hierarchy.py:42-43]().

### Utility Functions for Hierarchy
Several utility functions in `artemis/utils/ui_hierarchy.py` assist in working with the flattened hierarchy:
*   `find_element_by_resource_id()`: Locates an element by its `resource-id`, optionally by index, and supports both flattened and "rich" (nested) hierarchies [artemis/utils/ui_hierarchy.py:55-93]().
*   `is_element_focused()`: Checks if an element is focused [artemis/utils/ui_hierarchy.py:96-97]().
*   `get_element_text()`: Retrieves the `text` or `hintText` of an element [artemis/utils/ui_hierarchy.py:100-103]().
*   `text_input_is_empty()`: Determines if a text input field is empty, considering its text and hint text [artemis/utils/ui_hierarchy.py:51-52]().
*   `get_bounds_for_element()`: Extracts `ElementBounds` from an element dictionary [artemis/utils/ui_hierarchy.py:158-166]().

**Sources:** [artemis/clients/ui_automator_client.py:76-159](), [artemis/drivers/android/hierarchy.py:25-59](), [artemis/utils/ui_hierarchy.py:51-52](), [artemis/utils/ui_hierarchy.py:55-93](), [artemis/utils/ui_hierarchy.py:96-97](), [artemis/utils/ui_hierarchy.py:100-103](), [artemis/utils/ui_hierarchy.py:158-166]()

## Screenshot Capture Fallback Chain

Capturing the screen is critical for vision-based agents. Artemis implements a multi-tier fallback mechanism in the `AndroidAdbDriver` to ensure a visual is always available.

```mermaid
flowchart TD
    Start["Request Screen Data"] --> T1["Tier 1: UIAutomatorClient.get_screen_data()"]
    T1 -- Success --> End["Return UIAutomatorScreenData"]
    T1 -- Failure --> T2["Tier 2: AdbDevice.screenshot() (PIL)"]
    
    T2 -- Success --> Save["Convert PIL to PNG & Base64"]
    Save --> End
    
    T2 -- Failure --> T3["Tier 3: Headless Fallback"]
    T3 --> Default["Return 1x1 Transparent Pixel"]
    Default --> End
```
**Sources:** [artemis/drivers/android/adb_driver.py:133-175](), [artemis/clients/ui_automator_client.py:322-340]()

## Text Input Pipeline

Artemis provides a robust text input system that avoids common IME (Input Method Editor) issues like auto-correct or keyboard obstruction.

1.  **Tier 1: Clipboard Injection**: The `AndroidDeviceController` first attempts to set the system clipboard via `ui_adb_client.set_clipboard()` and then sends `KEYCODE_PASTE` (279). This is the most reliable method for long strings and special characters [artemis/controllers/android_controller.py:168-183]().
2.  **Tier 2: ADB Fallback**: If clipboard injection fails, it falls back to `adb shell input text`. This method escapes special shell characters and replaces spaces with `%s` to satisfy ADB requirements [artemis/drivers/android/adb_driver.py:50-69](), [artemis/controllers/android_controller.py:192-210]().

## Key Functions and Classes

### `UIAutomatorClient`
Located in `artemis/clients/ui_automator_client.py`.
*   `get_screen_data()`: Orchestrates hierarchy dumping and screenshot capture [artemis/clients/ui_automator_client.py:290-320]().
*   `set_clipboard(text)`: Injects text into the device clipboard [artemis/clients/ui_automator_client.py:349-361]().
*   `_ensure_maestro_not_installed()`: Checks for and removes conflicting Maestro packages [artemis/clients/ui_automator_client.py:231-255]().

### `AndroidAdbDriver`
Located in `artemis/drivers/android/adb_driver.py`.
*   `get_screen_data(skip_settling)`: High-level driver method that calls the UI client and handles image encoding fallbacks [artemis/drivers/android/adb_driver.py:121-188]().

### `AndroidDeviceController`
Located in `artemis/controllers/android_controller.py`.
*   `input_text(text)`: Implements the multi-tier text entry strategy [artemis/controllers/android_controller.py:159-190]().

### `FallbackScreenClient`
Located in `artemis/clients/screen_client_factory.py`.
*   Manages the dynamic selection and fallback between `AccessibilityClient` and `UIAutomatorClient` [artemis/clients/screen_client_factory.py:130-161]().

**Sources:**
*   [artemis/clients/ui_automator_client.py]()
*   [artemis/drivers/android/adb_driver.py]()
*   [artemis/controllers/android_controller.py]()
*   [artemis/clients/screen_client_factory.py]()
*   [artemis/utils/ui_hierarchy.py]()
*   [tests/unit/utils/test_ui_hierarchy.py]()

---

# Page: Video Recording & Segment Management

# Video Recording & Segment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/agents/video_analyzer/audio_native.py](artemis/agents/video_analyzer/audio_native.py)
- [artemis/agents/video_analyzer/chunk_conversation.py](artemis/agents/video_analyzer/chunk_conversation.py)
- [artemis/agents/video_analyzer/chunk_native.py](artemis/agents/video_analyzer/chunk_native.py)
- [artemis/agents/video_analyzer/gemini_files.py](artemis/agents/video_analyzer/gemini_files.py)
- [artemis/agents/video_analyzer/native_coordinator.py](artemis/agents/video_analyzer/native_coordinator.py)
- [artemis/agents/video_analyzer/universal_engine.py](artemis/agents/video_analyzer/universal_engine.py)
- [artemis/agents/video_analyzer/universal_tools.py](artemis/agents/video_analyzer/universal_tools.py)
- [artemis/agents/video_analyzer/video_analyzer.py](artemis/agents/video_analyzer/video_analyzer.py)
- [artemis/controllers/unified_controller.py](artemis/controllers/unified_controller.py)
- [artemis/utils/media.py](artemis/utils/media.py)
- [artemis/utils/recorder.py](artemis/utils/recorder.py)
- [artemis/utils/video.py](artemis/utils/video.py)

</details>



This page documents the lifecycle of video recording within Artemis, specifically focusing on the `scrcpy`-based implementation for Android, the management of recording segments, and the post-processing pipeline used for temporal verification by the `VideoAnalyzer`.

## Recording Lifecycle & scrcpy Integration

Artemis uses `scrcpy` to capture high-quality, low-latency video of the device screen. The recording is managed through the `UnifiedMobileController` and `AndroidAdbDriver`, which supervise the `scrcpy` process and handle its output.

### Session Management
The system tracks active recordings using the `RecordingSession` model [artemis/utils/video.py:147-173](). A global registry `_active_recordings` [artemis/utils/video.py:194-194]() stores these sessions, keyed by `device_id`.

| Entity | Role |
| :--- | :--- |
| `RecordingSession` | Tracks process handles, start times, segment paths, and rotation state [artemis/utils/video.py:147-173](). |
| `UnifiedMobileController` | Orchestrates starting and stopping sessions via the driver [artemis/controllers/unified_controller.py:64-66](). |
| `AndroidAdbDriver` | Manages the actual `asyncio.subprocess.Process` for `scrcpy` [artemis/drivers/android/adb_driver.py:89-90](). |

### Process Execution
The `scrcpy` command is built using `build_scrcpy_record_command` [artemis/utils/video.py:61-89](), which defaults to the `mkv` format to ensure stream integrity even if the process is interrupted. A key feature is `--capture-orientation=@`, which locks the recording orientation to the state at process start [artemis/utils/video.py:88-88]().

The `await_scrcpy_first_frame` function [artemis/utils/video.py:92-127]() is used to estimate when the first frame of a `scrcpy` recording reaches the host, by monitoring `SCRCPY_RECORDING_STARTED_MARKER` in the process output.

**Entity Relationship: Video Control Flow**
```mermaid
graph TD
    A["UnifiedMobileController.start_video_recording"] --> B["AndroidAdbDriver.start_video_recording"]
    B --> C["build_scrcpy_record_command"]
    C --> D["asyncio.create_subprocess_exec(scrcpy)"]
    D --> E["await_scrcpy_first_frame"]
    E --> F["RecordingSession (Generation Tracking)"]
    F --> G["DataEngine.add_video_recording_record"]
```
Sources: [artemis/controllers/unified_controller.py:64-66](), [artemis/drivers/android/adb_driver.py:89-90](), [artemis/utils/video.py:61-89](), [artemis/utils/video.py:92-127](), [artemis/utils/video.py:147-173]()

## Segment Management & Rotation Handling

Android screen recordings are subject to resolution changes when the device rotates. To maintain a valid video stream, Artemis monitors device rotation and restarts the recording process when a change is detected.

### Rotation Monitoring
The `RecordingSession` tracks the `android_rotation` state [artemis/utils/video.py:165-165](). When a rotation occurs, the current `scrcpy` process is signaled to stop, flushing its buffer, and a new segment is started.

### Segment Concatenation
Because a single task may span multiple segments (due to rotation or the `ANDROID_MAX_RECORDING_DURATION_SECONDS` limit), the system provides utilities to merge these clips:
*   **`concatenate_videos`**: Uses FFmpeg's `concat` demuxer to join segments without re-encoding where possible [artemis/utils/video.py:400-439]().
*   **`cleanup_video_segments`**: Removes temporary `.mkv` or `.mp4` chunks after a final normalized video is produced [artemis/utils/video.py:442-454]().

Sources: [artemis/utils/video.py:147-173](), [artemis/utils/video.py:400-439](), [artemis/utils/video.py:442-454]()

## FFmpeg Processing & Normalization

Raw `scrcpy` output is often in MKV format with variable frame rates or changing dimensions. Artemis normalizes these into standard MP4 files for browser playback and AI analysis.

### MP4 Normalization
The `normalize_recording_to_mp4` function [artemis/utils/video.py:457-509]() ensures the output has:
1.  **Fixed Canvas**: Uses a `scale` and `pad` filter to force all frames into a consistent resolution (e.g., 1080x1920) regardless of source orientation [artemis/utils/video.py:470-474]().
2.  **Constant Frame Rate (CFR)**: Forced to 30 FPS to ensure temporal accuracy during analysis [artemis/utils/video.py:491-492]().
3.  **H.264 Encoding**: Uses `libx264` with the `veryfast` preset for compatibility [artemis/utils/video.py:494-496]().

### Temporal Trimming
To allow the `VideoAnalyzer` to inspect specific time ranges (e.g., "what happened during the last swipe?"), the system uses `trim_video` [artemis/utils/video.py:512-544](). This function performs fast seeking using `-ss` before the input `-i` to minimize processing time [artemis/utils/video.py:524-528]().

**Code Space: Normalization Logic**
```mermaid
graph LR
    subgraph "artemis/utils/video.py"
        N["normalize_recording_to_mp4"]
        T["trim_video"]
        C["concatenate_videos"]
    end
    
    Source[".mkv segments"] --> C
    C --> N
    N -->|"video_filter (scale/pad)"| Final[".mp4 (Standardized)"]
    Final --> T
    T --> Analyzer["VideoAnalyzer Sub-Agent"]
```
Sources: [artemis/utils/video.py:457-509](), [artemis/utils/video.py:512-544](), [artemis/utils/video.py:470-474](), [artemis/utils/video.py:400-439]()

## VideoAnalyzer Integration

The `VideoAnalyzer` specialist agent utilizes these recorded segments to perform temporal verification.

### Frame Extraction
For detailed visual grounding, Artemis extracts specific frames at requested timestamps using `extract_frames_at_timestamps` [artemis/utils/video.py:600-639](). This uses `cv2.VideoCapture` to seek to specific milliseconds and retrieve high-quality JPEGs for the LLM. `extract_keyframes_from_video` [artemis/utils/video.py:547-597]() is used to get a representative set of frames from a video.

### Timeline Clips
When the `VideoAnalyzer` needs to see a sequence of events, `render_timeline_clip` [artemis/utils/video.py:642-709]() creates a short, low-resolution MP4 snippet. This function is capable of spanning multiple underlying recording segments by calculating relative offsets across the `RecordingSession.android_video_segments` list [artemis/utils/video.py:162-162]().

| Function | Purpose |
| :--- | :--- |
| `extract_audio_from_video` | Pulls AAC/MP3 streams for multi-modal analysis [artemis/utils/video.py:712-750](). |
| `get_screen_data` | Concurrently captures a screenshot and UI hierarchy while recording is active [artemis/drivers/android/adb_driver.py:121-131](). |
| `VideoRecordingResult` | Returns metadata including `actual_start_relative_time` and `duration_seconds` to the caller [artemis/utils/video.py:175-191](). |
| `compress_video_for_api` | Compresses video files for efficient upload to APIs like Gemini File API [artemis/utils/video.py:753-800](). |

The `VideoAnalyzer` agent [artemis/agents/video_analyzer/video_analyzer.py:149-151]() uses these video utilities to process and analyze video segments. It can operate in different modes, including "static" and "agentic" [artemis/agents/video_analyzer/video_analyzer.py:173-174](). The `_invoke_with_retry` function [artemis/agents/video_analyzer/video_analyzer.py:101-147]() provides a robust retry mechanism for video processing operations.

The `VideoAnalyzer` interacts with the Gemini File API for video uploads and processing. `gemini_files.upload_and_poll_file` [artemis/agents/video_analyzer/gemini_files.py:112-162]() handles uploading media files and polling their status until they are active. `gemini_files.cleanup_abandoned_gemini_files` [artemis/agents/video_analyzer/gemini_files.py:35-98]() is a routine for cleaning up expired cloud video files.

The `VideoAnalyzer` can run in a native Gemini coordinator loop (`native_coordinator.run_native` [artemis/agents/video_analyzer/native_coordinator.py:58-157]()) or use a universal (OpenAI-compatible/LangChain) engine (`universal_engine.exec_single_chunk_universal` [artemis/agents/video_analyzer/universal_engine.py:49-105]()). Sub-agents are spawned to analyze video chunks, with their conversations managed by `chunk_conversation._run_native_chunk_conversation` [artemis/agents/video_analyzer/chunk_conversation.py:83-92]().

Sources: [artemis/utils/video.py:600-639](), [artemis/utils/video.py:547-597](), [artemis/utils/video.py:642-709](), [artemis/utils/video.py:147-173](), [artemis/utils/video.py:712-750](), [artemis/drivers/android/adb_driver.py:121-131](), [artemis/utils/video.py:175-191](), [artemis/utils/video.py:753-800](), [artemis/agents/video_analyzer/video_analyzer.py:149-151](), [artemis/agents/video_analyzer/video_analyzer.py:173-174](), [artemis/agents/video_analyzer/video_analyzer.py:101-147](), [artemis/agents/video_analyzer/gemini_files.py:112-162](), [artemis/agents/video_analyzer/gemini_files.py:35-98](), [artemis/agents/video_analyzer/native_coordinator.py:58-157](), [artemis/agents/video_analyzer/universal_engine.py:49-105](), [artemis/agents/video_analyzer/chunk_conversation.py:83-92]()

---

# Page: Device Runtime & Concurrency

# Device Runtime & Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/admin_console/core/state.py](apps/admin_console/core/state.py)
- [apps/admin_console/routers/system.py](apps/admin_console/routers/system.py)
- [artemis/core/diagnostics/adb_keys.py](artemis/core/diagnostics/adb_keys.py)
- [artemis/core/diagnostics/emulator_manager.py](artemis/core/diagnostics/emulator_manager.py)
- [artemis/core/diagnostics/engine.py](artemis/core/diagnostics/engine.py)
- [artemis/runtime/__init__.py](artemis/runtime/__init__.py)
- [artemis/runtime/awake_lease.py](artemis/runtime/awake_lease.py)
- [artemis/runtime/awake_service.py](artemis/runtime/awake_service.py)
- [artemis/runtime/device_pool.py](artemis/runtime/device_pool.py)
- [artemis/runtime/server_lifecycle.py](artemis/runtime/server_lifecycle.py)
- [tests/unit/admin_console/test_task_device_readiness.py](tests/unit/admin_console/test_task_device_readiness.py)
- [tests/unit/core/test_diagnostics.py](tests/unit/core/test_diagnostics.py)
- [tests/unit/runtime/test_awake_service.py](tests/unit/runtime/test_awake_service.py)
- [tests/unit/runtime/test_device_lock.py](tests/unit/runtime/test_device_lock.py)
- [tests/unit/runtime/test_device_pool.py](tests/unit/runtime/test_device_pool.py)
- [tests/unit/test_ui_automator_client_awake.py](tests/unit/test_ui_automator_client_awake.py)

</details>



The Artemis Device Runtime layer provides a robust, cross-process infrastructure for managing Android device access, ensuring execution safety through filesystem-based locking, and maintaining device availability via persistent awake policies. This subsystem allows Artemis to scale from a single CLI tool to a multi-user daemon environment without resource conflicts.

## Device Execution Lock & Mutex

Artemis uses a filesystem-based FIFO (First-In-First-Out) mutex to manage device access. This ensures that only one task controls a specific physical or virtual device at a time, preventing overlapping ADB commands or conflicting UI interactions.

### Implementation Details
*   **Lock Mechanism**: Uses `.lock` files stored in a platform-specific temporary directory `[artemis/runtime/device_lock.py:65-70]()`.
*   **FIFO Queueing**: When multiple tasks request the same device, they create `.wait` tickets in a queue directory `[artemis/runtime/device_lock.py:73-78]()`. The system processes these in lexicographical order based on creation timestamps `[artemis/runtime/device_lock.py:238-245]()`.
*   **Stale Lock Detection**: The system uses `psutil` to verify if the PID recorded in a lock file is still active and matches the original process creation time `[artemis/runtime/device_lock.py:108-120]()`. If a process crashed without releasing a lock, the next requester automatically cleans it up `[artemis/runtime/device_lock.py:133-145]()`.

### Concurrency Modes
The `ConcurrencyMode` enum `[artemis/runtime/device_lock.py:46-51]()` defines two strategies:
1.  **`PER_DEVICE`**: Multiple tasks can run simultaneously as long as they target different device serials.
2.  **`GLOBAL`**: Only one task can run across the entire Artemis installation, regardless of how many devices are connected.

**Device Lock State Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTask["User starts Task"]
        WaitQueue["Waiting for Device"]
        Executing["Running on Device"]
    end

    subgraph "Code Entity Space"
        DeviceExecutionLock["DeviceExecutionLock.acquire()"]
        WaitFile["[serial]-[timestamp]-[token].wait"]
        LockFile["[serial].lock"]
        OwnerCheck["_owner_is_alive()"]
    end

    UserTask --> DeviceExecutionLock
    DeviceExecutionLock --> WaitFile
    WaitFile --> OwnerCheck
    OwnerCheck -- "Stale/None" --> LockFile
    LockFile --> Executing
    WaitFile -- "Busy" --> WaitQueue
    WaitQueue --> OwnerCheck
```
Sources: `[artemis/runtime/device_lock.py:46-145]()`, `[artemis/runtime/device_lock.py:238-245]()`

## Device Pool Management

The `DevicePool` class serves as the central registry for discovering and tracking the status of all connected Android devices.

*   **Discovery**: Queries devices via `adb devices -l` using both synchronous `[artemis/runtime/device_pool.py:102-123]()` and asynchronous `[artemis/runtime/device_pool.py:127-159]()` subprocess calls.
*   **Status Tracking**: Combines raw ADB output with active `DeviceExecutionLock` data to provide a `DeviceStatus` object `[artemis/runtime/device_pool.py:32-59]()`.
*   **Attributes**: Tracks serial, model, product, emulator status, and metadata about the current owner (PID, session ID, task description) `[artemis/runtime/device_pool.py:39-49]()`.
*   **Caching**: Implements a `CACHE_TTL` to avoid excessive `adb devices` calls, returning a recent snapshot if available `[artemis/runtime/device_pool.py:71-72]()`. It also uses `STALE_ON_ERROR_TTL` to serve stale data during temporary ADB server blips `[artemis/runtime/device_pool.py:74-76]()`.

Sources: `[artemis/runtime/device_pool.py:32-178]()`

## Awake Service & Screen Leases

To prevent automation failures caused by device sleep or lock screens, Artemis implements a multi-tiered "Keep Awake" strategy.

### Awake Strategies
1.  **USB Stay-On**: Attempts to set the Android global setting `stay_on_while_plugged_in` to `2` (USB) via `svc power stayon usb` `[artemis/runtime/awake_service.py:101-105]()`. This is the preferred method `[artemis/runtime/awake_service.py:87-94]()`.
2.  **Host Heartbeat**: If the USB policy cannot be applied, the service sends a "prime" heartbeat (a harmless `KEYCODE_UNKNOWN` input) every `AWAKE_HEARTBEAT_INTERVAL_SECONDS` (5 seconds) to keep the display active `[artemis/runtime/awake_service.py:142-149]()`.

### ScreenAwakeLease
The `ScreenAwakeLease` class manages cross-process ownership of the Android `SCREEN_BRIGHT_WAKE_LOCK`.
*   **Reference Counting**: Android's shell wake lock is ref-counted. The lease ensures that the first Artemis process acquires the lock, and subsequent processes only register their presence `[artemis/runtime/awake_lease.py:42-51]()`.
*   **Cleanup**: When the last active Artemis process exits, it drains the wake lock references to return the device to its normal power state `[artemis/runtime/awake_lease.py:270-283]()`.
*   **Mutex**: Uses a filesystem mutex (`self.mutex_path`) to synchronize access to the lease files and prevent race conditions during acquisition and release `[artemis/runtime/awake_lease.py:115-148]()`.
*   **Stale Lease Detection**: `_path_is_stale` checks if the process owning a lease file is still alive, cleaning up orphaned leases `[artemis/runtime/awake_lease.py:97-105]()`.

Sources: `[artemis/runtime/awake_service.py:33-150]()`, `[artemis/runtime/awake_lease.py:42-283]()`

## Daemon Client & Server Lifecycle

Artemis can run in **Standalone Mode** (direct execution) or **Daemon Mode** (task delegation to a background server).

### Daemon Interaction
*   **Auto-Spawning**: The `ensure_daemon_running` function checks for a listening server on `ARTEMIS_DAEMON_PORT` (default 8000) and spawns a detached background process if missing `[artemis/runtime/daemon_client.py:110-149]()`.
*   **Task Submission**: Tasks are submitted via a REST API (`POST /api/run`) using `submit_task_to_daemon` `[artemis/runtime/daemon_client.py:152-199]()`.
*   **Process Supervisor**: The `ProcessSupervisor` manages the lifecycle of the FastAPI server, handling graceful shutdowns and port conflict detection `[artemis/runtime/supervisor.py:30-80]()`.

### Server Metadata
The runtime persists server information (PID, port, start time, CWD, executable, command line, lifecycle token) to a `server_info.json` file `[artemis/runtime/server_lifecycle.py:52-74]()`. This allows the CLI to find and stop running servers even if they were started in a different terminal session `[artemis/runtime/server_lifecycle.py:105-131]()`. The `lifecycle_token` is used to authorize graceful shutdown requests `[artemis/runtime/server_lifecycle.py:138-148]()`.

### Stale Lock Detection in Server State
The `ServerState` class, used by the admin console, includes logic to prune finished runs and detect if processes associated with active runs or connections are still alive using `pid_is_alive` `[apps/admin_console/core/state.py:117-131]()`. This helps in accurately reporting busy devices and preventing resource leaks.

**Runtime Component Architecture**
```mermaid
graph LR
    subgraph "Client Layer"
        CLI["CLI / SDK"]
        DaemonClient["daemon_client.py"]
    end

    subgraph "Runtime Layer"
        Pool["DevicePool"]
        Lock["DeviceExecutionLock"]
        Awake["ScreenAwakeService"]
        Lifecycle["server_lifecycle.py"]
        ServerState["ServerState"]
    end

    subgraph "Hardware Layer"
        ADB["ADB Server"]
        Android["Android Device"]
    end

    CLI --> DaemonClient
    DaemonClient -- "REST API" --> Lifecycle
    Lifecycle --> Lock
    Lock --> Pool
    Pool --> ADB
    Awake --> ADB
    ADB --> Android
    Lifecycle -- "Updates" --> ServerState
    ServerState -- "Checks" --> Lock
```
Sources: `[artemis/runtime/daemon_client.py:110-199]()`, `[artemis/runtime/server_lifecycle.py:52-148]()`, `[artemis/runtime/supervisor.py:30-80]()`, `[apps/admin_console/core/state.py:117-131]()`

## Key Functions & Classes

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `DeviceExecutionLock` | Filesystem-based FIFO mutex for serial-specific access. | `[artemis/runtime/device_lock.py:54]()` |
| `DevicePool` | Discovers devices and tracks their busy/idle state. | `[artemis/runtime/device_pool.py:62]()` |
| `ScreenAwakeService` | Orchestrates USB stay-awake and heartbeat policies. | `[artemis/runtime/awake_service.py:179]()` |
| `ScreenAwakeLease` | Manages ref-counted shell wake locks across processes. | `[artemis/runtime/awake_lease.py:42]()` |
| `ensure_daemon_running` | Auto-spawns the background server if not present. | `[artemis/runtime/daemon_client.py:110]()` |
| `write_server_info` | Persists server runtime metadata to a well-known path. | `[artemis/runtime/server_lifecycle.py:55]()` |
| `read_server_info` | Reads and validates persisted server runtime metadata. | `[artemis/runtime/server_lifecycle.py:83]()` |
| `request_graceful_shutdown` | Sends a shutdown request to a running server using a lifecycle token. | `[artemis/runtime/server_lifecycle.py:127]()` |
| `ServerState` | Manages the runtime state of the admin console server, including active runs and connections. | `[apps/admin_console/core/state.py:23]()` |

Sources: `[artemis/runtime/device_lock.py:54]()`, `[artemis/runtime/device_pool.py:62]()`, `[artemis/runtime/awake_service.py:179]()`, `[artemis/runtime/awake_lease.py:42]()`, `[artemis/runtime/daemon_client.py:110]()`, `[artemis/runtime/server_lifecycle.py:55]()`, `[artemis/runtime/server_lifecycle.py:83]()`, `[artemis/runtime/server_lifecycle.py:127]()`, `[apps/admin_console/core/state.py:23]()`

---

# Page: Accessibility Helper & ADB Tunneling

# Accessibility Helper & ADB Tunneling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/agents/hopper/hopper.md](artemis/agents/hopper/hopper.md)
- [artemis/agents/hopper/hopper.py](artemis/agents/hopper/hopper.py)
- [artemis/agents/outputter/outputter.py](artemis/agents/outputter/outputter.py)
- [artemis/clients/accessibility_client.py](artemis/clients/accessibility_client.py)
- [artemis/clients/adb_tunnel.py](artemis/clients/adb_tunnel.py)
- [artemis/controllers/device_controller.py](artemis/controllers/device_controller.py)
- [packages/artemis-accessibility-helper/.gitignore](packages/artemis-accessibility-helper/.gitignore)
- [packages/artemis-accessibility-helper/ArtemisAccessibilityHelper.apk](packages/artemis-accessibility-helper/ArtemisAccessibilityHelper.apk)
- [packages/artemis-accessibility-helper/app/build.gradle.kts](packages/artemis-accessibility-helper/app/build.gradle.kts)
- [packages/artemis-accessibility-helper/app/src/main/AndroidManifest.xml](packages/artemis-accessibility-helper/app/src/main/AndroidManifest.xml)
- [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/A11yNode.java](packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/A11yNode.java)
- [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/ArtemisAccessibilityService.java](packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/ArtemisAccessibilityService.java)
- [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/CommandServer.java](packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/CommandServer.java)
- [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/DisplayUtils.java](packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/DisplayUtils.java)
- [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/GestureController.java](packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/GestureController.java)
- [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/HierarchyDumper.java](packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/HierarchyDumper.java)
- [packages/artemis-accessibility-helper/app/src/main/res/xml/accessibility_service_config.xml](packages/artemis-accessibility-helper/app/src/main/res/xml/accessibility_service_config.xml)
- [packages/artemis-accessibility-helper/build_apk.sh](packages/artemis-accessibility-helper/build_apk.sh)
- [tests/unit/clients/test_accessibility_client.py](tests/unit/clients/test_accessibility_client.py)

</details>



This page documents the Artemis Accessibility Helper, an Android application (APK) that runs on the device, and the Python components that interact with it. The Accessibility Helper provides a lightweight, conflict-free alternative to UIAutomator2 for interacting with Android devices. It exposes an HTTP API over loopback, which Artemis's `AccessibilityClient` uses, facilitated by an `AdbTunnel` for remote connections.

The helper is designed to run concurrently with other Android UI testing frameworks without monopolizing the `UiAutomationConnection` singleton. It focuses on providing robust UI hierarchy dumping and gesture execution.

## Artemis Accessibility Helper (On-Device APK)

The Artemis Accessibility Helper is an Android application (`.apk`) that runs directly on the target device. It is implemented in Java and leverages Android's AccessibilityService APIs to interact with the UI.

The helper's core components are:

*   **`ArtemisAccessibilityService`**: The main Accessibility Service that manages the lifecycle of the helper, starts the `CommandServer`, and configures the service's capabilities.
*   **`CommandServer`**: An embedded HTTP server that listens on a local loopback port (default `18888`) and exposes endpoints for UI hierarchy dumping and gesture execution.
*   **`HierarchyDumper`**: Responsible for capturing the UI hierarchy of the device.
*   **`GestureController`**: Handles the execution of gestures and text input.

### `ArtemisAccessibilityService`

This is the entry point for the on-device helper. It extends Android's `AccessibilityService` and is configured via `accessibility_service_config.xml` [packages/artemis-accessibility-helper/app/src/main/res/xml/accessibility_service_config.xml]().

Key functionalities:
*   **Lifecycle Management**: When the service is connected (`onServiceConnected()`) [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/ArtemisAccessibilityService.java:83-121](), it starts a foreground notification to resist low-memory killers and dynamically enforces `AccessibilityServiceInfo` flags for compatibility across various Android ROMs.
*   **Event Subscription**: It subscribes only to `AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED` events [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/ArtemisAccessibilityService.java:97](). This minimal subscription reduces CPU and battery usage, as the device is often idle between tasks.
*   **`CommandServer` Initialization**: It initializes and starts the `CommandServer` on `DEFAULT_PORT` (18888) [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/ArtemisAccessibilityService.java:117-120]().
*   **Package and Activity Tracking**: It tracks the `currentPackageName` and `currentActivityName` based on window state changes [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/ArtemisAccessibilityService.java:43-56]().

Sources:
* `packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/ArtemisAccessibilityService.java`
* `packages/artemis-accessibility-helper/app/src/main/res/xml/accessibility_service_config.xml`

### `CommandServer`

The `CommandServer` is a lightweight HTTP server embedded within the `ArtemisAccessibilityService`. It listens for incoming HTTP requests on a local loopback interface, providing an API for Artemis to interact with the device's UI.

Key aspects:
*   **HTTP Endpoints**: It exposes endpoints like `/snapshot`, `/dump_xml`, `/tap`, `/swipe`, `/input_text`, `/global_action`, etc.
*   **Token Authentication**: Requests to the server require a session token (`X-Artemis-Token` header) for authentication [artemis/clients/accessibility_client.py:70]().
*   **Request Handling**: It dispatches requests to `HierarchyDumper` for UI data and `GestureController` for actions.
*   **Error Handling**: It returns JSON responses indicating success or failure, including error messages.

Sources:
* `packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/CommandServer.java`
* `artemis/clients/accessibility_client.py`

### `HierarchyDumper`

The `HierarchyDumper` is responsible for capturing the UI hierarchy of the Android device. It offers advanced capabilities compared to standard UIAutomator dumps.

Key features:
*   **Zero `WaitForIdle` hangs**: Bypasses UIAutomator's `waitForIdle()` timeout, improving reliability.
*   **Multi-window penetration**: Captures UI from various window types (App, Dialog, System UI, IME Keyboard, Split-Screen) [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/HierarchyDumper.java:37-38]().
*   **UIAutomator parity**: Skips invisible nodes and clips bounds to the display, window, and scrollable ancestors, ensuring the tree accurately reflects what's visible on screen [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/HierarchyDumper.java:39-42]().
*   **Rich semantic extraction**: Captures `errorText`, `isHeading`, `editable`, `paneTitle`, `tooltip` [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/HierarchyDumper.java:43-44]().
*   **Atomic screenshot snapshot**: On API 30+, it captures a hardware bitmap and the DOM tree simultaneously [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/HierarchyDumper.java:45-46]().
*   **W3C XML 1.0 compliance**: Sanitizes characters to prevent Python parse failures [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/HierarchyDumper.java:47-48]().
*   **Batched IPC**: On API 33+, it prefetches descendants to reduce Binder round trips [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/HierarchyDumper.java:49-50]().
*   **`DumpOptions`**: Allows specifying what to include in the dump (XML, elements, tree, invisible nodes) [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/HierarchyDumper.java:61-99]().

Sources:
* `packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/HierarchyDumper.java`
* `packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/A11yNode.java`

### `GestureController`

The `GestureController` provides synchronous execution of gestures and text input using native AccessibilityService APIs.

Key functionalities:
*   **Tap, Double Tap, Long Press, Swipe**: Implements various touch gestures using `GestureDescription` [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/GestureController.java:31-68]().
*   **Text Input**: Provides `setText()` and `clearText()` methods, which can append text to existing content in editable fields [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/GestureController.java:70-112]().
*   **Global Actions**: Allows performing global actions like `back`, `home`, `recents`, `notifications`, `quick_settings`, `power_dialog`, `toggle_split_screen`, `lock_screen`, and `take_screenshot` [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/GestureController.java:114-157]().
*   **Synchronous Dispatch**: Gestures are dispatched synchronously, waiting for completion or timeout [packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/GestureController.java:160-232]().

Sources:
* `packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/GestureController.java`

## Python `AccessibilityClient`

The `AccessibilityClient` in Python is the primary interface for Artemis to communicate with the on-device Accessibility Helper. It acts as an HTTP client, sending requests to the `CommandServer` running on the Android device.

Key responsibilities:
*   **HTTP Communication**: Sends HTTP requests to the helper's loopback address and parses JSON responses [artemis/clients/accessibility_client.py:151-153]().
*   **Session Management**: Lazily requests a `HelperSession` from the `AccessibilityHelperManager`, which handles installation, enabling, port forwarding, and session token management [artemis/clients/accessibility_client.py:159-160]().
*   **Screen Data Contract**: Ensures that the screen data returned (UI hierarchy elements) matches the format expected by downstream consumers, consistent with `UIAutomatorClient` [artemis/clients/accessibility_client.py:24-33]().
*   **Error Handling and Recovery**: Implements retry mechanisms for transport failures (e.g., connection refused) by reattaching the session and for authentication failures (401 Unauthorized) by pushing the token again [artemis/clients/accessibility_client.py:145-158]().
*   **Data Normalization**: The `normalize_helper_elements` function coerces the helper's JSON element list into the `UIAutomator` element shape, ensuring consistency [artemis/clients/accessibility_client.py:119-148]().
*   **Actions**: Provides methods for `get_screen_data`, `get_hierarchy`, `get_screenshot`, `tap`, `swipe`, `send_text`, `clear_text`, `press_key`, `perform_global_action`, `launch_app`, `terminate_app`, `open_url`, `press_back`, `press_home`, `press_enter` [artemis/clients/accessibility_client.py:202-449]().

Sources:
* `artemis/clients/accessibility_client.py`
* `artemis/clients/ui_automator_client.py`
* `tests/unit/clients/test_accessibility_client.py`

## ADB Tunneling

To enable the Python `AccessibilityClient` to communicate with the on-device `CommandServer` (which listens on a local loopback address), an ADB tunnel is established. This allows the host machine to access the device's local port.

### `AdbTunnel`

The `AdbTunnel` class in Python creates a local TCP listener on the host machine and bridges connections from ADB to a remote WebSocket endpoint. This effectively tunnels ADB commands over WebSocket, which is crucial for remote device interaction.

Key functionalities:
*   **Dedicated Thread**: The tunnel runs in a dedicated thread with its own event loop to prevent blocking the main thread [artemis/clients/adb_tunnel.py:36-37]().
*   **Local TCP Listener**: It creates a local TCP listener on `127.0.0.1` on an ephemeral port [artemis/clients/adb_tunnel.py:102-107]().
*   **WebSocket Bridge**: It accepts TCP connections from ADB and forwards traffic bidirectionally to a remote WebSocket endpoint specified by `remote_url` and authenticated with a `token` [artemis/clients/adb_tunnel.py:69-70]().
*   **`start()` and `stop()`**: Methods to manage the tunnel's lifecycle [artemis/clients/adb_tunnel.py:92-143]().
*   **`_handle_connection()`**: Manages the bidirectional forwarding of data between the local TCP socket and the remote WebSocket [artemis/clients/adb_tunnel.py:200-201]().

Sources:
* `artemis/clients/adb_tunnel.py`

## Data Flow and Interaction Diagram

The following diagram illustrates the interaction between the Python host, the ADB tunnel, and the on-device Accessibility Helper.

```mermaid
graph TD
    subgraph "Host Machine (Python)"
        A[Artemis Python Code] --> B(AccessibilityClient);
        B -- "HTTP Request (e.g., /snapshot)" --> C(AdbTunnel);
        C -- "Local TCP Connection (127.0.0.1:PORT)" --> D(ADB Daemon);
        D -- "ADB Forwarding (tcp:HOST_PORT tcp:DEVICE_PORT)" --> E(ADB Daemon on Device);
    end

    subgraph "Android Device (Java)"
        E -- "Local TCP Connection (127.0.0.1:18888)" --> F(CommandServer);
        F -- "Calls" --> G(HierarchyDumper);
        F -- "Calls" --> H(GestureController);
        F -- "Calls" --> I(ArtemisAccessibilityService);
        G -- "UI Hierarchy Data" --> F;
        H -- "Gesture/Action Result" --> F;
        I -- "Service Context" --> F;
    end

    F -- "HTTP Response (JSON)" --> E;
    E -- "ADB Forwarding" --> D;
    D -- "Local TCP Connection" --> C;
    C -- "HTTP Response" --> B;
    B -- "Processed Data/Result" --> A;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#fbb,stroke:#333,stroke-width:2px
    style G fill:#fbb,stroke:#333,stroke-width:2px
    style H fill:#fbb,stroke:#333,stroke-width:2px
    style I fill:#fbb,stroke:#333,stroke-width:2px
```
Title: Accessibility Helper & ADB Tunneling Data Flow

Sources:
* `artemis/clients/accessibility_client.py`
* `artemis/clients/adb_tunnel.py`
* `packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/ArtemisAccessibilityService.java`
* `packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/CommandServer.java`
* `packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/HierarchyDumper.java`
* `packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/GestureController.java`

## Key Classes and Their Roles

```mermaid
classDiagram
    direction BT

    class ArtemisPythonCode {
        +Uses AccessibilityClient
    }

    class AccessibilityClient {
        +device_id: str
        +manager: AccessibilityHelperManager
        +connect(on_event)
        +get_screen_data()
        +tap(coords, ...)
        +send_text(text)
        +perform_global_action(actionName)
        -normalize_helper_elements(elements)
    }

    class AdbTunnel {
        +remote_url: str
        +token: str
        +local_addr: str
        +start(): str
        +stop()
        -_run_in_thread(listener)
        -_run_tunnel(listener)
        -_handle_connection(tcp_conn, loop)
    }

    class AdbDaemon {
        +Manages ADB connections
        +Handles port forwarding
    }

    class CommandServer {
        +DEFAULT_PORT: int = 18888
        +start()
        +shutdown()
        +handleRequest(request)
        -dispatchToDumper(options)
        -dispatchToController(action, params)
    }

    class ArtemisAccessibilityService {
        +DEFAULT_PORT: int = 18888
        +PROTOCOL_VERSION: int = 2
        +onServiceConnected()
        +onAccessibilityEvent(event)
        +startForegroundNotification()
        +getCurrentPackageName(): String
        +getCurrentActivityName(): String
    }

    class HierarchyDumper {
        +dump(service, options): JSONObject
        +DumpOptions
        +captureRootSnapshots(service, displayInfo, options, stats)
        +buildXml(rootSnapshots, rotation)
        +findInputNode(service): AccessibilityNodeInfo
    }

    class GestureController {
        +tap(service, x, y, timeoutMs): boolean
        +swipe(service, x1, y1, x2, y2, durationMs, timeoutMs): boolean
        +setText(service, text, append): boolean
        +performGlobalAction(service, actionName): boolean
        -dispatchSynchronous(service, gesture, timeoutMs): boolean
    }

    ArtemisPythonCode --> AccessibilityClient
    AccessibilityClient ..> AdbTunnel : Uses for remote connection
    AdbTunnel ..> AdbDaemon : Communicates with local ADB
    AdbDaemon ..> AdbDaemon : ADB Forwarding
    AdbDaemon --> CommandServer : Local TCP connection on device
    CommandServer ..> HierarchyDumper : Delegates UI hierarchy requests
    CommandServer ..> GestureController : Delegates gesture/action requests
    CommandServer ..> ArtemisAccessibilityService : Accesses service context
    ArtemisAccessibilityService ..> CommandServer : Initializes and manages
```
Title: Accessibility Helper & ADB Tunneling Class Diagram

Sources:
* `artemis/clients/accessibility_client.py`
* `artemis/clients/adb_tunnel.py`
* `packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/ArtemisAccessibilityService.java`
* `packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/CommandServer.java`
* `packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/HierarchyDumper.java`
* `packages/artemis-accessibility-helper/app/src/main/java/com/artemis/helper/GestureController.java`

---

# Page: MCP Integration Layer

# MCP Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [apps/admin_console/server.py](apps/admin_console/server.py)
- [artemis/interfaces/cli/commands/init.py](artemis/interfaces/cli/commands/init.py)
- [artemis/interfaces/cli/commands/mcp.py](artemis/interfaces/cli/commands/mcp.py)
- [artemis/interfaces/cli/commands/ui.py](artemis/interfaces/cli/commands/ui.py)
- [mcp_server/README.md](mcp_server/README.md)
- [mcp_server/__init__.py](mcp_server/__init__.py)
- [mcp_server/base.py](mcp_server/base.py)
- [mcp_server/server.py](mcp_server/server.py)
- [mcp_server/utils/device_utils.py](mcp_server/utils/device_utils.py)
- [mcp_server/utils/env_utils.py](mcp_server/utils/env_utils.py)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)

</details>



The **Model Context Protocol (MCP)** Integration Layer serves as the primary bridge between Artemis's autonomous capabilities and external interfaces (AI IDEs) as well as internal execution components (Agent-to-Device communication). Artemis implements two distinct MCP server architectures to handle these different operational contexts.

### Dual-Server Architecture

Artemis utilizes two separate MCP implementations:
1.  **External MCP Server (`mcp_server/`)**: A standalone server designed for AI coding assistants (e.g., Cursor, Claude Code, Antigravity). It exposes high-level task management and device observation tools [mcp_server/README.md:1-27]().
2.  **Internal Action MCP Server (`artemis/mcp/`)**: An in-process server used by the `FlashRunner` and `FailureAnalyzer` to execute atomic device interactions (tap, swipe, input) via a standardized protocol [artemis/mcp/adb_server.py:29-29]().

---

### External MCP Server (mcp_server/)

The external server enables AI IDEs to treat Artemis as a remote mobile automation environment. It supports both `stdio` and `sse` transports [mcp_server/server.py:98-100](). This server is typically started via the `artemis mcp` CLI command [artemis/interfaces/cli/commands/mcp.py:15-16]().

#### Key Components
*   **Task Management**: Tools like `mobile_run_task` and `mobile_manage_task` allow agents to launch autonomous runs in the background and monitor their status [artemis/interfaces/cli/commands/mcp.py:40-43]().
*   **Notification System**: A `CompositeNotifier` dispatches task completion alerts across multiple channels, including Desktop toasts, Webhooks, and IDE-specific APIs like Antigravity's `AgentApiNotifier` [mcp_server/README.md:34-45]().
*   **IDE Integration**: The `artemis mcp --install` command synchronizes global behavioral rules (`rules.md`) to IDE configuration directories, teaching agents the "Mobile Testing Mindset" [mcp_server/README.md:46-67](). The `_get_config_snippet` function generates client-specific MCP configurations for various IDEs [artemis/interfaces/cli/commands/mcp.py:63-158]().

For details, see [External MCP Server (mcp_server/)](#5.1).

**Sources:**
[artemis/interfaces/cli/commands/mcp.py:15-16](), [artemis/interfaces/cli/commands/mcp.py:40-43](), [artemis/interfaces/cli/commands/mcp.py:63-158](), [mcp_server/README.md:1-67](), [mcp_server/server.py:98-100]()

---

### Internal Action MCP Server (artemis/mcp/)

The internal server provides a strictly defined interface for agents to interact with hardware or emulated devices. It uses the `Actuator` base class to abstract specific implementations like `AdbActuator`. This server is primarily used by internal Artemis components like `FlashRunner` and `FailureAnalyzer`.

#### Execution Flow
*   **Build Logic**: `build_action_server()` dynamically registers only the tools supported by the provided actuator (e.g., `click`, `swipe`, `input_text`), ensuring the LLM only sees valid capabilities.
*   **Result Protocol**: Every action returns an `ActionResult` containing a machine-readable `ActionCode` (e.g., `SUCCESS`, `ERROR_UNRESPONSIVE`) and a human-readable message.

For details, see [Internal Action MCP Server (artemis/mcp/)](#5.2).

**Sources:**
[artemis/mcp/adb_server.py:29-29]()

---

### ADB MCP Server & Task Manager

Artemis includes a specialized `adb_server.py` (FastMCP bridge) that isolates device interactions to prevent standard input/output hijacking during MCP communication [artemis/mcp/adb_server.py:29-29](). This server is integrated into the `artemis mcp` command as `adb_mcp` [artemis/interfaces/cli/commands/mcp.py:29-29]().

#### Reliability & Isolation
*   **Stdin Protection**: To prevent sub-processes from stealing the MCP JSON-RPC stream, all ADB commands and detached processes are forced to use `subprocess.DEVNULL` for `stdin` [mcp_server/utils/env_utils.py:54-55]().
*   **Lifecycle Control**: The `mobile_manage_task` tool provides granular control over background execution, including `status` polling, `stop` signals, and `inject_instruction` for runtime agent guidance [artemis/interfaces/cli/commands/mcp.py:41-41]().

For details, see [ADB MCP Server & Task Manager](#5.3).

**Sources:**
[artemis/interfaces/cli/commands/mcp.py:29-29](), [artemis/interfaces/cli/commands/mcp.py:41-41](), [mcp_server/utils/env_utils.py:54-55]()

---

### System Entity Mapping

The following diagrams illustrate how high-level MCP concepts map to the internal code structure.

#### Diagram 1: External IDE to Artemis Core
This diagram bridges the "Natural Language Space" of an AI IDE to the Artemis "Code Entity Space".

```mermaid
graph TD
    subgraph "Natural Language Space (AI IDE)"
        IDE_Agent["AI Coding Assistant"]
        Task_Request["'Run login test on Pixel 8'"]
    end

    subgraph "Code Entity Space (mcp_server/)"
        FastMCP_Inst["mcp_server.base:mcp"]
        Tool_Run["mcp_server.tools.task_runner:mobile_run_task"]
        Task_Runner["mcp_server.background.task_runner:BackgroundTaskRunner"]
        Notifier["mcp_server.notifiers.composite:CompositeNotifier"]
    end

    IDE_Agent -- "JSON-RPC (stdio/sse)" --> FastMCP_Inst
    FastMCP_Inst -- "invokes" --> Tool_Run
    Tool_Run -- "spawns" --> Task_Runner
    Task_Runner -- "completion event" --> Notifier
```
**Sources:** [mcp_server/base.py:33-44](), [mcp_server/README.md:13-14](), [mcp_server/README.md:16-17](), [mcp_server/README.md:24-24]()

#### Diagram 2: Agent to Device Action Flow
This diagram maps the internal Agent reasoning to physical device actions via the Action Server.

```mermaid
graph LR
    subgraph "Natural Language Space (Agent Reasoning)"
        Agent_Logic["'I need to tap the Submit button'"]
    end

    subgraph "Code Entity Space (artemis/mcp/)"
        Executor["artemis.mcp.action_executor:McpActionExecutor"]
        Action_Server_Builder["artemis.mcp.action_server:build_action_server()"]
        Actuator_Base["artemis.mcp.actuators.base:Actuator"]
        Adb_Actuator["artemis.mcp.actuators.adb:AdbActuator"]
        Result_Obj["artemis.mcp.action_types:ActionResult"]
    end

    Agent_Logic -- "calls tool" --> Executor
    Executor -- "dispatches to" --> Action_Server_Builder
    Action_Server_Builder -- "uses" --> Actuator_Base
    Actuator_Base <|-- Adb_Actuator
    Adb_Actuator -- "returns" --> Result_Obj
    Result_Obj -- "observation" --> Agent_Logic
```
**Sources:** [artemis/mcp/adb_server.py:29-29]()

---

# Page: External MCP Server (mcp_server/)

# External MCP Server (mcp_server/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [apps/admin_console/server.py](apps/admin_console/server.py)
- [artemis/interfaces/cli/commands/init.py](artemis/interfaces/cli/commands/init.py)
- [artemis/interfaces/cli/commands/mcp.py](artemis/interfaces/cli/commands/mcp.py)
- [artemis/interfaces/cli/commands/ui.py](artemis/interfaces/cli/commands/ui.py)
- [mcp_server/README.md](mcp_server/README.md)
- [mcp_server/__init__.py](mcp_server/__init__.py)
- [mcp_server/base.py](mcp_server/base.py)
- [mcp_server/notifiers/__init__.py](mcp_server/notifiers/__init__.py)
- [mcp_server/notifiers/composite.py](mcp_server/notifiers/composite.py)
- [mcp_server/notifiers/desktop.py](mcp_server/notifiers/desktop.py)
- [mcp_server/notifiers/script.py](mcp_server/notifiers/script.py)
- [mcp_server/server.py](mcp_server/server.py)
- [mcp_server/tools/device_state.py](mcp_server/tools/device_state.py)
- [mcp_server/utils/device_utils.py](mcp_server/utils/device_utils.py)
- [mcp_server/utils/env_utils.py](mcp_server/utils/env_utils.py)
- [tests/unit/mcp/test_mcp_tools.py](tests/unit/mcp/test_mcp_tools.py)
- [tests/unit/mcp/test_notifiers.py](tests/unit/mcp/test_notifiers.py)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)

</details>



The External MCP (Model Context Protocol) Server provides a standardized interface for AI IDEs (such as VS Code, Claude Desktop, Cursor, and Windsurf) to interact with Artemis. It exposes a set of specialized tools that allow an LLM to launch mobile automation tasks, monitor their progress, and inspect the physical state of connected Android devices.

## Overview and Purpose

The server acts as a bridge between the "Natural Language Space" of an AI assistant and the "Execution Space" of Artemis. It handles:
*   **Tool Exposure**: Providing a JSON-RPC interface for mobile automation actions.
*   **Background Management**: Spawning and monitoring autonomous sub-agents as detached processes.
*   **Notifications**: Broadcasting task completion or failure events back to the IDE or desktop environment.
*   **Trace Inspection**: Allowing the LLM to "see" what happened during a task via screenshots and action overlays.

### System Architecture & Data Flow

The following diagram illustrates how an IDE request flows through the MCP server to the underlying Artemis runtime.

```mermaid
graph TD
    subgraph "AI IDE (Client)"
        IDE["VS Code / Claude / Cursor"]
    end

    subgraph "MCP Server (mcp_server/)"
        Main["server.py (main)"]
        Base["base.py (FastMCP)"]
        Tools["tools/*.py (Tool Definitions)"]
        TRunner["task_runner.py"]
        TStore["trace_store.py"]
        Notif["notifiers/ (Composite)"]
    end

    subgraph "Artemis Runtime"
        Lock["DeviceExecutionLock"]
        Proc["Subprocess (artemis run)"]
        DB[("data_engine.db")]
    end

    IDE -- "JSON-RPC (stdio/SSE)" --> Main
    Main --> Base
    Base --> Tools
    
    Tools -- "mobile_run_task" --> TRunner
    TRunner -- "reserve()" --> Lock
    TRunner -- "Popen" --> Proc
    
    Tools -- "mobile_inspect_trace" --> TStore
    TStore -- "SQL" --> DB
    
    Proc -- "Task Event" --> Notif
    Notif -- "Desktop/API/File" --> IDE
```
**Sources:** [mcp_server/server.py:80-100](), [mcp_server/base.py:27-36](), [mcp_server/tools/task_runner.py:174-200](), [mcp_server/notifiers/composite.py:30-43]().

---

## Core Tools

The server registers four primary tools via the `FastMCP` instance defined in `mcp_server/base.py` [mcp_server/base.py:27-36]().

### 1. `mobile_run_task`
Initiates an autonomous mobile UI automation workflow. It is non-blocking and returns a `trace_id` immediately.
*   **Implementation**: Located in `mcp_server/tools/task_runner.py` [mcp_server/tools/task_runner.py:174-182]().
*   **Lifecycle**:
    1.  Validates the `device_serial` if provided [mcp_server/tools/task_runner.py:131-150]().
    2.  Reserves a `DeviceExecutionLock` ticket using `DeviceExecutionLock.reserve()` [mcp_server/tools/task_runner.py:80-87]().
    3.  Spawns a background process using `subprocess.Popen` running `artemis run` [mcp_server/tools/task_runner.py:88-107]().
    4.  Starts a `_watch_spawn` watchdog thread to ensure the background process initializes correctly (checking for `stdout.log` creation) [mcp_server/tools/task_runner.py:55-72]().
    5.  Transfers the `DeviceExecutionLock` reservation to the spawned process using `DeviceExecutionLock.transfer_reservation()` [mcp_server/tools/task_runner.py:108-114]().

### 2. `mobile_manage_task`
Manages the lifecycle of an active or completed task.
*   **Actions**: `status` (check if running/finished), `stop` (kill process), `inject_instruction` (steer a Pro-mode agent) [mcp_server/tools/task_manager.py:30-39]().
*   **Process Termination**: Uses `_kill_process_tree` to handle venv shim re-execs, ensuring all child processes are cleaned up [mcp_server/tools/task_manager.py:41-56]().

### 3. `mobile_get_device_state`
Provides a real-time snapshot of the device.
*   **View Types**: `screenshot` (returns local file URI), `hierarchy` (simplified text-labeled element list) [mcp_server/tools/device_state.py:34-41]().
*   **Source**: Bridges to the `_get_controller` function which initializes an `AndroidDeviceController` [mcp_server/tools/device_state.py:53-54](). It then calls `controller.get_screen_data()` to retrieve the current screen information [mcp_server/tools/device_state.py:60]().
*   **OCR Fusion**: If OCR is configured, it performs OCR on the screenshot and fuses the results with the XML hierarchy for richer context [mcp_server/tools/device_state.py:82-97]().

### 4. `mobile_inspect_trace`
Allows the AI to perform post-mortem or real-time analysis of agent steps.
*   **Visual Overlays**: Uses `draw_action_overlay_on_image` to generate screenshots with red circles/arrows indicating where the agent tapped or swiped [mcp_server/tools/inspect_trace.py:34-69]().
*   **Data Retrieval**: Queries the `data_engine.db` SQLite database to reconstruct the task plan and history [mcp_server/tools/inspect_trace.py:114-177]().

**Sources:** [mcp_server/tools/task_runner.py:174-280](), [mcp_server/tools/inspect_trace.py:75-101](), [mcp_server/base.py:38-41](), [mcp_server/tools/device_state.py:34-101](), [mcp_server/tools/task_manager.py:30-39]().

---

## The Notifier System

Artemis uses a `CompositeNotifier` to ensure the AI IDE or user is alerted when a background task finishes, regardless of the environment.

### Supported Channels
| Notifier | Code Entity | Description |
| :--- | :--- | :--- |
| **Desktop** | `DesktopNotifier` | Uses `notify-send` (Linux) or `osascript` (macOS) for system toasts [mcp_server/notifiers/desktop.py](). |
| **AgentAPI** | `AgentApiNotifier` | Integrates with proprietary IDE APIs (e.g., Antigravity) by scanning process environments for `ANTIGRAVITY_LS_ADDRESS` [mcp_server/notifiers/agentapi.py:29-40](). |
| **File** | `FileNotifier` | Appends events to `notifications.jsonl` within the trace directory [mcp_server/notifiers/file.py](). |
| **Script** | `ScriptNotifier` | Executes a user-defined shell command from `ARTEMIS_NOTIFY_CMD` [mcp_server/notifiers/script.py:27-39](). |
| **Webhook** | `WebhookNotifier` | Sends structured JSON POST payloads to custom endpoints configured via `OPENCLAW_WEBHOOK_URL`, `MCP_NOTIFICATION_WEBHOOK`, or `ARTEMIS_WEBHOOK_URL` [mcp_server/notifiers/webhook.py:27-39](). |

### Logic Flow: `notify()`
The `notify` function in `mcp_server/notifiers/__init__.py` iterates through all available channels. If a `conversation_id` is present, it attempts to link the notification to the specific IDE chat session [mcp_server/notifiers/__init__.py:35-50]().

**Sources:** [mcp_server/notifiers/composite.py:30-43](), [mcp_server/notifiers/agentapi.py:104-148](), [mcp_server/notifiers/script.py:71-87](), [mcp_server/notifiers/webhook.py:41-56]().

---

## Installation and IDE Integration

Artemis provides a CLI command to automatically configure MCP servers for various IDEs.

### `artemis mcp --install`
The installation logic is housed in `artemis/interfaces/cli/commands/mcp.py`. It targets specific configuration files based on the detected platform and client. The `install_mcp_config` function is responsible for writing the configuration to the appropriate location [artemis/interfaces/cli/commands/mcp.py:212-213]().

| Client | Config File Location (Example) |
| :--- | :--- |
| **Antigravity / Jetski** | `~/.gemini/config.json` |
| **Cursor** | `~/.cursor/config.json` |
| **Claude Code / Desktop** | `~/.claude/config.json` |
| **Windsurf** | `~/.codeium/windsurf/config.json` |
| **VS Code** | `~/.config/Code/User/settings.json` (or platform equivalent) |
| **Codex** | `~/.codex/config.json` |
| **Cline / Roo Code** | `~/.cline/config.json` / `~/.roo/config.json` |
| **OpenClaw** | `~/.openclaw/config.json` |

### Config Generation
The `_get_config_snippet` function generates the JSON block required for the IDE to launch the server via `stdio` [artemis/interfaces/cli/commands/mcp.py:63-75](). It ensures `PYTHONPATH` is set to the project root and `PYTHONUNBUFFERED` is enabled to prevent JSON-RPC stream corruption [artemis/interfaces/cli/commands/mcp.py:68-72](). The `ARTEMIS_DESKTOP_NOTIFY` environment variable is also set to `true` by default to enable desktop notifications [artemis/interfaces/cli/commands/mcp.py:73]().

```mermaid
graph LR
    subgraph "CLI Command"
        Install["artemis mcp --install <client>"]
    end
    
    subgraph "Config Logic (artemis/interfaces/cli/commands/mcp.py)"
        GetVSCodeDir["_get_vscode_user_dir()"]
        GetConfigSnippet["_get_config_snippet(client, python_exe, project_root)"]
        ParseJsonLenient["_parse_json_lenient()"]
        MergeJsonFile["_merge_json_file()"]
    end
    
    subgraph "Filesystem"
        VSCodeConfig[("VS Code settings.json")]
        ClaudeConfig[("Claude config.json")]
        CursorConfig[("Cursor config.json")]
        OtherIDEConfig[("Other IDE config files")]
    end

    Install --> GetVSCodeDir
    Install --> GetConfigSnippet
    GetConfigSnippet --> ParseJsonLenient
    ParseJsonLenient --> MergeJsonFile
    MergeJsonFile --> VSCodeConfig
    MergeJsonFile --> ClaudeConfig
    MergeJsonFile --> CursorConfig
    MergeJsonFile --> OtherIDEConfig
```
**Sources:** [artemis/interfaces/cli/commands/mcp.py:52-60](), [artemis/interfaces/cli/commands/mcp.py:63-157](), [artemis/interfaces/cli/commands/mcp.py:184-210](), [artemis/interfaces/cli/commands/mcp.py:212-213](), [artemis/interfaces/cli/commands/init.py:166-171]().

---

## Stdio Purity and Reliability

Because the MCP server communicates over `stdout` using JSON-RPC, any unexpected print statements or logs from dependencies will corrupt the protocol.

1.  **Stderr Teeing**: `mcp_server/server.py` redirects `sys.stderr` to a `StderrTee` object, which writes to `scratch/mcp_stderr.log` while still allowing the original stderr to function. This captures crashes without polluting `stdout` [mcp_server/server.py:54-75]().
2.  **Log Rotation**: To prevent debug logs from consuming disk space, `_rotate_log` is called on startup for both `mcp_launch_debug.log` and `mcp_stderr.log` [mcp_server/server.py:30-41](), [mcp_server/server.py:49](), [mcp_server/server.py:69]().
3.  **Stdin Isolation**: Background tasks and ADB commands are explicitly started with `stdin=subprocess.DEVNULL` to prevent them from "stealing" input bytes intended for the MCP server [tests/unit/mcp/test_mcp_tools.py:99](), [mcp_server/utils/device_utils.py:103]().

**Sources:** [mcp_server/server.py:30-75](), [tests/unit/mcp/test_mcp_tools.py:99](), [mcp_server/utils/device_utils.py:103]().

---

# Page: Internal Action MCP Server (artemis/mcp/)

# Internal Action MCP Server (artemis/mcp/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/agents/flash/runner.py](artemis/agents/flash/runner.py)
- [artemis/llm/__init__.py](artemis/llm/__init__.py)
- [artemis/llm/router.py](artemis/llm/router.py)
- [artemis/mcp/action_executor.py](artemis/mcp/action_executor.py)
- [artemis/mcp/action_manifest.py](artemis/mcp/action_manifest.py)
- [artemis/utils/notes.py](artemis/utils/notes.py)
- [artemis/utils/shell_utils.py](artemis/utils/shell_utils.py)
- [mcp_server/background/task_runner.py](mcp_server/background/task_runner.py)
- [mcp_server/tools/inspect_trace.py](mcp_server/tools/inspect_trace.py)
- [tests/fixtures/action_surfaces/adb_server_manifest.json](tests/fixtures/action_surfaces/adb_server_manifest.json)
- [tests/unit/mcp/test_action_specs.py](tests/unit/mcp/test_action_specs.py)
- [tests/unit/mcp/test_adb_server_contract.py](tests/unit/mcp/test_adb_server_contract.py)
- [tests/unit/mcp/test_mcp_stdio_lifecycle.py](tests/unit/mcp/test_mcp_stdio_lifecycle.py)
- [tests/unit/test_llm_grounding.py](tests/unit/test_llm_grounding.py)

</details>



The internal Action MCP (Model Context Protocol) server provides a unified, in-process interface for agents—specifically `FlashRunner` and `FailureAnalyzer`—to interact with hardware and software backends. It abstracts physical device control (ADB, robot arms, etc.) into a canonical tool surface, ensuring that agents remain decoupled from specific driver implementations.

## Architecture Overview

The system uses an in-process MCP session to bridge the "Natural Language Space" (LLM tool calls) to the "Code Entity Space" (driver execution). Unlike the external `adb_server.py`, which is designed for IDE integration, the internal server is optimized for agent-device communication with strict serialization and observation write-back.

### Core Components and Data Flow

```mermaid
graph TD
    subgraph "Agent Layer"
        FR["FlashRunner"] -- "execute(tool_name, args)" --> MAE["McpActionExecutor"]
        FA["FailureAnalyzer"] -- "execute(tool_name, args)" --> MAE
    end

    subgraph "Internal MCP Server (artemis/mcp/)"
        MAE -- "call(wire_name, wire_args)" --> AS["ActionSession"]
        AS -- "tool_call" --> BAS["FastMCP Server (build_action_server)"]
        BAS -- "actuator.click()" --> ACT["Actuator (AdbActuator/MockActuator)"]
        BAS -- "observe()" --> OBS["observation.py"]
    end

    subgraph "Device Layer"
        ACT -- "tap_at(x, y)" --> UMC["UnifiedMobileController"]
        UMC -- "adb shell input" --> ADB["Android Device"]
    end

    MAE -. "Update State" .-> State["LangGraph State (indexed_points)"]
    OBS -. "Persist" .-> DE["DataEngine (SQLite/Filesystem)"]
```
**Sources:** [artemis/mcp/action_executor.py:15-32](), [artemis/mcp/action_server.py:15-31](), [artemis/mcp/action_session.py:15-48]()

---

## Action Manifest & Tool Classification

The `ActionManifest` defines the contract between backends and the agent-facing surface. It classifies tools into four distinct categories to manage cognitive load for the LLM and structural dependencies in prompts.

| Category | Description | Example Tools |
| :--- | :--- | :--- |
| **REQUIRED** | Tools the prompt logic depends on structurally. | `click_sequence` |
| **OPTIONAL** | Tools a backend may omit; if absent, they vanish from prompts. | `long_press`, `swipe`, `input_text` |
| **INTERNAL** | Plumbing tools never declared to the LLM. | `observe_screen`, `take_screenshot` |
| **INDEPENDENT** | Tools unaffected by the device backend. | `read_note`, `ask_explorer` |

**Sources:** [artemis/mcp/action_manifest.py:66-129]()

### Actuator Contract
Any backend driving a device must implement the `Actuator` protocol. This protocol mandates:
1.  **Capability Reporting**: `capabilities()` returns a set of supported `DEVICE_ACTIONS` [artemis/mcp/actuators/base.py:49-51]().
2.  **Extension Tools**: `extensions()` allows backends to provide custom tools (e.g., `calibrate_arm`) that are automatically registered with the server [artemis/mcp/actuators/base.py:53-55]().
3.  **Normalized Coordinates**: All spatial actions use a 0-1000 coordinate system, handled by `_to_px` in the implementation [artemis/mcp/actuators/adb.py:128-132]().

---

## Execution Pipeline

### 1. McpActionExecutor
The `McpActionExecutor` is the primary entry point for agents. It handles the translation from agent-specific verbs to canonical tool names and performs post-action observation.

*   **Translation**: Converts Operator-internal verbs (e.g., `tap`) to canonical names (e.g., `click`) via `to_canonical_call` [artemis/mcp/action_names.py:34-47]().
*   **Observation**: After a successful action, it calls `session.observe()` to capture the new screen state and updates the LangGraph `State.indexed_points` [artemis/mcp/action_executor.py:179-183]().
*   **Error Handling**: Uses `ActionResult.ok` instead of string-sniffing "Error" to determine success [artemis/mcp/action_executor.py:28-31]().

### 2. ActionSession Lifecycle
The `ActionSession` manages the in-memory transport between the client and server.

*   **Single Owner Task**: To prevent memory corruption in `anyio` streams, all transport operations run in a single owner task [artemis/mcp/action_session.py:17-23]().
*   **Serialization**: Enforces a single-device policy by serializing calls through an `asyncio.Queue`, preventing nested agents from interleaving actions [artemis/mcp/action_session.py:44-47]().
*   **Lazy Initialization**: Sessions are created on-demand via `get_action_session()` and cached in the `ArtemisContext` [artemis/mcp/action_session.py:230-244]().

### 3. ActionServer (FastMCP)
`build_action_server(actuator)` dynamically constructs a server based on the actuator's capabilities.

*   **Conditional Registration**: Only tools supported by the actuator are registered [artemis/mcp/action_server.py:88-90]().
*   **Result Wrapping**: Every tool returns an `ActionResult` inside a `CallToolResult`. Protocol-level errors set `isError=True`, while device-level failures (e.g., a blocked tap) set `ok=False` [artemis/mcp/action_server.py:22-27]().

**Sources:** [artemis/mcp/action_executor.py:87-110](), [artemis/mcp/action_session.py:66-91](), [artemis/mcp/action_server.py:78-87]()

---

## Observation Logic

The `observe()` function in `observation.py` performs the "act-then-observe" loop.

1.  **Settling**: Waits for `settle_ms` (default 400ms) for UI animations to finish [artemis/mcp/observation.py:58-60]().
2.  **Capture**: Retrieves screenshot and UI hierarchy from the `UnifiedMobileController` [artemis/mcp/observation.py:63-64]().
3.  **Fusion**: Merges XML hierarchy with OCR results via `fuse_ocr_with_xml` [artemis/mcp/observation.py:90]().
4.  **Indexing**: Generates the `minimal_list_str` used by LLMs to identify elements [artemis/mcp/observation.py:91]().
5.  **Persistence**: Saves the screenshot to the `DataEngine` and returns a stable `image_name` [artemis/mcp/observation.py:98-105]().

**Sources:** [artemis/mcp/observation.py:40-133]()

---

## Internal Protocol Mapping

The following diagram maps the logical flow from an LLM tool call to the specific Python entities that handle the request.

```mermaid
sequenceDiagram
    participant LLM as "LLM (Agent)"
    participant MAE as "McpActionExecutor"
    participant SES as "ActionSession"
    participant SRV as "FastMCP Server"
    participant ACT as "AdbActuator"
    participant DEV as "UnifiedMobileController"

    LLM->>MAE: execute("click", {"target": [500, 500]})
    MAE->>MAE: _translate() to canonical
    MAE->>SES: call("click", args)
    SES->>SES: Enqueue to _requests
    SES->>SRV: session.call_tool("click")
    SRV->>ACT: click(nx=500, ny=500)
    ACT->>ACT: _to_px(500, 500) -> (540, 1200)
    ACT->>DEV: tap_at(540, 1200)
    DEV-->>ACT: Result(ok=True)
    ACT-->>SRV: ActionResult(ok=True)
    SRV-->>SES: CallToolResult
    SES-->>MAE: ActionResult
    MAE->>SES: observe()
    SES-->>MAE: ObserveResult
    MAE-->>LLM: ToolExecutionResult (Summary + Image)
```
**Sources:** [artemis/mcp/action_executor.py:118-185](), [artemis/mcp/action_session.py:92-118](), [artemis/mcp/actuators/adb.py:161-175]()

---

# Page: ADB MCP Server & Task Manager

# ADB MCP Server & Task Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/admin_console/routers/tasks.py](apps/admin_console/routers/tasks.py)
- [apps/admin_console/services/task_queue_service.py](apps/admin_console/services/task_queue_service.py)
- [apps/admin_console/services/worker_process_io.py](apps/admin_console/services/worker_process_io.py)
- [artemis/mcp/adb_server.py](artemis/mcp/adb_server.py)
- [artemis/runtime/device_lock.py](artemis/runtime/device_lock.py)
- [mcp_server/tools/task_manager.py](mcp_server/tools/task_manager.py)
- [tests/unit/admin_console/test_task_queue_service.py](tests/unit/admin_console/test_task_queue_service.py)
- [tests/unit/mcp/test_device_utils.py](tests/unit/mcp/test_device_utils.py)

</details>



The ADB MCP Server and Task Manager subsystem provides a bridge between Model Context Protocol (MCP) clients and physical or virtual Android devices. It implements a set of specialized tools for screen interaction, hierarchy inspection, and long-running task lifecycle management.

## 1. FastMCP Bridge (`adb_server.py`)

The core of the internal MCP integration is `adb_server.py`, which uses the `FastMCP` framework to expose Android device capabilities as MCP tools [artemis/mcp/adb_server.py:88](). This server acts as a bridge, translating high-level tool calls into low-level device actions via the `UnifiedMobileController` [artemis/mcp/adb_server.py:173]().

### Stdio Mode Configuration
When running in stdio mode (standard for MCP servers connected to AI IDEs), the server applies specific isolation settings to prevent protocol corruption:
*   **Log Redirection**: All standard console logging is redirected to `traces/mcp_server.log` to avoid injecting non-JSON data into the MCP communication stream [artemis/mcp/adb_server.py:57-79]().
*   **IPC Isolation**: The `ARTEMIS_IPC_PORT` environment variable is cleared to prevent child processes from attempting to connect to the primary `DataEngine` socket, avoiding SQLite WAL locks [artemis/mcp/adb_server.py:84]().

### Device Controller Initialization
The server utilizes lazy-loading for device controllers, caching them by serial number to support multi-device environments [artemis/mcp/adb_server.py:94-177]().

| Feature | Implementation |
| :--- | :--- |
| **Serial Resolution** | Checks `ARTEMIS_DEVICE_ID` or `ADB_DEVICE_SERIAL` env vars [artemis/mcp/adb_server.py:98](). |
| **Cloud Mode** | Supports `ARTEMIS_CLOUD_MODE` for remote device interaction [artemis/mcp/adb_server.py:105](). |
| **UI Client** | Uses `UIAutomatorClient` to fetch screen dimensions for coordinate scaling [artemis/mcp/adb_server.py:152-155](). |

### Exposed Tools
The bridge exposes several fundamental tools for agentic interaction:
*   `tap(coordinates, times, delay_ms)`: Simulates screen taps [artemis/mcp/adb_server.py:192]().
*   `swipe(start_coordinates, end_coordinates, duration_ms)`: Performs directional swipes [artemis/mcp/adb_server.py:220]().
*   `focus_and_input_text(coordinates, text)`: Locates an element at coordinates and injects text via IME [artemis/mcp/adb_server.py:252]().
*   `get_ui_hierarchy()`: Returns the flattened XML structure of the current screen [artemis/mcp/adb_server.py:283]().
*   `take_screenshot()`: Captures and returns a base64 encoded image [artemis/mcp/adb_server.py:297]().

**Sources:** [artemis/mcp/adb_server.py:49-85](), [artemis/mcp/adb_server.py:88-177](), [artemis/mcp/adb_server.py:192-303]()

## 2. Task Lifecycle Management

Artemis manages background tasks through a combination of filesystem status tracking and process supervision. The `mobile_manage_task` tool serves as the primary interface for this lifecycle [mcp_server/tools/task_manager.py:15]().

### State Reconciliation Logic
Because task runners may be spawned as standalone processes, the system must reconcile multiple sources of truth to determine the actual status of a task [mcp_server/tools/task_manager.py:91-172]().

**Entity Association: Task State Sources**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Task Status"]
        B["Process Health"]
    end

    subgraph "Code Entity Space"
        A --- C["status.json"]
        A --- D["sessions table (SQLite)"]
        B --- E["_pid_alive()"]
        B --- F["DeviceExecutionLock.get_active_owners()"]
    end

    C -- "Reads/Writes" --> G["trace_store.py"]
    D -- "Queried by" --> H["_reconcile_task_state"]
    E -- "Checked by" --> H
    F -- "Checked by" --> H
```
**Sources:** [mcp_server/tools/task_manager.py:91-172](), [mcp_server/tools/task_manager.py:46-51]()

### Reconciliation Invariants
The `_reconcile_task_state` function enforces specific logic to handle edge cases in process spawning and termination:
1.  **Startup Grace Window**: A task is assumed alive for the first 45 seconds (`_STARTUP_GRACE_SECONDS`) even if the PID is not yet detectable, accounting for launcher overhead [mcp_server/tools/task_manager.py:43](), [mcp_server/tools/task_manager.py:165]().
2.  **Lock Layer Persistence**: If the `DeviceExecutionLock` still tracks the `session_id` as a queued or active owner, the task is considered alive regardless of PID status [mcp_server/tools/task_manager.py:168-172]().
3.  **Terminal Verdict Protection**: A database terminal status (e.g., `completed`) will not override a `status.json` that is already terminal, unless it is correcting a previously inferred liveness failure [mcp_server/tools/task_manager.py:140-158]().

**Sources:** [mcp_server/tools/task_manager.py:43](), [mcp_server/tools/task_manager.py:54-61](), [mcp_server/tools/task_manager.py:91-172]()

## 3. Data Flow & IPC Isolation

Artemis uses a strict concurrency model to ensure only one task controls a specific device at a time. This is mediated by the `DeviceExecutionLock` and the `ARTEMIS_IPC_PORT` mechanism.

### Concurrency and Locking
The `DeviceExecutionLock` implements a PID-aware FIFO lease system [artemis/runtime/device_lock.py:72-82]().
*   **Per-Device Mutex**: Uses atomic file creation (`.lock` files) named after the device serial [artemis/runtime/device_lock.py:132]().
*   **Stale Lock Detection**: The system verifies the owner PID and its creation time to detect and prune locks left by crashed processes [artemis/runtime/device_lock.py:176-200]().

### IPC Port Isolation
During task execution, the `ARTEMIS_IPC_PORT` environment variable is used to route telemetry and status updates. The `admin_console` server starts an IPC server that listens for these updates. When `adb_server.py` runs in stdio mode, it explicitly clears `ARTEMIS_IPC_PORT` to prevent child processes from attempting to connect to the primary `DataEngine` [artemis/mcp/adb_server.py:84](). This ensures that the `adb_server` operates in isolation, preventing potential conflicts or deadlocks with the main `DataEngine` instance.

**System Architecture: IPC & Task Management**
```mermaid
sequenceDiagram
    participant MCP as "FastMCP (adb_server.py)"
    participant TM as "Task Manager (task_manager.py)"
    participant DL as "DeviceExecutionLock"
    participant DE as "DataEngine (SQLite)"
    participant AdminConsole as "Admin Console (TaskQueueService)"

    AdminConsole->>DL: "acquire(device_id)"
    DL-->>AdminConsole: "Lock Granted"
    TM->>DE: "SELECT status FROM sessions"
    DE-->>TM: "Status Data"
    TM->>TM: "_reconcile_task_state()"
    Note over TM: "Validates PID Liveness"
    TM->>MCP: "inject_instruction(text)"
    MCP->>MCP: "os.environ['ARTEMIS_IPC_PORT'] = ''"
```
**Sources:** [artemis/runtime/device_lock.py:72-139](), [artemis/mcp/adb_server.py:84](), [mcp_server/tools/task_manager.py:91-172](), [apps/admin_console/services/task_queue_service.py:100-104]()

## 4. Trace Storage Structure

All MCP tasks generate a trace directory identified by a unique `trace_id`. The `trace_store` utility manages this directory structure [mcp_server/tools/task_manager.py:46-51]().

| File | Purpose |
| :--- | :--- |
| `status.json` | The primary state file containing `task_desc`, `status`, `pid`, and `result` [mcp_server/tools/task_manager.py:105-106]() |
| `stdout.log` | Captured standard output from the task runner process [apps/admin_console/services/worker_process_io.py:66-70]() |
| `stderr.log` | Captured error output (often redirected to `stdout.log` in `worker_process_io`) [apps/admin_console/services/worker_process_io.py:47]() |
| `notes/` | Directory for agent-generated scratchpads or plan documents |

**Sources:** [mcp_server/tools/task_manager.py:46-51](), [apps/admin_console/services/worker_process_io.py:46-70]()

---

# Page: LLM Service & Model Routing

# LLM Service & Model Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.html](apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.html)
- [apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.scss](apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.scss)
- [apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.ts](apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.ts)
- [apps/showcase_ui/src/app/services/agent.service.ts](apps/showcase_ui/src/app/services/agent.service.ts)
- [artemis/llm/__init__.py](artemis/llm/__init__.py)
- [artemis/llm/router.py](artemis/llm/router.py)
- [artemis/services/llm.py](artemis/services/llm.py)
- [artemis/utils/notes.py](artemis/utils/notes.py)
- [tests/fixtures/action_surfaces/adb_server_manifest.json](tests/fixtures/action_surfaces/adb_server_manifest.json)
- [tests/unit/mcp/test_action_specs.py](tests/unit/mcp/test_action_specs.py)
- [tests/unit/mcp/test_adb_server_contract.py](tests/unit/mcp/test_adb_server_contract.py)
- [tests/unit/test_llm_grounding.py](tests/unit/test_llm_grounding.py)

</details>



Artemis provides a unified interface for interacting with multiple Large Language Model (LLM) providers, including Google (Gemini), OpenAI (GPT), and Anthropic (Claude). This subsystem handles role-based model dispatching, robust error handling with exponential backoff, and a unique pause-resume mechanism for handling transient provider failures or quota exhaustion.

## Service Architecture

The LLM service is built around the `RobustChatModelWrapper` [artemis/services/llm.py:246-270](), which wraps standard LangChain `BaseChatModel` instances to provide Artemis-specific features like telemetry, thought stream recording, and standardized retry logic.

### Entity Relationship: LLM Service to Code
The following diagram illustrates how the logical concepts of model routing and robust execution map to specific classes and functions in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Selection"]
        B["Error Recovery"]
        C["Execution Pause"]
    end

    subgraph "Code Entity Space"
        direction TB
        A1["ModelRouter"]
        A2["ModelProvider (Enum)"]
        B1["RobustChatModelWrapper"]
        B2["robust_retry_async (Decorator)"]
        C1["PAUSE_FILE"]
        C2["_handle_llm_pause_and_resume"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    B1 --> B2
    C --> C1
    C1 --> C2

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
```
**Sources:** [artemis/services/llm.py:17-49](), [artemis/llm/router.py:25-45]()

## Multi-Provider Model Router
Artemis uses a centralized `ModelRouter` to resolve which LLM should be used for a specific task or agent node. This selection is governed by the `artemis.jsonc` configuration, allowing for per-node overrides (e.g., using a "Flash" model for perception but a "Pro" model for planning).

*   **Role-Based Dispatch:** Different agents (Planner, Operator, etc.) can be assigned different model presets.
*   **Fallback Chains:** If a primary provider is unavailable, the router can fall back to a secondary provider.
*   **Provider Factories:** Dedicated factories like `ModelFactory.create_model` [tests/unit/test_llm_grounding.py:28]() handle the specific instantiation requirements of each SDK.

For details, see [Multi-Provider Model Router](#6.1).

**Sources:** [artemis/llm/router.py:228-250](), [artemis/config.py:37-46]()

## Robust Retry & Pause-Resume Mechanism
To handle the instability of cloud LLM APIs, Artemis implements a sophisticated retry and pause system. Unlike standard retries, Artemis provides deep visibility into the retry process via the Data Engine.

*   **Robust Wrapper:** The `RobustChatModelWrapper` intercepts `ainvoke` and `astream` calls to inject telemetry and error handling [artemis/services/llm.py:246-270]().
*   **Telemetry Interception:** The `_record_llm_retry` function [artemis/services/llm.py:124-197]() captures internal logs from provider SDKs (like Google's Gemini SDK) to display real-time retry status in the UI.
*   **Pause-Resume Lifecycle:** When a terminal (but recoverable) error occurs, such as a `503 Service Unavailable`, Artemis creates a `PAUSE_FILE` [artemis/config/__init__.py:100](). This halts the agent's execution loop and notifies the user, allowing the system to resume once the provider recovers without losing the current task state [artemis/services/llm.py:408-430]().

### LLM Invocation Flow
This diagram bridges the request lifecycle to the telemetry and retry components.

```mermaid
sequenceDiagram
    participant C as ArtemisContext
    participant W as RobustChatModelWrapper
    participant R as robust_retry_async
    participant T as _record_llm_retry
    participant D as DataEngine

    C->>W: ainvoke(messages)
    W->>R: call with backoff
    R->>T: Intercept SDK Logs
    T->>D: record_trace("llm_retry")
    alt Terminal Error
        R->>W: Raise Exception
        W->>D: record_trace("llm_pause")
        Note over W: Create PAUSE_FILE
    else Success
        R->>W: Return AIMessage
    end
    W->>C: Return Result
```
**Sources:** [artemis/services/llm.py:99-132](), [artemis/services/llm.py:246-280](), [artemis/services/llm.py:124-197]()

For details, see [Robust Retry & Pause-Resume Mechanism](#6.2).

## Telemetry & Visibility
Every LLM interaction is recorded by the `DataEngine`. This includes:
*   **Prompt/Response Logs:** The exact messages sent and received.
*   **Retry Aggregation:** The `StepRepository` and `tool-formatter.util.ts` aggregate multiple retry attempts into a single user-visible event to avoid UI clutter [apps/showcase_ui/src/app/utils/action-formatter.util.ts:179-193]().
*   **Wait Time Tracking:** Total time spent waiting for provider recovery is tracked in the `waited_seconds` payload [artemis/services/llm.py:427-428]().

**Sources:** [artemis/data_engine/trace.py:48-50](), [apps/showcase_ui/src/app/utils/action-formatter.util.ts:179-193]()

---

# Page: Multi-Provider Model Router

# Multi-Provider Model Router

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/config/llm.py](artemis/config/llm.py)
- [artemis/llm/__init__.py](artemis/llm/__init__.py)
- [artemis/llm/router.py](artemis/llm/router.py)
- [artemis/utils/notes.py](artemis/utils/notes.py)
- [tests/fixtures/action_surfaces/adb_server_manifest.json](tests/fixtures/action_surfaces/adb_server_manifest.json)
- [tests/unit/mcp/test_action_specs.py](tests/unit/mcp/test_action_specs.py)
- [tests/unit/mcp/test_adb_server_contract.py](tests/unit/mcp/test_adb_server_contract.py)
- [tests/unit/test_llm_gateway.py](tests/unit/test_llm_gateway.py)
- [tests/unit/test_llm_grounding.py](tests/unit/test_llm_grounding.py)

</details>



The Multi-Provider Model Router is the central intelligence dispatch system in Artemis. it enables the framework to abstract away specific LLM provider implementations (Google Gemini, OpenAI, Anthropic) and provides a unified interface for role-based model selection, automated fallback chains, and robust retry logic. This system ensures that different agent nodes (e.g., Planner, Operator, Video Analyzer) can utilize the most appropriate model for their specific reasoning requirements while maintaining system-wide resilience.

## Core Components

The routing system is built upon a hierarchical configuration and factory pattern that maps abstract agent roles to concrete model endpoints.

### ModelProvider & ModelEndpoint
The system defines supported providers via the `ModelProvider` enum and configures specific model instances using `ModelEndpoint`.

*   **ModelProvider**: An enumeration of supported backends, including `GOOGLE`, `VERTEX_AI`, `OPENAI`, `ANTHROPIC`, `OPENROUTER`, `XAI`, `OLLAMA`, `VLLM`, and `CUSTOM` [artemis/llm/router.py:37-48](). It also provides a `from_string` class method to convert various string representations into canonical `ModelProvider` values [artemis/llm/router.py:50-85]().
*   **ModelEndpoint**: A configuration object defining a specific model's parameters, including provider, model name, temperature, thinking budget, reasoning effort, and whether grounding is enabled [artemis/llm/router.py:87-113](). It also includes a `cache_key` method to generate a unique identifier for caching model instances based on their configuration [artemis/llm/router.py:115-133]().

### ModelRouter
The `ModelRouter` class acts as the primary dispatcher. It resolves which model to use based on the `AgentNode` requesting it and the active execution profile (Flash vs. Pro) [artemis/config/llm.py:145-165]().

**Key Functions:**
*   `get_model_for_node`: Resolves the primary `ModelEndpoint` for a specific agent node.
*   `get_fallback_for_node`: Resolves the secondary/backup `ModelEndpoint` if the primary fails.

### Code Entity Space: Model Dispatch Flow
The following diagram illustrates how a request for an LLM flows from an Agent Node through the Router to the Provider Factories.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["'Find the settings icon'"]
    end

    subgraph "Code Entity Space"
        Node["OperatorNode"]
        Router["ModelRouter"]
        Factory["ModelFactory"]
        
        Node -- "get_model(AgentNode.OPERATOR)" --> Router
        Router -- "lookup(artemis.jsonc)" --> Router
        Router -- "dispatch(ModelProvider.GOOGLE)" --> Factory
        
        subgraph "Provider Factories"
            G["get_google_llm()"]
            O["get_openai_llm()"]
            A["get_anthropic_llm()"]
            V["get_vertex_ai_llm()"]
            OR["get_openrouter_llm()"]
            X["get_xai_llm()"]
            OL["get_ollama_llm()"]
            VL["get_vllm_llm()"]
        end
        
        Factory --> G
        Factory --> O
        Factory --> A
        Factory --> V
        Factory --> OR
        Factory --> X
        Factory --> OL
        Factory --> VL
    end

    G -- "LangChain ChatGoogleGenerativeAI" --> Node
```
Sources: [artemis/llm/router.py:37-113](), [artemis/config/llm.py:145-165]()

---

## Configuration: artemis.jsonc

The router behavior is governed by `artemis.jsonc`. This file allows fine-grained control over which models are assigned to which agent roles.

### Global Defaults and Presets
The `default` block defines the baseline model for all nodes. The `presets` block allows users to define named configurations (e.g., `gemini-flagship`, `cost-saving`) that can be toggled globally.

### Per-Node Overrides
Specific agent nodes can override the global default to use specialized models. For example, the `object_detector` node is typically configured to use specialized robotics/spatial models like `gemini-robotics-er-2-preview` for accurate coordinate grounding.

| Node Name | Typical Role | Recommended Model Characteristic |
| :--- | :--- | :--- |
| `planner` | Goal decomposition | High reasoning / Thinking level [artemis/config/llm.py:148]() |
| `operator` | UI Interaction | Multimodal (Vision + Tool use) [artemis/config/llm.py:151]() |
| `object_detector` | Spatial Grounding | Specialized ER/Robotics models [artemis/config/llm.py:141]() |
| `hopper` | App Navigation | Lightweight/Fast models [artemis/config/llm.py:139]() |

Sources: [artemis/config/llm.py:134-165]()

---

## Model Factories and Caching

Artemis uses a connection-pooled approach to model instantiation to minimize overhead and ensure consistent configuration.

### Provider-Specific Factories
The `ModelFactory` contains static methods to generate LangChain-compatible model instances:
*   `get_google_llm`: Configures `ChatGoogleGenerativeAI` with safety settings and Gemini-specific features like thinking levels.
*   `get_openai_llm`: Configures `ChatOpenAI` for GPT-4o or local Ollama endpoints.
*   `get_anthropic_llm`: Configures `ChatAnthropic`.
*   `get_vertex_ai_llm`: Configures `ChatVertexAI` for Google Cloud Vertex AI models.
*   `get_openrouter_llm`: Configures `ChatOpenRouter` for OpenRouter models.
*   `get_xai_llm`: Configures `ChatXAI` for xAI models.
*   `get_ollama_llm`: Configures `ChatOllama` for local Ollama instances.
*   `get_vllm_llm`: Configures `ChatvLLM` for local vLLM instances.

### get_cached_raw_model
To prevent redundant object creation, Artemis employs a caching mechanism via `get_cached_raw_model`. It uses a hash of the `ModelEndpoint` configuration to retrieve or create the underlying LangChain model.

Sources: [artemis/llm/router.py:200-389]()

---

## Fallback Chains and Resilience

The router supports multi-stage resilience through fallback configurations defined in `artemis.jsonc`.

### Fallback Logic
When a primary model fails (e.g., due to quota exhaustion or safety filters), the system automatically attempts to resolve a fallback model.
1.  **Node Fallback**: Checks if the specific node has a `fallback` defined [artemis/config/llm.py:108-110]().
2.  **Global Fallback**: If no node fallback exists, it uses the `default.fallback` model.

### Telemetry and Pause Mechanism
If all models in the chain fail with a recoverable error (like a `503 High Demand`), the system initiates a **Pause-Resume** cycle:
*   **Trace Recording**: The failure is recorded as an `llm_pause` trace.
*   **Pause File**: A `.pause` file is created on disk, halting execution until the user or a timer signals a resume [tests/unit/test_llm_gateway.py:20-21]().
*   **UI Feedback**: The `showcase_ui` consumes these traces to display "Task Paused" status to the user.

### Implementation Diagram: Resilience Chain
This diagram maps the `RobustChatModelWrapper` and its interaction with the `ModelRouter` during a failure event.

```mermaid
sequenceDiagram
    participant A as AgentNode
    participant W as RobustChatModelWrapper
    participant R as ModelRouter
    participant DE as DataEngine
    
    A->>W: ainvoke(input)
    W->>W: Attempt Primary LLM
    alt Primary Fails (Retryable)
        W->>W: Exponential Backoff
    else Primary Fails (Terminal)
        W->>R: get_fallback_for_node(node)
        R-->>W: FallbackEndpoint
        W->>W: Attempt Fallback LLM
    end
    
    alt All Fail (Quota/503)
        W->>DE: record_trace("llm_pause")
        W->>W: create_pause_file()
        Note over W: Execution Halted
    end
```
Sources: [artemis/config/llm.py:108-110](), [tests/unit/test_llm_gateway.py:114-129]()

---

# Page: Robust Retry & Pause-Resume Mechanism

# Robust Retry & Pause-Resume Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/admin_console/database/repositories/step_repository.py](apps/admin_console/database/repositories/step_repository.py)
- [apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.html](apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.html)
- [apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.scss](apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.scss)
- [apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.ts](apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.ts)
- [apps/showcase_ui/src/app/services/agent.service.ts](apps/showcase_ui/src/app/services/agent.service.ts)
- [artemis/llm/reliability.py](artemis/llm/reliability.py)
- [artemis/services/llm.py](artemis/services/llm.py)
- [tests/unit/admin_console/test_step_repository.py](tests/unit/admin_console/test_step_repository.py)
- [tests/unit/agents/test_explorer.py](tests/unit/agents/test_explorer.py)
- [tests/unit/agents/test_explorer_universal.py](tests/unit/agents/test_explorer_universal.py)
- [tests/unit/agents/test_video_reliability.py](tests/unit/agents/test_video_reliability.py)
- [tests/unit/test_llm_pause.py](tests/unit/test_llm_pause.py)
- [tests/unit/test_llm_reliability.py](tests/unit/test_llm_reliability.py)

</details>



Artemis implements a multi-layered resilience strategy to handle the inherent instability of Large Language Model (LLM) APIs, such as rate limits (429), server overloads (503), and transient network timeouts. This mechanism combines automated exponential backoff with a filesystem-based "pause-and-resume" lifecycle for terminal provider errors, ensuring that long-running autonomous tasks are not lost due to external service interruptions.

## Core Resilience Architecture

The system wraps standard LangChain model invocations in a `RobustChatModelWrapper` that manages the lifecycle of a request, including telemetry gathering and error handling.

### LLM Request Lifecycle Diagram

The following diagram illustrates how a request flows through the robust wrapper and how retries are handled either by the provider SDK or by Artemis's internal logic.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTask["User Task / Agent Goal"]
    end

    subgraph "Code Entity Space: artemis/services/llm.py"
        AgentNode["Agent Node (Planner/Operator)"] -- "ainvoke()" --> Wrapper["RobustChatModelWrapper"]
        Wrapper -- "1. Set Context" --> ContextVar["_ACTIVE_LLM_REQUEST"]
        Wrapper -- "2. Call SDK" --> ProviderSDK["Provider SDK (Google/OpenAI/etc)"]
        
        ProviderSDK -- "Transient Error" --> SDKRetry["SDK Internal Retry"]
        SDKRetry -- "Log Interception" --> TelemetryHandler["_ProviderRetryTelemetryHandler"]
        TelemetryHandler -- "record_trace" --> DataEngine["DataEngine"]

        ProviderSDK -- "Terminal Error (503/429)" --> RobustRetry["robust_retry_async Decorator"]
        RobustRetry -- "Backoff/Pause" --> PauseResume["_handle_llm_pause_and_resume"]
        PauseResume -- "Create" --> PauseFile["PAUSE_FILE (task_paused.lock)"]
        
        PauseFile -- "Wait for User" --> Resume["User Deletes File"]
        Resume -- "Retry Loop" --> Wrapper
    end
```

**Sources:**
- `artemis/services/llm.py:83-89` (Definition of `_ACTIVE_LLM_REQUEST`)
- `artemis/services/llm.py:173-187` (Definition of `_ProviderRetryTelemetryHandler`)
- `artemis/services/llm.py:465-479` (Definition of `RobustChatModelWrapper`)
- `artemis/services/llm.py:270-305` (Definition of `robust_retry_async`)

---

## RobustChatModelWrapper

The `RobustChatModelWrapper` [artemis/services/llm.py:465-544]() acts as a proxy for `BaseChatModel`. It intercepts `ainvoke` and `astream` calls to provide:

1.  **Request Tracking**: It initializes a unique `request_id` in `_ACTIVE_LLM_REQUEST` to correlate multiple retries into a single logical operation [artemis/services/llm.py:81-89]().
2.  **Telemetry**: It ensures that provider-level events are captured and sent to the `DataEngine` for UI visibility.
3.  **Timeout Enforcement**: It uses `invoke_llm_with_timeout_message` to prevent the agent from hanging indefinitely if a provider fails to respond [artemis/services/llm.py:444-462]().

**Sources:**
- `artemis/services/llm.py:465-544` (Implementation of `RobustChatModelWrapper`)
- `artemis/services/llm.py:444-462` (Implementation of `invoke_llm_with_timeout_message`)

---

## Retry Strategy & Exponential Backoff

Artemis uses the `robust_retry_async` decorator [artemis/services/llm.py:270-305]() to wrap model calls. This decorator implements:

| Feature | Implementation Detail |
| :--- | :--- |
| **Max Retries** | Configurable via `settings.LLM_MAX_RETRIES` (Default: 8) [artemis/services/llm.py:273](). |
| **Backoff Type** | Exponential backoff with jitter [artemis/llm/reliability.py:150-151](). |
| **Retryable Errors** | Specifically targets `429` (Rate Limit) and `503` (Overloaded) errors, along with other transient issues like timeouts and connection errors [artemis/llm/reliability.py:93-100](). |
| **Pause Trigger** | If retries are exhausted or a severe quota error occurs, the system transitions to a "Pause" state instead of crashing [artemis/services/llm.py:299-301](). |

**Sources:**
- `artemis/services/llm.py:270-305` (Function `robust_retry_async`)
- `artemis/llm/reliability.py:85-109` (Error categorization in `classify_failure`)
- `artemis/llm/reliability.py:140-152` (Retry policy and delay calculation)

---

## Pause-Resume Lifecycle

When a terminal LLM error occurs, Artemis invokes `_handle_llm_pause_and_resume` [artemis/services/llm.py:218-267]().

1.  **File Creation**: A file named `task_paused.lock` (defined by `PAUSE_FILE` in `artemis.config`) is created in the trace directory [artemis/services/llm.py:246]().
2.  **Telemetry Emission**: A trace of type `llm_call` and name `llm_pause` is recorded [artemis/services/llm.py:230-244](). The UI uses this to show a "Task Paused" notification to the user.
3.  **Blocking Wait**: The execution thread enters an `asyncio.sleep` loop, checking for the existence of the `PAUSE_FILE` every 2 seconds [artemis/services/llm.py:255-259]().
4.  **Resumption**: Once the user resolves the issue (e.g., switches API keys or waits for quota reset) and deletes the file via the UI or CLI, the loop exits, and the LLM call is retried.

**Sources:**
- `artemis/services/llm.py:218-267` (Logic for `_handle_llm_pause_and_resume`)
- `artemis/config.py` (Definition of `PAUSE_FILE` constant)
- `tests/unit/test_llm_pause.py:53-74` (Test case for pause error persistence)

---

## Provider SDK Log Interception

Providers like Google (Gemini) often handle their own retries internally within their SDK. To provide transparency in the Artemis UI, the `_ProviderRetryTelemetryHandler` [artemis/services/llm.py:173-215]() intercepts standard library logs.

- **Target**: It listens for logs from `google_genai._api_client` [tests/unit/test_llm_pause.py:79]().
- **Parsing**: It uses regex to extract `delay` and `error` messages from the SDK's text-based logs [artemis/services/llm.py:176-177]().
- **Normalization**: It converts these unstructured logs into `llm_retry` traces that the `DataEngine` can persist [artemis/services/llm.py:206-215]().

### Telemetry Normalization Diagram

This diagram shows how raw logs and errors are transformed into structured UI components.

```mermaid
graph LR
    subgraph "Raw Data"
        SDKLog["'Retrying in 1.18s as it raised 503'"]
        ErrObj["RuntimeError: 429 Quota Exceeded"]
    end

    subgraph "Logic: artemis/services/llm.py"
        Handler["_ProviderRetryTelemetryHandler"]
        Recorder["_record_llm_retry"]
    end

    subgraph "UI Logic: apps/showcase_ui/src/app/services/agent.service.ts"
        AgentService["AgentService"]
        StepRepository["StepRepository"]
    end

    SDKLog --> Handler
    ErrObj --> Recorder
    Handler --> Recorder
    Recorder -- "trace_id" --> StepRepository["apps/admin_console/database/repositories/step_repository.py"]
    StepRepository -- "normalized trace" --> AgentService
    AgentService -- "group retries" --> UI["Showcase UI: 'Retrying (Attempt 2)...'"]
```

**Sources:**
- `artemis/services/llm.py:173-215` (Definition of `_ProviderRetryTelemetryHandler`)
- `apps/admin_console/database/repositories/step_repository.py:49-75` (Normalization of `llm_retry` traces)
- `apps/showcase_ui/src/app/services/agent.service.ts:23-26` (AgentService consuming stream data)
- `tests/unit/admin_console/test_step_repository.py:6-30` (Normalization of legacy pause logs)
- `tests/unit/admin_console/test_step_repository.py:48-75` (Normalization of `llm_retry` traces)

---

## Timeout Management

To prevent "zombie" tasks, Artemis uses `invoke_llm_with_timeout_message` [artemis/services/llm.py:444-462](). This utility wraps the coroutine with `asyncio.wait_for`. If the timeout is reached, it emits a specific user-facing log message before raising a `TimeoutError`, which then triggers the standard retry/pause logic.

**Sources:**
- `artemis/services/llm.py:444-462` (Implementation of `invoke_llm_with_timeout_message`)
- `tests/unit/test_llm_pause.py:10-35` (Test verifying cancellation propagation in timeout wrapper)

---

# Page: Admin Console & Web UI

# Admin Console & Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [apps/admin_console/routers/tasks.py](apps/admin_console/routers/tasks.py)
- [apps/admin_console/server.py](apps/admin_console/server.py)
- [artemis/interfaces/cli/commands/init.py](artemis/interfaces/cli/commands/init.py)
- [artemis/interfaces/cli/commands/mcp.py](artemis/interfaces/cli/commands/mcp.py)
- [artemis/interfaces/cli/commands/ui.py](artemis/interfaces/cli/commands/ui.py)
- [artemis/mcp/adb_server.py](artemis/mcp/adb_server.py)
- [artemis/runtime/device_lock.py](artemis/runtime/device_lock.py)
- [mcp_server/README.md](mcp_server/README.md)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)

</details>



The Artemis Admin Console and Web UI provide a centralized management and observability layer for autonomous mobile automation tasks. This subsystem consists of a high-performance FastAPI backend that manages task execution, real-time telemetry, and persistent storage, coupled with a modern Angular 19 frontend designed for deep trace inspection and live agent monitoring.

### System Overview

The interaction between the user and the agent is mediated by a multi-layered architecture that bridges real-time execution data with long-term diagnostic storage.

```mermaid
graph TD
    subgraph "Frontend (Angular 19)"
        UI["Showcase UI"]
        AS["AgentService (SSE/HTTP)"]
        UI --> AS
    end

    subgraph "Backend (FastAPI)"
        SVR["server.py (FastAPI)"]
        TQS["TaskQueueService"]
        IPC["IPCService (Unix/TCP Socket)"]
        SR["Session/Step Repositories"]
        
        SVR --> TQS
        SVR --> IPC
        SVR --> SR
    end

    subgraph "Data Layer"
        DB[("DataEngine (SQLite)")]
        FS["File System (Replays/Images)"]
        SR --> DB
    end

    subgraph "Execution Layer"
        Runner["Reactive/Graph Runner"]
        Runner -- "Events" --> IPC
        Runner -- "Logs/Steps" --> DB
    end

    AS -- "SSE Stream" --> SVR
    AS -- "REST API" --> SVR
```
**Sources:** [apps/admin_console/server.py:93-103](), [apps/showcase_ui/src/app/services/agent.service.ts:64-73](), [apps/admin_console/services/ipc_service.py:1-20]()

---

### Admin Console Backend (FastAPI)

The backend serves as the orchestration hub for the Artemis environment. It is responsible for managing the lifecycle of automation tasks, serving media assets (screenshots and replays), and providing a real-time bridge via Server-Sent Events (SSE).

*   **Task Orchestration**: The `TaskQueueService` manages the scheduling and execution of agent runs, ensuring device locks are respected and processes are supervised.
*   **State Management**: `ServerState` maintains the single source of truth for active runs, pending queue items, and IPC subscribers.
*   **Data Access**: Specialized repositories like `StepRepository` and `SessionRepository` handle complex SQL queries to reconstruct agent history and format raw LLM traces for UI consumption.

For technical details on the API endpoints and service logic, see [Admin Console Backend](#7.1).

**Sources:** [apps/admin_console/server.py:185-195](), [apps/admin_console/core/state.py:45-77](), [apps/admin_console/database/repositories/step_repository.py:25-36]()

---

### Showcase UI Frontend (Angular)

The Showcase UI is an Angular 19 application built for high-density information display. It provides developers and users with a "live" view of what the agent is seeing and thinking. The UI is served from the `apps/showcase_ui` directory and can be built using `npm install` and `npm run build` [Makefile:39-41](). The `artemis ui` CLI command handles building and serving the UI [artemis/interfaces/cli/commands/ui.py:27-28]().

*   **Real-time Streaming**: The `AgentService` consumes SSE streams from the backend to update the UI without page refreshes, handling complex transitions between "pending," "running," and "completed" states.
*   **Visual Debugging**: Components like the `AgentStreamComponent` consolidate logs, tool calls, and screenshots into a cohesive timeline, often utilizing typewriter effects and action visualizations to represent agent progress.
*   **Replay System**: Integrates with the `media_service` to provide frame-accurate playback of agent actions on the target device.

For details on the frontend components and state management, see [Showcase UI Frontend (Angular)](#7.2).

**Sources:** [apps/showcase_ui/src/app/services/agent.service.ts:75-136](), [apps/showcase_ui/src/app/services/agent.service.ts:28-42](), [Makefile:39-41](), [artemis/interfaces/cli/commands/ui.py:27-28]()

---

### Diagnostics & Readiness

To ensure reliable execution, the UI integrates a diagnostic layer that probes the host environment before tasks are launched.

| Probe Category | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Device** | `AdbDeviceProbe` | Verifies ADB connectivity and device authorization. |
| **Toolchain** | `ToolchainProbe` | Checks for required binaries like `scrcpy` and `ffmpeg`. |
| **Credentials** | `LLMCredentialsProbe` | Validates environment variables for Google, OpenAI, or Anthropic. |
| **Runtime** | `PythonRuntimeProbe` | Ensures necessary packages and Python versions are available. |

The `ReadinessEngine` aggregates these checks into a `SystemReadinessReport`, which is displayed on the UI home page to prevent execution failures due to misconfiguration. For details, see [Diagnostics & Device Readiness](#7.3).

**Sources:** [apps/admin_console/routers/system.py:1-30](), [apps/showcase_ui/src/app/core/models/session.model.ts:21-24]()

---

### Data Reconciliation & Liveness

A critical role of the Admin Console is reconciling the state between the persistent database and the actual OS processes. The `mobile_manage_task` logic demonstrates how the system verifies if a task is truly alive by checking:
1.  **Process Liveness**: Using `psutil` to check the PID recorded in the `DataEngine` DB.
2.  **Device Locks**: Verifying if the `DeviceExecutionLock` still tracks the session.
3.  **Grace Windows**: Allowing a `_STARTUP_GRACE_SECONDS` period (default 45s) for slow venv initializations.

```mermaid
sequenceDiagram
    participant UI as Showcase UI
    participant SVR as FastAPI Server
    participant DB as DataEngine (SQLite)
    participant PROC as OS Process (Runner)

    UI->>SVR: GET /sessions/{id}/status
    SVR->>DB: Query session (status, pid)
    DB-->>SVR: Return "running", PID 1234
    SVR->>SVR: _pid_alive(1234)
    alt Process Dead
        SVR->>SVR: Check DeviceExecutionLock
        SVR->>DB: Update status to "failed" (Liveness Failure)
        SVR-->>UI: Return "failed"
    else Process Alive
        SVR-->>UI: Return "running"
    end
```
**Sources:** [mcp_server/tools/task_manager.py:77-110](), [mcp_server/tools/task_manager.py:144-163](), [apps/admin_console/core/state.py:22-43]()

---

# Page: Admin Console Backend

# Admin Console Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/admin_console/core/state.py](apps/admin_console/core/state.py)
- [apps/admin_console/database/connection.py](apps/admin_console/database/connection.py)
- [apps/admin_console/database/repositories/session_repository.py](apps/admin_console/database/repositories/session_repository.py)
- [apps/admin_console/database/repositories/step_repository.py](apps/admin_console/database/repositories/step_repository.py)
- [apps/admin_console/database/repositories/trace_repository.py](apps/admin_console/database/repositories/trace_repository.py)
- [apps/admin_console/replay_manager.py](apps/admin_console/replay_manager.py)
- [apps/admin_console/routers/sessions.py](apps/admin_console/routers/sessions.py)
- [apps/admin_console/routers/steps.py](apps/admin_console/routers/steps.py)
- [apps/admin_console/services/media_service.py](apps/admin_console/services/media_service.py)
- [apps/admin_console/services/task_queue_service.py](apps/admin_console/services/task_queue_service.py)
- [apps/admin_console/services/worker_process_io.py](apps/admin_console/services/worker_process_io.py)
- [artemis/runtime/__init__.py](artemis/runtime/__init__.py)
- [artemis/runtime/awake_lease.py](artemis/runtime/awake_lease.py)
- [artemis/runtime/server_lifecycle.py](artemis/runtime/server_lifecycle.py)
- [mcp_server/notifiers/agentapi.py](mcp_server/notifiers/agentapi.py)
- [mcp_server/tools/task_manager.py](mcp_server/tools/task_manager.py)
- [mcp_server/tools/task_runner.py](mcp_server/tools/task_runner.py)
- [tests/unit/admin_console/test_step_repository.py](tests/unit/admin_console/test_step_repository.py)
- [tests/unit/admin_console/test_task_queue_service.py](tests/unit/admin_console/test_task_queue_service.py)
- [tests/unit/runtime/test_device_lock.py](tests/unit/runtime/test_device_lock.py)
- [tests/unit/test_llm_pause.py](tests/unit/test_llm_pause.py)

</details>



The Artemis Admin Console Backend is a **FastAPI-based** orchestration server that manages the lifecycle of autonomous mobile automation tasks. It provides a centralized hub for task queuing, device allocation, real-time telemetry streaming via IPC, and media management for trace inspection. It serves as the primary bridge between the user-facing Angular frontend (Showcase UI) and the underlying Artemis execution engine.

## Core Architecture & Server Lifecycle

The backend is initialized in `server.py`, which orchestrates the startup and shutdown of several background services, including the Task Queue, IPC Server, and Android "Awake" service.

### Server State Management
The `ServerState` class in [apps/admin_console/core/state.py:23-60]() acts as the singleton source of truth for the running server. It tracks:
*   **Active Runs**: A mapping of `session_id` to process information, including the `asyncio.subprocess.Process` handle [apps/admin_console/core/state.py:56-56]().
*   **IPC Subscribers**: Callbacks for broadcasting events to connected clients [apps/admin_console/core/state.py:27-27]().
*   **Queue Items**: The unified FIFO list of pending and running tasks [apps/admin_console/core/state.py:59-59]().

### Startup and Shutdown Orchestration
The server implements rigorous lifecycle hooks to ensure no orphaned processes or stale locks remain:
*   **Startup**: Cleans up stale filesystem-based device locks, marks orphaned DB sessions as failed, and starts the `TaskQueueService.queue_worker` [apps/admin_console/server.py:106-127]().
*   **Shutdown**: Sets a global `is_shutting_down` flag, cancels all in-flight run coroutines, terminates worker subprocesses, and releases all reserved device tickets [apps/admin_console/server.py:129-182]().

### Code Entity Mapping: Server Orchestration
```mermaid
graph TD
    subgraph "Admin Console Server (server.py)"
        FastAPI["FastAPI App"]
        State["ServerState (state.py)"]
        Queue["TaskQueueService (task_queue_service.py)"]
        IPC["IPCService (ipc_service.py)"]
    end

    FastAPI -- "on_startup" --> Queue
    FastAPI -- "on_startup" --> IPC
    Queue -- "spawns" --> Worker["queue_worker() Loop"]
    Worker -- "manages" --> Subprocess["Artemis Worker Process"]
    
    State -- "tracks" --> Subprocess
    State -- "manages" --> Lock["DeviceExecutionLock (device_lock.py)"]
```
**Sources:** [apps/admin_console/server.py:106-182](), [apps/admin_console/core/state.py:23-182](), [apps/admin_console/services/task_queue_service.py:59-102]()

## Task Queue Service

The `TaskQueueService` manages the FIFO execution of automation tasks across multiple connected Android devices. It isolates the UI server from the heavy lifting of agent execution by spawning dedicated worker processes.

### Task Submission Flow
1.  **Request**: The `/api/run` endpoint receives a `RunRequest` [apps/admin_console/routers/tasks.py:69-70]().
2.  **Readiness Probe**: The `readiness_engine` verifies the target device is not locked and is at the home screen [apps/admin_console/routers/tasks.py:87-102]().
3.  **Enqueue**: Tasks are added to `state.queue_items` with a status of `pending` [apps/admin_console/services/task_queue_service.py:204-260]().
4.  **Worker Pick-up**: The `queue_worker` loop continuously polls for the next pending task [apps/admin_console/services/task_queue_service.py:348-430]().

### Process Isolation and Logging
Worker processes are isolated to prevent `CTRL_C` signals from the UI server from killing them prematurely. On Windows, this is achieved using `CREATE_NO_WINDOW` and `CREATE_NEW_PROCESS_GROUP` [apps/admin_console/services/worker_process_io.py:50-51](). The service captures worker `stdout/stderr` and tees it into a session-specific `stdout.log` while simultaneously forwarding it to the server's console [apps/admin_console/services/worker_process_io.py:54-104]().

### Graceful Shutdown of Worker Processes
The `TaskQueueService` implements a graceful shutdown mechanism for worker processes. When a cancellation is requested, it writes a cancel marker that the worker polls for. If the worker does not terminate within a `DEFAULT_CANCEL_GRACE_SECONDS` period (default 45 seconds, configurable via `ARTEMIS_CANCEL_GRACE_SECONDS`), it is hard-killed [apps/admin_console/services/task_queue_service.py:98-154](). This allows the worker to finalize screen recordings, compile trace folders, and release device leases.

### Code Entity Mapping: Task Lifecycle
| Code Entity | Responsibility | File Reference |
| :--- | :--- | :--- |
| `RunRequest` | Pydantic schema for task submission | [apps/admin_console/schemas/task_schema.py]() |
| `enqueue_tasks` | Validates and adds tasks to the global state queue | [apps/admin_console/services/task_queue_service.py:204-260]() |
| `queue_worker` | The main loop that waits for `wake_event` to process the queue | [apps/admin_console/services/task_queue_service.py:348-430]() |
| `_execute_task_item` | Handles the `asyncio.create_subprocess_exec` call and lifecycle | [apps/admin_console/services/task_queue_service.py:432-580]() |
| `DeviceExecutionLock` | Filesystem-based mutex for per-device serial execution | [artemis/runtime/device_lock.py:72-131]() |
| `_stop_worker_gracefully` | Initiates graceful cancellation and schedules hard-kill fallback | [apps/admin_console/services/task_queue_service.py:98-154]() |

**Sources:** [apps/admin_console/services/task_queue_service.py:44-580](), [apps/admin_console/routers/tasks.py:69-127](), [artemis/runtime/device_lock.py:15-131](), [apps/admin_console/services/worker_process_io.py:45-104]()

## API Routers

The backend is modularized into several specialized routers:

### 1. Tasks Router (`/api/tasks`)
Manages task lifecycle commands and recommendations.
*   `GET /api/tasks/presets`: Returns smart task recommendations based on installed device packages [apps/admin_console/routers/tasks.py:45-57]().
*   `POST /api/run`: Enqueues new automation tasks [apps/admin_console/routers/tasks.py:69-127]().
*   `POST /api/stop`: Terminates running tasks by `session_id` or `device_id` [apps/admin_console/routers/tasks.py:137-168]().

### 2. Sessions Router (`/api/sessions`)
Provides data for the trace list and session details.
*   `GET /api/sessions`: Lists all sessions, reconciling "running" status with real process liveness and auto-harvesting orphaned sessions [apps/admin_console/routers/sessions.py:39-158]().
*   `GET /api/sessions/{id}/tree`: Returns the step hierarchy for a specific session [apps/admin_console/routers/sessions.py:169-171]().

### 3. Steps Router (`/api/steps`)
Provides detailed information about individual steps within a session.
*   `GET /api/steps/{step_id}`: Retrieves a specific step by its ID.
*   `GET /api/steps/{step_id}/screenshot`: Fetches the screenshot associated with a step.
*   `GET /api/steps/{step_id}/hierarchy`: Retrieves the UI hierarchy XML for a step.
*   `GET /api/steps/{step_id}/llm_trace`: Provides the LLM trace data for a step.

The `StepRepository` [apps/admin_console/database/repositories/step_repository.py:25-30]() is responsible for querying and formatting step data, including cleaning values to remove non-serializable or internal Python representations [apps/admin_console/database/repositories/step_repository.py:38-72]() and extracting token usage from LLM trace payloads [apps/admin_console/database/repositories/step_repository.py:100-165]().

### 4. Media Router (`/api/media` & `/videos`)
Handles retrieval of screenshots and video recordings.
*   **Video Playback**: The `get_video` endpoint serves `.mp4`, `.webm`, and `.mkv` files [apps/admin_console/routers/media.py:57-82]().
*   **Media Service**: The `MediaService` ensures videos are browser-playable by using `ffmpeg` to remux or re-encode non-MP4 containers on-the-fly [apps/admin_console/services/media_service.py:32-95]().

### 5. Stream Router (`/api/stream`)
Provides Server-Sent Events (SSE) for real-time log and step updates. It bridges the internal `ipc_service` events to the web frontend.

### 6. System Router (`/api/system`)
Manages server-level operations.
*   `POST /api/system/shutdown`: Initiates a graceful shutdown of the server [artemis/runtime/server_lifecycle.py:127-157](). This endpoint is protected by a `lifecycle_token` to prevent unauthorized shutdowns.
*   `GET /api/system/status`: Provides the current status of the server, including active tasks, queue, and device readiness.

**Sources:** [apps/admin_console/routers/tasks.py:42-180](), [apps/admin_console/routers/sessions.py:36-171](), [apps/admin_console/routers/steps.py](), [apps/admin_console/database/repositories/step_repository.py:25-179](), [apps/admin_console/routers/media.py:28-159](), [apps/admin_console/services/media_service.py:28-105](), [artemis/runtime/server_lifecycle.py:127-157]()

## Data and IPC Services

### IPC Service (`ipc_service.py`)
The `IPCService` facilitates real-time communication between the Artemis worker processes and the Admin Console. It opens a socket (defined by `ARTEMIS_IPC_PORT`) where workers send JSON-encoded telemetry (logs, screen data, tool calls). The service then broadcasts these events to all connected UI clients via `state.ipc_subscribers`.

### Session and Step Repositories
The backend interacts with the `DataEngine` (a SQLite database) through dedicated repositories:
*   `SessionRepository`: Handles all database queries and updates for sessions, including retrieving all sessions [apps/admin_console/database/repositories/session_repository.py:66-70]() and video recording metadata [apps/admin_console/database/repositories/session_repository.py:72-156](). It also includes logic to determine if a session's worker PID is still alive [apps/admin_console/database/repositories/session_repository.py:51-64]().
*   `StepRepository`: Manages querying and formatting of steps and associated traces, including cleaning values and extracting token usage from LLM traces [apps/admin_console/database/repositories/step_repository.py:25-179]().

### Media Service & Video Indexing
The `MediaService` handles the mapping of session IDs to physical file paths. It builds a `video_index` by scanning the `TRACES_PATH` and benchmark directories [apps/admin_console/services/media_service.py:107-136](). It also provides a "safe" local file server that prevents directory traversal attacks when serving artifacts [apps/admin_console/services/media_service.py:29-30](). The `ensure_browser_playable_video` method [apps/admin_console/services/media_service.py:34-95]() converts video files to browser-compatible MP4 format using `ffmpeg` if necessary, caching conversion results to avoid redundant processing. It also checks if a recording is live to prevent converting an in-progress file [apps/admin_console/services/media_service.py:154-167]().

### Reconciliation Logic
Because tasks can be started via CLI, SDK, or UI, the backend includes reconciliation logic in `mobile_manage_task` to synchronize the `status.json` on disk with the `DataEngine` SQLite database and actual OS process liveness [mcp_server/tools/task_manager.py:91-172](). This ensures that the UI accurately reflects the state of tasks, even if a worker process terminates unexpectedly.

**Sources:** [apps/admin_console/services/ipc_service.py](), [apps/admin_console/services/media_service.py:28-200](), [apps/admin_console/database/repositories/session_repository.py:26-169](), [apps/admin_console/database/repositories/step_repository.py:25-179](), [mcp_server/tools/task_manager.py:91-172]()

---

# Page: Showcase UI Frontend (Angular)

# Showcase UI Frontend (Angular)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/showcase_ui/package-lock.json](apps/showcase_ui/package-lock.json)
- [apps/showcase_ui/package.json](apps/showcase_ui/package.json)
- [apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.html](apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.html)
- [apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.scss](apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.scss)
- [apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.ts](apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.ts)
- [apps/showcase_ui/src/app/components/chat-interface/chat-interface.component.html](apps/showcase_ui/src/app/components/chat-interface/chat-interface.component.html)
- [apps/showcase_ui/src/app/components/chat-interface/chat-interface.component.scss](apps/showcase_ui/src/app/components/chat-interface/chat-interface.component.scss)
- [apps/showcase_ui/src/app/core/models/markdown.model.ts](apps/showcase_ui/src/app/core/models/markdown.model.ts)
- [apps/showcase_ui/src/app/core/models/stream.model.ts](apps/showcase_ui/src/app/core/models/stream.model.ts)
- [apps/showcase_ui/src/app/services/agent.service.spec.ts](apps/showcase_ui/src/app/services/agent.service.spec.ts)
- [apps/showcase_ui/src/app/services/agent.service.ts](apps/showcase_ui/src/app/services/agent.service.ts)
- [apps/showcase_ui/src/app/utils/action-formatter.util.ts](apps/showcase_ui/src/app/utils/action-formatter.util.ts)
- [apps/showcase_ui/src/app/utils/markdown-parser.util.spec.ts](apps/showcase_ui/src/app/utils/markdown-parser.util.spec.ts)
- [apps/showcase_ui/src/app/utils/markdown-parser.util.ts](apps/showcase_ui/src/app/utils/markdown-parser.util.ts)
- [apps/showcase_ui/src/app/utils/stream-aggregator.util.spec.ts](apps/showcase_ui/src/app/utils/stream-aggregator.util.spec.ts)
- [apps/showcase_ui/src/app/utils/stream-aggregator.util.ts](apps/showcase_ui/src/app/utils/stream-aggregator.util.ts)
- [apps/showcase_ui/src/app/utils/tool-formatter.util.spec.ts](apps/showcase_ui/src/app/utils/tool-formatter.util.spec.ts)
- [apps/showcase_ui/src/app/utils/tool-formatter.util.ts](apps/showcase_ui/src/app/utils/tool-formatter.util.ts)
- [apps/showcase_ui/src/styles.scss](apps/showcase_ui/src/styles.scss)
- [artemis/services/llm.py](artemis/services/llm.py)

</details>



The Artemis Showcase UI is a real-time monitoring and control dashboard built with Angular 19. It provides a visual representation of the agent's internal state, execution logs, planning milestones, and live device interactions.

## Core Services & State Management

### AgentService
The `AgentService` acts as the central state orchestrator for the frontend, managing Server-Sent Events (SSE) streaming, session persistence, and task lifecycle.

*   **Streaming & SSE**: It establishes a connection to `/api/stream/events` to receive real-time updates including `step_updated`, `trace_recorded`, `llm_stream`, and `startup_progress` [apps/showcase_ui/src/app/services/agent.service.ts:316-430]().
*   **Session Management**: It maintains a list of active and historical sessions, bridging the gap between database-persisted sessions and transient tasks in the execution queue [apps/showcase_ui/src/app/services/agent.service.ts:75-186]().
*   **Video Playback Logic**: Manages the state for `RecordingPlaybackStatus` (live, processing, ready, failed) and coordinates segment-based video playback for completed tasks [apps/showcase_ui/src/app/services/agent.service.ts:484-580]().
*   **Log Backfilling**: When a user selects a session, `backfillSessionSteps` fetches historical logs from the backend to populate the stream view while maintaining live event synchronization [apps/showcase_ui/src/app/services/agent.service.ts:255-300]().

### Data Flow: Backend to UI
The following diagram illustrates how execution data flows from the Python backend through the Angular service layer to the components.

**Artemis UI Data Flow Pipeline**
```mermaid
graph TD
    subgraph "Backend (FastAPI)"
        A["server.py /api/stream/events"] -- "SSE Stream" --> B["EventSource"]
    end

    subgraph "Frontend Service (AgentService)"
        B -- "raw events" --> C["AgentService.handleMessage()"]
        C -- "type: step_updated" --> D["sessionLogs Signal"]
        C -- "type: llm_stream" --> E["llmStream Signal"]
        C -- "type: startup_progress" --> F["startupProgressBySession Signal"]
    end

    subgraph "Components"
        D & E --> G["AgentStreamComponent"]
        F --> G
        D -- "extractStepReplayFrames" --> H["FloatingVideoPlayerComponent"]
    end
    
    Sources: [apps/showcase_ui/src/app/services/agent.service.ts:316-430](), [apps/showcase_ui/src/app/utils/stream-aggregator.util.ts:25-80]()
```

Sources: [apps/showcase_ui/src/app/services/agent.service.ts:17-64](), [apps/showcase_ui/src/app/services/agent.service.ts:75-186](), [apps/showcase_ui/src/app/services/agent.service.ts:316-430]().

## Component Architecture

### AgentStreamComponent
The `AgentStreamComponent` is the primary log visualization engine. It consolidates heterogeneous log events into a structured timeline.

*   **Log Consolidation**: Uses `consolidateLogsToBlocks` and `groupBlocksToPhases` from `stream-aggregator.util.ts` to transform raw trace events into `StepBlock` and `PhaseBlock` objects [apps/showcase_ui/src/app/utils/stream-aggregator.util.ts:25-80]().
*   **Typewriter Effect**: Implements a real-time typewriter effect for LLM thinking and text streams using the `llmStream` signal [apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.ts:207-250]().
*   **Startup Progress**: Collapses noisy process-level startup events into human-readable milestones (e.g., "Android device connected") via `buildStartupWorkItems` [apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.ts:86-121]().
*   **Action Visualization**: Renders specific UI blocks for Android actions (taps, swipes) and tool calls (Video Analysis, OCR) [apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.html:360-500]().

### FloatingVideoPlayerComponent
A draggable, resizable window that handles three distinct view modes:
1.  **Live Stream**: Displays the live device screen during active runs via a MJPEG stream [apps/showcase_ui/src/app/components/floating-video-player/floating-video-player.component.html:102-131]().
2.  **Video Replay**: Plays back MP4 recordings of completed tasks, supporting multiple segments and variable playback rates [apps/showcase_ui/src/app/components/floating-video-player/floating-video-player.component.ts:120-131]().
3.  **Step Replay**: A "slideshow" mode that iterates through `StepReplayFrame` objects, overlaying action coordinates (taps/swipes) directly onto screenshots [apps/showcase_ui/src/app/components/floating-video-player/floating-video-player.component.ts:70-99]().

**Visual Grounding Logic**
```mermaid
graph LR
    subgraph "Code Entity Space"
        A["AgentStreamComponent"] -- "User clicks 'Show Replay'" --> B["AgentService.setPlayerMode('steps')"]
        B --> C["FloatingVideoPlayerComponent"]
        C -- "uses" --> D["drawActionCoordinatesOnOverlay()"]
        D -- "calculates" --> E["Canvas Overlay"]
    end

    subgraph "Visual Space"
        E -- "renders" --> F["Red Circle at [x, y]"]
        F -- "indicates" --> G["Physical Tap Location"]
    end
    
    Sources: [apps/showcase_ui/src/app/components/floating-video-player/floating-video-player.component.ts:163-167](), [apps/showcase_ui/src/app/utils/image-overlay.util.ts:20-50]()
```

Sources: [apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.ts:17-44](), [apps/showcase_ui/src/app/components/floating-video-player/floating-video-player.component.ts:42-117](), [apps/showcase_ui/src/app/utils/stream-aggregator.util.ts:25-80]().

## Utility Functions & Formatting

### Stream Aggregator Utilities
Located in `stream-aggregator.util.ts`, these functions handle the complexity of merging disparate data streams:
*   `consolidateLogsToBlocks`: Merges `llm_stream` events with `step_updated` events to ensure that thinking text appears associated with the correct step [apps/showcase_ui/src/app/utils/stream-aggregator.util.ts:25-50]().
*   `groupBlocksToPhases`: Groups blocks by `phase_id` (e.g., Planning Phase, Execution Phase) and calculates aggregate token usage and duration [apps/showcase_ui/src/app/utils/stream-aggregator.util.ts:55-80]().
*   `persistedStreamToSegments`: Rebuilds the live `StreamSegment` list of a Checker attempt from its persisted transcript, ensuring that a reopened session renders the same interleaved Thought/Work segments as the live stream did [apps/showcase_ui/src/app/utils/stream-aggregator.util.ts:60-75]().

### Action & Tool Formatters
*   **`action-formatter.util.ts`**: Converts raw action JSON into human-readable labels (e.g., "Tapping Element") and extracts icons [apps/showcase_ui/src/app/utils/action-formatter.util.ts:142-201]().
    *   `getActionObject`: Safely extracts the action object from various possible input formats [apps/showcase_ui/src/app/utils/action-formatter.util.ts:41-54]().
    *   `isAndroidAction`: Checks if an action is a user interaction on Android [apps/showcase_ui/src/app/utils/action-formatter.util.ts:59-74]().
    *   `isReportStatusAction`, `getReportStatusValue`, `getReportStatusExplanation`: Utilities for handling task completion/submission reports [apps/showcase_ui/src/app/utils/action-formatter.util.ts:79-116]().
*   **`extractStepReplayFrames`**: Processes the session log to create a linear timeline of screenshots and their associated actions for the `FloatingVideoPlayer` [apps/showcase_ui/src/app/utils/action-formatter.util.ts:480-520]().
*   **`tool-formatter.util.ts`**: Specifically handles MCP tool calls, formatting ADB commands, Video Analyzer results, and specialist agent outputs [apps/showcase_ui/src/app/utils/tool-formatter.util.ts:123-183]().
    *   `getToolArgs`: Extracts arguments from a tool's payload or args field, using a `WeakMap` for memoization to prevent re-parsing [apps/showcase_ui/src/app/utils/tool-formatter.util.ts:28-38]().
    *   `isNoteTool`, `isVideoTool`: Identify specific types of tools [apps/showcase_ui/src/app/utils/tool-formatter.util.ts:68-89]().
    *   `getVideoAnalysisView`: Builds a user-facing view of video analysis outcomes, including ranges and statuses [apps/showcase_ui/src/app/utils/tool-formatter.util.ts:147-176]().
    *   `cleanErrorMessage`: Removes redundant LLM wrapper labels from error messages for cleaner display [apps/showcase_ui/src/app/utils/tool-formatter.util.spec.ts:125-133]().
    *   `getUniqueGenericTools`: Groups recoverable LLM retries while preserving individual attempts for display [apps/showcase_ui/src/app/utils/tool-formatter.util.spec.ts:136-148]().

### Image Overlay Utility
`image-overlay.util.ts` provides the logic for translating agent coordinates (usually 0-1000 normalized) into pixel coordinates for the UI overlay.
*   `drawActionCoordinatesOnOverlay`: Takes a `StepReplayFrame` and a canvas context to render tap circles, swipe arrows, and bounding boxes for detected objects [apps/showcase_ui/src/app/utils/image-overlay.util.ts:20-50]().

Sources: [apps/showcase_ui/src/app/utils/stream-aggregator.util.ts:25-80](), [apps/showcase_ui/src/app/utils/action-formatter.util.ts:97-201](), [apps/showcase_ui/src/app/utils/tool-formatter.util.ts:123-183](), [apps/showcase_ui/src/app/utils/tool-formatter.util.ts:28-38](), [apps/showcase_ui/src/app/utils/tool-formatter.util.ts:68-89](), [apps/showcase_ui/src/app/utils/tool-formatter.util.ts:147-176](), [apps/showcase_ui/src/app/utils/tool-formatter.util.spec.ts:125-133](), [apps/showcase_ui/src/app/utils/tool-formatter.util.spec.ts:136-148]().

## Workspace & Interface Components

### WorkspaceComponent
The `WorkspaceComponent` acts as the layout container, managing the split-view between the `ChatInterfaceComponent` (left) and the `AgentStreamComponent` (right). It also coordinates the visibility of the `FloatingVideoPlayerComponent`.

### ChatInterfaceComponent
Handles user input and task submission.
*   **Task Dispatch**: Calls `AgentService.runTask()` to send a new goal to the backend [apps/showcase_ui/src/app/components/chat-interface/chat-interface.component.ts:80-100]().
*   **Model Selection**: Allows users to choose between configured LLM profiles (e.g., Flash vs Pro) before starting a task [apps/showcase_ui/src/app/components/chat-interface/chat-interface.component.html:45-60]().
*   **Task Queue and History**: Displays active, pending, and historical tasks, allowing users to select, stop, or delete tasks [apps/showcase_ui/src/app/components/chat-interface/chat-interface.component.html:56-161](). This functionality is mirrored in the `AgentStreamComponent` for responsive small screens [apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.html:47-156]().

Sources: [apps/showcase_ui/src/app/services/agent.service.ts:200-220](), [apps/showcase_ui/src/app/components/chat-interface/chat-interface.component.ts:17-45](), [apps/showcase_ui/src/app/components/chat-interface/chat-interface.component.html:56-161](), [apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.html:47-156]().

---

# Page: Diagnostics & Device Readiness

# Diagnostics & Device Readiness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/admin_console/index.html](apps/admin_console/index.html)
- [apps/admin_console/services/model_service.py](apps/admin_console/services/model_service.py)
- [apps/showcase_ui/src/app/core/models/session.model.ts](apps/showcase_ui/src/app/core/models/session.model.ts)
- [apps/showcase_ui/src/app/pages/home/home.component.html](apps/showcase_ui/src/app/pages/home/home.component.html)
- [apps/showcase_ui/src/app/pages/workspace/workspace.component.html](apps/showcase_ui/src/app/pages/workspace/workspace.component.html)
- [apps/showcase_ui/src/app/pages/workspace/workspace.component.ts](apps/showcase_ui/src/app/pages/workspace/workspace.component.ts)
- [artemis/core/diagnostics/adb_keys.py](artemis/core/diagnostics/adb_keys.py)
- [artemis/core/diagnostics/device_smoke.py](artemis/core/diagnostics/device_smoke.py)
- [artemis/core/diagnostics/engine.py](artemis/core/diagnostics/engine.py)
- [artemis/core/diagnostics/hierarchy_parity.py](artemis/core/diagnostics/hierarchy_parity.py)
- [artemis/core/diagnostics/probes/adb_probe.py](artemis/core/diagnostics/probes/adb_probe.py)
- [artemis/interfaces/cli/commands/doctor.py](artemis/interfaces/cli/commands/doctor.py)
- [artemis/runtime/device_pool.py](artemis/runtime/device_pool.py)
- [artemis/utils/visualization.py](artemis/utils/visualization.py)

</details>



The **Diagnostics & Device Readiness** system is a modular health-check framework designed to ensure that the host environment, toolchain, and connected Android devices are fully operational before task execution. It centers around the `ReadinessEngine`, which orchestrates a suite of specialized probes to generate a comprehensive `SystemReadinessReport`.

## ReadinessEngine

The `ReadinessEngine` is the central coordinator for system diagnostics [artemis/core/diagnostics/engine.py:50](). It manages the registration and execution of modular probes and provides a cached snapshot of the system state to the Admin Console and Web UI.

### Key Implementation Details
*   **Coalescing Scans**: To prevent "request storms" from frequent UI polling, the engine coalesces concurrent scan requests and caches results for a short TTL (2 seconds) [artemis/core/diagnostics/engine.py:54, 147-151]().
*   **Forced Refresh**: Users can trigger a `force_refresh`, which clears the `ToolchainResolver` cache and invalidates device enrichment data [artemis/core/diagnostics/engine.py:166-168]().
*   **Device Submission Gate**: The engine provides a specialized `run_device_submission_probe` used by the task submission pipeline to perform a final, bounded check on a specific target device serial before starting a session [artemis/core/diagnostics/engine.py:112-114]().

### Diagnostics Data Flow

The following diagram illustrates how the `ReadinessEngine` interacts with probes and the UI.

**Readiness Diagnostic Flow**
```mermaid
graph TD
    subgraph "Web UI (Angular)"
        HomeComponent["HomeComponent (apps/showcase_ui/src/app/pages/home/home.component.html)"] -- "Polls /system/readiness" --> ServerAPI["ServerAPI (FastAPI)"]
        HomeComponent -- "Click Re-check" --> ServerAPI
    end

    subgraph "Admin Console (FastAPI)"
        ServerAPI -- "run_all(force_refresh=bool)" --> ReadinessEngine["ReadinessEngine (artemis/core/diagnostics/engine.py)"]
    end

    subgraph "Diagnostics Engine Space"
        ReadinessEngine -- "Parallel Execution" --> Probes["Probes"]
        Probes --> PythonRuntimeProbe["PythonRuntimeProbe (artemis/core/diagnostics/probes/runtime_probe.py)"]
        Probes --> AdbDeviceProbe["AdbDeviceProbe (artemis/core/diagnostics/probes/adb_probe.py)"]
        Probes --> ToolchainProbe["ToolchainProbe (artemis/core/diagnostics/probes/toolchain_probe.py)"]
        Probes --> LLMCredentialsProbe["LLMCredentialsProbe (artemis/core/diagnostics/probes/credentials_probe.py)"]
        Probes --> VisionOCRProbe["VisionOCRProbe (artemis/core/diagnostics/probes/credentials_probe.py)"]
        Probes --> SystemConfigProbe["SystemConfigProbe (artemis/core/diagnostics/probes/runtime_probe.py)"]
        
        AdbDeviceProbe -- "calls" --> inspect_adb_keys["inspect_adb_keys (artemis/core/diagnostics/adb_keys.py)"]
        AdbDeviceProbe -- "calls" --> adb_path_version["_get_adb_version (artemis/core/diagnostics/probes/adb_probe.py)"]
        AdbDeviceProbe -- "calls" --> dumpsys_keyguard["_parse_device_lock_state (artemis/core/diagnostics/probes/adb_probe.py)"]
    end

    ReadinessEngine -- "SystemReadinessReport" --> HomeComponent
```
Sources: [artemis/core/diagnostics/engine.py:131-177](), [apps/showcase_ui/src/app/pages/home/home.component.html:98-107](), [artemis/core/diagnostics/engine.py:64-70](), [artemis/core/diagnostics/probes/adb_probe.py:118-133](), [artemis/core/diagnostics/probes/adb_probe.py:136-182](), [artemis/core/diagnostics/adb_keys.py:68-161]()

## Modular Probe System

Diagnostics are implemented as discrete classes inheriting from `BaseProbe` [artemis/core/diagnostics/probes/base.py:26](). Each probe returns a `ProbeResult` containing a `ProbeStatus` (`PASS`, `WARN`, `FAIL`), metadata, and suggested remediation actions [artemis/core/diagnostics/schema.py:39-41]().

### 1. AdbDeviceProbe
The most complex probe, responsible for deep inspection of the Android Debug Bridge and connected hardware [artemis/core/diagnostics/probes/adb_probe.py:41-42]().
*   **Lock State Detection**: Parses `dumpsys window policy` and `dumpsys trust` to determine if a device is locked, prioritizing modern current-user signals over legacy fields [artemis/core/diagnostics/probes/adb_probe.py:136-182]().
*   **AVD Discovery**: Scans standard SDK paths and `~/.android/avd/` to list local emulators [artemis/core/diagnostics/probes/adb_probe.py:104-116]().
*   **Auth Health**: Integrates with `inspect_adb_keys` to detect 0-byte or corrupted RSA keys that cause "unauthorized" device states [artemis/core/diagnostics/adb_keys.py:68-161]().

### 2. ToolchainProbe
Verifies the presence of external binary dependencies (ADB, scrcpy, FFmpeg) using the `ToolchainResolver` [artemis/core/diagnostics/probes/toolchain_probe.py:27-31](). It maps missing tools to platform-specific installation commands (e.g., `brew install scrcpy` on macOS) [artemis/platform/platform.py:80]().

### 3. LLMCredentialsProbe & VisionOCRProbe
Checks for required environment variables (e.g., `GOOGLE_API_KEY`) and validates connectivity to model providers [artemis/core/diagnostics/probes/credentials_probe.py:27-62]().

### 4. PythonRuntimeProbe & SystemConfigProbe
Ensures the Python version meets requirements (>=3.12) and validates the integrity of `artemis.jsonc` configuration files [artemis/core/diagnostics/probes/runtime_probe.py:31-81]().

Sources: [artemis/core/diagnostics/probes/adb_probe.py:41-72](), [artemis/core/diagnostics/probes/toolchain_probe.py:27-40](), [artemis/core/diagnostics/probes/runtime_probe.py:31-34](), [artemis/core/diagnostics/probes/credentials_probe.py:27-30]()

## ADB Key Self-Healing

Artemis includes a specialized module for repairing corrupted ADB authentication keys. Corrupted keys (often 0-bytes due to interrupted writes) prevent devices from showing the RSA authorization prompt.

*   **Detection**: `inspect_adb_keys()` checks for valid PEM headers and file sizes [artemis/core/diagnostics/adb_keys.py:68-161]().
*   **Healing**: `heal_adb_keys()` backs up corrupted keys, deletes them, and restarts the ADB server to trigger fresh key generation [artemis/core/diagnostics/adb_keys.py:164-172]().

Sources: [artemis/core/diagnostics/adb_keys.py:15-23](), [artemis/core/diagnostics/adb_keys.py:68-161](), [artemis/core/diagnostics/adb_keys.py:164-172]()

## Device Smoke Tests

Beyond basic ADB connectivity, Artemis performs a device smoke test to ensure the UIAutomator server on the device is responsive and can provide screen data (hierarchy and screenshot). This prevents tasks from failing due to a "connected but unresponsive" device.

*   **Purpose**: The `smoke_test_device` function verifies that `UIAutomatorClient.get_screen_data()` can successfully retrieve a screenshot and hierarchy dump [artemis/core/diagnostics/device_smoke.py:16-20]().
*   **Concurrency Handling**: It avoids interfering with active tasks by checking for `DeviceExecutionLock` ownership. If a device is busy, it's reported as such instead of being probed [artemis/core/diagnostics/device_smoke.py:40-43]().
*   **Error Remediation**: The `fix_for_error` function maps common error messages (e.g., "unauthorized", "timeout", "uiautomator not responding") to concrete, actionable repair steps for the user [artemis/core/diagnostics/device_smoke.py:99-141]().

Sources: [artemis/core/diagnostics/device_smoke.py:15-47](), [artemis/core/diagnostics/device_smoke.py:99-141]()

## Hierarchy Parity Checks

The `_inject_mutual_occlusion_warnings` function in `artemis/utils/visualization.py` performs a hierarchy parity check by detecting elements with significant visual overlap that are not typical parent-child nesting. This helps identify potential issues where UI elements might be occluding each other, making them difficult for the agent to interact with.

*   **Overlap Detection**: It calculates the intersection area between bounding boxes of UI elements.
*   **Warning Generation**: If two elements have a mutual overlap of 50% or more, and their centers are not closely aligned (indicating non-parent-child relationship), a warning is appended to their description.

Sources: [artemis/utils/visualization.py:173-212]()

## Emulator Manager

The `AdbDeviceProbe` includes logic to discover locally installed Android Virtual Devices (AVDs) [artemis/core/diagnostics/probes/adb_probe.py:104-116](). This allows Artemis to identify available emulators and potentially manage their lifecycle (e.g., launching a specific AVD for a task).

Sources: [artemis/core/diagnostics/probes/adb_probe.py:104-116]()

## UI Integration

The readiness status is surfaced in two primary locations in the **Showcase UI**:

### Home Page Diagnostics
The `HomeComponent` displays a step-by-step setup guide. It categorizes probes into "System & Environment" (Python, Toolchain, Config) and "Device Connectivity" [apps/showcase_ui/src/app/pages/home/home.component.html:81-162]().
*   **One-Click Install**: If environment probes fail, the UI provides a generated shell command for the user's OS to install all missing dependencies [apps/showcase_ui/src/app/pages/home/home.component.html:112-142]().
*   **Action Execution**: Probes can provide `ProbeAction` objects, which appear as buttons (e.g., "Auto-Heal ADB Keys") that trigger backend fixes via `AgentService` [apps/showcase_ui/src/app/pages/home/home.component.html:230-245]().

### Workspace Readiness
The `WorkspaceComponent` uses readiness signals to gate task submission.
*   **Command Bar Locking**: The floating command bar remains in a "locked" or "dormant" state if critical blockers (e.g., no device connected) are present [apps/showcase_ui/src/app/pages/workspace/workspace.component.html:23-24]().
*   **Profile Selection**: Users select between `flash` and `pro` profiles, which are validated against the current readiness report [apps/showcase_ui/src/app/pages/workspace/workspace.component.ts:69-77]().

**Code Entity Association: Diagnostics UI to Backend**
```mermaid
classDiagram
    class SystemReadinessReport {
        +bool overall_ready
        +int blocker_count
        +List<ProbeResult> probes
        +DeviceInfo active_device
        +float timestamp
    }
    class ReadinessEngine {
        +run_all(force_refresh: bool) SystemReadinessReport
        +set_probe_target_serial(serial: str | None) void
        +heal_adb_keys() dict<str, Any>
    }
    class AdbDeviceProbe {
        +probe_id: "android_adb"
        +category: ProbeCategory.DEVICE
        +is_blocker: true
    }
    class AgentService {
        +readinessReport: Signal<SystemReadinessReport>
        +refreshReadiness() void
        +runTask(goal: string, profile: 'flash' | 'pro') void
    }
    class HomeComponent {
        +isReady(): boolean
        +isEnvironmentReady(): boolean
        +refreshReadiness() void
        +oneClickSetupCmd(): string
    }
    class WorkspaceComponent {
        +selectedProfile: Signal<'flash' | 'pro'>
        +isTaskRunning: Computed<boolean>
    }

    AgentService ..> SystemReadinessReport : "subscribes to Signal"
    AgentService --> ReadinessEngine : "calls via FastAPI /system/readiness"
    ReadinessEngine o-- AdbDeviceProbe : "executes"
    SystemReadinessReport o-- DeviceInfo : "contains"
    HomeComponent ..> AgentService : "uses to display readiness"
    WorkspaceComponent ..> AgentService : "uses for task submission"
```
Sources: [artemis/core/diagnostics/schema.py:36-46](), [artemis/core/diagnostics/engine.py:50-74](), [apps/showcase_ui/src/app/services/agent.service.ts](), [apps/showcase_ui/src/app/pages/home/home.component.html:17-165](), [apps/showcase_ui/src/app/pages/workspace/workspace.component.ts:58-77]()

## SystemReadinessReport Schema

The report is the definitive state object for system health.

| Field | Type | Description |
| :--- | :--- | :--- |
| `overall_ready` | `bool` | True if no probes with `is_blocker=True` have `status=FAIL`. |
| `blocker_count` | `int` | Total number of critical failures preventing task execution. |
| `probes` | `List[ProbeResult]` | Individual results for every registered diagnostic probe. |
| `active_device` | `DeviceInfo` | Metadata for the currently selected/detected Android device. |
| `timestamp` | `float` | Monotonic time when the report was generated. |

Sources: [artemis/core/diagnostics/schema.py:36-46]()

---

# Page: Python SDK & CLI

# Python SDK & CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/clients/ui_automator_client.py](artemis/clients/ui_automator_client.py)
- [artemis/interfaces/cli/main.py](artemis/interfaces/cli/main.py)
- [artemis/sdk/agent.py](artemis/sdk/agent.py)
- [artemis/utils/logger.py](artemis/utils/logger.py)

</details>



Artemis provides two primary developer-facing interfaces for automating mobile tasks: a high-level **Python SDK** for programmatic integration and a **Command Line Interface (CLI)** for manual execution, debugging, and system management.

Both interfaces interact with the core `Pipeline` and `ArtemisContext` [artemis/context.py:63-68]() to orchestrate agents across physical or emulated Android devices.

### Interface Interaction Map
The following diagram illustrates how the SDK and CLI interact with the underlying execution engine and device management layers.

**Diagram: Developer Interface to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserGoal["'Open Spotify and play Jazz'"]
        CLI_Cmd["artemis run --profile pro"]
    end

    subgraph "Code Entity Space (Python SDK & CLI)"
        SDK_Agent["Agent Class [artemis/sdk/agent.py]"]
        CLI_Entry["CLI Commands [artemis/interfaces/cli/main.py]"]

        Builder["Builders.AgentConfig [artemis/sdk/builders/agent_config_builder.py]"]
    end

    subgraph "Core Execution & Device Space"
        ArtemisContext["ArtemisContext [artemis/context.py]"]
        FlashRunner["FlashRunner [artemis/agents/flash/runner.py]"]
        GraphRunner["get_graph() [artemis/graph/graph.py]"]
        DeviceExecutionLock["DeviceExecutionLock [artemis/runtime/device_execution_lock.py]"]
    end

    UserGoal --> SDK_Agent
    CLI_Cmd --> CLI_Entry
    CLI_Entry --> SDK_Agent
    SDK_Agent --> Builder
    SDK_Agent --> ArtemisContext
    ArtemisContext --> FlashRunner
    ArtemisContext --> GraphRunner
    SDK_Agent --> DeviceExecutionLock
```
**Sources:** [artemis/sdk/agent.py:132-182](), [artemis/interfaces/cli/main.py:41-69](), [artemis/sdk/builders/agent_config_builder.py:79-79](), [artemis/context.py:63-68](), [artemis/agents/flash/runner.py:40-40](), [artemis/graph/graph.py:30-30](), [artemis/runtime/device_execution_lock.py:58-58]()

---

## Python SDK (Agent & ArtemisClient)

The Python SDK is the recommended way to embed Artemis into existing Python applications, test suites, or automation scripts. It centers around the `Agent` class.

The `Agent` class [artemis/sdk/agent.py:132-132]() provides the core interface for configuring and running tasks. It manages the lifecycle of a single session, including initialization of ADB clients and LLM wrappers [artemis/sdk/agent.py:189-199](). The SDK utilizes a **Builder Pattern** (`Builders.AgentConfig`) [artemis/sdk/builders/agent_config_builder.py:79-79]() to simplify complex configurations, such as enabling specific agent nodes or setting device platforms.

For detailed documentation on initialization, structured outputs, and SDK examples, see [Python SDK (Agent & ArtemisClient)](#8.1).

**Sources:** [artemis/sdk/agent.py:132-199](), [artemis/sdk/builders/agent_config_builder.py:79-79]()

---

## CLI Commands Reference

The Artemis CLI, built with `typer`, provides a suite of commands for developers to interact with the framework from the terminal.

### Primary CLI Workflow
The CLI maps user flags directly to `AgentConfig` properties before invoking the execution pipeline.

**Diagram: CLI Command to Execution Flow**
```mermaid
graph LR
    subgraph "Terminal"
        Input["artemis run 'goal' --profile flash"]
    end

    subgraph "artemis/interfaces/cli/commands/"
        RunCmd["run_command() [artemis/interfaces/cli/commands/run.py]"]
        InitLLM["initialize_llm_config() [artemis/interfaces/cli/commands/run.py]"]
    end

    subgraph "artemis/sdk/"
        Agent["Agent.run_task() [artemis/sdk/agent.py]"]
        TaskReq["TaskRequest [artemis/sdk/types/task.py]"]
    end

    Input --> RunCmd
    RunCmd --> InitLLM
    InitLLM --> Agent
    RunCmd --> TaskReq
    TaskReq --> Agent
```
**Sources:** [artemis/interfaces/cli/commands/run.py:40-61](), [artemis/sdk/agent.py:132-132](), [artemis/sdk/types/task.py:92-94]()

Key commands include:
*   `artemis run`: Executes an autonomous task on a mobile device [artemis/interfaces/cli/main.py:56]().
*   `artemis ui`: Launches the unified Showcase UI & Admin Console in your browser [artemis/interfaces/cli/main.py:51]().
*   `artemis mcp`: Starts the Artemis Model Context Protocol (MCP) server [artemis/interfaces/cli/main.py:64]().
*   `artemis doctor`: Checks system prerequisites, device status, and configuration [artemis/interfaces/cli/main.py:60]().
*   `artemis init`: Provides an interactive quickstart wizard to configure API keys & device [artemis/interfaces/cli/main.py:58]().
*   `artemis batch`: Executes a batch sequence of automation tasks [artemis/interfaces/cli/main.py:63]().
*   `artemis server`: Manages the Cloud Run proxy and web dashboard server [artemis/interfaces/cli/main.py:65]().
*   `artemis helper`: Manages the Accessibility Helper APK on attached devices [artemis/interfaces/cli/main.py:68]().

For a full list of commands and arguments, see [CLI Commands Reference](#8.2).

**Sources:** [artemis/interfaces/cli/main.py:41-69]()

---

## Comparison of Interfaces

| Feature | Python SDK (`Agent`) | CLI (`artemis`) |
| :--- | :--- | :--- |
| **Primary Use Case** | Integration into code/scripts | Manual testing & debugging |
| **Device Selection** | Programmatic (`device_id`, `device_serial` in `Agent` constructor or `init` method) [artemis/sdk/agent.py:149-150]() | Flag-based (`--device-serial`) [artemis/interfaces/cli/commands/run.py:47-47]() |
| **Configuration** | `AgentConfig` object, `AgentConfigBuilder` [artemis/sdk/agent.py:161-182]() | Environment variables & CLI flags [artemis/interfaces/cli/commands/run.py:40-61]() |
| **Output Handling** | Pydantic `BaseModel` support for `Agent.run_task` output [artemis/sdk/agent.py:107-107]() | Terminal logs & JSON files |
| **Lifecycle** | Manual `init()` and `clean()` methods [artemis/sdk/agent.py:189-199]() | Automatic setup/teardown per command |

**Sources:** [artemis/sdk/agent.py:107-107](), [artemis/sdk/agent.py:149-150](), [artemis/sdk/agent.py:161-182](), [artemis/sdk/agent.py:189-199](), [artemis/interfaces/cli/commands/run.py:40-61](), [artemis/interfaces/cli/commands/run.py:47-47]()

---

# Page: Python SDK (Agent & ArtemisClient)

# Python SDK (Agent & ArtemisClient)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/clients/ui_automator_client.py](artemis/clients/ui_automator_client.py)
- [artemis/context.py](artemis/context.py)
- [artemis/controllers/platform_specific_commands_controller.py](artemis/controllers/platform_specific_commands_controller.py)
- [artemis/sdk/agent.py](artemis/sdk/agent.py)
- [artemis/sdk/builders/agent_config_builder.py](artemis/sdk/builders/agent_config_builder.py)
- [artemis/sdk/builders/task_request_builder.py](artemis/sdk/builders/task_request_builder.py)
- [artemis/sdk/examples/app_lock_messaging.py](artemis/sdk/examples/app_lock_messaging.py)
- [artemis/sdk/examples/simple_photo_organizer.py](artemis/sdk/examples/simple_photo_organizer.py)
- [artemis/sdk/examples/smart_notification_assistant.py](artemis/sdk/examples/smart_notification_assistant.py)
- [artemis/sdk/examples/video_transcription_example.py](artemis/sdk/examples/video_transcription_example.py)
- [artemis/sdk/types/__init__.py](artemis/sdk/types/__init__.py)
- [artemis/sdk/types/agent.py](artemis/sdk/types/agent.py)
- [artemis/sdk/types/exceptions.py](artemis/sdk/types/exceptions.py)
- [artemis/sdk/types/platform.py](artemis/sdk/types/platform.py)
- [artemis/sdk/types/task.py](artemis/sdk/types/task.py)
- [artemis/utils/logger.py](artemis/utils/logger.py)

</details>



The Artemis Python SDK provides a high-level, programmatic interface for orchestrating autonomous mobile automation tasks. It centers around two primary entry points: the `Agent` class for direct, granular control of the execution lifecycle, and the `ArtemisClient` for high-level task submission and concurrency management.

## Agent Class

The `Agent` class is the core engine for task execution in the SDK. It manages device connections, session initialization, and the transition between execution profiles (Flash vs. Pro) [artemis/sdk/agent.py:46-47,55-61]().

### Initialization and Configuration

The `Agent` can be initialized using an `AgentConfig` object or by passing direct parameters like `device_id` and `concurrency_mode` [artemis/sdk/agent.py:145-153](). If no config is provided, it utilizes the `Builders.AgentConfig` to generate a default configuration [artemis/sdk/agent.py:162-171]().

Key initialization steps include:
1.  **Device Discovery**: If no `device_id` is provided, the agent attempts to locate the first available device via `get_first_device()` [artemis/sdk/agent.py:192-198]().
2.  **Client Setup**: It initializes an `AdbClient` and a `UIAutomatorClient` to communicate with the Android device [artemis/sdk/agent.py:214-222]().
3.  **Environment Readiness**: The agent ensures the device is unlocked and handles initial app launches if specified in the configuration [artemis/sdk/agent.py:236-248]().

### The `run()` and `run_task()` Lifecycle

The `run()` method is a simplified wrapper that accepts a natural language goal, while `run_task()` accepts a structured `TaskRequest` [artemis/sdk/agent.py:348-385]().

| Phase | Description | Code Reference |
| :--- | :--- | :--- |
| **Lock Acquisition** | Acquires a `DeviceExecutionLock` to ensure exclusive access to the device. | [artemis/sdk/agent.py:406-412]() |
| **Tracing Setup** | Initializes the `DataEngine` and starts a new session for telemetry. | [artemis/sdk/agent.py:414-417]() |
| **Runner Selection** | Dispatches to `FlashRunner` (Flash) or `get_graph()` (Pro) based on the profile. | [artemis/sdk/agent.py:433-460]() |
| **Finalization** | Generates visual artifacts (GIFs, steps.json) and releases the lock. | [artemis/sdk/agent.py:488-500]() |

### Structured Output

The SDK supports structured output by passing a Pydantic model to the `output_model` parameter. The `Outputter` agent node then synthesizes the final result into that specific schema [artemis/sdk/agent.py:354-360]().

Sources: [artemis/sdk/agent.py:96-500](), [artemis/sdk/types/agent.py:93-132]().

---

## ArtemisClient

`ArtemisClient` acts as a high-level wrapper, providing a simplified interface that can either run tasks locally (standalone) or route them through the `Artemis Daemon` for centralized scheduling [artemis/sdk/agent.py:145-153]().

### Concurrency Modes
The client supports two primary concurrency modes [artemis/sdk/types/agent.py:143-144]():
*   **`global`**: Limits execution to a fixed number of tasks across all connected devices.
*   **`per_device`**: Limits execution to one task per specific device serial.

### Data Flow: SDK to Execution
This diagram illustrates how a request from the SDK reaches the underlying runners.

**Task Dispatch Architecture**
```mermaid
graph TD
    UserCode["User Python Script"] -- "client.run(goal)" --> ArtemisClient["ArtemisClient"]
    ArtemisClient -- "acquire lock" --> DeviceExecutionLock["DeviceExecutionLock"]
    ArtemisClient -- "standalone=True" --> Agent["Agent Class (artemis.sdk.agent.Agent)"]
    ArtemisClient -- "standalone=False" --> Daemon["Artemis Daemon (FastAPI)"]
    
    Agent -- "profile='flash'" --> FlashRunner["FlashRunner (artemis.agents.flash.runner.FlashRunner)"]
    Agent -- "profile='pro'" --> ProGraph["LangGraph (artemis.graph.graph.get_graph)"]
    
    FlashRunner -- "adb commands" --> UIAutomatorClient["UIAutomatorClient (artemis.clients.ui_automator_client.UIAutomatorClient)"]
    ProGraph -- "agent nodes" --> OperatorNode["OperatorNode (artemis.agents.operator.OperatorNode)"]
    OperatorNode -- "actions" --> UIAutomatorClient
```
Sources: [artemis/sdk/agent.py:433-460]().

---

## Configuration & Builders

Artemis uses a builder pattern to manage complex configuration objects, primarily through `Builders.AgentConfig` [artemis/sdk/builders/agent_config_builder.py:43-59]().

### AgentConfig Attributes
`AgentConfig` encapsulates the operational parameters for the agent:
*   **`agent_profiles`**: A map of `AgentProfile` objects defining LLM settings [artemis/sdk/types/agent.py:108]().
*   **`video_recording_tools_enabled`**: Boolean flag to toggle scrcpy-based analysis [artemis/sdk/types/agent.py:115]().
*   **`explorer_versions`**: Defines which version of the visual perception engine (Flash/Pro/Ultra) to use per role [artemis/sdk/types/agent.py:137-139]().

### TaskRequest and TaskRequestBuilder
A `TaskRequest` defines the specific parameters for a single execution run, including the goal, locked app package, and local APK paths for installation [artemis/sdk/types/task.py:121-123,137-145]().

**Code Entity Relationship**
```mermaid
classDiagram
    class Agent {
        +init()
        +run_task(request: TaskRequest)
        -DeviceContext _device_context
    }
    class AgentConfig {
        +AgentProfile default_profile
        +str device_id
        +str concurrency_mode
    }
    class TaskRequest {
        +str goal
        +str profile
        +str locked_app_package
    }
    class TaskRequestBuilder {
        +with_max_steps(max_steps: int)
        +using_profile(profile: str | AgentProfile)
        +build() TaskRequest
    }
    class AgentConfigBuilder {
        +add_profile(profile: AgentProfile)
        +for_device(platform, device_id)
        +build() AgentConfig
    }
    
    Agent --> AgentConfig : uses
    Agent --> TaskRequest : executes
    TaskRequestBuilder ..> TaskRequest : builds
    AgentConfigBuilder ..> AgentConfig : builds
```
Sources: [artemis/sdk/builders/agent_config_builder.py:39-160](), [artemis/sdk/types/agent.py:93-132](), [artemis/sdk/agent.py:96-118](), [artemis/sdk/types/task.py:121-145](), [artemis/sdk/builders/task_request_builder.py:144-159]().

---

## SDK Examples

### Simple Task Execution
The SDK allows for rapid automation scripts. For example, a "Photo Organizer" task:
```python
from artemis.sdk import Agent
from pydantic import BaseModel, Field
import asyncio
from datetime import date, timedelta

class PhotosResult(BaseModel):
    found_photos: int = Field(..., description="Number of photos found")
    date_range: str = Field(..., description="Date range of photos found")
    album_created: bool = Field(..., description="Whether an album was created")
    album_name: str = Field(..., description="Name of the created album")
    photos_moved: int = Field(0, description="Number of photos moved to the album")

async def main() -> None:
    agent = Agent()
    try:
        await agent.init()
        yesterday = date.today() - timedelta(days=1)
        formatted_date = yesterday.strftime("%B %d")

        result = await agent.run_task(
            goal=(
                "Open the Photos/Gallery app. Find photos taken on"
                f" {formatted_date}. Create a new album named '{formatted_date}"
                " Memories' and move those photos into it. Count how many"
                " photos were moved."
            ),
            output=PhotosResult,
            name="organize_photos",
        )
        if result:
            print(f"Found: {result.found_photos} photos from {result.date_range}")
    finally:
        await agent.clean()

if __name__ == "__main__":
    asyncio.run(main())
```
Sources: [artemis/sdk/examples/simple_photo_organizer.py:64-111]().

### Structured Data Extraction
Using the `output_model` feature to extract information from the device:
```python
from pydantic import BaseModel, Field
from artemis.sdk import Agent
import asyncio

class MessageResult(BaseModel):
    messages_sent: int = Field(..., description="Number of messages successfully sent")
    contacts: list[str] = Field(..., description="List of contacts messaged")
    success: bool = Field(..., description="Whether all messages were sent successfully")

async def main() -> None:
    agent = Agent()
    try:
        await agent.init()
        task = (
            agent.new_task("Send 'Happy New Year!' message to Alice, Bob, and Charlie on WhatsApp")
            .with_name("send_new_year_messages")
            .with_locked_app_package("com.whatsapp")  # Lock to WhatsApp
            .with_output_format(MessageResult)
            .with_max_steps(600)
            .build()
        )
        result = await agent.run_task(request=task)
        if result:
            print(f"Messages sent: {result.messages_sent}")
    finally:
        await agent.clean()

if __name__ == "__main__":
    asyncio.run(main())
```
Sources: [artemis/sdk/examples/app_lock_messaging.py:52-87]().

### Advanced Configuration with Builders and Multiple Profiles
This example demonstrates using `AgentConfigBuilder` and `TaskRequestBuilder` to define multiple `AgentProfile`s and configure a task with specific settings, including tracing and structured output.

```python
from artemis.config import LLM, LLMConfig, LLMConfigUtils, LLMWithFallback
from artemis.sdk import Agent
from artemis.sdk.builders import Builders
from artemis.sdk.types import AgentProfile
from pydantic import BaseModel, Field
import asyncio
from datetime import datetime
from enum import StrEnum

class NotificationPriority(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class Notification(BaseModel):
    app_name: str = Field(..., description="Name of the app that sent the notification")
    title: str = Field(..., description="Title/header of the notification")
    message: str = Field(..., description="Message content of the notification")
    priority: NotificationPriority = Field(
        default=NotificationPriority.MEDIUM,
        description="Priority level of notification",
    )

class NotificationSummary(BaseModel):
    total_count: int = Field(..., description="Total number of notifications found")
    high_priority_count: int = Field(0, description="Count of high priority notifications")
    notifications: list[Notification] = Field(
        default_factory=list, description="List of individual notifications"
    )

def get_agent() -> Agent:
    analyzer_profile = AgentProfile(
        name="analyzer",
        llm_config=LLMConfig(
            planner=LLMWithFallback(
                provider="openrouter",
                model="meta-llama/llama-4-scout",
                fallback=LLM(provider="openrouter", model="meta-llama/llama-4-maverick"),
            ),
            utils=LLMConfigUtils(
                outputter=LLMWithFallback(
                    provider="openai",
                    model="gpt-5-nano",
                    fallback=LLM(provider="openai", model="gpt-5-mini"),
                ),
            ),
        ),
    )
    action_profile = AgentProfile(
        name="note_taker",
        llm_config=LLMConfig(
            planner=LLMWithFallback(
                provider="openai",
                model="o3",
                fallback=LLM(provider="openai", model="gpt-5"),
            ),
            utils=LLMConfigUtils(
                outputter=LLMWithFallback(
                    provider="openai",
                    model="gpt-5-nano",
                    fallback=LLM(provider="openai", model="gpt-5-mini"),
                ),
            ),
        ),
    )
    task_defaults = Builders.TaskDefaults.with_max_steps(200).build()
    config = (
        Builders.AgentConfig.add_profiles(profiles=[analyzer_profile, action_profile])
        .with_default_profile(profile=action_profile)
        .with_default_task_config(config=task_defaults)
        .build()
    )
    return Agent(config=config)

async def main():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    traces_dir = f"/tmp/notification_traces/{timestamp}"
    agent = get_agent()
    try:
        await agent.init()
        notification_task = (
            agent.new_task(
                goal=(
                    "Open the notification panel (swipe down from top). Scroll"
                    " through the first 3 unread notifications. For each"
                    " notification, identify the app name, title, and content."
                    " Tag messages from messaging apps or email as high"
                    " priority."
                )
            )
            .with_output_format(NotificationSummary)
            .using_profile("analyzer")
            .with_name("notification_scan")
            .with_max_steps(400)
            .with_trace_recording(enabled=True, path=traces_dir)
            .build()
        )
        result = await agent.run_task(request=notification_task)
        if result:
            print(f"Total notifications: {result.total_count}")
    finally:
        await agent.clean()

if __name__ == "__main__":
    asyncio.run(main())
```
Sources: [artemis/sdk/examples/smart_notification_assistant.py:103-235]().

---

## SDK Exceptions and Platform Types

The SDK defines specific exceptions and platform types to provide clear error handling and device abstraction.

### SDK Exceptions
The `artemis.sdk.types.exceptions` module defines custom exceptions for common failure scenarios:
*   **`AgentError`**: Base class for all SDK-specific errors [artemis/sdk/types/exceptions.py:69]().
*   **`AgentNotInitializedError`**: Raised when an agent method is called before `init()` [artemis/sdk/types/exceptions.py:70]().
*   **`DeviceNotFoundError`**: Raised when no device is connected or the specified serial is missing [artemis/sdk/types/exceptions.py:71]().
*   **`ExecutableNotFoundError`**: Raised if `adb` or `scrcpy` are missing from the system path [artemis/sdk/types/exceptions.py:72]().
*   **`AgentProfileNotFoundError`**: Raised when a requested `AgentProfile` is not found in the `AgentConfig` [artemis/sdk/types/exceptions.py:73]().
*   **`AgentTaskRequestError`**: Raised for issues with `TaskRequest` validation or processing [artemis/sdk/types/exceptions.py:74]().

### Platform Types
The `artemis.context` module defines `DevicePlatform` to enumerate supported mobile operating systems:
*   **`DevicePlatform.ANDROID`**: Represents the Android platform [artemis/context.py:71]().

The `artemis.sdk.types.platform` module defines `TaskRunStatus` to indicate the current state of a task:
*   **`TaskRunStatus.PENDING`**: Task is waiting to be executed.
*   **`TaskRunStatus.RUNNING`**: Task is currently executing.
*   **`TaskRunStatus.SUCCESS`**: Task completed successfully.
*   **`TaskRunStatus.FAILED`**: Task failed to complete.
*   **`TaskRunStatus.CANCELLED`**: Task was cancelled.

Sources: [artemis/sdk/types/exceptions.py:69-74](), [artemis/context.py:71](), [artemis/sdk/types/platform.py]().

---

# Page: CLI Commands Reference

# CLI Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [apps/admin_console/server.py](apps/admin_console/server.py)
- [artemis/config/constants.py](artemis/config/constants.py)
- [artemis/config/settings.py](artemis/config/settings.py)
- [artemis/interfaces/cli/commands/init.py](artemis/interfaces/cli/commands/init.py)
- [artemis/interfaces/cli/commands/mcp.py](artemis/interfaces/cli/commands/mcp.py)
- [artemis/interfaces/cli/commands/run.py](artemis/interfaces/cli/commands/run.py)
- [artemis/interfaces/cli/commands/ui.py](artemis/interfaces/cli/commands/ui.py)
- [artemis/interfaces/cli/main.py](artemis/interfaces/cli/main.py)
- [artemis/utils/cli_helpers.py](artemis/utils/cli_helpers.py)
- [artemis/utils/cli_selection.py](artemis/utils/cli_selection.py)
- [mcp_server/README.md](mcp_server/README.md)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)

</details>



Artemis provides a unified Command Line Interface (CLI) built on the `typer` framework. It serves as the primary entry point for task execution, system diagnostics, and environment configuration. The CLI acts as a bridge between the user's terminal and the underlying `Agent` SDK and `Admin Console` backend.

## Overview of CLI Commands

The Artemis CLI is organized into several subcommands, each targeting a specific operational area.

| Command | Purpose | Primary File |
| :--- | :--- | :--- |
| `artemis run` | Execute a single autonomous task on a connected device. | [artemis/interfaces/cli/commands/run.py:15-16]() |
| `artemis ui` | Launch the FastAPI Admin Console and Angular Showcase UI. | [artemis/interfaces/cli/commands/ui.py:75-106]() |
| `artemis mcp` | Manage Model Context Protocol server and IDE installations. | [artemis/interfaces/cli/commands/mcp.py:15-34]() |
| `artemis batch` | Sequential execution of multiple tasks from a file or list. | [artemis/interfaces/cli/commands/batch.py:90-128]() |
| `artemis server` | Manage the lifecycle (start/stop/status) of the Artemis daemon. | [artemis/interfaces/cli/commands/server.py:35-39]() |
| `artemis init` | Interactive onboarding wizard for API keys and devices. | [artemis/interfaces/cli/commands/init.py:27-183]() |
| `artemis doctor` | System health check and toolchain diagnostics. | [artemis/interfaces/cli/commands/doctor.py:38-46]() |

**Sources:** [artemis/interfaces/cli/main.py:18-32](), [tests/unit/test_cli.py:23-33]()

---

## 1. artemis run
Executes a single natural language goal. It supports selecting between the `flash` (reactive) and `pro` (graph-based) profiles and targeting specific Android devices.

The `execute_task` function [artemis/interfaces/cli/commands/run.py:40-62]() is the core logic for `artemis run`. It initializes an `Agent` instance with a configured `AgentConfig` [artemis/interfaces/cli/commands/run.py:98-99]() and then calls `agent.run_task` [artemis/interfaces/cli/commands/run.py:165-165]() to execute the goal. Configuration options like `profile`, `locked_app_package`, `traces_output_path_str`, and various `enable_` flags are passed to the `AgentConfig` builder [artemis/interfaces/cli/commands/run.py:101-133](). Device selection is handled by `device_pool.select_device()` if no serial is explicitly provided [artemis/interfaces/cli/commands/run.py:143-145]().

*   **Data Flow:** The command initializes an `ArtemisContext`, resolves the `BaseDeviceDriver` via the `DevicePool`, and invokes `Agent.run_task`.
*   **Key Flags:**
    *   `--profile` / `-p`: Choose `flash` or `pro`.
    *   `--device` / `-d`: Specify a serial number.
    *   `--traces-path`: Override the default directory for session data.
    *   `--verification-level`: Sets the `Checker` aggressiveness (`off`, `final`, `checkpoints`, `strict`) [artemis/interfaces/cli/commands/run.py:109-110]().
    *   `--explorer-pro-mode`: Configures the `Explorer` tier for the Pro profile (`flash`, `pro`, `ultra`) [artemis/interfaces/cli/commands/run.py:128-133]().

**Sources:** [tests/unit/test_cli.py:42-49](), [artemis/interfaces/cli/commands/run.py:40-62](), [artemis/interfaces/cli/commands/run.py:98-99](), [artemis/interfaces/cli/commands/run.py:101-133](), [artemis/interfaces/cli/commands/run.py:143-145](), [artemis/interfaces/cli/commands/run.py:109-110](), [artemis/interfaces/cli/commands/run.py:128-133]()

---

## 2. artemis ui
Launches the unified web console. This command orchestrates both the FastAPI backend and the Angular frontend.

### Implementation Details
The command checks if the Angular `showcase_ui` is built by inspecting the `dist/` directory [artemis/interfaces/cli/commands/ui.py:39-58](). If missing or outdated, it attempts to resolve `npm` and build the project [artemis/interfaces/cli/commands/ui.py:182-186](). The `ui_command` function [artemis/interfaces/cli/commands/ui.py:75-106]() is responsible for this orchestration, including starting the `uvicorn` server for the FastAPI application [artemis/interfaces/cli/commands/ui.py:160-160]() and opening the browser [artemis/interfaces/cli/commands/ui.py:162-162](). The FastAPI server itself is defined in `apps/admin_console/server.py` [apps/admin_console/server.py:111-111]().

### Process Management Diagram: UI Launch
This diagram shows how the `ui_command` interacts with system processes and the browser.

```mermaid
sequenceDiagram
    participant CLI as "artemis ui"
    participant PortCheck as "is_port_in_use()"
    participant Build as "npm run build"
    participant Uvicorn as "uvicorn.run(server:app)"
    participant Browser as "webbrowser.open()"

    CLI->>PortCheck: Check port 8000
    alt Port in Use
        PortCheck-->>CLI: Conflict Detected
        CLI->>CLI: Prompt for Restart or Open
    else Port Free
        CLI->>Build: Check if build required
        Build-->>CLI: Build complete
        CLI->>Uvicorn: Start FastAPI Server
        par Background Thread
            CLI->>Browser: _poll_and_open_browser()
        end
    end
```
**Sources:** [artemis/interfaces/cli/commands/ui.py:108-163](), [artemis/runtime/server_lifecycle.py:20-50](), [artemis/interfaces/cli/commands/ui.py:39-58](), [artemis/interfaces/cli/commands/ui.py:182-186](), [artemis/interfaces/cli/commands/ui.py:75-106](), [artemis/interfaces/cli/commands/ui.py:160-160](), [artemis/interfaces/cli/commands/ui.py:162-162](), [apps/admin_console/server.py:111-111]()

---

## 3. artemis mcp
Artemis acts as an MCP server, allowing AI IDEs (like Cursor, VS Code, or Claude Desktop) to control Android devices directly. The `mcp_command` function [artemis/interfaces/cli/commands/mcp.py:200-200]() handles the CLI interface for the MCP server.

### Commands
*   `artemis mcp --install [ide]`: Automatically modifies IDE configuration files (e.g., `mcp_config.json`) to include Artemis tools [artemis/interfaces/cli/commands/mcp.py:184-191](). The `install_mcp_config` function [artemis/interfaces/cli/commands/mcp.py:200-200]() performs this action.
*   `artemis mcp --generate-config`: Outputs the JSON/TOML snippet for manual configuration [artemis/interfaces/cli/commands/mcp.py:63-158](). The `_get_config_snippet` function [artemis/interfaces/cli/commands/mcp.py:64-64]() generates the client-specific configuration.

### Supported Tools
The MCP server exposes the following tools to the LLM, defined in `ARTEMIS_MCP_TOOLS` [artemis/interfaces/cli/commands/mcp.py:39-44]():
1.  `mobile_run_task`: Execute a new goal.
2.  `mobile_manage_task`: Stop or check status.
3.  `mobile_get_device_state`: Get screenshots and UI hierarchy.
4.  `mobile_inspect_trace`: Query historical execution data.
5.  `mobile_diagnose`: Provides diagnostic information about the Artemis environment and device.

**Sources:** [artemis/interfaces/cli/commands/mcp.py:39-44](), [tests/unit/test_cli.py:67-120](), [artemis/interfaces/cli/commands/mcp.py:200-200](), [artemis/interfaces/cli/commands/mcp.py:184-191](), [artemis/interfaces/cli/commands/mcp.py:63-158](), [artemis/interfaces/cli/commands/mcp.py:64-64]()

---

## 4. artemis batch
Executes a sequence of tasks. It can run in `standalone` mode (direct SDK calls) or route tasks through the `Artemis Daemon` for queue management. The `batch_command` function [artemis/interfaces/cli/commands/batch.py:90-128]() is the entry point for batch execution. It can read tasks from a file or directly from arguments.

### Data Flow: Batch Execution
```mermaid
graph TD
    subgraph "CLI Space"
        B_CMD["batch_command()"]
        PARSER["_parse_json_lenient()"]
    end

    subgraph "Execution Logic"
        DAEMON["submit_batch_to_daemon()"]
        AGENT["Agent.run_task()"]
    end

    B_CMD -->|Read File| PARSER
    PARSER -->|Task List| B_CMD
    B_CMD -->|standalone=False| DAEMON
    B_CMD -->|standalone=True| AGENT
    DAEMON -->|REST API| SERVER["FastAPI Server"]
```
When `standalone` mode is enabled, `run_batch_tasks` [artemis/interfaces/cli/commands/batch.py:170-198]() is called, which directly uses the `Agent` SDK. Otherwise, tasks are submitted to the daemon via `submit_batch_to_daemon` [artemis/runtime/server_lifecycle.py:20-50](). The `_parse_json_lenient` function [artemis/interfaces/cli/commands/mcp.py:161-183]() is used to parse task files, supporting JSON and JSONC formats.

**Sources:** [artemis/interfaces/cli/commands/batch.py:34-87](), [artemis/interfaces/cli/commands/batch.py:170-198](), [artemis/interfaces/cli/commands/batch.py:90-128](), [artemis/interfaces/cli/commands/batch.py:170-198](), [artemis/runtime/server_lifecycle.py:20-50](), [artemis/interfaces/cli/commands/mcp.py:161-183]()

---

## 5. artemis server
Manages the background daemon. This is used when multiple clients (CLI, UI, MCP) need to share device access or task queues. The `server_command` function [artemis/interfaces/cli/commands/server.py:35-39]() dispatches to various sub-commands.

*   `restart`: Terminates existing PIDs associated with the Artemis port and starts a fresh instance [artemis/interfaces/cli/commands/server_lifecycle.py:26-30](). This is handled by `restart_server` [artemis/runtime/server_lifecycle.py:100-140]().
*   `stop`: Sends termination signals to the server processes [artemis/interfaces/cli/commands/server_lifecycle.py:29](). The `stop_server` function [artemis/runtime/server_lifecycle.py:100-140]() is responsible for this.
*   `status`: Checks if the port is responsive and returns the PID [artemis/interfaces/cli/commands/server_lifecycle.py:39](). The `get_server_status` function [artemis/runtime/server_lifecycle.py:100-140]() provides this information.

**Sources:** [artemis/interfaces/cli/commands/server.py:35-39](), [artemis/runtime/server_lifecycle.py:100-140](), [artemis/interfaces/cli/commands/server.py:35-39]()

---

## 6. artemis init & doctor
These commands handle the environment setup and health monitoring.

### artemis init
An interactive wizard that guides the user through initial setup. The `init_command` function [artemis/interfaces/cli/commands/init.py:27-183]() orchestrates the process.
1.  Prompts for LLM provider (Gemini, OpenAI, Anthropic) [artemis/interfaces/cli/commands/init.py:40-53]().
2.  Scans for connected Android devices via `adb devices -l` [artemis/interfaces/cli/commands/init.py:63-83]().
3.  Generates a `.env` file in the `ROOT_DIR` [artemis/interfaces/cli/commands/init.py:108-135]() using `get_env_file` [artemis/config/paths.py:44-44]().
4.  Offers to configure MCP for AI IDEs by calling `install_mcp_config` [artemis/interfaces/cli/commands/init.py:166-171]().

### artemis doctor
A diagnostic utility that verifies the Artemis environment. The `doctor_command` function [artemis/interfaces/cli/commands/doctor.py:38-46]() performs these checks.
*   **Toolchain:** Presence of `adb`, `ffmpeg`, and `scrcpy` [artemis/interfaces/cli/commands/doctor.py:83-114](). This uses `ToolchainResolver` to locate binaries.
*   **ADB Security:** Inspects and optionally heals corrupted RSA authentication keys using `heal_adb_keys` [artemis/interfaces/cli/commands/doctor.py:116-152]().
*   **Connectivity:** Lists authorized vs. unauthorized devices [artemis/interfaces/cli/commands/doctor.py:154-198]() using `AdbClient`.
*   **LLM Credentials:** Checks for configured API keys for various LLM providers (e.g., `GEMINI_API_KEY`, `OPENAI_API_KEY`) [artemis/interfaces/cli/commands/doctor.py:200-230]() by inspecting `Settings` [artemis/config/settings.py:92-102]().

**Sources:** [artemis/interfaces/cli/commands/init.py:15-25](), [artemis/interfaces/cli/commands/doctor.py:15-36](), [artemis/interfaces/cli/commands/init.py:27-183](), [artemis/interfaces/cli/commands/init.py:40-53](), [artemis/interfaces/cli/commands/init.py:63-83](), [artemis/interfaces/cli/commands/init.py:108-135](), [artemis/config/paths.py:44-44](), [artemis/interfaces/cli/commands/init.py:166-171](), [artemis/interfaces/cli/commands/doctor.py:38-46](), [artemis/interfaces/cli/commands/doctor.py:83-114](), [artemis/interfaces/cli/commands/doctor.py:116-152](), [artemis/interfaces/cli/commands/doctor.py:154-198](), [artemis/interfaces/cli/commands/doctor.py:200-230](), [artemis/config/settings.py:92-102]()

---

## 7. CLI Helper and Selection Utilities

Artemis provides several utility functions to enhance the CLI user experience, particularly for interactive selections and displaying status.

### Device Status Display
The `display_device_status` function [artemis/utils/cli_helpers.py:21-38]() checks for connected Android devices using `adb_client.device_list()` and prints their serial numbers. If no devices are found, it provides a hint on how to start an emulator.

### LLM Provider and Model Selection
The `select_provider_and_model` function [artemis/utils/cli_selection.py:23-80]() offers an interactive way for users to choose their LLM provider and model.
*   It first attempts to use `inquirer` for an arrow-key dropdown selection if the terminal is a TTY [artemis/utils/cli_selection.py:104-115]().
*   If `inquirer` fails or the terminal is not a TTY, it falls back to a numbered selection prompt [artemis/utils/cli_selection.py:123-143]().
*   The `display_llm_config` function [artemis/utils/cli_selection.py:145-154]() then presents the selected LLM configuration to the user.

**Sources:** [artemis/utils/cli_helpers.py:21-38](), [artemis/utils/cli_selection.py:23-80](), [artemis/utils/cli_selection.py:104-115](), [artemis/utils/cli_selection.py:123-143](), [artemis/utils/cli_selection.py:145-154]()

---

# Page: Toolchain, Platform & Shared Utilities

# Toolchain, Platform & Shared Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/utils/file.py](artemis/utils/file.py)
- [artemis/utils/shell_utils.py](artemis/utils/shell_utils.py)
- [tests/unit/mcp/test_mcp_stdio_lifecycle.py](tests/unit/mcp/test_mcp_stdio_lifecycle.py)

</details>



This page provides an overview of the cross-cutting infrastructure within Artemis, focusing on how it handles external dependencies, abstracts operating system differences, and provides common utility functions. This infrastructure ensures that Artemis can run consistently across various environments (Windows, macOS, Linux) and efficiently manage its operational needs.

This is a PARENT page. For detailed information on specific components, please refer to the child pages:
- [Toolchain Resolution & Platform Abstraction](#9.1) — Covers `ToolchainResolver`, `ToolDescriptor`, how ADB, scrcpy, and FFmpeg are discovered at runtime, `shell_utils` process handling, and the per-OS platform modules.
- [Shared Utility Modules](#9.2) — Reference for `artemis/utils`: notes, conversations, decorators, file, time, app_launch_utils, visualization, and other helpers used across agents and runtime.

## Toolchain Resolution & Platform Abstraction

Artemis relies on external tools like ADB, scrcpy, and FFmpeg. The **Toolchain Resolution** system is responsible for locating these binaries on the host system, abstracting away OS-specific installation paths and environment variables. This works in conjunction with the **Platform Abstraction Layer (PAL)**, which provides a unified interface for interacting with the underlying operating system, handling differences in file paths, process management, and other OS-specific behaviors.

For details, see [Toolchain Resolution & Platform Abstraction](#9.1).

### Process Handling and `subprocess.DEVNULL`

A critical aspect of toolchain and platform interaction is robust process management. Artemis ensures that subprocesses, especially those interacting with external tools or running as servers, do not inadvertently inherit or block the standard input (stdin) of the parent process. This is primarily achieved by explicitly setting `stdin=subprocess.DEVNULL` when launching subprocesses. This prevents issues like stdin hijacking, where a child process might consume input intended for the parent, leading to deadlocks or unexpected behavior.

For example, the `_run_awake_adb_command` function, used by the `ScreenAwakeLease` to keep devices awake, explicitly sets `stdin=subprocess.DEVNULL` to isolate its ADB commands from the main application's input stream [tests/unit/mcp/test_mcp_stdio_lifecycle.py:160-170](). Similarly, the `run_shell_command_on_host` utility in `artemis/utils/shell_utils.py` also uses `stdin=subprocess.DEVNULL` for general shell command execution [artemis/utils/shell_utils.py:18-35](). This practice is also applied to detached processes launched by `env_utils.get_detached_process_kwargs` [tests/unit/mcp/test_mcp_stdio_lifecycle.py:187-190]().

Title: "Subprocess Input Isolation"
```mermaid
graph TD
    A["Artemis Main Process"] --> B["Subprocess.run()"]
    B -- "stdin=subprocess.DEVNULL" --> C["External Tool (e.g., ADB, scrcpy)"]
    C -- "Prevents stdin hijacking" --> D["Isolated Execution"]
```
Sources: [tests/unit/mcp/test_mcp_stdio_lifecycle.py:160-170](), [tests/unit/mcp/test_mcp_stdio_lifecycle.py:173-184](), [tests/unit/mcp/test_mcp_stdio_lifecycle.py:187-190](), [artemis/utils/shell_utils.py:18-35]()

## Shared Utility Modules

The `artemis/utils` directory contains a collection of shared helper modules and functions that are used across various parts of the Artemis codebase. These utilities provide common functionalities such as file operations, time management, logging, and other general-purpose helpers, promoting code reuse and consistency.

For details, see [Shared Utility Modules](#9.2).

### File Utilities

The `artemis/utils/file.py` module provides helpers for file-related operations. A notable utility is `strip_json_comments`, which removes single-line (`//`) and multi-line (`/* */`) comments from JSON strings [artemis/utils/file.py:21-23](). This is particularly useful for parsing configuration files that might use JSONC (JSON with Comments) format, allowing for more human-readable configuration without breaking standard JSON parsers. The `load_jsonc` function leverages this to load JSONC files directly [artemis/utils/file.py:26-27]().

Title: "JSONC Parsing Flow"
```mermaid
graph TD
    A["JSONC File Content"] --> B["strip_json_comments(text)"]
    B -- "Removes // and /* */ comments" --> C["Clean JSON String"]
    C --> D["json.loads(json_string)"]
    D -- "Parses into Python dict" --> E["Configuration Object"]
```
Sources: [artemis/utils/file.py:21-23](), [artemis/utils/file.py:26-27]()

---

# Page: Toolchain Resolution & Platform Abstraction

# Toolchain Resolution & Platform Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/utils/requests_utils.py](artemis/utils/requests_utils.py)
- [artemis/utils/shell_utils.py](artemis/utils/shell_utils.py)
- [scripts/install_deps.ps1](scripts/install_deps.ps1)
- [scripts/install_deps.sh](scripts/install_deps.sh)
- [scripts/start.ps1](scripts/start.ps1)
- [start.sh](start.sh)
- [tests/unit/mcp/test_mcp_stdio_lifecycle.py](tests/unit/mcp/test_mcp_stdio_lifecycle.py)
- [tests/unit/test_bootstrap_scripts_encoding.py](tests/unit/test_bootstrap_scripts_encoding.py)

</details>



Artemis provides a robust **Platform Abstraction Layer (PAL)** and a dynamic **Toolchain Resolution** engine to ensure seamless operation across Windows, macOS, and Linux. This system abstracts OS-specific filesystem structures, process management, and binary discovery, allowing the core agent logic to remain platform-agnostic.

## Platform Abstraction Layer (PAL)

The PAL provides a unified interface for interacting with the host operating system. It handles differences in directory structures (e.g., XDG vs. AppData), path separators, and system-level commands.

### Code Entity Mapping: Platform Space

The following diagram maps the natural language concepts of platform abstraction to the specific classes and protocols in the codebase.

"Platform Abstraction Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Filesystem Paths"]
        B["Process Management"]
        C["OS Detection"]
    end

    subgraph "Code Entity Space"
        A --> PathProvider["artemis.platform.base.PathProvider"]
        B --> ProcessProvider["artemis.platform.base.ProcessProvider"]
        C --> OSType["artemis.platform.base.OSType"]
        
        PathProvider -.-> LinuxPaths["artemis.platform.linux.LinuxPathProvider"]
        PathProvider -.-> DarwinPaths["artemis.platform.darwin.DarwinPathProvider"]
        PathProvider -.-> WindowsPaths["artemis.platform.windows.WindowsPathProvider"]
        
        Platform["artemis.platform.Platform (Protocol)"]
    end

    Platform --> PathProvider
    Platform --> ProcessProvider
```
Sources: [artemis/platform/platform.py:36-37](), [tests/unit/core/test_platform.py:20-26](), [tests/unit/core/test_platform.py:29-38]()

### OS-Specific Implementations

Artemis implements three primary platform providers:

| Feature | Linux (`LinuxPlatform`) | macOS (`DarwinPlatform`) | Windows (`WindowsPlatform`) |
| :--- | :--- | :--- | :--- |
| **Config Dir** | `~/.config/artemis` (XDG) | `~/Library/Application Support/artemis` | `%APPDATA%\artemis` |
| **Data Dir** | `~/.local/share/artemis` | `~/Library/Application Support/artemis` | `%LOCALAPPDATA%\artemis` |
| **Path Separator** | `:` | `:` | `;` |
| **Install Cmd** | `sudo apt install` | `brew install` | `winget install` |

Sources: [tests/unit/core/test_platform.py:40-52](), [tests/unit/core/test_platform.py:54-62](), [tests/unit/core/test_platform.py:64-80]()

## Toolchain Resolution Engine

The toolchain engine is responsible for discovering external binaries required for mobile automation, such as `adb`, `scrcpy`, and `ffmpeg`.

### Discovery Logic

Artemis uses a multi-tiered resolution strategy to find tools:
1.  **PATH Normalization**: Shell scripts (`start.sh`, `start.ps1`, `install_deps.sh`, `install_deps.ps1`) normalize the `PATH` environment variable by adding common toolchain and package manager paths (e.g., `/opt/homebrew/bin`, `~/.local/share/platform-tools`, `%LOCALAPPDATA%\Programs\platform-tools`) [start.sh:33-51](), [scripts/install_deps.sh:46-64](), [scripts/start.ps1:38-85](), [scripts/install_deps.ps1:43-90](). This ensures that tools installed via common methods are discoverable.
2.  **PATH Resolution**: Checks if the binary is available in the system `PATH` using `command -v` in shell scripts or `shutil.which` in Python.
3.  **Environment Variables**: Inspects standard variables like `ANDROID_HOME` or `ANDROID_SDK_ROOT` [start.sh:128-133](), [scripts/install_deps.sh:153-166](), [scripts/start.ps1:63-64](), [scripts/install_deps.ps1:68-69]().
4.  **Standard OS Locations**: Scans common installation paths (e.g., `/opt/homebrew/bin/adb` on macOS or `%LOCALAPPDATA%\Android\Sdk` on Windows) [start.sh:128-136](), [scripts/install_deps.sh:153-166](), [scripts/start.ps1:54-57](), [scripts/install_deps.ps1:59-62]().
5.  **Automated Installation**: If tools like `adb`, `ffmpeg`, or `scrcpy` are not found, the `start.sh`, `install_deps.sh`, `start.ps1`, and `install_deps.ps1` scripts attempt to install them using platform-specific package managers (Homebrew on macOS, `apt-get`/`dnf`/`pacman` on Linux, `winget`/Chocolatey/Scoop on Windows) or by downloading portable versions to user-space directories [start.sh:144-200](), [scripts/install_deps.sh:145-203](), [scripts/start.ps1:146-209](), [scripts/install_deps.ps1:151-214]().

### Tool Resolution Data Flow

"Binary Discovery Pipeline"
```mermaid
sequenceDiagram
    participant App as "Artemis Runtime"
    participant Resolver as "ToolchainResolver"
    participant Env as "Environment Variables"
    participant FS as "Filesystem (OS Specific)"

    App->>Resolver: resolve_adb_path()
    Resolver->>FS: shutil.which("adb")
    alt Found in PATH
        FS-->>Resolver: /usr/bin/adb
    else Not in PATH
        Resolver->>Env: getenv("ANDROID_HOME")
        Env-->>Resolver: /Users/path/to/sdk
        Resolver->>FS: check path/platform-tools/adb
    end
    Resolver-->>App: Absolute Path to Binary
```
Sources: [mcp_server/utils/device_utils.py:24-70](), [mcp_server/utils/device_utils.py:73-93]()

## External Tool Management

Artemis manages several critical external dependencies through its abstraction layer.

### ADB (Android Debug Bridge)
The `resolve_adb_path` function implements the logic for finding the ADB binary across platforms [mcp_server/utils/device_utils.py:24-70](). It is used by the `AndroidAdbDriver` to execute commands on devices. The `start.sh` and `start.ps1` scripts also attempt to start the ADB server if `adb` is found [start.sh:174-176](), [scripts/start.ps1:87-95]().

### Emulator Management
Artemis can automatically discover and boot Android Emulators.
- **Path Resolution**: `resolve_emulator_path` looks for the `emulator` binary in SDK subdirectories [mcp_server/utils/device_utils.py:73-93]().
- **Lifecycle**: `ensure_emulator` checks if an emulator (e.g., `emulator-5554`) is running and boots a specified AVD if it is not [mcp_server/utils/device_utils.py:126-174]().

### Python & Environment
The framework manages its own runtime environment:
- **Python Resolution**: `resolve_python_executable` prioritizes the `.venv` directory within the project root before falling back to `sys.executable` [mcp_server/utils/env_utils.py:34-47]().
- **Detached Processes**: `get_detached_process_kwargs` provides platform-specific flags (e.g., `DETACHED_PROCESS` on Windows vs. `start_new_session` on Unix) to run background tasks like the MCP server [mcp_server/utils/env_utils.py:49-62]().

## Directory & Path Management

Artemis uses a centralized path resolution utility in `artemis/config/paths.py` to ensure consistency across the codebase.

| Function | Purpose |
| :--- | :--- |
| `get_app_dir()` | Resolves the central application directory for configs and DBs [artemis/config/paths.py:48-56](). |
| `get_traces_dir()` | Returns the directory for session logs and recordings [artemis/config/paths.py:59-83](). |
| `get_temp_dir()` | Provides a unified temp directory for screenshots and video segments [artemis/config/paths.py:86-95](). |
| `get_config_path()` | Implements a resolution order (Env -> `config/` -> Root -> PAL) for configuration files [artemis/config/paths.py:127-171]().

### Configuration Resolution Order
1.  **Environment Variables**: e.g., `ARTEMIS_ARTEMIS_JSONC` [artemis/config/paths.py:137-142]().
2.  **Project Config Directory**: `<ROOT>/config/` [artemis/config/paths.py:144-147]().
3.  **Project Root**: `<ROOT>/` [artemis/config/paths.py:149-152]().
4.  **PAL Config Directory**: OS-specific application data folders [artemis/config/paths.py:158-161]().

Sources: [artemis/config/paths.py:38-41](), [artemis/config/paths.py:127-171]()

## Shell Execution & Logging

Artemis provides utilities for interacting with the host shell and managing logs across the toolchain.

- **Shell Commands**: `run_shell_command_on_host` provides a wrapped `subprocess.run` call that captures output and handles errors with detailed `stderr` reporting [artemis/utils/shell_utils.py:18-35]().
- **Process Handling**: When executing external commands, especially those that run in the background or interact with `stdin`/`stdout`, Artemis ensures proper isolation. For instance, `subprocess.DEVNULL` is consistently used for `stdin` in various subprocess calls (e.g., `_run_awake_adb_command`, `ScreenAwakeLease._run`, `env_utils.get_detached_process_kwargs`) to prevent pipe hijacking and ensure pure stdout/stderr streams [tests/unit/mcp/test_mcp_stdio_lifecycle.py:160-170](), [tests/unit/mcp/test_mcp_stdio_lifecycle.py:173-184](), [tests/unit/mcp/test_mcp_stdio_lifecycle.py:187-190](). This is crucial for reliable inter-process communication, particularly with the MCP server.
- **Unified Logging**: `ArtemisLogger` integrates with the `DataEngineHandler` to stream toolchain logs into the persistent database for debugging [artemis/utils/logger.py:102-146]().
- **MCP Logging**: When running as an MCP server, logs are redirected to a specific `mcp_server.log` file within the traces directory [artemis/utils/logger.py:130-137]().
- **PowerShell Script Encoding**: PowerShell scripts (`.ps1` files) are strictly maintained as pure ASCII to ensure compatibility with older Windows PowerShell 5.1 environments, which may misinterpret UTF-8 characters without a Byte Order Mark (BOM) [tests/unit/test_bootstrap_scripts_encoding.py:15-19](), [tests/unit/test_bootstrap_scripts_encoding.py:33-48]().

Sources: [artemis/utils/shell_utils.py:18-35](), [artemis/utils/logger.py:39-67](), [artemis/utils/logger.py:123-137](), [tests/unit/mcp/test_mcp_stdio_lifecycle.py:160-170](), [tests/unit/mcp/test_mcp_stdio_lifecycle.py:173-184](), [tests/unit/mcp/test_mcp_stdio_lifecycle.py:187-190](), [tests/unit/test_bootstrap_scripts_encoding.py:15-19](), [tests/unit/test_bootstrap_scripts_encoding.py:33-48]()

---

# Page: Shared Utility Modules

# Shared Utility Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/utils/app_launch_utils.py](artemis/utils/app_launch_utils.py)
- [artemis/utils/conversations.py](artemis/utils/conversations.py)
- [artemis/utils/decorators.py](artemis/utils/decorators.py)
- [artemis/utils/file.py](artemis/utils/file.py)
- [artemis/utils/time.py](artemis/utils/time.py)
- [tests/unit/tools/test_utils.py](tests/unit/tools/test_utils.py)

</details>



This page serves as a reference for the shared utility modules located in `artemis/utils/`. These modules provide common functionalities, helper functions, and decorators used across various agents, runtime components, and other parts of the Artemis codebase. They encapsulate reusable logic for tasks such as handling conversations, file operations, time conversions, app launch management, and general-purpose decorators.

## Conversations

The `artemis/utils/conversations.py` module provides helper functions for working with LangChain message types, specifically `AIMessage`, `HumanMessage`, and `ToolMessage`. These utilities simplify type checking and message construction for LLM interactions.

Key functions:
*   `is_ai_message(message: BaseMessage) -> TypeGuard[AIMessage]`: Checks if a given `BaseMessage` is an `AIMessage` [artemis/utils/conversations.py:20-20]().
*   `is_human_message(message: BaseMessage) -> TypeGuard[HumanMessage]`: Checks if a given `BaseMessage` is a `HumanMessage` [artemis/utils/conversations.py:24-24]().
*   `is_tool_message(message: BaseMessage) -> TypeGuard[ToolMessage]`: Checks if a given `BaseMessage` is a `ToolMessage` [artemis/utils/conversations.py:28-28]().
*   `is_tool_for_name(tool_message: ToolMessage, name: str) -> bool`: Checks if a `ToolMessage` corresponds to a specific tool name [artemis/utils/conversations.py:32-32]().
*   `get_screenshot_message_for_llm(screenshot_base64: str)`: Constructs a `HumanMessage` containing a base64 encoded screenshot, formatted for LLM consumption [artemis/utils/conversations.py:36-45](). This function ensures the base64 string is correctly prefixed with `data:image/jpeg;base64,` if not already present.

Sources:
*   [artemis/utils/conversations.py]()

## Decorators

The `artemis/utils/decorators.py` module offers a flexible decorator for wrapping synchronous and asynchronous functions with `before`, `on_success`, and `on_failure` callbacks. This is useful for adding cross-cutting concerns like logging, metrics, or error handling to functions without modifying their core logic.

Key functions:
*   `wrap_with_callbacks_sync(fn, *, before, on_success, on_failure, suppress_exceptions)`: Wraps a synchronous function with callbacks [artemis/utils/decorators.py:24-48]().
*   `wrap_with_callbacks_async(fn, *, before, on_success, on_failure, suppress_exceptions)`: Wraps an asynchronous function with callbacks [artemis/utils/decorators.py:51-75]().
*   `wrap_with_callbacks(fn=None, *, before, on_success, on_failure, suppress_exceptions)`: A polymorphic decorator that automatically detects if the decorated function is synchronous or asynchronous and applies the appropriate wrapper (`wrap_with_callbacks_sync` or `wrap_with_callbacks_async`) [artemis/utils/decorators.py:110-139]().

The `wrap_with_callbacks` decorator can be used directly on a function or as a decorator factory. It inspects the function using `inspect.iscoroutinefunction()` to determine whether to apply the synchronous or asynchronous wrapper [artemis/utils/decorators.py:119-120]().

Sources:
*   [artemis/utils/decorators.py]()

## File Utilities

The `artemis/utils/file.py` module provides utilities for file operations, specifically for handling JSONC (JSON with Comments) files.

Key functions:
*   `strip_json_comments(text: str) -> str`: Removes single-line (`//`) and multi-line (`/* ... */`) comments from a given string [artemis/utils/file.py:20-23](). This is crucial for parsing configuration files that might contain comments for readability but are not valid JSON.
*   `load_jsonc(file: IO) -> dict`: Reads a file-like object, strips comments using `strip_json_comments`, and then parses the content as JSON [artemis/utils/file.py:26-27](). This function is used, for example, to load `artemis.jsonc` configuration files.

Sources:
*   [artemis/utils/file.py]()

## Time Utilities

The `artemis/utils/time.py` module contains helper functions for time-related conversions.

Key functions:
*   `convert_timestamp_to_str(ts: float) -> str`: Converts a Unix timestamp (float) into a formatted string (`YYYY-MM-DDTHH-MM-SS`) [artemis/utils/time.py:18-20](). This is useful for generating human-readable timestamps for logs, filenames, or display in the UI.

Sources:
*   [artemis/utils/time.py]()

## App Launch Utilities

The `artemis/utils/app_launch_utils.py` module provides functionalities for managing app states, specifically for identifying the foreground application and handling app launch logic on Android devices. It parses `dumpsys activity activities` output to determine which app is currently active.

Key classes and functions:
*   `ForegroundTask`: A dataclass representing the foreground application's state, including its `task_id`, `affinity`, `resumed_component`, `resumed_package`, `base_package`, and a set of all `packages` involved in the task [artemis/utils/app_launch_utils.py:57-75]().
    *   `owns(self, app_package: str) -> bool`: Determines if a given `app_package` belongs to the foreground task, considering various attributes like resumed package, base package, and task affinity [artemis/utils/app_launch_utils.py:77-91]().
    *   `describe(self) -> str`: Provides a human-readable description of the foreground task [artemis/utils/app_launch_utils.py:93-101]().
*   `parse_foreground_task(dump: str) -> ForegroundTask | None`: Parses the raw output of `dumpsys activity activities` to extract and return a `ForegroundTask` object. It uses regular expressions (`_ACTIVITY_RECORD_RE`, `_TASK_HEADER_RE`, `_HIST_RE`, `_RESUMED_RE`) to extract relevant information about tasks and activities [artemis/utils/app_launch_utils.py:104-156]().

The module relies on ADB commands, specifically `dumpsys activity activities`, to gather device state information [artemis/utils/app_launch_utils.py:46-49]().

### App Launch Utilities Data Flow

```mermaid
graph TD
    A[ArtemisContext] --> B{UnifiedMobileController};
    B --> C[get_adb_device];
    C --> D[ADB Device];
    D -- "dumpsys activity activities" --> E[Raw Dumpsys Output];
    E -- "parse_foreground_task()" --> F[ForegroundTask Object];
    F -- "owns() / describe()" --> G[App State Information];
    G --> H[Agents / Runtime Logic];

    subgraph "artemis/utils/app_launch_utils.py"
        E -- "_ACTIVITY_RECORD_RE" --> E_RE1[ActivityRecord Regex];
        E -- "_TASK_HEADER_RE" --> E_RE2[Task Header Regex];
        E -- "_HIST_RE" --> E_RE3[History Entry Regex];
        E -- "_RESUMED_RE" --> E_RE4[Resumed Activity Regex];
        E_RE1 & E_RE2 & E_RE3 & E_RE4 --> F;
        F --> ForegroundTaskClass[ForegroundTask Class];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#fcf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style E_RE1 fill:#ccf,stroke:#333,stroke-width:1px
    style E_RE2 fill:#ccf,stroke:#333,stroke-width:1px
    style E_RE3 fill:#ccf,stroke:#333,stroke-width:1px
    style E_RE4 fill:#ccf,stroke:#333,stroke-width:1px
    style ForegroundTaskClass fill:#ccf,stroke:#333,stroke-width:1px
```
Title: App Launch Utilities Data Flow

Sources:
*   [artemis/utils/app_launch_utils.py]()

## Other Helpers

The `artemis/utils/` directory also contains other helper modules that provide various functionalities:

*   **`artemis/utils/logger.py`**: Provides a standardized way to obtain loggers throughout the Artemis codebase, ensuring consistent logging configuration.
*   **`artemis/utils/notes.py`**: Likely contains utilities for managing and processing notes or scratchpad content used by agents.
*   **`artemis/utils/visualization.py`**: Expected to contain functions for generating visual representations of data, such as UI hierarchies or agent traces, to aid in debugging and understanding agent behavior.
*   **`artemis/utils/ui_hierarchy.py`**: Contains data structures and functions for parsing and manipulating UI hierarchy data obtained from the device. This is critical for agents that need to understand the screen layout and interact with specific UI elements. For example, `ElementBounds` is defined here [tests/unit/tools/test_utils.py:36]().

### Utility Module Overview

```mermaid
graph TD
    subgraph "Artemis Core"
        A[ArtemisContext] --> B[Agents];
        A --> C[Runtime Components];
        B --> D[LLM Interactions];
        C --> E[Device Communication];
    end

    subgraph "artemis/utils/"
        U1[app_launch_utils.py] --> E;
        U2[conversations.py] --> D;
        U3[decorators.py] --> B;
        U3 --> C;
        U4[file.py] --> A;
        U5[time.py] --> C;
        U6[logger.py] --> A;
        U6 --> B;
        U6 --> C;
        U7[notes.py] --> B;
        U8[visualization.py] --> C;
        U9[ui_hierarchy.py] --> E;
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style U1 fill:#ccf,stroke:#333,stroke-width:1px
    style U2 fill:#ccf,stroke:#333,stroke-width:1px
    style U3 fill:#ccf,stroke:#333,stroke-width:1px
    style U4 fill:#ccf,stroke:#333,stroke-width:1px
    style U5 fill:#ccf,stroke:#333,stroke-width:1px
    style U6 fill:#ccf,stroke:#333,stroke-width:1px
    style U7 fill:#ccf,stroke:#333,stroke-width:1px
    style U8 fill:#ccf,stroke:#333,stroke-width:1px
    style U9 fill:#ccf,stroke:#333,stroke-width:1px
```
Title: Artemis Utility Module Integration

Sources:
*   [artemis/utils/app_launch_utils.py]()
*   [artemis/utils/conversations.py]()
*   [artemis/utils/decorators.py]()
*   [artemis/utils/file.py]()
*   [artemis/utils/time.py]()
*   [tests/unit/tools/test_utils.py:36]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [scripts/check_dependency_sources.py](scripts/check_dependency_sources.py)
- [tests/unit/tools/test_launch_app.py](tests/unit/tools/test_launch_app.py)
- [uv.lock](uv.lock)

</details>



The Artemis testing infrastructure is designed to ensure the reliability of autonomous agents across a wide range of hardware and software environments. The suite spans from low-level unit tests for individual components to complex multi-device end-to-end (E2E) scenarios that verify the integration of the CLI, SDK, Daemon, and MCP layers.

## Test Suite Hierarchy

Artemis categorizes its tests into four primary tiers, organized within the `tests/` directory:

| Tier | Focus | Key Components Tested |
| :--- | :--- | :--- |
| **Unit Tests** | Individual logic blocks | CLI commands, DataEngine persistence, Step/Trace repositories, and Agent nodes. |
| **Integration Tests** | Subsystem interaction | MCP tool execution, ADB driver responses, and ReactiveRunner loops. |
| **E2E Tests** | System-wide flows | Multi-device discovery, Daemon API orchestration, and SDK client targeting. |
| **Tool-Level Tests** | External interfaces | MCP server configuration generation and installation for various IDEs. |

### System Integration Map
The following diagram illustrates how the test suite targets different layers of the Artemis architecture, bridging high-level CLI/SDK interfaces with the underlying device and data layers.

```mermaid
graph TD
    subgraph "Interface Layer"
        ["test_cli.py"] --> ["artemis.interfaces.cli.main:app"]
        ["test_multi_port_end_to_end.py"] --> ["ArtemisClient"]
    end

    subgraph "Orchestration Layer"
        ["ArtemisClient"] --> ["artemis.runtime.daemon_client:ensure_daemon_running"]
        ["test_multi_port_end_to_end.py"] --> ["mcp_server.tools.task_runner:mobile_run_task"]
    end

    subgraph "Execution & Resource Layer"
        ["mobile_run_task"] --> ["artemis.runtime.device_lock:DeviceExecutionLock"]
        ["mobile_run_task"] --> ["artemis.runtime.device_pool:device_pool"]
    end

    subgraph "Data Layer"
        ["test_multi_port_end_to_end.py"] --> ["mcp_server.utils:trace_store"]
        ["artemis.runtime.daemon_client:get_daemon_status"] --> ["artemis.config:Settings"]
    end
```
**Sources:** [tests/unit/test_cli.py:18-20](), [tests/e2e/test_multi_port_end_to_end.py:44-58]()

---

## Unit Testing
Unit tests focus on isolated logic without requiring physical device connectivity. They verify the core behavior of subsystems like the CLI, agent nodes, and data repositories.

Key patterns include:
*   **CLI Verification**: Using `typer.testing.CliRunner` to simulate command-line execution and verify exit codes and output banners [tests/unit/test_cli.py:17-27]().
*   **Configuration Mocking**: Testing how the CLI generates configuration snippets for different IDEs (e.g., Cursor, Windsurf, VSCode) [tests/unit/test_cli.py:108-120]().
*   **Environment Simulation**: Mocking `pathlib.Path.home` and project roots to verify installation scripts [tests/unit/test_cli.py:145-152]().
*   **Mocking External Dependencies**: Using `unittest.mock.patch` to isolate components from external services like ADB or LLMs. For example, `test_find_package_cache_hit` demonstrates mocking `list_packages_async` and the `hopper` agent to test package lookup logic without actual device interaction [tests/unit/tools/test_launch_app.py:31-54]().

For detailed information on subsystem-specific unit tests and mocking strategies, see **[Unit Tests](#10.1)**.

**Sources:** [tests/unit/test_cli.py:15-120](), [tests/unit/tools/test_launch_app.py:31-54]()

---

## Integration and E2E Testing
Integration and E2E tests verify the "Multi-Port" nature of Artemis, ensuring that the system functions correctly whether accessed via the SDK, CLI, or MCP server.

### Multi-Device Orchestration
E2E tests utilize a `pytest` fixture to ensure the `Artemis Daemon` is active before execution [tests/e2e/test_multi_port_end_to_end.py:61-66](). These tests validate:
*   **Device Discovery**: Ensuring `device_pool` correctly identifies and classifies physical phones versus emulators [tests/e2e/test_multi_port_end_to_end.py:81-106]().
*   **Concurrency & Locking**: Verifying that `DeviceExecutionLock` provides isolation, allowing concurrent tasks on different serial numbers [tests/e2e/test_multi_port_end_to_end.py:175-180]().
*   **Cross-Port Consistency**: Checking that a task started via the MCP `mobile_run_task` tool can be tracked and managed via the Daemon API [tests/e2e/test_multi_port_end_to_end.py:131-152]().

### Data Persistence Verification
The E2E suite verifies that `Settings` and `artemis.jsonc` configurations are correctly propagated to the `ModelRouter` and `DataEngine` [tests/e2e/test_multi_port_end_to_end.py:68-78]().

For details on physical action testing, remote ADB, and real-device video acceptance, see **[Integration & E2E Tests](#10.2)**.

```mermaid
sequenceDiagram
    participant T as E2E Test Suite
    participant D as Artemis Daemon
    participant L as DeviceExecutionLock
    participant P as DevicePool

    T->>D: ensure_daemon_running()
    T->>P: list_devices()
    P-->>T: [Phone, Emulator]
    T->>L: acquire(serial_1)
    T->>L: acquire(serial_2)
    Note over L: Both acquired (Independence)
    T->>D: submit_task_to_daemon(trace_id)
    D->>T: status: "running"
```
**Sources:** [tests/e2e/test_multi_port_end_to_end.py:44-54](), [tests/e2e/test_multi_port_end_to_end.py:159-180]()

---

## Tooling and MCP Testing
Artemis includes specialized tests for its Model Context Protocol (MCP) implementations. These tests ensure that the agent can be seamlessly integrated into AI IDEs.

*   **Config Generation**: Verifying that `artemis mcp --generate-config` produces valid JSON/TOML for various clients, including specific tool definitions like `mobile_run_task` and `mobile_get_device_state` [tests/unit/test_cli.py:75-106]().
*   **Installation Logic**: Testing the deployment of "Mobile Testing Mindset" rules and global markdown instructions to IDE configuration directories [tests/unit/test_cli.py:165-172]().

### Continuous Integration (CI) Workflow
The `.github/workflows/ci.yml` workflow defines the automated testing process for Artemis. It includes several jobs to ensure code quality and functionality:
*   **`python-quality`**: Runs on `ubuntu-latest` and `windows-latest` to perform static analysis, formatting checks (`ruff format --check`), linting (`ruff check`), quality ratchets, and type-checking (`pyright`) [.github/workflows/ci.yml:20-78](). It also runs deterministic Python tests (unit and tool tests) using `pytest` [.github/workflows/ci.yml:69-78]().
*   **`frontend`**: Executes frontend tests (`npm test`) and builds the production frontend assets (`npm run build`) for the `showcase_ui` application [.github/workflows/ci.yml:80-106]().
*   **`package`**: Builds Python packages (wheels and sdists) for `artemis-client` and `artemis`, then smoke-tests the installed packages and CLI commands in a clean environment [.github/workflows/ci.yml:108-179]().

### Dependency Source Checks
A critical part of the CI workflow is `scripts/check_dependency_sources.py`, which ensures that all project dependencies are sourced from public registries (PyPI for Python, npm for Node.js) and use HTTPS. This prevents accidental reliance on private or insecure package sources [scripts/check_dependency_sources.py:16-68](). The `uv.lock` file is checked for Python dependencies [scripts/check_dependency_sources.py:39-54]() and `apps/showcase_ui/package-lock.json` for Node.js dependencies [scripts/check_dependency_sources.py:56-59]().

```mermaid
graph TD
    A[GitHub Push/PR] --> B(CI Workflow: .github/workflows/ci.yml)

    subgraph "Python Quality Job"
        B --> PQ1(Check out repository)
        PQ1 --> PQ2(Set up Python 3.12)
        PQ2 --> PQ3(Check public dependency sources)
        PQ3 --> PQ4(Set up uv)
        PQ4 --> PQ5(Install locked dev environment)
        PQ5 --> PQ6(Check Python formatting)
        PQ6 --> PQ7(Lint Python)
        PQ7 --> PQ8(Enforce quality ratchets)
        PQ8 --> PQ9(Type-check core modules)
        PQ9 --> PQ10(Run deterministic Python tests)
    end

    subgraph "Frontend Job"
        B --> F1(Check out repository)
        F1 --> F2(Set up Node.js)
        F2 --> F3(Install locked frontend dependencies)
        F3 --> F4(Run frontend tests)
        F4 --> F5(Build frontend for production)
    end

    subgraph "Package Job"
        B --> PK1(Check out repository)
        PK1 --> PK2(Set up Python 3.12)
        PK2 --> PK3(Set up uv)
        PK3 --> PK4(Set up Node.js)
        PK4 --> PK5(Build frontend assets for wheel)
        PK5 --> PK6(Build client and Artemis distributions)
        PK6 --> PK7(Install wheels in clean environment)
        PK7 --> PK8(Smoke-test installed package and CLI)
        PK8 --> PK9(Upload distributions)
    end

    PQ3 -- Uses --> C(scripts/check_dependency_sources.py)
    C -- Checks --> D(uv.lock)
    C -- Checks --> E(apps/showcase_ui/package-lock.json)
    PQ10 -- Runs --> F(tests/unit/)
    PQ10 -- Runs --> G(tests/tools/)
    PQ10 -- Runs --> H(packages/artemis-client/tests/)
```
**Sources:** [.github/workflows/ci.yml:1-179](), [scripts/check_dependency_sources.py:16-68](), [uv.lock:1-10]()

**Sources:** [tests/unit/test_cli.py:67-143]()

---

# Page: Unit Tests

# Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/admin_console/database/repositories/step_repository.py](apps/admin_console/database/repositories/step_repository.py)
- [apps/showcase_ui/src/app/components/agent-stream/agent-stream-startup.spec.ts](apps/showcase_ui/src/app/components/agent-stream/agent-stream-startup.spec.ts)
- [artemis/agents/validator/action_execution.py](artemis/agents/validator/action_execution.py)
- [artemis/agents/validator/pixel_safety_net.md](artemis/agents/validator/pixel_safety_net.md)
- [artemis/agents/validator/precondition_pixel.py](artemis/agents/validator/precondition_pixel.py)
- [artemis/agents/validator/validator.py](artemis/agents/validator/validator.py)
- [tests/unit/admin_console/test_step_repository.py](tests/unit/admin_console/test_step_repository.py)
- [tests/unit/agents/test_precondition_pixel_target.py](tests/unit/agents/test_precondition_pixel_target.py)
- [tests/unit/agents/test_validator.py](tests/unit/agents/test_validator.py)
- [tests/unit/test_llm_pause.py](tests/unit/test_llm_pause.py)
- [tests/unit/tools/test_launch_app.py](tests/unit/tools/test_launch_app.py)
- [tests/unit/utils/test_plan_grammar.py](tests/unit/utils/test_plan_grammar.py)

</details>



The Artemis unit test suite provides comprehensive validation across all subsystems, ensuring functional correctness and preventing regressions in critical paths such as device interaction, agent reasoning, and state persistence. The suite is organized to mirror the core package structure, utilizing advanced mocking strategies for hardware (ADB) and external services (LLM).

## Test Organization by Subsystem

The test suite is located in `tests/unit/` and is partitioned by the primary architectural layers of the framework.

| Subsystem | Scope | Key Test Files |
| :--- | :--- | :--- |
| **Agents** | Pro mode graph nodes, prompt assembly, and failure analysis logic. | `test_validator.py`, `test_precondition_pixel_target.py`, `test_operator_prompts.py`, `test_prompt_assembly.py` |
| **Admin Console** | Database repositories and data normalization for the UI. | `test_step_repository.py` |
| **Core** | Tool declarations and base system abstractions. | `test_action_manifest.py` (ToolDeclaration) |
| **Data Engine** | Persistence layer interactions. | `test_data_engine.py` |
| **MCP** | Action server protocols, actuator contracts, and task management. | `test_action_server.py`, `test_action_manifest.py`, `test_task_reconcile.py` |
| **Runtime** | Device locking, concurrency control, and lifecycle management. | `test_device_lock.py` |
| **SDK** | SDK client and agent configuration. | `test_agent_sdk.py` |
| **Tools** | Specific tool functionalities. | `test_launch_app.py` |
| **Utils** | Shared utility functions, including plan grammar. | `test_plan_grammar.py`, `test_llm_pause.py` |

**Sources:** [tests/unit/agents/test_validator.py:15-22](), [tests/unit/agents/test_precondition_pixel_target.py:15-16](), [tests/unit/admin_console/test_step_repository.py:1-3](), [tests/unit/mcp/test_action_manifest.py:15-20](), [tests/unit/runtime/test_device_lock.py:21-21](), [tests/unit/tools/test_launch_app.py:15-16](), [tests/unit/utils/test_plan_grammar.py:15-16](), [tests/unit/test_llm_pause.py:6-8]()

## Key Test Patterns

### Mocking the Action Session (ADB/Device)
Artemis uses an in-process `ActionSession` to communicate with devices. Unit tests utilize a `FakeActionSession` or `MockActuator` to simulate device responses without requiring a physical Android device or emulator. The `FakeActionSession` in `test_validator.py` allows for custom `action_handler` logic, `screenshot` data, and `hierarchy` XML to be injected for specific test scenarios.

**Diagram: Action Session Mocking Flow**
```mermaid
graph TD
    subgraph "Test Space"
        T["test_validator_success"] -- "injects FakeActionSession" --> F["FakeActionSession (tests/unit/agents/test_validator.py)"]
        F -- "configures action_handler, screenshot, hierarchy" --> F
    end

    subgraph "Code Entity Space"
        V["ValidatorNode (artemis/agents/validator/validator.py)"] -- "calls get_action_session()" --> GAS["get_action_session (artemis/mcp/action_session.py)"]
        GAS -- "returns" --> AS["ActionSession (artemis/mcp/action_session.py)"]
        AS -- "delegates to" --> A["Actuator.click()"]
        A -- "interacts with" --> D["AndroidAdbDriver"]
    end

    F -. "replaces ActionSession instance" .-> AS
    F -- "returns mock ActionResult" --> V
```
**Sources:** [tests/unit/agents/test_validator.py:50-88](), [artemis/agents/validator/validator.py:80-88](), [artemis/mcp/action_session.py:42-42]()

### Mocking LLM Interactions
LLM interactions are mocked to control responses and avoid external API calls during unit tests. This is typically done using `unittest.mock.patch` on the `get_llm` function or by providing a mock `ArtemisContext` with a mocked `llm_config`.

**Diagram: LLM Mocking Pattern**
```mermaid
graph TD
    subgraph "Test Space"
        T["test_named_control_target_block_precedes_images (tests/unit/agents/test_precondition_pixel_target.py)"]
        T -- "calls" --> PP["pp._build_messages (artemis/agents/validator/precondition_pixel.py)"]
    end

    subgraph "Code Entity Space"
        PP -- "constructs" --> LM["Langchain Messages (HumanMessage, SystemMessage)"]
        PP -- "would call" --> LLM_SERVICE["artemis.services.llm.acomplete_structured"]
    end

    T -- "mocks ArtemisContext.llm_config" --> LLM_SERVICE
    T -- "mocks get_llm_fn" --> PP
```
**Sources:** [tests/unit/agents/test_precondition_pixel_target.py:40-44](), [artemis/agents/validator/precondition_pixel.py:57-66]()

### Mocking DataEngine
The `DataEngine` is responsible for persistence and tracing. In unit tests, it's often mocked to control its behavior and inspect recorded traces without writing to a real database.

**Diagram: DataEngine Mocking Pattern**
```mermaid
graph TD
    subgraph "Test Space"
        T["test_pause_error_is_persisted_and_published (tests/unit/test_llm_pause.py)"]
        T -- "monkeypatches" --> LLM_MODULE["artemis.services.llm"]
    end

    subgraph "Code Entity Space"
        LLM_MODULE -- "accesses" --> DE_GLOBAL["_CURRENT_DATA_ENGINE (global in llm.py)"]
        DE_GLOBAL -- "calls" --> R["record_trace()"]
        DE_GLOBAL -- "calls" --> P["_publish()"]
    end

    T -- "replaces _CURRENT_DATA_ENGINE with _RecordingEngine" --> DE_GLOBAL
    RE["_RecordingEngine (tests/unit/test_llm_pause.py)"] -- "captures trace_kwargs, published events" --> T
```
**Sources:** [tests/unit/test_llm_pause.py:37-52](), [artemis/services/llm.py:38-38]()

## Notable Test Files

### Validator Node (`test_validator.py`)
The `ValidatorNode` is responsible for executing actions and verifying UI changes. Tests cover:
1.  **Success Paths**: Ensuring `tap` verbs are translated to canonical `click` tools [tests/unit/agents/test_validator.py:125-142]().
2.  **Failure Analysis**: Verifying that `ValidatorNode` triggers the `FailureAnalyzer` when an action fails and opens an incident [tests/unit/agents/test_validator.py:147-185]().
3.  **UI Change Detection**: Mocking `image_diff.check_ui_change` to simulate screen stability or updates [tests/unit/agents/test_validator.py:130-132]().

**Sources:** [artemis/agents/validator/validator.py:63-75](), [tests/unit/agents/test_validator.py:125-185]()

### Pixel Safety Net (`test_precondition_pixel_target.py`)
This file tests the `precondition_pixel` module, which uses a Vision Language Model (VLM) to verify if an action's target is still present on the live screen.
1.  **Target Description**: Tests various action item structures (`target_text`, `target_resource_id`, `target_class`, `target_bounds`, `target_description`) and ensures `_describe_target` correctly categorizes and formats them for the VLM prompt [tests/unit/agents/test_precondition_pixel_target.py:31-119]().
2.  **Message Building**: Verifies that `_build_messages` correctly constructs the multi-modal prompt, including reference and current state images, and the operator's original thinking [tests/unit/agents/test_precondition_pixel_target.py:40-58]().
3.  **Prompt Rules**: Asserts that the `pixel_safety_net.md` prompt contains the expected rules for different target kinds (`specific UI control`, `described target`, `coordinates only`) [tests/unit/agents/test_precondition_pixel_target.py:121-127]().

**Sources:** [artemis/agents/validator/precondition_pixel.py:15-25](), [artemis/agents/validator/precondition_pixel.py:69-103](), [artemis/agents/validator/precondition_pixel.py:106-153](), [artemis/agents/validator/pixel_safety_net.md:1-15](), [tests/unit/agents/test_precondition_pixel_target.py:31-127]()

### Device Lock (`test_device_lock.py`)
The `DeviceExecutionLock` manages multi-process access to physical hardware using a filesystem-based FIFO queue.
*   **Stale Lock Recovery**: Tests ensure that if a process crashes, a new requester can detect the dead PID and reclaim the lock [tests/unit/runtime/test_device_lock.py:44-68]().
*   **FIFO Ordering**: Validates that multiple tasks waiting for the same device are granted access in the order they were submitted [tests/unit/runtime/test_device_lock.py:115-134]().

**Sources:** [artemis/runtime/device_lock.py:21-22](), [tests/unit/runtime/test_device_lock.py:44-134]()

### MCP Action Manifest (`test_action_manifest.py`)
This suite enforces consistency between the tools defined in code and the tools described to the LLM.
*   **`test_every_prompt_tool_reference_is_classified`**: Scans all `.md` and `.json` prompt files to ensure every backticked tool name is explicitly defined in `artemis/mcp/action_manifest.py` [tests/unit/mcp/test_action_manifest.py:109-120]().
*   **Actuator Contracts**: Ensures that any implementation of `Actuator` (like `AndroidAdbDriver`) provides the mandatory tools required by the agents [tests/unit/mcp/test_action_manifest.py:187-193]().

**Sources:** [artemis/mcp/action_manifest.py:29-42](), [tests/unit/mcp/test_action_manifest.py:109-150]()

### Task Reconciliation (`test_task_reconcile.py`)
Focuses on the `mobile_manage_task` logic, ensuring the system can accurately determine if a task is still running, completed, or has crashed based on a combination of SQLite state and process ID (PID) liveness.

**Diagram: Task State Reconciliation Logic**
```mermaid
graph TD
    subgraph "Data Sources"
        DB[("artemis.db")]
        SJ["status.json"]
        PS["Process List (psutil)"]
    end

    subgraph "Code Logic: _reconcile_task_state"
        R["Reconciler"]
        R -- "checks" --> DB
        R -- "reads" --> SJ
        R -- "probes" --> PS
    end

    R -- "Rule 1" --> V1["DB 'failed' never overrides SJ 'completed'"]
    R -- "Rule 2" --> V2["Dead PID + Grace Period = 'failed'"]
    R -- "Rule 3" --> V3["User 'cancelled' is Terminal"]
```
**Sources:** [mcp_server/tools/task_manager.py:30-31](), [tests/unit/mcp/test_task_reconcile.py:15-22](), [tests/unit/mcp/test_task_reconcile.py:68-133]()

### LLM Pause and Retry (`test_llm_pause.py`)
This test file validates the robust retry and pause-resume mechanism for LLM calls.
1.  **Cancellation Handling**: Ensures that `invoke_llm_with_timeout_message` correctly cancels the underlying LLM call when the caller is cancelled [tests/unit/test_llm_pause.py:9-35]().
2.  **Pause Persistence**: Verifies that LLM errors leading to a pause are persisted to a `PAUSE_FILE` and recorded in the `DataEngine` [tests/unit/test_llm_pause.py:37-73]().
3.  **Provider SDK Retry Telemetry**: Checks that retries reported by the LLM provider SDKs (e.g., Google GenAI) are captured and published as `llm_retry` traces [tests/unit/test_llm_pause.py:75-121]().
4.  **Terminal Failure Aggregation**: Confirms that when an LLM call ultimately fails after retries, the `llm_pause` trace aggregates all observed retries and the total wait time [tests/unit/test_llm_pause.py:152-185]().

**Sources:** [tests/unit/test_llm_pause.py:9-185](), [artemis/services/llm.py:38-38]()

### Step Repository (`test_step_repository.py`)
This file tests the `StepRepository` used by the Admin Console to query and format step data and associated traces.
1.  **Legacy Pause Log Normalization**: Ensures that old `log` traces indicating an LLM pause are correctly normalized into `llm_call` traces with a `failed` status and `pause: True` payload for display in the UI [tests/unit/admin_console/test_step_repository.py:6-30]().
2.  **LLM Retry Payload Cleaning**: Verifies that internal details are removed from `llm_retry` payloads while user-visible information (error, delay, provider) is retained [tests/unit/admin_console/test_step_repository.py:48-76]().
3.  **Terminal LLM Failure Payload**: Confirms that aggregated retry information and total wait time are preserved in the payload of a terminal `llm_pause` trace [tests/unit/admin_console/test_step_repository.py:79-114]().

**Sources:** [apps/admin_console/database/repositories/step_repository.py:15-30](), [tests/unit/admin_console/test_step_repository.py:6-114]()

### Plan Grammar (`test_plan_grammar.py`)
This file tests the parsing and manipulation of the task plan grammar.
1.  **Plan Parsing**: Verifies that `parse_plan` correctly extracts milestones, loops, and their statuses from a markdown plan [tests/unit/utils/test_plan_grammar.py:43-57]().
2.  **Milestone Change Detection**: Ensures `milestones_changed` accurately detects changes in milestone text but ignores status flips [tests/unit/utils/test_plan_grammar.py:81-87]().
3.  **Check Item Parsing**: Validates that `verify:` and `assert:` lines are correctly parsed, including their `when` anchors (`on_complete`, `at_end`) and parent associations [tests/unit/utils/test_plan_grammar.py:131-149]().
4.  **Check Item Invisibility to Machine Channel**: Confirms that check lines do not interfere with milestone hashing, drift detection, or completion triggers [tests/unit/utils/test_plan_grammar.py:151-166]().

**Sources:** [artemis/utils/plan_grammar.py:18-30](), [tests/unit/utils/test_plan_grammar.py:43-180]()

### Launch App Tool (`test_launch_app.py`)
This file tests the `find_package` utility, which uses the Hopper agent to identify Android package names.
1.  **Cache Hit**: Verifies that subsequent calls for the same app name hit the `package_cache` and avoid re-invoking the Hopper agent or listing packages [tests/unit/tools/test_launch_app.py:32-53]().
2.  **Not Found Caching**: Ensures that if Hopper cannot find a package, `None` is cached, preventing redundant calls [tests/unit/tools/test_launch_app.py:56-74]().
3.  **Fallback Control**: Confirms that the `use_fallback` parameter is correctly passed to the Hopper agent [tests/unit/tools/test_launch_app.py:77-92]().

**Sources:** [artemis/tools/mobile/launch_app.py:18-18](), [tests/unit/tools/test_launch_app.py:32-92]()

---

# Page: Integration & E2E Tests

# Integration & E2E Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [scripts/check_dependency_sources.py](scripts/check_dependency_sources.py)
- [tests/tools/hopper/test_hopper_tools.py](tests/tools/hopper/test_hopper_tools.py)
- [tests/unit/test_llm_gateway.py](tests/unit/test_llm_gateway.py)
- [uv.lock](uv.lock)

</details>



Artemis utilizes a multi-layered testing strategy that extends beyond unit testing to ensure system stability across physical hardware, virtual emulators, and networked service interfaces. This section covers the end-to-end (E2E) verification of the multi-port architecture and specialized integration scripts for video analysis and concurrency.

## Multi-Port End-to-End Testing

The E2E suite verifies the integration of the Artemis Daemon, MCP servers, and the Python SDK. It ensures that tasks can be dispatched through any entry point and correctly execute on targeted devices while maintaining isolation through the `DeviceExecutionLock`.

### Implementation Details
The primary entry point for E2E verification is `tests/e2e/test_multi_port_end_to_end.py`. It utilizes a `pytest` fixture to ensure the `ArtemisDaemon` is active before running test cases [tests/e2e/test_multi_port_end_to_end.py:61-66]().

Key verification areas include:
1.  **Daemon Discovery**: Uses the `/api/devices` endpoint to verify that both physical hardware and Android emulators are detected and correctly classified via the `is_emulator` flag [tests/e2e/test_multi_port_end_to_end.py:81-107]().
2.  **MCP Tool Integration**: Validates that `mobile_get_device_state` can retrieve element hierarchies from multiple serials simultaneously [tests/e2e/test_multi_port_end_to_end.py:109-130]().
3.  **Task Management**: Dispatches tasks via `mobile_run_task` and tracks their lifecycle (started, queued, running) using `mobile_manage_task` [tests/e2e/test_multi_port_end_to_end.py:131-158]().
4.  **SDK Concurrency**: Confirms that the `ArtemisClient` can target specific serials and that `DeviceExecutionLock` allows simultaneous execution on different devices but blocks concurrent access to the same device [tests/e2e/test_multi_port_end_to_end.py:159-188]().

### E2E Data Flow
The following diagram illustrates how a test task flows through the multi-port system during an E2E run.

**Multi-Port Task Dispatch Flow**
```mermaid
graph TD
    subgraph "Test Entry Points"
        SDK["ArtemisClient"]
        MCP["mobile_run_task"]
        CLI["artemis run"]
    end

    subgraph "Orchestration Layer"
        Daemon["Artemis Daemon (:8000)"]
        Lock["DeviceExecutionLock"]
    end

    subgraph "Device Layer"
        Emu["Android Emulator"]
        Phone["Physical Phone"]
    end

    SDK -->|POST /api/tasks| Daemon
    MCP -->|Internal Call| Daemon
    CLI -->|Subprocess| Daemon
    
    Daemon -->|Acquire Lock| Lock
    Lock -->|Serial: emulator-5554| Emu
    Lock -->|Serial: physical_id| Phone
```
**Sources:** [tests/e2e/test_multi_port_end_to_end.py:15-25](), [tests/e2e/test_multi_port_end_to_end.py:168-188]()

## Real-Device Video Acceptance

The `scripts/real_device_video_acceptance.py` script provides a deterministic integration test for the `VideoAnalyzer`. Unlike standard agent runs, this script bypasses the autonomous planner to perform a fixed sequence of UI actions while validating the temporal perception of the video model.

### Deterministic UI Sequence
The script targets the `com.google.android.calculator` package [scripts/real_device_video_acceptance.py:43](). It performs a sequence of calculations (e.g., "12+34" and "7x8") and toggles the history panel [scripts/real_device_video_acceptance.py:185-230](). 

It uses a dual-lookup strategy for UI interaction:
1.  **Dynamic Lookup**: Attempts to find elements by `resource-id` using `UIAutomatorClient` [scripts/real_device_video_acceptance.py:117-124]().
2.  **Coordinate Fallback**: If the hierarchy is obscured, it uses `FALLBACK_COORDINATES` scaled to the device's actual `screen_size` [scripts/real_device_video_acceptance.py:49-62](), [scripts/real_device_video_acceptance.py:133-137]().

### Video Analysis Verification
After the UI sequence, the script invokes `VideoAnalyzer.analyze_video_segment()` [scripts/real_device_video_acceptance.py:307](). It passes a specific prompt to the model to verify if it "saw" the transitions, such as the history panel opening and closing. The results are graded using `_grade_answer`, which checks for the presence of specific calculation results (e.g., "46", "56") and state changes in the model's output [scripts/real_device_video_acceptance.py:90-115]().

**Sources:** [scripts/real_device_video_acceptance.py:2-11](), [scripts/real_device_video_acceptance.py:185-230](), [scripts/real_device_video_acceptance.py:307-320]()

## Startup & IPC Integration

Integration tests also cover the "blind" phase of startup—the period before the `DataEngine` is fully initialized. 

### Startup Progress Events
The `publish_startup_progress` function allows the system to report milestones (e.g., "Initializing Model", "Connecting to ADB") to the UI via a local IPC socket [artemis/utils/startup_progress.py:27-35](). 
- It reads the `ARTEMIS_IPC_PORT` to locate the `Admin Console` [artemis/utils/startup_progress.py:32]().
- It sends a JSON-encoded `startup_progress` event over a raw TCP socket [artemis/utils/startup_progress.py:43-54]().
- The implementation is non-blocking; `OSError` exceptions are caught to ensure that telemetry failures do not stall the main execution pipeline [artemis/utils/startup_progress.py:55-58]().

**Entity Mapping: Telemetry Integration**
```mermaid
graph LR
    subgraph "Code Entity Space"
        PSP["publish_startup_progress()"]
        IPC["read_ipc_port()"]
        SOCK["socket.create_connection"]
    end

    subgraph "System Space"
        Daemon["Artemis Daemon"]
        UI["Showcase UI"]
        Events["IPC Event Stream"]
    end

    PSP --> IPC
    PSP --> SOCK
    SOCK -->|TCP/JSON| Events
    Events --> UI
```
**Sources:** [artemis/utils/startup_progress.py:9-14](), [artemis/utils/startup_progress.py:27-58]()

## LLM Gateway Integration Tests

The LLM gateway, implemented by `artemis.llm.reliability.RobustChatModelWrapper`, is critical for ensuring reliable communication with various LLM providers. Integration tests for this component focus on its retry, fallback, and error handling mechanisms.

### Key Test Scenarios
-   **Mid-stream failure and retry**: Verifies that `RobustChatModelWrapper` can recover from failures occurring mid-stream during LLM responses, ensuring no duplicated chunks in the final output [tests/unit/test_llm_gateway.py:35-54]().
-   **Authentication errors**: Ensures that authentication failures (e.g., "401 unauthorized") result in an `LLMPermanentError` and fail fast without retries or pausing the system [tests/unit/test_llm_gateway.py:57-81]().
-   **Streaming unsupported**: Tests the graceful degradation when an LLM provider does not support streaming, ensuring the system falls back to `ainvoke` and caches this capability for future calls [tests/unit/test_llm_gateway.py:84-111]().
-   **Exhausted retries and pausing**: Validates that if all retries are exhausted, the system pauses (by creating a `PAUSE_FILE`) and then raises an `LLMExhaustedError` [tests/unit/test_llm_gateway.py:114-129]().
-   **Fallback mechanism**: Confirms that `with_fallback` correctly takes over when the main LLM call fails, preventing the system from pausing if a fallback is available [tests/unit/test_llm_gateway.py:132-150]().
-   **Bad request handling**: Ensures that `with_fallback` does not hide client-side errors (e.g., malformed tool schemas), raising the original exception instead of falling back [tests/unit/test_llm_gateway.py:153-170]().
-   **Structured output correction**: Verifies that `acomplete_structured` can perform corrective re-asks if the initial LLM response does not conform to the expected structured output format [tests/unit/test_llm_gateway.py:173-189]().

**LLM Gateway Test Flow**
```mermaid
graph TD
    A[Test Call] --> B{RobustChatModelWrapper.complete()};
    B --> C{LLM Provider astream()};
    C -- "RuntimeError (503)" --> D{Retry Logic};
    D -- "Success on retry" --> E[Final Result];
    C -- "RuntimeError (401)" --> F[LLMPermanentError];
    C -- "NotImplementedError" --> G{ainvoke()};
    G --> H[Cache No-Stream];
    D -- "Retries Exhausted" --> I{PAUSE_FILE};
    I --> J[LLMExhaustedError];
    B -- "with_fallback()" --> K{Main Call Fails};
    K --> L[Fallback Call];
    L --> E;
    K -- "Client Error (400)" --> M[Original Exception];
    B -- "acomplete_structured()" --> N{Initial LLM Response};
    N -- "Malformed JSON" --> O[Corrective Re-ask];
    O --> P[Valid JSON];
    P --> E;
```
**Sources:** [tests/unit/test_llm_gateway.py:1-241]()

## CI Workflow and Dependency Source Checks

The Continuous Integration (CI) workflow defined in `.github/workflows/ci.yml` includes several steps to ensure code quality, build integrity, and security of dependencies.

### Dependency Source Verification
A critical step in the CI pipeline is `Check public dependency sources before installation` [.github/workflows/ci.yml:40](). This step executes `scripts/check_dependency_sources.py` to prevent the accidental inclusion of private or unapproved dependency sources.
-   The script inspects `uv.lock` for Python dependencies and `apps/showcase_ui/package-lock.json` for Node.js dependencies [scripts/check_dependency_sources.py:38](), [scripts/check_dependency_sources.py:55]().
-   It verifies that all Python packages are sourced from `https://pypi.org/simple` and their artifacts (wheels, sdists) from `files.pythonhosted.org` [scripts/check_dependency_sources.py:47](), [scripts/check_dependency_sources.py:53]().
-   Similarly, Node.js packages must resolve from `registry.npmjs.org` [scripts/check_dependency_sources.py:58]().
-   Any deviation from these public sources results in a CI failure [scripts/check_dependency_sources.py:61-62]().

### Python Quality Checks
The `python-quality` job performs several checks:
-   **Formatting**: `ruff format --check .` ensures consistent code style [.github/workflows/ci.yml:53]().
-   **Linting**: `ruff check .` identifies potential issues and enforces best practices [.github/workflows/ci.yml:56]().
-   **Quality Ratchets**: `scripts/quality_ratchet.py` enforces custom quality metrics [.github/workflows/ci.yml:59]().
-   **Type-checking**: `pyright --project pyright-core.json` verifies type annotations for core modules [.github/workflows/ci.yml:62]().
-   **Deterministic Python Tests**: Runs unit and tool tests, excluding device, cloud, manual, and E2E suites which require dedicated infrastructure [.github/workflows/ci.yml:66-78]().

### Frontend and Package Builds
The CI also includes jobs for:
-   **Frontend**: Runs `npm test` and `npm run build` for the Angular showcase UI [.github/workflows/ci.yml:101](), [.github/workflows/ci.yml:104]().
-   **Package**: Builds Python wheels and sdists for `artemis` and `artemis-client` using `uv build` [.github/workflows/ci.yml:141](), then smoke-tests the installed packages and CLI commands in a clean environment [.github/workflows/ci.yml:149-172]().

**CI Workflow Overview**
```mermaid
graph TD
    A[Push/PR/Workflow Dispatch] --> B{CI Workflow};

    subgraph "Python Quality (ubuntu-latest, windows-latest)"
        B --> C[Check out repository];
        C --> D[Set up Python 3.12];
        D --> E[Check Dependency Sources];
        E --> F[Set up uv];
        F --> G[Install locked dev env];
        G --> H[Check Python formatting];
        H --> I[Lint Python];
        I --> J[Enforce quality ratchets];
        J --> K[Type-check core modules];
        K --> L[Run deterministic Python tests];
    end

    subgraph "Frontend (ubuntu-latest)"
        B --> M[Check out repository];
        M --> N[Set up Node.js];
        N --> O[Install locked frontend deps];
        O --> P[Run frontend tests];
        P --> Q[Build frontend for production];
    end

    subgraph "Package (ubuntu-latest)"
        B --> R[Check out repository];
        R --> S[Set up Python 3.12];
        S --> T[Set up uv];
        T --> U[Set up Node.js];
        U --> V[Build frontend assets for wheel];
        V --> W[Build client and Artemis distributions];
        W --> X[Install wheels in clean env];
        X --> Y[Smoke-test installed package and CLI];
        Y --> Z[Upload distributions];
    end
```
**Sources:** [.github/workflows/ci.yml:1-179](), [scripts/check_dependency_sources.py:1-68](), [uv.lock:1-10]()

## Integration Test Coverage Summary

| Test Area | Key File | Purpose |
| :--- | :--- | :--- |
| **Multi-Port E2E** | `test_multi_port_end_to_end.py` | Verifies Daemon, MCP, and SDK work together across multiple devices. |
| **Video Perception** | `real_device_video_acceptance.py` | Validates `VideoAnalyzer` temporal grounding using deterministic UI sequences. |
| **Device Locking** | `test_multi_port_end_to_end.py` | Ensures `DeviceExecutionLock` prevents serial-based race conditions. |
| **Telemetry** | `startup_progress.py` | Tests the IPC bridge for reporting agent status before `DataEngine` is ready. |
| **LLM Gateway Reliability** | `test_llm_gateway.py` | Verifies LLM retry, fallback, and error handling mechanisms. |
| **CI Dependency Sources** | `check_dependency_sources.py` | Ensures all project dependencies are sourced from public registries. |

**Sources:** [tests/e2e/test_multi_port_end_to_end.py:15-25](), [scripts/real_device_video_acceptance.py:2-11](), [artemis/utils/startup_progress.py:9-14](), [tests/unit/test_llm_gateway.py:1-241](), [scripts/check_dependency_sources.py:1-68]()

---

# Page: Cloud Playground & Container Deployment

# Cloud Playground & Container Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [playground/artemis_container/.dockerignore](playground/artemis_container/.dockerignore)
- [playground/artemis_container/Dockerfile](playground/artemis_container/Dockerfile)
- [playground/artemis_container/README.md](playground/artemis_container/README.md)
- [playground/artemis_container/docker-compose.yml](playground/artemis_container/docker-compose.yml)
- [playground/artemis_container/docker-entrypoint.sh](playground/artemis_container/docker-entrypoint.sh)
- [playground/backend_manager/app/auth/jwt_handler.py](playground/backend_manager/app/auth/jwt_handler.py)
- [playground/backend_manager/app/auth/otp_service.py](playground/backend_manager/app/auth/otp_service.py)
- [playground/backend_manager/app/config.py](playground/backend_manager/app/config.py)
- [playground/backend_manager/app/main.py](playground/backend_manager/app/main.py)

</details>



This page provides a high-level overview of the cloud-based playground environment for Artemis. It describes the architecture for deploying Artemis in a containerized setup, including the Artemis session container, the backend manager orchestration service, and the Nginx ingress. For detailed information on each component, please refer to the linked child pages.

## Architecture Overview

The Artemis cloud playground leverages Docker containers for session isolation and a FastAPI backend for orchestration. Nginx acts as a reverse proxy, routing requests to the appropriate Artemis session containers. This setup allows for dynamic provisioning and management of Artemis instances, each connected to a virtual Android device (Cuttlefish AVD).

### Cloud Playground Architecture Diagram

```mermaid
graph TD
    User["User (Browser)"] --> NginxProxy["Nginx Reverse Proxy"]
    NginxProxy --> BackendManager["Backend Manager Service (FastAPI)"]
    NginxProxy --> ArtemisContainer["Artemis Session Container"]

    BackendManager --> DockerSocket["Docker Socket"]
    DockerSocket --> ArtemisContainer
    BackendManager --> CloudOrchestrator["Cloud Orchestrator / Cuttlefish AVD"]
    BackendManager --> BigQuery["BigQuery Session Registry"]

    ArtemisContainer --> CuttlefishAVD["Cuttlefish AVD Emulator"]

    subgraph "COS VM Host Network"
        CuttlefishAVD
    end

    subgraph "Artemis Session Container (artemis-session-:id)"
        ArtemisContainer_Entrypoint["docker-entrypoint.sh"]
        ArtemisContainer_Server["Artemis Server (:8080)"]
    end

    ArtemisContainer_Entrypoint --> ArtemisContainer_Server
    ArtemisContainer_Entrypoint --> CuttlefishAVD
    ArtemisContainer_Server --> CuttlefishAVD

    NginxProxy --> NginxIngress["/session/:id/artemis/*"]
    NginxIngress --> ArtemisContainer_Server
    NginxProxy --> StaticHTML["Static HTML/JS UI"]

    style NginxProxy fill:#f9f,stroke:#333,stroke-width:2px
    style BackendManager fill:#bbf,stroke:#333,stroke-width:2px
    style ArtemisContainer fill:#ccf,stroke:#333,stroke-width:2px
    style CuttlefishAVD fill:#cfc,stroke:#333,stroke-width:2px
```
Sources: [playground/artemis_container/README.md:11-29](), [playground/backend_manager/app/main.py:42-46]()

## Artemis Container & Nginx Ingress

Each Artemis session runs within a dedicated Docker container. This container is built from a `Dockerfile` that includes all necessary dependencies like `adb`, `ffmpeg`, and OpenCV libraries, along with the Artemis application itself. The container's entrypoint script, `docker-entrypoint.sh`, handles the initial setup, including connecting to the target Cuttlefish AVD emulator via ADB.

Nginx acts as a reverse proxy, routing incoming requests to the appropriate Artemis session container based on the session ID in the URL. It also serves the static HTML and JavaScript for the dual-pane playground UI.

For details on the Dockerfile, entrypoint script, `docker-compose` setup, and Nginx configuration, see [Artemis Container & Nginx Ingress](#11.1).

Sources:
- [playground/artemis_container/README.md:33-46]()
- [playground/artemis_container/Dockerfile:1-59]()
- [playground/artemis_container/docker-entrypoint.sh:1-73]()
- [playground/artemis_container/docker-compose.yml:1-48]()

## Backend Manager Service

The Backend Manager is a FastAPI service responsible for orchestrating Artemis sessions. It handles user authentication using OTP and JWT, manages the lifecycle of Docker containers for each session, integrates with a cloud orchestrator (potentially for Cuttlefish AVD provisioning), and maintains a session registry in BigQuery. A session reaper watchdog is also implemented to clean up expired or inactive sessions.

The `app.main:app` FastAPI application defines the core backend manager. It includes routers for health checks (`health_router`), authentication (`auth_router`), and session management (`session_router`). The `lifespan` context manager ensures the session reaper starts on application startup. [playground/backend_manager/app/main.py:32-38]()

### Backend Manager Components

```mermaid
graph TD
    UserRequest["User Request"] --> AuthRouter["auth_router (OTP, JWT)"]
    UserRequest --> SessionRouter["session_router (Session Lifecycle)"]
    UserRequest --> HealthRouter["health_router (System Health)"]

    subgraph "FastAPI Backend Manager (app.main:app)"
        AuthRouter
        SessionRouter
        HealthRouter
        SessionManager["session_manager (Session Orchestration)"]
        Lifespan["lifespan (Startup/Shutdown)"]
    end

    AuthRouter --> OTPService["OTPService (OTP Generation/Verification)"]
    AuthRouter --> JWTHandler["jwt_handler (JWT Creation/Decoding)"]

    SessionRouter --> SessionManager
    SessionManager --> DockerSocket["Docker Socket"]
    SessionManager --> CloudOrchestrator["Cloud Orchestrator / Cuttlefish AVD"]
    SessionManager --> BigQuery["BigQuery Session Registry"]
    SessionManager --> SessionReaper["Session Reaper Watchdog"]

    Lifespan --> SessionManager

    style AuthRouter fill:#fcc,stroke:#333,stroke-width:2px
    style SessionRouter fill:#cfc,stroke:#333,stroke-width:2px
    style HealthRouter fill:#cff,stroke:#333,stroke-width:2px
    style SessionManager fill:#ffc,stroke:#333,stroke-width:2px
    style OTPService fill:#f9f,stroke:#333,stroke-width:2px
    style JWTHandler fill:#f9f,stroke:#333,stroke-width:2px
    style DockerSocket fill:#ccc,stroke:#333,stroke-width:2px
    style CloudOrchestrator fill:#ccc,stroke:#333,stroke-width:2px
    style BigQuery fill:#ccc,stroke:#333,stroke-width:2px
    style SessionReaper fill:#ccc,stroke:#333,stroke-width:2px
```
Sources:
- [playground/backend_manager/app/main.py:42-46]()
- [playground/backend_manager/app/main.py:59-61]()
- [playground/backend_manager/app/auth/otp_service.py:23-79]()
- [playground/backend_manager/app/auth/jwt_handler.py:24-70]()
- [playground/backend_manager/app/config.py:38-62]()

For a detailed breakdown of the backend manager's functionalities, including OTP authentication, JWT handling, Docker orchestration, and BigQuery integration, see [Backend Manager Service](#11.2).

---

# Page: Artemis Container & Nginx Ingress

# Artemis Container & Nginx Ingress

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [playground/artemis_container/.dockerignore](playground/artemis_container/.dockerignore)
- [playground/artemis_container/Dockerfile](playground/artemis_container/Dockerfile)
- [playground/artemis_container/README.md](playground/artemis_container/README.md)
- [playground/artemis_container/docker-compose.yml](playground/artemis_container/docker-compose.yml)
- [playground/artemis_container/docker-entrypoint.sh](playground/artemis_container/docker-entrypoint.sh)

</details>



This page details the containerized deployment of Artemis, focusing on the `artemis_container` Docker image, its `Dockerfile`, `docker-compose.yml` for local testing, and the `docker-entrypoint.sh` script. It also covers the role of an Nginx reverse proxy in routing traffic to these session containers and serving the static dual-pane playground UI. This setup is designed for running Artemis in a cloud environment, specifically on Google Cloud Container-Optimized OS (COS), where each user session gets a dedicated, isolated Artemis container.

## Artemis Session Container Architecture

The Artemis session container is a dedicated Docker image designed to run the Artemis Autonomous AI Agent. When a user initiates a session via the Backend Manager, an instance of this container, named `artemis-session-<session_id>`, is dynamically spawned on a shared `artemis-net` bridge network [playground/artemis_container/README.md:9-10](). This container connects to a Cuttlefish AVD emulator, which acts as the target Android device. The Artemis Admin Console server runs within this container, exposing SSE and WebSocket endpoints for real-time event streaming [playground/artemis_container/README.md:41-43](). An Nginx reverse proxy handles ingress traffic, routing requests to the appropriate session container.

### Artemis Session Container Data Flow

```mermaid
flowchart LR
    subgraph COS_Host["COS VM Host Network"]
        CVD["Cuttlefish AVD Emulator\n(Port: 6520+N)"]
    end

    subgraph ArtemisContainer["Artemis Session Container (artemis-session-:id)"]
        Entrypoint["docker-entrypoint.sh\n(adb connect host.docker.internal:6520)"]
        Server["Artemis Server (:8080)\n- apps.admin_console.server\n- Agent Task Loop\n- SSE Stream (/stream/events)"]
    end

    subgraph NginxProxy["Nginx Reverse Proxy"]
        Ingress["/session/:id/artemis/*"]
    end

    Entrypoint -- "ADB TCP Link" --> CVD
    Server -- "Screen Capture & Dynamic Touch Events" --> CVD
    Ingress -- "Dynamic Proxy (127.0.0.11)" --> Server
```
Sources: [playground/artemis_container/README.md:11-29]()

## Dockerfile for Artemis Container

The `Dockerfile` [playground/artemis_container/Dockerfile:1-59]() defines the build process for the Artemis session container image. It starts from a `python:3.12-slim` base image [playground/artemis_container/Dockerfile:15]() and installs essential system dependencies including `build-essential`, `curl`, `git`, `adb`, `ffmpeg`, `libgl1`, `libglib2.0-0`, and `ca-certificates` [playground/artemis_container/Dockerfile:19-29]().

The core Artemis package structure, including `artemis/`, `apps/`, `mcp_server/`, and `config/` directories, along with `pyproject.toml`, `setup.py`, `README.md`, and `LICENSE`, are copied into the `/app` directory [playground/artemis_container/Dockerfile:32-36](). Dependencies are then installed, and Artemis is installed in editable mode using `pip install --no-cache-dir -e /app` [playground/artemis_container/Dockerfile:39]().

A custom `docker-entrypoint.sh` script is copied and made executable [playground/artemis_container/Dockerfile:42-43](). Environment variables such as `PYTHONUNBUFFERED`, `PYTHONPATH`, `ARTEMIS_APP_DIR`, and `PORT` are set [playground/artemis_container/Dockerfile:46-50](). The container exposes port `8080` for the Artemis Admin Console and Stream server [playground/artemis_container/Dockerfile:52]().

A `HEALTHCHECK` is configured to ensure the Artemis Admin Console is running by checking the `/api/system/health` endpoint [playground/artemis_container/Dockerfile:54-56](). The `ENTRYPOINT` is set to `/app/docker-entrypoint.sh` [playground/artemis_container/Dockerfile:58](), and the default `CMD` executes `uvicorn` to start the FastAPI server for the Admin Console [playground/artemis_container/Dockerfile:59]().

### Dockerfile Build Steps

```mermaid
graph TD
    A[FROM python:3.12-slim] --> B[WORKDIR /app]
    B --> C[RUN apt-get update & install system deps (adb, ffmpeg, libgl1, libglib2.0-0)]
    C --> D[COPY artemis/, apps/, mcp_server/, config/, pyproject.toml, setup.py, README.md, LICENSE to /app]
    D --> E[RUN pip install --no-cache-dir -e /app]
    E --> F[COPY docker-entrypoint.sh to /app & chmod +x]
    F --> G[ENV PYTHONUNBUFFERED=1, PYTHONPATH=/app, ARTEMIS_APP_DIR=/app, PORT=8080]
    G --> H[EXPOSE 8080]
    H --> I[HEALTHCHECK CMD curl -f http://localhost:8080/api/system/health]
    I --> J[ENTRYPOINT ["/app/docker-entrypoint.sh"]]
    J --> K[CMD ["uvicorn", "apps.admin_console.server:app", "--host", "0.0.0.0", "--port", "8080"]]
```
Sources: [playground/artemis_container/Dockerfile:15-59]()

## docker-entrypoint.sh

The `docker-entrypoint.sh` script [playground/artemis_container/docker-entrypoint.sh:1-73]() is responsible for initializing the Artemis session container. It first prints initialization information including `SESSION_ID` and `ADB_DEVICE_SERIAL` [playground/artemis_container/docker-entrypoint.sh:18-21]().

The script starts the ADB daemon inside the container [playground/artemis_container/docker-entrypoint.sh:25](). If `ADB_DEVICE_SERIAL` is specified, it attempts to connect to the target Android device (e.g., a Cuttlefish emulator) with a retry loop [playground/artemis_container/docker-entrypoint.sh:28-65](). It includes logic to resolve `host.docker.internal` to the bridge gateway IP on Linux for ADB connectivity [playground/artemis_container/docker-entrypoint.sh:31-37](). The connection attempt retries up to `MAX_RETRIES` (15 times) with a 2-second sleep between attempts [playground/artemis_container/docker-entrypoint.sh:42-58](). If the connection is not immediately established, a warning is issued, and the container continues, expecting the agent to reconnect on demand [playground/artemis_container/docker-entrypoint.sh:64-65]().

Finally, it lists active ADB devices [playground/artemis_container/docker-entrypoint.sh:70]() and then executes the main command passed to the container (which is typically `uvicorn` to start the Artemis Admin Console server) [playground/artemis_container/docker-entrypoint.sh:73]().

### ADB Connection Flow

```mermaid
flowchart TD
    A[Start ADB daemon] --> B{Is ADB_DEVICE_SERIAL specified?}
    B -- Yes --> C[Resolve host.docker.internal to bridge gateway IP if needed]
    C --> D[Initialize MAX_RETRIES=15, RETRY_COUNT=0]
    D --> E{RETRY_COUNT < MAX_RETRIES?}
    E -- Yes --> F[Attempt adb connect TARGET_SERIAL]
    F --> G{Connection successful?}
    G -- Yes --> H[Log success, set CONNECTED=true, Break loop]
    G -- No --> I[Increment RETRY_COUNT, Sleep 2s]
    I --> E
    E -- No --> J{CONNECTED is true?}
    J -- Yes --> K[Log successful ADB connection]
    J -- No --> L[Log warning: ADB connection failed, agent will reconnect]
    H --> M[List active ADB devices]
    L --> M
    M --> N[Execute CMD (e.g., uvicorn)]
    B -- No --> M
```
Sources: [playground/artemis_container/docker-entrypoint.sh:25-73]()

## docker-compose.yml for Local Testing

The `docker-compose.yml` file [playground/artemis_container/docker-compose.yml:1-48]() provides a convenient way to build and run the Artemis session container in a standalone test setup. It defines a `artemis-session` service that builds the image from the `Dockerfile` located in the parent directory [playground/artemis_container/docker-compose.yml:19-21]().

The service is named `artemis-session-sample` [playground/artemis_container/docker-compose.yml:22]() and is configured to `restart: unless-stopped` [playground/artemis_container/docker-compose.yml:23](). Port `8080` of the container is mapped to port `8080` on the host [playground/artemis_container/docker-compose.yml:24-25]().

Environment variables such as `SESSION_ID`, `ADB_DEVICE_SERIAL`, `PORT`, `PYTHONUNBUFFERED`, `GEMINI_API_KEY`, and `OPENAI_API_KEY` are set, with API keys passed from the host environment [playground/artemis_container/docker-compose.yml:26-34](). The container is attached to a custom `artemis-net` bridge network [playground/artemis_container/docker-compose.yml:35-36]().

Crucially, `extra_hosts` is configured to map `host.docker.internal` to `host-gateway`, allowing the container to reach a Cuttlefish emulator running on the host machine [playground/artemis_container/docker-compose.yml:37-39](). A `healthcheck` similar to the `Dockerfile` is defined to verify the Admin Console's status [playground/artemis_container/docker-compose.yml:40-44](). The `artemis-net` network is explicitly defined as a bridge network [playground/artemis_container/docker-compose.yml:47-48]().

## Environment Variables

The Artemis session container utilizes several environment variables for configuration:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `SESSION_ID` | `standalone-dev` | Unique session UUID passed by the Backend Manager |
| `ADB_DEVICE_SERIAL` | `host.docker.internal:6520` | TCP host and port of the target Cuttlefish emulator |
| `PORT` | `8080` | Port for Artemis Admin & Stream server |
| `PYTHONUNBUFFERED` | `1` | Ensures immediate stdout logging |
| `GEMINI_API_KEY` | - | Google Gemini API key for agent reasoning |
| `OPENAI_API_KEY` | - | Optional OpenAI API key |

Sources: [playground/artemis_container/README.md:64-72]()

## Nginx Ingress and Static UI

While not explicitly detailed in the provided `artemis_container` files, the `NginxProxy` component in the architecture diagram [playground/artemis_container/README.md:23-29]() indicates its role as a reverse proxy. Nginx would be responsible for:

*   **Routing**: Directing incoming requests to the correct `artemis-session-<session_id>` container based on the URL path (e.g., `/session/:id/artemis/*`) [playground/artemis_container/README.md:24](). This dynamic routing is essential for managing multiple concurrent user sessions.
*   **SSL Termination**: Handling HTTPS connections and forwarding plain HTTP to the backend containers.
*   **Static File Serving**: Serving the static HTML, CSS, and JavaScript files for the dual-pane playground UI. This UI would interact with the Artemis Admin Console server within each session container via the Nginx proxy.
*   **Load Balancing**: Distributing requests across available Artemis session containers if multiple instances were serving the same session (though the current model implies one container per session).

The Nginx configuration would involve dynamic upstream definitions or a mechanism to discover and proxy to the `artemis-session` containers based on their names or network aliases.

---

# Page: Backend Manager Service

# Backend Manager Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [playground/backend_manager/Dockerfile](playground/backend_manager/Dockerfile)
- [playground/backend_manager/README.md](playground/backend_manager/README.md)
- [playground/backend_manager/app/__init__.py](playground/backend_manager/app/__init__.py)
- [playground/backend_manager/app/auth/__init__.py](playground/backend_manager/app/auth/__init__.py)
- [playground/backend_manager/app/auth/jwt_handler.py](playground/backend_manager/app/auth/jwt_handler.py)
- [playground/backend_manager/app/auth/otp_service.py](playground/backend_manager/app/auth/otp_service.py)
- [playground/backend_manager/app/config.py](playground/backend_manager/app/config.py)
- [playground/backend_manager/app/main.py](playground/backend_manager/app/main.py)
- [playground/backend_manager/app/routers/__init__.py](playground/backend_manager/app/routers/__init__.py)
- [playground/backend_manager/app/routers/auth_router.py](playground/backend_manager/app/routers/auth_router.py)
- [playground/backend_manager/app/routers/session_router.py](playground/backend_manager/app/routers/session_router.py)
- [playground/backend_manager/app/schemas/auth_schema.py](playground/backend_manager/app/schemas/auth_schema.py)
- [playground/backend_manager/app/schemas/session_schema.py](playground/backend_manager/app/schemas/session_schema.py)
- [playground/backend_manager/app/services/bigquery_service.py](playground/backend_manager/app/services/bigquery_service.py)
- [playground/backend_manager/app/services/cloud_orchestrator_service.py](playground/backend_manager/app/services/cloud_orchestrator_service.py)
- [playground/backend_manager/app/services/docker_service.py](playground/backend_manager/app/services/docker_service.py)
- [playground/backend_manager/app/services/session_manager.py](playground/backend_manager/app/services/session_manager.py)

</details>



The Backend Manager Service is a FastAPI application responsible for orchestrating the lifecycle of Artemis sessions in a cloud environment. It handles user authentication, provisions and manages ephemeral Artemis container instances and Cuttlefish Android Virtual Devices (AVDs), and maintains a registry of active sessions.

## Architecture Overview

The Backend Manager is built with FastAPI and leverages several key services:
*   **Authentication**: Handles OTP-based authentication and JWT token generation/validation.
*   **Session Management**: Orchestrates the creation, heartbeat, and termination of Artemis sessions.
*   **Docker Service**: Interacts with the Docker daemon to start and stop Artemis session containers.
*   **Cloud Orchestrator Service**: Communicates with a cloud orchestrator to provision and manage Cuttlefish AVDs.
*   **BigQuery Service**: Persists session metadata for tracking and auditing.
*   **Session Reaper**: A background task that automatically cleans up expired or unresponsive sessions.

The service exposes a RESTful API for clients to interact with, primarily for session creation, retrieval, and termination.

```mermaid
graph TD
    subgraph "Client"
        C[Web UI / SDK]
    end

    subgraph "Backend Manager Service (FastAPI)"
        direction LR
        R["app.main:app (FastAPI)"]
        R -- "Includes" --> SR[app.routers.session_router]
        R -- "Includes" --> AR[app.routers.auth_router]
        R -- "Includes" --> HR[app.routers.health_router]

        SR -- "Uses" --> SM[app.services.session_manager.SessionManagerService]
        AR -- "Uses" --> OS[app.auth.otp_service.OTPService]
        AR -- "Uses" --> JH[app.auth.jwt_handler]

        SM -- "Orchestrates" --> DS[app.services.docker_service.DockerManagerService]
        SM -- "Orchestrates" --> COS[app.services.cloud_orchestrator_service.CloudOrchestratorService]
        SM -- "Registers" --> BQS[app.services.bigquery_service.BigQueryMappingService]
        SM -- "Monitors" --> SRpr[Session Reaper Task]

        JH -- "Generates/Validates" --> JWT[JWT Tokens]
        OS -- "Generates/Verifies" --> OTP[One-Time Passwords]
    end

    subgraph "External Services"
        D[Docker Daemon]
        CO[Cloud Orchestrator (Cuttlefish)]
        BQ[Google BigQuery]
    end

    C -- "API Requests" --> R
    R -- "Auth" --> AR
    R -- "Session Mgmt" --> SR

    SM -- "Docker Socket" --> D
    SM -- "HTTP API" --> CO
    SM -- "BigQuery API" --> BQ

    SRpr -- "Queries" --> BQS
    SRpr -- "Triggers" --> SM
```
**Diagram 1: Backend Manager Service High-Level Architecture**

Sources:
*   [playground/backend_manager/app/main.py:42-61]()
*   [playground/backend_manager/app/routers/session_router.py:24-25]()
*   [playground/backend_manager/app/services/session_manager.py:35-36]()
*   [playground/backend_manager/app/services/docker_service.py:32-33]()
*   [playground/backend_manager/app/services/cloud_orchestrator_service.py:32-33]()
*   [playground/backend_manager/app/services/bigquery_service.py:32-33]()
*   [playground/backend_manager/app/auth/otp_service.py:23-24]()
*   [playground/backend_manager/app/auth/jwt_handler.py:24-37]()

## OTP Authentication and JWT Handling

The Backend Manager uses a two-step authentication process: OTP generation/verification followed by JWT token issuance.

### OTP Service

The `OTPService` class [playground/backend_manager/app/auth/otp_service.py:23-24]() manages the generation and verification of One-Time Passwords.
*   `generate_otp(identifier: str)` [playground/backend_manager/app/auth/otp_service.py:32-52]() creates a 6-digit OTP and stores it in an in-memory dictionary (`_store`) along with its expiration time. For development, a mock OTP can be configured via `settings.DEV_MOCK_OTP` [playground/backend_manager/app/config.py:35]().
*   `verify_otp(identifier: str, code: str)` [playground/backend_manager/app/auth/otp_service.py:54-79]() checks if the provided code matches the stored OTP for the given identifier and if it's still valid. Upon successful verification, the OTP is consumed (removed from `_store`).

### JWT Handler

The `jwt_handler.py` module [playground/backend_manager/app/auth/jwt_handler.py]() provides functions for creating and decoding JSON Web Tokens.
*   `create_access_token(user_id: str, extra_claims: dict | None = None)` [playground/backend_manager/app/auth/jwt_handler.py:24-37]() generates a signed JWT using `settings.JWT_SECRET_KEY` [playground/backend_manager/app/config.py:29]() and `settings.JWT_ALGORITHM` [playground/backend_manager/app/config.py:30](). The token includes the `user_id` as the subject (`sub`) and an expiration time.
*   `decode_access_token(token: str)` [playground/backend_manager/app/auth/jwt_handler.py:40-51]() decodes and validates a JWT. It raises an `HTTPException` if the token is invalid or expired.
*   `get_current_user` [playground/backend_manager/app/auth/jwt_handler.py:53-70]() is a FastAPI dependency that extracts and verifies the JWT from the `Authorization` header, returning the `user_id`. This function is used to protect API endpoints.

### Authentication Flow

```mermaid
sequenceDiagram
    actor User
    participant Client
    participant AuthRouter as "Auth Router"
    participant OTPService as "OTP Service"
    participant JWTHandler as "JWT Handler"

    User->Client: Requests OTP (e.g., email)
    Client->AuthRouter: POST /api/v1/auth/request-otp {identifier}
    AuthRouter->OTPService: generate_otp(identifier)
    OTPService-->AuthRouter: OTP Code
    AuthRouter-->Client: OTPRequestResponse (message, identifier, expires_in)
    Client-->User: Displays message to check email/phone

    User->Client: Enters OTP Code
    Client->AuthRouter: POST /api/v1/auth/verify-otp {identifier, code}
    AuthRouter->OTPService: verify_otp(identifier, code)
    OTPService-->AuthRouter: True/False (verification result)
    alt OTP Valid
        AuthRouter->JWTHandler: create_access_token(identifier)
        JWTHandler-->AuthRouter: Access Token
        AuthRouter-->Client: TokenResponse (access_token, token_type, user_id, expires_in)
        Client->User: Stores Access Token
    else OTP Invalid
        AuthRouter-->Client: 401 Unauthorized
    end

    Client->AuthRouter: GET /api/v1/auth/me (with Authorization: Bearer <token>)
    AuthRouter->JWTHandler: get_current_user(credentials)
    JWTHandler-->AuthRouter: user_id
    AuthRouter-->Client: UserResponse (user_id, authenticated, roles)
```
**Diagram 2: OTP and JWT Authentication Flow**

Sources:
*   [playground/backend_manager/app/auth/otp_service.py]()
*   [playground/backend_manager/app/auth/jwt_handler.py]()
*   [playground/backend_manager/app/routers/auth_router.py]()

## Docker Socket Session Orchestration

The `DockerManagerService` [playground/backend_manager/app/services/docker_service.py:32-33]() is responsible for managing the lifecycle of Artemis session containers using the Docker socket.

*   **Initialization**: Upon instantiation, it attempts to connect to the Docker daemon via `settings.DOCKER_SOCKET_PATH` [playground/backend_manager/app/config.py:38]() and ensures a shared Docker network (`settings.DOCKER_NETWORK` [playground/backend_manager/app/config.py:40]()) exists [playground/backend_manager/app/services/docker_service.py:36-63](). If Docker is unavailable, it operates in a simulation mode.
*   **`start_artemis_container`**: This asynchronous method [playground/backend_manager/app/services/docker_service.py:64-155]() provisions a new Artemis container.
    *   It constructs a unique container name using `settings.ARTEMIS_CONTAINER_PREFIX` [playground/backend_manager/app/config.py:41]() and the `session_id`.
    *   It sets environment variables for the container, including `SESSION_ID`, `ADB_DEVICE_SERIAL` (linking to the Cuttlefish AVD), and forwards LLM API keys from the backend's environment [playground/backend_manager/app/services/docker_service.py:98-118]().
    *   The container is launched using `settings.ARTEMIS_IMAGE` [playground/backend_manager/app/config.py:39]() and connected to the shared Docker network.
    *   Crucially, it executes an `adb connect` command inside the newly launched container to establish a connection with the Cuttlefish AVD [playground/backend_manager/app/services/docker_service.py:139-145]().
*   **`stop_artemis_container`**: This method [playground/backend_manager/app/services/docker_service.py:157-175]() stops and removes an Artemis container given its `session_id`.

## Cloud Orchestrator / Cuttlefish AVD Integration

The `CloudOrchestratorService` [playground/backend_manager/app/services/cloud_orchestrator_service.py:32-33]() manages the Cuttlefish AVDs, which serve as the Android devices for Artemis sessions. It interacts with an external "Cloud Orchestrator" service (specified by `settings.CLOUD_ORCHESTRATOR_URL` [playground/backend_manager/app/config.py:47]()).

*   **`list_available_emulators`**: Queries the Cloud Orchestrator for all running Cuttlefish Virtual Devices (CVDs) that are not currently bound to an active Artemis session [playground/backend_manager/app/services/cloud_orchestrator_service.py:42-73]().
*   **`create_new_cuttlefish_emulator`**: Triggers the creation of a new CVD via the Cloud Orchestrator's API and polls its status until it's ready [playground/backend_manager/app/services/cloud_orchestrator_service.py:75-139](). It specifies VM configurations like CPU and memory.
*   **`create_cuttlefish_instance`**: This is the main entry point for provisioning a Cuttlefish instance for a session [playground/backend_manager/app/services/cloud_orchestrator_service.py:141-220]().
    1.  It first attempts to find an already running, unbound emulator from the available list.
    2.  If no suitable emulator is found, it provisions a new one.
    3.  It then extracts the ADB and WebRTC ports from the chosen/newly created CVD and binds it to the `session_id`.
    4.  The `CuttlefishInstanceInfo` dataclass [playground/backend_manager/app/services/cloud_orchestrator_service.py:24-29]() encapsulates the details of the provisioned AVD.
*   **`release_cuttlefish_instance`**: Unbinds a Cuttlefish instance from a session and optionally terminates it if it was dynamically created for that session [playground/backend_manager/app/services/cloud_orchestrator_service.py:199-220]().

## BigQuery Session Registry

The `BigQueryMappingService` [playground/backend_manager/app/services/bigquery_service.py:32-33]() is responsible for persisting session metadata.

*   **Initialization**: It attempts to connect to Google BigQuery using `settings.GCP_PROJECT_ID`, `settings.BQ_DATASET`, and `settings.BQ_TABLE` [playground/backend_manager/app/config.py:54-56](). If BigQuery is unavailable or `settings.USE_LOCAL_FALLBACK_DB` [playground/backend_manager/app/config.py:57]() is true, it falls back to an in-memory dictionary (`_local_cache`) [playground/backend_manager/app/services/bigquery_service.py:36-54]().
*   **Schema Management**: The `_ensure_dataset_and_table` method [playground/backend_manager/app/services/bigquery_service.py:56-94]() ensures that the necessary BigQuery dataset and a time-partitioned table with a predefined schema (matching `SessionRecord` [playground/backend_manager/app/schemas/session_schema.py:41-54]()) exist.
*   **`save_session`**: Upserts a `SessionRecord` [playground/backend_manager/app/schemas/session_schema.py:41-54]() into both the local cache and BigQuery [playground/backend_manager/app/services/bigquery_service.py:96-123]().
*   **`get_session`**: Retrieves a `SessionRecord` by `session_id` [playground/backend_manager/app/services/bigquery_service.py:125-127]().
*   **`list_user_sessions`**: Returns all active/valid sessions for a given `user_id` [playground/backend_manager/app/services/bigquery_service.py:129-134]().
*   **`list_all_active_sessions`**: Used by the session reaper to get all non-terminated sessions [playground/backend_manager/app/services/bigquery_service.py:136-142]().
*   **`update_status`**: Modifies the `status` and `error_message` of an existing session record [playground/backend_manager/app/services/bigquery_service.py:144-153]().

## Session Manager Service

The `SessionManagerService` [playground/backend_manager/app/services/session_manager.py:35-36]() is the core orchestrator for Artemis sessions. It coordinates the `DockerManagerService`, `CloudOrchestratorService`, and `BigQueryMappingService`.

*   **`create_session`**: This is the primary method for initiating a new session [playground/backend_manager/app/services/session_manager.py:78-134]().
    1.  Generates a unique `session_id` and initializes a `SessionRecord` [playground/backend_manager/app/schemas/session_schema.py:41-54]() with `PROVISIONING` status.
    2.  Calls `cloud_orchestrator_service.create_cuttlefish_instance` [playground/backend_manager/app/services/session_manager.py:101-104]() to get a Cuttlefish AVD.
    3.  Calls `docker_manager.start_artemis_container` [playground/backend_manager/app/services/session_manager.py:109-113]() to launch the Artemis container, passing the Cuttlefish AVD's host and ADB port.
    4.  Updates the `SessionRecord` with details from both services and sets its status to `ACTIVE`.
    5.  Saves the finalized `SessionRecord` to BigQuery.
    6.  Handles errors by setting the session status to `ERROR` and attempting to clean up partially provisioned resources.
*   **`get_session`**: Retrieves a session record, ensuring the requesting `user_id` owns the session [playground/backend_manager/app/services/session_manager.py:135-145]().
*   **`list_user_sessions`**: Lists sessions owned by a specific user [playground/backend_manager/app/services/session_manager.py:147-159]().
*   **`heartbeat`**: Updates the `last_heartbeat_at` and `expires_at` fields of a session, extending its lifespan [playground/backend_manager/app/services/session_manager.py:161-179]().
*   **`terminate_session`**: Initiates the shutdown process for a session [playground/backend_manager/app/services/session_manager.py:181-223]().
    1.  Sets the session status to `TERMINATING`.
    2.  Calls `docker_manager.stop_artemis_container` to stop the Artemis container.
    3.  Calls `cloud_orchestrator_service.release_cuttlefish_instance` to release/terminate the Cuttlefish AVD.
    4.  Sets the session status to `TERMINATED`.

### Session Reaper Watchdog

The `SessionManagerService` includes a background watchdog task (`_reaper_loop`) [playground/backend_manager/app/services/session_manager.py:48-77]() that periodically checks for expired or unresponsive sessions.

*   It runs indefinitely, sleeping for `settings.REAPER_CHECK_INTERVAL_SECONDS` [playground/backend_manager/app/config.py:61]() between checks.
*   It fetches all active sessions from `bigquery_service.list_all_active_sessions()` [playground/backend_manager/app/services/session_manager.py:54]().
*   For each session, it checks two conditions:
    *   If `s.expires_at` is in the past (TTL elapsed) [playground/backend_manager/app/services/session_manager.py:57-63]().
    *   If the time since `s.last_heartbeat_at` exceeds `settings.SESSION_HEARTBEAT_TIMEOUT_SECONDS` [playground/backend_manager/app/services/session_manager.py:64-72]().
*   If either condition is met, it calls `terminate_session` for that session, providing a reason.

```mermaid
graph TD
    subgraph "SessionManagerService"
        SM[SessionManagerService]
        SRL[_reaper_loop]
    end

    subgraph "BigQueryMappingService"
        BQS[BigQueryMappingService]
    end

    subgraph "DockerManagerService"
        DMS[DockerManagerService]
    end

    subgraph "CloudOrchestratorService"
        COS[CloudOrchestratorService]
    end

    SM -- "start_background_reaper()" --> SRL
    SRL -- "Periodically (REAPER_CHECK_INTERVAL_SECONDS)" --> SRL
    SRL -- "list_all_active_sessions()" --> BQS
    BQS --> SRL: List of SessionRecord

    SRL -- "For each expired/timed-out session" --> SM: terminate_session(session_id, reason)

    SM -- "update_status(TERMINATING)" --> BQS
    SM -- "stop_artemis_container(session_id)" --> DMS
    SM -- "release_cuttlefish_instance(session_id)" --> COS
    SM -- "update_status(TERMINATED)" --> BQS
```
**Diagram 3: Session Reaper Workflow**

Sources:
*   [playground/backend_manager/app/services/session_manager.py:39-77]()
*   [playground/backend_manager/app/config.py:60-61]()
*   [playground/backend_manager/app/services/session_manager.py:181-223]()

## Session Router and Schemas

The `session_router.py` module [playground/backend_manager/app/routers/session_router.py]() defines the API endpoints for session management. It uses FastAPI's `APIRouter` and Pydantic schemas for request/response validation.

### API Endpoints

*   `POST /api/v1/sessions/create` [playground/backend_manager/app/routers/session_router.py:28-41]()
    *   **Purpose**: Creates a new Artemis session.
    *   **Request**: `CreateSessionRequest` [playground/backend_manager/app/schemas/session_schema.py:29-39]() (specifies `device_preset`, `initial_task`, `ttl_minutes`).
    *   **Response**: `SessionResponse` [playground/backend_manager/app/schemas/session_schema.py:57-67]() (includes `session_id`, `status`, `artemis_api_url`, `cuttlefish_webrtc_url`, etc.).
    *   **Authentication**: Requires a valid JWT (via `get_current_user`).
*   `GET /api/v1/sessions` [playground/backend_manager/app/routers/session_router.py:44-48]()
    *   **Purpose**: Lists all active sessions for the authenticated user.
    *   **Response**: `list[SessionListItem]` [playground/backend_manager/app/schemas/session_schema.py:69-74]().
    *   **Authentication**: Requires a valid JWT.
*   `GET /api/v1/sessions/{session_id}` [playground/backend_manager/app/routers/session_router.py:50-63]()
    *   **Purpose**: Retrieves details for a specific session.
    *   **Response**: `SessionResponse`.
    *   **Authentication**: Requires a valid JWT and ownership of the session.
*   `POST /api/v1/sessions/{session_id}/heartbeat` [playground/backend_manager/app/routers/session_router.py:65-77]()
    *   **Purpose**: Extends the session's expiration time and reports client liveness.
    *   **Response**: `HeartbeatResponse` [playground/backend_manager/app/schemas/session_schema.py:77-82]().
    *   **Authentication**: Requires a valid JWT and ownership of the session.
*   `DELETE /api/v1/sessions/{session_id}` [playground/backend_manager/app/routers/session_router.py:79-94]()
    *   **Purpose**: Terminates a session and cleans up associated resources.
    *   **Response**: Success message.
    *   **Authentication**: Requires a valid JWT and ownership of the session.

### Session Schemas

The `session_schema.py` module [playground/backend_manager/app/schemas/session_schema.py]() defines the Pydantic models used for data validation and serialization:

*   `SessionStatus` [playground/backend_manager/app/schemas/session_schema.py:20-26](): An `Enum` representing the possible states of an Artemis session (e.g., `PROVISIONING`, `ACTIVE`, `TERMINATED`).
*   `CreateSessionRequest` [playground/backend_manager/app/schemas/session_schema.py:29-39](): Input model for creating a new session.
*   `SessionRecord` [playground/backend_manager/app/schemas/session_schema.py:41-54](): Internal model for storing comprehensive session metadata, including Docker container IDs, Cuttlefish instance details, and timestamps. This is used by the `BigQueryMappingService`.
*   `SessionResponse` [playground/backend_manager/app/schemas/session_schema.py:57-67](): Output model for detailed session information returned to clients, including URLs for Artemis API, WebRTC, and ADB.
*   `SessionListItem` [playground/backend_manager/app/schemas/session_schema.py:69-74](): A simplified output model for listing sessions.
*   `HeartbeatResponse` [playground/backend_manager/app/schemas/session_schema.py:77-82](): Response model for heartbeat requests.

Sources:
*   [playground/backend_manager/app/routers/session_router.py]()
*   [playground/backend_manager/app/schemas/session_schema.py]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [artemis/agents/operator/operator.json](artemis/agents/operator/operator.json)
- [artemis/agents/operator/operator.py](artemis/agents/operator/operator.py)
- [artemis/agents/operator/prompts.py](artemis/agents/operator/prompts.py)
- [artemis/config/agent.py](artemis/config/agent.py)
- [artemis/context.py](artemis/context.py)
- [artemis/controllers/platform_specific_commands_controller.py](artemis/controllers/platform_specific_commands_controller.py)
- [artemis/sdk/builders/agent_config_builder.py](artemis/sdk/builders/agent_config_builder.py)
- [artemis/sdk/builders/task_request_builder.py](artemis/sdk/builders/task_request_builder.py)
- [artemis/sdk/types/agent.py](artemis/sdk/types/agent.py)
- [artemis/sdk/types/task.py](artemis/sdk/types/task.py)
- [docs/assets/artemis-banner-cn.png](docs/assets/artemis-banner-cn.png)
- [docs/assets/artemis-banner-en.png](docs/assets/artemis-banner-en.png)
- [docs/assets/artemis-banner-raw.jpg](docs/assets/artemis-banner-raw.jpg)
- [docs/assets/artemis-banner.png](docs/assets/artemis-banner.png)
- [docs/assets/generate_banner.py](docs/assets/generate_banner.py)
- [tests/unit/agents/test_operator.py](tests/unit/agents/test_operator.py)
- [tests/unit/agents/test_operator_transcript.py](tests/unit/agents/test_operator_transcript.py)
- [tests/unit/test_unified_controller_video.py](tests/unit/test_unified_controller_video.py)
- [tests/unit/utils/test_task_tree.py](tests/unit/utils/test_task_tree.py)

</details>



This page provides technical definitions for domain-specific terms, architectural components, and code entities used throughout the Artemis codebase. It serves as a reference for onboarding engineers to understand the implementation and data flow of the autonomous mobile automation framework.

## Core Concepts & Terms

### Execution Profiles
Artemis operates using two primary execution strategies to balance speed and reasoning depth.

*   **Flash Mode**: A reactive, high-speed loop designed for rapid regression and simple task completion. It uses the `ReactiveRunner` and prioritizes low latency (3–5s per step) by decoupling heavy reasoning [README.md:39-39]().
*   **Pro Mode**: A long-horizon, multi-agent strategy powered by `GraphRunner` and LangGraph. It involves complex planning, validation, and self-healing cycles for tasks requiring deep reasoning or exploratory testing [README.md:40-41]().

### ArtemisContext
The central dependency-injection and state management object. It flows through the entire pipeline, carrying device metadata, LLM configurations, and execution setups [artemis/context.py:179-183]().
*   **DeviceContext**: A sub-object within `ArtemisContext` containing hardware-specific details like resolution, platform, and serial numbers [artemis/context.py:75-76]().

### Data Engine
 The persistence and telemetry layer. It manages a SQLite database (`data_engine.db`) to store sessions, steps, and traces [artemis/data_engine/engine.py:52-55]().
*   **Trace**: A granular record of an internal event, such as an LLM call, a tool execution, or a retry attempt [artemis/data_engine/models.py:35-37]().
*   **Step**: A logical unit of work in a session, typically corresponding to one UI interaction or one reasoning cycle [artemis/data_engine/models.py:34-36]().

### MCP (Model Context Protocol)
Artemis uses MCP in two distinct ways:
1.  **External MCP Server**: Located in `mcp_server/`, this allows AI IDEs (like Claude Code or Antigravity) to call Artemis tools like `mobile_run_task` [README.md:108-114]().
2.  **Internal Action Server**: Located in `artemis/mcp/`, this provides a standardized tool interface for agents to interact with the `UnifiedMobileController` [artemis/mcp/adb_server.py:87-90]().

---

## Architectural Data Flow

The following diagram illustrates how natural language tasks are transformed into code executions across the major subsystems.

### System Entity Mapping: Natural Language to Code
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["'Open Spotify and play Jazz'"]
        Goal["User Goal (Natural Language)"]
    end

    subgraph "Code Entity Space (Artemis Core)"
        Runner["Pipeline.run()"]
        Ctx["ArtemisContext"]
        Graph["LangGraph (Pro Mode)"]
        Flash["ReactiveRunner (Flash Mode)"]
    end

    subgraph "Device Interaction Space"
        Controller["UnifiedMobileController"]
        Driver["AndroidAdbDriver"]
        ADB["adb_server.py (MCP Server)"]
    end

    Task -->|artemis run| Runner
    Runner -->|Initialize| Ctx
    Runner -->|Profile: Pro| Graph
    Runner -->|Profile: Flash| Flash
    Graph -->|Tool Call| ADB
    Flash -->|Tool Call| ADB
    ADB -->|Execute| Controller
    Controller -->|Raw ADB| Driver
```
**Sources**: [README.md:39-41](), [artemis/mcp/adb_server.py:87-90](), [artemis/controllers/unified_controller.py:167-170]().

---

## Component Glossary

| Term | Implementation Class / File | Description |
| :--- | :--- | :--- |
| **Actuator** | `Actuator` [artemis/mcp/action_server.py]() | Base class for executing physical actions on a device. |
| **AdbActuator** | `AdbActuator` [artemis/mcp/actuators/adb.py]() | Concrete implementation for Android devices using ADB. |
| **AgentConfig** | `AgentConfig` [artemis/sdk/types/agent.py:96-106]() | Configuration object for an Artemis agent, including profiles, device targeting, and server settings. |
| **AgentConfigBuilder** | `AgentConfigBuilder` [artemis/sdk/builders/agent_config_builder.py:43-43]() | Provides a fluent interface for constructing `AgentConfig` objects. |
| **AgentProfile** | `AgentProfile` [artemis/sdk/types/task.py:100-100]() | Defines a specific agent configuration, including its LLM and tool settings. |
| **DataEngine** | `DataEngine` [artemis/data_engine/engine.py:52-55]() | Manages SQLite storage and real-time IPC event streaming. |
| **DeviceExecutionLock** | `DeviceExecutionLock` [artemis/runtime/device_lock.py:25-26]() | A filesystem-based mutex to prevent concurrent tasks on the same physical device. |
| **DevicePool** | `DevicePool` [artemis/runtime/device_pool.py:62-65]() | Discovers connected devices via `adb devices -l` and tracks their busy/idle status. |
| **ExecutionSetup** | `ExecutionSetup` [artemis/context.py:98-98]() | Configuration for a specific task execution, including tracing, video recording, and checker settings. |
| **IPC Socket** | `_connect_ipc_locked` [artemis/data_engine/engine.py:116-118]() | A TCP bridge (`127.0.0.1:PORT`) used to stream live logs and UI frames to the Admin Console. |
| **ModelRouter** | `ModelRouter` [artemis/llm/router.py:49-51]() | Routes LLM requests to specific providers (Google, OpenAI, Anthropic) based on role. |
| **OperatorNode** | `OperatorNode` [artemis/agents/operator/operator.py:106-106]() | The core agent node responsible for screen perception, action selection, and prompt building in Pro mode. |
| **Safety Net** | `SafetyNetNode` [artemis/agents/operator/operator.py]() | A validation layer that checks for system dialogs or unexpected popups before actions. |
| **UIAutomatorClient** | `UIAutomatorClient` [artemis/clients/ui_automator_client.py:39-40]() | Wrapper for `uiautomator2` to dump XML hierarchies and capture screenshots. |
| **UnifiedController** | `UnifiedMobileController` [artemis/controllers/unified_controller.py:167-170]() | High-level API for screen interactions, abstracting away raw ADB commands. |
| **VideoAnalyzerConfig** | `VideoAnalyzerConfig` [artemis/config/agent.py:36-36]() | Configuration settings for video recording and analysis features. |

---

## Data Engine Persistence Model

The `DataEngine` ensures that every agent decision is traceable. It uses `StorageManager` to interact with the database.

### Data Engine Schema & Relationships
```mermaid
erDiagram
    SESSION ||--o{ STEP : contains
    STEP ||--o{ TRACE : records
    SESSION {
        uuid session_id
        string initial_goal
        timestamp start_time
    }
    STEP {
        uuid step_id
        uuid session_id
        string state_summary
        int step_number
    }
    TRACE {
        uuid trace_id
        uuid step_id
        string type
        json payload
        string status
    }
    IMAGE_RECORD ||--o{ TRACE : referenced_by
    IMAGE_RECORD {
        string image_name
        json ocr_result
        json ui_tree
    }
```
**Sources**: [artemis/data_engine/models.py:29-37](), [artemis/data_engine/engine.py:67-72](), [artemis/data_engine/storage.py:168-175]().

---

## Telemetry & IPC
*   **IPC Port**: Artemis reads the active IPC port from a temporary file (typically `.artemis_ipc_port`) to establish a connection between the background worker and the FastAPI server [artemis/data_engine/engine.py:94-100]().
*   **RobustChatModelWrapper**: A wrapper around LangChain's `BaseChatModel` that implements exponential backoff and `PAUSE_FILE` awareness [artemis/services/llm.py:37-46]().
*   **PAUSE_FILE**: A sentinel file used to signal the LLM service to halt execution, allowing for human-in-the-loop intervention or resource management [artemis/services/llm.py:38-40]().

**Sources**: [artemis/data_engine/engine.py:94-114](), [artemis/services/llm.py:109-132](), [artemis/config/paths.py:28-30]().