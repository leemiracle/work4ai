<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobilerun · page 2 Core Architecture · fetched 2026-11-16 -->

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

