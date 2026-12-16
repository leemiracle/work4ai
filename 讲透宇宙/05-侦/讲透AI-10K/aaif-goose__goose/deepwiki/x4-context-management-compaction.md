<!-- source: DeepWiki mcp.deepwiki.com · repo aaif-goose/goose · extra page Context Management & Compaction · fetched 2026-11-19 -->

# Context Management & Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/goose-agent/src/subagent.rs](crates/goose-agent/src/subagent.rs)
- [crates/goose-agent/tests/subagent.rs](crates/goose-agent/tests/subagent.rs)
- [crates/goose/src/agents/execute_commands.rs](crates/goose/src/agents/execute_commands.rs)
- [crates/goose/src/agents/platform_extensions/summon.rs](crates/goose/src/agents/platform_extensions/summon.rs)
- [crates/goose/src/agents/state_machine/ops_subagent.rs](crates/goose/src/agents/state_machine/ops_subagent.rs)
- [crates/goose/src/agents/state_machine/tests/mod.rs](crates/goose/src/agents/state_machine/tests/mod.rs)
- [crates/goose/src/agents/state_machine_builder.rs](crates/goose/src/agents/state_machine_builder.rs)
- [crates/goose/src/agents/subagent_handler.rs](crates/goose/src/agents/subagent_handler.rs)
- [crates/goose/src/agents/subagent_task_config.rs](crates/goose/src/agents/subagent_task_config.rs)
- [crates/goose/src/checks/mod.rs](crates/goose/src/checks/mod.rs)
- [crates/goose/src/context_mgmt/mod.rs](crates/goose/src/context_mgmt/mod.rs)
- [crates/goose/src/doctor.rs](crates/goose/src/doctor.rs)
- [crates/goose/src/prompts/subagent_system.md](crates/goose/src/prompts/subagent_system.md)
- [crates/goose/tests/compaction.rs](crates/goose/tests/compaction.rs)
- [documentation/blog/2025-06-05-whats-in-my-goosehints-file/blog-banner.png](documentation/blog/2025-06-05-whats-in-my-goosehints-file/blog-banner.png)
- [documentation/blog/2025-06-05-whats-in-my-goosehints-file/goosehints-vs-memory.png](documentation/blog/2025-06-05-whats-in-my-goosehints-file/goosehints-vs-memory.png)
- [documentation/blog/2025-06-05-whats-in-my-goosehints-file/index.md](documentation/blog/2025-06-05-whats-in-my-goosehints-file/index.md)
- [documentation/blog/2025-06-16-multi-model-in-goose/index.md](documentation/blog/2025-06-16-multi-model-in-goose/index.md)
- [documentation/blog/2025-08-11-llm-tag-team-lead-worker-model/header-image.png](documentation/blog/2025-08-11-llm-tag-team-lead-worker-model/header-image.png)
- [documentation/blog/2025-08-11-llm-tag-team-lead-worker-model/index.md](documentation/blog/2025-08-11-llm-tag-team-lead-worker-model/index.md)
- [documentation/blog/2025-08-18-understanding-context-windows/contextwindow.png](documentation/blog/2025-08-18-understanding-context-windows/contextwindow.png)
- [documentation/blog/2025-08-18-understanding-context-windows/index.md](documentation/blog/2025-08-18-understanding-context-windows/index.md)
- [documentation/blog/2025-08-27-get-started-for-free-with-tetrate/index.md](documentation/blog/2025-08-27-get-started-for-free-with-tetrate/index.md)
- [documentation/docs/guides/context-engineering/subagents.mdx](documentation/docs/guides/context-engineering/subagents.mdx)
- [documentation/docs/tutorials/headless-goose.md](documentation/docs/tutorials/headless-goose.md)

</details>



This page details how Goose manages the Large Language Model (LLM) context window, token counting, automated compaction via summarization, truncation strategies, tool output summarization, and conversation fixing. This functionality is centralized primarily in the `goose-context-management` crate and the context management modules within the `goose` core crate [crates/goose/src/context_mgmt/mod.rs:1-24]().

## Context Management Overview & The `goose-context-management` Crate

Goose uses a layered approach to handle token and context window limits during long-running sessions, ensuring the agent remains productive without exceeding provider constraints [crates/goose/src/context_mgmt/mod.rs:98-104]().

### Key Components

| Component | Responsibility | Code Reference |
| :--- | :--- | :--- |
| `compact_messages` | Orchestrates history summarization, visibility updates, and continuation insertion | [crates/goose/src/context_mgmt/mod.rs:98-104]() |
| `CompactionResult` | Struct containing the updated `Conversation`, billable `ProviderUsage`, and `retained_context_tokens` | [crates/goose/src/context_mgmt/mod.rs:76-85]() |
| `ModelConfig` | Encapsulates model parameters, context limits, and token thresholds | [crates/goose/src/context_mgmt/mod.rs:13-13]() |
| `MessageMetadata` | Controls agent versus user message visibility (`agent_visible`, `user_visible`) | [crates/goose/src/context_mgmt/mod.rs:3-3]() |
| `CompactionOperation` | State machine operation triggered when context reaches the configured threshold | [crates/goose/src/agents/state_machine_builder.rs:100-106]() |

Sources: [crates/goose/src/context_mgmt/mod.rs:3-85](), [crates/goose/src/agents/state_machine_builder.rs:100-106]()

## Token Counting & Model Limits

Token estimation governs when compaction triggers. Limits are derived from model metadata and runtime configuration.

- **`ModelConfig`**: Defines limits and request parameters, supporting canonical model limit lookups [crates/goose/src/context_mgmt/mod.rs:13-13]().
- **Context Limits**: Default context windows are determined by provider configuration and model capabilities [crates/goose/src/agents/state_machine_builder.rs:27-27]().
- **Thresholds**: Compaction triggers automatically when token usage reaches a configured threshold (`DEFAULT_COMPACTION_THRESHOLD`) or a custom threshold configured by `GOOSE_AUTO_COMPACT_THRESHOLD` [crates/goose/src/context_mgmt/mod.rs:30-41](). The `auto_compact_threshold` function calculates this, capping it by `GOOSE_AUTO_COMPACT_TOKEN_LIMIT` (default 225,000 tokens) [crates/goose/src/context_mgmt/mod.rs:25-41]().

Sources: [crates/goose/src/context_mgmt/mod.rs:25-41](), [crates/goose/src/agents/state_machine_builder.rs:27-27]()

## Automatic & Manual Compaction

When token limits approach or when requested explicitly (e.g. via `/compact` or trigger keywords), Goose condenses conversation history via `compact_messages`. The `CompactionOperation` in the state machine handles the trigger for both automatic and manual compaction [crates/goose/src/agents/state_machine_builder.rs:100-106]().

### The Compaction Flow
1. **Detection & Filtering**: The system scans conversation history, preserving text-only user messages if applicable, while omitting internal turn contexts [crates/goose/src/context_mgmt/mod.rs:109-157]().
2. **Summarization (`do_compact`)**: Older messages are summarized into a concise structured overview via a model invocation [crates/goose/src/context_mgmt/mod.rs:161-162]().
3. **Visibility Metadata Adjustment**:
   - Original compacted messages have their metadata updated with `with_agent_invisible()` so they remain visible to the user in UI logs but are filtered out from subsequent LLM requests [crates/goose/src/context_mgmt/mod.rs:170-172]().
   - The summary message is inserted with agent-only visibility [crates/goose/src/context_mgmt/mod.rs:163-168]().
4. **Continuation Injection**: An assistant continuation prompt (`CONVERSATION_CONTINUATION_TEXT`, `TOOL_LOOP_CONTINUATION_TEXT`, or `MANUAL_COMPACT_CONTINUATION_TEXT`) is appended to guide the LLM post-compaction [crates/goose/src/context_mgmt/mod.rs:61-74](). Note that providers that manage their own context (`manages_own_context() == true`) bypass client-side compaction operations entirely [crates/goose/src/agents/state_machine_builder.rs:70-71]().

Title: "CompactionPipelineDataFlow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserSessionChat"] --> B["TokenThresholdReached"]
        B --> C["TriggerCompactionEvent"]
    end

    subgraph "CodeEntitySpace"
        C -- "Automatic/Manual Trigger" --> CO["CompactionOperation"]
        CO --> D["compact_messages"]
        D --> E["do_compact"]
        E --> F["MessageMetadata::agent_only"]
        F --> G["Conversation::with_metadata"]
        G --> H["ContinuationTextInjection"]
    end

    subgraph "StatePersistence"
        H --> I["UpdatedConversation"]
        I --> J["HiddenHistoricalMessages"]
        I --> K["StructuredSummaryMessage"]
        I --> L["ContinuationMessage"]
    end
```
Sources: [crates/goose/src/context_mgmt/mod.rs:61-172](), [crates/goose/src/agents/state_machine_builder.rs:70-106]()

## Tool Output & Pair Summarization

To maintain efficient context usage during intensive tool execution loops, Goose manages tool responses and history bloat through `ToolPairCompactionOperation` [crates/goose/src/agents/state_machine_builder.rs:108-113]().

- **Tool Pair Summarization**: Controlled by `GOOSE_TOOL_PAIR_SUMMARIZATION` (via `tool_pair_summarization_enabled()`) and `TOOLCALL_SUMMARIZATION_BATCH_SIZE` (default 10), tool call and response pairs can be batched and summarized in the background [crates/goose/src/context_mgmt/mod.rs:27-29](), [crates/goose/src/context_mgmt/mod.rs:55-59]().
- **Context Exemption**: Providers managing their own context skip `ToolPairCompactionOperation` as well [crates/goose/src/agents/state_machine_builder.rs:112-112]().

Sources: [crates/goose/src/context_mgmt/mod.rs:27-59](), [crates/goose/src/agents/state_machine_builder.rs:108-113]()

## Conversation Fix & Wire Format Adaptation

Before messages reach provider APIs (e.g., OpenAI, Anthropic, Google), message lists undergo validation and formatting translations.

- **Role Merging**: Consecutive messages sharing the same role are combined via `merge_consecutive_messages` to meet provider schema requirements [crates/goose/src/context_mgmt/mod.rs:5-5]().
- **State Machine Integration**: The state machine builder (`build_state_machine`) chains compaction operations, execution runners, and request preparers (`GooseInferenceRequestPreparer`) to ensure payloads remain within `context_limit` bounds [crates/goose/src/agents/state_machine_builder.rs:46-147]().

Title: "ContextPreparationSequence"
```mermaid
sequenceDiagram
    participant SM as "StateMachine"
    participant CO as "CompactionOperation"
    participant TPCO as "ToolPairCompactionOperation"
    participant CM as "compact_messages"
    participant RP as "GooseInferenceRequestPreparer"
    participant PR as "ProviderImplementation"

    SM->>CO: "Check token usage (auto-compaction)"
    CO->>CM: "compact_messages"
    CM-->>CO: "CompactionResult"
    CO-->>SM: "Updated Conversation"

    SM->>TPCO: "Check tool pair usage (tool-pair compaction)"
    TPCO->>CM: "compact_messages"
    CM-->>TPCO: "CompactionResult"
    TPCO-->>SM: "Updated Conversation"

    SM->>RP: "Prepare inference request and check context limit"
    RP->>PR: "stream(model_config, system_prompt, messages, tools)"
    PR-->>SM: "MessageStream response"
```
Sources: [crates/goose/src/context_mgmt/mod.rs:5-5](), [crates/goose/src/agents/state_machine_builder.rs:46-147]()

---

