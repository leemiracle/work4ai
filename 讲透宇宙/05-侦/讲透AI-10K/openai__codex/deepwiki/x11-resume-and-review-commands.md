<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex · extra page Resume and Review Commands · fetched 2026-11-19 -->

# Resume and Review Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server/src/bespoke_event_handling.rs](codex-rs/app-server/src/bespoke_event_handling.rs)
- [codex-rs/app-server/tests/suite/v2/client_metadata.rs](codex-rs/app-server/tests/suite/v2/client_metadata.rs)
- [codex-rs/core/src/codex_delegate.rs](codex-rs/core/src/codex_delegate.rs)
- [codex-rs/core/src/codex_delegate_tests.rs](codex-rs/core/src/codex_delegate_tests.rs)
- [codex-rs/core/src/codex_thread.rs](codex-rs/core/src/codex_thread.rs)
- [codex-rs/core/src/compact.rs](codex-rs/core/src/compact.rs)
- [codex-rs/core/src/compact_remote_v2.rs](codex-rs/core/src/compact_remote_v2.rs)
- [codex-rs/core/src/compact_remote_v2_attempt.rs](codex-rs/core/src/compact_remote_v2_attempt.rs)
- [codex-rs/core/src/compact_tests.rs](codex-rs/core/src/compact_tests.rs)
- [codex-rs/core/src/lib.rs](codex-rs/core/src/lib.rs)
- [codex-rs/core/src/responses_metadata.rs](codex-rs/core/src/responses_metadata.rs)
- [codex-rs/core/src/session/handlers.rs](codex-rs/core/src/session/handlers.rs)
- [codex-rs/core/src/session/mod.rs](codex-rs/core/src/session/mod.rs)
- [codex-rs/core/src/session/review.rs](codex-rs/core/src/session/review.rs)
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
- [codex-rs/core/src/turn_metadata.rs](codex-rs/core/src/turn_metadata.rs)
- [codex-rs/core/src/turn_metadata_tests.rs](codex-rs/core/src/turn_metadata_tests.rs)
- [codex-rs/core/tests/suite/compact.rs](codex-rs/core/tests/suite/compact.rs)
- [codex-rs/core/tests/suite/review.rs](codex-rs/core/tests/suite/review.rs)
- [codex-rs/protocol/src/protocol.rs](codex-rs/protocol/src/protocol.rs)
- [codex-rs/tools/src/tool_config.rs](codex-rs/tools/src/tool_config.rs)
- [codex-rs/tools/src/tool_config_tests.rs](codex-rs/tools/src/tool_config_tests.rs)

</details>



This page documents the technical implementation of session resumption in execution mode and the review command’s sub-agent delegation. These commands allow Codex to maintain conversational continuity across sessions and perform in-depth code reviews through dedicated sub-agents, supporting modularity and extensibility within the system.

---

## Overview

Codex's execution mode and multitool command-line interface offer enhanced workflows via two pivotal commands:

-   **Resume Command:** Restores a previously persisted session by replaying its stored historical events to reconstruct conversation state and continues interaction from where it left off [codex-rs/exec/tests/suite/resume.rs:21-64]().
-   **Review Command:** Spawns a sub-agent dedicated to performing code reviews which execute asynchronously and integrate results back into the main conversation [codex-rs/core/src/session/review.rs:4-169]().

These features build on the core session state management, thread lifecycle, and event infrastructure to provide seamless user experiences in both headless and interactive modes.

Sources: `codex-rs/exec/src/cli.rs [10-86]()`

---

## Resume Command Implementation

### CLI Interface and Argument Parsing

The resume command is defined as a subcommand in the multitool CLI interface allowing users to specify either a session ID or use flags like `--last` to pick the most recent session automatically. This subcommand hooks into the session management logic to identify and restore the intended conversation context.

The CLI command and its options are implemented in the exec CLI definitions, specifically the `Resume` variant in the CLI subcommands enumeration:

-   `Command::Resume(ResumeArgs)` represents the resume operation interface [codex-rs/exec/src/cli.rs:173-175]().

Sources: `codex-rs/exec/src/cli.rs [173-175]()`

### Session Resolution and Restoration Flow

The session resumption process is orchestrated through these key steps:

1.  **Session Identification:**
    The CLI or exec mode resolves the target session either by a provided UUID or by scanning the sessions directory for the most recent or matching session file using utility functions such as scanning rollout event files [codex-rs/exec/tests/suite/resume.rs:21-64]().

2.  **Initialization and Restoration:**
    Once identified, the session thread ID is used to create a request to the server or local exec environment to resume the thread. This involves initializing the session state and replaying the historical event stream from persisted rollout files or thread store storage [codex-rs/exec/tests/suite/resume.rs:65-120]().

3.  **Event Playback:**
    Historical events are replayed sequentially, rebuilding conversation state in memory and passing the reconstructed event stream through processors to restore UI or CLI output states [codex-rs/exec/tests/suite/resume.rs:121-196]().

4.  **Prompt Injection and Continuation:**
    Optionally, a prompt provided after resumption is injected as a new input, allowing the resumed session to continue interactively or non-interactively [codex-rs/exec/src/cli.rs:10-86]().

This flow primarily leverages the `EventProcessorWithHumanOutput` (or JSON output variants) to process streamed events and integrate them back into the session context.

Sources: `codex-rs/exec/tests/suite/resume.rs [21-196]()`

### Resume Data Flow Diagram

This diagram illustrates how resume commands propagate from the CLI through code entities into event replay and terminal rendering, bridging natural language concepts to concrete code symbols.

```mermaid
graph TD
    subgraph "CLI Layer"
        CliResume["MultitoolCli(ResumeArgs)"]
        ExecCli["Exec CLI"]
        EventProcessor["EventProcessorWithHumanOutput"]
    end
    subgraph "Core Layer"
        AppServerResume["AppServer Resume Handler"]
        HistoryRollout["Rollout & Thread Store"]
    end
    subgraph "Terminal Output"
        Terminal["Stdout / Terminal"]
    end

    CliResume -->|"dispatches"| ExecCli
    ExecCli -->|"resume thread by ID"| AppServerResume
    AppServerResume -->|"replay stored history"| HistoryRollout
    HistoryRollout -->|"stream events"| EventProcessor
    EventProcessor -->|"render state"| Terminal
```

Sources:
`codex-rs/exec/src/cli.rs [10-86]()`,
`codex-rs/exec/tests/suite/resume.rs [21-196]()`

---

## Review Command Architecture

### Sub-Agent Delegation and Execution

The review command initiates an isolated code review thread acting as a sub-agent. This dedicated reviewer session allows Codex to perform structured review tasks asynchronously, leveraging separate runtime contexts to maintain modularity and separation from the main conversation flow.

Key components and flow details:

-   The CLI `Review` command triggers sub-agent review spawning using core review APIs [codex-rs/exec/src/cli.rs:181]().

-   Internally, the review thread is spawned using `spawn_review_thread` in the session module, which constructs a turn context and prepares configurations tailored for code review models and features [codex-rs/core/src/session/review.rs:4-169]().

-   A per-turn client configuration is prepared with the review model, service tier, and feature flags adjusted specifically for review purposes [codex-rs/core/src/session/review.rs:40-95]().

-   The sub-agent runs the review conversation as an isolated Codex thread, passing special instructions and input prompts [codex-rs/core/src/session/review.rs:96-169]().

Sources:
`codex-rs/exec/src/cli.rs [181]()`,
`codex-rs/core/src/session/review.rs [4-169]()`

### Review Lifecycle and Event Processing

The review task lifecycle and event handling involve:

1.  **Starting Review Conversation:**
    Implements the sub-agent as a separate Codex thread with restricted features and custom base instructions as a review rubric. The review thread runs asynchronously and returns an event receiver stream [codex-rs/core/src/session/review.rs:100-140]().

2.  **Processing Review Events:**
    The primary session consumes streamed events from the sub-agent to update its state and forward structured review outputs downstream. It handles intermediate item lifecycle events, suppresses redundant completions, and finesses the review output contract [codex-rs/core/tests/suite/review.rs:108-173]().

3.  **Structured Review Output:**
    Outputs structured review findings as typed events (`ReviewOutputEvent`) parsed from the sub-agent's final message for downstream consumers or UI [codex-rs/core/tests/suite/review.rs:69-85]().

4.  **Exit and Cleanup:**
    Upon review completion or cancellation, the session exits review mode cleanly, emitting appropriate state change events [codex-rs/core/tests/suite/review.rs:140-173]().

Sources:
`codex-rs/core/tests/suite/review.rs [69-85]()`,
`codex-rs/core/tests/suite/review.rs [108-173]()`

### Review Sub-Agent Delegation Flow Diagram

This diagram captures the relationship and code entity flow between the primary session managing the review command and the spawned sub-agent thread running the review asynchronously.

```mermaid
graph TB
    subgraph "Primary Session"
        Session["Session"]
    end

    subgraph "Sub-Agent Execution"
        SpawnReviewThread["spawn_review_thread()"]
        RunReviewThread["CodexThread::run_one_shot()"]
        EventChannel["async_channel::Receiver<Event>"]
        EventProcessor["process_review_events()"]
    end

    Session -->|"Op::Review"| SpawnReviewThread
    SpawnReviewThread -->|"spawn isolated thread"| RunReviewThread
    RunReviewThread -->|"streams events"| EventChannel
    EventChannel --> EventProcessor
    EventProcessor -->|"feed events into"| Session
```

Sources: `codex-rs/core/src/session/review.rs [4-169]()`, `codex-rs/core/tests/suite/review.rs [108-173]()`

---

## Code Entity Mapping for Resume and Review

### Execution and CLI Entities

| Code Entity                     | Purpose                                     | Location                         |
| :------------------------------ | :------------------------------------------ | :------------------------------- |
| `Cli`                           | Entry point for CLI subcommands (resume, review) | `codex-rs/exec/src/cli.rs [10-86]()` |
| `Command::Resume`               | Resume command CLI variant                  | `codex-rs/exec/src/cli.rs [173-175]()` |
| `EventProcessorWithHumanOutput` | Processes event streams in exec mode        | `codex-rs/exec/src/lib.rs [1-158]()` |

Sources: `codex-rs/exec/src/cli.rs [10-86]()`, `codex-rs/exec/src/cli.rs [173-175]()`

### Review and Guardian Subsystem Entities

| Code Entity                     | Role                                        | Location                                |
| :------------------------------ | :------------------------------------------ | :-------------------------------------- |
| `TurnMetadataState`             | Captures execution settings for a turn      | `codex-rs/core/src/turn_metadata.rs [158-176]()` |
| `spawn_review_thread()`         | Constructs turn context and spawns review thread | `codex-rs/core/src/session/review.rs [4-169]()` |
| `is_targeted_continuation()`    | Checks if a value indicates a review target | `codex-rs/core/src/turn_metadata.rs [53-55]()` |
| `ReviewRequest`                 | Defines the request for a code review       | `codex-rs/core/tests/suite/review.rs [98-101]()` |
| `ReviewOutputEvent`             | Structured output of a code review          | `codex-rs/core/tests/suite/review.rs [69-85]()` |

Sources:
`codex-rs/core/src/turn_metadata.rs [53-55]`,
`codex-rs/core/src/turn_metadata.rs [158-176]()`,
`codex-rs/core/src/session/review.rs [4-169]()`,
`codex-rs/core/tests/suite/review.rs [69-85]()`,
`codex-rs/core/tests/suite/review.rs [98-101]()`

### Code Entity Mapping Diagram: Review Subsystem

This diagram places core review code entities in context with execution commands.

```mermaid
graph LR
    subgraph "codex_exec"
        Cli["Cli"]
        CommandReview["Command::Review"]
    end

    subgraph "codex_core::session"
        SpawnReviewThread["spawn_review_thread()"]
        TurnMetadataState["TurnMetadataState"]
    end

    subgraph "codex_core::protocol"
        ReviewRequest["ReviewRequest"]
        ReviewOutputEvent["ReviewOutputEvent"]
    end

    Cli --> CommandReview
    CommandReview -->|"initiates"| SpawnReviewThread
    SpawnReviewThread -->|"uses"| TurnMetadataState
    SpawnReviewThread -->|"generates"| ReviewRequest
    SpawnReviewThread -->|"receives"| ReviewOutputEvent
```

Sources:
`codex-rs/exec/src/cli.rs [10-86]()`,
`codex-rs/exec/src/cli.rs [181]()`,
`codex-rs/core/src/session/review.rs [4-169]()`,
`codex-rs/core/src/turn_metadata.rs [158-176]()`,
`codex-rs/core/tests/suite/review.rs [98-101]()`,
`codex-rs/core/tests/suite/review.rs [69-85]()`

---

# Summary

-   The **Resume command** enables users to restore past conversations in exec mode by replaying historical events stored in rollout files or thread stores. This preserves session continuity and supports workflows that rely on incremental session progress.

-   The **Review command** implements sub-agent delegation to run isolated, feature-constrained code review threads asynchronously. This architecture enhances modularity and allows for detailed reviews without blocking or interfering with primary conversation threads.

Both commands integrate tightly with Codex's core session management, thread lifecycle control, and event streaming infrastructure to deliver reliable and extensible user experiences in command-line and headless interfaces.

---

# References

-   CLI Subcommands and Exec CLI: `codex-rs/exec/src/cli.rs [10-86]()`, `codex-rs/exec/src/cli.rs [173-175]()`
-   Exec Mode Event Processing and Resume: `codex-rs/exec/tests/suite/resume.rs [21-196]()`
-   Session Review Subsystem and Task: `codex-rs/core/src/session/review.rs [4-169]()`, `codex-rs/core/tests/suite/review.rs [69-85]()`
-   Turn Metadata State: `codex-rs/core/src/turn_metadata.rs [158-176]()`
-   Review Tests: `codex-rs/core/tests/suite/review.rs [1-173]()`

---

