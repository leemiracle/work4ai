<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/minimax-code · extra page Chat Controller and Transcript Projection · fetched 2026-12-14 -->

# Chat Controller and Transcript Projection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.cjs](.eslintrc.cjs)
- [packages/tui/src/application/assistant-content.ts](packages/tui/src/application/assistant-content.ts)
- [packages/tui/src/observability/incident-reporter.ts](packages/tui/src/observability/incident-reporter.ts)
- [packages/tui/src/tui/commands/plugin-autocomplete.ts](packages/tui/src/tui/commands/plugin-autocomplete.ts)
- [packages/tui/src/tui/controller/chat-controller-types.ts](packages/tui/src/tui/controller/chat-controller-types.ts)
- [packages/tui/src/tui/controller/chat-controller.ts](packages/tui/src/tui/controller/chat-controller.ts)
- [packages/tui/src/tui/controller/interaction/input-flow.ts](packages/tui/src/tui/controller/interaction/input-flow.ts)
- [packages/tui/src/tui/controller/projection/turn-projection.ts](packages/tui/src/tui/controller/projection/turn-projection.ts)
- [packages/tui/src/tui/controller/projection/visible-presentation.ts](packages/tui/src/tui/controller/projection/visible-presentation.ts)
- [packages/tui/src/tui/controller/run/abort-live-turn.ts](packages/tui/src/tui/controller/run/abort-live-turn.ts)
- [packages/tui/src/tui/controller/run/turn-start-ledger.ts](packages/tui/src/tui/controller/run/turn-start-ledger.ts)
- [packages/tui/src/tui/controller/run/turn-submission-retainer.ts](packages/tui/src/tui/controller/run/turn-submission-retainer.ts)
- [packages/tui/src/tui/controller/runtime/runtime-event-flow.ts](packages/tui/src/tui/controller/runtime/runtime-event-flow.ts)
- [packages/tui/src/tui/features/composer/draft-lifecycle.ts](packages/tui/src/tui/features/composer/draft-lifecycle.ts)
- [packages/tui/src/tui/transcript/store.ts](packages/tui/src/tui/transcript/store.ts)
- [packages/tui/test/unit/incident-reporter-privacy.test.ts](packages/tui/test/unit/incident-reporter-privacy.test.ts)
- [packages/tui/test/unit/tui-chat-controller.test.ts](packages/tui/test/unit/tui-chat-controller.test.ts)
- [packages/tui/test/unit/tui-image-preview.test.ts](packages/tui/test/unit/tui-image-preview.test.ts)
- [packages/tui/test/unit/tui-plugin-mentions.test.ts](packages/tui/test/unit/tui-plugin-mentions.test.ts)
- [packages/tui/test/unit/tui-shell-block.test.ts](packages/tui/test/unit/tui-shell-block.test.ts)
- [packages/tui/test/unit/tui/controller/interaction/input-flow.test.ts](packages/tui/test/unit/tui/controller/interaction/input-flow.test.ts)
- [packages/tui/test/unit/tui/controller/projection/visible-presentation.test.ts](packages/tui/test/unit/tui/controller/projection/visible-presentation.test.ts)
- [packages/tui/test/unit/tui/controller/runtime/runtime-event-flow-stale-run.test.ts](packages/tui/test/unit/tui/controller/runtime/runtime-event-flow-stale-run.test.ts)

</details>



## Purpose and Scope

This page documents the internal architecture of the TUI chat controller (`TuiChatController`), the transcript store (`TranscriptStore`), stream projection mechanics (`TuiTurnProjection`), draft recovery flows, and the visible presentation layer (`resolveTuiVisiblePresentation`) within the `@mavis/tui` package (`packages/tui`). These components coordinate user interactions, drive the application state machine, project raw LLM stream events into structured UI transcript cells, measure output token throughput, and maintain visual consistency across session switches and reconnections.

Sources: [`packages/tui/src/tui/controller/chat-controller.ts:60-136`]()

---

## 1. TuiChatController State Machine and Lifecycle

The `TuiChatController` class acts as the central state machine and coordinator for the interactive TUI chat session. It maintains the authoritative chat snapshot (`TuiChatSnapshot`), tracking session catalog metadata, active turn states, error conditions, account statuses, and session token usage metrics.

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    sub5 -->| "User Submits Prompt" | sub6
    sub6 -->|"TuiChatController.submit()"| A["TuiChatController"]
    A -->|"Coordinates Run"| B["TuiRunCoordinator"]
    B -->|"Executes Turn"| C["executeTuiInteractiveTurn"]
    C -->|"Streams Events"| D["TuiTurnProjection"]
    D -->|"Updates Cells"| E["TranscriptStore"]
```
*Figure 1: High-level mapping of chat submission to code execution entities.*

Sources: [`packages/tui/src/tui/controller/chat-controller.ts:60-147`]()

The controller's lifecycle phases transition from initialization (`starting`), through active idle or running states, to error states or cancellation. Key operations include:
- **Initialization**: `initialize()` loads session catalogs from the runtime and sets up metrics collection [packages/tui/src/tui/controller/chat-controller.ts:148-158]().
- **Turn Submission**: `submit()` validates input, handles optimistic user message commits, and initiates streaming execution via `executeTuiInteractiveTurn` [packages/tui/src/tui/controller/chat-controller.ts:4-5]().
- **Turn Aborting**: `abortChatTurn` or `abortTuiChatTurn` handles cancellation requests and cleans up active execution context [packages/tui/src/tui/controller/chat-controller.ts:46-46]().

Sources: [`packages/tui/src/tui/controller/chat-controller.ts:60-136`]()

---

## 2. Transcript Store and Turn Projection

Raw event streams from the runtime are ingested by `TuiTurnProjection` and rendered into individual cells stored within `TranscriptStore`.

```mermaid
graph TD
    sub1["NaturalLanguageSpace"]
    sub2["CodeEntitySpace"]
    sub1 -->| "Raw LLM Stream Event" | sub2
    sub2 -->|"Event Ingestion"| TP["TuiTurnProjection.applyStreamEvent()"]
    TP -->|"Upserts / Merges"| TS["TranscriptStore"]
    TP -->|"Extracts Output Speed"| OR["TuiTurnOutputRate"]
    TP -->|"Notifies UI Changes"| UI["onChange()"]
```
*Figure 2: Data flow from raw stream events to transcript storage and projection.*

Sources: [`packages/tui/src/tui/controller/projection/turn-projection.ts:150-186`]() [`packages/tui/src/tui/controller/chat-controller.ts:74-76`]()

### TranscriptStore Implementation

`TranscriptStore` manages an ordered collection of `TranscriptCell` objects (`orderedIds`, `cells`, `indexById`). It supports O(1) lookups by ID, efficient appending, cell reordering (`moveBefore`, `moveToEnd`), and text delta queueing/flushing (`queueTextDelta`, `flushTextDeltas`) to optimize high-frequency streaming updates without excessive re-renders [packages/tui/src/tui/transcript/store.ts:18-192]().

Sources: [`packages/tui/src/tui/transcript/store.ts:18-192`]()

### Turn Projection Mechanics

`TuiTurnProjection` handles the semantic mapping of runtime events into transcript updates:
- **History Hydration**: `hydrateHistory()` rebuilds the transcript state from persistent message logs [packages/tui/src/tui/controller/projection/turn-projection.ts:52-61]().
- **Optimistic User Commits**: `projectOptimisticUserMessage()` immediately displays user input before runtime confirmation [packages/tui/src/tui/controller/projection/turn-projection.ts:104-122]().
- **Stream Event Dispatch**: `applyStreamEvent()` routes incoming deltas, messages, tool executions, and system notices to specialized sub-projectors (`TuiToolProjection`, `TuiTodoProjection`, `TuiUserProjection`, `TuiLiveTurnProjection`) [packages/tui/src/tui/controller/projection/turn-projection.ts:150-186]().

Sources: [`packages/tui/src/tui/controller/projection/turn-projection.ts:28-61`]() [`packages/tui/src/tui/transcript/store.ts:18-192`]()

---

## 3. Draft Recovery and Lifecycle

Draft recovery ensures that user input entered into the composer is preserved across component unmounts, terminal resizes, or unexpected process interruptions. The draft lifecycle manager hooks into editor state changes, persisting intermediate content buffers and attachments to local storage or session state, allowing seamless restoration when the user returns to a conversation or restarts the CLI interface.

Sources: [`packages/tui/src/tui/features/composer/draft-lifecycle.ts`]()

---

## 4. Visible Presentation and UI Mapping

The visible presentation layer aggregates chat controller state, connection phases, transcript activity, and user configurations into a unified render model via `resolveTuiVisiblePresentation`.

```mermaid
graph TD
    A["TuiChatSnapshot"] --> B["resolveTuiVisiblePresentation"]
    C["TranscriptActivitySource"] --> B
    D["TuiKeybindingRegistry"] --> B
    B --> E["TuiVisiblePresentation"]
    E --> F["activity: TuiActivityLineState"]
    E --> G["composer: TuiComposerState"]
    E --> H["shell: TuiShellState"]
```
*Figure 3: Derivation of UI presentation state from controller snapshots and runtime environment.*

Sources: [`packages/tui/src/tui/controller/projection/visible-presentation.ts:71-104`]()

### Key Presentation Rules
- **Activity Line Resolution**: Determines whether the UI is idle, running a turn, reconnecting, compacting, or displaying an error state [packages/tui/src/tui/controller/projection/visible-presentation.ts:116-149]().
- **Composer Mode Coordination**: Adjusts composer states based on active background tasks, permission prompts, questionnaires, or draft attachments [packages/tui/src/tui/controller/projection/visible-presentation.ts:71-104]().
- **Shell Status**: Aggregates workspace paths, version strings, context window token limits, and session cache metrics into the bottom shell bar [packages/tui/src/tui/controller/projection/visible-presentation.ts:96-103]().

Sources: [`packages/tui/src/tui/controller/projection/visible-presentation.ts:71-104`]()

---

## 5. Turn Output Rate Calculation

`TuiTurnOutputRate` measures generation throughput in tokens per second during assistant turns, adhering to DeepSeek/MiniMax runtime metrics conventions.

```mermaid
graph TD
    A["TuiStreamEvent"] --> B["TuiTurnOutputRate.apply()"]
    B -->| "Check Assistant Role & Usage" | C{"Valid Token & Decode Metrics?"}
    C -->| "Yes" | D{"Buffered Burst Detected?"}
    C -->| "No" | E["Retain Previous Rate"]
    D -->| "Yes" | E
    D -->| "No" | F["Aggregate Samples & Compute Tokens/Sec"]
    F --> G["Return Current Output Rate"]
```
*Figure 4: Algorithmic flow for token generation throughput calculation.*

Sources: [`packages/tui/src/tui/controller/chat-controller.ts:76-76`]()

### Throughput Safeguards
- **Decode Duration Filtering**: Excludes wall-clock tool execution time by dividing authoritative output token counts strictly by model decode duration (`decodeDurationMs`).
- **Buffered Burst Rejection**: Detects and drops anomalous upstream batched chunks (`bufferedBurst`) where token arrival rates exceed realistic decoding thresholds within micro-windows, preventing inflated metric spikes.

Sources: [`packages/tui/src/tui/controller/chat-controller.ts:76-76`]()

---

