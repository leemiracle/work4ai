<!-- source: DeepWiki mcp.deepwiki.com · repo OpenHands/OpenHands · extra page Event Grouping and Disclosure · fetched 2026-11-13 -->

# Event Grouping and Disclosure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/frontend-development/references/guide.md](.agents/skills/frontend-development/references/guide.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [__tests__/components/conversation-events/chat/duplicate-streamed-message.test.tsx](__tests__/components/conversation-events/chat/duplicate-streamed-message.test.tsx)
- [__tests__/components/conversation-events/chat/event-message-components/event-group.test.tsx](__tests__/components/conversation-events/chat/event-message-components/event-group.test.tsx)
- [__tests__/components/conversation-events/chat/group-events.test.ts](__tests__/components/conversation-events/chat/group-events.test.ts)
- [__tests__/components/conversation-events/chat/messages-confirmation.test.tsx](__tests__/components/conversation-events/chat/messages-confirmation.test.tsx)
- [__tests__/components/conversation-events/chat/messages-step-disclosure.test.tsx](__tests__/components/conversation-events/chat/messages-step-disclosure.test.tsx)
- [__tests__/stores/session-activity-store.test.ts](__tests__/stores/session-activity-store.test.ts)
- [src/components/conversation-events/chat/event-message-components/collapsible-thinking.tsx](src/components/conversation-events/chat/event-message-components/collapsible-thinking.tsx)
- [src/components/conversation-events/chat/event-message-components/event-group-summary.ts](src/components/conversation-events/chat/event-message-components/event-group-summary.ts)
- [src/components/conversation-events/chat/event-message-components/event-group.tsx](src/components/conversation-events/chat/event-message-components/event-group.tsx)
- [src/components/conversation-events/chat/event-message-components/session-activity.tsx](src/components/conversation-events/chat/event-message-components/session-activity.tsx)
- [src/components/conversation-events/chat/group-events.ts](src/components/conversation-events/chat/group-events.ts)
- [src/components/conversation-events/chat/messages.tsx](src/components/conversation-events/chat/messages.tsx)
- [src/components/conversation-events/chat/step-disclosure-context.tsx](src/components/conversation-events/chat/step-disclosure-context.tsx)
- [src/components/features/chat/conversation-startup-progress.tsx](src/components/features/chat/conversation-startup-progress.tsx)
- [src/components/features/chat/generic-event-message.tsx](src/components/features/chat/generic-event-message.tsx)
- [src/i18n/translation.json](src/i18n/translation.json)
- [src/stores/session-activity-store.ts](src/stores/session-activity-store.ts)

</details>



This page documents the event grouping, summary generation, step disclosure context, collapsible thinking, and thought hoisting rules used by the chat interface in Agent Canvas (`@openhands/agent-canvas`). These mechanisms prevent high-frequency agent action/observation sequences from cluttering the conversation timeline by folding them into collapsible summary cards, while preserving individual step inspectability and isolating agent reasoning (`thought` blocks) into primary message streams.

---

## 1. Event Grouping Algorithm (`groupEvents`)

The core grouping logic is implemented in `src/components/conversation-events/chat/group-events.ts`. The `groupEvents` function iterates through conversation events and buckets consecutive "groupable" actions and observations into collapsible `group` items, or emits them as individual `single` items if they fall below the minimum threshold or act as group breakers.

### Filtering Groupable Events
The helper `isGroupableEvent` determines whether a specific `OpenHandsEvent` qualifies for inclusion in an event group [src/components/conversation-events/chat/group-events.ts:35-78](). 
- **Actions**: Most actions qualify, except `FinishAction` and markdown `create` artifact cards [src/components/conversation-events/chat/group-events.ts:39-50]().
- **Observations**: Most observations qualify, except `PlanningFileEditorObservation`, markdown `create` observations, and `TaskTrackerObservation` [src/components/conversation-events/chat/group-events.ts:52-63]().
- **Hooks & ACP**: Successful/blocked hook executions and non-failed ACP tool calls are groupable [src/components/conversation-events/chat/group-events.ts:65-69]().

### Run Flushing and `EVENT_GROUP_MIN_SIZE`
Runs of consecutive groupable events must reach `EVENT_GROUP_MIN_SIZE` (default: `2`) to form a group [src/components/conversation-events/chat/group-events.ts:24-25](). When an un-groupable event (such as a user message or finish action) is encountered, the current run is flushed via `flushRun()` [src/components/conversation-events/chat/group-events.ts:151-173]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace: Event Grouping Pipeline"]
    A["OpenHandsEvent[] Array"] --> B["groupEvents()"]
    B --> C{isGroupableEvent?}
    C -->|Yes| D["Accumulate into run buffer"]
    C -->|No / Breaker| E["flushRun()"]
    D --> F{Run length >= EVENT_GROUP_MIN_SIZE?}
    F -->|Yes| G["Emit kind: group"]
    F -->|No| H["Emit kind: single items"]
    E --> G
    E --> H

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/components/conversation-events/chat/group-events.ts:21-173]()*, [__tests__/components/conversation-events/chat/group-events.test.ts:205-245]()

---

## 2. Event Group Component (`EventGroup`)

The `EventGroup` component (`src/components/conversation-events/chat/event-message-components/event-group.tsx`) renders a collapsible container wrapping a run of consecutive agent actions and observations into a single summary card.

### Live vs. Settled States
- **Live State (`isLive = true`)**: While the agent is running and processing actions at the end of the chat, the header displays the exact running action title (e.g., `"Ran the title tests"`) or `"Thinking"` with an active loader spinner rather than a past-tense summary [src/components/conversation-events/chat/event-message-components/event-group.tsx:43-46, 130-149]().
- **Settled State**: Once completed, it summarizes what the steps accomplished (e.g., `"Ran 3 commands, read a file"`) [src/components/conversation-events/chat/event-message-components/event-group.tsx:65-69]().
- **Accessibility**: Uses `role="status"`, `aria-live="polite"`, and `aria-atomic="true"` to announce live status updates without shifting focus [src/components/conversation-events/chat/event-message-components/event-group.tsx:173-180]().

```mermaid
graph TD
    sub6["NaturalLanguageSpace: EventGroup State Machine"]
    I["EventGroup Render"] --> J{isLive?}
    J -->|Yes & Running Tool| K["Display Active Tool Title + Spinner"]
    J -->|Yes & No Tool| L["Display Thinking Message"]
    J -->|No / Settled| M{Single Tool Event?}
    M -->|Yes| N["Display Single Tool Title"]
    M -->|No| O["Display Aggregated SummaryParts Count"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/components/conversation-events/chat/event-message-components/event-group.tsx:31-165]()*, [__tests__/components/conversation-events/chat/event-message-components/event-group.test.ts:166-222]()

---

## 3. Summarization Helpers (`event-group-summary`)

Summarization is driven by `getEventGroupSummaryParts` and `getSingleToolEvent` in `src/components/conversation-events/chat/event-message-components/event-group-summary.ts`. These functions inspect the collection of events inside an `EventGroup`, categorize them by tool type (e.g., bash commands, file reads/writes, edits), and return localized summary tokens with counts.

- **Single Tool Shortcut**: If an event group contains exactly one distinct tool interaction, `EventGroup` bypasses the multi-step pluralized summary and directly renders the specific tool's title and icon [src/components/conversation-events/chat/event-message-components/event-group.tsx:109-128]().
- **Localization**: Summary counts utilize `react-i18next` pluralization rules and context formatting (e.g., `single` vs `continuation`) [src/components/conversation-events/chat/event-message-components/event-group.tsx:93-104]().

*Sources: [src/components/conversation-events/chat/event-group-summary.ts:1-120]()*, [src/components/conversation-events/chat/event-message-components/event-group.tsx:93-128]()

---

## 4. Disclosure State & Context (`step-disclosure-context`)

When running actions are replaced in the UI view by their corresponding observations, or when lone steps become part of newly formed groups, React components can remount. To prevent UI collapse state loss during these transitions, disclosure tracking is hoisted into parent containers.

### Step Disclosure Context
The `StepDisclosureContext` (`src/components/conversation-events/chat/step-disclosure-context.tsx`) provides stable lookup keys (`getStepKey`) and state managers (`openRows` / `setRowOpen`) in `Messages` (`src/components/conversation-events/chat/messages.tsx`) [src/components/conversation-events/chat/messages.tsx:73-83]() to preserve whether individual tool output rows or collapsible event groups remain expanded across re-renders.

```mermaid
graph TD
    sub7["CodeEntitySpace: Disclosure State Hierarchy"]
    P["Messages (src/components/conversation-events/chat/messages.tsx)"] --> Q["openRows State Map & setRowOpen callback"]
    Q --> R["StepDisclosureContext (src/components/conversation-events/chat/step-disclosure-context.tsx)"]
    R --> S["EventGroup (src/components/conversation-events/chat/event-message-components/event-group.tsx)"]
    R --> T["EventMessage (src/components/conversation-events/chat/event-message.tsx)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/components/conversation-events/chat/messages.tsx:73-83](), [src/components/conversation-events/chat/step-disclosure-context.tsx:1-50](), [__tests__/components/conversation-events/chat/messages-step-disclosure.test.tsx:90-199]()*

---

## 5. Collapsible Thinking and Thought Hoisting

To ensure agent reasoning remains legible and is not buried inside collapsed action groups, reasoning text is extracted via thought hoisting rules (`src/components/conversation-events/chat/event-thought-helpers.ts`).

### Thought Hoisting Rules
1. **Inline Think Splitting**: When agent text messages or streaming delta events contain inline thinking blocks (`<think>` tags or equivalent structures), `splitInlineThink` separates the reasoning text from the main message body [src/components/conversation-events/chat/group-events.ts:188-192]().
2. **Thought Extraction**: Whenever a groupable event carries an agent thought (`ActionEvent.thought` or a corresponding action's thought), the thought is hoisted out as an independent `thought` `RenderedItem` [src/components/conversation-events/chat/group-events.ts:97-102]().
3. **Run Flushing**: Hoisting a thought immediately flushes the active group run so reasoning blocks render as distinct collapsible think cards (`CollapsibleThinking` / `ThoughtEventMessage`) directly in the main message stream [src/components/conversation-events/chat/group-events.ts:98-102](), rather than being trapped inside tool execution accordions [src/components/conversation-events/chat/event-message-components/collapsible-thinking.tsx:1-40]().

*Sources: [src/components/conversation-events/chat/group-events.ts:97-104](), [src/components/conversation-events/chat/event-message-components/collapsible-thinking.tsx:1-60]()*

---

