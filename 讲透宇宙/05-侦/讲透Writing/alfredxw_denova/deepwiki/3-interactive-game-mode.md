<!-- source: DeepWiki mcp.deepwiki.com · repo alfredxw/denova · page 3 Interactive (Game) Mode · fetched 2026-11-12 -->

# Interactive (Game) Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/api/handlers/handler_interactive.go
- internal/api/routes.go
- internal/app/app.go
- internal/app/chat_app_service.go
- internal/app/interactive_app_service.go
- internal/i18n/i18n.go
- internal/interactive/story.go
- internal/interactive/story_test.go
- internal/interactive/story_types.go
- web/src/components/Chat/InputArea.test.tsx
- web/src/components/Chat/InputArea.tsx
- web/src/components/Chat/MessageList.tsx
- web/src/components/Chat/composer-token-input.tsx
- web/src/features/interactive/api.ts
- web/src/features/interactive/components/BranchTimeline.test.tsx
- web/src/features/interactive/components/BranchTimeline.tsx
- web/src/features/interactive/components/InteractiveLayout.test.tsx
- web/src/features/interactive/components/InteractiveLayout.tsx
- web/src/features/interactive/components/StoryStage.test.tsx
- web/src/features/interactive/components/StoryStage.tsx
- web/src/features/interactive/types.ts
- web/src/i18n/locales/en-US/storyStage.ts
- web/src/i18n/locales/zh-CN/storyStage.ts
- web/src/index.css

</details>



Interactive Mode (or Game Mode) is a specialized environment within Denova designed for turn-based narrative generation, branching storylines, and TRPG-like mechanics. Unlike the Writing Mode (IDE) which focuses on linear manuscript editing, Interactive Mode treats the story as a stateful graph where an AI "Director" manages world rules, actor states, and plot events.

The system is orchestrated by the `InteractiveLayout` component [web/src/features/interactive/components/InteractiveLayout.tsx:53](), which manages the transition between narrative play, timeline management, and director configuration.

## System Overview

The Interactive Mode architecture bridges high-level user intent with a structured backend ledger. It uses a specialized store `useInteractiveStore` [web/src/features/interactive/stores/interactive-store.ts]() to synchronize story summaries, branches, and the current session snapshot.

### Natural Language to Code Mapping

The following diagram illustrates how narrative concepts are mapped to specific code entities within the Interactive subsystem.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Narrative Turn"]
        B["Story Branch"]
        C["Game Rules / TRPG"]
        D["Actor Attributes"]
    end

    subgraph "Code Entity Space"
        A1["TurnEvent"]
        B1["BranchSummary"]
        C1["RuleSystemModule"]
        D1["ActorStateModule"]
        
        A2["web/src/features/interactive/types.ts"]
        B2["internal/interactive/story_types.go"]
        C2["internal/interactive/director/rules.go"]
        D2["internal/interactive/state/actor.go"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    
    A1 -.-> A2
    B1 -.-> B2
    C1 -.-> C2
    D1 -.-> D2
```
**Sources:** [web/src/features/interactive/types.ts:1-200](), [internal/app/interactive_app_service.go:21-41]()

## Core Components

### 1. Story Stage & Narrative Pipeline
The `StoryStage` is the primary interface for narrative consumption. it handles the streaming of AI responses, rendering of interactive images, and the turn-based "composer" where players input actions or choices.

*   **Pipeline:** Manages `liveMessages` and `activityContent` during generation [web/src/features/interactive/components/StoryStage.tsx:91-92]().
*   **Branching:** Supports creating new branches directly from a specific turn via `onRequestCreateBranch` [web/src/features/interactive/components/StoryStage.tsx:56]().
*   **For details, see [Story Stage & Narrative Pipeline](#3.1).**

### 2. Story Director & Module System
The Director is an autonomous agent layer that evaluates the story state to trigger events or enforce rules.
*   **Modules:** The Director's behavior is defined by `ModuleRefs`, including Narrative Styles, Event Packages, and Rule Systems [web/src/features/interactive/types.ts:117-128]().
*   **Backend Logic:** The `ResolveStoryDirectorModules` function handles the assembly of these modules into a cohesive runtime [internal/app/interactive_app_service.go:163]().
*   **For details, see [Story Director & Module System](#3.2).**

### 3. Interactive Layout & Branching
`InteractiveLayout` acts as the root orchestrator, managing the visibility of side panels and the polling mechanism for pending story turns.
*   **Polling:** Uses `SNAPSHOT_POLL_INTERVAL_MS` to refresh the state when a turn is being processed by the backend [web/src/features/interactive/components/InteractiveLayout.tsx:51]().
*   **Navigation:** Switches between `submode` values like `story`, `timeline`, and `director` [web/src/features/interactive/types.ts:3]().
*   **For details, see [Interactive Layout, Branching & Story Picker](#3.3).**

### 4. Setting Panel & Lore
The `SettingPanel` allows users to configure the "Teller" (narrative style) and manage the "Lore" (world knowledge) that informs the AI's generation.
*   **Modes:** Supports `creator` (world settings) and `teller` (narrative voice) configurations [web/src/features/interactive/types.ts:3]().
*   **For details, see [Setting Panel, Lore & Preset Configuration](#3.4).**

### 5. Actor State & Ledger
The `StoryStateLedger` provides a technical view of the underlying variables, such as character health, inventory, or world flags.
*   **State Delta:** The UI visualizes changes to the `ActorState` after each turn [web/src/features/interactive/components/StoryStage.tsx:35-36]().
*   **For details, see [Actor State & Story State Ledger](#3.5).**

## Data Flow: Turn Persistence

The following diagram tracks the lifecycle of a narrative turn from user input to backend storage.

```mermaid
sequenceDiagram
    participant UI as StoryStage (Frontend)
    participant API as Interactive API (Go)
    participant Store as interactive.Store (Backend)
    participant Journal as ConversationJournal

    UI->>API: sendInteractiveMessage()
    API->>Store: Append TurnEvent
    Store->>Journal: JSONL Write [internal/interactive/story.go:41]
    Journal-->>Store: Success
    Store-->>API: InteractiveTurnPersistedEvent
    API-->>UI: SSE Stream Update [internal/app/interactive_app_service.go:31]
    UI->>UI: Update useInteractiveStore snapshot
```
**Sources:** [web/src/features/interactive/api.ts:1-50](), [internal/app/interactive_app_service.go:28-41](), [internal/interactive/story.go:37-45]()

## API Surface
The Interactive mode relies on a dedicated route group under `/api/interactive` [internal/api/routes.go:111](). Key endpoints include:
*   `GET /stories`: List all stories in the workspace.
*   `POST /stories/:id/snapshot`: Retrieve the full state of a specific branch.
*   `POST /director/run`: Manually trigger the Director's evaluation logic.

**Sources:** [internal/api/routes.go:111-150](), [web/src/features/interactive/api.ts:13-100]()

---

