<!-- source: DeepWiki mcp.deepwiki.com · repo FilippoAiraldi/mpc-reinforcement-learning · page 7 Wrappers · fetched 2026-12-07 -->

# Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/core/callbacks.py](src/mpcrl/core/callbacks.py)
- [src/mpcrl/wrappers/agents/log.py](src/mpcrl/wrappers/agents/log.py)
- [src/mpcrl/wrappers/agents/record_updates.py](src/mpcrl/wrappers/agents/record_updates.py)
- [src/mpcrl/wrappers/agents/wrapper.py](src/mpcrl/wrappers/agents/wrapper.py)
- [tests/test_wrappers.py](tests/test_wrappers.py)

</details>



The wrapper system in mpcrl provides a modular way to extend and modify the behavior of agents and environments without modifying their core implementation. Wrappers implement the decorator pattern, allowing functionality like logging, evaluation, monitoring, and data recording to be added as composable layers around base agents and environments.

For detailed information about specific agent wrapper implementations, see [Agent Wrappers](#7.1). For environment wrapper implementations, see [Environment Wrappers](#7.2).

## Wrapper Architecture

The wrapper system is built around two main base classes that provide the fundamental wrapping infrastructure:

```mermaid
classDiagram
    class CallbackMixin {
        +_hooks: dict
        +_hook_callback(attachername, callbackname, func)
        +_run_hooks(method_name, *args)
        +_establish_callback_hooks()
    }
    
    class Wrapper {
        +agent: Agent
        +_hooked_callbacks: dict
        +unwrapped: Agent
        +is_wrapped(wrapper_type): bool
        +detach_wrapper(recursive): Agent
        +__getattr__(name): Any
    }
    
    class LearningWrapper {
        +agent: LearningAgent
        +unwrapped: LearningAgent
    }
    
    CallbackMixin <|-- Wrapper
    Wrapper <|-- LearningWrapper
    
    class Agent {
        +name: str
        +is_wrapped(): bool
    }
    
    class LearningAgent {
        +learnable_parameters: LearnableParametersDict
        +update()
    }
    
    Agent <|-- LearningAgent
    Wrapper --> Agent : wraps
    LearningWrapper --> LearningAgent : wraps
```

The `Wrapper` class serves as the base for all agent wrappers, providing core functionality like attribute delegation, wrapper detection, and callback hook management. The `LearningWrapper` class extends this specifically for learning agents that have additional capabilities like parameter updates.

**Sources:** [src/mpcrl/wrappers/agents/wrapper.py:10-131](), [src/mpcrl/core/callbacks.py:41-118]()

## Callback Hook System

Wrappers integrate deeply with the agent callback system to intercept and extend agent behavior at specific lifecycle points:

```mermaid
sequenceDiagram
    participant W as "Wrapper"
    participant A as "Agent" 
    participant CB as "Callback System"
    
    Note over W,CB: Wrapper Initialization
    W->>W: _establish_callback_hooks()
    W->>A: _hook_callback(attachername, callbackname, func)
    A->>CB: Store hook in _hooks[callbackname]
    
    Note over W,CB: During Agent Execution
    A->>CB: _run_hooks(method_name, *args)
    CB->>W: Execute hooked wrapper method
    W->>W: Process wrapper logic
    W->>A: Call original agent method (optional)
    
    Note over W,CB: Wrapper Detachment
    W->>A: detach_wrapper()
    A->>CB: Remove hooks from _hooks
    CB-->>W: Wrapper hooks removed
```

The callback system allows wrappers to:
- Hook into agent lifecycle events (`on_episode_start`, `on_update`, etc.)
- Execute custom logic before, during, or after agent methods
- Maintain state and data across agent operations
- Clean up resources when detached

**Sources:** [src/mpcrl/core/callbacks.py:80-118](), [src/mpcrl/wrappers/agents/wrapper.py:53-105]()

## Agent Wrapper Types

The library provides several built-in agent wrappers that address common needs:

```mermaid
graph TD
    Wrapper["Wrapper<br/>(Base Class)"]
    
    subgraph "Agent Wrappers"
        Log["Log<br/>Logging & Debugging"]
        RecordUpdates["RecordUpdates<br/>Parameter History"]
        Evaluate["Evaluate<br/>Periodic Evaluation"]
    end
    
    subgraph "Callback Categories"
        Mandatory["Mandatory Callbacks<br/>• on_mpc_failure<br/>• on_validation_start<br/>• on_training_end"]
        Optional["Optional Callbacks<br/>• on_episode_start<br/>• on_update<br/>• on_timestep_end"]
    end
    
    Wrapper --> Log
    Wrapper --> RecordUpdates  
    Wrapper --> Evaluate
    
    Log --> Mandatory
    Log --> Optional
    RecordUpdates --> Optional
    Evaluate --> Optional
```

Each wrapper type serves specific purposes:

| Wrapper | Purpose | Key Features |
|---------|---------|--------------|
| `Log` | Debugging and monitoring | Configurable logging levels, file output, callback frequency control |
| `RecordUpdates` | Parameter tracking | Records learnable parameter values after updates |
| `Evaluate` | Performance assessment | Periodic evaluation during training with statistical tracking |

**Sources:** [src/mpcrl/wrappers/agents/log.py:51-222](), [src/mpcrl/wrappers/agents/record_updates.py:9-49](), [tests/test_wrappers.py:327-407]()

## Environment Wrapper System

Environment wrappers extend Gymnasium environments to provide monitoring and data collection capabilities:

```mermaid
graph LR
    subgraph "Environment Wrapper Chain"
        BaseEnv["gymnasium.Env<br/>(Base Environment)"]
        MonitorEpisodes["MonitorEpisodes<br/>Episode Data Collection"]
        MonitorInfos["MonitorInfos<br/>Info Dict Recording"]
    end
    
    subgraph "Collected Data"
        EpisodeData["Episode Data<br/>• observations<br/>• actions<br/>• rewards<br/>• episode_lengths"]
        InfoData["Info Data<br/>• reset_infos<br/>• step_infos<br/>• finalized_infos"]
    end
    
    BaseEnv --> MonitorEpisodes
    MonitorEpisodes --> MonitorInfos
    MonitorEpisodes --> EpisodeData
    MonitorInfos --> InfoData
```

Environment wrappers operate by intercepting `reset()` and `step()` calls to collect data while maintaining full compatibility with the Gymnasium interface.

**Sources:** [tests/test_wrappers.py:409-472](), [src/mpcrl/wrappers/envs/monitor_infos.py:26]()

## Wrapper Composition and Management

Wrappers can be chained together to combine multiple functionalities. The wrapper system provides methods for managing these chains:

```mermaid
flowchart TD
    Agent["Base Agent"]
    W1["RecordUpdates Wrapper"]
    W2["Log Wrapper"] 
    W3["Evaluate Wrapper"]
    
    Agent --> W1
    W1 --> W2
    W2 --> W3
    
    subgraph "Wrapper Chain Management"
        IsWrapped["is_wrapped(wrapper_type)<br/>Check for specific wrapper"]
        Detach["detach_wrapper(recursive)<br/>Remove wrapper layers"]
        Unwrapped["unwrapped<br/>Access original agent"]
    end
    
    W3 --> IsWrapped
    W3 --> Detach  
    W3 --> Unwrapped
    
    Detach -->|recursive=True| Agent
    Detach -->|recursive=False| W2
    Unwrapped --> Agent
```

Key wrapper management operations:

- **`is_wrapped(wrapper_type)`**: Check if agent is wrapped by specific wrapper type
- **`detach_wrapper(recursive=False)`**: Remove outermost wrapper or all wrappers
- **`unwrapped`**: Direct access to the original unwrapped agent
- **Attribute delegation**: Automatic forwarding of agent attributes through wrapper chain

**Sources:** [src/mpcrl/wrappers/agents/wrapper.py:35-118](), [tests/test_wrappers.py:168-194]()

## Callback Hook Lifecycle

The wrapper system carefully manages callback hooks to prevent memory leaks and ensure proper cleanup:

```mermaid
stateDiagram-v2
    [*] --> WrapperInit
    
    WrapperInit --> HookEstablishment: _establish_callback_hooks()
    HookEstablishment --> HooksActive: Hooks registered in agent._hooks
    
    HooksActive --> CallbackExecution: Agent triggers callbacks
    CallbackExecution --> HooksActive: Wrapper methods executed
    
    HooksActive --> HookCleanup: detach_wrapper() called
    HookCleanup --> HooksRemoved: Hooks removed from agent._hooks
    HooksRemoved --> [*]
    
    HooksActive --> StateRestoration: __setstate__ (copy/pickle)
    StateRestoration --> HookEstablishment: Re-establish hooks for new instance
```

This lifecycle ensures that:
- Hooks are properly established when wrappers are created
- Callback execution maintains correct order and timing
- Resources are cleaned up when wrappers are detached
- State restoration works correctly for serialization/deserialization

**Sources:** [src/mpcrl/core/callbacks.py:60-78](), [src/mpcrl/wrappers/agents/wrapper.py:84-105]()

---

