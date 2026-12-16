<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/QwenPaw · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ru.md](README_ru.md)
- [README_vi.md](README_vi.md)
- [README_zh.md](README_zh.md)
- [src/qwenpaw/__version__.py](src/qwenpaw/__version__.py)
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
- [website/public/docs/comparison.en.md](website/public/docs/comparison.en.md)
- [website/public/docs/comparison.zh.md](website/public/docs/comparison.zh.md)
- [website/public/docs/config.en.md](website/public/docs/config.en.md)
- [website/public/docs/config.zh.md](website/public/docs/config.zh.md)
- [website/public/docs/memory-evolving-and-proactive.en.md](website/public/docs/memory-evolving-and-proactive.en.md)
- [website/public/docs/memory-evolving-and-proactive.zh.md](website/public/docs/memory-evolving-and-proactive.zh.md)
- [website/public/docs/memory.en.md](website/public/docs/memory.en.md)
- [website/public/docs/memory.zh.md](website/public/docs/memory.zh.md)
- [website/public/docs/roadmap.en.md](website/public/docs/roadmap.en.md)
- [website/public/docs/roadmap.zh.md](website/public/docs/roadmap.zh.md)
- [website/public/release-notes/v2.0.1.md](website/public/release-notes/v2.0.1.md)
- [website/public/release-notes/v2.0.1.zh.md](website/public/release-notes/v2.0.1.zh.md)
- [website/public/release-notes/v2.1.0.md](website/public/release-notes/v2.1.0.md)
- [website/public/release-notes/v2.1.0.zh.md](website/public/release-notes/v2.1.0.zh.md)
- [website/public/release-notes/v2.2.2.md](website/public/release-notes/v2.2.2.md)
- [website/public/release-notes/v2.2.2.zh.md](website/public/release-notes/v2.2.2.zh.md)
- [website/src/pages/ReleaseNotes.tsx](website/src/pages/ReleaseNotes.tsx)
- [website/src/pages/releaseNotesData.ts](website/src/pages/releaseNotesData.ts)

</details>



## Purpose and Scope

This page provides technical definitions, architectural explanations, and implementation pointers for core codebase-specific terms and domain concepts within the QwenPaw ecosystem. It serves as a comprehensive reference for onboarding engineers to bridge the gap between high-level natural language concepts and their underlying code entities.

Sources:
*   [README.md:1-44]()
*   [website/public/docs/config.en.md:1-14]()

---

## Core Architectural Concepts

### Agent (`QwenPawAgent`)
The primary execution entity in QwenPaw. Unlike a stateless LLM wrapper, a QwenPaw Agent is a persistent entity equipped with its own workspace, memory, and configuration.
*   **Implementation**: Defined by `QwenPawAgent`, which extends the AgentScope `Agent` class and incorporates `CodingModeMixin` for software development tasks [src/qwenpaw/agents/react_agent.py:42-49]().
*   **Initialization**: Delegated to `AgentBuilder`, accepting dependencies as constructor parameters [src/qwenpaw/agents/react_agent.py:7-10]().
*   **Execution Loop**: Utilizes a ReAct (Reasoning and Acting) loop to process messages, execute tools, and handle media fallbacks [src/qwenpaw/agents/react_agent.py:2-10]().

Sources:
*   [src/qwenpaw/agents/react_agent.py:2-49]()

### Skill
A high-level capability provided to an agent. It represents a bundle of functionality that can be dynamically loaded into an agent's workspace.
*   **Skill System**: The `QwenPawAgent` dynamically loads skills from the working directory and registers them to the agent's toolkit [src/qwenpaw/agents/react_agent.py:35-36]().
*   **Skill Pool**: A global shared repository of skills managed by the backend and exposed via the UI.
*   **Storage**: Metadata for skills is persisted in `skill.json` files within the agent workspace or global pool [website/public/docs/config.zh.md:41-48]().

Sources:
*   [src/qwenpaw/agents/react_agent.py:35-36]()
*   [website/public/docs/config.zh.md:41-48]()

### Channel
An abstraction layer that allows QwenPaw to communicate over various messaging platforms.
*   **Base Class**: `BaseChannel` defines the lifecycle and message handling logic for all integrations.
*   **Platform Support**: Includes specialized implementations for DingTalk, Feishu, WeChat, Discord, Telegram, SIP/VoIP, etc.
*   **Configuration**: Handled globally and per-agent via workspace configuration files.

Sources:
*   [README.md:32-42]()

---

## Relationship: Natural Language to Code Entities

The following diagrams illustrate how user-facing concepts map to specific classes and files in the codebase, bridging natural language spaces to code entity spaces.

### Diagram 1: Message Flow and Model Normalization
This diagram shows how a user's natural language input is transformed through the channel layer, normalized for specific LLM providers, and executed via the model factory and retry wrapper.

```mermaid
graph TD
    User["UserInput"] --> Channel["BaseChannel"]
    Channel --> Agent["QwenPawAgent"]
    
    subgraph Execution_Context
        Agent --> ModelFactory["create_model_and_formatter"]
        ModelFactory --> Normalizer["normalize_messages_for_model_request"]
        ModelFactory --> RetryModel["RetryChatModel"]
    end
    
    RetryModel --> ProviderManager["ProviderManager"]
    ProviderManager --> LLM["UpstreamLLMAPI"]
```
Sources:
*   [src/qwenpaw/agents/react_agent.py:2-49]()
*   [src/qwenpaw/agents/model_factory.py:4-50]()
*   [src/qwenpaw/providers/retry_chat_model.py:28-35]()
*   [src/qwenpaw/agents/utils/message_request_normalizer.py]()

### Diagram 2: Scroll Context & Memory Management
This diagram bridges the concept of "Long-term Memory" and "Scroll Context" to their concrete runtime implementations in `ScrollContextManager` and storage components.

```mermaid
graph LR
    subgraph Natural_Language_Space
        ScrollCtx["ScrollContext"]
        LongTermMem["LongTermMemoryReMe"]
    end

    subgraph Code_Entity_Space
        Scm["ScrollContextManager"]
        History["HistoryStore"]
        EvictionIndex["EvictionIndex"]
        RMM["ReMeLightMemoryManager"]
    end

    ScrollCtx --> Scm
    Scm --> History
    Scm --> EvictionIndex
    LongTermMem --> RMM
```
Sources:
*   [src/qwenpaw/agents/context/scroll/manager.py]()
*   [src/qwenpaw/agents/context/scroll/history_store.py]()
*   [src/qwenpaw/agents/context/scroll/eviction_index.py]()
*   [src/qwenpaw/memory/reme_light.py]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Agent OS** | The overarching architecture of QwenPaw, emphasizing resource management, governance, and sandboxing for agents. | |
| **ACP** | **Agent Communication Protocol**. Protocol for delegating tasks to external runners. Defined by `ACPAgentConfig`. | [src/qwenpaw/config/config.py:220-227]() |
| **MCP** | **Multi-Capability Protocol**. A protocol for integrating external tools and capabilities, often used by the Driver subsystem. | |
| **ReMe** | **Recall Memory**. The memory system powered by `reme-ai` for long-term knowledge retrieval and self-evolving personal knowledge base. | [website/public/docs/memory.en.md:3-3]() |
| **Scroll Context** | A memory strategy that stores full verbatim history with an eviction index, allowing for recall without summarization loss. | [src/qwenpaw/agents/context/scroll/manager.py:79-110]() |
| **Loop Engineering** | A system providing advanced agent loop templates (e.g., Coding Mode, Mission Mode) with composable approval gates. The `LOOP_CONTINUATION_MESSAGE_TAG` is used for loop control. | [src/qwenpaw/constant.py:45-45]() |
| **Tool Guard** | Security engine that blocks dangerous commands via security guard modules, using pattern-based detection and approval flows. The `ToolGuardMixin` integrates this into agents. | [src/qwenpaw/security/tool_guard/utils.py]() |
| **Driver** | A protocol-neutral capability layer over MCP, handling credential management and policy enforcement for tools. | |
| **PawApp** | A mini-application platform within QwenPaw, allowing for user-editable agent modes and plugins. Managed via the App Center. | |
| **SessionOwnerToken** | A token used for authentication and authorization, typically associated with a user session. | |
| **Desktop OS Shell** | A frontend feature (`/os` route) that provides a desktop-like environment within the QwenPaw console, allowing windowed apps, a dock, launcher, and wallpapers. | |
| **Checkpoints** | Conversation-level snapshots that allow users to save and restore the state of a conversation. | |
| **SIP Channel** | A channel integration for Session Initiation Protocol (VoIP) communication. | |
| **Visual Compression** | A process within the memory system to reduce the size of visual media (images, videos) to fit within context windows, often involving resizing or summarization. Implemented via `resize_base64_image`. | [src/qwenpaw/utils/image_resize.py:68-69]() |
| **GovernancePolicy** | A system for defining and enforcing security and resource usage policies across agents and tools. | [src/qwenpaw/governance/policy.py]() |
| **Coding Mode** | A specialized agent state for software development, providing AST search and LSP tools. Integrated via `CodingModeMixin`. | [src/qwenpaw/agents/react_agent.py:42-42]() |
| **Mission Mode** | Autonomous multi-step execution loop for complex goals. | |
| **Provider** | An abstraction for LLM services managed by `ProviderManager`. | [src/qwenpaw/agents/model_factory.py:49-50]() |
| **Workspace** | The local directory containing an agent's files, memory, and local configuration. | [website/public/docs/config.en.md:21-46]() |
| **Heartbeat** | A scheduled mechanism for agents to perform proactive tasks or self-reflection. Uses `HEARTBEAT_DEFAULT_EVERY` constant. | [src/qwenpaw/config/config.py:42-42]() |
| **LSP Integration** | Integration with Language Server Protocol for code intelligence (go-to-definition, etc.). | |
| **ThinkingPreference** | Configuration settings controlling model reasoning behaviors, budgets, and relay mechanics within model parameters. | [src/qwenpaw/providers/provider.py:22-22]() |
| **plugin_<id> namespace** | Isolation boundary used by the plugin architecture to segment runtime states and dependencies. | [src/qwenpaw/constant.py:9-10]() |
| **DependencyGate** | Control mechanism ensuring required packages and dependencies are met before execution. | |

Sources:
*   [src/qwenpaw/config/config.py:42-227]()
*   [src/qwenpaw/agents/react_agent.py:42-42]()
*   [src/qwenpaw/agents/context/scroll/manager.py:79-110]()
*   [src/qwenpaw/constant.py:9-45]()
*   [src/qwenpaw/security/tool_guard/utils.py]()
*   [src/qwenpaw/utils/image_resize.py:68-69]()
*   [src/qwenpaw/governance/policy.py]()
*   [src/qwenpaw/agents/model_factory.py:49-50]()
*   [website/public/docs/config.en.md:21-46]()
*   [website/public/docs/memory.en.md:3-3]()
*   [src/qwenpaw/providers/provider.py:22-22]()

---

## Detailed Component Definitions

### ScrollContextManager
The `ScrollContextManager` implements the Scroll Context strategy as an injectable context manager rather than an agent subclass [src/qwenpaw/agents/context/scroll/manager.py:79-87]().
*   **Write-Through Persistence**: Every live turn is persisted to a durable `HistoryStore` as it enters the context window (`on_save`).
*   **Eviction Index**: When token pressure exceeds thresholds, past turns are folded into an in-context `EvictionIndex` backed by a continuation summary.

Sources:
*   [src/qwenpaw/agents/context/scroll/manager.py:79-166]()

### Model Factory & Normalization
The `model_factory.py` provides a unified factory for creating chat model instances and formatters based on configuration [src/qwenpaw/agents/model_factory.py:2-10]().
*   **Message Normalization**: Normalizes messages across providers via `normalize_messages_for_model_request` and handles media attachments, base64 encoding, and resizing [src/qwenpaw/agents/model_factory.py:45-75](). The `_stabilize_promoted_tool_result_media_identifiers` function ensures consistent media identifiers [src/qwenpaw/agents/model_factory.py:84-111]().
*   **Retry Wrapper**: Wrapped by `RetryChatModel` to handle transient API errors (rate limits, timeouts, connection drops) with exponential back-off and concurrency rate limiting (`LLMRateLimiter`) [src/qwenpaw/providers/retry_chat_model.py:2-24]().

Sources:
*   [src/qwenpaw/agents/model_factory.py:2-111]()
*   [src/qwenpaw/providers/retry_chat_model.py:2-56]()

### Environment & Configuration Constants
Environment variables and directory layouts are centralized via loader utilities and `constant.py` [src/qwenpaw/constant.py:13-112]().
*   **Working Directory (`WORKING_DIR`)**: Defaults to `~/.qwenpaw`, storing global configs, workspaces, and skill pools [src/qwenpaw/constant.py:47-47]().
*   **Secret Directory (`SECRET_DIR`)**: Defaults to `~/.qwenpaw.secret`, securing provider API keys and environment overrides.

Sources:
*   [src/qwenpaw/constant.py:13-112]()