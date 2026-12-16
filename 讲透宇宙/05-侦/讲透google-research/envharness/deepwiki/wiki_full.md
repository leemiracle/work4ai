# Page: EnvHarness Overview

# EnvHarness Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [envharness/__init__.py](envharness/__init__.py)

</details>



**EnvHarness** is a framework designed to transform static, frozen benchmarks into dynamic learning environments for autonomous LLM agents. Rather than modifying the internal code of a benchmark (e.g., ALFWorld, SWE-bench, or WebArena), EnvHarness wraps the environment in a "harness" layer that intercepts and modifies the interaction between the agent and the world [README.md:16-21]().

The core philosophy is to enable an **LLM Designer Agent** to diagnose an agent's weaknesses from interaction traces and then programmatically mutate the environment to target those specific flaws [README.md:39-44](). This creates a targeted curriculum that co-evolves with the agent's capabilities.

### Key Concepts

EnvHarness operates on the principle that while an environment's internal logic remains "frozen," the layer through which the agent acts can be reshaped. This is achieved through three primary harness components:

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Setup** | Reshapes the initial state ($S_0$) by replaying actions within the environment before the agent takes control. | `envharness.harnesses.Setup` [envharness/__init__.py:61]() |
| **Rules** | Reshapes interaction dynamics by filtering **A**ctions, modifying **T**ransitions, or filtering **O**bservations. | `envharness.harnesses.Rules` [envharness/__init__.py:61]() |
| **Link** | Composes tasks from different environments into a single unified session. | `envharness.harnesses.Link` [envharness/__init__.py:61]() |

For a detailed breakdown of the terminology, see [Key Concepts and Terminology](#1.2).

### System Relationship: Natural Language to Code Entities

The following diagram bridges the conceptual "Natural Language Space" of environment mutation to the specific "Code Entity Space" used in the EnvHarness implementation.

**Environment Mutation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Change how the world works'"]
        B["'Start in a different state'"]
        C["'Combine multiple tasks'"]
    end

    subgraph "Code Entity Space"
        direction LR
        A_Code["Rules subclass"]
        B_Code["Setup(in_env_actions=...)"]
        C_Code["Link(next_env=...)"]
        
        A_Code -.->|implements| RulesHook["Rules.filter_action()"]
        A_Code -.->|implements| RulesHook2["Rules.modify_transition()"]
        A_Code -.->|implements| RulesHook3["Rules.filter_observation()"]
    end

    A --> A_Code
    B --> B_Code
    C --> C_Code
```
**Sources:** [README.md:23-32](), [envharness/__init__.py:51-64](), [envharness/harnesses/__init__.py:1-20]()

### High-Level Architecture

EnvHarness follows a decorator pattern where an `EnvHarness` is itself an `ActionableEnv` that wraps another `ActionableEnv`. This allows for a **Harness Stack** where multiple mutations can be layered on top of a base environment bridge [README.md:61-63]().

**The Harness Stack and Execution Flow**
```mermaid
sequenceDiagram
    participant P as "PolicyAgent"
    participant H as "EnvHarness (Rules/Setup)"
    participant B as "Bridge (e.g., SwebenchEnv)"
    participant E as "External Environment (Docker/Browser)"

    P->>H: step(Action)
    Note over H: Rules.filter_action()
    H->>B: step(Action)
    B->>E: Execute Command
    E-->>B: Raw Result
    B-->>H: EnvResponse
    Note over H: Rules.modify_transition()
    Note over H: Rules.filter_observation()
    H-->>P: EnvResponse (Mutated)
```
**Sources:** [README.md:37-38](), [envharness/__init__.py:33-49]()

### Major Subsystems

1.  **Core Architecture**: Defines the `ActionableEnv` interface and the Pydantic data contracts (e.g., `Action`, `Observation`, `Trace`) that ensure interoperability across different benchmarks.
    *   For details, see [Core Architecture](#2).
2.  **Environment Bridges**: Adapters that map specific benchmarks like **ALFWorld**, **SWE-bench**, and **WebArena** to the standard EnvHarness interface.
    *   For details, see [Environment Bridges](#4).
3.  **Agents & Orchestration**: The `Orchestrator` drives the diagnostic loop where the `HarnessAgent` (Designer) creates `Candidates` (mutations) and the `PolicyAgent` (Executor) attempts to solve them.
    *   For details, see [Agents](#5) and [Orchestration](#6).
4.  **Reasoning Bank**: A system for inducing "skills" or "memory items" from successful trajectories to improve future agent performance.
    *   For details, see [Reasoning Bank and Skill Induction](#8).

### Getting Started
To begin using EnvHarness, you will need to set up the per-benchmark conda environments and configure your LLM provider credentials (OpenAI, Anthropic, or Gemini).
*   For details, see [Getting Started](#1.1).

---
**Sources:**
- [README.md:1-68]()
- [envharness/__init__.py:29-101]()
- [CONTRIBUTING.md:1-29]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [envharness/__init__.py](envharness/__init__.py)

</details>



EnvHarness is designed to wrap static benchmarks in a dynamic layer of LLM-generated code. Because it supports diverse benchmarks—ranging from simple text games to Docker-based software engineering tasks—the setup process involves configuring both the core library and the specific dependencies required by each benchmark "bridge."

## 1. Installation and Environment Setup

EnvHarness uses a modular approach to dependencies. The core library is lightweight, while each benchmark (ALFWorld, SWE-bench, etc.) requires its own environment due to conflicting requirements (e.g., specific versions of PyTorch, Playwright, or Docker).

### Core Installation
The core library provides the `ActionableEnv` and `EnvHarness` interfaces, the orchestrator, and the LLM infrastructure.

```bash
git clone https://github.com/google-research/envharness
cd envharness
pip install -e .
```

### Per-Benchmark Environments
To avoid dependency hell, users should create separate Conda environments for each benchmark. The `README.md` and `check_env.py` tool provide guidance on these requirements.

| Benchmark | Key Dependencies | Setup Requirement |
| :--- | :--- | :--- |
| **Toy24** | None | Included in core `pip install`. |
| **ALFWorld** | `alfworld`, `pytorch` | Requires `alfworld-setup` for data. |
| **SWE-bench** | `docker`, `swebench` | Requires a running Docker daemon. |
| **WebArena** | `browsergym`, `playwright` | Requires Playwright browser installation. |
| **Spreadsheet** | `LibreOffice` | Requires local LibreOffice for grading. |

**Sources:** [README.md:64-78](), [envharness/__init__.py:66-78]()

---

## 2. Credential Configuration

EnvHarness supports multiple LLM providers through a unified interface. Configuration is primarily handled via environment variables, which the `infra` layer uses to initialize `LLMClient` implementations.

### Supported Providers
1.  **OpenAI**: Requires `OPENAI_API_KEY`.
2.  **Claude (Vertex AI)**: Requires `GOOGLE_CLOUD_PROJECT` and Google Cloud Application Default Credentials (ADC).
3.  **Gemini**: Requires `GEMINI_API_KEY`.

### Global Overrides
A run-level override is available via the `MODEL` environment variable. This variable ensures that the `PolicyAgent`, `HarnessAgent`, and skill induction stages all use the same backend, preventing provider fragmentation during a single experiment.

```bash
# Example: Running a SWE-bench reproduction with GPT-4
MODEL=openai/gpt-4o python experiments/swebench/reproduce.py
```

**Sources:** [README.md:72-127]()

---

## 3. Preflight Check: `check_env.py`

The `scripts/check_env.py` utility is the primary tool for verifying that a local machine is ready to run a specific benchmark. It attempts to import the relevant `envharness.bridges` and verifies the presence of external system dependencies (like Docker or specific datasets).

### Implementation Logic
The script iterates through a registry of environment checks. For each benchmark, it validates:
1.  **Python Imports**: Can `envharness.bridges.<name>` be loaded?
2.  **System Binaries**: Is `docker` or `libreoffice` in the `$PATH`?
3.  **Data Assets**: Are the necessary task files (e.g., ALFWorld JSONs) downloaded?

### Data Flow for Environment Validation

Title: Environment Validation Flow in check_env.py
```mermaid
graph TD
    subgraph "CLI_Layer"
        START["check_env.py --env [name]"]
    end

    subgraph "Bridge_Registry"
        REG["envharness.core.registry"]
        B_ALF["bridges.alfworld"]
        B_SWE["bridges.swebench"]
        B_WEB["bridges.webarena"]
    end

    subgraph "Verification_Logic"
        V_IMP["Import Check: get_env_class()"]
        V_SYS["System Check: which [binary]"]
        V_DATA["Asset Check: os.path.exists()"]
    end

    START --> V_IMP
    V_IMP --> REG
    REG -.-> B_ALF
    REG -.-> B_SWE
    
    V_IMP -- "Success" --> V_SYS
    V_SYS -- "Success" --> V_DATA
    V_DATA -- "Report" --> DONE["Validation Report"]
```

**Sources:** [envharness/__init__.py:51-60](), [README.md:172-180]()

---

## 4. System Architecture Overview

When starting with EnvHarness, it is critical to understand the relationship between the `ActionableEnv` (the bridge to the benchmark) and the `EnvHarness` (the mutation layer).

### Bridge to Code Entity Mapping

Title: Mapping Conceptual Space to Code Entities
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        C_ENV["The Frozen Environment"]
        C_MUT["The Mutation / Rule"]
        C_TASK["The Task Goal"]
    end

    subgraph "Code Entity Space (envharness.core)"
        E_ACT["ActionableEnv [ABC]"]
        E_HARN["EnvHarness [ABC]"]
        E_RULES["Rules [Class]"]
        E_RESP["EnvResponse [Type]"]
    end

    C_ENV --- E_ACT
    C_MUT --- E_RULES
    E_RULES -- "inherits" --> E_HARN
    E_HARN -- "wraps" --> E_ACT
    E_ACT -- "returns" --> E_RESP
    C_TASK --- E_RESP
```

### The Initialization Stack
1.  **Registry**: Benchmarks register themselves using `@register_env`.
2.  **Factory**: The system uses `get_env_class(env_name)` to retrieve the constructor.
3.  **Stacking**: An `EnvHarness` is initialized by passing it an existing `ActionableEnv`. This allows for arbitrary stacking (e.g., a `Setup` harness inside a `Rules` harness).

**Sources:** [envharness/core/__init__.py:1-49](), [envharness/__init__.py:31-49](), [envharness/__init__.py:66-78]()

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [envharness/core/actionable_env.py](envharness/core/actionable_env.py)
- [envharness/core/types.py](envharness/core/types.py)

</details>



This section defines the core vocabulary and architectural building blocks of the **EnvHarness** framework. It details the relationship between environment wrappers, the data contracts they exchange, and the roles of the different agents in the diagnostic loop.

## Core Vocabulary

The following terms define the structural components of the system:

| Term | Definition |
| :--- | :--- |
| **ActionableEnv** | The universal abstract base class (ABC) that all benchmarks and harnesses must implement. It defines the standard `reset`, `step`, `observe`, and `evaluate` loop [envharness/core/actionable_env.py:72-157](). |
| **EnvHarness** | A decorator-pattern wrapper that implements `ActionableEnv` by wrapping another `ActionableEnv`. It allows for stacking behavior without modifying the underlying environment code [envharness/core/envharness.py:32-40](). |
| **Bridge** | The concrete implementation of `ActionableEnv` for a specific benchmark (e.g., `Toy24Env`, `AlfworldEnv`). It translates benchmark-specific logic into the framework's standard types [envharness/core/actionable_env.py:29-36](). |
| **Harness Stack** | A recursive composition where an `EnvHarness` wraps another harness, which eventually wraps a base `Bridge`. The outermost layer is what the `PolicyAgent` interacts with. |
| **Candidate** | A Pydantic model representing a proposed environment mutation. It contains `rules_code` (Python source for a `Rules` subclass) and `in_env_actions` (actions for `S0` setup) [envharness/core/types.py:137-142](). |
| **Trace** | The complete record of an episode, including the environment configuration, the mutation `Candidate`, every `Step` taken, and the final `EvaluationResult` [envharness/core/types.py:172-192](). |
| **SR (Success Rate)** | The primary metric used to evaluate policy performance. The framework aims to find mutations that drive the SR into a specific "Difficulty Zone" [envharness/core/objectives.py:53-61](). |

### Mapping Natural Language to Code Entities: Environment Loop

This diagram maps the conceptual "Environment Step" to the specific classes and methods in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Concept"
        A["Agent Action"]
        B["Environment Transition"]
        C["Agent Observation"]
    end

    subgraph "Code Entity Space (envharness/core/)"
        A -->|"Action(name, kwargs)"| A1["ActionableEnv.step()"]
        A1 -->|"EnvResponse"| B1["Step(raw_action, filtered_action)"]
        B1 -->|"Observation(text, data)"| C1["ActionableEnv.observe()"]
    end

    style A1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
```
**Sources:** [envharness/core/actionable_env.py:105-133](), [envharness/core/types.py:46-110]()

---

## The Harness Components (A/T/O/S0)

EnvHarness reshapes environments along four primary axes. These axes are implemented through three specialized harness classes:

1.  **Rules Harness (`Rules`)**: Intercepts the interaction loop.
    *   **A (Action)**: `filter_action` can block or modify actions before they reach the inner environment [envharness/core/rules.py:91-100]().
    *   **T (Transition)**: `modify_transition` can alter the `EnvResponse` (reward, terminated, info) after the environment steps [envharness/core/rules.py:114-123]().
    *   **O (Observation)**: `filter_observation` can mask, add, or transform the text and data the agent sees [envharness/core/rules.py:102-112]().
2.  **Setup Harness (`Setup`)**: Reshapes the **S0 (Initial State)**.
    *   It replays a sequence of `in_env_actions` immediately after the inner environment's `reset()` but before the policy agent takes its first turn [envharness/core/setup.py:30-45]().
3.  **Link Harness (`Link`)**: Composes tasks.
    *   It allows one environment to trigger tasks or sub-goals from another environment, effectively chaining them.

### Component Interaction Diagram

```mermaid
sequenceDiagram
    participant P as "PolicyAgent"
    participant H as "Rules Harness"
    participant S as "Setup Harness"
    participant B as "Bridge (Base Env)"

    Note over S,B: Episode Initialization (S0 Axis)
    P->>H: reset()
    H->>S: reset()
    S->>B: reset()
    loop Replay in_env_actions
        S->>B: step(Action)
    end
    S-->>H: EnvResetResponse
    H-->>P: Observation

    Note over P,B: Interaction Loop (A/T/O Axes)
    P->>H: step(Action)
    H->>H: filter_action (A Axis)
    H->>S: step(Action)
    S->>B: step(Action)
    B-->>S: EnvResponse
    S-->>H: EnvResponse
    H->>H: modify_transition (T Axis)
    H->>H: filter_observation (O Axis)
    H-->>P: EnvResponse
```
**Sources:** [envharness/core/rules.py:58-89](), [envharness/core/setup.py:58-94](), [envharness/core/envharness.py:32-70]()

---

## Agent Roles

The framework distinguishes between two distinct agent roles that collaborate in a diagnostic loop:

### 1. HarnessAgent (The Designer)
The `HarnessAgent` acts as an "environment designer." Its goal is to diagnose policy weaknesses from `Trace` data and propose a `Candidate` mutation that targets those weaknesses [envharness/agents/harness_agent.py:48-65]().
*   **Propose**: Emits `rules_code` and `in_env_actions` [envharness/agents/harness_agent.py:72-83]().
*   **Decide**: Analyzes the results of its proposed mutation to determine if it should be accepted, refined, or rejected [envharness/core/types.py:161-166]().
*   **Failure Analysis**: Categorizes failures into axes like `S0`, `A`, `O`, `T`, or `task_understanding` [envharness/core/types.py:154-159]().

### 2. PolicyAgent (The Executor)
The `PolicyAgent` is the subject of the experiment. It attempts to solve tasks within the (potentially mutated) environment [envharness/agents/policy_agent.py:39-55]().
*   It operates blindly to the harness stack, interacting only through the `ActionableEnv` interface.
*   It supports multiple `ActionFormat` types, including `FUNCTION_CALLING` and `THINK_ACTION` (ReAct-style) [envharness/agents/policy_agent.py:31-36]().

### Mapping Agent Roles to Code

```mermaid
graph LR
    subgraph "Orchestrator Loop"
        HA["HarnessAgent (Designer)"]
        PA["PolicyAgent (Executor)"]
    end

    subgraph "Code Implementation"
        HA -->|"propose()"| C["Candidate (types.py)"]
        C -->|"rules_code"| RL["code_loader.py"]
        RL -->|"_Rules class"| RH["Rules (harnesses/rules.py)"]
        PA -->|"act()"| RH
    end

    RH -->|"step()"| AE["ActionableEnv (core/actionable_env.py)"]
```
**Sources:** [envharness/agents/harness_agent.py:72-83](), [envharness/core/code_loader.py:30-45](), [envharness/agents/policy_agent.py:84-110]()

---
**Sources:**
- `envharness/core/actionable_env.py`: 29-157
- `envharness/core/envharness.py`: 32-70
- `envharness/core/types.py`: 46-192
- `envharness/core/rules.py`: 58-123
- `envharness/core/setup.py`: 30-94
- `envharness/agents/harness_agent.py`: 48-83
- `envharness/agents/policy_agent.py`: 31-110
- `envharness/core/objectives.py`: 53-61
- `envharness/core/code_loader.py`: 30-45

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/core/__init__.py](envharness/core/__init__.py)
- [envharness/core/actionable_env.py](envharness/core/actionable_env.py)
- [envharness/core/envharness.py](envharness/core/envharness.py)

</details>



The core architecture of EnvHarness provides a unified, composable interface for interacting with diverse benchmarks and dynamically modifying their behavior. It centers on the **ActionableEnv** abstraction, which allows raw benchmarks and behavior-modifying "harnesses" to be treated identically by agents and orchestrators.

## The ActionableEnv Interface

`ActionableEnv` is the foundational abstract base class (ABC) that every benchmark bridge must implement [envharness/core/actionable_env.py:72-75](). It defines a standard Gymnasium-like loop with additional methods for state management and evaluation.

Key methods include:
*   `reset()`: Initializes the environment state [envharness/core/actionable_env.py:106-108]().
*   `step(action)`: Executes an action and returns an `EnvResponse` [envharness/core/actionable_env.py:111-111]().
*   `observe()`: Returns a fresh `Observation` without advancing the environment state [envharness/core/actionable_env.py:114-122]().
*   `evaluate()`: Returns an `EvaluationResult` containing success/failure signals [envharness/core/actionable_env.py:125-125]().
*   `save_state()` / `from_state()`: Handles serialization and reconstruction of the environment [envharness/core/actionable_env.py:139-156]().

For a deep dive into the interface and the decorator pattern, see **[ActionableEnv and EnvHarness ABCs](#2.1)**.

## The EnvHarness Wrapper Pattern

`EnvHarness` is a specialized `ActionableEnv` that wraps another `ActionableEnv` (the `inner` environment) [envharness/core/envharness.py:85-89](). This decorator pattern allows for arbitrary stacking of behavior modifiers, such as rules injection or initial state setup, without the agent needing to know the stack's composition [envharness/core/envharness.py:31-38]().

### The Harness Stack
A typical environment stack might look like this:
1.  **Inner Environment**: A bridge to a benchmark (e.g., `AlfworldEnv`).
2.  **Setup Harness**: Modifies the initial state ($S_0$) via action replay.
3.  **Rules Harness**: Modifies transitions, observations, or actions ($A/T/O$ axes) via dynamic hooks.

### Environment Stack Composition
```mermaid
graph TD
    subgraph "Agent View"
        ["Agent"] -- "Action" --> ["EnvHarness (Outer)"]
        ["EnvHarness (Outer)"] -- "Observation" --> ["Agent"]
    end

    subgraph "Harness Stack"
        ["EnvHarness (Outer)"] -- "Delegates to" --> ["EnvHarness (Inner)"]
        ["EnvHarness (Inner)"] -- "Delegates to" --> ["ActionableEnv (Bridge)"]
    end

    subgraph "Benchmark Layer"
        ["ActionableEnv (Bridge)"] -- "Drives" --> ["External System (Docker/Browser/Sim)"]
    end
```
Sources: [envharness/core/envharness.py:29-54](), [envharness/core/actionable_env.py:29-36]()

## Type System and Data Contracts

EnvHarness utilizes Pydantic models to enforce strict data contracts across the system. This ensures that communication between the Orchestrator, Agents, and Environments is consistent and type-safe.

*   **`Action`**: The command sent to the environment [envharness/core/types.py:65-69]().
*   **`Observation`**: The textual or structured feedback from the environment [envharness/core/types.py:65-69]().
*   **`EnvResponse`**: A container for the result of a `step()`, including the observation and step metadata [envharness/core/types.py:65-69]().
*   **`Trace`**: A complete history of steps in an episode [envharness/core/types.py:65-69]().

For a full catalog of models, see **[Type System and Data Contracts](#2.2)**.

## Registry and Dynamic Loading

The system uses a registry-based lookup mechanism to instantiate environments and harnesses from string tags (e.g., `"toy24"`, `"rules"`).

*   **Registries**: `register_env` and `register_harness` decorators map string tags to their respective classes [envharness/core/registry.py:49-63]().
*   **Code Loading**: The `code_loader` utility allows the system to compile and instantiate Python code generated by LLMs at runtime, which is primarily used for the `Rules` harness [envharness/core/code_loader.py:55-57]().

### Registry and Loading Flow
```mermaid
flowchart LR
    ["YAML Config"] -- "tag: 'toy24'" --> ["get_env_class"]
    ["get_env_class"] -- "Lookup" --> ["Registry"]
    ["Registry"] -- "Return Class" --> ["ActionableEnv Factory"]
    
    ["LLM Rules Code"] -- "String" --> ["load_rules_subclass"]
    ["load_rules_subclass"] -- "Compile" --> ["Dynamic _Rules Class"]
    ["Dynamic _Rules Class"] -- "Instantiate" --> ["Rules Harness Instance"]
```
Sources: [envharness/core/registry.py:49-63](), [envharness/core/code_loader.py:29-53]()

For more information on how classes are discovered and loaded, see **[Registry and Dynamic Code Loading](#2.3)**.

---

# Page: ActionableEnv and EnvHarness ABCs

# ActionableEnv and EnvHarness ABCs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/core/actionable_env.py](envharness/core/actionable_env.py)
- [envharness/core/envharness.py](envharness/core/envharness.py)
- [envharness/core/hooks.py](envharness/core/hooks.py)

</details>



This page provides a technical deep dive into the core interface and middleware pattern of the EnvHarness framework. The system is built on a decorator-like composition model where both raw benchmarks and their behavioral modifications share a unified interface: `ActionableEnv`.

## ActionableEnv: The Universal Interface

`ActionableEnv` is the foundational Abstract Base Class (ABC) that every benchmark bridge (e.g., ALFWorld, SWE-bench) must implement [envharness/core/actionable_env.py:72-75](). It defines a Gymnasium-like step loop extended with state management capabilities required for the EnvHarness mutation loop.

### Core Methods

| Method | Description |
| :--- | :--- |
| `reset(seed, options)` | Initializes the environment. Returns an `EnvResetResponse` [envharness/core/actionable_env.py:105-108](). |
| `step(action)` | Executes an action and returns an `EnvResponse` containing the new observation, reward, and status [envharness/core/actionable_env.py:111-111](). |
| `observe()` | Returns the current `Observation` without advancing the simulation. Crucial for reading state after `Setup` harness replays [envharness/core/actionable_env.py:113-122](). |
| `evaluate()` | Returns an `EvaluationResult` (e.g., success/failure) based on the current environment state [envharness/core/actionable_env.py:124-125](). |
| `get_env_state()` | Returns a "Bridge-safe" view of internal state. This must be serializable data that `Rules` hooks can inspect [envharness/core/actionable_env.py:127-132](). |
| `save_state()` | Returns a JSON-serializable dict capturing the environment's current moment [envharness/core/actionable_env.py:138-149](). |
| `from_state(state)` | Class method to reconstruct a fresh environment instance from a saved state dict [envharness/core/actionable_env.py:151-156](). |

### Identity and Registration
To support persistence and dynamic loading, environments must provide a stable string tag via `env_type()` [envharness/core/actionable_env.py:91-99](). This is typically handled by the `@register_env(tag)` decorator.

### Natural Language to Code Entity Space: Environment Interaction
The following diagram maps high-level environment concepts to their specific class and method implementations.

Title: Environment Interface Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Start a new task'"]
        B["'Perform an action'"]
        C["'Check if successful'"]
        D["'What do I see?'"]
    end

    subgraph "Code Entity Space (ActionableEnv)"
        A --> E["ActionableEnv.reset()"]
        B --> F["ActionableEnv.step()"]
        C --> G["ActionableEnv.evaluate()"]
        D --> H["ActionableEnv.observe()"]
    end

    E -.-> I["EnvResetResponse"]
    F -.-> J["EnvResponse"]
    G -.-> K["EvaluationResult"]
    H -.-> L["Observation"]
```
Sources: [envharness/core/actionable_env.py:105-125](), [envharness/core/types.py:1-100]()

---

## EnvHarness: Composable Middleware

`EnvHarness` is an `ActionableEnv` that wraps another `ActionableEnv` (`self.inner`) [envharness/core/envharness.py:85-89](). This allows for arbitrary stacking of modifications (Rules, Setup, Link) while remaining transparent to the Agent or Orchestrator.

### The Harness Stack
A harness stack typically consists of a base bridge at the bottom and one or more harness layers above it.

1.  **Base Layer**: `Toy24Env`, `AlfworldEnv`, etc.
2.  **Middleware Layers**: `Setup` (state initialization), `Rules` (behavioral logic).
3.  **Agent View**: The agent interacts with the outermost `EnvHarness`, unaware of the layers beneath.

Title: Harness Stack Data Flow
```mermaid
graph BT
    subgraph "Harness Stack"
        Base["Base Env (e.g. SwebenchEnv)"]
        H1["Setup Harness (S0 Mutation)"]
        H2["Rules Harness (A/T/O Hooks)"]
    end

    Agent["Policy Agent"] -- "step(Action)" --> H2
    H2 -- "filter_action()" --> H1
    H1 -- "step()" --> Base
    Base -- "EnvResponse" --> H1
    H1 -- "EnvResponse" --> H2
    H2 -- "filter_observation()" --> Agent
```
Sources: [envharness/core/envharness.py:29-54](), [envharness/core/envharness.py:156-160]()

### Delegation and Overrides
By default, `EnvHarness` delegates all `ActionableEnv` calls to its `inner` environment [envharness/core/envharness.py:152-167](). Subclasses only override the specific axes they intend to modify:

*   **Rules Harness**: Typically overrides `step` and `observe` to inject hook logic [envharness/core/envharness.py:156-160]().
*   **Setup Harness**: Typically overrides `reset` to replay a sequence of initial actions [envharness/core/envharness.py:152-154]().

### State Persistence
Persistence is layered. When `save_state()` is called on a harness stack, each layer contributes its own metadata (e.g., `rules_code` for a Rules harness), while the base environment provides the simulation state [envharness/core/envharness.py:40-51]().

*   `harness_type()`: Returns the stable tag for the harness [envharness/core/envharness.py:107-114]().
*   `attach(inner)`: Allows binding an inner environment after the harness has been instantiated, which is essential for dynamic code loading [envharness/core/envharness.py:139-146]().

---

## Lifecycle Observers: EnvHook

While `EnvHarness` is for **mutating** behavior, `EnvHook` is for **observing** it without side effects [envharness/core/hooks.py:29-33]().

The `EnvHook` interface provides hooks for the following events:
*   `on_init`: Called when the bridge is initialized [envharness/core/hooks.py:43-43]().
*   `on_episode_start`: Triggered at the beginning of an episode [envharness/core/hooks.py:44-44]().
*   `on_episode_end`: Triggered when an episode concludes, providing the full `Trace` [envharness/core/hooks.py:45-45]().
*   `on_mutation_applied`: Called when a new `Candidate` harness is applied to the environment [envharness/core/hooks.py:46-46]().

The `CombinedEnvHooks` class allows multiple observers (e.g., a logger and a trace collector) to be treated as a single hook object [envharness/core/hooks.py:50-55]().

Sources: [envharness/core/hooks.py:29-70]()

---

# Page: Type System and Data Contracts

# Type System and Data Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/core/tool.py](envharness/core/tool.py)
- [envharness/core/types.py](envharness/core/types.py)

</details>



This page documents the core data models that define the communication protocols between all subsystems in EnvHarness. These Pydantic models ensure type safety and structured logging across the Bridge, Harness, Agent, and Orchestrator layers.

## Overview and Purpose

The EnvHarness type system, defined in `envharness/core/types.py`, serves as the "narrow waist" of the architecture. By forcing all components to exchange instances of these specific classes, the framework achieves high modularity:
*   **Bridges** translate benchmark-specific outputs into `EnvResponse` and `Observation`.
*   **Harnesses** intercept and transform these types (e.g., `Action` $\to$ `Blocked`).
*   **Agents** consume `Trace` objects to produce new `Candidate` mutations.
*   **Orchestrators** use `TaskSummary` and `ObjectiveSignal` to manage the search budget.

Sources: [envharness/core/types.py:29-33]()

## Core Data Flow Diagram

The following diagram illustrates how the primary types flow through the system during a single episode rollout.

**Trajectory Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        LLM_P["Policy LLM"]
        LLM_H["Harness Agent LLM"]
    end

    subgraph "Code Entity Space (EnvHarness Core)"
        C["Candidate"]
        A["Action"]
        O["Observation"]
        S["Step"]
        T["Trace"]
        ER["EnvResponse"]
    end

    LLM_H -- "emits code" --> C
    C -- "defines" --> R["Rules Harness"]
    LLM_P -- "emits text" --> A
    A -- "processed by" --> R
    R -- "executes in" --> B["ActionableEnv (Bridge)"]
    B -- "returns" --> ER
    ER -- "contains" --> O
    O -- "fed back to" --> LLM_P
    
    A & O & ER -- "aggregated into" --> S
    S -- "sequence of" --> T
    T -- "analyzed by" --> LLM_H
```
Sources: [envharness/core/types.py:46-110](), [envharness/core/types.py:137-142](), [envharness/core/types.py:172-192]()

---

## Environment Interaction Types

These types wrap the standard Gymnasium-style interactions to provide JSON serializability and metadata tracking.

### `Action` and `Observation`
The basic units of interaction. While the bridge defines the specific `name` and `kwargs` for actions, the framework treats them as generic containers.
*   **Action**: Contains a `name` (string) and a dictionary of `kwargs`. [envharness/core/types.py:46-50]()
*   **Observation**: Contains a `text` representation for the LLM and a `data` dictionary for structured info. [envharness/core/types.py:60-65]()

### `Step`
A `Step` represents a single transition in the environment, capturing both the "raw" data from the bridge and the "filtered" data after Harness transformations.
*   **policy_raw_response**: Captures the full LLM output, including `<think>` tags, to support Reasoning Bank induction. [envharness/core/types.py:84-90]()
*   **process_reward**: A secondary reward signal emitted by the Harness stack, distinct from the environment's task reward. [envharness/core/types.py:91-99]()

### `EnvResponse` and `EnvResetResponse`
Wrappers for bridge outputs. `EnvResponse` mimics the Gymnasium 5-tuple (`observation`, `reward`, `terminated`, `truncated`, `info`). [envharness/core/types.py:101-115]()

### `Blocked`
A special type returned by the `Rules` harness when `filter_action` rejects an agent's move. It includes a `reason` which is usually fed back to the policy agent as an observation. [envharness/core/types.py:53-58]()

---

## Mutation and Design Types

These types facilitate the "Designer" loop where the `HarnessAgent` attempts to modify environment behavior.

### `Candidate`
The primary output of a `HarnessAgent`. It encapsulates a proposed environment mutation.
*   **rules_code**: Python source code defining a `_Rules` subclass. [envharness/core/types.py:139]()
*   **in_env_actions**: A list of `Action` objects to be replayed by the `Setup` harness to reach a specific initial state ($S_0$). [envharness/core/types.py:140]()

### `DecideResult` and `FailureAnalysis`
Used during the feedback loop to determine if a `Candidate` successfully met the objective.
*   **Decision**: An Enum of `ACCEPT`, `REFINE`, or `REJECT`. [envharness/core/types.py:148-151]()
*   **FailureAnalysis**: Categorizes failures into axes like `S0` (Initial State), `A` (Action Space), `O` (Observation Space), or `T` (Transition Dynamics). [envharness/core/types.py:154-159]()

---

## Orchestration and Logging Types

### `Trace`
A complete record of an episode. It includes the `Candidate` used, the full sequence of `Step` objects, and the final `EvaluationResult`. This is the primary unit of persistence in `orchestrator.jsonl`. [envharness/core/types.py:172-192]()

### `TaskSummary`
Aggregates performance across multiple iterations for a single task. It tracks the "Baseline" success rate versus the "Best" success rate achieved through mutations. [envharness/core/types.py:220-234]()

### `ObjectiveSignal`
A structured feedback object sent from the `Objective` evaluator to the `HarnessAgent`. It tells the agent whether the current mutation is too easy, too hard, or just right based on the `DifficultyZone`. [envharness/core/types.py:245-257]()

---

## Tool System

The `Tool` class (defined in `envharness/core/tool.py`) is a specialized type that bridges Python methods to LLM function-calling schemas.

**Tool Introspection Logic**
```mermaid
graph LR
    subgraph "Python Class"
        T["Tool Subclass"]
        INV["invoke(env_state, **kwargs)"]
    end

    subgraph "Data Contract"
        SCH["OpenAI Function Schema"]
    end

    T -- "inspect.signature()" --> SCH
    T -- "get_type_hints()" --> SCH
    T -- "docstring" --> SCH
```

*   **get_info()**: Uses Python's `inspect` and `get_type_hints` to automatically generate an OpenAI-compatible JSON schema for the tool. [envharness/core/tool.py:54-82]()
*   **_python_type_to_schema**: Maps Python types (`int`, `float`, `bool`, `str`) to JSON schema types. [envharness/core/tool.py:85-90]()

Sources: [envharness/core/tool.py:37-51]()

## Summary Table of Key Types

| Class Name | Role | Key Fields |
| :--- | :--- | :--- |
| `Action` | Agent Intent | `name`, `kwargs` |
| `Observation` | Env Feedback | `text`, `data` |
| `Step` | Transition Record | `raw_action`, `filtered_action`, `policy_raw_response` |
| `Candidate` | Mutation Proposal | `rules_code`, `in_env_actions` |
| `Trace` | Episode History | `steps`, `candidate`, `evaluation` |
| `ObjectiveSignal` | Feedback Loop | `verdict` (TOO_EASY/HARD), `target_sr` |
| `Blocked` | Safety/Rule Logic | `reason` |

Sources: [envharness/core/types.py:1-257]()

---

# Page: Registry and Dynamic Code Loading

# Registry and Dynamic Code Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/core/code_loader.py](envharness/core/code_loader.py)
- [envharness/core/registry.py](envharness/core/registry.py)

</details>



This section covers the mechanisms EnvHarness uses to manage class lookups and the runtime compilation of LLM-generated code. The framework relies on a decorator-based registry to handle environment and harness serialization without hardcoding import paths, and a specialized code loader to safely execute Python code emitted by agents.

## Class Registry System

The registry system provides a mapping between stable string identifiers (tags) and Python class objects. This is critical for the persistence layer, allowing checkpoints to store an `env_type` or `harness_type` string instead of fragile Python import paths [envharness/core/registry.py:29-34]().

### Decorator Pattern
Developers register new components using the `@register_env(tag)` and `@register_harness(tag)` decorators. These decorators perform two functions:
1.  **Global Mapping**: They add the class to the internal `_ENV_REGISTRY` or `_HARNESS_REGISTRY` dictionaries [envharness/core/registry.py:58-59]().
2.  **Method Binding**: They automatically bind a `classmethod` to the decorated class (`env_type()` or `harness_type()`) that returns the provided tag [envharness/core/registry.py:75-75](), [envharness/core/registry.py:89-89]().

### Lookup and Discovery
The registry provides getter functions used during stack reconstruction:
*   `get_env_class(tag)`: Returns the `ActionableEnv` subclass associated with the tag [envharness/core/registry.py:94-101]().
*   `get_harness_class(tag)`: Returns the `EnvHarness` subclass associated with the tag [envharness/core/registry.py:103-110]().

### Registry Data Flow
The following diagram illustrates how the registry bridges the gap between the serialized state (Natural Language/JSON Space) and the instantiated Python objects (Code Entity Space).

**Registry Resolution Logic**
```mermaid
graph TD
    subgraph "Natural Language / Persistence Space"
        JSON["Checkpoint JSON"]
        TAG["'env_type': 'toy24'"]
    end

    subgraph "Code Entity Space"
        REG["_ENV_REGISTRY (dict)"]
        CLS["Toy24Env (class)"]
        DEC["@register_env('toy24')"]
    end

    JSON --> TAG
    TAG -- "get_env_class('toy24')" --> REG
    REG -- "Returns" --> CLS
    DEC -- "Populates" --> REG
```
Sources: [envharness/core/registry.py:58-77](), [envharness/core/registry.py:94-101]()

---

## Dynamic Code Loading

EnvHarness allows LLM agents to modify environment behavior by emitting Python code. This code typically defines a `_Rules` class that overrides specific hooks (e.g., `filter_action`, `modify_transition`). The `code_loader` utility manages the compilation and instantiation of this dynamic code.

### Compilation Contract
For code to be valid, it must meet the following criteria:
1.  **Class Definition**: It must define a top-level class named `_Rules` [envharness/core/code_loader.py:98-102]().
2.  **Inheritance**: The `_Rules` class must subclass the base `Rules` class [envharness/core/code_loader.py:103-106]().
3.  **Namespace**: The code is executed in a controlled namespace that exposes framework primitives: `Rules`, `Action`, `Blocked`, `Observation`, and `EnvResponse` [envharness/core/code_loader.py:54-65]().

### Key Functions
| Function | Purpose |
| :--- | :--- |
| `load_rules_subclass(code)` | Compiles the string and returns the `_Rules` class object. Returns the base `Rules` class if the input is empty [envharness/core/code_loader.py:68-107](). |
| `load_rules_instance(code, inner)` | A convenience wrapper that compiles the code, instantiates the class with an `inner` environment, and attaches the raw `rules_code` to the instance for future serialization [envharness/core/code_loader.py:110-119](). |

### Error Handling
The loader catches `SyntaxError` and runtime exceptions during module execution, wrapping them in a `RulesCodeError` [envharness/core/code_loader.py:85-96](). These error messages are specifically designed to be fed back to the LLM agent for self-repair during the "refine" phase of the harness design loop [envharness/core/code_loader.py:48-51]().

### Code Loading Pipeline
This diagram tracks the transformation of LLM-emitted text into a functional environment wrapper.

**LLM Code Injection Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (LLM Output)"
        TEXT["rules_code (str)"]
    end

    subgraph "Code Entity Space"
        COMP["compile(code, '&lt;mutator&gt;', 'exec')"]
        EXEC["exec(compiled, namespace)"]
        RULES_CLS["_Rules (subclass)"]
        INST["Rules Instance"]
        INNER["Inner ActionableEnv"]
    end

    TEXT --> COMP
    COMP --> EXEC
    EXEC -- "Extracts '_Rules'" --> RULES_CLS
    RULES_CLS -- "Instantiate with inner" --> INST
    INNER --> INST
    INST -- "rules_code attribute" --> TEXT
```
Sources: [envharness/core/code_loader.py:83-107](), [envharness/core/code_loader.py:110-119]()

---

## Implementation Details

### The Default Namespace
The `_default_namespace()` function uses late imports for `Rules` to avoid circular dependencies between `EnvHarness`, `ActionableEnv`, and the loader [envharness/core/code_loader.py:54-58](). This namespace ensures that LLM-generated code has access to the necessary Pydantic models and base classes without needing to write import statements [envharness/core/code_loader.py:59-65]().

### Registry Conflict Prevention
Both `register_env` and `register_harness` include safety checks to prevent re-registering a tag to a different class, which would cause ambiguity during checkpoint loading [envharness/core/registry.py:68-72](), [envharness/core/registry.py:83-87]().

Sources: [envharness/core/registry.py:1-117](), [envharness/core/code_loader.py:1-119]()

---

# Page: Harness Components

# Harness Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/harnesses/__init__.py](envharness/harnesses/__init__.py)
- [envharness/harnesses/link.py](envharness/harnesses/link.py)
- [envharness/harnesses/rules.py](envharness/harnesses/rules.py)
- [envharness/harnesses/setup.py](envharness/harnesses/setup.py)

</details>



Harnesses are the primary mechanism in EnvHarness for reshaping environment behavior without modifying the underlying benchmark code. By wrapping an `ActionableEnv` in one or more `EnvHarness` layers, the system can inject new rules, mutate the starting state, or compose multiple tasks into a single episode [envharness/harnesses/__init__.py:29-39]().

The library provides three built-in harness types, each targeting a specific axis of environment mutation: **Rules** (A/T/O axes), **Setup** ($S_0$ axis), and **Link** (Task Composition) [envharness/harnesses/__init__.py:41-43]().

### The Harness Taxonomy

The following diagram maps the conceptual mutation axes to the specific classes and methods that implement them.

**Mutation Axes to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        S0["Initial State (S0)"]
        A["Action Filter (A)"]
        T["Transition Logic (T)"]
        O["Observation Filter (O)"]
        Linkage["Task Composition"]
    end

    subgraph "Code Entity Space (envharness/harnesses/)"
        SetupClass["class Setup"]
        RulesClass["class Rules"]
        LinkClass["class Link"]

        SetupClass -->|"replays"| ActionList["self.actions: list[Action]"]
        RulesClass -->|"overrides"| filter_action["filter_action()"]
        RulesClass -->|"overrides"| modify_transition["modify_transition()"]
        RulesClass -->|"overrides"| filter_observation["filter_observation()"]
        LinkClass -->|"manages"| env_a["self.inner (env_a)"]
        LinkClass -->|"manages"| env_b["self._env_b"]
    end

    S0 -.-> SetupClass
    A -.-> filter_action
    T -.-> modify_transition
    O -.-> filter_observation
    Linkage -.-> LinkClass
```
**Sources:** [envharness/harnesses/rules.py:29-47](), [envharness/harnesses/setup.py:41-66](), [envharness/harnesses/link.py:29-38]()

---

### Rules Harness (A/T/O Axes)
The `Rules` harness is a code-driven wrapper that applies pure-function hooks to every step of an episode. It is designed to be subclassed, typically by an LLM-based `HarnessAgent`, to implement specific constraints or environmental changes [envharness/harnesses/rules.py:49-53]().

*   **Action Filter (A):** `filter_action` can transform or reject actions using the `Blocked` mechanism [envharness/harnesses/rules.py:93-95]().
*   **Transition Logic (T):** `modify_transition` allows altering the `EnvResponse` (reward, termination status) after the inner environment steps [envharness/harnesses/rules.py:97-100]().
*   **Observation Filter (O):** `filter_observation` modifies what the agent sees, both after steps and during the initial `reset()` [envharness/harnesses/rules.py:102-104]().

For detailed implementation details, hook execution order, and the `rules_code` serialization lifecycle, see **[Rules Harness (#3.1)](#)**.

**Sources:** [envharness/harnesses/rules.py:77-104]()

---

### Setup Harness ($S_0$ Axis)
The `Setup` harness handles initial state mutation by replaying a sequence of actions immediately after the environment's `reset()` call [envharness/harnesses/setup.py:41-43](). This allows the system to place the agent in a specific scenario (e.g., a room with a locked door) using the environment's own toolset rather than low-level state manipulation [envharness/harnesses/setup.py:54-59]().

Key behaviors include:
*   **Action Replay:** Iteratively calls `inner.step(action)` for every action in `self.actions` [envharness/harnesses/setup.py:79-83]().
*   **Budget Protection:** Calls `inner.notify_replay_complete()` to ensure setup actions do not count against the policy agent's step limit or trigger repetition guards [envharness/harnesses/setup.py:84-88]().

For details on replay determinism and serialization, see **[Setup and Link Harnesses (#3.2)](#)**.

**Sources:** [envharness/harnesses/setup.py:29-93]()

---

### Link Harness (Task Composition)
The `Link` harness enables long-horizon episodes by serially composing two different environments (or two instances of the same environment) [envharness/harnesses/link.py:29-32](). The agent must successfully complete the task in `env_a` before being transitioned to `env_b` [envharness/harnesses/link.py:33-34]().

**Composition Logic**
```mermaid
sequenceDiagram
    participant P as PolicyAgent
    participant L as Link Harness
    participant A as inner (Env A)
    participant B as _env_b (Env B)

    P->>L: step(action)
    L->>A: step(action)
    A-->>L: EnvResponse (terminated=True)
    Note over L: Handoff Triggered
    L->>B: reset(options_b)
    B-->>L: EnvResetResponse
    L-->>P: Observation (Context Spliced)
```
**Sources:** [envharness/harnesses/link.py:117-157](), [envharness/harnesses/link.py:218-245]()

The `Link` harness manages the handoff, including optional "context carrying" where a portion of the final observation from `env_a` is prepended to the first observation of `env_b` to maintain continuity for the agent [envharness/harnesses/link.py:68-75]().

For details on routing reset options and handoff triggers, see **[Setup and Link Harnesses (#3.2)](#)**.

**Sources:** [envharness/harnesses/link.py:29-53](), [envharness/harnesses/link.py:126-140]()

---

# Page: Rules Harness

# Rules Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/core/code_loader.py](envharness/core/code_loader.py)
- [envharness/harnesses/rules.py](envharness/harnesses/rules.py)

</details>



The `Rules` harness is a core component of EnvHarness that implements code-driven environment mutation. It operates as a wrapper around an `ActionableEnv`, intercepting the interaction loop to apply transformations across three primary axes: **Action (A)**, **Transition (T)**, and **Observation (O)**. Unlike the `Setup` harness, which handles initial state ($S_0$), the `Rules` harness defines the operational logic and constraints of the environment during the episode.

### Architectural Overview

The `Rules` harness follows a "code-as-mutation" pattern where a `HarnessAgent` (Designer) emits Python source code defining a `_Rules` subclass. This subclass overrides specific hook methods to modify environment behavior.

#### The A/T/O Hook Pipeline
The `step` method in `Rules` coordinates the flow of data through the hooks:
1.  **`filter_action` (A-axis)**: Intercepts the `Action` from the policy before it reaches the inner environment. It can modify the action or return a `Blocked` object to prevent execution.
2.  **`modify_transition` (T-axis)**: Intercepts the `EnvResponse` (reward, termination, etc.) after the inner environment has processed the action but before the observation is filtered.
3.  **`filter_observation` (O-axis)**: Intercepts the `Observation` (text and data) before it is returned to the policy agent. This ensures the agent's view of the world is consistent with the applied mutations.

#### Rules Harness Data Flow
The following diagram illustrates how a single `step()` call traverses the `Rules` harness hooks.

**Diagram: Rules Harness Step Lifecycle**
```mermaid
sequenceDiagram
    participant P as PolicyAgent
    participant R as Rules Harness
    participant E as Inner ActionableEnv

    P->>R: step(Action)
    Note over R: Get pre-step state via inner.get_env_state()
    R->>R: filter_action(Action, state)
    
    alt Action is Blocked
        R-->>P: EnvResponse(obs="[blocked]...", info={"blocked": True})
    else Action is Allowed
        R->>E: inner.step(filtered_action)
        E-->>R: raw_response (EnvResponse)
        Note over R: Get post-step state via inner.get_env_state()
        R->>R: modify_transition(action, raw_response, post_state)
        R->>R: filter_observation(transformed_obs, post_state)
        R-->>P: final EnvResponse
    end
```
**Sources:** [envharness/harnesses/rules.py:29-63](), [envharness/harnesses/rules.py:124-161]()

---

### Hook Implementation Details

The `Rules` class provides default pass-through implementations for all hooks. Subclasses generated by the LLM override these to implement specific constraints.

| Hook | Signature | Role |
| :--- | :--- | :--- |
| `filter_action` | `(Action, env_state) -> Action \| Blocked` | Implements constraints, safety filters, or action remapping. |
| `modify_transition`| `(Action, EnvResponse, env_state) -> EnvResponse` | Modifies outcome signals like termination or custom info flags. |
| `filter_observation`| `(Observation, env_state) -> Observation` | Implements sensory deprivation, UI changes, or information obfuscation. |

**Sources:** [envharness/harnesses/rules.py:93-104]()

#### The Blocked Mechanism
When `filter_action` returns a `Blocked` object, the harness does not call `inner.step()`. Instead, it:
1.  Retrieves a fresh observation from the environment using `inner.observe()`.
2.  Appends the `Blocked.reason` to the observation text.
3.  Injects `blocked: True` into the `Observation.data` and `EnvResponse.info` dictionaries.
This prevents the environment state from advancing while providing feedback to the policy agent.

**Sources:** [envharness/harnesses/rules.py:127-144]()

---

### Dynamic Code Loading and Injection

EnvHarness treats mutation logic as executable code. The `code_loader` module handles the compilation and instantiation of LLM-generated rules.

#### `load_rules_subclass` and `load_rules_instance`
The framework requires that LLM-generated code defines a top-level class named `_Rules` which inherits from the base `Rules` class.

1.  **Compilation**: The code is compiled using Python's `compile()` and executed in a restricted namespace.
2.  **Namespace**: The namespace provides access to core types: `Rules`, `Action`, `Blocked`, `Observation`, and `EnvResponse`.
3.  **Validation**: The loader verifies that `_Rules` exists and is a proper subclass of `Rules`.
4.  **Injection**: The `load_rules_instance` function creates the instance and binds it to the `inner` environment.

**Diagram: Code Loading and Class Injection**
```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentPrompt["LLM Prompt (Task + Failures)"]
    end

    subgraph "Code Entity Space"
        LLMOutput["rules_code (Python String)"]
        CL["code_loader.py"]
        RulesClass["_Rules Subclass"]
        RulesInst["Rules Instance"]
        InnerEnv["Inner ActionableEnv"]

        AgentPrompt --> LLMOutput
        LLMOutput --> CL
        CL -- "load_rules_subclass()" --> RulesClass
        RulesClass -- "instantiate(inner=InnerEnv)" --> RulesInst
        RulesInst -- "wraps" --> InnerEnv
    end
```
**Sources:** [envharness/core/code_loader.py:31-42](), [envharness/core/code_loader.py:68-107](), [envharness/core/code_loader.py:110-119]()

---

### Serialization and Persistence

To support checkpointing and distributed execution, `Rules` instances are serializable.

*   **`rules_code`**: Every `Rules` instance stores the raw Python source it was created from in the `rules_code` attribute.
*   **`save_state`**: When `save_state()` is called, the harness returns a `HarnessState` object containing the `rules_code`.
*   **`from_state`**: When restoring, the harness uses `load_rules_subclass(state.rules_code)` to re-compile the class and re-instantiate it around the restored inner environment.

**Sources:** [envharness/harnesses/rules.py:165-177](), [envharness/core/code_loader.py:116-119]()

### Summary of Rules Lifecycle

| Phase | Entity | Action |
| :--- | :--- | :--- |
| **Generation** | `HarnessAgent` | Generates `rules_code` string containing `_Rules` class. |
| **Compilation** | `code_loader` | Compiles string into a Python class object via `exec`. |
| **Stacking** | `Runner` | Instantiates `_Rules(inner=env)` to wrap the environment. |
| **Execution** | `Rules.step` | Iterates through `filter_action` -> `inner.step` -> `modify_transition` -> `filter_observation`. |
| **Persistence** | `Rules.save_state` | Exports the `rules_code` string for storage. |

**Sources:** [envharness/harnesses/rules.py:49-53](), [envharness/core/code_loader.py:38-42]()

---

# Page: Setup and Link Harnesses

# Setup and Link Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/harnesses/link.py](envharness/harnesses/link.py)
- [envharness/harnesses/setup.py](envharness/harnesses/setup.py)

</details>



The **Setup** and **Link** harnesses provide mechanisms for mutating the initial state of an environment ($S_0$ axis) and composing multiple environments into a single long-horizon episode. Unlike the **Rules** harness, which modifies the transition function or observation space, these harnesses focus on environment initialization and sequential task handoff.

## 1. Setup Harness ($S_0$ Mutation)

The `Setup` harness is responsible for replaying a fixed sequence of actions upon environment initialization to land the agent in a mutated starting state [envharness/harnesses/setup.py:29-30](). This allows the `HarnessAgent` to create specific scenarios (e.g., "the milk is already in the fridge") by replaying the necessary steps before the `PolicyAgent` takes control.

### Implementation and Data Flow
The `Setup` harness wraps an `inner` environment and overrides the `reset` method. When `reset()` is called, it performs the following sequence:
1. Calls `inner.reset(seed, options)` to get the base environment state [envharness/harnesses/setup.py:79]().
2. Iterates through a stored list of `Action` objects, calling `inner.step(a)` for each [envharness/harnesses/setup.py:80-83]().
3. Invokes `inner.notify_replay_complete()` to signal the bridge that initialization is finished [envharness/harnesses/setup.py:88]().
4. Returns a new `EnvResetResponse` containing the observation of the environment *after* all replay actions have been applied [envharness/harnesses/setup.py:90-93]().

### The `notify_replay_complete` Hook
To ensure that setup actions do not penalize the agent's performance metrics (e.g., step counts or repetition penalties), the `ActionableEnv` interface provides the `notify_replay_complete()` method. Bridges implementation of this method should reset internal counters while preserving the physical state of the world [envharness/harnesses/setup.py:84-88]().

### State Persistence
The harness supports serialization via `save_state` and `from_state`, storing the action sequence as a list of dictionaries containing tool names and arguments [envharness/harnesses/setup.py:101-124]().

**Natural Language to Code Space: Setup Harness**
| Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Initial State Replay** | `Setup.reset()` | [envharness/harnesses/setup.py:77]() |
| **Action Sequence** | `self.actions: list[Action]` | [envharness/harnesses/setup.py:71]() |
| **Post-Setup Signal** | `inner.notify_replay_complete()` | [envharness/harnesses/setup.py:88]() |
| **Mutation Storage** | `Setup.save_state()` | [envharness/harnesses/setup.py:101]() |

Sources: [envharness/harnesses/setup.py:29-131]()

---

## 2. Link Harness (Task Composition)

The `Link` harness serially composes two `ActionableEnv` instances into one long-horizon episode [envharness/harnesses/link.py:29-30](). It manages the transition from `env_a` to `env_b` mid-episode, allowing for multi-stage tasks or cross-benchmark challenges.

### Task Transition Logic
The `Link` harness tracks the current active environment via `self._stage` (either "A" or "B") [envharness/harnesses/link.py:144](). 

1. **Stage A**: The `step()` method routes actions to `env_a`. The stage ends when `terminated` or `truncated` is true, or if `a_done_via="submitted"` and the `StepInfo` contains a `submitted: True` flag [envharness/harnesses/link.py:58-67]().
2. **Handoff**: Upon completion of Stage A, the harness initializes `env_b` using stashed reset options [envharness/harnesses/link.py:207-224]().
3. **Stage B**: Subsequent actions are routed to `env_b` [envharness/harnesses/link.py:230]().

### Context Injection
If `carry_context` is enabled, the harness modifies the first observation of `env_b` by prepending a "switched to new task" banner and a snippet of the last observation from `env_a` [envharness/harnesses/link.py:68-75](). This ensures the `PolicyAgent` is aware that the environment and objective have changed.

### Evaluation Criteria
The `Link.evaluate()` method requires both sub-tasks to succeed for the overall episode to be marked successful: `a.evaluate().success AND b.evaluate().success` [envharness/harnesses/link.py:33-34]().

**Link Harness Flow Diagram**
```mermaid
graph TD
    subgraph "Link Harness Logic"
        START["Link.reset()"] --> RESET_A["env_a.reset()"]
        RESET_A --> STAGE_A["Stage A: env_a.step()"]
        STAGE_A --> CHECK_DONE{"Stage A Done?"}
        CHECK_DONE -- "No" --> STAGE_A
        CHECK_DONE -- "Yes (Success/Fail)" --> RESET_B["env_b.reset()"]
        RESET_B --> CONTEXT{"carry_context == True?"}
        CONTEXT -- "Yes" --> SPLICE["Splice env_a tail to env_b obs"]
        CONTEXT -- "No" --> STAGE_B["Stage B: env_b.step()"]
        SPLICE --> STAGE_B
        STAGE_B --> END["Link.evaluate() -> A & B"]
    end

    subgraph "Code Entities"
        RESET_A_CALL["ActionableEnv.reset()"]
        STEP_CALL["ActionableEnv.step()"]
        DONE_CHOICE["_DONE_VIA_CHOICES"]
    end
```
Sources: [envharness/harnesses/link.py:29-75](), [envharness/harnesses/link.py:113-156](), [envharness/harnesses/link.py:207-230]()

### Routing Reset Options
The `Link` harness provides a specific schema for `reset(options=...)` to allow granular control over sub-environments [envharness/harnesses/link.py:78-83]():
* `options["a"]`: Passed to `env_a.reset()`.
* `options["b"]`: Stashed and passed to `env_b.reset()` during handoff.
* `options["link"]`: Overrides `Link` constructor parameters for the episode.

**Natural Language to Code Space: Link Harness**
| Concept | Code Entity | File |
| :--- | :--- | :--- |
| **First Environment** | `self.inner` (env_a) | [envharness/harnesses/link.py:126]() |
| **Second Environment** | `self._env_b` | [envharness/harnesses/link.py:138]() |
| **Handoff Condition** | `a_done_via` | [envharness/harnesses/link.py:131]() |
| **Context Splice** | `_carry_context` | [envharness/harnesses/link.py:139]() |
| **Stage Tracker** | `self._stage` | [envharness/harnesses/link.py:144]() |

Sources: [envharness/harnesses/link.py:55-95](), [envharness/harnesses/link.py:126-156]()

---

# Page: Environment Bridges

# Environment Bridges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [envharness/bridges/__init__.py](envharness/bridges/__init__.py)

</details>



The bridge layer is responsible for adapting diverse, frozen benchmarks into the unified `ActionableEnv` interface. By implementing this interface, each benchmark becomes compatible with the EnvHarness mutation loop, allowing the **HarnessAgent** to inject **Rules**, **Setup**, and **Link** components without modifying the underlying benchmark's source code [README.md:16-21]().

## The Bridge Interface

Every bridge must implement the `ActionableEnv` abstract base class. This ensures that the orchestrator and the policy agent can interact with any environment—whether it is a text-based household sim or a Dockerized software repository—using the same set of primitives: `reset`, `step`, and `observe` [README.md:61-66]().

### Conceptual Architecture: Natural Language to Code Entity Space

The following diagram illustrates how natural language task descriptions and agent actions are translated into code entities within the bridge layer.

**Bridge Translation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TaskDesc["'Fix the bug in the logger'"]
        AgentAction["'Run ls -R'"]
    end

    subgraph "Code Entity Space (Bridge Layer)"
        direction TB
        AE["ActionableEnv (ABC)"]
        Registry["registry.py: register_env()"]
        
        subgraph "Concrete Implementations"
            Toy24["Toy24Env"]
            Alf["AlfworldEnv"]
            SWE["SwebenchEnv"]
            WA["WebArenaEnv"]
        end

        ToolReg["ToolRegistry"]
        Obs["Observation (Pydantic)"]
    end

    TaskDesc -->|Parsed by| AE
    AgentAction -->|Validated by| ToolReg
    Toy24 -.->|implements| AE
    Alf -.->|implements| AE
    SWE -.->|implements| AE
    WA -.->|implements| AE
    AE -->|Returns| Obs
```
**Sources:** [README.md:61-66](), [envharness/bridges/__init__.py:1-28]()

---

## Supported Bridges

EnvHarness currently supports five primary bridges, ranging from simple logic puzzles to complex web navigation and software engineering tasks.

### Toy24 Bridge
The **Toy24** bridge is a dependency-free implementation of the "24" puzzle (using four numbers and basic arithmetic to reach the total of 24). It serves as the primary template for developers looking to add new environments because it requires no external infrastructure like Docker or Playwright.

For details on implementation and the solver, see **[Toy24 Bridge](#4.1)**.

### ALFWorld Bridge
The **ALFWorld** bridge adapts the text-based household simulator. It handles the translation of high-level text commands into environment actions and manages complex state tracking. Key features include a repetition guard to prevent agent loops and specialized observation styling.

For details on state management and task pinning, see **[ALFWorld Bridge](#4.2)**.

### SWE-bench Bridge
The **SWE-bench** bridge facilitates software engineering tasks by wrapping Docker containers. Each task corresponds to a real GitHub issue. The bridge manages the Docker lifecycle, provides a bash tool interface for the agent, and integrates with the official SWE-bench evaluation scripts.

For details on Docker isolation and the bash tool, see **[SWE-bench Bridge](#4.3)**.

### WebArena Bridge
The **WebArena** bridge enables web navigation tasks using `browsergym` and Playwright. It supports multi-site environments hosted in Docker. A unique feature of this bridge is its support for the `WEBARENA_RB` action format, which allows for delegation to specialized reasoning agents.

For details on browser automation and site stacks, see **[WebArena Bridge](#4.4)**.

### OfficeQA and SpreadsheetBench Bridges
These bridges focus on document manipulation. **OfficeQA** involves question answering over office documents, while **SpreadsheetBench** requires the agent to manipulate spreadsheets via Python code, which is then graded by a LibreOffice-based Online Judge.

For details on document processing and the Online Judge integration, see **[OfficeQA and SpreadsheetBench Bridges](#4.5)**.

---

## Bridge Composition Logic

Because an `EnvHarness` wrapper is itself an `ActionableEnv`, bridges can be stacked. The diagram below shows how a concrete bridge (e.g., `SwebenchEnv`) is encapsulated by the harness layers.

**Harness Stacking over Bridges**
```mermaid
graph LR
    subgraph "Harness Stack"
        Link["LinkHarness"]
        Rules["RulesHarness"]
        Setup["SetupHarness"]
    end

    subgraph "Bridge Layer"
        Bridge["ActionableEnv Implementation<br/>(e.g., AlfworldEnv)"]
    end

    subgraph "External World"
        Benchmark["Frozen Benchmark Code"]
    end

    Link --> Rules
    Rules --> Setup
    Setup --> Bridge
    Bridge --> Benchmark
```
**Sources:** [README.md:23-31](), [README.md:61-63]()

---

# Page: Toy24 Bridge

# Toy24 Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/bridges/toy24/__init__.py](envharness/bridges/toy24/__init__.py)
- [envharness/bridges/toy24/bridge.py](envharness/bridges/toy24/bridge.py)
- [envharness/bridges/toy24/solver.py](envharness/bridges/toy24/solver.py)
- [envharness/bridges/toy24/tools.py](envharness/bridges/toy24/tools.py)

</details>



The **Toy24 Bridge** is a dependency-free implementation of the "24-point" arithmetic puzzle adapted for the `ActionableEnv` interface. It serves as the primary reference implementation for new bridges and is used extensively in the test suite and for demonstrations where external dependencies (like Docker or Browser engines) are undesirable.

## Overview and Purpose

The bridge enables a `PolicyAgent` to solve puzzles where four initial numbers must be combined using basic arithmetic operations (addition, subtraction, multiplication, division) to reach a target value (typically 24).

Key characteristics include:
*   **Minimalist Implementation**: Demonstrates the core `ActionableEnv` contract without complex external runtimes [envharness/bridges/toy24/bridge.py:31-38]().
*   **Pure Data State**: The `Toy24State` is a plain dataclass, making it easy for `Rules` harnesses to inspect and mutate [envharness/bridges/toy24/bridge.py:71-77]().
*   **Built-in Solver**: Includes a brute-force solver for puzzle generation and validation [envharness/bridges/toy24/solver.py:29-35]().

**Sources:** [envharness/bridges/toy24/bridge.py:29-51](), [envharness/bridges/toy24/solver.py:29-35]()

## Code Entity Mapping

The following diagram maps the logical components of the 24-point game to their specific code entities within the `toy24` bridge.

### System to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Game Rules"]
        B["Current Numbers"]
        C["Math Operations"]
        D["Goal Check"]
    end

    subgraph "Code Entity Space (envharness/bridges/toy24/)"
        A1["Toy24Env Class"]
        B1["Toy24State.current_numbers"]
        C1["Combine Tool"]
        D1["Stop Tool"]
        E1["solver.has_solution"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    D --- E1
```
**Sources:** [envharness/bridges/toy24/bridge.py:91-95](), [envharness/bridges/toy24/tools.py:51-95](), [envharness/bridges/toy24/solver.py:50-70]()

## Implementation Details

### Toy24Env Class
The `Toy24Env` class is registered under the tag `"toy24"` [envharness/bridges/toy24/bridge.py:90](). It manages the lifecycle of a puzzle session.

*   **`reset()`**: Initializes the game state. It can take specific numbers via `options` or generate a new puzzle based on a `difficulty` setting (easy, medium, hard) [envharness/bridges/toy24/bridge.py:108-128]().
*   **`step()`**: Dispatches actions to the registered tools (`Combine`, `Reset`, `Stop`) [envharness/bridges/toy24/bridge.py:130-166]().
*   **`evaluate()`**: Returns an `EvaluationResult` indicating if the agent successfully reached the target and stopped [envharness/bridges/toy24/bridge.py:168-176]().

### Tool Interface
The environment exposes three primary tools via its `tool_registry` [envharness/bridges/toy24/bridge.py:94]():

| Tool | Functionality | File Reference |
| :--- | :--- | :--- |
| `combine` | Takes indices `i`, `j` and an `op` to merge two numbers. | [envharness/bridges/toy24/tools.py:51-71]() |
| `reset` | Reverts `current_numbers` to the `initial_numbers`. | [envharness/bridges/toy24/tools.py:74-83]() |
| `stop` | Ends the episode and checks if any number matches the `target`. | [envharness/bridges/toy24/tools.py:85-95]() |

### Solver and Generator
The `solver.py` module provides utility functions for ground-truth calculations:
*   **`has_solution`**: Uses recursion to determine if a set of numbers can reach the target [envharness/bridges/toy24/solver.py:50-70]().
*   **`generate_puzzle`**: Selects puzzles from curated lists (`EASY_PUZZLES`, `MEDIUM_PUZZLES`, `HARD_PUZZLES`) [envharness/bridges/toy24/solver.py:91-102]().

**Sources:** [envharness/bridges/toy24/bridge.py:90-183](), [envharness/bridges/toy24/tools.py:51-95](), [envharness/bridges/toy24/solver.py:50-102]()

## Data Flow and State Management

The `Toy24State` object is the single source of truth for the environment's state. It is passed to tools during `invoke()` and is accessible to `Rules` harnesses for modification.

### State Transition Diagram
```mermaid
sequenceDiagram
    participant P as PolicyAgent
    participant E as Toy24Env
    participant S as Toy24State
    participant T as Combine Tool

    P->>E: step(Action(name="combine", kwargs={i:0, j:1, op:"add"}))
    E->>T: invoke(state, i=0, j=1, op="add")
    T->>S: update current_numbers
    T->>S: append to history
    T-->>E: return {"ok": True, "result": v}
    E-->>P: EnvResponse(observation, reward, terminated)
```
**Sources:** [envharness/bridges/toy24/bridge.py:130-166](), [envharness/bridges/toy24/tools.py:58-71]()

### State Components
The `Toy24State` dataclass contains:
*   `target`: The integer to reach (default 24) [envharness/bridges/toy24/bridge.py:78]().
*   `initial_numbers`: The starting set of integers [envharness/bridges/toy24/bridge.py:79]().
*   `current_numbers`: The list of numbers currently available to the agent [envharness/bridges/toy24/bridge.py:80]().
*   `history`: A log of strings representing the moves made [envharness/bridges/toy24/bridge.py:81]().
*   `extras`: A dictionary for harness hooks to store arbitrary data without affecting environment logic [envharness/bridges/toy24/bridge.py:85-87]().

**Sources:** [envharness/bridges/toy24/bridge.py:71-88]()

---

# Page: ALFWorld Bridge

# ALFWorld Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/bridges/alfworld/__init__.py](envharness/bridges/alfworld/__init__.py)
- [envharness/bridges/alfworld/bridge.py](envharness/bridges/alfworld/bridge.py)
- [envharness/bridges/alfworld/tools.py](envharness/bridges/alfworld/tools.py)
- [envharness/third_party/alfworld/base_config.yaml](envharness/third_party/alfworld/base_config.yaml)

</details>



The ALFWorld Bridge adapts the **ALFWorld** text-based household simulation (built on the TextWorld engine) to the `ActionableEnv` interface. It provides a natural language interface for agents to interact with virtual environments to complete tasks like "put a clean sponge in the cabinet."

## Architecture Overview

The bridge consists of the `AlfworldEnv` class, which wraps the `alfworld.agents.environment.TextWorldEnv` backend [envharness/bridges/alfworld/bridge.py:115-117](). It strictly follows the `ActionableEnv` contract, meaning it contains no mutation logic; all environmental modifications are handled by the **Harness Stack** (Rules and Setup harnesses) [envharness/bridges/alfworld/bridge.py:31-34]().

### Data Flow and Entity Mapping

The following diagram maps the conceptual "Natural Language Space" of the household simulation to the "Code Entity Space" within the bridge.

**Natural Language to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'put apple in fridge'"] -- "Command" --> B["Household State"]
        B -- "Text Feedback" --> C["'You put the apple in the fridge.'"]
        D["'clean the sponge'"] -- "Goal" --> B
    end

    subgraph "Code Entity Space"
        E["Do(text='put apple in fridge')"] -- "Tool Call" --> F["AlfworldEnv.step()"]
        F -- "TextWorld API" --> G["TextWorld Engine"]
        G -- "Result" --> H["AlfworldEnvState"]
        H -- "Observation.text" --> I["'You put the apple in the fridge.'"]
        
        J["AlfworldEnv.reset()"] -- "Initialization" --> K["goal_text"]
    end

    E -.-> A
    I -.-> C
    K -.-> D
```
**Sources:** [envharness/bridges/alfworld/bridge.py:89-113](), [envharness/bridges/alfworld/tools.py:48-56]()

## Key Components

### AlfworldEnv Class
The `AlfworldEnv` manages the lifecycle of the underlying TextWorld engine. It is registered under the name `"alfworld"` [envharness/bridges/alfworld/bridge.py:114]().

*   **Lazy Initialization**: The engine is not instantiated until the first call to `reset()` [envharness/bridges/alfworld/bridge.py:123]().
*   **Observation Styles**: Supports two `obs_style` modes [envharness/bridges/alfworld/bridge.py:131-138]():
    *   `wrapped` (Default): Combines goal, observation, and admissible commands into a single string.
    *   `raw`: Provides only the raw text feedback from the engine, relying on the policy to handle goal context.
*   **Memory Management**: To mitigate memory leaks inherent in the underlying TextWorld/Jericho implementation, the bridge allows for periodic environment recreation via `recreate_every_n_resets` [envharness/bridges/alfworld/bridge.py:173]().

### AlfworldEnvState
A dataclass representing a snapshot of the environment state at any given step. It is designed to be "runtime-agnostic," containing only pure Python data types (strings, lists, dicts) so that `Rules` hooks can inspect state without needing access to the engine handles [envharness/bridges/alfworld/bridge.py:89-96]().

| Field | Description |
| :--- | :--- |
| `goal_text` | The natural language objective for the episode. |
| `admissible_commands` | List of valid text commands accepted by the engine in the current state. |
| `inventory` | List of items currently held by the agent. |
| `repetition_count` | Counter used by the Repetition Guard. |
| `extras` | A free-form dictionary for `Rules` to store per-episode metadata [envharness/bridges/alfworld/bridge.py:109-112](). |

**Sources:** [envharness/bridges/alfworld/bridge.py:89-113]()

### The "Do" Tool
Unlike bridges that use multiple granular tools, ALFWorld uses a single `Do` tool that accepts a string [envharness/bridges/alfworld/tools.py:48-56]().
*   **Dispatch Pattern**: `AlfworldEnv.step` bypasses the standard `Tool.invoke` mechanism and dispatches the text directly to the engine for efficiency [envharness/bridges/alfworld/tools.py:31-33]().
*   **Admissible Commands**: The tool description encourages the agent to select from the `admissible_commands` list provided in the observation [envharness/bridges/alfworld/tools.py:54-55]().

## Execution Flow

The bridge coordinates between the Harness Agent (which may modify the environment via Rules) and the Policy Agent (which executes the task).

**Step Execution Sequence**
```mermaid
sequenceDiagram
    participant P as PolicyAgent
    participant H as Harness (Rules)
    participant B as AlfworldEnv
    participant E as TextWorld Engine

    P->>H: Action(tool="do", args={"text": "open cabinet 1"})
    Note over H: filter_action()
    H->>B: step(Action)
    B->>E: send_command("open cabinet 1")
    E-->>B: observation_text, score, done
    B->>B: update AlfworldEnvState
    B-->>H: EnvResponse(obs, state)
    Note over H: modify_transition()
    Note over H: filter_observation()
    H-->>P: EnvResponse
```
**Sources:** [envharness/bridges/alfworld/bridge.py:255-290](), [envharness/bridges/alfworld/tools.py:59-66]()

## Specialized Features

### Task Pinning and Selection
The `reset()` method supports specific options to control task selection [envharness/bridges/alfworld/bridge.py:40-48]():
*   **`task_id`**: If provided, the bridge pins the environment to a specific game file path. This is used for consistent evaluation across different harness configurations [envharness/bridges/alfworld/bridge.py:44-46]().
*   **`seed`**: If no `task_id` is provided, the `seed` shuffles the available game files and selects the head of the list [envharness/bridges/alfworld/bridge.py:41-43]().
*   **`split`**: Selects between `train`, `eval_in_distribution`, and `eval_out_of_distribution` [envharness/bridges/alfworld/bridge.py:47-48]().

### Repetition Guard
To prevent infinite loops where a policy repeats an ineffective action (e.g., trying to open a locked door repeatedly), the bridge implements a **Repetition Guard**. If the environment produces the exact same observation text for a threshold number of steps (default: 3), the episode is automatically truncated (`done=True`) [envharness/bridges/alfworld/bridge.py:58-60](), [envharness/bridges/alfworld/bridge.py:86]().

### Setup Replay Integration
The bridge supports the `Setup` harness by implementing `save_state()` and `from_state()`. Since the TextWorld engine is not picklable, the bridge saves the `seed`, `options`, and the sequence of `in_env_actions` [envharness/bridges/alfworld/bridge.py:61-63](). When `from_state()` is called, the bridge resets the engine and replays the action sequence to restore the environment to a specific point in time [envharness/bridges/alfworld/bridge.py:334-345]().

**Sources:** [envharness/bridges/alfworld/bridge.py:40-66](), [envharness/bridges/alfworld/bridge.py:317-345]()

---

# Page: SWE-bench Bridge

# SWE-bench Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/bridges/swebench/__init__.py](envharness/bridges/swebench/__init__.py)
- [envharness/bridges/swebench/bridge.py](envharness/bridges/swebench/bridge.py)
- [envharness/bridges/swebench/tools.py](envharness/bridges/swebench/tools.py)

</details>



The SWE-bench Bridge provides a high-fidelity execution environment for the [SWE-bench](https://www.swebench.com/) benchmark, which requires resolving real-world GitHub issues by generating patches for large-scale Python repositories. It wraps per-instance Docker containers and integrates with the official SWE-bench evaluation harness to score agent-submitted patches.

## Overview and Purpose

The bridge is implemented in `SWEBenchEnv`, which adheres to the `ActionableEnv` interface. It manages the lifecycle of Docker containers, where each container corresponds to a specific software vulnerability or feature request from the SWE-bench dataset.

Key features include:
*   **Container Isolation**: Each task instance runs in a dedicated Docker container (`--rm`), ensuring no side effects between episodes [envharness/bridges/swebench/bridge.py:68-75]().
*   **Stateless Execution**: Actions are dispatched via `docker exec`, meaning there is no persistent shell session between steps. Users must chain commands (e.g., `cd /testbed && python ...`) within a single action [envharness/bridges/swebench/bridge.py:54-57]().
*   **Submission Sentinel**: The bridge detects task completion by looking for a specific string (`COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT`) in the stdout of a bash command. Everything following this sentinel is treated as the final git diff [envharness/bridges/swebench/bridge.py:58-60]().
*   **Official Scoring**: Evaluation is performed by shelling out to the official `swebench.harness.run_evaluation` module, which applies the patch to a fresh environment and runs the instance's test suite [envharness/bridges/swebench/bridge.py:62-67]().

Sources: [envharness/bridges/swebench/bridge.py:29-75](), [envharness/bridges/swebench/bridge.py:100-102]()

## System Architecture and Data Flow

The `SWEBenchEnv` acts as a proxy between the `EnvHarness` stack and the Docker daemon. It does not contain mutation logic; instead, it provides hooks for the `Rules` harness to intercept actions and observations.

### Data Flow Diagram: Action to Execution
This diagram maps the transition from the "Natural Language Space" (Policy Agent's intent) to the "Code Entity Space" (Docker execution and state management).

```mermaid
graph TD
    subgraph "Policy Agent Space"
        A["Policy Action (JSON)"]
    end

    subgraph "Bridge Entity Space (envharness/bridges/swebench/)"
        B["SWEBenchEnv.step()"]
        C["SWEBenchEnv._exec_bash()"]
        D["SWEBenchEnv._exec_str_replace_editor()"]
        E["SWEBenchEnvState (Dataclass)"]
    end

    subgraph "External Runtime"
        F["Docker Container (/testbed)"]
        G["swebench.harness.run_evaluation"]
    end

    A -->|dispatch| B
    B -->|if bash| C
    B -->|if editor| D
    C -->|docker exec| F
    D -->|python -c| F
    F -->|stdout/stderr| B
    B -->|update| E
    B -->|check sentinel| G
```
Sources: [envharness/bridges/swebench/bridge.py:90-97](), [envharness/bridges/swebench/bridge.py:136-157]()

## Implementation Details

### Environment State: `SWEBenchEnvState`
The bridge exposes a serialized view of the environment state to the `Rules` harness. This state is strictly data-driven and does not hold active Docker handles, allowing for safe serialization [envharness/bridges/swebench/bridge.py:136-141]().

| Field | Description |
| :--- | :--- |
| `instance_id` | The SWE-bench ID (e.g., `django__django-11099`) [envharness/bridges/swebench/bridge.py:143](). |
| `repo` | The GitHub repository name [envharness/bridges/swebench/bridge.py:144](). |
| `problem_statement` | The raw GitHub issue text [envharness/bridges/swebench/bridge.py:146](). |
| `last_command` | The most recent bash command executed [envharness/bridges/swebench/bridge.py:148](). |
| `submitted_patch` | The patch captured after the `SUBMIT_SENTINEL` [envharness/bridges/swebench/bridge.py:152](). |

Sources: [envharness/bridges/swebench/bridge.py:136-157]()

### Tool Interface
The bridge provides two primary tools defined in `envharness/bridges/swebench/tools.py`:

1.  **`Bash`**: A tool for executing arbitrary shell commands. It is the primary way agents interact with the repository (e.g., running tests, listing files) [envharness/bridges/swebench/tools.py:60-70]().
2.  **`StrReplaceEditor`**: A structured editor supporting `view`, `create`, `str_replace`, and `insert` operations. This tool is designed to be more reliable for LLMs than `sed` or `ed` [envharness/bridges/swebench/tools.py:103-116]().

While these classes define the interface and schemas for the `PolicyAgent`, `SWEBenchEnv` handles the actual dispatching logic to the container internally [envharness/bridges/swebench/tools.py:37-43]().

Sources: [envharness/bridges/swebench/tools.py:29-47](), [envharness/bridges/swebench/tools.py:60-141]()

## Docker Lifecycle and Evaluation

The bridge automates the setup and teardown of the per-instance environments.

### Lifecycle Diagram: Reset to Evaluate
This diagram shows how `SWEBenchEnv` interacts with `docker` and `swebench` libraries.

```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant E as SWEBenchEnv
    participant D as Docker Daemon
    participant S as SWE-bench Scorer

    O->>E: reset(options)
    E->>E: lookup dataset row (_SUBSET_MAP)
    E->>D: docker run -d --rm (image: sweb.eval.x86_64.ID)
    E-->>O: EnvResetResponse (problem_statement)

    O->>E: step(bash command)
    E->>D: docker exec -w /testbed <cid> bash -c <cmd>
    D-->>E: stdout, stderr, returncode
    E-->>O: EnvResponse (observation)

    O->>E: evaluate()
    E->>S: run_evaluation(instance_id, submitted_patch)
    S->>D: (spins fresh container for testing)
    S-->>E: report.json
    E-->>O: EvaluationResult (resolved: bool)
```
Sources: [envharness/bridges/swebench/bridge.py:119-127](), [envharness/bridges/swebench/bridge.py:62-67](), [envharness/bridges/swebench/bridge.py:53-57]()

### Configuration Options
When calling `reset()`, the bridge supports several options to select the task instance:
*   **`subset`**: Selects the dataset version (e.g., `lite`, `verified`, `full`, `swe_gym`) [envharness/bridges/swebench/bridge.py:46-48]().
*   **`split`**: Usually `test` or `dev` [envharness/bridges/swebench/bridge.py:49-50]().
*   **`instance_id`**: Direct access to a specific issue [envharness/bridges/swebench/bridge.py:43-45]().

Sources: [envharness/bridges/swebench/bridge.py:42-51](), [envharness/bridges/swebench/bridge.py:119-127]()

---

# Page: WebArena Bridge

# WebArena Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/bridges/webarena/__init__.py](envharness/bridges/webarena/__init__.py)
- [envharness/bridges/webarena/bridge.py](envharness/bridges/webarena/bridge.py)
- [envharness/bridges/webarena/tools.py](envharness/bridges/webarena/tools.py)

</details>



The WebArena Bridge provides an implementation of the `ActionableEnv` interface for the WebArena benchmark. It wraps `browsergym-webarena`, utilizing Playwright to drive a Chromium browser against a multi-site Docker stack comprising six services (Shopping, Reddit, GitLab, Wikipedia, Map, and a Homepage) [[envharness/bridges/webarena/bridge.py:29-34]](), [[envharness/bridges/webarena/bridge.py:116-120]]().

The bridge is designed to be "mutation-blind," meaning it only provides a uniform interface to the underlying browser environment. All logic for modifying environment behavior (e.g., blocking actions or changing observations) is delegated to the `Rules` harness stack, while initial state mutations (S0) are handled by the `Setup` harness [[envharness/bridges/webarena/bridge.py:30-34]]().

## Implementation Details

### WebArenaEnv Class
The `WebArenaEnv` class is the core entry point, registered under the name `"webarena"` [[envharness/bridges/webarena/bridge.py:115]](). It manages the lifecycle of the `browsergym` environment and the Playwright page handle.

*   **Lazy Initialization**: The underlying `gym` environment is created lazily during the first call to `reset()` [[envharness/bridges/webarena/bridge.py:126]](), [[envharness/bridges/webarena/bridge.py:159]]().
*   **Task Selection**: WebArena contains 812 tasks [[envharness/bridges/webarena/bridge.py:85]](). The bridge selects a task using either an explicit `task_id` passed in `options` or by deriving one from the provided `seed` (seed % 812) [[envharness/bridges/webarena/bridge.py:44-46]](), [[envharness/bridges/webarena/bridge.py:152-156]]().
*   **Observation Styles**: Supports two `obs_style` modes:
    *   `wrapped` (default): Combines the goal, current URL, and AXTree into `observation.text` [[envharness/bridges/webarena/bridge.py:50-51]]().
    *   `raw`: Places only the AXTree in `observation.text`, moving the goal and URL to `observation.data` [[envharness/bridges/webarena/bridge.py:51-53]]().

### State Representation
The bridge exposes environment state via the `WebArenaEnvState` dataclass [[envharness/bridges/webarena/bridge.py:89]](). This class contains pure data (strings, lists, dicts) and no active Playwright handles, ensuring that `Rules` hook code remains runtime-agnostic [[envharness/bridges/webarena/bridge.py:90-94]]().

| Field | Description |
| :--- | :--- |
| `goal_text` | The natural language description of the task [[envharness/bridges/webarena/bridge.py:96]](). |
| `axtree_text` | The flattened Accessibility Tree (AXTree) representing the DOM [[envharness/bridges/webarena/bridge.py:99]](). |
| `focused_element_bid` | The Browsergym ID (bid) of the currently focused element [[envharness/bridges/webarena/bridge.py:102]](). |
| `last_action_error` | Captures Playwright or parser errors from the previous step [[envharness/bridges/webarena/bridge.py:101]](). |

### Tool Interface
Unlike environments that decompose actions into multiple tools, WebArena uses a single tool: `do(action_str)` [[envharness/bridges/webarena/bridge.py:54-58]](), [[envharness/bridges/webarena/tools.py:31-35]]().
*   **Action Format**: The policy emits a `browsergym` high-level action string (e.g., `click('123')`, `fill('5', 'hello')`) [[envharness/bridges/webarena/tools.py:31-33]]().
*   **Dispatch**: `WebArenaEnv.step` bypasses the standard `Tool.invoke` mechanism and dispatches the action string directly to `env.step()` for performance and simplicity [[envharness/bridges/webarena/tools.py:33-35]](), [[envharness/bridges/webarena/tools.py:70-77]]().

### System Data Flow
The following diagram illustrates how an action moves from the Policy through the Bridge to the Docker-hosted services.

**WebArena Execution Flow**
```mermaid
graph TD
    subgraph "Policy Space"
        A["PolicyAgent"] -- "Action(name='do', args={'action_str': 'click(12)'})" --> B["EnvHarness Stack"]
    end

    subgraph "Bridge Space: WebArenaEnv"
        B -- "step(action)" --> C["WebArenaEnv.step()"]
        C -- "action_str" --> D["browsergym.env.step()"]
        D -- "Playwright API" --> E["Chromium Browser"]
    end

    subgraph "Infrastructure: Docker Stack"
        E -- "HTTP/HTTPS" --> F["WebArena Services (GitLab, Reddit, etc.)"]
    end

    subgraph "Observation Flow"
        F -- "DOM/AXTree" --> E
        E -- "Raw Obs" --> D
        D -- "Observation(text=AXTree, ...)" --> C
        C -- "EnvResponse" --> B
        B -- "Filtered Obs" --> A
    end
```
Sources: [[envharness/bridges/webarena/bridge.py:29-34]](), [[envharness/bridges/webarena/bridge.py:189-204]](), [[envharness/bridges/webarena/tools.py:31-35]]().

## ReasoningBank Integration

The WebArena bridge is frequently used with the `WEBARENA_RB` action format. In this mode, the `PolicyAgent` delegates the actual interaction to a specialized `ReasoningBank` agent.

### Data Mapping
The `WebArenaEnv` maps complex browser observations into a structured `WebArenaEnvState` that the `Rules` harness can inspect.

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_GOAL["Task Goal"]
        NL_AXTREE["Browser AXTree"]
        NL_URL["Current URL"]
    end

    subgraph "Code Entity Space: WebArenaEnvState"
        NL_GOAL --> ST_GOAL["goal_text"]
        NL_AXTREE --> ST_AX["axtree_text"]
        NL_URL --> ST_URL["url"]
        ST_ERR["last_action_error"]
        ST_BID["focused_element_bid"]
    end

    subgraph "Code Entity Space: WebArenaEnv"
        ST_GOAL -.-> WE_OBS["_latest_obs"]
        ST_AX -.-> WE_OBS
        WE_PG["_env.unwrapped.page"]
    end
```
Sources: [[envharness/bridges/webarena/bridge.py:89-113]](), [[envharness/bridges/webarena/bridge.py:132-137]](), [[envharness/bridges/webarena/bridge.py:218-232]]().

## Configuration and Setup

### Docker Services
WebArena requires six Docker services to be running. The bridge expects environment variables to point to these services [[envharness/bridges/webarena/bridge.py:40-43]]():
*   `WA_SHOPPING`
*   `WA_REDDIT`
*   `WA_GITLAB`
*   `WA_WIKIPEDIA`
*   `WA_MAP`
*   `WA_HOMEPAGE`

### Reset Options
When calling `WebArenaEnv.reset()`, the `options` dictionary can control the browser instance [[envharness/bridges/webarena/bridge.py:44-53]]():
*   `headless` (bool): Whether to run without a GUI (default: `True`).
*   `viewport` (dict): Browser window size (default: `1280x900`).
*   `slow_mo` (int): Milliseconds to wait between actions.

### Limitations
*   **Snapshot/Restore**: `save_state` and `from_state` do not currently support full browser session restoration (cookies, DOM state, etc.). They only retain configuration to allow the environment to be rebuilt at the next `reset()` [[envharness/bridges/webarena/bridge.py:64-66]](), [[envharness/bridges/webarena/bridge.py:138-142]]().

Sources: [[envharness/bridges/webarena/bridge.py:1-66]](), [[envharness/bridges/webarena/bridge.py:89-113]](), [[envharness/bridges/webarena/bridge.py:116-240]](), [[envharness/bridges/webarena/tools.py:51-78]]().

---

# Page: OfficeQA and SpreadsheetBench Bridges

# OfficeQA and SpreadsheetBench Bridges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/bridges/officeqa/__init__.py](envharness/bridges/officeqa/__init__.py)
- [envharness/bridges/officeqa/bridge.py](envharness/bridges/officeqa/bridge.py)
- [envharness/bridges/officeqa/dataset.py](envharness/bridges/officeqa/dataset.py)
- [envharness/bridges/officeqa/tools.py](envharness/bridges/officeqa/tools.py)
- [envharness/bridges/spreadsheetbench/__init__.py](envharness/bridges/spreadsheetbench/__init__.py)
- [envharness/bridges/spreadsheetbench/bridge.py](envharness/bridges/spreadsheetbench/bridge.py)
- [envharness/bridges/spreadsheetbench/dataset.py](envharness/bridges/spreadsheetbench/dataset.py)
- [envharness/bridges/spreadsheetbench/online_judge_eval.py](envharness/bridges/spreadsheetbench/online_judge_eval.py)
- [envharness/bridges/spreadsheetbench/tools.py](envharness/bridges/spreadsheetbench/tools.py)

</details>



This section covers the implementation of two document-centric environment bridges: **OfficeQA**, which focuses on question answering over parsed treasury bulletins, and **SpreadsheetBench**, which involves programmatic manipulation of Excel files using Python and LibreOffice.

---

## 1. OfficeQA Bridge

The `OfficeQAEnv` adapts the `databricks/officeqa` dataset into an `ActionableEnv`. It provides a read-only corpus of parsed text documents that the agent must navigate to answer factual questions.

### Data Flow and Task Selection
The bridge uses a stable indexing system to ensure that tasks remain consistent across experiments.
1.  **Loading**: `load_split` reads `officeqa_full.csv` and a split manifest (`items.json`) [envharness/bridges/officeqa/dataset.py:109-115]().
2.  **Selection**: `select_task` resolves a task based on an explicit `instance_id` or a `seed % len(split)` calculation [envharness/bridges/officeqa/dataset.py:141-168]().
3.  **State**: The `OfficeQAEnvState` dataclass exposes document paths, the question, and tool history to the agent and Rules hooks [envharness/bridges/officeqa/bridge.py:92-110]().

### Tool Registry
The bridge implements four tools dispatched directly within `OfficeQAEnv.step` [envharness/bridges/officeqa/bridge.py:117]():

| Tool | Function | Source |
| :--- | :--- | :--- |
| `glob` | Finds document paths using filename patterns. | [envharness/bridges/officeqa/tools.py:45-50]() |
| `read` | Reads a line window from a specific document. | [envharness/bridges/officeqa/tools.py:58-64]() |
| `grep` | Case-insensitive substring search within a document. | [envharness/bridges/officeqa/tools.py:72-78]() |
| `answer` | Submits the final text answer and terminates the episode. | [envharness/bridges/officeqa/tools.py:85-91]() |

### Evaluation
Grading is performed using a normalized exact-match evaluator vendored from `SkillOpt` [envharness/bridges/officeqa/bridge.py:79](). It compares the agent's submitted text against the ground truth stored in the `OQATask` object.

**Sources:**
- [envharness/bridges/officeqa/bridge.py:29-64]()
- [envharness/bridges/officeqa/dataset.py:56-71]()
- [envharness/bridges/officeqa/tools.py:29-37]()

---

## 2. SpreadsheetBench Bridge

The `SpreadsheetBenchEnv` facilitates spreadsheet manipulation tasks. It creates a temporary sandbox for every episode, ensuring that file operations are isolated.

### Implementation Details
*   **Sandbox**: `reset()` creates a fresh temporary directory and copies the task's `init_path` spreadsheet to a local `output_path` [envharness/bridges/spreadsheetbench/bridge.py:157-190]().
*   **Execution**: The `run_python` tool executes self-contained Python scripts (using `openpyxl` or `pandas`) via `subprocess.run` within the sandbox [envharness/bridges/spreadsheetbench/bridge.py:220-250]().
*   **State Management**: `SpreadsheetBenchEnvState` tracks the `instruction`, `answer_position`, and a text-based `spreadsheet_preview` [envharness/bridges/spreadsheetbench/bridge.py:107-125]().

### Online-Judge (OJ) Grading
SpreadsheetBench uses a sophisticated evaluation pipeline to handle Excel formulas and formatting:
1.  **Recalculation**: The bridge drives `LibreOffice Calc` headlessly to recalculate formulas in the agent's output so that `openpyxl` can read computed values [envharness/bridges/spreadsheetbench/online_judge_eval.py:75-82]().
2.  **Comparison**: `compare_workbooks` performs cell-by-cell value matching (with rounding and type normalization) across the ranges defined in `answer_position` [envharness/bridges/spreadsheetbench/online_judge_eval.py:40-48]().

### Natural Language to Code Entity Space: SpreadsheetBench

This diagram maps the high-level SpreadsheetBench concepts to the specific classes and functions in the bridge.

"SpreadsheetBench Entity Map"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Spreadsheet Task"]
        PythonCode["Python Snippet"]
        FormulaRecalc["Recalculate Formulas"]
        CellMatch["Grade Cell Values"]
    end

    subgraph "Code Entity Space"
        Task --> SBTask["SBTask (dataset.py)"]
        PythonCode --> RunPython["RunPython Tool (tools.py)"]
        FormulaRecalc --> LO["recalc_with_libreoffice (online_judge_eval.py)"]
        CellMatch --> Comp["compare_workbooks (online_judge_eval.py)"]
        
        Env["SpreadsheetBenchEnv"] -- "uses" --> SBTask
        Env -- "executes" --> RunPython
        Env -- "evaluates via" --> LO
        LO -- "then" --> Comp
    end
```
**Sources:**
- [envharness/bridges/spreadsheetbench/bridge.py:29-53]()
- [envharness/bridges/spreadsheetbench/dataset.py:62-76]()
- [envharness/bridges/spreadsheetbench/online_judge_eval.py:29-48]()

---

## 3. Bridge Comparison and Data Flow

Both bridges follow the `ActionableEnv` contract but differ in how they handle the environment "world".

### Environment Interaction Lifecycle

"Bridge Execution Lifecycle"
```mermaid
sequenceDiagram
    participant P as PolicyAgent
    participant B as Bridge (OfficeQA/SB)
    participant S as Sandbox/Corpus
    participant E as Evaluator

    P->>B: reset(seed)
    B->>B: select_task(seed)
    B->>S: Setup Read-only Docs (OQA) OR Temp Workdir (SB)
    B-->>P: EnvResetResponse (Observation + State)

    loop Step Loop
        P->>B: step(Action)
        alt is OfficeQA
            B->>S: grep/read/glob files
        else is SpreadsheetBench
            B->>S: subprocess.run(python_code)
        end
        B-->>P: EnvResponse
    end

    P->>B: step(answer/submit)
    B->>E: evaluate()
    alt is SpreadsheetBench
        E->>S: libreoffice --headless (recalc)
    end
    E-->>B: EvaluationResult
    B-->>P: final EnvResponse (terminated=True)
```

### Key Functional Differences

| Feature | OfficeQA | SpreadsheetBench |
| :--- | :--- | :--- |
| **Environment Type** | Read-only Corpus | Read-Write Sandbox |
| **Primary Action** | Document Navigation | Python Execution |
| **State Class** | `OfficeQAEnvState` | `SpreadsheetBenchEnvState` |
| **Grading Logic** | Normalized Exact Match | Cell-value comparison (OJ) |
| **Dependencies** | None (Parsed Text) | LibreOffice, openpyxl, pandas |

**Sources:**
- [envharness/bridges/officeqa/bridge.py:113-131]()
- [envharness/bridges/spreadsheetbench/bridge.py:128-152]()
- [envharness/bridges/spreadsheetbench/online_judge_eval.py:64-72]()

---

# Page: Agents

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/agents/__init__.py](envharness/agents/__init__.py)
- [envharness/agents/harness_agent.py](envharness/agents/harness_agent.py)
- [envharness/agents/policy.py](envharness/agents/policy.py)

</details>



EnvHarness utilizes a two-agent architecture to drive the harness-search loop. The **HarnessAgent** acts as the "Environment Designer," responsible for proposing and refining environment mutations (Rules and Setup stacks). The **PolicyAgent** acts as the "Task Executor," attempting to solve the tasks within the (potentially mutated) environment.

## Agent Roles and Interaction

The interaction between these agents is managed by the `Orchestrator` [envharness/orchestration/orchestrator.py:34-36](). The HarnessAgent observes the PolicyAgent's performance to decide how to further perturb the environment to meet specific `MutationObjective` goals, such as finding "Difficulty Zones" where the PolicyAgent's success rate is between 20% and 80% [envharness/orchestration/objectives.py:53-58]().

### Agent Interaction Flow

This diagram maps the high-level agent interaction to the specific code entities that facilitate the exchange.

```mermaid
graph TD
    subgraph "Harness Search Loop"
        HA["HarnessAgent (Designer)"]
        PA["PolicyAgent (Executor)"]
        ORC["Orchestrator"]
        ENV["ActionableEnv"]
    end

    ORC -- "propose(ctx)" --> HA
    HA -- "Candidate (rules_code + in_env_actions)" --> ORC
    
    ORC -- "reset() / step(Action)" --> ENV
    ENV -- "EnvResponse (Observation)" --> ORC
    
    ORC -- "act(Observation)" --> PA
    PA -- "Action" --> ORC
    
    ORC -- "decide(Candidate, list[Trace])" --> HA
```
**Sources:** [envharness/agents/harness_agent.py:93-103](), [envharness/agents/policy.py:109-119](), [envharness/orchestration/orchestrator.py:102-120]()

---

## HarnessAgent: Environment Designer

The `HarnessAgent` is an abstract base class (ABC) that defines the lifecycle of environment mutation [envharness/agents/harness_agent.py:93-104](). Unlike traditional agents that select actions from a fixed space, the `HarnessAgent` emits Python source code for a `_Rules(Rules)` class and a list of `in_env_actions` to modify the initial state ($S_0$) [envharness/agents/harness_agent.py:31-33]().

### Core Lifecycle Methods
*   **`propose(ctx)`**: Generates a new `Candidate` mutation based on the current `HarnessAgentContext` [envharness/agents/harness_agent.py:95]().
*   **`decide(candidate, traces, ctx)`**: Evaluates the results of $K$ rollouts and returns a `DecideResult` (e.g., `ACCEPT`, `REJECT`, or `REFINE`) [envharness/agents/harness_agent.py:98-99]().
*   **`refine(candidate, traces, ctx)`**: Updates an existing `Candidate` based on failure analysis from recent traces [envharness/agents/harness_agent.py:102-103]().

### Implementations
*   **`LLMHarnessAgent`**: Uses an LLM to write `rules_code` that overrides A/T/O hooks [envharness/agents/harness_agent.py:202-205]().
*   **`ExploringHarnessAgent`**: Focuses on $S_0$ mutations by replaying trajectories in a scratch environment to find interesting starting states [envharness/agents/harness_agent.py:570-575]().
*   **`ScriptedHarnessAgent`**: Returns pre-defined candidates for deterministic testing [envharness/agents/harness_agent.py:537-540]().

For details, see [HarnessAgent: Environment Designer](#5.1).

**Sources:** [envharness/agents/harness_agent.py:29-36](), [envharness/agents/harness_agent.py:93-104]()

---

## PolicyAgent: Task Executor

The `PolicyAgent` represents the agent being tested or "red-teamed." It consumes tool schemas and observations from the environment and emits `Action` objects [envharness/agents/policy.py:29-33](). It maintains a conversation history and supports multiple output formats to accommodate different LLM capabilities and benchmark requirements.

### Action Formats
The `ActionFormat` enum defines how the agent communicates with the environment [envharness/agents/policy.py:46-60]():
*   **`FUNCTION_CALLING`**: The default mode, using structured tool calls.
*   **`TEXT_COMPLETE`**: Raw text output, mapped to a single-tool bridge.
*   **`THINK_ACTION`**: Support for `<action>...</action>` tags, commonly used in RL-tuned models.
*   **`WEBARENA_RB`**: Delegation to the `ReasoningBank`'s `GenericAgent` for complex web navigation tasks.

### History Management
The agent manages a rolling window of `Message` objects, limited by `max_history` [envharness/agents/policy.py:115](). It handles the injection of `task_prompt` and formatting of `Observation` data into the LLM's context.

For details, see [PolicyAgent: Task Executor](#5.2).

**Sources:** [envharness/agents/policy.py:29-60](), [envharness/agents/policy.py:109-120]()

---

## Data Flow: From LLM to Environment

This diagram illustrates how the `HarnessAgent` generates code that is eventually executed within the environment stack.

```mermaid
graph LR
    subgraph "HarnessAgent Logic"
        LLM["LLM Backend"]
        PC["propose_candidate tool"]
    end

    subgraph "Code Entity Space"
        CAND["Candidate (Pydantic)"]
        RC["rules_code (str)"]
        IEA["in_env_actions (list[Action])"]
        CL["CodeLoader"]
        RINST["_Rules Instance"]
    end

    LLM -- "JSON Response" --> PC
    PC -- "instantiates" --> CAND
    CAND -- "contains" --> RC
    CAND -- "contains" --> IEA
    RC -- "load_rules_instance()" --> CL
    CL -- "exec(rules_code)" --> RINST
    RINST -- "wraps" --> ENV["ActionableEnv"]
```
**Sources:** [envharness/agents/harness_agent.py:124-153](), [envharness/core/types.py:145-155](), [envharness/core/code_loader.py:55-65]()

### Summary of Agent Components

| Component | Class / Enum | Responsibility |
| :--- | :--- | :--- |
| **Designer ABC** | `HarnessAgent` | Interface for proposing/deciding mutations. |
| **Context** | `HarnessAgentContext` | State provided to the designer (traces, objective, baseline). |
| **Executor** | `PolicyAgent` | Solves tasks using tools provided by the bridge. |
| **Action Type** | `ActionFormat` | Determines how the PolicyAgent formats its output. |
| **Result** | `DecideResult` | The HarnessAgent's verdict on a mutation candidate. |

**Sources:** [envharness/agents/harness_agent.py:53-91](), [envharness/agents/policy.py:46-60](), [envharness/core/types.py:228-232]()

---

# Page: HarnessAgent: Environment Designer

# HarnessAgent: Environment Designer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/agents/__init__.py](envharness/agents/__init__.py)
- [envharness/agents/harness_agent.py](envharness/agents/harness_agent.py)

</details>



The `HarnessAgent` is the "Designer" role in the EnvHarness ecosystem. Unlike a `PolicyAgent` which attempts to solve tasks, the `HarnessAgent` observes the environment and policy behavior to programmatically inject mutations. It generates two types of modifications: code-driven behavioral changes (via `Rules`) and state-driven initial condition changes (via `Setup` in-env actions).

## The HarnessAgent Lifecycle

The `Orchestrator` drives the `HarnessAgent` through a structured feedback loop consisting of three primary phases: **Propose**, **Decide**, and **Refine**.

### Propose-Decide-Refine Data Flow

```mermaid
graph TD
    subgraph "Orchestration Loop"
        Start["Start Iteration"] --> Baseline["Run Baseline K-Rollouts"]
        Baseline --> Propose["HarnessAgent.propose()"]
        Propose --> Candidate["Candidate (rules_code + in_env_actions)"]
        Candidate --> KRollout["Run K-Rollouts with Candidate Harness"]
        KRollout --> Traces["list[Trace]"]
        Traces --> Decide["HarnessAgent.decide()"]
        Decide --> Decision{"Decision?"}
        
        Decision -- "ACCEPT / REJECT" --> End["End Iteration"]
        Decision -- "REFINE" --> Refine["HarnessAgent.refine()"]
        Refine --> NewCandidate["New Candidate"]
        NewCandidate --> KRollout
    end

    subgraph "Context (HarnessAgentContext)"
        Baseline -.-> Context
        Traces -.-> Context
        Metadata["Task Description / ID / Tool Schemas"] -.-> Context
    end

    Propose --- Context
    Decide --- Context
    Refine --- Context
```
*Sources: [envharness/agents/harness_agent.py:30-36](), [envharness/agents/harness_agent.py:93-103]()*

### Key Data Structures

*   **`HarnessAgentContext`**: A container passed to every agent call. It includes the `task_description`, `tool_schemas`, `baseline` (summary stats), and `baseline_traces` (the actual per-step thoughts and actions of the policy during baseline runs). [envharness/agents/harness_agent.py:53-90]()
*   **`Candidate`**: The output of a proposal. It contains `rules_code` (Python source for a `_Rules` class) and `in_env_actions` (a list of actions to replay at `reset`). [envharness/core/types.py:192-202]()
*   **`DecideResult`**: The outcome of an evaluation, containing a `Decision` (ACCEPT, REJECT, or REFINE) and a `FailureAnalysis` explaining the reasoning. [envharness/core/types.py:214-224]()

---

## HarnessAgent ABC and Implementations

The `HarnessAgent` [envharness/agents/harness_agent.py:93-118]() is an abstract base class. The codebase provides several implementations ranging from simple pass-throughs to complex LLM-driven designers.

### 1. LLMHarnessAgent (Code-Driven Mutation)
The primary implementation for environment design. It uses an LLM to generate Python code that inherits from `Rules`. It utilizes `PROPOSE_TOOL` [envharness/agents/harness_agent.py:124-162]() and `DECIDE_TOOL` [envharness/agents/harness_agent.py:176-207]() function schemas to ensure structured output.

*   **Code Generation**: It emits a string for `class _Rules(Rules):` which can override `filter_action`, `modify_transition`, or `filter_observation`.
*   **Context Utilization**: It reads the `env_state_schema` to understand the internal variables it can manipulate within the rules hooks.

### 2. ExploringHarnessAgent (Trajectory-Driven Mutation)
This agent specializes in **S0 (Initial State) mutation**. It uses a "scratch environment" to explore and find trajectories that lead to interesting states.
*   **Mechanism**: It performs a rollout in a side environment to generate `in_env_actions`. These actions are then provided in the `Candidate` for the `Setup` harness to replay during the `Orchestrator`'s K-rollouts. [envharness/agents/harness_agent.py:40-46]()

### 3. NoopHarnessAgent
A utility agent that proposes an empty `Candidate`. It is used for generating baseline data or running a `PolicyAgent` against an unmodified environment within the harness framework. [envharness/agents/harness_agent.py:44-44]()

### 4. ScriptedHarnessAgent
Used primarily for testing and deterministic scenarios. It returns pre-defined `Candidate` objects from a script or configuration, bypassing LLM inference. [envharness/agents/harness_agent.py:45-45]()

---

## Bridging Natural Language to Code Space

The `HarnessAgent` acts as the bridge between the high-level objective (e.g., "make the task harder") and the low-level environment implementation.

### System Mapping: Designer to Code Entities
This diagram shows how the `HarnessAgent`'s abstract concepts map to specific code entities in the `envharness` core.

```mermaid
graph LR
    subgraph "Natural Language / Design Space"
        Obj["Mutation Objective"]
        Analysis["Failure Analysis"]
        Strat["Mutation Strategy"]
    end

    subgraph "Code Entity Space"
        Obj --> |"defines"| MO["MutationObjective class"]
        Analysis --> |"stored in"| DR["DecideResult.analysis"]
        Strat --> |"implemented as"| RC["Candidate.rules_code"]
        Strat --> |"implemented as"| IEA["Candidate.in_env_actions"]
        
        RC --> |"compiled into"| RClass["_Rules(Rules) subclass"]
        IEA --> |"executed by"| SH["Setup harness"]
    end
```
*Sources: [envharness/core/types.py:192-224](), [envharness/agents/harness_agent.py:53-60]()*

### Data Flow: Trace Analysis to Decision
This diagram illustrates how the `HarnessAgent` processes execution data to make design decisions.

```mermaid
graph TD
    subgraph "Input: Execution Traces"
        T1["Trace 1 (Success)"]
        T2["Trace 2 (Failure)"]
    end

    subgraph "HarnessAgent.decide() Logic"
        T1 & T2 --> Extract["Extract Action/Observation pairs"]
        Extract --> Compare["Compare vs ObjectiveSignal"]
        Compare --> Analyze["Generate FailureAnalysis"]
    end

    subgraph "Output: Decision"
        Analyze --> Decision["DecideResult"]
    end

    Decision --> |"Decision.ACCEPT"| Final["Final Harness Stack"]
    Decision --> |"Decision.REFINE"| RefineLoop["HarnessAgent.refine()"]
```
*Sources: [envharness/agents/harness_agent.py:98-100](), [envharness/core/types.py:150-180]()*

---

## Detailed Component Breakdown

### The Candidate Object
The `Candidate` is the central artifact produced by the `HarnessAgent`. It encapsulates the entire proposed environment modification.

| Field | Type | Description |
| :--- | :--- | :--- |
| `rules_code` | `str` | Python source defining a `_Rules` class. This code is dynamically loaded by the `Orchestrator` using the `code_loader` utility. |
| `in_env_actions` | `list[Action]` | A sequence of actions replayed by the `Setup` harness immediately after environment reset to reach a specific $S_0$. |
| `rationale` | `str` | A natural language explanation of the designer's intent, used for logging and debugging. |

*Sources: [envharness/core/types.py:192-202](), [envharness/agents/harness_agent.py:124-162]()*

### Failure Analysis and Decision Making
When the `Orchestrator` provides `traces` from the K-rollouts, the `HarnessAgent` evaluates them against the `MutationObjective`.

1.  **Objective Alignment**: If the objective is to increase difficulty (target SR 0.2-0.4) and the current `Candidate` results in SR 0.0, the agent might `REFINE` to make the rules less restrictive.
2.  **Failure Analysis**: The `FailureAnalysis` [envharness/core/types.py:205-212]() includes:
    *   `is_effective`: Did the mutation actually change the environment behavior?
    *   `is_solvable`: Is the task still possible for a perfect agent?
    *   `reasoning`: Detailed breakdown of why the policy failed (e.g., "The policy was blocked by Rule X when trying to access the database").

*Sources: [envharness/core/types.py:205-224](), [envharness/agents/harness_agent.py:176-207]()*

---

# Page: PolicyAgent: Task Executor

# PolicyAgent: Task Executor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/agents/policy.py](envharness/agents/policy.py)
- [envharness/prompts/webarena_reasoning_bank_agent.py](envharness/prompts/webarena_reasoning_bank_agent.py)

</details>



The `PolicyAgent` is the primary execution engine within EnvHarness responsible for interacting with an `ActionableEnv`. It consumes observations, manages interaction history, and generates actions by interfacing with Large Language Models (LLMs) or delegating to specialized agent frameworks like `ReasoningBank`.

While the `HarnessAgent` focuses on designing the environment (the "Designer"), the `PolicyAgent` focuses on solving the task within that environment (the "Executor") [envharness/agents/policy.py:29-33]().

## Core Architecture

`PolicyAgent` is a dataclass that encapsulates the state and logic required for a single episode rollout. It maintains a rolling history of messages and handles the transformation between raw LLM outputs and structured `Action` objects [envharness/agents/policy.py:109-134]().

### Data Flow: Observation to Action

The execution loop follows a structured path to ensure compatibility across different LLM providers and benchmark formats:

1.  **Observation Processing**: The agent receives an `Observation` from the environment.
2.  **History Management**: The observation is converted into a `Message` (role="user" or role="tool") and appended to `_history`. History is truncated to `max_history` to manage context windows [envharness/agents/policy.py:230-244]().
3.  **Prompt Construction**: Depending on the `ActionFormat`, the agent constructs a prompt containing the `task_prompt`, tools, and interaction history.
4.  **LLM Inference**: The `LLMClient` is called to generate a completion.
5.  **Action Parsing**: The raw response is parsed based on the selected `ActionFormat` and mapped to a specific tool call.

### PolicyAgent Configuration

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `client` | `LLMClient` | The backend LLM provider (e.g., LiteLLM, vLLM) [envharness/agents/policy.py:111](). |
| `tools` | `list[dict]` | JSON schemas for admissible tools provided by the Bridge [envharness/agents/policy.py:112](). |
| `action_format` | `ActionFormat` | Determines how the LLM output is interpreted [envharness/agents/policy.py:114](). |
| `max_history` | `int` | Maximum number of turns to keep in context (default: 50) [envharness/agents/policy.py:115](). |
| `last_raw_response` | `str` | Stores the unparsed LLM output (including thinking blocks) for logging [envharness/agents/policy.py:134](). |

**Sources:** [envharness/agents/policy.py:109-134](), [envharness/agents/policy.py:230-244]()

## Action Formats

The `ActionFormat` enum defines the interaction protocol between the agent and the environment [envharness/agents/policy.py:46-60]().

### 1. FUNCTION_CALLING
The default mode. It utilizes native LLM tool-calling capabilities. The agent emits a structured tool request, and the environment returns the result in a message with `role="tool"` [envharness/agents/policy.py:47]().

### 2. TEXT_COMPLETE
Used for single-tool bridges (like ALFWorld or SWE-bench). The model emits a raw line of text, which is automatically wrapped into the bridge's primary tool (e.g., `do(command="...")`) [envharness/agents/policy.py:48]().

### 3. THINK_ACTION
Designed for reasoning models (e.g., Qwen, DeepSeek). The model is expected to output `<action>command</action>`. The `PolicyAgent` uses `THINK_ACTION_RE` to extract the command while discarding the thinking block [envharness/agents/policy.py:53](), [envharness/agents/policy.py:70]().

### 4. WEBARENA_RB
A delegation path for the WebArena benchmark. Instead of standard history management, it passes control to a `ReasoningBank` `GenericAgent`. This ensures that the agent sees the exact same prompt format used in the original ReasoningBank baselines, including complex HTML/Accessibility tree processing [envharness/agents/policy.py:60]().

**Sources:** [envharness/agents/policy.py:46-60](), [envharness/agents/policy.py:70-76]()

## Command Normalization

For text-based formats (`TEXT_COMPLETE`, `THINK_ACTION`), the agent employs a normalization strategy to map LLM text to valid environment commands.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Raw Output"] -- "Strip <think> blocks" --> B["Cleaned Text"]
        B -- "Split Lines" --> C["First Non-Empty Line"]
    end

    subgraph "Code Entity Space"
        C -- "Exact Match" --> D["admissible_commands"]
        C -- "Case-Insensitive Match" --> D
        C -- "Substring Match (Longest First)" --> D
        D -- "Wrap in Action" --> E["envharness.core.types.Action"]
    end
```

Implementation details for this logic can be found in `_normalize_command` [envharness/agents/policy.py:79-101]().

**Sources:** [envharness/agents/policy.py:79-101](), [envharness/core/types.py:43]()

## ReasoningBank Delegation (WebArena)

When `action_format` is set to `WEBARENA_RB`, `PolicyAgent` acts as a proxy for the `reasoning_bank_agent` package.

### Lazy Initialization
To avoid heavy dependencies (Playwright, BrowserGym) in the main process, the `GenericAgent` is lazy-initialized inside the subprocess during the first call to `act()` [envharness/agents/policy.py:150-156]().

### Patching and Integration
The `envharness.prompts.webarena_reasoning_bank_agent` module performs runtime monkey-patching to integrate `ReasoningBank` with EnvHarness infrastructure:
*   **LiteLLM Dispatcher**: Patches `ChatModelArgs.make_chat_model` to use EnvHarness's `litellm` configuration [envharness/prompts/webarena_reasoning_bank_agent.py:101-110]().
*   **Tokenizer Fallback**: Patches `llm_utils.get_tokenizer` to ensure token counting works correctly for `litellm/` prefixed models [envharness/prompts/webarena_reasoning_bank_agent.py:117-144]().

### Delegation Logic
```mermaid
sequenceDiagram
    participant P as PolicyAgent
    participant RB as GenericAgent (ReasoningBank)
    participant E as WebArenaEnv (Bridge)

    P->>E: observe()
    E-->>P: Observation(data={"browsergym_raw": ...})
    P->>RB: act(browsergym_raw_obs)
    Note over RB: Processes HTML/AXTree<br/>Retrieves Skills from Bank
    RB-->>P: "click [ID=12]"
    P->>P: Wrap in Action(name="do", args={"command": ...})
    P->>E: step(Action)
```

**Sources:** [envharness/agents/policy.py:150-162](), [envharness/prompts/webarena_reasoning_bank_agent.py:52-111](), [envharness/prompts/webarena_reasoning_bank_agent.py:117-144]()

## Key Functions

### `reset()`
Clears the interaction history, resets the pending tool call state, and clears `last_raw_response` [envharness/agents/policy.py:221-228]().

### `act(obs: Observation)`
The main entry point for generating actions. It handles:
1.  Converting the `Observation` into a history message [envharness/agents/policy.py:231-242]().
2.  Dispatching to format-specific handlers (`_act_function_calling`, `_act_text_complete`, or `_act_webarena_rb`) [envharness/agents/policy.py:253-261]().
3.  Updating `last_raw_response` with the LLM's full output [envharness/agents/policy.py:256]().

### `_act_function_calling(admissible_commands)`
Handles the tool-calling handshake. If a `_pending_tool_call` exists, it emits the observation as a `role="tool"` message before requesting the next action [envharness/agents/policy.py:263-294]().

**Sources:** [envharness/agents/policy.py:221-228](), [envharness/agents/policy.py:230-261](), [envharness/agents/policy.py:263-294]()

---

# Page: Orchestration

# Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/orchestration/__init__.py](envharness/orchestration/__init__.py)
- [envharness/orchestration/orchestrator.py](envharness/orchestration/orchestrator.py)
- [envharness/orchestration/runner.py](envharness/orchestration/runner.py)

</details>



The orchestration layer drives the feedback-driven search loop of EnvHarness. It manages the lifecycle of environment mutation by coordinating between the `HarnessAgent` (the designer), the `EpisodeRunner` (the executor), and the `MutationObjective` (the evaluator). 

The primary goal of this layer is to automate the discovery of environment perturbations that meet specific difficulty or behavior criteria, typically defined by a target Success Rate (SR) band or specific failure modes.

### The Orchestration Loop

The system operates in an outer loop over tasks and an inner search loop over candidates. The `Orchestrator` manages this process, ensuring that every candidate proposed by the agent is rigorously evaluated through multiple rollouts to account for policy variance.

```mermaid
graph TD
    subgraph "Orchestration Loop (orchestrator.py)"
        Start["Start Task"] --> Baseline["Baseline Phase (K-Rollouts)"]
        Baseline --> Propose["HarnessAgent.propose()"]
        Propose --> KRollout["K-Rollout Evaluation (Runner)"]
        KRollout --> Decide["HarnessAgent.decide()"]
        Decide -->|REFINE| Propose
        Decide -->|ACCEPT/REJECT| EndTask["End Task & Log"]
    end

    subgraph "Code Entities"
        Orchestrator["class Orchestrator"]
        Runner["class EpisodeRunner"]
        HAgent["class HarnessAgent"]
        Objective["class MutationObjective"]
    end

    Orchestrator -- "drives" --> HAgent
    Orchestrator -- "executes via" --> Runner
    Decide -- "evaluates via" --> Objective
```
**Sources:** [envharness/orchestration/orchestrator.py:29-43](), [envharness/orchestration/orchestrator.py:204-268]()

---

### Core Subsystems

#### Orchestrator
The `Orchestrator` is the central controller. It manages task iteration, handles the transition between baseline and mutation phases, and implements the `propose -> decide -> refine` lifecycle. It supports concurrency for rollouts and provides structured logging to `orchestrator.jsonl` for experiment tracking.
*   **Key Class:** `Orchestrator` [envharness/orchestration/orchestrator.py:204-204]()
*   **Checkpointing:** Automatically generates `Checkpoint` objects to save the state of accepted mutations [envharness/orchestration/orchestrator.py:69-78]().
*   For details, see [Orchestrator](#6.1).

#### Episode Runner
The `EpisodeRunner` is responsible for executing a single episode of a policy acting within a specific environment stack. It handles the construction of the harness stack (Setup → Rules → Base Env) and executes the step-by-step interaction loop.
*   **Runners:** Supports `InProcessRunner` for speed/testing and `SubprocessRunner` for isolation [envharness/orchestration/runner.py:47-54]().
*   **Function:** `run_episode` implements the core loop, ensuring `env.close()` is called to clean up external resources like Docker or Playwright [envharness/orchestration/runner.py:171-180]().
*   For details, see [Episode Runner](#6.2).

#### Objectives and Budget
This subsystem defines what a "good" mutation looks like and how much effort should be spent finding it.
*   **Objectives:** The `MutationObjective` (e.g., `DifficultyZone`) translates `Trace` results into an `ObjectiveSignal` (FAIL, LOW, MATCH, HIGH) [envharness/orchestration/objectives.py:53-73]().
*   **Budget:** The `BudgetPolicy` (e.g., `CappedAdaptiveBudget`) determines when the search for a specific task should terminate to prevent infinite loops or excessive API costs [envharness/orchestration/budget.py:30-45]().
*   For details, see [Objectives and Budget](#6.3).

---

### Execution Flow: Natural Language to Code

This diagram maps the logical steps of the orchestration process to the specific classes and functions in the codebase.

```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant R as EpisodeRunner
    participant H as HarnessAgent
    participant Obj as MutationObjective

    Note over O, Obj: Task Initialization
    O->>R: run_episode(BaselineSpec)
    R->>R: build_env_stack()
    Note right of R: [envharness/orchestration/runner.py:129]
    R-->>O: Trace (Baseline)

    Note over O, Obj: Mutation Search Loop
    O->>H: propose(context)
    H-->>O: Candidate (rules_code)
    
    loop K-Rollouts
        O->>R: run_episode(MutationSpec)
        R-->>O: Trace
    end

    O->>Obj: evaluate(Traces)
    Note right of Obj: [envharness/orchestration/objectives.py:64]
    Obj-->>O: ObjectiveSignal

    O->>H: decide(Candidate, Traces, Signal)
    H-->>O: DecideResult (ACCEPT/REFINE/REJECT)
```
**Sources:** [envharness/orchestration/orchestrator.py:315-380](), [envharness/orchestration/runner.py:171-200](), [envharness/orchestration/objectives.py:53-73]()

### Data Persistence
The orchestration layer ensures that all meaningful events are persisted for downstream analysis (such as Skill Induction).
*   **Traces:** Full step-by-step trajectories are stored in the `TraceStore` [envharness/orchestration/storage.py:33-40]().
*   **Checkpoints:** Successful mutations are saved as `Checkpoint` models, which can be reloaded to recreate the exact environment state [envharness/persistence/checkpoint.py:34-45]().

**Sources:** [envharness/orchestration/orchestrator.py:38-42](), [envharness/orchestration/orchestrator.py:69-78]()

---

# Page: Orchestrator

# Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/orchestration/baseline_cache.py](envharness/orchestration/baseline_cache.py)
- [envharness/orchestration/orchestrator.py](envharness/orchestration/orchestrator.py)
- [envharness/orchestration/storage.py](envharness/orchestration/storage.py)

</details>



The `Orchestrator` is the central feedback-driven mutation loop of EnvHarness. It manages the lifecycle of environment generation by coordinating the `HarnessAgent` (the designer), the `EpisodeRunner` (the executor), and the `MutationObjective` (the goal) across multiple tasks. It handles the transition from unmutated baselines to accepted environment perturbations, ensuring budget constraints are met and results are persisted.

### Purpose and Scope
The `Orchestrator` automates the "search for difficult/interesting environments" by:
1.  **Measuring Baselines**: Determining how a policy performs on an unmutated environment.
2.  **Iterative Mutation**: Driving the `propose` -> `evaluate` -> `decide` -> `refine` loop.
3.  **Concurrency Management**: Parallelizing K-rollouts to speed up evaluation.
4.  **Checkpointing and Logging**: Saving the state of the search and detailed telemetry for reproducibility.

---

### The Mutation Loop Lifecycle

The Orchestrator operates in two main loops: an **Outer Loop** that iterates through different tasks (environment seeds/configurations) and an **Inner Loop** that searches for the optimal mutation for a specific task.

#### Logic Flow: Natural Language to Code Entity Space

| Step | Logic | Code Entity |
| :--- | :--- | :--- |
| **1. Initialization** | Setup tasks and budget. | `Orchestrator.run()` [envharness/orchestration/orchestrator.py:228-230]() |
| **2. Baseline** | Measure unmutated SR. | `_baseline_cache.load()` / `run_episodes()` [envharness/orchestration/orchestrator.py:284-315]() |
| **3. Proposal** | Agent generates `Candidate`. | `HarnessAgent.propose()` [envharness/orchestration/orchestrator.py:349-350]() |
| **4. Evaluation** | Run $K$ episodes. | `EpisodeRunner.run_episodes()` [envharness/orchestration/orchestrator.py:382-390]() |
| **5. Decision** | Agent accepts or refines. | `HarnessAgent.decide()` [envharness/orchestration/orchestrator.py:407-408]() |
| **6. Termination** | Check budget or max retries. | `BudgetPolicy.should_stop()` [envharness/orchestration/orchestrator.py:433-434]() |

#### Orchestration Control Flow Diagram
This diagram illustrates how the `Orchestrator` class drives the system components.

```mermaid
graph TD
    subgraph "Outer Loop (Tasks)"
        START["Orchestrator.run()"] --> TASK_INIT["Calculate task_id"]
        TASK_INIT --> BASELINE{"compute_baseline?"}
        
        subgraph "Baseline Phase"
            BASELINE -- "Yes" --> B_CACHE{"Cache Hit?"}
            B_CACHE -- "No" --> B_RUN["EpisodeRunner.run_episodes()"]
            B_RUN --> B_SAVE["baseline_cache.save()"]
            B_CACHE -- "Yes" --> B_LOAD["baseline_cache.load()"]
        end
        
        subgraph "Inner Loop (Search)"
            B_SAVE --> PROPOSE["HarnessAgent.propose()"]
            B_LOAD --> PROPOSE
            PROPOSE --> EVAL["EpisodeRunner.run_episodes(K)"]
            EVAL --> DECIDE["HarnessAgent.decide()"]
            DECIDE -- "Decision.REFINE" --> PROPOSE
            DECIDE -- "Decision.ACCEPT" --> SAVE_CHK["save_checkpoint()"]
        end
        
        SAVE_CHK --> NEXT_TASK["Next Task Index"]
        NEXT_TASK --> TASK_INIT
    end

    Sources: [envharness/orchestration/orchestrator.py:228-460](), [envharness/orchestration/baseline_cache.py:57-114]()
```

---

### Baseline Management and Caching

To provide context to the `HarnessAgent`, the Orchestrator calculates a `BaselineSnapshot` [envharness/core/types.py](). This represents the "vanilla" difficulty of the task.

*   **Cache Key**: A deterministic 16-hex hash of the environment import path, reset options, task ID, K-count, max steps, and policy parameters (model, temperature, etc.) [envharness/orchestration/baseline_cache.py:57-84]().
*   **Storage**: Cached as JSON files in `runs/_baseline_cache/` [envharness/orchestration/baseline_cache.py:35-42]().
*   **Utility**: Prevents re-running expensive LLM rollouts when the same task is encountered across different experiment runs or checkpoint evaluations.

Sources: `envharness/orchestration/baseline_cache.py` [1-115]()

---

### Concurrency and Subprocess Isolation

The Orchestrator supports parallel evaluation of the $K$ rollouts required for a single candidate.

*   **`rollout_concurrency`**: Controlled via `OrchestratorConfig`. If $>1$, the orchestrator uses `concurrent.futures.ProcessPoolExecutor` (via `EpisodeRunner`) to run episodes in parallel [envharness/orchestration/orchestrator.py:114-121]().
*   **Logging Safety**: When running concurrently, `ENVHARNESS_LOG_PER_PID=1` is set to ensure that `LoggingLLMClient` instances in different processes do not corrupt the JSONL logs by interleaved writes larger than the `PIPE_BUF` limit [envharness/orchestration/orchestrator.py:118-121]().

---

### Data Flow and Storage

The Orchestrator produces two primary streams of data:
1.  **`orchestrator.jsonl`**: A detailed event log containing every proposal, evaluation result, and decision made by the agent [envharness/orchestration/orchestrator.py:41-43]().
2.  **`TraceStore`**: A persistent storage for all `Trace` objects.
    *   **Accepted Traces**: Traces from the candidate that was eventually accepted for a task.
    *   **Exploration Traces**: Traces generated during the refinement/search process that were ultimately rejected [envharness/orchestration/orchestrator.py:38-40]().

#### Data Persistence Architecture

```mermaid
graph LR
    subgraph "Orchestrator Internal"
        ORCH["Orchestrator"]
        MEM_TRACE["Memory Cache"]
    end

    subgraph "Storage Layer"
        TS["TraceStore"]
        B_CACHE["baseline_cache"]
        O_LOG["OrchestratorLogger"]
    end

    ORCH -- "add(Trace)" --> TS
    ORCH -- "save(Baseline)" --> B_CACHE
    ORCH -- "log_event(JSON)" --> O_LOG

    TS -- "Append" --> T_FILE["traces.jsonl"]
    O_LOG -- "Append" --> L_FILE["orchestrator.jsonl"]
    B_CACHE -- "Write" --> C_FILE["baseline_hash.json"]

    Sources: [envharness/orchestration/storage.py:44-60](), [envharness/orchestration/orchestrator.py:476-540](), [envharness/orchestration/baseline_cache.py:109-114]()
```

### Key Functions and Classes

#### `OrchestratorConfig`
A dataclass defining the execution parameters:
*   `n_tasks`: Number of outer loop iterations [envharness/orchestration/orchestrator.py:106]().
*   `k_per_candidate`: Number of rollouts to perform for evaluating a single mutation [envharness/orchestration/orchestrator.py:113]().
*   `task_id_stride`: The increment between task seeds [envharness/orchestration/orchestrator.py:122]().
*   `skip_passthrough_candidates`: Optimization to skip evaluation if the agent proposes no changes [envharness/orchestration/orchestrator.py:137-142]().

#### `Orchestrator.run()`
The main entry point. It manages the `BudgetPolicy` to determine if the search should terminate early due to cost or time limits [envharness/orchestration/orchestrator.py:228-460]().

#### `_checkpoint_from_candidate()`
A utility that converts a `Candidate` (LLM-generated code/actions) into a portable `Checkpoint` object without requiring the environment to be active [envharness/orchestration/orchestrator.py:69-100]().

Sources: `envharness/orchestration/orchestrator.py` [69-146](), `envharness/orchestration/storage.py` [44-73]()

---

# Page: Episode Runner

# Episode Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/orchestration/episode_worker.py](envharness/orchestration/episode_worker.py)
- [envharness/orchestration/runner.py](envharness/orchestration/runner.py)

</details>



The Episode Runner is the execution engine responsible for driving a single interaction between a **PolicyAgent** and an **ActionableEnv** stack. It handles the environment lifecycle, the step-by-step action loop, and the collection of trajectory data into a `Trace` [envharness/core/types.py:168-185]().

The runner operates on an `EpisodeSpec` [envharness/orchestration/runner.py:116-123](), which encapsulates the environment configuration, the candidate mutations (Rules and Setup), and the policy parameters.

## Architecture and Execution Flow

The runner follows a strict lifecycle to ensure that environment resources (like Docker containers or browsers) are properly managed and that mutations are applied in the correct order.

### Environment Stack Construction
The `build_env_stack` function materializes the hierarchy of environments defined in the `Candidate` [envharness/orchestration/runner.py:129-143](). The stack is built from the inside out:
1.  **Base Environment**: The core benchmark bridge (e.g., `AlfworldEnv`, `SwebenchEnv`).
2.  **Setup Harness**: If `candidate.in_env_actions` is present, the base environment is wrapped in a `Setup` harness to modify the initial state ($S_0$) [envharness/orchestration/runner.py:139-140]().
3.  **Rules Harness**: If `candidate.rules_code` is present, the stack is wrapped in a dynamically compiled `Rules` subclass [envharness/orchestration/runner.py:141-142]().

### The Step Loop
The `run_episode` function implements the primary execution loop [envharness/orchestration/runner.py:171-266]().

| Phase | Description | Code Reference |
| :--- | :--- | :--- |
| **Reset** | Calls `env.reset()` with the provided seed and options. | [envharness/orchestration/runner.py:202-203]() |
| **Policy Init** | Initializes the `PolicyAgent` with tools retrieved from the environment. | [envharness/orchestration/runner.py:210-211]() |
| **Step Loop** | Iterates up to `max_steps`. Policy acts on observations; environment processes actions. | [envharness/orchestration/runner.py:221-253]() |
| **Evaluation** | Calls `env.evaluate()` to determine task success/failure. | [envharness/orchestration/runner.py:255-256]() |
| **Cleanup** | Always calls `env.close()` in a `finally` block to release external resources. | [envharness/orchestration/runner.py:264-266]() |

**Sources:** [envharness/orchestration/runner.py:129-266](), [envharness/core/types.py:168-185]()

## Implementation Mapping: Code to Concept

The following diagram bridges the high-level episode concepts to the specific classes and functions in the codebase.

### Episode Execution Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Episode Specification"]
        B["Environment Stack"]
        C["Execution Loop"]
        D["Result Trace"]
    end

    subgraph "Code Entity Space"
        A1["EpisodeSpec"]
        B1["build_env_stack()"]
        C1["run_episode()"]
        D1["Trace"]
        
        A --> A1
        B --> B1
        C --> C1
        D --> D1
        
        B1 -->|"Wraps"| H1["Setup"]
        B1 -->|"Wraps"| H2["Rules (via load_rules_instance)"]
        C1 -->|"Calls"| P1["PolicyAgent.act()"]
        C1 -->|"Calls"| E1["ActionableEnv.step()"]
    end
```
**Sources:** [envharness/orchestration/runner.py:116-171](), [envharness/harnesses/setup.py:30-45](), [envharness/core/code_loader.py:65-80]()

## Runner Types

EnvHarness provides two primary runner implementations to balance speed and reliability.

### InProcessRunner
The `InProcessRunner` executes the episode in the same Python process as the caller [envharness/orchestration/runner.py:274-282]().
*   **Pros**: Low overhead, easy to debug with standard tools.
*   **Cons**: No isolation; a crash in the environment bridge or a segmentation fault in a library will terminate the entire orchestrator.
*   **Usage**: Primarily used for unit tests and local debugging.

### SubprocessRunner
The `SubprocessRunner` spawns a fresh Python process for every episode [envharness/orchestration/runner.py:285-350]().
*   **Isolation**: If the `rules_code` emitted by an LLM contains invalid logic that causes a crash, only the subprocess dies. The orchestrator catches the failure and records it in the `Trace` [envharness/orchestration/runner.py:50-53]().
*   **Communication**: The runner serializes the `EpisodeSpec` to JSON, sends it via `stdin` to `envharness.orchestration.episode_worker`, and reads the resulting `Trace` JSON from `stdout` [envharness/orchestration/episode_worker.py:73-88]().
*   **Resource Management**: Because subprocess death does not automatically clean up child resources (like Docker containers), the `run_episode` function ensures `env.close()` is called even if an exception occurs [envharness/orchestration/runner.py:175-179]().

**Sources:** [envharness/orchestration/runner.py:274-350](), [envharness/orchestration/episode_worker.py:29-88]()

## Data Flow: Subprocess Communication

The `SubprocessRunner` uses a dedicated entry point to execute episodes safely.

```mermaid
sequenceDiagram
    participant R as SubprocessRunner
    participant W as episode_worker.py
    participant E as run_episode()
    participant B as ActionableEnv Stack

    R->>W: Spawn Process (python -m envharness.orchestration.episode_worker)
    R->>W: Write EpisodeSpec (JSON) to stdin
    W->>W: _spec_from_json()
    W->>E: run_episode(spec)
    E->>B: build_env_stack()
    E->>B: reset() / step() / evaluate()
    B-->>E: EnvResponse / StepInfo
    E->>B: close()
    E-->>W: Trace object
    W->>W: _strip_runtime_only(trace)
    W->>R: Write Trace (JSON) to stdout
    W-->>R: Exit Code 0
```
**Sources:** [envharness/orchestration/episode_worker.py:43-88](), [envharness/orchestration/runner.py:315-345]()

## Error Handling and Trace Sanitization

### Error Handling
The runner distinguishes between different failure modes:
1.  **Rules Compilation Error**: Caught early via `RulesCodeError`. A `Trace` is returned immediately with the error message, avoiding the cost of starting the environment [envharness/orchestration/runner.py:182-192]().
2.  **Runtime Exceptions**: Caught during the step loop. The `Trace` records the error and the `env.close()` ensures resource cleanup [envharness/orchestration/runner.py:258-262]().
3.  **Subprocess Crash**: The `SubprocessRunner` detects non-zero exit codes or empty output and returns a `Trace` with a "Subprocess failed" error [envharness/orchestration/runner.py:341-350]().

### Trace Sanitization
Large runtime objects (e.g., raw screenshots, accessibility trees, or numpy arrays) that are required by the Policy or Rules at runtime but are too large for persistent storage are stripped from the `Trace` before serialization [envharness/orchestration/episode_worker.py:43-60](). Specifically, keys like `browsergym_raw` are removed to prevent Pydantic JSON serialization errors and bloated log files [envharness/orchestration/episode_worker.py:47]().

**Sources:** [envharness/orchestration/runner.py:182-192](), [envharness/orchestration/episode_worker.py:43-60]()

---

# Page: Objectives and Budget

# Objectives and Budget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/orchestration/budget.py](envharness/orchestration/budget.py)
- [envharness/orchestration/objectives.py](envharness/orchestration/objectives.py)

</details>



The Objectives and Budget subsystem provides the feedback loop and termination logic for the environment mutation process. While the `HarnessAgent` proposes concrete code-based mutations, the `MutationObjective` evaluates the resulting trajectories to provide high-level direction (e.g., "increase difficulty") and the `BudgetPolicy` determines when the current search iteration has gathered sufficient evidence to stop.

### Core Data Flow: Objective and Budget

The `Orchestrator` uses these components to drive the refinement of environment harnesses. The `MutationObjective` consumes `Trace` objects from recent episodes and produces an `ObjectiveSignal`, which is then used by both the `HarnessAgent` (to guide next proposals) and the `BudgetPolicy` (to decide termination).

**Objective and Budget Data Flow**
```mermaid
graph TD
    subgraph "Orchestration Loop"
        ORCH["Orchestrator"]
        RUN["Runner"]
        OBJ["MutationObjective"]
        BUD["BudgetPolicy"]
        AGT["HarnessAgent"]
    end

    ORCH -- "run_episode()" --> RUN
    RUN -- "Trace" --> ORCH
    ORCH -- "evaluate(recent_traces)" --> OBJ
    OBJ -- "ObjectiveSignal" --> ORCH
    ORCH -- "should_stop(attempts, signal)" --> BUD
    BUD -- "bool" --> ORCH
    ORCH -- "propose(ObjectiveSignal)" --> AGT
    AGT -- "Candidate (Rules/Setup)" --> ORCH

    style OBJ stroke-dasharray: 5 5
    style BUD stroke-dasharray: 5 5
```
Sources: [envharness/orchestration/objectives.py:31-38](), [envharness/orchestration/budget.py:43-47]()

---

### Mutation Objectives

The `MutationObjective` abstract base class defines the interface for evaluating the performance of a `PolicyAgent` within mutated environments [envharness/orchestration/objectives.py:47-52](). It returns an `ObjectiveSignal` containing a numerical score, a diagnostic string, and a `suggestion_prompt` that is injected into the `HarnessAgent`'s context to guide the LLM [envharness/orchestration/objectives.py:31-34]().

#### DifficultyZone
The `DifficultyZone` objective aims to keep the `PolicyAgent`'s Success Rate (SR) within a specific target band (default 30% to 70%) [envharness/orchestration/objectives.py:58-62]().

*   **Logic**: If the SR is above the band, it suggests increasing difficulty; if below, it suggests decreasing it [envharness/orchestration/objectives.py:83-91]().
*   **Axis Weighting**: It calculates weights for mutation axes (S0, A, O, T, R) by looking at `FailureAnalysis` data. Axes that are under-represented in recent failures receive higher weights to encourage diversity in challenge types [envharness/orchestration/objectives.py:93-113]().
*   **Implementation**: `_weights_from_failure_axes` uses an inverse frequency mapping to prioritize "idle" axes [envharness/orchestration/objectives.py:116-121]().

#### RedTeam
The `RedTeam` objective focuses on finding configurations that maximize `PolicyAgent` failure [envharness/orchestration/objectives.py:127-132]().

*   **Score**: Calculated as the ratio of failed episodes to total episodes in the current window [envharness/orchestration/objectives.py:141-142]().
*   **Diagnostic**: Aggregates the `primary_axis` and failure `label` from the `Trace.failure_analysis` to identify effective attack vectors [envharness/orchestration/objectives.py:143-157]().

| Objective | Goal | Key Metric |
| :--- | :--- | :--- |
| `DifficultyZone` | Maintain SR in `[lo, hi]` | `abs(sr - center)` |
| `RedTeam` | Discover failure modes | `1.0 - sr` |

Sources: [envharness/orchestration/objectives.py:58-164]()

---

### Budget Policies

`BudgetPolicy` implementations control the inner search loop of the `Orchestrator`, deciding when to stop running episodes for a specific mutation candidate [envharness/orchestration/budget.py:43-47]().

#### CappedAdaptive
This is the standard policy for LLM-driven mutation. It terminates early if the `HarnessAgent` issues an `ACCEPT` decision (indicating the mutation meets the objective), but enforces a `max_k` safety cap to prevent infinite loops or excessive API usage [envharness/orchestration/budget.py:59-70]().

#### ObjectiveDriven
A more aggressive termination policy that stops if the `ObjectiveSignal.score` crosses a defined `score_threshold` (e.g., 0.8). Like `CappedAdaptive`, it also respects explicit `ACCEPT` decisions and a `max_k` cap [envharness/orchestration/budget.py:72-85]().

#### FixedBudget
A simple policy that always runs exactly `k` episodes, regardless of performance or agent decisions. Useful for generating baseline distributions [envharness/orchestration/budget.py:49-57]().

**Budget Decision Logic**
```mermaid
graph TD
    START(["BudgetPolicy.should_stop"]) --> ATTEMPTS{attempts >= max_k?}
    ATTEMPTS -- "Yes" --> STOP([STOP])
    ATTEMPTS -- "No" --> DECISION{last_decision == ACCEPT?}
    DECISION -- "Yes" --> STOP
    DECISION -- "No" --> OBJ_TYPE{Policy Type?}
    
    OBJ_TYPE -- "FixedBudget" --> STOP
    OBJ_TYPE -- "CappedAdaptive" --> CONT([CONTINUE])
    OBJ_TYPE -- "ObjectiveDriven" --> SCORE{score >= threshold?}
    
    SCORE -- "Yes" --> STOP
    SCORE -- "No" --> CONT
```
Sources: [envharness/orchestration/budget.py:29-35](), [envharness/orchestration/budget.py:66-85]()

---

### Key Data Structures

#### ObjectiveSignal
Defined in `core/types.py` (and utilized in `objectives.py`), this model carries the evaluation results.
*   `score`: A float (typically 0.0 to 1.0) representing objective fulfillment [envharness/orchestration/objectives.py:81]().
*   `diagnostic`: Human/LLM readable string explaining the score [envharness/orchestration/objectives.py:102-106]().
*   `suggestion_prompt`: Natural language guidance for the `HarnessAgent` [envharness/orchestration/objectives.py:107-111]().
*   `weights`: A dictionary mapping axes (e.g., `{"A": 0.4, "O": 0.1}`) to target intensities [envharness/orchestration/objectives.py:112]().

#### FailureAnalysis
A component of the `Trace` object that objectives inspect to understand *why* a policy failed.
*   `primary_axis`: One of `S0` (Setup), `A` (Action), `T` (Transition), `O` (Observation), or `R` (Reward) [envharness/orchestration/objectives.py:95-96]().
*   `label`: A specific category of failure (e.g., "hallucination", "tool_misuse") [envharness/orchestration/objectives.py:147-148]().

Sources: [envharness/orchestration/objectives.py:44](), [envharness/orchestration/objectives.py:94-99](), [envharness/orchestration/objectives.py:143-150]()

---

# Page: Infrastructure

# Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/infra/__init__.py](envharness/infra/__init__.py)
- [envharness/infra/endpoint_pool.py](envharness/infra/endpoint_pool.py)
- [envharness/infra/llm.py](envharness/infra/llm.py)
- [envharness/infra/model.py](envharness/infra/model.py)
- [envharness/infra/utils.py](envharness/infra/utils.py)

</details>



The infrastructure layer provides the shared foundation for LLM interaction, resource management, and state persistence across the EnvHarness ecosystem. It abstracts away provider-specific complexities, ensures thread-safe access to inference endpoints, and manages the serialization of complex environment stacks.

### System Architecture Overview

The following diagram illustrates how infrastructure components bridge the gap between high-level orchestration logic and external LLM services.

**Infrastructure Component Relationships**
```mermaid
graph TD
    subgraph "Natural Language Space (Orchestration)"
        [Orchestrator] --> [EndpointPool]
        [Orchestrator] --> [LLMClient]
    end

    subgraph "Code Entity Space (envharness/infra/)"
        [EndpointPool] -- "leases" --> ep["api_base (str)"]
        [LLMClient] -- "wraps" --> [LiteLLMClient]
        [LiteLLMClient] -- "calls" --> [litellm.completion]
        [model.py] -- "reconciles" --> [LiteLLMClient]
    end

    subgraph "External Services"
        [litellm.completion] --> OpenAI["OpenAI / Vertex / Gemini"]
    end

    style [Orchestrator] stroke-dasharray: 5 5
```
Sources: [envharness/infra/endpoint_pool.py:29-60](), [envharness/infra/llm.py:128-143](), [envharness/infra/model.py:29-54]()

---

## LLM Clients and Provider Abstraction

The `LLMClient` ABC [envharness/infra/llm.py:111-121]() provides a uniform interface for chat completion. The primary implementation, `LiteLLMClient` [envharness/infra/llm.py:128-143](), enables EnvHarness to support multiple providers (OpenAI, Anthropic, Vertex AI, Gemini, Ollama) without changing core logic.

Key features include:
*   **Transient Error Handling**: Automatic exponential backoff for 429 (Rate Limit) and 5xx errors via `completion_with_retry` [envharness/infra/llm.py:76-105]().
*   **Parameter Reconciliation**: Resolving provider-specific flags (e.g., `reasoning_effort` vs `thinking_budget`) so that a single config can run across different model families [envharness/infra/model.py:42-54]().
*   **Logging and Debugging**: The `LoggingLLMClient` decorator captures all inputs and outputs to JSONL files for offline analysis [envharness/infra/llm.py:30-33]().

For implementation details, retry logic, and scripted testing clients, see **[LLM Clients](#7.1)**.

Sources: [envharness/infra/llm.py:29-42](), [envharness/infra/model.py:59-77]()

---

## Endpoint Pooling and Dispatch

To maximize throughput across multiple inference instances (e.g., a cluster of vLLM workers), the `EndpointPool` [envharness/infra/endpoint_pool.py:69-83]() manages thread-safe work-stealing.

**Endpoint Leasing Workflow**
```mermaid
sequenceDiagram
    participant O as [Orchestrator]
    participant P as [EndpointPool]
    participant R as [EpisodeRunner]

    O->>P: lease()
    activate P
    P-->>O: Yields api_base (e.g. :8001)
    O->>O: pin_endpoint(spec, ep)
    O->>R: run(pinned_spec)
    R->>O: Episode Result
    O->>P: __exit__ (Release)
    deactivate P
```

The `pin_endpoint` utility [envharness/infra/endpoint_pool.py:139-165]() ensures that specific worker processes are assigned to specific API bases, preventing race conditions on shared configuration dictionaries.

Sources: [envharness/infra/endpoint_pool.py:29-42](), [envharness/infra/endpoint_pool.py:139-153]()

---

## Model and Parameter Management

The `envharness/infra/model.py` module acts as the single source of truth for model identity and capability reconciliation.

| Feature | Description | Code Entity |
| :--- | :--- | :--- |
| **Provider Inference** | Resolves bare names like `gpt-4o` to `openai/gpt-4o`. | `split_model` [envharness/infra/model.py:114-131]() |
| **Auth Management** | Maps providers to specific environment variables (e.g., `GEMINI_API_KEY`). | `api_key_for` [envharness/infra/model.py:140-147]() |
| **Embedding Logic** | Pairs policy models with compatible embedding models for the Reasoning Bank. | `embedding_model` [envharness/infra/model.py:150-162]() |
| **Token Safety** | Reconciles `max_tokens` to ensure requests do not exceed model ceilings. | `max_output_tokens` [envharness/infra/model.py:176-180]() |

Sources: [envharness/infra/model.py:29-54](), [envharness/infra/model.py:61-72](), [envharness/infra/model.py:99-103]()

---

## Persistence and Checkpointing

EnvHarness maintains a robust serialization lifecycle to support long-running search experiments that may be interrupted. The system uses a `Checkpoint` data structure to store the state of the harness stack, including the `Rules`, `Setup`, and `Link` layers.

Key mechanisms include:
*   **Stack Serialization**: `dump_stack` and `build_stack` convert live environment objects into JSON-serializable formats.
*   **State Recovery**: `load_checkpoint` allows the `Orchestrator` to resume from the last successful mutation or evaluation phase.
*   **Validation**: Schema versioning and round-trip validation ensure that loaded states are consistent with the current codebase.

For details on the serialization lifecycle and schema versions, see **[Persistence and Checkpointing](#7.2)**.

Sources: [envharness/infra/llm.py:29-33](), [envharness/infra/utils.py:35-44]()

---

# Page: LLM Clients

# LLM Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/infra/endpoint_pool.py](envharness/infra/endpoint_pool.py)
- [envharness/infra/llm.py](envharness/infra/llm.py)
- [envharness/infra/model.py](envharness/infra/model.py)

</details>



The LLM Client layer provides a unified interface for interacting with Large Language Models, abstracting away provider-specific authentication, parameter reconciliation, and transient error handling. It serves both the **PolicyAgent** (task executor) and the **HarnessAgent** (environment designer).

## LLMClient Interface

The foundation of the client system is the `LLMClient` abstract base class. It defines a single `chat` method that accepts a list of `Message` objects and returns a `ChatResponse`.

### Core Data Structures
*   **`Message`**: Represents a turn in the conversation. Supports `role` ("system", "user", "assistant", "tool"), `content`, and `tool_calls` [envharness/infra/llm.py:49-56]().
*   **`ToolCall`**: Encapsulates a model's request to execute a specific tool with arguments [envharness/infra/llm.py:58-63]().
*   **`ChatResponse`**: The standardized output containing the text `content`, any `tool_calls`, and the `raw` response object from the provider [envharness/infra/llm.py:65-70]().

### LLM Client Class Hierarchy

```mermaid
classDiagram
    class LLMClient {
        <<abstract>>
        +model_id: str
        +chat(messages, tools, temperature, max_tokens, **kwargs)* ChatResponse
    }
    class LiteLLMClient {
        +api_base: str
        +max_retries: int
        +chat(...) ChatResponse
    }
    class CompletionAPIClient {
        +chat_template: str
        +chat(...) ChatResponse
    }
    class LoggingLLMClient {
        +inner: LLMClient
        +log_path: Path
        +chat(...) ChatResponse
    }
    class ScriptedClient {
        +responses: list
        +chat(...) ChatResponse
    }

    LLMClient <|-- LiteLLMClient
    LLMClient <|-- CompletionAPIClient
    LLMClient <|-- LoggingLLMClient
    LLMClient <|-- ScriptedClient
```
**Sources:** [envharness/infra/llm.py:111-300]()

---

## Implementations

### LiteLLMClient
The default client used in EnvHarness. It leverages the `litellm` library to support dozens of providers (OpenAI, Anthropic, Gemini, Vertex AI, Ollama, etc.) through a single interface [envharness/infra/llm.py:128-130]().

*   **Transient Error Recovery**: Implements exponential backoff for 429 (Rate Limit), 5xx (Server Error), and timeouts [envharness/infra/llm.py:164-170](). The default budget of 7 retries (approx. 91s) is designed to outlast typical per-minute token-quota windows [envharness/infra/llm.py:139-142]().
*   **Parameter Reconciliation**: Uses `reconcile_call_params` to ensure parameters like `max_tokens` or `temperature` are compatible with the specific model's requirements (e.g., ensuring `max_tokens` is large enough to accommodate a "thinking" budget for Claude models) [envharness/infra/llm.py:171-183]().

### CompletionAPIClient
A specialized client for raw completion endpoints (like vLLM or Qwen3). It manually renders chat messages into a single prompt string using a Jinja2 `chat_template` before calling the `/completions` endpoint [envharness/infra/llm.py:228-245]().

### LoggingLLMClient
A wrapper (Decorator pattern) that intercepts all `chat` calls and logs the inputs and outputs to a JSONL file [envharness/infra/llm.py:269-272]().
*   **PID-Safe Logging**: Uses a process-exclusive lock (`fcntl.flock`) to ensure that multiple subprocesses (e.g., in a parallel rollout) can safely append to the same log file without interleaving data [envharness/infra/llm.py:314-325]().

### ScriptedClient
Used for deterministic testing and CI. It bypasses all network calls, instead popping responses from a pre-defined list or returning a static string [envharness/infra/llm.py:341-350]().

**Sources:** [envharness/infra/llm.py:128-360]()

---

## Infrastructure and Pooling

EnvHarness includes utilities to manage model identities and handle high-concurrency workloads across multiple inference endpoints.

### Model Resolver (`model.py`)
This module provides a centralized way to resolve model strings into fully qualified provider IDs.
*   **Prefix Resolution**: Automatically maps bare names like `gpt-4o` to `openai/gpt-4o` or `claude-3-5` to `vertex_ai/claude-3-5` [envharness/infra/model.py:66-73]().
*   **Auth Management**: Detects the required environment variables (e.g., `GEMINI_API_KEY` vs `ANTHROPIC_API_KEY`) based on the model prefix [envharness/infra/model.py:99-103]().

### EndpointPool
For large-scale evaluations using local inference (e.g., 8 vLLM instances), the `EndpointPool` provides a thread-safe, work-stealing dispatcher [envharness/infra/endpoint_pool.py:29-35]().

1.  **Leasing**: The `Orchestrator` or `Runner` leases an endpoint URL from the pool using a context manager [envharness/infra/endpoint_pool.py:93-102]().
2.  **Pinning**: The `pin_endpoint` function creates an immutable copy of the `EpisodeSpec` with the `api_base` explicitly set to the leased endpoint, ensuring concurrent workers do not race [envharness/infra/endpoint_pool.py:139-153]().

```mermaid
sequenceDiagram
    participant O as Orchestrator/Runner
    participant P as EndpointPool
    participant C as LLMClient

    O->>P: lease()
    P-->>O: "http://localhost:8001"
    O->>O: pin_endpoint(spec, url)
    O->>C: chat(messages, api_base=url)
    C-->>O: ChatResponse
    O->>P: release (context exit)
```
**Sources:** [envharness/infra/endpoint_pool.py:69-103](), [envharness/infra/model.py:29-54]()

---

## Data Flow: Prompt to API

The following diagram illustrates how a high-level request from an Agent is processed by the client infrastructure.

```mermaid
graph TD
    subgraph "Agent Space"
        A["PolicyAgent / HarnessAgent"] -->|Message List| LC["LLMClient.chat()"]
    end

    subgraph "Client Space (llm.py)"
        LC --> RCP["reconcile_call_params()"]
        RCP -->|Validated Kwargs| LT["litellm.completion()"]
        LT -->|Retry Loop| LT
    end

    subgraph "Infra Space (model.py / endpoint_pool.py)"
        EP["EndpointPool"] -.->|api_base| LC
        MR["model.qualify()"] -.->|model_id| LC
    end

    LT -->|Success| CR["ChatResponse"]
    CR --> A
```

**Sources:** [envharness/infra/llm.py:155-190](), [envharness/infra/model.py:134-138](), [envharness/infra/endpoint_pool.py:139-165]()

---

# Page: Persistence and Checkpointing

# Persistence and Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/persistence/__init__.py](envharness/persistence/__init__.py)
- [envharness/persistence/checkpoint.py](envharness/persistence/checkpoint.py)

</details>



Persistence in EnvHarness is designed to provide a portable, round-trip validated representation of an environment stack. This system allows for the complete serialization of an `ActionableEnv` and its associated `EnvHarness` layers (Rules, Setup, Link) into a single JSON document.

The primary design goals are to ensure that state is never silently corrupted during serialization, to remain self-describing without relying on Python import paths in the data, and to maintain strict schema versioning [envharness/persistence/checkpoint.py:31-51]().

## Checkpoint Data Structure

The `Checkpoint` class serves as the in-memory representation of a saved stack. It captures the base environment type, its internal state, and an ordered list of harness layers [envharness/persistence/checkpoint.py:72-86]().

### JSON Schema (Version 1)
The on-disk format follows a specific structure where the `harnesses` list is ordered from the innermost wrap (index 0) to the outermost wrap (what the agent interacts with) [envharness/persistence/__init__.py:31-42]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `schema_version` | `int` | Currently set to `1`. Prevents silent misinterpretation of future formats [envharness/persistence/checkpoint.py:64-64](). |
| `env` | `dict` | Contains `type` (registry tag) and `state` (JSON-safe dict) [envharness/persistence/checkpoint.py:93-96](). |
| `harnesses` | `list` | A list of dicts, each with `type` and `state` for each harness layer [envharness/persistence/checkpoint.py:97-100](). |
| `metadata` | `dict` | Free-form annotations ignored by the loader but useful for tracking [envharness/persistence/checkpoint.py:101-101](). |

**Sources:** [envharness/persistence/__init__.py:29-45](), [envharness/persistence/checkpoint.py:64-102]()

## Serialization Lifecycle

The serialization process is split into two phases: dumping the live object stack into a `Checkpoint` object, and writing that object to disk with validation.

### dump_stack and save_checkpoint
The `dump_stack` function traverses the environment stack. It starts from the outermost `EnvHarness`, records its state, and moves inward until it reaches the base `ActionableEnv` [envharness/persistence/checkpoint.py:220-251]().

1.  **Unwrapping**: The code recursively accesses `h.env` until a non-`EnvHarness` object is found [envharness/persistence/checkpoint.py:231-235]().
2.  **State Capture**: Calls `save_state()` on the base environment and every harness layer [envharness/persistence/checkpoint.py:237-242]().
3.  **Round-trip Validation**: When `save_checkpoint` or `Checkpoint.save` is called, the system performs a `json.dumps` followed by a `json.loads` and `from_dict` call. If the produced JSON cannot be perfectly reconstructed, the system raises an error rather than writing a corrupt file [envharness/persistence/checkpoint.py:163-178]().

### build_stack and load_checkpoint
Loading reverses this process, rebuilding the stack from the inside out.

1.  **Environment Instantiation**: The base `ActionableEnv` is created using `get_env_class(env_type)` from the registry [envharness/persistence/checkpoint.py:277-280]().
2.  **Layer Wrapping**: The code iterates through the `harnesses` list, instantiating each `EnvHarness` via `get_harness_class(h_type)` and wrapping the current stack [envharness/persistence/checkpoint.py:284-290]().
3.  **State Restoration**: `from_state(state)` is called on every layer to restore internal variables [envharness/persistence/checkpoint.py:292-293]().

**Sources:** [envharness/persistence/checkpoint.py:163-178](), [envharness/persistence/checkpoint.py:220-251](), [envharness/persistence/checkpoint.py:265-300]()

## Data Flow: Stack Serialization

The following diagram illustrates how a live stack of objects is transformed into the `Checkpoint` structure.

**Stack to Checkpoint Transformation**
```mermaid
graph TD
    subgraph "Live Stack (Memory)"
        A["RulesHarness (Outermost)"] -- "h.env" --> B["SetupHarness"]
        B -- "h.env" --> C["Toy24Env (Base)"]
    end

    subgraph "dump_stack Logic"
        D["dump_stack()"] --> E["Traverse Layers"]
        E --> F["Capture Base Env State"]
        E --> G["Capture Harness States"]
    end

    subgraph "Checkpoint Object"
        H["Checkpoint.env_type = 'toy24'"]
        I["Checkpoint.harnesses = [Setup, Rules]"]
    end

    C -- "save_state()" --> F
    A -- "save_state()" --> G
    B -- "save_state()" --> G
    F --> H
    G --> I
```
**Sources:** [envharness/persistence/checkpoint.py:220-251](), [envharness/core/envharness.py:31-45]()

## Implementation Detail: Auto-Reset on Load

A critical behavior of the persistence layer is the handling of the environment lifecycle post-restoration. When `build_stack` reconstructs the environment, it does not assume the underlying process (like a Docker container or browser) is in the correct state.

The `build_stack` function explicitly calls `stack.reset()` after the state has been restored [envharness/persistence/checkpoint.py:297-298](). This ensures that the external environment (S0) matches the expectations of the restored state, particularly for harnesses like `SetupHarness` that may need to replay actions to reach the checkpointed state.

## Key Functions Reference

| Function | File | Description |
| :--- | :--- | :--- |
| `dump_stack(env)` | `checkpoint.py` | Extracts state from an `ActionableEnv` stack into a `Checkpoint` object [envharness/persistence/checkpoint.py:220](). |
| `build_stack(checkpoint)` | `checkpoint.py` | Reconstructs the object stack and restores state from a `Checkpoint` object [envharness/persistence/checkpoint.py:265](). |
| `save_checkpoint(env, path)` | `checkpoint.py` | High-level wrapper to dump a stack and save it to a file [envharness/persistence/checkpoint.py:192](). |
| `load_checkpoint(path)` | `checkpoint.py` | High-level wrapper to read a file and rebuild the stack [envharness/persistence/checkpoint.py:206](). |

**Sources:** [envharness/persistence/checkpoint.py:192-220](), [envharness/persistence/checkpoint.py:265-300]()

## Code Entity Mapping

This diagram maps the persistence logic to the core registry and base classes.

**Persistence to Core Mapping**
```mermaid
graph LR
    subgraph "Persistence Layer"
        CP["Checkpoint class"]
        DS["dump_stack()"]
        BS["build_stack()"]
    end

    subgraph "Core Registry"
        REG["Registry (core.registry)"]
        GEV["get_env_class()"]
        GHR["get_harness_class()"]
    end

    subgraph "Base Interfaces"
        AE["ActionableEnv"]
        EH["EnvHarness"]
    end

    BS --> GEV
    BS --> GHR
    GEV -- "returns" --> AE
    GHR -- "returns" --> EH
    DS -- "calls" --> AE["AE.save_state()"]
    DS -- "calls" --> EH["EH.save_state()"]
```
**Sources:** [envharness/persistence/checkpoint.py:59-61](), [envharness/persistence/checkpoint.py:220-251](), [envharness/persistence/checkpoint.py:265-300]()

---

# Page: Reasoning Bank and Skill Induction

# Reasoning Bank and Skill Induction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/reasoning_bank/__init__.py](envharness/reasoning_bank/__init__.py)
- [envharness/reasoning_bank/bank.py](envharness/reasoning_bank/bank.py)
- [envharness/reasoning_bank/embed.py](envharness/reasoning_bank/embed.py)
- [envharness/reasoning_bank/induce.py](envharness/reasoning_bank/induce.py)

</details>



The **Reasoning Bank** is a test-time training mechanism designed to improve agent performance by distilling successful strategies from past experiences into a structured "memory" that can be retrieved at inference time. This pipeline transforms raw execution traces into high-level skills, stores them in a vector-searchable database, and injects relevant insights into the policy agent's prompt based on the current task context.

For technical details on storage and retrieval, see [Bank Storage and Retrieval](#8.1).
For technical details on the induction process, see [Skill Induction from Traces](#8.2).

### System Overview

The Reasoning Bank operates in two primary phases:
1.  **Induction (Training/Offline):** Trajectories (sequences of actions and observations) are processed by an LLM using specialized system instructions to extract "Memory Items."
2.  **Retrieval (Inference/Online):** When an agent starts a new task, the system embeds the task description, retrieves the most relevant `MemoryItem` objects from the `Bank` using cosine similarity or Maximal Marginal Relevance (MMR), and prepends them to the prompt.

### Data Flow and Code Entities

The following diagram illustrates how raw environment traces are transformed into code entities within the `envharness.reasoning_bank` package.

**Trace to Memory Item Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Traces & Prompts)"
        T["Trace (JSONL)"] -- "format_trajectory()" --> FT["Formatted Text Trajectory"]
        SI["SUCCESSFUL_SI / FAILED_SI"] -- "LLM Completion" --> MD["Markdown Skills"]
    end

    subgraph "Code Entity Space (envharness.reasoning_bank)"
        FT --> IND["induce_memory_items()"]
        MD -- "parse_memory_items()" --> MI_DICT["Skill Dicts"]
        MI_DICT -- "embed_texts()" --> MI["MemoryItem Class"]
        MI -- "Bank.add()" --> B["Bank Class"]
        B -- "Bank.save()" --> JSONL["bank.jsonl"]
    end

    T -.-> [envharness/core/types.py:107-120]
    IND -.-> [envharness/reasoning_bank/induce.py:228-261]
    MI -.-> [envharness/reasoning_bank/bank.py:44-62]
    B -.-> [envharness/reasoning_bank/bank.py:64-157]
```
**Sources:** [envharness/reasoning_bank/__init__.py:29-47](), [envharness/reasoning_bank/bank.py:29-34](), [envharness/reasoning_bank/induce.py:29-34]()

---

### Bank Storage and Retrieval

The `Bank` serves as a persistent, append-only store for reasoning items. Each `MemoryItem` contains a title, a description (the "when to use" trigger), the actual strategy content, and a vector embedding generated via `embed_texts`.

Key features of the bank include:
*   **Vector Search:** Implements cosine similarity to find items relevant to the current task's state or goal [envharness/reasoning_bank/bank.py:103-128]().
*   **MMR Diversity:** To avoid filling the prompt with near-duplicate strategies from the same source task, the bank supports **Maximal Marginal Relevance (MMR)** retrieval, which balances relevance with diversity [envharness/reasoning_bank/bank.py:136-151]().
*   **JSONL Persistence:** Banks are stored as line-delimited JSON for easy inspection and manual editing [envharness/reasoning_bank/bank.py:73-101]().

For details, see [Bank Storage and Retrieval](#8.1).

**Sources:** [envharness/reasoning_bank/bank.py:44-62](), [envharness/reasoning_bank/bank.py:103-151](), [envharness/reasoning_bank/embed.py:61-84]()

---

### Skill Induction from Traces

Skill Induction (SI) is the process of converting an agent's `Trace` (a sequence of `Step` objects) into generalized reasoning items. The system uses specific prompts to guide the LLM in identifying why an agent succeeded or failed.

The induction pipeline supports several modes:
*   **Single Trajectory:** Distilling skills from one successful or failed attempt [envharness/reasoning_bank/induce.py:228-261]().
*   **Paired Difference:** Contrasting a successful attempt against a failed attempt on the same task to identify the "critical path" to success [envharness/reasoning_bank/induce.py:311-344]().
*   **Parallel Induction:** Distilling skills across multiple trajectories of the same task to find common patterns [envharness/reasoning_bank/induce.py:263-309]().

**Retrieval Integration in Policy Agents**
```mermaid
graph LR
    subgraph "Policy Execution"
        PA["PolicyAgent"] -- "1. query_text" --> B["Bank.retrieve()"]
        B -- "2. list[MemoryItem]" --> PA
        PA -- "3. Augment Prompt" --> LLM["LLM Completion"]
    end

    subgraph "Infrastructure"
        E["embed_texts()"] -- "litellm" --> V["Vector"]
    end

    B -- "calls" --> E
    PA -.-> [envharness/agents/policy.py:1-50]
    B -.-> [envharness/reasoning_bank/bank.py:103-110]
```

For details, see [Skill Induction from Traces](#8.2).

**Sources:** [envharness/reasoning_bank/induce.py:228-261](), [envharness/reasoning_bank/induce.py:311-344](), [envharness/reasoning_bank/induce.py:162-174]()

---

# Page: Bank Storage and Retrieval

# Bank Storage and Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/reasoning_bank/bank.py](envharness/reasoning_bank/bank.py)
- [envharness/reasoning_bank/embed.py](envharness/reasoning_bank/embed.py)

</details>



The **Reasoning Bank** serves as a long-term memory store for induced skills and insights extracted from environment trajectories. It provides an append-only persistence layer for `MemoryItem` objects and a retrieval engine that supports both standard cosine similarity and diversity-aware **Maximal Marginal Relevance (MMR)**.

## Data Structures

The bank operates on a structured representation of skills called a `MemoryItem`. Each item encapsulates the natural language description of a skill, its underlying content (e.g., a strategy or a rule), and a vector embedding for semantic retrieval.

### MemoryItem
A `MemoryItem` represents a single entry in the bank. It is defined in [envharness/reasoning_bank/bank.py:44-51]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `title` | `str` | A concise name for the skill or insight. |
| `description` | `str` | A "When to use" field describing the context where this item is applicable. |
| `content` | `str` | The actual body of the skill, strategy, or distilled knowledge. |
| `embedding` | `list[float]` | The vector representation generated by an embedding model. |
| `source` | `dict` | Metadata about the item's provenance (e.g., `source_task_id`, `trace_id`, `success`). |

The `text` property of a `MemoryItem` is used both for generating the retrieval embedding and for formatting the item when it is injected into a `PolicyAgent` prompt [envharness/reasoning_bank/bank.py:53-58]().

### Bank
The `Bank` class manages a collection of `MemoryItem` objects. It handles the lifecycle of adding new items, persisting them to disk as JSONL, and executing retrieval queries [envharness/reasoning_bank/bank.py:64-66]().

Sources: [envharness/reasoning_bank/bank.py:44-66]()

---

## Retrieval Mechanisms

The `Bank.retrieve` method [envharness/reasoning_bank/bank.py:104-109]() supports two primary modes for selecting the top-$k$ items relevant to a query.

### Cosine Similarity
In `mode="cosine"`, the bank performs a naive top-$k$ search based on the cosine similarity between the query embedding and the item embeddings [envharness/reasoning_bank/bank.py:133-135](). 

The similarity calculation is implemented in [envharness/reasoning_bank/embed.py:87-96](). It includes a dimension check to ensure the bank was not built with a different embedding model than the one currently in use [envharness/reasoning_bank/embed.py:88-92]().

### Maximal Marginal Relevance (MMR)
In `mode="mmr"`, the bank uses a diversity-aware ranking algorithm to prevent the top-$k$ results from being dominated by near-duplicate items (e.g., multiple similar skills induced from the same task) [envharness/reasoning_bank/bank.py:113-119]().

The algorithm iteratively selects items that maximize the following score:
$$\text{score} = \lambda \cdot \text{sim}(\text{item, query}) - (1 - \lambda) \cdot \max_{\text{s} \in \text{selected}} \text{sim}(\text{item, s})$$

Where:
*   $\lambda = 1.0$ is equivalent to standard cosine retrieval.
*   $\lambda = 0.0$ prioritizes pure diversity among results.
*   The default $\lambda$ is $0.5$ [envharness/reasoning_bank/bank.py:107]().

Sources: [envharness/reasoning_bank/bank.py:104-151](), [envharness/reasoning_bank/embed.py:87-96]()

---

## Data Flow: Storage and Retrieval

The following diagram illustrates how natural language skills are converted into code entities (`MemoryItem`) and stored/retrieved from the `Bank`.

### Natural Language to Code Entity Space
"Distillation and Storage Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        SkillTitle["'Handling Locked Doors'"]
        SkillDesc["'Use when encountering a door that requires a key.'"]
        SkillContent["'1. Search nearby containers for keys. 2. Use the 'pick' tool if available.'"]
    end

    subgraph "Code Entity Space (Bank Storage)"
        MI["MemoryItem Class"]
        EM["embed_texts() Function"]
        B["Bank.add()"]
        J["JSONL File on Disk"]

        SkillTitle --> MI
        SkillDesc --> MI
        SkillContent --> MI
        
        MI -- "Text Property" --> EM
        EM -- "Vector" --> MI
        MI --> B
        B -- "json.dumps()" --> J
    end

    Sources["Sources: [envharness/reasoning_bank/bank.py:44-79](), [envharness/reasoning_bank/embed.py:61-84]()"]
```

### Retrieval Logic Flow
"Query and Retrieval Logic"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Q["User Query: 'How do I open the safe?'"]
    end

    subgraph "Code Entity Space (Retrieval)"
        EB["embed_texts()"]
        BR["Bank.retrieve()"]
        SIM["cosine() Function"]
        MMR["MMR Diversity Logic"]
        RES["List[MemoryItem]"]

        Q --> EB
        EB -- "query_embedding" --> BR
        BR --> SIM
        SIM --> MMR
        MMR --> RES
    end

    Sources["Sources: [envharness/reasoning_bank/bank.py:104-151](), [envharness/reasoning_bank/embed.py:87-96]()"]
```

---

## Persistence and Embedding

### JSONL Persistence
The `Bank` persists data as a line-delimited JSON (JSONL) file. Each line is a serialized `MemoryItem` dictionary [envharness/reasoning_bank/bank.py:72-79]().
*   **Save**: Iterates through `self.items` and writes `json.dumps(it.to_dict())` to the file [envharness/reasoning_bank/bank.py:77-78]().
*   **Load**: Reads line by line, instantiating `MemoryItem` objects. If the file is missing, it raises a `FileNotFoundError` to prevent silent failures in evaluation runs [envharness/reasoning_bank/bank.py:81-101]().

### Embedding Integration
Embedding is handled via `litellm` to maintain provider-agnosticism [envharness/reasoning_bank/embed.py:29-33]().
*   **Model Selection**: The model is resolved by checking the `EH_EMBED_MODEL` environment variable, defaulting to `openai/text-embedding-3-small` if no other configuration is found [envharness/reasoning_bank/embed.py:35-50]().
*   **Batching**: To accommodate provider limits (e.g., Gemini), texts are embedded in batches of 10 [envharness/reasoning_bank/embed.py:51-67]().
*   **Retries**: Exponential backoff is implemented for embedding calls to handle rate limits [envharness/reasoning_bank/embed.py:68-84]().

Sources: [envharness/reasoning_bank/bank.py:72-101](), [envharness/reasoning_bank/embed.py:29-84]()

---

# Page: Skill Induction from Traces

# Skill Induction from Traces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/prompts/alfworld_skill_prompt.py](envharness/prompts/alfworld_skill_prompt.py)
- [envharness/reasoning_bank/induce.py](envharness/reasoning_bank/induce.py)
- [envharness/third_party/reasoning_bank/prompts.py](envharness/third_party/reasoning_bank/prompts.py)
- [envharness/third_party/trace2skill/prompts.py](envharness/third_party/trace2skill/prompts.py)

</details>



Skill Induction (SI) is the process of distilling raw environment trajectories into structured, generalizable "Memory Items." These items capture actionable insights, reasoning patterns, and error-recovery strategies that can be retrieved and injected into future agent prompts to improve performance. The implementation in EnvHarness is primarily based on the **ReasoningBank** methodology, adapted to support diverse domains such as ALFWorld household tasks and Spreadsheet manipulation.

## Core Functions and Data Flow

The induction pipeline transforms a `Trace` (a sequence of actions and observations) into a list of `MemoryItem` objects using an LLM.

### Key Induction Functions

*   **`induce_memory_items`**: The primary entry point for inducing skills from a single trajectory. It determines whether the trajectory was successful or failed and applies the corresponding system instruction (`SUCCESSFUL_SI` or `FAILED_SI`) [envharness/reasoning_bank/induce.py:228-267]().
*   **`induce_memory_items_parallel`**: Used when multiple trajectories for the same task are available. It utilizes `PARALLEL_SI` to "compare and contrast" trajectories, identifying consistent success patterns and recurring mistakes [envharness/reasoning_bank/induce.py:270-310]().
*   **`induce_paired_diff`**: A specialized pipeline used by `scripts/induce_pair.py`. It takes a "Baseline" (original environment) trace and a "Mutation" (harnessed environment) trace to distill why a specific harness (Rule/Setup) caused a change in outcome [envharness/reasoning_bank/induce.py:313-345]().

### Trajectory Formatting

To fit within LLM context windows, trajectories are compressed via `format_trajectory` [envharness/reasoning_bank/induce.py:162-212]().
1.  **Reasoning Extraction**: If the policy used `<think>` or `<action>` tags, these are preserved to provide the induction LLM with the agent's internal logic [envharness/reasoning_bank/induce.py:176-177]().
2.  **Observation Truncation**: Observations are capped (default 350 characters) to prevent long environment descriptions from displacing the action sequence [envharness/reasoning_bank/induce.py:162]().

### Parsing Logic

The `parse_memory_items` function uses regex to extract structured fields from the LLM's markdown response [envharness/reasoning_bank/induce.py:102-113]().
*   **Strict Parsing**: Matches the `# Memory Item` / `## Title` / `## Description` / `## Content` format [envharness/reasoning_bank/induce.py:75-81]().
*   **Loose Parsing**: A fallback (`_parse_memory_items_loose`) handles common LLM deviations, such as omitting the literal "Title:" keyword or putting the value on a new line [envharness/reasoning_bank/induce.py:115-159]().

**Sources:** [envharness/reasoning_bank/induce.py:75-345]()

---

## System Instructions (SI Prompts)

The induction process is governed by four primary system prompts, largely ported from **ReasoningBank**.

| Instruction | Purpose | Max Items | Source |
| :--- | :--- | :--- | :--- |
| `SUCCESSFUL_SI` | Extract insights from a successful completion. | 3 | [envharness/third_party/reasoning_bank/prompts.py:24-46]() |
| `FAILED_SI` | Extract recovery procedures from a failure. | 3 | [envharness/third_party/reasoning_bank/prompts.py:48-70]() |
| `PARALLEL_SI` | Compare multiple trajectories for one task. | 5 | [envharness/third_party/reasoning_bank/prompts.py:72-99]() |
| `PAIRED_DIFF_SI` | Distill the impact of a Harness (Rule/Setup). | 3 | [envharness/reasoning_bank/induce.py:313-345]() |

**Sources:** [envharness/third_party/reasoning_bank/prompts.py:1-99](), [envharness/reasoning_bank/induce.py:29-42]()

---

## Natural Language to Code Mapping

The following diagram bridges the conceptual "Skill Induction" steps to the specific code entities in the `reasoning_bank` module.

### Induction Pipeline Diagram

```mermaid
graph TD
    subgraph "Natural Language Space (LLM Prompts)"
        S_SI["SUCCESSFUL_SI Prompt"]
        F_SI["FAILED_SI Prompt"]
        P_SI["PARALLEL_SI Prompt"]
    end

    subgraph "Code Entity Space (envharness/reasoning_bank/)"
        TR["Trace (from core/types.py)"]
        FT["format_trajectory()"]
        IND["induce_memory_items()"]
        PIN["induce_memory_items_parallel()"]
        PRS["parse_memory_items()"]
        MI["MemoryItem (Pydantic Model)"]
    end

    TR --> FT
    FT --> IND
    FT --> PIN
    
    S_SI -.-> IND
    F_SI -.-> IND
    P_SI -.-> PIN
    
    IND --> PRS
    PIN --> PRS
    PRS --> MI
```
**Sources:** [envharness/reasoning_bank/induce.py:102-310](), [envharness/third_party/reasoning_bank/prompts.py:24-99]()

---

## Skill Injection and Prompt Augmentation

Once induced, skills are stored in a `Bank` and retrieved during policy execution.

### Memory Block Construction
The `build_memory_block` function formats retrieved items into a prompt section [envharness/prompts/alfworld_skill_prompt.py:100-126]().
*   **`soft` style**: Includes a "gate" instruction (`PER_STEP_GATE`) that tells the agent to explicitly reason about whether a skill applies before acting [envharness/prompts/alfworld_skill_prompt.py:106-113]().
*   **`legacy` style**: A direct injection without the reasoning gate [envharness/prompts/alfworld_skill_prompt.py:114-117]().

### Trace2Skill Adaptation
For spreadsheet tasks, the `SKILL_BLOCK_HEADER` and `SKILL_DOC_HEADER` adapt the **Trace2Skill** protocol, providing a "Mandatory Skill Usage Protocol" that forces the agent to analyze the `spreadsheet_content` against the distilled skill library [envharness/third_party/trace2skill/prompts.py:61-89]().

### Injection Architecture Diagram

```mermaid
graph LR
    subgraph "Retrieval & Formatting"
        RET["Bank.retrieve()"]
        BMB["build_memory_block()"]
        GATE["PER_STEP_GATE"]
    end

    subgraph "Policy Execution"
        ST["SKILLOS_TEMPLATE"]
        PA["PolicyAgent.act()"]
    end

    RET --> BMB
    GATE --> BMB
    BMB -- "{retrieved_skills}" --> ST
    ST --> PA
```
**Sources:** [envharness/prompts/alfworld_skill_prompt.py:40-46](), [envharness/prompts/alfworld_skill_prompt.py:100-126](), [envharness/third_party/reasoning_bank/prompts.py:105-107]()

---

## Pipeline: `scripts/induce_pair.py`

This script automates the "Stage 2" distillation process. It identifies tasks where a harness mutation changed the outcome (e.g., from Failure to Success) and runs `induce_paired_diff` to explain the delta.

1.  **Load Traces**: Reads `orchestrator.jsonl` to find paired trajectories (Baseline vs. Mutation).
2.  **Filter**: Selects pairs where the Mutation improved the result.
3.  **Induce**: Calls `induce_paired_diff` to generate memory items explaining the benefit of the Rule/Setup.
4.  **Store**: Adds resulting items to a `Bank` (JSONL) for future retrieval.

**Sources:** [envharness/reasoning_bank/induce.py:313-345](), [envharness/prompts/alfworld_skill_prompt.py:31-34]()

---

# Page: Scripts and CLI Tools

# Scripts and CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [envharness/orchestration/runner.py](envharness/orchestration/runner.py)
- [envharness/reasoning_bank/induce.py](envharness/reasoning_bank/induce.py)

</details>



EnvHarness provides a set of top-level scripts to manage the lifecycle of environment mutation, skill induction, and system validation. These tools bridge the gap between high-level configuration and the underlying core architecture.

### Tooling Overview

The following diagram maps the CLI tools to the specific stages of the EnvHarness pipeline:

**Pipeline Flow and CLI Entrypoints**
```mermaid
graph TD
    subgraph "Stage 1: Mutation & Discovery"
        C1["YAML Config"] --> RH["run_harness.py"]
        RH --> TR["runs/ (Traces & Checkpoints)"]
    end

    subgraph "Stage 2: Skill Induction"
        TR --> IP["induce_pair.py"]
        IP --> BK["Reasoning Bank (JSONL)"]
    end

    subgraph "Stage 3: Evaluation & Subsetting"
        BK --> SS["subset.py"]
        SS --> SB["Size-matched Subsets"]
    end

    subgraph "Maintenance"
        CE["check_env.py"] --> SY["System/Conda Status"]
    end

    style RH stroke-width:2px
    style IP stroke-width:2px
    style SS stroke-width:2px
    style CE stroke-width:2px
```
Sources: [README.md:70-137](), [scripts/run_harness.py:1-50](), [envharness/reasoning_bank/induce.py:29-45]()

---

### Core Scripts

#### 1. run_harness.py (Main Runner)
The primary entry point for Stage 1 (Corpus Generation). It orchestrates the loop where a `HarnessAgent` (Designer) attempts to mutate an environment to target a `PolicyAgent`'s weaknesses.

*   **Role**: Executes the `Orchestrator` loop [envharness/orchestration/orchestrator.py:46-60]().
*   **Key Inputs**: A YAML configuration file defining the environment stack, agent models, and mutation objectives.
*   **Key Outputs**: A `runs/` directory containing `orchestrator.jsonl` (mutation history) and `checkpoints/` (serialized `Candidate` stacks).

For details on configuration and execution, see **[run_harness.py and YAML Configuration](#9.1)**.

Sources: [scripts/run_harness.py:1-50](), [envharness/orchestration/runner.py:171-180]()

#### 2. induce_pair.py (Bank Induction)
Automates Stage 2 of the pipeline by distilling successful and failed trajectories into a `Bank` of `MemoryItem` objects.

*   **Role**: Calls `induce_memory_items` [envharness/reasoning_bank/induce.py:202-215]() to generate structured insights from raw traces.
*   **Functionality**: It supports "paired-diff" induction, which contrasts successful vs. failed attempts on the same task to identify critical failure modes.
*   **Prompts**: Uses `SUCCESSFUL_SI`, `FAILED_SI`, and `PARALLEL_SI` system instructions [envharness/reasoning_bank/induce.py:40-42]().

For details on the induction pipeline, see **[induce_pair.py, subset.py, and check_env.py](#9.2)**.

Sources: [envharness/reasoning_bank/induce.py:29-45](), [envharness/reasoning_bank/induce.py:102-112]()

#### 3. subset.py (Size-matched Subsets)
A utility for Stage 3 evaluation that ensures fair comparison between different Reasoning Banks.

*   **Role**: Filters and samples `MemoryItem` entries to create subsets that match specific size constraints or diversity metrics.
*   **Mechanism**: Leverages Max-Marginal Relevance (MMR) or simple random sampling to reduce bank size while maintaining coverage.

For details on subsetting logic, see **[induce_pair.py, subset.py, and check_env.py](#9.2)**.

#### 4. check_env.py (Preflight)
A diagnostic tool used during installation and setup.

*   **Role**: Verifies that the current environment has the necessary dependencies for specific bridges (e.g., Docker for `SwebenchEnv`, Playwright for `WebArenaEnv`).
*   **Usage**: Recommended as the first step after `pip install` to ensure the "Conda-per-benchmark" strategy is correctly applied.

Sources: [README.md:152-160]()

---

### System Architecture Mapping

This diagram bridges the CLI commands to the internal class structures they instantiate.

**CLI to Code Entity Mapping**
```mermaid
graph LR
    subgraph "CLI Command"
        CMD["python scripts/run_harness.py"]
    end

    subgraph "Code Entities"
        SPEC["EpisodeSpec"]
        RUN["EpisodeRunner"]
        ENV["ActionableEnv Stack"]
        POL["PolicyAgent"]
    end

    CMD -- "Parses YAML" --> SPEC
    SPEC -- "Instantiates" --> RUN
    RUN -- "Builds" --> ENV
    RUN -- "Initializes" --> POL
    
    ENV -- "Wraps" --> BASE["Base Environment (e.g. AlfworldEnv)"]
    ENV -- "Injects" --> MUT["Rules Harness (_Rules)"]
```
Sources: [envharness/orchestration/runner.py:116-123](), [envharness/orchestration/runner.py:129-144](), [envharness/orchestration/runner.py:171-185]()

### Configuration Schema Overview

All major scripts share a common YAML configuration format. The configuration is divided into functional sections that map directly to the `envharness` subpackages:

| Section | Code Entity | Purpose |
| :--- | :--- | :--- |
| `env` | `EnvSpec` | Defines the base `ActionableEnv` class and reset parameters. |
| `policy` | `PolicySpec` | Configures the `PolicyAgent` (model, action format, history). |
| `agent` | `HarnessAgent` | Configures the Designer (e.g., `LLMHarnessAgent` or `ExploringHarnessAgent`). |
| `objective` | `MutationObjective` | Sets the target Success Rate (SR) and failure discovery goals. |
| `runner` | `SubprocessRunner` | Controls execution isolation and concurrency. |

Sources: [envharness/orchestration/runner.py:84-114](), [README.md:103-109]()

---

# Page: run_harness.py and YAML Configuration

# run_harness.py and YAML Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/orchestration/orchestrator.py](envharness/orchestration/orchestrator.py)
- [envharness/orchestration/runner.py](envharness/orchestration/runner.py)
- [envharness/orchestration/storage.py](envharness/orchestration/storage.py)

</details>



The `run_harness.py` script serves as the primary entry point for executing environment mutation experiments. It coordinates the `Orchestrator` loop, which manages the lifecycle of proposing, evaluating, and refining environment modifications (Rules and Setup) to meet specific objective signals. This process is governed by a comprehensive YAML configuration schema that defines the environment bridge, the agent behaviors, and the execution budget.

## CLI Flags and Execution Modes

The `run_harness.py` script accepts several flags to control the execution environment and configuration loading.

| Flag | Description |
| :--- | :--- |
| `--config` | Path to the YAML configuration file defining the experiment parameters. |
| `--run-name` | Unique identifier for the run. Determines the output directory under `runs/`. |
| `--scripted` | Overrides the LLM client with a `ScriptedClient` for deterministic testing. |
| `--in-process` | Uses `InProcessRunner` instead of `SubprocessRunner`. Useful for debugging but lacks isolation. |
| `--resume` | Attempts to resume a run from the last checkpoint found in the run directory. |

### Data Flow: CLI to Orchestrator

The following diagram illustrates how CLI flags and YAML configurations are ingested to initialize the core system entities.

**Configuration to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language / YAML Space"
        CONFIG["YAML Config File"]
        FLAGS["CLI Flags (--run-name, --in-process)"]
    end

    subgraph "Code Entity Space"
        ORCH["orchestration.orchestrator.Orchestrator"]
        RUNNER["orchestration.runner.SubprocessRunner"]
        H_AGENT["agents.harness_agent.LLMHarnessAgent"]
        P_AGENT["agents.policy.PolicyAgent"]
        STORE["orchestration.storage.TraceStore"]
    end

    CONFIG -->|Parsed by run_harness.py| ORCH
    CONFIG -->|'policy' section| P_AGENT
    CONFIG -->|'agent' section| H_AGENT
    FLAGS -->|'--in-process'| RUNNER
    FLAGS -->|'--run-name'| STORE
```
**Sources:** `envharness/orchestration/orchestrator.py:104-155`(), `envharness/orchestration/runner.py:83-123`()

## YAML Configuration Schema

The configuration is divided into functional sections that map directly to class constructors in the `envharness` package.

### 1. `env` Section
Defines the target benchmark and its initial parameters.
*   **`import_path`**: The python path to the `ActionableEnv` class (e.g., `envharness.bridges.alfworld.bridge:AlfworldEnv`).
*   **`reset_options`**: A dictionary passed to `env.reset()`.

### 2. `policy` Section
Configures the `PolicyAgent` (the agent performing the task).
*   **`client_factory`**: The `LLMClient` implementation (e.g., `envharness.infra.llm:LiteLLMClient`).
*   **`client_kwargs`**: Arguments like `model`, `api_key`, and `max_tokens`.
*   **`action_format`**: One of `function_calling`, `text_complete`, or `thought_action`.

### 3. `agent` Section
Configures the `HarnessAgent` (the "Designer" mutating the environment).
*   **`type`**: The agent class (e.g., `LLMHarnessAgent`).
*   **`prompt_path`**: Path to the system instructions for the designer.

### 4. `objective` and `budget` Sections
*   **`objective`**: Defines the goal (e.g., `DifficultyZone` targets a Success Rate between 0.2 and 0.5).
*   **`budget`**: Controls stopping conditions (e.g., `max_candidates_per_task`).

### 5. `orchestrator` Section
Controls the outer loop parameters.
*   **`n_tasks`**: Number of unique environment instances to process.
*   **`k_per_candidate`**: Number of rollouts per proposed mutation to estimate SR.
*   **`rollout_concurrency`**: Number of parallel subprocesses for K-rollouts.

**Sources:** `envharness/orchestration/orchestrator.py:104-155`(), `envharness/orchestration/runner.py:99-112`()

## Execution Lifecycle

The `Orchestrator` drives the experiment through a structured feedback loop.

**Orchestrator Control Flow**
```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant HA as HarnessAgent
    participant R as EpisodeRunner
    participant S as TraceStore

    O->>R: Run Baseline (K rollouts)
    R-->>O: Return Baseline Traces
    O->>HA: propose(context, baseline)
    HA-->>O: Candidate (rules_code + in_env_actions)
    loop K-Rollout
        O->>R: run_episode(Candidate)
        R-->>O: Trace
    end
    O->>HA: decide(Candidate, K Traces)
    HA-->>O: Decision (ACCEPT / REFINE / REJECT)
    O->>S: add(Trace)
    Note over O,S: Checkpoint saved to disk
```
**Sources:** `envharness/orchestration/orchestrator.py:29-43`(), `envharness/orchestration/runner.py:171-200`()

## Output Structure

All artifacts are stored under `runs/<run-name>/`. The `run_harness.py` script ensures that even if a process is interrupted, the state can be recovered.

### File Manifest
*   **`traces.jsonl`**: The primary output managed by `TraceStore`. Contains every episode's full trajectory, metadata, and success status `[envharness/orchestration/storage.py:29-34]()`.
*   **`orchestrator.jsonl`**: High-level log of the `propose` and `decide` events, including LLM rationales for mutations.
*   **`checkpoints/`**: Contains serialized environment stacks. A `Checkpoint` includes the `env_type`, `env_state`, and the `harnesses` (Rules/Setup) applied `[envharness/orchestration/orchestrator.py:69-100]()`.
*   **`logs/`**: Detailed text logs. If `rollout_concurrency > 1`, logs are suffixed with PIDs to prevent write contention `[envharness/orchestration/orchestrator.py:118-121]()`.

## Implementation Details

### The Runner Mechanism
The `run_harness.py` script utilizes the `EpisodeRunner` to execute trajectories. By default, it uses the `SubprocessRunner`, which spawns a new Python process for every episode. This provides critical isolation:
1.  **Fault Tolerance**: If LLM-generated `rules_code` contains a syntax error or causes a segfault in a bridge (e.g., Docker/Playwright), only the subprocess dies `[envharness/orchestration/runner.py:49-53]()`.
2.  **Resource Cleanup**: The runner ensures `env.close()` is called in a `finally` block, which is vital for bridges managing external resources like Docker containers or browser instances `[envharness/orchestration/runner.py:175-179]()`.

### Building the Environment Stack
Inside the runner, the environment is constructed by wrapping the base `ActionableEnv` with harnesses defined in the `Candidate`:
1.  **Base Env**: Materialized via `import_symbol` from `EnvSpec.import_path` `[envharness/orchestration/runner.py:136-137]()`.
2.  **Setup Harness**: Applied if `in_env_actions` are present, handling initial state mutations `[envharness/orchestration/runner.py:139-140]()`.
3.  **Rules Harness**: Applied if `rules_code` is present. The code is compiled into a class and instantiated `[envharness/orchestration/runner.py:141-142]()`.

**Sources:** `envharness/orchestration/runner.py:129-144`(), `envharness/orchestration/storage.py:44-60`()

---

# Page: induce_pair.py, subset.py, and check_env.py

# 9.2 induce_pair.py, subset.py, and check_env.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/reasoning_bank/bank.py](envharness/reasoning_bank/bank.py)
- [envharness/reasoning_bank/induce.py](envharness/reasoning_bank/induce.py)

</details>



This page covers the secondary pipeline scripts used for environment validation, skill distillation, and dataset management. These tools bridge the gap between raw trajectory generation and the creation of a high-quality **Reasoning Bank**.

## Preflight Check: check_env.py

The `check_env.py` script serves as a diagnostic tool to verify that all dependencies and external services (like Docker or BrowserGym) are correctly configured for the supported benchmarks. It is the first script that should be run when setting up a new environment.

### Implementation Details
The script attempts to instantiate the `ActionableEnv` subclass for each benchmark and performs a minimal "smoke test" (reset and one step).

*   **ALFWorld**: Checks for `alfworld` data and environment variables.
*   **SWE-bench**: Verifies Docker daemon connectivity and the ability to pull/run the `swe-bench` containers.
*   **WebArena**: Validates the BrowserGym installation and connection to the Playwright browser instances.
*   **SpreadsheetBench**: Checks for the LibreOffice Online Judge backend.

`Sources: scripts/check_env.py (entire file)`

---

## Stage 2 Bank Induction: induce_pair.py

The `induce_pair.py` script implements the **Stage 2 Induction Pipeline**. It processes raw trajectory JSONL files (traces) and uses an LLM to distill them into structured `MemoryItem` objects.

### The Paired-Diff Induction Logic
The core innovation in `induce_pair.py` is the ability to perform **paired-difference induction**. When provided with two sets of traces for the same tasks—one set from a "Baseline" (e.g., A0/T0/O0) and one from a "Mutation" (e.g., A+/T+/O+)—it asks the LLM to identify specific skills or knowledge that explain why the Mutation outperformed the Baseline.

### Key Functions and Data Flow

*   **`induce_paired_diff`**: The primary entry point for paired induction. It takes a successful trace from the mutation condition and a failed trace from the baseline for the same task, prompting the LLM to "bridge the gap" [envharness/reasoning_bank/induce.py:228-266]().
*   **`format_trajectory`**: Converts the internal `Trace` step format into a compact string representation for the LLM prompt, including `<think>` and `<action>` blocks if available [envharness/reasoning_bank/induce.py:162-206]().
*   **`parse_memory_items`**: A robust parser that uses both strict regex (`_ITEM_RE`) and a "loose" fallback (`_parse_memory_items_loose`) to handle the various ways LLMs format Markdown headers for "Title", "Description", and "Content" [envharness/reasoning_bank/induce.py:102-159]().

### Natural Language to Code Entity Mapping: Induction

| Natural Language Concept | Code Entity / Symbol |
| :--- | :--- |
| **Skill/Memory Item** | `MemoryItem` [envharness/reasoning_bank/bank.py:45-50]() |
| **Induction Prompt (Success)** | `SUCCESSFUL_SI` [envharness/reasoning_bank/induce.py:40-42]() |
| **Induction Prompt (Failure)** | `FAILED_SI` [envharness/reasoning_bank/induce.py:40-42]() |
| **Induction Prompt (Contrast)** | `PAIRED_DIFF_SI` [envharness/third_party/reasoning_bank/prompts.py]() |
| **Induction Runner** | `induce_memory_items_parallel` [envharness/reasoning_bank/induce.py:320-345]() |

### Induction Pipeline Diagram

```mermaid
graph TD
    subgraph "Input Traces"
        T_BASE["Baseline Traces (JSONL)"]
        T_MUT["Mutation Traces (JSONL)"]
    end

    subgraph "induce_pair.py Logic"
        MATCH["Match Task IDs"]
        DIFF["Identify Outcome Flips (Fail -> Success)"]
        PROMPT["Construct PAIRED_DIFF_SI Prompt"]
    end

    subgraph "LLM Interaction"
        LLM["LLM Client (LiteLLM)"]
        PARSE["parse_memory_items"]
    end

    T_BASE --> MATCH
    T_MUT --> MATCH
    MATCH --> DIFF
    DIFF --> PROMPT
    PROMPT --> LLM
    LLM --> PARSE
    PARSE --> BANK["Final Bank (JSONL)"]

    style BANK stroke-width:4px
```
`Sources: envharness/reasoning_bank/induce.py (entire file), envharness/reasoning_bank/bank.py:44-62`

---

## Stage 3 Size-Matched Subsets: subset.py

Once a Bank is induced, it often contains hundreds of items. To perform controlled experiments (e.g., comparing a bank induced from "Random Mutations" vs. "LLM-Guided Mutations"), the `subset.py` script is used to create size-matched subsets.

### Implementation
The script performs the following:
1.  **Loading**: Uses `Bank.load(path)` to ingest the full induced bank [envharness/reasoning_bank/bank.py:81-102]().
2.  **Filtering**: Can filter items based on provenance (e.g., only items from specific tasks or conditions).
3.  **Sampling**: Randomly samples $N$ items to ensure that evaluation comparisons between different banks are not biased by the total number of items available for retrieval.
4.  **Serialization**: Saves the resulting subset using `Bank.save(path)` [envharness/reasoning_bank/bank.py:73-79]().

`Sources: envharness/reasoning_bank/bank.py:64-102`

---

## Retrieval Mechanics in Bank

The `Bank` class, used by these scripts, implements the retrieval logic that the `PolicyAgent` eventually uses during evaluation.

### Retrieval Modes
The `Bank.retrieve` method supports two primary modes [envharness/reasoning_bank/bank.py:104-122]():
1.  **`cosine`**: Standard top-k similarity based on embeddings.
2.  **`mmr` (Maximal Marginal Relevance)**: A diversity-re-ranking algorithm. It prevents the top-k results from being dominated by near-duplicate items (e.g., multiple items induced from the same trajectory). It uses a `mmr_lambda` parameter to balance relevance vs. diversity [envharness/reasoning_bank/bank.py:136-151]().

### Data Structure: MemoryItem
Each item in the bank consists of:
*   `title`: A short name for the skill.
*   `description`: A "when to use" field used for retrieval.
*   `content`: The actual guidance/hint provided to the agent.
*   `embedding`: The vector representation of the text [envharness/reasoning_bank/bank.py:45-50]().

### Entity Mapping: Bank and Retrieval

```mermaid
graph LR
    subgraph "Storage"
        JSONL["bank.jsonl"]
        MEM_ITEM["MemoryItem Class"]
    end

    subgraph "Retrieval Logic"
        RET["Bank.retrieve()"]
        COS["cosine()"]
        MMR["MMR Diversification"]
    end

    JSONL --> MEM_ITEM
    MEM_ITEM --> RET
    RET --> COS
    RET --> MMR
    COS --> OUT["Top-K Skills"]
    MMR --> OUT
```
`Sources: envharness/reasoning_bank/bank.py:45-151, envharness/reasoning_bank/embed.py`

---

# Page: Experiments

# Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/alfworld/README.md](experiments/alfworld/README.md)
- [experiments/alfworld/corpus.yaml](experiments/alfworld/corpus.yaml)
- [experiments/officeqa/README.md](experiments/officeqa/README.md)
- [experiments/officeqa/corpus.yaml](experiments/officeqa/corpus.yaml)

</details>



The **Experiments** layer of EnvHarness provides the infrastructure and configuration required to reproduce published results across five distinct benchmarks. These experiments demonstrate the framework's ability to discover environment mutations that elicit specific skills, which are then distilled into a **Reasoning Bank** to improve agent performance.

The experiment workflow generally follows a four-stage pipeline:
1.  **Corpus Generation**: The `Orchestrator` uses a `HarnessAgent` to find successful mutations on training tasks, producing a `traces.jsonl` file containing both baseline and mutated trajectories [experiments/alfworld/corpus.yaml:15-25]().
2.  **Skill Induction**: The `induce_pair.py` script distills these trajectories into "Original" and "Ours" skill banks [experiments/alfworld/README.md:92-92]().
3.  **Bank Distillation**: The `subset.py` script creates size-matched subsets of the induced skills to ensure fair comparison [experiments/alfworld/README.md:93-93]().
4.  **Evaluation**: The `reasoning_bank_eval.py` driver evaluates the policy agent on held-out tasks using the distilled banks for RAG-style prompt augmentation [experiments/alfworld/README.md:89-90]().

### Experiment Execution Flow

The following diagram illustrates how the experiment scripts interact with the core `envharness` library components to move from raw benchmark tasks to a final evaluation report.

**Figure 1: Experiment Pipeline Architecture**
```mermaid
graph TD
    subgraph "Stage 1: Corpus Generation"
        A["reproduce.py"] --> B["run_harness.py"]
        B --> C["Orchestrator"]
        C --> D["HarnessAgent"]
        C --> E["PolicyAgent"]
        C --> F["ActionableEnv (Bridge)"]
        F --> G[("traces.jsonl")]
    end

    subgraph "Stage 2 & 3: Distillation"
        G --> H["induce_pair.py"]
        H --> I[("Full Skill Banks")]
        I --> J["subset.py"]
        J --> K[("Size-Matched Banks")]
    end

    subgraph "Stage 4: Evaluation"
        K --> L["reasoning_bank_eval.py"]
        L --> M["PolicyAgent + Bank Retrieval"]
        M --> N[("Final Results (summary.json)")]
    end
```
**Sources:** [experiments/alfworld/README.md:35-51](), [experiments/officeqa/README.md:52-78](), [experiments/alfworld/corpus.yaml:15-25]().

---

### Supported Benchmarks

EnvHarness includes specialized experiment directories for different domains. Each directory contains a `reproduce.py` script that automates the entire pipeline and a `reproduce_smoke.sh` script for rapid verification using a reduced task count [experiments/alfworld/README.md:35-44]().

| Benchmark | Domain | Key Bridge Entity | Mutation Focus |
| :--- | :--- | :--- | :--- |
| **ALFWorld** | Household Sim | `AlfworldEnv` | T-axis (failures) and S0 (Setup) [experiments/alfworld/corpus.yaml:60-81]() |
| **OfficeQA** | Document QA | `OfficeQAEnv` | O-axis (filtering) and R-axis (reward) [experiments/officeqa/corpus.yaml:28-33]() |
| **SWE-bench** | Software Eng | `SwebenchEnv` | Docker-isolated code editing and testing |
| **WebArena** | Web Navigation | `WebArenaEnv` | Browser-based multi-site workflows |
| **SpreadsheetBench** | Data Processing | `SpreadsheetBenchEnv` | Python-based spreadsheet manipulation |

#### ALFWorld Experiments
The ALFWorld experiment focuses on text-based household tasks. It utilizes both the `Rules` harness for transition perturbations and the `Setup` harness to inject `in_env_actions` (e.g., opening containers before the agent starts) to exercise recovery skills [experiments/alfworld/corpus.yaml:15-20]().

For details, see [ALFWorld Experiments](#10.1).

#### Document and Web Experiments
These experiments cover a range of high-complexity tasks:
*   **OfficeQA**: A read-only environment where mutations focus on observation filtering to prevent "shortcut" reasoning [experiments/officeqa/corpus.yaml:28-33]().
*   **SWE-bench**: Uses Docker containers to provide a full filesystem and bash interface for resolving GitHub issues.
*   **WebArena**: Leverages `browsergym` to interact with live web environments.

For details, see [SWE-bench, WebArena, SpreadsheetBench, and OfficeQA Experiments](#10.2).

---

### Configuration and Reproduction

Experiments are driven by YAML configuration files that define the `HarnessAgent` instructions, the `PolicyAgent` parameters, and the `Orchestrator` budget.

**Figure 2: Data Flow from Config to Code**
```mermaid
graph LR
    subgraph "Configuration Space"
        YAML["corpus.yaml"]
        INST["extra_instructions"]
    end

    subgraph "Code Entity Space"
        YAML -- "defines" --> AE["AlfworldEnv"]
        YAML -- "configures" --> HA["LLMHarnessAgent"]
        INST -- "constrains" --> RC["Rules.rules_code"]
        RC -- "injected into" --> EH["EnvHarness"]
    end
    
    AE -- "wrapped by" --> EH
    HA -- "generates" --> RC
```
**Sources:** [experiments/alfworld/corpus.yaml:27-47](), [experiments/officeqa/corpus.yaml:35-47]().

#### Common Knobs (Environment Variables)
The `reproduce.py` scripts support several environment variables to control the scale and cost of the experiments [experiments/alfworld/README.md:63-80]():
*   `MODEL`: The LLM used for all roles (default: `openai/gpt-4.1-mini`).
*   `N_TASKS_TOTAL`: Total number of tasks to process in the corpus stage.
*   `N_SHARDS`: Number of parallel processes for corpus generation.
*   `SKIP_CORPUS`, `SKIP_INDUCE`, `SKIP_EVAL`: Flags to resume the pipeline from a specific stage.

**Sources:** [experiments/alfworld/README.md:1-95](), [experiments/alfworld/corpus.yaml:1-141](), [experiments/officeqa/README.md:1-114](), [experiments/officeqa/corpus.yaml:1-122]().

---

# Page: ALFWorld Experiments

# ALFWorld Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/alfworld/README.md](experiments/alfworld/README.md)
- [experiments/alfworld/corpus.yaml](experiments/alfworld/corpus.yaml)
- [experiments/alfworld/corpus_smoke.yaml](experiments/alfworld/corpus_smoke.yaml)
- [experiments/alfworld/reasoning_bank_eval.py](experiments/alfworld/reasoning_bank_eval.py)
- [experiments/alfworld/reasoning_bank_eval.yaml](experiments/alfworld/reasoning_bank_eval.yaml)
- [experiments/alfworld/reproduce.py](experiments/alfworld/reproduce.py)
- [experiments/alfworld/reproduce_smoke.sh](experiments/alfworld/reproduce_smoke.sh)

</details>



This section covers the experimental pipeline for the ALFWorld benchmark, a text-based household simulation environment. The ALFWorld experiments demonstrate the full EnvHarness lifecycle: targeted failure discovery, skill induction, and Reasoning Bank evaluation.

## Overview and Purpose

The ALFWorld experiment pipeline is designed to improve agent performance by identifying tasks where a policy fails, mutating the environment to exercise specific recovery skills, and distilling those skills into a Reasoning Bank. The pipeline consists of four distinct stages:

1.  **Corpus Generation**: Parallelized discovery of failure-recovery trajectories using the `Orchestrator` and `HarnessAgent`.
2.  **Skill Induction**: Distilling raw traces into `MemoryItem` pairs (Successful vs. Failed) using `scripts/induce_pair.py`.
3.  **Bank Subsetting**: Creating size-matched banks to ensure fair comparison between "Original" (baseline) and "Ours" (mutation-derived) skills.
4.  **Evaluation**: Running a three-way comparison (`nobank`, `orig`, `ours`) across in-distribution and out-of-distribution splits.

Sources: `experiments/alfworld/README.md` [1-61](), `experiments/alfworld/reproduce.py` [29-67]()

---

## Experimental Workflow

The workflow bridges high-level experimental goals with specific code entities through a series of configuration-driven stages.

### Data Flow and Code Entity Mapping

The following diagram maps the conceptual "Natural Language Space" (experiment goals) to the "Code Entity Space" (classes and scripts).

**ALFWorld Experiment Data Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Goal1["Discover Failure Recovery"]
        Goal2["Distill Reasoning Skills"]
        Goal3["Compare Bank Performance"]
    end

    subgraph "Code Entity Space"
        S1["reproduce.py (Stage 1)"]
        S2["induce_pair.py (Stage 2)"]
        S3["subset.py (Stage 3)"]
        S4["reasoning_bank_eval.py (Stage 4)"]
        
        Config1["corpus.yaml"]
        Config2["reasoning_bank_eval.yaml"]
        
        Bridge["AlfworldEnv"]
        Harness["Rules / Setup Harnesses"]
        Bank["ReasoningBank (Bank class)"]
    end

    Goal1 --> S1
    S1 -- "Uses" --> Config1
    S1 -- "Wraps" --> Bridge
    S1 -- "Injects" --> Harness
    
    Goal2 --> S2
    S2 -- "Produces" --> Bank
    
    Goal3 --> S4
    S4 -- "Uses" --> Config2
    S4 -- "Evaluates" --> Bank
```
Sources: `experiments/alfworld/reproduce.py` [29-67](), `experiments/alfworld/corpus.yaml` [15-26](), `experiments/alfworld/reasoning_bank_eval.py` [29-39]()

---

## Stage 1: Corpus Generation (`corpus.yaml`)

Stage 1 uses the `Orchestrator` to drive `AlfworldEnv` through a failure-targeted mutation loop. The goal is to generate a `traces.jsonl` file containing both baseline failures and successful recovery trajectories in mutated environments.

### HarnessAgent Logic
The `LLMHarnessAgent` is configured via `corpus.yaml` to follow a three-phase logic:
*   **Task Selection**: Skips tasks where the policy already has a Success Rate (SR) $\ge 0.8$.
*   **Failure Diagnosis**: Analyzes `baseline_traces` to identify specific failure modes (e.g., navigation loops, forgetting to open containers).
*   **In-Distribution Mutation**: Builds a harness using the `Rules` or `Setup` harnesses that exercises recovery skills without introducing distribution shift.

### Configuration Parameters
| Section | Key | Description |
| :--- | :--- | :--- |
| `env` | `import_path` | `envharness.bridges.alfworld:AlfworldEnv` [experiments/alfworld/corpus.yaml:28]() |
| `agent` | `extra_instructions` | Detailed prompt for failure diagnosis and mutation constraints [experiments/alfworld/corpus.yaml:38-88]() |
| `orchestrator` | `k_per_candidate` | Number of rollouts (5) to evaluate each proposed mutation [experiments/alfworld/corpus.yaml:120]() |
| `orchestrator` | `mutator_baseline_mode` | Set to `full` to provide complete trajectories for diagnosis [experiments/alfworld/corpus.yaml:127]() |

Sources: `experiments/alfworld/corpus.yaml` [27-142]()

---

## Stage 4: Reasoning Bank Evaluation

The final stage evaluates the utility of the induced skills. The script `reasoning_bank_eval.py` compares three conditions:
1.  **nobank**: The agent acts without any retrieved skills.
2.  **orig**: The agent uses skills induced from standard (unmutated) successful trajectories.
3.  **ours**: The agent uses skills induced from the failure-recovery trajectories generated in Stage 1.

### Evaluation Logic
The evaluation uses a specialized prompt template (`SKILLOS_TEMPLATE`) and retrieval logic:
*   **Retrieval**: Uses MMR (Maximal Marginal Relevance) to ensure diversity in retrieved skills, preventing redundant memory items from filling the context window [experiments/alfworld/reasoning_bank_eval.yaml:38-44]().
*   **History Management**: Tracks `admissible_commands` and `action_history` to maintain context within the text-based environment [experiments/alfworld/reasoning_bank_eval.py:104-117]().

**Eval Execution Flow**

```mermaid
sequenceDiagram
    participant Driver as "reasoning_bank_eval.py"
    participant E as "AlfworldEnv"
    participant B as "Bank (ReasoningBank)"
    participant M as "LLM (LiteLLM)"

    Driver->>E: reset(seed, split)
    E-->>Driver: initial_obs (task text)
    Driver->>B: retrieve(task, k=5, mode="mmr")
    B-->>Driver: List[MemoryItem]
    loop Max Steps
        Driver->>M: completion(SKILLOS_TEMPLATE + MemoryItems + History)
        M-->>Driver: <action>command</action>
        Driver->>E: step(Action(name="do", kwargs={"text": command}))
        E-->>Driver: EnvResponse (obs, reward, done)
    end
```
Sources: `experiments/alfworld/reasoning_bank_eval.py` [74-163](), `experiments/alfworld/reasoning_bank_eval.yaml` [27-68]()

---

## Reproduction Scripts

The codebase provides two primary entry points for running these experiments:

### `reproduce.py`
This Python script automates the full four-stage pipeline. It handles parallelization by spawning Stage 1 shards via `subprocess.Popen` with `start_new_session=True`, ensuring each shard survives independently [experiments/alfworld/reproduce.py:38-41](). It also manages API key pooling across shards using `envharness.infra.model.key_pool` [experiments/alfworld/reproduce.py:99]().

### `reproduce_smoke.sh`
A bash wrapper for `reproduce.py` that uses reduced task counts (default 4 tasks) and specific "smoke" configuration files (`corpus_smoke.yaml`, `reasoning_bank_eval_smoke.yaml`) to verify the environment and code integrity quickly [experiments/alfworld/reproduce_smoke.sh:34-46]().

### Key Environment Variables
*   `MODEL`: The LLM to use for all stages (e.g., `openai/gpt-4.1-mini`).
*   `N_SHARDS`: Number of parallel corpus generation processes.
*   `EVAL_START_SEEDS`: Comma-separated seeds (e.g., `0,1000,2000`) for multi-round evaluation.
*   `SKIP_CORPUS`, `SKIP_INDUCE`, `SKIP_SUBSET`: Flags to skip completed stages and resume from checkpoints.

Sources: `experiments/alfworld/reproduce.py` [68-118](), `experiments/alfworld/reproduce_smoke.sh` [1-67]()

---

# Page: SWE-bench, WebArena, SpreadsheetBench, and OfficeQA Experiments

# SWE-bench, WebArena, SpreadsheetBench, and OfficeQA Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/officeqa/README.md](experiments/officeqa/README.md)
- [experiments/officeqa/corpus.yaml](experiments/officeqa/corpus.yaml)
- [experiments/officeqa/corpus_smoke.yaml](experiments/officeqa/corpus_smoke.yaml)
- [experiments/officeqa/data/officeqa_id_split/split_manifest.json](experiments/officeqa/data/officeqa_id_split/split_manifest.json)
- [experiments/officeqa/data/officeqa_id_split/test/items.json](experiments/officeqa/data/officeqa_id_split/test/items.json)
- [experiments/officeqa/data/officeqa_id_split/train/items.json](experiments/officeqa/data/officeqa_id_split/train/items.json)

</details>



This page covers the experimental setup, reproduction scripts, and environment-specific configurations for four major benchmarks supported by EnvHarness: **SWE-bench** (software engineering), **WebArena** (web navigation), **SpreadsheetBench** (data manipulation), and **OfficeQA** (document question answering). It details the multi-stage pipeline—corpus generation, skill induction, and bank evaluation—used to improve agent performance on these complex tasks.

## 1. OfficeQA Experimentation

OfficeQA involves factual document-QA over parsed U.S. Treasury Bulletin tables. Unlike simulation-based environments, OfficeQA is a read-only environment where the agent navigates a document corpus using tools like `grep`, `read`, and `glob` [experiments/officeqa/corpus.yaml:48-51]().

### 1.1 Data Preparation and Environment
OfficeQA requires gated data from Hugging Face (`databricks/officeqa`). Users must manually provide:
1.  **Question/Answer Payload**: `officeqa_full.csv` placed in `experiments/officeqa/data/` [experiments/officeqa/README.md:23-27]().
2.  **Document Corpus**: A directory of `.txt` files specified via `OFFICEQA_DOCS_DIR` [experiments/officeqa/README.md:36-40]().

The repository includes fixed ID splits for reproducibility:
*   **Train**: 50 items [experiments/officeqa/data/officeqa_id_split/train/items.json:1-174]().
*   **Val**: 24 items [experiments/officeqa/README.md:31]().
*   **Test**: 172 items [experiments/officeqa/data/officeqa_id_split/test/items.json:1-196]().

### 1.2 Reproduction Pipeline
The OfficeQA experiment follows a four-stage pipeline managed by `reproduce.py` [experiments/officeqa/README.md:103]():

| Stage | Script/Tool | Description |
| :--- | :--- | :--- |
| **1. Corpus** | `dispatcher.sh corpus` | Generates trajectories using the `Orchestrator`. Uses `Rules` harness to discover missing skills [experiments/officeqa/corpus.yaml:15-33](). |
| **2. Induce** | `induce.py` | Distills trajectories into "orig" (baseline) and "ours" (mutated) skill banks [experiments/officeqa/README.md:108](). |
| **3. Subset** | `subset.py` | Creates size-matched bank subsets for fair evaluation [experiments/officeqa/README.md:96](). |
| **4. Eval** | `reasoning_bank_eval.py` | Evaluates the `PolicyAgent` using the induced banks [experiments/officeqa/README.md:64-66](). |

**Sources:** [experiments/officeqa/README.md:1-114](), [experiments/officeqa/corpus.yaml:1-60](), [experiments/officeqa/data/officeqa_id_split/split_manifest.json:1-27]()

## 2. SWE-bench (Docker-based)

SWE-bench requires a Docker-based infrastructure to resolve GitHub issues. The `SwebenchEnv` bridge manages the lifecycle of these containers.

### 2.1 Implementation Details
*   **Environment**: `SwebenchEnv` inherits from `ActionableEnv`. It handles container creation, code injection, and execution of the `bash` tool.
*   **Grading**: Integration with the official SWE-bench scorer to verify if the agent's patch passes the task-specific test suite.
*   **Mutation Strategy**: The `HarnessAgent` typically proposes `Rules` that provide additional context or restrict the search space to force better navigation of large codebases.

**Sources:** [experiments/officeqa/README.md:114]() (Reference to bridge structure).

## 3. WebArena (Browsergym Stack)

WebArena evaluates agents on their ability to navigate live websites (e.g., OpenStreetMap, GitLab) using a browser interface.

### 3.1 Browsergym Integration
*   **Stack**: Uses `browsergym` and `Playwright`.
*   **Action Format**: Specifically uses `WEBARENA_RB` action format, which involves structured interaction with the browser's DOM [experiments/officeqa/README.md:83]().
*   **Multi-site Support**: The environment requires a complex Docker stack running the target websites locally to ensure deterministic evaluation.

## 4. SpreadsheetBench (LibreOffice OJ)

SpreadsheetBench focuses on Python-based spreadsheet manipulation.

### 4.1 Execution and Grading
*   **Engine**: Relies on a LibreOffice-based "Online Judge" (OJ) for grading.
*   **Bridge**: The bridge translates agent-emitted Python code into spreadsheet operations and validates the resulting file against expected cell values.
*   **Corpus Generation**: Similar to OfficeQA, the `Orchestrator` is used to generate trajectories where the agent must solve data manipulation tasks under various `Rules` constraints.

## 5. Experiment Data Flow

The following diagram illustrates how the experiments transition from the Natural Language Space (Objectives/Rationale) to the Code Entity Space (Bridges/Harnesses).

### Diagram: Experiment Data Flow and Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        OBJ["ObjectiveSignal (DifficultyZone)"]
        RAT["Rationale (HarnessAgent Context)"]
        TASK["Task Description (YAML/JSON)"]
    end

    subgraph "Code Entity Space"
        ORCH["Orchestrator"]
        HA["HarnessAgent (LLMHarnessAgent)"]
        RULES["Rules (_Rules Subclass)"]
        ENV["ActionableEnv (OfficeQAEnv/SwebenchEnv)"]
        BRIDGE["Bridge (envharness.bridges.*)"]
        BANK["Reasoning Bank (MemoryItem)"]
    end

    TASK --> ORCH
    ORCH --> HA
    RAT -.-> HA
    HA -- "emits python code" --> RULES
    RULES -- "wraps" --> ENV
    ENV -- "implemented by" --> BRIDGE
    OBJ -- "guides mutation" --> ORCH
    ORCH -- "collects traces" --> BANK
```
**Sources:** [experiments/officeqa/corpus.yaml:15-102](), [experiments/officeqa/README.md:56-78]()

## 6. Execution Architecture

The experiments utilize a work-stealing dispatcher to parallelize corpus generation and evaluation across multiple workers and API keys.

### Diagram: Dispatcher and Worker Architecture
```mermaid
graph LR
    subgraph "Dispatcher (dispatcher.sh)"
        QUEUE["Work-Stealing Queue"]
        KEY_POOL["API Key Pool (LLMClient)"]
    end

    subgraph "Workers (worker.py)"
        W1["Worker 1"]
        W2["Worker 2"]
        WN["Worker N"]
    end

    subgraph "Environment Stack"
        H_STACK["Harness Stack (Rules/Setup/Link)"]
        BASE_ENV["Base ActionableEnv"]
    end

    QUEUE --> W1
    QUEUE --> W2
    QUEUE --> WN
    KEY_POOL -.-> W1
    W1 --> H_STACK
    H_STACK --> BASE_ENV
```
**Sources:** [experiments/officeqa/README.md:69-72](), [experiments/officeqa/README.md:111]()

## 7. Summary of Experiment Files

| Path | Role |
| :--- | :--- |
| `experiments/<bench>/reproduce.py` | Master script for the full pipeline [experiments/officeqa/README.md:103](). |
| `experiments/<bench>/corpus.yaml` | Configuration for Stage 1 (Orchestrator) [experiments/officeqa/corpus.yaml:1-15](). |
| `experiments/<bench>/prompts.py` | Domain-specific system prompts for Policy and Induction [experiments/officeqa/README.md:107](). |
| `experiments/<bench>/dispatcher.sh` | Parallel execution wrapper for workers [experiments/officeqa/README.md:111](). |
| `experiments/<bench>/data/` | ID splits and manifests for the benchmark [experiments/officeqa/data/officeqa_id_split/split_manifest.json:1-9](). |

**Sources:** [experiments/officeqa/README.md:99-114](), [experiments/officeqa/corpus_smoke.yaml:1-22]()

---

# Page: Reinforcement Learning Integration (rl/)

# Reinforcement Learning Integration (rl/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [envharness/bridges/alfworld/bridge.py](envharness/bridges/alfworld/bridge.py)

</details>



The `rl/` directory provides the integration layer between the EnvHarness mutation framework and Reinforcement Learning (RL) training pipelines, specifically targeting the **GRPO (Group Relative Policy Optimization)** algorithm via the `verl` framework. This integration allows models to be trained not just on static benchmarks, but on the dynamic, reshaped environments produced by the `HarnessAgent`.

The RL subsystem bridges the gap between the high-level "Natural Language Space" of environment mutations (Rules) and the "Code Entity Space" of RL worker nodes and training scripts.

## System Overview: RL Integration Flow

The following diagram illustrates how EnvHarness components are adapted for RL training.

### RL Training Data and Environment Flow
```mermaid
graph TD
    subgraph "Data Preparation"
        A["Mutation Corpus (YAML/JSONL)"] -- "corpus.py" --> B["Rules Corpus"]
    end

    subgraph "verl Training Loop"
        C["run_grpo.sh"] --> D["verl-agent Trainer"]
        D --> E["EnvharnessAlfworldWorker"]
    end

    subgraph "EnvHarness Execution"
        E -- "wraps" --> F["AlfworldEnv"]
        E -- "applies" --> G["Rules Harness"]
        G -- "loads" --> H["_Rules subclass"]
    end

    B -.->|"Loaded by"| E
    H -.->|"Generated from"| B
```
**Sources:** [README.md:50-51](), [envharness/bridges/alfworld/bridge.py:114-115]()

## Key Components

### 1. verl-agent GRPO Adapter
The integration utilizes a patched version of `verl-agent` to support EnvHarness environments. This adapter allows the GRPO trainer to instantiate `EnvharnessAlfworldWorker` nodes, which serve as the bridge between the `verl` rollout process and the `ActionableEnv` interface.

*   **fetch_verl_agent.sh**: A script to retrieve and prepare the external `verl` dependencies.
*   **verl_agent_env_manager.patch**: Modifications to the `verl` environment manager to support the dynamic loading of EnvHarness rules during RL rollouts.
*   **run_grpo.sh**: The primary entry point for starting training, supporting configurations for model selection (`MODEL`) and mutation corpora (`MUTATION_CORPUS`).

For details, see [verl-agent GRPO Adapter](#11.1).

### 2. envharness_rl Package
The `envharness_rl` Python package contains the logic for converting EnvHarness artifacts into RL-ready formats and managing the worker-side environment lifecycle.

| Module | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| `corpus.py` | Converts legacy `MutationLayer` data into the standard `Rules` corpus format. | `convert_corpus_to_rules` |
| `alfworld/envs.py` | Implements the worker environment that the RL trainer interacts with. | `EnvharnessAlfworldWorker` |
| `alfworld/projection.py` | Handles state and action projections between the RL agent and the environment. | `AlfworldProjection` |

For details, see [envharness_rl Package](#11.2).

## Mapping Natural Language to Code Entities

The RL integration translates abstract "Mutations" (described in natural language by the `HarnessAgent`) into executable Python code that constrains or modifies the RL agent's environment.

### Mutation to RL Worker Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL["'Make the kitchen dark'"] 
    end

    subgraph "Logic / Code Space"
        RC["rules_code (Python)"]
        RH["Rules Harness"]
    end

    subgraph "RL Worker Space"
        WORKER["EnvharnessAlfworldWorker"]
        ENV["AlfworldEnv"]
    end

    NL -->|LLMHarnessAgent| RC
    RC -->|load_rules_subclass| RH
    RH -->|Wraps| ENV
    WORKER -->|Manages| RH
```
**Sources:** [README.md:57-60](), [envharness/bridges/alfworld/bridge.py:32-34](), [envharness/bridges/alfworld/bridge.py:90-111]()

## Workflow Summary

1.  **Corpus Conversion**: Existing environment mutations (Candidates) are collected into a corpus using `envharness_rl.corpus`.
2.  **Environment Setup**: The `fetch_verl_agent.sh` script prepares the training environment.
3.  **Training Execution**: `run_grpo.sh` is executed, which launches the `verl` trainer.
4.  **Dynamic Rollouts**: During training, the `EnvharnessAlfworldWorker` selects a mutation from the corpus, compiles the `rules_code` into a `_Rules` class, and wraps the `AlfworldEnv` with a `Rules` harness to challenge the policy.

**Sources:** [README.md:39-44](), [envharness/bridges/alfworld/bridge.py:114-118]()

---

# Page: verl-agent GRPO Adapter

# verl-agent GRPO Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/bridges/alfworld/bridge.py](envharness/bridges/alfworld/bridge.py)
- [experiments/alfworld/README.md](experiments/alfworld/README.md)

</details>



The **verl-agent GRPO Adapter** provides the integration layer between EnvHarness and the [verl](https://github.com/volcengine/verl) framework for Reinforcement Learning. It specifically enables Group Relative Policy Optimization (GRPO) training on mutated ALFWorld environments by bridging the EnvHarness `ActionableEnv` interface with the Ray-based distributed worker architecture used in `verl`.

## Overview and Purpose

The adapter allows researchers to train LLMs using RL on the exact same mutated environments generated during the EnvHarness discovery phase. It consists of a patching mechanism for the `verl-agent` repository, a custom Ray worker class that routes environment steps through the EnvHarness stack, and a set of orchestration scripts to manage the training lifecycle.

### Key Components

*   **`fetch_verl_agent.sh`**: A utility script that clones a specific compatible version of the `verl-agent` repository.
*   **`verl_agent_env_manager.patch`**: A patch applied to the cloned repository that injects the `EnvHarnessAlfworldWorker` into the `verl` environment manager.
*   **`EnvHarnessAlfworldWorker`**: The core bridge class that translates `verl` environment requests into `AlfworldEnv` calls, applying the selected mutation corpus.
*   **`run_grpo.sh`**: The primary entry point for launching GRPO training runs with configurable models and mutation sets.

---

## Data Flow and Implementation

The integration works by intercepting the environment creation logic within the `verl` worker. Instead of instantiating a raw ALFWorld environment, the patched manager instantiates an `EnvHarnessAlfworldWorker`.

### Implementation Architecture

The following diagram illustrates how the `verl` training loop interacts with the EnvHarness bridge:

**verl-agent to EnvHarness Bridge**
```mermaid
graph TD
    subgraph "verl Ray Cluster"
        A["GRPO Trainer"] -- "rollout" --> B["Ray Rollout Worker"]
        B -- "step(action)" --> C["EnvManager (Patched)"]
    end

    subgraph "EnvHarness RL Adapter"
        C -- "route" --> D["EnvHarnessAlfworldWorker"]
        D -- "apply(rules_code)" --> E["RulesHarness"]
        E -- "step" --> F["AlfworldEnv"]
    end

    subgraph "Data Sources"
        G[".jsonl Mutation Corpus"] -- "load" --> D
    end

    F -- "Observation" --> E
    E -- "Modified Obs" --> D
    D -- "Reward/Done" --> C
    C -- "Experience" --> B
```

Sources: `rl/alfworld/envs.py:1-50` (), `rl/run_grpo.sh:1-40` ()

### EnvHarnessAlfworldWorker

The `EnvHarnessAlfworldWorker` is responsible for initializing the environment stack. It uses the `MutationLayer` logic to convert serialized mutation entries (from a JSONL corpus) into active `RulesHarness` instances [rl/alfworld/envs.py:114-115]().

Key behaviors:
1.  **Corpus Loading**: On initialization, it loads a mutation corpus generated by the EnvHarness orchestrator [rl/alfworld/envs.py:120-125]().
2.  **Task Pinning**: It ensures that RL rollouts happen on the specific tasks and seeds associated with the mutations [envharness/bridges/alfworld/bridge.py:44-46]().
3.  **State Mapping**: It maps the `AlfworldEnvState` [envharness/bridges/alfworld/bridge.py:90-112]() into the observation format expected by the `verl` policy.

Sources: `rl/alfworld/envs.py:114-130` (), `envharness/bridges/alfworld/bridge.py:40-66` ()

---

## Configuration and Training Knobs

Training is controlled via `rl/run_grpo.sh`, which exposes several environment variables to configure the RL process.

### run_grpo.sh Knobs

| Variable | Description |
| :--- | :--- |
| `MODE` | The training mode (e.g., `grpo`). |
| `MODEL` | The base model path or identifier to be trained. |
| `MUTATION_CORPUS` | Path to the `.jsonl` file containing the EnvHarness mutation candidates. |
| `N_GPUS` | Number of GPUs to allocate for the Ray cluster. |

### Output Metrics

The adapter exports specific metrics to the training logs to track the effectiveness of the RL agent on mutated tasks:
*   **`reward`**: The environment-provided score (usually 1.0 for success, 0.0 otherwise) [envharness/bridges/alfworld/bridge.py:103-104]().
*   **`step_count`**: Number of steps taken in the environment [envharness/bridges/alfworld/bridge.py:105]().
*   **`repetition_count`**: Tracks if the agent is stuck in a loop, triggering the repetition guard [envharness/bridges/alfworld/bridge.py:107-108]().

Sources: `rl/run_grpo.sh:10-30` (), `envharness/bridges/alfworld/bridge.py:89-112` ()

---

## Setup Workflow

To use the GRPO adapter, the user must follow a specific fetch-and-patch sequence to align the EnvHarness RL package with the `verl-agent` codebase.

**Setup and Patching Sequence**
```mermaid
sequenceDiagram
    participant User
    participant Script as fetch_verl_agent.sh
    participant Git as verl-agent Repo
    participant Patch as verl_agent_env_manager.patch

    User->>Script: Run fetch_verl_agent.sh
    Script->>Git: Clone repository
    Script->>Patch: Apply verl_agent_env_manager.patch
    Patch->>Git: Modify env_manager.py
    Script->>User: Environment Ready
```

1.  **Fetch**: `bash rl/fetch_verl_agent.sh` clones the required dependencies.
2.  **Preflight**: `python scripts/check_env.py alfworld` ensures the underlying ALFWorld data and TextWorld engine are correctly installed [experiments/alfworld/README.md:26-27]().
3.  **Train**: `bash rl/run_grpo.sh` begins the RL loop.

Sources: `experiments/alfworld/README.md:1-27` (), `rl/run_grpo.sh:1-5` ()

---

# Page: envharness_rl Package

# envharness_rl Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/bridges/alfworld/bridge.py](envharness/bridges/alfworld/bridge.py)
- [envharness/harnesses/rules.py](envharness/harnesses/rules.py)

</details>



The `envharness_rl` package provides specialized components for integrating EnvHarness with Reinforcement Learning (RL) frameworks, specifically focusing on the ALFWorld benchmark and the `verl-agent` GRPO adapter. It includes utilities for converting legacy mutation layers into the `Rules` harness format, worker environment definitions for distributed training, and state projection logic.

## Core Components and Data Flow

The package bridges the gap between the EnvHarness mutation stack and RL worker nodes. It handles the serialization of environment states and the projection of complex environment data into formats suitable for RL policies.

### RL Integration Architecture
The following diagram illustrates how `envharness_rl` facilitates the connection between the EnvHarness core and the RL worker environments.

**Diagram: RL Integration Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Designer/Policy)"
        "Rules_Code"["Rules Python Code"]
        "Task_Goal"["Task Goal Text"]
    end

    subgraph "Code Entity Space (envharness_rl)"
        direction TB
        "Corpus_Py"["corpus.py: load_corpus_from_yaml"]
        "Alfworld_Envs"["alfworld/envs.py: EnvharnessAlfworldWorker"]
        "Projection_Py"["alfworld/projection.py: project_observation"]
    end

    subgraph "EnvHarness Core Entities"
        "Rules_Harness"["harnesses/rules.py: Rules"]
        "Alfworld_Env"["bridges/alfworld/bridge.py: AlfworldEnv"]
    end

    "Corpus_Py" -- "injects" --> "Rules_Code"
    "Rules_Code" -- "instantiates" --> "Rules_Harness"
    "Alfworld_Envs" -- "wraps" --> "Rules_Harness"
    "Rules_Harness" -- "wraps" --> "Alfworld_Env"
    "Alfworld_Env" -- "provides state" --> "Projection_Py"
    "Projection_Py" -- "returns" --> "Task_Goal"
```
**Sources:** `envharness/harnesses/rules.py:76-88` (), `envharness/bridges/alfworld/bridge.py:114-140` ()

---

## Legacy Corpus Conversion (`corpus.py`)

The `corpus.py` module handles the conversion of legacy "MutationLayer" definitions into the modern `Rules` harness format. This is primarily used to bootstrap RL training corpora from existing environment configurations.

### Implementation Details
*   **`load_corpus_from_yaml`**: Reads a YAML configuration and converts `MutationLayer` definitions into `Rules` instances.
*   **Transition Logic**: It maps the old axis-based mutations (A/T/O) into the corresponding hook methods: `filter_action`, `modify_transition`, and `filter_observation` [envharness/harnesses/rules.py:93-104]().

---

## ALFWorld Worker Environment (`alfworld/envs.py`)

The `EnvharnessAlfworldWorker` class is the primary entry point for RL frameworks (like `verl`) to interact with a mutated ALFWorld environment.

### Key Features
*   **Distributed Compatibility**: Designed to run within subprocesses or remote workers, managing the lifecycle of the underlying `AlfworldEnv` [envharness/bridges/alfworld/bridge.py:115-120]().
*   **Harness Injection**: Dynamically applies `Rules` and `Setup` harnesses based on the task configuration provided by the RL orchestrator.
*   **State Management**: Bridges the `AlfworldEnvState` [envharness/bridges/alfworld/bridge.py:89-112]() to the observation format expected by the policy.

**Sources:** `envharness/bridges/alfworld/bridge.py:89-140` ()

---

## Observation Projection (`alfworld/projection.py`)

RL policies often require a specific subset of environment data. `projection.py` defines how the rich `AlfworldEnvState` is transformed into a policy-ready observation.

### Projection Logic
The `project_observation` function processes the `Observation` object returned by the `AlfworldEnv` [envharness/bridges/alfworld/bridge.py:158-166]().

| Source Data (`AlfworldEnvState`) | Projected Output | Purpose |
| :--- | :--- | :--- |
| `goal_text` | Prompt Header | Defines the agent's objective. |
| `obs_text` | Main Observation | The visual/textual feedback from the engine. |
| `admissible_commands` | Action Space | Constrains the policy to valid ALFWorld verbs. |
| `inventory` | Status | Tracks items held by the agent. |

**Sources:** `envharness/bridges/alfworld/bridge.py:97-104` (), `envharness/core/types.py:47-52` ()

---

## Step and Reset Lifecycle in RL

The following diagram bridges the RL environment step call to the underlying EnvHarness stack.

**Diagram: Worker Step Execution**
```mermaid
sequenceDiagram
    participant RL as RL Worker (verl)
    participant W as EnvharnessAlfworldWorker
    participant R as Rules Harness
    participant A as AlfworldEnv

    RL->>W: step(action)
    W->>R: step(action)
    Note over R: filter_action(action)
    R->>A: step(filtered_action)
    A-->>R: EnvResponse
    Note over R: modify_transition()
    Note over R: filter_observation()
    R-->>W: Mutated EnvResponse
    W->>W: project_observation()
    W-->>RL: Observation, Reward, Done
```
**Sources:** `envharness/harnesses/rules.py:124-161` (), `envharness/bridges/alfworld/bridge.py:176-192` ()

### Implementation Constraints
*   **Repetition Guard**: The worker respects the `repetition_threshold` defined in the ALFWorld bridge to prevent infinite loops in RL trajectories [envharness/bridges/alfworld/bridge.py:83-86]().
*   **Admissible Commands**: The projection layer ensures that `admissible_commands` are correctly extracted from `Observation.data` and formatted for the policy [envharness/bridges/alfworld/bridge.py:99-99]().

**Sources:** `envharness/harnesses/rules.py:1-163` (), `envharness/bridges/alfworld/bridge.py:1-192` ()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/bridges/toy24/bridge.py](envharness/bridges/toy24/bridge.py)
- [envharness/core/types.py](envharness/core/types.py)
- [envharness/harnesses/rules.py](envharness/harnesses/rules.py)
- [envharness/orchestration/objectives.py](envharness/orchestration/objectives.py)
- [envharness/persistence/checkpoint.py](envharness/persistence/checkpoint.py)

</details>



The EnvHarness test suite is designed to be **GPU-free, Docker-free, and API-key-free**, allowing for rapid local development and continuous integration without external dependencies. It achieves this by leveraging the `Toy24Env` bridge for environment logic and `ScriptedClient` for deterministic agent behavior.

The suite focuses on verifying the core architectural contracts: the A/T/O/S0 mutation axes, the harness stacking mechanism, code-loading safety, and the persistence of environment states.

## Test Organization and Patterns

Tests are organized by functional area, primarily targeting the `envharness/core` and `envharness/harnesses` logic. Most integration tests follow a standard pattern:
1.  Initialize a `Toy24Env` [envharness/bridges/toy24/bridge.py:91-92]().
2.  Wrap it in one or more `EnvHarness` layers (e.g., `Rules`, `Setup`).
3.  Drive the environment using a `ScriptedClient` to verify specific mutation effects.

### Bridge Test Template: Toy24
The `Toy24Env` serves as the reference implementation for all bridge tests. It demonstrates how to implement the `ActionableEnv` interface, including `reset`, `step`, `observe`, and `evaluate` [envharness/bridges/toy24/bridge.py:108-176](). Developers adding new bridges should use the `Toy24Env` test structure as a template to ensure their bridge correctly exposes `Toy24State` [envharness/bridges/toy24/bridge.py:71-87]() for harness hooks to consume.

For details on specific test files and implementation patterns, see **[Test Coverage and Patterns](#12.1)**.

## Core Verification Areas

The test suite validates the following critical subsystems:

| Subsystem | Primary Verification Goal | Key Entities |
| :--- | :--- | :--- |
| **Harness Stacking** | Ensure `EnvHarness` wrappers correctly pass through calls while applying local mutations. | `EnvHarness`, `Rules`, `Setup` |
| **Code Loading** | Verify that LLM-generated Python strings are safely compiled into `_Rules` subclasses. | `code_loader`, `load_rules_subclass` |
| **Persistence** | Guarantee that the `Checkpoint` mechanism can serialize and reconstruct an entire harness stack. | `Checkpoint`, `save_state`, `from_state` |
| **Objectives** | Confirm that `DifficultyZone` and `RedTeam` objectives correctly calculate signals from traces. | `MutationObjective`, `ObjectiveSignal` |

### System Mapping: Testing Infrastructure
The following diagram maps the testing infrastructure components to their corresponding code entities.

**Testing Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Test Runner"]
        B["Mock LLM"]
        C["Reference Environment"]
        D["State Validator"]
    end

    subgraph "Code Entity Space"
        A1["pytest"]
        B1["ScriptedClient"]
        C1["Toy24Env"]
        D1["Checkpoint.from_dict()"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    
    B1 -- "injects actions into" --> C1
    C1 -- "serializes via" --> D1
```
Sources: [envharness/bridges/toy24/bridge.py:91-92](), [envharness/persistence/checkpoint.py:105-105]()

## Running the Suite

The suite is designed to run with standard `pytest`. Because it avoids heavy dependencies like Docker or browser engines, the entire suite typically completes in seconds.

**Execution Command:**
```bash
pytest tests/
```

### Verification Flow
The diagram below illustrates how a typical test case verifies a mutation hook using the `Rules` harness.

**Mutation Hook Verification Flow**
```mermaid
sequenceDiagram
    participant T as Test Case
    participant R as Rules Harness
    participant E as Toy24Env
    
    T->>R: step(Action(name="combine", ...))
    Note over R: Executes filter_action()
    R->>R: filter_action(action, env_state)
    alt Action is Blocked
        R-->>T: EnvResponse(info={"blocked_reason": "..."})
    else Action is Allowed
        R->>E: step(filtered_action)
        E-->>R: EnvResponse(raw_observation, ...)
        Note over R: Executes modify_transition()
        R->>R: filter_observation(obs, post_state)
        R-->>T: EnvResponse(transformed_observation)
    end
```
Sources: [envharness/harnesses/rules.py:93-105](), [envharness/harnesses/rules.py:124-161]()

## Third-Party and Vendored Code
A subset of tests covers the `envharness/third_party/` directory, ensuring that vendored components like `ReasoningBank` prompts and `OfficeQA` evaluators integrate correctly with the core `ActionableEnv` types.

For details on vendored code testing, see **[Third-Party Vendored Code](#12.2)**.

***

**Child Pages:**
- **[Test Coverage and Patterns](#12.1)**: Detailed breakdown of individual test files (Composition, Code Loader, Objectives, etc.).
- **[Third-Party Vendored Code](#12.2)**: Documentation for tests covering ALFWorld configs, ReasoningBank, and SkillOpt evaluators.

---

# Page: Test Coverage and Patterns

# Test Coverage and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/bridges/toy24/bridge.py](envharness/bridges/toy24/bridge.py)
- [envharness/core/code_loader.py](envharness/core/code_loader.py)
- [envharness/harnesses/rules.py](envharness/harnesses/rules.py)
- [envharness/orchestration/budget.py](envharness/orchestration/budget.py)
- [envharness/orchestration/objectives.py](envharness/orchestration/objectives.py)
- [envharness/persistence/checkpoint.py](envharness/persistence/checkpoint.py)

</details>



This section documents the testing infrastructure and validation patterns used across the EnvHarness codebase. The test suite is designed to be lightweight, GPU-free, and dependency-independent by utilizing the `Toy24Env` bridge and `ScriptedClient` for deterministic LLM mocking.

## Overview of Test Infrastructure

The testing strategy focuses on verifying the integrity of the environment-harness stack, the lifecycle of LLM-generated code, and the orchestration logic without requiring external API keys or heavy Docker containers.

### Data Flow in Testing

The following diagram illustrates how tests interact with the core components, specifically how the `ScriptedClient` and `Toy24Env` serve as the foundation for verifying complex orchestration and harness logic.

**Test Interaction Model**
```mermaid
graph TD
    subgraph "Test Execution Space"
        TEST["Test Runner (pytest)"]
        SC["ScriptedClient"]
    end

    subgraph "Code Entity Space"
        ORCH["Orchestrator"]
        RUN["InProcessRunner"]
        TOY["Toy24Env"]
        RULES["Rules Harness"]
        LOAD["code_loader.py"]
    end

    TEST -->|Configures| SC
    TEST -->|Drives| ORCH
    ORCH -->|Calls| RUN
    RUN -->|Wraps| RULES
    RULES -->|Wraps| TOY
    ORCH -->|LLM Calls| SC
    ORCH -->|Compiles Code| LOAD
    LOAD -->|Instantiates| RULES
```
**Sources:** [envharness/core/code_loader.py:68-107](), [envharness/bridges/toy24/bridge.py:91-98](), [envharness/harnesses/rules.py:77-87]()

---

## Core Component Tests

### LLM Code Lifecycle (`test_code_loader.py`)
This test file validates the dynamic compilation and instantiation of LLM-emitted Python code. It ensures that the `code_loader` correctly handles the `_Rules` subclass contract.

*   **Key Functions Tested:** `load_rules_subclass` and `load_rules_instance` [envharness/core/code_loader.py:68-119]().
*   **Patterns:** Verifies that syntax errors in LLM code raise `RulesCodeError` with helpful feedback [envharness/core/code_loader.py:85-89]().
*   **Validation:** Ensures that the emitted class must subclass `Rules` and be named `_Rules` [envharness/core/code_loader.py:98-107]().

### Harness Stacking and Composition (`test_envharness_composition.py`)
Validates the recursive wrapping pattern where an `EnvHarness` wraps an `ActionableEnv` (which might itself be a harness).

*   **Implementation:** Tests the `EnvHarness` constructor and the delegation of `reset`, `step`, and `evaluate` calls through the stack [envharness/core/envharness.py:33-55]().
*   **Data Flow:** Ensures that `get_env_state()` correctly traverses the stack to reach the base environment [envharness/core/envharness.py:82-84]().

### A/T/O Hook Execution (`test_rules_hooks.py`)
Focuses on the `Rules` harness and its three primary transformation axes.

| Axis | Method | Purpose |
| :--- | :--- | :--- |
| **A** | `filter_action` | Transform or reject actions via `Blocked` mechanism [envharness/harnesses/rules.py:93-95](). |
| **T** | `modify_transition` | Modify `EnvResponse` before observation filtering [envharness/harnesses/rules.py:97-100](). |
| **O** | `filter_observation` | Transform the final `Observation` text/data seen by the agent [envharness/harnesses/rules.py:102-104](). |

**Sources:** [envharness/harnesses/rules.py:29-63](), [envharness/harnesses/rules.py:124-161]()

---

## Orchestration and Logic Tests

### Objectives and Budgeting (`test_objectives.py`, `test_budget.py`)
These tests verify the feedback loops that drive environment mutation.

*   **DifficultyZone:** Tests the logic that calculates `ObjectiveSignal.score` based on success rate (SR) drifting from a target band [envharness/orchestration/objectives.py:58-92]().
*   **Failure Axis Weighting:** Validates `_weights_from_failure_axes`, ensuring under-represented failure modes receive higher mutation weights [envharness/orchestration/objectives.py:116-120]().
*   **Budget Policies:** Tests `FixedBudget`, `CappedAdaptive`, and `ObjectiveDriven` implementations to ensure the search loop terminates correctly [envharness/orchestration/budget.py:43-85]().

### Persistence and Round-trip (`test_persistence_roundtrip.py`)
Ensures that the entire state (Environment + Harness Stack) can be serialized and resumed without data loss.

*   **Process:**
    1.  `env.save_state()` captures the base environment [envharness/bridges/toy24/bridge.py:178-179]().
    2.  `Checkpoint.to_dict()` serializes the stack [envharness/persistence/checkpoint.py:90-102]().
    3.  `build_stack()` reconstructs the objects from registry tags [envharness/persistence/checkpoint.py:214-239]().
*   **Validation:** A "strict round-trip" check is performed during `save()`, where the system attempts to load the JSON it just generated to verify integrity [envharness/persistence/checkpoint.py:173-178]().

**Sources:** [envharness/persistence/checkpoint.py:29-51](), [envharness/core/registry.py:33-54]()

---

## Bridge Implementation Patterns

### Toy24 Bridge Template (`test_actionable_env_toy24.py`)
`Toy24Env` serves as the reference implementation for all other bridges. Its tests define the contract for new benchmarks.

**Bridge Implementation Contract**
```mermaid
classDiagram
    class ActionableEnv {
        <<interface>>
        +reset(seed, options) EnvResetResponse
        +step(action) EnvResponse
        +observe() Observation
        +evaluate() EvaluationResult
        +get_env_state() Any
        +save_state() dict
        +from_state(state)
    }
    class Toy24Env {
        +tool_registry list
        +state Toy24State
    }
    ActionableEnv <|-- Toy24Env
```

*   **Tool Registry:** Verifies that tools like `Combine`, `Reset`, and `Stop` are correctly invoked via the `step` method [envharness/bridges/toy24/bridge.py:94](), [envharness/bridges/toy24/bridge.py:130-166]().
*   **State Isolation:** Ensures `Toy24State` is a pure data container (dataclass) safe for harness mutation [envharness/bridges/toy24/bridge.py:70-87]().

**Sources:** [envharness/bridges/toy24/bridge.py:29-51](), [envharness/core/actionable_env.py:32-68]()

---

## Infrastructure Tests

### Runner and Storage (`test_runner_inprocess.py`, `test_storage.py`)
*   **InProcessRunner:** Validates the `run_episode` loop, ensuring that `Step` objects are correctly captured and rewards are aggregated [envharness/orchestration/runner.py:58-96]().
*   **Storage:** Tests the structured logging of `Trace` and `Candidate` objects, ensuring they are JSON-serializable and persist correctly to the `runs/` directory.

### Types and Data Contracts (`test_types.py`)
Validates the Pydantic models that define the communication between components.
*   **Models:** `Action`, `Observation`, `EnvResponse`, `Trace`, `Candidate` [envharness/core/types.py:35-272]().
*   **Patterns:** Verifies validation logic, such as ensuring `reward` is a float and `terminated` is a boolean.

**Sources:** [envharness/core/types.py:35-50](), [envharness/orchestration/runner.py:33-56]()

---

# Page: Third-Party Vendored Code

# Third-Party Vendored Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/third_party/__init__.py](envharness/third_party/__init__.py)
- [envharness/third_party/alfworld/LICENSE](envharness/third_party/alfworld/LICENSE)
- [envharness/third_party/alfworld/base_config.yaml](envharness/third_party/alfworld/base_config.yaml)
- [envharness/third_party/reasoning_bank/prompts.py](envharness/third_party/reasoning_bank/prompts.py)
- [envharness/third_party/reasoning_bank/swebench_prompts.py](envharness/third_party/reasoning_bank/swebench_prompts.py)
- [envharness/third_party/reasoning_bank_agent/agent.py](envharness/third_party/reasoning_bank_agent/agent.py)
- [envharness/third_party/reasoning_bank_agent/dynamic_prompting.py](envharness/third_party/reasoning_bank_agent/dynamic_prompting.py)
- [envharness/third_party/reasoning_bank_agent/utils/chat_api.py](envharness/third_party/reasoning_bank_agent/utils/chat_api.py)
- [envharness/third_party/reasoning_bank_agent/utils/llm_utils.py](envharness/third_party/reasoning_bank_agent/utils/llm_utils.py)
- [envharness/third_party/reasoning_bank_agent/utils/prompt_templates.py](envharness/third_party/reasoning_bank_agent/utils/prompt_templates.py)
- [envharness/third_party/skillopt/officeqa_evaluator.py](envharness/third_party/skillopt/officeqa_evaluator.py)
- [envharness/third_party/trace2skill/prompts.py](envharness/third_party/trace2skill/prompts.py)

</details>



This page documents the `envharness/third_party/` directory, which contains redistributed code, prompts, and configurations from external research projects. These components are integrated into EnvHarness to provide benchmark-specific logic, agent prompting strategies, and evaluation metrics while maintaining their original licenses.

## Overview of Vendored Components

The `envharness/third_party/` tree is structured to allow core modules to pull in prompts and helpers by name rather than duplicating them across the codebase [envharness/third_party/__init__.py:15-21]().

| Component | Origin | License | Purpose |
| :--- | :--- | :--- | :--- |
| **ALFWorld Config** | [ALFWorld](https://github.com/alfworld/alfworld) | MIT | Default environment and logic configuration for household tasks. |
| **ReasoningBank** | [ReasoningBank](https://arxiv.org/abs/2509.25140) | Apache 2.0 | System instructions for Skill Induction (SI) and the "GenericAgent" architecture. |
| **SkillOpt** | [SkillOpt](https://github.com/google-research/google-research/tree/master/skillopt) | Apache 2.0 | Answer normalization and grading for OfficeQA. |
| **Trace2Skill** | [Trace2Skill](https://github.com/Qwen-Applications/Trace2Skill) | Apache 2.0 | Spreadsheet-specific system prompts and skill-injection protocols. |

Sources: [envharness/third_party/__init__.py:1-21](), [envharness/third_party/alfworld/LICENSE:1-21]()

---

## ALFWorld Configuration
The file `envharness/third_party/alfworld/base_config.yaml` provides the baseline settings for the `AlfworldEnv`.

### Key Configuration Sections
*   **Logic**: Defines the PDDL domain (`alfred.pddl`) and grammar (`alfred.twl2`) that govern world dynamics and text feedback [envharness/third_party/alfworld/base_config.yaml:8-10]().
*   **Environment**: Sets the default `expert_timeout_steps` to 150 and enables all six task types (e.g., Pick & Place, Clean & Place) [envharness/third_party/alfworld/base_config.yaml:12-19]().
*   **RL/Dagger**: Provides defaults for action space handling, such as `admissible` (candidates from the engine) or `generation` (seq2seq) [envharness/third_party/alfworld/base_config.yaml:81-85]().

Sources: [envharness/third_party/alfworld/base_config.yaml:1-140]()

---

## ReasoningBank & Agent Logic
EnvHarness vendors the core prompting logic and agent architecture from ReasoningBank to support skill-based learning.

### Skill Induction (SI) Prompts
These prompts are used during the "Stage 2" induction phase to convert raw trajectories into `MemoryItem` objects.
*   `SUCCESSFUL_SI`: Instructs the LLM to extract at most 3 actionable procedures from a successful trajectory [envharness/third_party/reasoning_bank/prompts.py:24-46]().
*   `FAILED_SI`: Focuses on extracting recovery strategies and failure prevention from unsuccessful attempts [envharness/third_party/reasoning_bank/prompts.py:48-70]().
*   `PARALLEL_SI`: Uses self-contrast reasoning across multiple trajectories to identify patterns [envharness/third_party/reasoning_bank/prompts.py:72-99]().

### The GenericAgent
The `GenericAgent` class in `envharness/third_party/reasoning_bank_agent/agent.py` implements the ReasoningBank policy loop.

**Agent Data Flow and Interaction**
```mermaid
graph TD
    subgraph "GenericAgent (Vendored)"
        A["obs_preprocessor"] --> B["get_action"]
        B --> C["MainPrompt Construction"]
        C --> D["fit_tokens (Shrinking)"]
        D --> E["retry (LLM Call)"]
        E --> F["_parse_answer"]
    end

    subgraph "State Tracking"
        G[("obs_history")]
        H[("actions")]
        I[("memories")]
    end

    B -.-> G
    B -.-> H
    B -.-> I
    F --> H
    F --> I
```

*   **Observation Preprocessing**: The `obs_preprocessor` augments raw `browsergym` observations with `dom_txt`, `axtree_txt`, and `pruned_html` [envharness/third_party/reasoning_bank_agent/agent.py:62-85]().
*   **Dynamic Prompting**: The `fit_tokens` function [envharness/third_party/reasoning_bank_agent/agent.py:138-142]() utilizes the `Shrinkable` and `Trunkater` classes to progressively reduce prompt size until it fits within the model's token limit [envharness/third_party/reasoning_bank_agent/dynamic_prompting.py:175-204]().
*   **Memory Injection**: If a `memory_path` is provided, the agent injects the `PER_STEP_GATE` ("discuss gate"), requiring the LLM to explicitly state which skills apply before acting [envharness/third_party/reasoning_bank_agent/agent.py:146-152](), [envharness/third_party/reasoning_bank/prompts.py:105-107]().

Sources: [envharness/third_party/reasoning_bank/prompts.py:24-107](), [envharness/third_party/reasoning_bank_agent/agent.py:48-188](), [envharness/third_party/reasoning_bank_agent/dynamic_prompting.py:57-205](), [envharness/third_party/reasoning_bank_agent/utils/llm_utils.py:62-129]()

---

## OfficeQA Evaluator
Vendored from SkillOpt, this module provides a teacher-free evaluation method for the OfficeQA benchmark.

| Function | Logic | Purpose |
| :--- | :--- | :--- |
| `normalize_answer` | Lowercase, strip punctuation, remove numeric commas and scale words (e.g., "million") [envharness/third_party/skillopt/officeqa_evaluator.py:31-38](). | Standardize strings for comparison. |
| `exact_match` | Returns 1.0 if normalized strings are identical [envharness/third_party/skillopt/officeqa_evaluator.py:41-42](). | Hard success signal. |
| `token_f1` | Calculates F1 score based on overlapping tokens between prediction and gold answer [envharness/third_party/skillopt/officeqa_evaluator.py:45-56](). | Soft reward signal. |

Sources: [envharness/third_party/skillopt/officeqa_evaluator.py:22-65]()

---

## Trace2Skill (SpreadsheetBench)
The `trace2skill/prompts.py` file contains the system instructions and injection protocols for spreadsheet tasks.

**Spreadsheet Skill Injection Architecture**
```mermaid
graph LR
    subgraph "Prompt Construction"
        SYS["AGENT_SYSTEM"]
        GATE["PER_STEP_GATE"]
        BLOCK["SKILL_BLOCK_HEADER"]
    end

    subgraph "Tool Interface"
        RP["run_python(code)"]
        SUB["submit()"]
    end

    SYS --> AGENT["Spreadsheet Agent"]
    BLOCK --> AGENT
    GATE --> AGENT
    AGENT --> RP
    AGENT --> SUB
```

*   **Tooling**: The agent is provided with `run_python` for sandbox execution (using `openpyxl` and `pandas`) and `submit` for final grading [envharness/third_party/trace2skill/prompts.py:39-46]().
*   **Skill Protocols**:
    *   `SKILL_BLOCK_HEADER`: Used for simple skill injection in the prompt [envharness/third_party/trace2skill/prompts.py:61-71]().
    *   `SKILL_DIR_HEADER`: Used for "RAG-on-disk," where the agent is told to use `run_python` to read detailed skill reference files from a specific directory [envharness/third_party/trace2skill/prompts.py:91-109]().

Sources: [envharness/third_party/trace2skill/prompts.py:27-109]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [envharness/agents/harness_agent.py](envharness/agents/harness_agent.py)
- [envharness/core/actionable_env.py](envharness/core/actionable_env.py)
- [envharness/core/types.py](envharness/core/types.py)
- [envharness/harnesses/rules.py](envharness/harnesses/rules.py)
- [envharness/infra/llm.py](envharness/infra/llm.py)
- [envharness/orchestration/orchestrator.py](envharness/orchestration/orchestrator.py)
- [envharness/persistence/checkpoint.py](envharness/persistence/checkpoint.py)
- [envharness/reasoning_bank/bank.py](envharness/reasoning_bank/bank.py)

</details>



This page provides a comprehensive reference for the domain-specific terminology, architectural patterns, and code entities used throughout the EnvHarness framework. It is intended to help onboarding engineers map conceptual descriptions from the research paper to concrete implementation details in the codebase.

## Core Architectural Concepts

The framework is built on a "decorator pattern" for environments, where every component (benchmark or harness) adheres to a single universal interface.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ActionableEnv** | The abstract base class (ABC) defining the universal environment interface. Every benchmark (Bridge) and every mutation layer (Harness) implements this. | `[envharness/core/actionable_env.py:72-171]()` |
| **EnvHarness** | A specialized `ActionableEnv` that wraps another "inner" `ActionableEnv`. This allows for arbitrary stacking of behaviors. | `[envharness/core/envharness.py:34-45]()` |
| **Bridge** | A concrete implementation of `ActionableEnv` that adapts a third-party benchmark (e.g., WebArena, ALFWorld) to the EnvHarness interface. | `[envharness/core/actionable_env.py:31-36]()` |
| **Harness Stack** | The recursive composition of an environment and one or more harnesses (e.g., `Rules(Setup(Bridge))`). | `[envharness/persistence/checkpoint.py:45-48]()` |

### System Mapping: Natural Language to Code Entities

The following diagram maps the high-level system roles to the specific classes and files that implement them.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Designer Agent"]
        B["Task Executor"]
        C["Environment Layer"]
        D["The 'World'"]
    end

    subgraph "Code Entity Space"
        A --> HarnessAgent["class HarnessAgent (agents/harness_agent.py)"]
        B --> PolicyAgent["class PolicyAgent (agents/policy_agent.py)"]
        C --> EnvHarness["class EnvHarness (core/envharness.py)"]
        D --> ActionableEnv["class ActionableEnv (core/actionable_env.py)"]
    end

    HarnessAgent -.->|emits| Candidate["class Candidate (core/types.py)"]
    EnvHarness --|> ActionableEnv
    Candidate -.->|contains| RulesCode["rules_code: str"]
```
Sources: `[envharness/agents/harness_agent.py:93-104]()`, `[envharness/core/envharness.py:34-45]()`, `[envharness/core/actionable_env.py:72-75]()`, `[envharness/core/types.py:137-142]()`.

---

## The A/T/O/S0 Mutation Axes

EnvHarness categorizes environment mutations into four axes, three of which are handled by the `Rules` harness via per-step hooks, and one by the `Setup` harness via initial replay.

| Axis | Name | Description | Hook / Implementation |
| :--- | :--- | :--- | :--- |
| **A** | Action | Intercepting or modifying the agent's intent. | `Rules.filter_action` `[envharness/harnesses/rules.py:93-95]()` |
| **T** | Transition | Modifying the environment's state transition or response. | `Rules.modify_transition` `[envharness/harnesses/rules.py:97-100]()` |
| **O** | Observation | Modifying what the agent perceives (text/data). | `Rules.filter_observation` `[envharness/harnesses/rules.py:102-104]()` |
| **S0** | Setup | Reshaping the initial state before the agent starts. | `Setup` harness replaying `in_env_actions`. `[envharness/harnesses/rules.py:40-44]()` |

### Data Flow: The Step Loop

The diagram below illustrates how a single action from the `PolicyAgent` flows through the `Rules` harness hooks to the underlying `ActionableEnv`.

**The Rules Step Loop**
```mermaid
sequenceDiagram
    participant P as PolicyAgent
    participant R as Rules (EnvHarness)
    participant E as Inner ActionableEnv

    P->>R: step(Action)
    Note over R: filter_action(Action, env_state)
    alt Action is Blocked
        R-->>P: EnvResponse(blocked=True)
    else Action is Allowed
        R->>E: step(FilteredAction)
        E-->>R: RawResponse
        Note over R: modify_transition(Action, RawResponse, post_state)
        Note over R: filter_observation(Observation, post_state)
        R-->>P: TransformedResponse
    end
```
Sources: `[envharness/harnesses/rules.py:124-161]()`, `[envharness/core/types.py:71-99]()`.

---

## Domain Concepts and Terminology

### 1. The Diagnostic Loop
*   **Candidate**: A proposed mutation bundle containing `rules_code` (Python source for a `Rules` subclass) and `in_env_actions` (S0 setup). `[envharness/core/types.py:137-142]()`
*   **K-Rollout**: Running $K$ independent episodes (with different seeds) on the same `Candidate` to obtain a statistically stable Success Rate (SR). `[envharness/orchestration/orchestrator.py:34-36]()`
*   **Baseline**: $K$ unmutated rollouts performed before the `HarnessAgent` proposes a mutation, used to calibrate task difficulty. `[envharness/agents/harness_agent.py:73-84]()`
*   **Failure Analysis**: A structured diagnosis emitted by the `HarnessAgent` (e.g., identifying "lost_localization" on the "O" axis). `[envharness/core/types.py:154-159]()`

### 2. Reasoning Bank and Skill Induction
*   **Reasoning Bank**: A persistent store of `MemoryItem` objects retrieved via cosine similarity to augment agent prompts. `[envharness/reasoning_bank/bank.py:64-66]()`
*   **MemoryItem**: A single unit of knowledge containing a `title`, `description` (when to use), and `content` (the skill itself). `[envharness/reasoning_bank/bank.py:45-50]()`
*   **MMR (Maximal Marginal Relevance)**: A retrieval mode in the `Bank` that balances similarity to the query with diversity among retrieved items to avoid redundancy. `[envharness/reasoning_bank/bank.py:113-119]()`
*   **Skill Induction**: The process of using an LLM to "distill" successful or failed `Trace` data into new `MemoryItem` entries.

### 3. Infrastructure and Persistence
*   **Checkpoint**: A JSON-serializable representation of an entire environment stack state. It includes the `env_type`, `env_state`, and a list of `harnesses` with their respective states. `[envharness/persistence/checkpoint.py:72-86]()`
*   **Trace**: A complete record of an episode, including the `Candidate` used, every `Step` taken, and the final `EvaluationResult`. `[envharness/core/types.py:172-185]()`
*   **LiteLLMClient**: The default `LLMClient` implementation that provides provider-agnostic access to models (OpenAI, Anthropic, Gemini) with built-in exponential backoff for transient errors. `[envharness/infra/llm.py:128-143]()`

---

## Technical Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **ABC** | Abstract Base Class | Used for `ActionableEnv`, `HarnessAgent`, etc. |
| **SR** | Success Rate | The primary metric ($won / K$) used by the Orchestrator. |
| **TPM** | Tokens Per Minute | Rate limiting concept handled by `LiteLLMClient` retries. `[envharness/infra/llm.py:139-142]()` |
| **PID** | Process Identifier | Used in `LoggingLLMClient` to ensure thread/process-safe logging. `[envharness/orchestration/orchestrator.py:119-121]()` |
| **JSONL** | JSON Lines | The format used for `TraceStore` and `Bank` persistence. `[envharness/reasoning_bank/bank.py:31-33]()` |

Sources: `[envharness/core/actionable_env.py:72]()`, `[envharness/orchestration/orchestrator.py:104-145]()`, `[envharness/infra/llm.py:128-143]()`, `[envharness/reasoning_bank/bank.py:31-33]()`.