# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [compat/pyproject.toml](compat/pyproject.toml)
- [docs/docs.json](docs/docs.json)
- [docs/overview.mdx](docs/overview.mdx)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



Mobilerun is a technical framework designed to bridge the gap between Large Language Models (LLMs) and mobile operating systems. It enables developers to control Android and iOS devices using natural language by translating high-level intent into precise UI interactions [README.md:41-45]().

The project serves as both a command-line utility for quick automation and a Python SDK for building complex, agentic mobile workflows [pyproject.toml:84-85](), [README.md:47-48]().

### Core Goals
*   **Natural Language Control**: Execute tasks like "open settings and turn on dark mode" without writing platform-specific UI scripts [README.md:75-76]().
*   **Cross-Platform Abstraction**: Provide a unified interface for interacting with both Android (via ADB) and iOS devices [README.md:44](), [pyproject.toml:156-163]().
*   **Intelligent Planning**: Use LLM agents to handle multi-step reasoning, error recovery, and visual state analysis [README.md:46-49]().
*   **Extensibility**: Allow developers to add custom tools, app-specific context (App Cards), and structured output models [docs/overview.mdx:21-38]().

---

### System Architecture

The framework is built on a hierarchical agent system powered by `llama-index` workflows [pyproject.toml:8-16](). It decouples the reasoning logic from the physical device execution, allowing for flexible driver implementations.

#### Conceptual Bridge: Natural Language to Code Entities
This diagram illustrates how a user's natural language request flows through the core Python classes to interact with hardware.

**Request Flow: User Intent to Device Action**
```mermaid
graph TD
    User["User Intent (Natural Language)"] --> MA["MobileAgent (DroidAgent)"]
    MA --> State["MobileAgentState"]
    MA --> Workflow["llama-index Workflow"]
    
    subgraph "Reasoning Space"
        Workflow --> Manager["ManagerAgent"]
        Manager --> Executor["ExecutorAgent"]
        Workflow --> Fast["FastAgent"]
    end
    
    subgraph "Execution Space"
        Executor --> TR["ToolRegistry"]
        Fast --> TR
        TR --> Driver["DeviceDriver (Base)"]
    end
    
    subgraph "Hardware Space"
        Driver --> Android["AndroidDriver (ADB)"]
        Driver --> iOS["IOSDriver (HTTP)"]
    end
```
**Sources:** [pyproject.toml:8-16](), [pyproject.toml:142-145](), [pyproject.toml:151-163]()

---

### Supported Platforms & Providers

Mobilerun abstracts the underlying communication protocols (ADB for Android, REST for iOS) into a common set of tools [pyproject.toml:156-163]().

| Feature | Android | iOS |
| :--- | :--- | :--- |
| **Driver Class** | `AndroidDriver` | `IOSDriver` |
| **Connection** | ADB / Portal Client | HTTP REST |
| **State Provider** | Accessibility Tree / Screenshot | Screenshot Only (Current) |
| **Tool Set** | `AdbTools` | `IOSTools` |

**Sources:** [pyproject.toml:156-163](), [README.md:44]()

#### LLM Providers
The framework supports a wide array of LLM backends through the `llama-index` integration [pyproject.toml:20-24]():
*   **OpenAI**: GPT-4o and compatible models.
*   **Anthropic**: Claude 3.5 Sonnet (optimized for XML tool use).
*   **Google**: Gemini (supports native OAuth login).
*   **Local/Other**: Ollama, DeepSeek, and OpenRouter.

---

### Key Architectural Concepts

Mobilerun operates using a "Sense-Plan-Act" loop encapsulated in the `MobileAgent` class [pyproject.toml:142-145]().

**Entity Mapping: Architecture to Code**
```mermaid
graph LR
    subgraph "Logic & State"
        A["MobileAgent"] --- B["MobileAgentState"]
        B --- C["UIState"]
    end

    subgraph "Registry & Actions"
        D["ToolRegistry"] --- E["Tools (Base)"]
        E --- F["ActionContext"]
    end

    subgraph "External Integration"
        G["AppCardProvider"] --- H["CredentialManager"]
    end

    A --> D
    E --> B
```
**Sources:** [pyproject.toml:142-153](), [docs/docs.json:42-46](), [docs/docs.json:63-67]()

*   **MobileAgent**: The main entry point that manages the `llama-index` workflow lifecycle [pyproject.toml:142-145]().
*   **UIState**: A data model representing the current screen, including coordinates and accessibility nodes [docs/docs.json:64]().
*   **App Cards**: Metadata providers that give the agent specific context about a particular application's UI quirks or deep links [docs/overview.mdx:32-34]().
*   **Credential Manager**: Securely handles API keys and secrets required for device apps or LLM providers [docs/overview.mdx:29-31]().

---

### Further Reading

To continue setting up or understanding the project's evolution, refer to the following pages:

*   **[Getting Started](#1.1)**: Step-by-step guide for installation, the `mobilerun configure` wizard, and running your first task [README.md:52-78]().
*   **[Project History and Compatibility (droidrun → mobilerun)](#1.2)**: Details on the transition from `droidrun` to `mobilerun`, including the compatibility shim and migration paths [compat/pyproject.toml:1-6]().

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/guides/overview.mdx](docs/guides/overview.mdx)
- [docs/quickstart.mdx](docs/quickstart.mdx)
- [mobilerun/config_manager/loader.py](mobilerun/config_manager/loader.py)

</details>



This guide provides a step-by-step walkthrough for installing `mobilerun`, configuring the environment, and executing your first mobile automation task. `mobilerun` is a framework designed to control Android and iOS devices using natural language via LLM agents [README.md:41-45]().

## Prerequisites

Before installation, ensure your environment meets the following requirements:

*   **Python Version**: Python 3.11, 3.12, or 3.13 is required [README.md:54](), [.python-version:1](). Python 3.14 is currently not supported [README.md:54]().
*   **ADB**: [Android Debug Bridge (adb)](https://developer.android.com/studio/releases/platform-tools) must be installed and available in your system PATH [docs/quickstart.mdx:22]().
*   **Device Configuration**: 
    *   **Android**: Developer options and USB debugging must be enabled [docs/quickstart.mdx:24-25]().
    *   **Connectivity**: Device should be connected via USB or accessible over the network for wireless debugging [docs/quickstart.mdx:26]().

**Sources:** [README.md:54](), [docs/quickstart.mdx:19-27](), [.python-version:1]()

---

## Installation

`mobilerun` is distributed via PyPI. It is recommended to use `uv` for faster dependency resolution, though `pip` is also supported.

### Standard Installation
```bash
# Using uv (Recommended)
uv tool install mobilerun

# Using pip
pip install mobilerun
```
[docs/quickstart.mdx:44-52](), [README.md:57]()

### Dependency Groups
While most LLM providers (OpenAI, Google Gemini, DeepSeek, etc.) are supported by default, some require additional dependencies:

| Group | Command | Purpose |
| :--- | :--- | :--- |
| `anthropic` | `pip install "mobilerun[anthropic]"` | Adds support for Anthropic Claude models [docs/quickstart.mdx:55]() |
| `dev` | `pip install -e ".[dev]"` | Installs tools for development, including `bandit` and `safety` [CONTRIBUTING.md:25]() |

**Sources:** [README.md:57](), [docs/quickstart.mdx:44-57](), [CONTRIBUTING.md:25]()

---

## Device Setup: The Portal APK

The `Portal` app is a critical component that acts as a bridge between the `mobilerun` CLI and the mobile device. It provides the accessibility services required to extract the UI accessibility tree and perform actions like tapping or swiping [docs/quickstart.mdx:60]().

To install the portal, run:
```bash
mobilerun setup
```
This command performs the following sequence:
1.  **Download**: Fetches the latest Portal APK [docs/quickstart.mdx:67]().
2.  **Install**: Deploys the APK to the connected device via ADB [docs/quickstart.mdx:68]().
3.  **Enable**: Configures the accessibility service on the device [docs/quickstart.mdx:69]().

Verify the connection by running `mobilerun ping`. A successful connection returns: `Portal is installed and accessible` [docs/quickstart.mdx:76-82]().

**Sources:** [docs/quickstart.mdx:58-82]()

---

## Configuration Wizard

`mobilerun` uses a configuration-driven architecture managed by `ConfigLoader` [mobilerun/config_manager/loader.py:22](). The configuration is stored in `config.yaml` within the user's config directory (e.g., `~/.config/droidrun/config.yaml`) [mobilerun/config_manager/loader.py:25-34]().

### Interactive Configuration
Run the wizard to set up your LLM provider and credentials:
```bash
mobilerun configure
```
This interactive session allows you to:
*   Select a provider (OpenAI, Anthropic, Gemini, etc.) [README.md:71]().
*   Choose an authentication method (API Key or OAuth) [docs/quickstart.mdx:86]().
*   Select the specific model to use [README.md:71]().

### Environment Variables
Alternatively, you can skip the wizard by exporting API keys directly:
```bash
export GOOGLE_API_KEY=your_key
export OPENAI_API_KEY=your_key
export ANTHROPIC_API_KEY=your_key
```
[docs/quickstart.mdx:95-103]()

**Sources:** [README.md:67-71](), [docs/quickstart.mdx:84-103](), [mobilerun/config_manager/loader.py:22-34]()

---

## Running Your First Task

Once configured, you can execute tasks via the CLI or Python API.

### CLI Execution
The `run` command interprets natural language instructions into device actions.

```bash
# Simple task
mobilerun run "Open settings and turn on dark mode"

# Task with specific model and vision enabled
mobilerun run "What app is currently open?" --vision --provider OpenAI --model gpt-4o
```
[README.md:75](), [docs/quickstart.mdx:114-117]()

### Execution Modes
| Flag | Mode | Description |
| :--- | :--- | :--- |
| (Default) | **Fast Mode** | Direct execution via `FastAgent` for simple tasks [docs/quickstart.mdx:110-111](). |
| `--vision` | **Vision Mode** | Includes screenshots in the prompt for visual understanding [docs/quickstart.mdx:117](). |
| `--reasoning` | **Reasoning Mode** | Uses a `Manager`-`Executor` workflow for complex multi-step tasks [docs/quickstart.mdx:120](). |

### Implementation Flow: CLI to Code
The following diagram illustrates how a CLI command triggers the underlying `MobileAgent` workflow.

**Diagram: CLI to MobileAgent Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space (User)"
        A["User Input: 'Open Settings'"]
    end

    subgraph "Code Entity Space (mobilerun)"
        B["CLI: mobilerun run"] -- "Instantiates" --> C["MobileConfig"]
        C -- "Passed to" --> D["MobileAgent"]
        D -- "Calls" --> E["MobileAgent.run()"]
        E -- "Initializes" --> F["MobileAgentState"]
        F -- "Dispatches to" --> G["FastAgent or ReasoningAgents"]
    end

    A --> B
```
**Sources:** [docs/quickstart.mdx:105-121](), [docs/quickstart.mdx:135-151](), [README.md:75]()

---

## Python API Usage

For integration into existing scripts, use the `MobileAgent` class [docs/quickstart.mdx:145]().

```python
import asyncio
from mobilerun import MobileAgent, MobileConfig

async def main():
    # Load configuration from default paths
    config = MobileConfig()

    # Initialize the agent with a goal
    agent = MobileAgent(
        goal="Open Settings and check battery level",
        config=config,
    )

    # Execute the workflow
    result = await agent.run()
    print(f"Success: {result.success}")

if __name__ == "__main__":
    asyncio.run(main())
```
[docs/quickstart.mdx:135-160]()

### Configuration Data Flow
The `ConfigLoader` handles the resolution of configuration settings from multiple sources.

**Diagram: ConfigLoader Resolution Order**
```mermaid
graph TD
    subgraph "Config Resolution Logic"
        START["ConfigLoader.load()"] --> OPT1["Explicit config_path"]
        OPT1 -- "Not Provided" --> OPT2["MOBILERUN_CONFIG Env Var"]
        OPT2 -- "Not Found" --> OPT3["User Config Directory"]
        OPT3 -- "Does not exist" --> OPT4["_init_user_config() (Defaults)"]
    end

    subgraph "Entity Space"
        DIR["platformdirs.user_config_dir"]
        FILE["config.yaml"]
        OBJ["MobileConfig Object"]
    end

    OPT3 --> DIR
    DIR --> FILE
    OPT4 --> OBJ
    OPT1 --> OBJ
```
**Sources:** [mobilerun/config_manager/loader.py:37-64](), [mobilerun/config_manager/loader.py:88-92]()

---

# Page: Project History and Compatibility (droidrun → mobilerun)

# Project History and Compatibility (droidrun → mobilerun)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bounty.yml](.github/workflows/bounty.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [compat/droidrun/__init__.py](compat/droidrun/__init__.py)
- [compat/droidrun/__main__.py](compat/droidrun/__main__.py)
- [compat/droidrun/cli_shim.py](compat/droidrun/cli_shim.py)
- [compat/droidrun/macro/__init__.py](compat/droidrun/macro/__init__.py)
- [compat/droidrun/macro/__main__.py](compat/droidrun/macro/__main__.py)
- [compat/pyproject.toml](compat/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page documents the transition of the project from its original name, `droidrun`, to `mobilerun`. It details the technical implementation of the compatibility layer, the migration path for existing users, and the mechanisms used to maintain backward compatibility for both CLI and Python API usage.

## Rebranding Overview

The project was renamed to **mobilerun** to better reflect its expanding support beyond Android (Droid) to include iOS and vision-based remote control. The transition involves a separate compatibility package (`droidrun`) that acts as a shim for the core `mobilerun` library.

### Key Changes
*   **Package Name**: `droidrun` → `mobilerun` [pyproject.toml:2-2]()
*   **CLI Command**: `droidrun` → `mobilerun` [pyproject.toml:85]()
*   **Repository**: `github.com/droidrun/mobilerun` [pyproject.toml:51]()

**Sources:** [pyproject.toml:1-85](), [compat/pyproject.toml:1-6]()

---

## The Compatibility Shim (`droidrun` package)

To prevent breaking existing workflows, a dedicated `droidrun` package is maintained. This package does not contain the project logic; instead, it defines `mobilerun` as its primary dependency [compat/pyproject.toml:6]().

### Module Aliasing Logic
The shim uses a **PEP 451 meta-path finder** to lazily alias `droidrun.*` imports to `mobilerun.*` at runtime. This ensures that class identities are preserved (e.g., `droidrun.agent.MobileAgent` is the exact same object as `mobilerun.agent.MobileAgent`).

#### Implementation Detail: `_DroidrunAliasFinder`
The `_DroidrunAliasFinder` class is inserted at the front of `sys.meta_path` [compat/droidrun/__init__.py:124](). When an import starting with `droidrun.` is requested, the finder:
1.  Excludes physical files belonging to the shim itself (like `cli_shim`) [compat/droidrun/__init__.py:86]().
2.  Calculates the corresponding `mobilerun` module name [compat/droidrun/__init__.py:89]().
3.  Uses `importlib.util.find_spec` to locate the real module [compat/droidrun/__init__.py:92]().
4.  Returns a `ModuleSpec` with a custom `_DroidrunAliasLoader` [compat/droidrun/__init__.py:107-112]().

#### Implementation Detail: `_DroidrunAliasLoader`
The loader ensures that the real module is imported and then explicitly injected into `sys.modules` under the legacy name [compat/droidrun/__init__.py:52]().

### Import Flow Diagram
This diagram illustrates how the `_DroidrunAliasFinder` intercepts a legacy import and maps it to the new codebase.

**Legacy Import Resolution**
```mermaid
sequenceDiagram
    participant User as "Python Script"
    participant Sys as "sys.meta_path"
    participant Finder as "_DroidrunAliasFinder"
    participant Loader as "_DroidrunAliasLoader"
    participant Real as "mobilerun.agent.droid.droid_agent"

    User->>Sys: "import droidrun.agent.droid.droid_agent"
    Sys->>Finder: find_spec("droidrun.agent...")
    Finder->>Finder: Map to "mobilerun.agent..."
    Finder-->>Sys: Return alias_spec
    Sys->>Loader: create_module(spec)
    Loader->>Real: importlib.import_module()
    Real-->>Loader: Module Object
    Loader->>Loader: sys.modules["droidrun.agent..."] = RealModule
    Loader-->>User: Return RealModule
```
**Sources:** [compat/droidrun/__init__.py:41-124]()

---

## CLI Compatibility

The `droidrun` CLI command is preserved as an alias to the `mobilerun` CLI.

### CLI Shim Behavior
When a user executes the legacy `droidrun` command, the `main` function in `compat/droidrun/cli_shim.py` is triggered:
1.  It prints a deprecation warning to `stderr` using ANSI yellow highlighting [compat/droidrun/cli_shim.py:7-11]().
2.  It imports the modern CLI entry point from `mobilerun.cli.main` [compat/droidrun/cli_shim.py:12]().
3.  It executes the command with the original arguments [compat/droidrun/cli_shim.py:14]().

### CLI Entry Points
| Legacy Command | Modern Command | Implementation |
| :--- | :--- | :--- |
| `droidrun` | `mobilerun` | `droidrun.cli_shim:main` [compat/pyproject.toml:15]() |
| `python -m droidrun` | `python -m mobilerun` | `compat/droidrun/__main__.py` [compat/droidrun/__main__.py:9]() |
| `python -m droidrun.macro` | `python -m mobilerun.macro` | `compat/droidrun/macro/__main__.py` [compat/droidrun/macro/__main__.py:9]() |

**Sources:** [compat/droidrun/cli_shim.py:1-15](), [compat/droidrun/__main__.py:1-12](), [compat/droidrun/macro/__main__.py:1-12]()

---

## Migration Guide for Users

Existing users of `droidrun` should migrate to `mobilerun` to ensure compatibility with future releases, as the shim is intended to be temporary [compat/droidrun/__init__.py:17-18]().

### 1. Update Installation
Replace the old package with the new one. The new package includes all dependencies previously found in `droidrun`.
```bash
pip uninstall droidrun
pip install mobilerun
```

### 2. Update Code Imports
Update Python scripts to reference the new namespace.
```python
# OLD
from droidrun.agent.droid.droid_agent import MobileAgent

# NEW
from mobilerun.agent.droid.droid_agent import MobileAgent
```

### 3. Update Scripts and Automation
Update any shell scripts or CI/CD pipelines using the CLI.
```bash
# OLD
droidrun run "Open Settings"

# NEW
mobilerun run "Open Settings"
```

### 4. Optional Dependencies
If you were using optional extras (like Anthropic support), update those as well [compat/pyproject.toml:8-12]():
```bash
pip install "mobilerun[anthropic]"
```

**Sources:** [compat/pyproject.toml:1-12](), [compat/droidrun/__init__.py:15-21]()

---

## Release Synchronization

The project maintains version parity between the `mobilerun` core and the `droidrun` shim. This is enforced via GitHub Actions during the release process.

### Version Alignment Check
The `version-check` job in the publish workflow verifies that:
1.  The Git tag matches the version in the root `pyproject.toml` [.github/workflows/publish.yml:17-20]().
2.  The root version matches the version in `compat/pyproject.toml` [.github/workflows/publish.yml:21-24]().
3.  The `droidrun` shim explicitly pins the exact version of `mobilerun` as a dependency [.github/workflows/publish.yml:25-28]().

### Automated Publishing
The workflow builds both packages simultaneously and publishes them to PyPI [.github/workflows/publish.yml:47-56]().

**Sources:** [.github/workflows/publish.yml:5-30](), [.github/workflows/publish.yml:47-56]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/architecture.mdx](docs/concepts/architecture.mdx)
- [docs/concepts/events-and-workflows.mdx](docs/concepts/events-and-workflows.mdx)
- [docs/concepts/shared-state.mdx](docs/concepts/shared-state.mdx)
- [mobilerun/__init__.py](mobilerun/__init__.py)
- [mobilerun/agent/droid/__init__.py](mobilerun/agent/droid/__init__.py)
- [mobilerun/agent/droid/droid_agent.py](mobilerun/agent/droid/droid_agent.py)
- [mobilerun/agent/droid/state.py](mobilerun/agent/droid/state.py)
- [mobilerun/agent/providers/setup_service.py](mobilerun/agent/providers/setup_service.py)
- [mobilerun/agent/utils/llm_loader.py](mobilerun/agent/utils/llm_loader.py)
- [mobilerun/cli/tui/__init__.py](mobilerun/cli/tui/__init__.py)

</details>



Mobilerun employs a **multi-agent architecture** designed to bridge the gap between high-level natural language goals and low-level mobile device interactions. The system is built on an event-driven workflow engine that coordinates specialized agents for planning, execution, and direct tool manipulation.

## System Overview

The core of the system is the `MobileAgent` (defined as `DroidAgent` in the codebase), which acts as the central orchestrator [mobilerun/agent/droid/droid_agent.py:123-130](). It leverages the `llama-index` workflow engine to manage state transitions and event streaming [mobilerun/agent/droid/droid_agent.py:17-21]().

### Execution Modes
Mobilerun operates in two distinct modes depending on task complexity:

| Mode | Agent | Logic | Use Case |
| :--- | :--- | :--- | :--- |
| **Reasoning** | `ManagerAgent` + `ExecutorAgent` | A dual-agent loop where one plans and the other acts. | Complex, multi-step tasks requiring strategy. |
| **Direct** | `FastAgent` | A single-agent ReAct loop using XML tool-calling. | Simple, atomic actions or fast execution. |

Sources: [mobilerun/agent/droid/droid_agent.py:5-8](), [docs/concepts/architecture.mdx:16-31]()

## Architectural Component Mapping

The following diagram maps high-level system concepts to their specific implementations and file entities within the `mobilerun` codebase.

### Natural Language to Code Entity Space
This diagram shows how a user's goal is transformed through the architectural layers into code-level events and classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Goal["User Goal (str)"]
    end

    subgraph "Orchestration Layer (mobilerun/agent/droid/)"
        MobileAgent["MobileAgent Class"]
        State["MobileAgentState (Shared State)"]
    end

    subgraph "Execution Modes (Code Entity Space)"
        subgraph "Reasoning Mode (reasoning=True)"
            Manager["ManagerAgent (Planner)"]
            Executor["ExecutorAgent (Actor)"]
            ManagerInputEvent["ManagerInputEvent"]
            ExecutorInputEvent["ExecutorInputEvent"]
        end

        subgraph "Direct Mode (reasoning=False)"
            FastAgent["FastAgent (ReAct)"]
            FastAgentExecuteEvent["FastAgentExecuteEvent"]
        end
    end

    subgraph "Hardware Abstraction"
        Driver["DeviceDriver (Android/iOS)"]
        Registry["ToolRegistry"]
    end

    Goal --> MobileAgent
    MobileAgent --> State
    
    %% Reasoning Path
    MobileAgent -.->|emits| ManagerInputEvent
    ManagerInputEvent --> Manager
    Manager -->|emits| ExecutorInputEvent
    ExecutorInputEvent --> Executor
    
    %% Direct Path
    MobileAgent -.->|emits| FastAgentExecuteEvent
    FastAgentExecuteEvent --> FastAgent
    
    %% Common
    Executor --> Registry
    FastAgent --> Registry
    Registry --> Driver
```
Sources: [mobilerun/agent/droid/droid_agent.py:23-43](), [mobilerun/agent/droid/state.py:18-21](), [docs/concepts/architecture.mdx:10-14]()

## Shared State (`MobileAgentState`)

Coordination between agents is handled through a shared, reactive state object called `MobileAgentState` [mobilerun/agent/droid/state.py:18-63](). Instead of passing complex message payloads between steps, agents read from and update this central Pydantic model.

**Key State Responsibilities:**
*   **Device Context:** Stores the current `a11y_tree`, `screenshot`, and package information [mobilerun/agent/droid/state.py:32-42]().
*   **Planning & Memory:** Tracks the current `plan`, `current_subgoal`, and an append-only `manager_memory` [mobilerun/agent/droid/state.py:65-88]().
*   **Action History:** Maintains a log of `action_history` and `action_outcomes` to prevent repetitive failures [mobilerun/agent/droid/state.py:74-82]().
*   **External Injection:** Manages a queue of `pending_user_messages` for mid-run human intervention [mobilerun/agent/droid/state.py:107-110]().

For details, see [MobileAgent Workflow](#2.1) and [MobileAgent Workflow](#2.1).

Sources: [mobilerun/agent/droid/state.py:1-164](), [docs/concepts/shared-state.mdx:6-17]()

## Subsystem Connectivity

The system connects LLM intelligence to physical hardware through a tiered tool and driver system.

```mermaid
graph LR
    subgraph "Intelligence (LLM Space)"
        LLM["load_llm() / LLMProfile"]
        Prompt["PromptResolver / Jinja2"]
    end

    subgraph "Logic (Workflow Space)"
        Workflow["MobileAgent (Workflow)"]
        Events["Event Streaming (handler.stream_events)"]
    end

    subgraph "Action (Hardware Space)"
        Tools["ToolRegistry (click, type, etc.)"]
        Portal["PortalClient (ADB/TCP)"]
        Hardware["Android/iOS Device"]
    end

    LLM --> Workflow
    Prompt --> Workflow
    Workflow --> Events
    Workflow --> Tools
    Tools --> Portal
    Portal --> Hardware
```
Sources: [mobilerun/agent/utils/llm_loader.py:111-138](), [mobilerun/agent/utils/prompt_resolver.py:1-20](), [mobilerun/portal/__init__.py:1-10](), [docs/concepts/events-and-workflows.mdx:8-11]()

### Core Subsystems

*   **[MobileAgent Workflow](#2.1)**: The `llama-index` based engine that manages the lifecycle of a task from `start_handler` to `finalize`.
*   **[Manager and Executor Agents (Reasoning Mode)](#2.2)**: The high-level reasoning architecture that separates strategic planning from tactical UI interaction.
*   **[FastAgent (Direct Execution Mode)](#2.3)**: A high-performance ReAct loop that uses XML-tagged tool calls for low-latency execution.
*   **[Tool Registry and Action System](#2.4)**: The bridge between LLM text output and driver-level execution, handling coordinate scaling and element resolution.

Sources: [mobilerun/agent/droid/droid_agent.py:1-8](), [docs/concepts/architecture.mdx:32-67]()

---

# Page: MobileAgent Workflow

# MobileAgent Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/architecture.mdx](docs/concepts/architecture.mdx)
- [docs/concepts/events-and-workflows.mdx](docs/concepts/events-and-workflows.mdx)
- [docs/concepts/prompts.mdx](docs/concepts/prompts.mdx)
- [docs/concepts/shared-state.mdx](docs/concepts/shared-state.mdx)
- [docs/features/credentials.mdx](docs/features/credentials.mdx)
- [docs/features/custom-variables.mdx](docs/features/custom-variables.mdx)
- [docs/features/structured-output.mdx](docs/features/structured-output.mdx)
- [docs/sdk/droid-agent.mdx](docs/sdk/droid-agent.mdx)
- [mobilerun/agent/droid/droid_agent.py](mobilerun/agent/droid/droid_agent.py)

</details>



The `MobileAgent` (also known as `DroidAgent`) class serves as the primary entry point and orchestrator for the `mobilerun` system [mobilerun/agent/droid/droid_agent.py:123-130](). It coordinates between specialized agents to achieve user goals on mobile devices by leveraging the **llama-index Workflow** engine [mobilerun/agent/droid/droid_agent.py:17-17]().

## Core Architecture

`MobileAgent` is an event-driven state machine that routes execution between different agents based on the configured **Reasoning Mode**.

| Mode | Class | Role | Best For |
| :--- | :--- | :--- | :--- |
| **Direct** (`reasoning=False`) | `FastAgent` | Immediate XML tool-calling | Simple, single-step tasks [docs/concepts/architecture.mdx:25-30]() |
| **Reasoning** (`reasoning=True`) | `ManagerAgent` & `ExecutorAgent` | Planning + Action loop | Complex, multi-step tasks [docs/concepts/architecture.mdx:18-23]() |

### System Data Flow
The following diagram illustrates how the `MobileAgent` orchestrates the flow from a natural language goal to code-level execution.

**MobileAgent Execution Orchestration**
```mermaid
graph TD
    User["User Goal (str)"] --> MA["MobileAgent.run()"]
    MA --> Init["__init__ & start_handler"]
    
    subgraph "State Management"
        MAS["MobileAgentState"]
        PR["PromptResolver"]
        TR["ToolRegistry"]
    end

    Init --> Decision{"reasoning == True?"}
    
    Decision -- "No (Direct)" --> FA["FastAgent (XML Mode)"]
    Decision -- "Yes (Reasoning)" --> Manager["ManagerAgent (Planning)"]
    
    FA --> Finalize["finalize step"]
    
    Manager --> Plan["ManagerPlanEvent"]
    Plan --> Executor["ExecutorAgent (Action)"]
    Executor --> Result["ExecutorResultEvent"]
    Result --> Manager
    
    Manager -- "Task Complete" --> Finalize
    Finalize --> Output["ResultEvent (StopEvent)"]
```
Sources: [mobilerun/agent/droid/droid_agent.py:123-130](), [docs/concepts/architecture.mdx:10-14](), [mobilerun/agent/droid/droid_agent.py:167-172]()

## Initialization & Setup

The `MobileAgent` constructor [mobilerun/agent/droid/droid_agent.py:149-164]() initializes the shared state and prepares the environment:

1.  **State Initialization**: Creates `MobileAgentState` to hold instructions, history, and custom variables [mobilerun/agent/droid/droid_agent.py:167-180]().
2.  **Credential Management**: Sets up a `CredentialManager` (either from a dict or `FileCredentialManager`) to handle sensitive data like passwords [mobilerun/agent/droid/droid_agent.py:183-195]().
3.  **LLM Loading**: Uses `load_agent_llms` to resolve model profiles for the different agent roles (manager, executor, fast_agent, etc.) [mobilerun/agent/droid/droid_agent.py:202-210]().
4.  **Driver & Provider**: Resolves the `DeviceDriver` (e.g., `AndroidDriver`, `IOSDriver`) and `StateProvider` based on the configuration or connected devices [mobilerun/agent/droid/droid_agent.py:218-245]().
5.  **Tool Registry**: Builds the `ToolRegistry` which filters available tools based on device capabilities and vision-only settings [mobilerun/agent/droid/droid_agent.py:248-261]().

Sources: [mobilerun/agent/droid/droid_agent.py:149-261](), [docs/sdk/droid-agent.mdx:23-58]()

## MobileAgentState (Shared State)

`MobileAgentState` is a Pydantic-based shared data structure that enables cross-agent communication without complex message passing [docs/concepts/shared-state.mdx:6-16]().

| Field | Description |
| :--- | :--- |
| `instruction` | The original user goal [docs/concepts/shared-state.mdx:23-23]() |
| `action_history` | List of all actions taken and their results [docs/concepts/shared-state.mdx:32-32]() |
| `plan` / `current_subgoal` | Current strategy generated by the Manager [docs/concepts/shared-state.mdx:41-42]() |
| `fast_memory` | Short-term memory for FastAgent [docs/concepts/shared-state.mdx:38-38]() |
| `custom_variables` | User-defined data for prompt injection [docs/concepts/shared-state.mdx:62-62]() |
| `pending_user_messages` | Queue for external messages injected mid-run [docs/concepts/shared-state.mdx:58-58]() |

Sources: [mobilerun/agent/droid/state.py:36-36](), [docs/concepts/shared-state.mdx:18-63]()

## Execution Steps

### 1. Start Handler (`start_handler`)
The workflow begins at the `start_handler` step [mobilerun/agent/droid/droid_agent.py:284-284](). It performs pre-run checks:
*   **Portal Check**: Ensures the device portal (e.g., Android Accessibility Service) is active [mobilerun/agent/droid/droid_agent.py:302-302]().
*   **External Delegation**: If the goal matches an external agent (like a specific skill or MCP tool), it delegates the task [mobilerun/agent/droid/droid_agent.py:313-324]().
*   **Mode Dispatch**: Triggers either `FastAgentExecuteEvent` or `ManagerInputEvent` [mobilerun/agent/droid/droid_agent.py:341-344]().

### 2. Execution Modes

#### Reasoning Mode (Manager + Executor)
This mode implements a loop where the **ManagerAgent** plans and the **ExecutorAgent** acts.
*   **Manager**: Processes the current UI state and history to update the plan [mobilerun/agent/droid/droid_agent.py:351-369](). It emits a `ManagerPlanEvent`.
*   **Executor**: Receives the `ManagerPlanEvent`, resolves the subgoal to a specific tool call, and executes it [mobilerun/agent/droid/droid_agent.py:371-387]().
*   **Feedback**: The result of the action is recorded in `MobileAgentState`, and control returns to the Manager [mobilerun/agent/droid/droid_agent.py:389-399]().

#### Direct Mode (FastAgent)
The `FastAgent` executes a ReAct loop using XML-based tool calling [mobilerun/agent/droid/droid_agent.py:410-422](). It interacts directly with the device without an intermediate planning step, making it faster for atomic tasks.

### 3. Finalization (`finalize`)
The `finalize` step [mobilerun/agent/droid/droid_agent.py:456-456]() handles the transition from task completion to user response:
*   **Structured Output**: If an `output_model` (Pydantic) was provided, it invokes the `StructuredOutputAgent` to extract typed data from the final natural language answer [mobilerun/agent/droid/droid_agent.py:466-476]().
*   **Telemetry**: Records final success metrics and step counts [mobilerun/agent/droid/droid_agent.py:478-485]().
*   **Result**: Returns a `ResultEvent` (a llama-index `StopEvent`) containing the success status and extracted data [mobilerun/agent/droid/droid_agent.py:487-492]().

**Workflow Logic and Class Association**
```mermaid
graph LR
    subgraph "Code Entities"
        MA_Class["class MobileAgent(Workflow)"]
        SH["@step start_handler"]
        MH["@step manager_handler"]
        EH["@step executor_handler"]
        FH["@step fast_agent_handler"]
        FIN["@step finalize"]
    end

    subgraph "Events"
        SE["StartEvent"]
        MIE["ManagerInputEvent"]
        EXE["ExecutorInputEvent"]
        FAE["FastAgentExecuteEvent"]
        FE["FinalizeEvent"]
        RE["ResultEvent (StopEvent)"]
    end

    SE --> SH
    SH -- "reasoning=True" --> MIE
    SH -- "reasoning=False" --> FAE
    MIE --> MH
    MH --> EXE
    EXE --> EH
    EH --> MIE
    MH -- "Task Done" --> FE
    FAE --> FH
    FH -- "Task Done" --> FE
    FE --> FIN
    FIN --> RE
```
Sources: [mobilerun/agent/droid/droid_agent.py:284-492](), [docs/concepts/events-and-workflows.mdx:53-70](), [docs/features/structured-output.mdx:241-265]()

## External Agent Delegation
`MobileAgent` can offload tasks to specialized external agents. During the `start_handler`, it checks if the instruction matches an external agent loaded via `load_agent` [mobilerun/agent/droid/droid_agent.py:313-314](). If a match is found, the `MobileAgent` workflow yields control to the external agent's own execution logic [mobilerun/agent/droid/droid_agent.py:316-324]().

Sources: [mobilerun/agent/droid/droid_agent.py:38-38](), [mobilerun/agent/droid/droid_agent.py:313-324]()

---

# Page: Manager and Executor Agents (Reasoning Mode)

# Manager and Executor Agents (Reasoning Mode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobilerun/agent/executor/executor_agent.py](mobilerun/agent/executor/executor_agent.py)
- [mobilerun/agent/manager/manager_agent.py](mobilerun/agent/manager/manager_agent.py)
- [mobilerun/agent/manager/stateless_manager_agent.py](mobilerun/agent/manager/stateless_manager_agent.py)
- [mobilerun/agent/utils/actions.py](mobilerun/agent/utils/actions.py)
- [mobilerun/agent/utils/signatures.py](mobilerun/agent/utils/signatures.py)
- [mobilerun/tools/ui/state.py](mobilerun/tools/ui/state.py)

</details>



The Reasoning Mode in `mobilerun` utilizes a dual-agent architecture to handle complex, multi-step tasks. This mode splits the cognitive load between a **ManagerAgent**, which handles high-level planning and state monitoring, and an **ExecutorAgent**, which handles tactical UI interaction and tool invocation.

## Dual-Agent Architecture

The reasoning workflow is a closed-loop system where the Manager sets subgoals and the Executor fulfills them. This separation ensures that the high-level plan remains stable even if individual UI interactions require multiple attempts or encounter minor errors.

### Reasoning Loop Data Flow

Title: Reasoning Mode Workflow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Instruction["User Instruction"]
        Plan["Plan (Steps 1..N)"]
        Subgoal["Current Subgoal"]
    end

    subgraph "Code Entity Space"
        MA["ManagerAgent [manager_agent.py]"]
        EA["ExecutorAgent [executor_agent.py]"]
        MS["MobileAgentState [droid.py]"]
        UI["UIState [state.py]"]
        TR["ToolRegistry [tool_registry.py]"]
    end

    Instruction --> MA
    MA -- "generate_plan()" --> Plan
    Plan -- "extract_subgoal()" --> Subgoal
    Subgoal --> EA
    EA -- "select_action()" --> TR
    TR -- "execute(ctx)" --> UI
    UI -- "update_state()" --> MS
    MS -- "provide_context()" --> MA
    MA -- "check_completion()" --> Instruction
```

**Sources:** [mobilerun/agent/manager/manager_agent.py:64-73](), [mobilerun/agent/executor/executor_agent.py:43-49](), [mobilerun/agent/droid.py:1-50]()

---

## ManagerAgent

The `ManagerAgent` is a `llama-index` Workflow responsible for the "Thinking" phase. It analyzes the `UIState`, history, and instruction to maintain a persistent plan.

### Implementation Variants
1.  **ManagerAgent (Stateful):** Maintains a continuous conversation history with the LLM. It is used when the LLM's context window and state management are preferred for long-running tasks [mobilerun/agent/manager/manager_agent.py:64-73]().
2.  **StatelessManagerAgent:** Rebuilds the entire prompt context from the `MobileAgentState` on every turn. This is more robust against context overflow and allows for easier manipulation of history [mobilerun/agent/manager/stateless_manager_agent.py:42-55]().

### Key Functions
*   **`_build_system_prompt`**: Aggregates the instruction, device date, plan history, memory, and `AppCard` context into a Jinja2 template [mobilerun/agent/manager/manager_agent.py:164-188]().
*   **`parse_manager_response`**: Extracts `<thought>`, `<plan>`, and `<answer>` tags from the LLM output [mobilerun/agent/manager/prompts.py:37-37]().
*   **Subgoal Generation**: The Manager produces a structured plan where the first incomplete step is dispatched to the Executor [mobilerun/agent/manager/manager_agent.py:68-71]().

**Sources:** [mobilerun/agent/manager/manager_agent.py:1-113](), [mobilerun/agent/manager/stateless_manager_agent.py:1-70]()

---

## ExecutorAgent

The `ExecutorAgent` is a single-turn workflow that receives a specific subgoal and decides which atomic action to take.

### Execution Logic
1.  **Context Preparation**: Gathers the `subgoal`, `ToolRegistry` signatures (excluding flow-control tools like `remember`), and the current `UIState` [mobilerun/agent/executor/executor_agent.py:77-134]().
2.  **Vision Integration**: If vision is enabled, it attaches the current screenshot (potentially with a coordinate grid overlay) to the prompt [mobilerun/agent/executor/executor_agent.py:137-147]().
3.  **Action Selection**: Parses the LLM's suggested JSON action and dispatches it via the `ToolRegistry` [mobilerun/agent/executor/executor_agent.py:204-225]().

### Tool Filtering
The Executor explicitly excludes certain internal tools from its prompt to prevent it from trying to manage the high-level flow:
*   `_EXCLUDE_TOOLS = {"remember", "complete"}` [mobilerun/agent/executor/executor_agent.py:52-52]()

**Sources:** [mobilerun/agent/executor/executor_agent.py:43-153](), [mobilerun/agent/utils/signatures.py:1-53]()

---

## UIState and Element Resolution

The `UIState` class is the data model used by both agents to understand the screen. It maps the raw accessibility tree or visual data into a format suitable for LLM reasoning.

### Data Model Attributes
| Attribute | Description |
| :--- | :--- |
| `elements` | List of parsed UI elements with bounds and metadata [mobilerun/tools/ui/state.py:30-30](). |
| `formatted_text` | A simplified, indexed string representation of the UI for text-only prompts [mobilerun/tools/ui/state.py:31-31](). |
| `screen_width/height` | Physical dimensions used for coordinate scaling [mobilerun/tools/ui/state.py:34-35](). |

### Coordinate Resolution Flow

Title: Element Resolution Pipeline
```mermaid
graph LR
    subgraph "LLM Output"
        Idx["Element Index (e.g., 5)"]
    end

    subgraph "UIState Resolution [state.py]"
        FE["_find_by_index()"]
        GC["get_clear_point()"]
        CP["convert_point()"]
    end

    subgraph "Driver Execution"
        Tap["driver.tap(x, y)"]
    end

    Idx --> FE
    FE -- "bounds: [l,t,r,b]" --> GC
    GC -- "unobscured center" --> CP
    CP -- "scaled pixels" --> Tap
```

**Key Logic:**
*   **`get_element_coords(index)`**: Calculates the center point of an element's bounding box [mobilerun/tools/ui/state.py:46-81]().
*   **`get_clear_point(index)`**: Advanced resolution that identifies a tap point not obscured by overlapping sibling elements [mobilerun/tools/ui/state.py:103-133]().
*   **`convert_point(x, y)`**: Handles scaling between normalized model coordinates (e.g., 0-1000) and absolute device pixels [mobilerun/tools/ui/state.py:135-142]().

**Sources:** [mobilerun/tools/ui/state.py:15-142](), [mobilerun/agent/utils/actions.py:72-102]()

---

## Error Escalation and Recovery

The reasoning mode includes built-in mechanisms for handling failures:

1.  **Validation Retries**: If the Manager or Executor provides malformed XML or JSON, the `_validate_and_retry` loop sends the error back to the LLM for immediate correction [mobilerun/agent/manager/stateless_manager_agent.py:114-171]().
2.  **Error History**: When an action fails, the `ActionResult` (including the error description) is appended to `MobileAgentState.error_descriptions`. This history is injected into the next Manager prompt so it can adjust the plan [mobilerun/agent/manager/manager_agent.py:166-178]().
3.  **Self-Correction**: The Manager analyzes `action_outcomes`. If a specific step fails repeatedly, the Manager is prompted to "analyze why" and potentially generate a new plan [mobilerun/agent/manager/manager_agent.py:68-72]().

**Sources:** [mobilerun/agent/manager/stateless_manager_agent.py:114-171](), [mobilerun/agent/manager/manager_agent.py:164-178](), [mobilerun/agent/action_result.py:1-20]()

---

# Page: FastAgent (Direct Execution Mode)

# FastAgent (Direct Execution Mode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobilerun/agent/fast_agent/fast_agent.py](mobilerun/agent/fast_agent/fast_agent.py)
- [mobilerun/agent/fast_agent/xml_parser.py](mobilerun/agent/fast_agent/xml_parser.py)
- [mobilerun/agent/utils/inference.py](mobilerun/agent/utils/inference.py)
- [mobilerun/config/prompts/fast_agent/system.jinja2](mobilerun/config/prompts/fast_agent/system.jinja2)
- [tests/test_fast_agent_xml_parser.py](tests/test_fast_agent_xml_parser.py)

</details>



FastAgent is a high-performance, XML-based tool-calling agent designed for direct device interaction [mobilerun/agent/fast_agent/fast_agent.py:1-6](). Unlike Reasoning Mode, which uses a multi-agent Manager/Executor split, FastAgent operates in a single ReAct loop, parsing structured XML blocks to dispatch tools and process device observations [mobilerun/agent/fast_agent/fast_agent.py:60-64]().

## Core Workflow: The ReAct Loop

FastAgent implements a classic "Thought -> Action -> Observation" loop using the `llama-index` Workflow engine [mobilerun/agent/fast_agent/fast_agent.py:59-64](). The execution flow is driven by asynchronous steps that manage state transitions and LLM inference.

### Workflow Steps and Data Flow

| Step | Function | Description |
| :--- | :--- | :--- |
| **Initialization** | `prepare_chat` | Sets up the system prompt and initial user goal [mobilerun/agent/fast_agent/fast_agent.py:176-180](). |
| **Inference** | `run_inference` | Injects current device state (UI tree, screenshots) and calls the LLM [mobilerun/agent/fast_agent/fast_agent.py:228-235](). |
| **Parsing** | `parse_response` | Extracts `<function_calls>` blocks and handles thinking tokens [mobilerun/agent/fast_agent/fast_agent.py:348-355](). |
| **Execution** | `handle_tool_calls` | Dispatches calls to the `ToolRegistry` and gathers `ActionResult` objects [mobilerun/agent/fast_agent/fast_agent.py:385-395](). |
| **Completion** | `finalize` | Processes the `complete` tool call to exit the workflow [mobilerun/agent/fast_agent/fast_agent.py:465-470](). |

### FastAgent Execution Architecture
This diagram illustrates how the `FastAgent` class interacts with the `ToolRegistry` and `StateProvider` during a single step of the ReAct loop.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserGoal["User Instruction (Goal)"]
        LLM["LLM (Inference)"]
        Thought["Thought / Reasoning"]
    end

    subgraph "Code Entity Space (mobilerun/agent/fast_agent/fast_agent.py)"
        FastAgent_Class["FastAgent (Workflow)"]
        PromptResolver["PromptResolver.get_prompt()"]
        XMLParser["xml_parser.parse_tool_calls()"]
    end

    subgraph "Device Execution Space"
        Registry["ToolRegistry (mobilerun/agent/tool_registry.py)"]
        StateProvider["StateProvider (mobilerun/tools/ui/provider.py)"]
        Driver["DeviceDriver (mobilerun/tools/driver/base.py)"]
    end

    UserGoal --> FastAgent_Class
    FastAgent_Class --> PromptResolver
    PromptResolver --> LLM
    LLM --> Thought
    Thought --> XMLParser
    XMLParser -- "ToolCall objects" --> Registry
    Registry -- "ActionContext" --> Driver
    Driver -- "ActionResult" --> StateProvider
    StateProvider -- "UIState / Screenshot" --> FastAgent_Class
```
**Sources:** [mobilerun/agent/fast_agent/fast_agent.py:59-118](), [mobilerun/agent/fast_agent/xml_parser.py:45-58](), [mobilerun/agent/tool_registry.py:1-20]().

## Prompt Assembly and State Injection

FastAgent uses `Jinja2` templates to build dynamic prompts that reflect the current device context.

### System Prompt Construction
The `_build_system_prompt` method assembles the environment context [mobilerun/agent/fast_agent/fast_agent.py:120-121]():
1.  **Tool Definitions**: XML descriptions generated via `registry.get_tool_descriptions_xml()` [mobilerun/agent/fast_agent/fast_agent.py:110]().
2.  **Platform Context**: The current OS (Android/iOS) from `shared_state.platform` [mobilerun/agent/fast_agent/fast_agent.py:132]().
3.  **Capabilities**: Flags for `parallel_tools`, `vision`, and `screenshot_only` mode [mobilerun/agent/fast_agent/fast_agent.py:129-133]().
4.  **Secrets**: Available credential IDs for the `type_secret` tool [mobilerun/agent/fast_agent/fast_agent.py:113-123]().

### Ephemeral State Injection
During `run_inference`, the agent fetches the latest `UIState` from the `state_provider` [mobilerun/agent/fast_agent/fast_agent.py:236-240](). This state is **ephemeral**; it is injected into the user message for the current turn but is often pruned from history to prevent context window bloat [mobilerun/agent/fast_agent/fast_agent.py:270-285]().

**Sources:** [mobilerun/agent/fast_agent/fast_agent.py:120-149](), [mobilerun/config/prompts/fast_agent/system.jinja2:1-45]().

## XML Tool-Calling Protocol

FastAgent uses a strict XML schema for tool invocation and result reporting. This allows the agent to distinguish between "thinking" (text) and "acting" (XML) [mobilerun/agent/fast_agent/xml_parser.py:1-6]().

### Parsing Logic
The `parse_tool_calls` function handles the extraction of commands [mobilerun/agent/fast_agent/xml_parser.py:45-58]():
*   **Sanitization**: Escapes XML-unsafe characters (like `&` or `<`) found inside `<parameter>` tags to prevent `ElementTree` parse errors [mobilerun/agent/fast_agent/xml_parser.py:186-192]().
*   **Deduplication**: Automatically drops adjacent identical `<function_calls>` blocks, a common hallucination in some LLMs [mobilerun/agent/fast_agent/xml_parser.py:159-173]().
*   **Coercion**: Converts string values from XML into Python types (bool, int, list) based on the tool's signature in `param_types` [mobilerun/agent/fast_agent/xml_parser.py:202-216]().

### Tool Result Formatting
Once tools are executed, results are wrapped in `<function_results>` tags [mobilerun/agent/fast_agent/xml_parser.py:83-91](). Errors are explicitly flagged using `<error>` tags to inform the agent's next reasoning step [mobilerun/agent/fast_agent/xml_parser.py:95-99]().

**Sources:** [mobilerun/agent/fast_agent/xml_parser.py:45-107](), [tests/test_fast_agent_xml_parser.py:7-30]().

## External User Message Handling

FastAgent supports "Human-in-the-Loop" interactions via `ExternalUserMessageAppliedEvent` [mobilerun/agent/fast_agent/fast_agent.py:24]().

When a user sends a message while the agent is running:
1.  The message is intercepted by the parent `MobileAgent`.
2.  It is injected into the FastAgent's chat history as an `<external_user_message>` [mobilerun/config/prompts/fast_agent/system.jinja2:132]().
3.  The agent is instructed to prioritize this message over its previous plan [mobilerun/config/prompts/fast_agent/system.jinja2:132]().

### Interaction Logic: Tool Dispatch and State Management
This diagram shows how `ToolCall` objects are transformed into `ActionResult` and how the conversation history is managed.

```mermaid
sequenceDiagram
    participant FA as FastAgent
    participant XP as xml_parser
    participant TR as ToolRegistry
    participant INF as acall_with_retries

    FA->>INF: Send ChatMessages (History + State)
    INF-->>FA: Raw Response (Text + XML)
    FA->>XP: parse_tool_calls(raw_text)
    XP-->>FA: List[ToolCall]
    
    loop For each ToolCall
        FA->>TR: dispatch(tool_name, params)
        TR-->>FA: ActionResult
    end

    FA->>XP: format_tool_results(List[ActionResult])
    XP-->>FA: <function_results> XML
    FA->>FA: limit_history(LLM_HISTORY_LIMIT)
```
**Sources:** [mobilerun/agent/fast_agent/fast_agent.py:385-420](), [mobilerun/agent/utils/inference.py:18-25](), [mobilerun/agent/utils/chat_utils.py:41]().

## Completion and Results

The loop terminates when the agent invokes the `complete` tool [mobilerun/agent/fast_agent/fast_agent.py:465](). 

*   **Success/Failure**: Determined by the `success` parameter in the `complete` call [mobilerun/config/prompts/fast_agent/system.jinja2:8-9]().
*   **Structured Output**: If an `output_model` (Pydantic) is provided, FastAgent attempts to extract structured data from the final `reason` string using `astructured_predict` [mobilerun/agent/fast_agent/fast_agent.py:475-490]().
*   **Final Event**: Emits a `FastAgentEndEvent` containing the final status and message [mobilerun/agent/fast_agent/events.py:28]().

**Sources:** [mobilerun/agent/fast_agent/fast_agent.py:465-500](), [mobilerun/agent/utils/inference.py:222-230]().

---

# Page: Tool Registry and Action System

# Tool Registry and Action System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/custom-tools.mdx](docs/features/custom-tools.mdx)
- [docs/sdk/adb-tools.mdx](docs/sdk/adb-tools.mdx)
- [docs/sdk/base-tools.mdx](docs/sdk/base-tools.mdx)
- [mobilerun/agent/utils/actions.py](mobilerun/agent/utils/actions.py)
- [mobilerun/tools/ui/__init__.py](mobilerun/tools/ui/__init__.py)

</details>



The Tool Registry and Action System form the execution backbone of `mobilerun`. This system bridges the gap between high-level agent reasoning (LLM tool calls) and low-level device interactions. It manages a centralized repository of atomic actions, handles capability-based filtering for different device drivers, and provides a structured data flow via the `ActionContext` and `ActionResult` objects.

## System Architecture

The architecture follows a layered pattern where the `ToolRegistry` serves as the interface for agents, while the `ActionContext` provides the necessary dependencies for action execution.

### Data Flow Diagram: Action Execution
The following diagram illustrates how an agent's request to perform an action is resolved and executed through the registry.

**Action Execution Pipeline**
```mermaid
graph TD
    subgraph "Agent Space"
        A["MobileAgent / FastAgent"] -- "Request Tool Call" --> B["XML/JSON Parser"]
    end

    subgraph "Registry Space"
        B -- "tool_name, args" --> C["ToolRegistry.call_tool()"]
        C -- "Lookup" --> D["Tool Definitions"]
        D -- "Inject Dependencies" --> E["ActionContext"]
    end

    subgraph "Execution Space"
        E -- "Execute" --> F["Action Function (e.g., click)"]
        F -- "UI Resolution" --> G["UIState.get_element_coords()"]
        F -- "Hardware I/O" --> H["DeviceDriver.tap()"]
        F -- "Return" --> I["ActionResult"]
    end

    I -- "Final Summary" --> A
```
Sources: [mobilerun/agent/utils/actions.py:1-15](), [docs/sdk/base-tools.mdx:34-62]()

## Tool Registry

The `ToolRegistry` is the central repository for all agent-callable functions. It handles the registration of built-in atomic actions and user-defined custom tools.

### Key Responsibilities
- **Registration**: Storing tool metadata (name, description, parameters) and the underlying Python callable [docs/features/custom-tools.mdx:62-77]().
- **Capability Filtering**: Tools are filtered based on the `supported` set of the active `DeviceDriver`. For example, if a driver does not support `input_text`, the registry will not expose the `type_text` tool to the agent [docs/sdk/base-tools.mdx:17-29]().
- **Context Injection**: Automatically injecting the `ActionContext` (containing the driver, UI state, and shared state) into the tool function at runtime [docs/features/custom-tools.mdx:101-132]().

### Tool Definition Structure
Tools are defined as a dictionary mapping tool names to their metadata:
| Field | Description |
| :--- | :--- |
| `parameters` | JSON Schema-like definition of arguments required from the LLM [docs/features/custom-tools.mdx:69-72](). |
| `description` | Natural language description used in the agent's system prompt [docs/features/custom-tools.mdx:73-73](). |
| `function` | The actual Python function to execute [docs/features/custom-tools.mdx:74-74](). |

Sources: [docs/features/custom-tools.mdx:62-98](), [docs/sdk/base-tools.mdx:45-45]()

## Action Context and Result

To maintain a clean separation of concerns, action functions do not interact with the agent or registry directly. Instead, they operate on standardized input/output objects.

### ActionContext
The `ActionContext` is a "dependency bag" passed to every action function. It provides access to the entire system state without requiring global variables.

| Attribute | Type | Purpose |
| :--- | :--- | :--- |
| `driver` | `DeviceDriver` | Raw hardware I/O (tap, swipe, screenshot) [docs/sdk/base-tools.mdx:158-158](). |
| `ui` | `UIState` | The current parsed accessibility tree and element indices [docs/sdk/base-tools.mdx:159-159](). |
| `shared_state` | `MobileAgentState` | Shared memory across agent steps (history, variables) [docs/sdk/base-tools.mdx:160-160](). |
| `state_provider` | `StateProvider` | Used to refresh UI state or check driver capabilities [docs/sdk/base-tools.mdx:161-161](). |

### ActionResult
Every action must return an `ActionResult` object. This ensures the agent receives a consistent response format.
- `success`: A boolean indicating if the hardware/UI operation completed [docs/sdk/base-tools.mdx:171-171]().
- `summary`: A string describing what happened (e.g., "Clicked on Text: 'Submit' at (540, 960)"), which is fed back into the agent's history [mobilerun/agent/utils/actions.py:96-98]().

Sources: [mobilerun/agent/utils/actions.py:3-6](), [docs/sdk/base-tools.mdx:148-176]()

## Atomic Action Definitions

The system provides several core actions in `mobilerun/agent/utils/actions.py`. These actions handle the complexity of translating element indices into screen coordinates.

### Coordinate Helpers
Actions often need to convert between different coordinate spaces (e.g., normalized 0-1000 vs. absolute pixels).
- `_convert_action_point`: Validates and converts coordinates based on the current `UIState` [mobilerun/agent/utils/actions.py:72-77]().
- `_validate_screenshot_only_point`: Ensures that in vision-only mode, coordinates provided by the agent are within the actual screenshot dimensions [mobilerun/agent/utils/actions.py:45-69]().

### Core UI Actions
| Function | Logic |
| :--- | :--- |
| `click(index)` | Resolves `index` to `(x, y)` via `ctx.ui.get_element_coords()`, then calls `ctx.driver.tap()` [mobilerun/agent/utils/actions.py:80-84](). |
| `type_text(text, index)` | Taps the element at `index` to focus it, then calls `ctx.driver.input_text()` [mobilerun/agent/utils/actions.py:158-168](). |
| `long_press(index)` | Performs a `swipe` with start and end points at the same `(x, y)` and a duration of 1000ms [mobilerun/agent/utils/actions.py:105-109](). |
| `system_button(button)` | Validates the button against `driver.supported_buttons` and executes a system press [mobilerun/agent/utils/actions.py:196-200](). |

Sources: [mobilerun/agent/utils/actions.py:80-178](), [docs/sdk/base-tools.mdx:119-146]()

## Accessibility Tree Filtering

The system supports different levels of UI detail to balance LLM context window usage with information density.

### Concise vs. Detailed Filters
When `StateProvider.get_state()` is called, it applies filters to the raw accessibility tree:
1. **Concise Filter**: Removes redundant nodes, decorative elements, and non-interactive containers. It focuses on elements with text, content descriptions, or clickable flags [docs/sdk/base-tools.mdx:109-115]().
2. **Detailed Filter**: Provides a more comprehensive tree, including structural nodes that might be necessary for complex layouts.

### Coordinate Resolution Logic
The `UIState` class provides critical resolution logic:
- `get_clear_point(index)`: Calculates a tap point that avoids overlapping elements, ensuring the click registers on the intended target [docs/sdk/base-tools.mdx:134-134]().
- `get_element_info(index)`: Extracts metadata like `className` and `child_texts` to provide descriptive feedback in the `ActionResult` [mobilerun/agent/utils/actions.py:86-94]().

**Code Entity Mapping: UI State Resolution**
```mermaid
classDiagram
    class UIState {
        +elements: List
        +formatted_text: str
        +get_element_coords(index)
        +get_clear_point(index)
        +convert_point(x, y)
    }
    class AndroidStateProvider {
        +get_state() UIState
        -_apply_filters(raw_tree)
    }
    class ActionContext {
        +driver: DeviceDriver
        +ui: UIState
    }
    
    AndroidStateProvider ..> UIState : Creates
    ActionContext o-- UIState : Contains
    ActionContext o-- AndroidStateProvider : Uses
```
Sources: [mobilerun/tools/ui/__init__.py:1-16](), [docs/sdk/base-tools.mdx:97-146]()

---

# Page: Device Drivers and UI State

# Device Drivers and UI State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobilerun/config_example.yaml](mobilerun/config_example.yaml)
- [mobilerun/config_manager/config_manager.py](mobilerun/config_manager/config_manager.py)
- [mobilerun/tools/driver/__init__.py](mobilerun/tools/driver/__init__.py)
- [mobilerun/tools/driver/base.py](mobilerun/tools/driver/base.py)
- [mobilerun/tools/driver/ios.py](mobilerun/tools/driver/ios.py)
- [mobilerun/tools/driver/visual_remote.py](mobilerun/tools/driver/visual_remote.py)
- [mobilerun/tools/helpers/__init__.py](mobilerun/tools/helpers/__init__.py)

</details>



The Mobilerun hardware abstraction layer provides a unified interface for interacting with diverse mobile platforms and remote environments. By decoupling the agent's logic from platform-specific communication protocols, the system can support Android, iOS, and generic vision-based backends through a consistent set of primitives.

### Device Abstraction Layer

The foundation of device interaction is the `DeviceDriver` base class [mobilerun/tools/driver/base.py:18-30](). This abstract interface defines the required capabilities for any hardware backend, including input actions (tap, swipe, type), app management, and state observation (screenshots, UI trees).

Each driver implementation explicitly declares its supported features via the `supported` set [mobilerun/tools/driver/base.py:29](), allowing the `ToolRegistry` to dynamically filter available tools based on the connected device's capabilities.

#### Hardware Abstraction Architecture
The following diagram illustrates how the `DeviceDriver` interface bridges high-level agent requests to platform-specific implementations.

**Driver Inheritance and Communication**
```mermaid
classDiagram
    class DeviceDriver {
        <<interface>>
        +platform: str
        +supported: set
        +connect()
        +tap(x, y)
        +screenshot()
        +get_ui_tree()
    }
    class AndroidDriver {
        +serial: str
        +portal_client: PortalClient
        +connect()
    }
    class IOSDriver {
        +url: str
        +connect()
        +discover_ios_portal()
    }
    class VisualRemoteDriver {
        +url: str
        +connect()
    }

    DeviceDriver <|-- AndroidDriver
    DeviceDriver <|-- IOSDriver
    DeviceDriver <|-- VisualRemoteDriver

    AndroidDriver ..> "ADB / TCP" : communicates
    IOSDriver ..> "HTTP REST" : communicates
    VisualRemoteDriver ..> "HTTP REST" : communicates
```
Sources: [mobilerun/tools/driver/base.py:18-141](), [mobilerun/tools/driver/android.py:3-20](), [mobilerun/tools/driver/ios.py:138-168](), [mobilerun/tools/driver/visual_remote.py:38-58]()

---

### Supported Drivers

#### Android Driver and Portal Client
The `AndroidDriver` is the primary backend, utilizing ADB (Android Debug Bridge) or TCP for communication. It relies on a specialized "Portal" APK installed on the device to expose advanced accessibility features and high-performance screen capture.
For details, see [Android Driver and Portal Client](#3.1).

#### iOS Driver
The `IOSDriver` provides support for Apple devices by communicating with an iOS Portal app via a RESTful HTTP API [mobilerun/tools/driver/ios.py:139-156](). It includes features like automatic portal discovery via port scanning [mobilerun/tools/driver/ios.py:65-113]().
For details, see [iOS Driver](#3.2).

#### Visual Remote Driver
The `VisualRemoteDriver` is a platform-agnostic backend designed for environments where only visual information (screenshots) and coordinate-based inputs are available [mobilerun/tools/driver/visual_remote.py:1-6](). It is commonly used for "Vision-Only" modes.
For details, see [Visual Remote Driver and Screenshot-Only Mode](#3.3).

---

### UI State and Coordinate Systems

The system manages the transition from raw device data to a structured `UIState` object used by the agents. A critical component of this process is the resolution of coordinate spaces.

While screenshots are captured in pixels, different platforms may require inputs in different units (e.g., iOS uses "points" [mobilerun/tools/driver/ios.py:128-135]()). The `DeviceDriver` handles this via `input_coordinate_size` [mobilerun/tools/driver/base.py:120-132](), ensuring that agent-generated coordinates are correctly mapped to the physical device screen.

**Coordinate and State Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["DeviceDriver.screenshot()"] --> B["UIState"]
        C["DeviceDriver.get_ui_tree()"] --> B
        B --> D["StateProvider"]
    end

    subgraph "Coordinate Transformation"
        E["Raw Pixels"] -- "to_normalized()" --> F["Normalized [0-1000]"]
        F -- "to_absolute()" --> G["Input Coordinates (Points/Pixels)"]
    end

    B -.-> E
    G -.-> H["DeviceDriver.tap(x, y)"]
```
Sources: [mobilerun/tools/helpers/coordinate.py:4-9](), [mobilerun/tools/driver/base.py:120-132](), [mobilerun/config_example.yaml:21-24]()

#### UI State and Accessibility Tree
The `UIState` model aggregates the visual screenshot and the structural accessibility tree. It includes logic for `get_clear_point` to handle overlapping UI elements and coordinate scaling for resolution independence.
For details, see [UI State and Accessibility Tree](#3.4).

---

### Configuration Impact
Device behavior is governed by the `DeviceConfig` [mobilerun/config_manager/config_manager.py:139-148]() and `AgentConfig` [mobilerun/config_manager/config_manager.py:110-119]() classes. Key settings include:

| Setting | Code Reference | Description |
| :--- | :--- | :--- |
| `platform` | [DeviceConfig.platform]() | Sets the target OS ("android" or "ios"). |
| `use_normalized_coordinates` | [AgentConfig.use_normalized_coordinates]() | If true, agents operate on a 0-1000 scale regardless of resolution. |
| `vision_only` | [AgentConfig.vision_only]() | Disables UI tree parsing, forcing the agent to rely solely on screenshots. |
| `control_backend` | [DeviceConfig.control_backend]() | Overrides the default driver (e.g., forcing `visual-remote`). |

Sources: [mobilerun/config_manager/config_manager.py:110-148](), [mobilerun/config_example.yaml:7-24]()

---

# Page: Android Driver and Portal Client

# Android Driver and Portal Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/device-setup.mdx](docs/guides/device-setup.mdx)
- [docs/sdk/ios-tools.mdx](docs/sdk/ios-tools.mdx)
- [mobilerun/cli/doctor.py](mobilerun/cli/doctor.py)
- [mobilerun/portal.py](mobilerun/portal.py)
- [mobilerun/tools/android/portal_client.py](mobilerun/tools/android/portal_client.py)

</details>



The Android Driver and Portal Client form the primary hardware abstraction layer for Android devices in `mobilerun`. This system bridges the gap between high-level agent actions and low-level device interactions using a specialized on-device agent called the **Portal APK**.

## Overview of Android Architecture

The Android subsystem operates through a dual-channel communication architecture. It leverages the Android Debug Bridge (ADB) for low-level device management and a custom HTTP/Content Provider interface for high-performance UI automation.

### Key Components

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `AndroidDriver` | Main interface for agents to interact with Android devices. | [mobilerun/tools/driver/android.py:17-35]() |
| `PortalClient` | Handles unified communication, switching between TCP and Content Provider. | [mobilerun/tools/android/portal_client.py:25-44]() |
| `Portal APK` | On-device service (`com.mobilerun.portal`) providing accessibility and state. | [mobilerun/portal.py:32-48]() |
| `mobilerun doctor` | Diagnostic tool for verifying setup and connectivity. | [mobilerun/cli/doctor.py:1-10]() |

## Portal Client Communication

The `PortalClient` provides a unified interface that abstracts the underlying communication protocol. It implements an automatic fallback strategy to ensure reliability across different network and ADB configurations.

### Dual-Channel Communication

1.  **TCP Mode (Recommended):** The Portal app runs an HTTP server on device port `8080`. `mobilerun` uses `adb forward` to map a local port to the device. This mode is significantly faster for large payloads like UI trees. [mobilerun/tools/android/portal_client.py:22-44]()
2.  **Content Provider (Fallback):** Commands are sent via `adb shell content query`. This requires no port forwarding and works in restrictive environments but suffers from higher latency. [mobilerun/tools/android/portal_client.py:43-44]()

### Data Flow: Action Execution
The following diagram illustrates how a command moves from the Python SDK to the physical device.

**Action Execution Data Flow**
```mermaid
sequenceDiagram
    participant Agent as "Agent / Tool"
    participant Driver as "AndroidDriver"
    participant PC as "PortalClient"
    participant ADB as "ADB (Host)"
    participant Portal as "Portal APK (Device)"

    Agent->>Driver: tap(x, y)
    Driver->>PC: request("tap", {"x": x, "y": y})
    
    alt TCP Available
        PC->>ADB: HTTP POST :8080/tap (Forwarded)
        ADB->>Portal: Socket Data
    else Fallback to Content Provider
        PC->>ADB: adb shell content query --uri ...
        ADB->>Portal: ContentProvider.query()
    end
    
    Portal-->>PC: JSON Response
    PC-->>Driver: ActionResult
    Driver-->>Agent: Success/Failure
```
Sources: [mobilerun/tools/android/portal_client.py:25-44](), [mobilerun/tools/driver/android.py:170-190]()

## Portal APK Lifecycle

`mobilerun` manages the entire lifecycle of the Portal APK, including version resolution, installation, and permission granting.

### Version Resolution and Installation
The system ensures compatibility between the `mobilerun` Python package and the on-device Portal APK using a remote version mapping Gist. [mobilerun/portal.py:30-31]()

*   **Resolution:** `get_compatible_portal_version` checks the local `__version__` against the mapping to find the correct APK tag. [mobilerun/portal.py:106-125]()
*   **Installation:** The `mobilerun setup` command downloads the asset from GitHub, installs it via ADB, and grants necessary permissions (Accessibility, IME). [mobilerun/portal.py:227-240](), [docs/guides/device-setup.mdx:36-49]()

### Accessibility and IME Setup
The Portal requires specific Android services to function:
*   **Accessibility Service:** Used to extract the UI tree and perform global actions. [mobilerun/portal.py:45-45]()
*   **Input Method Editor (IME):** `MobilerunKeyboardIME` is used for reliable text input, especially for Unicode characters. [mobilerun/portal.py:46-46]()

**Portal Identity and Service Mapping**
```mermaid
graph TD
    subgraph "Host Space"
        MR["mobilerun SDK"]
        PC["PortalClient"]
    end

    subgraph "Android Device Space"
        subgraph "com.mobilerun.portal"
            A11Y["MobilerunAccessibilityService"]
            IME["MobilerunKeyboardIME"]
            HTTP["Socket Server (:8080)"]
            CP["Content Provider"]
        end
        SYS["Android System"]
    end

    MR --> PC
    PC -- "adb forward" --> HTTP
    PC -- "adb shell content" --> CP
    HTTP --> A11Y
    CP --> A11Y
    A11Y -- "Query UI" --> SYS
    IME -- "Inject Text" --> SYS
```
Sources: [mobilerun/portal.py:43-48](), [mobilerun/tools/android/portal_client.py:25-44]()

## Security and Authentication

To prevent unauthorized access to the device via the forwarded TCP port, the Portal implements a Bearer token authentication mechanism.

1.  **Token Retrieval:** The `PortalClient` first fetches a unique `auth_token` via the Content Provider. Since Content Providers are only accessible over the secure ADB channel, this acts as a "shared secret" exchange. [mobilerun/tools/android/portal_client.py:82-91]()
2.  **Authenticated Requests:** All subsequent HTTP requests over TCP include the token in the `Authorization` header. [mobilerun/tools/android/portal_client.py:127-132]()

## Diagnostics with Mobilerun Doctor

The `doctor` module provides a comprehensive suite of checks to verify the health of the Android environment. It is invoked via `mobilerun doctor`.

### Diagnostic Checks
The tool performs the following validations:
*   **SDK Version:** Compares local version with the latest GitHub release. [mobilerun/cli/doctor.py:79-82]()
*   **ADB Status:** Verifies `adb` is in the PATH and the server is responsive. [mobilerun/cli/doctor.py:179-182]()
*   **Portal Installation:** Checks if `com.mobilerun.portal` is installed and its version matches requirements. [mobilerun/cli/doctor.py:240-245]()
*   **Permissions:** Verifies if the Accessibility Service is enabled and the IME is configured. [mobilerun/cli/doctor.py:314-320]()
*   **Connectivity:** Tests both TCP and Content Provider communication channels. [mobilerun/cli/doctor.py:350-360]()

| Check Name | Failure Condition | Resolution |
| :--- | :--- | :--- |
| `SDK Version` | Outdated package | `pip install --upgrade mobilerun` |
| `Portal APK` | Not installed | `mobilerun setup` |
| `Accessibility` | Service disabled | `mobilerun setup` or manual enable |
| `TCP Connection` | Port forward fail | `adb forward --remove-all` |

Sources: [mobilerun/cli/doctor.py:79-360](), [docs/guides/device-setup.mdx:252-265]()

---

# Page: iOS Driver

# iOS Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/device-setup.mdx](docs/guides/device-setup.mdx)
- [docs/sdk/ios-tools.mdx](docs/sdk/ios-tools.mdx)
- [mobilerun/tools/driver/base.py](mobilerun/tools/driver/base.py)
- [mobilerun/tools/driver/ios.py](mobilerun/tools/driver/ios.py)

</details>



The `IOSDriver` provides a specialized implementation of the `DeviceDriver` interface for automating iOS devices. Unlike the Android driver which relies on ADB, the iOS driver communicates with a specialized **Portal app** (running as an XCUITest) via a RESTful HTTP API.

## Implementation Overview

The `IOSDriver` class encapsulates an `httpx.AsyncClient` to dispatch commands to the device [mobilerun/tools/driver/ios.py:165-172](). It bridges the gap between the standard `mobilerun` action set and the XCTest-based capabilities provided by the iOS Portal.

### Data Flow and Architecture

The following diagram illustrates how the `IOSDriver` interacts with the physical device and the internal system components.

**iOS Driver System Context**
```mermaid
graph TD
    subgraph "Host Machine (Computer)"
        A["MobileAgent / ToolRegistry"] -- "Call Action" --> B["IOSDriver"]
        B -- "HTTP Request" --> C["iproxy (USB Tunnel)"]
        D["discover_ios_portal"] -- "Scan Ports" --> C
    end

    subgraph "iOS Device"
        C -- "Forwarded Port (6643)" --> E["Mobilerun Portal App (XCUITest)"]
        E -- "XCTest Framework" --> F["iOS System / Target App"]
    end

    subgraph "Code Entities"
        B["class IOSDriver"]
        D["def discover_ios_portal"]
    end
```
Sources: [mobilerun/tools/driver/ios.py:138-168](), [mobilerun/tools/driver/ios.py:65-113](), [docs/sdk/ios-tools.mdx:67-73]()

## Portal Discovery (Port Scanning)

Because the iOS Portal app runs as a UI test, it may be assigned different ports or requires `iproxy` forwarding to be reachable from the host. The driver includes a discovery mechanism to locate the active portal.

*   **Default Port**: 6643 [mobilerun/tools/driver/ios.py:48]().
*   **Mechanism**: The `discover_ios_portal` function first attempts a "fast path" probe on the default port. If it fails, it concurrently scans a range (default + 10 ports) by hitting the `/device/date` endpoint [mobilerun/tools/driver/ios.py:65-113]().
*   **Validation**: The `validate_ios_portal_url` helper ensures the provided URL is a valid HTTP/HTTPS endpoint [mobilerun/tools/driver/ios.py:54-62]().

Sources: [mobilerun/tools/driver/ios.py:48-52](), [mobilerun/tools/driver/ios.py:65-113]()

## Supported Capabilities and Actions

The `IOSDriver` explicitly defines its capabilities in the `supported` set [mobilerun/tools/driver/ios.py:143-154]().

| Action | Implementation Detail |
| :--- | :--- |
| `tap(x, y)` | Formats coordinates into an iOS-specific rect string `{{x,y},{1,1}}` [mobilerun/tools/driver/ios.py:193-200](). |
| `swipe(x1, y1, x2, y2)` | Sends start/end coordinates and `durationMs` to `/gestures/swipe` [mobilerun/tools/driver/ios.py:201-214](). |
| `input_text(text, clear)` | Sends text to `/gestures/input`. Supports Unicode [mobilerun/tools/driver/ios.py:216-224](). |
| `press_button("home")` | Only the `home` button is supported via the `/gestures/press_button` endpoint [mobilerun/tools/driver/ios.py:226-235](). |
| `screenshot()` | Retrieves raw PNG bytes from `/device/screenshot` [mobilerun/tools/driver/ios.py:269-272](). |
| `get_ui_tree()` | Fetches the accessibility tree from `/device/state` [mobilerun/tools/driver/ios.py:284-290](). |

### Coordinate Scaling
iOS uses "points" for input coordinates, while screenshots are captured in "pixels". The `IOSDriver` overrides `input_coordinate_size` to handle this translation, often using `_infer_ios_point_size` as a fallback if the portal does not report screen bounds [mobilerun/tools/driver/ios.py:128-135](), [mobilerun/tools/driver/ios.py:274-282]().

Sources: [mobilerun/tools/driver/ios.py:143-157](), [mobilerun/tools/driver/ios.py:193-290](), [docs/sdk/ios-tools.mdx:58-65]()

## Known Limitations

Developers should be aware of platform-specific constraints when using the iOS driver:

1.  **No Foreground App Detection**: Unlike Android, iOS does not provide a public API to detect which third-party app is currently in the foreground. Consequently, the `packageName` field in UI states is often unavailable [mobilerun/tools/driver/ios.py:6-9]().
2.  **Hardcoded App List**: `get_apps` returns a hardcoded list of common system bundle identifiers (e.g., `com.apple.mobilesafari`) combined with user-provided identifiers, as there is no API to list all installed apps [mobilerun/tools/driver/ios.py:25-45](), [mobilerun/tools/driver/ios.py:253-267]().
3.  **Limited Buttons**: Only the `home` button is supported; `back` or `recents` buttons do not exist in the iOS automation context [mobilerun/tools/driver/ios.py:156]().

Sources: [mobilerun/tools/driver/ios.py:6-9](), [mobilerun/tools/driver/ios.py:25-45](), [docs/sdk/ios-tools.mdx:17-21]()

## Connecting an iOS Device

To use the `IOSDriver`, the device must be prepared with the Portal app.

**Connection Sequence**
```mermaid
sequenceDiagram
    participant U as User/CLI
    participant D as IOSDriver
    participant P as iproxy
    participant A as Portal App (iOS)

    U->>A: Build & Run Portal via Xcode
    U->>P: iproxy 6643 6643
    U->>D: __init__(url="http://127.0.0.1:6643")
    D->>D: connect()
    D->>A: GET /device/date
    A-->>D: 200 OK (JSON)
    D->>U: Connected
```

### Manual Connection Steps
1.  **Build Portal**: Open the iOS Portal project in Xcode and run the UI Test target on the physical device [docs/sdk/ios-tools.mdx:69]().
2.  **Forward Port**: Use `iproxy` to tunnel the device's local port to the host:
    `iproxy 6643 6643` [docs/sdk/ios-tools.mdx:70]().
3.  **Initialize Driver**:
    ```python
    from mobilerun.tools.driver import IOSDriver
    driver = IOSDriver(url="http://127.0.0.1:6643")
    await driver.connect()
    ```
    [docs/sdk/ios-tools.mdx:43-46]()

Sources: [docs/sdk/ios-tools.mdx:42-53](), [docs/sdk/ios-tools.mdx:67-73](), [mobilerun/tools/driver/ios.py:171-186]()

---

# Page: Visual Remote Driver and Screenshot-Only Mode

# Visual Remote Driver and Screenshot-Only Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobilerun/tools/driver/cloud.py](mobilerun/tools/driver/cloud.py)
- [mobilerun/tools/ui/screenshot_provider.py](mobilerun/tools/ui/screenshot_provider.py)
- [tests/test_vision_only_run_cli.py](tests/test_vision_only_run_cli.py)
- [tests/test_visual_remote_connection.py](tests/test_visual_remote_connection.py)

</details>



The **Visual Remote Driver** and **Screenshot-Only Mode** provide a vision-centric execution environment for `mobilerun`. This mode is designed for scenarios where an accessibility tree is unavailable, unreliable, or intentionally bypassed to simulate human-like visual interaction. It relies on a specialized HTTP backend and a coordinate-based pipeline to map model reasoning directly to device actions.

## VisualRemoteDriver HTTP Backend

The `VisualRemoteDriver` [mobilerun/tools/driver/visual_remote.py:21-25]() is an implementation of `DeviceDriver` that communicates with a remote device over HTTP. It is typically used when the control plane is hosted externally or when interacting with devices that only expose a visual stream and basic input injection.

### Connection and Capability Discovery
Upon calling `connect()`, the driver fetches a list of available devices from the `/devices` endpoint [tests/test_visual_remote_connection.py:69-72](). If a specific `device_id` is not provided and multiple devices are found, it raises a `ConnectionError` [tests/test_visual_remote_connection.py:132-140]().

The driver dynamically populates its `supported` set based on the `capabilities` dictionary returned by the remote backend [tests/test_visual_remote_connection.py:96-106](). Common capabilities include:
*   `screenshot`: Ability to capture the screen.
*   `tap`, `swipe`: Basic touch inputs.
*   `type_text`: Text entry support.
*   `press_button`: Hardware or software button simulation (e.g., "enter").

### Action Execution Pipeline
When an action like `tap(x, y)` is invoked, the driver sends a POST request to the backend. Crucially, it includes the `coordinate_space` as `screenshot_pixels` and the current `screen` dimensions [tests/test_visual_remote_connection.py:164-173](). This ensures the backend can correctly map the coordinates even if the device's physical resolution differs from the screenshot resolution.

**Sources:** [mobilerun/tools/driver/visual_remote.py:21-25](), [tests/test_visual_remote_connection.py:69-173]().

## Screenshot-Only Mode Architecture

Screenshot-only mode is triggered when `vision_only` is set to `True` in the configuration [tests/test_vision_only_run_cli.py:132-136](). This mode forces the agent to rely entirely on visual input, disabling the retrieval of accessibility trees or UI element indices.

### ScreenshotOnlyStateProvider
The `ScreenshotOnlyStateProvider` [mobilerun/tools/ui/screenshot_provider.py:15-16]() is the core class responsible for generating `UIState` in this mode. Unlike standard providers, it returns an empty `elements` list [mobilerun/tools/ui/screenshot_provider.py:40]().

The `formatted_text` property is replaced with a specialized prompt instruction that informs the LLM:
1.  No accessibility tree is available [mobilerun/tools/ui/screenshot_provider.py:42-43]().
2.  Actions must use coordinate-based tools (e.g., `click_at`) [mobilerun/tools/ui/screenshot_provider.py:43-44]().
3.  The specific pixel dimensions of the screenshot shown to the model [mobilerun/tools/ui/screenshot_provider.py:48-50]().

### Coordinate Space Pipeline
Coordinates flow through three distinct spaces to ensure accuracy across different model resolutions and device displays:

| Space | Description | Code Entity |
| :--- | :--- | :--- |
| **Native Space** | Original pixel dimensions of the device screenshot. | `native_width`, `native_height` [mobilerun/tools/ui/screenshot_provider.py:26]() |
| **Model Space** | The resized image dimensions seen by the LLM (often with a coordinate grid). | `screen_width`, `screen_height` [mobilerun/tools/ui/screenshot_provider.py:32-35]() |
| **Input Space** | The coordinate system the device driver expects for injections. | `input_width`, `input_height` [mobilerun/tools/ui/screenshot_provider.py:29-31]() |

The `UIState` object calculates `coordinate_scale_x` and `coordinate_scale_y` to bridge **Model Space** to **Input Space** [mobilerun/tools/ui/screenshot_provider.py:69-70]().

**Sources:** [mobilerun/tools/ui/screenshot_provider.py:15-71](), [tests/test_vision_only_run_cli.py:132-136]().

## Tool Registry and Prompt Adaptation

In vision-only mode, the `ToolRegistry` is filtered to prevent the agent from attempting to use element-based tools (like `click_element_by_index`).

### Tool Filtering
The system identifies "disabled tools" based on the absence of an accessibility tree. Functions that require element resolution are stripped from the registry before being presented to the LLM [mobilerun/agent/droid/droid_agent.py:10](). Only coordinate-based actions like `click_at`, `click_area`, and `swipe` remain active [tests/test_visual_remote_connection.py:11-12]().

### Visual Grid Overlay
To assist the model in precise coordinate selection, screenshots are often processed using `resize_image_to_max_side_with_grid` [tests/test_visual_remote_connection.py:20](). This overlays a non-intrusive coordinate grid on the image, providing visual anchors for the LLM to estimate pixel values for `(x, y)` coordinates.

### System Flow: Vision-Only Execution
The following diagram illustrates how the `MobileAgent` configures itself when `vision_only` is enabled via the CLI.

**Diagram: Vision-Only Initialization Flow**
```mermaid
graph TD
    subgraph "CLI Layer"
        CLI["main.py:run_command"] -- "--vision-only" --> Config["MobileConfig"]
    end

    subgraph "Agent Initialization"
        Config -- "vision_only=True" --> Agent["MobileAgent"]
        Agent -- "init" --> State["MobileAgentState"]
    end

    subgraph "State Provider Selection"
        Agent -- "if vision_only" --> Provider["ScreenshotOnlyStateProvider"]
        Provider -- "get_state()" --> UIState["UIState (elements=[])"]
    end

    subgraph "Tool Registry"
        Agent -- "filter" --> Registry["ToolRegistry"]
        Registry -- "remove" --> ElementTools["Element-based Tools"]
        Registry -- "keep" --> CoordTools["Coordinate-based Tools"]
    end

    UIState --> Prompt["LLM Prompt (Screenshot + Grid)"]
    CoordTools --> Prompt
```
**Sources:** [tests/test_vision_only_run_cli.py:103-136](), [mobilerun/tools/ui/screenshot_provider.py:39-40](), [mobilerun/agent/droid/droid_agent.py:10]().

## Implementation Details

### Coordinate Scaling Logic
The `ScreenshotOnlyStateProvider` ensures that when the LLM provides a coordinate based on the resized image it sees, that coordinate is correctly scaled for the driver.

```python
# From mobilerun/tools/ui/screenshot_provider.py
coordinate_scale_x = input_width / screen_width
coordinate_scale_y = input_height / screen_height
```
[mobilerun/tools/ui/screenshot_provider.py:69-70]()

### Driver Capability Mapping
The `VisualRemoteDriver` maps its internal capabilities to standard `mobilerun` tool names to ensure compatibility with the `ToolRegistry`.

**Diagram: VisualRemoteDriver Capability Mapping**
```mermaid
graph LR
    subgraph "Remote Backend (HTTP)"
        RB["/devices Response"]
    end

    subgraph "VisualRemoteDriver"
        RB -- "capabilities.tap" --> DT["tap()"]
        RB -- "capabilities.swipe" --> DS["swipe()"]
        RB -- "capabilities.type_text" --> DI["input_text()"]
    end

    subgraph "Tool System"
        DT --> AT["click_at"]
        DS --> AS["swipe"]
        DI --> AI["type_text"]
    end
```
**Sources:** [tests/test_visual_remote_connection.py:96-106](), [mobilerun/tools/driver/visual_remote.py:21-25]().

### Summary of Screenshot-Only Prompting
When active, the system prompt explicitly instructs the model to:
*   **Prefer `click_at`**: Target the center of visible controls [mobilerun/tools/ui/screenshot_provider.py:50-52]().
*   **Handle Edge Cases**: Scroll partially visible rows toward the middle before interacting [mobilerun/tools/ui/screenshot_provider.py:53-55]().
*   **Avoid Repetition**: If a tap fails to change the state, do not repeat the same coordinate [mobilerun/tools/ui/screenshot_provider.py:55-57]().

**Sources:** [mobilerun/tools/ui/screenshot_provider.py:41-60]().

---

# Page: UI State and Accessibility Tree

# UI State and Accessibility Tree

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobilerun/agent/executor/executor_agent.py](mobilerun/agent/executor/executor_agent.py)
- [mobilerun/agent/manager/manager_agent.py](mobilerun/agent/manager/manager_agent.py)
- [mobilerun/agent/manager/stateless_manager_agent.py](mobilerun/agent/manager/stateless_manager_agent.py)
- [mobilerun/tools/helpers/images.py](mobilerun/tools/helpers/images.py)
- [mobilerun/tools/ui/__init__.py](mobilerun/tools/ui/__init__.py)
- [mobilerun/tools/ui/provider.py](mobilerun/tools/ui/provider.py)
- [mobilerun/tools/ui/state.py](mobilerun/tools/ui/state.py)

</details>



This page details how `mobilerun` captures, processes, and resolves device UI state. It covers the `UIState` data model, the logic for converting coordinates, and the `StateProvider` interface that abstracts different platform behaviors into a unified accessibility tree for the agents.

## Overview of UI State Processing

The system transforms raw data from device drivers (like ADB or XCUITest) into a structured `UIState` object. This object is used by the `ManagerAgent` and `ExecutorAgent` to understand the screen layout and perform precise interactions.

### UI State Data Flow

The following diagram illustrates the flow from a physical device to the LLM-ready state:

**UI State Resolution Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["DeviceDriver (Android/iOS)"] -->|"fetch_state_with_retry()"| B["StateProvider"]
        B -->|"filter/format"| C["UIState"]
        C -->|"get_element_coords()"| D["Action Execution"]
        C -->|"formatted_text"| E["Agent Prompt"]
    end

    subgraph "Natural Language Space"
        F["Raw XML/JSON Tree"] -->|"TreeFilter"| G["Cleaned Tree"]
        G -->|"TreeFormatter"| H["Numbered List of Elements"]
        H -->|"LLM Analysis"| I["Selected Element Index"]
    end

    B -.->|uses| F
    C -.->|contains| H
    I -.->|triggers| D
```
Sources: [mobilerun/tools/ui/provider.py:1-15](), [mobilerun/tools/ui/state.py:1-29]()

## The UIState Data Class

The `UIState` class is a snapshot of the device's user interface at a specific moment. It encapsulates the element tree, phone status (battery, foreground app), and coordinate scaling logic.

### Key Attributes
- `elements`: A list of dictionaries representing the hierarchical accessibility tree [mobilerun/tools/ui/state.py:30]().
- `formatted_text`: The string representation of the UI tree (usually numbered) injected into agent prompts [mobilerun/tools/ui/state.py:31]().
- `coordinate_scale_x/y`: Multipliers used to map logical UI coordinates to physical device pixels [mobilerun/tools/ui/state.py:37-38]().

### Element Coordinate Resolution
The system resolves element locations using a recursive search by index:
1. **`get_element(index)`**: Recursively traverses the `elements` list to find a matching ID [mobilerun/tools/ui/state.py:42-44]().
2. **`get_element_coords(index)`**: Extracts the `bounds` string (format: `left,top,right,bottom`) and calculates the center point `(x, y)` [mobilerun/tools/ui/state.py:46-81]().
3. **`convert_point(x, y)`**: Applies scaling or normalization (converting 0-1000 model coordinates back to absolute pixels) [mobilerun/tools/ui/state.py:135-142]().

### Overlap Handling: get_clear_point
To handle cases where UI elements are partially obscured by floating buttons or overlays, `UIState` implements `get_clear_point(index)`.
- It identifies "blockers" (elements with a higher index that overlap the target's bounds) [mobilerun/tools/ui/state.py:118-127]().
- It uses `find_clear_point` from geometry helpers to find a valid tap target within the element's bounds that is not covered by any blocker [mobilerun/tools/ui/state.py:128-133]().

Sources: [mobilerun/tools/ui/state.py:15-142]()

## StateProvider Interface

The `StateProvider` orchestrates the retrieval and transformation of state. It acts as the bridge between a `DeviceDriver` and the `UIState` model.

**State Provider Architecture**
```mermaid
classDiagram
    class StateProvider {
        +DeviceDriver driver
        +get_state() UIState*
    }
    class AndroidStateProvider {
        +TreeFilter tree_filter
        +TreeFormatter tree_formatter
        +_recover_portal()
        +get_state() UIState
    }
    class IOSStateProvider {
        +get_state() UIState
    }
    class ScreenshotOnlyStateProvider {
        +get_state() UIState
    }

    StateProvider <|-- AndroidStateProvider
    StateProvider <|-- IOSStateProvider
    StateProvider <|-- ScreenshotOnlyStateProvider
    AndroidStateProvider ..> UIState : creates
```
Sources: [mobilerun/tools/ui/provider.py:125-160](), [mobilerun/tools/ui/__init__.py:1-16]()

### Robustness and Recovery
The `AndroidStateProvider` implements a sophisticated retry mechanism to handle intermittent accessibility service failures:
- **`fetch_state_with_retry`**: Executes up to 7 attempts with exponential backoff (total ~29s) [mobilerun/tools/ui/provider.py:25-41]().
- **`_recover_portal`**: If state retrieval fails repeatedly (after 5 attempts), the provider attempts to restart the Portal accessibility service and TCP socket server on the device [mobilerun/tools/ui/provider.py:162-192]().

## Coordinate Scaling and Grids

When vision-based agents are used, coordinates must be mapped between the LLM's visual space and the device's input space.

### Image Scaling
Images are resized so their longest side does not exceed `MODEL_SCREENSHOT_MAX_SIDE` (default 2048) [mobilerun/tools/helpers/images.py:10-35](). This ensures consistent performance across different screen densities.

### Coordinate Grid Overlay
For `ScreenshotOnlyStateProvider` or when visual debugging is enabled, `mobilerun` overlays a coordinate grid on the screenshot.
- **`resize_image_to_max_side_with_grid`**: Resizes the image and draws a grid with labels (e.g., `x=100`, `y=200`) [mobilerun/tools/helpers/images.py:57-75]().
- **`_draw_coordinate_grid`**: Draws major and minor grid lines to help the vision model accurately identify tap locations [mobilerun/tools/helpers/images.py:78-122]().

Sources: [mobilerun/tools/helpers/images.py:10-122](), [mobilerun/agent/executor/executor_agent.py:140-146]()

## Accessibility Tree Filters

The complexity of the UI tree is managed via filters and formatters before being sent to the LLM.

- **Concise vs. Detailed**: `TreeFilter` implementations remove non-interactive elements (like layout containers) or elements without text/descriptions to reduce token usage.
- **Stealth Mode**: `StealthUIState` is used when "Stealth Mode" is active, potentially altering how elements are reported to avoid detection or simplify the view [mobilerun/tools/ui/state.py:16]().
- **Formatting**: The `TreeFormatter` converts the filtered tree into a numbered text list, which allows the agent to refer to elements by simple integer indices [mobilerun/tools/ui/provider.py:158]().

Sources: [mobilerun/tools/ui/provider.py:150-160](), [mobilerun/agent/manager/manager_agent.py:102-108]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/cli.mdx](docs/guides/cli.mdx)
- [docs/guides/overview.mdx](docs/guides/overview.mdx)
- [docs/sdk/configuration.mdx](docs/sdk/configuration.mdx)
- [mobilerun/config_example.yaml](mobilerun/config_example.yaml)
- [mobilerun/config_manager/config_manager.py](mobilerun/config_manager/config_manager.py)
- [mobilerun/config_manager/loader.py](mobilerun/config_manager/loader.py)
- [mobilerun/tools/driver/__init__.py](mobilerun/tools/driver/__init__.py)
- [mobilerun/tools/driver/visual_remote.py](mobilerun/tools/driver/visual_remote.py)
- [mobilerun/tools/helpers/__init__.py](mobilerun/tools/helpers/__init__.py)

</details>



The Mobilerun configuration system is a multi-layered hierarchy designed to manage agent behavior, LLM provider settings, device connections, and security credentials. It utilizes a versioned YAML structure with support for environment variable overrides and automatic migrations.

### Configuration Hierarchy

Mobilerun resolves configuration through a specific order of precedence, managed by the `ConfigLoader` [mobilerun/config_manager/loader.py:22-25]().

1.  **CLI Flags**: Explicit arguments passed to `mobilerun run` (e.g., `--reasoning`, `--provider`).
2.  **Explicit Path**: A config file path provided via the `--config` flag or the `config_path` argument in `MobileConfig.load()`.
3.  **Environment Variables**: `MOBILERUN_CONFIG` (or the legacy `DROIDRUN_CONFIG`) [mobilerun/config_manager/loader.py:48-57]().
4.  **User Config**: The default user-level file located at `~/.config/mobilerun/config.yaml` [mobilerun/config_manager/loader.py:33-34]().
5.  **Package Defaults**: If no file is found, Mobilerun initializes a default configuration [mobilerun/config_manager/loader.py:88-92]().

#### Configuration Flow
The following diagram illustrates how the `ConfigLoader` interacts with the `MobileConfig` dataclass and external files to provide settings to the `MobileAgent`.

**Diagram: Configuration Loading Pipeline**
```mermaid
graph TD
    subgraph "Filesystem Space"
        YAML["config.yaml"]
        ENV[".env / Shell Vars"]
    end

    subgraph "Code Entity Space"
        CL["ConfigLoader"]
        MC["MobileConfig"]
        LLMP["LLMProfile"]
        MA["MobileAgent"]
    end

    CL -- "1. reads" --> YAML
    CL -- "2. migrates" --> CL
    CL -- "3. instantiates" --> MC
    MC -- "contains" --> LLMP
    MA -- "consumes" --> MC
    LLMP -- "resolves keys from" --> ENV
```
Sources: [mobilerun/config_manager/loader.py:37-64](), [mobilerun/config_manager/config_manager.py:205-212](), [docs/sdk/configuration.mdx:15-19]()

---

### Core Configuration Classes

The system is built around the `MobileConfig` dataclass, which aggregates several specialized sub-configs.

| Class | Purpose | Key Fields |
| :--- | :--- | :--- |
| `MobileConfig` | Root container for all settings. | `agent`, `llm_profiles`, `device`, `tools` |
| `AgentConfig` | Global agent behavior settings. | `max_steps`, `reasoning`, `vision_only` |
| `LLMProfile` | Provider-specific model settings. | `provider`, `model`, `temperature`, `api_key_source` |
| `DeviceConfig` | Hardware and driver settings. | `serial`, `platform`, `control_backend`, `use_tcp` |
| `ToolsConfig` | Tool availability and constraints. | `disabled_tools`, `stealth` |
| `TracingConfig` | Observability and telemetry. | `enabled`, `provider` (phoenix/langfuse) |

For a full field reference, see **[MobileConfig Schema and YAML Reference](#4.1)**.

Sources: [mobilerun/config_manager/config_manager.py:15-209](), [docs/sdk/configuration.mdx:50-192]()

---

### LLM Profiles and Credential Management

Mobilerun uses `LLMProfile` objects to decouple agent roles from specific providers. This allows a `ManagerAgent` to use one provider (e.g., Anthropic) while the `ExecutorAgent` uses another (e.g., Google Gemini) [mobilerun/config_example.yaml:70-115]().

#### Key Resolution
API keys are resolved via the `api_key_source` field, which can be set to `auto`, `env`, or `file` [mobilerun/config_manager/config_manager.py:22]().
*   **OAuth Support**: For providers like GoogleGenAI or Anthropic using OAuth, the `auth_mode` is set to `oauth`, and credentials are managed via specialized files rather than simple API keys [mobilerun/config_manager/config_manager.py:46-47]().

#### Secret Management
For sensitive data used *within* tasks (e.g., login passwords), Mobilerun provides a `CredentialManager` interface. This allows agents to use the `type_secret` tool without exposing the actual plaintext in logs or traces.

For details on managing keys and secrets, see **[Credential and Secret Management](#4.2)**.

Sources: [mobilerun/config_manager/config_manager.py:16-73](), [mobilerun/config_example.yaml:185-190]()

---

### CLI Overrides and Dynamic Configuration

The CLI provides a convenient way to override `config.yaml` settings for a single execution.

**Diagram: CLI to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space (CLI)"
        CMD["mobilerun run 'task'"]
        FLAG_R["--reasoning"]
        FLAG_V["--vision-only"]
        FLAG_P["--provider OpenAI"]
    end

    subgraph "Code Entity Space"
        AC["AgentConfig.reasoning"]
        AC_VO["AgentConfig.vision_only"]
        LLM["LLMProfile.provider"]
    end

    FLAG_R --> AC
    FLAG_V --> AC_VO
    FLAG_P --> LLM
```
Sources: [docs/guides/cli.mdx:39-55](), [mobilerun/config_manager/config_manager.py:110-123]()

### Related Pages
*   **[MobileConfig Schema and YAML Reference](#4.1)**: Exhaustive list of all YAML keys and their Python dataclass equivalents.
*   **[Credential and Secret Management](#4.2)**: Detailed guide on `credentials.yaml`, OAuth flows, and the `CredentialManager`.

---

# Page: MobileConfig Schema and YAML Reference

# MobileConfig Schema and YAML Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/cli.mdx](docs/guides/cli.mdx)
- [docs/sdk/configuration.mdx](docs/sdk/configuration.mdx)
- [mobilerun/config_example.yaml](mobilerun/config_example.yaml)
- [mobilerun/config_manager/__init__.py](mobilerun/config_manager/__init__.py)
- [mobilerun/config_manager/config_manager.py](mobilerun/config_manager/config_manager.py)
- [mobilerun/tools/driver/__init__.py](mobilerun/tools/driver/__init__.py)
- [mobilerun/tools/driver/visual_remote.py](mobilerun/tools/driver/visual_remote.py)
- [mobilerun/tools/helpers/__init__.py](mobilerun/tools/helpers/__init__.py)

</details>



The configuration system in `mobilerun` is centered around the `MobileConfig` dataclass, which serves as a unified schema for orchestrating agents, device drivers, and external integrations. It provides a type-safe structure for the `config.yaml` file, supports environment variable resolution for sensitive keys, and includes a migration system to handle schema updates.

## Configuration Hierarchy and Data Flow

Configuration flows from the `config.yaml` file through the `ConfigLoader` and into the `MobileAgent`. The system uses `PathResolver` to handle relative paths for prompts and app cards, ensuring consistency regardless of the current working directory.

### Configuration Lifecycle Diagram

"Configuration Loading and Injection"
```mermaid
graph TD
    YAML["config.yaml"] -- "ConfigLoader.load()" --> MC["MobileConfig (Dataclass)"]
    ENV["Environment Variables"] -- "API_KEY_ENV_VARS" --> MC
    CLI["CLI Flags"] -- "Override" --> MC
    
    MC --> AC["AgentConfig"]
    MC --> DC["DeviceConfig"]
    MC --> TC["ToolsConfig"]
    
    AC --> MA["MobileAgent"]
    DC --> DD["DeviceDriver (Android/iOS)"]
    TC --> TR["ToolRegistry"]
```
Sources: [mobilerun/config_manager/config_manager.py:205-215](), [mobilerun/config_manager/loader.py:17-17](), [docs/sdk/configuration.mdx:15-19]()

## MobileConfig Schema Reference

The `MobileConfig` object is composed of several specialized sub-configs.

### AgentConfig
The `AgentConfig` governs the high-level behavior of the `MobileAgent` and its sub-agents.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `max_steps` | `int` | `15` | Maximum steps per task execution. |
| `reasoning` | `bool` | `False` | Enable Manager/Executor planning mode. |
| `streaming` | `bool` | `True` | Stream LLM responses to the console. |
| `vision_only` | `bool` | `False` | Use screenshots only (no accessibility tree). |
| `after_sleep_action` | `float` | `1.0` | Seconds to wait after an action for UI updates. |
| `wait_for_stable_ui` | `float` | `0.3` | Seconds to wait for UI stabilization. |
| `use_normalized_coordinates` | `bool` | `False` | Use 0-1000 range instead of absolute pixels. |

Sources: [mobilerun/config_manager/config_manager.py:110-123](), [mobilerun/config_example.yaml:7-24]()

#### Sub-Agent Configurations
- **FastAgentConfig**: Configures the direct execution agent. Fields include `vision` (bool), `parallel_tools` (bool), and paths for `system_prompt` and `user_prompt`. [mobilerun/config_manager/config_manager.py:77-81]()
- **ManagerConfig**: Configures the planning agent. Includes `stateless` (bool) mode which rebuilds context each turn. [mobilerun/config_manager/config_manager.py:85-89]()
- **ExecutorConfig**: Configures the action execution agent in reasoning mode. [mobilerun/config_manager/config_manager.py:92-95]()

### DeviceConfig
Controls the hardware abstraction layer.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `serial` | `str \| None` | `None` | Device serial or IP address. |
| `control_backend` | `str \| None` | `None` | `visual-remote` or platform default. |
| `use_tcp` | `bool` | `False` | Use TCP/IP instead of ADB/USB. |
| `platform` | `str` | `"android"` | `"android"` or `"ios"`. |
| `auto_setup` | `bool` | `True` | Auto-install Portal APK on Android. |

Sources: [mobilerun/config_manager/config_manager.py:139-147](), [docs/sdk/configuration.mdx:122-130]()

### ToolsConfig and Stealth Mode
The `ToolsConfig` allows for disabling specific tools and enabling "Stealth Mode" for human-like interaction.

- **`disabled_tools`**: A list of tool names (e.g., `click_at`, `long_press_at`) that the agent is forbidden from using. [mobilerun/config_manager/config_manager.py:189-194]()
- **`stealth`**: When `True`, the `StealthDriver` adds randomized delays and coordinate jitter to mimic human behavior. [mobilerun/tools/driver/stealth.py:8-18]()

## LLM Profiles and Environment Resolution

`LLMProfile` objects define how different agents connect to model providers.

### Profile Structure
```python
@dataclass
class LLMProfile:
    provider: str = "GoogleGenAI"
    model: str = "gemini-3.1-flash-lite-preview"
    temperature: float = 0.2
    api_key_source: Literal["auto", "env", "file"] = "auto"
    base_url: Optional[str] = None
    kwargs: Dict[str, Any] = field(default_factory=dict)
```
Sources: [mobilerun/config_manager/config_manager.py:16-28]()

### API Key Resolution Logic
The `to_load_llm_kwargs()` method resolves API keys based on the `api_key_source`:
1. **`env`**: Only looks at shell environment variables (e.g., `OPENAI_API_KEY`). [mobilerun/config_manager/config_manager.py:57-58]()
2. **`file`**: Only looks at the saved `.env` file managed by `mobilerun`. [mobilerun/config_manager/config_manager.py:59-60]()
3. **`auto`**: Prioritizes the saved file, then falls back to the shell environment. [mobilerun/config_manager/config_manager.py:61-62]()

## Integration Configurations

### MCPConfig (Model Context Protocol)
Enables connection to external MCP servers to extend agent tools.
- **`enabled`**: Global toggle for MCP.
- **`servers`**: A dictionary of `MCPServerConfig` defining the `command`, `args`, and an optional `prefix` for tool names.
Sources: [mobilerun/mcp/config.py:11-20](), [mobilerun/config_example.yaml:194-205]()

### Tracing and Telemetry
- **TracingConfig**: Supports `phoenix` and `langfuse`. It handles credentials for Langfuse via `langfuse_secret_key` and `langfuse_public_key`. [mobilerun/config_manager/config_manager.py:158-170]()
- **TelemetryConfig**: Simple toggle (`enabled: true/false`) for anonymous usage reporting. [mobilerun/config_manager/config_manager.py:151-154]()

## Migration and Versioning

The `config.yaml` includes a `_version` field. The `ConfigLoader` checks this version during initialization. If the version is outdated, it raises an `OutdatedConfigError`, prompting the system to migrate or regenerate the configuration to match the current dataclass schema.

"Configuration Schema to Code Mapping"
```mermaid
classDiagram
    class MobileConfig {
        +AgentConfig agent
        +Dict llm_profiles
        +DeviceConfig device
        +ToolsConfig tools
        +TracingConfig tracing
    }
    class AgentConfig {
        +int max_steps
        +bool reasoning
        +FastAgentConfig fast_agent
    }
    class LLMProfile {
        +str provider
        +str model
        +to_load_llm_kwargs()
    }
    MobileConfig *-- AgentConfig
    MobileConfig *-- LLMProfile
    MobileConfig *-- DeviceConfig
```
Sources: [mobilerun/config_manager/config_manager.py:205-215](), [mobilerun/config_manager/loader.py:17-25]()

### Path Resolution
The `PathResolver` utility is used by `AgentConfig` to locate prompt templates. It ensures that paths like `config/prompts/fast_agent/system.jinja2` are resolved correctly relative to the package installation or the local configuration directory.
Sources: [mobilerun/config_manager/config_manager.py:125-135](), [mobilerun/config_manager/path_resolver.py:10-15]()

---

# Page: Credential and Secret Management

# Credential and Secret Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/prompts.mdx](docs/concepts/prompts.mdx)
- [docs/features/credentials.mdx](docs/features/credentials.mdx)
- [docs/features/custom-variables.mdx](docs/features/custom-variables.mdx)
- [docs/features/structured-output.mdx](docs/features/structured-output.mdx)
- [docs/sdk/droid-agent.mdx](docs/sdk/droid-agent.mdx)
- [mobilerun/config_example.yaml](mobilerun/config_example.yaml)
- [mobilerun/config_manager/config_manager.py](mobilerun/config_manager/config_manager.py)
- [mobilerun/tools/driver/__init__.py](mobilerun/tools/driver/__init__.py)
- [mobilerun/tools/driver/visual_remote.py](mobilerun/tools/driver/visual_remote.py)
- [mobilerun/tools/helpers/__init__.py](mobilerun/tools/helpers/__init__.py)

</details>



The Credential and Secret Management system provides a secure mechanism for storing and injecting sensitive information—such as passwords, API keys, and tokens—into automated workflows. By abstracting secrets behind a `CredentialManager` interface, the system ensures that agents only interact with "Secret IDs" rather than raw values, preventing accidental exposure in logs or LLM traces [docs/features/credentials.mdx:6-12]().

## Architectural Overview

The system is built around an abstract interface that allows for various storage backends, ranging from simple in-memory dictionaries to persistent YAML files or custom cloud-based secret managers.

### Data Flow: Secret Injection

The following diagram illustrates how a secret moves from storage to the target device without being exposed to the LLM's reasoning space.

**Diagram: Secret Resolution and Injection Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        [LLM_Agent] -- "Selects Action" --> [type_secret_ID]
    end

    subgraph "Code Entity Space (Python)"
        [MobileAgent:21-58] -- "init" --> [CredentialManager:222-241]
        [type_secret_ID] -- "Calls" --> [ToolRegistry]
        [ToolRegistry] -- "Invokes" --> [type_secret_function]
        [type_secret_function] -- "resolve_key(ID)" --> [CredentialManager:222-241]
        [CredentialManager:222-241] -- "Raw Value" --> [DeviceDriver:38-58]
    end

    subgraph "Hardware Space"
        [DeviceDriver:38-58] -- "input_text(stealth=True)" --> [Mobile_Device]
    end

    [LLM_Agent] -. "Only sees ID" .-> [type_secret_ID]
```
Sources: `docs/sdk/droid-agent.mdx`, `docs/features/credentials.mdx`, `mobilerun/tools/driver/visual_remote.py`

## The CredentialManager Interface

The `CredentialManager` is an abstract base class that defines how secrets are retrieved and listed.

### Key Functions
*   `resolve_key(key: str) -> str`: Retrieves the raw secret value associated with a specific ID [docs/features/credentials.mdx:228-230]().
*   `get_keys() -> list[str]`: Returns a list of all available secret IDs to be injected into the agent's prompt [docs/features/credentials.mdx:232-234]().

### Implementations

1.  **In-Memory (Dictionary):** Used when passing a `dict` directly to the `MobileAgent` constructor. Ideal for ephemeral SDK usage [docs/features/credentials.mdx:16-41]().
2.  **FileCredentialManager:** Loads secrets from a structured YAML file. This is the default implementation used when `credentials.enabled` is set to `true` in `config.yaml` [mobilerun/config_manager/config_manager.py:197-203](), [docs/features/credentials.mdx:43-66]().
3.  **Custom Managers:** Users can extend the base class to integrate with services like AWS Secrets Manager or HashiCorp Vault [docs/features/credentials.mdx:217-241]().

Sources: `docs/features/credentials.mdx`, `mobilerun/config_manager/config_manager.py`

## Configuration and YAML Format

### credentials.yaml
The `FileCredentialManager` expects a YAML file with a `secrets` root key. Secrets can be defined as simple strings or as objects with an `enabled` flag [docs/features/credentials.mdx:47-66]().

```yaml
secrets:
  # Object format
  GMAIL_PASSWORD:
    value: "password123"
    enabled: true

  # Simple string format (always enabled)
  API_KEY: "sk-abcdef12345"
```

### MobileConfig Integration
Credential management is toggled via the `CredentialsConfig` dataclass within the main `MobileConfig` [mobilerun/config_manager/config_manager.py:197-203]().

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `enabled` | `bool` | `False` | Enables the credential system and `type_secret` tool. |
| `file_path` | `str` | `config/credentials.yaml` | Path to the YAML secrets file. |

Sources: `mobilerun/config_manager/config_manager.py`, `mobilerun/config_example.yaml`, `docs/features/credentials.mdx`

## The type_secret Tool

When credentials are enabled, the `type_secret` tool is automatically registered in the `ToolRegistry`. This tool allows the agent to interact with input fields using a `secret_id` instead of plain text [docs/features/credentials.mdx:93-116]().

**Tool Execution Flow**
```mermaid
sequenceDiagram
    participant A as Agent (LLM)
    participant R as ToolRegistry
    participant C as CredentialManager
    participant D as DeviceDriver

    A->>R: action: "type_secret", secret_id: "MY_PASS", index: 5
    R->>C: resolve_key("MY_PASS")
    C-->>R: "raw_password_123"
    R->>D: input_text("raw_password_123", stealth=True)
    Note over D: Text sent to device via ADB/HTTP
```
Sources: `docs/features/credentials.mdx`, `mobilerun/tools/driver/visual_remote.py`

## Prompt Injection

To enable the agent to use credentials, the `MobileAgent` injects the list of available `secret_ids` into the system prompts of all sub-agents (Manager, Executor, and FastAgent) [docs/concepts/prompts.mdx:44-82]().

### Template Variables
The following variables are available in Jinja2 templates:
*   `available_secrets`: A list of strings containing the IDs (keys) of all enabled credentials [docs/concepts/prompts.mdx:55, 68, 75]().

### Prompt Usage Example
In a custom `manager_system` prompt, the available secrets can be listed to guide the agent:
```jinja2
{% if available_secrets %}
Available credentials for login:
{{ available_secrets | join(', ') }}
Use the 'type_secret' tool to enter these.
{% endif %}
```
Sources: `docs/concepts/prompts.mdx`, `docs/features/custom-variables.mdx`

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compat/pyproject.toml](compat/pyproject.toml)
- [mobilerun/agent/usage.py](mobilerun/agent/usage.py)
- [mobilerun/agent/utils/llm_picker.py](mobilerun/agent/utils/llm_picker.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



The `mobilerun` framework provides a unified interface for interacting with various Large Language Model (LLM) providers. It leverages `llama-index` as the underlying integration layer while providing specialized factory methods, OAuth authentication flows, and token usage tracking tailored for mobile automation tasks.

## LLM Provider Support

`mobilerun` supports a wide array of LLM providers through a centralized factory pattern. This allows the system to switch between providers like OpenAI, Anthropic, and Google Gemini with minimal configuration changes.

The system supports both standard API-key-based providers and modern OAuth-based enterprise integrations. Legacy shims are included to route providers like DeepSeek and MiniMax through the `OpenAILike` interface with pre-configured endpoints.

### Supported Providers and Mapping

| Provider Name | Code Entity | File Path |
| :--- | :--- | :--- |
| **OpenAI** | `OpenAIResponses` | [mobilerun/agent/utils/llm_picker.py:70-71]() |
| **Anthropic** | `Anthropic` | [mobilerun/agent/utils/llm_picker.py:84-86]() |
| **Google Gemini** | `GoogleGenAI` | [mobilerun/agent/utils/llm_picker.py:78-80]() |
| **Ollama** | `Ollama` | [mobilerun/agent/utils/llm_picker.py:81-83]() |
| **OpenAI-Like** | `OpenAILike` | [mobilerun/agent/utils/llm_picker.py:72-74]() |
| **DeepSeek** | `OpenAILike` (Shim) | [mobilerun/agent/utils/llm_picker.py:57-66]() |

For detailed setup instructions for each provider, see [LLM Provider Setup and load_llm Factory](#5.1).

**Sources:** [mobilerun/agent/utils/llm_picker.py:15-18](), [mobilerun/agent/utils/llm_picker.py:49-94](), [pyproject.toml:20-24]()

---

## LLM Initialization Logic

The initialization of LLMs is handled by the `load_llm` factory function. This function acts as a dispatcher that maps string identifiers to `llama-index` LLM classes. For complex multi-agent setups (e.g., separating reasoning and execution), `load_llms_from_profiles` allows bulk loading of LLMs from a `MobileConfig` object.

### LLM Factory Flow

This diagram illustrates how the `load_llm` function bridges the high-level configuration names to the concrete LLM implementations.

```mermaid
graph TD
    subgraph "Natural Language Space (Config)"
        A["provider_name: 'Anthropic'"]
        B["provider_name: 'DeepSeek'"]
        C["provider_name: 'openai_oauth'"]
    end

    subgraph "Code Entity Space (mobilerun/agent/utils/llm_picker.py)"
        D["load_llm()"]
        E["OpenAILike (with DeepSeek api_base)"]
        F["Anthropic (llama-index)"]
        G["OpenAIOAuth"]
    end

    A --> D
    B --> D
    C --> D
    D --> F
    D --> E
    D --> G
```

**Sources:** [mobilerun/agent/utils/llm_picker.py:21-31](), [mobilerun/agent/utils/llm_picker.py:101-105](), [mobilerun/agent/utils/llm_picker.py:156-159]()

---

## OAuth Authentication Flows

For enterprise environments and specific cloud providers (Google Gemini Code Assist, OpenAI, Anthropic), `mobilerun` implements OAuth 2.0 with PKCE. This removes the need for long-lived API keys and supports headless environment detection with manual code fallbacks.

These flows are encapsulated in specialized LLM classes:
- `OpenAIOAuth` [mobilerun/agent/utils/llm_picker.py:40-41]()
- `AnthropicOAuthLLM` [mobilerun/agent/utils/llm_picker.py:43-44]()
- `GeminiOAuthCodeAssistLLM` [mobilerun/agent/utils/llm_picker.py:46-47]()

For implementation details on token refresh and credential persistence, see [OAuth Authentication for LLM Providers](#5.2).

**Sources:** [mobilerun/agent/utils/llm_picker.py:38-47]()

---

## Token Usage Tracking

`mobilerun` provides built-in observability for token consumption across different providers. Because providers use varying nomenclature for tokens (e.g., `promptTokenCount` vs `input_tokens`), the `UsageResult` model and `TokenCountingHandler` normalize these metrics.

### Token Normalization Architecture

The system uses a callback mechanism to intercept LLM responses and extract usage data into a standard format.

```mermaid
graph LR
    subgraph "Provider Response (Natural Language Space)"
        PR1["Google: promptTokenCount"]
        PR2["OpenAI: input_tokens"]
        PR3["Ollama: prompt_eval_count"]
    end

    subgraph "Code Entity Space (mobilerun/agent/usage.py)"
        GU["get_usage_from_response()"]
        TCH["TokenCountingHandler"]
        UR["UsageResult (Data Model)"]
    end

    PR1 --> GU
    PR2 --> GU
    PR3 --> GU
    GU --> TCH
    TCH --> UR
```

### Key Usage Metrics
- **`request_tokens`**: Input tokens sent to the model.
- **`response_tokens`**: Tokens generated by the model.
- **`total_tokens`**: Sum of input and output.
- **`requests`**: Total count of API calls.

For details on integrating with external observability platforms, see [Token Usage Tracking and Observability](#5.3).

**Sources:** [mobilerun/agent/usage.py:28-32](), [mobilerun/agent/usage.py:53-54](), [mobilerun/agent/usage.py:115-118](), [mobilerun/agent/usage.py:202-207]()

---

# Page: LLM Provider Setup and load_llm Factory

# LLM Provider Setup and load_llm Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobilerun/__init__.py](mobilerun/__init__.py)
- [mobilerun/agent/droid/__init__.py](mobilerun/agent/droid/__init__.py)
- [mobilerun/agent/droid/state.py](mobilerun/agent/droid/state.py)
- [mobilerun/agent/providers/setup_service.py](mobilerun/agent/providers/setup_service.py)
- [mobilerun/agent/usage.py](mobilerun/agent/usage.py)
- [mobilerun/agent/utils/llm_loader.py](mobilerun/agent/utils/llm_loader.py)
- [mobilerun/agent/utils/llm_picker.py](mobilerun/agent/utils/llm_picker.py)
- [mobilerun/cli/tui/__init__.py](mobilerun/cli/tui/__init__.py)

</details>



The `mobilerun` framework utilizes a flexible LLM integration layer built on top of `llama-index`. This system provides a centralized factory for initializing diverse LLM providers, managing multi-role agent configurations via profiles, and handling provider-specific shims for specialized services like DeepSeek or MiniMax.

## LLM Initialization Architecture

The core of the LLM integration is the `load_llm` dispatch function [mobilerun/agent/utils/llm_picker.py:21-31](). It acts as a unified interface for instantiating various `llama-index` LLM classes while abstracting away provider-specific initialization logic.

### Supported Providers
The system supports a wide range of providers, including those requiring standard API keys and those using OAuth flows [mobilerun/agent/utils/llm_picker.py:15-18]():

| Provider Category | Provider Names | Implementation Class |
| :--- | :--- | :--- |
| **Standard** | `OpenAIResponses`, `Anthropic`, `GoogleGenAI`, `Ollama`, `OpenRouter` | Direct `llama-index` wrappers |
| **OAuth** | `openai_oauth`, `anthropic_oauth`, `gemini_oauth_code_assist` | Custom OAuth-enabled shims |
| **Compatibility** | `DeepSeek`, `MiniMax`, `OpenAILike` | `OpenAILike` with custom shims |

### Provider Shims and Logic
For certain providers, `load_llm` applies specific configuration shims to ensure compatibility with the `OpenAILike` interface:

*   **DeepSeek**: Automatically sets the `api_base` to `https://api.deepseek.com`, configures a default context window of 64,000 tokens, and enables function calling specifically for the `deepseek-chat` model [mobilerun/agent/utils/llm_picker.py:57-67]().
*   **MiniMax**: Routes through `OpenAILike` with the base URL set to `https://api.minimaxi.chat/v1` [mobilerun/agent/utils/llm_picker.py:50-56]().
*   **OpenAILike**: Ensures `is_chat_model` is set to `True` and maps `base_url` to `api_base` for internal consistency [mobilerun/agent/utils/llm_picker.py:72-77]().

### Data Flow: Factory Dispatch
The following diagram illustrates how `load_llm` transforms configuration parameters into a concrete `LLM` instance.

**LLM Factory Dispatch Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User Configuration (YAML/CLI)"]
    end

    subgraph "Code Entity Space"
        Picker["load_llm() in llm_picker.py"]
        OAuth["OAuth Shims (openai_oauth, etc.)"]
        Standard["llama-index Standard LLMs"]
        ShimLogic["Provider Shims (DeepSeek/MiniMax)"]
    end

    UserConfig -->|"provider_name, model, kwargs"| Picker
    Picker -->|If OAuth| OAuth
    Picker -->|If DeepSeek/MiniMax| ShimLogic
    ShimLogic --> Standard
    Picker -->|Direct Dispatch| Standard
    Standard -->|"LLM Instance"| Result["Return LLM"]
```
Sources: [mobilerun/agent/utils/llm_picker.py:21-98](), [mobilerun/agent/utils/llm_picker.py:39-47]()

---

## LLMProfile and Multi-Role Loading

In `mobilerun`, agents are often composed of multiple sub-agents (e.g., Manager, Executor, FastAgent). The `LLMProfile` data class stores the configuration for these specific roles.

### Profile Configuration
An `LLMProfile` includes fields such as `provider`, `model`, `temperature`, and `api_key_source` [mobilerun/agent/providers/setup_service.py:151-166](). Profiles are typically stored in the `MobileConfig` object [mobilerun/config_manager/config_manager.py:15]().

### The load_llms_from_profiles Factory
The `load_llms_from_profiles` function iterates through a dictionary of profiles to instantiate all required LLMs for a session [mobilerun/agent/utils/llm_picker.py:101-133](). It supports role-specific overrides, allowing a user to specify a different temperature or max token count for a `manager` vs. an `executor` [mobilerun/agent/utils/llm_picker.py:112-113]().

**Multi-Role Agent LLM Loading**
```mermaid
graph LR
    subgraph "MobileConfig Entity"
        Config["MobileConfig"]
        Profiles["llm_profiles (Dict[str, LLMProfile])"]
    end

    subgraph "Loader Logic"
        Loader["load_agent_llms() in llm_loader.py"]
        Validator["validate_llm_profiles()"]
        Factory["load_llms_from_profiles()"]
    end

    Config --> Profiles
    Profiles --> Loader
    Loader --> Validator
    Validator -->|"Check Required Roles"| Factory
    Factory -->|"manager"| LLM1["LLM Instance (GPT-4)"]
    Factory -->|"executor"| LLM2["LLM Instance (Claude-3)"]
```
Sources: [mobilerun/agent/utils/llm_loader.py:111-138](), [mobilerun/agent/utils/llm_picker.py:101-161]()

---

## Agent-Specific LLM Resolution

The `llm_loader.py` module contains logic to determine which LLM profiles are necessary based on the agent's execution mode [mobilerun/agent/utils/llm_loader.py:1-6]().

### Required Profiles by Mode
The `_get_required_profiles` function identifies the roles needed [mobilerun/agent/utils/llm_loader.py:20-43]():

*   **Reasoning Mode (`reasoning=True`)**: Requires `manager`, `executor`, and `app_opener` [mobilerun/agent/utils/llm_loader.py:33-34]().
*   **Direct Execution Mode (`reasoning=False`)**: Requires `fast_agent` and `app_opener` [mobilerun/agent/utils/llm_loader.py:36-37]().
*   **Structured Output**: If an `output_model` is provided, the `structured_output` profile is also required [mobilerun/agent/utils/llm_loader.py:39-41]().

### Custom Overrides
The `load_agent_llms` function allows a user to force a single provider/model for all roles via `custom_provider` and `custom_model` arguments, bypassing individual profile settings [mobilerun/agent/utils/llm_loader.py:140-177]().

Sources: [mobilerun/agent/utils/llm_loader.py:20-43](), [mobilerun/agent/utils/llm_loader.py:111-138]()

---

## Setup and Variant Selection

The `setup_service.py` module manages the logic for configuring these profiles during the initial setup wizard or CLI configuration.

### Provider Variants
Providers are organized into families (e.g., `openai`, `anthropic`, `zai`) [mobilerun/agent/providers/setup_service.py:9-13](). Each family has variants that define specific authentication modes (e.g., `api_key`, `oauth`, `coding_api`) [mobilerun/agent/providers/setup_service.py:44-52]().

### Role Application
When a user selects a provider during setup, `apply_selection_to_roles` propagates that selection across all relevant profiles in the `MobileConfig` [mobilerun/agent/providers/setup_service.py:169-173](). It also handles hidden role fallbacks, ensuring that if a user configures a `fast_agent`, helper roles like `app_opener` and `structured_output` inherit the same LLM settings if they are not explicitly configured [mobilerun/agent/providers/setup_service.py:200-215]().

Sources: [mobilerun/agent/providers/setup_service.py:28-38](), [mobilerun/agent/providers/setup_service.py:169-215]()

---

# Page: OAuth Authentication for LLM Providers

# OAuth Authentication for LLM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobilerun/agent/utils/oauth/anthropic_oauth_llm.py](mobilerun/agent/utils/oauth/anthropic_oauth_llm.py)
- [mobilerun/agent/utils/oauth/gemini_oauth_code_assist_llm.py](mobilerun/agent/utils/oauth/gemini_oauth_code_assist_llm.py)
- [mobilerun/agent/utils/oauth/openai_oauth_llm.py](mobilerun/agent/utils/oauth/openai_oauth_llm.py)
- [mobilerun/cli/main.py](mobilerun/cli/main.py)

</details>



This page provides a deep dive into the OAuth 2.0 + PKCE (Proof Key for Code Exchange) implementations for LLM providers that support user-session-based authentication. Mobilerun implements custom `LlamaIndex` LLM subclasses to handle the unique lifecycles of Google Gemini (Code Assist), OpenAI (ChatGPT/Codex), and Anthropic (Claude Code).

## Overview of the OAuth Lifecycle

Mobilerun uses a local HTTP server to handle OAuth callbacks and supports a manual fallback for environments where a browser cannot be automatically opened.

### The `login()` Lifecycle

The authentication process generally follows these steps:
1.  **Discovery**: The system checks for existing credentials in `credentials.yaml` or provider-specific JSON files.
2.  **PKCE Generation**: A random `code_verifier` and `code_challenge` are generated to secure the exchange.
3.  **Local Server Start**: A temporary `HTTPServer` starts on a local port (e.g., 1455) to listen for the `code`.
4.  **Authorization**: The user is directed to the provider's authorization URL via `webbrowser.open()`.
5.  **Token Exchange**: The local server receives the authorization code and exchanges it for an `access_token` and `refresh_token`.
6.  **Persistence**: Tokens are saved to the local filesystem for future sessions.

### Headless Detection and Manual Fallback
In environments like SSH, WSL, or Linux servers without a display, Mobilerun detects the lack of a browser environment using `_is_headless_environment()`. In these cases, it prints the URL for the user to visit manually and prompts for the resulting code or redirect URL.

**Sources:**
- `mobilerun/agent/utils/oauth/gemini_oauth_code_assist_llm.py:61-70` (Headless detection)
- `mobilerun/agent/utils/oauth/openai_oauth_llm.py:64-73` (Headless detection)
- `mobilerun/agent/utils/oauth/anthropic_oauth_llm.py:67-76` (Headless detection)

---

## Provider Implementation Details

### 1. Gemini (Code Assist)
The `GeminiOAuthCodeAssistLLM` class interacts with Google Cloud's Code Assist API. It uses a specific Client ID associated with the Google Cloud SDK/Cloud Code.

*   **Key Functionality**: Implements `loadCodeAssist` and `onboardUser` logic to ensure the account is provisioned for Gemini models.
*   **Headers**: Injects `x-goog-user-project` or `x-goog-project-override` if a project ID is available.

### 2. OpenAI (Codex/ChatGPT)
The `OpenAIOAuth` class facilitates access to models via the ChatGPT backend API, often used for "Codex" or internal research models.

*   **Preflight Check**: Includes a `_tls_preflight()` check to diagnose common certificate issues (e.g., expired CA certs or corporate proxies) before starting the login flow.
*   **Data Model**: Uses `OpenAIOAuthCredentials` to manage the complex token payload which includes `account_id`.

### 3. Anthropic (Claude Code)
The `AnthropicOAuthLLM` class mimics the behavior of the `claude-code` CLI.

*   **Billing Headers**: Supports `auto`, `always`, or `never` modes for injecting `anthropic-billing-parent-id`.
*   **Provider Headers**: Sends `anthropic-version`, `anthropic-beta` (typically `oauth-2025-04-20`), and `user-agent` strings that match the official Anthropic CLI.

**Sources:**
- `mobilerun/agent/utils/oauth/gemini_oauth_code_assist_llm.py:104-158` (Gemini Class Definition)
- `mobilerun/agent/utils/oauth/openai_oauth_llm.py:107-150` (TLS Preflight)
- `mobilerun/agent/utils/oauth/anthropic_oauth_llm.py:109-146` (Anthropic Class Definition)

---

## Data Flow and Persistence

The following diagram illustrates how the CLI triggers the login flow and how tokens move from the network to the filesystem.

### OAuth Authentication Flow
```mermaid
graph TD
    subgraph "User Space"
        CLI["mobilerun cli"]
    end

    subgraph "Code Entity Space"
        OAA["mobilerun.cli.oauth_actions"]
        LLM["AnthropicOAuthLLM / OpenAIOAuth / GeminiOAuthLLM"]
        CM["CredentialManager"]
        SRV["LocalOAuthCallbackHandler (http.server)"]
    end

    subgraph "External Providers"
        AUTH_SRV["Provider OAuth Endpoint"]
        TOKEN_SRV["Provider Token Endpoint"]
    end

    CLI -->|run_openai_oauth_login| OAA
    OAA -->|login| LLM
    LLM -->|start server| SRV
    LLM -->|webbrowser.open| AUTH_SRV
    AUTH_SRV -->|redirect with code| SRV
    SRV -->|return code| LLM
    LLM -->|exchange code| TOKEN_SRV
    TOKEN_SRV -->|access_token + refresh_token| LLM
    LLM -->|save_credentials| CM
    CM -->|write| FILE["credentials.yaml / .json"]
```

**Sources:**
- `mobilerun/cli/oauth_actions.py:1-42` (CLI Entry points)
- `mobilerun/agent/utils/oauth/openai_oauth_llm.py:211-285` (Login implementation)
- `mobilerun/agent/utils/oauth/gemini_oauth_code_assist_llm.py:203-277` (Login implementation)

---

## Token Refresh and Header Injection

All OAuth-based LLMs implement an automatic refresh mechanism. Before every request, the `_ensure_access_token()` method is called.

### Token Refresh Logic
| Step | Logic |
| :--- | :--- |
| **Check Expiry** | Compares `_access_token_expiry` against current time with a `refresh_buffer_seconds` (default 300s). |
| **Refresh Call** | If expired, sends `refresh_token` to the provider's `token_url` using `grant_type=refresh_token`. |
| **Update Cache** | Updates `_cached_access_token` and writes the new tokens back to the `credential_path`. |

### Provider-Specific Headers
The LLMs override the standard LlamaIndex `chat` or `complete` methods to inject authentication headers into the `requests` or `httpx` session.

```mermaid
graph LR
    subgraph "Request Pipeline"
        REQ["LLM.chat()"]
        REFRESH["_ensure_access_token()"]
        HEADERS["_get_auth_headers()"]
        SEND["Session.request()"]
    end

    REQ --> REFRESH
    REFRESH -->|if expired| REFRESH_API["Token Endpoint"]
    REFRESH --> HEADERS
    HEADERS -->|Authorization: Bearer| SEND
    
    subgraph "Provider Headers"
        G["Gemini: x-goog-user-project"]
        A["Anthropic: anthropic-beta, anthropic-version"]
        O["OpenAI: openai-organization (optional)"]
    end
    
    HEADERS -.-> G
    HEADERS -.-> A
    HEADERS -.-> O
```

**Sources:**
- `mobilerun/agent/utils/oauth/anthropic_oauth_llm.py:300-330` (Anthropic token refresh)
- `mobilerun/agent/utils/oauth/gemini_oauth_code_assist_llm.py:280-315` (Gemini token refresh)
- `mobilerun/agent/utils/oauth/anthropic_oauth_llm.py:343-365` (Anthropic header construction)
- `mobilerun/agent/utils/oauth/gemini_oauth_code_assist_llm.py:317-335` (Gemini header construction)

---

## Credential Persistence Paths

Mobilerun stores OAuth tokens in the user's configuration directory. The exact paths are managed by `credential_paths.py`.

| Provider | Default Credential Path |
| :--- | :--- |
| **Gemini** | `~/.config/mobilerun/gemini_oauth.json` |
| **OpenAI** | `~/.config/mobilerun/openai_oauth.json` |
| **Anthropic** | `~/.config/mobilerun/anthropic_oauth.json` |

When an LLM is initialized via `load_llm`, it checks these paths to reconstruct the session without requiring a new login.

**Sources:**
- `mobilerun/config_manager/credential_paths.py` (Path definitions)
- `mobilerun/agent/utils/oauth/gemini_oauth_code_assist_llm.py:30-39` (Default path constants)
- `mobilerun/agent/utils/oauth/openai_oauth_llm.py:37-41` (Default path constants)
- `mobilerun/agent/utils/oauth/anthropic_oauth_llm.py:30-38` (Default path constants)

---

# Page: Token Usage Tracking and Observability

# Token Usage Tracking and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/tracing.mdx](docs/features/tracing.mdx)
- [mobilerun/agent/usage.py](mobilerun/agent/usage.py)
- [mobilerun/agent/utils/llm_picker.py](mobilerun/agent/utils/llm_picker.py)
- [mobilerun/agent/utils/signatures.py](mobilerun/agent/utils/signatures.py)

</details>



This page documents the mechanisms used by `mobilerun` to monitor LLM consumption, track token costs across different providers, and integrate with external observability platforms like Arize Phoenix and Langfuse.

## Token Usage Tracking

The system utilizes a specialized callback mechanism to capture token metrics from LLM responses. Since different providers (OpenAI, Anthropic, Google) use different naming conventions for token counts, `mobilerun` provides a normalization layer to provide a consistent `UsageResult` [mobilerun/agent/usage.py:28-32]().

### TokenCountingHandler

The `TokenCountingHandler` is a LlamaIndex-compatible `BaseCallbackHandler` that intercepts `CBEventType.LLM` events to extract usage metadata [mobilerun/agent/usage.py:115-125]().

**Key Functions:**
*   `create_tracker(llm)`: Detects the provider class name and returns a configured handler [mobilerun/agent/usage.py:202-208]().
*   `get_usage_from_response(provider, chat_rsp)`: The core normalization logic that maps provider-specific fields to a standard `UsageResult` [mobilerun/agent/usage.py:53-112]().
*   `llm_callback(llm, *handlers)`: A context manager that temporarily attaches handlers to an LLM instance [mobilerun/agent/usage.py:193-200]().

### Per-Provider Normalization

The following table describes how `mobilerun` maps raw provider responses to the unified `UsageResult` schema:

| Provider | Input Field(s) | Output Field(s) | File Reference |
| :--- | :--- | :--- | :--- |
| **Google/Gemini** | `promptTokenCount`, `candidatesTokenCount` | `request_tokens`, `response_tokens` | [mobilerun/agent/usage.py:65-68]() |
| **OpenAI (Native)** | `input_tokens`, `output_tokens` | `request_tokens`, `response_tokens` | [mobilerun/agent/usage.py:87-88]() |
| **OpenAILike** | `prompt_tokens`, `completion_tokens` | `request_tokens`, `response_tokens` | [mobilerun/agent/usage.py:77-78]() |
| **Anthropic** | `input_tokens`, `output_tokens` | `request_tokens`, `response_tokens` | [mobilerun/agent/usage.py:94-95]() |
| **Ollama** | `prompt_eval_count`, `eval_count` | `request_tokens`, `response_tokens` | [mobilerun/agent/usage.py:104-105]() |

### Data Flow: Usage Tracking

The following diagram illustrates how a `ChatResponse` is processed by the `TokenCountingHandler`.

**Token Usage Normalization Flow**
```mermaid
graph TD
    subgraph "LlamaIndex Execution"
        A["LLM.chat()"] --> B["ChatResponse (raw)"]
        B --> C["TokenCountingHandler.on_event_end()"]
    end

    subgraph "mobilerun/agent/usage.py"
        C --> D["get_usage_from_response()"]
        D --> E{Provider Type?}
        E -- "Gemini" --> F["Map usageMetadata"]
        E -- "OpenAI" --> G["Map CompletionUsage"]
        E -- "Anthropic" --> H["Map usage dict"]
        
        F --> I["UsageResult"]
        G --> I
        H --> I
        
        I --> J["Update Accumulators (total_tokens, etc.)"]
    end
```
Sources: [mobilerun/agent/usage.py:53-112](), [mobilerun/agent/usage.py:165-172]()

## Tracing and Observability

`mobilerun` supports real-time execution tracing via external providers. This is controlled via the `TracingConfig` in `MobileConfig` [docs/features/tracing.mdx:63-65]().

### Arize Phoenix Integration

Arize Phoenix is the default open-source observability platform for `mobilerun`. It provides a local web UI to inspect prompts, responses, and tool calls.

*   **Activation**: Enabled via `--tracing` CLI flag or `config.yaml` [docs/features/tracing.mdx:54-65]().
*   **Configuration**: Uses environment variables `phoenix_url` (default: `http://0.0.0.0:6006`) and `phoenix_project_name` [docs/features/tracing.mdx:91-99]().
*   **Visibility**: Captures LLM calls, agent workflow steps (Manager/Executor/FastAgent), and tool results [docs/features/tracing.mdx:81-85]().

### Langfuse Integration

Langfuse is supported for production-grade monitoring, including cost tracking and session management.

*   **Setup**: Requires `LANGFUSE_SECRET_KEY`, `LANGFUSE_PUBLIC_KEY`, and `LANGFUSE_HOST` [docs/features/tracing.mdx:120-123]().
*   **Advanced Features**: Supports `langfuse_user_id` for tracking specific users and `langfuse_session_id` for grouping agent runs [docs/features/tracing.mdx:131-135]().

### Observability Architecture

This diagram shows how `MobileAgent` connects the LLM providers to the observability backends.

**Tracing and Callback Architecture**
```mermaid
graph LR
    subgraph "Agent Core"
        MA["MobileAgent"]
        LLM["LLM Instance (load_llm)"]
    end

    subgraph "Observability Layer"
        TCH["TokenCountingHandler"]
        PHX["Arize Phoenix Exporter"]
        LGF["Langfuse Callback"]
    end

    subgraph "External Services"
        S1["http://localhost:6006"]
        S2["cloud.langfuse.com"]
    end

    MA --> LLM
    LLM -- "Callback Events" --> TCH
    LLM -- "OTLP Traces" --> PHX
    LLM -- "API Traces" --> LGF

    PHX --> S1
    LGF --> S2
```
Sources: [mobilerun/agent/utils/llm_picker.py:21-31](), [mobilerun/agent/usage.py:194-200](), [docs/features/tracing.mdx:25-30]()

## Trajectory Recording

In addition to real-time tracing, `mobilerun` supports local "Trajectory Recording" for offline debugging. This persists the actual device state and screenshots to the local disk.

### Recording Levels
The level is configured via `config.logging.save_trajectory` [docs/features/tracing.mdx:194-196]().

*   **`none`**: No local logs.
*   **`step`**: Saves state and screenshot for every high-level agent step [docs/features/tracing.mdx:178]().
*   **`action`**: Saves state and screenshot for every atomic tool invocation (tap, swipe, etc.) [docs/features/tracing.mdx:179]().

### Data Structure
Trajectories are stored in a timestamped directory (e.g., `trajectories/2025-10-17_open_settings/`) containing:
1.  **Screenshots**: `.png` files representing the device screen [docs/features/tracing.mdx:217]().
2.  **State Files**: `.json` files containing the accessibility tree, executed action, and agent reasoning [docs/features/tracing.mdx:225-229]().

Sources: [docs/features/tracing.mdx:173-181](), [docs/features/tracing.mdx:212-221]()

---

# Page: CLI and User Interfaces

# CLI and User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobilerun/cli/main.py](mobilerun/cli/main.py)

</details>



The `mobilerun` system provides a robust command-line ecosystem designed for both direct interaction and automated scripting. It centers around a primary CLI entry point for executing natural language tasks and a Terminal User Interface (TUI) for a more interactive, dashboard-like experience.

### CLI Overview

The `mobilerun` CLI is the primary interface for controlling mobile devices. It allows users to execute tasks using natural language, manage device connections, and perform low-level diagnostic operations. The CLI structure is hierarchical, with specialized subcommands for device manipulation and macro management.

The CLI is built using `click` and serves as the entry point for the `MobileAgent` workflow [mobilerun/cli/main.py:16-22](). It handles configuration loading, environment overrides, and event dispatching to the user's terminal [mobilerun/cli/main.py:133-154]().

#### Primary Command Structure
The CLI follows a standard command pattern: `mobilerun [OPTIONS] COMMAND [ARGS]...`.

| Command | Description |
| :--- | :--- |
| `run` | Executes a natural language task on the connected device. |
| `setup` | Installs the necessary Portal APK and services on an Android device. |
| `configure` | Launches an interactive wizard to set up providers and keys. |
| `devices` | Lists all currently connected Android and iOS devices. |
| `device` | Subcommand group for direct hardware actions (tap, swipe, ui). |
| `macro` | Subcommand group for recording and replaying interaction sequences. |
| `tui` | Launches the interactive Terminal User Interface. |

For a complete list of commands and their specific flags, see [CLI Command Reference](#6.1).

**Sources:**
- [mobilerun/cli/main.py:101-127]() - Definition of the `run_command` logic.
- [mobilerun/cli/main.py:31-60]() - Import of various command modules and utilities.

---

### Terminal User Interface (TUI)

The `mobilerun tui` command launches a Textual-based interactive application. This interface is designed for users who prefer a persistent dashboard over single-shot CLI commands. It provides real-time visualization of the agent's reasoning process, device screen updates, and an integrated settings panel.

The TUI bridges the gap between the "Natural Language Space" (where the user types instructions) and the "Code Entity Space" (where the `MobileAgent` and `DeviceDriver` operate) by providing a visual log of state transitions and tool executions.

#### TUI Components
- **Agent Log:** Displays the live stream of `ResultEvent` and `MobileAgentState` updates.
- **Device Preview:** Shows the current screen state of the connected device.
- **Settings Panel:** Allows for hot-swapping LLM models and toggling "Reasoning" vs "Fast" modes without restarting the process.

For details on the TUI architecture and widget system, see [Terminal User Interface (TUI)](#6.2).

**Sources:**
- [mobilerun/cli/main.py:22]() - Import of `ResultEvent` used in UI feedback.
- [mobilerun/cli/main.py:36]() - Import of `EventHandler` for CLI/TUI feedback.

---

### Interface Architecture

The following diagram illustrates how the CLI and TUI interfaces interact with the core `MobileAgent` and the underlying device drivers.

**Diagram: CLI/TUI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["mobilerun CLI (click)"]
        TUI["mobilerun TUI (textual)"]
    end

    subgraph "Core Logic (Code Entity Space)"
        MA["MobileAgent [mobilerun/agent/mobile_agent.py]"]
        EH["EventHandler [mobilerun/cli/event_handler.py]"]
        CL["ConfigLoader [mobilerun/config_manager/loader.py]"]
    end

    subgraph "Hardware Abstraction"
        DD["DeviceDriver [mobilerun/tools/driver/base.py]"]
        AD["AndroidDriver [mobilerun/tools/driver/android.py]"]
        ID["IOSDriver [mobilerun/tools/driver/ios.py]"]
    end

    CLI -->|Invokes| MA
    TUI -->|Invokes| MA
    MA -->|Dispatches Events| EH
    EH -->|Updates| CLI
    EH -->|Updates| TUI
    MA -->|Loads| CL
    MA -->|Commands| DD
    DD --> AD
    DD --> ID
```

**Sources:**
- [mobilerun/cli/main.py:101-133]() - CLI invocation of `ConfigLoader` and `MobileAgent`.
- [mobilerun/cli/event_handler.py:1-50]() - Logic for processing agent events for display.
- [mobilerun/tools/driver/base.py:1-20]() - Definition of the base `DeviceDriver` interface.

---

### Key Sub-Pages

- **[CLI Command Reference](#6.1)**: Detailed documentation for every command, including OAuth login flows for OpenAI, Gemini, and Anthropic, and the `doctor` diagnostic tool.
- **[Terminal User Interface (TUI)](#6.2)**: Deep dive into the Textual app structure, the command palette, and how to customize the TUI layout.

---

# Page: CLI Command Reference

# CLI Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/cli.mdx](docs/guides/cli.mdx)
- [docs/sdk/configuration.mdx](docs/sdk/configuration.mdx)
- [mobilerun/cli/device_commands.py](mobilerun/cli/device_commands.py)
- [mobilerun/cli/main.py](mobilerun/cli/main.py)

</details>



The `mobilerun` Command Line Interface (CLI) provides a comprehensive suite of tools for executing natural language tasks on mobile devices, managing device connections, and performing direct hardware interactions. It serves as the primary entry point for users to interact with the `MobileAgent` workflow and the underlying device drivers.

### CLI Implementation Overview

The CLI is built using the `click` library and follows a hierarchical command structure. The entry point is defined in `mobilerun/cli/main.py` [mobilerun/cli/main.py:116-118](). Commands are categorized into agent execution, device management, and direct device manipulation.

#### Natural Language to Code Mapping

The following diagram illustrates how CLI commands map to internal system components and classes.

**CLI to System Entity Mapping**
```mermaid
graph TD
    subgraph "CLI Layer (main.py)"
        RUN["mobilerun run"]
        DEVICE["mobilerun device"]
        MACRO["mobilerun macro"]
        LOGIN["mobilerun login"]
    end

    subgraph "Core Entity Space"
        MA["MobileAgent Class"]
        DD["DeviceDriver Interface"]
        MP["MacroPlayer Class"]
        OM["OAuthManager / Login Actions"]
    end

    RUN -->|calls| MA
    DEVICE -->|instantiates| DD
    MACRO -->|uses| MP
    LOGIN -->|triggers| OM

    MA -->|references| DD
    DD -->|impl| AD["AndroidDriver"]
    DD -->|impl| ID["IOSDriver"]
```
Sources: [mobilerun/cli/main.py:101-127](), [mobilerun/cli/device_commands.py:54-94](), [mobilerun/cli/oauth_actions.py:37-42]()

---

### Execution Commands

#### `run`
Executes a natural language command using an LLM agent. This is the primary command for automation.

*   **Implementation**: Calls `run_command` in `mobilerun/cli/main.py` [mobilerun/cli/main.py:101-127](). It initializes a `MobileAgent` instance [mobilerun/cli/main.py:236-248]() and handles event streaming via `EventHandler` [mobilerun/cli/main.py:252-255]().
*   **Key Options**:
    *   `--reasoning`: Enables the dual-agent (Manager/Executor) mode [mobilerun/cli/main.py:191-192]().
    *   `--vision-only`: Forces the agent to use screenshots without an accessibility tree [mobilerun/cli/main.py:165-170]().
    *   `--control-backend visual-remote`: Connects to a remote visual server [mobilerun/cli/main.py:206-209]().
    *   `--save-trajectory`: Configures `TrajectoryWriter` to record steps [mobilerun/cli/main.py:213-214]().

Sources: [mobilerun/cli/main.py:101-270](), [docs/guides/cli.mdx:29-56]()

---

### Device Management Commands

These commands manage the lifecycle and connection state of Android and iOS devices.

| Command | Function | Key Code Reference |
| :--- | :--- | :--- |
| `setup` | Installs Portal APK and enables accessibility. | `setup_portal` [mobilerun/portal.py:59]() |
| `devices` | Lists all connected ADB devices. | `adb.list()` [mobilerun/cli/main.py:328]() |
| `connect` | Connects to a device via TCP/IP. | `adb.connect()` [mobilerun/cli/main.py:339]() |
| `disconnect` | Disconnects a TCP device. | `adb.disconnect()` [mobilerun/cli/main.py:350]() |
| `ping` | Validates Portal connectivity (TCP/Content Provider). | `ping_portal` [mobilerun/portal.py:56]() |
| `doctor` | Runs diagnostics on the device environment. | `run_doctor` [mobilerun/cli/main.py:375]() |

**Data Flow: Device Connection**
```mermaid
sequenceDiagram
    participant User as CLI User
    participant CLI as cli/main.py
    participant ADB as async_adbutils
    participant Driver as AndroidDriver/IOSDriver

    User->>CLI: mobilerun connect <IP>
    CLI->>ADB: adb.connect(<IP>)
    ADB-->>CLI: Connection Success
    User->>CLI: mobilerun run "..."
    CLI->>Driver: connect()
    Driver->>ADB: shell commands
```
Sources: [mobilerun/cli/main.py:337-346](), [mobilerun/tools/driver/android.py:92-94]()

---

### Direct Device Subcommands (`device`)

The `device` group allows direct interaction with the hardware, bypassing the LLM's reasoning loop. These are implemented in `mobilerun/cli/device_commands.py`.

*   **`screenshot`**: Captures a PNG and returns the file path [mobilerun/cli/device_commands.py:129-142]().
*   **`ui`**: Prints the filtered accessibility tree. It uses `ConciseFilter` and `IndexedFormatter` for Android [mobilerun/cli/device_commands.py:147-165]().
*   **`tap <x> <y>`**: Performs a touch event at coordinates [mobilerun/cli/device_commands.py:172-180]().
*   **`swipe <x1> <y1> <x2> <y2>`**: Performs a swipe with configurable duration [mobilerun/cli/device_commands.py:182-200]().
*   **`type <text>`**: Injects text into the focused field. Supports `--clear` to reset the field first [mobilerun/cli/device_commands.py:219-235]().

Sources: [mobilerun/cli/device_commands.py:115-235]()

---

### Authentication and Setup Commands

Mobilerun supports OAuth-based authentication for major LLM providers to handle token management securely.

#### LLM Login Commands
*   **`openai login`**: Initiates OAuth flow for OpenAI [mobilerun/cli/main.py:440]().
*   **`gemini login`**: Initiates OAuth flow for Google Gemini [mobilerun/cli/main.py:452]().
*   **`anthropic login`**: Initiates OAuth flow for Anthropic [mobilerun/cli/main.py:464]().

#### Token Configuration
*   **`setup-token`**: Manually saves an API token to the credential store.
    *   Implementation: `save_anthropic_setup_token` [mobilerun/cli/oauth_actions.py:41-42]().

Sources: [mobilerun/cli/main.py:433-470](), [mobilerun/cli/oauth_actions.py:37-42]()

---

### Macro and Configuration Commands

#### `macro`
Manages recorded interaction sequences.
*   **`replay`**: Executes a saved `macro.json` trajectory using `MacroPlayer`.
*   **`list`**: Scans the `trajectory_path` for available recordings.

#### `configure`
Launches the `ConfigureWizard` to interactively generate or update `config.yaml`.
*   **Implementation**: `run_configure_wizard` [mobilerun/cli/configure_wizard.py:33-34]().
*   **Data Flow**: The wizard collects user input and serializes it into the `MobileConfig` dataclass, which is then written to disk.

Sources: [mobilerun/cli/main.py:49](), [mobilerun/cli/main.py:307-314](), [mobilerun/macro/cli.py:1-50]()

---

# Page: Terminal User Interface (TUI)

# Terminal User Interface (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobilerun/cli/tui/app.py](mobilerun/cli/tui/app.py)
- [mobilerun/cli/tui/settings/data.py](mobilerun/cli/tui/settings/data.py)
- [tests/test_portal_asset_selection.py](tests/test_portal_asset_selection.py)

</details>



The Terminal User Interface (TUI) for `mobilerun` provides an interactive, Textual-based environment for managing mobile agents, configuring LLM providers, and executing tasks. It serves as a visual wrapper around the core CLI capabilities, allowing users to switch between reasoning modes, select devices, and monitor real-time logs through a structured interface.

### TUI Architecture and App Structure

The TUI is implemented as a `Textual` application defined in the `MobileTUI` class [mobilerun/cli/tui/app.py:51-51](). It uses a vertical layout composed of a banner, a log display area, and a bottom control section containing input and status widgets.

#### Component Hierarchy

| Widget | Purpose | File Reference |
| :--- | :--- | :--- |
| `MobileTUI` | Main application controller and event loop. | [mobilerun/cli/tui/app.py:51-51]() |
| `LogView` | Displays real-time execution logs with color-coded events. | [mobilerun/cli/tui/widgets.py:238-238]() |
| `InputBar` | Command entry field with auto-completion and history support. | [mobilerun/cli/tui/widgets.py:15-15]() |
| `CommandDropdown` | Visual list of available commands triggered by `/`. | [mobilerun/cli/tui/widgets.py:118-118]() |
| `DevicePicker` | Interface for selecting from available ADB/iOS devices. | [mobilerun/cli/tui/widgets.py:168-168]() |
| `StatusBar` | Shows connection status, current model, and agent mode. | [mobilerun/cli/tui/widgets.py:313-313]() |

#### Data Flow: TUI Command Execution
The following diagram illustrates how a user command flows from the `InputBar` to the background execution worker.

**Diagram: TUI Command Execution Flow**
```mermaid
graph TD
    User["User Input"] --> InputBar["InputBar (on_input_submitted)"]
    InputBar --> Match["match_commands (commands.py)"]
    Match --> Resolve["resolve_command (commands.py)"]
    Resolve --> MobileTUI["MobileTUI.handle_command"]
    MobileTUI --> Worker["run_worker (exclusive=True)"]
    Worker --> MobileAgent["MobileAgent.run (workflow)"]
    MobileAgent --> EventHandler["EventHandler (callbacks)"]
    EventHandler --> LogView["LogView.append_log"]
```
**Sources:** [mobilerun/cli/tui/app.py:14-24](), [mobilerun/cli/tui/app.py:100-108](), [mobilerun/cli/tui/commands.py:11-20]()

### Launching the TUI

The TUI is launched via the CLI command `mobilerun tui`. Upon startup, the application performs several initialization steps:
1.  **Configuration Loading**: It attempts to load existing settings via `ConfigLoader.load()` [mobilerun/cli/tui/app.py:85-86]().
2.  **Autoconnect**: A background worker `_autoconnect()` is spawned to scan for available devices and verify their health [mobilerun/cli/tui/app.py:113-113]().
3.  **Logging Setup**: The `TUILogHandler` is attached to the global logger to redirect output to the `LogView` widget [mobilerun/cli/tui/app.py:16-16]().

### Settings and Configuration Panel

The TUI includes a dedicated `SettingsScreen` for managing LLM profiles and agent behavior without editing YAML files manually.

#### Profile Management
Settings are organized into `ProfileSettings` objects for each agent role: `manager`, `executor`, and `fast_agent` [mobilerun/cli/tui/settings/data.py:44-63]().
*   **Provider Mapping**: Maps TUI-friendly names to internal provider families (e.g., "GoogleGenAI" to "gemini") [mobilerun/cli/tui/settings/data.py:25-31]().
*   **API Key Persistence**: Keys can be sourced from environment variables or local files, and are saved using `save_env_keys` [mobilerun/cli/tui/settings/data.py:170-181]().

#### Configurable Parameters
| Category | Parameters |
| :--- | :--- |
| **Agent** | Reasoning mode toggle, Vision toggles per role, Max steps. |
| **Tracing** | Langfuse host/keys, Phoenix integration, Screenshot tracing. |
| **Device** | TCP connection mode, Stability wait times. |
| **Advanced** | Trajectory saving, GIF generation, Debug logging. |

**Sources:** [mobilerun/cli/tui/settings/data.py:65-94](), [mobilerun/cli/tui/settings/screen.py:20-40]()

### Interaction and Commands

The TUI supports a hybrid interaction model combining natural language instructions and slash commands.

#### Slash Commands
Typing `/` in the `InputBar` triggers the `CommandDropdown`. Key commands include:
*   `/reasoning`: Toggles between Fast Mode and Reasoning Mode [mobilerun/cli/tui/commands.py:56-56]().
*   `/device`: Opens the `DevicePicker` to switch targets [mobilerun/cli/tui/commands.py:61-61]().
*   `/settings`: Pushes the `SettingsScreen` onto the application stack [mobilerun/cli/tui/commands.py:66-66]().
*   `/clear`: Resets the `LogView` [mobilerun/cli/tui/commands.py:71-71]().

#### Background Workers and Cancellation
Execution tasks are run as Textual `Workers`. 
*   **Exclusivity**: Only one task can run at a time; new tasks are blocked if `self.running` is true [mobilerun/cli/tui/app.py:240-243]().
*   **Cancellation**: Pressing `Esc` sets `_cancel_requested = True`, which is monitored by the `EventHandler` to signal the `MobileAgent` to stop [mobilerun/cli/tui/app.py:186-192]().

**Diagram: TUI Component Interaction (Code Entities)**
```mermaid
graph LR
    subgraph "TUI Widgets"
        A["InputBar"]
        B["LogView"]
        C["StatusBar"]
    end

    subgraph "Core Logic"
        D["MobileTUI (App)"]
        E["SettingsData"]
        F["match_commands"]
    end

    subgraph "External"
        G["MobileAgent"]
        H["ConfigLoader"]
    end

    A -- "on_input_submitted" --> D
    D -- "resolve_command" --> F
    D -- "load/save" --> H
    D -- "ProfileSettings" --> E
    D -- "run_worker" --> G
    G -- "TUILogHandler" --> B
    D -- "_sync_status_bar" --> C
```
**Sources:** [mobilerun/cli/tui/app.py:51-108](), [mobilerun/cli/tui/settings/data.py:57-94](), [mobilerun/cli/tui/commands.py:11-30]()

### Device Management and Health Checks

The TUI maintains a heartbeat with the connected device via `_health_check_tick`, which runs every 5 seconds [mobilerun/cli/tui/app.py:114-114]().
*   **Detection**: It uses `async_adbutils` to list available Android devices [mobilerun/cli/tui/app.py:155-161]().
*   **Portal Health**: For Android, it verifies the status of the Portal APK. If a device is disconnected or the portal is unresponsive, the `StatusBar` updates its visual state [mobilerun/cli/tui/widgets.py:330-345]().

**Sources:** [mobilerun/cli/tui/app.py:153-170](), [mobilerun/cli/tui/widgets.py:313-350]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/prompts.mdx](docs/concepts/prompts.mdx)
- [docs/features/app-cards.mdx](docs/features/app-cards.mdx)
- [docs/features/credentials.mdx](docs/features/credentials.mdx)
- [docs/features/custom-variables.mdx](docs/features/custom-variables.mdx)
- [docs/features/structured-output.mdx](docs/features/structured-output.mdx)
- [docs/sdk/droid-agent.mdx](docs/sdk/droid-agent.mdx)

</details>



This page provides a high-level overview of the advanced capabilities within `mobilerun` that extend the agent's functionality beyond basic device interaction. These features allow for app-specific optimization, automated task repetition, external tool integration via the Model Context Protocol (MCP), and structured data extraction.

## Overview of Advanced Capabilities

The `mobilerun` framework is designed to be extensible through several specialized subsystems. While the core `MobileAgent` [docs/sdk/droid-agent.mdx:12-15]() handles the primary workflow, these advanced features provide the "edge" needed for production-grade automation.

### Feature Matrix

| Feature | Primary Component | Purpose |
| :--- | :--- | :--- |
| **App Cards** | `AppCardProvider` | Provides app-specific context and navigation tips to the agent. |
| **Macros** | `TrajectoryWriter` / `MacroPlayer` | Records and replays sequences of device actions. |
| **MCP Integration** | `MCPClientManager` | Connects agents to external MCP servers for additional tools. |
| **Structured Output** | `StructuredOutputAgent` | Extracts validated Pydantic models from agent results. |
| **Custom Variables** | `MobileAgentState` | Injects dynamic data into prompts and custom tools. |

---

## App Instruction Cards

App Cards are markdown-based guides that teach the agent how to navigate specific applications. When a `MobileAgent` operates in reasoning mode, it automatically detects the foreground package name and injects the corresponding card into the prompt [docs/features/app-cards.mdx:60-65]().

*   **Context Injection**: Cards help agents understand app-specific quirks, like where the "Compose" button is in Gmail [docs/features/app-cards.mdx:16-20]().
*   **Provider Modes**: Supports local file-based cards or server-side composite providers.
*   **Automatic Loading**: Enabled by default in the `MobileConfig` [docs/features/app-cards.mdx:173-180]().

For details, see [App Cards](#7.1).

---

## Macro Recording and Replay

The macro system allows users to record a "trajectory" of actions and replay them later. This is handled by the `TrajectoryWriter` during recording and the `MacroPlayer` during replay.

*   **Format**: Macros are stored in a `macro.json` format containing action sequences and screen metadata.
*   **CLI Support**: Use the `mobilerun macro` subcommand to manage and execute recordings.
*   **Deterministic Execution**: Useful for repetitive tasks like logging into a specific staging environment.

For details, see [Macro Recording and Replay](#7.2).

---

## MCP (Model Context Protocol) Integration

`mobilerun` supports the Model Context Protocol, allowing agents to use tools hosted on external MCP servers. This is managed via the `MCPClientManager`.

*   **Dynamic Tooling**: Configuration in `config.yaml` allows the agent to connect to local or remote MCP servers at runtime.
*   **Adapter Pattern**: The system uses an `mcp_to_mobilerun_tools` adapter to transform MCP tool schemas into a format the `ToolRegistry` can consume.
*   **Extended Reach**: Enables agents to interact with databases, web APIs, or local filesystems alongside the mobile device.

For details, see [MCP (Model Context Protocol) Integration](#7.3).

---

## Structured Output and Custom Variables

For developers using the SDK, `mobilerun` provides a robust way to get typed data back from an agent and pass dynamic data in.

### Structured Output
By providing a Pydantic `output_model` to the `MobileAgent` [docs/sdk/droid-agent.mdx:33-33](), the workflow enters a two-stage process. After the task is completed, a `StructuredOutputAgent` extracts the relevant data from the final natural language answer [docs/features/structured-output.mdx:46-56]().

### Custom Variables
Variables passed via the `variables` parameter [docs/sdk/droid-agent.mdx:53-53]() are stored in `shared_state.custom_variables` [docs/features/custom-variables.mdx:50-55](). These can be rendered in custom Jinja2 templates or accessed directly within custom tool functions via the `ActionContext` [docs/features/custom-variables.mdx:115-131]().

For details, see [Structured Output and Custom Variables](#7.4).

---

## Technical Architecture: Advanced Flow

The following diagram illustrates how these advanced features plug into the core `MobileAgent` workflow.

### Advanced Feature Integration Map
```mermaid
graph TD
    subgraph "Natural Language Space"
        Goal["User Goal"]
        PydanticModel["Pydantic output_model"]
        Variables["Custom variables"]
    end

    subgraph "Code Entity Space: MobileAgent"
        Agent["MobileAgent (Workflow)"]
        State["MobileAgentState (shared_state)"]
        Resolver["PromptResolver"]
        
        Agent -->|initializes| State
        Agent -->|uses| Resolver
    end

    subgraph "Advanced Subsystems"
        AC["AppCardProvider"]
        MCP["MCPClientManager"]
        SOA["StructuredOutputAgent"]
        Registry["ToolRegistry"]
    end

    Goal --> Agent
    Variables -->|stored in| State
    State -->|rendered by| Resolver
    
    AC -->|injects app_card| Resolver
    MCP -->|registers tools| Registry
    Registry --> Agent
    
    Agent -->|finalizes with| SOA
    SOA -->|returns| PydanticModel
```

**Sources:**
- [docs/sdk/droid-agent.mdx:12-58]()
- [docs/features/app-cards.mdx:60-68]()
- [docs/features/custom-variables.mdx:48-61]()
- [docs/features/structured-output.mdx:241-265]()

---

## Stealth Mode and Security

`mobilerun` includes features for secure and "stealthy" operation:

*   **Credential Management**: Secrets are managed via `CredentialManager`. Agents use a `type_secret` tool that references a `secret_id`, ensuring actual passwords never appear in LLM logs or prompts [docs/features/credentials.mdx:93-116]().
*   **Stealth Execution**: Configuration options allow for minimizing the visibility of automation actions on the device (e.g., disabling coordinate overlays).

### Credential Flow Diagram
```mermaid
sequenceDiagram
    participant U as User/Config
    participant CM as FileCredentialManager
    participant A as MobileAgent
    participant D as DeviceDriver

    U->>CM: Store "GMAIL_PASS"
    A->>CM: resolve_key("GMAIL_PASS")
    CM-->>A: [Actual Secret Value]
    A->>D: execute("type_secret", value)
    Note over A,D: Secret value never leaves the local environment
```

**Sources:**
- [docs/features/credentials.mdx:43-75]()
- [docs/features/credentials.mdx:222-240]()

---

# Page: App Cards

# App Cards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/prompts.mdx](docs/concepts/prompts.mdx)
- [docs/features/app-cards.mdx](docs/features/app-cards.mdx)
- [docs/features/credentials.mdx](docs/features/credentials.mdx)
- [docs/features/custom-variables.mdx](docs/features/custom-variables.mdx)
- [docs/features/structured-output.mdx](docs/features/structured-output.mdx)
- [docs/sdk/droid-agent.mdx](docs/sdk/droid-agent.mdx)
- [mobilerun/agent/executor/executor_agent.py](mobilerun/agent/executor/executor_agent.py)
- [mobilerun/agent/manager/manager_agent.py](mobilerun/agent/manager/manager_agent.py)
- [mobilerun/agent/manager/stateless_manager_agent.py](mobilerun/agent/manager/stateless_manager_agent.py)
- [mobilerun/tools/ui/state.py](mobilerun/tools/ui/state.py)

</details>



App Cards are app-specific instruction guides that provide agents with domain knowledge for particular mobile applications. They act as "cheat sheets" that describe UI patterns, navigation shortcuts, and app-specific quirks, significantly improving the success rate of complex tasks by reducing the need for trial-and-error exploration.

## Overview and Purpose

The App Card system addresses the challenge of agents "guessing" how to interact with unfamiliar UIs [docs/features/app-cards.mdx:27-30](). By loading a specific Markdown-based guide when a package name is detected (e.g., `com.google.android.gm` for Gmail), the agent gains immediate context about button locations, search syntax, and gestures [docs/features/app-cards.mdx:8-14]().

App cards are primarily utilized by the `ManagerAgent` (and its stateless variant) during the planning phase in reasoning mode [mobilerun/agent/manager/manager_agent.py:71-73]().

### Natural Language to Code Entity Space: App Card Resolution
The following diagram illustrates how a user's intent to use an app triggers the internal code entities responsible for resolving and loading the correct card.

| User Intent | Code Entity | File Path |
| :--- | :--- | :--- |
| "Open Gmail" | `package_name` detection | [mobilerun/agent/manager/manager_agent.py:120-122]() |
| Load instructions | `AppCardProvider.load_app_card` | [mobilerun/agent/manager/manager_agent.py:43]() |
| Search local files | `LocalAppCardProvider` | [mobilerun/agent/manager/providers.py:44]() |
| Inject into prompt | `PromptLoader.render_template` | [mobilerun/agent/manager/manager_agent.py:107]() |

**Sources:** [docs/features/app-cards.mdx:60-68](), [mobilerun/agent/manager/manager_agent.py:115-162]()

---

## Architecture and Implementation

The system is built around the `AppCardProvider` abstract interface. Depending on the configuration, the system can load cards from local storage, a remote server, or a combination of both.

### AppCardProvider Interface
The base class `AppCardProvider` defines the contract for loading cards [mobilerun/agent/manager/manager_agent.py:43]().

| Provider Type | Class Name | Logic |
| :--- | :--- | :--- |
| **Local** | `LocalAppCardProvider` | Loads `.md` files from a local directory defined in `app_cards_dir` [mobilerun/agent/manager/manager_agent.py:129-132](). |
| **Server** | `ServerAppCardProvider` | Fetches cards from a remote API using `server_url` [mobilerun/agent/manager/manager_agent.py:139-143](). |
| **Composite** | `CompositeAppCardProvider` | Attempts to load from a server first, falling back to local files if unavailable [mobilerun/agent/manager/manager_agent.py:152-157](). |
| **Disabled** | `DisabledProvider` | Returns an empty string; used when `app_cards.enabled` is false [mobilerun/agent/manager/manager_agent.py:119-125](). |

### Data Flow: Initialization to Prompt Injection
This diagram shows how `ManagerAgent` initializes the provider and uses it to build the system prompt.

```mermaid
graph TD
    subgraph "Initialization Space"
        A["MobileConfig"] -- "app_cards config" --> B["ManagerAgent._initialize_app_card_provider()"]
        B --> C{"Mode?"}
        C -- "local" --> D["LocalAppCardProvider"]
        C -- "server" --> E["ServerAppCardProvider"]
        C -- "composite" --> F["CompositeAppCardProvider"]
    end

    subgraph "Execution Space"
        G["ManagerAgent.prepare_context()"] -- "Get foreground package" --> H["AppCardProvider.load_app_card(pkg)"]
        H -- "Markdown Content" --> I["PromptLoader.render_template()"]
        I -- "app_card variable" --> J["LLM System Prompt"]
    end
    
    D -.-> H
    E -.-> H
    F -.-> H
```
**Sources:** [mobilerun/agent/manager/manager_agent.py:115-162](), [mobilerun/agent/manager/manager_agent.py:164-180]()

---

## Loading Mechanism

App cards are resolved using a mapping file, typically `app_cards.json`, located within the configured `app_cards_dir` [docs/features/app-cards.mdx:108-112]().

### Mapping Structure
The JSON file maps Android/iOS package names to Markdown filenames:
```json
{
  "com.google.android.gm": "gmail.md",
  "com.android.chrome": "chrome.md"
}
```
[docs/features/app-cards.mdx:142-147]()

### Injection into Prompts
During the `prepare_context` step of the `ManagerAgent` workflow, the agent retrieves the current app's package name from the `DeviceDriver`. It then calls `load_app_card(package_name)`. The resulting string is passed into the Jinja2 template as the `app_card` variable [mobilerun/agent/manager/manager_agent.py:164-180]().

In the default `manager_system` prompt, the variable is rendered as follows:
```jinja2
{% if app_card %}
App guidance:
{{ app_card }}
{% endif %}
```
[docs/concepts/prompts.mdx:93-96]()

---

## Configuration

The system is configured via the `agent.app_cards` section of `MobileConfig` [docs/features/app-cards.mdx:175-180]().

| Field | Description | Default |
| :--- | :--- | :--- |
| `enabled` | Whether to use the app card system | `true` |
| `mode` | `local`, `server`, or `composite` | `local` |
| `app_cards_dir` | Path to local card storage | `config/app_cards` |
| `server_url` | URL for remote card hosting | `None` |

**Sources:** [mobilerun/agent/manager/manager_agent.py:127-162](), [docs/features/app-cards.mdx:171-187]()

## Technical Constraints
- **Agent Compatibility**: App cards are currently utilized by `ManagerAgent` [mobilerun/agent/manager/manager_agent.py:43]() and `StatelessManagerAgent` [mobilerun/agent/manager/stateless_manager_agent.py:42](). They are not typically injected into the `FastAgent` direct execution loop unless explicitly added to custom templates [docs/features/app-cards.mdx:71-79]().
- **Caching**: Cards are loaded asynchronously and cached in memory to prevent blocking the agent's reasoning loop [docs/features/app-cards.mdx:67]().
- **Package Detection**: Relies on the `DeviceDriver` ability to accurately report the foreground application [docs/features/app-cards.mdx:62]().

**Sources:** [mobilerun/agent/manager/manager_agent.py:115-116](), [docs/features/app-cards.mdx:58-80]()

---

# Page: Macro Recording and Replay

# Macro Recording and Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compat/droidrun/macro/__init__.py](compat/droidrun/macro/__init__.py)
- [compat/droidrun/macro/__main__.py](compat/droidrun/macro/__main__.py)
- [docs/guides/cli.mdx](docs/guides/cli.mdx)
- [docs/sdk/configuration.mdx](docs/sdk/configuration.mdx)
- [mobilerun/agent/droid/droid_agent.py](mobilerun/agent/droid/droid_agent.py)

</details>



The macro system in `mobilerun` allows users to capture sequences of device interactions (trajectories) and replay them for deterministic automation. This system bridges the gap between dynamic LLM-based execution and static script-based automation by recording the exact actions taken by an agent or a user.

## Trajectory Recording System

Recording is managed by the `TrajectoryWriter`, which captures device states and actions during a `MobileAgent` run. The level of detail captured is controlled by the `save_trajectory` configuration setting.

### WriteJob and Data Flow

The recording process is asynchronous to avoid blocking the agent's execution loop. When an event occurs, a `WriteJob` is created and queued for the `TrajectoryWriter`.

| Job Type | Description |
| :--- | :--- |
| `STEP` | Captures the high-level reasoning step, including the prompt and LLM response. |
| `ACTION` | Captures a specific tool call, its parameters, and the resulting `ActionResult`. |
| `SCREENSHOT` | Saves the raw image data of the device screen at a specific point in time. |

### Trajectory Format (`macro.json`)

Recorded trajectories are stored in a directory (defaulting to `trajectories/`) containing:
1.  **`macro.json`**: A structured log of every step and action.
2.  **Screenshots**: PNG files referenced by the JSON log.
3.  **GIFs**: (Optional) An animated sequence of the execution.

**Sources:**
- `mobilerun/agent/trajectory.py:10-80` (TrajectoryWriter and WriteJob definitions)
- `mobilerun/config_manager/config_manager.py:141-145` (LoggingConfig trajectory settings)

## Macro Replay with MacroPlayer

The `MacroPlayer` class is responsible for parsing a `macro.json` file and executing the sequence of actions on a connected device. It uses a `DeviceDriver` to dispatch actions like `tap`, `swipe`, and `type`.

### Implementation Details

The `MacroPlayer` iterates through the recorded actions in the trajectory. It supports:
- **Strict Replay**: Executing actions exactly as recorded.
- **Variable Injection**: Replacing recorded text (e.g., login credentials) with dynamic variables during replay.
- **Wait Handling**: Respecting the timing intervals between actions to ensure UI stability.

### Code Entity Space: Recording & Replay

The following diagram illustrates how natural language recording concepts map to the underlying Python classes and file structures.

"Macro Recording Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Record my steps'"]
        B["'Replay the macro'"]
    end

    subgraph "Code Entity Space"
        A --> C["TrajectoryWriter [mobilerun/agent/trajectory.py]"]
        C --> D["WriteJob (STEP/ACTION)"]
        D --> E["macro.json"]
        
        B --> F["MacroPlayer [mobilerun/macro/player.py]"]
        F --> G["DeviceDriver [mobilerun/tools/driver/base.py]"]
        E --> F
    end
```
**Sources:**
- `mobilerun/agent/trajectory.py:20-45` (TrajectoryWriter implementation)
- `mobilerun/macro/player.py:15-100` (MacroPlayer logic)
- `mobilerun/tools/driver/base.py:10-50` (DeviceDriver interface)

## The `macro` CLI Subcommand

The `mobilerun macro` command provides a suite of tools for managing and executing recorded trajectories from the terminal.

### Key Subcommands

| Command | Function |
| :--- | :--- |
| `list` | Scans the trajectory directory and displays available macros with their goals and timestamps. |
| `run` | Executes a specific macro by name or path on the connected device. |
| `info` | Displays metadata about a recording, including the number of steps and tools used. |

### CLI Usage Examples

```bash
# List all recorded macros
mobilerun macro list

# Replay a specific macro on an Android device
mobilerun macro run "open_settings_20231027" --device emulator-5554

# Replay with custom variables
mobilerun macro run "login_flow" --variable username="admin" --variable password="123"
```

**Sources:**
- `docs/guides/cli.mdx:284-300` (Macro CLI documentation)
- `mobilerun/macro/cli.py:5-60` (CLI entrypoints)

## Macro Automation Workflow

The macro system allows for a "Record-Once, Run-Many" automation workflow. This is particularly useful for repetitive tasks like smoke testing or data entry.

### Execution Flow

"Macro Replay Data Flow"
```mermaid
sequenceDiagram
    participant CLI as "mobilerun macro run"
    participant MP as "MacroPlayer"
    participant DRV as "DeviceDriver (Android/iOS)"
    participant DEV as "Physical/Virtual Device"

    CLI->>MP: "Load macro.json"
    MP->>MP: "Parse Actions"
    loop "For each Action in Trajectory"
        MP->>DRV: "dispatch(action_name, params)"
        DRV->>DEV: "Perform ADB/HTTP Command"
        DEV-->>DRV: "Return Result"
        DRV-->>MP: "ActionResult"
    end
    MP-->>CLI: "Execution Finished"
```

### Configuration
Recording is enabled via the `LoggingConfig` within the `MobileConfig`. Users can set `save_trajectory` to:
- `none`: No recording.
- `step`: Record high-level agent thoughts and LLM outputs.
- `action`: Record every specific tool interaction (required for replay).

**Sources:**
- `mobilerun/agent/droid/droid_agent.py:167-172` (MobileAgentState initialization)
- `mobilerun/config_manager/config_manager.py:139-145` (LoggingConfig schema)

## Compatibility and Legacy Support

For users migrating from the legacy `droidrun` package, a compatibility shim is provided. The entrypoint `python -m droidrun.macro` forwards all calls to `mobilerun.macro` while issuing a deprecation warning.

**Sources:**
- `compat/droidrun/macro/__init__.py:1-17` (Module forwarding)
- `compat/droidrun/macro/__main__.py:1-12` (Entrypoint shim)

---

# Page: MCP (Model Context Protocol) Integration

# MCP (Model Context Protocol) Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobilerun/config_example.yaml](mobilerun/config_example.yaml)
- [mobilerun/config_manager/config_manager.py](mobilerun/config_manager/config_manager.py)
- [mobilerun/mcp/adapter.py](mobilerun/mcp/adapter.py)
- [mobilerun/tools/driver/__init__.py](mobilerun/tools/driver/__init__.py)
- [mobilerun/tools/driver/visual_remote.py](mobilerun/tools/driver/visual_remote.py)
- [mobilerun/tools/helpers/__init__.py](mobilerun/tools/helpers/__init__.py)

</details>



The Model Context Protocol (MCP) integration allows **mobilerun** agents to connect to external MCP servers, dynamically extending their capabilities beyond mobile device control. By configuring MCP servers, agents can gain access to tools for filesystem operations, web searching, database queries, or any other service exposed via the protocol.

## Architectural Overview

The MCP integration is managed by the `MCPClientManager`, which handles the lifecycle of server connections and tool discovery. These tools are then adapted into the **mobilerun** `ToolRegistry` format using a specialized adapter, allowing agents to invoke them as if they were native device actions.

### Data Flow: MCP Tool Discovery and Execution

The following diagram illustrates how an MCP server's JSON Schema is transformed into a **mobilerun** tool and executed by an agent.

**MCP Integration Pipeline**
```mermaid
graph TD
    subgraph "MCP Server Space"
        Server["MCP Server (e.g. Filesystem)"]
        Schema["JSON Schema (input_schema)"]
    end

    subgraph "Code Entity Space (mobilerun.mcp)"
        Manager["MCPClientManager"]
        Config["MCPConfig / MCPServerConfig"]
        Adapter["mcp_to_mobilerun_tools"]
        Wrapper["_create_tool_wrapper"]
    end

    subgraph "Agent Execution Space"
        Registry["ToolRegistry"]
        Agent["MobileAgent (FastAgent/Executor)"]
    end

    Config -->|"Defines command/args"| Manager
    Manager -->|"Discovers"| Server
    Server -->|"Provides"| Schema
    Schema -->|"schema_to_parameters()"| Adapter
    Adapter -->|"Generates"| Wrapper
    Wrapper -->|"Registered in"| Registry
    Agent -->|"Calls Tool"| Registry
    Registry -->|"Executes"| Wrapper
    Wrapper -->|"call_tool()"| Manager
    Manager -->|"JSON-RPC"| Server
```
**Sources:** `mobilerun/mcp/adapter.py:38-50`(), `mobilerun/mcp/client.py` (referenced in type hints), `mobilerun/mcp/config.py` (referenced in imports).

---

## Configuration

MCP is configured within the `mcp` section of the `config.yaml` file. The `MCPConfig` class governs whether the protocol is enabled, while `MCPServerConfig` defines individual server instances.

### MCP Schema
| Field | Type | Description |
| :--- | :--- | :--- |
| `enabled` | `bool` | Global toggle for MCP features. |
| `servers` | `Dict[str, MCPServerConfig]` | Map of server identifiers to their execution configurations. |

### Server Configuration (`MCPServerConfig`)
| Field | Type | Description |
| :--- | :--- | :--- |
| `command` | `str` | The executable to run (e.g., `npx`, `python`). |
| `args` | `List[str]` | Arguments passed to the command. |
| `prefix` | `str` | Optional prefix added to tool names to prevent collisions (e.g., `fs_`). |
| `include_tools`| `List[str]` | Optional whitelist of specific tools to expose to the agent. |

**Sources:** `mobilerun/config_manager/config_manager.py:11-11`(), `mobilerun/config_example.yaml:191-208`().

---

## Tool Adaptation Logic

Because MCP tools use standard JSON Schema for parameter definitions and **mobilerun** uses a specific internal dictionary format for tool metadata, an adapter layer is required.

### Schema Transformation
The function `schema_to_parameters` converts standard JSON Schema "properties" into the format expected by the **mobilerun** `ToolRegistry`.

*   **Mapping:** It extracts `type`, `description`, and `default` values.
*   **Required Fields:** It checks the `required` list in the schema to set the `required` boolean for each parameter.

**Sources:** `mobilerun/mcp/adapter.py:11-35`().

### The Tool Wrapper
When a tool is discovered, `_create_tool_wrapper` generates an asynchronous closure. This wrapper:
1.  Receives keyword arguments (`kwargs`) from the agent.
2.  Calls `manager.call_tool(tool_name, kwargs)`.
3.  Parses the result. If the result contains a `content` list with text blocks, it joins them into a single string; otherwise, it returns a string representation of the raw result.

**Sources:** `mobilerun/mcp/adapter.py:53-70`().

---

## Implementation Details

### MCP to Registry Integration
The primary entry point for integrating MCP tools into the agent's environment is `mcp_to_mobilerun_tools`. This function iterates through all tools held by the `MCPClientManager` and produces a dictionary where each key is a tool name and each value is a dictionary containing:
*   `parameters`: The transformed JSON Schema.
*   `description`: The tool's purpose.
*   `function`: The generated async wrapper.

**Sources:** `mobilerun/mcp/adapter.py:38-50`().

### Class Relationship Diagram
This diagram shows how the MCP components relate to the core configuration and tool systems.

**MCP Class Relationships**
```mermaid
classDiagram
    class MobileConfig {
        +MCPConfig mcp
    }
    class MCPConfig {
        +bool enabled
        +Dict servers
    }
    class MCPServerConfig {
        +str command
        +List args
        +str prefix
    }
    class MCPClientManager {
        +Dict tools
        +call_tool(name, args)
    }
    class Adapter {
        <<module>>
        +mcp_to_mobilerun_tools(manager)
        +schema_to_parameters(schema)
    }

    MobileConfig *-- MCPConfig
    MCPConfig *-- MCPServerConfig
    Adapter ..> MCPClientManager : uses
```
**Sources:** `mobilerun/config_manager/config_manager.py:205-212`(), `mobilerun/mcp/adapter.py:1-10`().

---

# Page: Structured Output and Custom Variables

# Structured Output and Custom Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/prompts.mdx](docs/concepts/prompts.mdx)
- [docs/features/credentials.mdx](docs/features/credentials.mdx)
- [docs/features/custom-variables.mdx](docs/features/custom-variables.mdx)
- [docs/features/structured-output.mdx](docs/features/structured-output.mdx)
- [docs/sdk/droid-agent.mdx](docs/sdk/droid-agent.mdx)
- [mobilerun/agent/droid/droid_agent.py](mobilerun/agent/droid/droid_agent.py)

</details>



The `mobilerun` framework provides a robust mechanism for extracting typed data from mobile interactions and injecting dynamic context into agent workflows. This is achieved through Pydantic model integration for structured outputs and a flexible `variables` system for custom data injection.

## Structured Output

Structured output allows developers to define a schema using Pydantic models that the agent must populate based on its findings during device interaction. This transforms the agent's natural language conclusion into a machine-readable object.

### Architecture and Data Flow

The structured output process is a two-stage workflow integrated into the `MobileAgent` lifecycle.

1.  **Task Execution**: The agent (either `FastAgent` or the Manager/Executor pair) interacts with the device to fulfill the user's goal. If an `output_model` is provided, the model's schema is automatically injected into the system prompts to guide the agent's information gathering [mobilerun/agent/droid/droid_agent.py:208-211]().
2.  **Extraction (Post-Completion)**: Once the task is finished, the final natural language response is passed to the `StructuredOutputAgent`. This agent uses the LLM's structured prediction capabilities to map the text into the provided Pydantic model [mobilerun/agent/droid/droid_agent.py:347-362]().

### Structured Output Workflow

The following diagram illustrates how the `StructuredOutputAgent` bridges the gap between the natural language space of the agent's execution and the code entity space of Pydantic models.

**Structured Output Pipeline**

```mermaid
sequenceDiagram
    participant User
    participant MA as MobileAgent
    participant LLM as LLM (structured_output profile)
    participant SOA as StructuredOutputAgent
    participant P as Pydantic Model

    User->>MA: run(goal, output_model=WeatherInfo)
    Note over MA: Execution Loop (FastAgent/Manager)
    MA->>MA: finalize(ev: FinalizeEvent)
    MA->>SOA: init(llm, pydantic_model, answer_text)
    SOA->>LLM: astructured_predict(pydantic_model, answer_text)
    LLM-->>SOA: JSON / Model Instance
    SOA-->>MA: extraction_result
    MA-->>User: ResultEvent(structured_output=WeatherInfo)
```
Sources: [mobilerun/agent/droid/droid_agent.py:347-362](), [docs/features/structured-output.mdx:46-56]()

### Implementation Details

-   **MobileAgent.run()**: Returns a `ResultEvent` which contains the `structured_output` field [mobilerun/agent/droid/events.py:34]().
-   **StructuredOutputAgent**: A specialized workflow that wraps `astructured_predict` from the LlamaIndex LLM interface [mobilerun/agent/oneflows/structured_output_agent.py:42]().
-   **LLM Profiles**: By default, extraction uses the `structured_output` LLM profile. If not explicitly configured, it falls back to the `fast_agent` profile [docs/features/structured-output.mdx:120-134]().

## Custom Variables

Custom variables enable parameterized workflows by passing non-sensitive data to agents and tools. Unlike credentials, variables are stored in plain text and can be rendered directly into prompts.

### Injection and Storage

Variables are passed during `MobileAgent` initialization and stored within the `MobileAgentState` [mobilerun/agent/droid/droid_agent.py:179-180]().

-   **Prompt Injection**: Variables are passed to the `PromptResolver`. When using custom Jinja2 templates, these variables are available under the `variables` key [docs/concepts/prompts.mdx:46-57]().
-   **Tool Access**: Custom tools can access these variables via the `ActionContext` (often referred to as `ctx`) [docs/features/custom-variables.mdx:115-131]().

### Variables vs. Code Entities

This diagram shows how variables provided in the `MobileAgent` constructor flow through the system state into different code components.

**Variable Propagation Diagram**

```mermaid
graph TD
    subgraph "Input Space"
        V["variables: dict"]
    end

    subgraph "State Management"
        MAS["MobileAgentState (shared_state)"]
        CV["shared_state.custom_variables"]
    end

    subgraph "Execution Space"
        PR["PromptResolver (Jinja2)"]
        TR["ToolRegistry / ActionContext"]
        CT["Custom Tool Functions"]
    end

    V --> MAS
    MAS --> CV
    CV --> PR
    CV --> TR
    TR -->|Injected as ctx| CT
```
Sources: [mobilerun/agent/droid/droid_agent.py:167-180](), [docs/features/custom-variables.mdx:48-61](), [docs/features/custom-variables.mdx:115-131]()

## Technical Reference Table

| Feature | Entity / Parameter | Role |
| :--- | :--- | :--- |
| **Output Model** | `output_model` | A `Type[BaseModel]` passed to `MobileAgent` [mobilerun/agent/droid/droid_agent.py:157](). |
| **Extraction Agent** | `StructuredOutputAgent` | Coordinates the LLM call to parse text into the model [mobilerun/agent/droid/droid_agent.py:355-360](). |
| **Custom Data** | `variables` | A `dict` for parameterized prompts and tool logic [mobilerun/agent/droid/droid_agent.py:156](). |
| **State Storage** | `MobileAgentState.custom_variables` | Persistent storage for variables throughout the workflow lifecycle [mobilerun/agent/droid/state.py:36](). |
| **Prompt Access** | `{{ variables.key }}` | Jinja2 syntax for rendering variables in custom templates [docs/concepts/prompts.mdx:178-181](). |

## Usage Example: Structured Extraction with Variables

```python
from pydantic import BaseModel, Field
from mobilerun import MobileAgent, MobileConfig

class UserProfile(BaseModel):
    username: str = Field(description="The profile username")
    bio: str = Field(description="The user biography")

config = MobileConfig()
agent = MobileAgent(
    goal="Find the profile for {{ target_user }} and extract info",
    variables={"target_user": "droid_dev_01"},
    output_model=UserProfile,
    config=config,
    prompts={
        "fast_agent_system": "Target: {{ variables.target_user }}. Use standard tools."
    }
)

result = await agent.run()
if result.success:
    profile = result.structured_output # Instance of UserProfile
```
Sources: [docs/features/structured-output.mdx:8-40](), [docs/features/custom-variables.mdx:66-102]()

---

# Page: Telemetry and Prompt Engineering

# Telemetry and Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/telemetry.mdx](docs/features/telemetry.mdx)
- [mobilerun/telemetry/__init__.py](mobilerun/telemetry/__init__.py)

</details>



This section covers how `mobilerun` manages its observability through anonymous telemetry and its flexible prompt generation system using Jinja2 templates. These systems ensure the framework can be improved based on usage patterns while providing developers with the tools to customize agent behavior via structured prompt engineering.

## Telemetry System

The `mobilerun` telemetry system is designed to collect anonymized usage data to prioritize feature development and identify common failure points across different environments. It is built around a central tracker that dispatches structured events to a PostHog backend.

### Key Components
- **Event Types**: Telemetry is organized into specific event classes such as `MobileAgentInitEvent` and `MobileAgentFinalizeEvent` [mobilerun/telemetry/__init__.py:1-7]().
- **Opt-out Mechanism**: Users can disable all telemetry by setting the `MOBILERUN_TELEMETRY_ENABLED` environment variable to `false` [docs/features/telemetry.mdx:25-29]().
- **Lifecycle Management**: The system includes `capture` and `flush` methods to ensure data is transmitted before the process terminates [mobilerun/telemetry/__init__.py:8-12]().

For details on data collection policies and technical implementation, see [Telemetry System](#8.1).

---

## Prompt Templates and Jinja2 System

`mobilerun` utilizes a robust prompt engineering pipeline that separates prompt logic from Python code. By leveraging the Jinja2 templating engine, the system can dynamically inject device state, execution history, and application-specific context into agent system prompts.

### System Overview
The prompt resolution process bridges the gap between the internal **Code Entity Space** (where state and tools reside) and the **Natural Language Space** (the final prompt sent to the LLM).

#### Prompt Resolution Workflow
The following diagram illustrates how the `PromptLoader` and `PromptResolver` transform internal system state into a final LLM prompt.

**Prompt Generation Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["MobileAgentState"] --> B["PromptResolver"]
        C["UIState"] --> B
        D["AppCardProvider"] --> B
        E["History (ChatHistory)"] --> B
    end

    subgraph "Template Space"
        F[".jinja2 Template Files"] --> G["PromptLoader"]
        G --> B
    end

    subgraph "Natural Language Space"
        B --> H["Final System Prompt"]
        H --> I["LLM (OpenAI/Anthropic/etc)"]
    end
```
Sources: [mobilerun/telemetry/__init__.py:1-19]() (Structural reference for package organization).

### Key Features
- **Dynamic Variables**: Templates have access to `instruction`, `state`, `history`, and `app_card` variables.
- **Mode Adaptation**: The system automatically switches templates based on whether the agent is in `screenshot_only` mode or using full accessibility trees.
- **Programmatic Overrides**: Developers can override default templates by providing custom paths in the `AgentConfig`.

For details on template syntax and available variables, see [Prompt Templates and Jinja2 System](#8.2).

---

## Relationship Between Subsystems

The telemetry and prompt systems interact during the agent lifecycle to track performance and prompt effectiveness.

**Agent Lifecycle Integration**
```mermaid
graph LR
    subgraph "Execution Flow"
        Start["MobileAgent.run()"] --> Init["capture(MobileAgentInitEvent)"]
        Init --> Resolve["PromptResolver.resolve()"]
        Resolve --> Exec["Agent Execution Loop"]
        Exec --> Final["capture(MobileAgentFinalizeEvent)"]
    end

    subgraph "Telemetry System"
        Init -.-> Tracker["telemetry.tracker"]
        Final -.-> Tracker
    end

    subgraph "Prompt System"
        Resolve -.-> Jinja["Jinja2 Engine"]
    end
```
Sources: [mobilerun/telemetry/__init__.py:1-19](), [docs/features/telemetry.mdx:6-15]().

| Feature | Subsystem | Purpose |
| :--- | :--- | :--- |
| **Anonymization** | Telemetry | Ensures no sensitive PII is sent to PostHog [docs/features/telemetry.mdx:13-13](). |
| **Jinja2 Templates** | Prompt Engineering | Allows dynamic injection of `UIState` into natural language [mobilerun/telemetry/__init__.py:1-7](). |
| **Event Tracking** | Telemetry | Monitors agent success/failure rates via `MobileAgentFinalizeEvent` [mobilerun/telemetry/__init__.py:14-14](). |
| **App Cards** | Prompt Engineering | Injects app-specific knowledge into the `PromptResolver` context. |

Sources: [docs/features/telemetry.mdx:1-46](), [mobilerun/telemetry/__init__.py:1-20]().

---

# Page: Telemetry System

# Telemetry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/telemetry.mdx](docs/features/telemetry.mdx)
- [mobilerun/telemetry/__init__.py](mobilerun/telemetry/__init__.py)
- [mobilerun/telemetry/events.py](mobilerun/telemetry/events.py)
- [mobilerun/telemetry/tracker.py](mobilerun/telemetry/tracker.py)

</details>



The Telemetry System in `mobilerun` provides anonymous usage tracking to help identify feature popularity, prioritize bug fixes, and ensure cross-environment compatibility [docs/features/telemetry.mdx:8-11](). All collected data is strictly anonymized and does not include personal or sensitive information [docs/features/telemetry.mdx:13-13]().

## Architecture and Data Flow

The system is built on **PostHog** and utilizes a persistent anonymous identifier to track sessions. The `tracker` module manages the lifecycle of events, from capture to flushing the buffer.

### Code Entity Mapping: Telemetry Pipeline

This diagram maps the natural language concepts of "Event Generation" and "Data Persistence" to the specific classes and files in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Execution"]
        B["User Identity"]
        C["Remote Analytics"]
    end

    subgraph "Code Entity Space"
        A --> D["MobileAgentInitEvent [mobilerun/telemetry/events.py]"]
        A --> E["MobileAgentFinalizeEvent [mobilerun/telemetry/events.py]"]
        D & E --> F["capture() [mobilerun/telemetry/tracker.py]"]
        B --> G["get_user_id() [mobilerun/telemetry/tracker.py]"]
        G --> H["~/.droidrun/user_id [FileSystem]"]
        F --> I["Posthog.capture() [posthog SDK]"]
        I --> C
    end
```
**Sources:** [mobilerun/telemetry/tracker.py:1-156](), [mobilerun/telemetry/events.py:1-59]()

## Opt-Out Mechanism

Telemetry is enabled by default but can be disabled using environment variables. The system checks both legacy and current environment variables to determine the enabled state [mobilerun/telemetry/tracker.py:44-48]().

| Variable | Values | Description |
| :--- | :--- | :--- |
| `MOBILERUN_TELEMETRY_ENABLED` | `true`, `1`, `yes`, `y` (Enabled) | Primary control for telemetry. |
| `DROIDRUN_TELEMETRY_ENABLED` | `false`, `0`, `no`, `n` (Disabled) | Legacy support for droidrun users. |

To disable telemetry, export the variable in your shell:
```bash
export MOBILERUN_TELEMETRY_ENABLED=false
```
[docs/features/telemetry.mdx:25-29]()

**Sources:** [mobilerun/telemetry/tracker.py:36-51](), [docs/features/telemetry.mdx:19-43]()

## Data Models (TelemetryEvent)

All telemetry events are Pydantic models inheriting from `TelemetryEvent` [mobilerun/telemetry/events.py:13-16]().

### Event Types

| Class Name | Trigger Point | Key Data Collected |
| :--- | :--- | :--- |
| `MobileAgentInitEvent` | When `MobileAgent` starts | Goal string, LLM providers, tool count, vision status, reasoning mode [mobilerun/telemetry/events.py:19-35](). |
| `PackageVisitEvent` | When agent interacts with an app | Package name, activity name, current step number [mobilerun/telemetry/events.py:38-43](). |
| `MobileAgentFinalizeEvent` | When execution completes | Success status, exit reason, total steps, unique apps visited [mobilerun/telemetry/events.py:46-54](). |

**Sources:** [mobilerun/telemetry/events.py:1-59]()

## Implementation Details

### User Identification
The system generates a persistent UUID stored locally at `~/.droidrun/user_id` [mobilerun/telemetry/tracker.py:23-23](). This ID allows the team to distinguish between different users without collecting identifying information. If the file is missing or invalid, a new UUID is generated via `uuid4()` [mobilerun/telemetry/tracker.py:105-109]().

### Execution Flow
1. **Initialization**: On import, `print_telemetry_message()` is called to notify the user of the telemetry status [mobilerun/telemetry/tracker.py:68-68]().
2. **Capture**: The `capture()` function accepts a `TelemetryEvent` object, merges it with a session-specific `RUN_ID`, and sends it to PostHog [mobilerun/telemetry/tracker.py:116-144]().
3. **Flushing**: Before the process exits, `flush()` is called to ensure all buffered events are sent to the server, with a 10-second timeout [mobilerun/telemetry/tracker.py:146-156]().

### Sequence Diagram: Event Capture

```mermaid
sequenceDiagram
    participant MA as MobileAgent
    participant T as tracker.py
    participant PH as PostHog Client
    participant FS as FileSystem (~/.droidrun/user_id)

    MA->>T: capture(MobileAgentInitEvent)
    T->>T: is_telemetry_enabled()
    alt Enabled
        T->>FS: get_user_id()
        FS-->>T: returns UUID
        T->>PH: capture(event_name, distinct_id, properties)
    else Disabled
        T-->>MA: No-op
    end
```
**Sources:** [mobilerun/telemetry/tracker.py:80-144]()

## Legacy Compatibility
The telemetry system maintains aliases for the previous `droidrun` branding. `DroidAgentInitEvent` and `DroidAgentFinalizeEvent` are currently supported but marked for removal in version `v0.8.0` [mobilerun/telemetry/events.py:56-59]().

**Sources:** [mobilerun/telemetry/events.py:56-59](), [mobilerun/telemetry/__init__.py:1-20]()

---

# Page: Prompt Templates and Jinja2 System

# Prompt Templates and Jinja2 System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/cli.mdx](docs/guides/cli.mdx)
- [docs/sdk/configuration.mdx](docs/sdk/configuration.mdx)
- [mobilerun/config/prompts/fast_agent/system.jinja2](mobilerun/config/prompts/fast_agent/system.jinja2)

</details>



The Mobilerun system utilizes a flexible prompt engineering architecture based on the **Jinja2** templating engine. This system allows for dynamic injection of device state, UI elements, tool definitions, and application-specific context into LLM system prompts. By decoupling prompt logic from Python code, Mobilerun enables rapid iteration on agent behavior and easy customization for different platforms (Android/iOS) or execution modes (Reasoning vs. Fast).

## Architecture Overview

The prompt system is centered around the `PromptLoader` and `PromptResolver` components, which manage the lifecycle of a prompt from a template file on disk to a rendered string sent to the LLM.

### Key Components

*   **PromptLoader**: Responsible for locating and reading `.jinja2` template files from the file system. It maintains a mapping of template names to their file paths.
*   **PromptResolver**: Handles the rendering logic. It takes a template (or raw string), a dictionary of variables, and uses Jinja2 to produce the final prompt.
*   **Jinja2 Environment**: Configured to support control structures (if/else, for loops) and filters, allowing the prompt to adapt based on the current `MobileAgentState`.

### Data Flow Diagram: Prompt Rendering

The following diagram illustrates how the `MobileAgent` orchestrates state collection and template rendering before calling the LLM.

**Prompt Generation Pipeline**
```mermaid
graph TD
    subgraph "State_Space [MobileAgentState]"
        A["UIState (Accessibility Tree)"]
        B["Screenshots (Base64)"]
        C["Chat History"]
        D["AppCards (Context)"]
    end

    subgraph "Template_Space [Jinja2 Templates]"
        E["fast_agent/system.jinja2"]
        F["manager/system.jinja2"]
        G["executor/system.jinja2"]
    end

    subgraph "Code_Entity_Space [Prompt System]"
        H["PromptLoader.get_prompt()"]
        I["PromptResolver.render()"]
    end

    A & B & C & D --> I
    E & F & G --> H
    H --> I
    I --> J["Final System Prompt"]
    J --> K["LLM Provider (OpenAI/Anthropic/etc)"]
```
**Sources:** [mobilerun/config/prompts/fast_agent/system.jinja2:1-152](), [docs/sdk/configuration.mdx:76-101]()

## Template Structure and Variables

Templates are organized by agent role within the `config/prompts/` directory. Each template has access to a standardized set of variables injected during the `MobileAgent` execution loop.

### Global Template Variables

| Variable | Type | Description |
| :--- | :--- | :--- |
| `platform` | `str` | The target OS (`android` or `ios`). |
| `instruction` | `str` | The high-level goal provided by the user. |
| `ui_state` | `str` | Filtered accessibility tree or coordinate guidance. |
| `vision` | `bool` | Whether vision/screenshots are enabled for the current agent. |
| `screenshot_only` | `bool` | True if the agent is operating without an accessibility tree. |
| `tool_descriptions` | `str` | Generated documentation for tools available in the `ToolRegistry`. |
| `available_secrets` | `list[str]` | IDs of secrets available in the `CredentialManager`. |
| `parallel_tools` | `bool` | Flag to encourage/discourage batched XML tool calls. |
| `app_card` | `str \| None` | Contextual instructions for the foreground application. |

### FastAgent Template Logic
The `FastAgent` system prompt ([mobilerun/config/prompts/fast_agent/system.jinja2:1-152]()) uses conditional logic to adapt to different configurations. For example, it switches between index-based interaction and coordinate-based interaction depending on the `screenshot_only` flag:

```jinja2
{% if screenshot_only %}
- **ui_state**: Screenshot-only device state. Use coordinate tools.
{% else %}
- **ui_state**: A list of all currently visible UI elements with their indices.
{% endif %}
```
**Sources:** [mobilerun/config/prompts/fast_agent/system.jinja2:31-35](), [docs/sdk/configuration.mdx:78-83]()

## Programmatic Overrides

While Mobilerun provides default templates, developers can override them programmatically via the `MobileAgent` constructor or the `MobileConfig` object.

### Overriding via MobileAgent
You can pass a dictionary of raw Jinja2 strings to the `prompts` parameter. This is useful for dynamic prompt generation or testing.

```python
agent = MobileAgent(
    goal="Set an alarm",
    prompts={
        "fast_agent_system": "You are a specialized Alarm Agent. Use tools to set time."
    }
)
```
**Sources:** [docs/sdk/configuration.mdx:43-43]()

### Overriding via Configuration
The `FastAgentConfig`, `ManagerConfig`, and `ExecutorConfig` classes allow specifying custom file paths for templates.

```python
config = MobileConfig(
    agent=AgentConfig(
        fast_agent=FastAgentConfig(
            system_prompt="custom_prompts/my_fast_system.jinja2"
        )
    )
)
```
**Sources:** [docs/sdk/configuration.mdx:81-82](), [docs/sdk/configuration.mdx:90-90](), [docs/sdk/configuration.mdx:99-99]()

## App Cards and Contextual Injection

The `AppCard` system allows the prompt to change dynamically based on the application currently in the foreground. When `AppCardConfig.enabled` is `True`, the `AppCardProvider` looks for a card matching the current package name (e.g., `com.android.settings`).

If found, the content of the card is injected into the prompt, providing the LLM with "tribal knowledge" about that specific app's UI quirks or hidden shortcuts.

**Context Injection Logic**
```mermaid
graph LR
    subgraph "Device_Space"
        DP["DeviceDriver.get_foreground_app()"]
    end

    subgraph "Context_Space"
        AC["AppCardProvider"]
        YAML["package_name.yaml"]
    end

    subgraph "Agent_Space"
        MA["MobileAgent"]
        PR["PromptResolver"]
    end

    DP -- "com.spotify.music" --> AC
    AC -- "Read Card" --> YAML
    YAML -- "App-specific instructions" --> PR
    PR -- "Injected into {{ app_card }}" --> MA
```
**Sources:** [docs/sdk/configuration.mdx:103-113](), [mobilerun/config/prompts/fast_agent/system.jinja2:39-39]()

## Structured Output Integration

When an `output_model` (Pydantic) is provided to the `MobileAgent`, the prompt system automatically appends an `## Output Requirements` section to the system prompt. This section iterates over the Pydantic schema to inform the LLM exactly which data fields must be collected before calling the `complete` tool.

```jinja2
{% if output_schema %}
## Output Requirements
**Required data fields:**
{% for field_name, field_info in output_schema.properties.items() %}
- **{{ field_name }}**: {{ field_info.type }}
{% endfor %}
{% endif %}
```
**Sources:** [mobilerun/config/prompts/fast_agent/system.jinja2:134-151](), [docs/sdk/configuration.mdx:42-42]()

---

# Page: Infrastructure and Development

# Infrastructure and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bounty.yml](.github/workflows/bounty.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [static/mobilerun-dark.png](static/mobilerun-dark.png)
- [static/mobilerun.png](static/mobilerun.png)

</details>



This section provides an overview of the technical foundations supporting the `mobilerun` ecosystem. It covers the automation pipelines that manage releases, the containerization strategy for portable deployment, the testing frameworks ensuring system reliability, and the guidelines for community contributions.

## CI/CD and Release Pipeline

The `mobilerun` project utilizes GitHub Actions to automate the software development lifecycle, ensuring high code quality and seamless distribution. The pipeline manages complex tasks such as version synchronization between the core `mobilerun` package and the `droidrun` compatibility shim.

Key workflows include:
*   **PyPI Publishing**: Automated publishing to PyPI and TestPyPI using OpenID Connect (OIDC) for secure, passwordless authentication.
*   **Version Integrity**: Strict checks to ensure the `pyproject.toml` version matches the git tag and that the compatibility shim is correctly pinned to the core version.
*   **Security Scanning**: Integrated static analysis using `bandit` to identify security vulnerabilities and `safety` to scan for known issues in dependencies.
*   **Community Management**: Automated syncing of GitHub Issue labels (e.g., `eligible`, `bounty-official`, `claimed`) with the project's internal bounty board.

For details, see [CI/CD and Release Pipeline](#9.1).

### Release and Security Flow
The following diagram illustrates how code moves from local development through security gates to public distribution.

**Release Pipeline Logic**
```mermaid
graph TD
    subgraph "Development Space"
        A["Developer Code"] -- "bandit -r mobilerun" --> B["Security Scan"]
        B -- "safety scan" --> C["Dependency Check"]
    end

    subgraph "GitHub Actions Space"
        C -- "git push --tags" --> D["version-check job"]
        D -- "Check pyproject.toml" --> E["build job"]
        E -- "Build mobilerun & droidrun" --> F["publish-to-testpypi"]
        F -- "OIDC Auth" --> G["publish-to-pypi"]
    end

    subgraph "Registry Space"
        G --> H["PyPI: mobilerun"]
        G --> I["PyPI: droidrun (shim)"]
    end
```
Sources: [README.md:117-134](), [.github/workflows/publish.yml:1-30](), [.github/workflows/publish.yml:31-62](), [.github/workflows/bounty.yml:60-73]()

## Docker Deployment

To simplify environment setup and ensure cross-platform consistency, `mobilerun` provides official Docker support. The containerized environment bundles essential system dependencies, such as `android-tools-adb`, which are required for physical device communication.

The `Dockerfile` is optimized for size using a `python:3.12-slim` base and utilizes `uv` for high-performance dependency management. It supports all major LLM provider groups (OpenAI, Anthropic, Gemini, etc.) out of the box.

For details, see [Docker Deployment](#9.2).

### Docker Infrastructure
This diagram maps the Docker configuration to the resulting container environment.

**Containerization Mapping**
```mermaid
graph LR
    subgraph "Dockerfile Definitions"
        DF["Dockerfile"] --> BASE["python:3.12-slim"]
        DF --> PKG["apt-get install android-tools-adb"]
        DF --> UV["uv pip install .[all]"]
    end

    subgraph "Runtime Environment"
        ENTRY["ENTRYPOINT"] --> CLI["/home/mobilerun/.local/bin/mobilerun"]
        VOL["Volumes"] --> ADB["/dev/bus/usb (Host ADB)"]
    end
```
Sources: [Dockerfile:1-10](), [Dockerfile:16-25]()

## Testing

The testing infrastructure is designed to validate the interaction between LLM agents and mobile hardware. Tests cover critical paths including coordinate transformation logic, XML parsing for the `FastAgent`, and the reliability of the `VisualRemoteDriver`.

Key test areas include:
*   **Coordinate Transformation**: Ensuring native device coordinates map correctly to the model's visual field.
*   **Tool Registry**: Verifying that tools are correctly filtered based on device capabilities (e.g., vision-only vs. accessibility-enabled).
*   **Parser Integrity**: Validating that the `FastAgent` correctly interprets XML-based tool calls from LLMs.

For details, see [Testing](#9.3).

Sources: [README.md:103-107]()

## Contributing

`mobilerun` is an open-source project that encourages community participation. The contribution workflow is designed to maintain high standards for code readability and security.

Guidelines include:
*   **Environment Setup**: Standardized use of virtual environments and the `[dev]` dependency group.
*   **Coding Standards**: Mandatory type hinting for all Python functions and adherence to PEP 8.
*   **Skill Documentation**: New agent capabilities should be documented using the `SKILL.md` format to help the LLM understand available actions.

For details, see [Contributing](#9.4).

Sources: [CONTRIBUTING.md:15-26](), [CONTRIBUTING.md:28-40]()

---

# Page: CI/CD and Release Pipeline

# CI/CD and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/black.yml](.github/workflows/black.yml)
- [.github/workflows/bounty.yml](.github/workflows/bounty.yml)
- [.github/workflows/claude-code-review.yml](.github/workflows/claude-code-review.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)

</details>



The `mobilerun` project utilizes GitHub Actions to automate code quality checks, multi-package distribution to PyPI, containerization, and project management tasks. The pipeline ensures version consistency between the core `mobilerun` package and its `droidrun` compatibility shim while providing automated AI-driven code reviews.

## PyPI Distribution Pipeline

The project distributes two distinct packages from a single repository: the primary `mobilerun` package and the `droidrun` compatibility shim [ .github/workflows/publish.yml:47-50 ](). The pipeline enforces strict version parity and dependency pinning before any distribution occurs.

### Version Parity and Validation
Before building artifacts, the `version-check` job performs three critical validations:
1. **Tag Match**: Ensures the Git tag (e.g., `v1.2.3`) matches the `version` field in the root `pyproject.toml` [ .github/workflows/publish.yml:13-20 ]().
2. **Shim Alignment**: Verifies that the version in `compat/pyproject.toml` is identical to the root version [ .github/workflows/publish.yml:21-24 ]().
3. **Dependency Pinning**: Confirms that the `droidrun` shim explicitly pins the specific version of `mobilerun` it is being released with [ .github/workflows/publish.yml:25-28 ]().

### Build and Multi-Stage Publishing
The workflow builds both packages using `pypa/build` and aggregates the `.whl` and `.tar.gz` files into a single `dist/` directory [ .github/workflows/publish.yml:41-52 ](). 

Publishing follows a two-stage promotion strategy:
1. **TestPyPI Staging**: Artifacts are first uploaded to TestPyPI for verification [ .github/workflows/publish.yml:63-87 ]().
2. **Production PyPI**: Upon successful staging, the same artifacts are published to PyPI [ .github/workflows/publish.yml:88-109 ]().

Both stages use OpenID Connect (OIDC) via `pypa/gh-action-pypi-publish`, eliminating the need for long-lived PyPI tokens by using trusted publishers [ .github/workflows/publish.yml:84-109 ]().

### Data Flow: Release Pipeline
The following diagram illustrates the flow from a Git tag to the final package repositories.

Title: Release Pipeline Data Flow
```mermaid
graph TD
    subgraph "GitHub Environment"
        TAG["Git Tag (v*)"] --> VC["version-check"]
        VC --> B["build job"]
        B -->|python -m build| MR_DIST["mobilerun dist/"]
        B -->|python -m build compat/| DR_DIST["droidrun dist/"]
        MR_DIST & DR_DIST --> UPLOAD["upload-artifact"]
    end

    subgraph "Staging"
        TEST_PYPI["TestPyPI"]
        UPLOAD -->|OIDC Trusted Publisher| TEST_PYPI
    end

    subgraph "Production"
        PYPI["PyPI (Production)"]
        TEST_PYPI -->|Success Trigger| PYPI
    end
```
Sources: [ .github/workflows/publish.yml:5-110 ]()

## Docker Image Pipeline

The project maintains a multi-architecture Docker image hosted on GitHub Container Registry (`ghcr.io`) [ .github/workflows/docker.yml:9-10 ]().

- **Triggers**: The workflow executes on any push of a version tag (`v*`) [ .github/workflows/docker.yml:4-6 ]().
- **Architectures**: Uses `docker/setup-qemu-action` and `docker/buildx-action` to build for both `linux/amd64` and `linux/arm64` [ .github/workflows/docker.yml:26-32, 52 ]().
- **Optimization**: The `.dockerignore` file ensures that only the core `droidrun` source, `pyproject.toml`, and `README.md` are included in the build context, excluding local artifacts and virtual environments [ .dockerignore:1-5 ]().

Sources: [ .github/workflows/docker.yml:1-55 ](), [ .dockerignore:1-5 ]()

## AI-Driven Code Review and Interaction

`mobilerun` integrates Claude (via `anthropic/claude-code-action`) to automate PR reviews and provide an interactive AI presence in issues and discussions.

### Automated PR Review
The `Claude Code Review` workflow triggers on pull request creation or synchronization [ .github/workflows/claude-code-review.yml:3-5 ](). It is configured to:
- Evaluate code quality, potential bugs, performance, and security [ .github/workflows/claude-code-review.yml:44-48 ]().
- Reference `CLAUDE.md` for project-specific style and conventions [ .github/workflows/claude-code-review.yml:51 ]().
- Use a restricted set of `gh` CLI tools (via a Bash tool) to post comments directly on the PR [ .github/workflows/claude-code-review.yml:53, 57 ]().

### Interactive AI Commands
A secondary workflow, `Claude Code`, allows maintainers to invoke Claude by tagging `@claude` in issue comments, PR review comments, or issue titles [ .github/workflows/claude.yml:13-19 ](). This workflow grants Claude permission to read CI results, allowing it to help debug failing tests or summarize changes [ .github/workflows/claude.yml:26, 39-41 ]().

Sources: [ .github/workflows/claude-code-review.yml:1-58 ](), [ .github/workflows/claude.yml:1-51 ]()

## Project Board and Bounty Automation

The project uses a custom workflow to sync GitHub Issue labels with a Project V2 board, specifically for managing bounties and development status [ .github/workflows/bounty.yml:1-6 ]().

### Label to Status Mapping
When an issue is labeled, the `update_status` job maps the label to a specific "Status" field option in the project board [ .github/workflows/bounty.yml:58-69 ]():

| Issue Label | Project Board Status |
| :--- | :--- |
| `eligible` | `📝 Eligible` |
| `bounty-official` | `💰 Bounty` |
| `claimed` | `🛠️ In Progress` |

### Technical Implementation
The workflow interacts with the GitHub GraphQL API to:
1. Fetch the Project ID and the metadata for the "Status" field [ .github/workflows/bounty.yml:22-50 ]().
2. Check if the issue is already an item in the project board; if not, it adds it [ .github/workflows/bounty.yml:74-112 ]().
3. Update the `singleSelectOptionId` for the item to reflect the new status [ .github/workflows/bounty.yml:114-134 ]().

Title: Bounty Label Sync Logic
```mermaid
graph TD
    subgraph "GitHub Issue Event"
        L["Label Added"] --> D["Determine OPT_NAME"]
    end

    subgraph "GraphQL API Interaction"
        D -->|Query| META["Fetch ProjectV2SingleSelectField Metadata"]
        META -->|ID Lookup| ITEM["Check for ProjectV2Item"]
        ITEM -->|Missing?| ADD["addProjectV2ItemById"]
        ADD & ITEM -->|Mutation| UPDATE["updateProjectV2ItemFieldValue"]
    end

    UPDATE -->|Success| DONE["Board Updated"]
```
Sources: [ .github/workflows/bounty.yml:1-135 ]()

## Linting and Code Style

Code style is enforced via the `psf/black` action [ .github/workflows/black.yml:15 ]().
- **Frequency**: Runs on every `push` and `pull_request` [ .github/workflows/black.yml:3 ]().
- **Configuration**: Uses Python 3.13 and executes `black --check --diff` to ensure compliance without automatically modifying the source code during the CI phase [ .github/workflows/black.yml:11-17 ]().

Sources: [ .github/workflows/black.yml:1-19 ]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [Dockerfile](Dockerfile)
- [docs/guides/docker.mdx](docs/guides/docker.mdx)
- [static/mobilerun-dark.png](static/mobilerun-dark.png)
- [static/mobilerun.png](static/mobilerun.png)

</details>



The `mobilerun` project provides a containerized execution environment to simplify deployment, ensure dependency isolation, and facilitate execution in CI/CD pipelines or headless servers. This page documents the Docker infrastructure, image construction, and the specialized configuration required to bridge physical USB devices into a containerized environment.

## Dockerfile Structure

The `mobilerun` Docker image is based on `python:3.12-slim` to minimize image size while providing a modern Python runtime [Dockerfile:1-1]().

### Build Process
The image construction follows these key phases:

1.  **System Dependencies**: Installs `android-tools-adb` for device communication and `curl` for tool acquisition [Dockerfile:6-10]().
2.  **User Isolation**: Creates a non-root user `mobilerun` (UID/GID 1000) to improve security [Dockerfile:3-4]().
3.  **Package Management**: Uses `uv` for fast, reproducible dependency resolution [Dockerfile:16-16]().
4.  **Dependency Groups**: Installs the core package along with all LLM provider extras: `google`, `anthropic`, `openai`, `deepseek`, `ollama`, and `openrouter` [Dockerfile:22-23]().

### Entrypoint and Command
The image is configured to act as a wrapper around the `mobilerun` CLI:
*   **Entrypoint**: Set to `.venv/bin/mobilerun`, allowing users to pass any CLI subcommand (e.g., `run`, `ping`, `doctor`) directly to the `docker run` command [Dockerfile:25-25]().
*   **Default Command**: Defaults to `setup` if no arguments are provided [Dockerfile:27-27]().

**Sources:**
* [Dockerfile:1-28]()
* [.dockerignore:1-5]()

## Host Configuration for USB Passthrough

Running `mobilerun` in Docker requires specialized host-to-container mapping to allow the ADB client inside the container to communicate with physical hardware.

### Udev Rules for Persistent Mapping
Because USB mount paths can change upon reconnection, a `udev` rule is recommended to create a static symlink at `/dev/phone1/phone` [docs/guides/docker.mdx:31-36]().

**Rule Template (`/etc/udev/rules.d/51-android.rules`):**
```bash
SUBSYSTEM=="usb", ATTR{idVendor}=="XXXX", ATTR{idProduct}=="YYYY", ATTR{serial}=="SSSS", MODE="0666", GROUP="plugdev", SYMLINK+="phone1/phone"
```
*   `XXXX`/`YYYY`: Vendor and Product IDs (found via `lsusb`) [docs/guides/docker.mdx:17-24]().
*   `SSSS`: Device Serial Number [docs/guides/docker.mdx:34-34]().

### ADB Conflict Resolution
The ADB server on the host machine must be terminated before starting the container to prevent the host from "claiming" the device interface exclusively [docs/guides/docker.mdx:45-49]().

**Sources:**
* [docs/guides/docker.mdx:8-50]()

## Container Runtime Configuration

To successfully run an agent within Docker, several flags must be passed to the `docker run` command to handle permissions and device mounting.

### Required Docker Options

| Option | Purpose |
| :--- | :--- |
| `--group-add plugdev` | Grants the container user permission to access USB hardware [docs/guides/docker.mdx:63-63](). |
| `--device /dev/phone1/phone:/dev/phone` | Maps the static host device path to the container [docs/guides/docker.mdx:64-64](). |
| `--volume /dev/bus/usb:/dev/bus/usb` | Mounts the USB bus for device discovery [docs/guides/docker.mdx:65-65](). |
| `--volume ~/.android:/home/mobilerun/.android` | Persists ADB keys so authorization prompts are not repeated [docs/guides/docker.mdx:66-66](). |

### Deployment Workflow Diagram

The following diagram illustrates the flow from the Host OS through the Docker boundary to the `mobilerun` application logic.

**Title: Docker Device Communication Flow**
```mermaid
graph TD
    subgraph "Host OS"
        USB["Physical Android Device"]
        UDEV["udev Rules (/etc/udev/rules.d)"]
        DEV_NODE["/dev/phone1/phone"]
        ADB_HOST["ADB Server (Must be KILLED)"]
    end

    subgraph "Docker Container"
        direction TB
        ADB_CLIENT["ADB Client (android-tools-adb)"]
        APP["mobilerun CLI (.venv/bin/mobilerun)"]
        DRIVER["AndroidDriver Class"]
    end

    USB --> UDEV
    UDEV --> DEV_NODE
    DEV_NODE -- "--device mapping" --> ADB_CLIENT
    ADB_CLIENT --> DRIVER
    DRIVER --> APP
    APP -- "Subcommands (run, ping, setup)" --> User
```
**Sources:**
* [docs/guides/docker.mdx:59-78]()
* [Dockerfile:6-25]()

## Usage Examples

### Verification and Setup
Before running tasks, initialize the device portal and verify connectivity:

```bash
# Install Portal APK and setup environment
docker run --group-add plugdev --device /dev/phone1/phone:/dev/phone \
  --volume /dev/bus/usb:/dev/bus/usb --volume ~/.android:/home/mobilerun/.android \
  ghcr.io/droidrun/mobilerun:latest setup

# Verify connection
docker run --group-add plugdev --device /dev/phone1/phone:/dev/phone \
  --volume /dev/bus/usb:/dev/bus/usb --volume ~/.android:/home/mobilerun/.android \
  ghcr.io/droidrun/mobilerun:latest ping
```
[docs/guides/docker.mdx:80-106]()

### Executing Agent Tasks
Pass environment variables for LLM API keys to the container:

```bash
docker run --group-add plugdev --device /dev/phone1/phone:/dev/phone \
  --volume /dev/bus/usb:/dev/bus/usb --volume ~/.android:/home/mobilerun/.android \
  --env GOOGLE_API_KEY=your_key \
  ghcr.io/droidrun/mobilerun:latest run "Check my latest emails"
```
[docs/guides/docker.mdx:113-114]()

## CI/CD Pipeline

The project uses GitHub Actions to automate multi-architecture builds (`linux/amd64`, `linux/arm64`) [`.github/workflows/docker.yml:52-52`]().

**Title: Docker Build and Publish Pipeline**
```mermaid
sequenceDiagram
    participant Git as GitHub Repository
    participant GHA as GitHub Actions (docker.yml)
    participant QEMU as QEMU/Buildx
    participant GHCR as ghcr.io (Container Registry)

    Git->>GHA: Push Tag (v*)
    GHA->>GHA: Log in to GHCR
    GHA->>QEMU: Setup Multi-arch (amd64, arm64)
    QEMU->>QEMU: Build Image using uv
    GHA->>GHCR: Push Image with Metadata Tags
```

**Sources:**
* [.github/workflows/docker.yml:1-55]()
* [Dockerfile:16-23]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobilerun/agent/fast_agent/xml_parser.py](mobilerun/agent/fast_agent/xml_parser.py)
- [mobilerun/cli/tui/app.py](mobilerun/cli/tui/app.py)
- [tests/test_fast_agent_xml_parser.py](tests/test_fast_agent_xml_parser.py)
- [tests/test_portal_asset_selection.py](tests/test_portal_asset_selection.py)
- [tests/test_vision_only_run_cli.py](tests/test_vision_only_run_cli.py)
- [tests/test_visual_remote_connection.py](tests/test_visual_remote_connection.py)

</details>



The `mobilerun` test suite is designed to validate core agent logic, device driver communication, and infrastructure components like configuration management and XML parsing. The suite utilizes `unittest` and `pytest` patterns, employing extensive mocking to simulate hardware devices and LLM responses.

## Visual Remote and Driver Testing

Testing for the `VisualRemoteDriver` focuses on the translation between model-space coordinates and physical device pixels, as well as the filtering of the tool registry based on remote device capabilities.

### Coordinate Transformation and Communication
The `VisualRemoteDriver` communicates with a remote backend via HTTP. Tests verify that the driver correctly reports its platform and supported actions based on the JSON response from the `/devices` endpoint [tests/test_visual_remote_connection.py:120-131]().

Key behaviors validated include:
* **Coordinate Scaling**: Actions like `tap` and `swipe` must send pixel coordinates relative to the actual screenshot size [tests/test_visual_remote_connection.py:152-173]().
* **Capability Enforcement**: If a device capability (e.g., `open_app`) is marked as `False` in the remote manifest, the driver must return a failure message without attempting a POST request [tests/test_visual_remote_connection.py:185-191]().
* **Connection Management**: The driver must fail if multiple devices are available but no specific `device_id` is provided [tests/test_visual_remote_connection.py:132-141]().

### Tool Registry Filtering
The `MobileAgent` uses `_effective_disabled_tools` to prune the `ToolRegistry` when operating in vision-only or remote modes. Tests ensure that UI-tree-dependent tools (like `click_area`) are disabled when the driver does not support accessibility trees [tests/test_visual_remote_connection.py:220-235]().

### Vision-Only Data Flow
The following diagram illustrates how the `VisualRemoteDriver` bridges the gap between the LLM's visual perception and the remote device's execution environment.

**Visual Remote Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Prompt"] -- "contains" --> B["Screenshot with Grid"]
        C["LLM Output"] -- "predicts" --> D["Relative Coordinates (0-1000)"]
    end

    subgraph "Code Entity Space"
        D --> E["VisualRemoteDriver.tap(x, y)"]
        E --> F["ScreenshotOnlyStateProvider"]
        F -- "scales to" --> G["Pixel Coordinates"]
        G --> H["HTTP POST /action"]
    end

    subgraph "Hardware Space"
        H --> I["Remote Physical Device"]
    end
```
Sources: [tests/test_visual_remote_connection.py:152-173](), [tests/test_visual_remote_connection.py:220-235]()

## CLI and Configuration Testing

The `test_vision_only_run_cli.py` suite validates the `run` command's ability to correctly initialize agents with specific configurations based on CLI flags.

### Flag Forwarding
Tests verify that flags like `--vision-only` and `--control-backend visual-remote` are correctly mapped to the `MobileConfig` object [tests/test_vision_only_run_cli.py:13-55](). Specifically, when `visual-remote` is selected, the system must:
1. Force `vision_only` mode for all sub-agents (Manager, Executor, FastAgent) [tests/test_vision_only_run_cli.py:127-136]().
2. Skip platform-specific discovery steps like `discover_ios_portal` or `adb` cleanup [tests/test_vision_only_run_cli.py:103-126]().

Sources: [tests/test_vision_only_run_cli.py:13-55](), [tests/test_vision_only_run_cli.py:103-136]()

## FastAgent XML Parser Testing

The `FastAgent` relies on an XML-based tool-calling protocol. The `xml_parser.py` module is tested for robustness against LLM hallucinations and malformed output.

### Parsing Patterns
The parser identifies `<function_calls>` blocks and extracts `<invoke>` elements. Key test cases include:
* **Deduplication**: LLMs occasionally repeat the same XML block twice in a single response. The parser identifies and drops adjacent exact duplicates to prevent redundant execution [mobilerun/agent/fast_agent/xml_parser.py:159-173](), [tests/test_fast_agent_xml_parser.py:7-30]().
* **Parameter Coercion**: String values from XML are coerced into Python types (`int`, `float`, `bool`, `list`) based on a provided schema [mobilerun/agent/fast_agent/xml_parser.py:202-231]().
* **Sanitization**: Content inside `<parameter>` tags is escaped to prevent raw characters (like `&` or `<`) from breaking the `ElementTree` parser [mobilerun/agent/fast_agent/xml_parser.py:186-199]().

**XML Parser Data Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Raw["LLM Text Output"] -- "contains" --> XML["<function_calls>..."]
    end

    subgraph "Code Entity Space"
        XML --> P["parse_tool_calls()"]
        P --> S["_sanitize_param_content()"]
        S --> ET["xml.etree.ElementTree"]
        ET --> C["_coerce_param()"]
        C --> TC["ToolCall Object"]
    end
```
Sources: [mobilerun/agent/fast_agent/xml_parser.py:45-80](), [tests/test_fast_agent_xml_parser.py:7-30](), [mobilerun/agent/fast_agent/xml_parser.py:186-199]()

## Portal Asset Selection

The `test_portal_asset_selection.py` suite ensures that the `portal.py` module correctly identifies and downloads the appropriate Android Portal APK from GitHub releases.

### Selection Logic
The selection logic follows a priority hierarchy:
1. **Name Matching**: It looks for patterns like `com.mobilerun.portal-*-debug.apk` or `mobilerun-portal-v*.apk` [tests/test_portal_asset_selection.py:93-124]().
2. **Preference**: Debug builds are preferred over unsigned release builds for development ease [tests/test_portal_asset_selection.py:93-104]().
3. **Fallback**: If the GitHub API fails (e.g., rate limiting), the system retries using the `ungh.cc` mirror [tests/test_portal_asset_selection.py:157-185]().

Sources: [tests/test_portal_asset_selection.py:93-104](), [tests/test_portal_asset_selection.py:157-185]()

## Running Tests

Tests can be executed using standard Python test runners.

### Execution Commands
To run the full suite:
```bash
pytest tests/
```

To run a specific test file:
```bash
python3 -m unittest tests/test_fast_agent_xml_parser.py
```

### Environment Requirements
Most tests use `unittest.mock` to avoid external dependencies. However, some integration-style tests (like those in `test_portal_asset_selection.py`) may require a mocked network environment or specific filesystem structures. The `_load_portal_module` helper is used to inject stubs for complex dependencies like `rich` or `async_adbutils` during testing [tests/test_portal_asset_selection.py:8-52]().

Sources: [tests/test_portal_asset_selection.py:8-52]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [setup.py](setup.py)

</details>



This page documents the contribution workflow for Mobilerun, including environment setup, coding standards, security requirements, and documentation formats. Mobilerun is an open-source framework (MIT) for controlling mobile devices through LLM agents, and contributions are managed through a standard GitHub fork-and-pull-request model [CONTRIBUTING.md:1-13]().

## Development Environment Setup

To contribute to the codebase, you must set up a local development environment using Python 3.11 to 3.13 [README.md:54-54](). Python 3.14 is currently unsupported.

### Setup Workflow
1. **Fork and Clone**: Create a personal fork of the repository and clone it locally [CONTRIBUTING.md:7-12]().
2. **Virtual Environment**: Create a dedicated environment to isolate dependencies [CONTRIBUTING.md:17-21]().
3. **Editable Installation**: Install the package in editable mode with development dependencies. This includes tools for linting, testing, and security scanning [CONTRIBUTING.md:23-26]().

```bash
# Example setup
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

**Sources:** [CONTRIBUTING.md:7-26](), [README.md:54-54]()

## Coding Standards

Contributors must adhere to the following technical requirements to ensure code quality and maintainability:

### Type Hinting and Style
*   **Type Hints**: All new Python functions and classes must include type hints [CONTRIBUTING.md:36-36]().
*   **PEP 8**: The project follows PEP 8 style guidelines [CONTRIBUTING.md:37-37]().
*   **Docstrings**: Descriptive docstrings are required for all public API components [CONTRIBUTING.md:57-57]().
*   **Language**: English is the mandatory language for all code comments, commit messages, and documentation [CONTRIBUTING.md:105-114]().

### Repository Structure Reference
When adding new features, place code according to the existing module hierarchy:

| Component | Path | Description |
| :--- | :--- | :--- |
| **MobileAgent** | `mobilerun/agent/droid/` | Orchestration logic [SKILL.md:37-37]() |
| **CodeActAgent** | `mobilerun/agent/codeact/` | Direct execution mode [SKILL.md:38-38]() |
| **Tools** | `mobilerun/tools/` | ADB, iOS, and Portal client implementations [SKILL.md:42-42]() |
| **Prompts** | `mobilerun/config/prompts/` | Jinja2 templates for agents [SKILL.md:44-44]() |
| **Credentials** | `mobilerun/credential_manager/` | YAML-based storage logic [SKILL.md:46-46]() |

**Sources:** [CONTRIBUTING.md:35-58](), [SKILL.md:33-48](), [CONTRIBUTING.md:105-114]()

## Security Scanning

Mobilerun integrates security checks to identify vulnerabilities in both the source code and third-party dependencies. Running these checks is a prerequisite for submitting a Pull Request [README.md:117-123]().

### Security Tooling Workflow

| Tool | Purpose | Command |
| :--- | :--- | :--- |
| **Bandit** | Finds common security issues (e.g., unsafe imports, hardcoded passwords) in Python code [README.md:125-128](). | `bandit -r mobilerun` |
| **Safety** | Scans installed dependencies against known vulnerability databases [README.md:130-133](). | `safety scan` |

### Security Validation Diagram
The following diagram illustrates the security gate in the contribution pipeline.

**Security Validation Pipeline**
```mermaid
graph TD
    subgraph "LocalDevelopment"
        "Dev"["Developer Code"] -- "Manual Run" --> "BanditScan"["bandit -r mobilerun"]
        "Dev" -- "Manual Run" --> "SafetyScan"["safety scan"]
    end

    subgraph "ValidationGate"
        "BanditScan" -- "Pass" --> "PR"["Pull Request"]
        "SafetyScan" -- "Pass" --> "PR"
        "BanditScan" -- "Fail" --> "Fix"["Refactor Code"]
        "SafetyScan" -- "Fail" --> "Update"["Update pyproject.toml"]
    end

    "Fix" --> "Dev"
    "Update" --> "Dev"
```

**Sources:** [README.md:117-134](), [CONTRIBUTING.md:67-83]()

## Agent Skill Documentation (SKILL.md)

Mobilerun utilizes a `SKILL.md` file to provide a high-level reference for the agent's capabilities and repository structure. This file serves as a "meta-documentation" layer for LLMs and developers alike [SKILL.md:1-4]().

### SKILL.md Structure
When contributing features that change the system's architecture or toolset, the `SKILL.md` must be updated to reflect:
*   **Architecture Modes**: Updates to Reasoning mode vs. Direct mode [SKILL.md:20-24]().
*   **Atomic Actions**: Any new tools added to the agent's repertoire (e.g., `click`, `swipe`, `open_app`) [SKILL.md:28-29]().
*   **Path Mapping**: Changes to the internal directory structure [SKILL.md:35-47]().

### Entity Mapping: Natural Language to Code
This diagram bridges the conceptual "Skills" described in documentation to the actual Python entities in the codebase.

**Skill-to-Code Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        "ReasoningMode"["'Reasoning Mode'"]
        "DirectMode"["'Direct Mode'"]
        "AtomicActions"["'Atomic Actions'"]
    end

    subgraph "CodeEntitySpace"
        "MobileAgent"["mobilerun.agent.droid.MobileAgent"]
        "CodeActAgent"["mobilerun.agent.codeact.CodeActAgent"]
        "ToolRegistry"["mobilerun.agent.utils.executor"]
    end

    "ReasoningMode" -- "implemented by" --> "MobileAgent"
    "DirectMode" -- "implemented by" --> "CodeActAgent"
    "AtomicActions" -- "managed in" --> "ToolRegistry"
```

**Sources:** [SKILL.md:1-48]()

## Pull Request Process

The project follows a strict review process for all contributions [CONTRIBUTING.md:85-91]().

1.  **Documentation**: Ensure `README.md` and the `docs/` directory are updated if functionality changes [CONTRIBUTING.md:54-58]().
2.  **Changelog**: Update the changelog for significant changes [CONTRIBUTING.md:88-88]().
3.  **Review**: At least one maintainer must approve the PR before merging [CONTRIBUTING.md:89-90]().
4.  **Versioning**: Versioning follows Semantic Versioning (SemVer) and is handled by maintainers during the release process [CONTRIBUTING.md:92-94]().

**Sources:** [CONTRIBUTING.md:85-94]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compat/pyproject.toml](compat/pyproject.toml)
- [mobilerun/agent/droid/droid_agent.py](mobilerun/agent/droid/droid_agent.py)
- [mobilerun/agent/executor/executor_agent.py](mobilerun/agent/executor/executor_agent.py)
- [mobilerun/agent/fast_agent/fast_agent.py](mobilerun/agent/fast_agent/fast_agent.py)
- [mobilerun/agent/manager/manager_agent.py](mobilerun/agent/manager/manager_agent.py)
- [mobilerun/agent/manager/stateless_manager_agent.py](mobilerun/agent/manager/stateless_manager_agent.py)
- [mobilerun/agent/utils/oauth/anthropic_oauth_llm.py](mobilerun/agent/utils/oauth/anthropic_oauth_llm.py)
- [mobilerun/agent/utils/oauth/gemini_oauth_code_assist_llm.py](mobilerun/agent/utils/oauth/gemini_oauth_code_assist_llm.py)
- [mobilerun/agent/utils/oauth/openai_oauth_llm.py](mobilerun/agent/utils/oauth/openai_oauth_llm.py)
- [mobilerun/cli/doctor.py](mobilerun/cli/doctor.py)
- [mobilerun/config_example.yaml](mobilerun/config_example.yaml)
- [mobilerun/config_manager/config_manager.py](mobilerun/config_manager/config_manager.py)
- [mobilerun/mcp/adapter.py](mobilerun/mcp/adapter.py)
- [mobilerun/portal.py](mobilerun/portal.py)
- [mobilerun/telemetry/tracker.py](mobilerun/telemetry/tracker.py)
- [mobilerun/tools/driver/__init__.py](mobilerun/tools/driver/__init__.py)
- [mobilerun/tools/driver/visual_remote.py](mobilerun/tools/driver/visual_remote.py)
- [mobilerun/tools/helpers/__init__.py](mobilerun/tools/helpers/__init__.py)
- [mobilerun/tools/ui/state.py](mobilerun/tools/ui/state.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_visual_remote_connection.py](tests/test_visual_remote_connection.py)
- [uv.lock](uv.lock)

</details>



This glossary defines the core technical terms, domain concepts, and architectural components used within the `mobilerun` codebase. It serves as a reference for developers to map high-level descriptions to specific code entities.

## Core System Concepts

### MobileAgent (DroidAgent)
The top-level orchestration engine that implements a `llama-index` `Workflow`. It manages the lifecycle of a task, coordinating between reasoning agents or direct execution agents.
*   **Implementation:** `MobileAgent` class in [mobilerun/agent/droid/droid_agent.py:123-164]().
*   **Data Flow:** Receives a `goal` (instruction) and manages the `MobileAgentState` throughout the workflow.
*   **Modes:** Supports `reasoning=True` (Manager/Executor loop) and `reasoning=False` (FastAgent direct execution) [mobilerun/agent/droid/droid_agent.py:127-130]().

### MobileAgentState
The shared, mutable state object passed between workflow steps. It stores the execution history, current plan, errors, and custom variables.
*   **Implementation:** `MobileAgentState` class in [mobilerun/agent/droid/state.py]().
*   **Key Fields:** `instruction`, `action_history`, `summary_history`, `last_ui_state`, and `custom_variables` [mobilerun/agent/droid/droid_agent.py:167-180]().

### Reasoning Mode vs. Fast Mode
*   **Reasoning Mode:** A dual-agent architecture where a `ManagerAgent` creates high-level plans/subgoals and an `ExecutorAgent` translates those subgoals into tool calls [mobilerun/agent/droid/droid_agent.py:7-8]().
*   **Fast Mode:** Uses `FastAgent`, which employs a ReAct-style loop with XML-based tool calling for immediate execution without a separate planning stage [mobilerun/agent/fast_agent/fast_agent.py:1-6]().

---

## Agent Roles

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ManagerAgent** | Responsible for analyzing UI state, creating plans, tracking progress, and deciding task completion. | [mobilerun/agent/manager/manager_agent.py:64-73]() |
| **ExecutorAgent** | Receives subgoals from the Manager and executes specific tools (tap, swipe, etc.) to achieve them. | [mobilerun/agent/executor/executor_agent.py]() |
| **FastAgent** | A high-speed agent that uses an XML protocol (`<function_calls>`) to interact with the device. | [mobilerun/agent/fast_agent/fast_agent.py:59-65]() |
| **StatelessManagerAgent** | A variant of the Manager that does not rely on local workflow context, often used for specific sub-tasks. | [mobilerun/agent/manager/stateless_manager_agent.py]() |

---

## Device & Driver Abstractions

### DeviceDriver
The hardware abstraction layer. Every platform (Android, iOS, Visual Remote) must implement this interface to provide basic actions like `screenshot`, `tap`, and `swipe`.
*   **Base Class:** `DeviceDriver` in [mobilerun/tools/driver/base.py]().
*   **Android:** `AndroidDriver` uses ADB and the Portal APK [mobilerun/tools/driver/android.py]().
*   **iOS:** `IOSDriver` communicates via HTTP to an iOS portal [mobilerun/tools/driver/ios.py]().
*   **Visual Remote:** `VisualRemoteDriver` connects to a remote HTTP server (e.g., a browser-based emulator) [mobilerun/tools/driver/visual_remote.py:83-87]().

### Portal
A companion application installed on the mobile device that provides deep accessibility access and high-performance screen capture.
*   **Android Package:** `com.mobilerun.portal` [mobilerun/portal.py:32]().
*   **Communication:** Uses a dual-channel approach: TCP for commands and a Content Provider for large data transfers [mobilerun/portal.py:4-7]().

### UIState
A structured representation of the device screen, including the accessibility tree, element coordinates, and metadata.
*   **Implementation:** `UIState` in [mobilerun/tools/ui/state.py]().
*   **Resolution:** Used to map textual element descriptions to precise `(x, y)` pixel coordinates [mobilerun/tools/ui/state.py]().

---

## System Architecture Diagrams

### Workflow Execution Flow
This diagram shows how `MobileAgent` routes events based on the reasoning configuration.

**Logic to Code Entity Mapping**
```mermaid
graph TD
    Start["StartEvent (User Goal)"] --> Init["MobileAgent.__init__"]
    Init --> Resolve["MobileAgent.start_handler"]
    
    subgraph "Reasoning Mode (reasoning=True)"
        Resolve --> Manager["ManagerAgent.run"]
        Manager --> Plan["ManagerPlanEvent"]
        Plan --> Executor["ExecutorAgent.run"]
        Executor --> Result["ExecutorResultEvent"]
        Result --> Manager
    end
    
    subgraph "Fast Mode (reasoning=False)"
        Resolve --> Fast["FastAgent.run"]
        Fast --> FastResult["FastAgentResultEvent"]
    end
    
    Manager -- "Stop Signal" --> Stop["StopEvent"]
    FastResult --> Stop
    
    Sources["Sources: [mobilerun/agent/droid/droid_agent.py:123-164](), [mobilerun/agent/fast_agent/fast_agent.py:59-65]()"]
```

### Driver and State Provider Hierarchy
Maps the relationship between the hardware drivers and the UI state extraction logic.

**Natural Language to Code Entity Space**
```mermaid
graph LR
    subgraph "Driver Layer"
        AD["AndroidDriver"]
        ID["IOSDriver"]
        VRD["VisualRemoteDriver"]
    end

    subgraph "State Providers (UI Extraction)"
        ASP["AndroidStateProvider"]
        ISP["IOSStateProvider"]
        SOSP["ScreenshotOnlyStateProvider"]
    end

    subgraph "Data Entities"
        UIS["UIState (Coordinates/Tree)"]
    end

    AD --> ASP
    ID --> ISP
    VRD --> SOSP
    
    ASP --> UIS
    ISP --> UIS
    SOSP --> UIS

    Sources["Sources: [mobilerun/agent/droid/droid_agent.py:78-92](), [mobilerun/tools/ui/screenshot_provider.py](), [mobilerun/tools/ui/state.py]()"]
```

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ADB** | Android Debug Bridge. The underlying protocol used by `AndroidDriver`. | [mobilerun/tools/driver/android.py]() |
| **App Card** | Metadata/context about a specific app (deep links, common UI paths) injected into prompts. | [mobilerun/app_cards/app_card_provider.py:110-115]() |
| **MCP** | Model Context Protocol. Integration that allows the agent to use external tools via an MCP server. | [mobilerun/mcp/adapter.py:68-70]() |
| **PKCE** | Proof Key for Code Exchange. Used in OAuth flows for Gemini, OpenAI, and Anthropic. | [mobilerun/agent/utils/oauth/gemini_oauth_code_assist_llm.py:55-59]() |
| **ReAct** | Reasoning and Acting. The loop used by `FastAgent` (Thought -> Action -> Observation). | [mobilerun/agent/fast_agent/fast_agent.py:62]() |
| **ToolRegistry** | A central repository of all functions available to the agent (tap, swipe, open_app). | [mobilerun/agent/utils/signatures.py:49]() |
| **Trajectory** | A recorded sequence of actions and states, often saved as a JSON file for replay or training. | [mobilerun/agent/trajectory.py:43]() |
| **Vision Only** | A mode where the agent relies strictly on screenshots and coordinate grids, ignoring the accessibility tree. | [mobilerun/agent/droid/droid_agent.py:110-115]() |

---

## Configuration & Credentials

### MobileConfig
The root configuration object, typically loaded from `config.yaml`. It contains sub-configs for agents, devices, tools, and tracing.
*   **Implementation:** `MobileConfig` in [mobilerun/config_manager/config_manager.py:61]().

### CredentialManager
An interface for managing secrets (API keys, OAuth tokens). The `FileCredentialManager` implementation reads from `credentials.yaml`.
*   **Implementation:** `CredentialManager` and `FileCredentialManager` in [mobilerun/credential_manager.py:66]().
*   **OAuth Paths:** Specific paths for Gemini, OpenAI, and Anthropic tokens are managed in `credential_paths.py` [mobilerun/agent/utils/oauth/gemini_oauth_code_assist_llm.py:30]().

### PromptResolver
Dynamically resolves Jinja2 templates for system and user prompts, allowing for runtime overrides and variable injection.
*   **Implementation:** `PromptResolver` in [mobilerun/agent/utils/prompt_resolver.py:48]().
*   **Loading:** Uses `PromptLoader` to fetch templates from the filesystem [mobilerun/config_manager/prompt_loader.py:49]().

Sources: [mobilerun/agent/droid/droid_agent.py](), [mobilerun/agent/fast_agent/fast_agent.py](), [mobilerun/agent/manager/manager_agent.py](), [mobilerun/portal.py](), [mobilerun/tools/ui/state.py](), [mobilerun/agent/utils/oauth/gemini_oauth_code_assist_llm.py]().