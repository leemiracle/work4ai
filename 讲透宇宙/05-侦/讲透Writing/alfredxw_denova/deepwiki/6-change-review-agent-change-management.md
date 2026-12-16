<!-- source: DeepWiki mcp.deepwiki.com · repo alfredxw/denova · page 6 Change Review & Agent Change Management · fetched 2026-11-12 -->

# Change Review & Agent Change Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- docs/tests/large-change-regression-checklist.md
- internal/api/handler_document_review_test.go
- internal/api/handler_lore_workspace_test.go
- internal/app/chat_review_feedback.go
- internal/app/chat_review_feedback_test.go
- web/src/components/Chat/ModelProfileSwitcher.tsx
- web/src/components/Chat/ModelProfileSwitcher.ui.test.tsx
- web/src/features/changes/agent/AgentChangeSummaryCard.test.ts
- web/src/features/changes/agent/AgentChangeSummaryCard.tsx
- web/src/features/changes/review/ChangeReviewWorkspace.test.tsx
- web/src/features/changes/review/ChangeReviewWorkspace.tsx
- web/src/features/changes/review/ReviewFileNavigator.test.tsx
- web/src/features/changes/review/ReviewFileNavigator.tsx
- web/src/features/changes/review/ReviewToolbar.tsx
- web/src/features/changes/review/review-diff.css
- web/src/features/document-review/api.test.ts
- web/src/features/document-review/use-document-review.test.tsx
- web/src/features/document-review/use-document-review.ts
- web/src/i18n/locales/en-US/changes.ts
- web/src/i18n/locales/zh-CN/changes.ts

</details>



Denova implements a robust change management system to handle modifications proposed by AI agents. This system ensures that every file change is tracked, reviewable, and reversible. It bridges the gap between the **Agent Execution Space** (where tools modify files) and the **User Review Space** (where changes are audited before final acceptance).

## System Overview

The change management workflow is centered around the lifecycle of a `WorkspaceChangeGroup`. When an agent uses a tool to edit a file, the system creates a durable record of the "before" and "after" states. Users interact with these changes through summary cards in the chat and a dedicated full-screen diff review workspace.

### Core Data Entities

| Entity | Code Symbol | Description |
| :--- | :--- | :--- |
| **Change Group** | `WorkspaceChangeGroup` | A collection of changes produced by a single agent run. |
| **Change Set** | `WorkspaceChangeSet` | A single atomic file modification within a group. |
| **Review Thread** | `ReviewThread` | An aggregation of one or more change groups that require user attention. |
| **Change Summary** | `WorkspaceChangeGroupSummary` | A lightweight metadata object for UI listing and state tracking. |

**Sources:**
- `web/src/features/changes/types.ts`
- [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:29-30]()

---

## Agent Change Summary & Undo

The `AgentChangeSummaryCard` serves as the primary entry point for change management within the agent chat panel. It provides an immediate overview of the impact of an agent's actions, including line statistics (additions/deletions) and affected file paths.

### Key Features
*   **Durable Summary:** Tracks the state of a specific agent run even across page refreshes [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:29-30]().
*   **Line Statistics:** Calculates total `additions` and `deletions` using `lineDiffStats` [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:11-11]().
*   **Undo Logic:** Allows users to revert a specific change group via `undoProjectChangeGroup`. The UI prevents undo operations while an agent run is active to maintain consistency [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:137-138]().
*   **Eager Preloading:** To ensure a smooth transition to the diff editor, the card can prefetch review thread data and the diff editor components when the user hovers over the card or when the card mounts [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:50-68]().

For implementation details on the summary logic and undo state management, see **[Agent Change Summary & Undo (#6.1)](#)**.

**Sources:**
- [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:30-100]()
- [web/src/features/changes/agent/AgentChangeSummaryCard.test.ts:72-78]()

---

## Review Diff Editor & Document Review

The `ChangeReviewWorkspace` is a comprehensive UI for auditing proposed changes. It renders a unified or split diff view using a customized Monaco-based `ReviewDiffEditor`.

### Workflow Components
*   **Review Toolbar:** Controls the diff layout (unified/split), scope (cumulative vs. specific group), and final decisions (Accept/Reject) [web/src/features/changes/review/ReviewToolbar.tsx:39-50]().
*   **File Navigator:** A sidebar (`ReviewFileNavigator`) that allows users to jump between affected files in the current review thread [web/src/features/changes/review/ReviewFileNavigator.tsx]().
*   **Document Review System:** A separate but integrated feedback mechanism (`useDocumentReview`) where users can add comments/feedback directly to specific lines of code or lore items. These comments are then resolved and consumed by agents as "Review Feedback" in subsequent runs [web/src/features/document-review/use-document-review.ts:28-29]().

### Feedback Resolution Pipeline
When a user submits feedback, the backend resolves the comment's anchor (position) against the current file state to ensure the agent receives accurate context, even if the file has changed since the comment was made.

```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        User["User"] -- "Adds Comment" --> CommentUI["DocumentReviewComment"]
        CommentUI -- "Feedback Selection" --> FeedbackTray["ReviewFeedbackTray"]
    end

    subgraph "Code Entity Space (Backend)"
        FeedbackTray -- "ChatRequest.ReviewFeedback" --> ChatService["ChatAppService.resolveReviewFeedback"]
        ChatService -- "Anchor Resolution" --> DocReview["documentreview.ForWorkspace"]
        DocReview -- "Resolved Anchor" --> AgentRun["agentrun.Options"]
    end

    AgentRun -- "Context Injection" --> LLM["LLM Prompt"]
```

For details on the diff editor integration and the feedback threading system, see **[Review Diff Editor & Document Review (#6.2)](#)**.

**Sources:**
- [web/src/features/changes/review/ChangeReviewWorkspace.tsx:75-115]()
- [web/src/features/document-review/use-document-review.ts:149-165]()
- [internal/app/chat_review_feedback.go:11-17]()
- [internal/app/chat_review_feedback_test.go:35-58]()

---

## Change Management Lifecycle

The following diagram illustrates how changes flow from the Agent's tool execution to the final user decision.

```mermaid
sequenceDiagram
    participant A as Agent Tool
    participant S as Change Service
    participant UI as AgentChangeSummaryCard
    participant R as ChangeReviewWorkspace

    A->>S: Apply Edit (Tool Call)
    S->>S: Create WorkspaceChangeSet
    S->>S: Group into WorkspaceChangeGroup
    S-->>UI: Update Summary (SSE/Query)
    UI->>R: Open Review (onReview)
    R->>S: Fetch ReviewThread
    Note over R: User audits Diffs
    R->>S: Accept / Reject / Undo
    S->>S: Commit to Disk / Revert
    S-->>UI: Invalidate Queries
```

**Sources:**
- [web/src/features/changes/agent/AgentChangeSummaryCard.tsx:73-90]()
- [web/src/features/changes/review/ChangeReviewWorkspace.tsx:57-72]()
- [internal/workspace/change/service.go]() *(Referenced by context of `undoProjectChangeGroup`)*

---

