<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-agent · page 4 Core Agent · fetched 2026-11-19 -->

# Core Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/agent_init.py](agent/agent_init.py)
- [agent/agent_runtime_helpers.py](agent/agent_runtime_helpers.py)
- [agent/chat_completion_helpers.py](agent/chat_completion_helpers.py)
- [agent/compression_facade.py](agent/compression_facade.py)
- [agent/context_compressor.py](agent/context_compressor.py)
- [agent/conversation_compression.py](agent/conversation_compression.py)
- [agent/conversation_compression_manual.py](agent/conversation_compression_manual.py)
- [agent/conversation_loop.py](agent/conversation_loop.py)
- [agent/memory_manager.py](agent/memory_manager.py)
- [agent/memory_provider.py](agent/memory_provider.py)
- [agent/model_metadata_token_memo.py](agent/model_metadata_token_memo.py)
- [agent/turn_context.py](agent/turn_context.py)
- [agent/turn_finalizer.py](agent/turn_finalizer.py)
- [scripts/gen_plugin_api_docs.py](scripts/gen_plugin_api_docs.py)
- [tests/agent/test_compression_commit_fence_race.py](tests/agent/test_compression_commit_fence_race.py)
- [tests/agent/test_compression_concurrent_fork.py](tests/agent/test_compression_concurrent_fork.py)
- [tests/agent/test_compression_stall_fallback.py](tests/agent/test_compression_stall_fallback.py)
- [tests/agent/test_context_compressor.py](tests/agent/test_context_compressor.py)
- [tests/agent/test_conversation_compression_manual.py](tests/agent/test_conversation_compression_manual.py)
- [tests/agent/test_memory_provider.py](tests/agent/test_memory_provider.py)
- [tests/agent/test_memory_stalled_background_call.py](tests/agent/test_memory_stalled_background_call.py)
- [tests/agent/test_streaming_context_scrubber.py](tests/agent/test_streaming_context_scrubber.py)
- [tests/agent/test_token_memo_lru_budget.py](tests/agent/test_token_memo_lru_budget.py)
- [tests/agent/test_token_memo_release_on_close.py](tests/agent/test_token_memo_release_on_close.py)
- [tests/agent/test_turn_context.py](tests/agent/test_turn_context.py)
- [tests/agent/test_turn_finalizer_final_response_persistence.py](tests/agent/test_turn_finalizer_final_response_persistence.py)
- [tests/agent/test_turn_finalizer_iteration_limit_exit.py](tests/agent/test_turn_finalizer_iteration_limit_exit.py)
- [tests/gateway/test_agent_cache_memory_lifecycle.py](tests/gateway/test_agent_cache_memory_lifecycle.py)
- [tests/gateway/test_queued_native_image_session_key.py](tests/gateway/test_queued_native_image_session_key.py)
- [tests/gateway/test_vision_memory_leak.py](tests/gateway/test_vision_memory_leak.py)
- [tests/hermes_cli/test_gateway_agent_compress.py](tests/hermes_cli/test_gateway_agent_compress.py)
- [tests/hermes_cli/test_kanban_comment_queries.py](tests/hermes_cli/test_kanban_comment_queries.py)
- [tests/tools/test_kanban_comment_injection.py](tests/tools/test_kanban_comment_injection.py)
- [tests/tools/test_kanban_persisted_identity.py](tests/tools/test_kanban_persisted_identity.py)
- [tests/tui_gateway/test_manual_compress_history_fence.py](tests/tui_gateway/test_manual_compress_history_fence.py)
- [website/docs/developer-guide/memory-provider-plugin.md](website/docs/developer-guide/memory-provider-plugin.md)

</details>



The Core Agent is the central orchestration component of Hermes Agent, implemented by the `AIAgent` class in `run_agent.py` [run_agent.py:2-7](). It manages the complete lifecycle of AI-powered conversations, coordinating LLM interactions, tool execution, context management, memory, and session persistence. All entry points — including the CLI, Gateway service, and Batch Runner — instantiate an `AIAgent` and invoke its conversation methods to execute tasks [run_agent.py:4-6]().

This page provides a high-level overview of the `AIAgent` class structure, its initialization, core responsibilities, and how it connects natural language conversation inputs to underlying code entities managing tools, execution loops, and memory subsystems.

## Purpose and Scope

The Core Agent serves as pooled middleware for conversation flows within Hermes Agent. It abstracts system complexities such as:

- Selecting and managing LLM providers and their client instances via provider resolution [agent/auxiliary_client.py:1-9]().
- Discovering, enabling, and dispatching tools through the centralized tool system [run_agent.py:103-103]().
- Maintaining conversation context, system prompts, and user memory [website/docs/user-guide/configuration.md:26-27]().
- Handling session persistence, message logging, and trajectory management [run_agent.py:119-119]().
- Managing iteration budgets with support for subagent delegation and user interrupts [run_agent.py:91-91]().

For detailed technical workflows and component behaviors, see the child pages linked at the end of this page.

Sources: [run_agent.py:2-7](), [run_agent.py:91-91](), [run_agent.py:103-103](), [run_agent.py:119-119](), [agent/auxiliary_client.py:1-9](), [website/docs/user-guide/configuration.md:26-27]()

---

## AIAgent Class Overview

The `AIAgent` class encapsulates the Core Agent, managing session state and conversational behavior. Due to its scope, its logic is modularized into mixins and helper packages under `agent/`, with `AIAgent` acting as the central coordinator [run_agent.py:2-7]().

### Diagram: Natural Language Space to Code Entity Space (Initialization and Context)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Input[""User Query / Natural Language Input""]
    end

    subgraph "CodeEntitySpace"
        AIAgent_Class[""AIAgent (run_agent.py)""]
        PromptBuilder_Class[""PromptBuilder (agent/prompt_builder.py)""]
        ContextCompressor_Class[""ContextCompressor (agent/context_compressor.py)""]
        SessionPersistence_Mixin[""SessionPersistenceMixin (agent/session_persistence.py)""]
        AuxiliaryClient_Module[""auxiliary_client (agent/auxiliary_client.py)""]
    end

    NL_Input --> AIAgent_Class
    AIAgent_Class --> PromptBuilder_Class
    AIAgent_Class --> ContextCompressor_Class
    AIAgent_Class --> SessionPersistence_Mixin
    AIAgent_Class --> AuxiliaryClient_Module
```

Sources: [run_agent.py:2-7](), [agent/context_compressor.py:1-40](), [agent/auxiliary_client.py:1-9]()

---

### Diagram: Natural Language Space to Code Entity Space (Turn Orchestration Loop)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_TurnRequest[""Conversational Turn Request""]
    end

    subgraph "CodeEntitySpace"
        RunConversation_Func[""run_conversation (agent/conversation_loop.py)""]
        PerformApiCall_Func[""perform_api_call (agent/turn_api_call.py)""]
        RunToolRound_Func[""run_tool_round (agent/turn_tool_round.py)""]
        FinalizeTurn_Func[""finalize_turn (agent/turn_finalizer.py)""]
        SessionPersistence_Mixin[""SessionPersistenceMixin (agent/session_persistence.py)""]
        CompressionFacade_Mixin[""CompressionFacadeMixin (agent/compression_facade.py)""]
    end

    NL_TurnRequest --> RunConversation_Func
    RunConversation_Func --> PerformApiCall_Func
    PerformApiCall_Func --> RunToolRound_Func
    RunToolRound_Func --> FinalizeTurn_Func
    FinalizeTurn_Func --> SessionPersistence_Mixin
    RunConversation_Func --> CompressionFacade_Mixin
```

Sources: [agent/conversation_loop.py:3-6](), [agent/turn_api_call.py:45-45](), [agent/turn_finalizer.py:50-50]()

---

## Initialization and Configuration

The `AIAgent` class accepts configuration parameters during instantiation, handling provider auto-detection, credential resolution, and context-engine bootstrap [run_agent.py:2-7]().

| Configuration Area | Core Parameters | Purpose |
|-------------------|-----------------|---------|
| LLM Setup | `model`, `base_url`, `api_key`, `provider` | Specify model identity and connectivity [run_agent.py:5-6]() |
| Tool Management | `toolsets`, `disabled_toolsets` | Filter enabled and disabled toolsets [run_agent.py:103-103]() |
| Conversation Control | `max_turns`, `run_budget_seconds` | Limit iteration steps and wall-clock time [run_agent.py:91-91]() |
| Persistent Sessions | `session_id`, `_session_db` | Enable persistent session logging and trajectory saving [run_agent.py:119-119]() |

Sources: [run_agent.py:2-7](), [run_agent.py:5-6](), [run_agent.py:91-91](), [run_agent.py:103-103](), [run_agent.py:119-119]()

---

## Core Responsibilities of `AIAgent`

### 1. Conversation Loop
The agent drives multi-turn reasoning loops, evaluating incoming messages, orchestrating sequential or concurrent tool execution rounds, and enforcing iteration budgets [agent/conversation_loop.py:3-6](). The `run_conversation` function coordinates the execution flow across iterative tool rounds and turn finalization [agent/conversation_loop.py:3-6](). For details, see [Conversation Loop](#4.1).

Sources: [agent/conversation_loop.py:3-6]()

### 2. Context and Prompt Management
Responsible for system prompt composition, persona injection (`SOUL.md`), prompt caching policies, and dynamic sanitization of message contents [website/docs/user-guide/configuration.md:26-26](). The `ContextCompressor` class manages automatic context window compression to prevent token overflow [agent/context_compressor.py:1-40](). For details, see [Context and Prompt Management](#4.2).

Sources: [agent/context_compressor.py:1-40](), [website/docs/user-guide/configuration.md:26-26]()

### 3. Memory and Sessions
Manages SQLite-backed session persistence (`SessionDB`), trajectory logging, user files (`MEMORY.md`/`USER.md`), and native CJK tokenizer extensions [hermes_state.py:2-6](). Session states are serialized to maintain continuity across multiple interactions. The `SessionPersistenceMixin` [run_agent.py:119-119]() handles the integration with the `hermes_state` module. For details, see [Memory and Sessions](#4.3).

Sources: [run_agent.py:119-119](), [hermes_state.py:2-6]()

### 4. Honcho Integration
Provides AI-native memory capabilities via `HonchoSessionManager`, handling write frequencies, prefetch pipelines, and dialectic queries to augment memory retrieval. This integration is managed through the `agent.honcho` module. For details, see [Honcho Integration](#4.4).

Sources: [run_agent.py:2-7]()

### 5. Auxiliary Client
Executes side tasks such as vision analysis, context compression, and web extractions using decoupled provider resolution and specialized adapters [agent/auxiliary_client.py:1-9](). The `call_llm` function handles auxiliary LLM dispatch [agent/auxiliary_client.py:29-30](). For details, see [Auxiliary Client](#4.5).

Sources: [agent/auxiliary_client.py:1-9](), [agent/auxiliary_client.py:29-30]()

---

## Child Pages

For detailed technical deep dives on Core Agent subtopics, see the following child pages:

- [Conversation Loop](#4.1) — Detail the iterative conversation loop, tool calling flow, turn finalization, transports, error classification, iteration budget, and interrupt handling.
- [Context and Prompt Management](#4.2) — Explain system prompt building, context files, SOUL.md persona, prompt caching, message sanitization, redaction, and dynamic prompt injection.
- [Memory and Sessions](#4.3) — Cover session persistence (SQLite SessionDB), trajectory logging, MEMORY.md/USER.md files, session search and recovery, and native CJK FTS5 tokenizer extensions.
- [Honcho Integration](#4.4) — Document Honcho AI-native memory, HonchoSessionManager, write frequency modes, prefetch pipeline, and dialectic queries.
- [Auxiliary Client](#4.5) — Explain the auxiliary LLM client system for side tasks (vision, compression, web extraction), provider resolution for auxiliary tasks, and Anthropic/Bedrock/Codex/Gemini adapters.

Sources: [run_agent.py:2-7]()

---

