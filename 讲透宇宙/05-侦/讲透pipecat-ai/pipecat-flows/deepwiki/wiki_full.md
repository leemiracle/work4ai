# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [env.example](env.example)
- [examples/README.md](examples/README.md)
- [pyproject.toml](pyproject.toml)
- [src/pipecat_flows/__init__.py](src/pipecat_flows/__init__.py)
- [tests/test_flows_direct_functions.py](tests/test_flows_direct_functions.py)
- [uv.lock](uv.lock)

</details>



Pipecat Flows is a conversation flow management framework built on top of [Pipecat](https://github.com/pipecat-ai/pipecat) that provides structured, state-driven conversations for AI applications. The framework orchestrates multi-turn conversations through a node-based state machine with automatic function registration, context management, and LLM provider abstraction.

## What is Pipecat Flows?

Pipecat Flows enables developers to build conversational AI applications with:

- **State machine architecture**: Conversations progress through `NodeConfig` objects that define states [src/pipecat_flows/types.py:357-403]().
- **Function orchestration**: Automatic LLM function registration and execution via `FlowsFunctionSchema` [src/pipecat_flows/types.py:243-297]() or `@flows_direct_function` decorators [src/pipecat_flows/types.py:406-425]().
- **Multi-provider support**: Unified interface across OpenAI, Anthropic, Google Gemini, and AWS Bedrock via an adapter pattern. Note that as of v1.0.0, provider-specific adapters were unified into a single `LLMAdapter` [CHANGELOG.md:112-114]().
- **Context strategies**: Three configurable approaches (`APPEND`, `RESET`, `RESET_WITH_SUMMARY`) for managing conversation history [src/pipecat_flows/types.py:221-240](). Note that `RESET_WITH_SUMMARY` is deprecated in favor of native Pipecat context summarization [CHANGELOG.md:89-94]().
- **Action system**: Pre-actions and post-actions for executing side effects like TTS speech or conversation termination [src/pipecat_flows/manager.py:330-362]().

The framework supports **Dynamic Flows**, where the conversation structure is determined at runtime by function handlers returning the next `NodeConfig` [src/pipecat_flows/manager.py:734-754](). Note that **Static Flows** (using `FlowConfig`) were removed in v1.0.0 [CHANGELOG.md:109-110]().

Sources: [README.md:7-13](), [pyproject.toml:6-8](), [src/pipecat_flows/__init__.py:6-15](), [CHANGELOG.md:109-114]()

## Core Architecture

**System Components and Relationships**

The following diagram illustrates how Pipecat Flows bridges high-level conversation logic with low-level Pipecat pipeline entities.

```mermaid
graph TB
    subgraph External["Pipecat Entities"]
        Pipecat["pipecat.pipeline.task.PipelineTask"]
        LLMs["OpenAILLMService<br/>AnthropicLLMService<br/>GoogleLLMService<br/>AWSBedrockLLMService"]
        Context["LLMContext<br/>LLMContextAggregatorPair"]
    end
    
    subgraph Core["Pipecat Flows Core (src/pipecat_flows/)"]
        FlowManager["FlowManager<br/>manager.py:83-1039<br/>★ Primary Orchestrator"]
        
        subgraph Support["Supporting Systems"]
            LLMAdapter["LLMAdapter<br/>Unified provider handling"]
            ActionMgr["ActionManager<br/>actions.py<br/>execute_actions()"]
            DirectFunc["FlowsDirectFunctionWrapper<br/>types.py:300-344<br/>Auto-metadata extraction"]
        end
        
        subgraph Config["Configuration Types"]
            NodeCfg["NodeConfig<br/>types.py:357-403<br/>role_message<br/>task_messages<br/>functions"]
            FuncSchema["FlowsFunctionSchema<br/>types.py:243-297<br/>handler<br/>cancel_on_interruption"]
            CtxStrat["ContextStrategyConfig<br/>types.py:221-240"]
        end
    end
    
    subgraph App["Application Layer"]
        Examples["examples/<br/>food_ordering.py<br/>patient_intake.py"]
    end
    
    FlowManager -->|"manages"| NodeCfg
    FlowManager -->|"delegates to"| ActionMgr
    FlowManager -->|"uses"| LLMAdapter
    FlowManager -->|"wraps"| DirectFunc
    
    NodeCfg -->|"contains"| FuncSchema
    NodeCfg -->|"configures"| CtxStrat
    
    LLMAdapter -->|"normalizes"| LLMs
    FlowManager -->|"drives"| Pipecat
    FlowManager -->|"updates"| Context
    
    Examples -->|"instantiate"| FlowManager
```

The `FlowManager` class [src/pipecat_flows/manager.py:83-1039]() is the central orchestrator. It coordinates:

- **State transitions**: Moving between `NodeConfig` objects via `_transition_to_node()` [src/pipecat_flows/manager.py:756-823]().
- **Function registration**: Via `_register_function()` [src/pipecat_flows/manager.py:648-691]() which registers tools with the LLM service.
- **Context management**: Through `_update_llm_context()` [src/pipecat_flows/manager.py:895-961]() applying selected `ContextStrategy`.
- **Action execution**: Executing `pre_actions` and `post_actions` via the `ActionManager` [src/pipecat_flows/manager.py:330-362]().
- **Provider abstraction**: Using a unified `LLMAdapter` to support multiple LLM backends [CHANGELOG.md:112-114]().

Sources: [src/pipecat_flows/manager.py:83-296](), [src/pipecat_flows/types.py:243-403](), [CHANGELOG.md:112-114]()

## Flow Management System

Pipecat Flows uses a node-based architecture where each `NodeConfig` represents a state in the conversation.

```mermaid
graph TD
    subgraph "Input Definitions"
        DF["@flows_direct_function<br/>(Decorated Python Func)"]
        FS["FlowsFunctionSchema<br/>(JSON-like Schema)"]
    end
    
    subgraph "FlowManager State"
        FM["FlowManager"]
        CN["current_node: NodeConfig"]
        ST["state: dict (Persistent)"]
    end
    
    subgraph "Node Configuration"
        NC["NodeConfig"]
        RM["role_message: str"]
        TM["task_messages: List"]
        FN["functions: List"]
        ACT["Actions (Pre/Post)"]
    end

    DF --> FN
    FS --> FN
    FM --> CN
    FM --> ST
    CN --> NC
    NC --> RM
    NC --> TM
    NC --> FN
    NC --> ACT
    
    FN -->|"Handler Returns"| Result["(result, next_node)"]
    Result -->|"Triggers"| Transition["_transition_to_node()"]
    Transition -->|"Updates"| CN
```

**Key Concepts:**
- **NodeConfig**: Defines what the bot says (`role_message`), what it should do (`task_messages`), and what it can handle (`functions`) at a specific point [src/pipecat_flows/types.py:357-403]().
- **Consolidated Functions**: Handlers return a tuple of `(result, next_node)`, combining the tool output and conversation navigation in one step [CHANGELOG.md:104-107]().
- **Global Functions**: Functions available at every node without per-node configuration, set during `FlowManager` initialization [src/pipecat_flows/manager.py:104-105]().

Sources: [src/pipecat_flows/manager.py:58-89](), [src/pipecat_flows/types.py:357-403](), [CHANGELOG.md:104-107]()

## LLM Provider Integration

The framework provides a unified interface across multiple LLM providers. As of version 1.0.0, provider-specific adapters were replaced by a single unified `LLMAdapter` that handles all providers via Pipecat's universal `LLMContext` [CHANGELOG.md:112-118]().

| Provider | Integration Support |
|----------|---------------|
| **OpenAI** | Full (Function calling, Developer role) |
| **Anthropic** | Full |
| **Google** | Full |
| **AWS Bedrock** | Full |

The framework supports **LLM Switching**, allowing runtime model changes (e.g., switching from OpenAI to Google Gemini mid-conversation) [examples/README.md:24-25]().

Sources: [CHANGELOG.md:112-118](), [examples/README.md:24-25]()

## Context Management Strategies

Managing the LLM's history is critical for long-running conversations. Pipecat Flows automates this via `ContextStrategyConfig` [src/pipecat_flows/types.py:221-240]():

- **`APPEND`**: Keeps all previous messages. Best for short, linear flows.
- **`RESET`**: Clears history and starts with only the current node's instructions. Best for context window management.
- **`RESET_WITH_SUMMARY`**: (Deprecated) Clears history but injects a summary. Users should now use Pipecat's native context summarization [CHANGELOG.md:89-94]().

Sources: [src/pipecat_flows/types.py:221-240](), [CHANGELOG.md:89-94]()

## Example Applications

The repository includes complete implementations for various use cases:

- **Patient Intake**: Multi-step data collection with validation [examples/README.md:17]().
- **Food Ordering**: Branching flow demonstrating node and edge functions [examples/README.md:15]().
- **Warm Transfer**: Handoff logic between AI and human agents (DailyTransport only) [examples/README.md:28]().
- **Insurance Quote**: System demonstrating data collection and complex state [examples/README.md:18]().

Sources: [examples/README.md:13-28]()

## Getting Started

To begin building with Pipecat Flows:

1. **Install**: `uv add pipecat-ai-flows` [README.md:35]().
2. **Setup Pipeline**: Configure a standard Pipecat pipeline with STT, LLM, and TTS.
3. **Initialize Manager**: Create a `FlowManager` and pass it your `PipelineTask` and `LLMService` [src/pipecat_flows/manager.py:83-116]().
4. **Start Flow**: Call `flow_manager.initialize(first_node)` [src/pipecat_flows/manager.py:263-296]().

For a detailed walkthrough, see the **[Quickstart](#1.1)** page. For deep dives into components, see **[Core Concepts](#2)** and **[Core Architecture](#3)**.

Sources: [README.md:29-47](), [src/pipecat_flows/manager.py:83-296]()

---

# Page: Quickstart

# Quickstart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/format.yaml](.github/workflows/format.yaml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [examples/quickstart/README.md](examples/quickstart/README.md)
- [examples/quickstart/hello_world.py](examples/quickstart/hello_world.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This guide provides a minimal working example to get started with Pipecat Flows. It demonstrates creating a simple conversational flow that asks the user for their favorite color and gracefully ends the conversation. By the end of this guide, you will understand how to define conversation nodes, register function handlers, and integrate `FlowManager` with Pipecat's pipeline infrastructure.

---

## Prerequisites

Pipecat Flows requires:
- Python 3.11 or higher [pyproject.toml:11-11](), [examples/quickstart/README.md:7-7]()
- `uv` package manager for dependency management [examples/quickstart/README.md:8-8]()

**Sources:** [pyproject.toml:11-11](), [examples/quickstart/README.md:5-9]()

---

## Installation and Setup

### 1. Clone and Install Dependencies

```bash
uv sync
```

This command reads `pyproject.toml` and `uv.lock` to install all required dependencies, including `pipecat-ai` and provider-specific packages. [examples/quickstart/README.md:12-16]()

### 2. Configure Environment Variables

Create a `.env` file in the project root with the following API keys: [examples/quickstart/README.md:18-23]()

| Variable | Purpose | Provider |
|----------|---------|----------|
| `CARTESIA_API_KEY` | Speech-to-text and text-to-speech | Cartesia |
| `GOOGLE_API_KEY` | LLM inference | Google Gemini |

The example specifically uses `CartesiaSTTService`, `CartesiaTTSService`, and `GoogleLLMService`. [examples/quickstart/hello_world.py:124-131]()

**Sources:** [examples/quickstart/README.md:18-23](), [examples/quickstart/hello_world.py:8-14](), [examples/quickstart/hello_world.py:124-131]()

---

## System Architecture

The following diagram shows how Pipecat Flows components integrate with the Pipecat pipeline:

**Pipecat Flows Pipeline Integration**
```mermaid
graph TB
    subgraph "External_Services"
        [CartesiaSTTService]
        [CartesiaTTSService]
        [GoogleLLMService]
    end
    
    subgraph "Pipecat_Pipeline"
        [BaseTransport]
        [Pipeline]
        [PipelineTask]
        [LLMContextAggregatorPair]
    end
    
    subgraph "Pipecat_Flows_Logic"
        [FlowManager]
        [NodeConfig]
        [FlowsFunctionSchema]
    end
    
    [BaseTransport] -->|"audio frames"| [Pipeline]
    [Pipeline] --> [CartesiaSTTService]
    [CartesiaSTTService] --> [LLMContextAggregatorPair]
    [LLMContextAggregatorPair] --> [GoogleLLMService]
    [GoogleLLMService] --> [CartesiaTTSService]
    [CartesiaTTSService] --> [Pipeline]
    [Pipeline] --> [BaseTransport]
    
    [FlowManager] -->|"manages"| [GoogleLLMService]
    [FlowManager] -->|"manages"| [LLMContextAggregatorPair]
    [FlowManager] -->|"manages"| [PipelineTask]
    
    [NodeConfig] -->|"defines state"| [FlowManager]
    [FlowsFunctionSchema] -->|"registers"| [FlowManager]
    
    [BaseTransport] -.->|"on_client_connected"| [FlowManager]
```

**Component Responsibilities:**

| Component | Responsibility | Code Location |
|-----------|----------------|---------------|
| `BaseTransport` | Audio I/O and client lifecycle events | [examples/quickstart/hello_world.py:34-34]() |
| `Pipeline` | Frame-based data processing | [examples/quickstart/hello_world.py:142-152]() |
| `LLMContextAggregatorPair` | Maintains conversation history | [examples/quickstart/hello_world.py:134-140]() |
| `FlowManager` | Orchestrates conversation nodes and transitions | [examples/quickstart/hello_world.py:164-169]() |
| `NodeConfig` | Defines conversation state structure | [examples/quickstart/hello_world.py:42-42]() |

**Sources:** [examples/quickstart/hello_world.py:123-170]()

---

## Hello World Example Structure

The hello world example implements a two-node conversation flow:

**Hello World State Machine**
```mermaid
stateDiagram-v2
    [*] --> initial: flow_manager.initialize()
    
    state initial {
        [*] --> "Say Hello World"
        "Say Hello World" --> "Ask Favorite Color"
        "Ask Favorite Color" --> record_favorite_color_func
    }
    
    initial --> create_end_node: record_favorite_color_and_set_next_node()
    
    state create_end_node {
        [*] --> "Thank User"
        "Thank User" --> end_conversation: "post_actions"
    }
    
    end_conversation --> [*]
```

**Sources:** [examples/quickstart/hello_world.py:64-121]()

---

## NodeConfig Definition

### Initial Node

The `create_initial_node()` function defines the first conversation state. A `NodeConfig` contains: [examples/quickstart/hello_world.py:79-89]()

| Field | Type | Purpose |
|-------|------|---------|
| `role_message` | `str` | System message defining bot personality and constraints |
| `task_messages` | `list[dict]` | Instructions for current conversation step |
| `functions` | `list[FlowsFunctionSchema]` | Functions available for the LLM to call |

```python
def create_initial_node() -> NodeConfig:
    record_favorite_color_func = FlowsFunctionSchema(
        name="record_favorite_color_func",
        handler=record_favorite_color_and_set_next_node,
        # ... schema properties ...
    )

    return NodeConfig(
        name="initial",
        role_message="You are an inquisitive child...",
        task_messages=[
            {
                "role": "developer",
                "content": "Say 'Hello world' and ask what is the user's favorite color.",
            }
        ],
        functions=[record_favorite_color_func],
    )
```

**Sources:** [examples/quickstart/hello_world.py:64-89]()

---

## Function Handlers

Function handlers in Pipecat Flows return a result and a new `NodeConfig` to transition the state. [examples/quickstart/hello_world.py:92-101]()

```python
async def record_favorite_color_and_set_next_node(
    args: FlowArgs, flow_manager: FlowManager
) -> tuple[str, NodeConfig]:
    """Function handler that records the color then sets the next node."""
    print(f"Your favorite color is: {args['color']}")
    return args["color"], create_end_node()
```

**Handler Parameters:**
- `args: FlowArgs` - Dictionary containing function arguments passed by LLM [examples/quickstart/hello_world.py:93-93]()
- `flow_manager: FlowManager` - Reference to the `FlowManager` instance [examples/quickstart/hello_world.py:93-93]()

**Return Value:**
- A tuple containing the function result (string) and the next `NodeConfig`. [examples/quickstart/hello_world.py:94-94](), [examples/quickstart/hello_world.py:101-101]()

**Sources:** [examples/quickstart/hello_world.py:92-101]()

---

## End Node with Post-Actions

The `create_end_node()` function demonstrates using `post_actions` to terminate the conversation: [examples/quickstart/hello_world.py:104-120]()

```python
def create_end_node() -> NodeConfig:
    return NodeConfig(
        name="create_end_node",
        task_messages=[
            {
                "role": "developer",
                "content": "Thank the user for answering and end the conversation",
            }
        ],
        post_actions=[{"type": "end_conversation"}],
    )
```

### Built-in Post-Actions

| Action Type | Effect |
|-------------|--------|
| `end_conversation` | Queues an instruction to terminate the pipeline task [examples/quickstart/hello_world.py:119-119]() |

**Sources:** [examples/quickstart/hello_world.py:104-120]()

---

## Pipeline and FlowManager Integration

### Pipeline Setup

The pipeline connects audio input, STT, LLM, TTS, and output: [examples/quickstart/hello_world.py:142-152]()

```python
pipeline = Pipeline(
    [
        transport.input(),
        stt,
        context_aggregator.user(),
        llm,
        tts,
        transport.output(),
        context_aggregator.assistant(),
    ]
)
```

### FlowManager Initialization

`FlowManager` orchestrates the conversation by managing the `PipelineTask` and LLM context: [examples/quickstart/hello_world.py:164-169]()

```python
flow_manager = FlowManager(
    task=task,
    llm=llm,
    context_aggregator=context_aggregator,
    transport=transport,
)

@transport.event_handler("on_client_connected")
async def on_client_connected(transport, client):
    # Kick off the conversation.
    await flow_manager.initialize(create_initial_node())
```

**Sources:** [examples/quickstart/hello_world.py:164-175]()

---

## Running the Example

### Execution

From the `examples/quickstart` directory: [examples/quickstart/README.md:33-37]()

```bash
uv run hello_world.py
```

### Connection and Interaction

1. Open `http://localhost:7860` in a web browser [examples/quickstart/README.md:38-38]()
2. Click "Connect" to establish the transport channel [examples/quickstart/README.md:40-40]()
3. The bot will say "Hello world" and ask for your favorite color [examples/quickstart/README.md:42-42]()
4. Respond with a color; the bot will thank you and disconnect. [examples/quickstart/README.md:42-42]()

**Sources:** [examples/quickstart/README.md:24-45]()

---

## Conversation Flow Sequence

**Flow Execution Sequence**
```mermaid
sequenceDiagram
    participant U as User
    participant T as BaseTransport
    participant FM as FlowManager
    participant LLM as GoogleLLMService
    participant H as Handler: record_favorite_color
    
    T->>FM: on_client_connected
    FM->>LLM: initialize(create_initial_node)
    LLM->>T: "Hello world, what is your favorite color?"
    U->>T: "My favorite color is blue"
    T->>LLM: User response frame
    LLM->>FM: Function Call: record_favorite_color_func(color="blue")
    FM->>H: Invoke handler
    H-->>FM: (result, create_end_node)
    FM->>LLM: Transition to End Node
    LLM->>T: "Thank you!"
    FM->>T: post_action: end_conversation
    T->>U: Disconnect
```

**Sources:** [examples/quickstart/hello_world.py:92-120](), [examples/quickstart/hello_world.py:171-175]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/pipecat_flows/manager.py](src/pipecat_flows/manager.py)
- [src/pipecat_flows/types.py](src/pipecat_flows/types.py)

</details>



This page introduces the four fundamental building blocks of Pipecat Flows: **nodes**, **functions**, **actions**, and **context strategies**. Understanding these concepts is essential before diving into implementation details.

For detailed implementation of each concept, see:
- NodeConfig structure: [NodeConfig](#2.1)
- Function handlers and schemas: [Functions and Handlers](#2.2)
- Pre/post action execution: [Actions](#2.3)
- Context management details: [Context Management Strategies](#2.4)

For architectural internals, see [Core Architecture](#3).

---

## System Overview

Pipecat Flows structures conversations as a graph of **nodes** connected by function calls. Each node represents a conversational state with specific objectives, available functions, and optional actions. The system coordinates these elements to create coherent, multi-turn conversations.

### Mapping Concepts to Code

The following diagram bridges the conceptual conversation model to the specific classes and types defined in the codebase.

```mermaid
graph TB
    subgraph "Conceptual Model"
        Node["Node<br/>Conversational State"]
        Functions["Functions<br/>LLM-Callable Tools"]
        Actions["Actions<br/>Pre/Post Hooks"]
        Context["Context Strategy<br/>History Management"]
    end
    
    subgraph "Code Entities (src/pipecat_flows/types.py)"
        NodeConfig["NodeConfig<br/>(lines 292-353)"]
        FuncSchema["FlowsFunctionSchema<br/>(lines 262-317)"]
        DirectFunc["FlowsDirectFunction<br/>(lines 138-162)"]
        ActionConfig["ActionConfig<br/>(lines 195-210)"]
        ContextStrategyConfig["ContextStrategyConfig<br/>(lines 241-260)"]
    end
    
    Node --> NodeConfig
    Functions --> FuncSchema
    Functions --> DirectFunc
    Actions --> ActionConfig
    Context --> ContextStrategyConfig
    
    NodeConfig -->|contains| FuncSchema
    NodeConfig -->|contains| ActionConfig
    NodeConfig -->|contains| ContextStrategyConfig
```

**Sources:** [src/pipecat_flows/types.py:1-353](), [src/pipecat_flows/manager.py:7-25]()

---

## Nodes: Conversation States

A **node** represents a single state in the conversation flow. Each node defines:

1. **Messages**: Instructions for the LLM about its role and task.
2. **Functions**: Tools available for the LLM to call.
3. **Actions**: Optional pre/post execution hooks.
4. **Context Strategy**: How conversation history is managed during transitions.

### Node Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `task_messages` | List[dict] | Yes | Messages defining the node's objective. Now uses `"role": "developer"` [CHANGELOG.md:72-77](). |
| `name` | str | No | Node identifier (auto-generated if omitted) [src/pipecat_flows/types.py:294-294](). |
| `role_message` | str | No | **Preferred** field for bot personality/role [src/pipecat_flows/types.py:302-302](). |
| `functions` | List | No | Available function definitions. |
| `pre_actions` | List[ActionConfig] | No | Execute before LLM inference. |
| `post_actions` | List[ActionConfig] | No | Execute after LLM response. |
| `context_strategy` | ContextStrategyConfig | No | Context management approach. |

> **Note**: `role_messages` (List[Dict]) is deprecated in favor of the `role_message` (str) field [CHANGELOG.md:143-145]().

**Sources:** [src/pipecat_flows/types.py:292-353](), [CHANGELOG.md:72-145]()

---

## Functions: LLM-Callable Tools

**Functions** are tools that the LLM can call to perform actions or transition between nodes. Pipecat Flows supports modern consolidated handlers where the return type is widened to `Any` to align with upstream Pipecat contracts [CHANGELOG.md:14-23]().

### Function Classification and Handlers

```mermaid
graph LR
    subgraph "Function Logic"
        EdgeFunc["Edge Function<br/>Returns (result, next_node)"]
        NodeFunc["Node Function<br/>Returns result only"]
    end
    
    subgraph "Code Definitions"
        DirectFunc["FlowsDirectFunction<br/>@flows_direct_function"]
        SchemaFunc["FlowsFunctionSchema<br/>Explicit Schema"]
    end
    
    subgraph "Handler Types (src/pipecat_flows/types.py)"
        Modern["FlowFunctionHandler<br/>(args, flow_manager)"]
        Legacy["LegacyFunctionHandler<br/>(deprecated)"]
        Zero["ZeroArgFunctionHandler<br/>(deprecated)"]
    end
    
    DirectFunc --> Modern
    SchemaFunc --> Modern
    Modern --> EdgeFunc
    Modern --> NodeFunc
    
    Legacy -.->|deprecated v1.1.0| Modern
    Zero -.->|deprecated v1.1.0| Modern
```

**Sources:** [src/pipecat_flows/types.py:81-162](), [CHANGELOG.md:40-47]()

### Edge Functions vs Node Functions

| Aspect | Edge Function | Node Function |
|--------|---------------|---------------|
| **Purpose** | Transition to a new node | Perform work within current node |
| **Returns** | `ConsolidatedFunctionResult` tuple | JSON-serializable `Any` |
| **LLM Behavior** | Waits for transition to complete | Continues current node context |

**Sources:** [src/pipecat_flows/types.py:81-92](), [src/pipecat_flows/manager.py:534-560]()

---

## Actions: Pre and Post Execution Hooks

**Actions** are operations executed before or after LLM inference. They enable side effects like playing audio via `tts_say` or terminating a call via `end_conversation` [src/pipecat_flows/actions.py:83-165]().

### Action Lifecycle

```mermaid
stateDiagram-v2
    [*] --> PreActions: "Node Entry"
    PreActions --> LLMInference: "ActionManager executes pre_actions"
    
    state LLMInference {
        [*] --> Processing
        Processing --> FunctionCalls: "FlowManager handles calls"
        FunctionCalls --> Processing
        Processing --> [*]
    }
    
    LLMInference --> PostActions: "Response Complete"
    PostActions --> [*]: "ActionManager executes post_actions"
```

**Sources:** [src/pipecat_flows/manager.py:738-885](), [src/pipecat_flows/actions.py:50-81]()

---

## Context Strategies: History Management

**Context strategies** control how conversation history is managed during node transitions.

| Strategy | Description | Status |
|----------|-------------|--------|
| `APPEND` | Append new messages to existing context (Default). | Active |
| `RESET` | Clear context and start fresh with node messages. | Active |
| `RESET_WITH_SUMMARY` | Reset context but include an LLM-generated summary. | **Deprecated** [CHANGELOG.md:89-94]() |

> **Deprecation Warning**: `RESET_WITH_SUMMARY` is deprecated in favor of Pipecat's native context summarization. Users should push an `LLMSummarizeContextFrame` in a pre-action instead [CHANGELOG.md:89-94]().

**Sources:** [src/pipecat_flows/types.py:212-241](), [src/pipecat_flows/manager.py:119-121]()

---

## Key Takeaways

1. **Nodes** (`NodeConfig`) are the primary containers for conversational state.
2. **Functions** use consolidated handlers returning `(result, next_node)` for transitions.
3. **Actions** handle non-LLM side effects like TTS or ending calls.
4. **Context Strategies** manage the memory/history of the conversation.
5. **Global Functions** can be defined in `FlowManager.__init__` to be available across all nodes [src/pipecat_flows/manager.py:107-111]().

For implementation details, see the child pages: [NodeConfig](#2.1), [Functions and Handlers](#2.2), [Actions](#2.3), and [Context Management Strategies](#2.4).

**Sources:** [src/pipecat_flows/types.py:1-353](), [src/pipecat_flows/manager.py:88-124]()

---

# Page: NodeConfig

# NodeConfig

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pipecat_flows/manager.py](src/pipecat_flows/manager.py)
- [src/pipecat_flows/types.py](src/pipecat_flows/types.py)

</details>



`NodeConfig` is a `TypedDict` that defines the configuration for a single conversation node in Pipecat Flows. Each node represents a distinct state in the conversation flow with specific instructions, available functions, and actions to execute.

A `NodeConfig` controls:
- What messages define the LLM's role and task
- What functions are available for the LLM to call
- What actions execute before and after LLM processing
- How conversation context is managed during transitions
- Whether the LLM runs immediately upon entering the node

## TypedDict Structure

`NodeConfig` is defined in [src/pipecat_flows/types.py:357-404]() as a `TypedDict`. It has been updated to prefer single string fields for role definitions while maintaining backward compatibility for list structures.

**NodeConfig Field Overview**

```mermaid
graph TB
    NodeConfig["NodeConfig<br/>(TypedDict)"]
    
    Required["Required Fields"]
    Optional["Optional Fields"]
    
    NodeConfig --> Required
    NodeConfig --> Optional
    
    Required --> TaskMessages["task_messages: List[dict]<br/>Node instructions"]
    
    Optional --> Name["name: str<br/>Debug identifier"]
    Optional --> RoleMessage["role_message: str<br/>Preferred personality field"]
    Optional --> RoleMessages["role_messages: List[dict]<br/>(Deprecated) personality list"]
    Optional --> Functions["functions: List[...]<br/>Available functions"]
    Optional --> PreActions["pre_actions: List[ActionConfig]<br/>Execute before LLM"]
    Optional --> PostActions["post_actions: List[ActionConfig]<br/>Execute after LLM"]
    Optional --> ContextStrategy["context_strategy: ContextStrategyConfig<br/>Context management"]
    Optional --> RespondImm["respond_immediately: bool<br/>Run LLM on entry (default: True)"]
```

Sources: [src/pipecat_flows/types.py:357-404]()

## Required Field

### task_messages

The only required field in a `NodeConfig`. Defines the specific task or objective for the LLM at this node.

| Field | Type | Description |
|-------|------|-------------|
| `task_messages` | `list[dict]` | System messages that instruct the LLM on what to do at this node |

Each message dict has `role` (typically `"system"` or `"developer"`) and `content` keys.

**Example:**
```python
{
    "task_messages": [
        {
            "role": "system",
            "content": "Ask the user for their favorite color."
        }
    ]
}
```

Sources: [src/pipecat_flows/types.py:367](), [src/pipecat_flows/manager.py:843-851]()

## Optional Fields

### name

Optional string identifier for the node, primarily used for debug logging and state tracking.

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Human-readable identifier for debugging |

If not provided, the system may generate a unique ID using `get_or_generate_node_name` [src/pipecat_flows/types.py:406-415]().

Sources: [src/pipecat_flows/types.py:362-363](), [src/pipecat_flows/types.py:406-415]()

### role_message (Preferred) vs role_messages (Deprecated)

Defines the bot's personality and behavioral guidelines. 

| Field | Type | Description |
|-------|------|-------------|
| `role_message` | `str` | **Preferred.** A single string defining the bot's role. |
| `role_messages` | `list[dict]` | **Deprecated.** A list of system messages. |

The `FlowManager` will issue a warning if `role_messages` is used [src/pipecat_flows/manager.py:829-834](). Internally, `role_message` is converted to a system message during node setup [src/pipecat_flows/manager.py:836-841]().

Sources: [src/pipecat_flows/types.py:364-366](), [src/pipecat_flows/manager.py:827-841]()

### functions

List of functions available for the LLM to call at this node. Can be specified in several formats:

| Format | Type | Description |
|--------|------|-------------|
| FlowsFunctionSchema | `FlowsFunctionSchema` | Explicit schema with handler |
| Direct Function | `FlowsDirectFunction` | Decorated function with auto-extracted schema |
| Provider Dict | `dict[str, Any]` | Provider-specific function definition |

When `FlowManager` enters a node, it registers these functions with the LLM service via `_register_node_functions` [src/pipecat_flows/manager.py:1001-1033]().

Sources: [src/pipecat_flows/types.py:374-375](), [src/pipecat_flows/manager.py:1001-1033]()

### pre_actions and post_actions

Actions to execute in sequence relative to the LLM response.

| Field | Type | Description |
|-------|------|-------------|
| `pre_actions` | `list[ActionConfig]` | Executed via `ActionManager` before the LLM runs [src/pipecat_flows/manager.py:857-861](). |
| `post_actions` | `list[ActionConfig]` | Executed after the LLM completes its response [src/pipecat_flows/manager.py:904-907](). |

Sources: [src/pipecat_flows/types.py:377-378](), [src/pipecat_flows/manager.py:857-861](), [src/pipecat_flows/manager.py:904-907]()

### context_strategy

Controls how conversation history is managed when transitioning to this node.

| Field | Type | Description |
|-------|------|-------------|
| `context_strategy` | `ContextStrategyConfig` | Strategy for context management (APPEND, RESET, RESET_WITH_SUMMARY) |

If defined at the node level, it overrides the `FlowManager` default [src/pipecat_flows/manager.py:817-821](). Note that `RESET_WITH_SUMMARY` is deprecated in favor of native Pipecat context summarization [src/pipecat_flows/types.py:220-223]().

Sources: [src/pipecat_flows/types.py:379](), [src/pipecat_flows/manager.py:817-821](), [src/pipecat_flows/types.py:220-223]()

### respond_immediately

Controls whether the LLM runs inference immediately upon entering the node.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `respond_immediately` | `bool` | `True` | Whether to trigger LLM inference on node entry |

If `True`, the `FlowManager` queues an `LLMRunFrame` after processing pre-actions [src/pipecat_flows/manager.py:868-870]().

Sources: [src/pipecat_flows/types.py:380-381](), [src/pipecat_flows/manager.py:868-870]()

## Implementation Detail: Node Setup

The following diagram illustrates how `FlowManager` processes a `NodeConfig` during a transition in `_set_node`.

```mermaid
sequenceDiagram
    participant FM as "FlowManager"
    participant AM as "ActionManager"
    participant AD as "LLMAdapter"
    participant T as "PipelineTask"

    FM->>FM: "_set_node(node_id, config)"
    
    Note over FM: Process Context Strategy
    FM->>AD: "generate_summary() (if RESET_WITH_SUMMARY)"
    FM->>T: "queue_frames([LLMMessagesUpdateFrame | LLMMessagesAppendFrame])"

    Note over FM: Register Functions
    FM->>FM: "_register_node_functions(config['functions'])"
    FM->>T: "queue_frames([LLMSetToolsFrame])"

    Note over FM: Execute Pre-Actions
    FM->>AM: "handle_actions(config['pre_actions'])"
    
    alt "respond_immediately is True"
        FM->>T: "queue_frames([LLMRunFrame])"
    end
```

Sources: [src/pipecat_flows/manager.py:804-874](), [src/pipecat_flows/manager.py:1001-1033]()

## Creating NodeConfig Instances

`NodeConfig` instances are typically created in node factory functions or returned dynamically from function handlers as part of a `ConsolidatedFunctionResult` [src/pipecat_flows/types.py:81-92]().

**Example with preferred fields:**
```python
def create_greeting_node() -> NodeConfig:
    return {
        "name": "greeting",
        "role_message": "You are a helpful concierge.",
        "task_messages": [
            {"role": "system", "content": "Greet the user and ask how you can help."}
        ],
        "respond_immediately": True
    }
```

Sources: [src/pipecat_flows/types.py:357-404](), [src/pipecat_flows/types.py:81-92]()

---

# Page: Functions and Handlers

# Functions and Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/pipecat_flows/__init__.py](src/pipecat_flows/__init__.py)
- [src/pipecat_flows/types.py](src/pipecat_flows/types.py)
- [tests/test_flows_direct_functions.py](tests/test_flows_direct_functions.py)

</details>



## Purpose and Scope

This page explains how functions work in Pipecat Flows, including the different ways to define functions, how handlers process function calls, and the critical distinction between edge and node functions. For information about pre and post-actions that execute around LLM inference, see [Actions](#2.3). For details on the NodeConfig structure that contains function definitions, see [NodeConfig](#2.1).

---

## Overview

Functions in Pipecat Flows enable the LLM to interact with your application by calling Python functions. The system supports three definition formats that all converge to a unified internal representation:

| Format | Use Case | Metadata Source |
|--------|----------|-----------------|
| **Direct Functions** | Modern, Pythonic approach | Automatic extraction from signature and docstring |
| **FlowsFunctionSchema** | Explicit control over schema | Manual specification |
| **Provider-Specific Dicts** | Legacy or editor-generated | LLM adapter conversion |

All formats are processed through the same registration and execution pipeline, with the `FlowManager` creating wrapper functions that handle invocation, result processing, and transition logic.

**Sources:** [src/pipecat_flows/manager.py:85-110](), [src/pipecat_flows/types.py:131-152](), [src/pipecat_flows/types.py:244-298]()

---

## Function Definition Formats

### Function Definition Type Mapping

```mermaid
graph TB
    subgraph "Definition Formats"
        DirectFunc["Direct Function<br/>(async def with flow_manager)"]
        Schema["FlowsFunctionSchema<br/>(name, description, properties, handler)"]
        ProviderDict["Provider-Specific Dict<br/>(OpenAI/Anthropic/Gemini format)"]
    end
    
    subgraph "Processing Layer"
        DirectWrapper["FlowsDirectFunctionWrapper<br/>validate_function()<br/>extract_metadata()"]
        Adapter["LLMAdapter<br/>convert_to_function_schema()"]
    end
    
    subgraph "Unified Representation"
        FunctionSchema["FunctionSchema<br/>(name, description, properties, required)"]
    end
    
    subgraph "Registration"
        RegisterFunc["FlowManager._register_function()<br/>Creates transition_func wrapper"]
        TransitionFunc["transition_func<br/>Handles invocation and transitions"]
        LLMRegister["LLM.register_function()<br/>name, callable"]
    end
    
    DirectFunc -->|"wraps via"| DirectWrapper
    DirectWrapper -->|"generates"| Schema
    ProviderDict -->|"converts via"| Adapter
    Adapter -->|"generates"| Schema
    
    Schema -->|"to_function_schema()"| FunctionSchema
    
    FunctionSchema -->|"passed to"| RegisterFunc
    Schema -->|"handler extracted"| RegisterFunc
    DirectWrapper -->|"handler extracted"| RegisterFunc
    
    RegisterFunc -->|"creates"| TransitionFunc
    TransitionFunc -->|"registers"| LLMRegister
```

**Sources:** [src/pipecat_flows/manager.py:808-841](), [src/pipecat_flows/types.py:300-344](), [src/pipecat_flows/adapters.py:50-62]()

---

## FlowsFunctionSchema

`FlowsFunctionSchema` provides explicit control over function metadata. It extends Pipecat's `FunctionSchema` with flow-specific properties for handler assignment and transition logic.

### Structure

```python
@dataclass
class FlowsFunctionSchema:
    name: str
    description: str
    properties: Dict[str, Any]
    required: List[str]
    handler: Optional[FunctionHandler] = None
    cancel_on_interruption: bool = True
    timeout_secs: Optional[float] = None
```

In version 0.0.23, `cancel_on_interruption` was added to allow long-running tasks to continue even if the user interrupts the bot [CHANGELOG.md:153-157](). In 0.0.24, `timeout_secs` was added to provide per-function timeout control [CHANGELOG.md:128-130]().

### Key Methods

| Method | Purpose |
|--------|---------|
| `to_function_schema()` | Converts to standard `FunctionSchema` for LLM registration, stripping flow-specific fields |

**Sources:** [src/pipecat_flows/types.py:244-298](), [src/pipecat_flows/types.py:33-35]()

---

## Direct Functions

Direct functions are the modern, Pythonic approach. Metadata is automatically extracted from the function signature and docstring using `FlowsDirectFunctionWrapper`.

### Requirements

Direct functions must meet these requirements (enforced by `FlowsDirectFunctionWrapper.validate_function()`):

1. Must be `async def` [tests/test_flows_direct_functions.py:22-23]()
2. First parameter must be named `flow_manager` with type `FlowManager` [tests/test_flows_direct_functions.py:22-23]()
3. Must return `ConsolidatedFunctionResult` (tuple of `Any` result and `NodeConfig | None`) [src/pipecat_flows/types.py:81-92]()
4. Must have a docstring (used for description) [tests/test_flows_direct_functions.py:32-34]()

### Metadata Extraction

```mermaid
graph LR
    Function["Direct Function<br/>async def my_func(flow_manager, ...)"]
    
    subgraph "FlowsDirectFunctionWrapper"
        Validate["validate_function()<br/>Check async, flow_manager param"]
        ExtractName["Extract name<br/>from function.__name__"]
        ExtractDesc["Extract description<br/>from docstring"]
        ExtractProps["Extract properties<br/>from signature parameters"]
        ExtractReq["Extract required<br/>from parameters without defaults"]
    end
    
    Metadata["Function Metadata<br/>name, description,<br/>properties, required"]
    
    Function --> Validate
    Validate --> ExtractName
    ExtractName --> ExtractDesc
    ExtractDesc --> ExtractProps
    ExtractProps --> ExtractReq
    ExtractReq --> Metadata
```

### Parameter Type Mapping

The wrapper converts Python type hints to JSON Schema types:

| Python Type | JSON Schema |
|-------------|-------------|
| `str` | `{"type": "string"}` |
| `int` | `{"type": "integer"}` |
| `float` | `{"type": "number"}` |
| `bool` | `{"type": "boolean"}` |
| `list[T]` | `{"type": "array", "items": {...}}` |
| `dict[str, T]` | `{"type": "object", "additionalProperties": {...}}` |
| `Optional[T]` / `T | None` | `{"anyOf": [{...}, {"type": "null"}]}` |
| `TypedDict` | `{"type": "object", "properties": {...}, "required": [...]}` |

**Sources:** [tests/test_flows_direct_functions.py:18-261](), [src/pipecat_flows/types.py:300-344]()

---

## Function Handler Signatures

Pipecat Flows supports multiple handler patterns. Since v1.1.0, several older patterns are deprecated in favor of `FlowFunctionHandler`.

### Handler Signature Detection

```mermaid
graph TD
    CallHandler["FlowManager._call_handler(handler, args)"]
    
    InspectSig["inspect.signature(handler)"]
    CountParams["Count effective parameters"]
    
    ZeroParam["0 parameters (Deprecated):<br/>await handler()"]
    OneParam["1 parameter (Deprecated):<br/>await handler(args)"]
    TwoParam["2+ parameters (Modern):<br/>await handler(args, flow_manager)"]
    
    CallHandler --> InspectSig
    InspectSig --> CountParams
    CountParams -->|"len == 0"| ZeroParam
    CountParams -->|"len == 1"| OneParam
    CountParams -->|"len >= 2"| TwoParam
```

### Signature Patterns and Deprecations

| Pattern | Type / Signature | Status |
|---------|-----------|----------|
| **Modern** | `FlowFunctionHandler`<br/>`(args, flow_manager)` | **Recommended**. Access to both call arguments and the manager. |
| **Zero Arg** | `ZeroArgFunctionHandler`<br/>`()` | **Deprecated in v1.1.0**. Use modern pattern instead. |
| **Legacy** | `LegacyFunctionHandler`<br/>`(args)` | **Deprecated in v1.1.0**. Use modern pattern instead. |
| **Direct** | `FlowsDirectFunction`<br/>`(flow_manager, **kwargs)` | **Current**. Uses `flow_manager` as first arg and named parameters for args. |

As of v1.1.0, the return type for all handlers has been widened to `Awaitable[Any]` to align with Pipecat's upstream contract [CHANGELOG.md:14-23](). Handlers can return a `ConsolidatedFunctionResult` tuple `(result, next_node)` to trigger transitions [src/pipecat_flows/types.py:81-92]().

**Sources:** [src/pipecat_flows/manager.py:434-465](), [src/pipecat_flows/types.py:94-135](), [CHANGELOG.md:40-47]()

---

## Edge vs Node Functions

The distinction between edge and node functions is fundamental to how Pipecat Flows manages conversation state transitions.

### Classification Logic

A function is classified as an **edge function** if the handler returns a tuple with a non-None `next_node` (consolidated function) [src/pipecat_flows/manager.py:534-568](). Note that `transition_to` and `transition_callback` were removed in v1.0.0 [CHANGELOG.md:104-108]().

Otherwise, it is a **node function**.

### Execution Behavior

```mermaid
stateDiagram-v2
    [*] --> FunctionCalled: "LLM invokes function"
    
    FunctionCalled --> ExecuteHandler: "transition_func wrapper"
    
    ExecuteHandler --> CheckResult: "Handler completes"
    
    state CheckResult <<choice>>
    CheckResult --> NodeFunction: "No next_node returned"
    CheckResult --> EdgeFunction: "Has next_node in result tuple"
    
    state NodeFunction {
        [*] --> AddResultToContext
        AddResultToContext --> TriggerLLM: "properties.run_llm = True"
        TriggerLLM --> [*]
    }
    
    state EdgeFunction {
        [*] --> StorePendingTransition
        StorePendingTransition --> WaitForFunctions: "properties.run_llm = False"
        WaitForFunctions --> CheckComplete: "on_context_updated callback"
        
        state CheckComplete <<choice>>
        CheckComplete --> WaitForFunctions: "More functions in progress"
        CheckComplete --> ExecuteTransition: "All functions complete"
        
        ExecuteTransition --> ApplyContextStrategy
        ApplyContextStrategy --> SetNode
        SetNode --> [*]
    }
    
    NodeFunction --> [*]: "Continue in current node"
    EdgeFunction --> [*]: "Transition to new node"
```

### Key Differences

| Aspect | Node Function | Edge Function |
|--------|--------------|---------------|
| **Purpose** | Execute work within current state | Trigger state transition |
| **LLM Triggering** | `run_llm=True` | `run_llm=False` (Wait for transition) |
| **State Change** | Remains in same node | Moves to new node |

**Sources:** [src/pipecat_flows/manager.py:534-568](), [src/pipecat_flows/manager.py:571-583](), [src/pipecat_flows/manager.py:585-619]()

---

## Function Registration and Execution Pipeline

### Registration Flow

```mermaid
graph TB
    SetNode["FlowManager._set_node(node_id, node_config)"]
    
    GetFunctions["Extract functions from node_config.functions<br/>+ global_functions"]
    
    ProcessFunc["For each function definition"]
    
    CheckType{"Function type?"}
    
    DirectPath["Callable<br/>(Direct Function)"]
    GeminiPath["Dict with<br/>function_declarations"]
    SchemaPath["FlowsFunctionSchema<br/>or other dict"]
    
    WrapDirect["FlowsDirectFunctionWrapper(function)<br/>Extract metadata"]
    ConvertGemini["For each declaration:<br/>adapter.convert_to_function_schema()"]
    ConvertOther["adapter.convert_to_function_schema()<br/>or use as-is"]
    
    RegisterFunc["_register_function(name, handler, ...)"]
    CreateWrapper["_create_transition_func(name, handler, ...)"]
    TransitionFunc["transition_func wrapper<br/>Handles invocation and transitions"]
    LLMRegister["llm.register_function(name, transition_func)"]
    
    FormatTools["adapter.format_functions(functions)<br/>Convert to provider format"]
    UpdateContext["_update_llm_context(messages, tools)"]
    
    SetNode --> GetFunctions
    GetFunctions --> ProcessFunc
    ProcessFunc --> CheckType
    
    CheckType -->|"callable()"| DirectPath
    CheckType -->|"function_declarations"| GeminiPath
    CheckType -->|"else"| SchemaPath
    
    DirectPath --> WrapDirect
    GeminiPath --> ConvertGemini
    SchemaPath --> ConvertOther
    
    WrapDirect --> RegisterFunc
    ConvertGemini --> RegisterFunc
    ConvertOther --> RegisterFunc
    
    RegisterFunc --> CreateWrapper
    CreateWrapper --> TransitionFunc
    TransitionFunc --> LLMRegister
    
    LLMRegister --> FormatTools
    FormatTools --> UpdateContext
```

### transition_func Wrapper Responsibilities

The `transition_func` created by `_create_transition_func` is the central coordination point for function execution. It:

1. **Invokes Handler**: Calls handler with appropriate signature (0, 1, or 2 parameters) [src/pipecat_flows/manager.py:466-494]().
2. **Processes Result**: Extracts result and `next_node` from handler return value [src/pipecat_flows/manager.py:496-532]().
3. **Determines Function Type**: Classifies as edge or node function [src/pipecat_flows/manager.py:534-568]().
4. **Manages LLM Context**: Sets `FunctionCallResultProperties` to control LLM execution [src/pipecat_flows/manager.py:571-583]().
5. **Coordinates Transitions**: For edge functions, stores transition info and triggers coordination via `_check_and_execute_transition` [src/pipecat_flows/manager.py:585-619]().

**Sources:** [src/pipecat_flows/manager.py:466-619](), [src/pipecat_flows/manager.py:738-884]()

---

## Global Functions

Functions can be registered globally to be available at all nodes using the `global_functions` parameter in `FlowManager` initialization. This eliminates the need to duplicate common functions across multiple node configurations.

Global functions are mixed with node-specific functions during node registration in `_set_node_from_config`.

**Sources:** [src/pipecat_flows/manager.py:108-157](), [src/pipecat_flows/manager.py:793-794]()

---

# Page: Actions

# Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pipecat_flows/actions.py](src/pipecat_flows/actions.py)
- [tests/test_actions.py](tests/test_actions.py)
- [tests/test_helpers.py](tests/test_helpers.py)

</details>



Actions are operations that execute at specific points during conversation flows to perform side effects. Unlike functions (which the LLM calls to retrieve information or trigger transitions), actions execute automatically based on their configuration in a node's `pre_actions` or `post_actions` fields.

## Overview

Actions enable conversations to:
- Speak text without waiting for LLM inference (`tts_say`) [[src/pipecat_flows/actions.py:81-81]()]
- Execute custom code at specific lifecycle points (`function`) [[src/pipecat_flows/actions.py:83-83]()]
- Terminate conversations gracefully (`end_conversation`) [[src/pipecat_flows/actions.py:82-82]()]
- Perform external operations like database updates or API calls [[src/pipecat_flows/actions.py:18-24]()]

**Key Distinction:** Actions execute based on node lifecycle events, while functions execute when the LLM explicitly calls them. This makes actions ideal for guaranteed operations that should occur regardless of LLM behavior.

### Natural Language to Code Entity Mapping: Action Execution
The following diagram maps high-level action concepts to the specific classes and frames used in the implementation.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        REQ["User wants to speak text"]
        DONE["Action is finished"]
        RUN["Run custom logic"]
    end

    subgraph "CodeEntitySpace"
        TTS_FRAME["TTSSpeakFrame"]
        FIN_FRAME["ActionFinishedFrame"]
        FUNC_FRAME["FunctionActionFrame"]
        MGR["ActionManager"]
    end

    REQ --> TTS_FRAME
    DONE --> FIN_FRAME
    RUN --> FUNC_FRAME
    
    TTS_FRAME -.-> MGR
    FIN_FRAME -.-> MGR
    FUNC_FRAME -.-> MGR
```
**Sources:** [[src/pipecat_flows/actions.py:49-68](), [src/pipecat_flows/actions.py:69-86]()]

## Pre-Actions vs Post-Actions

Actions are configured in two categories within a `NodeConfig`, each executing at different points in the node lifecycle:

**Pre-Actions (`pre_actions`):**
- Execute **before** LLM inference begins [[src/pipecat_flows/actions.py:15-15]()]
- Guaranteed to complete before the LLM processes any input [[src/pipecat_flows/actions.py:174-176]()]
- Useful for: initial greetings, setting up context, providing immediate feedback.

**Post-Actions (`post_actions`):**
- Execute **after** LLM completes its response [[src/pipecat_flows/actions.py:15-15]()]
- Can be immediate or deferred based on `respond_immediately` setting.
- Useful for: cleanup operations, follow-up tasks, conversation termination.

### Deferred Post-Actions

When a node has `respond_immediately: False`, post-actions are deferred. The `ActionManager` stores these in `self._deferred_post_actions` [[src/pipecat_flows/actions.py:100-100]()] via `execute_actions(actions, defer_post_actions=True)` [[src/pipecat_flows/actions.py:223-225]()]. They are triggered when a `BotStoppedSpeakingFrame` is received and there are no other ongoing actions [[src/pipecat_flows/actions.py:119-124]()].

```mermaid
sequenceDiagram
    participant FM as FlowManager
    participant AM as ActionManager
    participant P as Pipeline
    
    FM->>AM: execute_actions(post_actions, defer_post_actions=True)
    Note over AM: append to _deferred_post_actions
    P->>AM: BotStoppedSpeakingFrame
    Note over AM: _ongoing_actions_count == 0
    AM->>AM: _execute_deferred_post_actions()
```
**Sources:** [[src/pipecat_flows/actions.py:100-100](), [src/pipecat_flows/actions.py:119-124](), [src/pipecat_flows/actions.py:223-241]()]

## Built-in Action Types

Pipecat Flows provides three built-in action types registered during `ActionManager` initialization [[src/pipecat_flows/actions.py:104-106]()]:

### `tts_say`
Speaks text immediately using the configured TTS service by queueing a `TTSSpeakFrame` [[src/pipecat_flows/actions.py:313-313]()].

**Configuration:**
```python
{
    "type": "tts_say",
    "text": "Hello! How can I help you today?"
}
```
**Sources:** [[src/pipecat_flows/actions.py:294-317]()]

### `end_conversation`
Ends the conversation. It can optionally speak a final message before queueing an `EndFrame` [[src/pipecat_flows/actions.py:334-337]()].

**Configuration:**
```python
{
    "type": "end_conversation",
    "text": "Goodbye!"
}
```
**Sources:** [[src/pipecat_flows/actions.py:318-337]()]

### `function`
Executes a handler function. This is wrapped in a `FunctionActionFrame` and sent through the pipeline to ensure proper sequencing with other pipeline events [[src/pipecat_flows/actions.py:358-363]()].

**Configuration:**
```python
{
    "type": "function",
    "handler": my_async_function
}
```
**Sources:** [[src/pipecat_flows/actions.py:339-363]()]

## Custom Actions

Applications can define custom action types using `_register_action(action_type, handler)` [[src/pipecat_flows/actions.py:129-143]()].

### Handler Signatures
The `ActionManager` uses inspection to support two handler signatures [[src/pipecat_flows/actions.py:178-193]()]:
1. `async def handler(action: dict)`
2. `async def handler(action: dict, flow_manager: FlowManager)`

### Code Entity Mapping: Action Registration
This diagram shows how user-defined handlers are stored and retrieved within the `ActionManager`.

```mermaid
graph LR
    subgraph "Storage"
        DICT["ActionManager._action_handlers"]
    end

    subgraph "Methods"
        REG["_register_action"]
        EXEC["execute_actions"]
    end

    subgraph "Built-ins"
        TTS["_handle_tts_action"]
        END["_handle_end_action"]
        FUNC["_handle_function_action"]
    end

    REG --> DICT
    EXEC --> DICT
    TTS --> REG
    END --> REG
    FUNC --> REG
```
**Sources:** [[src/pipecat_flows/actions.py:95-95](), [src/pipecat_flows/actions.py:104-106](), [src/pipecat_flows/actions.py:129-143]()]

## Timing Guarantees

The `ActionManager` ensures that actions are executed in the correct order and that the system waits for them when necessary.

### Sequential Execution
Actions are processed one-by-one in a loop within `execute_actions` [[src/pipecat_flows/actions.py:160-160]()]. 

### Wait Logic
The method `_maybe_wait_for_ongoing_actions_to_finish` determines if the system should pause before the next action [[src/pipecat_flows/actions.py:242-242]()].

| Previous Action | Next Action | Wait Behavior |
| :--- | :--- | :--- |
| `tts_say` | `tts_say` | **No wait**: Pipeline handles ordering [[src/pipecat_flows/actions.py:263-264]()] |
| `tts_say` | `function` | **No wait**: Pipeline handles ordering [[src/pipecat_flows/actions.py:263-264]()] |
| `tts_say` | `end_conversation` | **No wait**: Pipeline handles ordering [[src/pipecat_flows/actions.py:263-264]()] |
| `tts_say` | Custom Action | **Wait**: Custom actions might not be frame-based [[src/pipecat_flows/actions.py:270-271]()] |
| Any | End of List | **Wait**: Ensure all frames reach downstream [[src/pipecat_flows/actions.py:284-292]()] |

**Sources:** [[src/pipecat_flows/actions.py:242-292]()]

### Downstream Observation
The `ActionManager` tracks completion by observing frames that reach the end of the pipeline. It uses `task.set_reached_downstream_filter` to listen for `ActionFinishedFrame`, `FunctionActionFrame`, and `BotStoppedSpeakingFrame` [[src/pipecat_flows/actions.py:109-111]()]. When these frames arrive, `_decrement_ongoing_actions_count()` is called [[src/pipecat_flows/actions.py:118-127]()].

## Error Handling

If an action fails or is misconfigured, the system raises an `ActionError` [[src/pipecat_flows/exceptions.py:42-42]()].
- **Missing Type:** Actions must have a `type` field [[src/pipecat_flows/actions.py:161-163]()].
- **Unregistered Type:** The type must have a registered handler [[src/pipecat_flows/actions.py:165-167]()].
- **Execution Failure:** If a handler raises an exception, the `ActionManager` logs the error and ensures the internal action counter is decremented to prevent deadlocks [[src/pipecat_flows/actions.py:211-217]()].

**Sources:** [[src/pipecat_flows/actions.py:160-217]()]

---

# Page: Context Management Strategies

# Context Management Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pipecat_flows/adapters.py](src/pipecat_flows/adapters.py)
- [src/pipecat_flows/types.py](src/pipecat_flows/types.py)
- [tests/test_context_strategies.py](tests/test_context_strategies.py)

</details>



## Purpose and Scope

This document explains how Pipecat Flows manages conversation context as flows transition between nodes. Context strategies determine what conversation history is preserved or discarded when moving from one node to another, enabling control over memory consumption and conversation coherence.

For information about configuring individual nodes, see [NodeConfig](#2.1). For details on node transitions and flow patterns, see [Flow Patterns](#4).

**Sources:** [src/pipecat_flows/types.py:212-246](), [src/pipecat_flows/manager.py:898-1027]()

---

## Overview

Context management controls how conversation history is handled during node transitions. The system provides three strategies that balance memory efficiency against conversation continuity:

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `APPEND` | Preserves all prior messages | Short conversations, maintaining full history |
| `RESET` | Discards history except recent function results | Long conversations, starting fresh |
| `RESET_WITH_SUMMARY` | Replaces history with LLM-generated summary | **Deprecated**. Use Pipecat native summarization. |

The strategy can be configured globally for the entire flow or overridden at the node level for fine-grained control.

> [!IMPORTANT]
> `RESET_WITH_SUMMARY` is deprecated as of v1.0.0. It is recommended to use Pipecat's native context summarization processors instead.

**Sources:** [src/pipecat_flows/types.py:212-246](), [src/pipecat_flows/manager.py:156-158]()

---

## Strategy Types

### ContextStrategy Enum

The `ContextStrategy` enum defines the available strategies:

```python
class ContextStrategy(Enum):
    APPEND = "append"
    RESET = "reset"
    RESET_WITH_SUMMARY = "reset_with_summary"
```

**Sources:** [src/pipecat_flows/types.py:212-223]()

### ContextStrategyConfig

The `ContextStrategyConfig` dataclass encapsulates strategy configuration:

```python
@dataclass
class ContextStrategyConfig:
    strategy: ContextStrategy
    summary_prompt: str | None = None
```

The `summary_prompt` field is **required** when using `RESET_WITH_SUMMARY` and is validated in `__post_init__`. This prompt guides the LLM in generating the summary.

**Sources:** [src/pipecat_flows/types.py:226-246]()

---

## Strategy Behavior

### APPEND Strategy

Title: APPEND Strategy Logic Flow
```mermaid
stateDiagram-v2
    [*] --> "NodeConfig"
    state "NodeConfig" {
        [*] --> "role_message + task_messages"
        "role_message + task_messages" --> "FlowManager.register_functions()"
    }
    
    "NodeConfig" --> "Transition": "Function Call Result"
    
    state "Transition" {
        [*] --> "ContextStrategy.APPEND"
        "ContextStrategy.APPEND" --> "Preserve LLMContext"
        "Preserve LLMContext" --> "LLMMessagesAppendFrame"
    }
    
    "Transition" --> "Next Node"
    
    state "Next Node" {
        [*] --> "History Preserved"
        "History Preserved" --> "New task_messages"
    }
```

**APPEND** is the default strategy. It preserves the entire conversation history by appending new messages to the existing context. The implementation uses `LLMMessagesAppendFrame` to add messages without clearing prior history.

**Characteristics:**
- Full conversation history maintained
- Memory grows linearly with conversation length
- Ideal for short to medium conversations
- No information loss between transitions

**Sources:** [src/pipecat_flows/manager.py:944-958](), [tests/test_context_strategies.py:123-146]()

---

### RESET Strategy

Title: RESET Strategy Logic Flow
```mermaid
stateDiagram-v2
    [*] --> "NodeConfig"
    state "NodeConfig" {
        [*] --> "task_messages"
        "task_messages" --> "Conversation History"
    }
    
    "NodeConfig" --> "Transition": "Function Handler Return"
    
    state "Transition" {
        [*] --> "ContextStrategy.RESET"
        "ContextStrategy.RESET" --> "Clear LLMContext"
        "Clear LLMContext" --> "Preserve Function Results"
    }
    
    "Transition" --> "Next Node"
    
    state "Next Node" {
        [*] --> "LLMMessagesUpdateFrame"
        "LLMMessagesUpdateFrame" --> "Fresh task_messages"
    }
```

**RESET** clears conversation history and starts fresh with new messages. The most recent function call results are preserved to maintain state continuity. The implementation uses `LLMMessagesUpdateFrame` to replace the entire context.

**Characteristics:**
- Conversation history discarded
- Constant memory footprint
- Recent function results preserved for continuity
- Ideal for long conversations where history is not critical

**Sources:** [src/pipecat_flows/manager.py:959-973](), [tests/test_context_strategies.py:147-166]()

---

### RESET_WITH_SUMMARY Strategy (Deprecated)

Title: RESET_WITH_SUMMARY Logic Flow
```mermaid
stateDiagram-v2
    [*] --> "NodeConfig"
    state "NodeConfig" {
        [*] --> "LLMContext.messages"
    }
    
    "NodeConfig" --> "Transition": "State Transition"
    
    state "Transition" {
        [*] --> "ContextStrategy.RESET_WITH_SUMMARY"
        "ContextStrategy.RESET_WITH_SUMMARY" --> "LLMAdapter.generate_summary()"
        "LLMAdapter.generate_summary()" --> Success{Success?}
        Success -->|Yes| "LLMAdapter.format_summary_message()"
        Success -->|No| "Fallback to APPEND"
        "LLMAdapter.format_summary_message()" --> "LLMMessagesUpdateFrame"
    }
    
    "Transition" --> "Next Node"
    
    state "Next Node" {
        [*] --> "Summary + New task_messages"
    }
```

**RESET_WITH_SUMMARY** combines the memory efficiency of `RESET` with information preservation through an LLM-generated summary. The system makes an out-of-band call to the LLM to generate a summary before clearing history.

**Characteristics:**
- History replaced with concise summary
- Memory footprint reduced while preserving key information
- Requires additional LLM inference call
- Automatic fallback to `APPEND` if summary generation fails
- Emits a `DeprecationWarning` upon first use in `FlowManager`.

**Fallback Behavior:** If summary generation fails (timeout, error, or returns `None`), the system automatically falls back to `APPEND` strategy and logs a warning.

**Sources:** [src/pipecat_flows/manager.py:974-1009](), [tests/test_context_strategies.py:89-121](), [src/pipecat_flows/adapters.py:93-123]()

---

## Configuration

### Global Configuration

Set the default strategy for all node transitions in the `FlowManager` constructor:

```python
from pipecat_flows.manager import FlowManager
from pipecat_flows.types import ContextStrategy, ContextStrategyConfig

flow_manager = FlowManager(
    task=task,
    llm=llm,
    context_aggregator=context_aggregator,
    context_strategy=ContextStrategyConfig(
        strategy=ContextStrategy.RESET
    )
)
```

**Sources:** [src/pipecat_flows/manager.py:101-158]()

---

### Node-Level Override

Override the global strategy for specific nodes within the `NodeConfig`:

```python
from pipecat_flows.types import NodeConfig, ContextStrategy, ContextStrategyConfig

node_config: NodeConfig = {
    "task_messages": [
        {"role": "system", "content": "Collect user preferences"}
    ],
    "functions": [...],
    "context_strategy": ContextStrategyConfig(
        strategy=ContextStrategy.RESET
    )
}
```

Node-level configuration takes precedence over global configuration. This allows fine-grained control, such as using `APPEND` by default but applying `RESET` at specific transition points.

**Sources:** [src/pipecat_flows/types.py:357-404](), [tests/test_context_strategies.py:216-240]()

---

## Implementation Details

### Context Update Flow

Title: Internal Context Update Logic
```mermaid
graph TD
    "FlowManager._set_node()" --> "Determine Strategy"
    "Determine Strategy" --> "Check First Node"
    
    "Check First Node" -->|Yes| "LLMMessagesUpdateFrame"
    "Check First Node" -->|No| "Check ContextStrategy"
    
    "Check ContextStrategy" -->|APPEND| "LLMMessagesAppendFrame"
    "Check ContextStrategy" -->|RESET| "LLMMessagesUpdateFrame"
    "Check ContextStrategy" -->|RESET_WITH_SUMMARY| "LLMAdapter.generate_summary()"
    
    "LLMAdapter.generate_summary()" --> SummarySuccess{Success?}
    SummarySuccess -->|Yes| "LLMAdapter.format_summary_message()"
    SummarySuccess -->|No| "Log Warning"
    
    "LLMAdapter.format_summary_message()" --> "Include in UpdateFrame"
    "Log Warning" --> "Fallback APPEND"
    
    "Include in UpdateFrame" --> "PipelineTask.queue_frames()"
    "LLMMessagesAppendFrame" --> "PipelineTask.queue_frames()"
    "LLMMessagesUpdateFrame" --> "PipelineTask.queue_frames()"
    "Fallback APPEND" --> "LLMMessagesAppendFrame"
```

The context update logic is implemented in `FlowManager._update_llm_context()`:

1. **Strategy Resolution:** Use node-level strategy if present, otherwise use global strategy [src/pipecat_flows/manager.py:920-923]().
2. **First Node Check:** Always use `LLMMessagesUpdateFrame` for the initial node to ensure the system message is set correctly [src/pipecat_flows/manager.py:926-942]().
3. **Strategy Application:** 
   - `APPEND`: Queue `LLMMessagesAppendFrame` with new messages [src/pipecat_flows/manager.py:944-958]().
   - `RESET`: Queue `LLMMessagesUpdateFrame` with new messages only [src/pipecat_flows/manager.py:959-973]().
   - `RESET_WITH_SUMMARY`: Generate summary via `LLMAdapter`, queue `LLMMessagesUpdateFrame` [src/pipecat_flows/manager.py:974-1009]().
4. **Function Updates:** Queue `LLMSetToolsFrame` with registered functions [src/pipecat_flows/manager.py:1020-1022]().

**Sources:** [src/pipecat_flows/manager.py:898-1027]()

---

### Summary Generation

The summary generation process is delegated to the `LLMAdapter`:

Title: Out-of-band Summary Generation
```mermaid
graph LR
    "FlowManager._create_conversation_summary()" --> "LLMAdapter.generate_summary()"
    "LLMAdapter.generate_summary()" --> "Build Messages"
    "Build Messages" --> "LLMContext(prompt_messages)"
    "LLMContext(prompt_messages)" --> "LLMService.run_inference()"
    "LLMService.run_inference()" --> "Summary Text"
    
    "Build Messages" -.->|System| "summary_prompt"
    "Build Messages" -.->|User| "Conversation history: [messages]"
```

The `LLMAdapter.generate_summary()` method:
1. Extracts messages from the current `LLMContext` [src/pipecat_flows/adapters.py:107-108]().
2. Constructs a prompt with the `summary_prompt` and conversation history [src/pipecat_flows/adapters.py:110-114]().
3. Calls `llm.run_inference()` with a temporary `LLMContext` [src/pipecat_flows/adapters.py:116-118]().
4. Returns the summary text or `None` on failure [src/pipecat_flows/adapters.py:120-123]().

This is an **out-of-band** LLM call that does not affect the main conversation pipeline state.

**Sources:** [src/pipecat_flows/adapters.py:93-123](), [src/pipecat_flows/manager.py:892-896]()

---

### Summary Message Formatting

Summary messages are formatted as `developer` role messages (OpenAI-style) for use in `LLMMessagesUpdateFrame`:

```python
def format_summary_message(self, summary: str) -> dict:
    return {"role": "developer", "content": f"Here's a summary of the conversation:\n{summary}"}
```

**Sources:** [src/pipecat_flows/adapters.py:79-91]()

---

## Error Handling

### Summary Generation Failure

When `RESET_WITH_SUMMARY` fails (e.g., due to a timeout or LLM error), the system automatically falls back to `APPEND`:

Title: Summary Failure Sequence
```mermaid
sequenceDiagram
    participant FM as FlowManager
    participant AD as LLMAdapter
    participant LLM as LLMService
    
    FM->>AD: generate_summary(llm, prompt, context)
    AD->>LLM: run_inference(summary_context)
    
    alt Success
        LLM-->>AD: summary text
        AD-->>FM: summary text
        FM->>FM: Use LLMMessagesUpdateFrame
    else Failure (Timeout/Error)
        LLM-->>AD: Exception
        AD-->>FM: None
        FM->>FM: logger.error()
        FM->>FM: Fallback to ContextStrategy.APPEND
        FM->>FM: Use LLMMessagesAppendFrame
    end
```

**Sources:** [src/pipecat_flows/manager.py:974-1009](), [src/pipecat_flows/adapters.py:93-123](), [tests/test_context_strategies.py:167-182]()

---

## Validation

The `ContextStrategyConfig` validates configuration at initialization:

```python
def __post_init__(self):
    if self.strategy == ContextStrategy.RESET_WITH_SUMMARY and not self.summary_prompt:
        raise ValueError("summary_prompt is required when using RESET_WITH_SUMMARY strategy")
```

This ensures that any node or global configuration using the summary strategy is technically valid before the flow starts.

**Sources:** [src/pipecat_flows/types.py:238-246](), [tests/test_context_strategies.py:76-88]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pipecat_flows/actions.py](src/pipecat_flows/actions.py)
- [src/pipecat_flows/adapters.py](src/pipecat_flows/adapters.py)
- [src/pipecat_flows/manager.py](src/pipecat_flows/manager.py)

</details>



This document provides a technical deep-dive into the internal architecture of `pipecat-flows`. It covers the central orchestration system, provider abstraction layers, action management, and the coordination of conversation states.

For detailed information on specific sub-systems, see the following child pages:
- [FlowManager](#3.1) — Deep dive into `FlowManager`: initialization, state management, node transitions, and lifecycle management.
- [LLM Adapters](#3.2) — Explain the adapter pattern: provider normalization, function format conversion, and summary generation.
- [ActionManager](#3.3) — Detail `ActionManager` internals: action registration, execution sequencing, and frame-based communication.
- [Direct Functions System](#3.4) — Explain `FlowsDirectFunctionWrapper`: metadata extraction, validation, and the `@flows_direct_function` decorator.

## Central Orchestration

The `FlowManager` class is the central entity that orchestrates conversation flows. It manages the lifecycle of a conversation by coordinating between the LLM service, the pipeline task, and the internal state.

### FlowManager Architecture

```mermaid
graph TD
    subgraph "FlowManager [src/pipecat_flows/manager.py]"
        FM["FlowManager"]
        STATE["_state: dict[str, Any]"]
        CNODE["_current_node: str | None"]
        CFUNCS["_current_functions: set[str]"]
    end
    
    subgraph "Internal Systems"
        AM["ActionManager"]
        AD["LLMAdapter"]
    end
    
    subgraph "Pipecat Core Entities"
        PT["PipelineTask"]
        LLM["LLMService | LLMSwitcher"]
        CA["context_aggregator"]
    end
    
    FM --> STATE
    FM --> CNODE
    FM --> CFUNCS
    FM --> AM
    FM --> AD
    
    PT -.-> FM
    LLM -.-> FM
    CA -.-> FM
```

The `FlowManager` maintains a persistent `_state` dictionary [src/pipecat_flows/manager.py:125]() that is accessible to all function handlers via the `state` property [src/pipecat_flows/manager.py:135-163](), allowing for data persistence across node transitions.

**Sources:** [src/pipecat_flows/manager.py:77-133]()

## Function Registration and Execution

The framework supports a flexible function system where handlers can be "node functions" (returning results) or "edge functions" (triggering transitions to new nodes).

### Function Processing Pipeline

```mermaid
graph TD
    subgraph "Input Entities"
        DFS["FlowsDirectFunction"]
        FFS["FlowsFunctionSchema"]
    end
    
    subgraph "Processing [src/pipecat_flows/manager.py]"
        VNC["_validate_node_config()"]
        RF["_register_function()"]
        CTF["_create_transition_func()"]
    end
    
    subgraph "Execution [src/pipecat_flows/manager.py]"
        CH["_call_handler()"]
        CFR["ConsolidatedFunctionResult"]
    end
    
    DFS --> RF
    FFS --> RF
    
    RF --> VNC
    RF --> CTF
    CTF --> CH
    CH --> CFR
```

Functions are processed and registered via `_register_function` [src/pipecat_flows/manager.py:654](). The system supports "Consolidated Functions" where handlers return a `ConsolidatedFunctionResult` [src/pipecat_flows/types.py:60]() (a tuple of result and next node) which the `FlowManager` uses to determine if a transition is required [src/pipecat_flows/manager.py:603-614]().

**Sources:** [src/pipecat_flows/manager.py:591-685](), [src/pipecat_flows/types.py:60-74]()

## Provider Abstraction Layer

The `LLMAdapter` class normalizes interactions between the flow manager and Pipecat's universal `LLMContext`. It handles the translation of internal schemas into formats understood by various LLM providers.

### Adapter System Architecture

| Method | Role | Code Entity |
|---------------|----------------|------|
| `format_functions` | Converts internal schemas to `ToolsSchema` | [src/pipecat_flows/adapters.py:41-77]() |
| `format_summary_message` | Formats text as a developer/system message | [src/pipecat_flows/adapters.py:79-91]() |
| `generate_summary` | Performs out-of-band inference for summaries | [src/pipecat_flows/adapters.py:93-122]() |

The `LLMAdapter` ensures that `FlowsFunctionSchema` objects are correctly converted to `FunctionSchema` for inclusion in `LLMSetToolsFrame` [src/pipecat_flows/adapters.py:59-72]().

**Sources:** [src/pipecat_flows/adapters.py:9-31](), [src/pipecat_flows/manager.py:115]()

## Context Management Strategies

The framework manages the LLM's conversation history through `ContextStrategy` [src/pipecat_flows/types.py:61](). This determines how the `LLMContext` is updated during transitions.

- **APPEND**: Adds new messages to the existing history.
- **RESET**: Clears history and starts fresh with the new node's `role_message` or `task_messages`.
- **RESET_WITH_SUMMARY**: (Deprecated) Clears history but prepends an LLM-generated summary of the prior conversation.

**Sources:** [src/pipecat_flows/types.py:61-62](), [src/pipecat_flows/manager.py:906-969]()

## Action Management System

The `ActionManager` handles side effects like TTS output or external API calls. It manages both built-in actions and custom user-registered handlers.

### Action Execution Flow

```mermaid
graph LR
    subgraph "ActionManager [src/pipecat_flows/actions.py]"
        EA["execute_actions()"]
        MW["_maybe_wait_for_ongoing_actions_to_finish()"]
        RA["_register_action()"]
    end
    
    subgraph "Built-in Handlers"
        TTS["_handle_tts_action"]
        END["_handle_end_action"]
        FUNC["_handle_function_action"]
    end
    
    EA --> MW
    EA --> RA
    RA --> TTS
    RA --> END
    RA --> FUNC
```

The `ActionManager` observes the pipeline for `BotStoppedSpeakingFrame`, `ActionFinishedFrame`, and `FunctionActionFrame` [src/pipecat_flows/actions.py:109-128]() to coordinate execution timing and manage deferred post-actions.

**Sources:** [src/pipecat_flows/actions.py:69-128](), [src/pipecat_flows/manager.py:114]()

## Node Transition Coordination

Transitions are coordinated to ensure that all pending function calls are resolved before the LLM context is updated for the next node. The `FlowManager` uses a `_pending_transition` [src/pipecat_flows/manager.py:118]() state to manage this synchronization.

1. **Detection**: A function handler returns a `NodeConfig` as part of its result.
2. **Buffering**: The transition is stored in `_pending_transition` [src/pipecat_flows/manager.py:614]().
3. **Wait**: The system waits for all ongoing actions to finish [src/pipecat_flows/manager.py:417]().
4. **Execution**: `_execute_transition()` [src/pipecat_flows/manager.py:868]() is called to update context, register new functions, and trigger the next LLM run.

**Sources:** [src/pipecat_flows/manager.py:591-645](), [src/pipecat_flows/manager.py:868-904]()

---

# Page: FlowManager

# FlowManager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pipecat_flows/manager.py](src/pipecat_flows/manager.py)
- [tests/test_manager.py](tests/test_manager.py)

</details>



The `FlowManager` is the central orchestrator class that manages conversation flows in the `pipecat-flows` framework. It handles state transitions, function registration, LLM context management, and action execution across different conversation nodes for both static (configuration-driven) and dynamic (runtime-generated) flows.

For information about flow patterns and configuration formats, see [Flow Patterns](). For details about LLM provider integration, see [LLM Adapters](). For action execution specifics, see [Action Management]().

## Architecture Overview

The `FlowManager` coordinates multiple subsystems to orchestrate conversational AI flows:

```mermaid
graph TB
    subgraph "FlowManager Core"
        FM["FlowManager"]
        State["state: Dict[str, Any]"]
        CurrentNode["_current_node: Optional[str]"]
        CurrentFunctions["_current_functions: Set[str]"]
    end
    
    subgraph "External Dependencies"
        Task["_task: PipelineTask"]
        LLM["_llm: LLMService | LLMSwitcher"]
        ContextAgg["_context_aggregator: Any"]
        Transport["_transport: Optional[BaseTransport]"]
    end
    
    subgraph "Internal Components"
        ActionMgr["_action_manager: ActionManager"]
        Adapter["_adapter: LLMAdapter"]
        Nodes["_nodes: Dict[str, NodeConfig]"]
    end
    
    subgraph "Flow Types"
        StaticFlow["Static Flow\n(flow_config provided)"]
        DynamicFlow["Dynamic Flow\n(flow_config=None)"]
    end
    
    FM --> State
    FM --> CurrentNode
    FM --> CurrentFunctions
    FM --> ActionMgr
    FM --> Adapter
    FM --> Nodes
    
    Task --> FM
    LLM --> FM
    ContextAgg --> FM
    Transport --> FM
    
    StaticFlow --> FM
    DynamicFlow --> FM
```

Sources: [src/pipecat_flows/manager.py:88-128](), [src/pipecat_flows/manager.py:135-163]()

## Initialization and Configuration

The `FlowManager` constructor accepts both required and optional parameters to configure its behavior:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `task` | `PipelineTask` | Yes | Pipeline task for frame queueing |
| `llm` | `LLMService \| LLMSwitcher` | Yes | LLM service instance or switcher |
| `context_aggregator` | `Any` | Yes | Context aggregator for updating user context |
| `context_strategy` | `Optional[ContextStrategyConfig]` | No | Context management strategy (defaults to `APPEND`) |
| `transport` | `Optional[BaseTransport]` | No | Transport for communication |
| `global_functions` | `Optional[List]` | No | Functions available at every node |

The initialization process prepares the manager for operation, supporting both modern dynamic flows and legacy static configurations:

```mermaid
flowchart TD
    Init["FlowManager.__init__()"]
    CheckConfig{"flow_config provided?"}
    StaticMode["Static Mode\n- Set _nodes from config\n- Set _initial_node"]
    DynamicMode["Dynamic Mode\n- Empty _nodes dict\n- _initial_node = None"]
    CreateComponents["Create Components\n- ActionManager\n- LLMAdapter"]
    SetDefaults["Set Defaults\n- _context_strategy\n- state dict\n- _current_functions set"]
    
    Init --> CheckConfig
    CheckConfig -->|Yes| StaticMode
    CheckConfig -->|No| DynamicMode
    StaticMode --> CreateComponents
    DynamicMode --> CreateComponents
    CreateComponents --> SetDefaults
```

Sources: [src/pipecat_flows/manager.py:88-128](), [src/pipecat_flows/manager.py:114-115]()

## Node Management System

The `FlowManager` manages conversation nodes through the `set_node_from_config()` (dynamic) or `set_node()` (static) methods, which eventually call the internal `_set_node()` logic.

### Node Transition Lifecycle

```mermaid
sequenceDiagram
    participant Client
    participant FM as FlowManager
    participant AM as ActionManager
    participant LLM as LLMService
    participant CA as ContextAggregator
    
    Client->>FM: "set_node_from_config(node_config)"
    FM->>AM: "clear_deferred_post_actions()"
    FM->>AM: "execute_actions(pre_actions)"
    FM->>FM: "prepare_node_messages()"
    FM->>FM: "register functions and create tools"
    FM->>FM: "_update_llm_context(messages, tools)"
    FM->>CA: "queue_frames([LLMMessagesFrame, LLMSetToolsFrame])"
    FM->>AM: "execute_actions(post_actions)"
    FM->>Client: "transition complete"
```

The transition process coordinates several operations in sequence:

1. **Pre-actions**: Executes any configured `pre_actions` via `ActionManager` before context update. [src/pipecat_flows/manager.py:738-742]()
2. **Message preparation**: Combines `role_message` (preferred string field) and `task_messages`. [src/pipecat_flows/manager.py:776-808]()
3. **Function registration**: Registers node-specific functions and combines them with `global_functions`. [src/pipecat_flows/manager.py:810-825]()
4. **Context update**: Updates LLM context with new messages and available functions using the configured `ContextStrategy`. [src/pipecat_flows/manager.py:645-713]()
5. **LLM triggering**: Queues an `LLMRunFrame` to trigger completion in the new node. [src/pipecat_flows/manager.py:864-865]()
6. **Post-actions**: Executes `post_actions` after the context has been updated. [src/pipecat_flows/manager.py:867-871]()

Sources: [src/pipecat_flows/manager.py:720-872](), [src/pipecat_flows/manager.py:508-535]()

## Function Registration and Handling

The `FlowManager` automatically registers function handlers with the LLM service and manages function call execution. It supports standard `FlowsFunctionSchema` and "Direct Functions" decorated with `@flows_direct_function`.

### Function Registration Process

```mermaid
graph TD
    FuncConfig["Function Configuration"]
    CheckDirect{"Is FlowsDirectFunction?"}
    WrapDirect["FlowsDirectFunctionWrapper"]
    CheckSchema{"Is FlowsFunctionSchema?"}
    Convert["_adapter.convert_to_function_schema()"]
    Extract["Extract handler, transition info"]
    CreateTransition["_create_transition_func()"]
    RegisterLLM["_llm.register_function()"]
    
    FuncConfig --> CheckDirect
    CheckDirect -->|Yes| WrapDirect
    CheckDirect -->|No| CheckSchema
    WrapDirect --> Extract
    CheckSchema -->|No| Convert
    CheckSchema -->|Yes| Extract
    Convert --> Extract
    Extract --> CreateTransition
    CreateTransition --> RegisterLLM
```

The `FlowManager` handles different function types based on their return values:

| Function Type | Behavior | Return Type |
|---------------|----------|-------------|
| **Standard Function** | Executes handler, returns result | `ConsolidatedFunctionResult` |
| **Direct Function** | Signature-extracted schema, auto-wrapped | `FlowsDirectFunction` |

### Function Call Execution Flow

When the LLM calls a registered function, the `FlowManager` orchestrates the execution through transition functions created by `_create_transition_func()`:

```mermaid
sequenceDiagram
    participant LLM
    participant TF as transition_func
    participant FM as FlowManager
    participant Handler
    
    LLM->>TF: "function_call(args)"
    TF->>FM: "_call_handler(handler, args)"
    FM->>Handler: "await handler(args, flow_manager)"
    Handler->>FM: "return result or (result, next_node)"
    FM->>TF: "return result"
    
    alt Transition Requested
        TF->>FM: "set_node_from_config(next_node)"
    else No Transition
        TF->>LLM: "return result to LLM"
    end
```

Sources: [src/pipecat_flows/manager.py:313-507](), [src/pipecat_flows/types.py:122-137]()

## Context Management Strategies

The `FlowManager` provides configurable context management strategies via `ContextStrategyConfig`:

- **`ContextStrategy.APPEND`**: Appends new node messages to existing history using `LLMMessagesAppendFrame`. [src/pipecat_flows/manager.py:694-698]()
- **`ContextStrategy.RESET`**: Clears history and starts fresh with new messages using `LLMMessagesUpdateFrame`. [src/pipecat_flows/manager.py:699-702]()
- **`ContextStrategy.RESET_WITH_SUMMARY`**: (Deprecated) Resets history but prepends an LLM-generated summary of the previous conversation. [src/pipecat_flows/manager.py:659-692]()

### Summary Generation
When using `RESET_WITH_SUMMARY`, the `FlowManager` calls `_adapter.generate_summary()`, which performs a "one-shot" out-of-band inference with the LLM to summarize the current `LLMContext`.

Sources: [src/pipecat_flows/manager.py:645-713](), [src/pipecat_flows/adapters.py:160-189]()

## State Management and Persistence

The `FlowManager` maintains conversation state through several internal mechanisms:

```mermaid
graph TB
    subgraph "FlowManager State"
        GlobalState["state: Dict[str, Any]\n(Persistent shared data)"]
        CurrentNode["_current_node: Optional[str]\n(Active node ID)"]
        CurrentFunctions["_current_functions: Set[str]\n(Active function names)"]
        Initialized["_initialized: bool\n(Setup status)"]
    end
    
    subgraph "Execution State"
        PendingTransition["_pending_transition: Optional[Dict]"]
        ContextStrategy["_context_strategy: ContextStrategyConfig"]
    end
    
    GlobalState -.-> |"Read/Write in handlers"| FM["FlowManager"]
    CurrentNode -.-> |"Determines node config"| FM
    CurrentFunctions -.-> |"Used for cleanup"| FM
```

The `state` dictionary is specifically designed for developers to store arbitrary data (e.g., user preferences, extracted entities) that persists across node transitions.

Sources: [src/pipecat_flows/manager.py:125-127](), [src/pipecat_flows/manager.py:135-163]()

---

# Page: LLM Adapters

# LLM Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pipecat_flows/adapters.py](src/pipecat_flows/adapters.py)
- [src/pipecat_flows/exceptions.py](src/pipecat_flows/exceptions.py)
- [tests/test_adapters.py](tests/test_adapters.py)

</details>



The LLM adapter system provides a unified interface for working with Large Language Model providers by normalizing function schemas and message formats. This abstraction layer enables the `FlowManager` to interact with Pipecat's universal `LLMContext` consistently, handling the translation between flow-specific schemas and the formats required by LLM services. [src/pipecat_flows/adapters.py:7-16]()

## Adapter Architecture

The `LLMAdapter` class serves as the primary normalization engine. It handles the conversion of `FlowsFunctionSchema` objects into standard `ToolsSchema` for the LLM, as well as managing out-of-band summary generation. [src/pipecat_flows/adapters.py:33-39]()

### Key Components

| Component | Role | Code Entity |
|-----------|------|-------------|
| **Function Normalization** | Converts internal flow schemas to standard Pipecat schemas | `LLMAdapter.format_functions` |
| **Summary Generation** | Performs one-shot inference to summarize history | `LLMAdapter.generate_summary` |
| **Message Formatting** | Wraps text in provider-compatible message structures | `LLMAdapter.format_summary_message` |

Sources: [src/pipecat_flows/adapters.py:41-44](), [src/pipecat_flows/adapters.py:79-80](), [src/pipecat_flows/adapters.py:93-97]()

### Data Flow: Function Schema Normalization

This diagram illustrates how the `LLMAdapter` bridges the "Natural Language Space" (where developers define tool descriptions) to the "Code Entity Space" (where `ToolsSchema` objects are passed to the pipeline).

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        desc["Function Description & Properties"]
    end

    subgraph "Pipecat Flows Entities"
        FFS["FlowsFunctionSchema"]
    end

    subgraph "LLM Adapter Logic"
        direction TB
        format["LLMAdapter.format_functions()"]
        loop["Iterate list[FunctionSchema | FlowsFunctionSchema]"]
        convert["Extract name, description, properties, required"]
    end

    subgraph "Pipecat Core Entities"
        TS["ToolsSchema"]
        SFS["FunctionSchema (Standard)"]
    end

    desc --> FFS
    FFS --> format
    format --> loop
    loop --> convert
    convert --> SFS
    SFS --> TS
```
Sources: [src/pipecat_flows/adapters.py:41-78](), [src/pipecat_flows/types.py:30-30]()

## Provider Normalization

The adapter handles the conversion of `FlowsFunctionSchema` (which includes internal flow logic like handlers) into standard `FunctionSchema` objects that the LLM can understand.

### Function Formatting
The `format_functions` method processes a list of function definitions. If a `FlowsFunctionSchema` is provided, the adapter strips the flow-specific metadata (like the `handler`) and retains only the fields required for the LLM tool definition: `name`, `description`, `properties`, and `required`. [src/pipecat_flows/adapters.py:41-78]()

*   **Input**: `list[FunctionSchema | FlowsFunctionSchema]`
*   **Output**: `ToolsSchema` containing `standard_tools` or `NOT_GIVEN` if the list is empty. [src/pipecat_flows/adapters.py:53-77]()

### Summary Generation
For context strategies that require summarization, the adapter provides `generate_summary`. This function performs an "out-of-band" inference, meaning it calls the LLM service directly with a specific summary prompt and the current conversation history, without updating the main pipeline's conversational state. [src/pipecat_flows/adapters.py:93-122]()

```mermaid
sequenceDiagram
    participant FM as FlowManager
    participant LA as LLMAdapter
    participant Ctx as LLMContext
    participant LLM as LLMService

    FM->>LA: generate_summary(llm, prompt, context)
    LA->>Ctx: get_messages()
    Ctx-->>LA: conversation_history
    LA->>LA: Create prompt_messages with 'developer' role
    LA->>LLM: run_inference(summary_context, system_instruction=prompt)
    LLM-->>LA: summary_text
    LA-->>FM: summary_text
```
Sources: [src/pipecat_flows/adapters.py:93-118]()

## Implementation Details

### Message Formatting
The adapter formats generated summaries into a standard developer message structure. This ensures that when a summary is injected back into the context, it follows the OpenAI-style message format expected by Pipecat's context aggregators. [src/pipecat_flows/adapters.py:79-91]()

```python
# Internal format used by format_summary_message
{
    "role": "developer", 
    "content": "Here's a summary of the conversation:\n{summary}"
}
```
Sources: [src/pipecat_flows/adapters.py:91-91]()

### Error Handling
During summary generation, the adapter catches exceptions to prevent flow crashes. If `llm.run_inference` fails (e.g., due to API timeouts or credential issues), the adapter logs the error and returns `None`, allowing the `FlowManager` to decide how to proceed with the context transition. [src/pipecat_flows/adapters.py:120-122]()

Sources: [src/pipecat_flows/adapters.py:120-122]()

---

# Page: ActionManager

# ActionManager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pipecat_flows/actions.py](src/pipecat_flows/actions.py)
- [tests/test_actions.py](tests/test_actions.py)
- [tests/test_helpers.py](tests/test_helpers.py)

</details>



## Purpose and Scope

The `ActionManager` class ([src/pipecat_flows/actions.py:69-69]()) is responsible for managing and executing actions during conversation flows in Pipecat Flows. It handles action registration, sequential execution, timing coordination, and frame-based communication with the Pipecat pipeline. This document covers the internal architecture, execution model, and state tracking mechanisms.

Actions are used to perform side effects during conversations, such as text-to-speech output, database updates, or external API calls ([src/pipecat_flows/actions.py:18-24]()).

**Sources:** [src/pipecat_flows/actions.py:7-24](), [src/pipecat_flows/actions.py:69-86]()

## System Architecture

The `ActionManager` operates as a subsystem within `FlowManager`, coordinating with the Pipecat `PipelineTask` to execute actions at precise moments in the conversation lifecycle.

### ActionManager Integration

Title: ActionManager Internal Components and Pipeline Integration
```mermaid
graph TB
    subgraph FlowManager["FlowManager [src/pipecat_flows/manager.py]"]
        FM_Init["initialize()"]
        FM_Transition["_transition_to()"]
        AM_Ref["ActionManager instance"]
    end
    
    subgraph ActionManager_Internal["ActionManager [src/pipecat_flows/actions.py]"]
        Registry["_action_handlers<br/>Dict[str, Callable]"]
        Executor["execute_actions()"]
        DeferredQueue["_deferred_post_actions<br/>List[ActionConfig]"]
        Counter["_ongoing_actions_count<br/>int"]
        Event["_ongoing_actions_finished_event<br/>asyncio.Event"]
    end
    
    subgraph PipelineTask["PipelineTask [pipecat.pipeline.task]"]
        QueueFrame["queue_frame()"]
        EventHandler["on_frame_reached_downstream"]
        DownstreamFilter["set_reached_downstream_filter()"]
    end
    
    subgraph ControlFrames["Control Frames [src/pipecat_flows/actions.py]"]
        TTSFrame["TTSSpeakFrame"]
        EndFrame["EndFrame"]
        FuncFrame["FunctionActionFrame"]
        FinishedFrame["ActionFinishedFrame"]
        BotStopFrame["BotStoppedSpeakingFrame"]
    end
    
    FM_Init -->|"executes pre_actions"| Executor
    FM_Transition -->|"calls schedule_deferred_post_actions()"| DeferredQueue
    
    AM_Ref --> Registry
    AM_Ref --> Executor
    AM_Ref --> DeferredQueue
    AM_Ref --> Counter
    AM_Ref --> Event
    
    Executor -->|"queues"| TTSFrame
    Executor -->|"queues"| EndFrame
    Executor -->|"queues"| FuncFrame
    Executor -->|"queues"| FinishedFrame
    
    TTSFrame --> QueueFrame
    EndFrame --> QueueFrame
    FuncFrame --> QueueFrame
    FinishedFrame --> QueueFrame
    BotStopFrame --> QueueFrame
    
    EventHandler -->|"observes"| FuncFrame
    EventHandler -->|"observes"| FinishedFrame
    EventHandler -->|"observes"| BotStopFrame
    
    EventHandler -->|"decrements"| Counter
    EventHandler -->|"triggers when count==0"| DeferredQueue
    Counter -->|"when reaches 0"| Event
```

The `ActionManager` is instantiated by `FlowManager` with a `PipelineTask` reference ([src/pipecat_flows/actions.py:88-92]()), allowing it to queue control frames that flow through the Pipecat pipeline. The manager registers a downstream frame observer ([src/pipecat_flows/actions.py:108-128]()) to track action completion.

**Sources:** [src/pipecat_flows/actions.py:69-128](), [src/pipecat_flows/actions.py:88-92]()

### Initialization and Registration

The `ActionManager.__init__()` method ([src/pipecat_flows/actions.py:88-128]()) performs the following setup:

1. Initializes internal state dictionaries and counters ([src/pipecat_flows/actions.py:95-100]()).
2. Registers three built-in action handlers:
   - `"tts_say"` → `_handle_tts_action` ([src/pipecat_flows/actions.py:104]()).
   - `"end_conversation"` → `_handle_end_action` ([src/pipecat_flows/actions.py:105]()).
   - `"function"` → `_handle_function_action` ([src/pipecat_flows/actions.py:106]()).
3. Configures downstream frame observation via `task.set_reached_downstream_filter()` ([src/pipecat_flows/actions.py:109-111]()).
4. Registers the `on_frame_reached_downstream` event handler ([src/pipecat_flows/actions.py:113-128]()).

**Sources:** [src/pipecat_flows/actions.py:88-128]()

## Action Types and Handlers

### Built-in Action Types

| Action Type | Handler Method | Frame(s) Queued | Description |
|-------------|----------------|-----------------|-------------|
| `tts_say` | `_handle_tts_action` | `TTSSpeakFrame`, `ActionFinishedFrame` | Queues text for TTS synthesis |
| `end_conversation` | `_handle_end_action` | `TTSSpeakFrame` (optional), `EndFrame` | Terminates conversation, optionally speaks goodbye |
| `function` | `_handle_function_action` | `FunctionActionFrame` | Queues function for inline execution |

**Sources:** [src/pipecat_flows/actions.py:104-106](), [src/pipecat_flows/actions.py:302-371]()

### tts_say Action

The `_handle_tts_action()` handler ([src/pipecat_flows/actions.py:302-324]()) performs the following sequence:

1. Validates that the action contains a `"text"` field ([src/pipecat_flows/actions.py:308-311]()).
2. Increments `_ongoing_actions_count` ([src/pipecat_flows/actions.py:315]()).
3. Queues `TTSSpeakFrame(text=text)` ([src/pipecat_flows/actions.py:318]()).
4. Queues `ActionFinishedFrame()` ([src/pipecat_flows/actions.py:321]()).

The `ActionFinishedFrame` triggers decrement of the ongoing actions counter when it reaches downstream ([src/pipecat_flows/actions.py:125-127]()).

**Sources:** [src/pipecat_flows/actions.py:302-324]()

### end_conversation Action

The `_handle_end_action()` handler ([src/pipecat_flows/actions.py:326-345]()) implements conversation termination:

1. Increments `_ongoing_actions_count` ([src/pipecat_flows/actions.py:337]()).
2. Optionally queues `TTSSpeakFrame` if action contains `"text"` ([src/pipecat_flows/actions.py:340-341]()).
3. Queues `EndFrame()` ([src/pipecat_flows/actions.py:342]()).
4. Does NOT queue `ActionFinishedFrame` since `EndFrame` prevents downstream delivery ([src/pipecat_flows/actions.py:344-345]()).

The `execute_actions()` method breaks early after encountering `end_conversation` to avoid waiting indefinitely ([src/pipecat_flows/actions.py:219-220]()).

**Sources:** [src/pipecat_flows/actions.py:326-345](), [src/pipecat_flows/actions.py:216-220]()

### function Action

The `_handle_function_action()` handler ([src/pipecat_flows/actions.py:347-371]()) enables inline function execution:

1. Validates that the action contains a `"handler"` field ([src/pipecat_flows/actions.py:358-361]()).
2. Increments `_ongoing_actions_count` ([src/pipecat_flows/actions.py:364]()).
3. Queues `FunctionActionFrame(action=action, function=handler)` ([src/pipecat_flows/actions.py:368]()).
4. Does NOT queue `ActionFinishedFrame` ([src/pipecat_flows/actions.py:370-371]()).

The `FunctionActionFrame` is executed by the `on_frame_reached_downstream` handler ([src/pipecat_flows/actions.py:114-118]()), which:

1. Invokes `frame.function(frame.action, flow_manager)` ([src/pipecat_flows/actions.py:117]()).
2. Decrements `_ongoing_actions_count` upon completion ([src/pipecat_flows/actions.py:118]()).

**Sources:** [src/pipecat_flows/actions.py:347-371](), [src/pipecat_flows/actions.py:114-118]()

### Custom Action Registration

Custom actions can be registered via `_register_action()` ([src/pipecat_flows/actions.py:129-142]()). The handler must be callable and can accept either one or two parameters:

```python
# Legacy single-parameter signature
async def legacy_handler(action: dict):
    pass

# Modern two-parameter signature  
async def modern_handler(action: dict, flow_manager: FlowManager):
    pass
```

Handler signature detection occurs during execution via `inspect.signature(handler)` ([src/pipecat_flows/actions.py:180-188]()).

**Sources:** [src/pipecat_flows/actions.py:129-142](), [tests/test_actions.py:127-143]()

## Execution Model

### Sequential Execution Flow

The `execute_actions()` method ([src/pipecat_flows/actions.py:144-229]()) processes actions sequentially with sophisticated wait logic:

Title: Action Execution State Machine
```mermaid
stateDiagram-v2
    [*] --> ValidateActions: execute_actions(actions)
    
    ValidateActions --> CheckEmpty: Check if actions is None or empty
    CheckEmpty --> [*]: Return immediately
    CheckEmpty --> IterateActions: Non-empty
    
    state IterateActions {
        [*] --> GetAction
        GetAction --> ValidateType: Extract action['type']
        ValidateType --> LookupHandler: Validate handler exists
        LookupHandler --> DetermineWait: Handler found
        
        state DetermineWait {
            [*] --> InspectPrevious
            InspectPrevious --> WaitForOngoing: previous='tts_say' AND upcoming not in whitelist
            InspectPrevious --> WaitForOngoing: previous='function'
            InspectPrevious --> NoWait: Otherwise
            WaitForOngoing --> [*]
            NoWait --> [*]
        }
        
        DetermineWait --> InspectSignature: Wait complete
        
        state InspectSignature {
            [*] --> CheckArgCount
            CheckArgCount --> TwoParam: len(sig.parameters) > 1
            CheckArgCount --> OneParam: len(sig.parameters) == 1
            TwoParam --> [*]
            OneParam --> [*]
        }
        
        InspectSignature --> InvokeHandler
        
        state InvokeHandler {
            [*] --> CheckAsync
            CheckAsync --> AwaitHandler: iscoroutinefunction
            CheckAsync --> CallHandler: Regular function
            AwaitHandler --> [*]
            CallHandler --> [*]
        }
        
        InvokeHandler --> RecordType: Success
        InvokeHandler --> DecrementCount: Error
        DecrementCount --> RaiseError
        RaiseError --> [*]
        
        RecordType --> CheckEndConversation
        CheckEndConversation --> Break: type='end_conversation'
        CheckEndConversation --> GetAction: Continue
    }
    
    IterateActions --> FinalWait: All actions processed
    FinalWait --> [*]
```

**Sources:** [src/pipecat_flows/actions.py:144-229]()

### Wait Logic Decision Matrix

The `_maybe_wait_for_ongoing_actions_to_finish()` method ([src/pipecat_flows/actions.py:250-300]()) implements the following wait logic:

| Previous Action | Upcoming Action | Wait? | Reason |
|----------------|-----------------|-------|--------|
| `tts_say` | `tts_say` | No | Effect at same pipeline point |
| `tts_say` | `end_conversation` | No | Effect later in pipeline |
| `tts_say` | `function` | No | Effect later in pipeline |
| `tts_say` | None (end of sequence) | **Yes** | Next action may have earlier effect |
| `tts_say` | Custom action | **Yes** | Unknown effect location |
| `function` | Any | **Yes** | Function may take time to execute |
| Custom action | Any | No | Legacy behavior for compatibility |
| None (first action) | Any | No | Nothing to wait for |

The wait is implemented by awaiting `_ongoing_actions_finished_event` ([src/pipecat_flows/actions.py:299-300]()), which is set when `_ongoing_actions_count` reaches zero ([src/pipecat_flows/actions.py:381-383]()).

**Sources:** [src/pipecat_flows/actions.py:250-300](), [src/pipecat_flows/actions.py:264-297]()

### Reference Counting Mechanism

Title: Action Completion Tracking
```mermaid
graph LR
    subgraph ActionExecution["Action Execution [src/pipecat_flows/actions.py]"]
        IncrementCount["_increment_ongoing_actions_count()"]
        ExecuteAction["Execute Action Handler"]
        QueueFrames["Queue Control Frames"]
    end
    
    subgraph StateTracking["State Tracking"]
        Counter["_ongoing_actions_count"]
        Event["_ongoing_actions_finished_event"]
    end
    
    subgraph DownstreamObserver["on_frame_reached_downstream"]
        ObserveFinished["Observe ActionFinishedFrame"]
        ObserveFunction["Observe FunctionActionFrame"]
        DecrementCount["_decrement_ongoing_actions_count()"]
    end
    
    IncrementCount -->|"count++"| Counter
    IncrementCount -->|"if count==1: clear()"| Event
    ExecuteAction --> QueueFrames
    
    QueueFrames -->|"ActionFinishedFrame"| ObserveFinished
    QueueFrames -->|"FunctionActionFrame"| ObserveFunction
    
    ObserveFinished -->|"triggers"| DecrementCount
    ObserveFunction -->|"after execution"| DecrementCount
    
    DecrementCount -->|"count--"| Counter
    DecrementCount -->|"if count==0: set()"| Event
    
    Event -->|"when set"| IncrementCount
```

The reference counting system tracks ongoing actions via two mechanisms:

1. **Increment** ([src/pipecat_flows/actions.py:373-377]()): When an action starts, increment `_ongoing_actions_count` and clear the event if this is the first action.
2. **Decrement** ([src/pipecat_flows/actions.py:379-383]()): When an action completes, decrement the counter and set the event if count reaches zero.

This enables precise coordination of action sequencing and deferred post-action execution.

**Sources:** [src/pipecat_flows/actions.py:373-383](), [src/pipecat_flows/actions.py:98-100]()

## Deferred Post-Actions

### Timing Guarantee System

Deferred post-actions ([src/pipecat_flows/actions.py:231-248]()) execute after the LLM completes its response turn, ensuring proper sequencing:

Title: Deferred Post-Action Execution Sequence
```mermaid
sequenceDiagram
    participant FM as FlowManager [src/pipecat_flows/manager.py]
    participant AM as ActionManager [src/pipecat_flows/actions.py]
    participant Task as PipelineTask
    participant Pipeline as Pipeline
    participant Observer as on_frame_reached_downstream
    
    Note over FM: Node transition occurs
    FM->>AM: schedule_deferred_post_actions(post_actions)
    AM->>AM: Store in _deferred_post_actions
    
    Note over FM: LLM processing begins
    FM->>Task: LLM generates response
    Task->>Pipeline: Queue response frames
    
    Note over Pipeline: Response completes
    Pipeline->>Observer: BotStoppedSpeakingFrame reaches downstream
    
    Observer->>Observer: Check _ongoing_actions_count == 0
    
    alt No ongoing actions
        Observer->>AM: _execute_deferred_post_actions()
        AM->>AM: Retrieve _deferred_post_actions
        AM->>AM: Clear _deferred_post_actions
        AM->>AM: execute_actions(actions)
    else Ongoing actions exist
        Observer->>Observer: Wait (action still processing)
    end
```

The `BotStoppedSpeakingFrame` observation ([src/pipecat_flows/actions.py:119-124]()) triggers deferred post-action execution only if `_ongoing_actions_count == 0`, ensuring that any pre-actions or in-flight actions complete before post-actions begin.

**Sources:** [src/pipecat_flows/actions.py:231-248](), [src/pipecat_flows/actions.py:119-124]()

### Scheduling Interface

| Method | Purpose | Called By |
|--------|---------|-----------|
| `schedule_deferred_post_actions(post_actions)` | Store post-actions for deferred execution | `FlowManager._transition_to()` |
| `clear_deferred_post_actions()` | Clear scheduled post-actions | `FlowManager` (cleanup scenarios) |
| `_execute_deferred_post_actions()` | Execute stored post-actions | `on_frame_reached_downstream` handler |

**Sources:** [src/pipecat_flows/actions.py:231-248]()

## Frame-Based Communication

### Control Frame Types

The `ActionManager` defines two custom control frames ([src/pipecat_flows/actions.py:49-66]()):

```python
@dataclass
class FunctionActionFrame(ControlFrame):
    """Frame containing a function action to be executed."""
    action: dict
    function: FlowActionHandler

@dataclass
class ActionFinishedFrame(ControlFrame):
    """Frame indicating that an action has completed execution."""
    pass
```

These frames flow through the Pipecat pipeline and are observed downstream to coordinate action completion.

**Sources:** [src/pipecat_flows/actions.py:49-66]()

### Frame Flow Architecture

Title: Frame Routing and Observation Flow
```mermaid
graph TB
    subgraph ActionHandlers["Action Handlers [src/pipecat_flows/actions.py]"]
        TTSHandler["_handle_tts_action()"]
        EndHandler["_handle_end_action()"]
        FuncHandler["_handle_function_action()"]
    end
    
    subgraph FrameQueue["PipelineTask.queue_frame()"]
        QueueOp["Enqueue Frame"]
    end
    
    subgraph PipelineFlow["Pipeline Processing"]
        TTSProcessor["TTS Service"]
        TransportOut["Transport Output"]
        DownstreamEnd["Pipeline End"]
    end
    
    subgraph FrameObserver["Downstream Observer [src/pipecat_flows/actions.py]"]
        FilterCheck["Reached Downstream Filter"]
        EventDispatch["on_frame_reached_downstream"]
        ActionRouter["Route by Frame Type"]
    end
    
    TTSHandler -->|"TTSSpeakFrame"| QueueOp
    TTSHandler -->|"ActionFinishedFrame"| QueueOp
    EndHandler -->|"TTSSpeakFrame (optional)"| QueueOp
    EndHandler -->|"EndFrame"| QueueOp
    FuncHandler -->|"FunctionActionFrame"| QueueOp
    
    QueueOp --> TTSProcessor
    TTSProcessor --> TransportOut
    TransportOut --> DownstreamEnd
    
    DownstreamEnd --> FilterCheck
    FilterCheck -->|"FunctionActionFrame<br/>ActionFinishedFrame<br/>BotStoppedSpeakingFrame"| EventDispatch
    
    EventDispatch --> ActionRouter
    
    ActionRouter -->|"FunctionActionFrame"| FuncExec["Execute function<br/>Decrement count"]
    ActionRouter -->|"ActionFinishedFrame"| FinishedHandler["Decrement count"]
    ActionRouter -->|"BotStoppedSpeakingFrame"| BotStopHandler["Execute deferred post-actions<br/>(if count==0)"]
```

The downstream filter is configured during initialization ([src/pipecat_flows/actions.py:109-111]()):

```python
task.set_reached_downstream_filter(
    (ActionFinishedFrame, FunctionActionFrame, BotStoppedSpeakingFrame)
)
```

**Sources:** [src/pipecat_flows/actions.py:109-128](), [src/pipecat_flows/actions.py:302-371]()

## Error Handling

### Validation and Error Propagation

The `execute_actions()` method implements multiple validation layers:

1. **Action Type Validation** ([src/pipecat_flows/actions.py:161-163]()):
   ```python
   action_type = action.get("type")
   if not action_type:
       raise ActionError("Action missing required 'type' field")
   ```

2. **Handler Existence Validation** ([src/pipecat_flows/actions.py:165-167]()):
   ```python
   handler = self._action_handlers.get(action_type)
   if not handler:
       raise ActionError(f"No handler registered for action type: {action_type}")
   ```

3. **Execution Error Handling** ([src/pipecat_flows/actions.py:221-225]()):
   - Captures exceptions during handler invocation.
   - Reverts `_ongoing_actions_count` increment if action fails.
   - Re-raises as `ActionError` with context.

**Sources:** [src/pipecat_flows/actions.py:161-225](), [src/pipecat_flows/exceptions.py:42-42]()

### Field Validation in Built-in Handlers

Each built-in handler validates its required fields:

- `_handle_tts_action()`: Validates `"text"` field presence ([src/pipecat_flows/actions.py:308-311]()).
- `_handle_function_action()`: Validates `"handler"` field presence ([src/pipecat_flows/actions.py:358-361]()).

Missing required fields are logged but do not raise exceptions, preventing action execution but allowing the flow to continue ([src/pipecat_flows/actions.py:310](), [src/pipecat_flows/actions.py:360]()).

**Sources:** [src/pipecat_flows/actions.py:302-371]()

## Testing Infrastructure

The test suite ([tests/test_actions.py]()) provides comprehensive coverage using `unittest.IsolatedAsyncioTestCase` ([tests/test_actions.py:36]()) for async testing support.

### Mock Task Creation

The `make_mock_task()` helper ([tests/test_helpers.py:32-57]()) creates a properly-wired mock that:

1. Simulates frame delivery to downstream observers ([tests/test_helpers.py:38-41]()).
2. Registers the `on_frame_reached_downstream` event handler ([tests/test_helpers.py:48-55]()).
3. Mocks `set_reached_downstream_filter()` ([tests/test_helpers.py:46]()).

This prevents action execution from hanging during tests by ensuring frames trigger the completion handlers.

**Sources:** [tests/test_helpers.py:32-57](), [tests/test_actions.py:59-68]()

### Test Coverage Areas

| Test Category | Test Methods | Coverage Area |
|--------------|--------------|---------------|
| Initialization | `test_initialization` | Handler registration verification |
| Built-in Actions | `test_tts_action`, `test_end_conversation_action`, `test_end_conversation_with_goodbye` | Built-in handler execution |
| Function Actions | `test_function_actions` | Sequential function execution timing |
| Handler Signatures | `test_action_handler_signatures` | Legacy vs modern signature support |
| Validation | `test_invalid_action`, `test_register_invalid_handler` | Error handling |
| Sequencing | `test_multiple_actions` | Action ordering |
| Edge Cases | `test_none_or_empty_actions`, `test_action_error_handling` | Null/error scenarios |

**Sources:** [tests/test_actions.py:70-217]()

---

# Page: Direct Functions System

# Direct Functions System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pipecat_flows/__init__.py](src/pipecat_flows/__init__.py)
- [src/pipecat_flows/types.py](src/pipecat_flows/types.py)
- [tests/test_flows_direct_functions.py](tests/test_flows_direct_functions.py)

</details>



The Direct Functions System provides automatic metadata extraction from Python function signatures and docstrings, enabling developers to define conversational flow functions using native Python syntax without manually specifying schemas. This system is implemented primarily through the `FlowsDirectFunctionWrapper` class.

For information about defining functions using explicit schemas, see [Functions and Handlers](). For details on function registration and execution within FlowManager, see [FlowManager]().

## Overview

The Direct Functions System allows functions to be passed directly to `NodeConfig` as callables, where they are automatically analyzed to generate function schemas for LLM tool calling. This eliminates boilerplate while maintaining type safety and documentation.

### Natural Language to Code Entity Mapping: Input Processing

The following diagram shows how different input types (Natural Language descriptions in code) are transformed into code entities used by the `FlowManager`.

```mermaid
graph TB
    subgraph "Input Space (Code Definitions)"
        DirectFunc["@flows_direct_function<br/>async def my_func(...)"]
        ExplicitSchema["FlowsFunctionSchema<br/>(dataclass)"]
        ProviderDict["Provider Dict<br/>(OpenAI/Anthropic format)"]
    end
    
    subgraph "Transformation Entities"
        Wrapper["FlowsDirectFunctionWrapper"]
        Adapter["LLMAdapter subclasses"]
    end
    
    subgraph "Unified Code Entities"
        FunctionSchema["FunctionSchema"]
        FlowManager["FlowManager._set_node()"]
    end
    
    DirectFunc -->|"wrapped by"| Wrapper
    ExplicitSchema -->|"contains"| FunctionSchema
    ProviderDict -->|"normalized by"| Adapter
    
    Wrapper -->|"to_function_schema()"| FunctionSchema
    Adapter -->|"to_standard_format()"| FunctionSchema
    
    FunctionSchema -->|"registered in"| FlowManager
```

Sources: [src/pipecat_flows/types.py:300-344](), [src/pipecat_flows/manager.py:807-841]()

## FlowsDirectFunction Protocol

The `FlowsDirectFunction` type alias defines the expected signature for direct functions. Functions must conform to this pattern to be used as direct functions.

### Signature Requirements

```python
async def function_name(
    flow_manager: FlowManager,
    # ... additional parameters
) -> ConsolidatedFunctionResult:
    """Function description."""
    # Implementation
    return result, next_node
```

**Key Requirements:**
- Must be `async` (coroutine function) [src/pipecat_flows/types.py:150-152]()
- First parameter must be named `flow_manager` with type `FlowManager` [src/pipecat_flows/types.py:150-152]()
- Must return a `ConsolidatedFunctionResult` tuple: `(result, next_node)` [src/pipecat_flows/types.py:81-92]()
  - `result` is `Any` (JSON-serializable value delivered to the LLM)
  - `next_node` is `NodeConfig | None` (the configuration for the next state)

Sources: [src/pipecat_flows/types.py:81-92](), [src/pipecat_flows/types.py:138-162](), [tests/test_flows_direct_functions.py:22-23]()

### The @flows_direct_function Decorator

The `@flows_direct_function` decorator is a convenience tool that marks a function as a direct function. While not strictly required (the `FlowManager` checks for callables), it provides explicit intent and can be used for IDE support.

Sources: [src/pipecat_flows/types.py:37-38]()

## FlowsDirectFunctionWrapper Class

The `FlowsDirectFunctionWrapper` class wraps a direct function and extracts its metadata to generate a `FunctionSchema` suitable for LLM tool calling. It inherits from Pipecat's `BaseDirectFunctionWrapper`.

### Class Methods and Logic

| Method | Purpose | Implementation Detail |
|--------|---------|-----------------------|
| `__init__(function)` | Wraps function and extracts metadata | Calls `validate_function` and sets up schema extraction. [src/pipecat_flows/types.py:310-318]() |
| `validate_function(function)` | Validates function signature | Checks `inspect.iscoroutinefunction` and parameter names. [src/pipecat_flows/types.py:320-332]() |
| `special_first_param_name()` | Returns expected first parameter name | Returns `"flow_manager"`. [src/pipecat_flows/types.py:334-336]() |
| `invoke(args, flow_manager)` | Executes wrapped function | Unpacks `args` and injects `flow_manager`. [src/pipecat_flows/types.py:338-344]() |

Sources: [src/pipecat_flows/types.py:310-344](), [tests/test_flows_direct_functions.py:238-260]()

## Metadata Extraction Process

The extraction process bridges the gap between Python code entities (signatures, docstrings) and the JSON Schema required by LLMs.

### Extraction Flow

```mermaid
graph TB
    subgraph "Python Entity Space"
        FuncObj["Function Object"]
        Signature["inspect.signature()"]
        Docstring["__doc__"]
    end
    
    subgraph "Extraction Logic"
        NameExt["__name__"]
        DescExt["Docstring Parser"]
        TypeExt["Annotation Parser"]
        ReqExt["Default Value Check"]
    end
    
    subgraph "LLM Schema Space"
        JSONName["name: string"]
        JSONDesc["description: string"]
        JSONProps["properties: object"]
        JSONReq["required: array"]
    end
    
    FuncObj --> NameExt
    FuncObj --> Signature
    FuncObj --> Docstring
    
    NameExt --> JSONName
    Docstring --> DescExt
    DescExt --> JSONDesc
    
    Signature --> TypeExt
    TypeExt --> JSONProps
    
    Signature --> ReqExt
    ReqExt --> JSONReq
```

Sources: [src/pipecat_flows/types.py:300-344](), [tests/test_flows_direct_functions.py:18-215]()

### Supported Type Conversions

The system automatically maps Python type hints to JSON Schema types using the underlying Pipecat adapter logic:

| Python Type | JSON Schema Type | Source Example |
|-------------|------------------|----------------|
| `str` | `{"type": "string"}` | [tests/test_flows_direct_functions.py:81]() |
| `int` | `{"type": "integer"}` | [tests/test_flows_direct_functions.py:82]() |
| `float` | `{"type": "number"}` | [tests/test_flows_direct_functions.py:83]() |
| `list[str]` | `{"type": "array", "items": {"type": "string"}}` | [tests/test_flows_direct_functions.py:100]() |
| `dict[str, str]` | `{"type": "object", "additionalProperties": {"type": "string"}}` | [tests/test_flows_direct_functions.py:106]() |
| `float | None` | `{"anyOf": [{"type": "number"}, {"type": "null"}]}` | [tests/test_flows_direct_functions.py:83]() |
| `TypedDict` | `{"type": "object", "properties": {...}}` | [tests/test_flows_direct_functions.py:134-148]() |

Sources: [tests/test_flows_direct_functions.py:61-149]()

### Required Fields and Docstrings

- **Required Fields**: Parameters without default values in the signature are added to the `required` list in the JSON schema. [tests/test_flows_direct_functions.py:151-181]()
- **Descriptions**: Descriptions for individual parameters are parsed from the docstring. [tests/test_flows_direct_functions.py:182-215]()

## Registration and Invocation Lifecycle

The `FlowManager` manages the lifecycle of direct functions from node entry to LLM tool call execution.

### Execution Flow

```mermaid
sequenceDiagram
    participant FM as FlowManager
    participant W as FlowsDirectFunctionWrapper
    participant F as Wrapped Python Function
    
    FM->>FM: _set_node(NodeConfig)
    FM->>W: __init__(function)
    W->>W: validate_function()
    W->>W: to_function_schema()
    FM->>FM: _register_function(schema)
    
    Note over FM: LLM Tool Call Received
    
    FM->>W: invoke(arguments, self)
    W->>F: function(flow_manager=self, **arguments)
    F-->>W: return (result, next_node)
    W-->>FM: return (result, next_node)
    FM->>FM: handle_transition(next_node)
```

Sources: [src/pipecat_flows/manager.py:807-841](), [src/pipecat_flows/manager.py:466-569](), [src/pipecat_flows/types.py:334-344]()

### Handling Results and Transitions

When a direct function returns, the `FlowManager` processes the result in `_create_transition_func`:

1. **Unpacking**: The return value is unpacked as `result, next_node`. [src/pipecat_flows/manager.py:513-519]()
2. **Validation**: The system verifies that direct functions returned a tuple. If a single value is returned instead of a tuple, an `InvalidFunctionError` is raised. [src/pipecat_flows/manager.py:521-524]()
3. **State Updates**: The `result` is passed back to the LLM. If `None` is returned as the result, `FlowManager` substitutes an acknowledgement result. [src/pipecat_flows/types.py:91-92]()
4. **Navigation**: If `next_node` is provided (as a `NodeConfig`), the `FlowManager` initiates a transition. [src/pipecat_flows/manager.py:532-536]()

Sources: [src/pipecat_flows/manager.py:506-536](), [src/pipecat_flows/types.py:81-92]()

## Validation Rules

The `FlowsDirectFunctionWrapper.validate_function` method enforces the following rules:

1. **Async Only**: The function must be defined with `async def`. [src/pipecat_flows/types.py:322-324]()
2. **Parameter Count**: The function must have at least one parameter. [src/pipecat_flows/types.py:326-328]()
3. **First Parameter Name**: The first parameter must be named `flow_manager`. [src/pipecat_flows/types.py:330-332]()

Failure to meet these requirements results in an `InvalidFunctionError`. [src/pipecat_flows/types.py:320-332]()

Sources: [src/pipecat_flows/types.py:320-332](), [tests/test_flows_direct_functions.py:217-236]()

---

# Page: Flow Patterns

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

# Page: Dynamic Flows

# Dynamic Flows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/food_ordering.py](examples/food_ordering.py)
- [src/pipecat_flows/manager.py](src/pipecat_flows/manager.py)

</details>



Dynamic flows enable conversation paths to be determined at runtime through function handlers that return `NodeConfig` objects. Unlike deprecated static flows that require predefined node configurations, dynamic flows construct the conversation graph on-the-fly based on runtime data, user input, and business logic.

For information about the deprecated static flow pattern, see [Static Flows (Deprecated)](). For details on function patterns used in both flow types, see [Consolidated Functions]() and [Global Functions]().

## Overview

Dynamic flows are the recommended approach for building conversational AI applications with Pipecat Flows. The system operates without a `flow_config` parameter, instead receiving an initial `NodeConfig` via `FlowManager.initialize()` and subsequent nodes through function handler return values.

**Key characteristics:**

| Feature | Dynamic Flows | Static Flows (Deprecated) |
|---------|---------------|---------------------------|
| Configuration | Runtime `NodeConfig` objects | Predefined `FlowConfig` dictionary |
| Node definitions | Created on-demand by functions | All defined upfront |
| Transition logic | Embedded in function handlers | Separate `transition_to` or `transition_callback` |
| Flexibility | High - paths determined by runtime data | Low - fixed graph structure |
| Initialization | `initialize(initial_node)` | `initialize()` with `flow_config` in constructor |

Sources: [src/pipecat_flows/manager.py:12-16](), [src/pipecat_flows/manager.py:313-371]()

## Initialization Pattern

Dynamic flows require two steps: instantiating `FlowManager` without a `flow_config`, then calling `initialize()` with the starting node.

**FlowManager Initialization Lifecycle**

```mermaid
graph LR
    subgraph "Initialization Space"
        CreateFM["FlowManager(task, llm, ...)<br/>(no flow_config)"]
        CreateNode["create_initial_node()"]
        Initialize["FlowManager.initialize(initial_node)"]
    end

    subgraph "Code Entity Space"
        FM_Class["class FlowManager"]
        Node_Config["class NodeConfig"]
        Set_Node["_set_node()"]
    end

    CreateFM -.-> FM_Class
    CreateNode -.-> Node_Config
    Initialize -.-> Set_Node
    
    CreateFM --> CreateNode
    CreateNode --> Initialize
```

Sources: [src/pipecat_flows/manager.py:88-111](), [src/pipecat_flows/manager.py:339-370](), [examples/food_ordering.py:101-144]()

The typical initialization sequence:

1. **Instantiate FlowManager** without `flow_config` parameter [src/pipecat_flows/manager.py:88-111]().
2. **Create initial node** using a factory function that returns `NodeConfig` [examples/food_ordering.py:101-144]().
3. **Call initialize()** with the initial node in an event handler [src/pipecat_flows/manager.py:339-370]().

```python
# Step 1: Create FlowManager (no flow_config)
flow_manager = FlowManager(
    task=task,
    llm=llm,
    context_aggregator=context_aggregator,
    transport=transport,
)

# Step 2 & 3: Initialize with starting node
@transport.event_handler("on_client_connected")
async def on_client_connected(transport, client):
    await flow_manager.initialize(create_initial_node())
```

The `initialize()` method [src/pipecat_flows/manager.py:339-370]() checks if `flow_config` was provided (static mode) or if an `initial_node` argument exists (dynamic mode), then calls `_set_node()` to activate the first node.

Sources: [src/pipecat_flows/manager.py:313-371](), [examples/food_ordering.py:101-144]()

## Node Configuration Structure

Each node in a dynamic flow is defined by a `NodeConfig` class instance [src/pipecat_flows/types.py:347-404]():

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `task_messages` | `List[dict]` | Yes | Messages defining the node's task/objective |
| `name` | `str` | No | Debug identifier (auto-generated UUID if omitted) |
| `role_message` | `str` | No | Bot personality/role definition (preferred) |
| `functions` | `List[...]` | No | Available functions for this node |
| `pre_actions` | `List[ActionConfig]` | No | Actions executed before LLM inference |
| `post_actions` | `List[ActionConfig]` | No | Actions executed after LLM response |
| `context_strategy` | `ContextStrategyConfig` | No | How to manage conversation history |

Sources: [src/pipecat_flows/types.py:347-404](), [examples/food_ordering.py:128-144]()

## Function Handler Return Values

The core mechanism of dynamic flows is **consolidated function handlers** that return tuples specifying both the function result and the next node.

**Dynamic Transition Execution Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTalk["User: 'I want pizza'"]
        BotThink["LLM decides to call choose_pizza"]
    end

    subgraph "Code Entity Space"
        Handler["async def choose_pizza()"]
        ResultTuple["returns (None, create_pizza_node())"]
        FM["FlowManager._execute_transition()"]
        SetNode["FlowManager._set_node()"]
    end

    UserTalk --> BotThink
    BotThink --> Handler
    Handler --> ResultTuple
    ResultTuple --> FM
    FM --> SetNode
```

Sources: [src/pipecat_flows/manager.py:496-569](), [src/pipecat_flows/manager.py:585-619](), [examples/food_ordering.py:104-106]()

**Return Value Types**

The `ConsolidatedFunctionResult` type [src/pipecat_flows/types.py:93-101]() defines the return signature:

```python
ConsolidatedFunctionResult = Tuple[
    Any,                             # Function execution result (formerly FlowResult)
    Optional[Union[NodeConfig, str]] # Next node (NodeConfig for dynamic, str for static)
]
```

**Handler Signature Patterns**

Function handlers support three signature patterns [src/pipecat_flows/manager.py:434-465]():

1. **No parameters**: `async def handler() -> ConsolidatedFunctionResult`
2. **Args only**: `async def handler(args: FlowArgs) -> ConsolidatedFunctionResult`
3. **Args and FlowManager**: `async def handler(args: FlowArgs, flow_manager: FlowManager) -> ConsolidatedFunctionResult`

The third pattern is recommended as it provides access to `flow_manager.state` [src/pipecat_flows/manager.py:172-208]().

Sources: [src/pipecat_flows/manager.py:434-465](), [src/pipecat_flows/types.py:93-101]()

## Edge Functions vs Node Functions

The `FlowManager` distinguishes between two function types based on their return values [src/pipecat_flows/manager.py:534-560]():

**Edge Functions** - Trigger state transitions
- Return a non-None `next_node` in the tuple [src/pipecat_flows/manager.py:542-544]().
- Store transition info in `_pending_transition` [src/pipecat_flows/manager.py:545-548]().
- Set `run_llm=False` in function result properties to prevent immediate re-prompting before transition [src/pipecat_flows/manager.py:553-555]().

**Node Functions** - Execute within current state  
- Return `None` as `next_node` in the tuple [src/pipecat_flows/manager.py:557]().
- Continue in the current node after execution.
- Set `run_llm=True` in function result properties [src/pipecat_flows/manager.py:558-560]().

Sources: [src/pipecat_flows/manager.py:534-560](), [src/pipecat_flows/manager.py:571-584]()

## Node Transition Execution

When an edge function returns a `NodeConfig`, the transition occurs through a coordinated sequence managed by `FlowManager`.

```mermaid
sequenceDiagram
    participant LLM
    participant Handler as "Function Handler"
    participant TFunc as "transition_func wrapper"
    participant FM as "FlowManager"
    participant Context as "Context Aggregator"
    
    LLM->>TFunc: Invoke function
    TFunc->>Handler: Call handler
    Handler-->>TFunc: (result, next_node)
    
    alt next_node exists (Edge Function)
        TFunc->>FM: Store in _pending_transition
        TFunc->>LLM: result_callback(run_llm=False)
        LLM->>Context: Update context
        Context->>FM: on_context_updated callback
        FM->>FM: _check_and_execute_transition()
        FM->>FM: _execute_transition()
        FM->>FM: _set_node(next_node)
    else next_node is None (Node Function)
        TFunc->>LLM: result_callback(run_llm=True)
        LLM->>LLM: Process result immediately
    end
```

Sources: [src/pipecat_flows/manager.py:496-569](), [src/pipecat_flows/manager.py:571-619]()

The `_execute_transition()` method [src/pipecat_flows/manager.py:585-619]() handles the dynamic case by extracting the node name via `get_or_generate_node_name()` [src/pipecat_flows/types.py:406-416]() and calling `_set_node(node_name, node_config)`.

Sources: [src/pipecat_flows/manager.py:585-619](), [src/pipecat_flows/types.py:406-416]()

## Direct Functions

Direct functions enable automatic metadata extraction from function signatures and docstrings, eliminating the need for explicit `FlowsFunctionSchema` definitions.

**Metadata Extraction Process**

The `FlowsDirectFunctionWrapper` class [src/pipecat_flows/types.py:300-345]() extends `BaseDirectFunctionWrapper` to:

1. Validate the function signature and first parameter name [src/pipecat_flows/types.py:313-324]().
2. Extract parameter types and default values via `inspect.signature()` [src/pipecat_flows/types.py:326-330]().
3. Parse docstring for description and parameter documentation [src/pipecat_flows/types.py:332-336]().
4. Generate a `FunctionSchema` with complete metadata [src/pipecat_flows/types.py:338-343]().

The wrapper is created during node setup [src/pipecat_flows/manager.py:807-817]() when a callable (not `FlowsFunctionSchema`) is encountered in the `functions` list.

Sources: [src/pipecat_flows/types.py:300-345](), [src/pipecat_flows/manager.py:796-841]()

## State Management

Dynamic flows maintain conversational state through the `FlowManager.state` property [src/pipecat_flows/manager.py:172-208](), a persistent dictionary accessible across all nodes and function handlers.

```python
async def select_pizza_order(
    args: FlowArgs, flow_manager: FlowManager
) -> tuple[PizzaOrderResult, NodeConfig]:
    # Write to state
    flow_manager.state["order"] = {
        "type": "pizza",
        "size": args["size"],
        "price": price,
    }
    return result, create_confirmation_node()
```

Sources: [src/pipecat_flows/manager.py:172-208](), [examples/food_ordering.py:163-169]()

## Runtime Decision Making

Dynamic flows excel at runtime branching based on function results or external system responses.

**Branching Pattern Example**

```python
async def select_sushi_order(
    args: FlowArgs, flow_manager: FlowManager
) -> tuple[SushiOrderResult, NodeConfig]:
    # Logic to decide next node based on runtime data
    if args["count"] > 20:
        return result, create_large_order_node()
    return result, create_confirmation_node()
```

Sources: [examples/food_ordering.py:215-245]()

## Context Strategy Configuration

Dynamic flows can configure how conversation history is managed during node transitions using `ContextStrategyConfig` [src/pipecat_flows/types.py:207-241]().

| Strategy | Behavior |
|----------|----------|
| `APPEND` | Add new messages to existing context (Default) [src/pipecat_flows/types.py:201](). |
| `RESET` | Clear context and start fresh with new messages [src/pipecat_flows/types.py:202](). |
| `RESET_WITH_SUMMARY` | Clear context but include LLM-generated summary (Deprecated) [src/pipecat_flows/types.py:203](). |

The context strategy is applied during node transitions in `_update_llm_context()` [src/pipecat_flows/manager.py:895-996](), which calls the adapter's `apply_context_strategy()` method.

Sources: [src/pipecat_flows/manager.py:895-996](), [src/pipecat_flows/types.py:207-241]()

---

# Page: Consolidated Functions

# Consolidated Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [examples/quickstart/hello_world.py](examples/quickstart/hello_world.py)
- [src/pipecat_flows/types.py](src/pipecat_flows/types.py)

</details>



Consolidated functions are the modern pattern for implementing function handlers in Pipecat Flows. They unify function execution and state transition logic by returning a tuple containing both the function result and the next node to transition to. This pattern replaces the deprecated `transition_to` and `transition_callback` approaches, providing a clearer and more explicit way to control conversation flow.

## Overview

The consolidated function pattern was introduced to provide a single, unified return type for all function handlers. A consolidated function handler returns a tuple of `(result, next_node)` where:
- `result` is the function execution outcome (delivered to the LLM).
- `next_node` is an optional `NodeConfig` (for dynamic flows) or node name string (for deprecated static flows).

As of **v1.1.0**, the return types have been widened to align with Pipecat's core `FunctionCallResultCallback` contract, which accepts `Any` for the result slot [CHANGELOG.md:14-23]().

Sources: [src/pipecat_flows/types.py:81-92](), [src/pipecat_flows/manager.py:505-528]()

## The Consolidated Function Return Type

### ConsolidatedFunctionResult Type Definition

```mermaid
graph TD
    ConsolidatedFunctionResult["ConsolidatedFunctionResult<br/>tuple[Any, 'NodeConfig | None']"]
    
    ConsolidatedFunctionResult --> ResultComponent["First Element:<br/>Any"]
    ConsolidatedFunctionResult --> NextNodeComponent["Second Element:<br/>Optional[NodeConfig]"]
    
    ResultComponent --> WorkResult["Any JSON-serializable value<br/>(e.g. str, dict, int)"]
    ResultComponent --> NoneResult["None<br/>(FlowManager substitutes acknowledgement)"]
    
    NextNodeComponent --> DynamicNode["NodeConfig<br/>(Dynamic transition)"]
    NextNodeComponent --> NoTransition["None<br/>(Stay in current node)"]
```

Sources: [src/pipecat_flows/types.py:81-92]()

The `ConsolidatedFunctionResult` type is defined as [src/pipecat_flows/types.py:81]():

```python
ConsolidatedFunctionResult = tuple[Any, "NodeConfig | None"]
```

This type allows for four distinct patterns:

| Result | Next Node | Pattern | Use Case |
|--------|-----------|---------|----------|
| `Any` | `NodeConfig` | Full consolidated | Function does work and specifies next node |
| `Any` | `None` | Work-only | Function does work, stays in current node |
| `None` | `NodeConfig` | Transition-only | Function only determines next node |
| `None` | `None` | Acknowledgment | Function acknowledges call without work or transition |

Sources: [src/pipecat_flows/types.py:81-92](), [src/pipecat_flows/manager.py:505-528]()

## Handler Signatures and Deprecations

In **v1.1.0**, several handler shapes were deprecated in favor of a modern, unified signature.

### Modern Signature
The preferred handler signature is `FlowFunctionHandler`, which receives both arguments and the `FlowManager` instance [src/pipecat_flows/types.py:121-131]():
```python
async def handler(args: FlowArgs, flow_manager: FlowManager) -> Any | ConsolidatedFunctionResult:
    ...
```

### Deprecated Signatures
- **ZeroArgFunctionHandler**: `async def handler() -> Awaitable[Any]` [src/pipecat_flows/types.py:94-104]().
- **LegacyFunctionHandler**: `async def handler(args: FlowArgs) -> Awaitable[Any]` [src/pipecat_flows/types.py:106-119]().

A `DeprecationWarning` is emitted once per `FlowManager` instance the first time a deprecated shape is invoked [CHANGELOG.md:40-47]().

### FlowResult Deprecation
`FlowResult` (a `TypedDict` with `status` and `error`) is **deprecated** and will be removed in 2.0.0 [CHANGELOG.md:27-32](). Developers should return any JSON-serializable value or define their own `TypedDict` for structured results [src/pipecat_flows/types.py:40-49]().

Sources: [CHANGELOG.md:14-47](), [src/pipecat_flows/types.py:40-135]()

## Implementation Details

The `FlowManager` processes consolidated function results through a coordinated sequence that determines whether the function triggers a state transition.

### Processing Consolidated Results

```mermaid
sequenceDiagram
    participant LLM as "LLM Service"
    participant TransFunc as "_create_transition_func"
    participant Handler as "handler function"
    participant CallHandler as "_call_handler"
    participant Manager as "FlowManager"
    
    LLM->>TransFunc: Function invoked
    TransFunc->>CallHandler: Invoke handler
    CallHandler->>Handler: Execute with args/flow_manager
    Handler->>CallHandler: Return result or tuple
    
    alt Returns tuple
        CallHandler->>TransFunc: (result, next_node)
        TransFunc->>TransFunc: Extract result and next_node
        Note over TransFunc: If result is None,<br/>use acknowledged_result
    else Returns single value
        CallHandler->>TransFunc: result only
        TransFunc->>TransFunc: Set next_node = None
    end
    
    TransFunc->>TransFunc: Determine is_edge_function
    Note over TransFunc: Edge if next_node set
    
    alt Edge Function
        TransFunc->>Manager: Store in _pending_transition
        TransFunc->>LLM: result_callback(run_llm=False)
    else Node Function
        TransFunc->>LLM: result_callback(run_llm=True)
    end
```

Sources: [src/pipecat_flows/manager.py:496-568]()

The `FlowManager._create_transition_func` method processes consolidated results:

1. **Handler Invocation** - Calls the handler using `_call_handler` with signature detection [src/pipecat_flows/manager.py:501]().
2. **Tuple Detection** - Checks if return value is a tuple using `isinstance(handler_response, tuple)` [src/pipecat_flows/manager.py:505]().
3. **Component Extraction** - For tuples, extracts `(result, next_node)` [src/pipecat_flows/manager.py:506]().
4. **Fallback Results** - If result is `None`, uses `{"status": "acknowledged"}` [src/pipecat_flows/manager.py:514-516]().
5. **Edge Detection** - Determines if function is an edge function based on `next_node` [src/pipecat_flows/manager.py:527-531]().
6. **Transition Coordination** - Stores transition info in `_pending_transition` for edge functions [src/pipecat_flows/manager.py:534-542]().

Sources: [src/pipecat_flows/manager.py:496-568]()

### Transition Execution Coordination

The transition coordination process ensures all function calls complete before executing transitions:

1. **Pending Storage** - Edge function results stored in `_pending_transition` [src/pipecat_flows/manager.py:534-542]().
2. **Context Update** - Result callback invoked with `run_llm=False` and `on_context_updated=self._check_and_execute_transition` [src/pipecat_flows/manager.py:551-556]().
3. **Completion Check** - `_check_and_execute_transition` verifies no functions in progress using `assistant_aggregator.has_function_calls_in_progress` [src/pipecat_flows/manager.py:573-575]().
4. **Transition Execution** - `_execute_transition` processes the stored transition info [src/pipecat_flows/manager.py:587-619]().

Sources: [src/pipecat_flows/manager.py:534-619]()

## Usage Examples

### Full Consolidated Function (Dynamic Flow)

A function that both performs work and specifies the next node.

```python
async def record_favorite_color_and_set_next_node(
    args: FlowArgs, flow_manager: FlowManager
) -> tuple[str, NodeConfig]:
    """Function handler that records the color then sets the next node."""
    color = args["color"]
    print(f"Your favorite color is: {color}")
    return color, create_end_node()
```

Sources: [examples/quickstart/hello_world.py:92-101]()

### Work-Only Function (No Transition)

A function that performs work but does not trigger a transition. The result is added to the LLM context and execution continues in the current node.

```python
async def log_user_action(args: FlowArgs, flow_manager: FlowManager) -> tuple[dict, None]:
    """Log user action without changing conversation state."""
    action = args["action"]
    # ... perform logging ...
    return {"status": "logged"}, None
```

Sources: [src/pipecat_flows/manager.py:505-528]()

### Consolidated Direct Function

Direct functions wrapped by `FlowsDirectFunctionWrapper` enforce the consolidated pattern. They must return a tuple and will raise an error if they don't [src/pipecat_flows/manager.py:520-524]().

```python
@flows_direct_function()
async def collect_reservation(
    flow_manager: FlowManager,
    date: str
) -> tuple[str, NodeConfig]:
    """Collect reservation details and proceed to confirmation."""
    return f"Reserved for {date}", create_confirmation_node()
```

Sources: [src/pipecat_flows/types.py:138-162](), [src/pipecat_flows/manager.py:520-524]()

---

# Page: Global Functions

# Global Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/food_ordering.py](examples/food_ordering.py)
- [src/pipecat_flows/manager.py](src/pipecat_flows/manager.py)

</details>



Global functions are a core feature of Pipecat Flows that allow developers to define utility functions available at every node in a conversation flow. This mechanism centralizes common logic, such as checking status, asking for help, or canceling a process, without requiring manual registration in every `NodeConfig`.

---

## Overview

When initializing the `FlowManager`, developers can provide a list of functions via the `global_functions` parameter. These functions are automatically merged with node-specific functions whenever a node transition occurs.

**Key Technical Attributes:**
- **Persistent Availability**: Registered once during `FlowManager.__init__` [src/pipecat_flows/manager.py:123-123]().
- **Automatic Merging**: The `FlowManager` combines these with `NodeConfig.functions` during the internal `_register_functions` call [src/pipecat_flows/manager.py:539-555]().
- **Unified Interface**: Supports both `FlowsFunctionSchema` objects and `@flows_direct_function` decorated handlers [src/pipecat_flows/manager.py:107-110]().

**Sources:** [src/pipecat_flows/manager.py:88-111](), [src/pipecat_flows/manager.py:539-555]()

---

## Implementation and Data Flow

The `FlowManager` maintains a internal list of global functions that act as a baseline for the LLM's toolset.

### Registration Logic

When a node becomes active, the `FlowManager` performs the following sequence:
1. Clears current function registrations [src/pipecat_flows/manager.py:540-540]().
2. Iterates through `_global_functions` [src/pipecat_flows/manager.py:543-543]().
3. Iterates through the current `NodeConfig.functions` [src/pipecat_flows/manager.py:549-549]().
4. Uses the `LLMAdapter` to convert these into provider-specific schemas (e.g., OpenAI Tools) [src/pipecat_flows/manager.py:551-551]().

```mermaid
graph TD
    subgraph "FlowManager Initialization"
        FM_INIT["FlowManager.__init__(global_functions=...)"]
        STORE["Store in self._global_functions"]
    end

    subgraph "Node Transition (set_node)"
        TRIGGER["_set_node_from_config(node)"]
        REG_FUNC["_register_functions(node_functions)"]
        
        subgraph "Function Merging Loop"
            LOOP_GLOBAL["For func in self._global_functions"]
            LOOP_NODE["For func in node_functions"]
            ADAPTER["LLMAdapter.convert_to_function_schema()"]
        end
    end

    subgraph "LLM Tool Update"
        LLM_FRAME["LLMSetToolsFrame"]
        LLM_SERVICE["LLMService.register_function()"]
    end

    FM_INIT --> STORE
    STORE --> TRIGGER
    TRIGGER --> REG_FUNC
    REG_FUNC --> LOOP_GLOBAL
    LOOP_GLOBAL --> LOOP_NODE
    LOOP_NODE --> ADAPTER
    ADAPTER --> LLM_FRAME
    LLM_FRAME --> LLM_SERVICE
```
**Diagram: Merging Global and Node-Specific Functions**

**Sources:** [src/pipecat_flows/manager.py:123-123](), [src/pipecat_flows/manager.py:539-555](), [src/pipecat_flows/manager.py:569-583]()

---

## Defining Global Functions

Global functions follow the same signature requirements as node-specific functions. They are typically implemented as "Node Functions" (functions that return `None` for the next node) rather than "Edge Functions" (which trigger transitions).

### Pattern: The Utility Handler
Utility functions often interact with the `flow_manager.state` or external APIs but do not move the conversation to a new state.

```python
async def get_delivery_estimate(args: FlowArgs, flow_manager: FlowManager) -> tuple[dict, None]:
    """Provide delivery estimate information."""
    # Logic to calculate time
    estimate = {"time": "30-45 minutes"}
    # Returning None as the second element keeps the user in the current NodeConfig
    return estimate, None
```

**Sources:** [examples/food_ordering.py:236-241](), [src/pipecat_flows/manager.py:60-65]()

### Pattern: Global Transitions
In some cases, a global function *can* trigger a transition, such as a "start_over" function available everywhere.

```python
async def restart_conversation(args: FlowArgs, flow_manager: FlowManager) -> tuple[None, NodeConfig]:
    """Restart the entire flow from the beginning."""
    flow_manager.state.clear()
    return None, create_initial_node()
```

**Sources:** [examples/food_ordering.py:104-106](), [src/pipecat_flows/manager.py:135-163]()

---

## Code Entity Mapping

The following diagram maps the high-level concept of Global Functions to the specific classes and methods in the `pipecat-flows` codebase.

```mermaid
classDiagram
    class FlowManager {
        +list _global_functions
        +_register_functions(node_functions)
        +_handle_function_call(function_name, args)
    }
    class FlowsFunctionSchema {
        +str name
        +str description
        +dict properties
        +Callable handler
    }
    class FlowsDirectFunctionWrapper {
        +get_metadata(func)
        +process_result(result)
    }
    class LLMAdapter {
        +convert_to_function_schema(flow_func)
    }

    FlowManager o-- FlowsFunctionSchema : stores
    FlowManager o-- FlowsDirectFunctionWrapper : wraps
    FlowManager ..> LLMAdapter : uses for registration
```
**Diagram: Global Function Code Entities**

**Sources:** [src/pipecat_flows/manager.py:77-123](), [src/pipecat_flows/types.py:114-142](), [src/pipecat_flows/manager.py:115-115]()

---

## Comparison with Node-Specific Functions

| Feature | Global Functions | Node-Specific Functions |
| :--- | :--- | :--- |
| **Registration** | Passed to `FlowManager` constructor | Defined in `NodeConfig.functions` |
| **Lifecycle** | Persistent across all nodes | Destroyed/Recreated on transition |
| **Conflict Resolution** | Node functions can override global ones if names match | Takes precedence over global functions |
| **Primary Use Case** | Utilities (Help, Cancel, Status) | State-specific logic (Select Pizza, Enter Age) |

**Sources:** [src/pipecat_flows/manager.py:539-555](), [examples/food_ordering.py:143-144](), [examples/food_ordering.py:330-335]()

---

## Best Practices

1. **State Access**: Use `flow_manager.state` within global functions to provide context-aware responses (e.g., "Your current total is...") [src/pipecat_flows/manager.py:135-163]().
2. **Clear Docstrings**: Since global functions are always present, their docstrings must clearly define *when* the LLM should call them to avoid "hallucinated" utility calls.
3. **Return Types**: Always return a `tuple[Any, NodeConfig | None]`. For global utilities, the second element should almost always be `None` to maintain the current conversation context [src/pipecat_flows/manager.py:58-65]().
4. **Avoid Heavy Logic**: Because these are registered frequently, ensure the handlers or the schema generation logic is performant.

**Sources:** [src/pipecat_flows/manager.py:135-163](), [examples/food_ordering.py:171-171](), [examples/food_ordering.py:241-241]()

---

# Page: LLM Provider Integration

# LLM Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [env.example](env.example)
- [examples/README.md](examples/README.md)
- [examples/llm_switching.py](examples/llm_switching.py)
- [src/pipecat_flows/adapters.py](src/pipecat_flows/adapters.py)

</details>



## Purpose and Scope

This page documents how Pipecat Flows integrates with different Large Language Model (LLM) providers through an adapter system. It covers provider initialization, the adapter architecture that normalizes function formats, and runtime provider switching capabilities.

Pipecat Flows uses an `LLMAdapter` to normalize interactions between the flow manager and Pipecat's universal `LLMContext` [src/pipecat_flows/adapters.py:7-16]().

For details on how the adapter system fits into the overall flow execution lifecycle, see [Core Architecture](#3). For details on runtime provider changes, see [LLM Switching](#5.2).

---

## Supported Providers

Pipecat Flows supports multiple LLM providers. All examples in the repository support OpenAI, Anthropic, Google Gemini, and AWS Bedrock to demonstrate cross-platform compatibility [README.md:53-55]().

### Provider Matrix

| Provider | Primary LLM Service | Required Environment Variables |
|----------|---------------------|--------------------------------|
| OpenAI | `OpenAILLMService` | `OPENAI_API_KEY` |
| Anthropic | `AnthropicLLMService` | `ANTHROPIC_API_KEY` |
| Google Gemini | `GoogleLLMService` | `GOOGLE_API_KEY` |
| AWS Bedrock | `AWSBedrockLLMService` | `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION` |

**Sources:** [examples/llm_switching.py:48-53](), [env.example:11-19](), [examples/README.md:74-82]()

---

## Adapter Architecture

The `LLMAdapter` class normalizes function and message formats across different providers [src/pipecat_flows/adapters.py:33-39](). It primarily handles function name extraction, formatting functions into `ToolsSchema`, and summary generation [src/pipecat_flows/adapters.py:11-16]().

### LLM to Code Entity Mapping

The following diagram shows how high-level provider concepts map to internal code entities used by the `LLMAdapter`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Request"]
        FuncDesc["Function Description"]
        ConvSumm["Conversation Summary"]
    end

    subgraph "Code Entity Space"
        FSchema["FlowsFunctionSchema"]
        TSchema["ToolsSchema"]
        LContext["LLMContext"]
        LMsg["LLMContextMessage"]
        Adapter["LLMAdapter"]
    end

    UserIntent --> LContext
    FuncDesc --> FSchema
    FSchema -- "format_functions()" --> TSchema
    ConvSumm -- "format_summary_message()" --> LMsg
    Adapter -- "generate_summary()" --> ConvSumm
    TSchema -- "used in" --> Adapter
```

**Sources:** [src/pipecat_flows/adapters.py:33-44](), [src/pipecat_flows/adapters.py:79-82](), [src/pipecat_flows/types.py:30-30]()

### Core Adapter Interface

| Method | Purpose | Implementation Detail |
|--------|---------|-----------------------|
| `format_functions` | Normalizes function schemas for the LLM | Converts `FlowsFunctionSchema` to standard `FunctionSchema` [src/pipecat_flows/adapters.py:41-78]() |
| `format_summary_message` | Formats text into a developer message | Uses OpenAI-style role: "developer" [src/pipecat_flows/adapters.py:79-91]() |
| `generate_summary` | Out-of-band inference for summarization | Calls `llm.run_inference()` with a temporary context [src/pipecat_flows/adapters.py:93-122]() |

---

## Function Format Normalization

Different LLM providers use different formats for function definitions. The `LLMAdapter` handles the translation between Pipecat Flows' internal schemas and the provider's expected input.

### Normalization Flow

```mermaid
graph LR
    subgraph "Internal Schema"
        FFS["FlowsFunctionSchema"]
    end

    subgraph "Adapter Logic"
        AF["LLMAdapter.format_functions()"]
    end

    subgraph "Pipecat Standard"
        PS["FunctionSchema"]
        TS["ToolsSchema"]
    end

    FFS --> AF
    AF -- "Extract properties" --> PS
    PS -- "Wrap in" --> TS
    TS -- "LLMSetToolsFrame" --> Pipeline["Pipecat Pipeline"]
```

**Sources:** [src/pipecat_flows/adapters.py:41-78](), [src/pipecat_flows/types.py:30-30]()

When `format_functions` is called, it iterates through provided schemas. If it encounters a `FlowsFunctionSchema`, it extracts the `name`, `description`, `properties`, and `required` fields to create a standard Pipecat `FunctionSchema` [src/pipecat_flows/adapters.py:59-69](). If no functions are provided, it returns `NOT_GIVEN` [src/pipecat_flows/adapters.py:53-54]().

---

## Provider-Specific Considerations

While the adapter provides a unified interface, certain behaviors are provider-specific:

*   **Summarization Roles**: Summary messages are formatted as `developer` role messages [src/pipecat_flows/adapters.py:91]().
*   **Context Strategy**: Some providers handle `ContextStrategy.RESET_WITH_SUMMARY` more effectively by utilizing the out-of-band `generate_summary` method which uses `llm.run_inference` [src/pipecat_flows/adapters.py:93-118]().
*   **Switching Guarantees**: When switching providers during a tool call, the switch frame must be pushed `UPSTREAM` from the aggregator to ensure the new LLM receives the tool result [examples/llm_switching.py:110-116]().

For a detailed breakdown of provider quirks and adapter translations, see [Provider-Specific Considerations](#5.3).

---

## Runtime Provider Switching

Pipecat Flows supports dynamic switching between providers (e.g., OpenAI to Anthropic) using the `LLMSwitcher` [examples/llm_switching.py:9-10]().

The `switch_llm` function demonstrates how to trigger this change by pushing a `ManuallySwitchServiceFrame` [examples/llm_switching.py:89-118](). This requires a shared `LLMContext` and an `LLMContextAggregatorPair` to maintain conversation state across different LLM services [examples/llm_switching.py:184-193]().

For implementation details on using `LLMSwitcher`, see [LLM Switching](#5.2).

**Sources:** [examples/llm_switching.py:34-44](), [examples/llm_switching.py:114-116]()

---

# Page: LLM Switching

# LLM Switching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [examples/llm_switching.py](examples/llm_switching.py)

</details>



## Purpose and Scope

This document explains the implementation and usage of runtime LLM provider switching in Pipecat Flows. It details the `LLMSwitcher` service, the technical requirements for universal context, and the specific usage of `ManuallySwitchServiceFrame` within conversational nodes to transition between providers like OpenAI, Anthropic, Google, and AWS Bedrock.

**Sources:** [examples/llm_switching.py:7-25](), [pipecat_flows/manager.py:34-60]()

---

## Overview

The LLM switching system allows a conversation to change its underlying LLM provider at runtime without losing conversation history or breaking function-calling capabilities. This is achieved by using a provider-agnostic `LLMContext` and a specialized `LLMSwitcher` processor that manages multiple `LLMService` instances.

### Key Requirements
1.  **Universal Context**: Applications must use `LLMContext` and `LLMContextAggregatorPair` rather than provider-specific context aggregators [examples/llm_switching.py:185-193]().
2.  **Provider-Agnostic Functions**: Functions must be defined using `FlowsFunctionSchema` or as "Direct Functions" via the `@flows_direct_function` decorator [pipecat_flows/functions.py:25-50]().
3.  **Switcher Processor**: The `LLMSwitcher` must be placed in the pipeline where a single `LLMService` would normally sit [examples/llm_switching.py:204-210]().

**Sources:** [examples/llm_switching.py:179-196](), [pipecat_flows/adapters.py:213-225]()

---

## Architecture

### Component Relationships

The following diagram illustrates how the `FlowManager` interacts with the `LLMSwitcher` and how switching frames flow through the system.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["'Switch to Google'"]
    end

    subgraph "Code Entity Space"
        FM["FlowManager"]
        Switcher["LLMSwitcher"]
        Agg["LLMContextAggregatorPair"]
        OpenAI["OpenAILLMService"]
        Google["GoogleLLMService"]
        SwitchFrame["ManuallySwitchServiceFrame"]
        
        FM -- "initializes" --> Switcher
        FM -- "uses" --> Agg
        Switcher -- "manages" --> OpenAI
        Switcher -- "manages" --> Google
        
        Agg -- "push_frame(UPSTREAM)" --> SwitchFrame
        SwitchFrame -- "targets" --> Switcher
    end

    User -.-> FM
    SwitchFrame -.-> Switcher
```
**Diagram: LLM Switching Architecture**

**Sources:** [examples/llm_switching.py:188-210](), [examples/llm_switching.py:112-114](), [pipecat_flows/manager.py:65-90]()

---

## Implementation Details

### The Universal Adapter

When `FlowManager` detects that a `LLMContextAggregatorPair` is being used, it instantiates a `UniversalLLMAdapter`. This adapter enforces strict rules to ensure compatibility across different LLM providers by normalizing function schemas and context roles.

| Feature | `UniversalLLMAdapter` Behavior |
| :--- | :--- |
| **Function Format** | Rejects provider-specific dicts; requires `FlowsFunctionSchema` [pipecat_flows/adapters.py:213-225](). |
| **Summary Generation** | Uses a standardized prompt format compatible with all universal services [pipecat_flows/adapters.py:663-670](). |
| **Context Management** | Relies on the universal `LLMContext` for message history [pipecat_flows/adapters.py:230-245](). |

**Sources:** [pipecat_flows/adapters.py:213-268](), [pipecat_flows/adapters.py:663-670]()

### Manual Switching Logic

To perform a switch, the application must issue a `ManuallySwitchServiceFrame`. While this can be queued on the `PipelineTask`, doing so during a tool call requires pushing the frame **upstream** from the assistant aggregator [examples/llm_switching.py:112-114](). This ensures the switch is processed by the `LLMSwitcher` before the LLM is invoked with the tool result.

```mermaid
sequenceDiagram
    participant H as Function Handler (switch_llm)
    participant A as LLMContextAggregatorPair (Assistant)
    participant S as LLMSwitcher
    participant L as LLM Service (e.g., GoogleLLMService)

    H->>A: push_frame(ManuallySwitchServiceFrame, UPSTREAM)
    A->>S: Process Switch Frame
    Note over S: Update active_llm
    H->>S: Return SwitchLLMResult
    S->>L: run_inference (New Provider)
```
**Diagram: Upstream Switching Sequence**

**Sources:** [examples/llm_switching.py:102-116](), [pipecat_flows/adapters.py:160-196]()

---

## Example: Switching via Function Handler

The most common pattern is allowing the LLM to trigger its own replacement via a function call.

### Handler Implementation
The handler receives the target LLM name as an argument, identifies the corresponding service object, and pushes the `ManuallySwitchServiceFrame` upstream.

```python
async def switch_llm(flow_manager: FlowManager, llm: str) -> tuple[SwitchLLMResult, None]:
    # Select the new service object based on string argument
    if llm == "OpenAI":
        new_llm = llm_openai
    elif llm == "Google":
        new_llm = llm_google
    
    # Push frame upstream from the assistant aggregator
    await context_aggregator.assistant().push_frame(
        ManuallySwitchServiceFrame(service=new_llm), 
        FrameDirection.UPSTREAM
    )

    return SwitchLLMResult(status="success", message=f"Switched to {llm}"), None
```

**Sources:** [examples/llm_switching.py:87-116]()

### Node Configuration
The `switch_llm` function is registered in the `NodeConfig`. Note that in modern flows (v1.1.0+), function handlers return a tuple of `(result, next_node)` [CHANGELOG.md:14-23]().

```python
def create_main_node() -> NodeConfig:
    return NodeConfig(
        name="main",
        role_message="You are a helpful assistant...",
        functions=[switch_llm, get_current_weather],
    )
```

**Sources:** [examples/llm_switching.py:147-166](), [pipecat_flows/manager.py:150-170]()

---

## Provider Considerations

Different providers have varying requirements for function schemas and message roles. As of v1.0.0, all task messages use the `"role": "developer"` instead of `"role": "user"` to distinguish application instructions from user speech [CHANGELOG.md:72-76]().

| Provider | Universal Context Support |
| :--- | :--- |
| **OpenAI** | Fully supported via `OpenAILLMService` [examples/llm_switching.py:53](). |
| **Google** | Fully supported via `GoogleLLMService` [examples/llm_switching.py:52](). |
| **Anthropic** | Supported via `AnthropicLLMService` [examples/llm_switching.py:48](). |
| **AWS Bedrock** | Supported via `AWSBedrockLLMService` [examples/llm_switching.py:49](). |

**Sources:** [examples/llm_switching.py:47-52](), [CHANGELOG.md:72-76](), [pipecat_flows/adapters.py:213-225]()

---

# Page: Provider-Specific Considerations

# Provider-Specific Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pipecat_flows/adapters.py](src/pipecat_flows/adapters.py)
- [tests/test_context_strategies.py](tests/test_context_strategies.py)

</details>



## Purpose and Scope

This page documents provider-specific quirks, format differences, and adapter-handled translations in Pipecat Flows. Each LLM provider (OpenAI, Anthropic, Google Gemini, AWS Bedrock) has unique requirements for function calling, message formatting, and tool definitions. The adapter system normalizes these differences to provide a consistent interface for the `FlowManager`.

For information about runtime provider switching capabilities, see [LLM Switching](#5.2).

---

## Function Format Differences

Each LLM provider expects function/tool definitions in a different format. The `LLMAdapter` system normalizes these differences by converting between formats internally.

### OpenAI Format

OpenAI uses a nested structure with `type` and `function` fields. The `OpenAIAdapter` handles this as the system's default format. OpenAI format is also used by subclasses like Azure OpenAI, Grok, and Groq via inheritance detection [src/pipecat_flows/adapters.py:691-701]().

**Sources:** [src/pipecat_flows/adapters.py:270-329](), [tests/test_adapters.py:52-101]()

### Anthropic Format

Anthropic uses a flat structure with direct `name` and `input_schema` fields. The `AnthropicAdapter` handles this format [src/pipecat_flows/adapters.py:331-393]() and formats summaries as `user` messages rather than `developer` messages [src/pipecat_flows/adapters.py:349-362]() because Anthropic's message structure treats system context differently.

**Sources:** [src/pipecat_flows/adapters.py:331-393](), [tests/test_adapters.py:166-216]()

### Google Gemini Format

Gemini wraps functions in a `function_declarations` array. The `GeminiAdapter` [src/pipecat_flows/adapters.py:395-555]() has special handling in `format_functions` [src/pipecat_flows/adapters.py:418-501]() that preserves the native format when possible.

**Sources:** [src/pipecat_flows/adapters.py:395-555](), [tests/test_adapters.py:282-337]()

### AWS Bedrock Format

Bedrock supports two formats: a standard format similar to Anthropic and a `toolSpec` format. The `AWSBedrockAdapter` [src/pipecat_flows/adapters.py:557-649]() handles both in its conversion logic [src/pipecat_flows/adapters.py:591-648](), checking for `toolSpec` first.

**Sources:** [src/pipecat_flows/adapters.py:557-649](), [tests/test_adapters.py:409-538]()

---

## Function Format Conversion Flow

The following diagram shows how function definitions flow through the adapter system and get converted to provider-specific formats:

**Diagram: Function Format Conversion Pipeline**

```mermaid
graph TB
    Input["Input Function Definition"]
    
    subgraph "Input Formats"
        DirectFunc["Direct Functions<br/>(FlowsDirectFunctionWrapper)"]
        FlowsSchema["FlowsFunctionSchema"]
        ProviderDict["Provider-Specific Dict<br/>(OpenAI/Anthropic/etc)"]
    end
    
    subgraph "Adapter Layer"
        GetName["get_function_name()<br/>Extract function name"]
        ConvertSchema["convert_to_function_schema()<br/>Normalize to FlowsFunctionSchema"]
        FormatFuncs["format_functions()<br/>Convert to ToolsSchema"]
    end
    
    subgraph "Provider Adapters"
        OpenAIAdapter["OpenAIAdapter<br/>function.name"]
        AnthropicAdapter["AnthropicAdapter<br/>name"]
        GeminiAdapter["GeminiAdapter<br/>function_declarations[0].name"]
        BedrockAdapter["AWSBedrockAdapter<br/>name or toolSpec.name"]
    end
    
    subgraph "Output"
        ToolsSchema["ToolsSchema<br/>(standard_tools)"]
        LLMSetToolsFrame["LLMSetToolsFrame<br/>Sent to LLM"]
    end
    
    Input --> DirectFunc
    Input --> FlowsSchema
    Input --> ProviderDict
    
    DirectFunc --> ConvertSchema
    ProviderDict --> ConvertSchema
    ProviderDict --> GetName
    FlowsSchema --> GetName
    
    ConvertSchema --> FlowsSchema
    
    GetName --> OpenAIAdapter
    GetName --> AnthropicAdapter
    GetName --> GeminiAdapter
    GetName --> BedrockAdapter
    
    FlowsSchema --> FormatFuncs
    ConvertSchema --> FormatFuncs
    
    FormatFuncs --> ToolsSchema
    ToolsSchema --> LLMSetToolsFrame
```

**Sources:** [src/pipecat_flows/adapters.py:34-211](), [src/pipecat_flows/adapters.py:77-141]()

---

## Summary Message Formatting

Context strategies that use `RESET_WITH_SUMMARY` generate summaries and inject them into history. Each provider expects summaries in different message formats:

| Provider | Summary Role | Adapter Method | Reason |
|----------|-------------|----------------|---------|
| OpenAI | `developer` | [adapters.py:288-297]() | OpenAI uses developer role for instructions |
| Anthropic | `user` | [adapters.py:349-362]() | System context treated separately |
| Google Gemini | `user` | [adapters.py:502-515]() | System role limitations |
| AWS Bedrock | `user` | [adapters.py:576-589]() | Anthropic-compatible format |
| Universal | `developer` | [adapters.py:79-91]() | Default OpenAI-style message |

The `format_summary_message()` method is called by `FlowManager` during context strategy application. Summaries trigger `LLMMessagesUpdateFrame` which expects OpenAI-style messages internally, so the adapter must return a compatible format [src/pipecat_flows/adapters.py:91]().

**Sources:** [src/pipecat_flows/adapters.py:79-91](), [src/pipecat_flows/adapters.py:288-297](), [src/pipecat_flows/adapters.py:349-362]()

---

## Adapter Selection and Creation

The `create_adapter()` factory function [src/pipecat_flows/adapters.py:651-713]() selects the correct adapter based on the LLM service type:

**Diagram: Adapter Selection Logic**

```mermaid
graph TD
    CreateAdapter["create_adapter(llm, context_aggregator)"]
    
    CheckUniversal{"context_aggregator<br/>is LLMContextAggregatorPair?"}
    CheckOpenAI{"llm_type ==<br/>'OpenAILLMService'?"}
    CheckAnthropic{"llm_type ==<br/>'AnthropicLLMService'?"}
    CheckGemini{"llm_type ==<br/>'GoogleLLMService'?"}
    CheckBedrock{"llm_type ==<br/>'AWSBedrockLLMService'?"}
    CheckInheritance{"issubclass of<br/>OpenAILLMService?"}
    
    ReturnUniversal["UniversalLLMAdapter"]
    ReturnOpenAI["OpenAIAdapter"]
    ReturnAnthropic["AnthropicAdapter"]
    ReturnGemini["GeminiAdapter"]
    ReturnBedrock["AWSBedrockAdapter"]
    RaiseError["ValueError:<br/>Unsupported LLM type"]
    
    CreateAdapter --> CheckUniversal
    CheckUniversal -->|Yes| ReturnUniversal
    CheckUniversal -->|No| CheckOpenAI
    CheckOpenAI -->|Yes| ReturnOpenAI
    CheckOpenAI -->|No| CheckAnthropic
    CheckAnthropic -->|Yes| ReturnAnthropic
    CheckAnthropic -->|No| CheckGemini
    CheckGemini -->|Yes| ReturnGemini
    CheckGemini -->|No| CheckBedrock
    CheckBedrock -->|Yes| ReturnBedrock
    CheckBedrock -->|No| CheckInheritance
    CheckInheritance -->|Yes| ReturnOpenAI
    CheckInheritance -->|No| RaiseError
```

The factory first checks if `LLMContextAggregatorPair` is in use [src/pipecat_flows/adapters.py:667-670](), which indicates universal context. Otherwise, it performs direct type checks [src/pipecat_flows/adapters.py:672-689]() followed by inheritance checking for OpenAI subclasses [src/pipecat_flows/adapters.py:691-701]().

**Sources:** [src/pipecat_flows/adapters.py:651-713]()

---

## Universal Context Requirements

When using `LLMContextAggregatorPair` for runtime provider switching, the `UniversalLLMAdapter` [src/pipecat_flows/adapters.py:213-268]() enforces stricter requirements:

### Provider-Specific Dictionaries Not Allowed

`UniversalLLMAdapter` raises `RuntimeError` if provider-specific function dictionaries are used [src/pipecat_flows/adapters.py:220-223]():

```python
def _get_function_name_from_dict(self, function_def: dict[str, Any]) -> str:
    raise RuntimeError(
        "Provider-specific function definitions are not supported in flows using universal LLMContext. "
        "Use FlowsFunctionSchemas or direct functions instead."
    )
```

### NOT_GIVEN Instead of Empty List

Universal context expects `NOT_GIVEN` sentinel when no tools are available [src/pipecat_flows/adapters.py:44-54](), rather than an empty list. This is handled in `format_functions` [src/pipecat_flows/adapters.py:225-244]().

**Sources:** [src/pipecat_flows/adapters.py:213-268]()

---

## Flow-Specific Field Handling

Pipecat Flows extends standard function schemas with flow-specific fields (`handler`, `transition_to`, `transition_callback`). These fields are preserved in `FlowsFunctionSchema` but stripped when sending to LLMs to prevent interference with inference:

**Diagram: Flow-Specific Field Processing**

```mermaid
graph LR
    Input["Function Definition<br/>with handler,<br/>transition_to, etc"]
    
    ConvertToSchema["convert_to_function_schema()<br/>Extract all fields<br/>including flow-specific"]
    
    FlowsSchema["FlowsFunctionSchema<br/>name, description, properties,<br/>required, handler,<br/>transition_to,<br/>transition_callback"]
    
    FormatFuncs["format_functions()<br/>Extract only LLM fields"]
    
    StandardSchema["FunctionSchema<br/>name, description,<br/>properties, required<br/>(no flow fields)"]
    
    ToolsSchema["ToolsSchema<br/>Sent to LLM"]
    
    Input --> ConvertToSchema
    ConvertToSchema --> FlowsSchema
    FlowsSchema --> FormatFuncs
    FormatFuncs --> StandardSchema
    StandardSchema --> ToolsSchema
```

The conversion happens in `format_functions` [src/pipecat_flows/adapters.py:59-77]() where `FlowsFunctionSchema` is converted to standard `FunctionSchema`:

```python
if isinstance(func, FlowsFunctionSchema):
    # Extract just the FunctionSchema part for the LLM
    standard_functions.append(
        FunctionSchema(
            name=func.name,
            description=func.description,
            properties=func.properties,
            required=func.required,
        )
    )
```

For Gemini specifically, flow fields are explicitly removed during native dictionary formatting [src/pipecat_flows/adapters.py:469-478]().

**Sources:** [src/pipecat_flows/adapters.py:59-77](), [src/pipecat_flows/adapters.py:469-478]()

---

## Summary Generation Behavior

The `generate_summary()` method [src/pipecat_flows/adapters.py:93-122]() performs out-of-band inference with the LLM to create conversation summaries. 

**Diagram: Summary Generation Flow**

```mermaid
graph TB
    Trigger["Context Strategy:<br/>RESET_WITH_SUMMARY"]
    
    GetContext["Extract conversation<br/>history from context"]
    
    BuildPrompt["Build prompt messages:<br/>1. Developer message with history<br/>2. System instruction with summary_prompt"]
    
    RunInference["llm.run_inference(summary_context)"]
    
    CheckResult{"Summary<br/>generated?"}
    
    FormatMsg["adapter.format_summary_message()<br/>Provider-specific role"]
    
    InjectMsg["Inject into<br/>LLMMessagesUpdateFrame"]
    
    HandleError["Log error,<br/>return None"]
    
    Trigger --> GetContext
    GetContext --> BuildPrompt
    BuildPrompt --> RunInference
    RunInference --> CheckResult
    CheckResult -->|Success| FormatMsg
    CheckResult -->|Error/Timeout| HandleError
    FormatMsg --> InjectMsg
```

The summary prompt is passed as a system instruction [src/pipecat_flows/adapters.py:118](), and the conversation history is included in a developer message [src/pipecat_flows/adapters.py:111-114](). Error handling is graceful [src/pipecat_flows/adapters.py:120-122]() - failures return `None`.

**Sources:** [src/pipecat_flows/adapters.py:93-122](), [tests/test_context_strategies.py:167-195]()

---

# Page: Integration Guide

# Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [env.example](env.example)
- [examples/README.md](examples/README.md)
- [examples/utils.py](examples/utils.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document provides a practical guide for integrating `pipecat-flows` into applications. It covers environment setup, pipeline integration, and transport configuration.

## 6.1 Environment Setup

Setting up a Pipecat Flows project requires managing dependencies for the core framework, specific LLM providers, and media transport services.

### Dependency Management
The project uses `uv` for dependency management [README.md:21-39](). Core dependencies include `pipecat-ai`, `loguru`, and `docstring_parser` [pyproject.toml:21-25](). Development and example-specific dependencies (like specific LLM provider SDKs) are managed via dependency groups [pyproject.toml:31-47]().

### Service Configuration
Applications typically require API keys for three categories of services:
1.  **LLM Providers**: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GOOGLE_API_KEY`, or AWS credentials (for Bedrock) [env.example:8-19]().
2.  **Audio Services**: `DEEPGRAM_API_KEY` (STT) and `CARTESIA_API_KEY` (TTS) [env.example:4-6]().
3.  **Transport**: `DAILY_API_KEY` for WebRTC-based communication [env.example:1-2]().

For details, see [Environment Setup](#6.1).

**Sources:** [pyproject.toml:21-47](), [README.md:21-39](), [env.example:1-19]()

---

## 6.2 Pipeline Integration

Integration centers on connecting the `FlowManager` to a Pipecat `PipelineTask`. The `FlowManager` orchestrates how the LLM interacts with the conversation state defined in `NodeConfig` objects.

### Integration Components
The `FlowManager` requires several Pipecat entities during initialization:
*   **PipelineTask**: The running task managing the frame flow.
*   **LLM Service**: An instance of a provider service like `OpenAILLMService`, `AnthropicLLMService`, or `GoogleLLMService` [examples/utils.py:58-84]().
*   **Context Aggregator**: An `LLMContextAggregatorPair` that manages the shared conversation history.

### Connection to Code Entities
The following diagram bridges the high-level flow concepts to the specific Pipecat classes used in the pipeline.

**Pipeline Entity Mapping**

```mermaid
graph TD
    subgraph "Pipecat Core"
        TASK["PipelineTask"]
        PIPE["Pipeline"]
    end

    subgraph "Flows Integration"
        FM["FlowManager"]
        NODE["NodeConfig"]
        FUNC["FlowsFunctionSchema"]
    end

    subgraph "Context Management"
        AGG["LLMContextAggregatorPair"]
        CTX["LLMContext"]
    end

    FM -- "manages" --> TASK
    FM -- "updates" --> AGG
    AGG -- "wraps" --> CTX
    TASK -- "executes" --> PIPE
    FM -- "loads" --> NODE
    NODE -- "contains" --> FUNC
```

**Sources:** [examples/utils.py:58-120](), [pyproject.toml:21-25]()

### Initialization Pattern
The conversation is typically started within a transport event handler, such as `on_client_connected`, by calling `flow_manager.initialize()` with an initial `NodeConfig`. This sets the starting point for the state machine.

For details, see [Pipeline Integration](#6.2).

---

## 6.3 Transport Configuration

Pipecat Flows supports multiple transport layers, including Daily, Twilio, and standard WebRTC.

### Transport Parameters
Configuration involves setting audio parameters and integrating a Voice Activity Detector (VAD). For voice applications, `SileroVADAnalyzer` is commonly used to detect user speech and trigger LLM processing.

### Transport Logic Flow
This diagram shows how the transport layer interacts with the `FlowManager` and the physical user.

**Transport Interaction Diagram**

```mermaid
graph LR
    subgraph "User Space"
        USER["User Audio"]
    end

    subgraph "Transport Layer"
        TRANS["BaseTransport"]
        VAD["SileroVADAnalyzer"]
    end

    subgraph "Flow Control"
        FM["FlowManager"]
        ACTION["ActionManager"]
    end

    USER <--> TRANS
    TRANS -- "voice activity" --> VAD
    VAD -- "triggers" --> FM
    FM -- "executes actions" --> ACTION
    ACTION -- "sends frames" --> TRANS
```

**Sources:** [examples/README.md:96-129](), [env.example:1-2]()

### Advanced Scenarios
For complex integrations like "Warm Transfers," the `FlowManager` provides access to the underlying transport to perform operations like updating participant permissions or muting remote users [examples/README.md:28-29](). The framework also supports runtime LLM switching via `LLMSwitcher` [examples/README.md:24-24]().

For details, see [Transport Configuration](#6.3).

**Sources:** [examples/README.md:24-29](), [examples/utils.py:17-50]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [env.example](env.example)
- [examples/README.md](examples/README.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document details the dependency management, environment variables, API keys, and `uv`-based setup required to run Pipecat Flows applications. Proper environment configuration is a prerequisite for all applications built on this framework.

## Dependency Management with uv

Pipecat Flows uses [uv](https://github.com/astral-sh/uv) for fast, reliable dependency management. The `uv.lock` file ensures reproducible builds by locking all transitive dependencies with cryptographic hashes.

### Installation Steps

1.  **Install uv** (if not already installed):
    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

2.  **Sync dependencies** from the project root:
    ```bash
    uv sync
    ```

This command reads `pyproject.toml`, resolves dependencies according to `uv.lock`, and creates an isolated virtual environment with all required packages.

### Dependency Resolution

**Dependency Resolution Flow**

```mermaid
graph LR
    pyproject["pyproject.toml<br/>Package metadata"]
    uvlock["uv.lock<br/>Locked dependencies<br/>with hashes"]
    venv["Virtual Environment<br/>.venv/"]
    
    pyproject --> uvlock
    uvlock --> venv
    
    subgraph "Core Dependencies"
        pipecat["pipecat-ai >= 1.0.0, < 2"]
        loguru["loguru ~= 0.7.3"]
        docstring["docstring_parser >= 0.16, < 1"]
    end
    
    uvlock --> pipecat
    uvlock --> loguru
    uvlock --> docstring
```

The `uv.lock` file uses resolution markers to support Python 3.11+ across multiple platforms and architectures.

**Sources:** [pyproject.toml:11-25](), [uv.lock:1-10](), [README.md:21-39]()

## Environment Variables Overview

Pipecat Flows requires various API keys depending on which services your application uses. The framework supports multiple providers for each service type, and these are typically loaded from a `.env` file.

**Environment Variable Loading Flow**

```mermaid
graph TD
    subgraph "Environment Sources"
        envfile[".env file"]
        sysenv["System Environment"]
    end
    
    subgraph "Loading"
        loaddotenv["python-dotenv"]
        osgetenv["os.getenv()"]
    end
    
    subgraph "Service Classes"
        googlellm["GoogleLLMService"]
        openaillm["OpenAILLMService"]
        anthropicllm["AnthropicLLMService"]
        bedrockllm["AWSBedrockLLMService"]
        dailytransport["DailyTransport"]
        cartesia["CartesiaTTSService"]
    end
    
    envfile --> loaddotenv
    sysenv --> osgetenv
    
    loaddotenv --> osgetenv
    
    osgetenv --> |"GOOGLE_API_KEY"| googlellm
    osgetenv --> |"OPENAI_API_KEY"| openaillm
    osgetenv --> |"ANTHROPIC_API_KEY"| anthropicllm
    osgetenv --> |"AWS credentials"| bedrockllm
    osgetenv --> |"DAILY_API_KEY"| dailytransport
    osgetenv --> |"CARTESIA_API_KEY"| cartesia
```

**Sources:** [env.example:1-19](), [pyproject.toml:44-44]()

## API Provider Categories

### LLM Providers

The framework supports multiple LLM providers. Provider selection can be configured via the `LLM_PROVIDER` environment variable in example implementations.

| Provider | Environment Variable | Service Class | Notes |
|----------|---------------------|---------------|-------|
| OpenAI | `OPENAI_API_KEY` | `OpenAILLMService` | Standard GPT models |
| Anthropic | `ANTHROPIC_API_KEY` | `AnthropicLLMService` | Claude models |
| Google | `GOOGLE_API_KEY` | `GoogleLLMService` | Gemini models |
| AWS Bedrock | AWS credentials | `AWSBedrockLLMService` | Requires region and keys |

**AWS Bedrock Authentication**: Uses the AWS credential chain:
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`
- `AWS_REGION` (defaults to `us-west-2` in examples)

**Sources:** [env.example:8-19](), [examples/README.md:79-81]()

### Speech and Transport Services

| Service Type | Provider | Environment Variable | Usage |
|--------------|----------|---------------------|-------|
| TTS | Cartesia | `CARTESIA_API_KEY` | High-quality text-to-speech |
| STT | Deepgram | `DEEPGRAM_API_KEY` | Speech-to-text provider |
| Transport | Daily.co | `DAILY_API_KEY` | WebRTC infrastructure |

**Sources:** [env.example:1-7](), [examples/README.md:74-82]()

## Environment Configuration

### Using .env Files

Create a `.env` file in your project root by copying the example provided in the repository:

```bash
cp env.example .env
```

Edit the `.env` file with your specific API keys.

### Development and Test Setup

For contributors, the project includes development dependency groups for testing and linting.

```bash
# Install development dependencies
uv sync --group dev

# Install pre-commit hooks
uv run pre-commit install
```

**Sources:** [README.md:84-94](), [pyproject.toml:31-47]()

## Environment Verification

### Running Examples

The repository includes a comprehensive set of examples to verify the environment. To run an example with specific provider dependencies:

```bash
# Install specific provider support (e.g., OpenAI and Daily)
uv pip install "pipecat-ai[daily,openai,deepgram,cartesia,silero,examples]"

# Run a verification example
uv run examples/food_ordering.py
```

Open `http://localhost:7860/client` in your browser to interact with the bot and verify that API keys and dependencies are correctly configured.

**Sources:** [examples/README.md:47-51](), [examples/README.md:87-94]()

## Common Issues

### Python Version Mismatch
**Issue**: Installation fails or `uv` reports incompatible versions.
**Solution**: Ensure you are using Python 3.11 or higher as specified in the project requirements.

### Missing Extra Dependencies
**Issue**: `ImportError` when trying to use specific transports or LLMs.
**Solution**: Pipecat uses optional extras. Ensure you have installed the necessary extras for your provider (e.g., `pipecat-ai[openai]`).

**Sources:** [pyproject.toml:11-11](), [examples/README.md:53-62]()

---

# Page: Pipeline Integration

# Pipeline Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/quickstart/hello_world.py](examples/quickstart/hello_world.py)
- [src/pipecat_flows/manager.py](src/pipecat_flows/manager.py)

</details>



This page explains how to integrate `FlowManager` with the Pipecat Pipeline framework. It covers the construction of `Pipeline` and `PipelineTask` objects, initialization of context aggregators, registration of transport event handlers, and the frame-based communication model that enables `FlowManager` to orchestrate conversations.

## Integration Architecture

`FlowManager` operates within the Pipecat Pipeline framework as a high-level orchestration layer. It does not appear directly as a processor in the pipeline list but instead coordinates the `LLMService`, `LLMContextAggregatorPair`, and `BaseTransport` through frame queueing and event handling [src/pipecat_flows/manager.py:78-86]().

### Component Relationships

```mermaid
graph TB
    subgraph "Application Layer"
        BotMain["run_bot()"]
        EventHandlers["Transport Event Handlers<br/>on_client_connected<br/>on_client_disconnected"]
    end
    
    subgraph "Pipecat Pipeline"
        Pipeline["Pipeline"]
        PipelineTask["PipelineTask"]
        
        subgraph "Pipeline Processors"
            TransportInput["transport.input()"]
            STT["STT Service<br/>CartesiaSTTService"]
            UserAggregator["context_aggregator.user()"]
            LLM["LLM Service<br/>GoogleLLMService"]
            TTS["TTS Service<br/>CartesiaTTSService"]
            TransportOutput["transport.output()"]
            AssistantAggregator["context_aggregator.assistant()"]
        end
    end
    
    subgraph "Pipecat Flows Integration"
        FlowManager["FlowManager"]
        ContextAggregator["LLMContextAggregatorPair"]
        LLMContext["LLMContext"]
    end
    
    subgraph "Transport Layer"
        Transport["BaseTransport<br/>DailyTransport"]
    end
    
    BotMain -->|"creates"| Transport
    BotMain -->|"creates"| Pipeline
    BotMain -->|"creates"| PipelineTask
    BotMain -->|"creates"| FlowManager
    
    Pipeline -->|"contains"| TransportInput
    TransportInput --> STT
    STT --> UserAggregator
    UserAggregator --> LLM
    LLM --> TTS
    TTS --> TransportOutput
    TransportOutput --> AssistantAggregator
    
    PipelineTask -->|"runs"| Pipeline
    
    FlowManager -->|"references self._task"| PipelineTask
    FlowManager -->|"references self._llm"| LLM
    FlowManager -->|"references self._context_aggregator"| ContextAggregator
    FlowManager -->|"references self._transport"| Transport
    
    ContextAggregator -->|"wraps"| LLMContext
    ContextAggregator -->|"provides"| UserAggregator
    ContextAggregator -->|"provides"| AssistantAggregator
    
    EventHandlers -->|"registered on"| Transport
    EventHandlers -->|"calls flow_manager.initialize()"| FlowManager
    
    FlowManager -->|"queues frames via self._task.queue_frames()"| PipelineTask
```

**Sources:** [src/pipecat_flows/manager.py:88-123](), [examples/quickstart/hello_world.py:123-169]()

## Pipeline Construction

The pipeline is constructed as a sequence of processors that handle the flow of audio and data between the user and the bot. `FlowManager` interacts with this pipeline primarily by injecting frames into the `PipelineTask` [src/pipecat_flows/manager.py:112-114]().

### Standard Pipeline Structure

| Order | Processor | Purpose |
|-------|-----------|---------|
| 1 | `transport.input()` | Receives audio/data from user |
| 2 | `STTService` | Converts audio to text transcription |
| 3 | `context_aggregator.user()` | Aggregates user messages into `LLMContext` |
| 4 | `LLMService` | Generates responses and handles function calls |
| 5 | `TTSService` | Converts text responses to audio |
| 6 | `transport.output()` | Sends audio/data to user |
| 7 | `context_aggregator.assistant()` | Aggregates assistant messages into `LLMContext` |

**Code Example:**

[examples/quickstart/hello_world.py:142-152]() demonstrates the standard pipeline construction pattern:

```python
    pipeline = Pipeline(
        [
            transport.input(),  # Transport user input
            stt,  # STT
            context_aggregator.user(),  # User responses
            llm,  # LLM
            tts,  # TTS
            transport.output(),  # Transport bot output
            context_aggregator.assistant(),  # Assistant spoken responses
        ]
    )
```

**Sources:** [examples/quickstart/hello_world.py:142-152]()

## Context Aggregator Initialization

The `LLMContextAggregatorPair` manages two separate aggregators: one for user messages and one for assistant messages. `FlowManager` requires a reference to this pair to update the conversation history during node transitions [src/pipecat_flows/manager.py:117]().

### Context Aggregator Logic

```mermaid
graph TB
    subgraph "Context Creation"
        LLMContext["LLMContext<br/>Universal context object"]
        Pair["LLMContextAggregatorPair"]
    end
    
    subgraph "Pipeline Integration"
        UserAgg["context_aggregator.user()"]
        AssistantAgg["context_aggregator.assistant()"]
    end
    
    subgraph "FlowManager Integration"
        FM["FlowManager"]
        ContextRef["self._context_aggregator"]
    end
    
    LLMContext -->|"passed to"| Pair
    Pair -->|"provides"| UserAgg
    Pair -->|"provides"| AssistantAgg
    Pair -->|"passed to"| FM
    FM -->|"stores"| ContextRef
    
    UserAgg -.->|"updates"| LLMContext
    AssistantAgg -.->|"updates"| LLMContext
```

**Initialization Pattern:**

[examples/quickstart/hello_world.py:133-140]() shows the standard initialization:

```python
    context = LLMContext()
    context_aggregator = LLMContextAggregatorPair(
        context,
        user_params=LLMUserAggregatorParams(
            vad_analyzer=SileroVADAnalyzer(),
            filter_incomplete_user_turns=True,
        ),
    )
```

**Sources:** [src/pipecat_flows/manager.py:117](), [examples/quickstart/hello_world.py:133-140]()

## FlowManager Initialization

`FlowManager` is initialized with references to the `PipelineTask`, `LLMService`, and the context aggregator. It can also optionally take a `BaseTransport` to enable actions that interact with transport state [src/pipecat_flows/manager.py:88-111]().

### Constructor Parameters

| Parameter | Type | Role |
|-----------|------|------|
| `task` | `PipelineTask` | Used to queue frames like `LLMMessagesUpdateFrame` [src/pipecat_flows/manager.py:112]() |
| `llm` | `LLMService \| LLMSwitcher` | The LLM provider for inference [src/pipecat_flows/manager.py:113]() |
| `context_aggregator` | `Any` (Pair) | Used to update `LLMContext` [src/pipecat_flows/manager.py:117]() |
| `transport` | `BaseTransport` | Optional; used for transport-specific actions [src/pipecat_flows/manager.py:122]() |
| `global_functions` | `list` | Functions available at every node [src/pipecat_flows/manager.py:123]() |

**Sources:** [src/pipecat_flows/manager.py:88-123](), [examples/quickstart/hello_world.py:164-169]()

## Transport Event Handlers

Transport event handlers bridge the transport lifecycle (e.g., a user joining a Daily room) and `FlowManager` initialization.

### Event Handler Lifecycle

```mermaid
stateDiagram-v2
    [*] --> TransportCreated: "create_transport()"
    TransportCreated --> HandlerRegistration: "@transport.event_handler()"
    HandlerRegistration --> WaitingForConnection: "runner.run(task)"
    
    state WaitingForConnection {
        [*] --> Listening
    }
    
    WaitingForConnection --> ClientConnected: "on_client_connected"
    
    state ClientConnected {
        [*] --> FlowManagerInit: "flow_manager.initialize(initial_node)"
        FlowManagerInit --> ConversationActive
    }
    
    ClientConnected --> ClientDisconnected: "on_client_disconnected"
    
    state ClientDisconnected {
        [*] --> TaskCancel: "task.cancel()"
        TaskCancel --> [*]
    }
```

### Standard Event Handlers

[examples/quickstart/hello_world.py:171-180]() shows the standard event handler pattern:

```python
    @transport.event_handler("on_client_connected")
    async def on_client_connected(transport, client):
        logger.info(f"Client connected")
        # Kick off the conversation.
        await flow_manager.initialize(create_initial_node())

    @transport.event_handler("on_client_disconnected")
    async def on_client_disconnected(transport, client):
        logger.info(f"Client disconnected")
        await task.cancel()
```

**Sources:** [examples/quickstart/hello_world.py:171-180]()

## Frame-Based Communication

`FlowManager` coordinates with the pipeline through Pipecat's frame-based communication system. It uses `PipelineTask.queue_frames()` to push control frames into the pipeline.

### Flow Transition Sequence

When a function handler returns a new `NodeConfig`, `FlowManager` performs the following steps:

1.  **Context Update**: It creates an `LLMMessagesUpdateFrame` (or `LLMMessagesAppendFrame` depending on strategy) to update the LLM's history [src/pipecat_flows/manager.py:38, 417-422]().
2.  **Tool Registration**: It creates an `LLMSetToolsFrame` to update the available functions for the new node [src/pipecat_flows/manager.py:40, 424]().
3.  **Inference Trigger**: It queues an `LLMRunFrame` to prompt the LLM to generate the next response [src/pipecat_flows/manager.py:39, 431]().

```mermaid
sequenceDiagram
    participant FH as "Function Handler"
    participant FM as "FlowManager"
    participant PT as "PipelineTask"
    participant LLM as "LLM Service"
    
    FH->>FM: "Returns (result, next_node)"
    Note over FM: "Prepare transition"
    FM->>PT: "queue_frames([LLMMessagesUpdateFrame])"
    FM->>PT: "queue_frames([LLMSetToolsFrame])"
    Note over FM: "Trigger inference"
    FM->>PT: "queue_frames([LLMRunFrame])"
    PT->>LLM: "Processes Frames"
    LLM-->>PT: "Generates Text/Tool Call"
```

**Sources:** [src/pipecat_flows/manager.py:35-42](), [src/pipecat_flows/manager.py:410-435]()

## Complete Integration Example

This example demonstrates the complete integration pattern from [examples/quickstart/hello_world.py:123-183]().

```python
async def run_bot(transport: BaseTransport, runner_args: RunnerArguments):
    # 1. Initialize Services
    stt = CartesiaSTTService(api_key=os.getenv("CARTESIA_API_KEY", ""))
    tts = CartesiaTTSService(api_key=os.getenv("CARTESIA_API_KEY", ""), ...)
    llm = GoogleLLMService(api_key=os.getenv("GOOGLE_API_KEY", ""))

    # 2. Setup Context
    context = LLMContext()
    context_aggregator = LLMContextAggregatorPair(context, ...)

    # 3. Create Pipeline
    pipeline = Pipeline([
        transport.input(),
        stt,
        context_aggregator.user(),
        llm,
        tts,
        transport.output(),
        context_aggregator.assistant(),
    ])

    # 4. Create Task
    task = PipelineTask(pipeline, ...)

    # 5. Initialize FlowManager
    flow_manager = FlowManager(
        task=task,
        llm=llm,
        context_aggregator=context_aggregator,
        transport=transport,
    )

    # 6. Register Handlers
    @transport.event_handler("on_client_connected")
    async def on_client_connected(transport, client):
        await flow_manager.initialize(create_initial_node())

    # 7. Run
    runner = PipelineRunner(...)
    await runner.run(task)
```

**Sources:** [examples/quickstart/hello_world.py:123-183]()

---

# Page: Transport Configuration

# Transport Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [env.example](env.example)
- [examples/README.md](examples/README.md)
- [examples/utils.py](examples/utils.py)

</details>



This document describes how to configure transport layers for Pipecat Flows applications. Transport layers handle real-time audio input/output between users and the bot. The three primary transport options are Daily (cloud-based WebRTC), Twilio (telephony/WebSocket), and WebRTC (peer-to-peer). This page covers transport parameters, Voice Activity Detection (VAD) configuration, and transport initialization patterns.

For information about integrating the transport with the Pipecat Pipeline and `FlowManager`, see [6.2 Pipeline Integration](). For environment setup and API keys, see [6.1 Environment Setup]().

## Transport Options Overview

Pipecat Flows supports three transport modes, each designed for different deployment scenarios:

| Transport | Use Case | Parameters Class | API Key Required |
|-----------|----------|------------------|------------------|
| `daily` | Cloud-based WebRTC via Daily.co | `DailyParams` | Yes (`DAILY_API_KEY`) |
| `twilio` | Telephony/WebSocket via Twilio | `FastAPIWebsocketParams` | No (configured separately) |
| `webrtc` | Peer-to-peer WebRTC | `TransportParams` | No |

All transport configurations share common parameters for audio input/output control and Voice Activity Detection (VAD).

### Transport Architecture

The following diagram bridges the high-level transport selection to the specific code entities used in the Pipecat runner system.

**Transport System Entity Mapping**
```mermaid
graph TB
    subgraph "Application Layer"
        RunBot["run_bot()<br/>Application Entry Point"]
        TransportParamsDict["transport_params: dict<br/>{transport_type: lambda}"]
    end
    
    subgraph "Pipecat Framework [Code Space]"
        CreateTransport["create_transport()<br/>pipecat.runner.utils"]
        RunnerArgs["RunnerArguments<br/>pipecat.runner.types"]
    end
    
    subgraph "Transport Implementations [Code Space]"
        DailyTransport["DailyTransport<br/>DailyParams"]
        TwilioTransport["FastAPIWebsocketTransport<br/>FastAPIWebsocketParams"]
        WebRTCTransport["BaseTransport<br/>TransportParams"]
    end
    
    subgraph "Common Configuration"
        AudioParams["audio_in_enabled: bool<br/>audio_out_enabled: bool"]
        VADAnalyzer["vad_analyzer: SileroVADAnalyzer<br/>pipecat.audio.vad.silero"]
    end
    
    RunBot -->|"creates"| TransportParamsDict
    RunBot -->|"calls"| CreateTransport
    RunnerArgs -->|"specifies transport type"| CreateTransport
    TransportParamsDict -->|"provides params"| CreateTransport
    
    CreateTransport -->|"daily"| DailyTransport
    CreateTransport -->|"twilio"| TwilioTransport
    CreateTransport -->|"webrtc"| WebRTCTransport
    
    DailyTransport -.->|"configures"| AudioParams
    TwilioTransport -.->|"configures"| AudioParams
    WebRTCTransport -.->|"configures"| AudioParams
    
    DailyTransport -.->|"uses"| VADAnalyzer
    TwilioTransport -.->|"uses"| VADAnalyzer
    WebRTCTransport -.->|"uses"| VADAnalyzer
```

**Sources:** [examples/README.md:96-129](), [env.example:1-2]()

## Transport Parameters Dictionary Pattern

All example applications use a consistent pattern for defining transport parameters: a dictionary mapping transport type strings to parameter constructor lambdas. This pattern enables runtime transport selection via command-line arguments or environment variables.

**Canonical Pattern (from examples):**
```python
transport_params = {
    "daily": lambda: DailyParams(
        audio_in_enabled=True,
        audio_out_enabled=True,
    ),
    "twilio": lambda: FastAPIWebsocketParams(
        audio_in_enabled=True,
        audio_out_enabled=True,
    ),
    "webrtc": lambda: TransportParams(
        audio_in_enabled=True,
        audio_out_enabled=True,
    ),
}
```

The lambdas defer instantiation until `create_transport()` is called, allowing the transport type to be selected at runtime based on `RunnerArguments`.

**Sources:** [examples/README.md:96-129]()

## Daily Transport Configuration

The Daily transport uses Daily.co's cloud infrastructure for WebRTC connections. This is the most common transport for production deployments and is specifically required for advanced features like warm transfers.

**Configuration Example:**
```python
from pipecat.transports.daily.transport import DailyParams

daily_params = DailyParams(
    audio_in_enabled=True,   # Enable audio input from user
    audio_out_enabled=True,  # Enable audio output to user
)
```

**Required Environment Variable:**
- `DAILY_API_KEY`: Daily.co API key.

**Sources:** [examples/README.md:28-29](), [env.example:2](), [examples/README.md:82]()

## Twilio Transport Configuration

The Twilio transport enables telephony integration via WebSocket connections. This transport is used for phone-based conversational AI applications, often requiring a proxy like ngrok for local development.

**Configuration Example:**
```python
from pipecat.transports.websocket.fastapi import FastAPIWebsocketParams

twilio_params = FastAPIWebsocketParams(
    audio_in_enabled=True,
    audio_out_enabled=True,
)
```

**Notes:**
- Uses `FastAPIWebsocketParams` for the underlying WebSocket connection.
- Requires a public proxy URL (e.g., ngrok) to receive callbacks from Twilio.

**Sources:** [examples/README.md:112-128]()

## WebRTC Transport Configuration

The WebRTC transport (specifically `SmallWebRTCTransport` in examples) provides peer-to-peer connectivity without requiring cloud infrastructure or third-party services. This is the simplest transport option for development and testing.

**Configuration Example:**
```python
from pipecat.transports.base_transport import TransportParams

webrtc_params = TransportParams(
    audio_in_enabled=True,
    audio_out_enabled=True,
)
```

**Sources:** [examples/README.md:100-104]()

## Voice Activity Detection (VAD) Configuration

All transport configurations include a VAD analyzer to detect when the user is speaking. This enables natural turn-taking in conversations.

**VAD Entity Interaction**
```mermaid
graph TB
    subgraph "VAD Implementation [Code Space]"
        SileroVAD["SileroVADAnalyzer<br/>pipecat.audio.vad.silero"]
    end
    
    subgraph "VAD Responsibilities"
        Detection["Detect speech start/end"]
        Interruption["Enable interruptions"]
        TurnTaking["Manage conversation turns"]
    end
    
    subgraph "Integration Points [Code Space]"
        Transport["Transport Parameters<br/>DailyParams/TransportParams"]
        Pipeline["PipelineParams<br/>allow_interruptions=True"]
    end
    
    SileroVAD -->|"detects"| Detection
    SileroVAD -->|"enables"| Interruption
    SileroVAD -->|"coordinates"| TurnTaking
    
    Transport -->|"uses"| SileroVAD
    Pipeline -.->|"respects VAD signals"| Interruption
```

**SileroVADAnalyzer Usage:**
```python
from pipecat.audio.vad.silero import SileroVADAnalyzer

vad_analyzer = SileroVADAnalyzer()
```

The Silero VAD model is a neural network-based voice activity detector that:
- Detects speech onset with low latency.
- Distinguishes speech from non-speech audio.
- Triggers interruption handling when the user begins speaking.

**Sources:** [examples/README.md:50-61]()

## Transport Initialization

Transport instances are created through Pipecat's `create_transport()` utility, which selects the appropriate transport based on `RunnerArguments` and applies the corresponding parameters.

**Initialization Sequence**
```mermaid
sequenceDiagram
    participant App as "Application bot()"
    participant CreateTr as "create_transport()"
    participant RunArgs as "RunnerArguments"
    participant ParamsDict as "transport_params"
    participant Transport as "Transport Instance"
    
    App->>CreateTr: create_transport(runner_args, transport_params)
    CreateTr->>RunArgs: Get transport type selection
    RunArgs-->>CreateTr: transport_type: str
    CreateTr->>ParamsDict: Lookup transport_type key
    ParamsDict-->>CreateTr: lambda() constructor
    CreateTr->>ParamsDict: Execute lambda()
    ParamsDict-->>CreateTr: Params instance
    CreateTr->>Transport: Instantiate transport
    Transport-->>CreateTr: transport instance
    CreateTr-->>App: transport: BaseTransport
```

**Initialization Code Pattern:**
```python
# Typically invoked via the Pipecat runner system in examples
# uv run examples/food_ordering.py --transport daily
```

**Sources:** [examples/README.md:106-109](), [examples/README.md:124-128]()

## Transport Event Handlers

After transport initialization, applications must register event handlers to manage connection lifecycle and trigger conversation flow initialization.

**Event Handler Pattern:**
```python
@transport.event_handler("on_client_connected")
async def on_client_connected(transport, client):
    # Kick off the conversation
    await flow_manager.initialize(initial_node)

@transport.event_handler("on_client_disconnected")
async def on_client_disconnected(transport, client):
    await task.cancel()
```

**Event Handler Responsibilities:**

| Event | Handler Actions | Purpose |
|-------|----------------|---------|
| `on_client_connected` | Call `flow_manager.initialize()` | Start the conversation flow when user connects |
| `on_client_disconnected` | Call `task.cancel()` | Clean up pipeline resources |

The `on_client_connected` handler is the integration point where the transport layer connects to the `FlowManager`.

**Sources:** [README.md:7-13](), [examples/README.md:94]()

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/format.yaml](.github/workflows/format.yaml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [README.md](README.md)
- [env.example](env.example)
- [examples/README.md](examples/README.md)
- [examples/quickstart/README.md](examples/quickstart/README.md)

</details>



This document provides an overview of the example applications included in the Pipecat Flows repository. Each example demonstrates specific features and patterns for building conversational AI applications. Detailed walkthroughs of individual examples are available in child pages: [Hello World](#7.1), [Patient Intake Bot](#7.2), [Food Ordering Bot](#7.3), [Restaurant Reservation Bot](#7.4), [Insurance Quote Bot](#7.5), [Warm Transfer Bot](#7.6), and [Podcast Interview Bot](#7.7).

For information about the core concepts used in these examples, see [Core Concepts](#2). For details on integrating these patterns into your own applications, see [Integration Guide](#6).

## Example Application Catalog

The examples directory contains several complete applications demonstrating various Pipecat Flows capabilities. The following table categorizes these examples by complexity and primary features demonstrated:

| Example | File | Primary Features | Complexity |
|---------|------|------------------|------------|
| Hello World | `examples/quickstart/hello_world.py` | Basic node transitions, simple function handlers | Beginner |
| Food Ordering | `examples/food_ordering.py` | Branching flows, `FlowsFunctionSchema`, pre-actions, global functions | Intermediate |
| Restaurant Reservation | `examples/restaurant_reservation.py` | External API integration, conditional branching | Intermediate |
| Restaurant Reservation (Direct) | `examples/restaurant_reservation_direct_functions.py` | Direct function pattern (`@flows_direct_function`) | Intermediate |
| Patient Intake | `examples/patient_intake.py` | Multi-step data collection, context strategies, verification loops | Advanced |
| Podcast Interview | `examples/podcast_interview.py` | Multi-stage dynamic question generation, topic selection | Advanced |
| LLM Switching | `examples/llm_switching.py` | Runtime LLM provider switching with `LLMSwitcher` | Advanced |
| Warm Transfer | `examples/warm_transfer.py` | Call transfer to human agents, participant permissions, hold music | Advanced |

**Sources:** [examples/README.md:13-28](), [examples/quickstart/README.md:42-44]()

## Application Architecture Patterns

All example applications follow a consistent architectural pattern that integrates `FlowManager` with the Pipecat `Pipeline`. The following diagram shows the common components and their relationships:

**Diagram: Common Example Application Architecture**

```mermaid
graph TB
    subgraph "ApplicationEntry"["Application Entry Point"]
        Main["main() or bot()<br/>Runner Entry"]
        Transport["create_transport()<br/>BaseTransport"]
    end
    
    subgraph "ServiceConfig"["Service Configuration"]
        STT["STT Service<br/>DeepgramSTTService or<br/>CartesiaSTTService"]
        TTS["TTS Service<br/>CartesiaTTSService"]
        LLM["LLM Service<br/>create_llm() or<br/>specific provider"]
    end
    
    subgraph "PipecatPipeline"["Pipecat Pipeline"]
        Pipeline["Pipeline([<br/>transport.input(),<br/>stt,<br/>context_aggregator.user(),<br/>llm,<br/>tts,<br/>transport.output(),<br/>context_aggregator.assistant()<br/>])"]
        Task["PipelineTask<br/>params=PipelineParams"]
        Context["LLMContext +<br/>LLMContextAggregatorPair"]
    end
    
    subgraph "FlowManagement"["Flow Management"]
        FlowMgr["FlowManager(<br/>task, llm,<br/>context_aggregator,<br/>transport<br/>)"]
        InitialNode["create_initial_node()<br/>Returns NodeConfig"]
        NodeFuncs["Node Creation Functions<br/>create_*_node()"]
        Handlers["Function Handlers<br/>async def handler(args, flow_manager)"]
    end
    
    subgraph "EventHandlers"["Event Handlers"]
        OnConnect["@transport.event_handler<br/>on_client_connected"]
        OnDisconnect["@transport.event_handler<br/>on_client_disconnected"]
    end
    
    Main --> Transport
    Main --> STT
    Main --> TTS
    Main --> LLM
    
    STT --> Pipeline
    TTS --> Pipeline
    LLM --> Pipeline
    Context --> Pipeline
    Transport --> Pipeline
    
    Pipeline --> Task
    
    Task --> FlowMgr
    LLM --> FlowMgr
    Context --> FlowMgr
    Transport --> FlowMgr
    
    OnConnect --> FlowMgr
    OnConnect -.->|"flow_manager.initialize()"| InitialNode
    OnDisconnect -.->|"task.cancel()"| Task
    
    InitialNode --> NodeFuncs
    NodeFuncs --> Handlers
    Handlers -.->|"return (result, next_node)"| NodeFuncs
```

**Sources:** [examples/quickstart/README.md:26-31](), [examples/README.md:96-129]()

## Function Registration Patterns

Examples demonstrate two primary approaches for defining and registering functions with nodes: explicit schema definition using `FlowsFunctionSchema` and direct function registration.

**Diagram: Function Pattern Implementations**

```mermaid
graph LR
    subgraph "FlowsFunctionSchemaPattern"["FlowsFunctionSchema Pattern"]
        Schema["FlowsFunctionSchema(<br/>name, handler,<br/>description,<br/>properties,<br/>required<br/>)"]
        SchemaHandler["async def handler(<br/>args: FlowArgs,<br/>flow_manager: FlowManager<br/>) -> tuple[Result, NodeConfig]"]
        SchemaNode["NodeConfig(<br/>functions=[schema_func]<br/>)"]
    end
    
    subgraph "DirectFunctionPattern"["Direct Function Pattern"]
        DirectFunc["async def function_name(<br/>flow_manager: FlowManager,<br/>param1: type,<br/>param2: type<br/>) -> tuple[Result, NodeConfig]"]
        Docstring["'''<br/>Description for LLM.<br/>Args:<br/>param1 (type): desc<br/>'''"]
        DirectNode["NodeConfig(<br/>functions=[function_name]<br/>)"]
    end
    
    subgraph "CodeExamples"["Code Examples"]
        FoodSchema["food_ordering.py<br/>Node and Edge Functions"]
        ReservDirect["restaurant_reservation_direct_functions.py<br/>Direct function registration"]
    end
    
    Schema --> SchemaHandler
    SchemaHandler --> SchemaNode
    SchemaNode --> FoodSchema
    
    DirectFunc --> Docstring
    Docstring --> DirectNode
    DirectNode --> ReservDirect
```

**Sources:** [examples/README.md:13-23](), [examples/quickstart/README.md:42-44]()

## Use Case to Implementation Mapping

Each example demonstrates specific real-world use cases and corresponding implementation techniques.

**Diagram: Use Case Implementation Matrix**

```mermaid
graph TB
    subgraph "SimpleInteraction"["Simple Interaction"]
        HelloUC["Single Question<br/>& Response"]
        HelloImpl["hello_world.py<br/>Quickstart basics"]
    end
    
    subgraph "BranchingConversations"["Branching Conversations"]
        FoodUC["Choice-Based<br/>Ordering"]
        FoodImpl["food_ordering.py<br/>Node/Edge transitions"]
    end
    
    subgraph "ExternalIntegration"["External Integration"]
        ReservUC["Availability<br/>Checking"]
        ReservImpl["restaurant_reservation.py<br/>Mock external system"]
    end
    
    subgraph "MultiStepCollection"["Multi-Step Collection"]
        IntakeUC["Sequential<br/>Data Gathering"]
        IntakeImpl["patient_intake.py<br/>Complex state management"]
    end
    
    subgraph "RuntimeSwitching"["Runtime Switching"]
        SwitchUC["Provider<br/>Flexibility"]
        SwitchImpl["llm_switching.py<br/>Switching providers mid-flow"]
    end
    
    subgraph "HumanHandoff"["Human Handoff"]
        TransferUC["Bot-to-Human<br/>Transfer"]
        TransferImpl["warm_transfer.py<br/>Call transfers"]
    end
    
    HelloUC --> HelloImpl
    FoodUC --> FoodImpl
    ReservUC --> ReservImpl
    IntakeUC --> IntakeImpl
    SwitchUC --> SwitchImpl
    TransferUC --> TransferImpl
```

**Sources:** [examples/README.md:7-28](), [examples/quickstart/README.md:42-44]()

## Node Configuration Patterns

Examples demonstrate various `NodeConfig` patterns for different conversation requirements.

| Pattern | Configuration | Used In | Purpose |
|---------|--------------|---------|---------|
| Basic Node | `role_message`, `task_messages`, `functions` | All examples | Standard conversation state |
| Pre-Actions | `pre_actions=[...]` | `food_ordering.py` | Execute logic before LLM processing |
| Context Reset | `context_strategy=RESET` | `patient_intake.py` | Clear history between sections |
| Summary Strategy | `context_strategy=RESET_WITH_SUMMARY` | `patient_intake.py` | Preserve key information via summary |
| Global Functions | `FlowManager(global_functions=[...])` | `food_ordering.py` | Functions available at all nodes |
| Direct Functions | `@flows_direct_function` | `*_direct_functions.py` | Pythonic function definitions |

**Sources:** [examples/README.md:13-23](), [examples/quickstart/README.md:42-44]()

## State Management and Data Flow

Examples demonstrate how to persist data across node transitions using `flow_manager.state`. This is particularly prominent in the `patient_intake.py` and `insurance_quote.py` examples where multi-step data collection is required.

**Sources:** [examples/README.md:17-18]()

## Multi-LLM Provider Support

All examples support multiple LLM providers through environment variable configuration. The `llm_switching.py` example explicitly demonstrates initializing and switching between these services at runtime.

| Provider | Environment Variable |
|----------|----------------------|
| OpenAI | `OPENAI_API_KEY` |
| Anthropic | `ANTHROPIC_API_KEY` |
| Google | `GOOGLE_API_KEY` |
| AWS Bedrock | `AWS_ACCESS_KEY_ID`, etc. |

**Sources:** [env.example:8-19](), [examples/README.md:30-31](), [examples/README.md:53-62]()

## Advanced Features Demonstrated

### LLM Runtime Switching
The `llm_switching.py` example demonstrates how to move a conversation from one provider to another mid-stream, allowing for cost optimization or capability-specific routing.

**Sources:** [examples/README.md:24]()

### Human Handoff
The `warm_transfer.py` example uses `DailyTransport` specific features to manage a transfer between a customer and a human agent.

**Sources:** [examples/README.md:28]()

### Context Control
The `patient_intake.py` example demonstrates sophisticated history management using `ContextStrategy` to manage long-running data collection sessions without hitting context window limits or confusing the LLM with stale data.

**Sources:** [examples/README.md:17]()

---

# Page: Hello World

# Hello World

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/quickstart/hello_world.py](examples/quickstart/hello_world.py)

</details>



## Purpose and Scope

This document walks through the simplest possible Pipecat Flows example: a single-question conversational flow with a function call and automatic transition. The Hello World example demonstrates the fundamental building blocks of Flows: node configuration, function handlers, and flow transitions using the modern consolidated function pattern.

For general concepts about nodes and functions, see [Core Concepts](). For other complete example applications, see [Patient Intake Bot](), [Food Ordering Bot](), and [Restaurant Reservation Bot]().

**Sources:** [examples/quickstart/hello_world.py:6-14](), [examples/quickstart/hello_world.py:64-120]()

---

## Example Overview

The Hello World bot performs a minimal conversational flow:

1.  **Initialization**: Greets the user with "Hello world" and asks for their favorite color.
2.  **Processing**: Captures the user's response via a tool call to a registered function.
3.  **Transition**: Executes a handler that prints the color to the console and returns the next node.
4.  **Termination**: Thanks the user and ends the conversation using a post-action.

This demonstrates the core Flows pattern: defining nodes with specific tasks and functions, implementing handlers that process results and determine state transitions, and using post-actions to control the conversation lifecycle.

**Sources:** [examples/quickstart/hello_world.py:6-14](), [examples/quickstart/hello_world.py:64-120]()

---

## Required Services and Configuration

The example requires three external services:

| Service | Purpose | Environment Variable |
| :--- | :--- | :--- |
| **Google Gemini** | LLM inference and tool calling | `GOOGLE_API_KEY` |
| **Cartesia** | Speech-to-Text (STT) and Text-to-Speech (TTS) | `CARTESIA_API_KEY` |

The bot supports three transport options configured via a dictionary of factory functions [examples/quickstart/hello_world.py:47-60]():

*   **Daily**: WebRTC-based transport using `DailyParams`.
*   **Twilio**: WebSocket-based transport using `FastAPIWebsocketParams`.
*   **WebRTC**: Generic WebRTC transport using `TransportParams`.

All transports enable audio input/output and utilize `SileroVADAnalyzer` for voice activity detection [examples/quickstart/hello_world.py:137]().

**Sources:** [examples/quickstart/hello_world.py:8-10](), [examples/quickstart/hello_world.py:47-60](), [examples/quickstart/hello_world.py:124-137]()

---

## Node Structure

### Node Flow Diagram

```mermaid
graph LR
    Start[("on_client_connected Event")]
    Initial["create_initial_node()<br/>Role: Inquisitive child<br/>Task: Say hello, ask color<br/>Function: record_favorite_color_func"]
    Handler["record_favorite_color_and_set_next_node()<br/>Handler: Print color to console<br/>Returns: (color, create_end_node())"]
    End["create_end_node()<br/>Task: Thank user<br/>Post-action: end_conversation"]
    Finish[("Conversation Ends")]
    
    Start -->|"flow_manager.initialize()"| Initial
    Initial -->|"LLM calls function"| Handler
    Handler -->|"Returns next node"| End
    End -->|"Post-action executes"| Finish
```

**Sources:** [examples/quickstart/hello_world.py:64-120](), [examples/quickstart/hello_world.py:171-175]()

### Initial Node: `create_initial_node()`

The initial node [examples/quickstart/hello_world.py:64-89]() configures the bot's persona and immediate task:

```python
return NodeConfig(
    name="initial",
    role_message="You are an inquisitive child. Use very simple language...",
    task_messages=[
        {
            "role": "developer",
            "content": "Say 'Hello world' and ask what is the user's favorite color.",
        }
    ],
    functions=[record_favorite_color_func],
)
```

**Key components:**

*   **`name`**: Unique identifier for the node [examples/quickstart/hello_world.py:80]().
*   **`role_message`**: A high-level system instruction defining the bot's persona [examples/quickstart/hello_world.py:81]().
*   **`task_messages`**: Specific instructions for the LLM at this specific stage of the flow [examples/quickstart/hello_world.py:82-87]().
*   **`functions`**: A list of `FlowsFunctionSchema` objects available for the LLM to call [examples/quickstart/hello_world.py:88]().

The function definition uses `FlowsFunctionSchema` [examples/quickstart/hello_world.py:71-77]():

```python
record_favorite_color_func = FlowsFunctionSchema(
    name="record_favorite_color_func",
    description="Record the color the user said is their favorite.",
    required=["color"],
    handler=record_favorite_color_and_set_next_node,
    properties={"color": {"type": "string"}},
)
```

**Sources:** [examples/quickstart/hello_world.py:64-89]()

### End Node: `create_end_node()`

The end node [examples/quickstart/hello_world.py:104-120]() demonstrates how to terminate a flow:

```python
return NodeConfig(
    name="create_end_node",
    task_messages=[
        {
            "role": "developer",
            "content": "Thank the user for answering and end the conversation",
        }
    ],
    post_actions=[{"type": "end_conversation"}],
)
```

The `end_conversation` post-action is a built-in action that terminates the task once the LLM has finished its final response in this node [examples/quickstart/hello_world.py:119]().

**Sources:** [examples/quickstart/hello_world.py:104-120]()

---

## Function Handler Pattern

### Consolidated Function Signature

The handler `record_favorite_color_and_set_next_node` [examples/quickstart/hello_world.py:92-101]() follows the **edge function** pattern, where the handler determines the next state of the conversation.

```python
async def record_favorite_color_and_set_next_node(
    args: FlowArgs, flow_manager: FlowManager
) -> tuple[str, NodeConfig]:
    print(f"Your favorite color is: {args['color']}")
    return args["color"], create_end_node()
```

**Signature components:**

| Parameter | Type | Purpose |
| :--- | :--- | :--- |
| `args` | `FlowArgs` | Dictionary containing arguments extracted by the LLM (e.g., `color`). |
| `flow_manager` | `FlowManager` | The instance managing the current flow, used for state access. |
| **Return** | `tuple[str, NodeConfig]` | Returns the result string for the LLM context and the configuration for the next node. |

**Sources:** [examples/quickstart/hello_world.py:92-101]()

---

## Pipeline and FlowManager Setup

### Pipeline Architecture

The pipeline [examples/quickstart/hello_world.py:142-152]() is constructed using standard Pipecat processors:

```mermaid
graph LR
    TransportIn["transport.input()"]
    STT["CartesiaSTTService"]
    UserAgg["context_aggregator.user()"]
    LLM["GoogleLLMService"]
    TTS["CartesiaTTSService"]
    TransportOut["transport.output()"]
    AssistantAgg["context_aggregator.assistant()"]
    
    TransportIn --> STT
    STT --> UserAgg
    UserAgg --> LLM
    LLM --> TTS
    TTS --> TransportOut
    TransportOut --> AssistantAgg
```

**Sources:** [examples/quickstart/hello_world.py:142-152]()

### FlowManager Initialization

The `FlowManager` is initialized by passing the `PipelineTask`, the LLM service, the context aggregator, and the transport [examples/quickstart/hello_world.py:164-169]().

```python
flow_manager = FlowManager(
    task=task,
    llm=llm,
    context_aggregator=context_aggregator,
    transport=transport,
)
```

The conversation is kicked off inside the `on_client_connected` event handler by calling `flow_manager.initialize()` with the starting node [examples/quickstart/hello_world.py:171-175]().

**Sources:** [examples/quickstart/hello_world.py:164-175]()

---

## Code Entity Map

This diagram maps the natural language flow to specific code entities within `hello_world.py`:

```mermaid
graph TB
    subgraph "Initialization"
        Init["flow_manager.initialize()<br/>[hello_world.py:175]"]
        Node1["create_initial_node()<br/>[hello_world.py:64]"]
    end

    subgraph "LLM Interaction"
        Google["GoogleLLMService<br/>[hello_world.py:131]"]
        Schema["FlowsFunctionSchema<br/>[hello_world.py:71]"]
    end

    subgraph "Business Logic"
        Handler["record_favorite_color_and_set_next_node()<br/>[hello_world.py:92]"]
    end

    subgraph "State Transition"
        Node2["create_end_node()<br/>[hello_world.py:104]"]
        PostAction["post_actions: end_conversation<br/>[hello_world.py:119]"]
    end

    Init --> Node1
    Node1 --> Schema
    Schema -.->|"Registered with"| Google
    Google -->|"Invokes"| Handler
    Handler -->|"Returns"| Node2
    Node2 --> PostAction
```

**Sources:** [examples/quickstart/hello_world.py:64-175]()

---

## Execution Flow

### Sequence of Operations

1.  **Transport Connection**: The user joins the session. The `on_client_connected` event triggers `flow_manager.initialize(create_initial_node())` [examples/quickstart/hello_world.py:171-175]().
2.  **Greeting**: The LLM receives the `role_message` and `task_messages` from the initial node. It generates "Hello world! What is your favorite color?" which is spoken via TTS [examples/quickstart/hello_world.py:81-87]().
3.  **User Input**: The user says "Blue". STT converts this to text, and the `context_aggregator` updates the `LLMContext` [examples/quickstart/hello_world.py:133-151]().
4.  **Tool Call**: The LLM recognizes it needs to call `record_favorite_color_func` to progress. It emits a tool call frame with `args={"color": "blue"}` [examples/quickstart/hello_world.py:71-77]().
5.  **Handler Execution**: `FlowManager` intercepts the tool call and executes `record_favorite_color_and_set_next_node`. The color is printed to the console [examples/quickstart/hello_world.py:92-101]().
6.  **Transition**: The handler returns `create_end_node()`. `FlowManager` updates the LLM's available tools and system prompt to match the new node [examples/quickstart/hello_world.py:101-112]().
7.  **Closure**: The LLM thanks the user. Once the response is finished, the `ActionManager` executes the `end_conversation` post-action, terminating the task [examples/quickstart/hello_world.py:111-120]().

**Sources:** [examples/quickstart/hello_world.py:64-183]()

---

# Page: Patient Intake Bot

# Patient Intake Bot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/patient_intake.py](examples/patient_intake.py)

</details>



## Purpose and Scope

This document describes the Patient Intake Bot example application, which demonstrates a multi-step medical intake system using dynamic flows. This example showcases:

- **Multi-step data collection** with sequential information gathering [examples/patient_intake.py:9-17]()
- **Context strategies** including `RESET` and `RESET_WITH_SUMMARY` [examples/patient_intake.py:276-276](), [examples/patient_intake.py:422-422]()
- **State management** via `flow_manager.state` for data persistence [examples/patient_intake.py:130-131]()
- **Information verification loop** allowing users to review and revise collected data [examples/patient_intake.py:188-195]()
- **Edge functions** returning tuples of `(result, next_node)` to drive transitions [examples/patient_intake.py:121-123]()

The patient intake bot guides users through identity verification, medical information collection, and confirmation.

**Sources:** [examples/patient_intake.py:7-28]()

## Conversation Flow Architecture

The patient intake flow progresses through seven distinct nodes, each responsible for collecting specific medical information. The flow uses dynamic node transitions where each handler determines the next conversation state.

### Flow State Diagram

```mermaid
stateDiagram-v2
    [*] --> start: "FlowManager.initialize()"
    
    start: "start (NodeConfig)<br/>verify_birthday()"
    get_prescriptions: "get_prescriptions (NodeConfig)<br/>record_prescriptions()"
    get_allergies: "get_allergies (NodeConfig)<br/>record_allergies()"
    get_conditions: "get_conditions (NodeConfig)<br/>record_conditions()"
    get_visit_reasons: "get_visit_reasons (NodeConfig)<br/>record_visit_reasons()"
    verify: "verify (NodeConfig)<br/>revise_information() | confirm_information()"
    confirm: "confirm (NodeConfig)<br/>complete_intake()"
    end: "end (NodeConfig)<br/>end_conversation action"
    
    start --> get_prescriptions: "verify_birthday returns<br/>create_prescriptions_node()"
    get_prescriptions --> get_allergies: "record_prescriptions returns<br/>create_allergies_node()<br/>ContextStrategy.RESET"
    get_allergies --> get_conditions: "record_allergies returns<br/>create_conditions_node()"
    get_conditions --> get_visit_reasons: "record_conditions returns<br/>create_visit_reasons_node()"
    get_visit_reasons --> verify: "record_visit_reasons returns<br/>create_verification_node()<br/>ContextStrategy.RESET_WITH_SUMMARY"
    
    verify --> get_prescriptions: "revise_information()<br/>restart collection"
    verify --> confirm: "confirm_information()<br/>proceed to completion"
    
    confirm --> end: "complete_intake()<br/>end conversation"
    end --> [*]: "EndFrame queued via end_conversation"
    
    note right of get_prescriptions
        Context cleared via RESET strategy
        Previous conversation history removed
    end note
    
    note right of verify
        Context reset with summary
        Entire conversation summarized
        Summary becomes new context
    end note
```

**Sources:** [examples/patient_intake.py:121-201](), [examples/patient_intake.py:204-469]()

### Node Function Mapping

| Node Name | Function Schema | Handler | Returns | Transitions To |
|-----------|----------------|---------|---------|----------------|
| `start` | `verify_birthday` | `verify_birthday()` | `BirthdayVerificationResult` | `get_prescriptions` |
| `get_prescriptions` | `record_prescriptions` | `record_prescriptions()` | `PrescriptionRecordResult` | `get_allergies` |
| `get_allergies` | `record_allergies` | `record_allergies()` | `AllergyRecordResult` | `get_conditions` |
| `get_conditions` | `record_conditions` | `record_conditions()` | `ConditionRecordResult` | `get_visit_reasons` |
| `get_visit_reasons` | `record_visit_reasons` | `record_visit_reasons()` | `VisitReasonRecordResult` | `verify` |
| `verify` | `revise_information`, `confirm_information` | `revise_information()`, `confirm_information()` | `None` | `get_prescriptions` or `confirm` |
| `confirm` | `complete_intake` | `complete_intake()` | `None` | `end` |
| `end` | N/A | N/A | N/A | Conversation ends |

**Sources:** [examples/patient_intake.py:204-469]()

## Data Collection Pattern

The patient intake bot collects five categories of medical information, each stored in `flow_manager.state` for later retrieval. Each handler follows the same pattern: extract arguments, store in state, return result with next node.

### Data Structures

The bot defines `TypedDict` classes for structured data collection:

```python
class Prescription(TypedDict):
    medication: str
    dosage: str

class Allergy(TypedDict):
    name: str

class Condition(TypedDict):
    name: str

class VisitReason(TypedDict):
    name: str
```

**Sources:** [examples/patient_intake.py:81-96]()

### Handler Pattern

Each handler implements the same pattern for data collection and state management:

```mermaid
graph TD
    Handler["Handler Function<br/>(e.g., record_prescriptions)"]
    Extract["Extract args from FlowArgs"]
    Store["Store in flow_manager.state"]
    Create["Create TypedDict Result"]
    NextNode["Call create_*_node()"]
    Return["Return (result, next_node)"]
    
    Handler --> Extract
    Extract --> Store
    Store --> Create
    Create --> NextNode
    NextNode --> Return
    
    Store -.-> StateDict["FlowManager.state<br/>{'birthday': '1983-01-01',<br/>'prescriptions': [...],<br/>'allergies': [...],<br/>'conditions': [...],<br/>'visit_reasons': [...]}"]
```

**Sources:** [examples/patient_intake.py:120-201]()

### Handler Implementation Example

The `record_prescriptions()` handler demonstrates the pattern:

```python
async def record_prescriptions(
    args: FlowArgs, flow_manager: FlowManager
) -> tuple[PrescriptionRecordResult, NodeConfig]:
    """Handler for recording prescriptions."""
    prescriptions: list[Prescription] = args["prescriptions"]
    
    # Store prescriptions in flow state
    flow_manager.state["prescriptions"] = prescriptions
    
    # In a real app, this would store in patient records
    return PrescriptionRecordResult(count=len(prescriptions)), create_allergies_node()
```

All handlers follow this structure:
1. Extract typed arguments from `args` [examples/patient_intake.py:139-139]()
2. Store data in `flow_manager.state` [examples/patient_intake.py:142-142]()
3. Create typed result dictionary [examples/patient_intake.py:145-145]()
4. Return tuple of `(result, next_node)` [examples/patient_intake.py:145-145]()

**Sources:** [examples/patient_intake.py:135-145]()

## Context Strategy Demonstration

The patient intake bot uses different context strategies to optimize conversation flow and LLM context management.

### RESET Strategy

The `get_prescriptions` node uses `ContextStrategy.RESET` to clear all conversation history when transitioning from birthday verification to prescription collection:

```python
def create_prescriptions_node() -> NodeConfig:
    return NodeConfig(
        name="get_prescriptions",
        # ... role_message, task_messages, functions ...
        context_strategy=ContextStrategyConfig(strategy=ContextStrategy.RESET),
        functions=[record_prescriptions_func],
    )
```

**Rationale:** After birthday verification completes, the detailed verification conversation is no longer relevant. Resetting context prevents the LLM from being distracted by prior exchanges and keeps focus on the current data collection task.

**Sources:** [examples/patient_intake.py:237-280]()

### RESET_WITH_SUMMARY Strategy

The `verify` node uses `ContextStrategy.RESET_WITH_SUMMARY` with a custom summary prompt to consolidate all collected information:

```python
def create_verification_node() -> NodeConfig:
    return NodeConfig(
        name="verify",
        # ... task_messages, functions ...
        context_strategy=ContextStrategyConfig(
            strategy=ContextStrategy.RESET_WITH_SUMMARY,
            summary_prompt=(
                "Summarize the patient intake conversation, including their birthday, "
                "prescriptions, allergies, medical conditions, and reasons for visiting. "
                "Focus on the specific medical information provided."
            ),
        ),
        functions=[revise_information_func, confirm_information_func],
    )
```

**Rationale:** The verification step needs to review all collected information, but the full conversation history (with all intermediate questions and clarifications) would be too verbose. The summary provides a concise overview of facts while discarding conversational scaffolding.

**Sources:** [examples/patient_intake.py:392-432]()

### Context Strategy Flow

```mermaid
graph LR
    subgraph "Identity Check"
        Start["start node<br/>ContextStrategy.APPEND"]
        Conv1["Full conversation:<br/>- Hello Chad Bailey<br/>- What's your birthday?<br/>- January 1, 1983<br/>- Let me verify..."]
    end
    
    subgraph "Data Entry"
        Reset["get_prescriptions node<br/>ContextStrategy.RESET"]
        Conv2["Context cleared<br/>Only role_message remains:<br/>- You are Jessica..."]
    end
    
    subgraph "Collection Loop"
        Append["get_allergies, get_conditions,<br/>get_visit_reasons nodes<br/>ContextStrategy.APPEND"]
        Conv3["Full conversation accumulates:<br/>- Prescriptions: Lipitor 20mg<br/>- Allergies: Penicillin<br/>- Conditions: High blood pressure<br/>- Visit reason: Annual checkup"]
    end
    
    subgraph "Review"
        Summary["verify node<br/>ContextStrategy.RESET_WITH_SUMMARY"]
        Conv4["Context replaced with summary:<br/>'Patient: Chad Bailey, DOB 1983-01-01.<br/>Prescriptions: Lipitor 20mg.<br/>Allergies: Penicillin.<br/>Conditions: High blood pressure.<br/>Visit reason: Annual checkup.'"]
    end
    
    Start --> Conv1
    Conv1 --> Reset
    Reset --> Conv2
    Conv2 --> Append
    Append --> Conv3
    Conv3 --> Summary
    Summary --> Conv4
```

**Sources:** [examples/patient_intake.py:237-280](), [examples/patient_intake.py:392-432]()

## State Management

The patient intake bot uses `flow_manager.state` as a persistent dictionary to store collected medical information across node transitions. This state persists throughout the entire conversation lifecycle.

### State Dictionary Structure

```python
# flow_manager.state structure throughout the conversation:
{
    "birthday_verified": bool,      # Set by verify_birthday()
    "birthday": str,                 # Set by verify_birthday()
    "prescriptions": list[Prescription],  # Set by record_prescriptions()
    "allergies": list[Allergy],          # Set by record_allergies()
    "conditions": list[Condition],       # Set by record_conditions()
    "visit_reasons": list[VisitReason]   # Set by record_visit_reasons()
}
```

### State Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant FlowManager
    participant State as "FlowManager.state"
    participant Handlers
    
    User->>FlowManager: Provides birthday
    FlowManager->>Handlers: verify_birthday(args)
    Handlers->>State: state["birthday_verified"] = True
    Handlers->>State: state["birthday"] = "1983-01-01"
    Handlers-->>FlowManager: (result, get_prescriptions node)
    
    User->>FlowManager: Lists prescriptions
    FlowManager->>Handlers: record_prescriptions(args)
    Handlers->>State: state["prescriptions"] = [...]
    Handlers-->>FlowManager: (result, get_allergies node)
    
    Note over State: State accumulates across<br/>all node transitions
    
    User->>FlowManager: Confirms information
    FlowManager->>Handlers: confirm_information(args)
    Handlers->>State: Read all collected data
    Note over Handlers: In production, would<br/>persist to database
    Handlers-->>FlowManager: (None, confirm node)
```

**Sources:** [examples/patient_intake.py:129-130](), [examples/patient_intake.py:142-142](), [examples/patient_intake.py:155-155](), [examples/patient_intake.py:168-168](), [examples/patient_intake.py:181-181]()

## Information Verification Loop

The patient intake bot implements a verification and revision loop, allowing users to review all collected information and optionally restart the collection process.

### Verification Node Architecture

The `verify` node provides two edge functions: `revise_information` and `confirm_information`.

```python
def create_verification_node() -> NodeConfig:
    # ...
    return NodeConfig(
        name="verify",
        # ... task_messages ...
        context_strategy=ContextStrategyConfig(
            strategy=ContextStrategy.RESET_WITH_SUMMARY,
            summary_prompt=(
                "Summarize the patient intake conversation..."
            ),
        ),
        functions=[revise_information_func, confirm_information_func],
    )
```

**Sources:** [examples/patient_intake.py:392-432]()

### Revision Handler

The `revise_information()` handler transitions back to the prescription collection node, restarting the data gathering process:

```python
async def revise_information(args: FlowArgs, flow_manager: FlowManager) -> tuple[None, NodeConfig]:
    """Handler to restart the information-gathering process."""
    return None, create_prescriptions_node()
```

**Sources:** [examples/patient_intake.py:187-189]()

### Verification Flow Diagram

```mermaid
stateDiagram-v2
    direction LR
    
    [*] --> DataCollection: "User provides information"
    
    state DataCollection {
        [*] --> Prescriptions
        Prescriptions --> Allergies
        Allergies --> Conditions
        Conditions --> VisitReasons
    }
    
    DataCollection --> Verification: "All data collected"
    
    state Verification {
        [*] --> SummarizeData: "RESET_WITH_SUMMARY applied"
        SummarizeData --> AskConfirmation: "LLM summarizes collected data"
        AskConfirmation --> WaitResponse: "Present summary to user"
    }
    
    Verification --> Confirm: "confirm_information() called"
    Verification --> DataCollection: "revise_information() called"
    
    Confirm --> [*]: "complete_intake() called"
```

**Sources:** [examples/patient_intake.py:187-199](), [examples/patient_intake.py:392-432]()

## Code Structure and Integration

### Module Organization

```mermaid
graph TB
    subgraph "Type Definitions"
        TypedDicts["Prescription, Allergy,<br/>Condition, VisitReason"]
        FlowResults["BirthdayVerificationResult,<br/>PrescriptionRecordResult,<br/>etc."]
    end
    
    subgraph "Handler Functions"
        Handlers["verify_birthday(),<br/>record_prescriptions(),<br/>record_allergies(),<br/>record_conditions(),<br/>record_visit_reasons(),<br/>revise_information(),<br/>confirm_information(),<br/>complete_intake()"]
    end
    
    subgraph "Node Creation Functions"
        Creators["create_initial_node(),<br/>create_prescriptions_node(),<br/>create_allergies_node(),<br/>create_conditions_node(),<br/>create_visit_reasons_node(),<br/>create_verification_node(),<br/>create_confirmation_node(),<br/>create_end_node()"]
    end
    
    subgraph "Pipeline Setup"
        RunBot["main() runner"]
        BotEntry["bot() task function"]
        Components["STT: DeepgramSTTService<br/>TTS: CartesiaTTSService<br/>LLM: create_llm()<br/>Transport: create_transport()"]
    end
    
    TypedDicts --> Handlers
    FlowResults --> Handlers
    Handlers --> Creators
    Creators --> RunBot
    Components --> RunBot
    RunBot --> BotEntry
```

**Sources:** [examples/patient_intake.py:81-118](), [examples/patient_intake.py:120-201](), [examples/patient_intake.py:204-469]()

### Pipeline Integration

The bot integrates with Pipecat's pipeline system using standard components. The `FlowManager` is initialized with the starting node.

**Sources:** [examples/patient_intake.py:472-521]()

### Multi-LLM Support

The example uses the `create_llm()` utility function from `utils.py`, which supports multiple LLM providers via environment variable:

Supported providers: `openai`, `anthropic`, `google`, `aws`. Set via `LLM_PROVIDER` environment variable.

**Sources:** [examples/patient_intake.py:19-22](), [examples/patient_intake.py:51]()

## Running the Example

### Environment Setup

Required environment variables:
- `CARTESIA_API_KEY` - TTS service
- `DEEPGRAM_API_KEY` - STT service
- `DAILY_API_KEY` - Transport (optional)
- LLM API key - varies by provider

**Sources:** [examples/patient_intake.py:23-27]()

### Transport Configuration

Transport parameters are configured for three transport types: `daily`, `twilio`, and `webrtc`.

**Sources:** [examples/patient_intake.py:64-77]()

---

# Page: Food Ordering Bot

# Food Ordering Bot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/food_ordering.py](examples/food_ordering.py)
- [examples/food_ordering_direct_functions.py](examples/food_ordering_direct_functions.py)

</details>



The Food Ordering Bot example demonstrates a branching conversational flow for taking food orders. It showcases dynamic node transitions, global functions, pre-actions, state management, and the difference between edge functions (that trigger transitions) and node functions (that continue in the current node). Two implementations are provided: one using `FlowsFunctionSchema` for explicit function definitions, and another using Direct Functions with automatic metadata extraction.

---

## Conversation Flow Structure

The Food Ordering Bot follows a branching conversation pattern where user choices determine the path through the conversation graph:

### Flow Diagram

```mermaid
graph TD
    Start["initial node"]
    Pizza["choose_pizza node"]
    Sushi["choose_sushi node"]
    Confirm["confirm node"]
    End["end node"]
    
    Start -->|"choose_pizza()"| Pizza
    Start -->|"choose_sushi()"| Sushi
    Pizza -->|"select_pizza_order()"| Confirm
    Sushi -->|"select_sushi_order()"| Confirm
    Confirm -->|"complete_order()"| End
    Confirm -->|"revise_order()"| Start
    
    Start -.->|"get_delivery_estimate()"<br/>global function| Start
    Pizza -.->|"get_delivery_estimate()"<br/>global function| Pizza
    Sushi -.->|"get_delivery_estimate()"<br/>global function| Sushi
    Confirm -.->|"get_delivery_estimate()"<br/>global function| Confirm
```

**Sources:** [examples/food_ordering.py:101-335](), [examples/food_ordering_direct_functions.py:97-280]()

### Node Descriptions

| Node Name | Purpose | Functions Available | Transition Triggers |
|-----------|---------|---------------------|---------------------|
| `initial` | Greeting and food type selection | `choose_pizza`, `choose_sushi`, `get_delivery_estimate` (global) | User selects pizza or sushi |
| `choose_pizza` | Collect pizza order details (size, type) | `select_pizza_order`, `get_delivery_estimate` (global) | User provides complete pizza order |
| `choose_sushi` | Collect sushi order details (count, type) | `select_sushi_order`, `get_delivery_estimate` (global) | User provides complete sushi order |
| `confirm` | Review order and allow revisions | `complete_order`, `revise_order`, `get_delivery_estimate` (global) | User confirms or requests changes |
| `end` | Thank user and end conversation | None | N/A (terminal node) |

**Sources:** [examples/food_ordering.py:101-335](), [examples/food_ordering_direct_functions.py:182-280]()

---

## Implementation Patterns

The example demonstrates two approaches to function definition that produce identical behavior but with different levels of explicitness.

### Pattern Comparison

```mermaid
graph TB
    subgraph "FlowsFunctionSchema Approach"
        Schema["FlowsFunctionSchema"]
        Schema -->|"name: 'choose_pizza'"| SchemaName["Explicit name"]
        Schema -->|"description: '...'"| SchemaDesc["Explicit description"]
        Schema -->|"properties: {...}"| SchemaProps["Explicit properties"]
        Schema -->|"handler: choose_pizza"| SchemaHandler["Handler function"]
    end
    
    subgraph "Direct Functions Approach"
        DirectFunc["Direct Function: choose_pizza()"]
        DirectFunc -->|"function name"| DirectName["Auto-extracted name"]
        DirectFunc -->|"docstring"| DirectDesc["Auto-extracted description"]
        DirectFunc -->|"type hints"| DirectProps["Auto-extracted properties"]
        DirectFunc -->|"function body"| DirectImpl["Implementation"]
    end
    
    Schema -.->|"FlowsDirectFunctionWrapper"| DirectFunc
    DirectFunc -.->|"generates"| Schema
```

**Sources:** [examples/food_ordering.py:112-126](), [examples/food_ordering_direct_functions.py:97-108]()

### FlowsFunctionSchema Implementation

The explicit approach using `FlowsFunctionSchema` provides fine-grained control over function metadata:

```python
# Handler function
async def choose_pizza(args: FlowArgs, flow_manager: FlowManager) -> tuple[None, NodeConfig]:
    """Transition to pizza order selection."""
    return None, create_pizza_node()

# Schema definition
choose_pizza_func = FlowsFunctionSchema(
    name="choose_pizza",
    handler=choose_pizza,
    description="User wants to order pizza. Let's get that order started.",
    properties={},
    required=[],
)
```

**Key characteristics:**
- Separation of handler logic and metadata [examples/food_ordering.py:104-126]()
- Explicit control over function name, description, and properties [examples/food_ordering.py:112-118]()
- Handler receives `args: FlowArgs` dictionary and `flow_manager: FlowManager` [examples/food_ordering.py:104-105]()

**Sources:** [examples/food_ordering.py:104-143]()

### Direct Functions Implementation

The Direct Functions approach combines handler logic and metadata in a single function using standard Python signatures and docstrings:

```python
# Direct function
async def choose_pizza(flow_manager: FlowManager) -> tuple[None, NodeConfig]:
    """
    User wants to order pizza. Let's get that order started.
    """
    return None, create_pizza_node()
```

**Key characteristics:**
- Function name becomes the tool name [examples/food_ordering_direct_functions.py:97]()
- Docstring becomes the description [examples/food_ordering_direct_functions.py:99-101]()
- Type hints define parameters and their types [examples/food_ordering_direct_functions.py:113-115]()
- Automatic schema generation via `FlowsDirectFunctionWrapper` [examples/food_ordering_direct_functions.py:54]()
- Handler signature must start with `flow_manager: FlowManager` [examples/food_ordering_direct_functions.py:114]()

**Sources:** [examples/food_ordering_direct_functions.py:97-179]()

---

## Edge Functions vs Node Functions

Functions in Pipecat Flows fall into two categories based on their return values:

### Edge Functions (Trigger Transitions)

Edge functions return a `NodeConfig` as the second element of their tuple, triggering an immediate transition to a new node:

```python
# Edge function example
async def choose_pizza(args: FlowArgs, flow_manager: FlowManager) -> tuple[None, NodeConfig]:
    return None, create_pizza_node()  # Returns NodeConfig -> triggers transition
```

**Characteristics:**
- Second tuple element is a `NodeConfig` [examples/food_ordering.py:106]()
- Causes immediate node transition after LLM receives result
- Used for navigation: `choose_pizza`, `choose_sushi`, `complete_order`, `revise_order` [examples/food_ordering.py:104-110](), [examples/food_ordering.py:284-306]()

**Sources:** [examples/food_ordering.py:104-110](), [examples/food_ordering.py:284-306]()

### Node Functions (Continue in Current Node)

Node functions return `None` as the second element, keeping the conversation in the current node:

```python
# Node function example
async def get_delivery_estimate(
    flow_manager: FlowManager,
) -> tuple[DeliveryEstimateResult, None]:
    """Provide delivery estimate information."""
    delivery_time = datetime.now() + timedelta(minutes=30)
    return DeliveryEstimateResult(time=f"{delivery_time}"), None  # Returns None -> stays in node
```

**Characteristics:**
- Second tuple element is `None` [examples/food_ordering_direct_functions.py:320]()
- Result is added to conversation context
- LLM continues in the current node with the new information
- Used for information retrieval: `get_delivery_estimate`, `select_pizza_order`, `select_sushi_order` [examples/food_ordering_direct_functions.py:313-320](), [examples/food_ordering.py:150-171]()

**Sources:** [examples/food_ordering_direct_functions.py:313-320](), [examples/food_ordering.py:150-171]()

---

## Global Functions

Global functions are available at every node without needing to be registered in each `NodeConfig`. The delivery estimate function demonstrates this pattern:

### Global Function Definition

```python
# Define global function
async def get_delivery_estimate(
    args: FlowArgs, flow_manager: FlowManager
) -> tuple[DeliveryEstimateResult, None]:
    """Provide delivery estimate information."""
    delivery_time = datetime.now() + timedelta(minutes=30)
    return DeliveryEstimateResult(time=f"{delivery_time}"), None

# Register with FlowManager
flow_manager = FlowManager(
    task=task,
    llm=llm,
    context_aggregator=context_aggregator,
    transport=transport,
    global_functions=[get_delivery_estimate_func],  # Available at all nodes
)
```

**Behavior:**
- Registered once during `FlowManager` initialization [examples/food_ordering.py:392]()
- Automatically available in every node's function list
- User can ask for delivery estimate at any point in the conversation

**Sources:** [examples/food_ordering.py:368-392](), [examples/food_ordering_direct_functions.py:312-329]()

---

## State Management

The bot uses `flow_manager.state` to persist order information across node transitions:

### State Storage Pattern

```python
# Storing pizza order state
flow_manager.state["order"] = {
    "type": "pizza",
    "size": size,
    "pizza_type": pizza_type,
    "price": price,
}
```

### State Lifecycle

```mermaid
stateDiagram-v2
    [*] --> initial: flow_manager.initialize()
    
    state initial {
        [*] --> EmptyState: state = {}
    }
    
    initial --> choose_pizza: choose_pizza()
    initial --> choose_sushi: choose_sushi()
    
    state choose_pizza {
        EmptyState --> PizzaState: select_pizza_order()
        note right of PizzaState
            state["order"] = {
                "type": "pizza",
                "size": "large",
                "pizza_type": "pepperoni",
                "price": 20.0
            }
        end note
    }
    
    choose_pizza --> confirm: Transition with state preserved
    
    state confirm {
        [*] --> ReviewState
        note right of ReviewState
            LLM can read state["order"]
            to review with customer
        end note
    }
    
    confirm --> end: complete_order()
```

**Key points:**
- `flow_manager.state` is a dictionary persisted across transitions [examples/food_ordering.py:164-169]()
- Each handler can read and write to the shared state [examples/food_ordering.py:164-169](), [examples/food_ordering.py:234-239]()

**Sources:** [examples/food_ordering.py:164-169](), [examples/food_ordering.py:234-239]()

---

## Pre-Actions

Pre-actions execute before the LLM processes the node's task. The food ordering bot uses this to check kitchen status:

### Pre-Action Implementation

```python
# Pre-action handler
async def check_kitchen_status(action: dict, flow_manager: FlowManager) -> None:
    """Check if kitchen is open and log status."""
    logger.info("Checking kitchen status")

# Node configuration with pre-action
return NodeConfig(
    name="initial",
    pre_actions=[
        {
            "type": "function",
            "handler": check_kitchen_status,
        },
    ],
    functions=[choose_pizza_func, choose_sushi_func],
)
```

**Use cases for pre-actions:**
- System checks (kitchen status, inventory) [examples/food_ordering.py:95-98]()
- Loading data into state
- External API calls to prepare context

**Sources:** [examples/food_ordering.py:95-98](), [examples/food_ordering.py:137-142]()

---

## Type-Safe Results

The bot uses `TypedDict` for structured results that the LLM receives:

### Result Type Definitions

```python
# Result types
class PizzaOrderResult(TypedDict):
    size: str
    type: str
    price: float

class SushiOrderResult(TypedDict):
    count: int
    type: str
    price: float

class DeliveryEstimateResult(TypedDict):
    time: str
```

**Benefits:**
- Type checking for return values [examples/food_ordering.py:78-92]()
- Structured data for LLM context [examples/food_ordering.py:161]()

**Sources:** [examples/food_ordering.py:78-92](), [examples/food_ordering.py:150-171]()

---

## Node Configuration Details

Each node is defined using `NodeConfig` with specific fields:

| Field | Purpose | Example Usage |
|-------|---------|---------------|
| `name` | Node identifier for debugging | `"initial"`, `"choose_pizza"` |
| `role_message` | System-level persona/behavior | Define bot personality [examples/food_ordering.py:130]() |
| `task_messages` | Node-specific instructions | What to ask, when to call functions [examples/food_ordering.py:131-136]() |
| `pre_actions` | Execute before LLM processing | Kitchen checks [examples/food_ordering.py:137-142]() |
| `functions` | Available functions at this node | `[choose_pizza_func, choose_sushi_func]` [examples/food_ordering.py:143]() |

**Sources:** [examples/food_ordering.py:128-144](), [examples/food_ordering.py:192-209]()

---

## Running the Bot

### Setup

```bash
# Install dependencies
uv sync
uv pip install "pipecat-ai[daily,openai,deepgram,cartesia,silero,examples]"

# Configure environment
cp examples/env.example examples/.env
# Add API keys: CARTESIA_API_KEY, DEEPGRAM_API_KEY, OPENAI_API_KEY, etc.
```

### Execution

```bash
# Run with default WebRTC transport
uv run examples/food_ordering.py

# Run Direct Functions variant
uv run examples/food_ordering_direct_functions.py
```

**Sources:** [examples/food_ordering.py:415-418](), [examples/food_ordering_direct_functions.py:352-355]()

---

# Page: Restaurant Reservation Bot

# Restaurant Reservation Bot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/restaurant_reservation.py](examples/restaurant_reservation.py)
- [examples/restaurant_reservation_direct_functions.py](examples/restaurant_reservation_direct_functions.py)

</details>



The Restaurant Reservation Bot demonstrates external system integration, availability checking, and time-based logic using Pipecat Flows. The bot integrates with a simulated restaurant reservation API (`MockReservationSystem`) to check table availability, suggest alternative times when unavailable, and guide users through the booking process. This example primarily showcases direct functions with automatic metadata extraction, with a schema-based variant available for comparison.

## Overview

The bot implements a multi-step reservation flow:
1. Collects party size (1-12 people)
2. Requests preferred dining time (5 PM - 10 PM)
3. Queries `MockReservationSystem.check_availability()` asynchronously
4. Handles two outcomes: available time → confirmation, or unavailable → alternative suggestions
5. Confirms reservation or allows retry with different time

**Key Implementations:**
- Primary: [examples/restaurant_reservation_direct_functions.py:1-344]() - Direct functions with type hints
- Alternative: [examples/restaurant_reservation.py:1-360]() - Explicit `FlowsFunctionSchema` definitions

Sources: [examples/restaurant_reservation_direct_functions.py:7-28](), [examples/restaurant_reservation.py:7-26]()

## System Architecture: External System Integration

**Diagram: Component Integration with MockReservationSystem**

```mermaid
graph TB
    subgraph "Flow Management"
        FlowManager["FlowManager"]
        create_initial_node["create_initial_node()"]
        create_time_selection_node["create_time_selection_node()"]
        create_confirmation_node["create_confirmation_node()"]
        create_no_availability_node["create_no_availability_node()"]
        create_end_node["create_end_node()"]
    end
    
    subgraph "Direct Function Handlers"
        collect_party_size["collect_party_size(flow_manager, size)"]
        check_availability["check_availability(flow_manager, time, party_size)"]
        end_conversation["end_conversation(flow_manager)"]
    end
    
    subgraph "External System Simulation"
        MockReservationSystem["MockReservationSystem"]
        check_avail_method["check_availability(party_size, requested_time)"]
        booked_times["booked_times: {'7:00 PM', '8:00 PM'}"]
    end
    
    subgraph "Result Types"
        PartySizeResult["PartySizeResult(size, status)"]
        TimeResult["TimeResult(status, time, available, alternative_times)"]
    end
    
    FlowManager -->|"initialize()"| create_initial_node
    create_initial_node -->|"functions=[collect_party_size]"| collect_party_size
    collect_party_size -->|"returns"| PartySizeResult
    collect_party_size -->|"next_node"| create_time_selection_node
    
    create_time_selection_node -->|"functions=[check_availability]"| check_availability
    check_availability -->|"await"| check_avail_method
    check_avail_method -->|"checks"| booked_times
    check_avail_method -->|"returns (is_available, alternatives)"| check_availability
    
    check_availability -->|"returns"| TimeResult
    check_availability -->|"if available"| create_confirmation_node
    check_availability -->|"if not available"| create_no_availability_node
    
    create_confirmation_node -->|"functions=[end_conversation]"| end_conversation
    create_no_availability_node -->|"functions=[check_availability, end_conversation]"| check_availability
    end_conversation -->|"next_node"| create_end_node
```

Sources: [examples/restaurant_reservation_direct_functions.py:76-103](), [examples/restaurant_reservation_direct_functions.py:120-168](), [examples/restaurant_reservation_direct_functions.py:171-253]()

## MockReservationSystem: Simulated External API

The `MockReservationSystem` class simulates a restaurant booking API with realistic async behavior and availability logic.

**Class Definition:**

| Component | Value | Purpose |
|-----------|-------|---------|
| `booked_times` | `{"7:00 PM", "8:00 PM"}` | Times unavailable for booking |
| `check_availability()` | `async` method | Validates time + party size |
| API delay | `await asyncio.sleep(0.5)` | Simulates network latency |

**Method Signature:**
`check_availability(party_size: int, requested_time: str) -> tuple[bool, list[str]]` [examples/restaurant_reservation_direct_functions.py:83-85]()

**Return Values:**
- `is_available: bool` - Whether the requested time is available [examples/restaurant_reservation_direct_functions.py:91-91]()
- `alternatives: list[str]` - Alternative times when unavailable (e.g., `["5:00 PM", "6:00 PM", "9:00 PM", "10:00 PM"]`) [examples/restaurant_reservation_direct_functions.py:94-97]()

**Integration Pattern:**
The system demonstrates async external API integration within flow handlers. The `check_availability` function handler awaits the mock API call and uses the response to determine node transitions [examples/restaurant_reservation_direct_functions.py:149-162]().

Sources: [examples/restaurant_reservation_direct_functions.py:76-101](), [examples/restaurant_reservation.py:74-99]()

## Direct Functions Implementation

Direct functions use Python type hints and docstrings for automatic schema generation. The `FlowsDirectFunctionWrapper` extracts metadata from function signatures without explicit schema definitions.

**Diagram: Direct Function Handler Structure**

```mermaid
graph LR
    subgraph "Function Signature"
        async_def["async def collect_party_size"]
        params["flow_manager: FlowManager, size: int"]
        return_type["tuple[PartySizeResult, NodeConfig]"]
    end
    
    subgraph "Docstring Metadata"
        description["'Record the number of people in the party.'"]
        args_doc["Args: size (int): Number...Must be between 1 and 12"]
    end
    
    subgraph "Automatic Extraction"
        FlowsDirectFunctionWrapper["FlowsDirectFunctionWrapper"]
        schema["Generated FlowsFunctionSchema"]
    end
    
    subgraph "Function Body"
        result["PartySizeResult(size=size, status='success')"]
        next_node["create_time_selection_node()"]
        return_tuple["return result, next_node"]
    end
    
    async_def --> params
    params --> return_type
    description --> args_doc
    
    async_def --> FlowsDirectFunctionWrapper
    description --> FlowsDirectFunctionWrapper
    args_doc --> FlowsDirectFunctionWrapper
    params --> FlowsDirectFunctionWrapper
    
    FlowsDirectFunctionWrapper --> schema
    
    return_type --> result
    result --> return_tuple
    next_node --> return_tuple
```

### collect_party_size Handler

```python
async def collect_party_size(
    flow_manager: FlowManager, size: int
) -> tuple[PartySizeResult, NodeConfig]:
    """
    Record the number of people in the party.

    Args:
        size (int): Number of people in the party. Must be between 1 and 12.
    """
    result = PartySizeResult(size=size, status="success")
    next_node = create_time_selection_node()
    return result, next_node
```

**Metadata Extraction:**
- `name`: `"collect_party_size"` (from function name) [examples/restaurant_reservation_direct_functions.py:120-121]()
- `description`: `"Record the number of people in the party."` (from docstring) [examples/restaurant_reservation_direct_functions.py:124-124]()
- `properties.size.type`: `"integer"` (from type hint `int`) [examples/restaurant_reservation_direct_functions.py:121-121]()
- `properties.size.description`: `"Number of people...Must be between 1 and 12"` (from Args section) [examples/restaurant_reservation_direct_functions.py:127-127]()
- `required`: `["size"]` (non-optional parameter)

Sources: [examples/restaurant_reservation_direct_functions.py:120-135]()

### check_availability Handler with External Integration

```python
async def check_availability(
    flow_manager: FlowManager, time: str, party_size: int
) -> tuple[TimeResult, NodeConfig]:
    """
    Check availability for requested time.

    Args:
        time (str): Requested reservation time in "HH:MM AM/PM" format. Must be between 5 PM and 10 PM.
        party_size (int): Number of people in the party.
    """
    # External API call with async/await
    is_available, alternative_times = await reservation_system.check_availability(party_size, time)
    
    result = TimeResult(
        status="success", 
        time=time, 
        available=is_available, 
        alternative_times=alternative_times
    )
    
    # Conditional node transition based on availability
    if is_available:
        next_node = create_confirmation_node()
    else:
        next_node = create_no_availability_node(alternative_times)
    
    return result, next_node
```

**Key Features:**
1. **Async external call**: `await reservation_system.check_availability(party_size, time)` [examples/restaurant_reservation_direct_functions.py:149-149]()
2. **Conditional logic**: Different nodes based on `is_available` [examples/restaurant_reservation_direct_functions.py:157-160]()
3. **Data passing**: `alternative_times` passed to `create_no_availability_node()` [examples/restaurant_reservation_direct_functions.py:160-160]()
4. **Result typing**: `TimeResult` includes availability status and alternatives [examples/restaurant_reservation_direct_functions.py:152-154]()

Sources: [examples/restaurant_reservation_direct_functions.py:138-162]()

## Availability Checking and Time-Based Logic

**Diagram: Availability Check Flow**

```mermaid
graph TD
    User_Input["User provides time<br/>'I'd like 7 PM'"]
    LLM_Extract["LLM extracts<br/>time='7:00 PM'<br/>party_size=4"]
    
    check_availability_call["check_availability(flow_manager, '7:00 PM', 4)"]
    
    api_call["await reservation_system.check_availability(4, '7:00 PM')"]
    
    check_booked["time in booked_times?"]
    
    available["is_available = True<br/>alternatives = []"]
    unavailable["is_available = False<br/>alternatives = ['5:00 PM', '6:00 PM', '9:00 PM', '10:00 PM']"]
    
    result_available["TimeResult(status='success', time='7:00 PM',<br/>available=True, alternative_times=[])"]
    result_unavailable["TimeResult(status='success', time='7:00 PM',<br/>available=False, alternative_times=[...])"]
    
    node_confirm["create_confirmation_node()"]
    node_no_avail["create_no_availability_node(alternative_times)"]
    
    User_Input --> LLM_Extract
    LLM_Extract --> check_availability_call
    check_availability_call --> api_call
    api_call --> check_booked
    
    check_booked -->|"No"| available
    check_booked -->|"Yes"| unavailable
    
    available --> result_available
    unavailable --> result_unavailable
    
    result_available --> node_confirm
    result_unavailable --> node_no_avail
```

### Alternative Time Suggestion Logic

When a requested time is unavailable, `create_no_availability_node()` dynamically generates a node with alternative times [examples/restaurant_reservation_direct_functions.py:216-232]():

```python
def create_no_availability_node(alternative_times: list[str]) -> NodeConfig:
    """Create node for handling no availability."""
    times_list = ", ".join(alternative_times)  # e.g., "5:00 PM, 6:00 PM, 9:00 PM, 10:00 PM"
    return NodeConfig(
        name="no_availability",
        task_messages=[
            {
                "role": "developer",
                "content": (
                    f"Apologize that the requested time is not available. "
                    f"Suggest these alternative times: {times_list}. "
                    "Ask if they'd like to try one of these times."
                ),
            }
        ],
        functions=[check_availability, end_conversation],
    )
```

**Key Features:**
1. **Dynamic content**: `task_messages` includes specific alternatives [examples/restaurant_reservation_direct_functions.py:224-228]()
2. **Function reuse**: Same `check_availability` function for retry [examples/restaurant_reservation_direct_functions.py:231-231]()
3. **Exit option**: `end_conversation` allows user to cancel [examples/restaurant_reservation_direct_functions.py:231-231]()

Sources: [examples/restaurant_reservation_direct_functions.py:216-232]()

## Conversation Flow States

**Diagram: State Transitions with Availability Branching**

```mermaid
stateDiagram-v2
    [*] --> initial: "await flow_manager.initialize(create_initial_node(wait_for_user))"
    
    initial --> get_time: "collect_party_size() -> create_time_selection_node()"
    
    get_time --> confirm: "check_availability() -> is_available=True<br/>create_confirmation_node()"
    get_time --> no_availability: "check_availability() -> is_available=False<br/>create_no_availability_node(alternatives)"
    
    no_availability --> confirm: "check_availability() -> is_available=True"
    no_availability --> end: "end_conversation() -> create_end_node()"
    
    confirm --> end: "end_conversation() -> create_end_node()"
    
    end --> [*]: "post_actions: [{'type': 'end_conversation'}]"
    
    note right of initial
        NodeConfig: name="initial"
        Functions: [collect_party_size]
        Validates: size (1-12)
    end note
    
    note right of get_time
        NodeConfig: name="get_time"
        Functions: [check_availability]
        Validates: time format (5 PM - 10 PM)
    end note
    
    note right of no_availability
        NodeConfig: name="no_availability"
        Dynamic task_messages with alternatives
        Functions: [check_availability, end_conversation]
    end note
    
    note right of confirm
        NodeConfig: name="confirm"
        Functions: [end_conversation]
    end note
```

Sources: [examples/restaurant_reservation_direct_functions.py:171-253]()

## Function Definition Comparison: Schema vs. Direct

The bot is implemented in two variants demonstrating different function definition approaches.

### Direct Functions (Primary Example)

Direct functions pass Python callables directly to `NodeConfig.functions` [examples/restaurant_reservation_direct_functions.py:182-182]():

```python
# Node configuration with direct functions
return NodeConfig(
    name="initial",
    functions=[collect_party_size],  # Python function reference
    ...
)
```

Sources: [examples/restaurant_reservation_direct_functions.py:171-184]()

### Schema-Based Functions (Alternative Example)

Explicit `FlowsFunctionSchema` objects with manual metadata [examples/restaurant_reservation.py:154-160]():

```python
party_size_schema = FlowsFunctionSchema(
    name="collect_party_size",
    handler=collect_party_size,
    description="Record the number of people in the party",
    properties={
        "size": {
            "type": "integer", 
            "minimum": 1, 
            "maximum": 12
        }
    },
    required=["size"],
)

# Node configuration with schema
return NodeConfig(
    name="initial",
    functions=[party_size_schema],  # FlowsFunctionSchema object
    ...
)
```

Sources: [examples/restaurant_reservation.py:154-160](), [examples/restaurant_reservation.py:187-200]()

### Comparison Table

| Aspect | Direct Functions | Schema-Based |
|--------|-----------------|--------------|
| Definition location | Function signature + docstring | Explicit `FlowsFunctionSchema` |
| Metadata source | Automatic extraction | Manual specification |
| Validation | Type hints (`int`, `str`) | JSON Schema fields (`minimum`, `pattern`) |
| Handler reference | Implicit (same function) | Explicit (`handler=` parameter) |
| Code verbosity | Low | High |
| Validation control | Limited | Full |
| Best for | Rapid development | Complex validation |

Sources: [examples/restaurant_reservation_direct_functions.py:120-167](), [examples/restaurant_reservation.py:154-183]()


## Node Configuration Details

### Node Factory Functions

All nodes are created via factory functions returning `NodeConfig` objects:

| Function | Returns | Key Configuration |
|----------|---------|------------------|
| `create_initial_node(wait_for_user: bool)` | `NodeConfig` | `respond_immediately: not wait_for_user` [examples/restaurant_reservation_direct_functions.py:183-183]() |
| `create_time_selection_node()` | `NodeConfig` | `functions: [check_availability]` [examples/restaurant_reservation_direct_functions.py:198-198]() |
| `create_confirmation_node()` | `NodeConfig` | `functions: [end_conversation]` [examples/restaurant_reservation_direct_functions.py:212-212]() |
| `create_no_availability_node(alternative_times)` | `NodeConfig` | Dynamic `task_messages` with alternatives [examples/restaurant_reservation_direct_functions.py:222-228]() |
| `create_end_node()` | `NodeConfig` | `post_actions: [EndConversationAction()]` [examples/restaurant_reservation_direct_functions.py:249-249]() |

### create_initial_node Configuration

```python
def create_initial_node(wait_for_user: bool) -> NodeConfig:
    return NodeConfig(
        name="initial",
        role_message="You are a restaurant reservation assistant for La Maison, an upscale French restaurant. Be casual and friendly. This is a voice conversation, so avoid special characters and emojis.",
        task_messages=[
            {
                "role": "developer",
                "content": "Warmly greet the customer and ask how many people are in their party. This is your only job for now; if the customer asks for something else, politely remind them you can't do it.",
            }
        ],
        functions=[collect_party_size],
        respond_immediately=not wait_for_user,
    )
```

Sources: [examples/restaurant_reservation_direct_functions.py:171-184]()

## Pipeline Integration and Service Configuration

**Diagram: Pipecat Pipeline Assembly**

```mermaid
graph LR
    transport_input["transport.input()"]
    DeepgramSTTService["DeepgramSTTService(api_key)"]
    context_user["context_aggregator.user()"]
    create_llm["create_llm()"]
    CartesiaTTSService["CartesiaTTSService(api_key, voice_id)"]
    transport_output["transport.output()"]
    context_assistant["context_aggregator.assistant()"]
    
    transport_input --> DeepgramSTTService
    DeepgramSTTService --> context_user
    context_user --> create_llm
    create_llm --> CartesiaTTSService
    CartesiaTTSService --> transport_output
    transport_output --> context_assistant
    
    Pipeline["Pipeline([...])"]
    PipelineTask["PipelineTask(pipeline, params)"]
    
    context_user --> Pipeline
    Pipeline --> PipelineTask
```

### Service Initialization

```python
stt = DeepgramSTTService(api_key=os.getenv("DEEPGRAM_API_KEY"))
tts = CartesiaTTSService(
    api_key=os.getenv("CARTESIA_API_KEY"),
    voice_id="71a7ad14-091c-4e8e-a314-022ece01c121",  # British Reading Lady
)
llm = create_llm()  # Multi-provider support via utils.py

context = LLMContext()
context_aggregator = LLMContextAggregatorPair(
    context,
    user_params=LLMUserAggregatorParams(vad_analyzer=SileroVADAnalyzer()),
)

pipeline = Pipeline([
    transport.input(),
    stt,
    context_aggregator.user(),
    llm,
    tts,
    transport.output(),
    context_aggregator.assistant(),
])

task = PipelineTask(pipeline, params=PipelineParams(allow_interruptions=True))
```

Sources: [examples/restaurant_reservation_direct_functions.py:259-284]()

## Flow Initialization and Event Handling

The bot initializes when the client connects and uses a command-line flag to control initial behavior:

```python
@transport.event_handler("on_client_connected")
async def on_client_connected(transport, client):
    # Kick off the conversation.
    await flow_manager.initialize(create_initial_node(wait_for_user))
```

Sources: [examples/restaurant_reservation_direct_functions.py:293-296]()

---

# Page: Insurance Quote Bot

# Insurance Quote Bot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/insurance_quote.py](examples/insurance_quote.py)

</details>



This page documents the Insurance Quote Bot example, which demonstrates a multi-stage data collection flow for calculating insurance quotes. The example showcases sequential information gathering, dynamic calculation logic, and iterative option adjustment within a conversational interface.

For branching conversation patterns, see [Food Ordering Bot](#7.3). For data validation and verification loops, see [Patient Intake Bot](#7.2). For external system integration, see [Restaurant Reservation Bot](#7.4).

**Sources:** [examples/insurance_quote.py:6-31]()

## Overview

The Insurance Quote Bot implements a structured conversation flow that:

- **Collects user information sequentially**: Age followed by marital status [examples/insurance_quote.py:109-136]().
- **Calculates insurance premiums dynamically**: Based on age category (young/adult) and marital status (single/married) [examples/insurance_quote.py:139-159]().
- **Allows coverage adjustment**: Users can modify coverage amounts and deductibles to see updated quotes [examples/insurance_quote.py:161-181]().
- **Demonstrates state-based calculations**: Each node uses previously collected data to perform calculations [examples/insurance_quote.py:116-133]().
- **Uses FlowsFunctionSchema**: Explicit schema definitions with typed properties and required fields [examples/insurance_quote.py:204-211]().

The implementation uses dynamic flows where each function handler returns a tuple of `(result, next_node)` to determine the conversation path [examples/insurance_quote.py:121-188]().

**Sources:** [examples/insurance_quote.py:6-21](), [examples/insurance_quote.py:109-188]()

## Conversation Flow Architecture

```mermaid
stateDiagram-v2
    [*] --> initial: "flow_manager.initialize(create_initial_node())"
    
    state initial {
        [*] --> "Collect Age": "System prompts for age"
        "Collect Age" --> collect_age: "User provides age"
    }
    
    initial --> marital_status: "collect_age handler returns create_marital_status_node()"
    
    state marital_status {
        [*] --> "Collect Status": "System prompts for status"
        "Collect Status" --> collect_marital_status: "User provides status"
    }
    
    marital_status --> quote_calculation: "collect_marital_status handler returns create_quote_calculation_node()"
    
    state quote_calculation {
        [*] --> Calculate: "System calculates quote"
        Calculate --> calculate_quote: "LLM calls function"
    }
    
    quote_calculation --> quote_results: "calculate_quote handler returns create_quote_results_node()"
    
    state quote_results {
        [*] --> Present: "System presents quote"
        Present --> AdjustOrEnd: "User decision"
        AdjustOrEnd --> update_coverage: "User adjusts coverage"
        AdjustOrEnd --> end_quote: "User satisfied"
        update_coverage --> Present: "Recalculate and present"
    }
    
    quote_results --> quote_results: "update_coverage returns create_quote_results_node()"
    quote_results --> end: "end_quote returns create_end_node()"
    
    state end {
        [*] --> Farewell: "System thanks user"
    }
    
    end --> [*]: "post_actions: end_conversation"
```

**Sources:** [examples/insurance_quote.py:109-189](), [examples/insurance_quote.py:192-334]()

## Type Definitions and Results

The example defines structured result types to provide type safety for function return values. In Pipecat Flows v1.1.0, function handlers return a tuple of `(Any, NodeConfig)` [examples/insurance_quote.py:109-111]().

```mermaid
classDiagram
    class InsuranceQuote {
        <<TypedDict>>
        +monthly_premium: float
        +coverage_amount: int
        +deductible: int
    }
    
    class AgeCollectionResult {
        <<TypedDict>>
        +age: int
    }
    
    class MaritalStatusResult {
        <<TypedDict>>
        +marital_status: str
    }
    
    class QuoteCalculationResult {
        <<TypedDict>>
        +monthly_premium: float
        +coverage_amount: int
        +deductible: int
    }
    
    class CoverageUpdateResult {
        <<TypedDict>>
        +monthly_premium: float
        +coverage_amount: int
        +deductible: int
    }
    
    InsuranceQuote <|-- QuoteCalculationResult
    InsuranceQuote <|-- CoverageUpdateResult
```

**Key characteristics:**
- `AgeCollectionResult` [examples/insurance_quote.py:83-84](): Contains the collected age integer.
- `MaritalStatusResult` [examples/insurance_quote.py:87-88](): Contains the marital status string.
- `QuoteCalculationResult` [examples/insurance_quote.py:91-92](): Inherits from `InsuranceQuote` [examples/insurance_quote.py:77-80]().
- `CoverageUpdateResult` [examples/insurance_quote.py:95-96](): Inherits from `InsuranceQuote`, used for adjusted quotes.

**Sources:** [examples/insurance_quote.py:77-97]()

## Insurance Rate Structure

The calculation system uses a static rate table to determine premiums:

| Rate Key | Base Rate ($) | Risk Multiplier |
|----------|--------------|-----------------|
| `young_single` | 150 | 1.5 |
| `young_married` | 130 | 1.3 |
| `adult_single` | 100 | 1.0 |
| `adult_married` | 90 | 0.9 |

**Rate calculation logic:**
1. Age categorization: `"young"` if age < 25, else `"adult"` [examples/insurance_quote.py:145]().
2. Rate key construction: `f"{age_category}_{marital_status}"` [examples/insurance_quote.py:146]().
3. Premium calculation: `base_rate * risk_multiplier` [examples/insurance_quote.py:150]().

The `INSURANCE_RATES` dictionary at lines 100-105 defines these rates. The `calculate_quote` handler at lines 138-158 implements the lookup and calculation logic.

**Sources:** [examples/insurance_quote.py:100-105](), [examples/insurance_quote.py:138-158]()

## Function Handlers

```mermaid
graph TD
    subgraph "collect_age Handler"
        CA_Input["args: FlowArgs<br/>flow_manager: FlowManager"]
        CA_Store["Store in state:<br/>flow_manager.state['age'] = age"]
        CA_Result["Create AgeCollectionResult<br/>with age value"]
        CA_Next["next_node = create_marital_status_node()"]
        CA_Return["return (result, next_node)"]
        
        CA_Input --> CA_Store
        CA_Store --> CA_Result
        CA_Result --> CA_Next
        CA_Next --> CA_Return
    end
    
    subgraph "collect_marital_status Handler"
        CM_Input["args: FlowArgs<br/>flow_manager: FlowManager"]
        CM_Result["Create MaritalStatusResult<br/>with marital_status"]
        CM_Retrieve["Retrieve age from<br/>flow_manager.state['age']"]
        CM_Next["next_node = create_quote_calculation_node<br/>(age, status)"]
        CM_Return["return (result, next_node)"]
        
        CM_Input --> CM_Result
        CM_Input --> CM_Retrieve
        CM_Result --> CM_Next
        CM_Retrieve --> CM_Next
        CM_Next --> CM_Return
    end
    
    subgraph "calculate_quote Handler"
        CQ_Input["args: FlowArgs<br/>(age, marital_status)"]
        CQ_Category["Determine age_category:<br/>young if age < 25 else adult"]
        CQ_Lookup["rate_key = f'{age_category}_{marital_status}'<br/>rates = INSURANCE_RATES.get(rate_key)"]
        CQ_Calc["monthly_premium = base_rate * risk_multiplier"]
        CQ_Result["Create QuoteCalculationResult<br/>(premium, coverage=250000, deductible=1000)"]
        CQ_Next["next_node = create_quote_results_node(result)"]
        CQ_Return["return (result, next_node)"]
        
        CQ_Input --> CQ_Category
        CQ_Category --> CQ_Lookup
        CQ_Lookup --> CQ_Calc
        CQ_Calc --> CQ_Result
        CQ_Result --> CQ_Next
        CQ_Next --> CQ_Return
    end
```

### collect_age Handler

Location: [examples/insurance_quote.py:109-121]()

**Signature:** `async def collect_age(args: FlowArgs, flow_manager: FlowManager) -> tuple[AgeCollectionResult, NodeConfig]`

**Purpose:** Extract age from function arguments, store in flow manager state, and transition to marital status collection.

**State management:** Stores age in `flow_manager.state["age"]` [examples/insurance_quote.py:116]() for later retrieval by `collect_marital_status`.

### collect_marital_status Handler

Location: [examples/insurance_quote.py:124-135]()

**Signature:** `async def collect_marital_status(args: FlowArgs, flow_manager: FlowManager) -> tuple[MaritalStatusResult, NodeConfig]`

**Purpose:** Extract marital status and retrieve previously stored age to create the quote calculation node.

**Key operation:** Retrieves `flow_manager.state["age"]` and passes both values to `create_quote_calculation_node(flow_manager.state["age"], status)` [examples/insurance_quote.py:133]().

### calculate_quote Handler

Location: [examples/insurance_quote.py:138-158]()

**Signature:** `async def calculate_quote(args: FlowArgs) -> tuple[QuoteCalculationResult, NodeConfig]`

**Purpose:** Calculate insurance premium based on age and marital status using the `INSURANCE_RATES` lookup table.

**Algorithm:**
1. Extract `age` and `marital_status` from args [examples/insurance_quote.py:140-141]().
2. Categorize age: `age_category = "young" if age < 25 else "adult"` [examples/insurance_quote.py:145]().
3. Build rate key: `rate_key = f"{age_category}_{marital_status}"` [examples/insurance_quote.py:146]().
4. Lookup rates: `rates = INSURANCE_RATES.get(rate_key, INSURANCE_RATES["adult_single"])` [examples/insurance_quote.py:147]().
5. Calculate: `monthly_premium = rates["base_rate"] * rates["risk_multiplier"]` [examples/insurance_quote.py:150]().

**Default coverage:** Sets `coverage_amount=250000` and `deductible=1000` as initial values [examples/insurance_quote.py:154-155]().

### update_coverage Handler

Location: [examples/insurance_quote.py:161-180]()

**Signature:** `async def update_coverage(args: FlowArgs) -> tuple[CoverageUpdateResult, NodeConfig]`

**Purpose:** Recalculate premium when user requests coverage or deductible changes.

**Calculation logic:**
- Base premium: `monthly_premium = (coverage_amount / 250000) * 100` [examples/insurance_quote.py:170]().
- Deductible discount: Apply 10% discount if `deductible > 1000` [examples/insurance_quote.py:171-172]().

**Returns:** Creates new `create_quote_results_node(result)` [examples/insurance_quote.py:179]() with updated values, allowing iterative adjustment.

### end_quote Handler

Location: [examples/insurance_quote.py:183-188]()

**Signature:** `async def end_quote(args: FlowArgs) -> tuple[Any, NodeConfig]`

**Purpose:** Transition to the final node when user is satisfied with the quote.

**Sources:** [examples/insurance_quote.py:109-188]()

## Node Configuration Pattern

The example demonstrates a pattern where node creation functions accept parameters that customize the node's behavior:

```mermaid
graph LR
    subgraph "Static Node Creators"
        CIN["create_initial_node()"]
        CMS["create_marital_status_node()"]
        CEN["create_end_node()"]
    end
    
    subgraph "Parameterized Node Creators"
        CQC["create_quote_calculation_node<br/>(age: int, marital_status: str)"]
        CQR["create_quote_results_node<br/>(quote: InsuranceQuote)"]
    end
    
    subgraph "Node Configuration Components"
        Role["role_message:<br/>System personality"]
        Task["task_messages:<br/>Step-specific instructions"]
        Funcs["functions:<br/>FlowsFunctionSchema list"]
        Actions["post_actions:<br/>end_conversation"]
    end
    
    CIN --> Role
    CIN --> Task
    CIN --> Funcs
    
    CQC --> Task
    CQC --> Funcs
    
    CQR --> Task
    CQR --> Funcs
    
    CEN --> Task
    CEN --> Actions
```

### create_initial_node

Location: [examples/insurance_quote.py:192-212]()

**Returns:** `NodeConfig` with:
- `name="initial"` [examples/insurance_quote.py:193]()
- `role_message`: Defines the assistant as a friendly insurance agent [examples/insurance_quote.py:194]()
- `task_messages`: Instructs to ask for customer's age [examples/insurance_quote.py:200]()
- `functions`: Single `FlowsFunctionSchema` for `collect_age` with `properties={"age": {"type": "integer"}}` [examples/insurance_quote.py:204-211]()

### create_marital_status_node

Location: [examples/insurance_quote.py:215-234]()

**Returns:** `NodeConfig` with:
- `name="marital_status"` [examples/insurance_quote.py:216]()
- `task_messages`: Instructs to ask about marital status for premium calculation [examples/insurance_quote.py:222]()
- `functions`: Single `FlowsFunctionSchema` for `collect_marital_status` with enum property `["single", "married"]` [examples/insurance_quote.py:226-232]()

### create_quote_calculation_node

Location: [examples/insurance_quote.py:237-263]()

**Parameters:**
- `age: int` - The customer's age
- `marital_status: str` - The customer's marital status

**Returns:** `NodeConfig` with:
- `name="quote_calculation"` [examples/insurance_quote.py:238]()
- `task_messages`: Interpolates age and marital status into instructions: `f"Calculate a quote for {age} year old {marital_status} customer."` [examples/insurance_quote.py:244]()
- `functions`: Single `FlowsFunctionSchema` for `calculate_quote` requiring both `age` and `marital_status` arguments [examples/insurance_quote.py:248-261]()

**Pattern:** This demonstrates passing collected data into node creation to customize subsequent behavior.

### create_quote_results_node

Location: [examples/insurance_quote.py:266-307]()

**Parameters:**
- `quote: Union[QuoteCalculationResult, CoverageUpdateResult]` - Current quote data

**Returns:** `NodeConfig` with:
- `name="quote_results"` [examples/insurance_quote.py:267]()
- `task_messages`: Embeds quote details in system instructions [examples/insurance_quote.py:273-277]():
  ```python
  f"Quote details:\n"
  f"Monthly Premium: ${quote['monthly_premium']:.2f}\n"
  f"Coverage Amount: ${quote['coverage_amount']:,}\n"
  f"Deductible: ${quote['deductible']:,}\n\n"
  ```
- `functions`: Two `FlowsFunctionSchema` entries:
  - `update_coverage` - Allows adjusting `coverage_amount` and `deductible` [examples/insurance_quote.py:281-294]()
  - `end_quote` - Completes the quote process [examples/insurance_quote.py:295-305]()

**Pattern:** Embedding data in `task_messages` allows the LLM to reference specific values when generating responses, ensuring accuracy.

### create_end_node

Location: [examples/insurance_quote.py:310-324]()

**Returns:** `NodeConfig` with:
- `name="end"` [examples/insurance_quote.py:311]()
- `task_messages`: Instructs to thank customer and mention follow-up [examples/insurance_quote.py:317]()
- `post_actions`: `[{"type": "end_conversation"}]` terminates the session [examples/insurance_quote.py:321-323]()

**Sources:** [examples/insurance_quote.py:192-324]()

## FlowsFunctionSchema Usage

The example uses `FlowsFunctionSchema` for explicit function definitions rather than direct functions:

```mermaid
graph TB
    subgraph "FlowsFunctionSchema Structure"
        Schema["FlowsFunctionSchema"]
        Name["name: str<br/>'collect_age'"]
        Desc["description: str<br/>'Record customer age'"]
        Props["properties: dict<br/>{'age': {'type': 'integer'}}"]
        Req["required: list[str]<br/>['age']"]
        Handler["handler: Callable<br/>collect_age function"]
        
        Schema --> Name
        Schema --> Desc
        Schema --> Props
        Schema --> Req
        Schema --> Handler
    end
    
    subgraph "LLM Adapter Processing"
        Schema2["FlowsFunctionSchema"]
        Convert["LLMAdapter.convert_to_function_schema"]
        Provider["Provider-specific format<br/>(OpenAI/Anthropic/Google/Bedrock)"]
        Register["LLM.register_function"]
        
        Schema2 --> Convert
        Convert --> Provider
        Provider --> Register
    end
```

**Example from initial node (lines 204-211):**

```python
FlowsFunctionSchema(
    name="collect_age",
    description="Record customer's age",
    properties={"age": {"type": "integer"}},
    required=["age"],
    handler=collect_age,
)
```

**Benefits over direct functions:**
1. **Explicit type definitions**: Properties dictionary specifies exact JSON schema.
2. **Enum constraints**: See `marital_status` property with `enum=["single", "married"]` at line 229.
3. **Required field control**: Explicitly list which parameters are mandatory.
4. **Handler separation**: Function definition and implementation are separate concerns.

**Enum example from marital_status_node (lines 226-232):**

```python
FlowsFunctionSchema(
    name="collect_marital_status",
    description="Record marital status after customer provides it",
    properties={
        "marital_status": {"type": "string", "enum": ["single", "married"]}
    },
    required=["marital_status"],
    handler=collect_marital_status,
)
```

**Sources:** [examples/insurance_quote.py:204-211](), [examples/insurance_quote.py:226-232]()

## State Management Flow

```mermaid
sequenceDiagram
    participant User
    participant FlowManager
    participant State as flow_manager.state
    participant Handler as Function Handler
    participant Node as Node Creator
    
    User->>FlowManager: Provides age: 22
    FlowManager->>Handler: collect_age(args, flow_manager)
    Handler->>State: state["age"] = 22
    Handler->>Node: create_marital_status_node()
    Node-->>Handler: NodeConfig
    Handler-->>FlowManager: (result, next_node)
    
    FlowManager->>FlowManager: Transition to marital_status node
    
    User->>FlowManager: Provides status: "single"
    FlowManager->>Handler: collect_marital_status(args, flow_manager)
    Handler->>State: Retrieve state["age"]
    State-->>Handler: 22
    Handler->>Node: create_quote_calculation_node(22, "single")
    Node-->>Handler: NodeConfig with embedded values
    Handler-->>FlowManager: (result, next_node)
    
    FlowManager->>FlowManager: Transition to quote_calculation node
```

**Key state operations:**

1. **Storage** [examples/insurance_quote.py:116](): `flow_manager.state["age"] = age`
2. **Retrieval** [examples/insurance_quote.py:133](): `flow_manager.state["age"]`
3. **Persistence**: State persists across node transitions within a single conversation.
4. **Scope**: State is conversation-specific, reset on new session.

**Sources:** [examples/insurance_quote.py:109-136]()

## Pipeline and Initialization

The bot setup follows the standard Pipecat Flows pattern:

```mermaid
graph TD
    subgraph "Service Configuration"
        STT["DeepgramSTTService<br/>Speech-to-text"]
        TTS["CartesiaTTSService<br/>Text-to-speech"]
        LLM["create_llm()<br/>Multi-provider support"]
    end
    
    subgraph "Context Management"
        Context["LLMContext<br/>Conversation history"]
        Aggregator["LLMContextAggregatorPair<br/>User/Assistant separation"]
    end
    
    subgraph "Pipeline Construction"
        Pipeline["Pipeline([<br/>  transport.input(),<br/>  stt,<br/>  context_aggregator.user(),<br/>  llm,<br/>  tts,<br/>  transport.output(),<br/>  context_aggregator.assistant()<br/>])"]
    end
    
    subgraph "Flow Manager"
        FM["FlowManager(<br/>  task=task,<br/>  llm=llm,<br/>  context_aggregator=aggregator,<br/>  transport=transport<br/>)"]
        Init["flow_manager.initialize(<br/>  create_initial_node()<br/>)"]
    end
    
    Context --> Aggregator
    Aggregator --> Pipeline
    STT --> Pipeline
    TTS --> Pipeline
    LLM --> Pipeline
    
    Pipeline --> FM
    FM --> Init
```

**Initialization sequence (lines 327-386):**

1. **Service creation** [examples/insurance_quote.py:339-347]():
   - `DeepgramSTTService` for speech recognition.
   - `CartesiaTTSService` for text-to-speech.
   - Multi-provider LLM via `create_llm()` utility.

2. **Context setup** [examples/insurance_quote.py:349-350]():
   - Create `LLMContext()` for conversation history.
   - Wrap in `LLMContextAggregatorPair` for proper frame handling.

3. **Pipeline assembly** [examples/insurance_quote.py:352-362]():
   - Standard Pipecat pipeline ordering.
   - User context aggregator before LLM.
   - Assistant context aggregator after TTS.

4. **Task creation** [examples/insurance_quote.py:364]():
   - `PipelineTask` with `PipelineParams`.

5. **FlowManager initialization** [examples/insurance_quote.py:367-372]():
   - Requires: `task`, `llm`, `context_aggregator`, `transport`.

6. **Client connection handler** [examples/insurance_quote.py:374-378]():
   - Calls `await flow_manager.initialize(create_initial_node())`.
   - Starts conversation flow automatically.

**Sources:** [examples/insurance_quote.py:327-386]()

---

# Page: Warm Transfer Bot

# Warm Transfer Bot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/assets/hold_music/README.md](examples/assets/hold_music/README.md)
- [examples/assets/hold_music/hold_music.py](examples/assets/hold_music/hold_music.py)
- [examples/assets/hold_music/hold_music.wav](examples/assets/hold_music/hold_music.wav)
- [examples/warm_transfer.py](examples/warm_transfer.py)

</details>



## Purpose and Scope

The **Warm Transfer Bot** example demonstrates a sophisticated call transfer scenario where a bot gathers information from a caller before handing them off to a human agent. Unlike a "cold transfer," this "warm" approach ensures the receiving agent is pre-briefed with a summary of the interaction, providing a seamless experience for the customer.

This example highlights the coordination between several Pipecat Flows features:
- **Dynamic Node Transitions**: Moving between customer interaction, hold states, and agent briefing.
- **Action Sequencing**: Using `pre_actions` to mute participants and `post_actions` to trigger the final connection.
- **Context Management**: Utilizing `RESET_WITH_SUMMARY` to condense a long support interaction into a concise briefing for the human agent.
- **Multi-Participant Coordination**: Managing a Daily room with a Bot, a Customer, and a Human Agent using the `DailyTransport`.

Sources: [examples/warm_transfer.py:7-18](), [examples/warm_transfer.py:81-120]()

## Warm Transfer Conversation Flow

The bot follows a structured multi-stage process to manage the handoff between the customer and the agent.

```mermaid
stateDiagram-v2
    [*] --> InitialInteraction: "Bot greets Customer"
    
    state InitialInteraction ["initial_customer_interaction"] {
        [*] --> CheckNeeds
        CheckNeeds --> StoreInfo: "check_store_location_and_hours_of_operation()"
        CheckNeeds --> FailOrder: "start_order() [Returns Error]"
    }
    
    InitialInteraction --> TransferringToAgent: "start_order() triggers transition"
    
    state TransferringToAgent ["transferring_to_human_agent"] {
        [*] --> PlayHoldMusic: "pre_actions: start_hold_music"
        PlayHoldMusic --> MuteCustomer: "pre_actions: mute_customer"
        MuteCustomer --> Wait["Wait for Agent to Join"]
    }
    
    TransferringToAgent --> HumanAgentInteraction: "Agent joins Daily room"
    
    state HumanAgentInteraction ["human_agent_interaction"] {
        [*] --> BriefAgent: "Bot summarizes issue to Agent"
        BriefAgent --> ConfirmReady: "Bot asks Agent if ready"
    }
    
    HumanAgentInteraction --> FinalHandoff: "connect_human_agent_and_customer()"
    
    state FinalHandoff ["end_human_agent_conversation"] {
        [*] --> StopHoldMusic: "post_actions: stop_hold_music"
        StopHoldMusic --> UnmuteCustomer: "post_actions: unmute_customer"
        UnmuteCustomer --> EndBot: "post_actions: end_conversation"
    }
    
    FinalHandoff --> [*]: "Bot leaves; Customer & Agent talk"
```

Sources: [examples/warm_transfer.py:82-121](), [examples/warm_transfer.py:135-152](), [examples/warm_transfer.py:156-205]()

## Architecture Components Mapping

The implementation maps high-level transfer logic to specific code entities within the `pipecat-flows` and `pipecat` frameworks.

```mermaid
graph TB
    subgraph "Flow Entities (Code Space)"
        FM["FlowManager"]
        InitialNode["initial_customer_interaction<br/>NodeConfig"]
        TransferNode["transferring_to_human_agent<br/>NodeConfig"]
        AgentNode["human_agent_interaction<br/>NodeConfig"]
        
        StartOrder["start_order()<br/>Function Handler"]
        ConnectFunc["connect_human_agent_and_customer()<br/>Function Handler"]
    end
    
    subgraph "Transport & Media (System Space)"
        Daily["DailyTransport"]
        Customer["Participant: 'customer'"]
        Agent["Participant: 'agent'"]
        HoldMusic["Subprocess: hold_music.py"]
    end
    
    subgraph "Actions (ActionManager)"
        MuteAction["mute_customer()<br/>Custom Action"]
        MusicAction["start_hold_music()<br/>Custom Action"]
        EndAction["end_conversation<br/>Built-in Action"]
    end

    FM -->|Initializes| InitialNode
    InitialNode -->|Calls| StartOrder
    StartOrder -->|Returns| TransferNode
    
    TransferNode -->|pre_actions| MuteAction
    TransferNode -->|pre_actions| MusicAction
    
    MuteAction -->|update_remote_participants| Daily
    MusicAction -->|Spawns| HoldMusic
    
    Agent -->|on_participant_joined| FM
    FM -->|Transitions| AgentNode
    
    AgentNode -->|Calls| ConnectFunc
    ConnectFunc -->|post_actions| EndAction
```

**Key Code Entities:**
| Entity | File Path | Role |
|--------|-----------|------|
| `FlowManager` | [examples/warm_transfer.py:74]() | Orchestrates the entire multi-node lifecycle. |
| `mute_customer` | [examples/warm_transfer.py:156]() | Custom action handler that modifies Daily participant permissions via `update_remote_participants`. |
| `start_hold_music` | [examples/warm_transfer.py:177]() | Spawns a background subprocess running `hold_music.py` to stream audio. |
| `start_order` | [examples/warm_transfer.py:148]() | A simulated failing function that returns a result and triggers the transition to the transfer node. |
| `ContextStrategy.RESET_WITH_SUMMARY` | [examples/warm_transfer.py:75]() | Strategy used when moving to the agent node to provide a concise briefing. |

Sources: [examples/warm_transfer.py:156-188](), [examples/warm_transfer.py:74-75](), [examples/assets/hold_music/hold_music.py:19-37]()

## State and Context Management

The bot manages state transitions by returning new `NodeConfig` objects from function handlers.

### Transfer Transition Sequence
When the bot fails to process an order, it initiates the transfer. This involves a transition from the customer-facing node to a transition node that handles hold music and waits for a human participant.

```mermaid
sequenceDiagram
    participant C as Customer
    participant FM as FlowManager
    participant LLM as LLMService
    participant AM as ActionManager
    participant T as DailyTransport

    C->>LLM: "I'd like to place an order."
    LLM->>FM: Call start_order()
    FM->>FM: Handler returns transferring_to_human_agent Node
    
    Note over FM: Node Transition Started
    
    FM->>AM: Execute pre_actions
    AM->>T: mute_customer() (Revoke canSend)
    AM->>T: start_hold_music() (Stream WAV)
    
    Note over C: Customer hears hold music and is muted.
    
    T-->>FM: on_participant_joined (Agent)
    FM->>FM: Transition to human_agent_interaction
    
    Note over FM: RESET_WITH_SUMMARY applied
    
    FM->>LLM: Provide summary of customer's failed order
    LLM->>T: "Hello Agent, the customer tried to order but..."
```

**Implementation Details:**
- **Muting**: The `mute_customer` action uses `transport.update_remote_participants` to set `permissions: {"canSend": []}` for the participant identified as the customer. [examples/warm_transfer.py:166-174]()
- **Context Strategy**: The `human_agent_interaction` node is configured with `ContextStrategy.RESET_WITH_SUMMARY`. This ensures the LLM generates a concise briefing for the human agent based on previous interaction history. [examples/warm_transfer.py:74-75]()
- **Hold Music**: The hold music is managed as a separate subprocess to ensure it continues playing independently of the bot's speech processing. [examples/warm_transfer.py:179-188]()

Sources: [examples/warm_transfer.py:156-175](), [examples/warm_transfer.py:177-189](), [examples/warm_transfer.py:104-108]()

## Key Function Handlers

### `start_order`
This function simulates a failure in the bot's capabilities. It returns a `StartOrderResult` with `status="error"` and the next node configuration determined by `next_node_after_customer_task`.
[examples/warm_transfer.py:148-152]()

### `check_store_location_and_hours_of_operation`
A successful interaction handler that provides store details and allows the conversation to continue.
[examples/warm_transfer.py:135-146]()

### `mute_customer` and `unmute_customer`
These are custom action handlers that interact directly with the `DailyTransport` to manage participant permissions. `mute_customer` revokes `canSend` to prevent the customer from being heard by the agent during the briefing.
[examples/warm_transfer.py:156-175](), [examples/warm_transfer.py:207-225]()

Sources: [examples/warm_transfer.py:135-152](), [examples/warm_transfer.py:156-175](), [examples/warm_transfer.py:207-225]()

## Action Sequencing

The flow uses actions to coordinate the transition between the customer and the human agent.

| Phase | Action Type | Action Function | Purpose |
|-------|-------------|-----------------|---------|
| **Hold Start** | `pre_actions` | `mute_customer` | Prevents customer from interrupting agent briefing. |
| **Hold Start** | `pre_actions` | `start_hold_music` | Provides audio feedback to the customer via `hold_music.py`. |
| **Handoff** | `post_actions` | `stop_hold_music` | Terminates the hold music subprocess. |
| **Handoff** | `post_actions` | `unmute_customer` | Restores the customer's `canSend` permission. |
| **Handoff** | `post_actions` | `end_conversation` | Bot performs final cleanup and leaves the room. |

Sources: [examples/warm_transfer.py:104-121](), [examples/warm_transfer.py:156-189](), [examples/warm_transfer.py:207-242]()

---

# Page: Podcast Interview Bot

# Podcast Interview Bot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/podcast_interview.py](examples/podcast_interview.py)

</details>



The Podcast Interview Bot demonstrates a sophisticated multi-stage conversational flow designed to simulate a professional podcast environment. It showcases how to use `FlowsFunctionSchema` and `NodeConfig` to manage transitions between distinct phases: guest introduction, topic selection, deep-dive interviewing with dynamic question generation, and a structured wrap-up.

## Flow Architecture

The bot's lifecycle is divided into four primary nodes, each with specific developer instructions and functions to facilitate state-dependent transitions.

### 1. Introduction Phase
The conversation begins with the `introduction` node. The bot is instructed to act as a warm host and gather initial guest details.

*   **Goal**: Collect name, role, and expertise.
*   **Transition Function**: `proceed_to_topic`. This function captures a `guest_summary` which can be used to personalize future nodes [examples/podcast_interview.py:77-95]().
*   **Node Configuration**: [examples/podcast_interview.py:74-106]().

### 2. Topic Selection Phase
Once the guest is introduced, the bot moves to the `topic` node to define the scope of the interview.

*   **Goal**: Identify a specific story or challenge the guest wants to discuss.
*   **Transition Function**: `start_interview`. It extracts the `topic` string and moves the flow into the core interview logic [examples/podcast_interview.py:112-127]().
*   **Node Configuration**: [examples/podcast_interview.py:109-137]().

### 3. Core Interview Phase
The `interview` node is the most dynamic part of the flow. It uses a recursive-style transition where the bot can stay in the same node state while generating new questions.

*   **Dynamic Questioning**: The bot is instructed to ask 3-5 exchanges per "aspect" of the topic [examples/podcast_interview.py:169-171]().
*   **Internal Loop**: The `next_question` function transitions back to `create_interview_node()`, effectively refreshing the task instructions for the next segment [examples/podcast_interview.py:143-147]().
*   **Exit Strategy**: After covering approximately three key aspects, the LLM is directed to call `wrap_up` to move to the conclusion [examples/podcast_interview.py:149-151]().

### 4. Conclusion and Wrap-up
The final stages handle the graceful exit of the conversation.

*   **Conclusion Node**: Summarizes insights and thanks the guest [examples/podcast_interview.py:179-198]().
*   **Final Node**: Triggers the `end_conversation` post-action, which terminates the pipeline [examples/podcast_interview.py:201-217]().

---

## Technical Implementation

### Logic Flow Diagram
This diagram maps the natural language phases of a podcast to the specific `NodeConfig` generators and `FlowsFunctionSchema` handlers in the code.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Intro["'Tell us about yourself'"]
        PickTopic["'What are we talking about today?'"]
        DeepDive["'That's interesting, tell me more...'"]
        Goodbye["'Thanks for coming on the show!'"]
    end

    subgraph "Code Entity Space"
        Node1["create_introduction_node()"]
        Node2["create_topic_node()"]
        Node3["create_interview_node()"]
        Node4["create_conclusion_node()"]
        
        Func1["handle_proceed_to_topic()"]
        Func2["handle_start_interview()"]
        Func3["handle_next_question()"]
        Func4["handle_wrap_up()"]
    end

    Intro -.-> Node1
    Node1 --> Func1
    Func1 --> Node2
    Node2 --> Func2
    Func2 --> Node3
    Node3 -- "Aspect Not Finished" --> Func3
    Func3 --> Node3
    Node3 -- "3 Aspects Covered" --> Func4
    Func4 --> Node4
    Node4 --> Goodbye
```
Sources: [examples/podcast_interview.py:74-198]()

### Data Flow and State Management
The bot tracks the interview progress through function arguments (`FlowArgs`) and the `FlowManager` state.

| Phase | Function | Captured Data | Target Node |
| :--- | :--- | :--- | :--- |
| **Introduction** | `proceed_to_topic` | `guest_summary` | `topic` |
| **Topic Selection** | `start_interview` | `topic` | `interview` |
| **Interviewing** | `next_question` | N/A (Internal Loop) | `interview` |
| **Interviewing** | `wrap_up` | N/A | `conclusion` |

Sources: [examples/podcast_interview.py:62-71](), [examples/podcast_interview.py:77-166]()

---

## Entity Mapping

The following diagram bridges the `FlowManager` infrastructure with the specific interview implementation entities.

```mermaid
graph LR
    subgraph "FlowManager (Infrastructure)"
        FM["FlowManager"]
        Task["PipelineTask"]
        Agg["LLMContextAggregatorPair"]
    end

    subgraph "Interview Implementation (Code Entities)"
        InitNode["create_introduction_node"]
        Schema1["proceed_to_topic_func"]
        Handler1["handle_proceed_to_topic"]
        EndAction["end_conversation"]
    end

    FM -- "initializes with" --> InitNode
    InitNode -- "contains" --> Schema1
    Schema1 -- "triggers" --> Handler1
    Handler1 -- "returns next" --> Node2["create_topic_node"]
    FM -- "manages" --> Task
    Task -- "uses" --> Agg
    Node4["create_final_node"] -- "executes" --> EndAction
```
Sources: [examples/podcast_interview.py:224-260](), [examples/podcast_interview.py:74-95](), [examples/podcast_interview.py:213-217]()

## Key Implementation Details

### Node Recursive Pattern
The `interview` node uses a self-referential pattern to maintain focus on the current topic while allowing the LLM to signal when it is ready for a "fresh" start on a new sub-topic:

```python
    async def handle_next_question(
        args: FlowArgs, flow_manager: FlowManager
    ) -> tuple[None, NodeConfig]:
        """Handler for next_question function"""
        return None, create_interview_node()
```
[examples/podcast_interview.py:143-147]()

### Prompting Strategy
Each node uses `task_messages` with the `developer` role to provide strict constraints on the bot's behavior during that specific phase. For example, in the `interview` node, the prompt specifies the number of exchanges and the transition conditions [examples/podcast_interview.py:169-173]().

### Integration with Pipeline
The bot is integrated into a standard Pipecat pipeline using `DeepgramSTTService`, `CartesiaTTSService`, and a provider-agnostic `LLMService` [examples/podcast_interview.py:224-249](). The flow is kicked off by calling `flow_manager.initialize()` when the transport layer signals a client connection [examples/podcast_interview.py:265-268]().

Sources: [examples/podcast_interview.py:220-280]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [changelog/_template.md.j2](changelog/_template.md.j2)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document provides a comprehensive guide for developers contributing to or extending Pipecat Flows. It covers the development environment setup, project structure, development workflow, testing practices, and CI/CD automation.

For practical examples of building applications with Pipecat Flows, see [Example Applications](#7). For integration with external systems, see [Integration Guide](#6).

---

## Overview

Pipecat Flows uses a modern Python development toolchain centered around `uv` for fast dependency management and reproducible builds [pyproject.toml:31-47](). The project enforces code quality through automated formatting and linting via `ruff`, maintains test coverage with `pytest`, and manages releases using `towncrier` for changelog generation [pyproject.toml:62-139]().

The development workflow prioritizes:
- **Fast iteration**: `uv` provides near-instant dependency resolution.
- **Reproducibility**: `uv.lock` ensures consistent environments across machines [uv.lock:1-9]().
- **Quality gates**: Automated formatting and testing on every PR.
- **Structured Changes**: Mandatory changelog fragments for user-facing changes [CONTRIBUTING.md:34-57]().

**Sources:** [pyproject.toml:31-47](), [uv.lock:1-9](), [CONTRIBUTING.md:34-57]()

---

## Development Environment Setup

### Prerequisites

The project requires:
- **Python 3.11 or later** [pyproject.toml:11]().
- **uv** package manager (latest version).
- **Git** for version control.

### Project Setup

```bash
# Clone the repository
git clone https://github.com/pipecat-ai/pipecat-flows.git
cd pipecat-flows

# Install dependencies and create virtual environment
uv sync --group dev
```

The `uv sync --group dev` command installs dependencies from `pyproject.toml` [pyproject.toml:31-47]() and respects the locked versions in `uv.lock`, ensuring reproducible environments. The development group includes tools like `ruff`, `pytest`, and `towncrier` [pyproject.toml:31-47]().

**Sources:** [pyproject.toml:11](), [pyproject.toml:31-47](), [uv.lock:1-9]()

---

## Project Structure

```
pipecat-flows/
├── src/
│   └── pipecat_flows/          # Main package
├── tests/                       # Test suite
├── examples/                    # Example applications
├── changelog/                   # Towncrier fragments
├── pyproject.toml               # Project metadata and dependencies
└── uv.lock                      # Locked dependency versions
```

### Key Development Metadata

| File | Purpose |
|-----------|---------|
| `pyproject.toml` | Build system, dependencies, and tool configs [pyproject.toml:1-140]() |
| `uv.lock` | Deterministic dependency tree [uv.lock:1-90]() |
| `CONTRIBUTING.md` | Detailed contribution process [CONTRIBUTING.md:1-240]() |
| `changelog/` | Directory for `towncrier` release notes [pyproject.toml:93]() |

**Sources:** [pyproject.toml:1-140](), [uv.lock:1-90](), [CONTRIBUTING.md:1-240]()

---

## Development Workflow

### Development Cycle Diagram

This diagram bridges the developer's intent with the specific tools and processes defined in the codebase.

```mermaid
graph TB
    subgraph "LocalDevelopment"
        ["uv sync --group dev"] --> ["Edit src/pipecat_flows/"]
        ["Edit src/pipecat_flows/"] --> ["uv run ruff check --fix"]
        ["uv run ruff check --fix"] --> ["uv run pytest"]
        ["uv run pytest"] --> ["towncrier create"]
    end
    
    subgraph "VersionControl"
        ["git commit -m 'feat: ...'"] --> ["git push origin branch"]
        ["git push origin branch"] --> ["Create Pull Request"]
    end
    
    subgraph "CI_Validation"
        ["Ruff Linting"] -- "tool.ruff" --> ["Pass/Fail"]
        ["Pytest Suite"] -- "tool.pytest.ini_options" --> ["Pass/Fail"]
    end
    
    subgraph "Release_Process"
        ["towncrier build"] --> ["CHANGELOG.md"]
        ["CHANGELOG.md"] --> ["PyPI Release"]
    end
    
    "LocalDevelopment" --> "VersionControl"
    "VersionControl" --> "CI_Validation"
    "CI_Validation" -- "On Merge" --> "Release_Process"
```

**Sources:** [pyproject.toml:57-139](), [CONTRIBUTING.md:1-32](), [CONTRIBUTING.md:34-116]()

### Standard Development Steps

1. **Create feature branch**: `git checkout -b feature/name` [CONTRIBUTING.md:11-14]().
2. **Make changes**: Edit source files in `src/pipecat_flows/`.
3. **Format and Lint**: Run `uv run ruff check --fix` [CONTRIBUTING.md:131-133]().
4. **Run tests**: Run `uv run pytest` [pyproject.toml:57-60]().
5. **Create Changelog Fragment**: Add a file to `changelog/` using `<PR_number>.<type>.md` [CONTRIBUTING.md:40-44]().
6. **Submit PR**: Open a pull request on GitHub [CONTRIBUTING.md:29-32]().

**Sources:** [CONTRIBUTING.md:1-44](), [pyproject.toml:57-60]()

---

## Code Quality and Documentation

### Ruff Configuration

The project uses **ruff** for linting and formatting, targeting modern Python (UP) and Google-style docstrings (D) [pyproject.toml:66-83]().

```bash
# Check for linting errors and format issues
uv run ruff check

# Auto-fix issues
uv run ruff check --fix
```

### Docstring Conventions

Contributors must follow Google-style docstrings [CONTRIBUTING.md:135-137]().
- **Regular Classes**: Purpose, `__init__` with `Args:` [CONTRIBUTING.md:139-143]().
- **Dataclasses**: Field documentation in `Parameters:` [CONTRIBUTING.md:145-148]().
- **Deprecations**: Use `warnings.warn()` and `.. deprecated::` directive [CONTRIBUTING.md:184-190]().

**Sources:** [pyproject.toml:66-83](), [CONTRIBUTING.md:135-190]()

---

## Testing Overview

The project uses `pytest` with `pytest-asyncio` for asynchronous testing [pyproject.toml:37-38](). Tests are located in the `tests/` directory [pyproject.toml:59]().

### Running Tests Locally

```bash
# Run all tests
uv run pytest

# Run with coverage (requires pytest-cov)
uv run pytest --cov=src
```

For detailed testing practices, test structure, and coverage requirements, see [Testing](#8.1).

**Sources:** [pyproject.toml:37-40](), [pyproject.toml:57-60]()

---

## CI/CD Pipeline Overview

The project uses GitHub Actions for continuous integration. The pipeline enforces quality gates before any code is merged.

### CI/CD Workflow Architecture

This diagram maps the CI/CD stages to the specific configuration defined in `pyproject.toml`.

```mermaid
graph TD
    subgraph "QualityChecks"
        ["Ruff Linter"] -- "tool.ruff.lint" --> ["Import/Docstring Rules"]
        ["Ruff Formatter"] -- "line-length = 100" --> ["Style Consistency"]
    end

    subgraph "TestAutomation"
        ["Pytest"] -- "asyncio_mode = auto" --> ["Unit Tests"]
    end

    subgraph "ReleasePrep"
        ["Towncrier"] -- "changelog/_template.md.j2" --> ["CHANGELOG.md Update"]
    end

    "QualityChecks" --> "TestAutomation"
    "TestAutomation" --> "ReleasePrep"
```

**Sources:** [pyproject.toml:57-139](), [changelog/_template.md.j2:1-17]()

For detailed information about each workflow, see [CI/CD Pipeline](#8.2).

---

## Contributing Guidelines

Every PR making a user-facing change must include a changelog fragment in the `changelog/` directory [CONTRIBUTING.md:34-38](). Valid types include `added`, `changed`, `deprecated`, `removed`, `fixed`, `performance`, `security`, and `other` [pyproject.toml:101-139]().

For detailed contribution guidelines, including the PR process and style guide, see [Contributing](#8.3).

---

## Next Steps

- **Testing**: See [Testing](#8.1) for detailed test structure and practices.
- **CI/CD Pipeline**: See [CI/CD Pipeline](#8.2) for workflow details.
- **Contributing**: See [Contributing](#8.3) for submission guidelines.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pipecat_flows/__init__.py](src/pipecat_flows/__init__.py)
- [src/pipecat_flows/exceptions.py](src/pipecat_flows/exceptions.py)
- [tests/test_actions.py](tests/test_actions.py)
- [tests/test_adapters.py](tests/test_adapters.py)
- [tests/test_context_strategies.py](tests/test_context_strategies.py)
- [tests/test_flows_direct_functions.py](tests/test_flows_direct_functions.py)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_manager.py](tests/test_manager.py)

</details>



This document covers the test suite structure, execution, and infrastructure for Pipecat Flows. It describes the test organization, how to run tests with pytest, and the patterns used for testing async components with mocked dependencies.

For information about CI/CD workflows and code contribution guidelines, see pages 8.2 and 8.3.

## Test Suite Overview

The test suite validates core Pipecat Flows components using `pytest` with `unittest.IsolatedAsyncioTestCase` for async support. Tests mock external dependencies (LLM services, pipeline tasks) to isolate component behavior while validating integration contracts. Coverage is measured using `pytest-cov`.

### Test Structure

```mermaid
graph TB
    subgraph "Test Categories"
        UNIT["Unit Tests<br/>Individual Components"]
        INTEGRATION["Integration Tests<br/>Component Interactions"]
        ERROR["Error Handling Tests<br/>Exception Scenarios"]
    end
    
    subgraph "Test Components"
        MANAGER["FlowManager Tests<br/>test_manager.py"]
        ACTIONS["ActionManager Tests<br/>test_actions.py"]
        CONTEXT["Context Strategy Tests<br/>test_context_strategies.py"]
        ADAPTERS["LLM Adapter Tests<br/>test_adapters.py"]
        DIRECT["Direct Functions Tests<br/>test_flows_direct_functions.py"]
    end
    
    subgraph "Test Infrastructure"
        HELPERS["Test Helpers<br/>test_helpers.py"]
        MOCKS["Mock Factories<br/>make_mock_task()"]
        ASSERTIONS["Custom Assertions<br/>assert_tts_speak_frames_queued()"]
    end
    
    UNIT --> MANAGER
    UNIT --> ACTIONS
    UNIT --> CONTEXT
    UNIT --> ADAPTERS
    UNIT --> DIRECT
    
    INTEGRATION --> MANAGER
    INTEGRATION --> CONTEXT
    
    ERROR --> MANAGER
    ERROR --> ACTIONS
    
    MANAGER --> HELPERS
    ACTIONS --> HELPERS
    CONTEXT --> HELPERS
    ADAPTERS --> HELPERS
    DIRECT --> HELPERS
    
    HELPERS --> MOCKS
    HELPERS --> ASSERTIONS
```

**Sources:** [tests/test_manager.py:7-19](), [tests/test_context_strategies.py:7-15](), [tests/test_flows_direct_functions.py:15-16]()

## Running Tests

### Local Development

```bash
# Install dependencies with test group
uv sync --group dev
uv pip install "pipecat-ai[google,aws,openai,anthropic]"

# Run all tests with coverage
uv run pytest tests/ --cov=pipecat_flows

# Run specific test files
uv run pytest tests/test_manager.py
uv run pytest tests/test_actions.py

# Run tests with verbose output
uv run pytest tests/ -v

# Run specific test methods
uv run pytest tests/test_manager.py::TestFlowManager::test_flow_initialization
```

### CI/CD Pipeline

The GitHub Actions workflow runs the test suite automatically on pull requests and pushes to the main branch.

```mermaid
graph LR
    Trigger["workflow_dispatch<br/>push/pull_request"]
    Setup["setup-uv@v3<br/>uv python install 3.10"]
    Deps["uv sync --group dev<br/>uv pip install pipecat-ai"]
    Test["uv run pytest tests/<br/>--cov=pipecat_flows"]
    
    Trigger --> Setup
    Setup --> Deps
    Deps --> Test
```

**Sources:** [tests/test_manager.py:40-50]()

## Core Component Tests

### FlowManager Tests

The `TestFlowManager` class validates the central orchestration component. It uses `unittest.IsolatedAsyncioTestCase` to handle the asynchronous nature of flow transitions and function calls.

| Test Category | Purpose | Key Tests |
|---------------|---------|-----------|
| **Initialization** | Flow setup and configuration | `test_flow_initialization` [tests/test_manager.py:90-123]() |
| **Node Validation** | Schema checking for NodeConfig | `test_node_validation` [tests/test_manager.py:124-145]() |
| **Function Handling** | Registration with LLM services | `test_function_registration` [tests/test_manager.py:146-166]() |
| **Action Execution** | Pre/Post action triggering | `test_action_execution` [tests/test_manager.py:167-192]() |

```mermaid
graph TB
    subgraph "FlowManager Test Coverage"
        INIT["Initialization Tests<br/>test_flow_initialization"]
        VALID["Validation Tests<br/>test_node_validation"]
        FUNC["Function Tests<br/>test_function_registration"]
    end
    
    subgraph "Code Entities"
        MANAGER["FlowManager"]
        CONFIG["NodeConfig"]
        LLM["OpenAILLMService"]
    end
    
    INIT --> MANAGER
    VALID --> CONFIG
    FUNC --> LLM
```

**Sources:** [tests/test_manager.py:40-50](), [tests/test_manager.py:90-192]()

### ActionManager Tests

The `TestActionManager` validates action execution and sequencing, ensuring that frames like `TTSSpeakFrame` or `EndFrame` are correctly queued to the pipeline task.

*   **Built-in Actions**: Validates `tts_say` [tests/test_actions.py:76-81]() and `end_conversation` [tests/test_actions.py:82-99]().
*   **Sequencing**: Ensures multiple actions execute in order [tests/test_actions.py:101-125]().
*   **Signatures**: Supports both legacy (single-arg) and modern (two-arg) action handlers [tests/test_actions.py:127-143]().

**Sources:** [tests/test_actions.py:36-57](), [tests/test_actions.py:127-143]()

### Context Strategy Tests

The `TestContextStrategies` class validates context management between node transitions, specifically how `LLMMessagesAppendFrame` and `LLMMessagesUpdateFrame` are used based on the strategy.

| Strategy | Test Focus | Key Validations |
|----------|------------|-----------------|
| **APPEND** | Default behavior | Uses `LLMMessagesAppendFrame` on subsequent nodes [tests/test_context_strategies.py:123-145]() |
| **RESET** | Context clearing | Uses `LLMMessagesUpdateFrame` on transitions [tests/test_context_strategies.py:147-165]() |
| **RESET_WITH_SUMMARY** | Summary generation | Validates deprecation warnings [tests/test_context_strategies.py:89-121]() and inference calls [tests/test_context_strategies.py:167-183]() |

**Sources:** [tests/test_context_strategies.py:35-44](), [tests/test_context_strategies.py:123-183]()

### LLM Adapter Tests

The `LLMAdapter` tests validate formatting between `FlowsFunctionSchema` and Pipecat's `ToolsSchema`.

*   **Schema Conversion**: Converts properties and required fields correctly [tests/test_adapters.py:33-56]().
*   **Empty State**: Returns `NOT_GIVEN` when no functions are present [tests/test_adapters.py:72-76]().
*   **Summaries**: Formats summary messages with the `developer` role [tests/test_adapters.py:102-109]().

**Sources:** [tests/test_adapters.py:24-109]()

### Direct Functions Tests

The `TestFlowsDirectFunction` class tests the `FlowsDirectFunctionWrapper` which handles automatic metadata extraction from Python functions.

```mermaid
graph TB
    subgraph "Direct Function Extraction"
        NAME["test_name_is_set_from_function"]
        DESC["test_description_is_set_from_function"]
        PROP["test_properties_are_set_from_function"]
        REQ["test_required_is_set_from_function"]
    end
    
    subgraph "Target Entity"
        WRAPPER["FlowsDirectFunctionWrapper"]
    end
    
    NAME --> WRAPPER
    DESC --> WRAPPER
    PROP --> WRAPPER
    REQ --> WRAPPER
```

**Sources:** [tests/test_flows_direct_functions.py:18-181]()

## Test Infrastructure

### Test Helpers

The `tests/test_helpers.py` module provides utilities for test setup and validation.

*   **`make_mock_task()`**: Creates a mock `PipelineTask` that simulates frames reaching downstream, preventing action execution from hanging [tests/test_helpers.py:32-57]().
*   **`assert_tts_speak_frames_queued()`**: Verifies that specific text was sent to the TTS service [tests/test_helpers.py:4-19]().

**Sources:** [tests/test_helpers.py:1-57]()

### Async Test Patterns

Tests inherit from `unittest.IsolatedAsyncioTestCase` to support async/await patterns.

```python
class TestFlowManager(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.mock_task = make_mock_task()
        self.mock_llm = OpenAILLMService(api_key="")
        
    async def test_async_operation(self):
        await flow_manager.initialize()
```

**Sources:** [tests/test_manager.py:40-55]()

## Error Handling Tests

Tests validate proper exception types defined in `pipecat_flows.exceptions`.

*   **FlowError**: Base exception for all flow errors [src/pipecat_flows/exceptions.py:15-22]().
*   **Validation Errors**: Missing required fields in `NodeConfig` trigger `FlowError` [tests/test_manager.py:133-138]().
*   **Action Errors**: Missing `type` or unregistered handlers trigger `ActionError` [tests/test_actions.py:145-156]().

**Sources:** [src/pipecat_flows/exceptions.py:1-63](), [tests/test_manager.py:133-138](), [tests/test_actions.py:145-156]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/format.yaml](.github/workflows/format.yaml)
- [.github/workflows/generate-changelog.yml](.github/workflows/generate-changelog.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/publish-test.yml](.github/workflows/publish-test.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [examples/quickstart/README.md](examples/quickstart/README.md)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for Pipecat Flows, implemented using GitHub Actions workflows. The pipeline consists of automated quality checks, unit testing, changelog generation, and publishing workflows that ensure code quality before merging and enable controlled releases to PyPI package registries.

For information about testing infrastructure and test execution, see [Testing](8.1). For contribution guidelines and development workflow, see [Contributing](8.3).

---

## Overview

The CI/CD pipeline is implemented through five primary GitHub Actions workflows:

| Workflow | File | Trigger | Python Version | Purpose |
|----------|------|---------|----------------|---------|
| **Code Quality Checks** | [.github/workflows/format.yaml]() | Push/PR to any branch | 3.11 | Automated linting and formatting validation |
| **Unit Tests** | [.github/workflows/test.yml]() | Push/PR to any branch | 3.11 | Automated execution of the test suite with coverage |
| **Changelog Generation** | [.github/workflows/generate-changelog.yml]() | Manual (`workflow_dispatch`) | 3.12 | Processes `towncrier` fragments into CHANGELOG.md |
| **Test Publishing** | [.github/workflows/publish-test.yml]() | Manual (`workflow_dispatch`) | 3.12 | Build and publish to TestPyPI for validation |
| **Production Publishing** | [.github/workflows/publish-pypi.yml]() | Manual (`workflow_dispatch`) | 3.12 | Build and publish to both PyPI and TestPyPI |

All workflows use [uv](https://github.com/astral-sh/uv) for fast dependency management and building, and employ OIDC-based authentication for publishing.

**Sources:** [.github/workflows/format.yaml:1-44](), [.github/workflows/test.yml:1-39](), [.github/workflows/generate-changelog.yml:1-175](), [.github/workflows/publish-test.yml:1-52](), [.github/workflows/publish-pypi.yml:1-79]()

---

## Pipeline Architecture

```mermaid
graph TB
    subgraph "Development_Phase"
        DevCode["Developer_commits_code"]
        PushMain["Push_to_main"]
        CreatePR["Create_Pull_Request"]
    end
    
    subgraph "Automated_Quality_Gates"
        FormatWorkflow["format.yaml<br/>Python_3.11"]
        TestWorkflow["test.yml<br/>Python_3.11"]
        RuffCheck["uv_run_ruff_check"]
        Pytest["uv_run_pytest_tests/"]
        
        FormatWorkflow --> RuffCheck
        TestWorkflow --> Pytest
    end
    
    subgraph "Release_Preparation"
        ChangelogWorkflow["generate-changelog.yml"]
        Towncrier["uv_run_towncrier_build"]
        PR["Create_Pull_Request"]
        
        ChangelogWorkflow --> Towncrier
        Towncrier --> PR
    end
    
    subgraph "Publishing_Pipeline"
        PublishPyPI["publish-pypi.yml<br/>Python_3.12"]
        UVBuild["uv_build"]
        PyPIReg[("PyPI_Registry")]
        
        PublishPyPI --> UVBuild
        UVBuild --> PyPIReg
    end
    
    DevCode --> PushMain
    DevCode --> CreatePR
    
    PushMain --> FormatWorkflow
    PushMain --> TestWorkflow
    CreatePR --> FormatWorkflow
    CreatePR --> TestWorkflow
    
    Pytest -->|Pass| ReleaseDecision["Release_Decision"]
    RuffCheck -->|Pass| ReleaseDecision
    
    ReleaseDecision -.-> ChangelogWorkflow
    ChangelogWorkflow -.->|Merged| PublishPyPI
```

**Workflow Diagram: CI/CD Pipeline Architecture**

The pipeline enforces quality through automated checks on every push and PR. Before a production release, the changelog workflow aggregates fragments, followed by a manual trigger of the publishing workflow which builds wheels using `uv`.

**Sources:** [.github/workflows/format.yaml:1-44](), [.github/workflows/test.yml:1-39](), [.github/workflows/generate-changelog.yml:1-175](), [.github/workflows/publish-pypi.yml:1-79]()

---

## Quality Gates and Testing

### Code Quality (Ruff)
The `format.yaml` workflow runs `ruff` to ensure style consistency. It runs on pushes to `main` and all pull requests [.github/workflows/format.yaml:5-10](). It specifically ignores the `docs/**` path to reduce CI load [.github/workflows/format.yaml:11-12]().

| Step | Command | Purpose |
|------|---------|---------|
| **Python Setup** | `uv python install 3.11` | Environment baseline [.github/workflows/format.yaml:32]() |
| **Format Check** | `uv run ruff format --diff` | Non-destructive format check [.github/workflows/format.yaml:39]() |
| **Lint Check** | `uv run ruff check` | Static analysis [.github/workflows/format.yaml:43]() |

### Automated Testing (Pytest)
The `test.yml` workflow executes the suite of unit tests. It uses `uv sync --group dev` to pull in testing requirements [.github/workflows/test.yml:34]() and additionally installs `pipecat-ai` with various provider extras to support integration tests [.github/workflows/test.yml:35]().

```bash
uv run pytest tests/ --cov=pipecat_flows
```
[.github/workflows/test.yml:38]()

**Sources:** [.github/workflows/format.yaml:18-44](), [.github/workflows/test.yml:17-39]()

---

## Release Management

### Changelog Generation
The `generate-changelog.yml` workflow automates the transition from development to release by processing `towncrier` fragments located in the `changelog/` directory [.github/workflows/generate-changelog.yml:77]().

1. **Validation**: It checks that version strings follow the `X.Y.Z` format [.github/workflows/generate-changelog.yml:58]() and ensures fragment types (e.g., `added`, `fixed`) are valid [.github/workflows/generate-changelog.yml:89-116]().
2. **Building**: It runs `uv run towncrier build` to aggregate fragments into the main `CHANGELOG.md` [.github/workflows/generate-changelog.yml:129]().
3. **PR Creation**: It uses `peter-evans/create-pull-request` to submit the updated changelog for review [.github/workflows/generate-changelog.yml:131-175]().

### Publishing to PyPI
The `publish-pypi.yml` workflow is the final stage of the pipeline. It requires a `gitref` (tag) input [.github/workflows/publish-pypi.yml:6-9]().

```mermaid
graph LR
    BuildJob["Job:_build"]
    Artifact["Artifact:_wheels"]
    PubPyPI["Job:_publish-to-pypi"]
    PubTest["Job:_publish-to-test-pypi"]
    
    BuildJob -->|uv_build| Artifact
    Artifact --> PubPyPI
    Artifact --> PubTest
```

The workflow performs a dual-publish strategy, pushing the same build to both the production PyPI registry and the TestPyPI registry [.github/workflows/publish-pypi.yml:37-79]().

**Sources:** [.github/workflows/generate-changelog.yml:1-175](), [.github/workflows/publish-pypi.yml:1-79]()

---

## Build System and Security

### UV Build System
Pipecat Flows utilizes `uv` as the unified tool for environment management and packaging. 
- **Sync**: `uv sync --group dev` ensures a consistent development environment [.github/workflows/publish-pypi.yml:28]().
- **Build**: `uv build` generates the distribution packages (wheels and sdist) [.github/workflows/publish-pypi.yml:30]().

### OIDC Authentication
Security is maintained using OpenID Connect (OIDC). Publishing jobs request `id-token: write` permissions [.github/workflows/publish-pypi.yml:45](), allowing the `pypa/gh-action-pypi-publish` action to authenticate with PyPI without requiring manually managed secrets.

**Sources:** [.github/workflows/publish-pypi.yml:21-30](), [.github/workflows/publish-pypi.yml:44-45](), [.github/workflows/publish-pypi.yml:65-66]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [changelog/_template.md.j2](changelog/_template.md.j2)
- [pyrightconfig.json](pyrightconfig.json)
- [scripts/fix-ruff-and-typecheck.sh](scripts/fix-ruff-and-typecheck.sh)

</details>



This document provides guidelines for contributing to `pipecat-flows`. We welcome contributions of all kinds, including bug fixes, new features, documentation improvements, and bug reports. The project uses `uv` for dependency management and enforces strict code style standards using `ruff`.

## Getting Started

To contribute to the project, follow these standard open-source steps:

1.  **Fork the repository**: Start by forking the Pipecat Flows repository to your GitHub account [CONTRIBUTING.md:5-5]().
2.  **Clone the repository**: Clone your forked repository to your local machine [CONTRIBUTING.md:7-10]().
3.  **Create a branch**: For your contribution, create a new branch [CONTRIBUTING.md:11-14]().
4.  **Make your changes**: Edit or add files as necessary [CONTRIBUTING.md:15-15]().
5.  **Test your changes**: Ensure that your changes look correct and follow the style set in the codebase [CONTRIBUTING.md:16-16]().
6.  **Commit and Push**: Once satisfied, commit with a meaningful message and push to your fork [CONTRIBUTING.md:17-27]().
7.  **Submit a Pull Request (PR)**: Open a PR from your forked repository to the main branch [CONTRIBUTING.md:29-32]().

Sources: [CONTRIBUTING.md:1-32]()

## Development Workflow

The project utilizes `uv` for high-performance dependency management, `ruff` for linting and formatting, and `pyright` for type checking.

### Environment Setup and Validation

The repository includes scripts to ensure code quality and consistency:
- `scripts/fix-ruff-and-typecheck.sh`: A comprehensive helper script that runs `ruff format`, `ruff check --fix`, and `uv run pyright` [scripts/fix-ruff-and-typecheck.sh:1-13]().
- `pyrightconfig.json`: Configures type checking for the `src` directory while excluding tests and builds [pyrightconfig.json:1-8]().

### Code Style Standards

We use `ruff` for both linting and formatting. Please ensure your code passes all linting and type checks before submitting a PR [CONTRIBUTING.md:131-133]().

**Local Validation Flow**
```bash
# Run the integrated script
./scripts/fix-ruff-and-typecheck.sh
```

**Developer Workflow to Code Space**
```mermaid
graph LR
    subgraph "Local Development"
        DEV["Developer"] -- "Edits" --> CODE["Python Files (*.py)"]
        CODE -- "Validates" --> RUFF["Ruff (Linter/Formatter)"]
        CODE -- "Checks" --> PYRIGHT["Pyright (Type Checker)"]
    end

    subgraph "CI/CD Gate"
        RUFF -- "Success" --> PR["GitHub Pull Request"]
        PYRIGHT -- "Success" --> PR
    end

    style DEV stroke-dasharray: 5 5
```
Sources: [scripts/fix-ruff-and-typecheck.sh:6-13](), [pyrightconfig.json:1-3](), [CONTRIBUTING.md:131-133]()

### Docstring Conventions

We follow **Google-style docstrings** with specific formatting requirements to ensure high-quality API documentation [CONTRIBUTING.md:135-137]().

| Entity Type | Requirements |
| :--- | :--- |
| **Regular Classes** | Describe purpose; `__init__` must have `Args:`; public methods need `Args:` and `Returns:` [CONTRIBUTING.md:139-144](). |
| **Dataclasses** | Describe purpose and document fields in a `Parameters:` section; no `__init__` docstring [CONTRIBUTING.md:145-149](). |
| **Properties** | Must include a `Returns:` section [CONTRIBUTING.md:150-152](). |
| **Enums** | Describe purpose; use `Parameters:` for each enum value [CONTRIBUTING.md:163-168](). |
| **Deprecations** | Use `warnings.warn()` in code and `.. deprecated::` directive in docstrings [CONTRIBUTING.md:184-190](). |

**Docstring Formatting Rules:**
- Use dashes (`-`) for bullet points [CONTRIBUTING.md:179-179]().
- Add a blank line before bullet lists following a colon [CONTRIBUTING.md:180-180]().
- For code examples, use `Examples:` header followed by `::` and a blank line [CONTRIBUTING.md:169-176]().

Sources: [CONTRIBUTING.md:135-190]()

## PR Process and Changelog

Every pull request that makes a user-facing change must include a changelog entry using the `towncrier` fragment system [CONTRIBUTING.md:34-36]().

### Creating a Changelog Fragment

1.  Create a file in `changelog/` named `<PR_number>.<type>.md` [CONTRIBUTING.md:40-44]().
2.  Supported types include: `added`, `changed`, `deprecated`, `removed`, `fixed`, `performance`, `security`, and `other` [CONTRIBUTING.md:46-54]().
3.  Write the entry as a Markdown bullet point [CONTRIBUTING.md:56-57]().

**Changelog to PR Association**
```mermaid
graph TD
    PR["GitHub PR #1234"] -- "Requires" --> FRAG["changelog/1234.added.md"]
    FRAG -- "Contains" --> TEXT["- Added support for new feature"]
    
    subgraph "Towncrier Processing"
        TEMPLATE["changelog/_template.md.j2"] -- "Renders" --> FINAL["CHANGELOG.md"]
        FRAG -- "Injected into" --> TEMPLATE
    end
```

**Previewing the Changelog:**
```bash
towncrier build --draft --version Unreleased
```
Sources: [CONTRIBUTING.md:38-116](), [changelog/_template.md.j2:1-17]()

### When to Skip
Changelog entries are not required for documentation-only changes, internal refactoring, test-only changes, or CI/build configuration changes [CONTRIBUTING.md:118-127]().

## Code of Conduct

Contributors are expected to adhere to professional standards:
- Demonstrate empathy and kindness [CONTRIBUTING.md:1001-1001]().
- Be respectful of differing opinions [CONTRIBUTING.md:1002-1002]().
- Give and gracefully accept constructive feedback [CONTRIBUTING.md:1003-1003]().
- Accept responsibility and apologize for mistakes [CONTRIBUTING.md:1004-1006]().

Unacceptable behavior includes sexualized language, trolling, personal attacks, and public or private harassment [CONTRIBUTING.md:1009-1012]().

Sources: [CONTRIBUTING.md:982-1012]()

---

# Page: Glossary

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