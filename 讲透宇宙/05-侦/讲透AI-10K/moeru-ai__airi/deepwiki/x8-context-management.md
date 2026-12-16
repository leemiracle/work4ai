<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Context Management · fetched 2026-11-19 -->

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core-agent/README.md](packages/core-agent/README.md)
- [packages/core-agent/src/messages/chat-completions.ts](packages/core-agent/src/messages/chat-completions.ts)
- [packages/core-agent/src/runtime/chat-completions.test.ts](packages/core-agent/src/runtime/chat-completions.test.ts)
- [packages/core-agent/src/runtime/chat-completions.ts](packages/core-agent/src/runtime/chat-completions.ts)
- [packages/core-agent/src/runtime/generation-token-limit.test.ts](packages/core-agent/src/runtime/generation-token-limit.test.ts)
- [packages/core-agent/src/runtime/generation.ts](packages/core-agent/src/runtime/generation.ts)
- [packages/core-agent/src/runtime/llm-service.test.ts](packages/core-agent/src/runtime/llm-service.test.ts)
- [packages/core-agent/src/runtime/llm-service.ts](packages/core-agent/src/runtime/llm-service.ts)
- [packages/core-agent/src/runtime/request-context.ts](packages/core-agent/src/runtime/request-context.ts)
- [packages/core-agent/src/runtime/responses.test.ts](packages/core-agent/src/runtime/responses.test.ts)
- [packages/core-agent/src/runtime/responses.ts](packages/core-agent/src/runtime/responses.ts)
- [packages/core-agent/src/types/llm.ts](packages/core-agent/src/types/llm.ts)
- [packages/stage-pages/src/pages/devtools/context-flow/components/context-flow-actions.vue](packages/stage-pages/src/pages/devtools/context-flow/components/context-flow-actions.vue)
- [packages/stage-pages/src/pages/devtools/context-flow/components/context-flow-entry-card.vue](packages/stage-pages/src/pages/devtools/context-flow/components/context-flow-entry-card.vue)
- [packages/stage-pages/src/pages/devtools/context-flow/components/context-flow-filters.vue](packages/stage-pages/src/pages/devtools/context-flow/components/context-flow-filters.vue)
- [packages/stage-pages/src/pages/devtools/context-flow/components/context-flow-preview.vue](packages/stage-pages/src/pages/devtools/context-flow/components/context-flow-preview.vue)
- [packages/stage-pages/src/pages/devtools/context-flow/components/context-flow-spark-notify.vue](packages/stage-pages/src/pages/devtools/context-flow/components/context-flow-spark-notify.vue)
- [packages/stage-pages/src/pages/devtools/context-flow/components/context-flow-stream.vue](packages/stage-pages/src/pages/devtools/context-flow/components/context-flow-stream.vue)
- [packages/stage-pages/src/pages/devtools/context-flow/composables/use-context-flow-formatters.test.ts](packages/stage-pages/src/pages/devtools/context-flow/composables/use-context-flow-formatters.test.ts)
- [packages/stage-pages/src/pages/devtools/context-flow/composables/use-context-flow-formatters.ts](packages/stage-pages/src/pages/devtools/context-flow/composables/use-context-flow-formatters.ts)
- [packages/stage-pages/src/pages/devtools/context-flow/context-flow-types.ts](packages/stage-pages/src/pages/devtools/context-flow/context-flow-types.ts)
- [packages/stage-pages/src/pages/devtools/context-flow/index.vue](packages/stage-pages/src/pages/devtools/context-flow/index.vue)
- [packages/stage-ui/src/stores/ai/chat-llm/llm.test.ts](packages/stage-ui/src/stores/ai/chat-llm/llm.test.ts)
- [packages/stage-ui/src/stores/ai/chat-llm/llm.ts](packages/stage-ui/src/stores/ai/chat-llm/llm.ts)
- [packages/stage-ui/src/stores/character/orchestrator/index.test.ts](packages/stage-ui/src/stores/character/orchestrator/index.test.ts)
- [packages/stage-ui/src/stores/character/orchestrator/store.ts](packages/stage-ui/src/stores/character/orchestrator/store.ts)

</details>



This page documents the context management system in AIRI, which enables the injection of real-time, dynamic information into chat sessions and agentic execution loops before messages are sent to the LLM `[packages/core-agent/README.md:1-20]()`.

## Purpose and Scope

The context management system serves four primary functions:

1. **Temporal and Runtime Context Injection**: Automatically inject current datetime, localized emotion guidelines, and ephemeral data to provide grounding for the AI `[packages/core-agent/README.md:1-25]`.
2. **Module Context Integration**: Receive and manage context from external modules via WebSocket events and context providers `[packages/stage-pages/src/pages/devtools/context-flow/index.vue:1-50]`.
3. **Registry-based Storage**: Organize context into stable source buckets with specific update strategies `[packages/core-agent/README.md:40-48]`.
4. **Observability**: Track context flow through specialized developer tools and record lifecycles `[packages/stage-pages/src/pages/devtools/context-flow/index.vue:100-150]`.

Contexts are **not** stored in the persistent chat history. Instead, they are ingested into a runtime registry, snapshotted for each LLM request, and then discarded from the message array after the turn. This prevents context pollution and keeps conversation histories clean `[packages/core-agent/README.md:1-20]`.

Sources: `[packages/core-agent/README.md:1-48]`, `[packages/stage-pages/src/pages/devtools/context-flow/index.vue:1-150]()`

---

## Context Message Structure

### ContextMessage Type Definition

The context infrastructure encapsulates discrete context fragments originating from server events or local generation. It carries metadata for proper ingestion and usage, such as unique identity, grouping, textual payload, update strategy, lane routing, and creation timestamps `[packages/core-agent/README.md:40-48]`.

### Context Entity Space Bridge
Title: Context Entity Space Bridge

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ExternalModule["ExternalModule"]
    end

    subgraph "CodeEntitySpace"
        ContextMessage["ContextMessage"]
        ContextSnapshot["ContextSnapshot"]
        StreamOptions["StreamOptions"]
    end

    ExternalModule -->|"transmits"| ContextMessage
    ContextMessage -->|"ingested into"| ContextSnapshot
    StreamOptions -->|"receives"| ContextSnapshot

    ContextMessage -->|"fields"| Fields["Fields: id:string, contextId:string, text:string, strategy:ContextUpdateStrategy, lane:string, createdAt:number"]
```

Sources: `[packages/core-agent/README.md:40-48]`, `[packages/core-agent/src/types/llm.ts:30-75]()`

---

## Context Storage and Synchronization

### Context Store and Registry

Context data is centrally managed via registry primitives and Pinia stores, holding the active context registry and history `[packages/stage-ui/src/stores/character/orchestrator/store.ts:1-60]()`. It provides:

- **Reactive snapshots** of current context state for the orchestrator runtime.
- **Ingestion methods** for safely adding or rejecting updates.
- **Broadcast channels** for multi-window context synchronization.

### Context Synchronization Bridge
Title: Context Synchronization Bridge

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        AIRIServer["AIRI Server apps/api"]
        OtherWindows["Other App Windows"]
    end

    subgraph "CodeEntitySpace"
        CharacterOrchestratorStore["useCharacterOrchestratorStore"]
        ServerChannel["useModsServerChannelStore"]
        BroadcastChannel["BroadcastChannel"]
    end

    AIRIServer -- "WebSocket event spark:notify" --> ServerChannel
    ServerChannel -- "handleIncomingSparkNotify" --> CharacterOrchestratorStore
    OtherWindows -- "postMessage" --> BroadcastChannel
    BroadcastChannel -- "incomingMessage" --> CharacterOrchestratorStore
```

Sources: `[packages/stage-ui/src/stores/character/orchestrator/store.ts:1-60]`, `[packages/stage-pages/src/pages/devtools/context-flow/index.vue:1-60]()`

---

## Context Injection Pipeline and Runtime Prompt Composables

### Injection Timing and Execution

Context injection happens at critical points within the chat orchestrator and LLM runtime (`[packages/core-agent/src/runtime/llm-service.ts:75-110]()`). Before each LLM request is submitted, the orchestrator collects a consistent snapshot of active contexts, merges system prompt supplements (such as toolset instructions and runtime prompts), and constructs the final prompt context sent to the LLM via `streamFrom` or protocol adapters (`[packages/core-agent/src/runtime/chat-completions.ts:45-104]()`).

### Data Flow for Context Injection
Title: Data Flow for Context Injection

```sequence
participant LLMService as "streamFrom"
participant ChatCompletions as "streamChatCompletions"
participant Resolver as "resolveStep"
participant Provider as "GenerationProvider"

LLMService->>Resolver: resolveStep()
Resolver-->>LLMService: model, systemPrompt, tools
LLMService->>ChatCompletions: streamChatCompletions(conversation, scope, options)
ChatCompletions->>Provider: project conversation messages & system prompt
```

Sources: `[packages/core-agent/src/runtime/llm-service.ts:75-110]`, `[packages/core-agent/src/runtime/chat-completions.ts:45-104]()`

---

### Runtime Prompt Composables

Structural prompt fragments used as ephemeral context contain:

- Localized emotion definitions and mappings derived from localization dictionaries.
- Reusable textual suffixes appended to the prompt for behavioral guidance.
- Emoji and probabilistic mappings to enhance LLM prompt insinuations.

This provides deterministic and localized context injection for every request, influencing the LLM's behavior consistently (`[packages/stage-ui/src/stores/character/orchestrator/store.ts:52-74]()`).

### Runtime Prompt Composables Bridge
Title: Runtime Prompt Composables Bridge

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CharacterPersona["Character Persona Settings"]
    end

    subgraph "CodeEntitySpace"
        RuntimePrompt["useAiriRuntimePrompt"]
        PromptFragments["SystemPrompt + RuntimePromptFragments"]
        SparkNotifyAgent["createSparkNotifyAgent"]
        CharacterOrchestratorStore["useCharacterOrchestratorStore"]
    end

    CharacterPersona -->|"supplements"| RuntimePrompt
    RuntimePrompt -->|"generates"| PromptFragments
    PromptFragments -->|"injected into"| SparkNotifyAgent
    PromptFragments -->|"used by"| CharacterOrchestratorStore
```

Sources: `[packages/stage-ui/src/stores/character/orchestrator/store.ts:52-74]`, `[packages/core-agent/src/runtime/chat-completions.ts:95-103]()`

---

### Runtime Context Providers

Besides static and incoming contexts, runtime context providers dynamically generate context information at message composition time (`[packages/core-agent/src/runtime/chat-completions.ts:45-104]()`). Examples include:

- **Minecraft/Game Context**: Live game-state metadata relevant to agentic conversations (`[packages/stage-ui/src/stores/character/orchestrator/store.ts:145-160]()`).
- **User Account Context**: Authenticated user information for personalized context.
- **Runtime Prompt Context**: Composable-generated runtime prompt fragments injected dynamically.

Furthermore, datetime context and prompt headers are automatically integrated into every prompt via `resolveStep` callbacks and message preparation routines (`[packages/core-agent/src/runtime/chat-completions.ts:45-104]()`).

Sources: `[packages/core-agent/src/runtime/chat-completions.ts:45-104]`, `[packages/stage-ui/src/stores/character/orchestrator/store.ts:145-160]()`

---

## Context Observability

The orchestrator runtime and devtools track context through its lifecycle stages, enabling developer tooling to inspect and diagnose context flow (`[packages/stage-pages/src/pages/devtools/context-flow/index.vue:1-120]()`).

| Phase | Description |
|---|---|
| `store-ingest-rejected` | Context update failing ingestion due to conflicts or schema errors. |
| `recordLifecycle` | Logs lifecycle events of context messages during prompt assembly (`[packages/stage-pages/src/pages/devtools/context-flow/index.vue:1-120]()`). |

### Context Lifecycle Recording Diagram
Title: Context Lifecycle Recording Diagram

```sequence
participant ServerChannel as "useModsServerChannelStore"
participant OrchestratorStore as "useCharacterOrchestratorStore"
participant ContextObservability as "useContextObservabilityStore"
participant LLMStore as "useLLM"

ServerChannel->>OrchestratorStore: handleIncomingSparkNotify()
alt processing active
    OrchestratorStore->>ContextObservability: enqueueSparkNotify()
end
OrchestratorStore->>LLMStore: stream()
LLMStore-->>OrchestratorStore: stream events & completion
```

Sources: `[packages/stage-ui/src/stores/character/orchestrator/store.ts:122-170]`, `[packages/stage-pages/src/pages/devtools/context-flow/index.vue:1-120]()`

---

## Summary

The Context Management subsystem provides an extensible, clean, and observable mechanism to:

- Inject dynamic runtime metadata (e.g., current time, emotion mapping).
- Organically receive and manage context pipelines from external modules and internal composables.
- Keep conversation histories clean by externalizing transient context from chat history.
- Allow fine-grained update strategies and routing lanes for prioritization.
- Enable observability of context ingestion and lifecycle for debugging and telemetry.

This design fosters a modular, multi-source dialogue context assembly pipeline that enhances the AI's situational awareness across AIRI's multi-platform applications `[packages/core-agent/README.md:1-25]()`.

---

## References

- Core agent runtime and conversation flow: `[packages/core-agent/README.md:1-50]()`
- LLM service and stream options: `[packages/core-agent/src/types/llm.ts:30-140]()`
- Character orchestrator store: `[packages/stage-ui/src/stores/character/orchestrator/store.ts:1-180]()`
- Context flow devtools: `[packages/stage-pages/src/pages/devtools/context-flow/index.vue:1-120]()`

---

