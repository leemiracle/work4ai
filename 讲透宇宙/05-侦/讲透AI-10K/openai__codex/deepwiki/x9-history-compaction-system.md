<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex · extra page History Compaction System · fetched 2026-11-19 -->

# History Compaction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server/src/bespoke_event_handling.rs](codex-rs/app-server/src/bespoke_event_handling.rs)
- [codex-rs/core/src/codex_delegate.rs](codex-rs/core/src/codex_delegate.rs)
- [codex-rs/core/src/codex_delegate_tests.rs](codex-rs/core/src/codex_delegate_tests.rs)
- [codex-rs/core/src/codex_thread.rs](codex-rs/core/src/codex_thread.rs)
- [codex-rs/core/src/compact.rs](codex-rs/core/src/compact.rs)
- [codex-rs/core/src/compact_remote_v2.rs](codex-rs/core/src/compact_remote_v2.rs)
- [codex-rs/core/src/compact_remote_v2_attempt.rs](codex-rs/core/src/compact_remote_v2_attempt.rs)
- [codex-rs/core/src/compact_tests.rs](codex-rs/core/src/compact_tests.rs)
- [codex-rs/core/src/lib.rs](codex-rs/core/src/lib.rs)
- [codex-rs/core/src/session/handlers.rs](codex-rs/core/src/session/handlers.rs)
- [codex-rs/core/src/session/mod.rs](codex-rs/core/src/session/mod.rs)
- [codex-rs/core/src/session/session.rs](codex-rs/core/src/session/session.rs)
- [codex-rs/core/src/session/tests.rs](codex-rs/core/src/session/tests.rs)
- [codex-rs/core/src/session/tests/guardian_tests.rs](codex-rs/core/src/session/tests/guardian_tests.rs)
- [codex-rs/core/src/session/turn.rs](codex-rs/core/src/session/turn.rs)
- [codex-rs/core/src/session/turn_context.rs](codex-rs/core/src/session/turn_context.rs)
- [codex-rs/core/src/state/turn.rs](codex-rs/core/src/state/turn.rs)
- [codex-rs/core/src/tasks/compact.rs](codex-rs/core/src/tasks/compact.rs)
- [codex-rs/core/src/tasks/mod.rs](codex-rs/core/src/tasks/mod.rs)
- [codex-rs/core/src/tasks/regular.rs](codex-rs/core/src/tasks/regular.rs)
- [codex-rs/core/src/tasks/review.rs](codex-rs/core/src/tasks/review.rs)
- [codex-rs/core/src/thread_manager.rs](codex-rs/core/src/thread_manager.rs)
- [codex-rs/core/src/thread_manager_tests.rs](codex-rs/core/src/thread_manager_tests.rs)
- [codex-rs/core/tests/suite/compact.rs](codex-rs/core/tests/suite/compact.rs)
- [codex-rs/protocol/src/protocol.rs](codex-rs/protocol/src/protocol.rs)

</details>



## Purpose and Scope

The History Compaction System manages conversation history within Codex sessions by condensing older conversation turns into summaries. This preserves essential context required for model coherence while controlling token usage to fit within model context window limits.

Key objectives of the system include:

- Maintaining conversational continuity with bounded token budgets.
- Supporting both **local** and **remote** compaction workflows.
- Handling manual and automatic compaction triggers.
- Incorporating initial context injection strategies to maintain context integrity after compaction.
- Integrating tightly with token usage tracking, truncation policies, and event emissions indicating history replacements.

The system distinguishes three main compaction workflows:

- **Local Compaction:** Runs client-side summarization using a summarization prompt and model inference to generate condensed assistant summaries.
- **Remote Compaction (v1):** Uses specialized remote API endpoints of certain model providers to receive compacted histories directly from the server.
- **Remote Compaction (v2):** An advanced remote compaction variant (`codex_core::compact_remote_v2`) with streaming incremental responses, retry logic, and improved token budget control.

Sources: `[codex-rs/core/src/lib.rs:39-44]()`, `[codex-rs/core/src/compact_remote_v2.rs:117-170]()`

---

## Compaction Types Comparison

| Aspect | Local Compaction | Remote Compaction (v1 & v2) |
| :---------------------------- | :---------------------------------------------------- | :------------------------------------------------------------- |
| Provider Support | General via standard model API | Requires remote compaction support on the model provider |
| Entry Point | `run_inline_auto_compact_task()` | `codex_core::compact_remote_v2::run_inline_remote_auto_compact_task()` |
| Trigger | Synthesized summarization prompt user input | Remote API request for compacted conversation history |
| Output | Assistant message summary in conversation | `ResponseItem::Compaction` with pre-compacted history |
| Retry Logic | Manual retry loop dropping oldest messages on overflow | Automatic retries (v2) with fallback model support |

Sources: `[codex-rs/core/src/session/turn.rs:12-15]()`, `[codex-rs/core/src/compact_remote_v2.rs:117-170]()`

---

## Compaction Decision Flow

The compaction system chooses a workflow based on provider support and configuration:

- Checks if remote compaction should be used via model provider capabilities.
- If supported, decides between Remote V1 or V2 compaction depending on provider configuration.
- If remote compaction is not supported or disabled, falls back to local compaction.
- Compaction results in a replacement conversation history containing a condensed summary.
- Injects initial context either immediately during replacement or defers it to the next turn via initial context injection modes.

### Execution Flow Diagram

```mermaid
flowchart TB
    Start["Trigger: User input or Token Limit Reached"]
    CheckProvider["ModelProviderInfo capabilities check"]
    LocalPath["run_inline_auto_compact_task()"]
    RemoteV1["run_inline_remote_auto_compact_task() (Remote V1)"]
    RemoteV2["run_inline_remote_auto_compact_task_v2()"]

    Start --> CheckProvider
    CheckProvider -->|"None"| LocalPath
    CheckProvider -->|"V1"| RemoteV1
    CheckProvider -->|"V2"| RemoteV2

    LocalPath --> LocalBuild["Synthesize summarization user input"]
    RemoteV1 --> RemoteTrim["Trim history to fit context window"]
    RemoteV2 --> RemoteTrim

    LocalBuild --> LocalLoop["Run summarization inference, retry on overflow"]
    RemoteTrim --> RemoteCall["Call remote compact_conversation_history() API"]

    LocalLoop --> Build["build_compaction_replacement_history()"]
    RemoteCall --> Build

    Build --> InjContext{"InitialContextInjection mode?"}
    InjContext -->|"BeforeLastUserMessage"| InsertContext["insert_initial_context_before_last_real_user_or_summary()"]
    InjContext -->|"DoNotInject"| SkipContext["Defer context injection to next turn"]

    InsertContext --> Replace["Session::replace_history()"]
    SkipContext --> Replace

    Replace --> EmitEvent["Emit EventMsg::ContextCompacted"]
    EmitEvent --> End["Compaction complete"]
```

Sources: `[codex-rs/core/src/session/turn.rs:12-15]()`, `[codex-rs/core/src/compact_remote_v2.rs:117-170]()`

---

## Token Budget and History Management Interaction

The conversation history and token accounting uses the session state and context manager structures:

- Holds conversation history items via wrapper structures.
- Tracks token counts on conversation items as they are recorded or mutated.
- On destructive edits such as compaction or rollback, maintains sequence consistency to coordinate safe snapshots.
- Normalizes conversation history by validating tool call pairs and removing orphan outputs before replacement.
- Truncates textual content according to policy rules to meet token limits efficiently.

Sources: `[codex-rs/core/src/session/session.rs:74-121]()`, `[codex-rs/core/src/codex_thread.rs:97-125]()`

---

## Trigger Conditions

### Manual Compaction

- Triggered by explicit user command that sends an `Op::Compact` operation (e.g., slash command).
- Calls `run_compact_task()` which emits a `TurnStarted` event then starts compaction.
- Defers immediate context reinjection to the next turn.

### Automatic (Mid-Turn) Compaction

- Triggered automatically within conversation turns when token limits are approached or exceeded.
- Uses `run_inline_auto_compact_task()` (local) or `codex_core::compact_remote_v2::run_inline_remote_auto_compact_task()` (remote).
- Places injected initial context before the last user message or summary in replacement history, preserving conversation flow mid-turn.

Sources: `[codex-rs/core/src/session/turn.rs:12-15]`, `[codex-rs/core/src/compact_remote_v2.rs:147-170]()`

---

## Local Compaction Implementation

### Summarization Prompt

- Uses a prompt configuration that instructs the model to summarize conversation history.
- Optionally prepends system messages to frame the summarization behavior.
- The synthesized prompt is transformed into a user input used for summarization inference.

### Execution Loop

- Local compaction runs summarization requests through model client sessions (`ModelClientSession`).
- If inference fails due to context window overflow during token sampling, older conversation messages are removed iteratively.
- The summarization is retried until success or failure conditions are met.

Sources: `[codex-rs/core/src/compact_remote_v2.rs:10-15]()`

---

## Remote Compaction Implementation

### History Trimming

- Remote compaction APIs require history trimmed to fit a fixed token budget (e.g., `RETAINED_MESSAGE_TOKEN_BUDGET` of 64,000 tokens).
- Trims function call history and internal reasoning items to fit constraints.
- Ensures the remaining history fits provider-context constraints before remote compaction calls.

### Remote Streaming and Retry (V2)

- The v2 remote compaction method (`codex_core::compact_remote_v2`) supports streaming incremental responses.
- It incorporates retry logic and model fallback scenarios for resilience.
- Remote compaction returns fully compacted `ResponseItem::Compaction` items that directly replace conversation history.

Sources: `[codex-rs/core/src/compact_remote_v2.rs:93-170]()`

---

## Initial Context Injection Strategies

Compaction replacement history handling supports strategies to manage world state and context injection:

- **Mid-turn injection:** Injects the initial context (world state, step context, etc.) right before the last user message or summary item in replacement history.
- **Deferred injection:** Skips injecting initial context during replacement; expects full reinjection context to occur on the next conversation turn.

Sources: `[codex-rs/core/src/session/turn.rs:12-16]`, `[codex-rs/core/src/compact_remote_v2.rs:173-188]()`

---

## History Replacement Logic

After compaction content is produced (local or remote):

1. Assembles the full replacement conversation history vector of response items.
2. Keeps recent user messages up to specified token budgets to maintain immediate context.
3. Inserts the compaction summary as an assistant message or a `ResponseItem::Compaction` variant.
4. Atomically replaces the live session conversation history.
5. Emits events (such as `EventMsg::ContextCompacted`) to notify frontends and other subsystems about the compacted context.

Sources: `[codex-rs/core/src/session/session.rs:74-121]`, `[codex-rs/core/src/compact_remote_v2.rs:117-188]()`

---

## Bridging Natural Language Space to Code Entities

### Local Compaction Data Flow

```mermaid
graph LR
    UserInput["User Input or Token Limit Trigger"]
    SessionRun["codex_core::session::turn::run_turn()"]
    CompactTask["codex_core::compact::run_inline_auto_compact_task()"]
    ModelClient["codex_core::client::ModelClientSession::drain_to_completed()"]
    AIModel["Model generates assistant summary message"]
    ReplaceHistory["codex_core::session::session::Session::replace_history()"]

    UserInput --> SessionRun
    SessionRun --> CompactTask
    CompactTask --> ModelClient
    ModelClient --> AIModel
    AIModel --> ReplaceHistory
```

**Explanation:**
- Triggered by user input or automatic token limit detection during a turn run (`run_turn`).
- Compaction task synthesizes summarization prompt input.
- Model client session runs inference via `drain_to_completed()`.
- Compacted history is assembled and replaces current session history via `Session::replace_history()`.

Sources: `[codex-rs/core/src/session/turn.rs:1-48]`, `[codex-rs/core/src/session/session.rs:74-121]()`

---

### Remote Compaction Data Flow

```mermaid
graph TD
    Trigger["Token limit exceeded or manual trigger"]
    RemoteCompactTask["codex_core::compact_remote_v2::run_inline_remote_auto_compact_task()"]
    TrimHistory["codex_core::compact_remote_v2::trim_function_call_history_to_fit_context_window()"]
    ModelClient["codex_core::client::ModelClientSession::compact_conversation_history()"]
    RemoteProvider["Remote Model Provider API"]
    CompactedHistory["ResponseItem::Compaction returned"]
    ReplaceHistory["codex_core::session::session::Session::replace_history()"]

    Trigger --> RemoteCompactTask
    RemoteCompactTask --> TrimHistory
    TrimHistory --> ModelClient
    ModelClient --> RemoteProvider
    RemoteProvider --> CompactedHistory
    CompactedHistory --> ReplaceHistory
```

**Explanation:**
- Compaction triggered on token limit or user request (`run_inline_remote_auto_compact_task`).
- History is trimmed to meet token constraints.
- Model client calls the remote compaction API.
- Receives fully compacted history items.
- Replaces session history atomically.

Sources: `[codex-rs/core/src/compact_remote_v2.rs:117-188]`, `[codex-rs/core/src/session/session.rs:74-121]()`

---

## Summary

The History Compaction System is critical in maintaining the Codex conversation transcript within the model's token window, crucial for coherent AI responses. By supporting both local and remote compaction mechanisms, Codex adapts to provider capabilities and operational contexts. Careful token management, truncation policies, and initial context injection ensure natural conversational flow and accuracy post-compaction.

Sources: `[codex-rs/core/src/lib.rs:39-44]`, `[codex-rs/core/src/compact_remote_v2.rs:117-188]()`

---

