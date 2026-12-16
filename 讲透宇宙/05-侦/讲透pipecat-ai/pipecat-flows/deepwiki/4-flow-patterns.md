<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-flows · page 4 Flow Patterns · fetched 2026-11-25 -->

# Flow Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/pipecat_flows/manager.py](src/pipecat_flows/manager.py)

</details>



This page describes the architectural patterns for structuring conversational flows in Pipecat Flows. It covers the modern dynamic flow approach, the consolidated function pattern, and global functions.

## Overview of Flow Patterns

The `pipecat-flows` framework uses a dynamic, code-centric model where conversation states are managed as `NodeConfig` objects. The primary distinction between patterns lies in how nodes are generated and how the system transitions between them.

```mermaid
graph TB
    subgraph "Code Entity Space"
        FM["FlowManager"]
        NC["NodeConfig"]
        FFS["FlowsFunctionSchema"]
        HNDLR["Function Handler"]
        GF["Global Functions"]
    end

    subgraph "Natural Language Space"
        ROLE["System Role"]
        TASK["Task Instructions"]
        USER["User Intent"]
    end

    USER -- "Triggers" --> FFS
    USER -- "Triggers" --> GF
    FFS -- "Executes" --> HNDLR
    HNDLR -- "Returns (result, next_node)" --> NC
    NC -- "Updates" --> FM
    NC -- "Defines" --> ROLE
    NC -- "Defines" --> TASK
```

**Sources:** [src/pipecat_flows/manager.py:77-111](), [src/pipecat_flows/types.py:165-195]()

## Dynamic Flows

Dynamic flows are the standard for building with Pipecat Flows. In this pattern, conversation paths are determined at runtime. Instead of pre-defining a map of all possible states, handlers programmatically generate the next `NodeConfig`.

*   **Runtime Flexibility:** Nodes are created on-the-fly, allowing the bot to adapt its instructions or available functions based on external API results or complex logic.
*   **Stateful Transitions:** Handlers receive the `FlowManager` instance, allowing them to inspect or modify `flow_manager.state` before deciding the next node.
*   **Recursive Structure:** A node can transition to a freshly generated version of itself (e.g., for multi-question loops).

For details, see [Dynamic Flows](#4.1).

**Sources:** [src/pipecat_flows/manager.py:135-163](), [src/pipecat_flows/manager.py:341-356]()

## Static Flows (Deprecated)

Static flows previously relied on a `FlowConfig` dictionary that mapped string identifiers to `NodeConfig` objects. 

> [!WARNING]
> This pattern was removed in version 1.0.0. Transitions must now be performed by returning `NodeConfig` objects directly in consolidated handlers or using `set_node_from_config()`.

**Sources:** [CHANGELOG.md:104-111]()

## Consolidated Functions

Modern Pipecat Flows use a consolidated function pattern where the function definition (`FlowsFunctionSchema`) and the logic (the handler) are tightly coupled. Version 1.1.0 widened the return types to align with Pipecat's universal `Any` result contract.

### Transition Mechanism
The standard return signature for a function handler is a tuple: `(result, next_node)`.
*   **`result`**: Data passed back to the LLM context (can be `Any` JSON-serializable value).
*   **`next_node`**: The `NodeConfig` the `FlowManager` should transition to immediately after the function completes.

```mermaid
graph LR
    subgraph "Consolidated Handler"
        H["async def handler(args: FlowArgs, flow_manager: FlowManager)"]
        LOGIC["Business Logic / API Call"]
        RET["return (Any, NodeConfig | None)"]
    end

    subgraph "FlowManager Execution"
        EXEC["FlowManager._handle_function_call"]
        TRANS["FlowManager.set_node_from_config"]
    end

    H --> LOGIC
    LOGIC --> RET
    RET -- "Returns to" --> EXEC
    EXEC -- "If next_node exists" --> TRANS
```

For details, see [Consolidated Functions](#4.3).

**Sources:** [src/pipecat_flows/manager.py:341-360](), [CHANGELOG.md:10-23](), [src/pipecat_flows/types.py:101-110]()

## Global Functions

Global functions are defined via the `global_functions` parameter during `FlowManager` initialization. These functions are available to the LLM regardless of which node the conversation is currently in.

*   **Universal Utilities:** Useful for "Help", "Cancel", "Start Over", or "Switch Language" commands that should always be accessible.
*   **Simplified Nodes:** Reduces boilerplate by removing the need to add common functions to every single `NodeConfig`.
*   **Persistence:** These functions are registered once during initialization and automatically included alongside node-specific functions.

For details, see [Global Functions](#4.4).

**Sources:** [src/pipecat_flows/manager.py:96-110](), [src/pipecat_flows/manager.py:123-123]()

## Pattern Comparison

| Feature | Dynamic Flows | Global Functions |
| :--- | :--- | :--- |
| **Scope** | Specific to a single `NodeConfig` | Available across all nodes |
| **Definition** | Part of `NodeConfig.functions` | Part of `FlowManager` init |
| **Transition Type** | Typically returns a new `NodeConfig` | Often returns `None` (stays in node) |
| **Ideal Use Case** | Task-specific data collection | Universal commands (e.g., "End Call") |

**Sources:** [src/pipecat_flows/manager.py:96-110](), [src/pipecat_flows/types.py:165-195]()

---

