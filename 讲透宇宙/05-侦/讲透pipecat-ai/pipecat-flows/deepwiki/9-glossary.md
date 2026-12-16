<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-flows · page 9 Glossary · fetched 2026-11-25 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/pipecat_flows/__init__.py](src/pipecat_flows/__init__.py)
- [src/pipecat_flows/actions.py](src/pipecat_flows/actions.py)
- [src/pipecat_flows/adapters.py](src/pipecat_flows/adapters.py)
- [src/pipecat_flows/manager.py](src/pipecat_flows/manager.py)
- [src/pipecat_flows/types.py](src/pipecat_flows/types.py)
- [tests/test_flows_direct_functions.py](tests/test_flows_direct_functions.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within Pipecat Flows. It serves as a technical reference for onboarding engineers to understand the internal mechanics and data structures of the framework.

## Core Concepts

### FlowManager
The central orchestrator of the conversation. It manages state, transitions between nodes, function registration, and coordinates with LLM adapters and action managers [src/pipecat_flows/manager.py:77-86](). It coordinates LLM context management, state transitions, and action execution [src/pipecat_flows/manager.py:18-25]().

### NodeConfig
A configuration object defining the bot's behavior at a specific state in the conversation [src/pipecat_flows/types.py:270-293]().
*   `role_message`: A string defining the bot's persona/instructions for this node. Preferred over the deprecated `role_messages` list [src/pipecat_flows/types.py:277-280]().
*   `task_messages`: A list of messages (now using the `developer` role as of v1.0.0) providing specific task instructions [src/pipecat_flows/types.py:283-284]().
*   `functions`: A list of tools available to the LLM at this node [src/pipecat_flows/types.py:286-287]().
*   `pre_actions` / `post_actions`: Lists of `ActionConfig` to execute before or after the node becomes active [src/pipecat_flows/types.py:288-289]().

### Context Strategy
Determines how the conversation history is managed during a node transition [src/pipecat_flows/types.py:212-231]().
*   `APPEND`: Appends new messages to existing context (default) [src/pipecat_flows/types.py:216-216]().
*   `RESET`: Clears history, starting fresh with the new node's messages [src/pipecat_flows/types.py:217-217]().
*   `RESET_WITH_SUMMARY`: (Deprecated in v1.0.0) Clears history but injects an LLM-generated summary. Users should now use Pipecat's native context summarization [src/pipecat_flows/types.py:218-223]().

**Sources:** [src/pipecat_flows/manager.py:77-128](), [src/pipecat_flows/types.py:212-293](), [CHANGELOG.md:89-94]()

---

## Function Systems

### FlowsFunctionSchema
A unified schema used to define tools. It extends standard Pipecat `FunctionSchema` with flow-specific logic like `handler`, `cancel_on_interruption`, and `timeout_secs` [src/pipecat_flows/types.py:241-267]().

### Direct Functions
Functions where the schema (parameters, descriptions) is automatically extracted from the Python function signature and docstrings [src/pipecat_flows/types.py:138-162](). This is implemented via the `FlowsDirectFunctionWrapper` which uses `docstring_parser` and inspection to generate tool schemas [src/pipecat_flows/types.py:304-307]().

### Consolidated Functions
The modern pattern (v1.1.0+) where a handler returns a `ConsolidatedFunctionResult`, which is a tuple of `(Any, NodeConfig | None)` [src/pipecat_flows/types.py:81-92](). The first element is the result sent to the LLM, and the second is the next node configuration for the transition.

### Global Functions
Functions registered during `FlowManager` initialization via the `global_functions` parameter. These are available across all nodes without being explicitly redefined in every `NodeConfig` [src/pipecat_flows/manager.py:107-110]().

**Sources:** [src/pipecat_flows/types.py:81-162](), [src/pipecat_flows/types.py:241-267](), [src/pipecat_flows/manager.py:96-111](), [CHANGELOG.md:10-23]()

---

## Technical Architecture Diagrams

### Interaction: Natural Language Space to Code Entity Space
This diagram shows how high-level conversation concepts map to specific classes and files in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ConversationState"]
        B["BotPersonality"]
        C["ToolCapability"]
        D["SideEffect"]
    end

    subgraph "CodeEntitySpace"
        A1["NodeConfig"]
        A2["FlowManager._current_node"]
        B1["NodeConfig.role_message"]
        C1["FlowsFunctionSchema"]
        C2["FlowsDirectFunctionWrapper"]
        D1["ActionManager"]
        D2["TTSSpeakFrame"]
    end

    A --- A1
    A --- A2
    B --- B1
    C --- C1
    C --- C2
    D --- D1
    D --- D2

    style A1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
```
**Sources:** [src/pipecat_flows/types.py:270-293](), [src/pipecat_flows/manager.py:127-127](), [src/pipecat_flows/actions.py:69-86]()

### Data Flow: Function Execution and Transition
The flow of data from an LLM's function call through the `FlowManager` and `ActionManager` to a state transition.

```mermaid
sequenceDiagram
    participant LLM as "LLMService"
    participant FM as "FlowManager"
    participant AM as "ActionManager"
    participant Adapter as "LLMAdapter"

    LLM->>FM: FunctionCallParams
    FM->>FM: _handle_function_call()
    FM->>AM: execute_actions(pre_actions)
    AM->>AM: _handle_tts_action()
    FM->>FM: Execute FlowFunctionHandler
    FM-->>FM: ConsolidatedFunctionResult (result, next_node)
    FM->>FM: set_node_from_config(next_node)
    FM->>AM: execute_actions(post_actions)
    FM->>Adapter: format_functions(new_node_functions)
    Adapter-->>FM: ToolsSchema
    FM->>LLM: LLMSetToolsFrame
```
**Sources:** [src/pipecat_flows/manager.py:441-480](), [src/pipecat_flows/actions.py:144-155](), [src/pipecat_flows/adapters.py:41-77]()

---

## Action System Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ActionConfig** | A `TypedDict` defining an action's type, handler, and parameters (like TTS text). | [src/pipecat_flows/types.py:195-210]() |
| **ActionManager** | Internal class that registers handlers for actions like `tts_say`, `end_conversation`, and `function`. | [src/pipecat_flows/actions.py:69-86]() |
| **Deferred Post-Action** | Actions that wait for the `BotStoppedSpeakingFrame` before executing, ensuring the bot finishes its turn. | [src/pipecat_flows/actions.py:100-100]() |
| **Wait Logic** | Mechanism to ensure certain actions (like TTS) reach downstream before proceeding with subsequent actions. | [src/pipecat_flows/actions.py:174-176]() |
| **FunctionActionFrame** | A `ControlFrame` used to execute custom logic within the pipeline flow. | [src/pipecat_flows/actions.py:50-60]() |

**Sources:** [src/pipecat_flows/actions.py:1-128](), [src/pipecat_flows/types.py:195-210]()

---

## LLM Adapters and Normalization

The framework uses an **Adapter Pattern** to normalize interactions with Pipecat's universal `LLMContext`.

*   **Normalization**: Converting `FlowsFunctionSchema` objects into standard Pipecat `ToolsSchema` for `LLMSetToolsFrame` [src/pipecat_flows/adapters.py:41-77]().
*   **Developer Messages**: As of v1.0.0, system instructions and summaries are formatted using the `"role": "developer"` to distinguish instructions from user speech [src/pipecat_flows/adapters.py:79-91]().
*   **Out-of-band Inference**: The `generate_summary` method performs a direct LLM call (outside the main pipeline flow) to generate conversation summaries [src/pipecat_flows/adapters.py:93-118]().

**Sources:** [src/pipecat_flows/adapters.py:33-123](), [CHANGELOG.md:72-76]()