# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/faq.md](docs/faq.md)
- [docs/index.md](docs/index.md)
- [docs/quickstart.md](docs/quickstart.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This document provides a high-level introduction to **mini-swe-agent**, a minimalist AI agent framework designed for software engineering tasks. It covers the system's purpose, core design principles, and architectural components. For detailed information on specific subsystems, see the architecture overview ([Architecture Overview](#1.1)), design principles ([Key Features and Design Principles](#1.2)), and system components ([System Components](#1.3)).

Sources: [README.md:1-80](), [docs/index.md:1-97]()

## What is mini-swe-agent?

mini-swe-agent is an AI-powered autonomous agent that solves software engineering tasks using only bash commands. The core agent implementation is approximately 100 lines of Python code [src/minisweagent/agents/default.py:33-155](), with supporting components (environment, model, and entry scripts) designed to be similarly lightweight [README.md:25-27]().

**Key Statistics:**
- **Core agent**: ~100 lines [src/minisweagent/agents/default.py:33-155]()
- **Minimal Dependencies**: Focuses on standard libraries and essential integrations like `litellm` [README.md:26-30]().
- **Performance**: Scores >74% on the SWE-bench verified benchmark [README.md:28]().
- **Versatility**: Supports local environments, Docker, Singularity, Bubblewrap, and more [README.md:29]().

**Target Audiences:**

| User Type | Use Case | Benefit |
|-----------|----------|---------|
| **Researchers** | Benchmarking, fine-tuning, RL | No agent scaffold overfitting; transparent linear history [README.md:41-54]() |
| **Developers** | Daily development tasks | Simple, readable, hackable tool [README.md:63-78]() |
| **Engineers** | Production deployment | Trivial sandboxing; stateless execution [README.md:48-50]() |

Sources: [README.md:1-80](), [docs/index.md:1-97](), [src/minisweagent/agents/default.py:33-155]()

## Core Design Philosophy

mini-swe-agent follows three foundational principles that distinguish it from other agent frameworks:

### 1. Bash-Only Tools
The agent executes **only bash commands**—it does not require a tool-calling interface or custom Python-defined tools [README.md:41-43](). This design choice:
- Enables compatibility with any LLM, even those without native tool support [README.md:41-43]().
- Eliminates the need to install specific packages in the target environment [docs/index.md:49]().
- Encourages the LLM to utilize the full power of the shell [docs/index.md:71-74]().

### 2. Linear History
The agent maintains a simple linear message list where every step appends to the history [README.md:45-47]().
- The trajectory **is** the prompt history, making it easy to understand what the model "sees" [docs/index.md:77-78]().
- Simplifies debugging and the creation of fine-tuning datasets [README.md:47]().

### 3. Stateless Execution
Every action is executed independently, typically via `subprocess.run` or equivalent container commands [README.md:48-50]().
- Avoids the flakiness and state management issues of persistent shell sessions [README.md:50]().
- Makes it trivial to swap execution environments (e.g., from `LocalEnvironment` to `DockerEnvironment`) [README.md:48-49]().

Sources: [README.md:41-50](), [docs/index.md:43-54](), [docs/faq.md:102-120]()

## System Architecture

The system is built around three core Protocols defined in `src/minisweagent/__init__.py`. This duck typing approach allows for easy extension and component swapping.

Core Protocols and Code Entities
```mermaid
graph TB
    subgraph "CoreProtocols[src/minisweagent/__init__.py]"
        AGENT_P["Agent Protocol"]
        MODEL_P["Model Protocol"]
        ENV_P["Environment Protocol"]
    end

    subgraph "AgentSpace"
        DEFAULT_A["DefaultAgent<br/>src/minisweagent/agents/default.py"]
        INTERACTIVE_A["InteractiveAgent<br/>src/minisweagent/agents/interactive.py"]
    end

    subgraph "ModelSpace"
        LITELLM_M["LitellmModel<br/>src/minisweagent/models/litellm_model.py"]
        DET_M["DeterministicModel<br/>src/minisweagent/models/test_models.py"]
    end

    subgraph "EnvironmentSpace"
        LOCAL_E["LocalEnvironment<br/>src/minisweagent/environments/local.py"]
        DOCKER_E["DockerEnvironment<br/>src/minisweagent/environments/docker.py"]
    end

    DEFAULT_A -- "uses" --> MODEL_P
    DEFAULT_A -- "uses" --> ENV_P
    
    DEFAULT_A -. "satisfies" .-> AGENT_P
    INTERACTIVE_A -. "satisfies" .-> AGENT_P
    
    LITELLM_M -. "satisfies" .-> MODEL_P
    DET_M -. "satisfies" .-> MODEL_P
    
    LOCAL_E -. "satisfies" .-> ENV_P
    DOCKER_E -. "satisfies" .-> ENV_P
```
Sources: [src/minisweagent/__init__.py:39-73](), [src/minisweagent/agents/default.py:33-34](), [src/minisweagent/models/test_models.py:104-144]()

## Execution Flow

The `DefaultAgent` implements a simple loop that bridges natural language instructions to code execution.

Agent Execution Sequence
```mermaid
sequenceDiagram
    participant U as "User"
    participant A as "DefaultAgent"
    participant M as "LitellmModel"
    participant E as "LocalEnvironment"

    U->>A: "run(task)"
    A->>A: "Initialize messages"
    loop "Execution Loop"
        A->>M: "query(messages)"
        M-->>A: "response"
        A->>A: "add_messages(response)"
        loop "Action Loop"
            A->>E: "execute(action)"
            E-->>A: "observation"
        end
        A->>M: "format_observation_messages()"
        A->>A: "add_messages(observations)"
        A->>A: "save(output_path)"
    end
    A-->>U: "exit_status & submission"
```

**Key Code Pointers:**
- **Initialization**: `DefaultAgent.__init__` [src/minisweagent/agents/default.py:34-43]()
- **Main Loop**: `DefaultAgent.run` [src/minisweagent/agents/default.py:77-97]()
- **Single Step**: `DefaultAgent.step` [src/minisweagent/agents/default.py:99-101]()
- **Action Execution**: `DefaultAgent.execute_actions` [src/minisweagent/agents/default.py:119-122]()

Sources: [src/minisweagent/agents/default.py:77-122](), [src/minisweagent/__init__.py:43-73]()

## Component Overview

mini-swe-agent is highly modular. For more details on each, see the [System Components](#1.3) child page.

### Agent
The `Agent` manages the state (linear history) and the execution loop. 
- **DefaultAgent**: The standard autonomous loop [src/minisweagent/agents/default.py:33-155]().
- **InteractiveAgent**: Adds human-in-the-loop features like command confirmation and slash commands.

### Model
The `Model` handles communication with LLMs and formatting messages.
- **LitellmModel**: Supports hundreds of models via LiteLLM [src/minisweagent/models/litellm_model.py:1-50]().
- **DeterministicModel**: Used for testing with pre-defined outputs [src/minisweagent/models/test_models.py:104-144]().

### Environment
The `Environment` provides a standard `execute` method to run bash commands.
- **LocalEnvironment**: Runs commands directly on the host machine [src/minisweagent/environments/local.py:1-50]().
- **DockerEnvironment**: Runs commands inside a Docker container for isolation.

Sources: [src/minisweagent/__init__.py:39-73](), [src/minisweagent/models/test_models.py:104-144]()

## Next Steps

- **Architecture Overview**: Deep dive into the protocol-based design and minimalism philosophy ([Architecture Overview](#1.1)).
- **Key Features**: Detailed look at stateless execution and linear history ([Key Features and Design Principles](#1.2)).
- **System Components**: Quick reference for all implemented Agents, Models, and Environments ([System Components](#1.3)).
- **Quick Start**: Get the agent running in minutes ([Getting Started](#2)).

Sources: [mkdocs.yml:61-86]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/faq.md](docs/faq.md)
- [docs/index.md](docs/index.md)
- [src/minisweagent/__init__.py](src/minisweagent/__init__.py)
- [src/minisweagent/models/test_models.py](src/minisweagent/models/test_models.py)

</details>



This document explains the high-level architecture of `mini-swe-agent`, focusing on the protocol-based design that enables its "100-line" minimalism while maintaining high performance on benchmarks like SWE-bench and ProgramBench.

## Core Design Philosophy: Minimalism

The architecture is built on three pillars of minimalism designed to maximize stability and debuggability:
1.  **No Tools but Bash**: The agent does not use specialized tool-calling interfaces by default. It interacts primarily through standard bash blocks in text, allowing it to work with any model [README.md:41-43](), [docs/index.md:46-49](), [docs/faq.md:33-34]().
2.  **Linear History**: Every step of the agent (thoughts, actions, and observations) is simply appended to a single list of messages. There is no complex history processing or hidden state [README.md:44-46](), [docs/index.md:50-52](), [docs/faq.md:35]().
3.  **Stateless Execution**: Actions are executed via `subprocess.run` (or equivalent). Every command is independent, avoiding the "flaky shell" problem where long-running sessions become desynchronized or crash [README.md:47-49](), [docs/index.md:53-54](), [docs/faq.md:36-37](), [docs/faq.md:102-120]().

Sources: [README.md:41-50](), [docs/index.md:46-54](), [docs/faq.md:33-37]()

## Three-Component Protocol Architecture

The system is organized into three abstract layers defined by Python `Protocols` in `src/minisweagent/__init__.py`. This allows for "duck typing" where any class implementing the required methods can be swapped in [src/minisweagent/__init__.py:7-9]().

### Protocol Interaction Diagram

```mermaid
graph TB
    subgraph "Protocols [src/minisweagent/__init__.py]"
        AgentProto["Agent Protocol [line 73]<br/>run(task) -> dict"]
        ModelProto["Model Protocol [line 43]<br/>query(messages) -> dict<br/>format_message(...)"]
        EnvProto["Environment Protocol [line 61]<br/>execute(action) -> dict"]
    end
    
    subgraph "Implementations"
        DefaultAgent["DefaultAgent [src/minisweagent/agents/default.py]"]
        LitellmModel["LitellmModel [src/minisweagent/models/litellm_model.py]"]
        LocalEnv["LocalEnvironment [src/minisweagent/environments/local.py]"]
        DockerEnv["DockerEnvironment [src/minisweagent/environments/docker.py]"]
    end

    DefaultAgent -- "calls query()" --> ModelProto
    DefaultAgent -- "calls execute()" --> EnvProto
    
    DefaultAgent -. "implements" .-> AgentProto
    LitellmModel -. "implements" .-> ModelProto
    LocalEnv -. "implements" .-> EnvProto
    DockerEnv -. "implements" .-> EnvProto
```
Sources: [src/minisweagent/__init__.py:39-82](), [README.md:25-30]()

### Component Responsibilities

| Component | Protocol Definition | Key Responsibilities |
| :--- | :--- | :--- |
| **Agent** | `Agent` [src/minisweagent/__init__.py:73-81]() | Manages the control loop, maintains `self.messages`, and handles exceptions. |
| **Model** | `Model` [src/minisweagent/__init__.py:43-59]() | Handles API calls, tracks costs/usage, and formats observations into model-specific message structures. |
| **Environment** | `Environment` [src/minisweagent/__init__.py:61-71]() | Executes bash commands in a specific context (Local, Docker, etc.) and returns output/exit codes. |

Sources: [src/minisweagent/__init__.py:43-81]()

## The DefaultAgent Control Loop

The `DefaultAgent` implements the core logic in approximately 100 lines of code. It follows a cyclic "Query-Execute-Observe" pattern.

### Sequence of Operations

```mermaid
sequenceDiagram
    participant A as "DefaultAgent [src/minisweagent/agents/default.py]"
    participant M as "Model (LitellmModel) [src/minisweagent/models/litellm_model.py]"
    participant E as "Environment (LocalEnv) [src/minisweagent/environments/local.py]"

    Note over A: run(task) starts
    A->>A: get_template_vars()
    A->>A: add_messages(system, user_task)
    
    loop until message['role'] == 'exit'
        A->>A: step()
        A->>M: query(self.messages)
        M-->>A: assistant_message (with bash action)
        A->>A: add_messages(assistant_message)
        
        A->>E: execute(action)
        E-->>A: observation (output/returncode)
        
        A->>M: format_observation_messages(message, outputs)
        M-->>A: observation_messages
        A->>A: add_messages(observation_messages)
    end
    Note over A: save() trajectory
```
Sources: [src/minisweagent/agents/default.py:77-122]()

### Key Methods in `DefaultAgent`
- `run(task)`: The entry point. Initializes history and loops `step()` until a message with `role: "exit"` appears [src/minisweagent/agents/default.py:77-97]().
- `step()`: A single iteration consisting of a `query()` followed by `execute_actions()` [src/minisweagent/agents/default.py:99-101]().
- `query()`: Checks limits (cost/steps), calls `self.model.query()`, updates internal cost tracking, and appends the response to history [src/minisweagent/agents/default.py:103-117]().
- `execute_actions(message)`: Iterates over actions found in the model response, runs them via `self.env.execute()`, and uses the model to format the resulting observations [src/minisweagent/agents/default.py:119-122]().

Sources: [src/minisweagent/agents/default.py:77-122]()

## Data Flow and State Management

### Linear History and Serialization
The state of the agent is entirely contained within `self.messages`. When saving a trajectory, the agent serializes this list along with metadata about the model and environment.

```mermaid
graph LR
    subgraph "Agent State [src/minisweagent/agents/default.py]"
        messages["messages: list[dict]"]
        cost["cost: float"]
        n_calls["n_calls: int"]
    end

    subgraph "Trajectory File (.traj.json)"
        traj["{ <br/>  'trajectory_format': 'mini-swe-agent-1.1', <br/>  'messages': [...], <br/>  'info': { 'exit_status': ..., 'submission': ... } <br/> }"]
    end

    messages -->|serialize| traj
    cost -->|serialize| traj
    n_calls -->|serialize| traj
```
Sources: [src/minisweagent/agents/default.py:124-155]()

### Template System
The agent uses Jinja2 to render prompts. It merges variables from the agent config, environment, and model into a single context for the templates.

- **Source of Variables**: `get_template_vars()` recursively merges dictionaries from `self.config`, `self.env`, and `self.model` [src/minisweagent/agents/default.py:45-53]().
- **Strict Rendering**: Uses `StrictUndefined` to ensure the agent crashes if a required template variable (like `{{ task }}`) is missing, preventing silent prompt corruption [src/minisweagent/agents/default.py:55-56]().

Sources: [src/minisweagent/agents/default.py:45-56]()

## Exception Handling
Control flow transitions (like finishing a task or hitting a limit) are handled via the `InterruptAgentFlow` exception hierarchy.

- **`LimitsExceeded`**: Raised in `query()` if `step_limit` or `cost_limit` is reached [src/minisweagent/agents/default.py:105-112]().
- **Uncaught Exceptions**: Handled by `handle_uncaught_exception()`, which appends a final "exit" message containing the traceback to the history before the agent terminates [src/minisweagent/agents/default.py:63-75]().

Sources: [src/minisweagent/agents/default.py:63-92]()

---

# Page: Key Features and Design Principles

# Key Features and Design Principles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/advanced/control_flow.md](docs/advanced/control_flow.md)
- [docs/advanced/cookbook.md](docs/advanced/cookbook.md)
- [docs/faq.md](docs/faq.md)
- [docs/index.md](docs/index.md)
- [docs/reference/agents/default.md](docs/reference/agents/default.md)
- [docs/usage/python_bindings.md](docs/usage/python_bindings.md)
- [tests/models/test_test_models.py](tests/models/test_test_models.py)

</details>



This document details the core design principles and architectural features that enable `mini-swe-agent` to provide a minimal, highly performant, and robust software engineering agent. The system relies on five foundational principles: bash-only execution, stateless command execution via `subprocess.run`, linear history transparency, trivial sandboxing, and universal model compatibility.

These design decisions minimize internal complexity while maximizing reliability, allowing the agent to achieve strong performance on benchmarks like SWE-bench verified [README.md:28]().

## Core Design Philosophy

`mini-swe-agent` operates on the principle that modern language models are sufficiently capable to manage complex software engineering tasks directly through shell primitives, eliminating the need for elaborate custom tool interfaces or stateful execution layers. The core agent logic is contained within a compact implementation in `DefaultAgent` [src/minisweagent/agents/default.py:38-173]().

### Philosophy to Code Mapping

The following diagram bridges the high-level design principles to the specific Python classes and methods that implement them.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PHILOSOPHY["DesignPhilosophy:\nMinimalPrimitives"]
        BASH["BashOnlyTools"]
        LINEAR["LinearHistory"]
        STATELESS["StatelessExecution"]
        SANDBOX["TrivialSandboxing"]
    end

    subgraph "CodeEntitySpace"
        DefaultAgent["class DefaultAgent"]
        EnvExecute["Environment.execute()"]
        SubprocessRun["subprocess.run()"]
        MessagesList["DefaultAgent.messages: list[dict]"]
        DockerEnv["class DockerEnvironment"]
    end

    PHILOSOPHY --> DefaultAgent
    BASH --> EnvExecute
    STATELESS --> SubprocessRun
    LINEAR --> MessagesList
    SANDBOX --> DockerEnv

    DefaultAgent -->|"manages"| MessagesList
    DefaultAgent -->|"calls"| EnvExecute
    EnvExecute -->|"wraps"| SubprocessRun
```

Sources: [README.md:21-32](), [README.md:41-54](), [src/minisweagent/agents/default.py:38-173]()

---

## Bash-Only Tool Interface

`mini-swe-agent` utilizes bash as its sole tool interface, removing the requirement for complex tool-calling schemas or custom function registries [README.md:42-44](). Actions are extracted from model responses (typically formatted within markdown code blocks) [docs/faq.md:44-45]().

### Action Execution Flow

The sequence below illustrates how `DefaultAgent` coordinates between the model generation step and environment execution.

```mermaid
sequenceDiagram
    participant A as "DefaultAgent"
    participant M as "Model"
    participant E as "Environment"
    
    Note over A: "run() loop starts"
    A->+M: query(self.messages)
    M-->>-A: message (containing bash actions)
    A->>A: add_messages(message)
    loop "for each action in message"
        A->+E: execute(action)
        Note right of E: "Runs bash command"
        E-->>-A: output (Observation)
    end
    A->>M: format_observation_messages(message, outputs)
    M-->>A: observation_messages
    A->>A: add_messages(observation_messages)
```

### Implementation Details

The agent does not require native tool-calling abstractions provided by specific model vendors [README.md:71](). Instead, it prompts the language model to use the shell directly. Within `DefaultAgent.execute_actions`, the agent iterates over commands extracted from the model's message payload and dispatches them to the underlying environment [src/minisweagent/agents/default.py:154-157]().

Sources: [README.md:41-44](), [README.md:71-74](), [src/minisweagent/agents/default.py:154-157](), [docs/faq.md:44-48](), [src/minisweagent/agents/default.py:86-104]()

---

## Stateless Execution with subprocess.run

Every action is executed as an isolated, independent command rather than maintaining a persistent, stateful shell session [README.md:48](). Across local environments, this is implemented via `subprocess.run` [docs/faq.md:114-116]().

### Why No Shell Session?

Persistent shell sessions introduce several failure modes in automated agent workflows:
1. **Termination Heuristics**: Determining when a command has completed without a blocking prompt is difficult and error-prone [docs/faq.md:108-110]().
2. **Session Corruption**: Malformed or destructive commands can terminate the shell process entirely [docs/faq.md:111]().
3. **Interrupt Handling**: Signal propagation during interruptions can corrupt subsequent I/O extraction streams [docs/faq.md:112]().

### Stateless Logic and Model Adaptation

Because each execution is stateless (e.g., via `subprocess.run` in `LocalEnvironment`), commands do not inherit working directory changes or exported environment variables from prior steps unless explicitly chained [docs/faq.md:117-118](). Language models natively adapt to this by stringing commands together (e.g., prefixing with `cd /path/to/project && ...`) [docs/faq.md:118-119]().

Sources: [README.md:48-50](), [README.md:75-76](), [docs/faq.md:102-121](), [src/minisweagent/agents/default.py:156]()

---

## Linear History Transparency

`mini-swe-agent` maintains a strictly linear message history where every execution step appends new message dictionaries to a single list [README.md:45](). There is no divergence between the internal trajectory log and the messages supplied to the language model.

### Implementation in DefaultAgent

History management is centralized in `DefaultAgent.messages` [src/minisweagent/agents/default.py:42]():
*   `add_messages()`: Appends new conversational or execution turns to the history [src/minisweagent/agents/default.py:69-72]().
*   `query()`: Transmits the entire current `self.messages` array to the model [src/minisweagent/agents/default.py:149]().

This transparency simplifies debugging, logging, fine-tuning (FT), and reinforcement learning (RL) workflows [README.md:45-47]().

Sources: [README.md:45-47](), [src/minisweagent/agents/default.py:42](), [src/minisweagent/agents/default.py:69-72](), [src/minisweagent/agents/default.py:149]()

---

## Trivial Sandboxing

The stateless execution model allows sandboxing to be implemented by swapping out environment drivers [README.md:49-50](). Since every command execution is isolated via an `execute()` call, transitioning between execution backends requires only changing the environment class instance.

### Environment Implementation Comparison

| Environment Class | Core Mechanism | Primary Use Case |
|-------------------|----------------|------------------|
| `LocalEnvironment` | `subprocess.run` | Local development and testing [README.md:29]() |
| `DockerEnvironment` | `docker exec` | Standard containerized isolation [README.md:29]() |
| `SingularityEnvironment` | `singularity exec` | High-performance computing (HPC) clusters [README.md:29]() |
| `BubblewrapEnvironment` | `bwrap` | Unprivileged Linux sandboxing [README.md:29]() |

### Sandbox Lifecycle

```mermaid
graph TD
    subgraph "EnvironmentInterface"
        Init["__init__"]
        Exec["execute(command)"]
        Close["teardown / __del__"]
    end

    subgraph "DockerImplementation"
        D_Run["docker run -d"]
        D_Exec["docker exec"]
        D_Stop["docker rm -f"]
    end

    Init --> D_Run
    Exec --> D_Exec
    Close --> D_Stop
```

Sources: [README.md:29](), [README.md:48-50](), [src/minisweagent/agents/default.py:44]()

---

## Universal Model Compatibility

By avoiding custom tool-calling schema requirements and maintaining a linear message structure, `mini-swe-agent` integrates with any model provider supported by `litellm`, `openrouter`, or `portkey` [README.md:30]().

### Action Parsing Strategies

The system supports multiple action parsing mechanisms through its model abstractions:
1. **Text-based Regex**: Extracting commands directly from markdown code blocks in raw text responses [docs/faq.md:45-46]().
2. **Standard Tool Calls**: Leveraging vendor-native function-calling APIs via `LitellmModel` and related classes [tests/models/test_test_models.py:111-126]().
3. **Responses API**: Utilizing specialized response endpoints implemented in testing and production providers [tests/models/test_test_models.py:160-175]().

Sources: [README.md:30](), [docs/index.md:37](), [docs/faq.md:45-46](), [tests/models/test_test_models.py:111-175]()

---

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/environments/swerex_modal.md](docs/reference/environments/swerex_modal.md)
- [docs/reference/index.md](docs/reference/index.md)
- [src/minisweagent/__init__.py](src/minisweagent/__init__.py)
- [src/minisweagent/agents/__init__.py](src/minisweagent/agents/__init__.py)
- [src/minisweagent/environments/README.md](src/minisweagent/environments/README.md)
- [src/minisweagent/environments/__init__.py](src/minisweagent/environments/__init__.py)
- [src/minisweagent/models/test_models.py](src/minisweagent/models/test_models.py)
- [tests/agents/test_init.py](tests/agents/test_init.py)

</details>



This page provides a quick technical reference to the three primary components of `mini-swe-agent`—**Agent**, **Model**, and **Environment**—as defined by their respective protocols in `[src/minisweagent/__init__.py:43-81]()`. It details their responsibilities, implementations, interaction patterns, and data serialization flows.

Sources: `[src/minisweagent/__init__.py:39-82]()`

---

## Component Architecture Overview

The codebase relies on a protocol-based architecture with duck typing via `Protocol` classes defined in `[src/minisweagent/__init__.py:43-81]()`. This design decouples orchestration (`Agent`), intelligence (`Model`), and execution (`Environment`).

```mermaid
graph TD
    subgraph "Agent_Layer"
        DefaultAgent["DefaultAgent<br/>minisweagent/agents/default.py"]
        InteractiveAgent["InteractiveAgent<br/>minisweagent/agents/interactive.py"]
    end
    
    subgraph "Model_Layer"
        LitellmModel["LitellmModel<br/>minisweagent/models/litellm.py"]
        DeterministicModel["DeterministicModel<br/>minisweagent/models/test_models.py"]
    end
    
    subgraph "Environment_Layer"
        LocalEnvironment["LocalEnvironment<br/>minisweagent/environments/local.py"]
        DockerEnvironment["DockerEnvironment<br/>minisweagent/environments/docker.py"]
    end
    
    DefaultAgent -->|"query(messages)"| LitellmModel
    DefaultAgent -->|"execute(action)"| LocalEnvironment
    InteractiveAgent -->|"query(messages)"| DeterministicModel
    InteractiveAgent -->|"execute(action)"| DockerEnvironment
```
**Diagram: Component architecture bridging system roles to concrete class names and file paths.**

| Component Protocol | Interface Definition | Core Responsibility |
| :--- | :--- | :--- |
| `Agent` | `[src/minisweagent/__init__.py:73-81]()` | Orchestrates the `run()` loop, step execution, and trajectory saving. |
| `Model` | `[src/minisweagent/__init__.py:43-59]()` | Interfaces with LLM APIs via `query()`, formats messages and observations. |
| `Environment` | `[src/minisweagent/__init__.py:61-70]()` | Executes actions in a sandboxed or local runtime via `execute()`. |

Sources: `[src/minisweagent/__init__.py:39-82]`, `[src/minisweagent/agents/__init__.py:8-11]`, `[src/minisweagent/environments/__init__.py:8-16]()`

---

## Agent Components

Agents manage the task execution lifecycle. The agent loop invokes `Model.query()` to get actions, parses them, runs them via `Environment.execute()`, and aggregates results.

### Agent Factory and Mapping
The function `get_agent(model, env, config, default_type)` in `[src/minisweagent/agents/__init__.py:25-28]()` instantiates agent implementations based on `_AGENT_MAPPING` `[src/minisweagent/agents/__init__.py:8-11]()`.

```mermaid
graph LR
    get_agent["get_agent()<br/>minisweagent/agents/__init__.py"] --> agent_class["get_agent_class()<br/>minisweagent/agents/__init__.py"]
    agent_class --> DefaultAgent["DefaultAgent<br/>minisweagent/agents/default.py"]
    agent_class --> InteractiveAgent["InteractiveAgent<br/>minisweagent/agents/interactive.py"]
```
**Diagram: Agent resolution flow via `get_agent` and `get_agent_class`.**

| Agent Class | Module Path | Description |
| :--- | :--- | :--- |
| `DefaultAgent` | `[src/minisweagent/agents/default.py]()` | Autonomous execution loop for benchmark and script runs. |
| `InteractiveAgent` | `[src/minisweagent/agents/interactive.py]()` | Human-in-the-loop agent with confirmation prompts and slash commands. |

Sources: `[src/minisweagent/agents/__init__.py:1-28]`, `[src/minisweagent/__init__.py:73-81]()`

---

## Model Components

Models abstract language model providers. They handle provider-specific request structuring, API communication, and response parsing.

### Model Protocol & Test Models
The `Model` protocol requires `query()`, `format_message()`, `format_observation_messages()`, `get_template_vars()`, and `serialize()` `[src/minisweagent/__init__.py:43-59]()`. For testing, `DeterministicModel` and `DeterministicToolcallModel` in `[src/minisweagent/models/test_models.py:104-165]()` replay pre-configured outputs and track costs using `GLOBAL_MODEL_STATS` `[src/minisweagent/models/test_models.py:115]()`.

```mermaid
graph TD
    ModelProtocol["Model Protocol<br/>minisweagent/__init__.py"] --> LitellmModel["LitellmModel<br/>minisweagent/models/litellm.py"]
    ModelProtocol --> OpenRouterModel["OpenRouterModel<br/>minisweagent/models/openrouter.py"]
    ModelProtocol --> DeterministicModel["DeterministicModel<br/>minisweagent/models/test_models.py"]
    ModelProtocol --> DeterministicToolcallModel["DeterministicToolcallModel<br/>minisweagent/models/test_models.py"]
```
**Diagram: Model protocol implementations and module mappings.**

Sources: `[src/minisweagent/__init__.py:43-59]`, `[src/minisweagent/models/test_models.py:104-165]()`

---

## Environment Components

Environments manage command execution contexts. The `Environment` protocol defines `execute()`, `get_template_vars()`, and `serialize()` `[src/minisweagent/__init__.py:61-70]()`.

### Environment Mapping
Environments are dynamically loaded via `get_environment()` using `_ENVIRONMENT_MAPPING` in `[src/minisweagent/environments/__init__.py:8-33]()`. Supported runtimes include `local`, `docker`, `singularity`, `swerex_docker`, `swerex_modal`, `bubblewrap`, and `contree` `[src/minisweagent/environments/__init__.py:8-16]()`.

| Environment Spec | Implementation Path | Execution Mechanism |
| :--- | :--- | :--- |
| `local` | `[src/minisweagent/environments/local.py]()` | `subprocess.run` on host OS |
| `docker` | `[src/minisweagent/environments/docker.py]()` | Docker / Podman container exec |
| `singularity` | `[src/minisweagent/environments/singularity.py]()` | Singularity / Apptainer HPC sandbox |

Sources: `[src/minisweagent/__init__.py:61-70]`, `[src/minisweagent/environments/__init__.py:8-33]()`

---

## Data Flow and Serialization

The trajectory of an execution run is captured across components. When `Agent.save()` is invoked, it aggregates states from all three protocol implementations.

```mermaid
sequenceDiagram
    participant Agent as "Agent.save()<br/>minisweagent/agents/default.py"
    participant Model as "Model.serialize()<br/>minisweagent/models/test_models.py"
    participant Env as "Environment.serialize()<br/>minisweagent/environments/local.py"
    
    Agent->>Agent: "Collect messages and configuration"
    Agent->>Model: "serialize()"
    Model-->>Agent: "Return model config and stats"
    Agent->>Env: "serialize()"
    Env-->>Agent: "Return environment state/config"
    Agent->>Agent: "Write consolidated trajectory dict to JSON"
```
**Diagram: Serialization sequence across agent, model, and environment components.**

### Template Context Integration
Before execution, prompt templates are populated with variables contributed by each component via `get_template_vars()` methods (`[src/minisweagent/__init__.py:56,68]()`).

Sources: `[src/minisweagent/__init__.py:43-82]`, `[src/minisweagent/models/test_models.py:135-144]()`

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/quickstart.md](docs/quickstart.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This page serves as a high-level guide to help users install `mini-swe-agent`, configure their environment, and run their first agentic task. As a parent page, it provides an overview of the initial setup workflow, with detailed instructions available in the child pages.

For comprehensive installation methods, see [Installation](#2.1). For running tasks and interactive walkthroughs, see [Quick Start Guide](#2.2). For API key configuration and setup commands, see [Configuration Setup](#2.3).

---

## 2.1 Installation

`mini-swe-agent` provides multiple installation methods depending on whether you require Python library bindings, environment isolation, or source code access for development. Packages can be installed via standard `pip`, isolated `uv`/`uvx`, `pipx`, or directly from source code repositories.

### Installation Methods Comparison

| Method | Target Use Case | Python Bindings | Environment Isolation | Update Command |
|--------|----------------|-----------------|------------------------|----------------|
| **pip** | Development & Python API usage | Yes (`src/minisweagent`) | Current environment | `pip install -U mini-swe-agent` |
| **uv/uvx** | Quick CLI testing | No | Anonymous virtual environment | Automatic on execution (`uvx`) |
| **pipx** | Persistent CLI usage | No | Isolated virtual environment | `pipx upgrade mini-swe-agent` |
| **Source** | Contributing & customization | Yes (Editable mode) | Editable workspace | `git pull && pip install -e .` |

Sources: [docs/quickstart.md:3-103](), [pyproject.toml:63-83]()

### Installation Strategy to Code Mapping

The following diagram bridges the user installation choices to the corresponding package scripts and entry points defined in `pyproject.toml`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserInstall["User chooses installation method"]
        QuickCLI["Wants quick CLI without local source"]
        DevAPI["Wants python API & editable code"]
    end

    subgraph "CodeEntitySpace"
        PyProject["pyproject.toml"]
        ScriptMini["script: mini = minisweagent.run.mini:app"]
        ScriptExtra["script: mini-extra = minisweagent.run.utilities.mini_extra:main"]
        PackageSrc["package: minisweagent (src/minisweagent)"]
    end

    UserInstall --> QuickCLI
    UserInstall --> DevAPI

    QuickCLI --> PyProject
    DevAPI --> PyProject

    PyProject --> ScriptMini
    PyProject --> ScriptExtra
    PyProject --> PackageSrc
```

Sources: [docs/quickstart.md:3-103](), [pyproject.toml:89-94]()

For step-by-step instructions and optional dependency groups (such as `[dev]` or `[full]`), see [Installation](#2.1).

---

## 2.2 Quick Start Guide

Once installed, running your first task involves executing the `mini` command-line interface and providing a natural language prompt. The agent connects to an LLM provider and an execution environment (`LocalEnvironment` or `DockerEnvironment`) to perform tasks such as bug fixing or script generation.

### Execution Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserPrompt["User supplies task prompt"]
        AgentTask["Agent executes bash steps"]
    end

    subgraph "CodeEntitySpace"
        CLIEntry["minisweagent.run.mini:app"]
        AgentClass["minisweagent.agents.default.DefaultAgent"]
        EnvClass["minisweagent.environments.local.LocalEnvironment"]
        ModelClass["minisweagent.models.litellm.LitellmModel"]
    end

    UserPrompt --> CLIEntry
    CLIEntry --> AgentClass
    AgentClass --> EnvClass
    AgentClass --> ModelClass
    EnvClass --> AgentTask
```

Sources: [docs/quickstart.md:112-134](), [pyproject.toml:89-94]()

For details on running sample prompts, handling interactive confirmation modes, and interpreting agent outputs, see [Quick Start Guide](#2.2).

---

## 2.3 Configuration Setup

`mini-swe-agent` relies on language model API keys and model name configurations. If configuration is missing upon first execution, the interactive setup wizard can be triggered via utility scripts.

### Configuration Workflow

- **Setup Wizard**: Invoked via `mini-extra config setup` to configure default models and keys [docs/quickstart.md:122-125]().
- **Environment Management**: Configuration variables and API keys (such as `ANTHROPIC_API_KEY`) are saved locally via `python-dotenv` into a `.env` file.
- **Model Selection**: Providers must be explicitly prefixed in model names (e.g., `anthropic/claude-opus-4-6-20260205` or `openai/gpt-5.4`) [docs/quickstart.md:128-133]().

For details on configuration keys, YAML overrides, and environment variables, see [Configuration Setup](#2.3).

Sources: [docs/quickstart.md:120-134](), [pyproject.toml:41-43]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/reference/environments/contree.md](docs/reference/environments/contree.md)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [src/minisweagent/environments/extra/contree.py](src/minisweagent/environments/extra/contree.py)
- [tests/environments/extra/test_contree.py](tests/environments/extra/test_contree.py)

</details>



This page explains the different methods for installing `mini-swe-agent`. Choose the method that best fits your use case: isolated CLI-only installation (`uv`/`uvx` or `pipx`), standard installation with Python bindings (`pip`), or development setup (from source).

## System Requirements

`mini-swe-agent` requires:

- **Python 3.10 or later**: Specified in the project metadata [pyproject.toml:11-11]().
- **Bash-compatible shell**: The agent relies on bash for command execution across its environment implementations [src/minisweagent/environments/extra/contree.py:38-39]().
- **Container Runtime (Optional)**: Required for sandboxed execution modes such as Docker, Singularity, or ConTree [src/minisweagent/environments/extra/contree.py:57-58]().

Sources: [pyproject.toml:11-11](), [src/minisweagent/environments/extra/contree.py:38-39](), [src/minisweagent/environments/extra/contree.py:57-58]()

## Installation Method Comparison

The following diagram maps user needs to the appropriate installation workflow and the resulting code entities made available.

```mermaid
graph TB
    Start{{"What is your use case?"}}
    
    CLI_Only{{"CLI only,<br/>no Python imports"}}
    Python_Import{{"Need Python bindings<br/>or library usage"}}
    Developer{{"Contributing or<br/>customizing code"}}
    
    UV["uv/uvx<br/>Anonymous venv<br/>Quick & isolated"]
    PIPX["pipx<br/>Persistent CLI<br/>Isolated install"]
    PIP["pip install<br/>Current environment<br/>CLI + Python API"]
    SOURCE["Clone + pip install -e .<br/>Development setup<br/>Full access"]
    
    Start --> CLI_Only
    Start --> Python_Import
    Start --> Developer
    
    CLI_Only --> UV
    CLI_Only --> PIPX
    Python_Import --> PIP
    Developer --> SOURCE
    
    subgraph "Code Entities"
        mini_cmd["mini (minisweagent.run.mini:app)"]
        extra_cmd["mini-extra (minisweagent.run.utilities.mini_extra:main)"]
        api_pkg["minisweagent package (src/minisweagent/)"]
    end

    UV --> mini_cmd
    UV --> extra_cmd
    PIPX --> mini_cmd
    PIPX --> extra_cmd
    PIP --> mini_cmd
    PIP --> api_pkg
    SOURCE --> mini_cmd
    SOURCE --> api_pkg
    SOURCE --> DevTools["pytest, ruff, pre-commit"]
```

Sources: [pyproject.toml:89-93](), [pyproject.toml:101-103](), [docs/quickstart.md:5-95]()

## Installation Methods

### uv/uvx (Isolated CLI, Anonymous Environment)

Use `uv`/`uvx` to directly run the CLI. This is ideal if you want to use the tool without managing a persistent virtual environment. This method is used for fast, isolated execution [docs/quickstart.md:20-30]().

**Quick run:**
```bash
uvx mini-swe-agent  # Runs the 'mini' command
uvx --from mini-swe-agent mini-extra  # Runs utility commands
```

**Permanent install as a tool:**
```bash
uv tool install mini-swe-agent
```

Sources: [pyproject.toml:7-7](), [docs/quickstart.md:20-39]()

### pipx (Isolated CLI, Persistent)

`pipx` installs the package into an isolated environment while exposing the executable scripts to your `PATH` [docs/quickstart.md:41-45]().

```bash
# Install
pipx install mini-swe-agent

# Use
mini
mini-extra
```

Sources: [pyproject.toml:89-93](), [docs/quickstart.md:46-62]()

### pip (Standard Installation)

Use `pip` to install the package in your active environment. This is required if you intend to use the Python API or integrate `mini-swe-agent` into other scripts [docs/quickstart.md:5-11]().

```bash
pip install mini-swe-agent
```

This makes core dependencies available, including `litellm` (for model interaction), `pydantic` (for configuration validation), and `jinja2` (for templating) [pyproject.toml:33-48]().

Sources: [pyproject.toml:33-48](), [docs/quickstart.md:9-11]()

### From Source (Developer Setup)

For developers wanting to modify the agent or contribute back to the repository [docs/quickstart.md:66-74]().

```bash
git clone https://github.com/SWE-agent/mini-swe-agent.git
cd mini-swe-agent
pip install -e .
```

To install development tools (testing, linting, docs) and all environment providers:
```bash
pip install -e '.[full]'
```

Sources: [pyproject.toml:50-56](), [pyproject.toml:63-78](), [docs/quickstart.md:89-95]()

## Package Entry Points

The `pyproject.toml` defines several entry points that map CLI commands to specific Python functions [pyproject.toml:89-93]().

| Command | Target Function | Purpose |
| :--- | :--- | :--- |
| `mini` | `minisweagent.run.mini:app` | Primary entry point for the agent |
| `mini-swe-agent` | `minisweagent.run.mini:app` | Alias for the primary command |
| `mini-extra` | `minisweagent.run.utilities.mini_extra:main` | Access to configuration, SWE-bench, and inspector |
| `mini-e` | `minisweagent.run.utilities.mini_extra:main` | Shorthand for utility commands |

Sources: [pyproject.toml:89-93]()

## Optional Dependencies

The package supports several optional dependency groups for specialized environments or development tasks [pyproject.toml:50-82]().

| Group | Dependencies | Purpose |
| :--- | :--- | :--- |
| `full` | `dev`, `swe-rex`, `modal`, `contree` | All features and environments |
| `modal` | `modal`, `boto3` | For running in Modal-based environments |
| `dev` | `pytest`, `ruff`, `mkdocs`, etc. | Testing and documentation development |
| `contree` | `contree-sdk>=0.2.0` | For using `ContreeEnvironment` |

To install an extra, use: `pip install "mini-swe-agent[group_name]"`.

Sources: [pyproject.toml:50-82](), [src/minisweagent/environments/extra/contree.py:9-11]()

## Dependency Flow and Environment Logic

The following diagram illustrates how the installation of specific extras enables different `Environment` implementations, specifically highlighting the `ContreeEnvironment` which requires the `contree` extra.

```mermaid
graph LR
    subgraph "Core Installation"
        Base["mini-swe-agent"]
        LocalEnv["LocalEnvironment"]
    end

    subgraph "Extras"
        Full["[full]"]
        ContreeExtra["[contree]"]
        ModalExtra["[modal]"]
    end

    subgraph "Code Entities (Environments)"
        ContreeEnv["ContreeEnvironment<br/>(minisweagent.environments.extra.contree)"]
        DockerEnv["DockerEnvironment"]
        SingularityEnv["SingularityEnvironment"]
    end

    Base --> LocalEnv
    Full --> ContreeExtra
    Full --> ModalExtra
    ContreeExtra --> ContreeEnv
    ContreeExtra -- "requires" --> ContreeSDK["contree-sdk (>=0.2.0)"]
```

Sources: [pyproject.toml:50-82](), [src/minisweagent/environments/extra/contree.py:55-58](), [src/minisweagent/environments/extra/contree.py:9-11]()

## Verification

To verify the installation, you can run the internal test suite if you installed with `[dev]` dependencies [docs/quickstart.md:97-98]():

```bash
pytest -n auto
```

Alternatively, verify the CLI is responsive:
```bash
mini --help
mini-extra --help
```

Sources: [pyproject.toml:63-67](), [docs/quickstart.md:79-81](), [docs/quickstart.md:97-98]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/quickstart.md](docs/quickstart.md)
- [mkdocs.yml](mkdocs.yml)
- [src/minisweagent/run/hello_world.py](src/minisweagent/run/hello_world.py)

</details>



This guide walks you through running `mini` for the first time, completing the setup wizard, selecting a model, and executing your first task using the provided CLI tools and Python bindings.

## First Run Experience

When you run `mini` for the first time, the system checks for existing configuration. If none is found, it automatically launches a setup wizard via `configure_if_first_time()` [src/minisweagent/run/mini.py:68]() to configure your environment and model provider.

### Configuration Wizard Flow

The logic for the first-time setup is primarily handled in the configuration management utilities.

Title: "First-time Configuration and Execution Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User"]
        Task["Task Description"]
    end

    subgraph "Code Entity Space"
        CLI["mini CLI (src/minisweagent/run/mini.py)"]
        Wizard["configure_if_first_time() (src/minisweagent/run/utilities/config.py)"]
        DotEnv["global_config_dir (~/.mini-swe-agent/)"]
        Agent["InteractiveAgent (src/minisweagent/agents/interactive.py)"]
    end

    User -- "Runs" --> CLI
    CLI -- "Check if configured" --> Wizard
    Wizard -- "Prompt for Model/Key" --> User
    Wizard -- "Writes .env" --> DotEnv
    DotEnv -- "Loaded via dotenv" --> Agent
    Task -- "Input to" --> Agent
```

Sources: [src/minisweagent/run/mini.py:68](), [docs/quickstart.md:122-129](), [src/minisweagent/run/utilities/config.py:1-20]()

The setup wizard performs the following:
1. Prompts for a model name (e.g., `anthropic/claude-3-5-sonnet-20241022`).
2. Prompts for the corresponding API key (e.g., `ANTHROPIC_API_KEY`).
3. Writes these values to the global config file.
4. If you miss the wizard, you can manually trigger it with `mini-extra config setup`. [docs/quickstart.md:124]()

Sources: [src/minisweagent/run/mini.py:68](), [docs/quickstart.md:122-129](), [src/minisweagent/run/utilities/config.py:1-20]()

## Available Commands

The package provides two primary entry points for users: `mini` and `mini-extra`. [docs/quickstart.md:13-18]()

| Command | Purpose | Implementation |
| :--- | :--- | :--- |
| `mini` | Main entry point for solving tasks interactively. | [src/minisweagent/run/mini.py:55]() |
| `mini-extra` | Utilities for config, SWE-bench, and inspection. | [src/minisweagent/run/mini_extra.py]() |

### Common CLI Flags for `mini`
- `-t` / `--task`: Provide the task directly via command line. [src/minisweagent/run/mini.py:60]()
- `-m` / `--model`: Override the default model for a single run. [src/minisweagent/run/mini.py:56]()
- `-y` / `--yolo`: Run in "You Only Look Once" mode (no confirmation for actions). [src/minisweagent/run/mini.py:61]()
- `-c` / `--config`: Path to config files or key-value pairs for recursive merging. [src/minisweagent/run/mini.py:63]()
- `-o` / `--output`: Specify the output trajectory file path. [src/minisweagent/run/mini.py:64]()

Sources: [src/minisweagent/run/mini.py:55-66](), [docs/quickstart.md:13-18]()

## Running Your First Task

### 1. Model Setup
Before running a task, ensure your model is configured. We recommend using `anthropic/claude-opus-4-6-20260205` for most tasks. Always include the provider prefix. [docs/quickstart.md:128-134]()

### 2. Execution via CLI
To start an interactive session:
```bash
mini
```
If no task is provided via `-t`, the agent will prompt: `What do you want to do?` using `_multiline_prompt()`. [src/minisweagent/run/mini.py:94-96]() You can then enter a prompt such as:
> "Implement a Sudoku solver in python in the sudoku folder. Make sure the codebase is modular and well tested with pytest." [docs/quickstart.md:115-116]()

Sources: [src/minisweagent/run/mini.py:94-96](), [docs/quickstart.md:115-116](), [docs/quickstart.md:128-134]()

### 3. Execution via Python API
For developers wanting to integrate `mini` into their own scripts, use the `DefaultAgent` or `InteractiveAgent` classes.

**Minimal Example: `hello_world.py`**
The following script demonstrates the basic data flow from a task string to an agent execution using `DefaultAgent`, `LitellmModel`, and `LocalEnvironment`. [src/minisweagent/run/hello_world.py:1-42]()

```python
from minisweagent.agents.default import DefaultAgent
from minisweagent.environments.local import LocalEnvironment
from minisweagent.models.litellm_model import LitellmModel

# 1. Initialize Model
model = LitellmModel(model_name="anthropic/claude-3-5-sonnet-20241022")

# 2. Initialize Environment
env = LocalEnvironment()

# 3. Run Agent
agent = DefaultAgent(model, env)
agent.run("Create a file named hello.txt with content 'Hello World'")
```

Sources: [src/minisweagent/run/hello_world.py:21-38](), [docs/quickstart.md:85-87]()

## Data Flow and Execution Loop

The core of `mini-swe-agent` is a linear history loop where the agent queries a model, parses a bash command, and executes it in a sandboxed environment.

Title: "Task-to-Execution Pipeline"
```mermaid
sequenceDiagram
    participant U as "User"
    participant A as "DefaultAgent (src/minisweagent/agents/default.py)"
    participant M as "LitellmModel (src/minisweagent/models/litellm_model.py)"
    participant E as "LocalEnvironment (src/minisweagent/environments/local.py)"

    U->>A: "Provides Task String (agent.run)"
    A->>A: "Render templates (system/instance)"
    loop "until agent.state == SUBMITTED"
        A->>M: "query(messages)"
        M-->>A: "Markdown response (with bash blocks)"
        A->>A: "parse_action() via regex"
        A->>E: "execute(command)"
        E->>E: "subprocess.run()"
        E-->>A: "Observation (stdout/stderr)"
        A->>A: "Append observation to messages"
    end
    A-->>U: "Final Submission"
```

Sources: [src/minisweagent/run/mini.py:70-105](), [src/minisweagent/utils/serialize.py:20](), [docs/quickstart.md:112-119]()

### Key Implementation Details
- **Configuration Merging**: `mini` uses `recursive_merge` to combine default configs with CLI overrides from `config_spec`. [src/minisweagent/run/mini.py:72-92](), [src/minisweagent/utils/serialize.py:20]()
- **Stateless Commands**: The `LocalEnvironment` uses `subprocess.run` for every command. Because each call is a fresh process, state like `cd` or `export` does not persist between steps unless combined in a single command (e.g., `cd dir && ls`).
- **Linear History**: All interactions are stored in a flat list of messages, which are passed back to the model in every turn to maintain context.
- **Factory Methods**: The system uses `get_model` [src/minisweagent/models/__init__.py](), `get_environment` [src/minisweagent/environments/__init__.py](), and `get_agent` [src/minisweagent/agents/__init__.py]() to instantiate components based on the merged configuration. [src/minisweagent/run/mini.py:99-101]()

Sources: [src/minisweagent/run/mini.py:70-105](), [src/minisweagent/utils/serialize.py:20](), [docs/quickstart.md:112-119]()

## Example Prompts for Testing
To verify your installation and model setup, try these tasks:
1. **Fixing Tests**: "Please run pytest on the current project, discover failing unittests and help me fix them. Always make sure to test the final solution." [docs/quickstart.md:117]()
2. **Documentation**: "Help me document & type my codebase by adding short docstrings and type hints." [docs/quickstart.md:118]()

Sources: [docs/quickstart.md:112-119]()

---

# Page: Configuration Setup

# Configuration Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/usage/config.md](docs/usage/config.md)
- [src/minisweagent/agents/utils/__init__.py](src/minisweagent/agents/utils/__init__.py)
- [src/minisweagent/agents/utils/prompt_user.py](src/minisweagent/agents/utils/prompt_user.py)
- [src/minisweagent/run/utilities/config.py](src/minisweagent/run/utilities/config.py)
- [tests/run/test_extra_config.py](tests/run/test_extra_config.py)

</details>



This page details the technical implementation and usage of the configuration system in `mini-swe-agent`. It covers the global configuration lifecycle, the `mini-extra config` utility, and how API keys and default models are persisted.

---

## Overview

The configuration system manages persistent settings across sessions. It primarily interacts with a global `.env` file located in the user's configuration directory. This system ensures that sensitive information like API keys and preference-based settings like default models are available to the `Agent`, `Model`, and `Environment` components without requiring repetitive CLI arguments.

### Key Components

| Entity | Role | Code Reference |
| :--- | :--- | :--- |
| `global_config_file` | Path to the persistent `.env` storage. | [src/minisweagent/run/utilities/config.py:18-18]() |
| `configure_if_first_time` | Logic to trigger the setup wizard if `MSWEA_CONFIGURED` is missing. | [src/minisweagent/run/utilities/config.py:62-67]() |
| `_reload_config` | Function to refresh `os.environ` from the disk file using `load_dotenv`. | [src/minisweagent/run/utilities/config.py:21-22]() |
| `app` | The `Typer` application defining the `config` CLI subcommands. | [src/minisweagent/run/utilities/config.py:25-30]() |

Sources: [src/minisweagent/run/utilities/config.py:1-30]()

---

## Configuration Data Flow

The following diagram illustrates how the configuration utility interacts with the operating system and the persistent storage to provide settings to the agent.

```mermaid
graph TD
    subgraph "Code Entity Space"
        CONFIG_PY["src/minisweagent/run/utilities/config.py"]
        RELOAD["_reload_config"]
        SET_KEY["set_key"]
        UNSET_KEY["unset_key"]
        GLOBAL_CFG["global_config_file"]
    end

    subgraph "Natural Language Space (Storage)"
        ENV_FILE["envfile"]
        OS_ENV["os.environ"]
    end

    CONFIG_PY -->|"Uses path from"| GLOBAL_CFG
    CONFIG_PY -->|"Writes to"| SET_KEY
    SET_KEY -->|"Persists"| ENV_FILE
    CONFIG_PY -->|"Removes from"| UNSET_KEY
    UNSET_KEY -->|"Deletes"| ENV_FILE
    RELOAD -->|"Loads file into"| OS_ENV
    ENV_FILE -->|"Source for"| RELOAD
    OS_ENV -->|"Read by"| AGENT["AgentAndModelComponents"]
```

Sources: [src/minisweagent/run/utilities/config.py:18-22](), [src/minisweagent/run/utilities/config.py:109-110](), [src/minisweagent/run/utilities/config.py:118-119]()

---

## Setup Wizard (`setup`)

The `setup` command provides an interactive walkthrough for new users. It is designed to be idempotent and can be re-run to update existing settings. It is automatically triggered by `configure_if_first_time` if the `MSWEA_CONFIGURED` environment variable is not set [src/minisweagent/run/utilities/config.py:62-67]().

### Implementation Details
- **Model Selection**: Prompts for a default model name. If the user provides one, it is saved as `MSWEA_MODEL_NAME` [src/minisweagent/run/utilities/config.py:73-78]().
- **API Key Mapping**: Allows users to specify an environment variable name (e.g., `ANTHROPIC_API_KEY`) and its corresponding value [src/minisweagent/run/utilities/config.py:82-87]().
- **Validation**: If a key name is provided without a value, the system warns the user but continues, assuming the key might be set in the shell environment already [src/minisweagent/run/utilities/config.py:88-91]().
- **Persistence**: Upon completion, it sets `MSWEA_CONFIGURED='true'` to prevent the wizard from auto-triggering on subsequent runs [src/minisweagent/run/utilities/config.py:92-92]().

```mermaid
sequenceDiagram
    participant U as "User"
    participant C as "src/minisweagent/run/utilities/config.py"
    participant D as "GlobalConfigFile"

    U->>C: "mini-extra config setup"
    C->>U: "Prompt for MSWEA_MODEL_NAME"
    U->>C: "anthropic/claude-opus-4-6-20260205"
    C->>D: "set_key(MSWEA_MODEL_NAME, ...)"
    
    C->>U: "Prompt for API Key Name"
    U->>C: "ANTHROPIC_API_KEY"
    C->>U: "Prompt for API Key Value"
    U->>C: "sk-..."
    C->>D: "set_key(ANTHROPIC_API_KEY, ...)"
    
    C->>D: "set_key(MSWEA_CONFIGURED, true)"
    Note over C,D: "Calls _reload_config()"
```

Sources: [src/minisweagent/run/utilities/config.py:62-96](), [tests/run/test_extra_config.py:17-36]()

---

## Configuration Management CLI

The `mini-extra config` utility provides granular control over the global configuration via four primary subcommands.

### Command Reference

| Command | Function Name | Description |
| :--- | :--- | :--- |
| `setup` | `setup()` | Runs the full interactive initialization wizard. |
| `set` | `set(key, value)` | Sets a specific key-value pair. Prompts if arguments are missing. |
| `unset` | `unset(key)` | Removes a key from the `.env` file using `unset_key`. |
| `edit` | `edit()` | Opens the `.env` file in the system editor (defined by `$EDITOR` or `nano`). |

### Key Functions

#### `set` and `unset`
These functions wrap `python-dotenv` utilities (`set_key`, `unset_key`) to modify the file on disk. After every modification, `_reload_config()` is called to ensure the current process environment reflects the changes.
- **Source:** [src/minisweagent/run/utilities/config.py:100-120]()
- **Test Reference:** [tests/run/test_extra_config.py:117-173]()

#### `edit`
The `edit` function uses `subprocess.run` to launch a text editor [src/minisweagent/run/utilities/config.py:126-126](). This allows for manual batch updates or cleaning up the configuration file. It defaults to `nano` if the `EDITOR` environment variable is not set [src/minisweagent/run/utilities/config.py:125-125]().
- **Source:** [src/minisweagent/run/utilities/config.py:123-127]()

Sources: [src/minisweagent/run/utilities/config.py:100-127](), [tests/run/test_extra_config.py:117-173]()

---

## Configuration Precedence and Variables

Settings are resolved in the following order (highest priority first):
1. **Explicit CLI Arguments**: e.g., `mini --model <name>`
2. **Environment Variables**: Variables exported in the current shell (e.g., `export OPENAI_API_KEY=sk-...`).
3. **Global Config File**: Values stored in the `.env` file managed by `config.py`.

### Common Configuration Keys

| Variable | Usage |
| :--- | :--- |
| `MSWEA_MODEL_NAME` | The default model identifier (e.g., `anthropic/claude-opus-4-6-20260205`). |
| `MSWEA_CONFIGURED` | Boolean flag indicating setup completion. |
| `ANTHROPIC_API_KEY` | Credential for Anthropic models. |
| `OPENAI_API_KEY` | Credential for OpenAI models. |
| `GEMINI_API_KEY` | Credential for Google Gemini models. |

Sources: [src/minisweagent/run/utilities/config.py:42-44](), [src/minisweagent/run/utilities/config.py:78-92]()

---

## Interactive History

For interactive agent modes, the system maintains a command history separate from the configuration file. This is managed using `prompt_toolkit` to provide features like history searching (`Ctrl+R`) and multiline input.

- **History File**: `{global_config_dir}/interactive_history.txt` [src/minisweagent/agents/utils/prompt_user.py:7-7]()
- **Entity**: `FileHistory` object used by `PromptSession` [src/minisweagent/agents/utils/prompt_user.py:8-9]().
- **Toolbar**: Provides UI hints for submitting messages (`Esc, then Enter`) [src/minisweagent/agents/utils/prompt_user.py:15-19]().

Sources: [src/minisweagent/agents/utils/prompt_user.py:5-20]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/run/mini.py](src/minisweagent/run/mini.py)
- [tests/run/test_cli_integration.py](tests/run/test_cli_integration.py)
- [tests/run/test_local.py](tests/run/test_local.py)
- [tests/run/test_run_hello_world.py](tests/run/test_run_hello_world.py)
- [tests/test_data/update_outputs_local.py](tests/test_data/update_outputs_local.py)

</details>



The Command Line Interface (CLI) provides the primary entry point for interacting with `mini-swe-agent`. The system exposes two main executables: `mini` for running the agent interactively in a local environment, and `mini-extra` for administrative tasks, configuration management, batch evaluations, and trajectory inspection.

For details on individual sub-topics, see the child pages:
- [mini Command](#3.1)
- [mini-extra Utilities](#3.2)
- [Interactive Modes](#3.3)

---

## CLI Overview and Architecture

The CLI is built using `typer` and `rich` to provide an interactive and responsive terminal experience [src/minisweagent/run/mini.py:10-12](). The entry point script `src/minisweagent/run/mini.py` handles argument parsing, configuration loading, and component instantiation.

```mermaid
graph TB
    subgraph "Natural Language Space"
        CLI_USER["User CLI Invocation"]
        TASK_INPUT["Task Description"]
    end

    subgraph "Code Entity Space"
        MAIN_FUNC["minisweagent.run.mini:main()"]
        CONFIG_MERGE["minisweagent.utils.serialize:recursive_merge()"]
        MODEL_FACTORY["minisweagent.models:get_model()"]
        ENV_FACTORY["minisweagent.environments:get_environment()"]
        AGENT_FACTORY["minisweagent.agents:get_agent()"]
    end

    CLI_USER -->|"invokes"| MAIN_FUNC
    TASK_INPUT -->|"parsed via"| MAIN_FUNC
    MAIN_FUNC -->|"merges config"| CONFIG_MERGE
    CONFIG_MERGE -->|"instantiates"| MODEL_FACTORY
    CONFIG_MERGE -->|"instantiates"| ENV_FACTORY
    CONFIG_MERGE -->|"instantiates"| AGENT_FACTORY
```

Sources: [src/minisweagent/run/mini.py:54-105](), [src/minisweagent/utils/serialize.py:20]()

---

## 3.1 mini Command

The `mini` command is the main execution engine of `mini-swe-agent`. It parses command-line arguments, merges configuration files and overrides using `recursive_merge` [src/minisweagent/run/mini.py:92](), acquires the task statement (either via `--task` or an interactive prompt) [src/minisweagent/run/mini.py:60](), [src/minisweagent/run/mini.py:94-97](), and initializes the agent run loop [src/minisweagent/run/mini.py:102]().

For comprehensive documentation on options (`--model`, `--task`, `--yolo`, `--config`, `--output`, etc.), configuration merging rules, and usage examples, see [mini Command](#3.1).

Sources: [src/minisweagent/run/mini.py:54-106]()

---

## 3.2 mini-extra Utilities

The `mini-extra` utility suite provides subcommands for workflows outside of standard single-instance execution. This includes global configuration management, batch execution on benchmarks like SWE-bench and ProgramBench, single-instance debugging, and trajectory inspection.

```mermaid
graph TB
    subgraph "Natural Language Space"
        EXTRA_USER["mini-extra CLI"]
    end

    subgraph "Code Entity Space"
        EXTRA_MAIN["minisweagent.run.utilities.mini_extra:main()"]
        CFG_CMD["Config Subcommand"]
        SW_CMD["SWE-bench Batch Evaluation"]
        PB_CMD["ProgramBench Integration"]
        INS_CMD["Trajectory Inspector"]
    end

    EXTRA_USER -->|"dispatches"| EXTRA_MAIN
    EXTRA_MAIN --> CFG_CMD
    EXTRA_MAIN --> SW_CMD
    EXTRA_MAIN --> PB_CMD
    EXTRA_MAIN --> INS_CMD
```

For detailed documentation on each utility subcommand (`config`, `swebench`, `swebench-single`, `programbench`, `inspector`), see [mini-extra Utilities](#3.2).

Sources: [src/minisweagent/run/utilities/mini_extra.py]()

---

## 3.3 Interactive Modes

When running `mini`, the agent operates within configurable execution modes that govern how actions are validated and executed. Users can dynamically switch between confirmation modes, fully autonomous YOLO modes, and human-in-the-loop control using built-in slash commands.

For details on confirm/yolo/human modes, available slash commands, and mode-switching behavior, see [Interactive Modes](#3.3).

Sources: [src/minisweagent/run/mini.py:61](), [src/minisweagent/run/mini.py:79]()

---

# Page: mini Command

# mini Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing.md](docs/contributing.md)
- [docs/usage/mini.md](docs/usage/mini.md)
- [src/minisweagent/run/mini.py](src/minisweagent/run/mini.py)
- [tests/run/test_cli_integration.py](tests/run/test_cli_integration.py)
- [tests/run/test_local.py](tests/run/test_local.py)
- [tests/run/test_run_hello_world.py](tests/run/test_run_hello_world.py)
- [tests/test_data/update_outputs_local.py](tests/test_data/update_outputs_local.py)

</details>



The `mini` command is the primary entry point for running mini-SWE-agent in your local environment. It orchestrates the creation of a Model, Environment, and Agent, merges configuration from multiple sources, and executes the agent run loop.

For information about the `mini-extra` utilities, see [mini-extra Utilities](#3.2). For details about interactive modes (confirm, yolo, human), see [Interactive Modes](#3.3).

## Purpose and Scope

The `mini` command provides a command-line interface to run mini-SWE-agent on a specified task. It handles:

- Configuration loading and merging from multiple sources.
- Model, environment, and agent instantiation via factory functions.
- Task specification (via CLI or interactive prompt).
- Trajectory output to file.
- First-time setup initialization via `configure_if_first_time()`.

The command is implemented in [src/minisweagent/run/mini.py:54-106]() and exposed through the `mini` executable.

Sources: [src/minisweagent/run/mini.py:1-109](), [docs/usage/mini.md:1-13]()

## Command Syntax

```bash
mini [OPTIONS]
```

The command accepts options that override configuration values. All options are optional; if critical values are missing, the command will prompt for them or use defaults.

Sources: [src/minisweagent/run/mini.py:54-66]()

## CLI Options

The following table lists all CLI options accepted by the `mini` command:

| Option | Short | Type | Default | Description | Panel |
|--------|-------|------|---------|-------------|-------|
| `--model` | `-m` | `str` | None | Model to use (e.g., `gpt-4o`) | Basic |
| `--task` | `-t` | `str` | None | Task/problem statement to execute | Basic |
| `--yolo` | `-y` | `bool` | `False` | Run without confirmation (sets `agent.mode=yolo`) | Basic |
| `--cost-limit` | `-l` | `float` | None | Cost limit in USD; set to 0 to disable | Basic |
| `--config` | `-c` | `list[str]` | `["mini.yaml"]` | Config files or key-value overrides | Basic |
| `--output` | `-o` | `Path` | `last_mini_run.traj.json` | Output trajectory file path | Basic |
| `--model-class` | | `str` | None | Model class (e.g., `litellm`) | Advanced |
| `--agent-class` | | `str` | None | Agent class (e.g., `interactive`) | Advanced |
| `--environment-class` | | `str` | None | Environment class (e.g., `local`) | Advanced |
| `--exit-immediately` | | `bool` | `False` | Exit immediately on completion without prompting | Advanced |

**Important**: If `--config` is specified, the default config file (`mini.yaml`) is **not** automatically included. You must explicitly include it: `-c mini.yaml -c model.model_kwargs.temperature=0`. [src/minisweagent/run/mini.py:33-47]()

Sources: [src/minisweagent/run/mini.py:54-66](), [docs/usage/mini.md:16-25]()

## Execution Flow

The `mini` command follows a structured execution flow from CLI invocation to agent execution:

Title: "miniExecutionFlow"
```mermaid
graph TB
    CLIInvoke["CLI Invocation<br/>mini --model gpt-4 --task ..."]
    
    ConfigFirst["configure_if_first_time()<br/>First-run setup wizard<br/>[src/minisweagent/run/mini.py:68]()"]
    
    ParseConfig["Parse config_spec<br/>For each spec in --config<br/>[src/minisweagent/run/mini.py:72]()"]
    
    GetConfigSpec["get_config_from_spec(spec)<br/>Returns dict from YAML or key=value<br/>[src/minisweagent/run/mini.py:72]()"]
    
    BuildCLIDict["Build CLI overrides dict<br/>task, yolo, cost_limit, output, etc.<br/>[src/minisweagent/run/mini.py:73-91]()"]
    
    RecursiveMerge["recursive_merge(*configs)<br/>Merge all dicts with precedence<br/>[src/minisweagent/run/mini.py:92]()"]
    
    CheckTask{"Task provided?<br/>[src/minisweagent/run/mini.py:94]()"}
    
    PromptTask["_multiline_prompt()<br/>Interactive task input<br/>[src/minisweagent/run/mini.py:96]()"]
    
    GetModel["get_model(config['model'])<br/>Factory: instantiate Model<br/>[src/minisweagent/run/mini.py:99]()"]
    
    GetEnv["get_environment(config['environment'])<br/>Factory: instantiate Environment<br/>default_type='local'<br/>[src/minisweagent/run/mini.py:100]()"]
    
    GetAgent["get_agent(model, env, config['agent'])<br/>Factory: instantiate Agent<br/>default_type='interactive'<br/>[src/minisweagent/run/mini.py:101]()"]
    
    RunAgent["agent.run(run_task)<br/>Execute agent loop<br/>[src/minisweagent/run/mini.py:102]()"]
    
    SaveOutput["Save trajectory<br/>to config['agent']['output_path']<br/>[src/minisweagent/run/mini.py:103-104]()"]
    
    ReturnAgent["Return agent instance<br/>[src/minisweagent/run/mini.py:105]()"]
    
    CLIInvoke --> ConfigFirst
    ConfigFirst --> ParseConfig
    ParseConfig --> GetConfigSpec
    GetConfigSpec --> BuildCLIDict
    BuildCLIDict --> RecursiveMerge
    RecursiveMerge --> CheckTask
    CheckTask -->|No| PromptTask
    CheckTask -->|Yes| GetModel
    PromptTask --> GetModel
    GetModel --> GetEnv
    GetEnv --> GetAgent
    GetAgent --> RunAgent
    RunAgent --> SaveOutput
    SaveOutput --> ReturnAgent
```

**Key Implementation Details**:

1. **First-time configuration**: [src/minisweagent/run/mini.py:68]() calls `configure_if_first_time()` to run the setup wizard if `.env` or config doesn't exist.
2. **Config spec parsing**: [src/minisweagent/run/mini.py:72]() processes each `--config` argument through `get_config_from_spec()`.
3. **CLI overrides**: [src/minisweagent/run/mini.py:73-91]() builds a dict with all CLI options, using `UNSET` sentinel for unprovided values.
4. **Recursive merge**: [src/minisweagent/run/mini.py:92]() merges all configs with proper precedence using `recursive_merge`.
5. **Task prompt**: [src/minisweagent/run/mini.py:94-97]() prompts for task if not provided via `--task` using `_multiline_prompt`.
6. **Factory instantiation**: [src/minisweagent/run/mini.py:99-101]() uses factory functions `get_model`, `get_environment`, and `get_agent`.

Sources: [src/minisweagent/run/mini.py:68-105](), [tests/run/test_cli_integration.py:18-53]()

## Configuration Merging with UNSET Sentinel

The `mini` command implements a configuration merging strategy using the `UNSET` sentinel pattern. This enables proper precedence handling where CLI arguments override config files without accidentally setting values to `None`.

Title: "ConfigMergingAndUNSETPattern"
```mermaid
graph TB
    subgraph "Configuration Sources (Merge Order)"
        Source1["1. Default Config<br/>mini.yaml or<br/>MSWEA_MINI_CONFIG_PATH"]
        Source2["2. User Config Files<br/>--config file1.yaml file2.yaml"]
        Source3["3. Key-Value Overrides<br/>--config key.subkey=value"]
        Source4["4. CLI Arguments Dict<br/>--model, --yolo, --cost-limit, etc."]
    end
    
    subgraph "UNSET Sentinel Pattern"
        CLIArg["CLI Argument Value"]
        Provided{"User provided?"}
        UseValue["Set to actual value"]
        SetUNSET["Set to UNSET sentinel<br/>[src/minisweagent/utils/serialize.py:20]()"]
        
        CLIArg --> Provided
        Provided -->|Yes| UseValue
        Provided -->|No| SetUNSET
    end
    
    subgraph "recursive_merge Algorithm"
        MergeInput["Input: list of dicts"]
        
        MergeLoop["For each dict, for each key:"]
        
        CheckUNSET{"value is UNSET?"}
        
        SkipKey["Skip this key<br/>(don't override)"]
        
        BothDict{"Both existing and<br/>new value are dicts?"}
        
        RecurseMerge["Recursively merge<br/>[src/minisweagent/utils/serialize.py:23]()"]
        
        OverrideValue["Override with new value<br/>[src/minisweagent/utils/serialize.py:28]()"]
        
        MergeInput --> MergeLoop
        MergeLoop --> CheckUNSET
        CheckUNSET -->|Yes| SkipKey
        CheckUNSET -->|No| BothDict
        BothDict -->|Yes| RecurseMerge
        BothDict -->|No| OverrideValue
        SkipKey --> MergeLoop
        RecurseMerge --> MergeLoop
        OverrideValue --> MergeLoop
    end
    
    Source1 --> MergeInput
    Source2 --> MergeInput
    Source3 --> MergeInput
    Source4 --> MergeInput
```

**UNSET Sentinel Pattern**: The `UNSET` object (defined in [src/minisweagent/utils/serialize.py:20]()) distinguishes "not specified" from "explicitly set to None". When a CLI argument is not provided, it's set to `UNSET` rather than `None`, causing `recursive_merge` to skip it during merge [src/minisweagent/run/mini.py:75-91]().

**Merge Precedence**: Later configs override earlier ones. The order is:
1. Default config file (lowest priority).
2. User-specified config files (in order).
3. Key-value overrides from `--config`.
4. Direct CLI arguments (highest priority).

**Recursive Behavior**: When both the existing result and new value are dicts, they're merged recursively [src/minisweagent/utils/serialize.py:20-29](). This enables fine-grained overrides like `--config model.model_kwargs.temperature=0.5` without replacing the entire `model` section.

Sources: [src/minisweagent/run/mini.py:68-92](), [src/minisweagent/utils/serialize.py:1-29]()

## Default Configuration Files

The `mini` command uses default configuration files that can be overridden:

| Configuration | Environment Variable | Default Path | Usage |
|---------------|---------------------|--------------|-------|
| Config file | `MSWEA_MINI_CONFIG_PATH` | `builtin_config_dir/mini.yaml` | Default config loaded if `--config` not specified |
| Output file | N/A | `global_config_dir/last_mini_run.traj.json` | Default trajectory output path |

The `builtin_config_dir` points to [src/minisweagent/config/]() and contains built-in configuration files. The `global_config_dir` is platform-specific.

Sources: [src/minisweagent/run/mini.py:22-23]()

## Usage Examples

### Basic Usage with Model and Task

```bash
mini --model gpt-4o --task "Fix the bug in parser.py"
```

This runs with the default `mini.yaml` config, GPT-4o model, and the specified task.

Sources: [tests/run/test_cli_integration.py:141-185]()

### YOLO Mode (No Confirmation)

```bash
mini -m gpt-4o -t "Add tests for authentication" -y
```

The `-y/--yolo` flag sets `agent.mode=yolo`, disabling action confirmation prompts [src/minisweagent/run/mini.py:79]().

Sources: [tests/run/test_cli_integration.py:187-227](), [docs/usage/mini.md:27-38]()

### Custom Config with Overrides

```bash
mini -c mini.yaml -c model.model_kwargs.temperature=0.7 --model gpt-4o --task "Refactor utils"
```

This loads `mini.yaml`, then applies key-value overrides, then applies CLI arguments.

Sources: [src/minisweagent/run/mini.py:33-47]()

### Interactive Task Input

```bash
mini --model gpt-4o
```

If `--task` is not provided, the command prompts for multi-line task input using `_multiline_prompt()` [src/minisweagent/run/mini.py:96]().

Sources: [tests/run/test_cli_integration.py:97-139](), [src/minisweagent/run/mini.py:94-97]()

## Output and Trajectory Files

The `mini` command saves execution results to a trajectory file in JSON format:

**Default Output Location**: `~/.config/mini-swe-agent/last_mini_run.traj.json` (platform-specific) [src/minisweagent/run/mini.py:23]()

**Custom Output**: Use `--output` or `-o` to specify a different path:
```bash
mini --model gpt-4o --task "Fix bug" --output /tmp/run.traj.json
```

On successful save, the command prints:
```
Saved trajectory to '/path/to/output.traj.json'
```

Sources: [src/minisweagent/run/mini.py:103-104](), [docs/usage/mini.md:42-43]()

## Integration with Factory Functions

The `mini` command uses three factory functions to instantiate components:

Title: "NaturalLanguageCLIToCodeEntities"
```mermaid
graph LR
    MiniMain["main()<br/>[src/minisweagent/run/mini.py:55-106]()"]
    
    GetModelFn["get_model(config['model'])<br/>[src/minisweagent/run/mini.py:99]()"]
    GetEnvFn["get_environment(config['environment'], default_type='local')<br/>[src/minisweagent/run/mini.py:100]()"]
    GetAgentFn["get_agent(model, env, config['agent'], default_type='interactive')<br/>[src/minisweagent/run/mini.py:101]()"]
    
    ModelInst["Model Instance<br/>(e.g., LitellmModel)"]
    EnvInst["Environment Instance<br/>(e.g., LocalEnvironment)"]
    AgentInst["Agent Instance<br/>(e.g., InteractiveAgent)"]
    
    MiniMain --> GetModelFn
    MiniMain --> GetEnvFn
    MiniMain --> GetAgentFn
    
    GetModelFn --> ModelInst
    GetEnvFn --> EnvInst
    GetAgentFn --> AgentInst
```

The `default_type` parameter specifies the fallback if no class is specified in config:
- Model: Determined by `get_model` factory [src/minisweagent/run/mini.py:99]().
- Environment: `'local'` (LocalEnvironment) [src/minisweagent/run/mini.py:100]().
- Agent: `'interactive'` (InteractiveAgent) [src/minisweagent/run/mini.py:101]().

Sources: [src/minisweagent/run/mini.py:99-101](), [tests/run/test_cli_integration.py:55-95]()

---

# Page: mini-extra Utilities

# mini-extra Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/models/requesty.md](docs/reference/models/requesty.md)
- [docs/reference/run/config.md](docs/reference/run/config.md)
- [docs/reference/run/inspector.md](docs/reference/run/inspector.md)
- [docs/reference/run/mini_extra.md](docs/reference/run/mini_extra.md)
- [src/minisweagent/run/benchmarks/programbench.py](src/minisweagent/run/benchmarks/programbench.py)
- [src/minisweagent/run/benchmarks/swebench.py](src/minisweagent/run/benchmarks/swebench.py)
- [src/minisweagent/run/benchmarks/utils/common.py](src/minisweagent/run/benchmarks/utils/common.py)
- [src/minisweagent/run/utilities/mini_extra.py](src/minisweagent/run/utilities/mini_extra.py)
- [tests/run/test_programbench.py](tests/run/test_programbench.py)

</details>



The `mini-extra` command provides a central entry point for additional utilities that support and extend the main `mini` agent functionality. These utilities handle configuration management, batch processing for SWE-bench and ProgramBench evaluations, trajectory inspection, and other administrative tasks.

[src/minisweagent/run/utilities/mini_extra.py:3-6]()

## Available Utilities Overview

The `mini-extra` utilities are organized into several distinct subcommands. The `mini-extra` script dynamically imports and invokes these subcommands based on the provided arguments using `import_module`.

[src/minisweagent/run/utilities/mini_extra.py:13-18](), [src/minisweagent/run/utilities/mini_extra.py:41-43]()

### mini-extra Command Structure

```mermaid
graph TD
    subgraph "Entry Point: mini-extra"
        Main["mini_extra.py: main()"]
        Subcommands["subcommands list"]
    end
    
    subgraph "Subcommand: config"
        ConfigApp["config.py: app"]
        Setup["setup()"]
        Set["set()"]
        Unset["unset()"]
        Edit["edit()"]
    end
    
    subgraph "Subcommand: swebench"
        SwebenchApp["swebench.py: app"]
        BatchRun["process_instance()"]
    end
    
    subgraph "Subcommand: programbench"
        ProgramBenchApp["programbench.py: app"]
        Pbrun["process_instance()"]
    end
    
    subgraph "Subcommand: inspector"
        InspectorApp["inspector.py: app"]
        Browse["browse trajectories"]
    end
    
    Main --> Subcommands
    Subcommands -->|"config"| ConfigApp
    Subcommands -->|"swebench"| SwebenchApp
    Subcommands -->|"programbench"| ProgramBenchApp
    Subcommands -->|"inspect/i/inspector"| InspectorApp
    
    ConfigApp --> Setup
    ConfigApp --> Set
    ConfigApp --> Unset
    ConfigApp --> Edit
```

Sources: [src/minisweagent/run/utilities/mini_extra.py:13-19](), [src/minisweagent/run/utilities/mini_extra.py:35-45]()

## Configuration Management

The `config` utility manages the global `.env` file that stores API keys, default models, and system-wide settings. It is implemented using the `Typer` framework and interacts with the filesystem via configuration helpers.

[src/minisweagent/run/utilities/config.py:1-1](), [docs/reference/run/config.md:1-15]()

### Configuration Implementation Flow

```mermaid
graph TD
    subgraph "CLI Commands"
        ConfigSetup["mini-extra config setup"]
        ConfigSet["mini-extra config set"]
        ConfigUnset["mini-extra config unset"]
        ConfigEdit["mini-extra config edit"]
    end
    
    subgraph "Core Functions"
        SetupFunc["config.py: setup()"]
        SetFunc["config.py: set(key, value)"]
        UnsetFunc["config.py: unset(key)"]
        EditFunc["config.py: edit()"]
    end
    
    subgraph "External Operations"
        SetKeyOp["set_key(global_config_file, key, value)"]
        UnsetKeyOp["unset_key(global_config_file, key)"]
        PromptFunc["rich.prompt: Prompt.ask()"]
        SubprocessRun["subprocess.run([editor, config_file])"]
    end
    
    subgraph "State"
        GlobalConfigFile["global_config_file (.env)"]
    end
    
    ConfigSetup --> SetupFunc
    ConfigSet --> SetFunc
    ConfigUnset --> UnsetFunc
    ConfigEdit --> EditFunc
    
    SetupFunc --> PromptFunc
    SetupFunc --> SetKeyOp
    SetFunc --> SetKeyOp
    UnsetFunc --> UnsetKeyOp
    EditFunc --> SubprocessRun
    
    SetKeyOp --> GlobalConfigFile
    UnsetKeyOp --> GlobalConfigFile
    SubprocessRun --> GlobalConfigFile
```

Sources: [docs/reference/run/config.md:1-15]()

### Configuration Commands

| Command | Function | Purpose |
|---------|----------|---------|
| `mini-extra config setup` | `setup()` | Interactive wizard to set default model and API keys. Sets `MSWEA_CONFIGURED='true'`. |
| `mini-extra config set KEY [VALUE]` | `set(key, value)` | Set specific configuration values. Prompts for value if omitted. |
| `mini-extra config unset KEY` | `unset(key)` | Remove configuration keys from the global `.env` file. |
| `mini-extra config edit` | `edit()` | Opens the config file in the system editor (uses `$EDITOR` or `nano`). |

Sources: [docs/reference/run/config.md:1-15]()

## SWE-bench Integration

The SWE-bench utilities handle large-scale evaluation of software engineering tasks. They are split into batch processing (`swebench`) and single-instance debugging (`swebench-single`).

### Batch Evaluation (`swebench`)

The `swebench` command allows running the agent over multiple instances in parallel. It uses `process_instance` to handle the lifecycle of a single task.

*   **Parallelism**: Uses `concurrent.futures.ThreadPoolExecutor` to manage worker threads. [src/minisweagent/run/benchmarks/swebench.py:6-6]()
*   **Environment Setup**: `get_sb_environment` dynamically selects the image (e.g., `docker.io/swebench/sweb.eval.x86_64...`) based on the instance ID. [src/minisweagent/run/benchmarks/swebench.py:68-88]()
*   **Persistence**: Results are written to a central `preds.json` file, protected by `_OUTPUT_FILE_LOCK` to ensure thread safety. [src/minisweagent/run/benchmarks/swebench.py:65-65](), [src/minisweagent/run/benchmarks/swebench.py:97-108]()
*   **Dataset Mapping**: Supports multiple versions including `lite`, `verified`, `multimodal`, and `smith`. [src/minisweagent/run/benchmarks/swebench.py:53-62]()

### Single Instance Testing (`swebench-single`)

The `swebench-single` command is designed for interactive debugging. It launches an agent on a specific SWE-bench instance, allowing human-in-the-loop control and trajectory inspection during the run.

Sources: [src/minisweagent/run/benchmarks/swebench.py:122-178](), [src/minisweagent/run/benchmarks/swebench.py:68-94](), [src/minisweagent/run/benchmarks/swebench.py:97-108]()

## ProgramBench Integration

The `programbench` utility evaluates the agent on reverse-engineering tasks. It requires the `programbench` package and uses specialized logic to handle binary environments and workspace extraction.

### Data Flow and Submission

```mermaid
graph LR
    PB["ProgramBench Dataset"] --> Runner["programbench.py: main()"]
    Runner --> Worker["process_instance()"]
    Worker --> Agent["ProgramBenchAgent"]
    Agent --> Env["DockerEnvironment (network: none)"]
    Env --> Tar["copy_submission()"]
    Tar --> Output["submission.tar.gz"]
```

*   **Network Isolation**: The default `programbench.yaml` configures Docker with `--network none` in `run_args` to prevent the agent from accessing external resources during reverse engineering. [tests/run/test_programbench.py:97-103](), [tests/run/test_programbench.py:106-126]()
*   **Submission Handling**: The `copy_submission` function uses `tar -czf` inside the container followed by `docker cp` to extract the agent's workspace as a `submission.tar.gz` file for evaluation. [src/minisweagent/run/benchmarks/programbench.py:46-61](), [tests/run/test_programbench.py:61-83]()
*   **Trajectory Bloat Prevention**: `ProgramBenchAgent` overrides `serialize` to remove `raw_output` from messages and observations, keeping trajectory files manageable. [src/minisweagent/run/benchmarks/programbench.py:33-43]()

Sources: [src/minisweagent/run/benchmarks/programbench.py:63-117](), [src/minisweagent/run/benchmarks/programbench.py:46-61](), [src/minisweagent/run/benchmarks/programbench.py:33-43](), [tests/run/test_programbench.py:97-103]()

## Trajectory Inspector

The `inspector` utility (aliases: `inspect`, `i`, `inspector`) provides a terminal-based interface for browsing trajectory files (`.traj.json`).

### Key Features
*   **Navigation**: Allows users to browse through the linear history of an agent's run step-by-step.
*   **Content Analysis**: Displays reasoning, bash commands executed, and the resulting environment output.
*   **Stats**: Shows cost tracking and token usage per step, facilitating model performance analysis.

Sources: [src/minisweagent/run/utilities/mini_extra.py:15-15](), [docs/reference/run/inspector.md:1-13]()

## Batch Progress Tracking

Both `swebench` and `programbench` utilize the `RunBatchProgressManager` and `ProgressTrackingAgent` to provide feedback during execution.

*   **ProgressTrackingAgent**: A subclass of `DefaultAgent` that updates the UI with the current step number and accumulated cost during the `step()` call via the `progress_manager`. [src/minisweagent/run/benchmarks/utils/common.py:7-17]()
*   **UI**: Uses `rich.live.Live` to provide a real-time dashboard of all active worker threads and their current status (e.g., "Pulling/starting environment", "Step 5 ($0.12)"). [src/minisweagent/run/benchmarks/swebench.py:17-17](), [src/minisweagent/run/benchmarks/swebench.py:138-138](), [src/minisweagent/run/benchmarks/programbench.py:11-11]()

Sources: [src/minisweagent/run/benchmarks/utils/common.py:7-17](), [src/minisweagent/run/benchmarks/swebench.py:137-138](), [src/minisweagent/run/benchmarks/programbench.py:74-75]()

---

# Page: Interactive Modes

# Interactive Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/agents/interactive.py](src/minisweagent/agents/interactive.py)
- [tests/agents/test_interactive.py](tests/agents/test_interactive.py)

</details>



The purpose of this page is to document the interactive capabilities provided by `InteractiveAgent` [src/minisweagent/agents/interactive.py:33](), which extends `DefaultAgent` to support user-in-the-loop workflows. This includes the three operational modes (**confirm**, **yolo**, and **human**), slash commands, mode switching, keyboard interrupt handling, and confirmation mechanisms.

## Mode Overview

The three modes control command generation and execution flow:

| Mode | Command Source | Execution | Configuration |
|------|---------------|-----------|---------------|
| **confirm** | LM generates | User approves (Enter) or rejects (type message) | `mode: "confirm"` (default) [src/minisweagent/agents/interactive.py:25]() |
| **yolo** | LM generates | Immediate, no prompt | `mode: "yolo"` or `-y` flag [src/minisweagent/run/mini.py:61]() |
| **human** | User types | Immediate | Switch via `/u` command [src/minisweagent/agents/interactive.py:34]() |

**Mode Flow Diagram**

```mermaid
graph TB
    Start["InteractiveAgent.step()"] --> ModeCheck{"InteractiveAgentConfig.mode?"}
    
    ModeCheck -->|"human"| UserPrompt["InteractiveAgent.query() calls _prompt_and_handle_slash_commands()"]
    ModeCheck -->|"confirm / yolo"| LMQuery["InteractiveAgent.query() calls super().query()"]
    
    LMQuery --> ConfirmCheck{"confirm mode?"}
    ConfirmCheck -->|"No"| Execute["InteractiveAgent.execute_actions()"]
    ConfirmCheck -->|"Yes"| WhitelistCheck["InteractiveAgent._should_ask_confirmation()"]
    
    WhitelistCheck -->|"No (Whitelisted)"| Execute
    WhitelistCheck -->|"Yes (Ask)"| UserApproval["InteractiveAgent._ask_confirmation_or_interrupt()"]
    
    UserApproval -->|"Enter / /y"| Execute
    UserApproval -->|"Text entered"| Reject["InteractiveAgent._interrupt() raises UserInterruption"]
    
    Reject --> LMQuery
    
    UserPrompt --> Execute
    Execute --> Output["Environment.execute(action)"]
    Output --> NextStep["Next loop iteration"]
```

Sources: [src/minisweagent/agents/interactive.py:1-7](), [src/minisweagent/agents/interactive.py:24-31](), [src/minisweagent/agents/interactive.py:60-94](), [src/minisweagent/agents/interactive.py:109-139]()

### Confirm Mode

The LM generates bash commands which must be approved before execution. The agent displays a prompt via `_ask_confirmation_or_interrupt` [src/minisweagent/agents/interactive.py:171-187]():
```
Execute 1 action(s)? [Enter to confirm], [type comment to reject], or [/h to show available commands]
> 
```

User responses handled in `_ask_confirmation_or_interrupt`:
- **Press Enter**: Execute the command [src/minisweagent/agents/interactive.py:183-184]()
- **Type message**: Reject with feedback, agent raises `UserInterruption` [src/minisweagent/agents/interactive.py:186-187]()
- **Type `/u`**: Reject and switch to human mode [src/minisweagent/agents/interactive.py:183-184]()
- **Type `/y`**: Accept command and switch to yolo mode for future actions [src/minisweagent/agents/interactive.py:183-184]()

**Whitelist Actions**: Commands matching regex patterns in `whitelist_actions` execute without confirmation. Example: `whitelist_actions: ["echo.*", "ls.*"]` allows all `echo` and `ls` commands. This logic is implemented in `_should_ask_confirmation` [src/minisweagent/agents/interactive.py:168-169]().

Sources: [src/minisweagent/agents/interactive.py:124-140](), [src/minisweagent/agents/interactive.py:168-187](), [src/minisweagent/agents/interactive.py:33-34]()

### Yolo Mode

The LM generates commands that execute immediately without user approval. This mode provides maximum automation speed for batch processing or trusted tasks. Set via `-y`/`--yolo` CLI flag or `mode: "yolo"` in config [src/minisweagent/run/mini.py:61](), [src/minisweagent/agents/interactive.py:25]().

The agent displays a status spinner `Waiting for the LM to respond...` [src/minisweagent/agents/interactive.py:73]() during query but does not pause for confirmation unless the agent wants to finish (if `confirm_exit: true`) [src/minisweagent/agents/interactive.py:146-153]().

Sources: [src/minisweagent/agents/interactive.py:72-74](), [src/minisweagent/agents/interactive.py:124-139](), [src/minisweagent/run/mini.py:61]()

### Human Mode

The user types bash commands directly instead of the LM generating them. The agent executes user commands via `self.env.execute`, observes output, and adds results to the conversation history, but does not query the LM for that step.

In human mode, `InteractiveAgent.query()` bypasses the model call and returns a message dictionary containing the user's manually entered command [src/minisweagent/agents/interactive.py:60-71](). Use `/c` or `/y` to return control to the LM.

Sources: [src/minisweagent/agents/interactive.py:60-71]()

## Slash Commands

Slash commands provide control over mode switching and help display. Commands are entered at any user prompt: confirmation prompts, human mode prompts, or after keyboard interrupts.

| Command | Action | Mapping |
|---------|--------|---------|
| `/c` | Switch to confirm mode | `"confirm"` |
| `/y` | Switch to yolo mode | `"yolo"` |
| `/u` | Switch to human mode | `"human"` |
| `/h` | Display help | N/A |
| `/m` | Enter multiline input mode | N/A |

**Implementation Details**

The `_prompt_and_handle_slash_commands` method processes slash commands using prompt sessions [src/minisweagent/agents/utils/prompt_user.py](). It checks for recognized slash prefixes, updates `self.config.mode` accordingly via `_MODE_COMMANDS_MAPPING` [src/minisweagent/agents/interactive.py:34](), or triggers multiline input/help displays.

Sources: [src/minisweagent/agents/interactive.py:34]()

## Keyboard Interrupts

Pressing `Ctrl+C` during the execution loop triggers a `KeyboardInterrupt`, which `InteractiveAgent` catches in its overridden `step()` method [src/minisweagent/agents/interactive.py:114]().

**Interrupt Handling Flow**

```mermaid
graph TD
    CtrlC["User presses Ctrl+C"] --> Catch["InteractiveAgent.step() catches KeyboardInterrupt"]
    Catch --> Prompt["InteractiveAgent._prompt_and_handle_slash_commands()"]
    Prompt --> CheckInput{Is input empty?}
    
    CheckInput -->|Yes| DefaultMsg["'Temporary interruption caught.'"]
    CheckInput -->|No| UserMsg["Use user text as content"]
    
    DefaultMsg --> Raise["InteractiveAgent._interrupt(content)"]
    UserMsg --> Raise
    
    Raise --> Stop["Raise UserInterruption exception"]
    Stop --> RunLoop["DefaultAgent.run() catches and continues"]
```

The interrupt prompt allows the user to inject a comment to the LM or switch modes. If the user just presses Enter, a default message is used [src/minisweagent/agents/interactive.py:120-121](). The `_interrupt` helper raises a `UserInterruption` exception containing the message with `role: "user"` and metadata `interrupt_type: "UserInterruption"` [src/minisweagent/agents/interactive.py:40-41]().

Sources: [src/minisweagent/agents/interactive.py:40-41](), [src/minisweagent/agents/interactive.py:109-122]()

## Configuration

The `InteractiveAgentConfig` class [src/minisweagent/agents/interactive.py:24-31]() defines the parameters for interactive behavior.

### Whitelist Actions

The `whitelist_actions` list [src/minisweagent/agents/interactive.py:27-28]() contains regex patterns for commands that bypass confirmation in `confirm` mode. The check is performed in `_should_ask_confirmation` [src/minisweagent/agents/interactive.py:168-169]():

```python
def _should_ask_confirmation(self, action: str) -> bool:
    return self.config.mode == "confirm" and not any(re.match(r, action) for r in self.config.whitelist_actions)
```

### Confirm Exit

The `confirm_exit` parameter (default `True`) [src/minisweagent/agents/interactive.py:29-30]() controls behavior when the agent attempts to submit a solution.

When the agent raises a `Submitted` exception, `execute_actions` catches it and calls `_check_for_new_task_or_submit` [src/minisweagent/agents/interactive.py:133-134](). If `confirm_exit` is enabled, the user is prompted to either:
1. Press **Enter** to allow the submission to proceed (re-raising the `Submitted` exception) [src/minisweagent/agents/interactive.py:162-163]().
2. Type a **new task** to continue execution, which raises a `UserInterruption` with `itype="UserNewTask"` [src/minisweagent/agents/interactive.py:165-166]().

Sources: [src/minisweagent/agents/interactive.py:24-31](), [src/minisweagent/agents/interactive.py:133-134](), [src/minisweagent/agents/interactive.py:144-166]()

## Data Flow: Interactive Message Handling

`InteractiveAgent` overrides `add_messages` to provide real-time terminal feedback while maintaining the internal message history.

```mermaid
sequenceDiagram
    participant IA as "InteractiveAgent"
    participant DA as "DefaultAgent"
    participant C as "rich.console.Console"

    IA->>IA: "InteractiveAgent.add_messages(messages)"
    loop for each msg in messages
        IA->>C: "Console.print(role header)"
        IA->>C: "Console.print(content string)"
    end
    IA->>DA: "DefaultAgent.add_messages(messages)"
    DA-->>IA: "updated history"
```

The agent uses `get_content_string` [src/minisweagent/models/utils/content_string.py:1-20]() to handle different message formats (text vs tool calls) and formats the output using `rich` for better readability [src/minisweagent/agents/interactive.py:43-56]().

Sources: [src/minisweagent/agents/interactive.py:43-56](), [src/minisweagent/models/utils/content_string.py:1-20]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/__init__.py](src/minisweagent/__init__.py)
- [src/minisweagent/agents/default.py](src/minisweagent/agents/default.py)
- [src/minisweagent/models/test_models.py](src/minisweagent/models/test_models.py)
- [tests/agents/test_default.py](tests/agents/test_default.py)

</details>



This document provides a high-level technical overview of mini-swe-agent's core system architecture. The architecture is designed around minimalism, protocol-based loose coupling, and a linear message history. 

This page serves as a parent overview. For detailed technical specifications, see the child sections:
- [Protocol System](#4.1) — Duck typing, protocols (`Model`, `Environment`, `Agent`), and extension points [src/minisweagent/__init__.py:39-82]()
- [Agent System](#4.2) — Orchestration logic, including `DefaultAgent` [src/minisweagent/agents/default.py:38]() and `InteractiveAgent`
- [Model Integration](#4.3) — Language model providers, factory functions, and action parsing strategies
- [Execution Environments](#4.4) — Sandboxing and command execution via `LocalEnvironment`, `DockerEnvironment`, and others
- [Message Flow and Linear History](#4.5) — Append-only message design and the `extra` metadata dictionary
- [Exception Handling](#4.6) — Control flow via `InterruptAgentFlow` and its subclasses [src/minisweagent/exceptions.py:1-26]()

---

## Protocol System

mini-swe-agent decouples its core components (`Model`, `Environment`, and `Agent`) using Python's structural subtyping via `typing.Protocol` [src/minisweagent/__init__.py:39-82](). This eliminates rigid class inheritance hierarchies, allowing custom implementations to integrate seamlessly as long as they satisfy the protocol signatures.

### Protocol Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        LanguageModel["Language Model Component"]
        ExecutionEnvironment["Execution Environment Component"]
        AgentOrchestrator["Agent Orchestrator Component"]
    end

    subgraph "CodeEntitySpace [src/minisweagent/__init__.py]"
        ModelProto["protocol Model [line 43]"]
        EnvProto["protocol Environment [line 61]"]
        AgentProto["protocol Agent [line 73]"]
        
        LitellmModelImpl["class LitellmModel [models/litellm_model.py]"]
        LocalEnvImpl["class LocalEnvironment [environments/local.py]"]
        DefaultAgentImpl["class DefaultAgent [agents/default.py]"]
    end

    LanguageModel --> ModelProto
    ExecutionEnvironment --> EnvProto
    AgentOrchestrator --> AgentProto

    LitellmModelImpl -.->|implements| ModelProto
    LocalEnvImpl -.->|implements| EnvProto
    DefaultAgentImpl -.->|implements| AgentProto
```

For details on protocol duck typing, method signatures, and extension points, see [Protocol System](#4.1).

**Sources:** [src/minisweagent/__init__.py:39-82]()

---

## Agent System

The agent system is responsible for orchestrating the task execution loop. The primary implementation is `DefaultAgent` [src/minisweagent/agents/default.py:38](), which handles configuration parsing, template rendering, history tracking, and the core step loop.

### Control Flow and Execution Loop

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TaskExecution["Run Task Loop"]
        QueryModel["Query Language Model"]
        ExecuteActions["Execute Bash Actions"]
    end

    subgraph "CodeEntitySpace [src/minisweagent/agents/default.py]"
        RunMethod["DefaultAgent.run() [line 88]"]
        StepMethod["DefaultAgent.step() [line 126]"]
        QueryMethod["DefaultAgent.query() [line 130]"]
        ExecActionsMethod["DefaultAgent.execute_actions() [line 154]"]
    end

    TaskExecution --> RunMethod
    RunMethod --> StepMethod
    StepMethod --> QueryMethod
    QueryMethod --> QueryModel
    QueryMethod --> ExecActionsMethod
    ExecActionsMethod --> ExecuteActions
```

For detailed documentation on agent initialization, run loops, step execution, serialization, and interactive extensions, see [Agent System](#4.2), [DefaultAgent](#4.2.1), and [InteractiveAgent](#4.2.2).

**Sources:** [src/minisweagent/agents/default.py:38-165]()

---

## Model Integration

Model integration bridges the agent with external language model providers via `LitellmModel` and alternative adapters. It handles token queries, response parsing across multiple formats (text-based regex, tool calls, and Responses API), and global cost tracking.

For detailed information on model factories, provider configurations, action parsing strategies, and cost management, see [Model Integration](#4.3).

**Sources:** [src/minisweagent/models/__init__.py]()

---

## Execution Environments

Execution environments provide sandboxed or local runtimes where bash commands generated by the model are evaluated. Implementations range from direct subprocess execution (`LocalEnvironment`) to containerized isolations (`DockerEnvironment`, `SingularityEnvironment`, `BubblewrapEnvironment`).

For comprehensive documentation on environment lifecycles, configuration options, and specialized HPC/container backends, see [Execution Environments](#4.4).

**Sources:** [src/minisweagent/environments/local.py]()

---

## Message Flow and Linear History

The agent maintains state as a flat, append-only list of message dictionaries (`self.messages`) [src/minisweagent/agents/default.py:42](). Each turn appends new entries corresponding to system instructions, user prompts, assistant thoughts/actions, and environment observations. Metadata such as execution cost, timestamps, and return codes are encapsulated within an `extra` field on each message.

For a complete breakdown of message roles, structural patterns, and the linear history design, see [Message Flow and Linear History](#4.5).

**Sources:** [src/minisweagent/agents/default.py:42-157]()

---

## Exception Handling

Control flow anomalies and termination signals are managed via a dedicated exception hierarchy inheriting from `InterruptAgentFlow`. This includes signals for successful task completion (`Submitted`), resource boundaries (`LimitsExceeded`, `TimeExceeded`), user interrupts (`UserInterruption`), and malformed model outputs (`FormatError`).

For detailed documentation on exception classes, propagation rules, and recovery behaviors, see [Exception Handling](#4.6).

**Sources:** [src/minisweagent/exceptions.py:1-26](), [src/minisweagent/agents/default.py:96-121]()

---

# Page: Protocol System

# Protocol System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/__init__.py](src/minisweagent/__init__.py)
- [src/minisweagent/models/test_models.py](src/minisweagent/models/test_models.py)

</details>



This page explains mini-swe-agent's protocol-based architecture, which defines interfaces for the three core components: Agent, Model, and Environment. The protocol system enables loose coupling, extensibility, and component swapping through structural subtyping (duck typing) without requiring inheritance.

For implementation details of specific components, see [Agent System](#4.2), [Model Integration](#4.3), and [Execution Environments](#4.4).

## What are Protocols?

mini-swe-agent uses Python's `typing.Protocol` types to define interfaces via duck typing. A class can function as an Agent, Model, or Environment as long as it implements the required methods and attributes, eliminating the need for base class inheritance or explicit registry registration [src/minisweagent/__init__.py:7-8]().

The core protocols are defined in `src/minisweagent/__init__.py` [src/minisweagent/__init__.py:43-81]() and serve two main purposes:
1. **Static Type Checking**: Allowing static analysis tools to verify component compatibility [src/minisweagent/__init__.py:40]().
2. **Contract Documentation**: Explicitly outlining the required API surface for each component type.

**Sources**: [src/minisweagent/__init__.py:1-92]()

## Protocol Definitions Overview

The following diagram maps the high-level system protocols defined in `src/minisweagent/__init__.py` to their concrete implementations across the codebase.

### Component Mapping: Protocol to Implementation

```mermaid
graph TB
    subgraph "src/minisweagent/__init__.py"
        AgentProto["Agent (Protocol)"]:::protocol
        ModelProto["Model (Protocol)"]:::protocol
        EnvProto["Environment (Protocol)"]:::protocol
    end
    
    subgraph "src/minisweagent/agents/"
        DefaultAgent["DefaultAgent"]:::agent
        InteractiveAgent["InteractiveAgent"]:::agent
    end
    
    subgraph "src/minisweagent/models/"
        LitellmModel["LitellmModel"]:::model
        DeterministicModel["DeterministicModel"]:::model
        DeterministicToolcallModel["DeterministicToolcallModel"]:::model
    end
    
    subgraph "src/minisweagent/environments/"
        LocalEnvironment["LocalEnvironment"]:::env
        DockerEnvironment["DockerEnvironment"]:::env
    end
    
    AgentProto -.-> DefaultAgent
    AgentProto -.-> InteractiveAgent
    
    ModelProto -.-> LitellmModel
    ModelProto -.-> DeterministicModel
    ModelProto -.-> DeterministicToolcallModel
    
    EnvProto -.-> LocalEnvironment
    EnvProto -.-> DockerEnvironment

    classDef protocol stroke-dasharray: 5 5;
```

**Sources**: [src/minisweagent/__init__.py:43-81](), [src/minisweagent/models/test_models.py:104-143](), [src/minisweagent/models/test_models.py:160-180]()

## Agent Protocol

The `Agent` protocol defines the interface for agent implementations that orchestrate model queries and environment execution loops [src/minisweagent/__init__.py:73-81]().

### Required Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `config` | `Any` | Configuration object (typically an `AgentConfig` or subclass instance) |

### Required Methods

#### `run(task: str, **kwargs) -> dict`

Executes the agent loop until completion or interruption, returning a dictionary containing the final trajectory and execution metadata [src/minisweagent/__init__.py:78]().

#### `save(path: Path | None, *extra_dicts) -> dict`

Serializes the agent state and optionally writes it to disk. Accepts additional dictionaries to merge into the output structure [src/minisweagent/__init__.py:80]().

### Agent Execution and Serialization Flow

This diagram bridges natural language expectations of agent execution and persistence to the underlying code entities (`Agent.run` and `Agent.save`).

```mermaid
graph LR
    UserCode["UserCode"] -- "invokes" --> RunMethod["Agent.run()"]
    RunMethod -- "produces" --> ResultDict["ResultDict"]
    UserCode -- "invokes" --> SaveMethod["Agent.save()"]
    SaveMethod -- "persists to" --> TrajFile["TrajFile"]
    SaveMethod -- "returns" --> ResultDict

    subgraph "Code Entities"
        RunMethod
        SaveMethod
    end
    subgraph "Data Entities"
        ResultDict
        TrajFile
    end
```

**Sources**: [src/minisweagent/__init__.py:73-81]()

## Model Protocol

The `Model` protocol defines the interface for language model wrappers. Models interact with LLM providers, parse executable actions from responses, and format observation messages [src/minisweagent/__init__.py:43-59]().

### Required Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `config` | `Any` | Configuration object (typically a `ModelConfig` or subclass instance) |

### Required Methods

#### `query(messages: list[dict[str, str]], **kwargs) -> dict`

Sends a list of message dictionaries to the language model and returns the assistant's response dictionary, populated with parsed actions inside its `extra` field [src/minisweagent/__init__.py:48]().

#### `format_message(**kwargs) -> dict`

Creates a properly structured message dictionary for system, user, or exit messages [src/minisweagent/__init__.py:50]().

#### `format_observation_messages(message: dict, outputs: list[dict], template_vars: dict | None = None) -> list[dict]`

Formats raw execution outputs into observation messages compatible with the model's expected prompt or message history format (such as tool-call responses) [src/minisweagent/__init__.py:52-54]().

#### `get_template_vars(**kwargs) -> dict[str, Any]`

Returns model-specific key-value pairs for interpolation into Jinja2 templates [src/minisweagent/__init__.py:56]().

#### `serialize() -> dict`

Returns a JSON-serializable dictionary capturing the current model configuration and state for trajectory logging [src/minisweagent/__init__.py:58]().

**Sources**: [src/minisweagent/__init__.py:43-59](), [src/minisweagent/models/test_models.py:110-143]()

## Environment Protocol

The `Environment` protocol defines the interface for isolated command execution backends. Environments execute actions (such as bash commands) and return execution results [src/minisweagent/__init__.py:61-71]().

### Required Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `config` | `Any` | Configuration object (typically an `EnvironmentConfig` or subclass instance) |

### Required Methods

#### `execute(action: dict, cwd: str = "") -> dict[sfr, Any]` (or `dict[str, Any]`)

Executes a given action dictionary (typically containing a `command` key) and returns output metrics [src/minisweagent/__init__.py:66]().

Returns a dictionary containing:
- `output`: Combined stdout and stderr string output.
- `returncode`: Integer exit code of the executed command.

#### `get_template_vars(**kwargs) -> dict[str, Any]`

Returns environment-specific variables (such as the current working directory) for template rendering [src/minisweagent/__init__.py:68]().

#### `serialize() -> dict`

Returns a JSON-serializable dictionary capturing environment state for trajectory persistence [src/minisweagent/__init__.py:70]().

**Sources**: [src/minisweagent/__init__.py:61-71]()

## Duck Typing and Component Extension

mini-swe-agent's protocol architecture relies entirely on structural typing. Classes do not need to inherit from `Agent`, `Model`, or `Environment` base classes.

### Extension Points

- **No Inheritance Required**: Developers can create custom components by implementing the required method signatures.
- **Static Verification**: Type checkers like `mypy` or `pyright` can verify structural compliance against the protocols defined in `src/minisweagent/__init__.py` [src/minisweagent/__init__.py:43-81]().
- **Testing & Mocking**: Custom test models (such as `DeterministicModel` in `src/minisweagent/models/test_models.py` [src/minisweagent/models/test_models.py:104-143]()) conform to the `Model` protocol without pulling in heavy API dependencies.

**Sources**: [src/minisweagent/__init__.py:1-92](), [src/minisweagent/models/test_models.py:104-180]()

## Protocol Method Call Flow

This sequence diagram illustrates how agent execution invokes methods across the `Agent`, `Model`, and `Environment` protocols during a single reasoning and execution step.

### Step Execution Sequence

```mermaid
sequenceDiagram
    participant UserCLI as "CLI / User Code"
    participant AgentImpl as "Agent (DefaultAgent)"
    participant ModelImpl as "Model (LitellmModel)"
    participant EnvImpl as "Environment (LocalEnvironment)"
    
    UserCLI->>AgentImpl: run(task)
    
    loop Until exit or limit
        AgentImpl->>ModelImpl: query(messages)
        ModelImpl-->>AgentImpl: message {extra: {actions: [...]}}
        
        loop For each action
            AgentImpl->>EnvImpl: execute(action)
            EnvImpl-->>AgentImpl: {output, returncode}
        end
        
        AgentImpl->>ModelImpl: format_observation_messages(message, outputs)
        ModelImpl-->>AgentImpl: list[dict] (observation messages)
    end
    
    AgentImpl->>AgentImpl: save(path)
    AgentImpl-->>UserCLI: result dict
```

**Sources**: [src/minisweagent/__init__.py:43-81]()

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/agents/README.md](src/minisweagent/agents/README.md)
- [src/minisweagent/agents/__init__.py](src/minisweagent/agents/__init__.py)
- [tests/agents/test_init.py](tests/agents/test_init.py)

</details>



The agent system orchestrates the interaction between language models and execution environments. Mini-swe-agent provides a modular architecture where agents manage the control loop, message history, and decision-making process.

This page provides an overview of the agent architecture and implementations. For detailed documentation of each agent, see:
- [DefaultAgent](#4.2.1) — Autonomous execution loop and core logic.
- [InteractiveAgent](#4.2.2) — Human-in-the-loop with confirmation modes and slash commands.

For model integration details, see [Model Integration](#4.3). For execution environment details, see [Execution Environments](#4.4).

## Agent Protocol

All agents should ideally implement the `Agent` protocol. This protocol ensures agents are interchangeable at the interface level, allowing the CLI and evaluation scripts to interact with different implementations uniformly.

**Agent Protocol Interface**

```python
class Agent(Protocol):
    """Protocol for agents."""

    config: Any

    def run(self, task: str, **kwargs) -> dict: ...

    def save(self, path: Path | None, *extra_dicts) -> dict: ...
```

Sources: [src/minisweagent/__init__.py:73-81]()

## Agent Implementations Hierarchy

The codebase provides two primary agent implementations. `DefaultAgent` handles the base logic of querying a model and executing actions in an environment, while `InteractiveAgent` extends this to support user intervention. Agents are typically instantiated via the `get_agent` factory function [src/minisweagent/agents/__init__.py:25-28]().

**Agent Implementation Hierarchy**

```mermaid
classDiagram
    class Agent {
        <<protocol>>
        +Any config
        +run(task: str) dict
        +save(path: Path, *extra_dicts) dict
    }
    
    class DefaultAgent {
        +AgentConfig config
        +Model model
        +Environment env
        +list~dict~ messages
        +float cost
        +int n_calls
        +run(task: str) dict
        +step() list~dict~
        +query() dict
        +execute_actions(message: dict) list~dict~
        +serialize(*extra_dicts) dict
    }
    
    class InteractiveAgent {
        +InteractiveAgentConfig config
        +str mode
        +list~str~ whitelist_actions
        +step() list~dict~
        +execute_actions(message: dict) list~dict~
    }
    
    Agent <|.. DefaultAgent
    DefaultAgent <|-- InteractiveAgent
```

Sources: [src/minisweagent/agents/default.py:38-50](), [src/minisweagent/agents/interactive.py:33-38](), [src/minisweagent/agents/__init__.py:8-11]()

### Comparison Table

| Feature | DefaultAgent | InteractiveAgent |
|---------|--------------|------------------|
| **Primary Use Case** | Autonomous execution, SWE-bench evaluation | Human-guided debugging, interactive tasks |
| **User Interaction** | None | CLI prompts via `prompt_session` |
| **Mode Switching** | N/A | `/u` (human), `/c` (confirm), `/y` (yolo) |
| **Action Confirmation** | No | Yes (configurable via `mode`) |
| **Whitelist Support** | No | Yes (`whitelist_actions` regex) |
| **Interruption Handling**| Standard exceptions | Custom `UserInterruption` handling |
| **Config Class** | `AgentConfig` | `InteractiveAgentConfig` |

Sources: [src/minisweagent/agents/default.py:19-35](), [src/minisweagent/agents/interactive.py:24-30](), [src/minisweagent/agents/interactive.py:34-34]()

## DefaultAgent: Autonomous Execution

`DefaultAgent` is the base implementation providing the core control loop. It operates fully autonomously by alternating between querying the language model and executing the returned actions in the environment.

**Key Characteristics:**
- **Linear History**: Maintains a `self.messages` list containing the full trajectory of the interaction [src/minisweagent/agents/default.py:42]().
- **Template Rendering**: Uses Jinja2 to render `system_template` and `instance_template` with variables from the agent, model, and environment [src/minisweagent/agents/default.py:52-67]().
- **Limit Enforcement**: Automatically stops execution if `step_limit`, `cost_limit`, or `wall_time_limit_seconds` is exceeded [src/minisweagent/agents/default.py:130-145]().
- **Serialization**: Produces a standardized JSON trajectory format including `model_stats` and `config` [src/minisweagent/agents/default.py:159-173]().

For details, see [DefaultAgent](#4.2.1).

Sources: [src/minisweagent/agents/default.py:38-173]()

## InteractiveAgent: Human-in-the-Loop

`InteractiveAgent` extends `DefaultAgent` to allow real-time human intervention. It is the default agent used when running the `mini` CLI without specific automation flags.

**Key Characteristics:**
- **Execution Modes**: Supports `human` (user in control), `confirm` (user approves model actions), and `yolo` (autonomous) [src/minisweagent/agents/interactive.py:25-25]().
- **Slash Commands**: Users can change modes or interrupt the flow using commands like `/u`, `/c`, or `/y` [src/minisweagent/agents/interactive.py:34-34]().
- **Safety Whitelist**: Allows specific bash commands to execute without confirmation even in `confirm` mode via `whitelist_actions` regex [src/minisweagent/agents/interactive.py:27-28]().
- **Interactive Limits**: When limits are exceeded, the agent prompts the user to enter new limits instead of exiting [src/minisweagent/agents/interactive.py:88-94]().

For details, see [InteractiveAgent](#4.2.2).

Sources: [src/minisweagent/agents/interactive.py:33-156]()

## Execution Loop and Message Flow

The agent system bridges the "Natural Language Space" (messages/templates) and the "Code Entity Space" (shell commands/environment execution) through a structured loop.

### Control Flow Diagram

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Start["run(task)"] --> Init["Render system_template & instance_template"]
        Init --> Query["query() -> Model.query(messages)"]
    end

    subgraph "Code Entity Space"
        Query --> Exec["execute_actions(message)"]
        Exec --> Env["Environment.execute(action)"]
        Env --> Obs["Model.format_observation_messages()"]
    end

    Obs --> Loop{"role == 'exit'?"}
    Loop -- "No" --> Query
    Loop -- "Yes" --> End["Return exit_status & submission"]

    subgraph "Exception Handling"
        Interrupt["InterruptAgentFlow"] -.-> AddMsg["self.add_messages(*e.messages)"]
        AddMsg -.-> Loop
    end
```

Sources: [src/minisweagent/agents/default.py:88-122](), [src/minisweagent/agents/default.py:126-128](), [src/minisweagent/agents/default.py:154-157]()

### Message State Transition

The agent manages the transition of state between the LLM and the environment by appending messages to the `messages` list.

| Step | Entity | Role | Content Source |
| :--- | :--- | :--- | :--- |
| 1 | `DefaultAgent` | `system` | `AgentConfig.system_template` [src/minisweagent/agents/default.py:93]() |
| 2 | `DefaultAgent` | `user` | `AgentConfig.instance_template` [src/minisweagent/agents/default.py:94]() |
| 3 | `Model` | `assistant` | `Model.query()` response [src/minisweagent/agents/default.py:149]() |
| 4 | `Environment` | `tool` / `user` | `Model.format_observation_messages()` [src/minisweagent/agents/default.py:157]() |
| 5 | `DefaultAgent` | `exit` | Triggered by `InterruptAgentFlow` subclasses [src/minisweagent/agents/default.py:108-111]() |

Sources: [src/minisweagent/agents/default.py:88-157](), [src/minisweagent/exceptions.py:1-26]()

## Exception Handling System

The agent uses a custom exception hierarchy, `InterruptAgentFlow`, to manage non-standard control transitions.

- **`Submitted`**: Raised when the agent detects a completion signal (e.g., `COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT`) [src/minisweagent/exceptions.py:9-10]().
- **`LimitsExceeded`**: Raised when `step_limit` or `cost_limit` is reached [src/minisweagent/agents/default.py:132-139]().
- **`TimeExceeded`**: A specialized `LimitsExceeded` for wall-clock time [src/minisweagent/agents/default.py:140-147]().
- **`FormatError`**: Raised when the model output cannot be parsed into valid actions. It tracks `n_consecutive_format_errors` to avoid infinite loops [src/minisweagent/agents/default.py:100-112]().
- **`UserInterruption`**: Used by `InteractiveAgent` to signal manual interruption [src/minisweagent/agents/interactive.py:40-41]().

When these exceptions are caught in the `run()` loop, the agent adds the associated messages to history and terminates if an `exit` role is present [src/minisweagent/agents/default.py:96-123]().

Sources: [src/minisweagent/agents/default.py:96-123](), [src/minisweagent/exceptions.py:1-26]()

---

# Page: DefaultAgent

# DefaultAgent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/control_flow.md](docs/advanced/control_flow.md)
- [docs/advanced/cookbook.md](docs/advanced/cookbook.md)
- [docs/reference/agents/default.md](docs/reference/agents/default.md)
- [docs/usage/python_bindings.md](docs/usage/python_bindings.md)
- [src/minisweagent/agents/default.py](src/minisweagent/agents/default.py)
- [tests/agents/test_default.py](tests/agents/test_default.py)
- [tests/models/test_test_models.py](tests/models/test_test_models.py)

</details>



This page documents `DefaultAgent`, which implements the core autonomous control loop for `mini-swe-agent` (`[src/minisweagent/agents/default.py:38]`). `DefaultAgent` orchestrates the iterative cycle of querying a `Model`, executing actions via an `Environment`, and feeding observations back into a linear message history until task completion or resource limits are reached.

Sources: `[src/minisweagent/agents/default.py:1-3]`, `[src/minisweagent/agents/default.py:38-46]`, `[src/minisweagent/agents/default.py:88-122]`

---

## Class Overview and Initialization

The `DefaultAgent` class is initialized with a `Model` and `Environment` instance, taking configuration options via `AgentConfig` (`[src/minisweagent/agents/default.py:39-41]`).

```python
def __init__(self, model: Model, env: Environment, *, config_class: type = AgentConfig, **kwargs):
    """See the `AgentConfig` class for permitted keyword arguments."""
    self.config = config_class(**kwargs)
    self.messages: list[dict] = []
    self.model = model
    self.env = env
    self.extra_template_vars = {}
    self.logger = logging.getLogger("agent")
    self.cost = 0.0
    self.n_calls = 0
    self.n_consecutive_format_errors = 0
    self._start_time = time.time()
```

### Key Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `config` | `AgentConfig` | Configuration Pydantic model with templates and limits `[src/minisweagent/agents/default.py:19-35]` |
| `messages` | `list[dict]` | Linear message history (system, user, assistant, tool roles) `[src/minisweagent/agents/default.py:42-42]` |
| `model` | `Model` | LLM implementation for generating responses and formatting messages `[src/minisweagent/agents/default.py:43-43]` |
| `env` | `Environment` | Execution environment for running actions `[src/minisweagent/agents/default.py:44-44]` |
| `cost` | `float` | Cumulative cost of API calls for the current run `[src/minisweagent/agents/default.py:47-47]` |
| `n_calls` | `int` | Total number of model queries made in the current run `[src/minisweagent/agents/default.py:48-48]` |
| `n_consecutive_format_errors` | `int` | Tracks consecutive parsing failures to prevent infinite loops `[src/minisweagent/agents/default.py:49-49]` |

Sources: `[src/minisweagent/agents/default.py:38-51]`

---

## Control Loop Architecture

The `DefaultAgent` implements an iterative execution loop where each step queries the LLM and executes returned actions.

### Main Execution Flow Diagram

```mermaid
flowchart TD
    subgraph run[""DefaultAgent.run(task)""]
        direction TB
        A[""Initialize messages<br/>Render system & instance templates""] --> B
        B[""DefaultAgent.step()""] --> C{""Exception?""}
        C -->|InterruptAgentFlow| D[""Add exception messages""]
        C -->|Uncaught Exception| E[""handle_uncaught_exception<br/>Format exit message & re-raise""]
        C -->|No| F{""messages[-1].role == 'exit'?""}
        D --> F
        F -->|No| B
        F -->|Yes| G[""Return extra data<br/>(exit_status, submission)""]
        
        subgraph save_logic["Always Save"]
            direction TB
            S[""DefaultAgent.save()""]
        end
        B -.-> S
        D -.-> S
        E -.-> S
    end

    subgraph step[""DefaultAgent.step()""]
        direction TB
        S1[""DefaultAgent.query()""] --> S2[""DefaultAgent.execute_actions(message)""]
    end

    B -.-> step
```

Sources: `[src/minisweagent/agents/default.py:88-122]`, `[docs/advanced/control_flow.md:14-46]`

---

## Core Execution Methods

### run Method
The `run` method initializes conversation templates and runs the `while True` loop calling `step()` (`[src/minisweagent/agents/default.py:88-123]`).

*   **Initialization:** Renders `system_template` and `instance_template` using Jinja2 and adds them to `self.messages` via `model.format_message` (`[src/minisweagent/agents/default.py:92-95]`).
*   **Format Error Handling:** Tracks `n_consecutive_format_errors`. If errors exceed `max_consecutive_format_errors`, forces an exit with `RepeatedFormatError` (`[src/minisweagent/agents/default.py:100-112]`).
*   **Termination:** Breaks when the last message has the role `"exit"` (`[src/minisweagent/agents/default.py:122-123]`).
*   **Persistence:** Calls `self.save()` in a `finally` block after every step (`[src/minisweagent/agents/default.py:120-121]`).

Sources: `[src/minisweagent/agents/default.py:88-125]`

### step Method
The `step` method represents a single iteration of the think-act-observe cycle (`[src/minisweagent/agents/default.py:126-128]`):
```python
def step(self) -> list[dict]:
    """Query the LM, execute actions."""
    return self.execute_actions(self.query())
```
Sources: `[src/minisweagent/agents/default.py:126-128]`

### query Method
The `query` method handles communication with the `Model` provider (`[src/minisweagent/agents/default.py:130-152]`):
1.  **Limit Checks:** Verifies `n_calls`, `cost`, and `wall_time_limit_seconds` against configured thresholds, raising `LimitsExceeded` or `TimeExceeded` (`[src/minisweagent/agents/default.py:132-147]`).
2.  **Model Call:** Passes message history to `self.model.query(self.messages)` (`[src/minisweagent/agents/default.py:149]`).
3.  **Accounting:** Increments `n_calls` and updates `self.cost` (`[src/minisweagent/agents/default.py:148-150]`).

Sources: `[src/minisweagent/agents/default.py:130-152]`

### execute_actions Method
Processes the model's response (`[src/minisweagent/agents/default.py:154-158]`):
1.  **Action Execution:** Extracts actions from `message["extra"]["actions"]` and runs them via `self.env.execute(action)` (`[src/minisweagent/agents/default.py:156]`).
2.  **Observation Generation:** Converts outputs into messages via `self.model.format_observation_messages` (`[src/minisweagent/agents/default.py:157]`).

Sources: `[src/minisweagent/agents/default.py:154-157]`

---

## Message Handling and Serialization

### Template System
Prompts are rendered using Jinja2 (`[src/minisweagent/agents/default.py:66-67]`). Variables are merged hierarchically via `get_template_vars()` (`[src/minisweagent/agents/default.py:52-64]`):
1. Agent config fields (`self.config.model_dump()`).
2. Environment template variables (`self.env.get_template_vars()`).
3. Model template variables (`self.model.get_template_vars()`).
4. Run-time metrics (`n_model_calls`, `model_cost`, `elapsed_seconds`).
5. Task-specific variables and `extra_template_vars`.

### Serialization and Saving
The `serialize` method produces a JSON-compatible nested dictionary containing the agent state and history (`[src/minisweagent/agents/default.py:159-174]`).

```mermaid
graph LR
    subgraph "serialize() Data Structure"
        INFO[""info object""] --> STATS[""model_stats<br/>(instance_cost, api_calls)""]
        INFO --> CONF[""config<br/>(agent type, params)""]
        INFO --> EXIT[""exit_status & submission""]
        MSGS[""messages list""]
        TRAJ[""trajectory_format: 'mini-swe-agent-1.1'""]
    end
    
    DA[""DefaultAgent""] -- serialize() --> INFO
    DA -- serialize() --> MSGS
    M[""Model""] -- serialize() --> INFO
    E[""Environment""] -- serialize() --> INFO
```

Sources: `[src/minisweagent/agents/default.py:159-174]`

---

## Exception Handling and Flow Control

The agent uses exceptions inheriting from `InterruptAgentFlow` to manage control flow (`[docs/advanced/control_flow.md:93-110]`):

| Exception | Role | Handling in `run()` |
|-----------|------|---------------------|
| `Submitted` | Terminal success | Raised when completion magic string is detected. Adds exit message, breaks loop `[docs/advanced/control_flow.md:96-104]` |
| `LimitsExceeded` | Terminal failure | Raised when step or cost limits are hit `[docs/advanced/control_flow.md:106]` |
| `TimeExceeded` | Terminal failure | Subclass of `LimitsExceeded` for wall-clock time limits `[src/minisweagent/agents/default.py:140-147]` |
| `FormatError` | Recoverable error | Raised when LM output cannot be parsed. Increments `n_consecutive_format_errors` `[src/minisweagent/agents/default.py:100-112]` |
| `UserInterruption`| Terminal/Manual | Triggered by user interaction `[docs/advanced/control_flow.md:109]` |

Uncaught exceptions are handled by `handle_uncaught_exception`, which records traces and status in an exit message before re-raising (`[src/minisweagent/agents/default.py:74-86]`).

Sources: `[src/minisweagent/agents/default.py:74-123]`, `[docs/advanced/control_flow.md:93-121]`

---

## Code Entity Association

This diagram maps conceptual architecture terms to their corresponding symbols in `DefaultAgent`.

```mermaid
graph TD
    subgraph "Natural Language Concept"
        C1[""The Agent Loop""]
        C2[""Prompting""]
        C3[""Accounting""]
        C4[""Saving Progress""]
        C5[""Linear History""]
    end

    subgraph "Code Entity Space"
        E1[""DefaultAgent.run()""]
        E2[""DefaultAgent._render_template()""]
        E3[""DefaultAgent.cost & DefaultAgent.n_calls""]
        E4[""DefaultAgent.save()""]
        E5[""DefaultAgent.messages""]
    end

    C1 <---> E1
    C2 <---> E2
    C3 <---> E3
    C4 <---> E4
    C5 <---> E5
```

Sources: `[src/minisweagent/agents/default.py:38-174]`

---

# Page: InteractiveAgent

# InteractiveAgent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/agents/interactive.py](src/minisweagent/agents/interactive.py)
- [src/minisweagent/agents/utils/__init__.py](src/minisweagent/agents/utils/__init__.py)
- [src/minisweagent/agents/utils/prompt_user.py](src/minisweagent/agents/utils/prompt_user.py)
- [src/minisweagent/run/utilities/config.py](src/minisweagent/run/utilities/config.py)
- [tests/agents/test_interactive.py](tests/agents/test_interactive.py)

</details>



The `InteractiveAgent` extends `DefaultAgent` to enable human-in-the-loop operation with three interaction modes: human command input, action confirmation, and autonomous execution. It provides a command-line interface where users can interactively control agent behavior, confirm or reject proposed actions, and switch between operational modes during execution.

## Class Overview

`InteractiveAgent` is defined in [src/minisweagent/agents/interactive.py:33]() and inherits from `DefaultAgent` [src/minisweagent/agents/default.py:72](). It overrides key methods to inject user interaction points into the agent control loop.

```mermaid
graph TB
    subgraph "Class Hierarchy"
        DefaultAgent["DefaultAgent<br/>(autonomous)"]
        InteractiveAgent["InteractiveAgent<br/>(human-in-the-loop)"]
        DefaultAgent --> InteractiveAgent
    end
    
    subgraph "External Dependencies"
        Console["rich.console.Console"]
        prompt_session["minisweagent.agents.utils.prompt_user.prompt_session"]
    end
    
    subgraph "Configuration"
        InteractiveAgentConfig["InteractiveAgentConfig<br/>mode, whitelist_actions, confirm_exit"]
    end
    
    InteractiveAgent --> Console
    InteractiveAgent --> prompt_session
    InteractiveAgent --> InteractiveAgentConfig
```

**Sources:** [src/minisweagent/agents/interactive.py:24-37](), [src/minisweagent/agents/default.py:72]()

## Configuration

The `InteractiveAgentConfig` dataclass extends `AgentConfig` with three additional fields:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `mode` | `Literal["human", "confirm", "yolo"]` | `"confirm"` | Operational mode controlling action execution |
| `whitelist_actions` | `list[str]` | `[]` | Regex patterns for actions that bypass confirmation |
| `confirm_exit` | `bool` | `True` | Whether to confirm when agent signals completion |

**Sources:** [src/minisweagent/agents/interactive.py:24-31]()

## Operational Modes

The agent operates in one of three modes, switchable at runtime via slash commands defined in `_MODE_COMMANDS_MAPPING` [src/minisweagent/agents/interactive.py:34]():

### Mode Definitions

```mermaid
stateDiagram-v2
    [*] --> confirm: default
    
    confirm --> human: "/u command"
    confirm --> yolo: "/y command"
    
    human --> confirm: "/c command"
    human --> yolo: "/y command"
    
    yolo --> confirm: "/c command"
    yolo --> human: "/u command"
    
    state confirm {
        [*] --> QueryLLM
        QueryLLM --> AskConfirmation
        AskConfirmation --> Execute: "user confirms"
        AskConfirmation --> QueryLLM: "user rejects"
        Execute --> [*]
    }
    
    state human {
        [*] --> PromptUser
        PromptUser --> Execute: "user types command"
        Execute --> [*]
    }
    
    state yolo {
        [*] --> QueryLLM
        QueryLLM --> Execute: "auto-execute"
        Execute --> [*]
    }
```

**Mode Behavior:**

- **`confirm`**: LLM proposes actions; user confirms or rejects each action (unless whitelisted) [src/minisweagent/agents/interactive.py:3-7](), [src/minisweagent/agents/interactive.py:124-132]().
- **`human`**: User types commands directly into the prompt; LLM is not queried for actions [src/minisweagent/agents/interactive.py:60-71]().
- **`yolo`**: LLM proposes actions that execute immediately without confirmation [src/minisweagent/agents/interactive.py:124-132]().

**Sources:** [src/minisweagent/agents/interactive.py:3-7](), [src/minisweagent/agents/interactive.py:34](), [src/minisweagent/agents/interactive.py:60-71](), [src/minisweagent/agents/interactive.py:124-132]()

## Method Overrides

### add_messages Override
[src/minisweagent/agents/interactive.py:43-56]()

Extends the base method to print messages to the console using `rich.console.Console`. It displays the current step number (`self.n_calls`) and total session cost (`self.cost`) in the header for assistant messages [src/minisweagent/agents/interactive.py:49]().

### query Override
[src/minisweagent/agents/interactive.py:58-94]()

Modifies LLM querying behavior:
1. **Human Mode**: If `self.config.mode == "human"`, it bypasses the LLM and prompts the user for a bash command using `_prompt_and_handle_slash_commands` [src/minisweagent/agents/interactive.py:60-61]().
2. **Limit Handling**: Catches `LimitsExceeded` exceptions. If stdin is interactive [src/minisweagent/agents/interactive.py:81](), it allows the user to manually increase `step_limit` and `cost_limit` to resume execution [src/minisweagent/agents/interactive.py:92-93]().

### step Override
[src/minisweagent/agents/interactive.py:109-122]()

Wraps the base `step()` method to handle `KeyboardInterrupt` (`Ctrl+C`). When interrupted, it prompts the user for a comment or command and raises a `UserInterruption` exception via `_interrupt` [src/minisweagent/agents/interactive.py:122]().

### execute_actions Override
[src/minisweagent/agents/interactive.py:124-139]()

Injects a confirmation step before execution. It calls `_ask_confirmation_or_interrupt` [src/minisweagent/agents/interactive.py:130](), which checks if any of the proposed commands require confirmation based on the `mode` and `whitelist_actions`. It uses a `try/finally` block to ensure observation messages are formatted even if execution is interrupted [src/minisweagent/agents/interactive.py:135-139]().

### _check_for_new_task_or_submit
[src/minisweagent/agents/interactive.py:144-151]()

Called when the agent attempts to finish (via `Submitted` exception). If `confirm_exit` is enabled [src/minisweagent/agents/interactive.py:146](), it prompts the user to either quit (Enter) or provide a new task to continue the trajectory [src/minisweagent/agents/interactive.py:149]().

**Sources:** [src/minisweagent/agents/interactive.py:43-151]()

## Slash Command Handling

The `_prompt_and_handle_slash_commands` method manages runtime state changes based on the `_MODE_COMMANDS_MAPPING` [src/minisweagent/agents/interactive.py:34]():

| Command | Mode / Action | Implementation |
|---------|---------------|----------------|
| `/h` | Show help | Displays available commands and current mode |
| `/y` | Switch to YOLO | Sets `self.config.mode = "yolo"` |
| `/c` | Switch to Confirm | Sets `self.config.mode = "confirm"` |
| `/u` | Switch to Human | Sets `self.config.mode = "human"` |

**Sources:** [src/minisweagent/agents/interactive.py:34](), [src/minisweagent/agents/interactive.py:61](), [src/minisweagent/agents/interactive.py:115]()

## Control Flow Diagram

This diagram bridges the Natural Language interaction with the code entities in `InteractiveAgent`.

```mermaid
sequenceDiagram
    participant User
    participant IA as InteractiveAgent
    participant LLM as LitellmModel
    participant Env as LocalEnvironment
    
    Note over IA: "mode = 'confirm'"
    
    loop Agent Loop
        IA->>IA: "step() [interactive.py:109]"
        IA->>IA: "query() [interactive.py:58]"
        IA->>LLM: "model.query(messages)"
        LLM-->>IA: "Assistant Message (Actions)"
        
        IA->>IA: "execute_actions(message) [interactive.py:124]"
        IA->>IA: "_ask_confirmation_or_interrupt() [interactive.py:130]"
        IA->>User: "prompt_session.prompt()"
        
        alt User Confirms (Enter)
            User-->>IA: ""
            IA->>Env: "env.execute(action)"
        else User Rejects with Comment
            User-->>IA: "Don't delete that file"
            IA->>IA: "_interrupt(comment) [interactive.py:40]"
            Note over IA: "Raises UserInterruption"
        else User Switches Mode (/y)
            User-->>IA: "/y"
            Note over IA: "config.mode = 'yolo'"
            IA->>Env: "env.execute(action)"
        end
    end
```

**Sources:** [src/minisweagent/agents/interactive.py:40-132](), [src/minisweagent/agents/interactive.py:58-109]()

---

# Page: Model Integration

# Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models/quickstart.md](docs/models/quickstart.md)
- [docs/reference/models/litellm_response_toolcall.md](docs/reference/models/litellm_response_toolcall.md)
- [docs/reference/models/overview.md](docs/reference/models/overview.md)
- [docs/reference/models/portkey.md](docs/reference/models/portkey.md)
- [src/minisweagent/models/README.md](src/minisweagent/models/README.md)
- [src/minisweagent/models/__init__.py](src/minisweagent/models/__init__.py)
- [tests/models/test_init.py](tests/models/test_init.py)

</details>



The purpose of this section is to provide a high-level overview of the model integration system in mini-SWE-agent. The codebase abstracts language model providers behind a unified protocol-based interface (`Model`), decoupling the core agent loop from specific LLM APIs. This allows agents to interact with virtually any LLM provider, ranging from direct API integrations and cloud gateways to local model endpoints.

For deep technical details, configuration parameters, and implementation specifics, refer to the child pages linked throughout this section.

## Model Protocol and Architecture

All model implementations adhere to a shared protocol that defines how messages are sent, formatted, and tracked [src/minisweagent/models/__init__.py:10-10](). The core method `query` accepts message histories and returns generated content along with metadata [src/minisweagent/models/litellm_model.py:81-105]().

**Model Integration Architecture**

```mermaid
graph TB
    subgraph "Model Integration [minisweagent.models]"
        GET_MODEL["get_model(input_model_name, config)<br/>src/minisweagent/models/__init__.py"]
        GET_CLASS["get_model_class()<br/>src/minisweagent/models/__init__.py"]
        STATS["GLOBAL_MODEL_STATS<br/>src/minisweagent/models/__init__.py"]
    end
    
    subgraph "Model Implementations"
        LITELLM["LitellmModel<br/>src/minisweagent/models/litellm_model.py"]
        OR["OpenRouterModel<br/>src/minisweagent/models/openrouter_model.py"]
        PORTKEY["PortkeyModel<br/>src/minisweagent/models/portkey_model.py"]
        REQ["RequestyModel<br/>src/minisweagent/models/requesty_model.py"]
    end
    
    GET_MODEL --> GET_CLASS
    GET_CLASS --> LITELLM
    GET_CLASS --> OR
    GET_CLASS --> PORTKEY
    GET_CLASS --> REQ
    
    LITELLM --> STATS
    OR --> STATS
    PORTKEY --> STATS
    REQ --> STATS
```

Sources: [src/minisweagent/models/__init__.py:10-113](), [src/minisweagent/models/litellm_model.py:49-105]()

---

## 4.3.1 Overview and Model Selection

Model selection is managed by the `get_model` factory function and name resolution logic [src/minisweagent/models/__init__.py:45-75](). Model naming conventions typically require specifying the provider prefix (e.g., `anthropic/claude-...` or `openai/...`) so that downstream libraries can correctly route the requests. The system resolves model names through explicit parameters, configuration files, and environment variables with strict precedence [tests/models/test_init.py:10-47]().

For details, see [Overview and Model Selection](#4.3.1).

Sources: [src/minisweagent/models/__init__.py:45-75](), [tests/models/test_init.py:10-47]()

---

## 4.3.2 LitellmModel

`LitellmModel` serves as the primary model implementation, leveraging the `litellm` library to grant access to over 100 providers using a unified completion interface [docs/reference/models/overview.md:9-9](). It manages robust query execution, handles structured request formatting, and implements retry mechanisms for transient API failures.

For details, see [LitellmModel](#4.3.2).

Sources: [src/minisweagent/models/litellm_model.py:49-105](), [docs/reference/models/overview.md:9-9]()

---

## 4.3.3 Other Model Providers

Beyond standard LiteLLM bindings, the system supports specialized aggregators and gateways such as `OpenRouterModel`, `PortkeyModel`, and `RequestyModel` [src/minisweagent/models/__init__.py:78-89](). It also provides text-based regex parsing variants and response API wrappers to accommodate models requiring distinct invocation patterns or endpoint structures.

For details, see [Other Model Providers](#4.3.3).

Sources: [src/minisweagent/models/__init__.py:78-89]()

---

## 4.3.4 Action Parsing Strategies

Agents interact with models through different action parsing strategies depending on the backend capabilities [docs/reference/models/overview.md:7-12](). These include native tool/function calling, the OpenAI Responses API for advanced reasoning, and text-based regex parsing for models lacking native tool support. Utility functions also handle content modalities and cache-control configurations.

For details, see [Action Parsing Strategies](#4.3.4).

Sources: [docs/reference/models/overview.md:7-12]()

---

## 4.3.5 Cost Tracking

Model usage and expenditures are globally monitored via the `GlobalModelStats` class and its `GLOBAL_MODEL_STATS` singleton instance [src/minisweagent/models/__init__.py:13-42](). Thread-safe hooks accumulate invocation costs across parallel agent tasks [src/minisweagent/models/__init__.py:25-31](), enforcing global cost and call limits defined through environment variables.

For details, see [Cost Tracking](#4.3.5).

Sources: [src/minisweagent/models/__init__.py:13-42]()

---

# Page: Overview and Model Selection

# Overview and Model Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/data/all_models.txt](docs/data/all_models.txt)
- [docs/models/local_models.md](docs/models/local_models.md)
- [docs/models/quickstart.md](docs/models/quickstart.md)
- [docs/models/troubleshooting.md](docs/models/troubleshooting.md)
- [src/minisweagent/models/__init__.py](src/minisweagent/models/__init__.py)
- [tests/models/test_init.py](tests/models/test_init.py)

</details>



This page provides an overview of the model integration system in mini-SWE-agent and explains how to select and configure models. The system supports a variety of model classes across multiple API providers (LiteLLM, OpenRouter, Portkey, Requesty), each implementing different interaction paradigms with language models.

For detailed documentation of specific model implementations, see [src/minisweagent/models/litellm_model.py]() (LitellmModel), other providers, action parsing strategies, and cost tracking.

## Model Architecture Overview

The model integration system abstracts multiple LLM providers through a protocol-based design. The `get_model` factory is the central entry point for instantiating these classes.

**Model Class Hierarchy**
```mermaid
graph TB
    subgraph "LiteLLM Provider"
        LitellmToolcall["LitellmModel<br/>(default)"]
        LitellmResponse["LitellmResponseModel"]
        LitellmText["LitellmTextbasedModel"]
    end
    
    subgraph "OpenRouter Provider"
        OpenRouterToolcall["OpenRouterModel"]
        OpenRouterResponse["OpenRouterResponseModel"]
        OpenRouterText["OpenRouterTextbasedModel"]
    end
    
    subgraph "Portkey Provider"
        PortkeyToolcall["PortkeyModel"]
        PortkeyResponse["PortkeyResponseAPIModel"]
    end
    
    subgraph "Requesty Provider"
        RequestyToolcall["RequestyModel"]
    end
    
    subgraph "Test Models"
        DeterministicModel["DeterministicModel"]
    end
    
    ModelProtocol["Model Protocol<br/>query()<br/>format_message()<br/>format_observation_messages()"]
    
    LitellmToolcall -.implements.-> ModelProtocol
    LitellmResponse -.implements.-> ModelProtocol
    LitellmText -.implements.-> ModelProtocol
    OpenRouterToolcall -.implements.-> ModelProtocol
    OpenRouterResponse -.implements.-> ModelProtocol
    OpenRouterText -.implements.-> ModelProtocol
    PortkeyToolcall -.implements.-> ModelProtocol
    PortkeyResponse -.implements.-> ModelProtocol
    RequestyToolcall -.implements.-> ModelProtocol
    DeterministicModel -.implements.-> ModelProtocol
```

**Key Characteristics:**
- **LiteLLM**: Primary provider supporting 100+ models through a unified API. It is the default implementation [src/minisweagent/models/__init__.py:110-113]().
- **OpenRouter**: Multi-provider routing with specialized classes for Tool Calling, Responses API, and Text-based parsing [src/minisweagent/models/__init__.py:82-84]().
- **Portkey**: Gateway with monitoring and observability features [src/minisweagent/models/__init__.py:85-86]().
- **Deterministic**: A mock model used primarily for testing and reproducing trajectories [src/minisweagent/models/__init__.py:88]().

Sources: [src/minisweagent/models/__init__.py:78-89](), [src/minisweagent/models/__init__.py:110-113]()

## Model Naming Conventions

Mini-SWE-agent generally follows the `provider/model-name` naming convention, which is passed directly to the underlying provider (usually LiteLLM).

| Provider Prefix | Example | Description |
|----------------|---------|-------------|
| `anthropic/` | `anthropic/claude-3-5-sonnet-20241022` | Anthropic models via LiteLLM |
| `openai/` | `openai/gpt-4o`, `openai/gpt-5-mini` | OpenAI models via LiteLLM |
| `google/` | `google/gemini-2.5-pro` | Google models via LiteLLM |
| `deepseek/` | `deepseek/deepseek-chat` | DeepSeek models via LiteLLM |

**Recommended Models:**
- **Standard**: `anthropic/claude-opus-4-6-20260205` [docs/models/quickstart.md:96]().
- **Reasoning**: `openai/gpt-5-mini` with `reasoning_effort` set to `high` [docs/models/quickstart.md:140-143]().

Sources: [docs/models/quickstart.md:79-101](), [docs/models/quickstart.md:134-148]()

## The get_model Factory

The `get_model()` function [src/minisweagent/models/__init__.py:45-62]() is the primary way to initialize a model object from user input or configuration files.

**Model Factory Resolution Flow**
```mermaid
graph TD
    Start["get_model(input_model_name, config)"] --> ResolveName["get_model_name()"]
    ResolveName --> DeepCopy["Deep Copy Config"]
    DeepCopy --> GetClass["get_model_class()"]
    
    subgraph "Class Resolution Logic"
        GetClass --> MappingCheck{"In _MODEL_CLASS_MAPPING?"}
        MappingCheck -- "Yes" --> MapPath["Resolve Import Path"]
        MappingCheck -- "No" --> PathCheck{"Is Import Path?"}
        PathCheck -- "Yes" --> Import["importlib.import_module"]
        PathCheck -- "No" --> DefaultClass["Default: LitellmModel"]
    end
    
    MapPath --> Instantiate["Instantiate Model Class"]
    Import --> Instantiate
    DefaultClass --> Instantiate
    
    Instantiate --> CacheCheck{"Is Anthropic Model?"}
    CacheCheck -- "Yes" --> SetCache["set_cache_control='default_end'"]
    SetCache --> Return["Return Model Instance"]
    CacheCheck -- "No" --> Return
```

### Model Name Resolution Precedence
The `get_model_name()` function [src/minisweagent/models/__init__.py:65-75]() follows this priority:
1. **Explicit Argument**: `input_model_name` passed to the function [tests/models/test_init.py:14-17]().
2. **Configuration**: `config["model_name"]` [tests/models/test_init.py:19-22]().
3. **Environment**: `MSWEA_MODEL_NAME` environment variable [tests/models/test_init.py:24-27]().
4. **Fallback**: Raises `ValueError` prompting user to run `mini-extra config setup` [src/minisweagent/models/__init__.py:75]().

### Model Class Mapping
The `_MODEL_CLASS_MAPPING` dictionary [src/minisweagent/models/__init__.py:78-89]() maps shortcut strings to full Python import paths:

| Shortcut | Implementation Class |
|----------|----------------------|
| `litellm` | `LitellmModel` |
| `litellm_textbased` | `LitellmTextbasedModel` |
| `litellm_response` | `LitellmResponseModel` |
| `openrouter` | `OpenRouterModel` |
| `portkey` | `PortkeyModel` |
| `portkey_response` | `PortkeyResponseAPIModel` |
| `requesty` | `RequestyModel` |
| `deterministic` | `DeterministicModel` |

Sources: [src/minisweagent/models/__init__.py:45-62](), [src/minisweagent/models/__init__.py:65-75](), [src/minisweagent/models/__init__.py:78-89](), [src/minisweagent/models/__init__.py:92-113](), [tests/models/test_init.py:10-46]()

## Advanced Configuration

### Special Handling for Anthropic
If a model name contains "anthropic", "sonnet", "opus", or "claude", the factory automatically enables prompt caching by setting `set_cache_control` to `"default_end"` [src/minisweagent/models/__init__.py:55-61](). This significantly reduces costs for long-running agent trajectories.

Sources: [src/minisweagent/models/__init__.py:55-61]()

### Local Models and Custom Registries
To use local models (e.g., via vLLM or Ollama), users typically configure the `model_kwargs` in their YAML config [docs/models/quickstart.md:186-192]():

```yaml
model:
  model_name: "my-local-model"
  model_kwargs:
    custom_llm_provider: "openai"
    api_base: "https://..."
```

Sources: [docs/models/quickstart.md:186-192]()

### Global Statistics and Limits
The `GlobalModelStats` class [src/minisweagent/models/__init__.py:13-40]() tracks total costs and call counts across the entire process lifetime. It can enforce limits via environment variables:
- `MSWEA_GLOBAL_COST_LIMIT`: Maximum USD allowed before raising `RuntimeError` [src/minisweagent/models/__init__.py:20]().
- `MSWEA_GLOBAL_CALL_LIMIT`: Maximum number of API calls allowed [src/minisweagent/models/__init__.py:21]().

The `GLOBAL_MODEL_STATS` instance [src/minisweagent/models/__init__.py:42]() is used globally to ensure budget compliance during multi-step runs.

Sources: [src/minisweagent/models/__init__.py:13-42](), [tests/models/test_init.py:142-154]()

---

# Page: LitellmModel

# LitellmModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/models/litellm_model.py](src/minisweagent/models/litellm_model.py)
- [src/minisweagent/models/openrouter_model.py](src/minisweagent/models/openrouter_model.py)
- [src/minisweagent/models/portkey_model.py](src/minisweagent/models/portkey_model.py)
- [src/minisweagent/models/utils/retry.py](src/minisweagent/models/utils/retry.py)
- [tests/models/test_actions_toolcall.py](tests/models/test_actions_toolcall.py)
- [tests/models/test_anthropic_model_integration.py](tests/models/test_anthropic_model_integration.py)
- [tests/models/test_litellm_model.py](tests/models/test_litellm_model.py)
- [tests/models/test_portkey_model.py](tests/models/test_portkey_model.py)

</details>



The `LitellmModel` class is the primary model implementation in `mini-swe-agent`, providing a unified interface to interact with any LLM provider supported by the [litellm](https://github.com/BerriAI/litellm) library. This abstraction layer handles API calls, retry logic, cost calculation, tool-call parsing, and custom model registration.

Sources: [src/minisweagent/models/litellm_model.py:49-49](), [src/minisweagent/models/litellm_model.py:64-106]()

## Configuration

The `LitellmModelConfig` class defines the configuration parameters for `LitellmModel` using Pydantic:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name` | `str` | Required | LLM model identifier (e.g., `anthropic/claude-3-5-sonnet-20241022`) [src/minisweagent/models/litellm_model.py:27-29]() |
| `model_kwargs` | `dict` | `{}` | Additional arguments passed to `litellm.completion` (e.g., `temperature`) [src/minisweagent/models/litellm_model.py:30-31]() |
| `litellm_model_registry` | `Path \| str \| None` | `LITELLM_MODEL_REGISTRY_PATH` | Path to JSON file for cost tracking and model metadata [src/minisweagent/models/litellm_model.py:32-33]() |
| `set_cache_control` | `Literal["default_end"] \| None` | `None` | Set explicit cache control markers for Anthropic models [src/minisweagent/models/litellm_model.py:34-35]() |
| `cost_tracking` | `str` | `"default"` | Mode for cost tracking: `"default"` or `"ignore_errors"` [src/minisweagent/models/litellm_model.py:36-37]() |
| `format_error_template` | `str` | `"{{ error }}"` | Template used when the LM's output is not in the expected format [src/minisweagent/models/litellm_model.py:38-39]() |
| `observation_template` | `str` | (Jinja2 template) | Template used to render command execution results back to the LLM [src/minisweagent/models/litellm_model.py:40-44]() |
| `multimodal_regex` | `str` | `""` | Regex to extract multimodal content (e.g., images) [src/minisweagent/models/litellm_model.py:45-46]() |

Sources: [src/minisweagent/models/litellm_model.py:27-46]()

## Architecture Overview

Title: LitellmModel Architecture and Data Flow

```mermaid
graph TB
    subgraph "Configuration_Layer"
        LitellmModelConfig["LitellmModelConfig"] --> LitellmModel["LitellmModel.__init__"]
        RegistryFile["RegistryFile"] -- "json.loads" --> RegisterModel["litellm.utils.register_model"]
    end
    
    subgraph "Execution_Layer"
        LitellmModel --> QueryMethod["LitellmModel.query"]
        QueryMethod -- "retry" --> RetryWrapper["retry()"]
        RetryWrapper --> InternalQuery["LitellmModel._query"]
        InternalQuery --> LiteLLMCompletion["litellm.completion"]
        LiteLLMCompletion -- "API Request" --> LLMProvider["LLM_Provider"]
    end
    
    subgraph "Post_Processing_Layer"
        LLMProvider -- "Response" --> ParseActions["LitellmModel._parse_actions"]
        LLMProvider -- "Usage" --> CalcCost["LitellmModel._calculate_cost"]
        CalcCost --> GlobalStats["GLOBAL_MODEL_STATS"]
    end

    subgraph "Data_Space_Mapping"
        AgentMessages["Agent_Messages"] --> PrepareMsg["LitellmModel._prepare_messages_for_api"]
        PrepareMsg --> ReorderBlocks["_reorder_anthropic_thinking_blocks"]
        ReorderBlocks --> CacheCtrl["set_cache_control"]
        CacheCtrl --> FinalPayload["API_Payload"]
    end
```

This diagram bridges natural language configuration concepts to the underlying code entities in `src/minisweagent/models/litellm_model.py`, illustrating how configuration, message preparation, execution, and post-processing interact.

Sources: [src/minisweagent/models/litellm_model.py:27-135]()

## Initialization and Model Registry

The `__init__` method initializes the configuration object via `config_class` and optionally registers custom models with `litellm` if `litellm_model_registry` is provided as a valid file path:

```python
def __init__(self, *, config_class: Callable = LitellmModelConfig, **kwargs):
    self.config = config_class(**kwargs)
    if self.config.litellm_model_registry and Path(self.config.litellm_model_registry).is_file():
        litellm.utils.register_model(json.loads(Path(self.config.litellm_model_registry).read_text()))
```

The model registry enables using local or custom LLM endpoints by defining pricing and metadata, allowing `LitellmModel` to calculate costs for models not natively known to `litellm`.

Sources: [src/minisweagent/models/litellm_model.py:59-63]()

## Query Execution and Retry Logic

The `query` method orchestrates the request cycle, including message preparation, API execution with retries, cost accounting, and tool-call parsing.

### Message Preparation
Before sending messages to the API, `LitellmModel` executes `_prepare_messages_for_api`:
1. **Extra Field Stripping**: Filters out the internal `extra` metadata dictionary from each message [src/minisweagent/models/litellm_model.py:76-77]().
2. **Anthropic Thinking Blocks**: Reorders thinking blocks for Anthropic models using `_reorder_anthropic_thinking_blocks` [src/minisweagent/models/litellm_model.py:78-78]().
3. **Cache Control**: Applies cache control markers via `set_cache_control` based on configuration [src/minisweagent/models/litellm_model.py:79-79]().

### Retry Mechanism
The `query` method wraps execution using the `retry` utility from `minisweagent.models.utils.retry` [src/minisweagent/models/litellm_model.py:82-83](), [src/minisweagent/models/utils/retry.py:9-25](). It aborts immediately on fatal exceptions listed in `abort_exceptions`:
- `litellm.exceptions.UnsupportedParamsError` [src/minisweagent/models/litellm_model.py:51-51]()
- `litellm.exceptions.NotFoundError` [src/minisweagent/models/litellm_model.py:52-52]()
- `litellm.exceptions.PermissionDeniedError` [src/minisweagent/models/litellm_model.py:53-53]()
- `litellm.exceptions.ContextWindowExceededError` [src/minisweagent/models/litellm_model.py:54-54]()
- `litellm.exceptions.AuthenticationError` [src/minisweagent/models/litellm_model.py:55-55]()
- `KeyboardInterrupt` [src/minisweagent/models/litellm_model.py:56-56]()

Title: Query Execution Sequence Diagram

```mermaid
sequenceDiagram
    participant DefaultAgent as "DefaultAgent"
    participant LitellmModel as "LitellmModel.query"
    participant PrepareMsg as "LitellmModel._prepare_messages_for_api"
    participant RetryUtil as "retry()"
    participant InternalQuery as "LitellmModel._query"
    participant LiteLLMCompletion as "litellm.completion"
    
    DefaultAgent->>LitellmModel: query(messages)
    LitellmModel->>PrepareMsg: _prepare_messages_for_api(messages)
    Preparemsg-->>LitellmModel: prepared_messages
    loop retry loop
        LitellmModel->>RetryUtil: attempt
        RetryUtil->>InternalQuery: _query(prepared_messages)
        InternalQuery->>LiteLLMCompletion: litellm.completion()
        LiteLLMCompletion-->>InternalQuery: response
    end
    LitellmModel->>LitellmModel: _calculate_cost(response)
    LitellmModel->>LitellmModel: _parse_actions(response)
    LitellmModel-->>DefaultAgent: message dict with extra["actions"]
```

This sequence diagram details the method calls between the agent and `LitellmModel` during a query execution cycle.

Sources: [src/minisweagent/models/litellm_model.py:50-57](), [src/minisweagent/models/litellm_model.py:76-106](), [src/minisweagent/models/utils/retry.py:9-25]()

## Action Parsing and Tool Integration

`LitellmModel` injects the `BASH_TOOL` definition into every `litellm.completion` call [src/minisweagent/models/litellm_model.py:69-71]().

### Parsing Actions
The `_parse_actions` method extracts tool calls from the API response object:
```python
def _parse_actions(self, response) -> list[dict]:
    """Parse tool calls from the response. Raises FormatError if unknown tool."""
    tool_calls = response.choices[0].message.tool_calls or []
    return parse_toolcall_actions(
        tool_calls,
        format_error_template=self.config.format_error_template,
        template_kwargs={"finish_reason": response.choices[0].finish_reason},
    )
```
It delegates validation and transformation to `parse_toolcall_actions`, which converts tool calls into standard action dictionaries (e.g., `{"command": "..."}`) or raises `FormatError` [src/minisweagent/models/litellm_model.py:128-135]().

### Formatting Observations
Execution outputs are converted back into tool result messages via `format_observation_messages`, which calls `format_toolcall_observation_messages` [src/minisweagent/models/litellm_model.py:140-153]().

Sources: [src/minisweagent/models/litellm_model.py:69-71](), [src/minisweagent/models/litellm_model.py:128-153]()

## Cost Tracking

Cost calculation occurs after each successful completion in `_calculate_cost`:
1. It queries `litellm.cost_calculator.completion_cost(response, model=self.config.model_name)` [src/minisweagent/models/litellm_model.py:108-110]().
2. If the cost is `<= 0.0`, it raises a `ValueError` [src/minisweagent/models/litellm_model.py:111-112]().
3. If `cost_tracking` is set to `"default"` and calculation fails, it logs a critical message and raises a `RuntimeError` [src/minisweagent/models/litellm_model.py:113-125](). If `cost_tracking` is `"ignore_errors"`, it defaults the cost to `0.0` [src/minisweagent/models/litellm_model.py:114-115]().
4. Successful costs are aggregated into the global singleton `GLOBAL_MODEL_STATS` [src/minisweagent/models/litellm_model.py:85-86]().

Sources: [src/minisweagent/models/litellm_model.py:85-86](), [src/minisweagent/models/litellm_model.py:108-126]()

## Comparison with Specialized Providers

While `LitellmModel` serves as the primary multi-provider model wrapper, other specialized providers implement equivalent protocols with tailored client integrations:

| Class | Client / Mechanism | Key Difference |
|-------|--------------------|----------------|
| `PortkeyModel` | `portkey_ai.Portkey` | Supports virtual keys and provider routing headers [src/minisweagent/models/portkey_model.py:81-89]() |
| `OpenRouterModel` | `requests.post` | Direct HTTP requests to OpenRouter API with custom usage parsing [src/minisweagent/models/openrouter_model.py:60-80]() |

Sources: [src/minisweagent/models/portkey_model.py:65-90](), [src/minisweagent/models/openrouter_model.py:55-80]()

---

# Page: Other Model Providers

# Other Model Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/models/extra/__init__.py](src/minisweagent/models/extra/__init__.py)
- [src/minisweagent/models/extra/roulette.py](src/minisweagent/models/extra/roulette.py)
- [src/minisweagent/models/litellm_response_model.py](src/minisweagent/models/litellm_response_model.py)
- [src/minisweagent/models/litellm_textbased_model.py](src/minisweagent/models/litellm_textbased_model.py)
- [src/minisweagent/models/openrouter_response_model.py](src/minisweagent/models/openrouter_response_model.py)
- [src/minisweagent/models/openrouter_textbased_model.py](src/minisweagent/models/openrouter_textbased_model.py)
- [src/minisweagent/models/portkey_response_model.py](src/minisweagent/models/portkey_response_model.py)
- [src/minisweagent/models/requesty_model.py](src/minisweagent/models/requesty_model.py)
- [tests/models/test_format_error_response_persistence.py](tests/models/test_format_error_response_persistence.py)

</details>



This page documents model provider implementations beyond `LitellmModel`: `OpenRouterModel`, `OpenRouterResponseModel`, `OpenRouterTextbasedModel`, `PortkeyModel`, `PortkeyResponseAPIModel`, `RequestyModel`, meta-models like `RouletteModel` and `InterleavingModel`, and specialized text-based or response API variants (`LitellmTextbasedModel`, `LitellmResponseModel`). These providers offer multi-provider routing, gateway monitoring, randomized/interleaved execution, and alternative API access patterns. All providers implement the model protocol and support bash command execution via tool calling or regex parsing.

For `LitellmModel` documentation, see [4.3.2](). For action parsing strategies and format variations, see [4.3.4](). For cost tracking mechanisms, see [4.3.5]().

## Provider Architecture

The following diagram maps high-level system concepts and natural language provider descriptions to their precise Python class and file implementations within the codebase:

Title: Model Provider Natural Language to Code Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_OpenRouter["OpenRouter API Gateway"]
        NL_Portkey["Portkey AI Gateway"]
        NL_Requesty["Requesty Routing Gateway"]
        NL_Meta["Meta Routing & Roulette"]
        NL_Responses["Stateless Responses API"]
        NL_Text["Regex Text-Based Parsing"]
    end
    
    subgraph "CodeEntitySpace"
        OR_Class["OpenRouterModel<br/>src/minisweagent/models/openrouter_model.py"]
        ORR_Class["OpenRouterResponseModel<br/>src/minisweagent/models/openrouter_response_model.py"]
        ORT_Class["OpenRouterTextbasedModel<br/>src/minisweagent/models/openrouter_textbased_model.py"]
        
        PK_Class["PortkeyModel<br/>src/minisweagent/models/portkey_model.py"]
        PKR_Class["PortkeyResponseAPIModel<br/>src/minisweagent/models/portkey_response_model.py"]
        
        RQ_Class["RequestyModel<br/>src/minisweagent/models/requesty_model.py"]
        
        Roul_Class["RouletteModel & InterleavingModel<br/>src/minisweagent/models/extra/roulette.py"]
        
        LTR_Class["LitellmResponseModel<br/>src/minisweagent/models/litellm_response_model.py"]
        LTT_Class["LitellmTextbasedModel<br/>src/minisweagent/models/litellm_textbased_model.py"]
    end
    
    NL_OpenRouter --> OR_Class
    NL_OpenRouter --> ORR_Class
    NL_OpenRouter --> ORT_Class
    
    NL_Portkey --> PK_Class
    NL_Portkey --> PKR_Class
    
    NL_Requesty --> RQ_Class
    
    NL_Meta --> Roul_Class
    
    NL_Responses --> ORR_Class
    NL_Responses --> PKR_Class
    NL_Responses --> LTR_Class
    
    NL_Text --> ORT_Class
    NL_Text --> LTT_Class
```

**Sources**: [src/minisweagent/models/openrouter_model.py:1-150](), [src/minisweagent/models/openrouter_response_model.py:1-133](), [src/minisweagent/models/openrouter_textbased_model.py:1-79](), [src/minisweagent/models/portkey_model.py:1-200](), [src/minisweagent/models/portkey_response_model.py:1-182](), [src/minisweagent/models/requesty_model.py:1-182](), [src/minisweagent/models/extra/roulette.py:1-64](), [src/minisweagent/models/litellm_response_model.py:1-98](), [src/minisweagent/models/litellm_textbased_model.py:1-48]()

## OpenRouter Integrations

OpenRouter models are implemented across three variants depending on the interaction style: `OpenRouterModel` (chat completions), `OpenRouterResponseModel` (Responses API), and `OpenRouterTextbasedModel` (regex text parsing).

### OpenRouterModel

`OpenRouterModel` makes direct HTTP POST requests to `https://openrouter.ai/api/v1/chat/completions` [src/minisweagent/models/openrouter_model.py:60](). It handles authentication via `OPENROUTER_API_KEY` and extracts cost metrics directly from response usage objects [src/minisweagent/models/openrouter_model.py:119-130]().

Title: OpenRouter API Request Flow
```mermaid
graph TB
    Start["OpenRouterModel._query(messages, **kwargs)"]
    Headers["Set Headers:<br/>Authorization: Bearer OPENROUTER_API_KEY"]
    Payload["Build Payload:<br/>model, messages, tools,<br/>usage: {include: true}"]
    Post["requests.post(url, headers, json)"]
    CheckStatus{HTTP Status}
    Success["Return response.json()"]
    Auth401["HTTP 401"]
    RateLimit429["HTTP 429"]
    
    AuthException["Raise OpenRouterAuthenticationError"]
    RateLimitException["Raise OpenRouterRateLimitError"]
    
    Start --> Headers
    Headers --> Payload
    Payload --> Post
    Post --> CheckStatus
    CheckStatus -->|200 OK| Success
    CheckStatus -->|401| Auth401
    CheckStatus -->|429| RateLimit429
    
    Auth401 --> AuthException
    RateLimit429 --> RateLimitException
```

**Sources**: [src/minisweagent/models/openrouter_model.py:63-90]()

## Portkey Implementations

The codebase provides two Portkey classes integrating with Portkey's AI gateway: `PortkeyModel` (standard chat completions) and `PortkeyResponseAPIModel` (stateless Responses API) [src/minisweagent/models/portkey_model.py:1-200](), [src/minisweagent/models/portkey_response_model.py:45-50]().

### PortkeyModel and PortkeyResponseAPIModel

* **Authentication**: Requires `PORTKEY_API_KEY` and optionally `PORTKEY_VIRTUAL_KEY` [src/minisweagent/models/portkey_model.py:73-89](), [src/minisweagent/models/portkey_response_model.py:59-72]().
* **Cost Calculation**: Uses `litellm.cost_calculator.completion_cost` with support for `litellm_model_name_override` [src/minisweagent/models/portkey_model.py:186](), [src/minisweagent/models/portkey_response_model.py:132-146]().
* **Stateless Responses API**: `PortkeyResponseAPIModel` flattens conversation histories because `previous_response_id` is not utilized [src/minisweagent/models/portkey_response_model.py:48-94]().

**Sources**: [src/minisweagent/models/portkey_model.py:65-128](), [src/minisweagent/models/portkey_response_model.py:45-121]()

## RequestyModel

`RequestyModel` communicates with the Requesty routing gateway at `https://router.requesty.ai/v1/chat/completions` [src/minisweagent/models/requesty_model.py:64]().

### Configuration and Headers

The `RequestyModelConfig` class defines parameters like `model_name`, `model_kwargs`, and `set_cache_control` [src/minisweagent/models/requesty_model.py:25-40](). HTTP requests include identifying headers:
* `HTTP-Referer`: `https://github.com/SWE-agent/mini-swe-agent` [src/minisweagent/models/requesty_model.py:71]()
* `X-Title`: `mini-swe-agent` [src/minisweagent/models/requesty_model.py:72]()

### Strict Cost Enforcement

`RequestyModel` mandates valid cost metrics in the API response. If `usage.get("cost")` evaluates to `0.0`, it raises a `RequestyAPIError` [src/minisweagent/models/requesty_model.py:124-132]().

**Sources**: [src/minisweagent/models/requesty_model.py:59-171]()

## Meta and Routing Models (Roulette and Interleaving)

The `minisweagent.models.extra.roulette` module defines meta-models that orchestrate multiple underlying models [src/minisweagent/models/extra/roulette.py:1-64]().

### RouletteModel and InterleavingModel

* `RouletteModelConfig`: Accepts a list of `model_kwargs` defining candidate model configurations [src/minisweagent/models/extra/roulette.py:9-13]().
* `RouletteModel`: Randomly selects one of the instantiated models at every query invocation using `random.choice()` [src/minisweagent/models/extra/roulette.py:15-34]().
* `InterleavingModel`: Subclasses `RouletteModel` and cycles through models sequentially based on call count modulo or an explicit integer `sequence` list [src/minisweagent/models/extra/roulette.py:46-64]().

**Sources**: [src/minisweagent/models/extra/roulette.py:1-64]()

## Alternative API & Parsing Variants

### Responses API Models

`LitellmResponseModel` [src/minisweagent/models/litellm_response_model.py:25](), `OpenRouterResponseModel` [src/minisweagent/models/openrouter_response_model.py:31](), and `PortkeyResponseAPIModel` [src/minisweagent/models/portkey_response_model.py:45]() implement the stateless Responses API pattern. These models flatten conversation history so that `response` objects from prior turns are unpacked into standard items for subsequent calls [src/minisweagent/models/litellm_response_model.py:29-38](), [src/minisweagent/models/openrouter_response_model.py:70-83](), [src/minisweagent/models/portkey_response_model.py:82-94]().

### Text-based Models

`LitellmTextbasedModel` [src/minisweagent/models/litellm_textbased_model.py:16]() and `OpenRouterTextbasedModel` [src/minisweagent/models/openrouter_textbased_model.py:27]() support backends lacking native tool-calling capabilities. They use regular expressions to parse bash commands from raw text output:
* Default regex: `r"```mswea_bash_command\s*\n(.*?)\n```"` [src/minisweagent/models/litellm_textbased_model.py:8](), [src/minisweagent/models/openrouter_textbased_model.py:19]()
* Enforces exact single-action constraints via `parse_regex_actions` [src/minisweagent/models/litellm_textbased_model.py:29-37](), [src/minisweagent/models/openrouter_textbased_model.py:60-68]()

**Sources**: [src/minisweagent/models/litellm_response_model.py:25-78](), [src/minisweagent/models/litellm_textbased_model.py:7-48](), [src/minisweagent/models/openrouter_textbased_model.py:18-79]()

## Common Patterns

### Format Error Response Persistence

All model implementations follow a strict contract: on a `FormatError`, the raw response must be persisted in the exception metadata (`e.messages[0]["extra"]["response"]`) to support trajectory inspection [tests/models/test_format_error_response_persistence.py:1-9]().

Title: FormatError Response Persistence Flow
```mermaid
graph LR
    Model["Model.query()"]
    Parse["_parse_actions(response)"]
    Error{"FormatError?"}
    Persist["e.messages[0]['extra']['response'] = response"]
    Raise["raise FormatError"]
    
    Model --> Parse
    Parse --> Error
    Error -->|Yes| Persist
    Persist --> Raise
```

**Sources**: [src/minisweagent/models/litellm_model.py:88-98](), [src/minisweagent/models/portkey_model.py:110-120](), [src/minisweagent/models/openrouter_model.py:103-109](), [tests/models/test_format_error_response_persistence.py:1-9]()

### Abort Exceptions

Each provider defines specific abort exceptions that bypass the retry loop [src/minisweagent/models/utils/retry.py:22]():

| Provider Class | Abort Exceptions |
|--------------|-----------------|
| `LitellmModel` | `UnsupportedParamsError`, `NotFoundError`, `PermissionDeniedError`, `ContextWindowExceededError`, `AuthenticationError`, `KeyboardInterrupt` [src/minisweagent/models/litellm_model.py:50-57]() |
| `OpenRouterModel` | `OpenRouterAuthenticationError`, `KeyboardInterrupt` [src/minisweagent/models/openrouter_model.py:56]() |
| `PortkeyModel` | `KeyboardInterrupt`, `TypeError`, `ValueError` [src/minisweagent/models/portkey_model.py:66]() |
| `RequestyModel` | `RequestyAuthenticationError`, `KeyboardInterrupt` [src/minisweagent/models/requesty_model.py:60]() |

**Sources**: [src/minisweagent/models/litellm_model.py:50-57](), [src/minisweagent/models/openrouter_model.py:56](), [src/minisweagent/models/portkey_model.py:66](), [src/minisweagent/models/requesty_model.py:60]()

---

# Page: Action Parsing Strategies

# Action Parsing Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/models/utils/actions_text.py](src/minisweagent/models/utils/actions_text.py)
- [src/minisweagent/models/utils/actions_toolcall.py](src/minisweagent/models/utils/actions_toolcall.py)
- [src/minisweagent/models/utils/actions_toolcall_response.py](src/minisweagent/models/utils/actions_toolcall_response.py)
- [src/minisweagent/models/utils/anthropic_utils.py](src/minisweagent/models/utils/anthropic_utils.py)
- [src/minisweagent/models/utils/cache_control.py](src/minisweagent/models/utils/cache_control.py)
- [src/minisweagent/models/utils/content_string.py](src/minisweagent/models/utils/content_string.py)
- [src/minisweagent/models/utils/openai_multimodal.py](src/minisweagent/models/utils/openai_multimodal.py)
- [tests/agents/test_multimodal.py](tests/agents/test_multimodal.py)
- [tests/models/test_anthropic_utils.py](tests/models/test_anthropic_utils.py)
- [tests/models/test_content_string.py](tests/models/test_content_string.py)

</details>



This page documents the three distinct strategies for parsing actions from LLM responses and formatting execution observations back to the model. These strategies abstract different LLM API conventions, enabling the agent code to remain provider-agnostic. Additionally, this page covers content/multimodal and cache-control utilities used across model integrations.

For information about model integration and provider implementations, see [Model Integration](#4.3). For details on how parsed actions are executed, see [Execution Environments](#4.4).

## Overview

mini-swe-agent supports three action parsing paradigms to accommodate different LLM API conventions:

| Strategy | Model Classes | Format | Use Case |
|----------|--------------|--------|----------|
| **Standard Tool Calls** | `LitellmModel`, `PortkeyModel`, `OpenRouterModel`, `RequestyModel` | OpenAI `tool_calls` array with nested `function` object | Default for most providers |
| **Responses API** | `LitellmResponseModel` | Flat `function_call` structure in output array | OpenAI's newer Responses API |
| **Text-Based** | `LitellmTextbasedModel` | Regex extraction from markdown code blocks | Legacy compatibility, mini-swe-agent v1.0 |

Each strategy consists of two components:
1. **Action Parser**: Extracts bash commands from the model's response.
2. **Observation Formatter**: Transforms execution results into messages for the model.

Sources: [src/minisweagent/models/utils/actions_toolcall.py:1-112](), [src/minisweagent/models/utils/actions_toolcall_response.py:1-140](), [src/minisweagent/models/utils/actions_text.py:1-70]()

## Standard Tool Calls Format

### Tool Definition

The standard tool calls format uses OpenAI's tool calling convention with a nested structure. The bash tool is defined in `BASH_TOOL` [src/minisweagent/models/utils/actions_toolcall.py:11-27]():

```python
BASH_TOOL = {
    "type": "function",
    "function": {
        "name": "bash",
        "description": "Execute a bash command",
        "parameters": {
            "type": "object",
            "properties": {
                "command": {
                    "type": "string",
                    "description": "The bash command to execute",
                }
            },
            "required": ["command"],
        },
    },
}
```

This tool definition is sent to the API provider (e.g., via `litellm.completion(tools=[BASH_TOOL])`) to instruct the model to respond with structured tool calls.

Sources: [src/minisweagent/models/utils/actions_toolcall.py:11-27]()

### Response Structure

The model responds with tool calls typically found in `response.choices[0].message.tool_calls`. The parsing logic expects a list of objects where each object contains a `function` with `name` and `arguments` [src/minisweagent/models/utils/actions_toolcall.py:53-63]().

### Action Parsing

The `parse_toolcall_actions()` function extracts actions from the response:

Title: Standard Toolcall Parsing Logic
```mermaid
graph TB
    Response["LLM Response<br/>choices[0].message.tool_calls"]
    ParseFunc["parse_toolcall_actions"]
    CheckEmpty{"tool_calls<br/>empty?"}
    RaiseNoTools["Raise FormatError:<br/>'No tool calls found'"]
    IterateTools["For each tool_call"]
    ParseJSON["json.loads(tool_call.function.arguments)"]
    CheckName{"function.name<br/>== 'bash'?"}
    CheckCommand{"'command'<br/>in args?"}
    RaiseError["Raise FormatError:<br/>format_error_template"]
    CreateAction["Create action dict:<br/>{command: args['command'],<br/>tool_call_id: tool_call.id}"]
    Actions["List of action dicts"]
    
    Response --> ParseFunc
    ParseFunc --> CheckEmpty
    CheckEmpty -->|Yes| RaiseNoTools
    CheckEmpty -->|No| IterateTools
    IterateTools --> ParseJSON
    ParseJSON --> CheckName
    CheckName -->|No| RaiseError
    CheckName -->|Yes| CheckCommand
    CheckCommand -->|No| RaiseError
    CheckCommand -->|Yes| CreateAction
    CreateAction --> Actions
```

The parsing logic performs validation and raises `FormatError` exceptions for invalid responses [src/minisweagent/models/utils/actions_toolcall.py:30-75]():
- No tool calls in response.
- Unknown tool name (not "bash").
- Missing or unparseable arguments.
- Missing "command" field in arguments.

Sources: [src/minisweagent/models/utils/actions_toolcall.py:30-75]()

### Observation Formatting

After executing actions, `format_toolcall_observation_messages()` creates tool result messages:

Title: Standard Toolcall Observation Flow
```mermaid
graph TB
    Actions["Actions:<br/>[{command: 'echo hi',<br/>tool_call_id: 'call_123'}]"]
    Outputs["Execution Outputs:<br/>[{output: 'hi',<br/>returncode: 0}]"]
    FormatFunc["format_toolcall_observation_messages"]
    PadOutputs["Pad outputs to match<br/>action count with<br/>not_executed placeholder"]
    ZipPairs["Zip actions with outputs"]
    RenderTemplate["Render observation_template<br/>with Jinja2"]
    CreateMsg["Create message:<br/>{role: 'tool',<br/>tool_call_id: action.tool_call_id,<br/>content: rendered_content,<br/>extra: metadata}"]
    CheckMultimodal{"multimodal_regex<br/>provided?"}
    ExpandContent["expand_multimodal_content"]
    Messages["List of tool result messages"]
    
    Actions --> FormatFunc
    Outputs --> FormatFunc
    FormatFunc --> PadOutputs
    PadOutputs --> ZipPairs
    ZipPairs --> RenderTemplate
    RenderTemplate --> CreateMsg
    CreateMsg --> CheckMultimodal
    CheckMultimodal -->|Yes| ExpandContent
    CheckMultimodal -->|No| Messages
    ExpandContent --> Messages
```

The key characteristics [src/minisweagent/models/utils/actions_toolcall.py:78-112]():
- Messages have `role: "tool"`.
- Each message includes `tool_call_id` matching the original tool call.
- If action has no `tool_call_id` (e.g., human-issued commands from `InteractiveAgent`), role becomes "user" [src/minisweagent/models/utils/actions_toolcall.py:104-108]().
- Outputs are padded with `not_executed` placeholders if execution was interrupted [src/minisweagent/models/utils/actions_toolcall.py:87-88]().

Sources: [src/minisweagent/models/utils/actions_toolcall.py:78-112]()

## OpenAI Responses API Format

### Tool Definition

The Responses API uses a flat structure without the nested `function` key, defined in `BASH_TOOL_RESPONSE_API` [src/minisweagent/models/utils/actions_toolcall_response.py:11-25]():

```python
BASH_TOOL_RESPONSE_API = {
    "type": "function",
    "name": "bash",
    "description": "Execute a bash command",
    "parameters": {
        "type": "object",
        "properties": {
            "command": {
                "type": "string",
                "description": "The bash command to execute",
            }
        },
        "required": ["command"],
    },
}
```

Sources: [src/minisweagent/models/utils/actions_toolcall_response.py:11-25]()

### Response Structure

The Responses API returns a flat `output` array containing different item types. The parsing logic filters for items where `type == "function_call"` [src/minisweagent/models/utils/actions_toolcall_response.py:72-74]().

### Action Parsing

The `parse_toolcall_actions_response()` function filters for `function_call` items:

Title: Responses API Parsing Logic
```mermaid
graph TB
    Response["Response output array<br/>[{type: 'message', ...},<br/>{type: 'function_call', ...}]"]
    ParseFunc["parse_toolcall_actions_response"]
    FilterCalls["Filter items where<br/>type == 'function_call'"]
    CheckEmpty{"Filtered list<br/>empty?"}
    RaiseNoTools["Raise FormatError<br/>in Responses API format"]
    IterateCalls["For each function_call"]
    ParseJSON["json.loads(item['arguments'])"]
    CheckName{"item['name']<br/>== 'bash'?"}
    CheckCommand{"'command'<br/>in args?"}
    RaiseError["Raise FormatError<br/>in Responses API format"]
    CreateAction["Create action dict:<br/>{command: args['command'],<br/>tool_call_id: item['call_id']}"]
    Actions["List of action dicts"]
    
    Response --> ParseFunc
    ParseFunc --> FilterCalls
    FilterCalls --> CheckEmpty
    CheckEmpty -->|Yes| RaiseNoTools
    CheckEmpty -->|No| IterateCalls
    IterateCalls --> ParseJSON
    ParseJSON --> CheckName
    CheckName -->|No| RaiseError
    CheckName -->|Yes| CheckCommand
    CheckCommand -->|No| RaiseError
    CheckCommand -->|Yes| CreateAction
    CreateAction --> Actions
```

Key differences from standard tool calls [src/minisweagent/models/utils/actions_toolcall_response.py:58-103]():
- Filters `output` array for items with `type: "function_call"`.
- Accesses `call_id`, `name`, `arguments` at the top level.
- Error messages are formatted in Responses API format with `type: "message"` structure via `_format_error_message` [src/minisweagent/models/utils/actions_toolcall_response.py:28-35]().
- Includes logic to map Responses API status to `finish_reason` (e.g., mapping `max_output_tokens` to `length`) [src/minisweagent/models/utils/actions_toolcall_response.py:45-56]().

Sources: [src/minisweagent/models/utils/actions_toolcall_response.py:28-103]()

### Observation Formatting

The `format_toolcall_observation_messages()` function in the response utility creates observations in Responses API format:

Title: Responses API Observation Flow
```mermaid
graph TB
    Actions["Actions with tool_call_id"]
    Outputs["Execution outputs"]
    FormatFunc["format_toolcall_observation_messages"]
    PadOutputs["Pad outputs to match actions"]
    ZipPairs["Zip actions with outputs"]
    RenderTemplate["Render observation_template"]
    CheckToolCallID{"Has<br/>tool_call_id?"}
    CreateFunctionOutput["Create function_call_output:<br/>{type: 'function_call_output',<br/>call_id: tool_call_id,<br/>output: content}"]
    CreateUserMsg["Create user message:<br/>{type: 'message',<br/>role: 'user',<br/>content: [{type: 'input_text',<br/>text: content}]}"]
    Messages["List of observation messages"]
    
    Actions --> FormatFunc
    Outputs --> FormatFunc
    FormatFunc --> PadOutputs
    PadOutputs --> ZipPairs
    ZipPairs --> RenderTemplate
    RenderTemplate --> CheckToolCallID
    CheckToolCallID -->|Yes| CreateFunctionOutput
    CheckToolCallID -->|No| CreateUserMsg
    CreateFunctionOutput --> Messages
    CreateUserMsg --> Messages
```

Key differences from standard format [src/minisweagent/models/utils/actions_toolcall_response.py:106-140]():
- Messages have `type: "function_call_output"` instead of `role: "tool"` [src/minisweagent/models/utils/actions_toolcall_response.py:132]().
- Use `call_id` field instead of `tool_call_id` [src/minisweagent/models/utils/actions_toolcall_response.py:133]().
- Output content is in `output` field, not `content` [src/minisweagent/models/utils/actions_toolcall_response.py:134]().
- Human-issued commands become `type: "message"` with structured content array [src/minisweagent/models/utils/actions_toolcall_response.py:136-138]().

Sources: [src/minisweagent/models/utils/actions_toolcall_response.py:106-140]()

## Text-Based Format (Legacy)

### Overview

The text-based format uses regex extraction from model responses, requiring the model to wrap commands in markdown code blocks. This was the method used in mini-swe-agent v1.0 and the original SWE-agent. **As of v2.0, tool calls are strongly recommended** [src/minisweagent/models/utils/actions_text.py:1-4]().

### Action Parsing

The `parse_regex_actions()` function extracts commands using regex:

Title: Regex Action Parsing Logic
```mermaid
graph TB
    Content["Model response content:<br/>'Here is the command:\n```mswea_bash_command\necho hello\n```'"]
    ParseFunc["parse_regex_actions"]
    RegexMatch["re.findall(action_regex, content)"]
    CountActions{"len(actions)<br/>== 1?"}
    RaiseFormat["Raise FormatError:<br/>format_error_template with<br/>n_actions and model_response"]
    CreateAction["Create action dict:<br/>{command: actions[0]}"]
    ActionList["List with single action"]
    
    Content --> ParseFunc
    ParseFunc --> RegexMatch
    RegexMatch --> CountActions
    CountActions -->|No| RaiseFormat
    CountActions -->|Yes| CreateAction
    CreateAction --> ActionList
```

Critical validation [src/minisweagent/models/utils/actions_text.py:15-40]():
- Must find **exactly one** action per response.
- Zero actions or multiple actions both raise `FormatError` [src/minisweagent/models/utils/actions_text.py:25-39]().

Sources: [src/minisweagent/models/utils/actions_text.py:15-40]()

### Observation Formatting

The `format_observation_messages()` function creates simple user messages [src/minisweagent/models/utils/actions_text.py:43-70]():

Title: Text-Based Observation Flow
```mermaid
graph TB
    Outputs["Execution outputs"]
    FormatFunc["format_observation_messages"]
    IterateOutputs["For each output"]
    RenderTemplate["Render observation_template"]
    CreateMsg["Create message:<br/>{role: 'user',<br/>content: rendered_content,<br/>extra: metadata}"]
    CheckMultimodal{"multimodal_regex<br/>provided?"}
    ExpandContent["expand_multimodal_content"]
    Messages["List of user messages"]
    
    Outputs --> FormatFunc
    FormatFunc --> IterateOutputs
    IterateOutputs --> RenderTemplate
    RenderTemplate --> CreateMsg
    CreateMsg --> CheckMultimodal
    CheckMultimodal -->|Yes| ExpandContent
    CheckMultimodal -->|No| Messages
    ExpandContent --> Messages
```

Key characteristics:
- All observation messages have `role: "user"` [src/minisweagent/models/utils/actions_text.py:57]().
- No `tool_call_id` linking.
- Each output generates one message.

Sources: [src/minisweagent/models/utils/actions_text.py:43-70]()

## Content Extraction and Multimodal Utilities

### Content Display Formatting

The system provides a utility `get_content_string()` in `src/minisweagent/models/utils/content_string.py` to extract human-readable text from these various message formats for logging and UI display [src/minisweagent/models/utils/content_string.py:32-44]().

It handles:
- Traditional chat strings [src/minisweagent/models/utils/content_string.py:49-50]().
- Multimodal content lists [src/minisweagent/models/utils/content_string.py:51-62]().
- OpenAI/LiteLLM `tool_calls` [src/minisweagent/models/utils/content_string.py:65-70]().
- Responses API `output` arrays [src/minisweagent/models/utils/content_string.py:73-85]().
- Anthropic `tool_use` and `tool_result` blocks [src/minisweagent/models/utils/content_string.py:55-60]().

Sources: [src/minisweagent/models/utils/content_string.py:32-87]()

### Multimodal Content Expansion

Multimodal content (such as images generated during command execution or supplied in the environment) is handled via `expand_multimodal_content()` in `src/minisweagent/models/utils/openai_multimodal.py` [src/minisweagent/models/utils/openai_multimodal.py:34-50](). 

The default regex pattern (`DEFAULT_MULTIMODAL_REGEX`) matches tags like:
`<MSWEA_MULTIMODAL_CONTENT><CONTENT_TYPE>image_url</CONTENT_TYPE>...url...</MSWEA_MULTIMODAL_CONTENT>` [src/minisweagent/models/utils/openai_multimodal.py:7-9](). 

This utility recursively traverses message dictionaries and lists, converting plain text containing multimodal tags into structured OpenAI/LiteLLM block lists (e.g., `{"type": "image_url", "image_url": {"url": ...}}`) [src/minisweagent/models/utils/openai_multimodal.py:34-50]().

Sources: [src/minisweagent/models/utils/openai_multimodal.py:1-50]()

## Cache Control Utilities

Cache control markers (primarily targeting Anthropic models via ephemeral prompt caching) are managed via `set_cache_control()` in `src/minisweagent/models/utils/cache_control.py` [src/minisweagent/models/utils/cache_control.py:1-67]().

- **Mode Support**: Operates in `"default_end"` mode to place cache control markers on the most recent messages [src/minisweagent/models/utils/cache_control.py:49-56]().
- **Deep Copying**: Operates on a deep copy of message history to avoid mutating original state [src/minisweagent/models/utils/cache_control.py:60]().
- **Marker Insertion**: Clears existing cache control points and applies `{"type": "ephemeral"}` metadata to eligible content blocks and entries, ensuring compatibility with tool use and message roles [src/minisweagent/models/utils/cache_control.py:19-47]().

Sources: [src/minisweagent/models/utils/cache_control.py:1-67]()

## Strategy Implementation Mapping

The following diagram maps the logical strategies to the code entities that implement them:

Title: Strategy to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        STC["Standard Tool Calls"]
        RAPI["Responses API"]
        TBR["Text-Based Regex"]
        MMC["Multimodal Content"]
        CC["Cache Control"]
    end

    subgraph "Code Entity Space"
        ATC["minisweagent.models.utils.actions_toolcall"]
        ATCR["minisweagent.models.utils.actions_toolcall_response"]
        ATX["minisweagent.models.utils.actions_text"]
        OOM["minisweagent.models.utils.openai_multimodal"]
        CAC["minisweagent.models.utils.cache_control"]
        
        PTA["parse_toolcall_actions"]
        PTAR["parse_toolcall_actions_response"]
        PRA["parse_regex_actions"]
        EMC["expand_multimodal_content"]
        SCC["set_cache_control"]
    end

    STC --> ATC
    RAPI --> ATCR
    TBR --> ATX
    MMC --> OOM
    CC --> CAC

    ATC --> PTA
    ATCR --> PTAR
    ATX --> PRA
    OOM --> EMC
    CAC --> SCC
```

Sources: [src/minisweagent/models/utils/actions_toolcall.py:30-32](), [src/minisweagent/models/utils/actions_toolcall_response.py:58-60](), [src/minisweagent/models/utils/actions_text.py:15-17](), [src/minisweagent/models/utils/openai_multimodal.py:34-36](), [src/minisweagent/models/utils/cache_control.py:49-52]()

## Error Handling and Truncation

All parsing strategies are designed to handle model output errors gracefully via `FormatError`. A key feature is the ability to distinguish between a genuine format error and a model truncation (e.g., due to `max_tokens`).

### Truncation Handling

Parsing functions accept `template_kwargs` which can include `finish_reason`. The `format_error_template` (rendered via Jinja2) can use this to provide specific feedback to the model [src/minisweagent/models/utils/actions_toolcall.py:35-38](), [src/minisweagent/models/utils/actions_toolcall_response.py:67-69]().

For example, in `parse_toolcall_actions`, if no tool calls are found but `finish_reason` is `"length"`, the error template can report that the output was cut off instead of claiming the model forgot to use a tool [src/minisweagent/models/utils/actions_toolcall.py:40-51]().

Sources: [src/minisweagent/models/utils/actions_toolcall.py:30-75](), [src/minisweagent/models/utils/actions_toolcall_response.py:58-103](), [src/minisweagent/models/utils/actions_text.py:15-40]()

---

# Page: Cost Tracking

# Cost Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models/quickstart.md](docs/models/quickstart.md)
- [src/minisweagent/models/__init__.py](src/minisweagent/models/__init__.py)
- [src/minisweagent/models/litellm_model.py](src/minisweagent/models/litellm_model.py)
- [src/minisweagent/models/openrouter_model.py](src/minisweagent/models/openrouter_model.py)
- [src/minisweagent/models/portkey_model.py](src/minisweagent/models/portkey_model.py)
- [tests/models/test_init.py](tests/models/test_init.py)

</details>



## Purpose and Scope

The cost tracking system in `mini-swe-agent` monitors and limits expenses incurred from LLM API calls. It provides two levels of tracking: per-model instance tracking for individual agent execution costs, and global tracking via a thread-safe singleton that can enforce hard limits across the entire process. This ensures that autonomous agents do not exceed predefined budgets during long-running tasks or batch evaluations.

Sources: [src/minisweagent/models/litellm_model.py:13-37](), [src/minisweagent/models/__init__.py:13-42]()

## Architecture Overview

The cost tracking system consists of a global statistics aggregator (`GlobalModelStats`) and per-model logic that calculates and reports costs after every API completion.

```mermaid
graph TB
    subgraph "Global_Space"
        GMS["GLOBAL_MODEL_STATS<br/>(GlobalModelStats)"]
        LOCK["threading.Lock"]
        ENV["Environment_Variables:<br/>MSWEA_GLOBAL_COST_LIMIT<br/>MSWEA_GLOBAL_CALL_LIMIT"]
    end
    
    subgraph "Model_Entity_Space"
        LM["LitellmModel"]
        ORM["OpenRouterModel"]
        PM["PortkeyModel"]
        DM["DeterministicModel"]
    end
    
    LM -- "add(cost)" --> GMS
    ORM -- "add(cost)" --> GMS
    PM -- "add(cost)" --> GMS
    DM -- "add(cost_per_call)" --> GMS
    
    GMS -- "reads" --> ENV
    GMS -- "protects" --> LOCK
```

Sources: [src/minisweagent/models/__init__.py:13-42](), [src/minisweagent/models/litellm_model.py:13-13](), [src/minisweagent/models/openrouter_model.py:11-11](), [src/minisweagent/models/portkey_model.py:12-12]()

## Cost Flow and Limit Enforcement

When a model performs a query, it follows a strict sequence to calculate costs and update the global state before returning the result to the agent.

```mermaid
sequenceDiagram
    participant A as "Agent"
    participant M as "LitellmModel"
    participant API as "LLM_Provider_API"
    participant G as "GLOBAL_MODEL_STATS"
    
    A->>M: query(messages)
    M->>API: _query()
    API-->>M: response (with usage data)
    
    M->>M: _calculate_cost(response)
    
    Note over M,G: Global Update Phase
    M->>G: add(cost)
    
    alt Limit Exceeded
        G-->>M: raise RuntimeError
        M-->>A: RuntimeError (Terminates Agent)
    else Within Limits
        G-->>M: success
        M-->>A: return message with extra['cost']
    end
```

Sources: [src/minisweagent/models/litellm_model.py:81-106](), [src/minisweagent/models/openrouter_model.py:97-117](), [src/minisweagent/models/portkey_model.py:104-128]()

## GlobalModelStats

The `GlobalModelStats` class is defined in `minisweagent.models` and acts as the central authority for cost enforcement [src/minisweagent/models/__init__.py:13-14](). A singleton instance `GLOBAL_MODEL_STATS` is instantiated across all model implementations to aggregate usage metrics [src/minisweagent/models/__init__.py:42-42]().

### Configuration and Limits
The stats tracker reads environment variables upon initialization:
*   `MSWEA_GLOBAL_COST_LIMIT`: Total USD budget (e.g., `0.50`) [src/minisweagent/models/__init__.py:20-20]().
*   `MSWEA_GLOBAL_CALL_LIMIT`: Total number of API requests allowed [src/minisweagent/models/__init__.py:21-21]().

### Thread-Safe Accumulation
The `add(cost)` method uses a `threading.Lock` to ensure that cost and call count updates are atomic, which is critical when multiple agents execute concurrently [src/minisweagent/models/__init__.py:19-32](). If either the cost limit or call limit is breached, `add(cost)` immediately raises a `RuntimeError`, halting execution [src/minisweagent/models/__init__.py:30-31]().

Sources: [src/minisweagent/models/__init__.py:13-42]()

## Model-Specific Cost Calculation

Different model providers return cost information in various formats. Each model class implements its own `_calculate_cost` method to normalize these values.

### LitellmModel
`LitellmModel` uses `litellm.cost_calculator.completion_cost` to determine the cost of a completion [src/minisweagent/models/litellm_model.py:108-110](). 

| Configuration Attribute | Description |
| :--- | :--- |
| `cost_tracking` | Set to `"default"` or `"ignore_errors"` via `MSWEA_COST_TRACKING` [src/minisweagent/models/litellm_model.py:36-37](). |
| `litellm_model_registry` | Path to a JSON file for registering custom model costs [src/minisweagent/models/litellm_model.py:32-33](). |

If a cost cannot be calculated, it raises a `RuntimeError` unless `cost_tracking: "ignore_errors"` is configured [src/minisweagent/models/litellm_model.py:113-125]().

### OpenRouterModel
OpenRouter provides cost data directly in the `usage` field of the response dictionary [src/minisweagent/models/openrouter_model.py:119-121]().
*   It extracts `usage.get("cost", 0.0)` [src/minisweagent/models/openrouter_model.py:120-121]().
*   If the cost is `0.0` or missing and `cost_tracking` is not set to `ignore_errors`, it raises a `RuntimeError` [src/minisweagent/models/openrouter_model.py:122-129]().

### PortkeyModel
`PortkeyModel` currently relies on `litellm` for cost calculation [src/minisweagent/models/portkey_model.py:41-44]().
*   It supports `litellm_model_name_override` in its config [src/minisweagent/models/portkey_model.py:45-49]() to handle cases where the Portkey model name differs from the string expected by `litellm`.
*   It can register additional models via `litellm_model_registry` [src/minisweagent/models/portkey_model.py:41-44]().

### DeterministicModel (Testing)
In testing scenarios, `DeterministicModel` supports manual cost specification for simulated responses via properties like `cost_per_call` [src/minisweagent/models/test_models.py:7-8]() to verify stats tracking without live API calls.

Sources: [src/minisweagent/models/litellm_model.py:32-37](), [src/minisweagent/models/litellm_model.py:108-126](), [src/minisweagent/models/openrouter_model.py:119-130](), [src/minisweagent/models/portkey_model.py:41-49](), [src/minisweagent/models/test_models.py:7-8]()

## Data Metadata and Trajectories

Calculated costs are stored in the `extra` field of the message dictionary returned by `query()`. This includes the cost for the specific call and a timestamp.

```python
# Example extra field construction in LitellmModel
message["extra"] = {
    "actions": actions,
    "response": response.model_dump(),
    **cost_output, # Contains {"cost": float}
    "timestamp": time.time(),
}
```

This metadata is persisted in trajectory files (e.g., `.traj.json`), allowing for post-run analysis of total expenditure using inspection tools.

Sources: [src/minisweagent/models/litellm_model.py:99-106](), [src/minisweagent/models/openrouter_model.py:110-117](), [src/minisweagent/models/portkey_model.py:121-128]()

---

# Page: Execution Environments

# Execution Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/environments.md](docs/advanced/environments.md)
- [docs/advanced/yaml_configuration.md](docs/advanced/yaml_configuration.md)
- [docs/reference/environments/swerex_modal.md](docs/reference/environments/swerex_modal.md)
- [docs/reference/index.md](docs/reference/index.md)
- [src/minisweagent/environments/README.md](src/minisweagent/environments/README.md)
- [src/minisweagent/environments/__init__.py](src/minisweagent/environments/__init__.py)

</details>



The environment layer provides a unified abstraction for executing bash commands across different execution backends. All environment implementations follow a consistent protocol, enabling the agent to execute commands identically whether running directly on the host machine, in Docker containers, Singularity sandboxes, or other isolation mechanisms. This page documents the common patterns and interfaces shared across all environment types.

For detailed information about specific environment implementations, see [LocalEnvironment](#4.4.1), [DockerEnvironment](#4.4.2), [SingularityEnvironment](#4.4.3), and [Other Environments](#4.4.4).

Sources: [docs/advanced/environments.md:1-32](), [src/minisweagent/environments/__init__.py:1-16]()

## Environment Protocol

All environment classes implement a common interface, typically following a duck-typed protocol that includes execution, configuration metadata, and resource management.

### Environment Interface Diagram
This diagram maps the logical "Execution Environment" concept to the specific class structures and methods used in the code.

```mermaid
classDiagram
    class "Environment" {
        <<Protocol>>
        +execute(action: dict, cwd: str, timeout: int) dict
        +get_template_vars(**kwargs) dict
        +serialize() dict
        +cleanup() void
    }
    class "LocalEnvironment" {
        +config: LocalEnvironmentConfig
        +execute(action, cwd, timeout) dict
    }
    class "DockerEnvironment" {
        +config: DockerEnvironmentConfig
        +container_id: str
        +execute(action, cwd, timeout) dict
        +cleanup() void
    }
    class "SingularityEnvironment" {
        +config: SingularityEnvironmentConfig
        +sandbox_dir: Path
        +execute(action, cwd, timeout) dict
        +cleanup() void
    }
    class "SwerexDockerEnvironment" {
        +config: SwerexDockerEnvironmentConfig
        +deployment: DockerDeployment
        +execute(action, cwd, timeout) dict
    }
    class "BubblewrapEnvironment" {
        +config: BubblewrapEnvironmentConfig
        +working_dir: Path
        +execute(action, cwd, timeout) dict
        +cleanup() void
    }
    
    "Environment" <|.. "LocalEnvironment"
    "Environment" <|.. "DockerEnvironment"
    "Environment" <|.. "SingularityEnvironment"
    "Environment" <|.. "SwerexDockerEnvironment"
    "Environment" <|.. "BubblewrapEnvironment"
```

**Core Interface Methods**

| Method | Returns | Purpose |
|--------|---------|---------|
| `execute(action, cwd, timeout)` | `dict[str, Any]` | Execute bash command and return result |
| `get_template_vars(**kwargs)` | `dict[str, Any]` | Provide variables for Jinja2 template rendering |
| `serialize()` | `dict` | Return configuration metadata for trajectory logging |
| `cleanup()` | `None` | Clean up resources (containers, sandboxes, etc.) |

The `execute()` method always returns a dictionary containing the command's standard output (merged with stderr) and the exit status.

Sources: [src/minisweagent/environments/local.py:19-54](), [src/minisweagent/environments/docker.py:45-138](), [src/minisweagent/environments/singularity.py:37-119](), [src/minisweagent/environments/extra/swerex_docker.py:22-55](), [src/minisweagent/environments/extra/bubblewrap.py:69-117]()

## Configuration Structure

Each environment type uses a corresponding `*Config` Pydantic model to manage its settings. These configuration classes follow a consistent pattern for defining execution parameters.

**Common Configuration Fields**

| Field | Type | Purpose | Default |
|-------|------|---------|---------|
| `cwd` | `str` | Working directory for commands | `""` (usually defaults to `/` or `os.getcwd()`) |
| `timeout` | `int` | Command execution timeout in seconds | `30` |
| `env` | `dict[str, str]` | Environment variables to set | `{}` |

**Container-Specific Fields**

| Field | Type | Purpose | Environments |
|-------|------|---------|--------------|
| `image` | `str` | Container image name/path | Docker, Singularity, SwerexDocker |
| `forward_env` | `list[str]` | Host env vars to forward | Docker, Singularity |
| `executable` | `str` | Path to container runtime binary | Docker, Singularity, Bubblewrap |

The configuration objects are instantiated via `**kwargs` in the environment constructor, allowing flexible initialization from YAML files.

Sources: [src/minisweagent/environments/local.py:13-16](), [src/minisweagent/environments/docker.py:15-43](), [src/minisweagent/environments/singularity.py:18-35](), [src/minisweagent/environments/extra/swerex_docker.py:12-19](), [src/minisweagent/environments/extra/bubblewrap.py:29-66]()

## Execution Flow

All environments follow a stateless execution pattern. Instead of maintaining an interactive shell session, each `execute` call triggers a fresh `subprocess.run` (or equivalent) call.

### Natural Language to Code Entity Mapping: Execution
This diagram shows how a "Command Execution" request moves from the Agent through the Environment implementation into the host OS.

```mermaid
sequenceDiagram
    participant A as "Agent (DefaultAgent)"
    participant E as "Environment (e.g. DockerEnvironment)"
    participant S as "Subprocess (subprocess.run)"
    participant C as "Container / Sandbox"
    
    A->>E: execute({"command": "ls"}, cwd="/app")
    Note over E: Construct command array
    
    alt Local Path
        E->>S: _run("ls", cwd="/app", ...)
        S-->>E: CompletedProcess
    else Docker Path
        E->>S: run(["docker", "exec", "-w", "/app", id, "bash", "-lc", "ls"])
        S-->>C: Execute in Container
        C-->>S: Output/ExitCode
        S-->>E: CompletedProcess
    end
    
    E->>E: _check_finished(output)
    E-->>A: {"output": "...", "returncode": 0}
```

**Key Execution Characteristics**

1. **Stateless Execution**: Each `execute()` call is independent. No persistent shell state (like local variables or exported functions) is guaranteed between calls unless written to disk.
2. **Combined Output**: `stdout` and `stderr` are merged into the `output` string.
3. **Termination Signal**: Environments monitor for a specific string `COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT` to trigger the `Submitted` exception.

Sources: [src/minisweagent/environments/local.py:24-43](), [src/minisweagent/environments/docker.py:101-138](), [src/minisweagent/environments/local.py:72-92](), [src/minisweagent/environments/extra/bubblewrap.py:81-117](), [src/minisweagent/environments/docker.py:140-151]()

## Environment Initialization and Cleanup

The initialization process varies based on the level of isolation required.

* **LocalEnvironment**: Minimal initialization; just stores configuration.
* **DockerEnvironment**: Starts a persistent container using `docker run -d` with a `sleep` command to keep it alive for the duration of the task (default `2h`).
* **SingularityEnvironment**: Builds a writable sandbox directory from the provided image. It includes retry logic (`sandbox_build_retries`) to handle rare image build failures in HPC environments.
* **BubblewrapEnvironment**: Creates a temporary working directory for the sandbox session.

### Resource Management
Container-based environments implement cleanup to prevent resource leaks. `DockerEnvironment` uses a background `subprocess.Popen` call to stop and remove the container, ensuring the main process isn't blocked during exit.

Sources: [src/minisweagent/environments/docker.py:74-99](), [src/minisweagent/environments/singularity.py:46-65](), [src/minisweagent/environments/extra/bubblewrap.py:78-79](), [src/minisweagent/environments/docker.py:153-161](), [src/minisweagent/environments/singularity.py:134-139](), [src/minisweagent/environments/extra/bubblewrap.py:132-138]()

## Environment Selection

The `get_environment_class` factory function maps string identifiers to environment classes defined in the `_ENVIRONMENT_MAPPING`.

| Identifier | Class | Implementation Detail |
|------------|-------|-----------------------|
| `local` | `LocalEnvironment` | Direct `subprocess.run` on host. |
| `docker` | `DockerEnvironment` | Standard `docker exec` isolation. |
| `singularity` | `SingularityEnvironment` | Sandbox-based execution for HPC. |
| `swerex_docker` | `SwerexDockerEnvironment` | Uses `swerex` library for deployment. |
| `swerex_modal` | `SwerexModalEnvironment` | Modal cloud execution via `swerex`. |
| `bubblewrap` | `BubblewrapEnvironment` | Unprivileged Linux sandboxing (experimental). |
| `contree` | `ContreeEnvironment` | Safe execution via ConTree platform. |

Sources: [src/minisweagent/environments/__init__.py:8-16]()

## Child Pages

For detailed implementation details of each environment, see the following pages:

- **[LocalEnvironment](#4.4.1)**: Details on direct host execution via `subprocess.run`.
- **[DockerEnvironment](#4.4.2)**: Container lifecycle management and `docker exec` mechanics.
- **[SingularityEnvironment](#4.4.3)**: HPC-focused sandbox execution and retry logic for building images.
- **[Other Environments](#4.4.4)**: Documentation for `BubblewrapEnvironment`, `SwerexDockerEnvironment`, `SwerexModalEnvironment`, and `ContreeEnvironment`.

Sources: [docs/advanced/environments.md:1-32]()

---

# Page: LocalEnvironment

# LocalEnvironment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/environments/docker.py](src/minisweagent/environments/docker.py)
- [src/minisweagent/environments/extra/bubblewrap.py](src/minisweagent/environments/extra/bubblewrap.py)
- [src/minisweagent/environments/extra/swerex_docker.py](src/minisweagent/environments/extra/swerex_docker.py)
- [src/minisweagent/environments/local.py](src/minisweagent/environments/local.py)
- [src/minisweagent/environments/singularity.py](src/minisweagent/environments/singularity.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/environments/extra/__init__.py](tests/environments/extra/__init__.py)
- [tests/environments/extra/test_swerex_docker.py](tests/environments/extra/test_swerex_docker.py)
- [tests/environments/test_docker.py](tests/environments/test_docker.py)
- [tests/environments/test_local.py](tests/environments/test_local.py)
- [tests/test_fire.py](tests/test_fire.py)

</details>



`LocalEnvironment` executes bash commands directly on the host machine [src/minisweagent/environments/local.py:21-21](). It provides the simplest execution environment with no isolation or sandboxing, making it suitable for quick development iterations, interactive debugging, and trusted code execution scenarios where container overhead is undesirable.

For containerized execution with isolation, see [DockerEnvironment](4.4.2)() and [SingularityEnvironment](4.4.3)(). For the general environment abstraction concept, see [Execution Environments](4.4)().

---

## Overview

`LocalEnvironment` implements the environment protocol by directly spawning shell processes on the host system [src/minisweagent/environments/local.py:21-21](). Unlike containerized environments, it offers:

- **Zero overhead**: No container startup time, image pulling, or sandbox building.
- **Direct filesystem access**: Commands execute in the real filesystem, allowing the agent to modify local files directly [src/minisweagent/environments/local.py:21-21]().
- **Environment inheritance**: Full access to host environment variables (`os.environ`) [src/minisweagent/environments/local.py:29-29]().
- **Simple debugging**: Output and errors appear immediately without container networking or volume mapping layers.

**Warning**: `LocalEnvironment` provides no sandboxing. Malicious or buggy commands (e.g., `rm -rf /`) can permanently damage the host system [src/minisweagent/environments/local.py:21-21]().

Sources: [src/minisweagent/environments/local.py:19-22]()

---

## Class Structure

The implementation relies on the `LocalEnvironmentConfig` Pydantic model for configuration settings and the `LocalEnvironment` class for execution logic [src/minisweagent/environments/local.py:13-22]().

Diagram: LocalEnvironment Class Structure
```mermaid
classDiagram
    class LocalEnvironmentConfig {
        +str cwd
        +dict[str, str] env
        +int timeout
    }
    
    class LocalEnvironment {
        +LocalEnvironmentConfig config
        +__init__(config_class, **kwargs)
        +execute(action, cwd, timeout) dict
        +get_template_vars() dict
        +serialize() dict
        -_check_finished(output)
    }
    
    class _run {
        <<function>>
        _run(command, cwd, env, timeout) CompletedProcess
    }
    
    LocalEnvironment --> LocalEnvironmentConfig : "instantiates with config_class"
    LocalEnvironment ..> _run : "invokes helper"
    
    note for LocalEnvironment "Implements Environment Protocol\nDirect host execution"
```

**LocalEnvironment Class Structure**: Illustrates the relationship between configuration (`LocalEnvironmentConfig`), the execution class (`LocalEnvironment`), and the subprocess execution helper (`_run`) [src/minisweagent/environments/local.py:13-92]().

Sources: [src/minisweagent/environments/local.py:13-22](), [src/minisweagent/environments/local.py:72-92]()

---

## Configuration

`LocalEnvironment` is configured via `LocalEnvironmentConfig` [src/minisweagent/environments/local.py:13-17](). Because it runs directly on the host, it requires minimal parameters:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `cwd` | `str` | `""` | Default working directory for command execution [src/minisweagent/environments/local.py:14-14](). |
| `env` | `dict[str, str]` | `{}` | Environment variables to merge with the host environment [src/minisweagent/environments/local.py:15-15](). |
| `timeout` | `int` | `30` | Default timeout in seconds for command execution [src/minisweagent/environments/local.py:16-16](). |

Sources: [src/minisweagent/environments/local.py:13-17]()

---

## Execution Flow and Process Management

The `LocalEnvironment.execute` method is the core entry point [src/minisweagent/environments/local.py:24-43](). It transforms an action dictionary into a subprocess call via the helper function `_run` [src/minisweagent/environments/local.py:29-29]() which wraps `subprocess.Popen` [src/minisweagent/environments/local.py:74-75]().

Diagram: LocalEnvironment Execution Sequence
```mermaid
sequenceDiagram
    participant Agent
    participant LocalEnvironment as "LocalEnvironment"
    participant _run as "_run()"
    participant Popen as "subprocess.Popen"
    participant OS as "HostOS"
    
    Agent->>LocalEnvironment: execute(action, cwd, timeout)
    LocalEnvironment->>LocalEnvironment: Resolve cwd & env
    LocalEnvironment->>_run: _run(command, cwd, env, timeout)
    _run->>Popen: Popen(shell=True, start_new_session=True)
    Popen->>OS: Spawn process group
    alt Normal execution
        OS-->>Popen: stdout / returncode
        Popen-->>_run: CompletedProcess
    else Timeout expired
        _run->>OS: os.killpg(pid, SIGKILL)
        _run-->>LocalEnvironment: raise TimeoutExpired
    end
    LocalEnvironment->>LocalEnvironment: _check_finished(output)
    alt Complete task
        LocalEnvironment-->>Agent: raise Submitted()
    else Return output
        LocalEnvironment-->>Agent: dict (output, returncode)
    end
```

**LocalEnvironment Execution Sequence**: Demonstrates how `LocalEnvironment.execute` bridges agent actions to host OS execution while ensuring process group cleanup on timeout [src/minisweagent/environments/local.py:24-43](), [src/minisweagent/environments/local.py:72-92]().

### Key Implementation Details:
- **Process Group Management**: The `_run` function uses `start_new_session=True` on POSIX systems [src/minisweagent/environments/local.py:84-84]() and kills the entire process group using `os.killpg(process.pid, signal.SIGKILL)` on timeout [src/minisweagent/environments/local.py:89-89]() to prevent orphaned child processes. On Windows, it falls back to `process.kill()` [src/minisweagent/environments/local.py:89-89]().
- **Stream Merging**: Redirects standard error to standard output (`stderr=subprocess.STDOUT`) to provide a single, unified output stream [src/minisweagent/environments/local.py:83-83]().
- **Encoding**: Uses `encoding="utf-8"` with `errors="replace"` to ensure binary or malformed characters do not crash execution [src/minisweagent/environments/local.py:80-81]().
- **Error Handling**: Catches execution exceptions (such as `TimeoutExpired`) and packages them into a structured result dictionary containing `output`, `returncode: -1`, `exception_info`, and `extra` metadata [src/minisweagent/environments/local.py:31-41]().

Sources: [src/minisweagent/environments/local.py:24-43](), [src/minisweagent/environments/local.py:72-92]()

---

## Environment and Working Directory Resolution

`LocalEnvironment.execute` resolves execution context dynamically:

1. **Working Directory (`cwd`)**: Resolved with precedence `execute(cwd)` argument > `self.config.cwd` > `os.getcwd()` [src/minisweagent/environments/local.py:27-27]().
2. **Environment Variables**: Merges host environment variables (`os.environ`) with configured environment variables (`self.config.env`) using the union operator (`|`), giving precedence to `self.config.env` [src/minisweagent/environments/local.py:29-29]().

Sources: [src/minisweagent/environments/local.py:27-29]()

---

## Task Completion Detection

Command output is inspected by `LocalEnvironment._check_finished` to detect task submission and termination [src/minisweagent/environments/local.py:45-56]().

- **Trigger String**: `COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT` [src/minisweagent/environments/local.py:48-48]().
- **Condition**: Must appear on the first line of output (after stripping leading whitespace) with a `returncode` of `0` [src/minisweagent/environments/local.py:48-48]().
- **Action**: Raises a `Submitted` exception containing the remaining lines of output as the final submission content [src/minisweagent/environments/local.py:50-56]().

Sources: [src/minisweagent/environments/local.py:45-56]()

---

## Template Variables and Serialization

`LocalEnvironment` exposes methods for prompt templating and trajectory persistence.

### Template Variables
`LocalEnvironment.get_template_vars` merges configuration settings, platform information (`platform.uname()`), host environment variables (`os.environ`), and extra keyword arguments for Jinja2 template rendering [src/minisweagent/environments/local.py:58-60]().

Sources: [src/minisweagent/environments/local.py:58-60]()

### Serialization
`LocalEnvironment.serialize` records environment configuration and fully qualified class name metadata for inclusion in trajectory logs (`.traj.json`) [src/minisweagent/environments/local.py:61-70]().

Sources: [src/minisweagent/environments/local.py:61-70]()

---

## Comparison with Isolated Environments

| Feature | `LocalEnvironment` | `DockerEnvironment` | `SingularityEnvironment` | `BubblewrapEnvironment` |
|---------|------------------|-------------------|------------------------|-----------------------|
| **Execution Mechanism** | `subprocess.Popen` [src/minisweagent/environments/local.py:74-74]() | `docker exec` [src/minisweagent/environments/docker.py:107-107]() | `singularity exec` [src/minisweagent/environments/singularity.py:83-83]() | `bwrap` command [src/minisweagent/environments/extra/bubblewrap.py:86-86]() |
| **Isolation** | None (Host) [src/minisweagent/environments/local.py:21-21]() | Container (Cgroups/Namespaces) | Container (Sandbox) | Unprivileged Sandbox [src/minisweagent/environments/extra/bubblewrap.py:2-3]() |
| **Startup Time** | Instant | Container Start (~2s) [src/minisweagent/environments/docker.py:76-89]() | Sandbox Build (~10s+) [src/minisweagent/environments/singularity.py:52-56]() | Instant (temp dir) [src/minisweagent/environments/extra/bubblewrap.py:78-79]() |
| **Filesystem Persistence** | Permanent (Host Files) [src/minisweagent/environments/local.py:21-21]() | Ephemeral (Container) [src/minisweagent/environments/docker.py:30-33]() | Ephemeral (Sandbox) [src/minisweagent/environments/singularity.py:50-56]() | Ephemeral (Working Dir) [src/minisweagent/environments/extra/bubblewrap.py:78-79]() |
| **Timeout Handling** | `os.killpg` (Process Group) [src/minisweagent/environments/local.py:89-89]() | `subprocess.run` timeout [src/minisweagent/environments/docker.py:116-119]() | `subprocess.run` timeout [src/minisweagent/environments/singularity.py:97-100]() | `subprocess.run` timeout [src/minisweagent/environments/extra/bubblewrap.py:95-98]() |

Sources: [src/minisweagent/environments/local.py:21-89](), [src/minisweagent/environments/docker.py:30-119](), [src/minisweagent/environments/singularity.py:50-100](), [src/minisweagent/environments/extra/bubblewrap.py:2-98]()

---

# Page: DockerEnvironment

# DockerEnvironment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/environments/docker.py](src/minisweagent/environments/docker.py)
- [src/minisweagent/environments/extra/bubblewrap.py](src/minisweagent/environments/extra/bubblewrap.py)
- [src/minisweagent/environments/extra/swerex_docker.py](src/minisweagent/environments/extra/swerex_docker.py)
- [src/minisweagent/environments/local.py](src/minisweagent/environments/local.py)
- [src/minisweagent/environments/singularity.py](src/minisweagent/environments/singularity.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/environments/extra/__init__.py](tests/environments/extra/__init__.py)
- [tests/environments/extra/test_swerex_docker.py](tests/environments/extra/test_swerex_docker.py)
- [tests/environments/test_docker.py](tests/environments/test_docker.py)
- [tests/environments/test_local.py](tests/environments/test_local.py)
- [tests/test_fire.py](tests/test_fire.py)

</details>



`DockerEnvironment` provides isolated command execution within Docker containers. It implements the Environment protocol by maintaining a persistent container throughout the agent's execution lifecycle, executing commands via `docker exec` rather than creating new containers per command. This approach balances isolation with performance.

For local execution without containerization, see `src/minisweagent/environments/local.py` [src/minisweagent/environments/local.py:1-92](). For HPC environments using Apptainer/Singularity, see `src/minisweagent/environments/singularity.py` [src/minisweagent/environments/singularity.py:1-139](). For integration with the swerex runtime, see `src/minisweagent/environments/extra/swerex_docker.py` [src/minisweagent/environments/extra/swerex_docker.py:1-80]().

Sources: `src/minisweagent/environments/docker.py:45-161` [src/minisweagent/environments/docker.py:45-161]()

## Configuration

`DockerEnvironment` is configured via the `DockerEnvironmentConfig` Pydantic model defined in `src/minisweagent/environments/docker.py` [src/minisweagent/environments/docker.py:15-43](), which specifies container settings, execution parameters, and environment variable handling.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `image` | `str` | (required) | Docker image to use for the container [src/minisweagent/environments/docker.py:16-16]() |
| `cwd` | `str` | `"/"` | Working directory in which to execute commands [src/minisweagent/environments/docker.py:17-18]() |
| `env` | `dict[str, str]` | `{}` | Environment variables to set in the container [src/minisweagent/environments/docker.py:19-20]() |
| `forward_env` | `list[str]` | `[]` | Host environment variables to forward to the container [src/minisweagent/environments/docker.py:21-25]() |
| `timeout` | `int` | `30` | Timeout for executing commands in the container [src/minisweagent/environments/docker.py:26-27]() |
| `executable` | `str` | `os.getenv("MSWEA_DOCKER_EXECUTABLE", "docker")` | Path to the docker/container executable [src/minisweagent/environments/docker.py:28-29]() |
| `run_args` | `list[str]` | `["--rm"]` | Additional arguments to pass to the docker executable [src/minisweagent/environments/docker.py:30-33]() |
| `container_timeout` | `str` | `"2h"` | Max duration to keep container running (`sleep` format) [src/minisweagent/environments/docker.py:34-35]() |
| `pull_timeout` | `int` | `120` | Timeout in seconds for pulling images [src/minisweagent/environments/docker.py:36-37]() |
| `interpreter` | `list[str]` | `["bash", "-lc"]` | Interpreter to use to execute commands [src/minisweagent/environments/docker.py:38-42]() |

The `executable` parameter supports substitution with compatible runtime tools like `podman` [tests/conftest.py:43-64](), enabling rootless container execution. The `run_args` parameter defaults to `["--rm"]` to ensure automatic container removal upon exit [src/minisweagent/environments/docker.py:30-33]().

Sources: `src/minisweagent/environments/docker.py:15-43` [src/minisweagent/environments/docker.py:15-43](), `tests/conftest.py:43-64` [tests/conftest.py:43-64]()

## Container Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Init: "DockerEnvironment.__init__()"
    Init --> StartContainer: "_start_container()"
    StartContainer --> Running: "subprocess.run(['docker', 'run', ...])"
    Running --> Execute: "execute()"
    Execute --> Running: "subprocess.run(['docker', 'exec', ...])"
    Running --> Cleanup: "cleanup() / __del__()"
    Cleanup --> Stopping: "subprocess.Popen(['docker', 'stop', ...])"
    Stopping --> [*]

    note right of Running
        Container runs "sleep 2h"
        to stay alive between
        execute() calls
    end note
```

**Diagram: Container State Transitions in DockerEnvironment**

### Initialization and Container Start

During instantiation, `DockerEnvironment.__init__()` invokes `self._start_container()` to create a long-lived container using `docker run -d` with a `sleep` command [src/minisweagent/environments/docker.py:56-60](), [src/minisweagent/environments/docker.py:74-89](). This pattern prevents overhead from spawning a new container for each agent step.

```mermaid
sequenceDiagram
    participant Init as "DockerEnvironment.__init__"
    participant Start as "_start_container"
    participant Sub as "subprocess.run"
    participant Daemon as "DockerDaemon"

    Init->>Start: "Invoke()"
    Start->>Start: "Generate uuid.uuid4().hex[:8]"
    Start->>Sub: "docker run -d --name minisweagent-{uuid}"
    Sub->>Daemon: "Run image with 'sleep {container_timeout}'"
    Daemon-->>Sub: "Container ID (stdout)"
    Sub-->>Start: "CompletedProcess"
    Start->>Start: "self.container_id = result.stdout.strip()"
    Start-->>Init: "Return"
```

**Diagram: Container Initialization Sequence in _start_container()**

The container name follows the pattern `minisweagent-{uuid}` where `uuid` is an 8-character hexadecimal string [src/minisweagent/environments/docker.py:76-76](). The `sleep` duration defaults to `"2h"`, keeping the container responsive throughout the session [src/minisweagent/environments/docker.py:34-35](), [src/minisweagent/environments/docker.py:87-88]().

Sources: `src/minisweagent/environments/docker.py:46-60` [src/minisweagent/environments/docker.py:46-60](), `src/minisweagent/environments/docker.py:74-100` [src/minisweagent/environments/docker.py:74-100]()

### Command Execution

Command execution is handled by `execute()` via `docker exec` within the active container [src/minisweagent/environments/docker.py:101-114]().

```mermaid
graph TB
    Execute["execute(action, cwd, timeout)"]
    GetCmd["command = action.get('command')"]
    BuildExec["cmd = [executable, 'exec', '-w', cwd]"]
    ForwardEnv["Loop forward_env: os.getenv(key)"]
    ExplicitEnv["Loop config.env.items()"]
    AddFlags["Append -e KEY=VALUE"]
    FinalRun["subprocess.run(cmd + interpreter + command)"]
    CheckFin["_check_finished(output)"]

    Execute --> GetCmd
    GetCmd --> BuildExec
    BuildExec --> ForwardEnv
    ForwardEnv --> ExplicitEnv
    ExplicitEnv --> AddFlags
    AddFlags --> FinalRun
    FinalRun --> CheckFin
```

**Diagram: Command Execution Flow in execute() Method**

The `execute()` method performs the following steps:
1. **Working Directory Setup**: Configures the `-w` flag with the target working directory (`cwd` parameter or `self.config.cwd`) [src/minisweagent/environments/docker.py:104-107]().
2. **Environment Variable Injection**: Appends variables from `forward_env` (if defined in `os.environ`) and overrides or extends them with `config.env` [src/minisweagent/environments/docker.py:108-112]().
3. **Interpreter Wrapping**: Wraps the command in `self.config.interpreter` (defaulting to `["bash", "-lc"]`) [src/minisweagent/environments/docker.py:38-39](), [src/minisweagent/environments/docker.py:113]().

The method returns a dictionary containing `output`, `returncode`, and `exception_info` [src/minisweagent/environments/docker.py:125]().

Sources: `src/minisweagent/environments/docker.py:101-139` [src/minisweagent/environments/docker.py:101-139]()

### Cleanup and Termination

Cleanup is triggered asynchronously via `cleanup()` or automatically upon garbage collection via `__del__()` [src/minisweagent/environments/docker.py:153-161]().

```mermaid
graph LR
    Cleanup["cleanup()"]
    HasId{"self.container_id?"}
    CmdString["Build background shell command"]
    StopCmd["timeout 60 docker stop {id}"]
    RmCmd["docker rm -f {id}"]
    Popen["subprocess.Popen(cmd, shell=True)"]

    Cleanup --> HasId
    HasId -->|Yes| CmdString
    CmdString --> StopCmd
    StopCmd -->|OR| RmCmd
    RmCmd --> Popen
```

**Diagram: Asynchronous Container Cleanup via cleanup()**

The cleanup routine invokes a background shell command `(timeout 60 {executable} stop {id} || {executable} rm -f {id}) >/dev/null 2>&1 &` to ensure that container resources are freed without blocking execution threads [src/minisweagent/environments/docker.py:156-157]().

Sources: `src/minisweagent/environments/docker.py:153-161` [src/minisweagent/environments/docker.py:153-161]()

## Environment Variable Resolution

`DockerEnvironment` merges configuration-driven environment variables and host-forwarded variables during `execute()` [src/minisweagent/environments/docker.py:108-112]().

```mermaid
graph TB
    subgraph HostContext
    HostEnv["os.environ"]
    end

    subgraph DockerEnvironmentConfig
    ForwardConfig["forward_env: ['KEY1']"]
    EnvConfig["env: {'KEY2': 'VAL2'}"]
    end

    subgraph ExecuteLogic
    Check["os.getenv('KEY1')"]
    AddForward["cmd.extend(['-e', 'KEY1=VAL1'])"]
    AddEnv["cmd.extend(['-e', 'KEY2=VAL2'])"]
    end

    HostEnv --> Check
    ForwardConfig --> Check
    Check -->|Found| AddForward
    EnvConfig --> AddEnv

    AddForward --> Final["docker exec ..."]
    AddEnv --> Final
```

**Diagram: Environment Variable Resolution in DockerEnvironment.execute()**

Precedence rules:
1. Variables in `forward_env` are read from the host environment via `os.getenv()` [src/minisweagent/environments/docker.py:108-110]().
2. Variables in `config.env` are explicitly added [src/minisweagent/environments/docker.py:111-112]().
3. If a variable is present in both lists, `config.env` takes precedence because its `-e` flag is appended subsequently [src/minisweagent/environments/docker.py:111-112]().

Sources: `src/minisweagent/environments/docker.py:107-113` [src/minisweagent/environments/docker.py:107-113]()

## Submission Detection

Post-execution processing inspects output via `_check_finished(output)` [src/minisweagent/environments/docker.py:137]().

If the first line of command output matches the sentinel string `COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT` with a `returncode` of `0`, a `Submitted` exception is raised containing the submission trajectory payload [src/minisweagent/environments/docker.py:140-151]().

Sources: `src/minisweagent/environments/docker.py:140-151` [src/minisweagent/environments/docker.py:140-151](), `src/minisweagent/exceptions.py:11` [src/minisweagent/exceptions.py:11]()

## Comparison with Other Environments

| Feature | DockerEnvironment | LocalEnvironment | SingularityEnvironment |
|---------|-------------------|------------------|------------------------|
| **Isolation** | Container (namespaces) [src/minisweagent/environments/docker.py:53-55]() | None (host process) [src/minisweagent/environments/local.py:21-21]() | Sandbox (namespaces) [src/minisweagent/environments/singularity.py:44-53]() |
| **Persistence** | Persistent container [src/minisweagent/environments/docker.py:59-59]() | Host filesystem [src/minisweagent/environments/local.py:27-27]() | Ephemeral sandbox [src/minisweagent/environments/singularity.py:44-65]() |
| **Cleanup** | Async background [src/minisweagent/environments/docker.py:157-157]() | None | Sync `shutil.rmtree` [src/minisweagent/environments/singularity.py:135-135]() |
| **Shell** | `bash -lc` [src/minisweagent/environments/docker.py:38-38]() | `shell=True` [src/minisweagent/environments/local.py:76-76]() | `bash -c` [src/minisweagent/environments/singularity.py:95-95]() |

Sources: `src/minisweagent/environments/docker.py:1-161` [src/minisweagent/environments/docker.py:1-161](), `src/minisweagent/environments/local.py:1-92` [src/minisweagent/environments/local.py:1-92](), `src/minisweagent/environments/singularity.py:1-139` [src/minisweagent/environments/singularity.py:1-139]()

---

# Page: SingularityEnvironment

# SingularityEnvironment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/environments/docker.py](src/minisweagent/environments/docker.py)
- [src/minisweagent/environments/extra/bubblewrap.py](src/minisweagent/environments/extra/bubblewrap.py)
- [src/minisweagent/environments/extra/swerex_docker.py](src/minisweagent/environments/extra/swerex_docker.py)
- [src/minisweagent/environments/local.py](src/minisweagent/environments/local.py)
- [src/minisweagent/environments/singularity.py](src/minisweagent/environments/singularity.py)
- [tests/environments/extra/test_bubblewrap.py](tests/environments/extra/test_bubblewrap.py)
- [tests/environments/test_singularity.py](tests/environments/test_singularity.py)

</details>



## Purpose and Scope

The `SingularityEnvironment` class provides isolated command execution using Singularity/Apptainer containers. It is specifically designed for High-Performance Computing (HPC) environments where Docker is typically unavailable due to security constraints. This environment supports building writable sandboxes, provides retry logic for image builds, and ensures strict isolation using the `--contain` and `--cleanenv` flags.

For local execution without containers, see [LocalEnvironment (4.4.1)](). For Docker-based containers, see [DockerEnvironment (4.4.2)](). For other specialized environments like Bubblewrap, see [Other Environments (4.4.4)]().

Sources: [src/minisweagent/environments/singularity.py:1-41]()

---

## Overview

`SingularityEnvironment` implements a "sandbox" approach to containerization. Unlike `DockerEnvironment`, which interacts with a persistent background daemon, `SingularityEnvironment` creates a physical directory (the sandbox) on the host filesystem that represents the container's root. Commands are then executed against this directory using ephemeral `singularity exec` calls.

**Key Features:**
- **Writable Sandbox**: Built once during initialization, allowing persistent filesystem changes across multiple `execute` calls [src/minisweagent/environments/singularity.py:44-46]().
- **HPC Compatibility**: Designed to run as an unprivileged user, often utilizing `--fakeroot` [src/minisweagent/environments/singularity.py:33-33]().
- **Retry Logic**: Automatically retries the sandbox build process up to 3 times to handle transient filesystem or network errors [src/minisweagent/environments/singularity.py:29-30]().
- **Task Completion Detection**: Automatically parses command output for the `COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT` token to signal agent termination via the `Submitted` exception [src/minisweagent/environments/singularity.py:121-132]().

Sources: [src/minisweagent/environments/singularity.py:18-35](), [src/minisweagent/environments/singularity.py:121-132]()

---

## Architecture and Data Flow

The following diagram illustrates how `SingularityEnvironment` bridges the high-level `execute` request to the low-level `singularity` CLI.

### Command Execution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        Task[""Fix the bug in main.py""]
    end

    subgraph "Code Entity Space: SingularityEnvironment"
        Action[""Action Dict {command: 'sed ...'}""]
        Config[""SingularityEnvironmentConfig""]
        Exec[""execute() function""]
        Build[""_build_sandbox() function""]
        Check[""_check_finished() function""]
    end

    subgraph "External System"
        S_CLI[""singularity CLI executable""]
        Sandbox[""Sandbox Directory (/tmp/minisweagent-...)""]
    end

    Task --> Action
    Action --> Exec
    Config --> Build
    Build -- "singularity build --sandbox" --> S_CLI
    S_CLI -- "creates" --> Sandbox
    Exec -- "singularity exec --writable" --> S_CLI
    S_CLI -- "modifies" --> Sandbox
    Exec --> Check
    Check -- "raises" --> Submitted[""Submitted Exception""]
```

Sources: [src/minisweagent/environments/singularity.py:37-65](), [src/minisweagent/environments/singularity.py:80-119](), [src/minisweagent/environments/singularity.py:121-132]()

---

## Configuration

The environment is configured via `SingularityEnvironmentConfig`, a Pydantic model that defines the container's behavior and constraints.

### Configuration Parameters

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `image` | `str` | Required | The source image (e.g., `docker://python:3.11` or a local `.sif` file) [src/minisweagent/environments/singularity.py:18-19](). |
| `cwd` | `str` | `"/"` | Default working directory inside the container [src/minisweagent/environments/singularity.py:20](). |
| `env` | `dict` | `{}` | Environment variables to set inside the container [src/minisweagent/environments/singularity.py:21-22](). |
| `forward_env` | `list` | `[]` | Host environment variables to pass into the container [src/minisweagent/environments/singularity.py:23-24](). |
| `timeout` | `int` | `30` | Execution timeout for each individual command [src/minisweagent/environments/singularity.py:25-26](). |
| `executable` | `str` | `singularity` | Path to binary (overridden by `MSWEA_SINGULARITY_EXECUTABLE`) [src/minisweagent/environments/singularity.py:27-28](). |
| `sandbox_build_retries` | `int` | `3` | Number of attempts to build the sandbox directory [src/minisweagent/environments/singularity.py:29-30](). |
| `global_args` | `list` | `["--quiet"]` | Arguments passed before the `exec` subcommand [src/minisweagent/environments/singularity.py:31-32](). |
| `exec_args` | `list` | `["--contain", "--cleanenv", "--fakeroot"]` | Security and isolation flags for `singularity exec` [src/minisweagent/environments/singularity.py:33-34](). |

Sources: [src/minisweagent/environments/singularity.py:18-35]()

---

## Implementation Details

### Sandbox Lifecycle Management

The sandbox is created in the system's temporary directory with a unique UUID prefix.

1.  **Initialization**: `_build_sandbox` is called during `__init__` [src/minisweagent/environments/singularity.py:38-44]().
2.  **Retry Loop**: If `singularity build` fails, the directory is cleaned up and the process retries up to `sandbox_build_retries` [src/minisweagent/environments/singularity.py:46-65]().
3.  **Cleanup**: The `cleanup` method uses `shutil.rmtree` to delete the sandbox [src/minisweagent/environments/singularity.py:134-135](). This is also registered in `__del__` to ensure resource reclamation even if the process crashes [src/minisweagent/environments/singularity.py:137-139]().

### Command Execution Logic

The `execute` method constructs a CLI command to ensure isolation and writeability [src/minisweagent/environments/singularity.py:80-95](). The use of `--writable` is critical; without it, any changes made by the agent (e.g., editing code) would be lost or would fail due to a read-only filesystem [src/minisweagent/environments/singularity.py:95-95]().

Sources: [src/minisweagent/environments/singularity.py:46-65](), [src/minisweagent/environments/singularity.py:80-119]()

---

## Comparison with Other Environments

`SingularityEnvironment` shares a similar interface with other execution providers but differs in its backend implementation.

### Component Mapping

```mermaid
classDiagram
    class EnvironmentProtocol {
        <<interface>>
        +execute(action)
        +cleanup()
        +get_template_vars()
    }

    class SingularityEnvironment {
        +Path sandbox_dir
        +_build_sandbox()
        +execute(action)
    }

    class DockerEnvironment {
        +str container_id
        +_start_container()
        +execute(action)
    }

    class LocalEnvironment {
        +execute(action)
    }

    EnvironmentProtocol <|.. SingularityEnvironment
    EnvironmentProtocol <|.. DockerEnvironment
    EnvironmentProtocol <|.. LocalEnvironment

    SingularityEnvironment : --writable sandbox
    DockerEnvironment : docker exec
    LocalEnvironment : subprocess.run
```

| Feature | Singularity | Docker | Local |
| :--- | :--- | :--- | :--- |
| **Isolation** | High (Namespaces) | High (Namespaces) | None |
| **Persistence** | Writable Sandbox | Running Container | Host Filesystem |
| **Root Req.** | No (Fakeroot) | Usually Yes (Daemon) | No |
| **Cleanup** | `rmtree` [src/minisweagent/environments/singularity.py:135]() | `docker stop/rm` [src/minisweagent/environments/docker.py:156]() | N/A |

Sources: [src/minisweagent/environments/singularity.py:37-45](), [src/minisweagent/environments/docker.py:45-59](), [src/minisweagent/environments/local.py:18-21]()

---

## Error Handling and Retries

### Sandbox Build Failures
The build process is wrapped in a try-except block specifically catching `subprocess.CalledProcessError`. On failure, it logs the error via `self.logger.error` and increments the attempt counter. If all retries are exhausted, the exception is re-raised [src/minisweagent/environments/singularity.py:48-64]().

### Execution Timeouts
Command execution is protected by a timeout (default 30s). If a command exceeds this limit, a result dictionary is returned with `returncode: -1` and `exception_info` containing the error details, rather than crashing the agent [src/minisweagent/environments/singularity.py:96-117]().

Sources: [src/minisweagent/environments/singularity.py:48-64](), [src/minisweagent/environments/singularity.py:96-117]()

---

# Page: Other Environments

# Other Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/reference/environments/bubblewrap.md](docs/reference/environments/bubblewrap.md)
- [docs/reference/environments/contree.md](docs/reference/environments/contree.md)
- [pyproject.toml](pyproject.toml)
- [src/minisweagent/environments/extra/contree.py](src/minisweagent/environments/extra/contree.py)
- [src/minisweagent/environments/extra/swerex_modal.py](src/minisweagent/environments/extra/swerex_modal.py)
- [tests/environments/extra/test_contree.py](tests/environments/extra/test_contree.py)
- [tests/environments/extra/test_swerex_modal.py](tests/environments/extra/test_swerex_modal.py)

</details>



This document covers alternative environment implementations beyond the core [LocalEnvironment](4.4.1), [DockerEnvironment](4.4.2), and [SingularityEnvironment](4.4.3). These specialized environments provide additional execution contexts and sandboxing options, including cloud-based execution and specialized Linux isolation.

## Overview

The `minisweagent.environments.extra` package contains additional environment implementations that extend the core capabilities. These are often used for remote execution or unprivileged local sandboxing.

| Environment | Primary Use Case | Key Feature | Dependencies |
|-------------|-----------------|-------------|--------------|
| `SwerexDockerEnvironment` | SWE-ReX integration | Async execution with enhanced runtime | `swe-rex` |
| `SwerexModalEnvironment` | Cloud-based execution | Serverless sandboxes on [Modal.com](https://modal.com) | `modal`, `swe-rex` |
| `BubblewrapEnvironment` | Linux sandboxing | Low-level, unprivileged isolation | `bubblewrap` (bwrap) |
| `ContreeEnvironment` | ConTree integration | Cloud container execution via SDK | `contree-sdk` |

Sources: [src/minisweagent/environments/extra/swerex_modal.py:37-51](), [src/minisweagent/environments/extra/contree.py:55-58](), [pyproject.toml:50-83](), [docs/advanced/environments.md:23-32]()

## SWE-ReX Environments

The `SwerexDockerEnvironment` and `SwerexModalEnvironment` leverage the [SWE-ReX](https://github.com/SWE-agent/SWE-ReX) library to provide robust sandboxing. These environments bridge SWE-ReX's asynchronous runtime with the synchronous `Environment` protocol used by `minisweagent`.

### SwerexDockerEnvironment

`SwerexDockerEnvironment` wraps the `DockerDeployment` from SWE-ReX, providing a managed Docker lifecycle. It uses `asyncio.run` internally to execute commands through the SWE-ReX runtime.

**SwerexDockerEnvironment Execution Flow**

```mermaid
sequenceDiagram
    participant Agent as "DefaultAgent"
    participant SwerexDocker as "SwerexDockerEnvironment"
    participant Deployment as "swerex.deployment.docker.DockerDeployment"
    participant Runtime as "swerex.runtime.abstract.Runtime"
    
    Agent->>SwerexDocker: "execute(action)"
    SwerexDocker->>SwerexDocker: "RexCommand(command, shell=True)"
    SwerexDocker->>Runtime: "asyncio.run(runtime.execute(RexCommand))"
    Runtime-->>SwerexDocker: "CommandResult(stdout, exit_code)"
    SwerexDocker-->>Agent: "{\"output\": ..., \"returncode\": ...}"
```

Sources: [src/minisweagent/environments/extra/swerex_modal.py:63-89]() (Note: SwerexDocker follows a nearly identical pattern to SwerexModal's execution logic).

### SwerexModalEnvironment

`SwerexModalEnvironment` allows running tasks in serverless cloud sandboxes. This is particularly useful for parallelizing large-scale evaluations or training without managing local Docker infrastructure [src/minisweagent/environments/extra/swerex_modal.py:38-51]().

**Key Configuration (`SwerexModalEnvironmentConfig`):**
- `image`: Dockerhub image, ECR image, or path to a Dockerfile [src/minisweagent/environments/extra/swerex_modal.py:13-18]()
- `runtime_timeout`: Maximum duration the Modal sandbox stays alive (default 3600s) [src/minisweagent/environments/extra/swerex_modal.py:27-28]()
- `install_pipx`: Automatically installs `pipx`, which is required for the SWE-ReX runtime [src/minisweagent/environments/extra/swerex_modal.py:31-32]()

The environment uses `ModalDeployment` to manage the cloud lifecycle [src/minisweagent/environments/extra/swerex_modal.py:53-60]().

Sources: [src/minisweagent/environments/extra/swerex_modal.py:12-35](), [src/minisweagent/environments/extra/swerex_modal.py:53-60]()

## BubblewrapEnvironment

`BubblewrapEnvironment` uses [Bubblewrap](https://github.com/containers/bubblewrap), a low-level unprivileged sandboxing tool for Linux. It is an experimental environment and is not supported on Windows [docs/advanced/environments.md:29-30]().

### Execution and Cleanup
1. **Init**: Initializes the environment with specified wrapper arguments [tests/environments/extra/test_bubblewrap.py:13-13]().
2. **Execute**: Runs the command using `subprocess.run` with the `bwrap` executable [tests/environments/extra/test_bubblewrap.py:16-16]().
3. **Cleanup**: Removes temporary resources on destruction via `cleanup()` [tests/environments/extra/test_bubblewrap.py:21-21]().
4. **Timeout Handling**: Returns a structured output with `returncode: -1` and `exception_type: TimeoutExpired` when the execution exceeds the limit [tests/environments/extra/test_bubblewrap.py:121-127]().

Sources: [tests/environments/extra/test_bubblewrap.py:7-21](), [tests/environments/extra/test_bubblewrap.py:119-129]()

## ContreeEnvironment

`ContreeEnvironment` integrates with [ConTree](https://contree.dev) using the `contree-sdk`. It allows execution in cloud-managed containers that support Git-like execution states [src/minisweagent/environments/extra/contree.py:55-58](), [docs/advanced/environments.md:31-32]().

**Contree Architecture and Data Flow**

```mermaid
graph TD
    subgraph "minisweagent_Space"
        Agent["DefaultAgent"]
        Env["ContreeEnvironment"]
        Config["ContreeEnvironmentConfig"]
    end

    subgraph "ConTree_Cloud_Space"
        Sync["contree_sdk.ContreeSync"]
        Session["contree_sdk.sdk.objects.session.ContreeSessionSync"]
        Image["contree_sdk.sdk.objects.image.ContreeImageSync"]
    end

    Agent -- "execute(action)" --> Env
    Env -- "uses" --> Config
    Env -- "client.images.oci()" --> Image
    Image -- "session()" --> Session
    Env -- "session.run(shell=...)" --> Session
    Session -- "stdout + stderr" --> Env
    Env -- "return_ExecutionResult" --> Agent
```

Sources: [src/minisweagent/environments/extra/contree.py:55-105](), [tests/environments/extra/test_contree.py:42-60]()

### Implementation Details
- **Initialization**: Validates the `ContreeConfig` and creates the working directory if `cwd_auto_create` is enabled [src/minisweagent/environments/extra/contree.py:63-72]().
- **Image Pulling**: Attempts to pull via `client.images.oci()` using the provided `image`, `image_tag`, and optional credentials [src/minisweagent/environments/extra/contree.py:74-80]().
- **Shell Command**: Wraps the command using `shlex.quote` and the configured `interpreter` (default `["bash", "-c"]`) [src/minisweagent/environments/extra/contree.py:82-84]().
- **Environment Forwarding**: Supports both static `env` and `forward_env` (from host). In case of conflict, `env` takes precedence [src/minisweagent/environments/extra/contree.py:31-37](), [src/minisweagent/environments/extra/contree.py:90-91]().
- **Error Handling**: Captures SDK exceptions, extracting `exception_type` and mapping return codes to `-1` for the agent to handle [src/minisweagent/environments/extra/contree.py:106-122]().

Sources: [src/minisweagent/environments/extra/contree.py:21-122]()

## Task Completion Logic

All "Other Environments" implement a consistent `_check_finished` method to detect task completion. If the command output starts with the magic string `COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT` and the return code is 0, the environment raises a `Submitted` exception [src/minisweagent/environments/extra/contree.py:124-135](), [src/minisweagent/environments/extra/swerex_modal.py:91-102]().

This mechanism allows the agent to signal completion by echoing the marker followed by the final patch or answer.

Sources: [src/minisweagent/environments/extra/contree.py:124-135](), [src/minisweagent/environments/extra/swerex_modal.py:91-102]()

## Environment Feature Matrix

| Feature | SwerexDocker | SwerexModal | Bubblewrap | Contree |
|---------|--------------|-------------|------------|---------|
| **Host OS** | Any (Docker) | Any (Cloud) | Linux | Any (Cloud) |
| **Backend** | Docker | Modal.com | Linux Namespaces | ConTree |
| **Async Support** | Internal only | Internal only | No | No |
| **Cleanup** | Managed | `stop()` method | `cleanup()` method | Managed |
| **Submission** | `_check_finished` | `_check_finished` | `_check_finished` | `_check_finished` |

Sources: [src/minisweagent/environments/extra/swerex_modal.py:37-61](), [src/minisweagent/environments/extra/contree.py:55-122](), [src/minisweagent/environments/extra/swerex_modal.py:117-124](), [tests/environments/extra/test_bubblewrap.py:21-21]()

---

# Page: Message Flow and Linear History

# Message Flow and Linear History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/agents/default.py](src/minisweagent/agents/default.py)
- [tests/agents/test_default.py](tests/agents/test_default.py)

</details>



This page explains `mini-swe-agent`'s linear history design, where the `messages` list directly represents the complete conversation with the LLM. This design eliminates the distinction between trajectories and prompts, providing transparency for debugging and simplifying fine-tuning workflows.

Sources: [src/minisweagent/agents/default.py:1-3]()

## Core Principle: Messages Are Everything

The fundamental design of `mini-swe-agent` is that **every interaction with the LLM is stored as a simple list of message dictionaries**. There are no history processors, no separate trajectory representations, and no transformations between what the agent stores and what gets sent to the LLM.

### Data Flow Overview

The following diagram shows how the `messages` list acts as the single source of truth for the model, the agent, and the final output.

**Figure 1: Message-Centric Architecture**
```mermaid
graph LR
    subgraph AgentSpace ["DefaultAgent (src/minisweagent/agents/default.py)"]
        Messages["self.messages<br/>(list[dict])"]
    end

    subgraph ModelSpace ["Model Protocol (src/minisweagent/__init__.py)"]
        Query["Model.query(messages)"]
        FormatObs["Model.format_observation_messages()"]
    end

    subgraph Storage ["Trajectory (Disk)"]
        TrajFile[".traj.json"]
    end
    
    Messages -- "Passed as-is" --> Query
    Query -- "Assistant response appended" --> Messages
    FormatObs -- "Observation messages appended" --> Messages
    Messages -- "Serialized directly via save()" --> TrajFile
```
Sources: [src/minisweagent/agents/default.py:42](), [src/minisweagent/agents/default.py:149](), [src/minisweagent/agents/default.py:157](), [src/minisweagent/agents/default.py:177-183](), [src/minisweagent/__init__.py:43-59]()

### Message Structure
Each message in the list follows a standard format compatible with OpenAI/LiteLLM. The `DefaultAgent` uses the `Model.format_message` method to ensure consistency [src/minisweagent/agents/default.py:76-85]().

| Field | Type | Description |
|-------|------|-------------|
| `role` | `str` | Either `"system"`, `"user"`, `"assistant"`, `"tool"`, or `"exit"` |
| `content` | `str` | The text content or rendered template |
| `extra` | `dict` | Metadata (cost, actions, exit status, etc.) |

Sources: [src/minisweagent/agents/default.py:75-86](), [src/minisweagent/agents/default.py:93-94](), [src/minisweagent/agents/default.py:150-152]()

## Message Lifecycle and Control Flow

The `DefaultAgent.messages` list progresses through a predictable sequence during কানা execution of the `run()` method [src/minisweagent/agents/default.py:88-124]().

**Figure 2: Sequence of Message Generation**
```mermaid
sequenceDiagram
    participant A as "DefaultAgent (src/minisweagent/agents/default.py)"
    participant M as "Model (src/minisweagent/__init__.py)"
    participant E as "Environment (src/minisweagent/__init__.py)"

    Note over A: "run(task) starts"
    A->>M: "format_message(role='system', content=rendered_sys)"
    A->>M: "format_message(role='user', content=rendered_inst)"
    A->>A: "add_messages(system, user)"

    loop "Until exit message"
        A->>A: "step()"
        A->>A: "query()"
        A->>M: "query(self.messages)"
        M-->>A: "assistant_message (with extra['actions'])"
        A->>A: "add_messages(assistant_message)"
        
        A->>A: "execute_actions(assistant_message)"
        loop "For each action in extra['actions']"
            A->>E: "execute(action)"
            E-->>A: "observation_output (dict)"
        end

        A->>M: "format_observation_messages(assistant_message, outputs)"
        M-->>A: "observation_messages (list[dict])"
        A->>A: "add_messages(observation_messages)"
    end
    
    Note over A: "Termination (Exception or Success)"
    A->>A: "handle_uncaught_exception(e) OR add_messages(exit_message)"
```
Sources: [src/minisweagent/agents/default.py:91-95](), [src/minisweagent/agents/default.py:126-128](), [src/minisweagent/agents/default.py:130-152](), [src/minisweagent/agents/default.py:154-157](), [src/minisweagent/__init__.py:61-71]()

### Initialization Phase
The `run` method resets the history and adds the initial context:
1. **System Message**: Rendered from `system_template` via `_render_template` [src/minisweagent/agents/default.py:93]().
2. **User Message**: Rendered from `instance_template` (containing the `task`) [src/minisweagent/agents/default.py:94]().

Sources: [src/minisweagent/agents/default.py:88-95]()

### Step Loop Phase
Each call to `step()` appends:
1. **Assistant Message**: The LLM's response. It contains an `extra` field with a list of `actions` (e.g., bash commands) and the `cost` of the API call [src/minisweagent/agents/default.py:149-152]().
2. **Observation Messages**: The results of `Environment.execute`. These are formatted by the model (e.g., as `tool` roles for tool-calling models or `user` roles for text-based models) [src/minisweagent/agents/default.py:156-157]().

Sources: [src/minisweagent/agents/default.py:126-158]()

### Termination Phase
Termination is handled via the `InterruptAgentFlow` exception hierarchy. Whether the agent succeeds (`Submitted`), fails (`LimitsExceeded`), or crashes, a final message with `role="exit"` is appended to the history [src/minisweagent/agents/default.py:108-112](), [src/minisweagent/agents/default.py:122-123](). Uncaught exceptions are caught and converted to exit messages with traceback information [src/minisweagent/agents/default.py:74-86]().

Sources: [src/minisweagent/agents/default.py:74-124]()

## Role Distribution and Pattern

The roles follow a strict pattern that matches standard LLM conversation formats, with the addition of an internal `"exit"` role used to signal the end of the trajectory.

| Role | When Added | Implementation |
|------|-----------|----------------|
| `system` | Start of run | `DefaultAgent.run` [src/minisweagent/agents/default.py:93]() |
| `user` | Task description & Observations | `DefaultAgent.run` [src/minisweagent/agents/default.py:94](), `DefaultAgent.execute_actions` [src/minisweagent/agents/default.py:157]() |
| `assistant` | After LLM query | `DefaultAgent.query` [src/minisweagent/agents/default.py:149-152]() |
| `tool` / `user` | Observations | `Model.format_observation_messages` [src/minisweagent/agents/default.py:157]() |
| `exit` | End of trajectory | `DefaultAgent.run` [src/minisweagent/agents/default.py:108-112](), [src/minisweagent/agents/default.py:122]() |

Sources: [src/minisweagent/agents/default.py:76-85](), [src/minisweagent/agents/default.py:93-94](), [src/minisweagent/agents/default.py:149-157]()

## Metadata and the `extra` Field

A key feature of the linear history is the `extra` field. While `role` and `content` are standard, `extra` stores metadata that is stripped before sending to most LLM APIs but preserved in the trajectory for audit and analysis.

*   **Assistant Messages**: Contain `actions` (parsed commands) and `cost` for that specific call [src/minisweagent/agents/default.py:150-156]().
*   **Exit Messages**: Contain `exit_status`, `submission` (the final patch/answer), and `traceback` if an error occurred [src/minisweagent/agents/default.py:79-84]().
*   **Model Stats**: Instance-wide stats like `instance_cost` and `api_calls` are merged into the `info` block during serialization [src/minisweagent/agents/default.py:165-168]().

Sources: [src/minisweagent/agents/default.py:79-84](), [src/minisweagent/agents/default.py:150](), [src/minisweagent/agents/default.py:156](), [src/minisweagent/agents/default.py:165-168]()

## Practical Benefits of Linear History

### 1. Ready for Fine-Tuning
The `messages` list is already in the correct format for fine-tuning. One can simply export the `messages` key from a `.traj.json` file and use it with OpenAI or Anthropic fine-tuning APIs without translation.

### 2. Trivial Debugging and Inspection
The `tests/agents/test_default.py` demonstrates how utilities can extract content from this linear history regardless of the underlying model format (text, tool-call, or response API) [tests/agents/test_default.py:22-54](). This makes it easy to build tools like the `inspector` that work across all model types.

### 3. State Serialization
Because the state of the agent is essentially its history, saving the agent is a matter of serializing the `messages` list and the configuration [src/minisweagent/agents/default.py:159-181](). The `save()` method handles writing this to disk at the end of every step [src/minisweagent/agents/default.py:121]().

Sources: [src/minisweagent/agents/default.py:121](), [src/minisweagent/agents/default.py:159-181](), [tests/agents/test_default.py:22-54]()

## Template Rendering
Before messages are added to the history, templates are rendered using `Jinja2` [src/minisweagent/agents/default.py:66-67](). The `get_template_vars` method aggregates variables from the Agent, Environment, and Model to ensure the templates have access to the current state (e.g., cost, step count, or environment-specific info) [src/minisweagent/agents/default.py:52-64]().

Sources: [src/minisweagent/agents/default.py:52-64](), [src/minisweagent/agents/default.py:66-67]()

---

# Page: Exception Handling

# Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/agents/default.py](src/minisweagent/agents/default.py)
- [src/minisweagent/exceptions.py](src/minisweagent/exceptions.py)
- [tests/agents/test_default.py](tests/agents/test_default.py)

</details>



This document describes the exception hierarchy and control flow mechanisms in mini-swe-agent. The exception system uses `InterruptAgentFlow` as a base class for all flow control exceptions. These exceptions carry structured messages that are added to the agent's message history, allowing the agent to either recover from errors or terminate gracefully with a recorded status.

---

## Exception Hierarchy

Mini-swe-agent defines a unified exception hierarchy rooted in `InterruptAgentFlow`. All exceptions in this hierarchy carry one or more structured messages (dictionaries) that follow the internal message format.

**Code Entity Space to Exception Hierarchy**

```mermaid
classDiagram
    class Exception {
        <<Python Built-in>>
    }
    
    class InterruptAgentFlow {
        "Base class for flow control"
        +messages: tuple[dict]
    }
    
    class Submitted {
        "Task completed successfully"
    }
    
    class LimitsExceeded {
        "Step or Cost limit reached"
    }

    class TimeExceeded {
        "Wall-clock time limit reached"
    }
    
    class FormatError {
        "Invalid model output format"
    }
    
    class UserInterruption {
        "User cancelled via CLI/Interactive"
    }
    
    Exception <|-- InterruptAgentFlow
    InterruptAgentFlow <|-- Submitted
    InterruptAgentFlow <|-- LimitsExceeded
    LimitsExceeded <|-- TimeExceeded
    InterruptAgentFlow <|-- FormatError
    InterruptAgentFlow <|-- UserInterruption
```

Sources: [src/minisweagent/exceptions.py:1-26](), [src/minisweagent/agents/default.py:15]()

---

## InterruptAgentFlow Base Class

`InterruptAgentFlow` is the functional core of the agent's control flow interruption mechanism. Unlike standard exceptions used for error reporting, these are intended to be caught by the agent's main loop to update the conversation state and potentially terminate the run [src/minisweagent/exceptions.py:1-7]().

**Implementation Details:**
- **Initialization**: Accepts a variable number of message dictionaries `*messages: dict` [src/minisweagent/exceptions.py:4-6]().
- **Data Flow**: When raised, the `DefaultAgent.run` loop catches the exception and extends `self.messages` with the content of `e.messages` [src/minisweagent/agents/default.py:115-116]().

Sources: [src/minisweagent/exceptions.py:1-6](), [src/minisweagent/agents/default.py:115-116]()

---

## Specific Exception Types

### Submitted
`Submitted` is raised when the environment or user detects a task completion [src/minisweagent/exceptions.py:9-11](). In the standard workflow, this is often triggered when the model emits a specific command that the environment interprets as a completion signal.
- **Role**: Signals a successful exit.
- **Status**: The `exit_status` in the trajectory is recorded as `"Submitted"` [tests/agents/test_default.py:149]().

### LimitsExceeded
`LimitsExceeded` is raised by the agent during the `query()` phase if safety thresholds defined in `AgentConfig` are met [src/minisweagent/exceptions.py:13-15](), [src/minisweagent/agents/default.py:132-139]().
- **Trigger**: Checked in `DefaultAgent.query()` [src/minisweagent/agents/default.py:132-139]().
- **Conditions**: 
    - `step_limit`: Maximum number of model calls (`n_calls`) [src/minisweagent/agents/default.py:26-27]().
    - `cost_limit`: Maximum accumulated USD cost (`cost`) [src/minisweagent/agents/default.py:28-29]().

### TimeExceeded
A subclass of `LimitsExceeded` specifically for wall-clock time limits [src/minisweagent/exceptions.py:17-19]().
- **Trigger**: Checked in `DefaultAgent.query()` against `wall_time_limit_seconds` [src/minisweagent/agents/default.py:140-147]().
- **Configuration**: Defined in `AgentConfig.wall_time_limit_seconds` [src/minisweagent/agents/default.py:30-31]().

### FormatError
`FormatError` is raised when the Language Model (LM) provides a response that the parsing logic cannot convert into valid actions [src/minisweagent/exceptions.py:25-26]().
- **Recovery**: The agent catches this and adds a feedback message to the history. It tracks `n_consecutive_format_errors` and will terminate with `RepeatedFormatError` if it exceeds `max_consecutive_format_errors` [src/minisweagent/agents/default.py:100-114]().
- **Cost Tracking**: Even if parsing fails, the cost of the query is billed if the exception contains cost metadata [src/minisweagent/agents/default.py:102]().

### UserInterruption
Used primarily by interactive implementations to stop the agent flow based on human input [src/minisweagent/exceptions.py:21-23]().

Sources: [src/minisweagent/exceptions.py:9-26](), [src/minisweagent/agents/default.py:26-33](), [src/minisweagent/agents/default.py:132-147]()

---

## Control Flow and Exception Handling

The `DefaultAgent.run` method implements the primary logic for handling these exceptions [src/minisweagent/agents/default.py:88-124]().

**Agent Run Loop Data Flow**

```mermaid
sequenceDiagram
    participant Agent as "DefaultAgent.run()"
    participant Step as "DefaultAgent.step()"
    participant Ex as "InterruptAgentFlow"
    participant Disk as "Trajectory File"

    loop "Until role == 'exit'"
        Agent->>Step: "Execute step()"
        alt "Normal Flow"
            Step-->>Agent: "Update messages"
        else "FormatError Caught"
            Step-->>Agent: "raise FormatError"
            Agent->>Agent: "Check max_consecutive_format_errors"
        else "InterruptAgentFlow Caught"
            Step-->>Ex: "raise [Submitted/LimitsExceeded/etc]"
            Ex-->>Agent: "Catch exception"
            Agent->>Agent: "add_messages(*e.messages)"
        else "Uncaught Exception"
            Step-->>Agent: "raise Exception"
            Agent->>Agent: "handle_uncaught_exception(e)"
        end
        
        Agent->>Disk: "self.save(path) [finally block]"
        
        Note over Agent: "Check if last message role is 'exit'"
    end
```

**Key Implementation Logic:**
1. **The Try-Except-Finally Block**: The core loop is wrapped in a block that catches `InterruptAgentFlow` and `FormatError` specifically to manage the conversation state [src/minisweagent/agents/default.py:97-120]().
2. **Persistence**: `self.save()` is called in the `finally` block, ensuring the trajectory is written to disk even on failure or interruption [src/minisweagent/agents/default.py:120-121]().
3. **Exit Condition**: The loop terminates only when the last message in the history has the role `"exit"` [src/minisweagent/agents/default.py:122-123]().

Sources: [src/minisweagent/agents/default.py:96-123](), [src/minisweagent/exceptions.py:1-26]()

---

## Uncaught Exceptions

When an exception occurs that is not a subclass of `InterruptAgentFlow` (e.g., a network error or unexpected logic error), `handle_uncaught_exception` is invoked [src/minisweagent/agents/default.py:74-86]().

**Behavior:**
- **Traceback Capture**: Captures the full error context via `traceback.format_exc()` [src/minisweagent/agents/default.py:83]().
- **Exit Message**: Formats a message with `role: "exit"`, setting `exit_status` to the exception class name and including the traceback in the `extra` field [src/minisweagent/agents/default.py:75-85]().
- **Re-raising**: The exception is re-raised after adding the exit message to the history to ensure the calling process is aware of the failure [src/minisweagent/agents/default.py:117-119]().

Sources: [src/minisweagent/agents/default.py:74-86](), [src/minisweagent/agents/default.py:117-119]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/config/README.md](src/minisweagent/config/README.md)
- [src/minisweagent/config/__init__.py](src/minisweagent/config/__init__.py)
- [src/minisweagent/run/README.md](src/minisweagent/run/README.md)
- [tests/config/test_init.py](tests/config/test_init.py)

</details>



The configuration system manages how settings are specified, merged, and applied throughout `mini-swe-agent`. It provides a flexible, multi-layered approach that combines YAML configuration files, environment variables, and command-line arguments with well-defined precedence rules.

## Overview

The configuration system is built around three core concepts:

1.  **Configuration Sources**: Settings can come from YAML files, a global `.env` file, or CLI arguments [src/minisweagent/config/__init__.py:12-61]().
2.  **Configuration Merging**: The `recursive_merge` function combines multiple configuration dictionaries with proper precedence [src/minisweagent/utils/serialize.py:6-29]().
3.  **UNSET Sentinel**: A special value that distinguishes "not specified" from "explicitly set to None" [src/minisweagent/utils/serialize.py:3]().

The system follows a **last-wins precedence** model where later configuration sources override earlier ones. This enables a flexible workflow where users can define defaults in files and selectively override them via the command line.

**Sources:** [src/minisweagent/utils/serialize.py:1-29](), [src/minisweagent/config/__init__.py:1-63]()

## Configuration Sources and Precedence

The following diagram illustrates how various configuration inputs are resolved into the final objects used by the agent using functions such as `get_config_from_spec` and `_key_value_spec_to_nested_dict`.

### Configuration Resolution Flow
```mermaid
graph TB
    subgraph "Configuration Sources (Ascending Priority)"
        DefaultYAML["1. Default YAML Config<br/>(mini.yaml or default.yaml)"]
        UserYAML["2. User YAML Files<br/>(--config file.yaml)"]
        KeyValue["3. Key-Value Overrides<br/>(--config model.name=...)"]
        CLIArgs["4. Direct CLI Arguments<br/>(--model, --yolo, --cost-limit)"]
    end
    
    subgraph "Processing Logic"
        GetConfigFromSpec["get_config_from_spec()"]
        KVtoNested["_key_value_spec_to_nested_dict()"]
        RecursiveMerge["recursive_merge()"]
        FinalConfig["Final Configuration Dict"]
    end
    
    subgraph "Code Entities"
        ModelFactory["get_model()"]
        EnvFactory["get_environment()"]
        AgentFactory["get_agent()"]
    end
    
    DefaultYAML --> GetConfigFromSpec
    UserYAML --> GetConfigFromSpec
    KeyValue --> KVtoNested
    CLIArgs --> RecursiveMerge
    GetConfigFromSpec --> RecursiveMerge
    KVtoNested --> RecursiveMerge
    RecursiveMerge --> FinalConfig
    FinalConfig --> ModelFactory
    FinalConfig --> EnvFactory
    FinalConfig --> AgentFactory
```

### Precedence Order

Configuration sources are applied in this order (later sources override earlier ones):

| Priority | Source | Example | Purpose |
|----------|--------|---------|---------|
| 1 (Lowest) | Default config file | `mini.yaml`, `default.yaml` | Base configuration for common use cases [src/minisweagent/config/README.md:1-4]() |
| 2 | User config files | `--config my_config.yaml` | Custom reusable configurations [src/minisweagent/config/__init__.py:60-61]() |
| 3 | Key-value overrides | `--config model.model_kwargs.drop_params=false` | Fine-grained overrides without editing files [src/minisweagent/config/__init__.py:31-53]() |
| 4 (Highest) | Direct CLI arguments | `--model`, `--yolo`, `--cost-limit` | Quick one-time overrides |

**Sources:** [src/minisweagent/config/__init__.py:31-61](), [tests/config/test_init.py:13-109]()

## Configuration Files

YAML configuration files define the standard behaviors for different agents and benchmarks (such as `mini.yaml`, `default.yaml`, `swebench.yaml`, and `programbench.yaml`). Built-in configs are located within the package's configuration directory and discovered via `get_config_path` [src/minisweagent/config/__init__.py:12-28]().

For details, see [Configuration Files](#5.1).

**Sources:** [src/minisweagent/config/__init__.py:12-28](), [src/minisweagent/config/README.md:1-8]()

## Global Configuration

Global settings and environment overrides are managed via environment variables (such as `MSWEA_*` settings) and persistent configuration files like `.env`. These control directory paths, execution behavior, and default environment variables.

For details, see [Global Configuration](#5.2).

**Sources:** [src/minisweagent/config/__init__.py:19]()

## Configuration Merging

Configuration merging combines dictionaries using `recursive_merge` while respecting the `UNSET` sentinel value. It handles dot-notation overrides from the command line using `_key_value_spec_to_nested_dict` [src/minisweagent/config/__init__.py:31-53]().

For details, see [Configuration Merging](#5.3).

**Sources:** [src/minisweagent/utils/serialize.py:1-29](), [src/minisweagent/config/__init__.py:31-53]()

## Template System

The template system utilizes Jinja2 to dynamically format prompts, system instructions, and observation templates. The `get_template_vars` and rendering utilities map runtime state to variables available inside agent prompts.

### Prompt Logic Mapping
```mermaid
graph LR
    subgraph "YAML Templates"
        SysTemp["agent.system_template"]
        InstTemp["agent.instance_template"]
        ObsTemp["model.observation_template"]
        ErrTemp["model.format_error_template"]
    end

    subgraph "Code Entities"
        DefaultAgent["DefaultAgent"]
        LitellmModel["LitellmModel"]
        Jinja2["Jinja2 Engine"]
    end

    subgraph "Variables"
        TaskVar["{{task}}"]
        OutputVar["{{output.output}}"]
        SysInfo["{{system}} {{release}}"]
        ErrVar["{{error}}"]
    end

    SysTemp --> Jinja2
    InstTemp --> Jinja2
    ObsTemp --> Jinja2
    ErrTemp --> Jinja2
    TaskVar --> Jinja2
    OutputVar --> Jinja2
    SysInfo --> Jinja2
    ErrVar --> Jinja2
    Jinja2 --> DefaultAgent
    Jinja2 --> LitellmModel
```

For details, see [Template System](#5.4).

**Sources:** [src/minisweagent/config/__init__.py:1-64](), [src/minisweagent/utils/serialize.py:1-29](), [tests/config/test_init.py:1-139]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/environments.md](docs/advanced/environments.md)
- [docs/advanced/yaml_configuration.md](docs/advanced/yaml_configuration.md)
- [src/minisweagent/config/benchmarks/swebench.yaml](src/minisweagent/config/benchmarks/swebench.yaml)
- [src/minisweagent/config/benchmarks/swebench_backticks.yaml](src/minisweagent/config/benchmarks/swebench_backticks.yaml)
- [src/minisweagent/config/benchmarks/swebench_modal.yaml](src/minisweagent/config/benchmarks/swebench_modal.yaml)
- [src/minisweagent/config/benchmarks/swebench_xml.yaml](src/minisweagent/config/benchmarks/swebench_xml.yaml)
- [src/minisweagent/config/default.yaml](src/minisweagent/config/default.yaml)
- [src/minisweagent/config/mini.yaml](src/minisweagent/config/mini.yaml)
- [src/minisweagent/config/mini_textbased.yaml](src/minisweagent/config/mini_textbased.yaml)
- [tests/config/test_swebench_template.py](tests/config/test_swebench_template.py)

</details>



This page covers the YAML configuration files that define agent behavior, system prompts, template formatting, and runtime settings in `mini-swe-agent`. These files control how agents interact with models and environments during task execution by mapping YAML structures to internal configuration classes.

## Configuration File Hierarchy

The configuration system resolves settings by merging base YAML files with specialized overrides. This allows for a modular design where a base benchmark config can be extended for specific cloud environments or model parsing strategies.

Title: Configuration Resolution Flow
```mermaid
graph TD
    CLI_ARGS["CLI Arguments<br/>--config / -c"] --> CONFIG_RESOLVER["get_config_from_spec"]
    YAML_FILES["YAML Config Files<br/>(mini.yaml, swebench.yaml)"] --> CONFIG_RESOLVER
    
    CONFIG_RESOLVER --> AGENT_CONFIG["AgentConfig Object"]
    
    subgraph "Built-in YAML Registry (builtin_config_dir)"
        MINI_YAML["mini.yaml<br/>Interactive Agent"]
        DEFAULT_YAML["default.yaml<br/>Basic Agent"]
        TEXT_YAML["mini_textbased.yaml<br/>Text-based Regex"]
        SWEBENCH_YAML["benchmarks/swebench.yaml<br/>SWE-Bench Base"]
        SWEBENCH_MODAL["benchmarks/swebench_modal.yaml<br/>Modal Overrides"]
    end
    
    subgraph "Component Configs"
        AGENT_SECTION["AgentConfig<br/>Templates & Limits"]
        MODEL_SECTION["ModelConfig<br/>Model Settings"]
        ENV_SECTION["EnvironmentConfig<br/>Execution Environment"]
    end
    
    YAML_FILES --> MINI_YAML
    YAML_FILES --> DEFAULT_YAML
    YAML_FILES --> SWEBENCH_YAML
    SWEBENCH_YAML -.-> SWEBENCH_MODAL
    
    AGENT_CONFIG --> AGENT_SECTION
    AGENT_CONFIG --> MODEL_SECTION
    AGENT_CONFIG --> ENV_SECTION
```

**Sources**: [src/minisweagent/config/mini.yaml:1-151](), [src/minisweagent/config/benchmarks/swebench.yaml:1-178](), [src/minisweagent/config/benchmarks/swebench_modal.yaml:1-10](), [docs/advanced/yaml_configuration.md:1-8]()

## Configuration File Structure

Each YAML configuration file contains three main sections that map directly to code entities used by the `Agent`, `Model`, and `Environment` protocols.

| Section | Purpose | Code Entity |
|---------|---------|--------------|
| `agent` | Prompts, workflow instructions, and execution limits | `minisweagent.agents.default.AgentConfig` |
| `model` | Model selection, API parameters, and observation formatting | `minisweagent.models.protocol.ModelConfig` |
| `environment` | Shell settings, working directory, and backend class | `minisweagent.environments.protocol.EnvironmentConfig` |

### Mapping YAML to Code Entities

The following diagram shows how YAML keys are ingested into Python dataclasses and Pydantic models.

Title: YAML to Code Entity Mapping
```mermaid
graph LR
    subgraph "YAML File Structure"
        Y_AGENT["agent:"]
        Y_MODEL["model:"]
        Y_ENV["environment:"]
    end

    subgraph "Code Entities (Pydantic/Dataclasses)"
        AC["AgentConfig"]
        MC["ModelConfig"]
        EC["EnvironmentConfig"]
    end

    Y_AGENT -->|"system_template"| AC
    Y_AGENT -->|"step_limit"| AC
    Y_MODEL -->|"model_name"| MC
    Y_MODEL -->|"observation_template"| MC
    Y_ENV -->|"environment_class"| EC
    Y_ENV -->|"env"| EC

    style AC stroke-dasharray: 5 5
    style MC stroke-dasharray: 5 5
    style EC stroke-dasharray: 5 5
```

**Sources**: [src/minisweagent/config/mini.yaml:1-151](), [src/minisweagent/config/default.yaml:1-171](), [src/minisweagent/agents/default.py:7-7](), [tests/config/test_swebench_template.py:174-181]()

## Agent Configuration Section

The `agent` section defines the core behavior and templates used by the agent loop. It includes the logic for how the agent should reason and interact with the shell.

### Key Agent Options

| Option | Type | Purpose | File Reference |
|--------|------|---------|----------------|
| `system_template` | String | Base system prompt defining the persona and interaction rules | [src/minisweagent/config/mini.yaml:2-3]() |
| `instance_template` | String | Task-specific prompt including the `{{task}}` variable and workflow | [src/minisweagent/config/mini.yaml:4-53]() |
| `step_limit` | Integer | Maximum execution steps (0 = unlimited) | [src/minisweagent/config/mini.yaml:101-101]() |
| `cost_limit` | Float | Maximum dollar amount allowed for the run | [src/minisweagent/config/mini.yaml:102-102]() |
| `mode` | String | Interaction mode (e.g., `confirm` for human-in-the-loop) | [src/minisweagent/config/mini.yaml:103-103]() |

**Sources**: [src/minisweagent/config/mini.yaml:1-103](), [src/minisweagent/config/default.yaml:1-105]()

## Model Configuration Section

The `model` section controls how the agent communicates with LLMs and how it perceives tool outputs.

### Template Processing

The `observation_template` is a Jinja2 template that processes the `RunOutput` from the environment. It often includes logic to truncate long outputs to stay within context limits. For example, `mini.yaml` provides both `output_head` and `output_tail` if the result exceeds 10,000 characters [src/minisweagent/config/mini.yaml:113-128](). Benchmark configs like `swebench.yaml` use a similar pattern but with XML-like tags for the model to parse [src/minisweagent/config/benchmarks/swebench.yaml:131-158]().

Title: Observation Template Logic
```mermaid
graph TD
    ENV_OUT["Environment Output (RunOutput)"] --> JINJA["Jinja2 Template Engine"]
    JINJA -->|"< 10000 chars"| FULL_OUT["Full Output Block"]
    JINJA -->|"> 10000 chars"| TRUNC_OUT["Head/Tail + Elided Count"]
    
    FULL_OUT --> MODEL_MSG["User Message to Model"]
    TRUNC_OUT --> MODEL_MSG
```

### Model Selection and Parameters

- `model_name`: The identifier used by the provider (e.g., `gpt-5-mini`) [src/minisweagent/config/benchmarks/swebench_modal.yaml:42-42]().
- `model_kwargs`: Parameters passed to the underlying API call, such as `drop_params: true` to strip unsupported parameters for specific providers [src/minisweagent/config/mini.yaml:150-151]().
- `format_error_template`: Instructions sent back to the model when it fails to produce a valid tool call or exceeds token limits [src/minisweagent/config/mini.yaml:129-149]().

**Sources**: [src/minisweagent/config/mini.yaml:111-151](), [src/minisweagent/config/benchmarks/swebench.yaml:130-178](), [src/minisweagent/config/benchmarks/swebench_modal.yaml:41-46](), [tests/config/test_swebench_template.py:57-108]()

## Environment Configuration Section

The `environment` section configures the shell environment where commands are executed.

### Environment Options

| Option | Purpose | Example |
|--------|---------|---------|
| `environment_class` | Backend type | `docker`, `local`, `swerex_modal` |
| `cwd` | Initial working directory | `"/testbed"` |
| `timeout` | Command execution timeout in seconds | `60` |
| `env` | Dictionary of shell environment variables | `PAGER: cat`, `PIP_PROGRESS_BAR: 'off'` |
| `interpreter` | The shell used to run commands | `["bash", "-c"]` |

In `swebench_modal.yaml`, the `environment_class` is set to `swerex_modal` to redirect execution to Modal's cloud infrastructure, including specific timeouts for image building [src/minisweagent/config/benchmarks/swebench_modal.yaml:18-32]().

**Sources**: [src/minisweagent/config/mini.yaml:104-110](), [src/minisweagent/config/benchmarks/swebench.yaml:115-128](), [src/minisweagent/config/benchmarks/swebench_modal.yaml:18-35](), [docs/advanced/environments.md:14-31]()

## Built-in Configuration Files

The project includes several pre-configured YAML files for different use cases:

- **`mini.yaml`**: The default for the `mini` CLI. Uses native tool-calling (JSON) format and `confirm` mode [src/minisweagent/config/mini.yaml:1-151]().
- **`default.yaml`**: A text-based configuration that uses regex parsing for `mswea_bash_command` blocks instead of native tool calls [src/minisweagent/config/default.yaml:1-171]().
- **`mini_textbased.yaml`**: A version of the interactive agent configured to use text-based regex parsing for actions [src/minisweagent/config/mini_textbased.yaml:1-171]().
- **`benchmarks/swebench.yaml`**: Optimized for the SWE-bench benchmark. Includes specific instructions for creating git patches and submitting via `COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT` [src/minisweagent/config/benchmarks/swebench.yaml:75-111]().
- **`benchmarks/swebench_backticks.yaml`**: A variant of the SWE-bench config that uses backtick-delimited bash blocks instead of tool calls [src/minisweagent/config/benchmarks/swebench_backticks.yaml:1-16]().
- **`benchmarks/swebench_xml.yaml`**: A variant that uses XML tags (`<mswea_bash_command>`) for action parsing [src/minisweagent/config/benchmarks/swebench_xml.yaml:1-13]().
- **`benchmarks/swebench_modal.yaml`**: Overrides the environment to use Modal cloud sandboxes for SWE-bench execution [src/minisweagent/config/benchmarks/swebench_modal.yaml:1-46]().

**Sources**: [src/minisweagent/config/mini.yaml:1-151](), [src/minisweagent/config/default.yaml:1-171](), [src/minisweagent/config/benchmarks/swebench.yaml:1-178](), [src/minisweagent/config/benchmarks/swebench_backticks.yaml:1-16](), [src/minisweagent/config/benchmarks/swebench_xml.yaml:1-13](), [src/minisweagent/config/benchmarks/swebench_modal.yaml:1-46](), [tests/config/test_swebench_template.py:19-173]()

---

# Page: Global Configuration

# Global Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/global_configuration.md](docs/advanced/global_configuration.md)
- [docs/usage/swebench.md](docs/usage/swebench.md)
- [src/minisweagent/agents/utils/__init__.py](src/minisweagent/agents/utils/__init__.py)
- [src/minisweagent/agents/utils/prompt_user.py](src/minisweagent/agents/utils/prompt_user.py)
- [src/minisweagent/run/utilities/config.py](src/minisweagent/run/utilities/config.py)

</details>



This page documents the global configuration system for `mini-swe-agent`, which uses environment variables and a `.env` file to manage settings that apply across all agent runs. Global configuration includes API keys, default models, cost limits, and system-wide preferences.

For agent-specific settings like prompts and behavior parameters, see [Configuration Files](5.1).

## Purpose and Scope

Global configuration in `mini-swe-agent` manages:

- **API credentials** - Keys for various LLM providers (e.g., `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`).
- **Default model selection** - The model to use when not specified elsewhere (`MSWEA_MODEL_NAME`).
- **Cost and safety limits** - Global spending and call limits (`MSWEA_GLOBAL_COST_LIMIT`, `MSWEA_GLOBAL_CALL_LIMIT`).
- **System paths** - Locations for config files, executables, and templates.
- **First-time setup state** - Whether the setup wizard has been completed (`MSWEA_CONFIGURED`).

These settings are stored as environment variables or in a `.env` file in the global configuration directory. Unlike YAML configuration files which define agent behavior for specific runs, global configuration provides system-wide defaults and credentials.

Sources: [docs/advanced/global_configuration.md:1-13](), [src/minisweagent/run/utilities/config.py:34-52](), [docs/advanced/global_configuration.md:83-97]()

## Configuration Directory and File Location

The global configuration directory is determined at package import time in the core `__init__.py` file. The resolution follows this precedence:

1.  **`MSWEA_GLOBAL_CONFIG_DIR` environment variable** - If set, this path is used directly [src/minisweagent/__init__.py:26-26]().
2.  **Platform-specific default** - Uses `platformdirs.user_config_dir("mini-swe-agent")` [src/minisweagent/__init__.py:26-26]().

The `.env` file is located at `global_config_dir / ".env"` and is automatically loaded when the package is imported using `dotenv.load_dotenv(dotenv_path=global_config_file)` [src/minisweagent/__init__.py:28-36](). Additionally, persistent history for interactive sessions is stored in `global_config_dir / "interactive_history.txt"` [src/minisweagent/agents/utils/prompt_user.py:7-7]().

**Natural Language to Code Entity Mapping: Configuration Resolution**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserEnv["User Environment Variables"]
        DotEnvFile["Persistent .env File"]
        FirstRun["First Time User Experience"]
        InteractiveHist["Interactive Shell History"]
    end

    subgraph "Code Entity Space"
        PackageInit["minisweagent/__init__.py"]
        GlobalDir["global_config_dir"]
        GlobalFile["global_config_file"]
        LoadDotEnv["dotenv.load_dotenv()"]
        ConfigUtil["run/utilities/config.py"]
        ConfiguredFlag["MSWEA_CONFIGURED"]
        PromptUser["agents/utils/prompt_user.py"]
    end

    UserEnv --> PackageInit
    PackageInit --> GlobalDir
    GlobalDir --> GlobalFile
    GlobalFile --> LoadDotEnv
    FirstRun --> ConfigUtil
    ConfigUtil --> ConfiguredFlag
    ConfiguredFlag -- "Stored in" --> GlobalFile
    GlobalDir --> PromptUser
    PromptUser --> InteractiveHist
```

Sources: [src/minisweagent/__init__.py:23-36](), [docs/advanced/global_configuration.md:14-18](), [src/minisweagent/run/utilities/config.py:18-22](), [src/minisweagent/agents/utils/prompt_user.py:5-9]()

## Configuration Precedence

Settings are resolved in the following order, with earlier sources taking precedence:

1.  **CLI arguments** - Explicit flags passed to commands like `mini --model anthropic/claude-sonnet-4-5-20250929`.
2.  **Environment variables** - System environment variables set via `export` or `setx`.
3.  **`.env` file** - Variables defined in the global `.env` file.
4.  **YAML configuration** - Settings in YAML config files (lower priority for shared settings).
5.  **Built-in defaults** - Hardcoded defaults in the codebase.

Sources: [docs/advanced/global_configuration.md:14-18](), [docs/advanced/global_configuration.md:50-57]()

## Configuration Management Commands

The `mini-extra config` command suite (implemented in `src/minisweagent/run/utilities/config.py`) provides utilities for managing the global `.env` file.

### Interactive Setup (`mini-extra config setup`)

Interactive wizard for configuration. It prompts for:
- Default model name (e.g., `anthropic/claude-opus-4-6-20260205`).
- API key name and value.
- Sets `MSWEA_CONFIGURED=true` flag [src/minisweagent/run/utilities/config.py:92-92]().

The function `configure_if_first_time()` checks the `MSWEA_CONFIGURED` environment variable and triggers this setup if it is missing [src/minisweagent/run/utilities/config.py:62-67]().

Implementation: [src/minisweagent/run/utilities/config.py:69-97]()

### Key-Value Management

-   **`mini-extra config set KEY VALUE`**: Uses `dotenv.set_key()` to write to the `.env` file and calls `_reload_config()` to update the current process [src/minisweagent/run/utilities/config.py:99-111]().
-   **`mini-extra config unset KEY`**: Uses `dotenv.unset_key()` to remove a key from the `.env` file [src/minisweagent/run/utilities/config.py:113-119]().
-   **`mini-extra config edit`**: Opens the `.env` file in the editor defined by `$EDITOR` (defaults to `nano`) [src/minisweagent/run/utilities/config.py:122-127]().

Sources: [src/minisweagent/run/utilities/config.py:1-131](), [docs/advanced/global_configuration.md:19-48]()

## Environment Variables Reference

### Model and API Configuration

| Variable | Purpose | Default |
|----------|---------|---------|
| `MSWEA_MODEL_NAME` | Default model to use | Not set |
| `ANTHROPIC_API_KEY` | Anthropic API key | Not set |
| `OPENAI_API_KEY` | OpenAI API key | Not set |
| `GEMINI_API_KEY` | Google Gemini API key | Not set |
| `LITELLM_MODEL_REGISTRY_PATH` | Path to custom model registry | Not set |

Sources: [docs/advanced/global_configuration.md:64-81](), [src/minisweagent/run/utilities/config.py:42-44]()

### Cost Tracking and Limits

| Variable | Purpose | Default |
|----------|---------|---------|
| `MSWEA_COST_TRACKING` | Set to `ignore_errors` to bypass cost tracking errors | `default` |
| `MSWEA_GLOBAL_CALL_LIMIT` | Global limit on number of model calls | `0` (no limit) |
| `MSWEA_GLOBAL_COST_LIMIT` | Global cost limit in USD | `0` (no limit) |
| `MSWEA_MODEL_RETRY_STOP_AFTER_ATTEMPT` | Number of retry attempts for model API calls | `10` |

Sources: [docs/advanced/global_configuration.md:70-97](), [docs/usage/swebench.md:139-142]()

### Path Configuration

| Variable | Purpose | Default |
|----------|---------|---------|
| `MSWEA_CONFIG_DIR` | Custom directory for agent config files | Not set |
| `MSWEA_MINI_CONFIG_PATH` | Config path for `mini` run script | `package_dir/config/mini.yaml` |
| `MSWEA_INSPECTOR_STYLE_PATH` | Style path for trajectory inspector | `package_dir/config/inspector.tcss` |
| `MSWEA_SILENT_STARTUP` | Suppress version and config path printout at startup | `False` |

Sources: [docs/advanced/global_configuration.md:101-113](), [src/minisweagent/__init__.py:30-35]()

### Environment Executables

| Variable | Purpose | Default |
|----------|---------|---------|
| `MSWEA_SINGULARITY_EXECUTABLE` | Path/name to singularity/apptainer | `singularity` |
| `MSWEA_DOCKER_EXECUTABLE` | Path/name to docker | `docker` |
| `MSWEA_BUBBLEWRAP_EXECUTABLE` | Path/name to bubblewrap | `bwrap` |

Sources: [docs/advanced/global_configuration.md:117-129]()

### Custom Run Script

| Variable | Purpose | Default |
|----------|---------|---------|
| `MSWEA_DEFAULT_RUN` | Default run script entry point for the main CLI | `minisweagent.run.mini` |

Sources: [docs/advanced/global_configuration.md:133-137]()

## Data Flow: Global Configuration Lifecycle

The following diagram illustrates how the system initializes global settings and handles first-time configuration.

```mermaid
sequenceDiagram
    participant CLI as "mini / mini-extra"
    participant Init as "minisweagent/__init__.py"
    participant DotEnv as "python-dotenv"
    participant ConfigUtil as "run/utilities/config.py"
    participant Env as "os.environ"

    CLI->>Init: Import package
    Init->>DotEnv: load_dotenv(global_config_file)
    DotEnv-->>Env: Populate environment variables
    
    alt MSWEA_CONFIGURED not in Env
        Note over CLI, Env: Triggered by run scripts calling configure_if_first_time()
        CLI->>ConfigUtil: configure_if_first_time()
        ConfigUtil->>CLI: Prompt user for Model/Key
        CLI->>ConfigUtil: User input
        ConfigUtil->>DotEnv: set_key(...)
        ConfigUtil->>DotEnv: set_key("MSWEA_CONFIGURED", "true")
        ConfigUtil->>ConfigUtil: _reload_config()
        ConfigUtil->>DotEnv: load_dotenv(override=True)
    end

    CLI->>Env: os.getenv("MSWEA_MODEL_NAME")
```

Sources: [src/minisweagent/__init__.py:23-36](), [src/minisweagent/run/utilities/config.py:21-23](), [src/minisweagent/run/utilities/config.py:62-67]()

---

# Page: Configuration Merging

# Configuration Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/config/__init__.py](src/minisweagent/config/__init__.py)
- [src/minisweagent/run/mini.py](src/minisweagent/run/mini.py)
- [tests/config/test_init.py](tests/config/test_init.py)
- [tests/run/test_cli_integration.py](tests/run/test_cli_integration.py)
- [tests/run/test_local.py](tests/run/test_local.py)
- [tests/run/test_run_hello_world.py](tests/run/test_run_hello_world.py)
- [tests/test_data/update_outputs_local.py](tests/test_data/update_outputs_local.py)

</details>



## Purpose and Scope

This document explains the configuration merging system in `mini-swe-agent`, specifically how the `recursive_merge` function combines multiple configuration dictionaries with proper precedence handling. This page focuses on the merging algorithm itself, the `UNSET` sentinel pattern, and how CLI arguments are transformed into nested dictionaries for merging.

For information about configuration file formats and structure, see [Configuration Files](5.1). For global `.env` settings and environment variables, see [Global Configuration](5.2). For template variable substitution, see [Template System](5.4).

## The recursive_merge Function

The `recursive_merge` function is the core of the configuration system. It merges multiple dictionaries recursively, with later dictionaries taking precedence over earlier ones.

### Algorithm Overview

The following diagram illustrates the data flow and logic within `recursive_merge`.

**Data Flow: recursive_merge Logic**
```mermaid
graph TB
    Start["recursive_merge(*dictionaries)"]
    CheckEmpty{"dictionaries<br/>empty?"}
    ReturnEmpty["return {}"]
    InitResult["result = {}"]
    LoopDicts{"For each<br/>dict in<br/>dictionaries"}
    CheckNone{"dict is None?"}
    SkipDict["Skip to next dict"]
    LoopKeys{"For each<br/>key, value<br/>in dict"}
    CheckUnset{"value is<br/>UNSET?"}
    SkipKey["Skip to next key"]
    CheckBothDict{"result[key] and value<br/>both isinstance(dict)?"}
    RecursiveMerge["result[key] =<br/>recursive_merge(result[key], value)"]
    CheckValueDict{"value is<br/>isinstance(dict)?"}
    FilterUnset["result[key] =<br/>recursive_merge(value)"]
    DirectAssign["result[key] = value"]
    ReturnResult["return result"]
    
    Start --> CheckEmpty
    CheckEmpty -->|Yes| ReturnEmpty
    CheckEmpty -->|No| InitResult
    InitResult --> LoopDicts
    LoopDicts -->|dict| CheckNone
    CheckNone -->|Yes| SkipDict
    CheckNone -->|No| LoopKeys
    SkipDict --> LoopDicts
    LoopKeys -->|key,value| CheckUnset
    CheckUnset -->|Yes| SkipKey
    CheckUnset -->|No| CheckBothDict
    SkipKey --> LoopKeys
    CheckBothDict -->|Yes| RecursiveMerge
    CheckBothDict -->|No| CheckValueDict
    RecursiveMerge --> LoopKeys
    CheckValueDict -->|Yes| FilterUnset
    CheckValueDict -->|No| DirectAssign
    FilterUnset --> LoopKeys
    DirectAssign --> LoopKeys
    LoopKeys -->|done| LoopDicts
    LoopDicts -->|done| ReturnResult
```

Sources: `recursive_merge` implementation in `src/minisweagent/utils/serialize.py` [src/minisweagent/utils/serialize.py:6-29]().

### Key Behaviors

The function implements several important behaviors:

| Scenario | Behavior | Example |
|----------|----------|---------|
| **Both nested dicts** | Recursive merge | `{"a": {"x": 1}}` + `{"a": {"y": 2}}` → `{"a": {"x": 1, "y": 2}}` |
| **Dict overrides non-dict** | Replace with dict | `{"a": "string"}` + `{"a": {"x": 1}}` → `{"a": {"x": 1}}` |
| **Non-dict overrides dict** | Replace with value | `{"a": {"x": 1}}` + `{"a": "string"}` → `{"a": "string"}` |
| **Value is UNSET** | Skip key entirely | `{"a": 1}` + `{"a": UNSET}` → `{"a": 1}` |
| **Dict is None** | Skip entire dict | `{"a": 1}` + `None` + `{"b": 2}` → `{"a": 1, "b": 2}` |
| **List values** | Override, not merge | `{"x": [1, 2]}` + `{"x": [3]}` → `{"x": [3]}` |

Sources: [src/minisweagent/utils/serialize.py:6-29](), [tests/utils/test_serialize.py:14-82]()

## The UNSET Sentinel Pattern

The `UNSET` sentinel is a unique object defined at [src/minisweagent/utils/serialize.py:3]() that allows the system to distinguish between "the user did not specify this argument" and "the user explicitly set this to a falsy value (like None, 0, or False)".

### Why UNSET is Necessary

Without `UNSET`, optional CLI arguments would default to `None`. When merged, these `None` values would overwrite valid defaults in the configuration files. By using `UNSET`, `recursive_merge` knows to skip the key, preserving the lower-precedence default.

**Logic: Sentinel Handling**
```mermaid
graph TB
    CLI["CLI Argument (typer.Option)"]
    DefaultVal["Default = None"]
    CheckValue{"Value is None?"}
    SetUnset["config['key'] = UNSET"]
    SetValue["config['key'] = user_value"]
    Merge["recursive_merge(...)"]
    SkipKey["Key skipped in merge"]
    ApplyKey["Key applied to result"]

    CLI --> DefaultVal
    DefaultVal --> CheckValue
    CheckValue -->|Yes| SetUnset
    CheckValue -->|No| SetValue
    SetUnset --> Merge
    SetValue --> Merge
    Merge -->|If UNSET| SkipKey
    Merge -->|If Value| ApplyKey
```

Sources: [src/minisweagent/utils/serialize.py:3](), [src/minisweagent/utils/serialize.py:20-21](), [src/minisweagent/run/mini.py:73-91]()

### Filtering Nested UNSET Values

The algorithm also filters nested dictionaries that contain only `UNSET` values. At [src/minisweagent/utils/serialize.py:24-26](), when a value is a dictionary, it is recursively merged even if it is not merging with an existing key. This ensures that:

```python
{"run": {"task": UNSET}} → {"run": {}}
{"a": {"b": {"c": UNSET}}} → {"a": {"b": {}}}
```

Sources: [src/minisweagent/utils/serialize.py:24-26](), [tests/utils/test_serialize.py:141-149]()

## Key-Value Overrides and Config Specs

The CLI allows users to provide configuration via the `-c` or `--config` flag. This flag accepts three types of input, handled by `get_config_from_spec`:
1. **Filenames**: e.g., `mini.yaml` (searched in builtin and user directories) [src/minisweagent/config/__init__.py:12-28]().
2. **Paths**: Direct paths to YAML files.
3. **Key-Value Pairs**: e.g., `model.model_name=gpt-4o`.

### Key-Value Parsing

The function `_key_value_spec_to_nested_dict` converts dot-notated strings into nested dictionaries. It also attempts to parse the value as JSON (handling numbers, booleans, and lists) before falling back to a raw string [src/minisweagent/config/__init__.py:31-53]().

**Code Entity Mapping: CLI Spec to Dict**
```mermaid
graph LR
    Spec["'agent.mode=yolo'"]
    KVFunc["_key_value_spec_to_nested_dict"]
    Split["split('=')"]
    DotSplit["split('.')"]
    JSONLoad["json.loads(value)"]
    Dict["{'agent': {'mode': 'yolo'}}"]

    Spec --> KVFunc
    KVFunc --> Split
    Split --> DotSplit
    Split --> JSONLoad
    DotSplit --> Dict
    JSONLoad --> Dict
```

Sources: [src/minisweagent/config/__init__.py:31-53](), [src/minisweagent/config/__init__.py:56-61](), [tests/config/test_init.py:17-95]()

## Configuration Precedence Order

The precedence of configuration sources is determined by the order of arguments passed to `recursive_merge`. Later arguments in the list override earlier ones. In `mini.py`, the CLI arguments are converted into a final dictionary that is appended to the list of configs, giving them the highest precedence [src/minisweagent/run/mini.py:73-92]().

**Precedence Hierarchy (Highest to Lowest)**
```mermaid
graph TD
    P1["1. CLI Direct Arguments<br/>(--model, --task, --yolo)"]
    P2["2. Key-Value Overrides<br/>(-c model.temp=0)"]
    P3["3. User Config Files<br/>(-c my_config.yaml)"]
    P4["4. Default Config File<br/>(mini.yaml)"]

    P1 -->|Overrides| P2
    P2 -->|Overrides| P3
    P3 -->|Overrides| P4
```

Sources: [src/minisweagent/utils/serialize.py:9](), [src/minisweagent/config/__init__.py:56-61](), [src/minisweagent/run/mini.py:72-92]()

## Merging Examples

### Nested Dictionary Merge
```python
# Source 1 (Default)
{"model": {"model_name": "gpt-4o", "temperature": 0.0}}
# Source 2 (-c model.temperature=0.7)
{"model": {"temperature": 0.7}}

# Result
{"model": {"model_name": "gpt-4o", "temperature": 0.7}}
```

### Type Replacement
```python
# Source 1
{"environment": {"environment_class": "docker"}}
# Source 2 (CLI --environment-class local)
{"environment": {"environment_class": "local"}}

# Result
{"environment": {"environment_class": "local"}}
```

### JSON Value Parsing
The `_key_value_spec_to_nested_dict` function uses `json.loads` to correctly interpret types from the CLI string [src/minisweagent/config/__init__.py:40-43]().

| CLI String | Resulting Dict Value | Type |
|------------|----------------------|------|
| `count=42` | `42` | `int` |
| `temp=0.7` | `0.7` | `float` |
| `enabled=true` | `True` | `bool` |
| `tags=["a","b"]` | `["a", "b"]` | `list` |
| `meta={"id":1}` | `{"id": 1}` | `dict` |

Sources: [src/minisweagent/config/__init__.py:40-43](), [tests/config/test_init.py:31-60]()

---

# Page: Template System

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/agents/default.py](src/minisweagent/agents/default.py)
- [src/minisweagent/config/default.yaml](src/minisweagent/config/default.yaml)
- [src/minisweagent/config/mini.yaml](src/minisweagent/config/mini.yaml)
- [src/minisweagent/config/mini_textbased.yaml](src/minisweagent/config/mini_textbased.yaml)
- [tests/agents/test_default.py](tests/agents/test_default.py)
- [tests/config/test_swebench_template.py](tests/config/test_swebench_template.py)

</details>



The template system in mini-SWE-agent uses Jinja2 templating to dynamically generate messages sent to the language model and format observations. This enables flexible configuration of agent behavior through YAML files without modifying code. Templates are rendered with variables from multiple sources including configuration, environment, model, and task-specific data.

## Template Rendering Architecture

The template system is primarily managed by the `DefaultAgent` class [src/minisweagent/agents/default.py:38](). It uses Jinja2 with `StrictUndefined` [src/minisweagent/agents/default.py:11](), [src/minisweagent/agents/default.py:67]() to ensure that any missing template variables trigger an explicit error rather than failing silently.

### Data Flow and Code Entities

The following diagram bridges the natural language concepts of the template system to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Code Entity Space"
        AGENT["DefaultAgent<br/>(minisweagent.agents.default)"]
        CONFIG["AgentConfig<br/>(Pydantic BaseModel)"]
        MODEL_PROTO["Model Protocol<br/>(get_template_vars)"]
        ENV_PROTO["Environment Protocol<br/>(get_template_vars)"]
        JINJA["jinja2.Template<br/>(StrictUndefined)"]
    end

    subgraph "Natural Language Space"
        VAR_SOURCE["Variable Sources"]
        RENDER_PROC["Rendering Process"]
        MSG_FLOW["Message Flow"]
    end

    AGENT -- "initializes with" --> CONFIG
    AGENT -- "calls" --> MODEL_PROTO
    AGENT -- "calls" --> ENV_PROTO
    AGENT -- "uses" --> JINJA

    CONFIG -- "provides" --> VAR_SOURCE
    MODEL_PROTO -- "provides" --> VAR_SOURCE
    ENV_PROTO -- "provides" --> VAR_SOURCE
    
    VAR_SOURCE -- "input to" --> RENDER_PROC
    RENDER_PROC -- "produces" --> MSG_FLOW
    JINJA -- "implements" --> RENDER_PROC
```

**Diagram: Mapping System Concepts to Code Entities**

Sources: [src/minisweagent/agents/default.py:11-11](), [src/minisweagent/agents/default.py:19-67]()

## Variable Sources and Precedence

The `get_template_vars` method in `DefaultAgent` [src/minisweagent/agents/default.py:52]() aggregates data from multiple components using `recursive_merge` [src/minisweagent/agents/default.py:53](). This creates a unified context for Jinja2 rendering.

```mermaid
graph LR
    subgraph "Variable Merging (Precedence: Bottom Overrides Top)"
        V1["AgentConfig.model_dump()<br/>(system_template, step_limit, etc.)"]
        V2["Environment.get_template_vars()<br/>(system, release, machine, etc.)"]
        V3["Model.get_template_vars()<br/>(model_name, etc.)"]
        V4["Internal Stats<br/>(n_model_calls, model_cost, elapsed_seconds)"]
        V5["self.extra_template_vars<br/>(task, etc.)"]
        V6["Runtime kwargs<br/>(output, error, actions)"]
    end
    
    V1 --> V2 --> V3 --> V4 --> V5 --> V6
    V6 --> RENDER["Jinja2 Environment"]
```

**Diagram: Variable Precedence Chain**

The precedence order (highest priority last) is:
1. **Agent Configuration**: Values from the `AgentConfig` Pydantic model [src/minisweagent/agents/default.py:54]().
2. **Environment**: System-level information provided by the execution environment via `env.get_template_vars()` [src/minisweagent/agents/default.py:55]().
3. **Model**: Model-specific variables provided via `model.get_template_vars()` [src/minisweagent/agents/default.py:56]().
4. **Agent State**: Live counters for `n_model_calls`, `model_cost`, and `elapsed_seconds` [src/minisweagent/agents/default.py:57-61]().
5. **Persistent Extra Vars**: Variables like `task` that are set when `run()` is called and stored in `self.extra_template_vars` [src/minisweagent/agents/default.py:62](), [src/minisweagent/agents/default.py:90]().
6. **Immediate Kwargs**: Variables passed directly to the `get_template_vars` call during execution [src/minisweagent/agents/default.py:63]().

Sources: [src/minisweagent/agents/default.py:52-64](), [src/minisweagent/utils/serialize.py:16-16]()

## Key Templates and Their Roles

Templates are defined in the `AgentConfig` class [src/minisweagent/agents/default.py:19-34]() and configured via YAML files like `mini.yaml` [src/minisweagent/config/mini.yaml:1-151](). Note that `AgentConfig` requires `system_template` and `instance_template` to be explicitly provided [src/minisweagent/agents/default.py:22-25](), [tests/config/test_swebench_template.py:180-181]().

| Template Key | Purpose | Variables Commonly Used |
|--------------|---------|-------------------------|
| `system_template` | Defines the agent's identity and high-level rules [src/minisweagent/agents/default.py:22](). | None (usually static) |
| `instance_template` | Sets the specific task and provides environment context [src/minisweagent/agents/default.py:24](). | `{{task}}`, `{{system}}`, `{{machine}}` |
| `observation_template` | Formats the result of a bash command (defined in `model` config) [src/minisweagent/config/mini.yaml:112](). | `{{output.output}}`, `{{output.returncode}}` |
| `format_error_template` | Instructions sent when the LLM fails to follow formatting rules [src/minisweagent/config/mini.yaml:129](). | `{{error}}`, `{{actions}}`, `{{finish_reason}}` |

Sources: [src/minisweagent/agents/default.py:22-25](), [src/minisweagent/config/mini.yaml:2-149](), [tests/config/test_swebench_template.py:174-181]()

## Implementation Detail: Rendering Observations

Rendering observations is a critical loop. When an action is executed, the `Environment` returns an output object (often containing `returncode` and `output` strings) [tests/config/test_swebench_template.py:11-16](). The `DefaultAgent` then uses the `Model` to format this into a message using the `observation_template` [src/minisweagent/agents/default.py:155]().

```mermaid
sequenceDiagram
    participant A as DefaultAgent
    participant E as Environment
    participant M as Model
    participant J as Jinja2

    A->>E: execute(action)
    E-->>A: returns output
    A->>M: format_observation_messages(message, outputs, template_vars)
    M->>J: render(observation_template, output=output, **template_vars)
    J-->>M: Rendered String
    M-->>A: list[dict] (formatted messages)
```

**Diagram: Observation Rendering Sequence**

Sources: [src/minisweagent/agents/default.py:154-157](), [src/minisweagent/config/mini.yaml:112-128]()

### Handling Long Outputs
Default templates (e.g., in `mini.yaml` [src/minisweagent/config/mini.yaml:113-128]() and `default.yaml` [src/minisweagent/config/default.yaml:119-141]()) include logic to elide middle sections of command outputs if they exceed 10,000 characters to prevent context window exhaustion. This logic is verified in benchmark-specific configurations as well [tests/config/test_swebench_template.py:57-107]().

```jinja
{%- if output.output | length < 10000 -%}
{
  "returncode": {{ output.returncode }},
  "output": {{ output.output | tojson }}
}
{%- else -%}
{
  "returncode": {{ output.returncode }},
  "output_head": {{ output.output[:5000] | tojson }},
  "output_tail": {{ output.output[-5000:] | tojson }},
  "elided_chars": {{ output.output | length - 10000 }}
}
{%- endif -%}
```

Sources: [src/minisweagent/config/mini.yaml:113-128](), [tests/config/test_swebench_template.py:57-107]()

## Summary of Available Variables

The following variables are standard across most renderings:

*   **From `AgentConfig`**: `step_limit`, `cost_limit`, `wall_time_limit_seconds` [src/minisweagent/agents/default.py:26-31]().
*   **From `Environment`**: `system` (e.g., "Linux"/"Darwin"), `release`, `version`, `machine` [src/minisweagent/config/mini.yaml:51-53]().
*   **From `DefaultAgent`**: `n_model_calls`, `model_cost`, `elapsed_seconds` [src/minisweagent/agents/default.py:57-61]().
*   **From Task Execution**: `task` [src/minisweagent/agents/default.py:90]().
*   **From Runtime (Observation)**: `output` (contains `returncode`, `output`, and optional `exception_info`) [src/minisweagent/config/mini.yaml:115-117]().
*   **From Runtime (Error)**: `error`, `actions`, and `finish_reason` (used in `format_error_template`) [src/minisweagent/config/mini.yaml:130-149]().

Sources: [src/minisweagent/agents/default.py:52-64](), [src/minisweagent/config/mini.yaml:51-149]()

---

# Page: Benchmark Integration

# Benchmark Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/run/benchmarks/programbench.py](src/minisweagent/run/benchmarks/programbench.py)
- [src/minisweagent/run/benchmarks/swebench.py](src/minisweagent/run/benchmarks/swebench.py)
- [src/minisweagent/run/benchmarks/utils/common.py](src/minisweagent/run/benchmarks/utils/common.py)
- [src/minisweagent/run/utilities/mini_extra.py](src/minisweagent/run/utilities/mini_extra.py)
- [tests/run/test_programbench.py](tests/run/test_programbench.py)

</details>



This document covers the benchmark integration features of `mini-swe-agent`, specifically focusing on **SWE-bench** and **ProgramBench**. These integrations provide automated pipelines for evaluating agents on real-world software engineering tasks and reverse-engineering challenges.

For information about the core agent architecture, see [Core Architecture](#4). For details on configuration, see [Configuration System](#5).

---

## Overview

Benchmark integration is provided through the `mini-extra` utility, which acts as a central entry point for specialized run scripts [src/minisweagent/run/utilities/mini_extra.py:3-6]().

| Benchmark | Command | Purpose |
|-----------|---------|---------|
| **SWE-bench** | `mini-extra swebench` | Large-scale evaluation of GitHub issue resolution. |
| **SWE-bench** | `mini-extra swebench-single` | Interactive debugging of a single issue instance. |
| **ProgramBench** | `mini-extra programbench` | Evaluation on reverse-engineering and code generation tasks. |

Sources: [src/minisweagent/run/utilities/mini_extra.py:13-19]()

### Integration Architecture

The following diagram illustrates how the benchmark scripts bridge high-level task descriptions to specific code entities and execution environments.

Title: Benchmark Pipeline Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        ISSUE["GitHub Issue / Problem Statement"]
        CONFIG_YAML["Benchmark Config (YAML)"]
    end

    subgraph "Benchmark Scripts"
        SB_RUN["swebench.py"]
        PB_RUN["programbench.py"]
        PROGRESS["RunBatchProgressManager"]
    end

    subgraph "Code Entity Space"
        ENV_FACTORY["get_environment()"]
        DOCKER_ENV["DockerEnvironment"]
        PT_AGENT["ProgressTrackingAgent"]
        TRAJ_SAVE["agent.save()"]
    end

    ISSUE --> SB_RUN
    ISSUE --> PB_RUN
    CONFIG_YAML --> SB_RUN
    CONFIG_YAML --> PB_RUN

    SB_RUN --> ENV_FACTORY
    PB_RUN --> ENV_FACTORY
    ENV_FACTORY --> DOCKER_ENV
    
    SB_RUN --> PT_AGENT
    PB_RUN --> PT_AGENT
    
    PT_AGENT --> PROGRESS
    PT_AGENT --> TRAJ_SAVE
```
Sources: [src/minisweagent/run/benchmarks/swebench.py:122-178](), [src/minisweagent/run/benchmarks/programbench.py:63-117]()

---

## SWE-bench Integration

SWE-bench evaluates an agent's ability to resolve real GitHub issues. `mini-swe-agent` supports multiple subsets (Lite, Verified, Full, etc.) via HuggingFace datasets defined in `DATASET_MAPPING` [src/minisweagent/run/benchmarks/swebench.py:53-62]().

### Batch Evaluation
The `mini-extra swebench` command processes multiple instances in parallel using a `ThreadPoolExecutor`. It manages worker threads, instance filtering (regex, slicing), and result aggregation. The `get_sb_environment` function handles the resolution of SWE-bench specific Docker images via `get_swebench_docker_image_name`, replacing double underscores with a magic token `_1776_` for Docker compatibility [src/minisweagent/run/benchmarks/swebench.py:68-76](). For details, see [SWE-bench Batch Evaluation](#6.1).

### Single Instance Testing
For debugging, `mini-extra swebench-single` allows running a specific instance interactively. It uses `get_sb_environment` [src/minisweagent/run/benchmarks/swebench_single.py:89]() and typically defaults to `InteractiveAgent` [src/minisweagent/run/benchmarks/swebench_single.py:94]() to let users inspect the agent's actions step-by-step. For details, see [SWE-bench Single Instance Testing](#6.2).

### Results and Output
SWE-bench runs produce a `preds.json` file containing the generated patches, formatted for the SWE-bench evaluation harness. The `update_preds_file` function [src/minisweagent/run/benchmarks/swebench.py:97-109]() uses an `_OUTPUT_FILE_LOCK` to ensure thread-safe writing of these results. For details, see [SWE-bench Results and Output](#6.4).

Sources: [src/minisweagent/run/benchmarks/swebench.py:53-62](), [src/minisweagent/run/benchmarks/swebench.py:68-76](), [src/minisweagent/run/benchmarks/swebench.py:97-109](), [src/minisweagent/run/benchmarks/swebench_single.py:89-96]()

---

## ProgramBench Integration

ProgramBench is a benchmark focused on reverse-engineering and complex program generation. The integration is handled by the `mini-extra programbench` command.

### Key Features
*   **Network Isolation**: By default, environments are started with `--network none` in `programbench.yaml` to prevent the agent from accessing external resources [tests/run/test_programbench.py:97-103]().
*   **Submission Layout**: Unlike SWE-bench which outputs patches, ProgramBench requires a `submission.tar.gz` containing the full state of the workspace, handled by `copy_submission` [src/minisweagent/run/benchmarks/programbench.py:46-60]().
*   **Specialized Agent**: Uses `ProgramBenchAgent` [src/minisweagent/run/benchmarks/programbench.py:33-43](), which strips large `raw_output` from tool-result messages in trajectories to keep file sizes manageable.

For details, see [ProgramBench Integration](#6.5).

Sources: [src/minisweagent/run/benchmarks/programbench.py:33-43](), [src/minisweagent/run/benchmarks/programbench.py:46-60](), [tests/run/test_programbench.py:97-103]()

---

## Progress and Monitoring

Evaluation of large benchmarks requires robust monitoring. Both benchmark runners utilize a shared progress tracking system.

### Progress Tracking
The `RunBatchProgressManager` provides a real-time `rich.live` display [src/minisweagent/run/benchmarks/swebench.py:17](). It tracks:
*   Active workers and their current instance via `on_instance_start` [src/minisweagent/run/benchmarks/swebench.py:137]().
*   Number of steps taken per instance via `ProgressTrackingAgent.step` [src/minisweagent/run/benchmarks/utils/common.py:15-17]().
*   Running cost and token usage.
*   Success/Failure status of completed tasks via `on_instance_end` [src/minisweagent/run/benchmarks/programbench.py:117]().

For details, see [Progress Tracking](#6.3).

Sources: [src/minisweagent/run/benchmarks/utils/common.py:7-17](), [src/minisweagent/run/benchmarks/swebench.py:17](), [src/minisweagent/run/benchmarks/programbench.py:117]()

### Entity Mapping: Monitoring to Code

Title: Monitoring Entity Map
```mermaid
graph LR
    subgraph "Monitoring UI"
        UI_LIVE["Rich Live Display"]
        UI_STATS["Cost / Step Stats"]
    end

    subgraph "Tracking Logic"
        RBPM["RunBatchProgressManager"]
        PTA["ProgressTrackingAgent"]
    end

    subgraph "Core Agent"
        DEF_AGENT["DefaultAgent"]
        MDL_STATS["GLOBAL_MODEL_STATS"]
    end

    PTA -- "Inherits from" --> DEF_AGENT
    PTA -- "Updates" --> RBPM
    RBPM -- "Renders to" --> UI_LIVE
    MDL_STATS -- "Supplies data to" --> UI_STATS
```
Sources: [src/minisweagent/run/benchmarks/utils/common.py:7-17](), [src/minisweagent/run/benchmarks/utils/batch_progress.py]()

---

# Page: SWE-bench Batch Evaluation

# SWE-bench Batch Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/global_configuration.md](docs/advanced/global_configuration.md)
- [docs/usage/swebench.md](docs/usage/swebench.md)
- [src/minisweagent/run/benchmarks/programbench.py](src/minisweagent/run/benchmarks/programbench.py)
- [src/minisweagent/run/benchmarks/swebench.py](src/minisweagent/run/benchmarks/swebench.py)
- [src/minisweagent/run/benchmarks/utils/common.py](src/minisweagent/run/benchmarks/utils/common.py)
- [src/minisweagent/run/utilities/mini_extra.py](src/minisweagent/run/utilities/mini_extra.py)
- [tests/run/test_programbench.py](tests/run/test_programbench.py)

</details>



This page covers the batch evaluation system for running `mini-swe-agent` on multiple SWE-bench instances simultaneously with parallel processing. Batch evaluation enables automated testing and evaluation of the agent across large datasets of software engineering tasks.

For interactive debugging and testing with individual SWE-bench instances, see [6.2 SWE-bench Single Instance Testing](). For understanding progress tracking and output formats, see [6.3 Progress Tracking]() and [6.4 SWE-bench Results and Output]().

## Purpose and Architecture

The batch evaluation system processes multiple SWE-bench instances in parallel, generating predictions and trajectory files for each instance. It supports various SWE-bench dataset subsets and provides progress tracking, error handling, and result aggregation.

### Batch Processing Flow

```mermaid
graph TB
    subgraph "Input_Processing"
        DATASET["load_dataset()"]
        FILTER["filter_instances()"]
        CONFIG["get_config_from_spec()"]
    end
    
    subgraph "Parallel_Execution"
        EXECUTOR["ThreadPoolExecutor"]
        FUTURES["futures_mapping"]
        PROGRESS["RunBatchProgressManager"]
    end
    
    subgraph "Instance_Processing"
        PROCESS["process_instance()"]
        AGENT["ProgressTrackingAgent"]
        ENV["get_sb_environment()"]
    end
    
    subgraph "Output_Generation"
        TRAJ["agent.save()"]
        PREDS["update_preds_file()"]
        LOCK["_OUTPUT_FILE_LOCK"]
    end
    
    DATASET --> FILTER
    FILTER --> EXECUTOR
    CONFIG --> PROCESS
    
    EXECUTOR --> FUTURES
    FUTURES --> PROCESS
    PROGRESS --> AGENT
    
    PROCESS --> ENV
    PROCESS --> AGENT
    AGENT --> TRAJ
    AGENT --> PREDS
    
    LOCK --> PREDS
    
    PROCESS --> EXECUTOR
```

**Sources:** [src/minisweagent/run/benchmarks/swebench.py:122-178](), [src/minisweagent/run/benchmarks/swebench.py:275]()

## Dataset Management

The batch evaluation system supports multiple SWE-bench dataset variants through the `DATASET_MAPPING` configuration:

| Dataset Key | HuggingFace Path | Description |
|-------------|------------------|-------------|
| `full` | `princeton-nlp/SWE-Bench` | Complete SWE-bench dataset |
| `verified` | `princeton-nlp/SWE-Bench_Verified` | Verified subset with quality guarantees |
| `lite` | `princeton-nlp/SWE-Bench_Lite` | Smaller subset for quick evaluation |
| `multimodal` | `princeton-nlp/SWE-Bench_Multimodal` | Multimodal tasks |
| `multilingual` | `swe-bench/SWE-Bench_Multilingual` | Multi-language support |
| `smith` | `SWE-bench/SWE-smith` | SWE-smith variant |
| `_test` | `klieret/swe-bench-dummy-test-dataset` | Test dataset for development |
| `rebench` | `nebius/SWE-rebench` | Rebench variant |

**Sources:** [src/minisweagent/run/benchmarks/swebench.py:53-62]()

### Instance Filtering and Selection

```mermaid
graph LR
    subgraph "Instance_Selection_Pipeline"
        LOAD["load_dataset()"]
        SHUFFLE["filter_instances(shuffle=True)"]
        FILTER["filter_instances(filter_spec)"]
        SLICE["filter_instances(slice_spec)"]
        EXISTING["skip_existing_check"]
    end
    
    LOAD --> SHUFFLE
    SHUFFLE --> FILTER
    FILTER --> SLICE  
    SLICE --> EXISTING
    
    EXISTING --> FINAL["final_instance_list"]
```

The `filter_instances()` function provides flexible instance selection through:
- **Regex filtering**: Match instance IDs with patterns like `django__.*` via `re.match` [src/minisweagent/run/benchmarks/swebench.py:236]().
- **Slice specification**: Select ranges like `0:10` for first 10 instances using Python slice syntax [src/minisweagent/run/benchmarks/swebench.py:235]().
- **Shuffle option**: Randomize order with a deterministic seed (42) to ensure reproducibility [src/minisweagent/run/benchmarks/swebench.py:237]().

**Sources:** [src/minisweagent/run/benchmarks/swebench.py:234-237]()

## Batch Processing Pipeline

### Core Processing Function

The `process_instance()` function handles individual instance execution:

```mermaid
graph TB
    subgraph "Instance_Setup"
        ID["instance_id_extraction"]
        DIR["create_instance_dir"]
        CLEAN["remove_from_preds_file()"]
        MODEL["get_model()"]
    end
    
    subgraph "Agent_Execution"
        ENV["get_sb_environment()"]
        AGENT["ProgressTrackingAgent"]
        RUN["agent.run()"]
    end
    
    subgraph "Output_Generation"
        TRAJ["agent.save()"]
        PRED["update_preds_file()"]
        PROGRESS["progress_manager_updates"]
    end
    
    subgraph "Error_Handling"
        TRY["try_block"]
        CATCH["except_Exception"]
        TRACE["traceback.format_exc()"]
    end
    
    ID --> DIR
    DIR --> CLEAN
    CLEAN --> MODEL
    MODEL --> ENV
    
    ENV --> AGENT
    AGENT --> RUN
    
    RUN --> TRAJ
    RUN --> PRED
    RUN --> PROGRESS
    
    TRY --> RUN
    CATCH --> TRACE
    TRACE --> TRAJ
```

**Sources:** [src/minisweagent/run/benchmarks/swebench.py:122-178]()

### Progress Tracking Agent

The `ProgressTrackingAgent` (defined in `utils/common.py` and used in `swebench.py`) extends `DefaultAgent` to provide real-time updates to the `RunBatchProgressManager`. It overrides the `step()` method to update the instance status with the current step count and cost [src/minisweagent/run/benchmarks/utils/common.py:7-17]().

**Sources:** [src/minisweagent/run/benchmarks/swebench.py:23-24](), [src/minisweagent/run/benchmarks/swebench.py:147-153](), [src/minisweagent/run/benchmarks/utils/common.py:7-17]()

## Environment Configuration

### Docker Image Management

SWE-bench instances use specialized Docker images. The `get_swebench_docker_image_name()` function handles image name generation, including compatibility fixes for Docker:

```mermaid
graph LR
    subgraph "Image_Name_Resolution"
        CHECK{"image_name_provided?"}
        DIRECT["use_provided_name"]
        CONSTRUCT["construct_from_instance_id"]
        REPLACE["replace_double_underscore_with_1776"]
        FORMAT["docker.io/swebench/sweb.eval.x86_64.{id}:latest"]
    end
    
    CHECK -->|Yes| DIRECT
    CHECK -->|No| CONSTRUCT
    CONSTRUCT --> REPLACE
    REPLACE --> FORMAT
```

The magic token `_1776_` replaces double underscores (`__`) because Docker image naming conventions are stricter than SWE-bench instance IDs [src/minisweagent/run/benchmarks/swebench.py:72-75]().

### Environment Setup

The `get_sb_environment()` function configures execution environments:

- **Docker/Modal**: Uses instance-specific images with `docker.io/swebench/sweb.eval.x86_64.*` pattern [src/minisweagent/run/benchmarks/swebench.py:82-84]().
- **Singularity/ConTree**: Converts Docker images with `docker://` prefix [src/minisweagent/run/benchmarks/swebench.py:85-86]().
- **Startup commands**: Executes initialization scripts defined in `run.env_startup_command` using Jinja2 templates [src/minisweagent/run/benchmarks/swebench.py:89-94]().

**Sources:** [src/minisweagent/run/benchmarks/swebench.py:68-94]()

## Parallel Execution

### ThreadPoolExecutor Architecture

The batch runner uses `concurrent.futures.ThreadPoolExecutor` to manage concurrency.

```mermaid
graph TB
    subgraph "Main_Process"
        MAIN["main()"]
        CONFIG["recursive_merge()"]
        INSTANCES["filter_instances()"]
    end
    
    subgraph "Thread_Pool"
        EXECUTOR["ThreadPoolExecutor(max_workers=workers)"]
        FUTURES["Future_objects"]
        WORKERS["Worker_threads"]
    end
    
    subgraph "Progress_Display"
        LIVE["rich.live.Live()"]
        MANAGER["RunBatchProgressManager"]
    end
    
    subgraph "Completion_Handling"
        COMPLETED["as_completed()"]
        CLEANUP["env.close()"]
    end
    
    MAIN --> CONFIG
    CONFIG --> INSTANCES
    INSTANCES --> EXECUTOR
    
    EXECUTOR --> FUTURES
    FUTURES --> WORKERS
    
    LIVE --> MANAGER
    
    WORKERS --> COMPLETED
    COMPLETED --> CLEANUP
```

**Sources:** [src/minisweagent/run/benchmarks/swebench.py:275]()

## Output Management

### Predictions File Format

The batch evaluation generates a `preds.json` file in the root output directory. This file is updated incrementally using `update_preds_file()` [src/minisweagent/run/benchmarks/swebench.py:97-108]().

```json
{
  "instance_id": {
    "model_name_or_path": "model_name",
    "instance_id": "instance_id", 
    "model_patch": "git_patch_content"
  }
}
```

### Thread-Safe File Updates

File operations use `_OUTPUT_FILE_LOCK` (a `threading.Lock`) to prevent race conditions during parallel execution [src/minisweagent/run/benchmarks/swebench.py:65](), [src/minisweagent/run/benchmarks/swebench.py:99-108]().

### Trajectory Files

Each instance generates a trajectory file at `{output_dir}/{instance_id}/{instance_id}.traj.json` via `agent.save()` [src/minisweagent/run/benchmarks/swebench.py:163-175]().

## Command Line Interface

The batch evaluation is invoked via `mini-extra swebench`.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--subset` | SWE-bench dataset variant | `lite` |
| `--split` | Dataset split | `dev` |
| `--slice` | Slice specification (e.g., '0:5') | `""` |
| `--filter` | Filter instance IDs by regex | `""` |
| `--workers` | Number of parallel threads | `1` |
| `--output` | Output directory | (timestamped) |
| `--config` | Config specs (merged) | `swebench.yaml` |

**Sources:** [src/minisweagent/run/benchmarks/swebench.py:218-262](), [docs/usage/swebench.md:39-64]()

## ProgramBench Integration

The `mini-extra programbench` command provides a similar batch evaluation workflow for the ProgramBench benchmark.

### ProgramBench Execution Flow
```mermaid
graph TB
    subgraph "ProgramBench_Logic"
        P_AGENT["ProgramBenchAgent"]
        P_LOAD["load_all_instances()"]
        P_COPY["copy_submission()"]
    end
    
    subgraph "Code_Entities"
        TAR["tar -czf"]
        DOCKER_CP["docker cp"]
        ISOLATION["--network none"]
    end
    
    P_AGENT --> P_COPY
    P_COPY --> TAR
    TAR --> DOCKER_CP
    P_LOAD --> P_AGENT
```

- **Submission Generation**: Unlike SWE-bench which uses git patches, ProgramBench requires a full workspace archive. The `copy_submission` function tars the `/workspace` directory and uses `docker cp` to extract it [src/minisweagent/run/benchmarks/programbench.py:46-60]().
- **Network Isolation**: For security and benchmark integrity, `programbench.yaml` defaults to `--network none` [tests/run/test_programbench.py:97-102]().
- **Trajectory Sanitization**: `ProgramBenchAgent` removes `raw_output` from serialized trajectories to prevent bloat from large build logs [src/minisweagent/run/benchmarks/programbench.py:33-43]().

**Sources:** [src/minisweagent/run/benchmarks/programbench.py:1-118](), [tests/run/test_programbench.py:61-83]()

## Error Handling and Recovery

- **Exception Capture**: The `process_instance` function wraps the agent run in a `try...except` block, capturing the traceback and saving it into the trajectory's `info` field [src/minisweagent/run/benchmarks/swebench.py:157-160]().
- **Resume Capability**: By default, the runner checks if an instance already exists in `preds.json` and skips it unless `--redo-existing` is set [src/minisweagent/run/benchmarks/swebench.py:240-243]().
- **Graceful Shutdown**: `KeyboardInterrupt` triggers a shutdown of the executor, attempting to cancel pending futures while allowing active ones to finish [src/minisweagent/run/benchmarks/swebench.py:275]().

**Sources:** [src/minisweagent/run/benchmarks/swebench.py:157-177](), [src/minisweagent/run/benchmarks/swebench.py:275]()

---

# Page: SWE-bench Single Instance Testing

# SWE-bench Single Instance Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/run/swebench_single.md](docs/reference/run/swebench_single.md)
- [src/minisweagent/run/benchmarks/swebench_single.py](src/minisweagent/run/benchmarks/swebench_single.py)
- [tests/run/test_swebench.py](tests/run/test_swebench.py)
- [tests/run/test_swebench_single.py](tests/run/test_swebench_single.py)

</details>



This page covers interactive debugging and testing with individual SWE-Bench instances using `mini-extra swebench-single`. This tool allows developers to run `mini-swe-agent` on a single SWE-Bench instance with full interactivity, making it ideal for debugging agent behavior, testing configuration changes, and understanding how the agent approaches specific problems.

## Overview and Purpose

Single instance testing provides an interactive debugging environment for SWE-Bench evaluation. Unlike batch processing (via `mini-extra swebench`), which runs multiple instances in parallel without user intervention, single instance testing focuses on one specific SWE-Bench task and allows real-time observation and intervention during agent execution.

Key capabilities:
- Run individual SWE-Bench instances interactively.
- Debug agent behavior step-by-step using the `interactive` agent type [src/minisweagent/run/benchmarks/swebench_single.py:94-94]().
- Test different models and configurations quickly [src/minisweagent/run/benchmarks/swebench_single.py:47-53]().
- Control execution flow with confirmation prompts or immediate exit [src/minisweagent/run/benchmarks/swebench_single.py:54-54]().

Sources: [src/minisweagent/run/benchmarks/swebench_single.py:1-56]()

## Command Line Interface

The single instance testing tool is accessed via the `mini-extra swebench-single` command, which invokes the `main` function in `src/minisweagent/run/benchmarks/swebench_single.py` [src/minisweagent/run/benchmarks/swebench_single.py:43-56]().

### Basic Usage

```bash
# Interactive mode with a specific instance ID
mini-extra swebench-single \
    --subset verified \
    --split test \
    --model anthropic/claude-3-5-sonnet-20241022 \
    -i sympy__sympy-15599

# Using instance index instead of ID (0 is the first instance)
mini-extra swebench-single \
    -m anthropic/claude-3-5-sonnet-20241022 \
    -i 0

# Automated mode without prompting for exit confirmation
mini-extra swebench-single \
    -i sympy__sympy-15599 \
    --exit-immediately
```

### Command Line Options

| Flag | Description | Default |
|------|-------------|---------|
| `-m`, `--model` | Model name (e.g., `openai/gpt-4o`) | `None` (uses config) |
| `-c`, `--config` | Path to config files or key-value overrides | `swebench.yaml` |
| `-o`, `--output` | Output trajectory file path | `last_swebench_single_run.traj.json` |
| `--subset` | SWE-Bench subset (lite, verified, etc.) or path to dataset | `lite` |
| `--split` | Dataset split (dev, test) | `dev` |
| `-i`, `--instance` | Instance ID string or numeric index | `0` |
| `--environment-class`| Environment type (`docker`, `singularity`, etc.) | From config |
| `--exit-immediately` | Skip confirmation prompt when agent finishes | `False` |
| `-l`, `--cost-limit` | Cost limit for the run (0 to disable) | `None` |

Sources: [src/minisweagent/run/benchmarks/swebench_single.py:19-20](), [src/minisweagent/run/benchmarks/swebench_single.py:43-56]()

## Instance Selection Logic

The `main` function in `swebench_single.py` handles instance selection by mapping the `--subset` argument to the actual dataset path using `DATASET_MAPPING` [src/minisweagent/run/benchmarks/swebench_single.py:59-59](). It loads the dataset using `datasets.load_dataset` and allows the user to specify the instance via a string ID or an integer index [src/minisweagent/run/benchmarks/swebench_single.py:61-66]().

Sources: [src/minisweagent/run/benchmarks/swebench_single.py:59-67]()

## Architecture and Data Flow

The following diagram illustrates how the `swebench-single` command bridges the gap between the SWE-Bench dataset and the core Agent/Environment protocols.

**Single Instance Testing Flow**
```mermaid
graph TD
    CLI["mini-extra swebench-single"] --> MAIN["swebench_single.main()"]
    MAIN --> LOAD_DS["datasets.load_dataset()"]
    LOAD_DS --> SELECT_INST["Select instance by ID or Index"]
    
    SELECT_INST --> CFG_MERGE["recursive_merge() configs"]
    CFG_MERGE --> GET_SB_ENV["get_sb_environment()"]
    
    GET_SB_ENV --> ENV_OBJ["Environment (Docker/Singularity)"]
    MAIN --> GET_MOD["get_model()"]
    GET_MOD --> MOD_OBJ["Model (LitellmModel)"]
    
    MOD_OBJ --> GET_AGENT["get_agent(default_type='interactive')"]
    ENV_OBJ --> GET_AGENT
    
    GET_AGENT --> AGENT_RUN["agent.run(problem_statement)"]
    AGENT_RUN --> TRAJ_SAVE["Save to output (.traj.json)"]
```
Sources: [src/minisweagent/run/benchmarks/swebench_single.py:59-96](), [src/minisweagent/run/benchmarks/swebench.py:14-15]()

**Code Entity Space Mapping**
```mermaid
graph LR
    subgraph "Data Space"
        INST_DATA["Instance Dictionary"]
        PROB_STMT["problem_statement"]
    end

    subgraph "Code Entity Space"
        S_SINGLE["swebench_single.py:main"]
        S_UTIL["swebench.py:get_sb_environment"]
        A_FACT["agents.factory:get_agent"]
        M_FACT["models.factory:get_model"]
        INT_AGENT["InteractiveAgent / DefaultAgent"]
    end

    S_SINGLE --> S_UTIL
    S_SINGLE --> M_FACT
    S_SINGLE --> A_FACT
    A_FACT --> INT_AGENT
    
    INST_DATA -- "passed to" --> S_UTIL
    PROB_STMT -- "passed to" --> INT_AGENT
```
Sources: [src/minisweagent/run/benchmarks/swebench_single.py:89-96](), [src/minisweagent/run/benchmarks/swebench.py:12-15]()

## Configuration Merging

`swebench-single` uses a specific precedence for configuration:
1. It starts with the default `swebench.yaml` [src/minisweagent/run/benchmarks/swebench_single.py:20-20]().
2. It merges any additional configs or key-value overrides provided via `-c` [src/minisweagent/run/benchmarks/swebench_single.py:70-70]().
3. It applies CLI-specific overrides (like `--yolo`, `--model`, or `--environment-class`) using the `UNSET` sentinel pattern [src/minisweagent/run/benchmarks/swebench_single.py:71-87](). This ensures that only explicitly provided flags override the config files.

The configuration for SWE-bench often involves specific templates and constraints defined in YAML files such as `swebench.yaml` [src/minisweagent/run/benchmarks/swebench_single.py:20-20]().

Sources: [src/minisweagent/run/benchmarks/swebench_single.py:69-87](), [src/minisweagent/utils/serialize.py:17-20]()

## Interactive Features and Debugging

Unlike the batch `swebench` command, `swebench-single` defaults to an interactive mode:
- **Interactive Agent**: It uses `default_type="interactive"` when calling `get_agent` [src/minisweagent/run/benchmarks/swebench_single.py:94-94]().
- **Exit Confirmation**: Unless `--exit-immediately` is set, the agent will prompt the user when it finishes its task [src/minisweagent/run/benchmarks/swebench_single.py:76-76]().
- **Output**: It saves the trajectory to a single file (default: `last_swebench_single_run.traj.json`) [src/minisweagent/run/benchmarks/swebench_single.py:19-19]().

Sources: [src/minisweagent/run/benchmarks/swebench_single.py:19-19](), [src/minisweagent/run/benchmarks/swebench_single.py:89-96]()

## Testing the Tool

The codebase includes end-to-end tests for this utility using a `DeterministicModel` to simulate agent responses without making real API calls.

| Test Function | File | Description |
|---------------|------|-------------|
| `test_swebench_single_cost_limit_zero_is_preserved` | `tests/run/test_swebench_single.py` | Verifies that explicit `cost_limit=0` is correctly merged into the agent config [tests/run/test_swebench_single.py:25-56](). |
| `test_swebench_single_end_to_end` | `tests/run/test_swebench_single.py` | Verifies the full flow with an explicit instance ID and mocked user prompts [tests/run/test_swebench_single.py:60-97](). |
| `test_swebench_single_end_to_end_exit_immediately` | `tests/run/test_swebench_single.py` | Verifies the flow when the `--exit-immediately` flag is used to skip post-run prompts [tests/run/test_swebench_single.py:100-137](). |

The `DeterministicModel` used in these tests is constructed via `_make_model_from_fixture`, which parses bash commands from text using regex to simulate agent actions [tests/run/test_swebench_single.py:11-22](). Similar logic is used for testing the batch evaluation command in `tests/run/test_swebench.py` [tests/run/test_swebench.py:20-31]().

Sources: [tests/run/test_swebench_single.py:11-137](), [tests/run/test_swebench.py:20-31]()

---

# Page: Progress Tracking

# Progress Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/run/benchmarks/utils/batch_progress.py](src/minisweagent/run/benchmarks/utils/batch_progress.py)
- [tests/run/test_batch_progress.py](tests/run/test_batch_progress.py)

</details>



This document describes the progress tracking system used during batch evaluations. The `RunBatchProgressManager` class provides live status displays, exit status tracking, and YAML report generation for parallel instance processing.

For information about batch evaluation workflow and parallel execution, see [6.1 SWE-bench Batch Evaluation](). For output formats and trajectory files, see [7.3 Output Files]().

## Overview

Progress tracking in `mini-swe-agent` serves three primary purposes:

1.  **Live Monitoring**: Display real-time status of executing instances with spinners, elapsed time, and status messages using the `rich` library.
2.  **Status Categorization**: Group instances by exit status (e.g., `Submitted`, `LimitsExceeded`, or error types) for quick evaluation.
3.  **Persistent Reporting**: Generate YAML files summarizing execution results for post-processing and checkpointing.

The progress manager operates in both single-threaded and multi-threaded batch execution modes, providing thread-safe status updates and coordinated reporting via a `threading.Lock` [src/minisweagent/run/benchmarks/utils/batch_progress.py:9]().

Sources: [src/minisweagent/run/benchmarks/utils/batch_progress.py:1-22](), [src/minisweagent/run/benchmarks/utils/batch_progress.py:9]()

## RunBatchProgressManager Class

The `RunBatchProgressManager` class coordinates progress tracking across all batch execution workers. It maintains state for in-progress instances, completed instances, and their exit statuses.

### Natural Language to Code Entity Mapping

The following diagram maps UI concepts seen in the terminal to the internal code entities of the `RunBatchProgressManager`.

Title: Terminal UI to Code Entity Mapping
```mermaid
graph TD
    subgraph "Terminal UI (Rich Group)"
        UI_MAIN["Main Progress Bar (Overall Progress)"]
        UI_TABLE["Exit Status Table (Summary)"]
        UI_TASKS["Task Progress Bar (Active Workers)"]
    end

    subgraph "RunBatchProgressManager (Code Entity Space)"
        MANAGER["RunBatchProgressManager"]
        BAR_MAIN["_main_progress_bar"]
        BAR_TASK["_task_progress_bar"]
        DATA_STATUS["_instances_by_exit_status"]
        LOCK["_lock (threading.Lock)"]
        SPINNER_MAP["_spinner_tasks (dict[str, TaskID])"]
    end

    MANAGER --> BAR_MAIN
    MANAGER --> BAR_TASK
    MANAGER --> DATA_STATUS
    MANAGER --> LOCK
    MANAGER --> SPINNER_MAP

    BAR_MAIN -.-> UI_MAIN
    DATA_STATUS -.-> UI_TABLE
    BAR_TASK -.-> UI_TASKS

    GLOBAL_STATS["minisweagent.models.GLOBAL_MODEL_STATS"] --> MANAGER
```
Sources: [src/minisweagent/run/benchmarks/utils/batch_progress.py:36-84](), [src/minisweagent/run/benchmarks/utils/batch_progress.py:117-124]()

### Initialization and UI Components

The manager is initialized with the total number of instances and an optional YAML report path [src/minisweagent/run/benchmarks/utils/batch_progress.py:37-41](). It sets up three primary UI components wrapped in a `rich.console.Group` [src/minisweagent/run/benchmarks/utils/batch_progress.py:82]():

1.  **Main Progress Bar**: Shows overall progress, total completion count, total cost (retrieved from `minisweagent.models.GLOBAL_MODEL_STATS`), and an ETA [src/minisweagent/run/benchmarks/utils/batch_progress.py:57-67](), [src/minisweagent/run/benchmarks/utils/batch_progress.py:121]().
2.  **Exit Status Table**: A dynamic table showing the count of instances per exit status and a list of the most recent instance IDs for each status [src/minisweagent/run/benchmarks/utils/batch_progress.py:99-116]().
3.  **Task Progress Bar**: A list of active instances currently being processed by worker threads, including their current status message and elapsed time [src/minisweagent/run/benchmarks/utils/batch_progress.py:68-76]().

Sources: [src/minisweagent/run/benchmarks/utils/batch_progress.py:36-84](), [src/minisweagent/run/benchmarks/utils/batch_progress.py:117-124]()

## Instance Lifecycle Tracking

Each instance transitions through a defined lifecycle that the progress manager tracks using thread-safe hooks protected by a `threading.Lock` [src/minisweagent/run/benchmarks/utils/batch_progress.py:9]() [src/minisweagent/run/benchmarks/utils/batch_progress.py:52]().

### Lifecycle Flow

The following diagram illustrates how the `RunBatchProgressManager` methods map to the lifecycle of a task instance.

Title: Task Lifecycle and Progress Hooks
```mermaid
sequenceDiagram
    participant W as "Worker Thread"
    participant PM as "RunBatchProgressManager"
    participant R as "Rich UI (Terminal)"

    W->>PM: "on_instance_start(instance_id)"
    PM->>PM: "Create TaskID in _spinner_tasks"
    PM->>R: "Add task to _task_progress_bar"

    loop "During Execution"
        W->>PM: "update_instance_status(instance_id, message)"
        PM->>R: "Update task description & status"
    end

    alt "Success or Handled Exit"
        W->>PM: "on_instance_end(instance_id, exit_status)"
    else "Uncaught Exception"
        W->>PM: "on_uncaught_exception(instance_id, exception)"
        PM->>PM: "Map to 'Uncaught ExceptionType'"
    end

    PM->>PM: "Add to _instances_by_exit_status"
    PM->>R: "Remove task from _task_progress_bar"
    PM->>R: "Update main progress bar & summary table"
    PM->>PM: "_save_overview_data_yaml()"
```
Sources: [src/minisweagent/run/benchmarks/utils/batch_progress.py:125-160](), [tests/run/test_batch_progress.py:44-51]()

### Lifecycle Methods

| Method | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `on_instance_start` | Marks beginning of processing for an ID. | Adds a new task to `_task_progress_bar` and stores the `TaskID` in `_spinner_tasks` [src/minisweagent/run/benchmarks/utils/batch_progress.py:136-143](). |
| `update_instance_status` | Updates the live message for an active task. | Updates the specific `TaskID` retrieved from `_spinner_tasks` [src/minisweagent/run/benchmarks/utils/batch_progress.py:125-134](). |
| `on_instance_end` | Finalizes an instance. | Removes task from active list, updates `_instances_by_exit_status`, increments overall progress, and triggers YAML save [src/minisweagent/run/benchmarks/utils/batch_progress.py:145-156](). |
| `on_uncaught_exception` | Handles unexpected crashes. | Wraps `on_instance_end` with a formatted exception name status [src/minisweagent/run/benchmarks/utils/batch_progress.py:158-159](). |

Sources: [src/minisweagent/run/benchmarks/utils/batch_progress.py:125-160]()

## Status and Cost Tracking

### Exit Status Categorization
The manager maintains a `defaultdict(list)` named `_instances_by_exit_status` [src/minisweagent/run/benchmarks/utils/batch_progress.py:56](). Common statuses observed in the codebase include:
*   `Submitted`: Successful agent completion.
*   `LimitsExceeded`: Hit step or cost limits.
*   `Uncaught <Exception>`: Unexpected code failures during the run loop.

The `update_exit_status_table` method recreates the summary table on every update, sorting statuses by frequency [src/minisweagent/run/benchmarks/utils/batch_progress.py:99-116]().

### Cost and ETA Calculation
The manager integrates with `minisweagent.models.GLOBAL_MODEL_STATS` to display the cumulative cost of the entire batch run in the main progress bar [src/minisweagent/run/benchmarks/utils/batch_progress.py:117-124](). ETA is calculated in `_get_eta_text()` based on the average time per completed instance multiplied by remaining instances [src/minisweagent/run/benchmarks/utils/batch_progress.py:89-97]().

Sources: [src/minisweagent/run/benchmarks/utils/batch_progress.py:56-67](), [src/minisweagent/run/benchmarks/utils/batch_progress.py:89-97](), [src/minisweagent/run/benchmarks/utils/batch_progress.py:117-124]()

## Reporting and Serialization

### YAML Reports
If a `yaml_report_path` is provided, the manager serializes the current state of `_instances_by_exit_status` to a YAML file every time an instance completes via `_save_overview_data_yaml()` [src/minisweagent/run/benchmarks/utils/batch_progress.py:155-156](), [src/minisweagent/run/benchmarks/utils/batch_progress.py:175-178](). This ensures that progress is preserved even if the batch process is interrupted.

```yaml
# Example report.yaml generated by _save_overview_data_yaml
instances_by_exit_status:
    Submitted:
        - marshmallow-code__marshmallow-2134
        - django__django-1111
    LimitsExceeded:
        - scikit-learn__scikit-learn-555
```

### Terminal Summary
The `print_report()` method provides a final text summary of all instances grouped by their exit status, intended for display after the `rich` live context has closed [src/minisweagent/run/benchmarks/utils/batch_progress.py:161-167]().

Sources: [src/minisweagent/run/benchmarks/utils/batch_progress.py:161-178](), [tests/run/test_batch_progress.py:87-99]()

## Utility Functions

The module includes a `_shorten_str` utility used to ensure the UI remains clean even with long instance IDs or status messages [src/minisweagent/run/benchmarks/utils/batch_progress.py:28-33]().

| Parameter | Behavior | Implementation |
| :--- | :--- | :--- |
| `shorten_left=False` | Truncates the end (e.g., "long_status_mess...") | `s[: max_len - 3] + "..."` [src/minisweagent/run/benchmarks/utils/batch_progress.py:29-30]() |
| `shorten_left=True` | Truncates the start (e.g., "...instance_id_end") | `"..." + s[-max_len + 3 :]` [src/minisweagent/run/benchmarks/utils/batch_progress.py:31-32]() |

Sources: [src/minisweagent/run/benchmarks/utils/batch_progress.py:28-33](), [tests/run/test_batch_progress.py:20-31]()

---

# Page: SWE-bench Results and Output

# SWE-bench Results and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/run/benchmarks/swebench_single.py](src/minisweagent/run/benchmarks/swebench_single.py)
- [tests/run/test_swebench.py](tests/run/test_swebench.py)
- [tests/run/test_swebench_single.py](tests/run/test_swebench_single.py)
- [tests/test_data/results.json](tests/test_data/results.json)

</details>



This page documents the output files generated by `mini-swe-agent` during execution, particularly for SWE-bench benchmarking. It explains the structure of trajectory files, prediction files, and the data flow during evaluation.

## Output Files Overview

The system generates three primary artifacts during a run. When running batch evaluations via `mini-extra swebench` (implemented in `minisweagent.run.benchmarks.swebench`), these are organized into a structured output directory [tests/run/test_swebench.py:49-50]().

### Data Flow and Code Entities

The following diagram maps the relationship between core execution classes and the resulting file artifacts.

```mermaid
graph TD
    subgraph "Execution Layer"
        Agent["DefaultAgent"]
        Env["DockerEnvironment"]
        Model["LitellmModel"]
    end

    subgraph "Data Aggregation"
        TrajSystem["Trajectory System"]
        PredsUtil["update_preds_file"]
        Progress["RunBatchProgressManager"]
    end

    subgraph "Output Artifacts"
        TrajFile["instance_id.traj.json<br/>(Full History)"]
        PredsJson["preds.json<br/>(SWE-bench Format)"]
        ReportYaml["report.yaml<br/>(Batch Status)"]
    end

    Agent -- "Records Messages" --> TrajSystem
    TrajSystem -- "Serializes via serialize()" --> TrajFile
    
    Agent -- "Returns submission" --> PredsUtil
    PredsUtil -- "Appends/Updates" --> PredsJson

    Agent -- "Reports InterruptAgentFlow" --> Progress
    Progress -- "Writes Summary" --> ReportYaml

    Env -- "Provides execute() result" --> Agent
    Model -- "Provides parsed actions" --> Agent
```
**Diagram: Data Flow and Output Artifacts**

Sources: [tests/run/test_swebench.py:49-50]()

## Trajectory Files (.traj.json)

Trajectory files contain the complete execution history in the `mini-swe-agent-1.1` format. They include the full conversation history, model statistics, and configuration snapshots.

### Structure
A trajectory file is a JSON object containing metadata in an `info` field and the conversation in a `messages` field.

| Field | Description |
| :--- | :--- |
| `info.model_stats` | Tracks `instance_cost` and `api_calls`. |
| `info.config` | Serialized snapshots of `agent`, `model`, and `environment`. |
| `info.exit_status` | The final status (e.g., `Submitted`, `LimitsExceeded`). |
| `messages` | List of chat messages following OpenAI format with `extra` metadata. |
| `trajectory_format`| Version identifier (currently `mini-swe-agent-1.1`). |

### Message Metadata (`extra` field)
In v2.0, messages use the model's native output as a basis, supplemented by an `extra` field for mini-specific metadata.

*   **Assistant Messages**: Include `actions` (parsed commands to execute), `cost`, and `timestamp`.
*   **Observation Messages**: Include `returncode` and `output` (wrapped in XML tags like `<output>`) and `timestamp` of execution.
*   **Final Message**: Contains the final `submission` (patch) and `exit_status`.

Sources: [tests/run/test_swebench.py:75-77]()

## Predictions File (preds.json)

The `preds.json` file aggregates results from all instances in a batch into a single file compatible with official SWE-bench evaluation scripts.

### Format Specification
The file is a dictionary where each key is a unique `instance_id`.

```json
{
  "swe-agent__test-repo-1": {
    "model_name_or_path": "anthropic/claude-sonnet-4-20250514",
    "instance_id": "swe-agent__test-repo-1",
    "model_patch": "diff --git a/tests/missing_colon.py b/tests/missing_colon.py\nindex 20edef5..5857437 100755\n--- a/tests/missing_colon.py\n+++ b/tests/missing_colon.py\n@@ -1,7 +1,7 @@\n #!/usr/bin/env python3\n \n \n-def division(a: float, b: float) -> float\n+def division(a: float, b: float) -> float:\n     return a/b"
  }
}
```
The function `update_preds_file` handles writing these entries during batch runs, ensuring that the `model_patch` is extracted from the agent's final submission [tests/run/test_swebench.py:16-17](). The `test_swebench_end_to_end` function demonstrates how `preds.json` is generated and verified [tests/run/test_swebench.py:70-73]().

Sources: [tests/run/test_swebench.py:61-73](), [tests/test_data/results.json:1-6]()

## Evaluation Workflow

The evaluation workflow bridges the gap between the agent's reasoning space and the environment's execution space.

### Workflow Diagram

```mermaid
sequenceDiagram
    participant D as Dataset (SWE-bench)
    participant A as DefaultAgent
    participant E as Environment (execute)
    participant O as Output (preds.json)

    D->>A: Load problem_statement
    Note over A: Natural Language Space
    A->>E: execute({"command": "..."})
    E-->>A: {"output": "...", "returncode": 0}
    Note over A,E: Code Entity Space (Filesystem)
    A->>A: Generate unified diff (submission)
    A->>O: update_preds_file()
    Note over O: SWE-bench Compatible Format
```
**Diagram: SWE-bench Evaluation Workflow**

Sources: [src/minisweagent/run/benchmarks/swebench_single.py:89-96]()

### Handling Exit States
The system tracks various exit conditions defined in the `InterruptAgentFlow` exception hierarchy. These states are recorded in the trajectory `info.exit_status`.

*   **Submitted**: The agent successfully generated a patch and called the completion signal.
*   **LimitsExceeded**: The agent reached the `step_limit` or `cost_limit` configured in `AgentConfig` [src/minisweagent/run/benchmarks/swebench_single.py:52-53]().
*   **UserInterruption**: Triggered when a user manually stops an interactive session (e.g., via `InteractiveAgent`).

Sources: [src/minisweagent/run/benchmarks/swebench_single.py:52-53]()

### Environment Setup
For SWE-bench, the environment is typically a Docker container. The image name is dynamically constructed from the `instance_id` using `get_swebench_docker_image_name` if not explicitly provided [tests/run/test_swebench.py:80-104](). The environment startup often involves executing a command to initialize the repository state, which is passed as a dictionary to `env.execute()` [tests/run/test_swebench.py:107-119]().

Sources: [tests/run/test_swebench.py:80-119]()

---

# Page: ProgramBench Integration

# ProgramBench Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overrides/main.html](docs/overrides/main.html)
- [docs/reference/run/programbench.md](docs/reference/run/programbench.md)
- [docs/usage/programbench.md](docs/usage/programbench.md)
- [src/minisweagent/config/benchmarks/programbench.yaml](src/minisweagent/config/benchmarks/programbench.yaml)
- [src/minisweagent/run/benchmarks/programbench.py](src/minisweagent/run/benchmarks/programbench.py)
- [src/minisweagent/run/benchmarks/swebench.py](src/minisweagent/run/benchmarks/swebench.py)
- [src/minisweagent/run/benchmarks/utils/common.py](src/minisweagent/run/benchmarks/utils/common.py)
- [src/minisweagent/run/utilities/mini_extra.py](src/minisweagent/run/utilities/mini_extra.py)
- [tests/models/test_truncation_finish_reason.py](tests/models/test_truncation_finish_reason.py)
- [tests/run/test_programbench.py](tests/run/test_programbench.py)

</details>



ProgramBench is a challenging reverse-engineering benchmark designed to evaluate AI agents' ability to understand and reimplement software systems from behavioral observation. The `mini-swe-agent` provides a specialized runner for this benchmark via the `mini-extra programbench` command [src/minisweagent/run/utilities/mini_extra.py:18]().

## Overview and Purpose

The ProgramBench integration allows for batch execution of instances where the agent is dropped into a container with a compiled binary and its documentation. The goal is to produce a fresh source codebase that reproduces the binary's behavior [docs/usage/programbench.md:7-9]().

Key features of the integration include:
- **Batch Execution**: Parallel processing of multiple benchmark instances using worker threads [src/minisweagent/run/benchmarks/programbench.py:127]().
- **Network Isolation**: Strict enforcement of offline environments (using `--network none`) to prevent the agent from downloading original source code or using external help [src/minisweagent/config/benchmarks/programbench.yaml:76](), [tests/run/test_programbench.py:97-102]().
- **Output Compatibility**: Generates `submission.tar.gz` files compatible with the official `programbench eval` tool [src/minisweagent/run/benchmarks/programbench.py:24, 46-60]().
- **Trajectory Management**: Specialized serialization that prunes large raw outputs (like binary dumps or long logs) to keep trajectory files manageable [src/minisweagent/run/benchmarks/programbench.py:33-43]().

### Sources:
- [src/minisweagent/run/benchmarks/programbench.py:1-44]()
- [docs/usage/programbench.md:1-10]()
- [src/minisweagent/run/utilities/mini_extra.py:13-19]()

## System Flow: Natural Language to Code Entity

The following diagram bridges the high-level benchmark concepts to the specific code entities in the `mini-swe-agent` implementation.

**ProgramBench Execution Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Benchmark Task"]
        Cleanroom["Isolated Environment"]
        Artifact["Final Submission"]
    end

    subgraph "Code Entity Space"
        Main["mini-extra programbench (main)"]
        PBA["ProgramBenchAgent (ProgressTrackingAgent)"]
        DE["DockerEnvironment"]
        CS["copy_submission"]
    end

    Task -->|"Loaded via load_all_instances"| Main
    Main -->|"Instantiates"| PBA
    Cleanroom -->|"Enforced via run_args --network none"| DE
    PBA -->|"Executes via"| DE
    Artifact -->|"Extracted via"| CS
    CS -->|"Executes tar + docker cp"| DE
```

### Sources:
- [src/minisweagent/run/benchmarks/programbench.py:33-60]()
- [src/minisweagent/run/benchmarks/programbench.py:122-143]()
- [src/minisweagent/run/benchmarks/utils/common.py:7-17]()
- [src/minisweagent/config/benchmarks/programbench.yaml:76]()

## Configuration and Environment

The integration relies on `programbench.yaml` for default settings. A critical aspect of ProgramBench is the requirement for a "cleanroom" environment.

### Default Configuration
The configuration specifies a detailed system prompt that outlines reverse-engineering rules, such as prohibiting decompilation or network access [src/minisweagent/config/benchmarks/programbench.yaml:5-62]().
- **Environment**: Uses the `docker` environment by default [src/minisweagent/run/benchmarks/programbench.py:86]().
- **Network**: Disables internet access via `--network none` in the environment's `run_args` [src/minisweagent/config/benchmarks/programbench.yaml:76](), [tests/run/test_programbench.py:97-102]().
- **Image**: Hardcoded to use the `task_cleanroom_v6` tag for instance images [src/minisweagent/run/benchmarks/programbench.py:28, 78]().

### Execution Logic
The `process_instance` function orchestrates the lifecycle of a single benchmark instance:

1.  **Environment Setup**: Initializes the Docker container and configures Git identity inside the sandbox [src/minisweagent/run/benchmarks/programbench.py:86-89]().
2.  **Agent Initialization**: Creates a `ProgramBenchAgent` with a path to save the trajectory [src/minisweagent/run/benchmarks/programbench.py:92-99]().
3.  **Run Loop**: Executes `agent.run()`, which manages the interaction between the LLM and the isolated environment [src/minisweagent/run/benchmarks/programbench.py:101]().
4.  **Submission Extraction**: Regardless of success or failure, it attempts to tar the `/workspace` and copy it to the host [src/minisweagent/run/benchmarks/programbench.py:110]().

### Sources:
- [src/minisweagent/run/benchmarks/programbench.py:63-118]()
- [src/minisweagent/config/benchmarks/programbench.yaml:1-62]()
- [tests/run/test_programbench.py:97-104]()

## Data Flow and Output Layout

The integration produces a structured output directory for each run. Each instance has its own subdirectory containing the full trajectory and the submission artifact.

**ProgramBench Data Flow**
```mermaid
graph LR
    PB_LIB["programbench library"] -->|"load_all_instances"| RUNNER["programbench.py:main"]
    RUNNER -->|"concurrent.futures.ThreadPoolExecutor"| PROC["process_instance"]
    
    subgraph "Per-Instance Logic"
        PROC -->|"Run"| AGENT["ProgramBenchAgent"]
        AGENT -->|"bash commands"| ENV["DockerEnvironment"]
        ENV -->|"tar -czf /tmp/_submission.tar.gz"| ENV
    end
    
    ENV -->|"docker cp"| LOCAL_FS["output_dir/iid/submission.tar.gz"]
    AGENT -->|"agent.save()"| TRAJ["output_dir/iid/iid.traj.json"]
```

### Output Files
| File | Description |
| :--- | :--- |
| `submission.tar.gz` | A gzipped tarball of the `/workspace` directory after the agent completes the task [src/minisweagent/run/benchmarks/programbench.py:46-60](). |
| `iid.traj.json` | The execution trajectory, with `raw_output` removed from message metadata to save space [src/minisweagent/run/benchmarks/programbench.py:33-43, 114](). |
| `minisweagent.log` | Central log file for the entire batch run [src/minisweagent/run/benchmarks/programbench.py:141](). |

### Sources:
- [src/minisweagent/run/benchmarks/programbench.py:33-43]()
- [src/minisweagent/run/benchmarks/programbench.py:108-116]()
- [src/minisweagent/run/benchmarks/programbench.py:138-141]()

## Key Functions and Classes

### `ProgramBenchAgent`
A subclass of `ProgressTrackingAgent` [src/minisweagent/run/benchmarks/utils/common.py:7-17]() that overrides `serialize` [src/minisweagent/run/benchmarks/programbench.py:33-36](). It iterates through the message history and removes `raw_output` from the `extra` and `observations` fields [src/minisweagent/run/benchmarks/programbench.py:37-43](). This prevents trajectory files from bloating when the agent runs commands that produce massive output.

### `copy_submission`
Handles the extraction of the agent's work from the sandbox:
1.  Runs `tar -czf` inside the container to package the `/workspace` [src/minisweagent/run/benchmarks/programbench.py:54]().
2.  Uses `subprocess.run` to call the docker executable (e.g., `docker cp`) to move the tarball from the container to the local filesystem [src/minisweagent/run/benchmarks/programbench.py:55-60]().

### `main`
The Typer command entry point [src/minisweagent/run/benchmarks/programbench.py:122](). It handles:
- **Data Selection**: Supports regex filtering (`--filter`), slicing (`--slice`), and shuffling (`--shuffle`) of instances [src/minisweagent/run/benchmarks/programbench.py:123-125, 144]().
- **Redo Logic**: Can skip instances that already have a `submission.tar.gz` in the output directory unless `--redo-existing` is set [src/minisweagent/run/benchmarks/programbench.py:146-150]().
- **Config Merging**: Merges the default `programbench.yaml` with user-provided overrides from the CLI [src/minisweagent/run/benchmarks/programbench.py:131, 154-158]().

### Sources:
- [src/minisweagent/run/benchmarks/programbench.py:33-43]()
- [src/minisweagent/run/benchmarks/programbench.py:46-60]()
- [src/minisweagent/run/benchmarks/programbench.py:121-160]()
- [src/minisweagent/run/benchmarks/utils/common.py:7-17]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/control_flow.md](docs/advanced/control_flow.md)
- [docs/advanced/cookbook.md](docs/advanced/cookbook.md)
- [docs/reference/agents/default.md](docs/reference/agents/default.md)
- [docs/usage/python_bindings.md](docs/usage/python_bindings.md)
- [tests/models/test_test_models.py](tests/models/test_test_models.py)

</details>



This page documents advanced capabilities and extension points in mini-swe-agent. These features enable trajectory analysis, programmatic usage, live GitHub integration, and containerization strategies.

For basic usage of the CLI interfaces, see [Command Line Interface](#3). For understanding the underlying architecture that makes these features possible, see [Core Architecture](#4).

## Trajectory System

The trajectory system captures the complete execution history of an agent run, enabling reproducibility, debugging, and analysis. Trajectories are saved as JSON files containing all messages exchanged between the agent, model, and environment, along with metadata and configuration.

### Trajectory Format and Structure

The trajectory system persists agent state to disk using the `mini-swe-agent-1.1` trajectory format. This format is designed to be self-contained and follows the OpenAI chat format with additional metadata stored in an `extra` field.

**Trajectory File Structure**
```mermaid
graph TB
    subgraph "Trajectory JSON Structure"
        ROOT["ROOT [List of Messages]"]

        subgraph "Message Entity"
            ROLE["role: str"]
            CONT["content: str"]
            EXTRA["extra: dict"]
            TOOL["tool_calls: list (optional)"]
        end

        subgraph "extra Metadata"
            ACT["actions: list[dict]"]
            COST["cost: float"]
            STATS["model_stats: dict"]
        end
    end

    ROOT --> ROLE
    ROOT --> CONT
    ROOT --> EXTRA
    ROOT --> TOOL

    EXTRA --> ACT
    EXTRA --> COST
    EXTRA --> STATS
```

Sources: [tests/test_data/github_issue.traj.json:1-76](), [tests/test_data/local.traj.json:1-26](), [docs/advanced/control_flow.md:93-111]()

### Trajectory Contents

A trajectory file contains a list of messages where each message includes an `extra` field for mini-swe-agent metadata.

| Field | Type | Description |
|-------|------|-------------|
| `role` | string | The message role: `system`, `user`, `assistant`, or `tool` |
| `content` | string | The text content or observation output |
| `extra.actions` | list[dict] | Parsed actions extracted from the model response |
| `extra.cost` | float | Incremental cost of the API call |

In the v2 architecture, tool-calling models utilize the `role: "tool"` and `tool_calls` fields to maintain compatibility with provider APIs [tests/models/test_test_models.py:128-145]().

Sources: [tests/test_data/github_issue.traj.json:1-76](), [tests/models/test_test_models.py:111-126]()

For details, see [Trajectory System](#7.1) and [Output Files](#7.3).

## Trajectory Inspector

The trajectory inspector is a terminal-based tool for browsing and analyzing saved `.traj.json` files. It is invoked via the `mini-extra inspector` command.

### Inspector Functionality

The inspector groups messages into logical "steps" where a step typically consists of an assistant's action and the resulting environment observation. This allows developers to step through the agent's reasoning and execution process linearly.

Sources: [docs/advanced/control_flow.md:14-46]()

For details, see [Trajectory Inspector](#7.2).

## Python API

Mini-swe-agent can be used programmatically by importing its components. The system uses a modular design where `Agent`, `Model`, and `Environment` components are injected at instantiation.

### Programmatic Setup

You can "mix and match" components to create custom agent flows by instantiating `DefaultAgent` or `InteractiveAgent` with specific `Model` and `Environment` implementations [docs/advanced/cookbook.md:34-121]().

**Component Interaction**
```mermaid
sequenceDiagram
    participant App as "Python Script"
    participant Agent as "DefaultAgent"
    participant Model as "Model Protocol"
    participant Env as "Environment Protocol"

    App->>Model: get_model(model_name)
    App->>Env: LocalEnvironment()
    App->>Agent: DefaultAgent(model, env)

    App->>Agent: agent.run(task)

    loop while not role == 'exit'
        Agent->>Model: query(messages)
        Model-->>Agent: message (with actions)
        Agent->>Env: execute(action)
        Env-->>Agent: observation
    end

    Agent-->>App: result
```

Sources: [docs/advanced/cookbook.md:38-52](), [docs/usage/python_bindings.md:10-28](), [docs/advanced/control_flow.md:15-46]()

### Basic Usage Example

```python
from minisweagent.agents.default import DefaultAgent
from minisweagent.models import get_model
from minisweagent.environments.local import LocalEnvironment

agent = DefaultAgent(
    get_model(input_model_name="anthropic/claude-3-5-sonnet-20240620"),
    LocalEnvironment(),
)
agent.run("Write a hello world program")
```

Sources: [docs/usage/python_bindings.md:10-28]()

For details, see [Python API](#7.4).

## GitHub Issue Integration

Mini-swe-agent can resolve GitHub issues by processing the issue URL and description as a task.

### Integration Flow

1.  **Task Input**: The issue description is fetched and passed as the `task` to `Agent.run()` [tests/test_data/update_outputs_github_issue.py:12-23]().
2.  **Environment**: The agent is typically pointed at a cloned repository where it can execute bash commands to reproduce and fix the issue.
3.  **Resolution**: The agent uses standard shell tools (e.g., `cat`, `sed`, `python3`) to modify the codebase [tests/test_data/github_issue.traj.json:44-68]().
4.  **Submission**: The agent signals completion by issuing the magic string `COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT` [tests/test_data/github_issue.traj.json:76-76]().

Sources: [tests/test_data/github_issue.traj.json:1-76](), [tests/test_data/update_outputs_github_issue.py:18-21]()

For details, see [GitHub Issue Integration](#7.5).

## Advanced Customization

Mini-swe-agent is designed to be subclassed. You can override `execute_actions` in the agent to handle custom logic or extend the environment to support new capabilities.

### Custom Action Handling

By subclassing `DefaultAgent` and overriding `execute_actions`, you can intercept specific commands to run local Python code instead of shell commands [docs/advanced/cookbook.md:139-150]().

```python
class AgentWithPythonFunctions(DefaultAgent):
    def execute_actions(self, message: dict) -> list[dict]:
        for action in message.get("extra", {}).get("actions", []):
            if action.get("command", "").startswith("python_function"):
                # Custom logic here
                ...
        return super().execute_actions(message)
```

Sources: [docs/advanced/cookbook.md:139-150]()

For details, see [Python API](#7.4).

---

# Page: Trajectory System

# Trajectory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/utils/serialize.py](src/minisweagent/utils/serialize.py)
- [tests/run/test_save.py](tests/run/test_save.py)
- [tests/test_data/github_issue.traj.json](tests/test_data/github_issue.traj.json)
- [tests/test_data/local.traj.json](tests/test_data/local.traj.json)
- [tests/test_data/update_outputs_github_issue.py](tests/test_data/update_outputs_github_issue.py)
- [tests/utils/test_serialize.py](tests/utils/test_serialize.py)

</details>



The trajectory system records the complete execution history of an agent run in a structured JSON format. Each trajectory file (`*.traj.json`) contains all messages exchanged between the agent, model, and environment, along with configuration, cost tracking, and metadata.

## Trajectory Format Overview

The trajectory format is identified as `mini-swe-agent-1.1` and consists of three top-level fields. This format is designed to be compatible with OpenAI's chat format while providing the necessary metadata for debugging and evaluation.

| Field | Type | Description |
|-------|------|-------------|
| `info` | object | Metadata about the run (cost, config, exit status) |
| `messages` | array | Complete message history in OpenAI chat format |
| `trajectory_format` | string | Format version identifier (`"mini-swe-agent-1.1"`) |

Title: Trajectory File Structure
```mermaid
graph TB
    TrajectoryFile["Trajectory File<br/>*.traj.json"]
    
    InfoObject["info object"]
    MessagesArray["messages array"]
    FormatField["trajectory_format string"]
    
    ModelStats["model_stats<br/>{instance_cost, api_calls}"]
    ConfigSection["config<br/>{agent, agent_type, model_type, environment_type}"]
    ExitInfo["exit_status, submission<br/>mini_version"]
    
    SystemMsg["System Message<br/>role: system"]
    UserMsg["User Messages<br/>role: user"]
    AssistantMsg["Assistant Messages<br/>role: assistant"]
    ExitMsg["Exit Message<br/>role: exit"]
    
    TrajectoryFile --> InfoObject
    TrajectoryFile --> MessagesArray
    TrajectoryFile --> FormatField
    
    InfoObject --> ModelStats
    InfoObject --> ConfigSection
    InfoObject --> ExitInfo
    
    MessagesArray --> SystemMsg
    MessagesArray --> UserMsg
    MessagesArray --> AssistantMsg
    MessagesArray --> ExitMsg
```

Sources: [tests/run/test_save.py:33-49]()

## The Info Object

The `info` object aggregates run metadata and is constructed by the `DefaultAgent.serialize()` method. It provides a snapshot of the agent's state, configuration, and final outcome.

Title: Info Object Data Flow
```mermaid
graph LR
    subgraph "Agent State (DefaultAgent)"
        SelfCost["self.cost"]
        SelfCalls["self.n_calls"]
        SelfMessages["self.messages"]
    end

    subgraph "Serialization (serialize method)"
        InfoRoot["info"]
        ModelStatsObj["model_stats"]
        ConfigObj["config"]
        
        InstanceCost["instance_cost"]
        ApiCalls["api_calls"]
        
        AgentConfig["agent"]
        AgentType["agent_type"]
        ModelType["model_type"]
        EnvType["environment_type"]
        
        ExitStatus["exit_status"]
        Submission["submission"]
    end

    SelfCost --> InstanceCost
    SelfCalls --> ApiCalls
    SelfMessages --> ExitStatus
    SelfMessages --> Submission
    
    InfoRoot --> ModelStatsObj
    InfoRoot --> ConfigObj
    
    ModelStatsObj --> InstanceCost
    ModelStatsObj --> ApiCalls
    
    ConfigObj --> AgentConfig
    ConfigObj --> AgentType
    ConfigObj --> ModelType
    ConfigObj --> EnvType
```

The `model_stats` section is populated from the `DefaultAgent` instance attributes.
- `instance_cost`: Accumulated from `self.cost`.
- `api_calls`: Accumulated from `self.n_calls`.

The `config` section merges configuration and type information from components via `recursive_merge()` [src/minisweagent/utils/serialize.py:6-29]():

1.  **Agent**: `agent_type` (e.g., `"minisweagent.agents.default.DefaultAgent"`) [tests/run/test_save.py:42]().
2.  **Model**: `model_type` (e.g., `"minisweagent.models.test_models.DeterministicModel"`) [tests/run/test_save.py:43]().
3.  **Environment**: `environment_type` (e.g., `"minisweagent.environments.local.LocalEnvironment"`) [tests/run/test_save.py:44]().

Sources: [tests/run/test_save.py:33-49](), [tests/run/test_save.py:51-70](), [src/minisweagent/utils/serialize.py:6-29]()

## Message Structure and Recording

Messages follow the OpenAI chat format with an optional `extra` field for mini-swe-agent metadata.

### Recording Mechanism
Messages are recorded through `DefaultAgent.add_messages()`. This method appends messages to `self.messages`, ensuring a linear history.

### The Extra Field
The `extra` field contains metadata specific to the step execution. 

-   **Assistant Messages**: Contain `actions` (parsed commands), `cost`, and `timestamp`.
-   **Observation Messages**: Contain execution results (e.g., `<returncode>` and `<output>` strings in the content).
-   **Exit Messages**: Signal run termination.

Example of a recorded trajectory sequence:
1.  **System**: Template rendered.
2.  **User**: Task specification.
3.  **Assistant**: Model output.
4.  **User (Observation)**: Results from environment execution.

Sources: [tests/test_data/local.traj.json:1-26](), [tests/test_data/github_issue.traj.json:1-71]()

## Serialization and Persistence Flow

The agent persists its state frequently to ensure progress is not lost. The primary entry point for saving is `DefaultAgent.save()`.

Title: Trajectory Persistence Flow
```mermaid
sequenceDiagram
    participant A as "DefaultAgent"
    participant M as "Model"
    participant E as "Environment"
    participant S as "recursive_merge"
    participant F as "FileSystem"

    A->>A: run(task)
    loop until exit
        A->>A: step()
        A->>M: query(messages)
        M-->>A: assistant_message (dict)
        A->>E: execute(action)
        E-->>A: action_output
        A->>A: save(output_path)
        A->>A: serialize()
        A->>M: serialize()
        A->>E: serialize()
        A->>S: recursive_merge(agent_data, model_data, env_data)
        S-->>A: trajectory_dict
        A->>F: Path.write_text(json.dumps(trajectory_dict))
    end
```

The serialization process occurs in `DefaultAgent.save()`:

1.  **Step Execution**: Messages are accumulated in `self.messages`.
2.  **Serialization**: `serialize()` [tests/run/test_save.py:66]() constructs the trajectory dictionary, including the version string `mini-swe-agent-1.1` [tests/run/test_save.py:48]().
3.  **Merging**: `recursive_merge` [src/minisweagent/utils/serialize.py:6-29]() combines the agent's base data with component-specific serialized data.
4.  **Persistence**: The resulting dictionary is converted to JSON and written to the specified path [tests/run/test_save.py:28]().

Sources: [tests/run/test_save.py:10-50](), [tests/run/test_save.py:51-70](), [src/minisweagent/utils/serialize.py:6-29]()

## Format Versioning

The current format version is `mini-swe-agent-1.1` [tests/run/test_save.py:48](). This versioning allows tools like the trajectory inspector to identify the structure of the data.

-   **v1.1**: Supports structured metadata via the `info` object and the `extra` field within messages, while maintaining compatibility with standard chat formats.

Sources: [tests/run/test_save.py:48]()

---

# Page: Trajectory Inspector

# Trajectory Inspector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/inspector.md](docs/usage/inspector.md)
- [src/minisweagent/config/inspector.tcss](src/minisweagent/config/inspector.tcss)
- [src/minisweagent/run/utilities/inspector.py](src/minisweagent/run/utilities/inspector.py)
- [tests/run/test_inspector.py](tests/run/test_inspector.py)

</details>



## Purpose and Scope

The Trajectory Inspector is a terminal-based user interface (TUI) tool for browsing and analyzing saved agent execution trajectories. It provides an interactive way to examine the conversation history between the agent and the LLM, making it easier to debug agent behavior and understand decision-making processes.

The inspector is implemented using the [Textual](https://textual.textualize.io/) framework and is available via the `mini-extra inspector` (or `mini-e i`) command.

Sources: [src/minisweagent/run/utilities/inspector.py:1-6](), [docs/usage/inspector.md:1-8]()

## Overview

The inspector allows users to:
- Load one or more trajectory files from disk recursively.
- Navigate through conversation steps within a trajectory.
- Switch between multiple trajectory files.
- View formatted message content with proper role labels and action metadata.
- Open specific steps or entire trajectories in external tools like `jless`.
- Toggle the visibility of reasoning content for supported models.

Sources: [src/minisweagent/run/utilities/inspector.py:77-95](), [docs/usage/inspector.md:31-41]()

## Architecture

The inspector bridges the gap between raw JSON trajectory data and a structured visual representation of the agent's "steps".

### Data Flow and Component Interaction
Title: Trajectory Inspector Data Flow
```mermaid
graph TB
    subgraph "Entry Point"
        CLI["mini-extra inspector<br/>(main function)"]
    end
    
    subgraph "TrajectoryInspector App"
        APP["TrajectoryInspector class<br/>(App)"]
        STATE["State Management<br/>_i_trajectory, _i_step"]
        LOADER["_load_current_trajectory()"]
        UPDATER["update_content()"]
    end
    
    subgraph "UI Components (Textual)"
        HEADER["Header<br/>(Title: Traj X/N - Step Y/M)"]
        CONTENT["#content Vertical<br/>(Message Containers)"]
        FOOTER["Footer<br/>(Key Bindings)"]
        VSCROLL["VerticalScroll"]
        PALETTE["Command Palette<br/>(BindingCommandProvider)"]
    end
    
    subgraph "Data Space"
        TRAJ_FILE["*.traj.json<br/>(JSON File)"]
        MESSAGES["messages: list[dict]"]
        STEPS["steps: list[list[dict]]<br/>(_messages_to_steps)"]
    end
    
    CLI --> APP
    TRAJ_FILE --> LOADER
    LOADER --> MESSAGES
    MESSAGES --> STEPS
    STEPS --> UPDATER
    
    APP --> STATE
    APP --> UPDATER
    UPDATER --> CONTENT
    APP --> HEADER
    APP --> FOOTER
    APP --> PALETTE
    VSCROLL --> CONTENT
```

**Architecture Components**

| Component | Type | Purpose |
|-----------|------|---------|
| `TrajectoryInspector` | `textual.app.App` | Main application class managing state and UI [src/minisweagent/run/utilities/inspector.py:79](). |
| `_i_trajectory` | `int` | Current trajectory file index (0-based) [src/minisweagent/run/utilities/inspector.py:106](). |
| `_i_step` | `int` | Current step index within trajectory (0-based) [src/minisweagent/run/utilities/inspector.py:107](). |
| `BindingCommandProvider` | `Provider` | Integrates keybindings into the Textual command palette [src/minisweagent/run/utilities/inspector.py:44-59](). |
| `_load_current_trajectory()` | Method | Loads and parses trajectory file, handling multiple formats [src/minisweagent/run/utilities/inspector.py:153-177](). |
| `update_content()` | Method | Renders current step to UI by mounting message widgets [src/minisweagent/run/utilities/inspector.py:195-230](). |

Sources: [src/minisweagent/run/utilities/inspector.py:44-190]()

## Loading Trajectories

### File Discovery and Formats

The inspector supports recursive discovery of `.traj.json` files and handles both simple message lists and complex SWE-bench style objects.

Title: Trajectory Loading Logic
```mermaid
graph TD
    START["main(paths: list[Path])"]
    IS_DIR{"Is Path a Directory?"}
    RGLOB["Path.rglob('**/*.traj.json')"]
    SINGLE["Add single Path to list"]
    
    LOAD["_load_current_trajectory()"]
    PARSE{"JSON Type?"}
    LIST_TYPE["data -> self.messages"]
    DICT_TYPE["data['messages'] -> self.messages"]
    
    START --> IS_DIR
    IS_DIR -->|Yes| RGLOB
    IS_DIR -->|No| SINGLE
    RGLOB --> LOAD
    SINGLE --> LOAD
    LOAD --> PARSE
    PARSE -->|list| LIST_TYPE
    PARSE -->|dict| DICT_TYPE
```

Sources: [src/minisweagent/run/utilities/inspector.py:153-172](), [src/minisweagent/run/utilities/inspector.py:233-255]()

## Message Grouping and Step Navigation

### Step Calculation

The inspector groups messages into "steps" using `_messages_to_steps`. A new step is initiated whenever an `assistant` message is encountered or when `extra.actions` metadata is present.

| Function | Logic |
|----------|-------|
| `_messages_to_steps` | Iterates through `messages`. If `message.get("role") == "assistant"` or contains actions in `extra`, it starts a new sub-list [src/minisweagent/run/utilities/inspector.py:25-38](). |

Sources: [src/minisweagent/run/utilities/inspector.py:25-38]()

### Navigation State

The `i_step` and `i_trajectory` properties use setters that automatically clamp values to valid bounds and reset scroll position.

- **Step Navigation**: `right`/`l` (Next), `left`/`h` (Previous), `0` (First), `$` (Last) [src/minisweagent/run/utilities/inspector.py:82-85]().
- **Trajectory Navigation**: `L` (Next Trajectory), `H` (Previous Trajectory) [src/minisweagent/run/utilities/inspector.py:88-89]().

Sources: [src/minisweagent/run/utilities/inspector.py:82-89](), [src/minisweagent/run/utilities/inspector.py:117-151]()

## Display and Content Rendering

The UI is dynamically updated via `update_content()`. It clears the `#content` container and mounts new widgets for each message in the current step.

- **Content Extraction**: Uses `get_content_string` from `minisweagent.models.utils.content_string` to normalize message content from strings, multi-part lists, or tool calls [src/minisweagent/run/utilities/inspector.py:22](), [src/minisweagent/run/utilities/inspector.py:207]().
- **Reasoning Toggle**: Users can toggle visibility of reasoning blocks (e.g., `<thought>`) using the `r` key [src/minisweagent/run/utilities/inspector.py:92]().
- **Action Rendering**: If a message contains `extra.actions`, they are rendered as specific action blocks [src/minisweagent/run/utilities/inspector.py:217-226]().
- **Styling**: Styles are loaded from `src/minisweagent/config/inspector.tcss`. The path can be overridden via the `MSWEA_INSPECTOR_STYLE_PATH` environment variable [src/minisweagent/run/utilities/inspector.py:98-101]().

Sources: [src/minisweagent/run/utilities/inspector.py:195-230](), [src/minisweagent/config/inspector.tcss:1-56]()

## External Tools Integration

The inspector provides bindings to open the current view in `jless`, a command-line JSON viewer.

- **`e` (action_open_in_jless)**: Dumps the current step's messages to a temporary file and opens it with `jless` via `subprocess.run` [src/minisweagent/run/utilities/inspector.py:257-268]().
- **`E` (action_open_in_jless_all)**: Dumps the entire trajectory to a temporary file and opens it [src/minisweagent/run/utilities/inspector.py:270-280]().

Sources: [src/minisweagent/run/utilities/inspector.py:257-280](), [docs/usage/inspector.md:40]()

## Usage Examples

**Inspect current directory (recursive search):**
```bash
mini-extra inspector
```

**Inspect a specific file:**
```bash
mini-extra inspector outputs/test.traj.json
```

**Key Bindings Summary:**
- `q`: Quit [src/minisweagent/run/utilities/inspector.py:94]().
- `h`/`l`: Step navigation [src/minisweagent/run/utilities/inspector.py:82-83]().
- `H`/`L`: Trajectory navigation [src/minisweagent/run/utilities/inspector.py:88-89]().
- `j`/`k`: Scroll content [src/minisweagent/run/utilities/inspector.py:86-87]().
- `r`: Toggle reasoning visibility [src/minisweagent/run/utilities/inspector.py:92]().
- `e`: Open JSON in `jless` [src/minisweagent/run/utilities/inspector.py:90]().

Sources: [docs/usage/inspector.md:20-41](), [src/minisweagent/run/utilities/inspector.py:81-95]()

---

# Page: Output Files

# Output Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/v2_migration.md](docs/advanced/v2_migration.md)
- [docs/usage/output_files.md](docs/usage/output_files.md)
- [tests/test_data/github_issue.traj.json](tests/test_data/github_issue.traj.json)
- [tests/test_data/local.traj.json](tests/test_data/local.traj.json)
- [tests/test_data/update_outputs_github_issue.py](tests/test_data/update_outputs_github_issue.py)

</details>



This page documents the JSON output files generated by `mini-swe-agent` during agent runs. The system produces two primary file types: trajectory files (`.traj.json`) containing complete execution history, and prediction files (`preds.json`) containing SWE-bench compatible results.

## Overview of Output File Types

`mini-swe-agent` generates output files at different stages of execution:

| File Type | Extension | Purpose | Created By |
|---|---|---|---|
| Trajectory | `.traj.json` | Full conversation history with metadata | `DefaultAgent.save()` method [docs/usage/output_files.md:7-17]() |
| Predictions | `preds.json` | SWE-bench evaluation format | `mini-extra swebench` command [docs/usage/output_files.md:97-99]() |

### Output File Generation Flow

The following diagram illustrates how data flows from the agent execution loop into the final output files, bridging the "Natural Language Space" (task/messages) to the "Code Entity Space" (`DefaultAgent`, `LocalEnvironment`, etc.).

**Diagram: Data Flow to Output Files**
```mermaid
graph TB
    subgraph "Execution Phase"
        AgentRun["DefaultAgent.run(task)"]
        Step["DefaultAgent.step()"]
        ModelQuery["Model.query()"]
        EnvExec["Environment.execute()"]
        
        AgentRun --> Step
        Step --> ModelQuery
        Step --> EnvExec
    end

    subgraph "Data Aggregation"
        Messages["messages: list[dict]"]
        Stats["GLOBAL_MODEL_STATS"]
        Config["AgentConfig / ModelConfig"]
        
        ModelQuery --> Messages
        EnvExec --> Messages
        ModelQuery --> Stats
    end

    subgraph "Persistence Phase"
        SaveCall["DefaultAgent.save(path)"]
        Serialize["DefaultAgent.serialize()"]
        TrajFile["[instance_id].traj.json"]
        PredsFile["preds.json"]
        
        Messages --> Serialize
        Stats --> Serialize
        Config --> Serialize
        
        Serialize --> SaveCall
        SaveCall --> TrajFile
        
        Batch["mini-extra swebench"]
        Batch --> TrajFile
        Batch --> PredsFile
    end
```

Sources: [docs/usage/output_files.md:1-112](), [docs/advanced/v2_migration.md:167-173](), [tests/test_data/update_outputs_github_issue.py:12-24]()

## Trajectory File Structure (.traj.json)

Trajectory files use the format identifier `"trajectory_format": "mini-swe-agent-1.1"` [docs/usage/output_files.md:46-48](). They contain three top-level fields: `info`, `messages`, and `trajectory_format` [docs/usage/output_files.md:21-48]().

### Info Object Fields

The `info` object contains metadata about the agent run and is populated by gathering state from the `Agent`, `Model`, and `Environment` [docs/usage/output_files.md:23-39]().

| Field | Type | Description | Source |
|---|---|---|---|
| `model_stats` | dict | Cost and API call statistics | `GLOBAL_MODEL_STATS` [docs/usage/output_files.md:24-27]() |
| `config` | dict | Complete merged configuration | `Agent.serialize()` [docs/advanced/v2_migration.md:191-192]() |
| `mini_version` | str | Version of mini-swe-agent | `minisweagent.__version__` [docs/usage/output_files.md:36-36]() |
| `exit_status` | str | Final exit status (e.g., "Submitted") | `InterruptAgentFlow` [docs/usage/output_files.md:37-37]() |
| `submission` | str | Final output/patch submitted | `extra` field of final message [docs/usage/output_files.md:38-38]() |

**Config Serialization Detail:**
The `config` block includes the fully qualified class names for each component to ensure reproducibility [docs/usage/output_files.md:28-35]().

```json
"config": {
  "agent_type": "minisweagent.agents.default.DefaultAgent",
  "model_type": "minisweagent.models.litellm_model.LitellmModel",
  "environment_type": "minisweagent.environments.local.LocalEnvironment"
}
```

Sources: [docs/usage/output_files.md:23-38](), [docs/advanced/v2_migration.md:167-173](), [docs/advanced/v2_migration.md:191-192]()

## Message Array Structure

The `messages` array contains the complete conversation history. In v2.0, `mini-swe-agent` uses the model's native output as the basis for the message and adds an `extra` field for metadata [docs/advanced/v2_migration.md:121-123]().

### Message Types by Strategy

The structure of messages in the trajectory depends on the `Action Parsing Strategy` used by the `Model` class [docs/advanced/v2_migration.md:124-127]().

**Diagram: Action Parsing Strategies to Message Format**
```mermaid
graph TD
    subgraph "Text-Based (Legacy/Regex)"
        T_Model["LitellmTextbasedModel"]
        T_Asst["Assistant: role='assistant', content='...bash...'"]
        T_Obs["Observation: role='user', content='<output>...'"]
        T_Model --> T_Asst
        T_Asst --> T_Obs
    end

    subgraph "Native Tool Calling (Default)"
        TC_Model["LitellmModel"]
        TC_Asst["Assistant: role='assistant', tool_calls=[...]"]
        TC_Obs["Observation: role='tool', tool_call_id='...'"]
        TC_Model --> TC_Asst
        TC_Asst --> TC_Obs
    end

    subgraph "Responses API"
        R_Model["LitellmResponseModel"]
        R_Asst["Assistant: role='assistant', output=[...]"]
        R_Obs["Observation: type='function_call_output'"]
        R_Model --> R_Asst
        R_Asst --> R_Obs
    end
```

Sources: [docs/advanced/v2_migration.md:82-118](), [docs/usage/output_files.md:53-55](), [docs/advanced/v2_migration.md:124-127](), [docs/advanced/v2_migration.md:145-158]()

### The `extra` Field Metadata

The `extra` field is added to messages to store mini-swe-agent specific metadata [docs/usage/output_files.md:51-52]().

**In Assistant Messages:**
* `actions`: List of parsed action dictionaries (e.g., `[{"command": "ls"}]`) [docs/usage/output_files.md:68]().
* `cost`: Cost of the specific API call [docs/usage/output_files.md:69]().
* `timestamp`: Unix timestamp of the model response [docs/usage/output_files.md:70]().
* `response`: The raw API response object [docs/usage/output_files.md:71]().

**In Observation Messages:**
* `returncode`: The shell exit code from `Environment.execute()` [docs/usage/output_files.md:80]().
* `timestamp`: Unix timestamp of the execution [docs/usage/output_files.md:81]().

**In Final Submission Messages:**
* `exit_status`: Usually `"Submitted"` [docs/usage/output_files.md:90]().
* `submission`: The final patch or text generated by the agent [docs/usage/output_files.md:91]().

Sources: [docs/usage/output_files.md:63-94](), [docs/advanced/v2_migration.md:121-123](), [tests/test_data/local.traj.json:1-26](), [tests/test_data/github_issue.traj.json:1-71]()

## `preds.json` Format

The `preds.json` file aggregates results from all instances when running benchmarks via `mini-extra swebench` [docs/usage/output_files.md:97-99](). This file is specifically formatted for compatibility with the SWE-bench evaluation harness.

### Structure

```json
{
  "instance_id": {
    "model_name_or_path": "provider/model-name",
    "instance_id": "instance_id",
    "model_patch": "diff --git ..."
  }
}
```

### Field Definitions

| Field | Description |
|---|---|
| `instance_id` | The unique identifier for the SWE-bench task (e.g., `django__django-11133`) [docs/usage/output_files.md:103](). |
| `model_name_or_path` | The name of the model used to generate the patch [docs/usage/output_files.md:104](). |
| `model_patch` | The final unified diff (patch) generated by the agent [docs/usage/output_files.md:106](). |

Sources: [docs/usage/output_files.md:97-112]()

## Key Implementation Details

### Serialization Logic
The `DefaultAgent` gathers data from the `Model` and `Environment` components. Each component must implement a `serialize()` method according to the protocol [docs/advanced/v2_migration.md:173-174]().

*   **Model Serialization**: Includes `model_name`, templates, and parsing configuration [docs/advanced/v2_migration.md:183-192]().
*   **Environment Serialization**: Includes current working directory (`cwd`) and timeout settings [docs/advanced/v2_migration.md:196-202]().

### Completion Signal
The `submission` field in output files is populated when the agent executes a command containing the completion signal: `echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT` [docs/advanced/v2_migration.md:50-52](). This triggers the `Submitted` exception, which the `DefaultAgent` catches to wrap up the run and save the trajectory [docs/usage/output_files.md:85-94]().

Sources: [docs/advanced/v2_migration.md:50-52](), [docs/advanced/v2_migration.md:167-173](), [tests/test_data/github_issue.traj.json:4-8]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/control_flow.md](docs/advanced/control_flow.md)
- [docs/advanced/cookbook.md](docs/advanced/cookbook.md)
- [docs/reference/agents/default.md](docs/reference/agents/default.md)
- [docs/usage/python_bindings.md](docs/usage/python_bindings.md)
- [src/minisweagent/run/hello_world.py](src/minisweagent/run/hello_world.py)
- [tests/models/test_test_models.py](tests/models/test_test_models.py)

</details>



This document covers the programmatic Python interface for `mini-swe-agent`, including the core protocols, model selection utilities, and direct instantiation of agents. This API allows you to integrate `mini-swe-agent` functionality directly into your Python applications without using the command-line interface.

## Core API Components

The `mini-swe-agent` Python API is built around three main protocols. These protocols use Python's structural typing (duck typing) to define the expected interfaces without requiring strict inheritance.

### Protocol Definitions

Title: "Core Protocol Relationships"
```mermaid
classDiagram
    class Agent {
        <<protocol>>
        "config: Any"
        "run(task: str, **kwargs) dict"
        "save(path: Path, *extra_dicts) dict"
    }

    class Model {
        <<protocol>>
        "config: Any"
        "query(messages: list, **kwargs) dict"
        "format_message(**kwargs) dict"
        "format_observation_messages(message, outputs, template_vars) list"
        "get_template_vars(**kwargs) dict"
        "serialize() dict"
    }

    class Environment {
        <<protocol>>
        "config: Any"
        "execute(action: dict, cwd: str) dict"
        "get_template_vars(**kwargs) dict"
        "serialize() dict"
    }

    Agent --> Model : "uses Model.query"
    Agent --> Environment : "uses Environment.execute"
```

These protocols define the minimum interface requirements for each component. Any class implementing these methods can be used with the system.

Sources: [src/minisweagent/__init__.py:43-82]()

### Available Exports

The main package exports these key symbols for programmatic usage:

| Symbol | Type | Purpose |
|--------|------|---------|
| `Agent` | Protocol | Interface definition for agent implementations [src/minisweagent/__init__.py:73-82]() |
| `Model` | Protocol | Interface definition for language models [src/minisweagent/__init__.py:43-59]() |
| `Environment` | Protocol | Interface definition for execution environments [src/minisweagent/__init__.py:61-71]() |
| `package_dir` | Path | Location of the mini-swe-agent package [src/minisweagent/__init__.py:23-23]() |
| `__version__` | str | Current package version [src/minisweagent/__init__.py:11-11]() |
| `global_config_file` | Path | Path to global configuration file (`.env`) [src/minisweagent/__init__.py:28-28]() |
| `global_config_dir` | Path | Directory for global configuration [src/minisweagent/__init__.py:26-26]() |
| `logger` | Logger | The central logging instance [src/minisweagent/__init__.py:21-21]() |

Sources: [src/minisweagent/__init__.py:11-92]()

## Programmatic Usage Guide

To use `mini-swe-agent` programmatically, you instantiate the desired `Model` and `Environment` implementations and pass them to an `Agent` constructor.

### Hello World Example

The most basic usage involves the `DefaultAgent`, a `Model` (via `LitellmModel` or `get_model` factory), and a `LocalEnvironment`.

```python
import logging
from minisweagent.agents.default import DefaultAgent
from minisweagent.models import get_model
from minisweagent.environments.local import LocalEnvironment

# 1. Setup logging
logging.basicConfig(level=logging.DEBUG)

# 2. Initialize components
model = get_model(input_model_name="anthropic/claude-sonnet-4-5-20250929")
env = LocalEnvironment()

# 3. Create agent
agent = DefaultAgent(model=model, env=env)

# 4. Run task
result = agent.run("Write a hello world program")
```

Sources: [docs/usage/python_bindings.md:10-28](), [docs/advanced/cookbook.md:38-52]()

### Component Mix & Match

The API is designed for modularity. You can swap environments or models easily.

Title: "Component Composition in Code"
```mermaid
graph TD
    subgraph "Model_Options"
        ["get_model()"]
        ["LitellmModel"]
        ["DeterministicModel"]
    end

    subgraph "Environment_Options"
        ["LocalEnvironment"]
        ["DockerEnvironment"]
        ["SingularityEnvironment"]
    end

    subgraph "Agent_Options"
        ["DefaultAgent"]
        ["InteractiveAgent"]
    end

    ["get_model()"] --> ["DefaultAgent"]
    ["LocalEnvironment"] --> ["DefaultAgent"]

    ["LitellmModel"] --> ["InteractiveAgent"]
    ["DockerEnvironment"] --> ["InteractiveAgent"]
```

**Example: Docker Environment with Interactive Agent**
```python
from minisweagent.agents.interactive import InteractiveAgent
from minisweagent.environments.docker import DockerEnvironment
from minisweagent.models.litellm_model import LitellmModel

agent = InteractiveAgent(
    model=LitellmModel(model_name="gpt-4o"),
    env=DockerEnvironment(),
)
```

Sources: [docs/advanced/cookbook.md:70-120](), [src/minisweagent/models/test_models.py:104-104]()

## Implementation Details: DefaultAgent

The `DefaultAgent` class handles the core loop of querying the model and executing actions.

### Execution Loop Logic
When `agent.run(task)` is called:
1. It initializes messages with rendered templates [docs/advanced/control_flow.md:18-18]().
2. It enters a loop calling `self.step()` [docs/advanced/control_flow.md:19-23]().
3. `step()` calls `query()` to get a response from the `Model` [docs/advanced/control_flow.md:63-65]().
4. `query()` checks cost limits and adds the response to `self.messages` [docs/advanced/control_flow.md:78-82]().
5. `execute_actions()` takes the model response, calls `self.env.execute()` for each action, and appends observations via `Model.format_observation_messages` [docs/advanced/control_flow.md:88-90]().
6. The loop breaks if a message with `role="exit"` is added, often triggered by a `Submitted` exception [docs/advanced/control_flow.md:113-121]().

### Exception-Driven Control Flow
The agent uses specific exceptions to manage state transitions:
- `Submitted`: Raised when the task is completed [docs/advanced/control_flow.md:96-104]().
- `InterruptAgentFlow`: Base class for flow interruptions that carry messages to be added to the trajectory [docs/advanced/control_flow.md:94-95]().
- `FormatError`: Raised when the output from the LM is not in the expected format [docs/advanced/control_flow.md:107-107]().
- `LimitsExceeded`: Raised when cost or step limits are reached [docs/advanced/control_flow.md:106-106]().

Sources: [docs/advanced/control_flow.md:12-121](), [docs/reference/agents/default.md:17-29]()

## Testing API: Deterministic Models

For testing and reproducibility, the API provides deterministic models that return pre-defined outputs.

| Class | Purpose |
|-------|---------|
| `DeterministicModel` | Returns a sequence of text-based actions [src/minisweagent/models/test_models.py:9-10]() |
| `DeterministicToolcallModel` | Returns a sequence of tool-call based actions [src/minisweagent/models/test_models.py:13-14]() |
| `DeterministicResponseAPIToolcallModel` | Returns a sequence of actions using the Responses API format [src/minisweagent/models/test_models.py:11-12]() |
| `make_output` | Helper to create text output dicts [src/minisweagent/models/test_models.py:16-17]() |

**Example usage in tests:**
```python
from minisweagent.models.test_models import DeterministicModel, make_output

model = DeterministicModel(
    outputs=[
        make_output("```mswea_bash_command\necho hello\n```", [{"command": "echo hello"}]),
    ]
)
result = model.query([{"role": "user", "content": "test"}])
```

Sources: [src/minisweagent/models/test_models.py:9-18](), [tests/models/test_test_models.py:23-36]()

## Configuration and Environment Variables

The Python API respects the global configuration loaded from `.env` in the `global_config_dir`.

| Variable | Usage |
|----------|-------|
| `MSWEA_GLOBAL_CONFIG_DIR` | Custom path for global config [src/minisweagent/__init__.py:26-26]() |
| `MSWEA_SILENT_STARTUP` | Suppress version banner [src/minisweagent/__init__.py:30-30]() |
| `MSWEA_DEFAULT_RUN` | Override the default entry point import path [docs/advanced/cookbook.md:28-28]() |

Sources: [src/minisweagent/__init__.py:26-36](), [docs/advanced/cookbook.md:28-28]()

---

# Page: GitHub Issue Integration

# GitHub Issue Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/faq.md](docs/faq.md)
- [docs/index.md](docs/index.md)
- [tests/test_data/github_issue.traj.json](tests/test_data/github_issue.traj.json)
- [tests/test_data/local.traj.json](tests/test_data/local.traj.json)
- [tests/test_data/update_outputs_github_issue.py](tests/test_data/update_outputs_github_issue.py)

</details>



This document describes the GitHub issue integration in `mini-swe-agent`, which enables the agent to resolve real-world issues directly from GitHub repositories. This functionality allows the agent to transition from a natural language problem description to an active execution environment where it can modify code and verify fixes.

## Overview

The GitHub issue integration facilitates the end-to-end process of issue resolution:

1.  **Issue Context**: The agent receives the GitHub issue title and body as the initial task description.
2.  **Environment Isolation**: The task is typically executed within a `DockerEnvironment` or `LocalEnvironment` to provide a clean, isolated workspace.
3.  **Agent Execution**: The `InteractiveAgent` or `DefaultAgent` uses bash commands to explore the repo, reproduce the bug, and apply fixes.
4.  **Trajectory Persistence**: The entire session is saved to a `.traj.json` file for later inspection or evaluation.

## Workflow and Data Flow

The following diagram illustrates the transition from a Natural Language GitHub issue to a concrete execution environment and agent run, highlighting the specific entry point in the codebase.

### Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language Space"
        ISSUE_URL["GitHub Issue URL"]
        MD_BODY["Markdown Issue Body"]
    end

    subgraph "Code Entity Space (minisweagent)"
        MAIN_SCRIPT["run/extra/github_issue.py (main)"]
        GET_MODEL["get_model()"]
        GET_ENV["get_environment()"]
        AGENT_FACTORY["get_agent()"]
        DEFAULT_AGENT["DefaultAgent / InteractiveAgent"]
        TASK_STR["issue_url + issue_body"]
    end

    ISSUE_URL -.->|"Context for"| MD_BODY
    MD_BODY -->|"Input to"| TASK_STR
    TASK_STR -->|"agent.run(task)"| DEFAULT_AGENT
    
    GET_ENV -->|"env"| DEFAULT_AGENT
    GET_MODEL -->|"model"| DEFAULT_AGENT
    AGENT_FACTORY --> DEFAULT_AGENT
    
    subgraph "Execution Loop"
        STEP["agent.step()"]
        BASH["subprocess.run / docker exec"]
    end
    
    DEFAULT_AGENT --> STEP
    STEP --> BASH
    BASH -->|"output"| STEP
```

**Sources:** [README.md:108-109](), [docs/index.md:103-104](), [src/minisweagent/run/mini.py:99-102](), [tests/test_data/update_outputs_github_issue.py:9-21](), [src/minisweagent/run/mini.py:55-66]()

## Implementation Details

### Configuration and Setup

Running on a GitHub issue involves setting up the environment (cloning the repository) and initializing the agent with the issue text. The system uses a recursive configuration merging strategy to allow users to override model or agent behaviors via CLI flags or YAML files.

| Component | Responsibility |
| :--- | :--- |
| **Model** | Generates thoughts and bash commands based on the issue description and environment feedback. Created via `get_model` [src/minisweagent/run/mini.py:99](). |
| **Environment** | Provides a shell (usually via `LocalEnvironment` or `DockerEnvironment`) where the repository is checked out. Created via `get_environment` [src/minisweagent/run/mini.py:100](). |
| **Agent** | Maintains the linear history of messages and coordinates between the Model and Environment. Created via `get_agent` [src/minisweagent/run/mini.py:101](). |

**Sources:** [src/minisweagent/run/mini.py:70-92](), [tests/test_data/update_outputs_github_issue.py:18-21](), [src/minisweagent/run/mini.py:99-105]()

### Execution Environment Interaction

For GitHub issues, the agent interacts with the codebase through a structured loop. Every action is executed as an independent subprocess call which ensures stability by avoiding stateful shell session issues.

```mermaid
sequenceDiagram
    participant User as GitHub Issue
    participant Agent as Agent (Default/Interactive)
    participant Model as Model (Litellm/OpenRouter)
    participant Env as Environment (Local/Docker)
    
    User->>Agent: Issue Title + Body
    loop agent.run(task)
        Agent->>Model: query(messages)
        Model-->>Agent: THOUGHT + mswea_bash_command
        Agent->>Env: execute(command)
        Env-->>Agent: returncode + output
        Agent->>Agent: Append observation to messages
    end
    Agent->>User: Final Submission via COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT
```

**Sources:** [src/minisweagent/run/mini.py:102](), [tests/test_data/github_issue.traj.json:4-12](), [tests/run/test_local.py:39-49]()

## Trajectory Example

A GitHub issue run generates a trajectory that maps the agent's internal reasoning to the external environment's state. Below is a representation of how a syntax error issue is handled in the `github_issue.traj.json` fixture.

| Role | Content Snippet | Purpose |
| :--- | :--- | :--- |
| **System** | `You are a helpful assistant...` | Sets the protocol rules and `mswea_bash_command` formatting [tests/test_data/github_issue.traj.json:3-5](). |
| **User** | `Please solve this issue: GitHub Issue: SyntaxError...` | The task description derived from the issue, including error logs [tests/test_data/github_issue.traj.json:7-9](). |
| **Assistant** | `THOUGHT: I'll examine the file... cat tests/missing_colon.py` | The agent's action to gather context [tests/test_data/github_issue.traj.json:11-13](). |
| **User** | `<returncode>0</returncode> <output>...</output>` | The environment's response containing the file content [tests/test_data/github_issue.traj.json:39-41](). |
| **Assistant** | `THOUGHT: I found the issue! ... sed -i ...` | The agent identifying the missing colon and applying a fix [tests/test_data/github_issue.traj.json:43-45](). |

**Sources:** [tests/test_data/github_issue.traj.json:1-60]()

## Key Entities and Testing

The GitHub issue integration is validated using deterministic models that replay known-good trajectories.

| Entity | Location | Description |
| :--- | :--- | :--- |
| `DeterministicModel` | `minisweagent.models.test_models` | A mock model used to simulate agent responses for testing [tests/test_data/update_outputs_github_issue.py:8](). |
| `github_issue.traj.json` | `tests/test_data/` | A JSON file containing a complete message history of an agent resolving a syntax error [tests/test_data/github_issue.traj.json:1](). |
| `update_trajectory` | `tests/test_data/update_outputs_github_issue.py` | A utility script that runs the agent on a mock GitHub issue to refresh test data [tests/test_data/update_outputs_github_issue.py:12-24](). |
| `DEFAULT_CONFIG` | `minisweagent.run.extra.github_issue` | The default configuration profile for GitHub issue runs [tests/test_data/update_outputs_github_issue.py:9](). |

**Sources:** [tests/test_data/update_outputs_github_issue.py:1-27](), [tests/run/test_cli_integration.py:40-49]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/usage/mini.md](docs/usage/mini.md)

</details>



This document provides essential information for developers contributing to the `mini-swe-agent` codebase. It covers development setup, code quality standards, testing frameworks, CI/CD pipelines, and release processes.

For information about using `mini-swe-agent` as an end user, see [Getting Started](#2). For details about the core architecture from a developer perspective, see [Core Architecture](#4).

## Development Workflow Overview

`mini-swe-agent` follows a modern Python development workflow centered around `uv` for dependency management, automated quality checks via `pre-commit`, and comprehensive testing across multiple execution environments.

```mermaid
graph TB
    subgraph "Development Environment"
        DEV_SETUP[Development Setup] --> UV_INSTALL[uv Installation]
        DEV_SETUP --> PRE_COMMIT[Pre-commit Hooks]
        UV_INSTALL -- "uv pip install -e '.[full]'" --> PYTEST_LOCAL[Local Pytest Run]
        PRE_COMMIT -- "pre-commit install" --> RUFF[Ruff Linter/Formatter]
    end
    
    subgraph "Code Quality Tools"
        RUFF -- "linting & formatting" --> PYLINT[Pylint Static Analysis]
        PYLINT -- "static analysis" --> TYPOS[Typos Spell Checker]
        TYPOS -- "spell check" --> PRETTIER[Prettier Formatter]
    end
    
    subgraph "Testing Infrastructure"
        PYTEST_LOCAL --> COVERAGE[Coverage Report]
        PYTEST_CI[CI Pytest Run] -- "pytest -n auto" --> CODECOV[Codecov Upload]
        COVERAGE --> CODECOV
    end
    
    subgraph "Container Testing"
        PYTEST_CI --> DOCKER_ENV[DockerEnvironment Tests]
        PYTEST_CI --> SINGULARITY_ENV[SingularityEnvironment Tests]
        PYTEST_CI --> BUBBLEWRAP_ENV[BubblewrapEnvironment Tests]
        PYTEST_CI --> PODMAN_INSTALL[Podman Installation]
    end
    
    style DEV_SETUP stroke-dasharray: 5 5
```

**Development Workflow with Actual Tool Configuration**

Sources: [.pre-commit-config.yaml:1-37](), [.github/workflows/pytest.yaml:40-66]()

## Testing Framework

The project uses `pytest` for unit and integration testing. The CI pipeline executes tests across multiple environments to ensure cross-platform compatibility and robust container handling.

### Test Execution Pipeline

```mermaid
graph TB
    subgraph "Test Environment Setup"
        PYTHON_311[Python 3.11] -- "Python 3.11" --> UV_DEPS[uv Dependency Install]
        UV_DEPS -- "uv pip install -e '.[full]'" --> SYSTEM_DEPS[System Dependencies]
    end
    
    subgraph "Container Runtimes"
        SYSTEM_DEPS --> PODMAN_INSTALL[Podman Installation]
        SYSTEM_DEPS --> BUBBLEWRAP_INSTALL[Bubblewrap Installation]
        SYSTEM_DEPS --> SINGULARITY_INSTALL[Singularity/Apptainer Installation]
        SINGULARITY_INSTALL -- "ln -sf apptainer singularity" --> SINGULARITY_SYMLINK[Singularity Symlink]
    end
    
    subgraph "Test Execution"
        PODMAN_INSTALL --> PYTEST_RUN[Pytest Execution]
        BUBBLEWRAP_INSTALL --> PYTEST_RUN
        SINGULARITY_SYMLINK --> PYTEST_RUN
        PYTEST_RUN -- "pytest --cov --cov-branch" --> COVERAGE_XML[Coverage XML Report]
        COVERAGE_XML --> CODECOV_UPLOAD[Codecov Upload]
    end
```

**Testing Infrastructure with Container Support**

The testing framework requires multiple container runtimes to validate the various `Environment` implementations:
- **Podman**: Used for Docker-compatible container testing [.github/workflows/pytest.yaml:47-48]().
- **Bubblewrap**: Tested for Linux namespace isolation via `bwrap` [.github/workflows/pytest.yaml:49-52]().
- **Singularity/Apptainer**: Supported for HPC environments, installed via `.deb` package [.github/workflows/pytest.yaml:53-60]().

For details on `DeterministicModel`, test fixtures, and mocking strategies, see [Testing Framework](#8.1).

Sources: [.github/workflows/pytest.yaml:44-75]()

## Development Setup

The development environment relies on `uv` for fast, reproducible installs and `pre-commit` to ensure code quality before every commit.

| Tool | Purpose | Command |
|------|---------|---------|
| `uv` | Dependency management | `uv pip install -e '.[full]'` |
| `pre-commit` | Git hooks | `pre-commit install` |
| `mini-extra config` | Local environment setup | `mini-extra config set MSWEA_CONFIGURED 'true'` |

Local configuration is managed via the `minisweagent.run.utilities.config` module, which handles `.env` file generation and API key management [tests/run/test_extra_config.py:6-7](). The `setup` function in this module prompts for model names and API keys to populate the global configuration file [tests/run/test_extra_config.py:17-36]().

For details on development environment setup and local testing, see [Development Setup](#8.2).

Sources: [.github/workflows/pytest.yaml:61-73](), [.pre-commit-config.yaml:1-37](), [tests/run/test_extra_config.py:6-36]()

## CI/CD Pipeline

The project uses GitHub Actions for automated testing, documentation deployment, and PyPI releases.

### Workflow Architecture

```mermaid
graph TB
    subgraph "pytest.yaml"
        PYTEST_TRIGGER[Push/PR to main] --> PYTEST_EXEC[Pytest Execution]
        PYTEST_EXEC -- "pytest -v --cov" --> CODECOV_UPLOAD[Codecov Upload]
    end
    
    subgraph "pylint.yaml"  
        PYLINT_TRIGGER[Push/PR to main] --> PYLINT_EXEC[Pylint Execution]
        PYLINT_EXEC -- "pylint --errors-only" --> PYLINT_RESULT[Pylint Result]
    end
    
    subgraph "build-docs.yaml"
        DOCS_TRIGGER[Push to main/v1] --> DOCS_BUILD[MkDocs Build]
        DOCS_BUILD -- "mkdocs build --strict" --> MIKE_DEPLOY[Mike Deploy]
    end
    
    subgraph "release.yaml"
        RELEASE_TRIGGER[Published Release] --> VERSION_CHECK[Version Check]
        VERSION_CHECK -- "Check __version__" --> RELEASE_BUILD[Release Build]
        RELEASE_BUILD -- "twine upload" --> PYPI_UPLOAD[PyPI Upload]
        PYPI_UPLOAD -- "pipx/uvx run" --> SMOKE_TEST[Smoke Test]
    end
```

**GitHub Actions Workflow Structure**

The release process includes a strict version check to ensure the `__version__` string in `src/minisweagent/__init__.py` matches the Git release tag [.github/workflows/release.yaml:28-49](). After publication, smoke tests are run using `pipx` and `uvx` to verify the CLI commands `mini`, `mini-extra`, and `mini-e` [.github/workflows/release.yaml:79-129]().

For details on documentation deployment and the release process, see [CI/CD Pipeline](#8.3).

Sources: [.github/workflows/pytest.yaml:2-32](), [.github/workflows/build-docs.yaml:1-55](), [.github/workflows/release.yaml:1-129](), [.github/workflows/pylint.yaml:1-53]()

## Code Quality

Mini-swe-agent maintains high code standards through automated linting, formatting, and spell checking.

- **Ruff**: Handles both linting and formatting with the `--fix` argument [.pre-commit-config.yaml:24-31]().
- **Pylint**: Configured to fail only on errors (`--errors-only`) in CI to prevent blocking on minor stylistic warnings [.github/workflows/pylint.yaml:49-53]().
- **Typos**: Scans Python, Markdown, and YAML files for spelling errors, excluding `pyproject.toml` [.pre-commit-config.yaml:17-22]().
- **Prettier**: Used for formatting JavaScript and CSS files [.pre-commit-config.yaml:33-37]().

For details on pre-commit hooks and code quality tools, see [Code Quality](#8.4).

Sources: [.pre-commit-config.yaml:17-37](), [.github/workflows/pylint.yaml:49-53]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/minisweagent/__init__.py](src/minisweagent/__init__.py)
- [src/minisweagent/models/test_models.py](src/minisweagent/models/test_models.py)
- [tests/agents/__init__.py](tests/agents/__init__.py)
- [tests/config/__init__.py](tests/config/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/environments/__init__.py](tests/environments/__init__.py)
- [tests/environments/extra/__init__.py](tests/environments/extra/__init__.py)
- [tests/environments/extra/test_swerex_docker.py](tests/environments/extra/test_swerex_docker.py)
- [tests/environments/test_docker.py](tests/environments/test_docker.py)
- [tests/environments/test_local.py](tests/environments/test_local.py)
- [tests/models/__init__.py](tests/models/__init__.py)
- [tests/run/__init__.py](tests/run/__init__.py)
- [tests/test_fire.py](tests/test_fire.py)

</details>



The testing framework in `mini-swe-agent` is designed to ensure the reliability of autonomous agents through a combination of deterministic simulation, environment-specific integration tests, and real-world "fire" tests. It leverages `pytest` and specialized mock models to verify agent logic without incurring API costs during standard development.

## Deterministic Testing with Mock Models

To test agent logic (parsing, loop control, and error handling) without real LLM calls, the framework uses `DeterministicModel` and its variants. These classes implement the `Model` protocol [src/minisweagent/__init__.py:43-60]() but return pre-defined sequences of responses.

### Model Simulation Classes

| Class | Purpose | Source |
|-------|---------|--------|
| `DeterministicModel` | Simulates text-based models (regex parsing). | [src/minisweagent/models/test_models.py:104-145]() |
| `DeterministicToolcallModel` | Simulates models using OpenAI-style tool calls. | [src/minisweagent/models/test_models.py:160-205]() |
| `DeterministicResponseAPIToolcallModel` | Simulates the OpenAI Responses API format. | [src/minisweagent/models/test_models.py:221-267]() |

### Data Flow in Deterministic Tests

The following diagram shows how `DeterministicModel` interacts with the `DefaultAgent` during a test case.

**Diagram: Deterministic Agent Interaction Flow**
```mermaid
sequenceDiagram
    participant T as "Test Case"
    participant A as "DefaultAgent"
    participant M as "DeterministicModel"
    participant E as "LocalEnvironment"

    T->>M: "Initialize with list of outputs"
    T->>A: "agent.run(task)"
    
    loop "Agent Step"
        A->>M: "query(messages)"
        M->>M: "Increment current_index"
        M-->>A: "Return pre-defined dict (content/actions)"
        A->>E: "execute(command)"
        E-->>A: "Return observation"
        A->>M: "format_observation_messages(...)"
    end
    
    A-->>T: "Return info (exit_status: Submitted)"
```

Sources: [src/minisweagent/models/test_models.py:110-116](), [src/minisweagent/models/test_models.py:121-130]()

## Fire Tests: Real API Integration

"Fire tests" are specialized integration tests that make real API calls to providers like OpenAI, Anthropic (via OpenRouter), Portkey, and Requesty. These are excluded from standard test runs to prevent unexpected costs.

- **Trigger**: Must be explicitly run using the `--run-fire` flag. [tests/test_fire.py:34-39](), [tests/conftest.py:12-20]()
- **Guardrails**: Fire tests enforce a strict `cost_limit` (typically $0.03) and use a simple `ls` task to minimize token usage. [tests/test_fire.py:55-60]()
- **Coverage**: They verify that different `model_class` configurations correctly handle authentication and response parsing across different provider implementations. Verified providers include `LitellmModel`, `OpenRouterModel`, `PortkeyModel`, and `RequestyModel`. [tests/test_fire.py:73-159]()

Sources: [tests/test_fire.py:1-65](), [tests/conftest.py:12-20](), [tests/test_fire.py:73-159]()

## Test Fixtures and Mocking Strategies

### Global State Management
Tests that verify cost limits or call counts use the `reset_global_stats` fixture. This ensures that `GLOBAL_MODEL_STATS` is cleared between tests and uses a `threading.Lock` to remain thread-safe during parallel execution. [tests/conftest.py:22-41]()

### Deterministic Model Helpers
The testing framework provides helper functions to quickly generate formatted model outputs for deterministic tests:
- `make_output`: Creates standard text-based responses with embedded actions. [src/minisweagent/models/test_models.py:16-28]()
- `make_toolcall_output`: Generates OpenAI-style tool call responses. [src/minisweagent/models/test_models.py:31-44]()
- `make_response_api_output`: Formats outputs for the Responses API. [src/minisweagent/models/test_models.py:47-72]()

### Environment Specifics
- **Container Detection**: The `container_executable` fixture [tests/conftest.py:55-64]() detects if `docker` or `podman` is available and running on the host, setting `MSWEA_DOCKER_EXECUTABLE` to ensure `DockerEnvironment` uses the correct binary. The `_get_container_executable` function [tests/conftest.py:43-51]() performs this check.
- **Trajectory Loading**: The `get_test_data` utility [tests/conftest.py:67-87]() loads `.traj.json` files from `tests/test_data/` to extract `model_responses` and `expected_observations` for regression testing.
- **Output Normalization**: `normalize_outputs` [tests/conftest.py:90-96]() strips container IDs and non-deterministic timestamps from command outputs to allow for stable string comparisons.

Sources: [tests/conftest.py:22-136](), [src/minisweagent/models/test_models.py:16-72]()

## Test Organization

The test suite is organized by component to ensure isolated verification of agent, model, and environment logic.

| Directory | Focus | Key Files / Classes |
|-----------|-------|-----------|
| `tests/agents/` | Logic for `DefaultAgent` and `InteractiveAgent`. | `DefaultAgent` [src/minisweagent/agents/default.py:27](), `InteractiveAgent` [src/minisweagent/agents/interactive.py:37]() |
| `tests/environments/` | Shell execution across `Local`, `Docker`, and `Swerex`. | `LocalEnvironment` [src/minisweagent/environments/local.py:31](), `DockerEnvironment` [src/minisweagent/environments/docker.py:49]() |
| `tests/models/` | Validation of `DeterministicModel` and cost tracking. | `DeterministicModel` [src/minisweagent/models/test_models.py:104](), `GLOBAL_MODEL_STATS` [src/minisweagent/models/__init__.py:60]() |

### Mapping Natural Language Tests to Code Entities

This diagram associates high-level testing concepts with the specific classes and files that implement them.

**Diagram: Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        SIM["'Simulated Model'"]
        REAL["'Real API Call'"]
        SANDBOX["'Sandbox Test'"]
        BATCH["'Benchmark Run'"]
    end

    subgraph "Code Entity Space"
        DET_MOD["DeterministicModel<br/>(src/minisweagent/models/test_models.py)"]
        FIRE["test_fire.py<br/>(--run-fire)"]
        DOCK_ENV["DockerEnvironment<br/>(src/minisweagent/environments/docker.py)"]
        SWE_BENCH["RunBatchProgressManager<br/>(src/minisweagent/swebench.py)"]
        STATS["GLOBAL_MODEL_STATS<br/>(src/minisweagent/models/__init__.py)"]
    end

    SIM --- DET_MOD
    REAL --- FIRE
    SANDBOX --- DOCK_ENV
    BATCH --- SWE_BENCH
    SIM --- STATS
```

Sources: [tests/test_fire.py:1-20](), [tests/environments/test_docker.py:58-68](), [src/minisweagent/models/test_models.py:104-107](), [tests/conftest.py:27-41]()

### Testing Component Interaction

This diagram bridges the high-level testing goals with the code entities that manage the data flow during a test execution.

**Diagram: Test Execution Entity Space**
```mermaid
graph LR
    subgraph "Test Configuration"
        CON["tests/conftest.py"]
        DATA["tests/test_data/*.traj.json"]
    end

    subgraph "Execution Entities"
        PYT["pytest"]
        MOCK["DeterministicModel<br/>(src/minisweagent/models/test_models.py)"]
        ENV["LocalEnvironment<br/>(src/minisweagent/environments/local.py)"]
    end

    subgraph "Verification"
        NORM["normalize_outputs<br/>(tests/conftest.py)"]
        OBS["assert_observations_match<br/>(tests/conftest.py)"]
        STATS["GLOBAL_MODEL_STATS<br/>(src/minisweagent/models/__init__.py)"]
    end

    PYT --> MOCK
    PYT --> ENV
    DATA -.-> MOCK
    ENV --> NORM
    NORM --> OBS
    MOCK --> STATS
    CON --> STATS
```

Sources: [tests/conftest.py:27-41](), [tests/conftest.py:67-125](), [src/minisweagent/models/test_models.py:104-116]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/bump_version.py](.github/bump_version.py)
- [.gitignore](.gitignore)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/reference/environments/contree.md](docs/reference/environments/contree.md)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [src/minisweagent/environments/extra/contree.py](src/minisweagent/environments/extra/contree.py)
- [tests/environments/extra/test_contree.py](tests/environments/extra/test_contree.py)

</details>



This page covers setting up a development environment for `mini-swe-agent`, including dependencies, installation methods, development tooling, local testing, and version bumping. For additional details about the testing framework, continuous integration/deployment, and code quality tools, refer to sections 8.1, 8.3, and 8.4 respectively.

---

## Prerequisites

- **Python Version:** Python 3.10 or higher is required for development and running `mini-swe-agent`. This is ensured by the project's `[project]` configuration in `pyproject.toml` which specifies `requires-python = ">=3.10"` [pyproject.toml:11-11]().
  
- **Project Philosophy:** The codebase emphasizes minimalism and hackability, making it suitable for contributors seeking a lightweight and flexible AI software engineering agent framework [docs/contributing.md:14-19]().

---

## Installation Methods

The project supports multiple installation paths depending on your needs: typical development, full feature set, or isolated CLI usage.

### 1. Development Installation (Recommended)

To set up a full-featured development environment with testing, linting, and documentation capabilities, install the project in editable mode with the `dev` extras:

```bash
pip install -e ".[dev]"
```

This installs the project alongside crucial development dependencies including `pytest`, `pre-commit`, `ruff`, and documentation tools [pyproject.toml:63-78]().

### 2. Full Installation With All Optional Features

For contributors or users needing all environment integrations such as Docker support (`swe-rex`), Modal, and Contree environments:

```bash
pip install -e ".[full]"
```

This installs all base and optional dependencies for expanded runtime supports [pyproject.toml:50-56]().

### 3. Isolated CLI Usage

If you only want to run CLI tools (`mini` and `mini-extra`) without Python SDK access:

- **Using `uvx`**

  ```bash
  uvx mini-swe-agent   # Run mini CLI
  uvx --from mini-swe-agent mini-extra  # Run extra utilities
  ```

- **Using `pipx`**

  ```bash
  pipx install mini-swe-agent
  mini  # CLI
  mini-extra  # extra utilities
  ```

Refer to the quickstart for detailed steps and environment variable setup [docs/quickstart.md:20-95]().

---

## Core Dependencies

The project relies on a set of fundamental Python libraries that supply configuration handling, model integration, CLI features, and runtime utilities:

| Dependency       | Version/Notes                                              | Purpose                               |
|------------------|------------------------------------------------------------|-------------------------------------|
| `pyyaml`         | Latest                                                     | YAML config parsing                  |
| `jinja2`         | Latest                                                     | Template rendering                   |
| `pydantic`       | ≥ 2.0 (required for safe mutable defaults)                 | Data validation                     |
| `litellm`        | ≥ 1.75.5, excluding compromised versions 1.82.7/1.82.8    | Language model integration           |
| `tenacity`       | Latest                                                     | Retry support                      |
| `rich`           | Latest                                                     | Rich terminal UI (progress bars)    |
| `python-dotenv`  | Latest                                                     | Environment variable loading         |
| `typer`          | Latest                                                     | Command-line interface framework    |
| `openai`         | Excluded versions 1.100.0 and 1.100.1 due to issues        | OpenAI API integration               |

These dependencies are declared in `pyproject.toml` under `[project] dependencies` and grouped by optional extras [pyproject.toml:33-48]().

---

## Development Toolchain

The development workflow leverages several tools integrated via `pre-commit` hooks for linting, formatting, and spell checking, alongside testing and documentation frameworks:

```mermaid
graph TD
    subgraph "Code_Quality_Pipeline"
        PC[".pre-commit-config.yaml"] --> PRECOMMIT["pre-commit"]
        PRECOMMIT --> RUFF_LINT["ruff (lint/fix)"]
        PRECOMMIT --> TYPOS["typos (spell check)"]
        PRECOMMIT --> PRETTIER["prettier"]
    end

    subgraph "Testing_Framework"
        PYTEST["pytest"]
        PYTEST --> PYTEST_COV["pytest-cov"]
        PYTEST --> PYTEST_ASYNC["pytest-asyncio"]
        PYTEST --> PYTEST_XDIST["pytest-xdist"]
    end
    
    subgraph "Documentation_Tools"
        MKDOCS["mkdocs-material"]
        MKDOCS --> MKDOCSTRINGS["mkdocstrings[python]"]
        MKDOCS --> MIKE["mike (versioning)"]
    end

    subgraph "Dev_Workflow"
        CODE_CHANGES["Code Changes"] --> PRECOMMIT
        CODE_CHANGES --> PYTEST
        CODE_CHANGES --> MKDOCS
        GIT_COMMIT["git commit"] --> PRECOMMIT
    end
```

- **Pre-commit hooks** ensure style and correctness checks run on code before commits.
- **pytest** enables running tests, including in parallel with `pytest-xdist`.
- **mkdocs** and associated plugins build rich HTML documentation from source markdown files.

Sources: [pyproject.toml:63-78](), [.pre-commit-config.yaml:1-37]().

---

## Package Structure and Build System

The project uses a standard modern Python package layout with `setuptools` configured as the build backend. The source is located in `src/minisweagent/`. Key points include:

- Dynamic versioning reads from the `__version__` attribute in `src/minisweagent/__init__.py`.
- Entry points defined for CLI commands `mini` and `mini-extra` mapping to Python callables.
- Configuration files included in the package using `setuptools.package-data`.

```mermaid
graph TD
    PYPROJECT["pyproject.toml"] --> SETUPTOOLS["setuptools.build_meta"]
    SETUPTOOLS --> SRC_DIR["src/"]
    SRC_DIR --> PKG_DIR["src/minisweagent/"]
    PKG_DIR --> INIT_FILE["src/minisweagent/__init__.py"]
    PKG_DIR --> CONFIG_DIR["src/minisweagent/config/"]
    
    MINI_CMD["mini"] --> MINI_RUN["minisweagent.run.mini:app"]
    MINI_EXTRA_CMD["mini-extra"] --> MINI_EXTRA_RUN["minisweagent.run.utilities.mini_extra:main"]
    
    VERSION_ATTR["__version__"] --> INIT_FILE
```

This structure allows easy development and installation with support for editable installs and script entry points [pyproject.toml:1-3, 89-93, 98-106](). 

---

## Pre-commit Hooks Setup

`mini-swe-agent` employs `pre-commit` hooks configured in `.pre-commit-config.yaml` to automate:

- Checking for large files, merge conflicts, case conflicts, symlink problems.
- Typo detection in source and markdown files.
- Linting and formatting using `ruff`.
- Formatting web-related assets with `prettier`.

Initialize pre-commit hooks in your repository with:

```bash
pre-commit install
```

This ensures consistent code quality checks before commits.

---

## Local Configuration and Testing

### Configuration Setup

`mini-swe-agent` supports persistent configuration through environment variables and a `.env` file managed by `python-dotenv`. The CLI helper `mini-extra config` provides commands for managing this config:

- `mini-extra config setup` launches an interactive setup wizard for initial model configuration and API keys.
- `mini-extra config set KEY VALUE` manually sets configuration entries persistently.
- `mini-extra config unset KEY` removes configuration entries.
- `mini-extra config edit` opens the config file in the default editor for direct editing.

These commands help manage environment settings required for model access and API keys [tests/run/test_extra_config.py:6-6, 19-19, 28-28, 125-125]().

### Local Testing

The recommended test runner is `pytest`. Run tests locally and in continuous integration environments with:

```bash
pytest -n auto
```

which parallelizes tests for speed. This helps validate functionality during development [docs/contributing.md:29-29](). 

---

## Specialized Environment Development - ConTree Environment

For development involving the ConTree sandboxed execution environment, `mini-swe-agent` includes `ContreeEnvironment`. This class executes bash commands inside ConTree containers using the `contree-sdk` client.

Key classes:
- `ContreeEnvironmentConfig`: Holds configuration options such as:
  - `contree_config`: API endpoint and token dictionary or object.
  - `image`, `image_tag`: Container image information.
  - `cwd`: Working directory inside the container.
  - `env`, `forward_env`: Environment variables for execution.
  - `timeout` and other execution controls.

- `ContreeEnvironment`: Uses `ContreeSync` client to pull images, create sessions, and execute commands with environment variables, timeouts, and working directory control.

Execution flow:
- Configure environment via `ContreeEnvironmentConfig`.
- Pull container image with credentials if needed.
- Create a session for command execution.
- Execute commands wrapped in a shell (`bash -c`).
- Combine and return stdout/stderr output, return codes, and exceptions.
- Detect special submission marker in output to raise `Submitted` exception which signals task completion.

```mermaid
graph TD
    subgraph "Configuration"
        CFG["ContreeEnvironmentConfig"]
        ENV_VARS["env / forward_env"]
    end

    subgraph "Execution"
        ENV["ContreeEnvironment"]
        RUN_CMD["_shell_command()"]
        SESSION["ContreeSync.session.run()"]
    end

    subgraph "Post-Execution"
        CHECK["_check_finished()"]
        SUBMIT_EXC["raise Submitted"]
        RESULT["ExecutionResult"]
    end

    CFG --> ENV
    ENV --> RUN_CMD
    RUN_CMD --> SESSION
    SESSION --> CHECK
    CHECK -- contains submission marker --> SUBMIT_EXC
    CHECK -- else --> RESULT
```

This environment requires the `contree-sdk` dependency installed via the `[contree]` extras group:

```bash
pip install "mini-swe-agent[contree]"
```

and environment variables for token and base URL for authentication:

```bash
export CONTREE_TOKEN="your-contree-token"
export CONTREE_BASE_URL="your-base-url"
```

Usage in commands can be specified by passing `--environment-class contree` or configured in `swebench.yaml`.

Sources: [src/minisweagent/environments/extra/contree.py:21-135](), [tests/environments/extra/test_contree.py:42-159](), [docs/reference/environments/contree.md:1-45]().

---

## Version Bumping

A helper script `.github/bump_version.py` automates version updates in the project:

- Reads the current version string from `src/minisweagent/__init__.py`'s `__version__` attribute.
- Prompts the user to input a new version.
- Overwrites the version string in the file.
- Commits the updated file with a message "Bump version".

To use it:

```bash
python .github/bump_version.py
```

This ensures consistent version tagging in source and prepares for releases.

Sources: [.github/bump_version.py:1-43]()

---

## Ruff Linting and Formatting

The project uses `ruff` for linting with a customized configuration:

- Maximum line length: 120 characters.
- Enforces import sorting, modern syntax, and conventions to prevent mutable default arguments.
- Includes spell checking with `typos`.
- Uses double quotes and spaces for indentation matching Black style.

```toml
[tool.ruff]
exclude = [".git", ".venv", "build", "dist", "tests/test_data", ...]

line-length = 120
select = ["E", "F", "I", "UP", "B", "RET", "PTH", "PT", "EM", "SIM"]
ignore = ["E501", "E402", "E722", ...]

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
```

This configuration enables auto-fixing and coding style enforcement through `pre-commit` or manual invocation [pyproject.toml:108-251]().

---

# Summary

This page has detailed the development setup for `mini-swe-agent`, including prerequisite versions, installation variants, dependency groups, essential tooling integration, configuration management, specialized environment setup (notably ConTree), and the versioning workflow. By adhering to these guidelines, contributors and maintainers can efficiently prepare their development environments for coding, testing, and releasing.

---

Sources:  
- [pyproject.toml:1-104]()  
- [docs/quickstart.md:1-95]()  
- [src/minisweagent/environments/extra/contree.py:21-135]()  
- [tests/environments/extra/test_contree.py:42-159]()  
- [.github/bump_version.py:1-43]()  
- [docs/reference/environments/contree.md:1-45]()  
- [.pre-commit-config.yaml:1-37]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.codecov.yml](.github/.codecov.yml)
- [.github/workflows/build-docs.yaml](.github/workflows/build-docs.yaml)
- [.github/workflows/check-links-periodic.yaml](.github/workflows/check-links-periodic.yaml)
- [.github/workflows/check-links-pr.yaml](.github/workflows/check-links-pr.yaml)
- [.github/workflows/pylint.yaml](.github/workflows/pylint.yaml)
- [.github/workflows/pytest.yaml](.github/workflows/pytest.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)

</details>



This document describes the GitHub Actions workflows that implement continuous integration and continuous deployment for `mini-swe-agent`. The CI/CD pipeline includes automated testing, static analysis, documentation building, and package publishing.

---

## Overview

The CI/CD pipeline consists of several GitHub Actions workflows that automate quality assurance and deployment. All CI workflows (pytest, pylint, build-docs) exclude documentation-only changes to optimize CI usage and avoid unnecessary runs.

| Workflow | File | Purpose | Trigger |
|----------|------|---------|---------|
| **Pytest** | `.github/workflows/pytest.yaml` | Run tests with coverage reporting | Push/PR to main/v2.0 |
| **Pylint** | `.github/workflows/pylint.yaml` | Static analysis (errors only) | Push/PR to main |
| **Build Docs** | `.github/workflows/build-docs.yaml` | Build and deploy documentation | Push/PR to main/v1 |
| **Release** | `.github/workflows/release.yaml` | Publish to PyPI/Test PyPI | Release tag or manual |
| **Check Links PR** | `.github/workflows/check-links-pr.yaml` | Validate Markdown links in modified files | PR |
| **Check Links Periodic** | `.github/workflows/check-links-periodic.yaml` | Full validation of all Markdown links | Push to main/schedule/manual |

Sources: [.github/workflows/pytest.yaml:2-31](), [.github/workflows/pylint.yaml:1-29](), [.github/workflows/build-docs.yaml:1-13](), [.github/workflows/release.yaml:1-12](), [.github/workflows/check-links-pr.yaml:1-2](), [.github/workflows/check-links-periodic.yaml:1-11]()

---

## Workflow Execution Flow

The following diagram illustrates the relationship between GitHub triggers, internal CI/CD jobs, and external services.

```mermaid
graph TB
    subgraph "Triggers"
        PUSH_MAIN_V2["Push to main/v2.0"]
        PUSH_MAIN["Push to main"]
        PUSH_DOCS_BRANCH["Push to main/v1/build-docs-*"]
        PUSH_LINKS_BRANCH["Push to main/check-links*/fix-links*"]
        PR["Pull Request"]
        RELEASE_PUBLISHED["Release Published"]
        MANUAL_DISPATCH["Workflow Dispatch"]
        SCHEDULE["Scheduled (cron)"]
    end
    
    subgraph "CI Workflows (Parallel)"
        PYTEST_WF["pytest.yaml<br/>Test + Coverage"]
        PYLINT_WF["pylint.yaml<br/>Static Analysis"]
        BUILDDOCS_WF["build-docs.yaml<br/>MkDocs Build"]
        CHECK_LINKS_PR_WF["check-links-pr.yaml<br/>Modified Links Check"]
        CHECK_LINKS_PERIODIC_WF["check-links-periodic.yaml<br/>Full Links Check"]
    end
    
    subgraph "CD Workflows"
        RELEASE_BUILD_PUBLISH["release.yaml<br/>build-and-publish"]
        RELEASE_SMOKE_TEST["release.yaml<br/>smoke-test"]
    end
    
    subgraph "External Services"
        CODECOV["Codecov<br/>Coverage Reports"]
        GHPAGES["GitHub Pages<br/>Documentation"]
        TESTPYPI["Test PyPI"]
        PYPI["PyPI"]
    end
    
    PUSH_MAIN_V2 --> PYTEST_WF
    PUSH_MAIN --> PYLINT_WF
    PUSH_DOCS_BRANCH --> BUILDDOCS_WF
    PUSH_LINKS_BRANCH --> CHECK_LINKS_PERIODIC_WF
    
    PR --> PYTEST_WF
    PR --> PYLINT_WF
    PR --> BUILDDOCS_WF
    PR --> CHECK_LINKS_PR_WF
    
    RELEASE_PUBLISHED --> RELEASE_BUILD_PUBLISH
    MANUAL_DISPATCH --> RELEASE_BUILD_PUBLISH
    MANUAL_DISPATCH --> CHECK_LINKS_PERIODIC_WF
    SCHEDULE --> CHECK_LINKS_PERIODIC_WF
    
    PYTEST_WF --> CODECOV
    BUILDDOCS_WF --> GHPAGES
    RELEASE_BUILD_PUBLISH --> TESTPYPI
    RELEASE_BUILD_PUBLISH --> PYPI
    RELEASE_BUILD_PUBLISH --> RELEASE_SMOKE_TEST
    
    RELEASE_SMOKE_TEST -.validates.-> TESTPYPI
    RELEASE_SMOKE_TEST -.validates.-> PYPI
```

**Workflow Trigger and Execution Flow**

Sources: [.github/workflows/pytest.yaml:7-31](), [.github/workflows/build-docs.yaml:3-13](), [.github/workflows/release.yaml:3-12](), [.github/workflows/pylint.yaml:6-29](), [.github/workflows/check-links-pr.yaml:1-2](), [.github/workflows/check-links-periodic.yaml:3-11]()

---

## CI Workflows

### Pytest Workflow

The pytest workflow runs the complete test suite with coverage analysis and uploads results to Codecov. It is specifically configured to handle the system-level dependencies required for sandbox environments.

**System Dependencies Setup:**

```mermaid
graph LR
    APT["apt-get update"]
    PODMAN["Install podman"]
    BWRAP["Install bubblewrap<br/>+ setuid"]
    APPTAINER["Install apptainer<br/>v1.3.4"]
    SING_LINK["Symlink singularity"]
    UV["Install uv"]
    DEPS["uv pip install -e '.[full]'"]
    
    APT --> PODMAN
    APT --> BWRAP
    APT --> APPTAINER
    APPTAINER --> SING_LINK
    PODMAN --> UV
    BWRAP --> UV
    SING_LINK --> UV
    UV --> DEPS
```

**System Dependency Installation Steps**

1.  **podman** [.github/workflows/pytest.yaml:47-48](): Required for `DockerEnvironment`.
2.  **bubblewrap** [.github/workflows/pytest.yaml:49-52](): Required for `BubblewrapEnvironment`. The workflow ensures setuid permissions via `sudo chmod u+s $(which bwrap)`.
3.  **apptainer** [.github/workflows/pytest.yaml:53-60](): Required for `SingularityEnvironment`. It installs Apptainer v1.3.4 and creates a `singularity` symlink for compatibility.

**Environment Configuration:**
The workflow configures the agent using `mini-extra config set` to inject necessary API keys and set `MSWEA_CONFIGURED` to `true` [.github/workflows/pytest.yaml:67-73]().

**Test Execution:**
The workflow uses `uv` to install dependencies and `pytest-xdist` for parallel execution [.github/workflows/pytest.yaml:64-75]():
```bash
pytest -v --cov --cov-branch --cov-report=xml -n auto
```
Coverage reports are uploaded to Codecov using `codecov/codecov-action@v7` [.github/workflows/pytest.yaml:77-80](). The Codecov configuration in `.github/.codecov.yml` sets a project target of 50% coverage and marks patch coverage as informational [.github/.codecov.yml:2-12]().

Sources: [.github/workflows/pytest.yaml:45-80](), [.github/.codecov.yml:2-12]()

---

### Pylint Workflow

The pylint workflow performs static analysis, configured to fail only on critical errors to prevent blocking development on minor style warnings.

**Execution:**
```bash
pylint minisweagent/ --errors-only
```
[.github/workflows/pylint.yaml:49-53]()

The `--errors-only` flag ensures the workflow only fails on `E` (Error) and `F` (Fatal) level messages [.github/workflows/pylint.yaml:51-53]().

Sources: [.github/workflows/pylint.yaml:31-53]()

---

### Build Docs Workflow

The build-docs workflow manages the documentation site using `mkdocs` and `mike` for versioning. It includes a caching step for `mkdocs-material` to speed up builds [.github/workflows/build-docs.yaml:36-41]().

**Deployment Logic:**
-   **main branch:** Deploys to `v2` and `latest` aliases [.github/workflows/build-docs.yaml:46-48]().
-   **v1 branch:** Deploys to `v1` alias [.github/workflows/build-docs.yaml:49-51]().
-   **Strict Build:** Always runs `mkdocs build --strict` to catch broken links or configuration errors [.github/workflows/build-docs.yaml:52-55]().

Sources: [.github/workflows/build-docs.yaml:36-55]()

---

## Release Process

The release process is a two-stage pipeline: **build-and-publish** followed by **smoke-test**.

### 1. Build and Publish
The workflow validates that the package version in `src/minisweagent/__init__.py` matches the GitHub release tag before proceeding [.github/workflows/release.yaml:28-50]().

**Version Validation Logic:**
```bash
PACKAGE_VERSION=$(grep -oP '^__version__\s*=\s*"\K[^"]+' src/minisweagent/__init__.py)
TAG_VERSION="${TAG_NAME#v}"
```
[.github/workflows/release.yaml:32-36]()

The package is built using the `build` module and verified with `twine check` [.github/workflows/release.yaml:58-62]().
Depending on the `test_pypi` input, the package is uploaded to Test PyPI or the official PyPI using `pypa/gh-action-pypi-publish@release/v1` [.github/workflows/release.yaml:64-77]().

### 2. Smoke Test Job
The `smoke-test` job runs after publication to ensure the package is installable and the CLI entry points work correctly. It waits 60 seconds for PyPI propagation [.github/workflows/release.yaml:94-97]().

**Tested Installation Methods:**
-   **pipx run:** Validates ephemeral execution from Test PyPI or PyPI [.github/workflows/release.yaml:99-105]().
-   **uvx:** Validates `uv`-based execution from Test PyPI or PyPI [.github/workflows/release.yaml:107-113]().
-   **pip install:** Validates standard installation and checks `mini`, `mini-extra`, and `mini-e` commands from Test PyPI or PyPI [.github/workflows/release.yaml:115-129]().

Sources: [.github/workflows/release.yaml:28-129]()

---

## Link Checking

The repository maintains link integrity through two workflows:
1.  **PR Check (`check-links-pr.yaml`):** Validates only modified files in pull requests [.github/workflows/check-links-pr.yaml:1-13](). This workflow uses `tcort/github-action-markdown-link-check@v1` with `check-modified-files-only: 'yes'` [.github/workflows/check-links-pr.yaml:11]().
2.  **Periodic Check (`check-links-periodic.yaml`):** A full scan of all Markdown files running twice daily via cron, on pushes to `main`, and via manual `workflow_dispatch` [.github/workflows/check-links-periodic.yaml:1-11](). This workflow uses `tcort/github-action-markdown-link-check@v1` without the `check-modified-files-only` option, ensuring a comprehensive check [.github/workflows/check-links-periodic.yaml:18-21](). Both workflows use a shared configuration file `.github/mlc_config.json` [.github/workflows/check-links-pr.yaml:13](), [.github/workflows/check-links-periodic.yaml:21]().

Sources: [.github/workflows/check-links-pr.yaml:1-13](), [.github/workflows/check-links-periodic.yaml:1-21]()

---

## Summary of Secrets

| Secret Name | Usage |
|-------------|-------|
| `GITHUB_TOKEN` | Auth for GitHub API and Actions [.github/workflows/pytest.yaml:5]() |
| `CODECOV_TOKEN` | Auth for uploading coverage reports [.github/workflows/pytest.yaml:79]() |
| `OPENAI_API_KEY` | Model auth for integration tests [.github/workflows/pytest.yaml:70]() |
| `OPENROUTER_API_KEY` | Model auth for OpenRouter integration tests [.github/workflows/pytest.yaml:71]() |
| `REQUESTY_API_KEY` | Model auth for Requesty integration tests [.github/workflows/pytest.yaml:73]() |
| `TEST_PYPI_API_TOKEN` | Auth for Test PyPI uploads [.github/workflows/release.yaml:68]() |
| `PYPI_API_TOKEN` | Auth for production PyPI uploads [.github/workflows/release.yaml:76]() |

Sources: [.github/workflows/pytest.yaml:5-79](), [.github/workflows/release.yaml:68-76]()

---

# Page: Code Quality

# Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [tests/run/test_extra_config.py](tests/run/test_extra_config.py)

</details>



This page documents the code quality tools, testing infrastructure, and coding standards enforced in the `mini-swe-agent` repository. The project uses automated tooling to maintain a minimalist, high-quality codebase with consistent style and strict error checking.

## Overview

Mini-swe-agent enforces code quality through four primary mechanisms:

1.  **Ruff**: A high-performance Python linter and formatter that replaces multiple tools like `flake8`, `isort`, and `black`.
2.  **Pylint**: Used specifically for deep static analysis and catching logical errors in CI.
3.  **Pre-commit hooks**: Automated checks that run before each git commit to ensure no "dirty" code enters the repository.
4.  **GitHub Actions**: CI pipelines that execute the full test suite (`pytest`), linting, and documentation builds on every push and pull request.

The project follows a "minimalist code" philosophy, rewarding concise implementations and strictly enforcing modern Python 3.10+ idioms.

Sources: [.pre-commit-config.yaml:1-37](), [.github/copilot-instructions.md:10-12]()

## Code Quality Tool Chain

The following diagram illustrates the flow from local development to remote CI verification, associating the natural language "Quality Check" steps with the specific code entities and configurations that drive them.

```mermaid
graph TB
    subgraph "Local Development Space"
        DEV_CODE["Developer Code"]
        STYLE_MDC[".github/copilot-instructions.md (Style Guide)"]
        PRE_COMMIT_CONFIG[".pre-commit-config.yaml"]
    end

    subgraph "Git Hook Execution (Natural Language Space)"
        HOOK_TRIGGER["'git commit' Trigger"]
        LINT_STEP["Linting & Formatting"]
        SPELL_STEP["Spell Checking"]
    end

    subgraph "Code Entity Space (Tools)"
        RUFF_BIN["ruff --fix"]
        TYPOS_BIN["typos"]
        PRETTIER_BIN["prettier"]
    end

    subgraph "CI Verification (Natural Language Space)"
        CI_TESTS["Automated Testing"]
        CI_LINT["Deep Static Analysis"]
    end

    subgraph "CI Implementation (Code Entities)"
        PYTEST_EXEC["pytest (test_extra_config.py, etc.)"]
        PYLINT_EXEC["pylint --errors-only"]
    end

    DEV_CODE --> HOOK_TRIGGER
    STYLE_MDC -.-> DEV_CODE
    PRE_COMMIT_CONFIG --> HOOK_TRIGGER
    
    HOOK_TRIGGER --> LINT_STEP
    HOOK_TRIGGER --> SPELL_STEP
    
    LINT_STEP --> RUFF_BIN
    SPELL_STEP --> TYPOS_BIN
    
    RUFF_BIN --> CI_TESTS
    TYPOS_BIN --> CI_TESTS
    
    CI_TESTS --> PYTEST_EXEC
    CI_LINT --> PYLINT_EXEC
```

**Code Quality Flow: Development to CI**

Sources: [.pre-commit-config.yaml:4-37](), [.github/copilot-instructions.md:1-36](), [tests/run/test_extra_config.py:1-12]()

## Pre-commit Hooks

The project uses `pre-commit` to manage git hooks. These are defined in `.pre-commit-config.yaml` and ensure that every commit meets basic quality standards before it is even pushed to the server.

### Hook Categories

| Hook ID | Repository | Purpose |
| :--- | :--- | :--- |
| `check-added-large-files` | `pre-commit-hooks` | Prevents bloating the repo with large binaries. [.pre-commit-config.yaml:8-8]() |
| `detect-private-key` | `pre-commit-hooks` | Security check to prevent accidental credential leaks. [.pre-commit-config.yaml:13-13]() |
| `typos` | `crate-ci/typos` | Spell checker for code, docs, and configs. [.pre-commit-config.yaml:20-20]() |
| `ruff` | `astral-sh/ruff-pre-commit` | Runs the linter with the `--fix` argument. [.pre-commit-config.yaml:28-29]() |
| `ruff-format` | `astral-sh/ruff-pre-commit` | Enforces consistent code formatting. [.pre-commit-config.yaml:31-31]() |
| `prettier` | `mirrors-prettier` | Formats non-python assets like JS or CSS. [.pre-commit-config.yaml:36-37]()

The `typos` hook specifically targets `.py`, `.md`, `.rst`, `.yaml`, and `.toml` files, while excluding `pyproject.toml` to avoid false positives on dependency names. [.pre-commit-config.yaml:17-23]()

Sources: [.pre-commit-config.yaml:1-37]()

## Linting and Static Analysis

### Ruff Configuration
Ruff is the primary engine for style enforcement. It is configured to run in the pre-commit pipeline and enforces:
*   **Import Sorting**: Integrated linting.
*   **Code Formatting**: Replaces standalone formatters via `ruff-format`. [.pre-commit-config.yaml:31-31]()
*   **Automatic Fixes**: Enabled via `args: ["--fix"]` in the pre-commit configuration. [.pre-commit-config.yaml:29-29]()

### Pylint and CI
While Ruff handles style and common errors, `pylint` is used in CI to catch deeper logical issues. The `pylint.yaml` workflow runs `pylint` on the `minisweagent/` directory but is configured to fail only on real errors (Error and Fatal levels) using the `--errors-only` flag.

Sources: [.pre-commit-config.yaml:24-32]()

## Coding Standards and Style Guide

The project maintains a strict style guide in `.github/copilot-instructions.md` to ensure the codebase remains "simplest, smallest, and most readable".

### Core Style Principles
*   **Minimalism**: "This repository rewards minimal code. Try to be as concise as possible." [.github/copilot-instructions.md:12-12]()
*   **Modern Python**: Target Python 3.10+. Use `pathlib` instead of `os.path` and `Path.read_text()` over `with ...open()` constructs. [.github/copilot-instructions.md:3-5]()
*   **Type Annotations**: Mandatory use of type annotations. Use built-in generics like `list` instead of `List`. [.github/copilot-instructions.md:2-2]()
*   **Configuration**: Use `dataclass` for keeping track of config. [.github/copilot-instructions.md:8-8]()
*   **Exception Handling**: Do not catch exceptions unless explicitly told to. Exceptions are a good way to show problems to a user. [.github/copilot-instructions.md:9-11]()

### Test Style Requirements
The testing philosophy is documented to ensure contributors follow `pytest` best practices:
*   **No Trivial Tests**: Every test should test for at least one, preferably multiple points of failure. [.github/copilot-instructions.md:21-21]()
*   **No Unnecessary Mocking**: "Do not mock/patch anything that you're not explicitly asked to do." [.github/copilot-instructions.md:20-20]()
*   **Concise Assertions**: Avoid splitting code into multiple lines for assertions; use `assert func() == b`. [.github/copilot-instructions.md:22-22]()
*   **Parametrization**: The first argument to `pytest.mark.parametrize` must be a tuple, and the second must be a list. [.github/copilot-instructions.md:23-23]()

Sources: [.github/copilot-instructions.md:1-36]()

## Testing Infrastructure

The project uses `pytest` for its test suite, integrated with `pytest-xdist` for parallel execution and `pytest-cov` for coverage reporting in CI.

### Example: Configuration Testing
The `tests/run/test_extra_config.py` file demonstrates how the `mini-extra config` commands are tested using `pytest` fixtures and mocking of user prompts and file systems. For instance, `TestConfigSetup` tests the `setup()` function by patching `global_config_file` and `prompt` to simulate user input and verify `.env` file creation and content [tests/run/test_extra_config.py:14-36](). Similarly, `TestConfigSet` verifies the `set()` function's behavior, including prompting for missing key-value pairs [tests/run/test_extra_config.py:117-165]().

```mermaid
graph LR
    subgraph "Test Suite (tests/run/)"
        TEST_CFG["test_extra_config.py"]
        TEST_CFG_SETUP["TestConfigSetup"]
        TEST_CFG_SET["TestConfigSet"]
    end

    subgraph "System Under Test (src/minisweagent/run/utilities/)"
        CFG_UTIL["config.py"]
    end

    subgraph "Code Entities (Functions)"
        SETUP_FN["setup()"]
        SET_FN["set()"]
        PROMPT_FN["prompt()"]
        GLOBAL_CONFIG_FILE["global_config_file"]
    end

    TEST_CFG -- "contains" --> TEST_CFG_SETUP
    TEST_CFG -- "contains" --> TEST_CFG_SET
    TEST_CFG_SETUP -- "tests" --> SETUP_FN
    TEST_CFG_SET -- "tests" --> SET_FN
    SETUP_FN -- "defined in" --> CFG_UTIL
    SET_FN -- "defined in" --> CFG_UTIL
    TEST_CFG_SETUP -- "patches" --> PROMPT_FN
    TEST_CFG_SETUP -- "patches" --> GLOBAL_CONFIG_FILE
    TEST_CFG_SET -- "patches" --> PROMPT_FN
    TEST_CFG_SET -- "patches" --> GLOBAL_CONFIG_FILE
```

**Testing the Configuration Utility**

Sources: [tests/run/test_extra_config.py:6-12](), [tests/run/test_extra_config.py:17-36](), [tests/run/test_extra_config.py:117-165]()

### Continuous Integration (CI) Pipelines
The project's quality is verified through several GitHub Actions workflows:
*   **Pytest**: Runs the full suite on Ubuntu, installing dependencies like `podman`, `bubblewrap`, and `apptainer` to test environment implementations.
*   **Pylint**: Performs static analysis.
*   **Build-Docs**: Ensures documentation can be built strictly without errors using `mkdocs build --strict`.
*   **Release Smoke Tests**: On release, the CI installs the package from PyPI/TestPyPI and runs `--help` commands to verify the CLI entry points (`mini`, `mini-extra`, `mini-e`).
*   **Version Verification**: During the release process, the CI checks that the `__version__` in `src/minisweagent/__init__.py` matches the git release tag.

## Issue and Pull Request Templates

To streamline contributions and maintain clear communication, `mini-swe-agent` utilizes GitHub issue and pull request templates.

### Issue Templates
The repository provides specific templates for different types of issues:
*   **Bug Report**: Located at `.github/ISSUE_TEMPLATE/bug.yml`, this template prompts users for a clear description of the bug, reproduction steps, and relevant output, including error messages and operating system details. It also suggests including the full trajectory of a `mini` run to aid in debugging [.github/ISSUE_TEMPLATE/bug.yml:1-19]().
*   **Question**: The `.github/ISSUE_TEMPLATE/question.yml` template is for general inquiries that are not bug reports, encouraging detailed descriptions [.github/ISSUE_TEMPLATE/question.yml:1-11]().
*   **Config**: The `.github/ISSUE_TEMPLATE/config.yml` file defines contact links, such as a Slack channel for open-ended discussions not suitable for GitHub issues [.github/ISSUE_TEMPLATE/config.yml:1-4]().

### Pull Request Template
The `.github/PULL_REQUEST_TEMPLATE.md` provides a basic template for pull requests, reminding contributors to reference any issues fixed by the PR [.github/PULL_REQUEST_TEMPLATE.md:1-7]().

```mermaid
graph TD
    subgraph "GitHub Repository"
        GH_REPO["mini-swe-agent"]
    end

    subgraph "Issue Templates"
        BUG_YML[".github/ISSUE_TEMPLATE/bug.yml"]
        QUESTION_YML[".github/ISSUE_TEMPLATE/question.yml"]
        CONFIG_YML[".github/ISSUE_TEMPLATE/config.yml"]
    end

    subgraph "Pull Request Template"
        PR_MD[".github/PULL_REQUEST_TEMPLATE.md"]
    end

    GH_REPO --> BUG_YML
    GH_REPO --> QUESTION_YML
    GH_REPO --> CONFIG_YML
    GH_REPO --> PR_MD

    BUG_YML -- "Guides users to report" --> "Bug Description"
    BUG_YML -- "Suggests including" --> "Trajectory File"
    QUESTION_YML -- "Guides users to ask" --> "Detailed Questions"
    CONFIG_YML -- "Provides" --> "Contact Links (e.g., Slack)"
    PR_MD -- "Reminds contributors to" --> "Reference Issues"
```

**GitHub Templates for Contributions**

Sources: [.github/ISSUE_TEMPLATE/bug.yml:1-23](), [.github/ISSUE_TEMPLATE/question.yml:1-11](), [.github/ISSUE_TEMPLATE/config.yml:1-4](), [.github/PULL_REQUEST_TEMPLATE.md:1-7]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/faq.md](docs/faq.md)
- [docs/index.md](docs/index.md)
- [src/minisweagent/__init__.py](src/minisweagent/__init__.py)
- [src/minisweagent/exceptions.py](src/minisweagent/exceptions.py)
- [src/minisweagent/models/test_models.py](src/minisweagent/models/test_models.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout `mini-swe-agent`.

## Core Concepts

### Linear History
A design philosophy where every interaction (thought, action, and observation) is strictly appended to a single list of messages. Unlike agents that use complex branching or hidden tool states, `mini-swe-agent` ensures that the trajectory saved is exactly what the model saw during execution [src/minisweagent/agents/default.py:42-42](), [src/minisweagent/agents/default.py:69-72](). Every step of the agent just appends to the messages, making it ideal for debugging and fine-tuning [README.md:45-47](), [README.md:77-78]().
Sources: [README.md:45-47](), [README.md:77-78](), [src/minisweagent/agents/default.py:42-42](), [src/minisweagent/agents/default.py:69-72]()

### Stateless Execution
The practice of running each shell command in a fresh process or independent `exec` call rather than maintaining a persistent interactive shell session. This improves stability by preventing environmental "poisoning" from previous commands [README.md:48-50](). In `mini`, every action is executed as a `subprocess.run` or equivalent call, meaning the agent cannot change directories or export persistent environment variables without prefixing them to the command [docs/faq.md:115-117]().
Sources: [README.md:48-50](), [docs/faq.md:115-117]()

### Trajectory
A JSON-serialized record of an agent's run. It includes the full message history, model metadata, environment configuration, and the final submission. The `serialize` method in `DefaultAgent` gathers this data into a format compatible with the trajectory inspector [src/minisweagent/agents/default.py:159-172]().
Sources: [src/minisweagent/agents/default.py:159-172]()

## System Components

### Agent
The orchestrator of the loop. It manages the message history, calls the `Model`, and passes actions to the `Environment` [src/minisweagent/__init__.py:73-81]().
*   **DefaultAgent**: The standard implementation of the run loop [src/minisweagent/agents/default.py:38-38]().
*   **InteractiveAgent**: A subclass that allows for human-in-the-loop confirmation and manual intervention.
Sources: [src/minisweagent/__init__.py:73-81](), [src/minisweagent/agents/default.py:38-38]()

### Model
A wrapper around an LLM provider (e.g., LiteLLM, OpenRouter, Portkey). Its primary job is to take a list of messages and return a structured response containing "actions" [src/minisweagent/__init__.py:43-59]().
*   **Action Parsing**: The process of extracting bash commands from the model's response. `LitellmModel` uses `parse_toolcall_actions` to extract these from API tool calls [src/minisweagent/models/litellm_model.py:128-135]().
Sources: [src/minisweagent/__init__.py:43-59](), [src/minisweagent/models/litellm_model.py:128-135]()

### Environment
The execution layer where bash commands are actually run [src/minisweagent/__init__.py:61-71]().
*   **LocalEnvironment**: Runs commands directly on the host machine using `subprocess.run` [src/minisweagent/agents/default.py:144-144]().
*   **DockerEnvironment**: Runs commands inside a container using `docker exec` [README.md:29-29]().
*   **SingularityEnvironment**: Uses Singularity/Apptainer to create a writable sandbox for command execution [README.md:29-29]().
*   **ContreeEnvironment**: A specialized environment for isolated execution using the Contree SDK [src/minisweagent/environments/extra/contree.py:13-13]().
Sources: [README.md:29-29](), [src/minisweagent/__init__.py:61-71](), [src/minisweagent/agents/default.py:144-144](), [src/minisweagent/environments/extra/contree.py:13-13]()

### Component Relationship Diagram
This diagram shows how the abstract Protocols map to concrete implementations and how data flows between them.

"Natural Language Space to Code Entity Space: Components"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Task Description"]
        Action["Bash Command"]
        Obs["Command Output"]
    end

    subgraph "Code Entity Space"
        Agent["DefaultAgent (minisweagent/agents/default.py)"]
        Model["LitellmModel (minisweagent/models/litellm_model.py)"]
        Env["LocalEnvironment (minisweagent/environments/local.py)"]
        
        Agent -- "query(messages)" --> Model
        Model -- "message{extra:{actions}}" --> Agent
        Agent -- "execute_actions(message)" --> Agent
        Agent -- "env.execute(action)" --> Env
        Env -- "output{returncode, output}" --> Agent
    end

    Task --> Agent
    Action -.-> Env
    Env -.-> Obs
    Obs -.-> Agent
```
Sources: [src/minisweagent/agents/default.py:126-157](), [src/minisweagent/__init__.py:39-82](), [src/minisweagent/models/litellm_model.py:81-106]()

## Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BASH_TOOL** | The JSON schema defining the `execute_bash` tool provided to LLMs. | [src/minisweagent/models/utils/actions_toolcall.py:15-15]() |
| **Submission** | The final output generated by the agent, triggered by the magic string `COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT`. | [src/minisweagent/exceptions.py:16-16]() |
| **YOLO Mode** | Running the agent without requiring human confirmation for actions (common in CLI usage). | [src/minisweagent/run/benchmarks/swebench_single.py:52-52]() |
| **Extra Field** | A metadata dictionary attached to messages to store non-standard info like cost, timestamps, and raw API responses. | [src/minisweagent/models/litellm_model.py:100-105]() |
| **Global Stats** | A global tracker (`GLOBAL_MODEL_STATS`) for cumulative model costs across all instances in a run. | [src/minisweagent/models/test_models.py:7-7]() |
| **MSWEA_*** | Prefix for environment variables used to configure the agent (e.g., `MSWEA_COST_TRACKING`). | [src/minisweagent/__init__.py:26-26]() |
Sources: [src/minisweagent/__init__.py:26-26](), [src/minisweagent/exceptions.py:16-16](), [src/minisweagent/models/litellm_model.py:100-105](), [src/minisweagent/models/test_models.py:7-7](), [src/minisweagent/models/utils/actions_toolcall.py:15-15](), [src/minisweagent/run/benchmarks/swebench_single.py:52-52]()

## Execution Flow

The agent operates in a "Query-Execute-Observe" loop. The transition between these states is managed by specific exceptions.

"Natural Language Space to Code Entity Space: Execution Flow"
```mermaid
stateDiagram-v2
    [*] --> QueryModel: DefaultAgent.step()
    QueryModel --> ParseActions: DefaultAgent.query() -> Model.query()
    ParseActions --> Execute: DefaultAgent.execute_actions()
    
    state Execute {
        [*] --> Subprocess: Environment.execute()
        Subprocess --> Observation: returns output dict
    }
    
    Observation --> FormatObs: Model.format_observation_messages()
    FormatObs --> CheckInterrupt: Agent.run() loop catches exceptions
    
    CheckInterrupt --> QueryModel: Loop continues
    CheckInterrupt --> Submitted: raise Submitted(...)
    CheckInterrupt --> LimitsExceeded: raise LimitsExceeded(...)
    CheckInterrupt --> FormatError: raise FormatError(...)
    
    Submitted --> [*]: DefaultAgent.run() returns info
    LimitsExceeded --> [*]: DefaultAgent.run() returns info
    FormatError --> QueryModel: Retries if under max_consecutive_format_errors
```
Sources: [src/minisweagent/agents/default.py:88-124](), [src/minisweagent/agents/default.py:126-157](), [src/minisweagent/exceptions.py:1-26]()

## Benchmark Terms

*   **SWE-bench**: A benchmark for evaluating software engineering agents on real GitHub issues [README.md:19-19]().
*   **ProgramBench**: A challenging reverse-engineering benchmark for AI agents [README.md:9-9]().
*   **Instance ID**: A unique identifier for a specific issue in a benchmark (e.g., `swe-agent__test-repo-1`) [tests/run/test_swebench.py:61-61]().
*   **Preds File**: `preds.json`, a file containing the model-generated patches or submissions for a batch of benchmark instances [tests/run/test_swebench.py:70-73]().
*   **Trajectory File**: `*.traj.json`, a detailed log of an agent's steps for a specific task, containing messages and metadata [src/minisweagent/agents/default.py:159-172]().
*   **Subset**: A specific version or filter of a benchmark (e.g., `_test` subset of SWE-bench) [tests/run/test_swebench.py:46-46]().
Sources: [README.md:19-19](), [README.md:9-9](), [src/minisweagent/agents/default.py:159-172](), [tests/run/test_swebench.py:46-46](), [tests/run/test_swebench.py:61-61](), [tests/run/test_swebench.py:70-73]()