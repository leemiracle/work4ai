<!-- source: DeepWiki mcp.deepwiki.com · repo esengine/DeepSeek-Reasonix · extra page Session State & Transcript Rendering · fetched 2026-11-13 -->

# Session State & Transcript Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/i18n/en_trajectory.ts](desktop/frontend-next/src/i18n/en_trajectory.ts)
- [desktop/frontend-next/src/port/session.ts](desktop/frontend-next/src/port/session.ts)
- [desktop/frontend-next/src/port/wire.ts](desktop/frontend-next/src/port/wire.ts)
- [desktop/frontend-next/src/state/idle_prompt.test.ts](desktop/frontend-next/src/state/idle_prompt.test.ts)
- [desktop/frontend-next/src/state/prompts.ts](desktop/frontend-next/src/state/prompts.ts)
- [desktop/frontend-next/src/state/queued.ts](desktop/frontend-next/src/state/queued.ts)
- [desktop/frontend-next/src/state/session.test.ts](desktop/frontend-next/src/state/session.test.ts)
- [desktop/frontend-next/src/state/session.ts](desktop/frontend-next/src/state/session.ts)
- [desktop/frontend-next/src/state/session_types.ts](desktop/frontend-next/src/state/session_types.ts)
- [desktop/frontend-next/src/styles/decorative-tokens.test.ts](desktop/frontend-next/src/styles/decorative-tokens.test.ts)
- [desktop/frontend-next/src/styles/runanalysis.test.ts](desktop/frontend-next/src/styles/runanalysis.test.ts)
- [desktop/frontend-next/src/ui/Markdown.plugins.test.tsx](desktop/frontend-next/src/ui/Markdown.plugins.test.tsx)
- [desktop/frontend-next/src/ui/Markdown.tsx](desktop/frontend-next/src/ui/Markdown.tsx)
- [desktop/frontend-next/src/ui/RunAnalysis.test.tsx](desktop/frontend-next/src/ui/RunAnalysis.test.tsx)
- [desktop/frontend-next/src/ui/RunAnalysis.tsx](desktop/frontend-next/src/ui/RunAnalysis.tsx)
- [desktop/frontend-next/src/ui/StudioIcon.reveal.test.tsx](desktop/frontend-next/src/ui/StudioIcon.reveal.test.tsx)
- [desktop/frontend-next/src/ui/StudioIcon.tsx](desktop/frontend-next/src/ui/StudioIcon.tsx)
- [desktop/frontend-next/src/ui/Transcript.tsx](desktop/frontend-next/src/ui/Transcript.tsx)
- [desktop/frontend-next/src/ui/ViewSwitch.tsx](desktop/frontend-next/src/ui/ViewSwitch.tsx)
- [desktop/frontend-next/src/ui/autolink.ts](desktop/frontend-next/src/ui/autolink.ts)
- [desktop/frontend-next/src/ui/cards/DiffView.test.ts](desktop/frontend-next/src/ui/cards/DiffView.test.ts)
- [desktop/frontend-next/src/ui/cards/DiffView.tsx](desktop/frontend-next/src/ui/cards/DiffView.tsx)
- [desktop/frontend-next/src/ui/cards/SayCard.tsx](desktop/frontend-next/src/ui/cards/SayCard.tsx)
- [desktop/frontend-next/src/ui/cards/ToolCard.tsx](desktop/frontend-next/src/ui/cards/ToolCard.tsx)
- [desktop/frontend-next/src/ui/cards/ToolCards.state.test.tsx](desktop/frontend-next/src/ui/cards/ToolCards.state.test.tsx)
- [desktop/frontend-next/src/ui/cards/ToolOutput.tsx](desktop/frontend-next/src/ui/cards/ToolOutput.tsx)
- [desktop/frontend-next/src/ui/cards/term-nodes.interaction.test.tsx](desktop/frontend-next/src/ui/cards/term-nodes.interaction.test.tsx)
- [desktop/frontend-next/src/ui/conversation-images.test.tsx](desktop/frontend-next/src/ui/conversation-images.test.tsx)
- [desktop/frontend-next/src/ui/filelinks.ts](desktop/frontend-next/src/ui/filelinks.ts)
- [desktop/frontend-next/src/ui/image-preview.interaction.test.tsx](desktop/frontend-next/src/ui/image-preview.interaction.test.tsx)
- [desktop/frontend-next/src/ui/paired-running.interaction.test.tsx](desktop/frontend-next/src/ui/paired-running.interaction.test.tsx)
- [desktop/frontend-next/src/ui/sidebaropen.test.ts](desktop/frontend-next/src/ui/sidebaropen.test.ts)
- [desktop/frontend-next/src/ui/sidebaropen.ts](desktop/frontend-next/src/ui/sidebaropen.ts)
- [desktop/frontend-next/src/ui/useConversationFiles.tsx](desktop/frontend-next/src/ui/useConversationFiles.tsx)
- [desktop/frontend-next/src/ui/view-switch.interaction.test.tsx](desktop/frontend-next/src/ui/view-switch.interaction.test.tsx)
- [desktop/frontend-next/src/ui/workbench-file-request-once.interaction.test.tsx](desktop/frontend-next/src/ui/workbench-file-request-once.interaction.test.tsx)
- [internal/assembly/boot/effect_markdown_only_turn_test.go](internal/assembly/boot/effect_markdown_only_turn_test.go)
- [internal/assembly/boot/effect_supporting_verification_test.go](internal/assembly/boot/effect_supporting_verification_test.go)
- [internal/assembly/boot/effect_unversioned_prose_test.go](internal/assembly/boot/effect_unversioned_prose_test.go)
- [internal/contract/event/event.go](internal/contract/event/event.go)
- [internal/contract/eventwire/wire.go](internal/contract/eventwire/wire.go)
- [internal/frontend/cli/run_flag_surface_test.go](internal/frontend/cli/run_flag_surface_test.go)
- [internal/runtime/agent/agent.go](internal/runtime/agent/agent.go)
- [internal/runtime/agent/agent_config.go](internal/runtime/agent/agent_config.go)
- [internal/runtime/agent/agent_options.go](internal/runtime/agent/agent_options.go)
- [internal/runtime/agent/final_readiness.go](internal/runtime/agent/final_readiness.go)
- [internal/runtime/agent/final_readiness_test.go](internal/runtime/agent/final_readiness_test.go)
- [internal/runtime/agent/run_loop.go](internal/runtime/agent/run_loop.go)
- [internal/runtime/agent/supporting_verification_test.go](internal/runtime/agent/supporting_verification_test.go)
- [internal/runtime/agent/taskstate.go](internal/runtime/agent/taskstate.go)
- [internal/runtime/agent/taskstate_test.go](internal/runtime/agent/taskstate_test.go)
- [internal/runtime/agent/workspace_scan.go](internal/runtime/agent/workspace_scan.go)
- [internal/runtime/agent/workspace_scan_test.go](internal/runtime/agent/workspace_scan_test.go)
- [internal/safety/evidence/obligation.go](internal/safety/evidence/obligation.go)
- [internal/safety/evidence/prose_scope.go](internal/safety/evidence/prose_scope.go)
- [internal/safety/evidence/prose_scope_test.go](internal/safety/evidence/prose_scope_test.go)
- [internal/safety/evidence/supporting_verification_test.go](internal/safety/evidence/supporting_verification_test.go)
- [tools/repolint/wireparity.go](tools/repolint/wireparity.go)

</details>



### Purpose and Scope

This page details the implementation of the session state management and transcript rendering subsystem within the Reasonix Studio frontend (`desktop/frontend-next/src/state/session.ts` [desktop/frontend-next/src/state/session.ts:1-166](), `desktop/frontend-next/src/ui/Transcript.tsx` [desktop/frontend-next/src/ui/Transcript.tsx:1-126]()). This subsystem handles high-frequency streaming events, state reduction, turn sealing, item categorization (`user`, `say`, `tool`, `compaction`, `guardian`, etc.), card components, folding preferences, and viewport scroll stability.

Sources: `desktop/frontend-next/src/state/session.ts` [desktop/frontend-next/src/state/session.ts:1-166](), `desktop/frontend-next/src/ui/Transcript.tsx` [desktop/frontend-next/src/ui/Transcript.tsx:1-126]()

---

## 1. Session State Reducer & Event Kinds

The state machine governing a session is defined in `desktop/frontend-next/src/state/session.ts` [desktop/frontend-next/src/state/session.ts:37-62]() via `initialState` and mutated through the `reduce` function [desktop/frontend-next/src/state/session.ts:162-166](). Streaming chunks (such as text or reasoning) update the active card directly without incrementing the global revision counter, whereas structural events bump `revision` to trigger React reconciliation [desktop/frontend-next/src/state/session.ts:162-166]().

When a turn concludes, `sealTurn` processes pending items, cleans up streaming placeholders that never received arguments (`stillborn`), and appends failure notices or summaries [desktop/frontend-next/src/state/session.ts:84-114](). Certain event kinds designated in `holdsWait` maintain transient connection states without clearing the active wait indicator [desktop/frontend-next/src/state/session.ts:141-156]().

```mermaid
graph TD
    "IncomingEvent" ["Incoming WireEvent (wire.ts)"] -->|Dispatched to Reducer| "Reducer" ["reduce(s: SessionState, ev: SessionEvent) (session.ts)"]
    "Reducer" -->|Checks holdsWait| "StallFilter" ["foldStall & Stall Check"]
    "Reducer" -->|Stream Chunk: text/reasoning| "LiveUpdate" ["Direct Card Update (Revision Unchanged)"]
    "Reducer" -->|Structural Event| "RevisionBump" ["Increment Revision & Reconcile"]
    "Reducer" -->|turn_done| "SealTurn" ["sealTurn() & Stillborn Cleaning (session.ts)"]
```
*Figure 1: Event Flow and Reducer State Transition from wire events to state updates.*

Sources: `desktop/frontend-next/src/state/session.ts` [desktop/frontend-next/src/state/session.ts:37-166](), `desktop/frontend-next/src/port/wire.ts` [desktop/frontend-next/src/port/wire.ts:1-43]()

---

## 2. Wire Event Types & WireEvent DTOs

Data transport between the kernel and the frontend relies on strictly typed Wire Events defined in `desktop/frontend-next/src/port/wire.ts` [desktop/frontend-next/src/port/wire.ts:4-43](). The `Kind` union covers lifecycle markers (`turn_started`, `turn_done`), content payloads (`text`, `reasoning`, `message`), tool executions (`tool_dispatch`, `tool_result`, `tool_progress`), metrics (`usage`), and maintenance operations (`compaction_started`, `compaction_done`).

Structured objects such as `Tool` [desktop/frontend-next/src/port/wire.ts:103-144](), `Usage` [desktop/frontend-next/src/port/wire.ts:188-196](), and `CostQuote` [desktop/frontend-next/src/port/wire.ts:176-186]() mirror the backend DTOs from `internal/contract/eventwire`. Transcript items (`Item`) are modeled as a discriminated union in `desktop/frontend-next/src/state/session_types.ts` [desktop/frontend-next/src/state/session_types.ts:7-52](), encompassing `user`, `say`, `tool`, `reads`, `guardian`, `approval`, `ask`, `compaction`, `remember`, `receipt`, `worked`, `extension`, and `notice`.

Sources: `desktop/frontend-next/src/port/wire.ts` [desktop/frontend-next/src/port/wire.ts:4-196](), `desktop/frontend-next/src/state/session_types.ts` [desktop/frontend-next/src/state/session_types.ts:7-52]()

---

## 3. Transcript Component & Viewport Management

The main container for rendering conversation items is the `Transcript` component (`desktop/frontend-next/src/ui/Transcript.tsx` [desktop/frontend-next/src/ui/Transcript.tsx:88-126]()). It manages stick-to-bottom pinning logic (`pinned`), selection retention (`held`), and layout geometry updates.

Scroll tracking distinguishes between programmatic adjustments and user gestures to prevent active streaming frames from yanking the viewport away when a user scrolls up to inspect history [desktop/frontend-next/src/ui/Transcript.tsx:95-120]().

```mermaid
graph TD
    "TranscriptProps" ["Transcript Props (items, revision, waiting)"] -->|Renders Rows| "TranscriptComponent" ["Transcript (Transcript.tsx)"]
    "TranscriptComponent" -->|Tracks Scroll Offset| "PinManager" ["Pinned State & Gesture Refs"]
    "PinManager" -->|At Bottom| "ScrollFollow" ["Auto-Scroll to Bottom"]
    "PinManager" -->|Scrolled Up| "UserReading" ["Preserve Scroll Position"]
    "TranscriptComponent" -->|Dispatches Actions| "CardHandlers" ["Approval / Rewind / Resend Handlers"]
```
*Figure 2: Transcript Component and Scroll Anchoring Architecture.*

Sources: `desktop/frontend-next/src/ui/Transcript.tsx` [desktop/frontend-next/src/ui/Transcript.tsx:1-126]()

---

## 4. Transcript Card Components

Transcript items are rendered via specialized card components located under `desktop/frontend-next/src/ui/cards/`:

* **`SayCard`**: Renders assistant responses and thought processes (`desktop/frontend-next/src/ui/cards/SayCard.tsx` [desktop/frontend-next/src/ui/cards/SayCard.tsx:93-148]()). It incorporates `LiveThought` for active thinking timers [desktop/frontend-next/src/ui/cards/SayCard.tsx:31-43]() and `LazyMarkdown` for formatted text output [desktop/frontend-next/src/ui/cards/SayCard.tsx:130-136]().
* **`ToolCard`**: Renders tool invocations and results (`desktop/frontend-next/src/ui/cards/ToolCard.tsx` [desktop/frontend-next/src/ui/cards/ToolCard.tsx:59-138]()). It manages settling transitions (`useSettling`) [desktop/frontend-next/src/ui/cards/ToolCard.tsx:39-57](), error states, and output parsing. Specialized parsers in `desktop/frontend-next/src/ui/cards/ToolOutput.tsx` [desktop/frontend-next/src/ui/cards/ToolOutput.tsx:1-85]() handle grep search hits (`parseHits`), directory listings (`parseListing`), and terminal output.
* **`CompactionCard`**: Displays context compaction progress, trigger categories (economic, capacity, manual), coverage metrics, and summary briefs (`desktop/frontend-next/src/ui/cards/CompactionCard.tsx` [desktop/frontend-next/src/ui/cards/CompactionCard.tsx:69-148]()).
* **`UserCard`**: Represents user prompts with support for inline editing, draft resubmission (`onResend`), image attachments (`SavedImage`), and rewind controls (`desktop/frontend-next/src/ui/cards/UserCard.tsx` [desktop/frontend-next/src/ui/cards/UserCard.tsx:21-148]()).

Sources: `desktop/frontend-next/src/ui/cards/SayCard.tsx` [desktop/frontend-next/src/ui/cards/SayCard.tsx:1-148](), `desktop/frontend-next/src/ui/cards/ToolCard.tsx` [desktop/frontend-next/src/ui/cards/ToolCard.tsx:1-138](), `desktop/frontend-next/src/ui/cards/CompactionCard.tsx` [desktop/frontend-next/src/ui/cards/CompactionCard.tsx:1-162](), `desktop/frontend-next/src/ui/cards/UserCard.tsx` [desktop/frontend-next/src/ui/cards/UserCard.tsx:1-148](), `desktop/frontend-next/src/ui/cards/ToolOutput.tsx` [desktop/frontend-next/src/ui/cards/ToolOutput.tsx:1-85]()

---

## 5. Folding, Trajectory & Cost Views

To keep long sessions readable, the UI employs folding hooks (`useStartsOpen`) to collapse verbose thinking blocks, successful read runs, and intermediate tool outputs by default. 

Cost tracking and usage metrics are aggregated into the `Metrics` interface (`desktop/frontend-next/src/state/session_types.ts` [desktop/frontend-next/src/state/session_types.ts:65-103]()). This interface tracks cache hit/miss tokens (`hit`, `miss`), prefix hash changes (`prefixHash`, `prefixChanged`), body changes, estimated pricing confidence (`estimated`), and cost coverage statuses (`coverage`).

Sources: `desktop/frontend-next/src/state/session_types.ts` [desktop/frontend-next/src/state/session_types.ts:65-103](), `desktop/frontend-next/src/ui/cards/ToolCard.tsx` [desktop/frontend-next/src/ui/cards/ToolCard.tsx:1-138]()

---

