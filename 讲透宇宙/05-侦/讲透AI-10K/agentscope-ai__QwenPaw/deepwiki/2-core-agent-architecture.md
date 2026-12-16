<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/QwenPaw · page 2 Core Agent Architecture · fetched 2026-11-19 -->

# Core Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/qwenpaw/agents/context/decision_compaction.py](src/qwenpaw/agents/context/decision_compaction.py)
- [src/qwenpaw/agents/context/overflow_recovery.py](src/qwenpaw/agents/context/overflow_recovery.py)
- [src/qwenpaw/agents/model_factory.py](src/qwenpaw/agents/model_factory.py)
- [src/qwenpaw/agents/react_agent.py](src/qwenpaw/agents/react_agent.py)
- [src/qwenpaw/agents/utils/message_request_normalizer.py](src/qwenpaw/agents/utils/message_request_normalizer.py)
- [src/qwenpaw/exceptions.py](src/qwenpaw/exceptions.py)
- [src/qwenpaw/providers/capping_formatter.py](src/qwenpaw/providers/capping_formatter.py)
- [src/qwenpaw/providers/error_utils.py](src/qwenpaw/providers/error_utils.py)
- [src/qwenpaw/providers/model_capability_cache.py](src/qwenpaw/providers/model_capability_cache.py)
- [src/qwenpaw/providers/model_error_policy.py](src/qwenpaw/providers/model_error_policy.py)
- [src/qwenpaw/providers/model_resolution.py](src/qwenpaw/providers/model_resolution.py)
- [src/qwenpaw/utils/image_resize.py](src/qwenpaw/utils/image_resize.py)
- [tests/unit/agents/context/test_decision_compaction.py](tests/unit/agents/context/test_decision_compaction.py)
- [tests/unit/agents/test_context_overflow_recovery.py](tests/unit/agents/test_context_overflow_recovery.py)
- [tests/unit/agents/test_create_model_and_formatter_override.py](tests/unit/agents/test_create_model_and_formatter_override.py)
- [tests/unit/agents/test_cross_provider_normalization.py](tests/unit/agents/test_cross_provider_normalization.py)
- [tests/unit/agents/test_message_request_normalizer.py](tests/unit/agents/test_message_request_normalizer.py)
- [tests/unit/agents/test_model_factory_message_normalization.py](tests/unit/agents/test_model_factory_message_normalization.py)
- [tests/unit/agents/test_model_factory_video_capping.py](tests/unit/agents/test_model_factory_video_capping.py)
- [tests/unit/agents/test_react_agent_audio_fallback.py](tests/unit/agents/test_react_agent_audio_fallback.py)
- [tests/unit/agents/test_react_agent_media_strip.py](tests/unit/agents/test_react_agent_media_strip.py)
- [tests/unit/providers/test_capping_formatter.py](tests/unit/providers/test_capping_formatter.py)
- [tests/unit/providers/test_model_error_policy.py](tests/unit/providers/test_model_error_policy.py)
- [tests/unit/providers/test_model_metadata.py](tests/unit/providers/test_model_metadata.py)

</details>



## Purpose and Scope

This page summarizes how QwenPaw assembles `QwenPawAgent`, separates agent construction from runtime execution, and connects configuration, prompts, tools, model requests, and context management [src/qwenpaw/agents/react_agent.py:2-9](). It serves as a high-level architectural overview; fine-grained implementation details are delegated to dedicated child pages [src/qwenpaw/agents/react_agent.py:2-9]().

Sources: [src/qwenpaw/agents/react_agent.py:2-9]()

---

## The QwenPawAgent Loop

`QwenPawAgent` is built on AgentScope’s ReAct pattern and receives its core dependencies—including models, prompts, toolkits, and middlewares—via constructor parameters rather than building them internally [src/qwenpaw/agents/react_agent.py:4-10](). Request execution brings together workspace-provided tools, runtime prompts, and model instances created through `model_factory.py` [src/qwenpaw/agents/model_factory.py:1-9](). Request-time message normalization prepares isolated copies for upstream providers without mutating stored conversation state [src/qwenpaw/agents/utils/message_request_normalizer.py:2-8]().

For details on the `reply()` loop, slash-command dispatch, and tool execution, see [ReAct Agent Loop & Command Handling](#2.2). For model creation and normalization semantics, see [Model Factory & Message Normalization](#4.3).

### Class Hierarchy Snapshot

`QwenPawAgent` inherits from AgentScope's agent infrastructure and incorporates toolkit and state management primitives [src/qwenpaw/agents/react_agent.py:22-32]().

**Diagram: Agent and dependency roles**

```mermaid
classDiagram
    class AgentScopeAgent["AgentScope Agent"]
    class QwenPawAgent["QwenPawAgent"]
    class AgentBuilder["AgentBuilder"]
    class Toolkit["Toolkit"]

    AgentScopeAgent <|-- QwenPawAgent
    AgentBuilder --> QwenPawAgent : "assembles dependencies"
    QwenPawAgent --> Toolkit : "receives toolkit"
```

Sources: [src/qwenpaw/agents/react_agent.py:2-9](), [src/qwenpaw/agents/react_agent.py:22-32]()

### Diagram: Natural Language Request to Runtime Code Entities

This diagram bridges natural language input to concrete Python code entities during agent request handling [src/qwenpaw/agents/model_factory.py:1-9](), [src/qwenpaw/agents/utils/message_request_normalizer.py:2-8]().

```mermaid
flowchart LR
    User["Natural-language request"]
    Builder["AgentBuilder"]
    Prompt["PromptManager"]
    Agent["QwenPawAgent"]
    Factory["create_model_and_formatter"]
    Normalize["normalize_messages_for_model_request"]
    Provider["ChatModelBase"]

    User --> Builder
    Builder --> Prompt
    Builder --> Agent
    Agent --> Factory
    Factory --> Normalize
    Normalize --> Provider
```

Sources: [src/qwenpaw/agents/model_factory.py:1-9](), [src/qwenpaw/agents/utils/message_request_normalizer.py:2-8]()

---

## Configuration Hierarchy

Agent configuration governs runtime assembly, prompt selection, and model assignments. The model factory instantiates chat and decision models based on active profile settings, while supporting runtime overrides [src/qwenpaw/agents/model_factory.py:1-10](). 

For full details on configuration models (`Config`, `AgentProfileConfig`), workspace directory layouts, migration flows, and hot-reload behavior via `AgentConfigWatcher`, see [Agent Configuration & Profiles](#2.1).

Sources: [src/qwenpaw/agents/model_factory.py:1-10]()

---

## Major Runtime Subsystems

### Agent Assembly and Request Lifecycle

Agent construction is handled externally, supplying tools from the per-workspace toolkit, system prompts via `PromptManager`, and models from the provider subsystem [src/qwenpaw/agents/react_agent.py:2-10](). Middleware and hook execution wrap the core reasoning steps. For comprehensive coverage of command handling, prompt construction, and tool-result pruning, see [ReAct Agent Loop & Command Handling](#2.2).

Sources: [src/qwenpaw/agents/react_agent.py:2-10]()

### Memory Management and Context

The agent interacts with history and context through a `ContextManager` abstraction [src/qwenpaw/agents/react_agent.py:34-36](). Implementations such as `ScrollContextManager` handle durable storage synchronization, eviction indexing, and sliding context compaction. 

For details on `MEMORY.md`, embedding integration, context compaction, and the proactive assistant pipeline, see [Memory Management](#2.3).

Sources: [src/qwenpaw/agents/react_agent.py:34-36]()

### Model Adaptation and Recovery

Model calls are wrapped with robust error-handling and recovery mechanisms [src/qwenpaw/agents/react_agent.py:35-36](). Functions like `call_with_overflow_recovery` intercept context length and request body size errors, triggering context compaction or media pruning before retrying model execution [src/qwenpaw/agents/react_agent.py:35-36](). Learned capabilities are tracked via `ModelCapabilityCache` to prevent repeated unsupported modality requests [src/qwenpaw/providers/model_capability_cache.py:42-60]().

Sources: [src/qwenpaw/agents/react_agent.py:35-36](), [src/qwenpaw/providers/model_capability_cache.py:42-60]()

### Diagram: Runtime Subsystems and Code Entities

This diagram links runtime subsystems to their respective code modules and classes.

```mermaid
flowchart LR
    Request["Natural-language request"]
    Agent["QwenPawAgent"]
    Context["ContextManager"]
    ModelFactory["create_model_and_formatter"]
    Normalizer["normalize_messages_for_model_request"]
    Overflow["call_with_overflow_recovery"]
    Cache["ModelCapabilityCache"]

    Request --> Agent
    Agent --> Context
    Agent --> ModelFactory
    ModelFactory --> Normalizer
    Agent --> Overflow
    Overflow --> Cache
```

Sources: [src/qwenpaw/agents/react_agent.py:34-36](), [src/qwenpaw/agents/model_factory.py:1-9](), [src/qwenpaw/providers/model_capability_cache.py:42-60]()

---

## Child Pages & Further Reading

- [Agent Configuration & Profiles](#2.1) — Config/AgentProfileConfig pydantic models, workspace directory layout, multi-agent migration, hot-reload via AgentConfigWatcher.
- [ReAct Agent Loop & Command Handling](#2.2) — reply() loop, slash-command dispatch, media fallback, tool registration, prompt construction, middlewares, tool-result pruning, hooks.
- [Memory Management](#2.3) — MEMORY.md, ReMeLightMemoryManager, context compaction, Dream pipeline, embedding models, Heartbeat.
- [Mission Mode & Loop Engineering](#2.4) — /mission two-phase PRD lifecycle, Worker/Verifier pipeline, gates, doom-loop detection, goal mode, custom loops.
- [Multi-Agent Collaboration & ACP](#2.5) — chat_with_agent/submit_to_agent, ACP delegation to external runners, ephemeral runtime providers, harnesses, TaskTracker.
- [Coding Mode & LSP Integration](#2.6) — Coding Mode mixin, LSP tool, AST search, git router, project TODO, Coding page UI, checkpoints system for conversation snapshots and restore.

Sources: [src/qwenpaw/agents/react_agent.py:2-36]()

---

