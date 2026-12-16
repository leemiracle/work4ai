<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-flows · page 1 Overview · fetched 2026-11-25 -->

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

