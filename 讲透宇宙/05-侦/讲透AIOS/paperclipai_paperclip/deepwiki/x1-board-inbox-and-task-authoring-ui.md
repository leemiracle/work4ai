<!-- source: DeepWiki mcp.deepwiki.com · repo paperclipai/paperclip · extra page Board, Inbox, and Task Authoring UI · fetched 2026-11-16 -->

# Board, Inbox, and Task Authoring UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maps/feature-map/agent-chat.md](maps/feature-map/agent-chat.md)
- [packages/shared/src/project-mentions.test.ts](packages/shared/src/project-mentions.test.ts)
- [packages/shared/src/project-mentions.ts](packages/shared/src/project-mentions.ts)
- [tests/perf/collections/README.md](tests/perf/collections/README.md)
- [tests/perf/collections/mine-returning-visit.spec.ts](tests/perf/collections/mine-returning-visit.spec.ts)
- [ui/src/components/ActivityRow.tsx](ui/src/components/ActivityRow.tsx)
- [ui/src/components/BreadcrumbBar.test.tsx](ui/src/components/BreadcrumbBar.test.tsx)
- [ui/src/components/BreadcrumbBar.tsx](ui/src/components/BreadcrumbBar.tsx)
- [ui/src/components/CommandPalette.test.tsx](ui/src/components/CommandPalette.test.tsx)
- [ui/src/components/CommandPalette.tsx](ui/src/components/CommandPalette.tsx)
- [ui/src/components/CommentThread.test.tsx](ui/src/components/CommentThread.test.tsx)
- [ui/src/components/CommentThread.tsx](ui/src/components/CommentThread.tsx)
- [ui/src/components/Identity.tsx](ui/src/components/Identity.tsx)
- [ui/src/components/InlineEditor.test.tsx](ui/src/components/InlineEditor.test.tsx)
- [ui/src/components/InlineEditor.tsx](ui/src/components/InlineEditor.tsx)
- [ui/src/components/IssueProperties.test.tsx](ui/src/components/IssueProperties.test.tsx)
- [ui/src/components/IssueProperties.tsx](ui/src/components/IssueProperties.tsx)
- [ui/src/components/IssueRow.test.tsx](ui/src/components/IssueRow.test.tsx)
- [ui/src/components/IssueRow.tsx](ui/src/components/IssueRow.tsx)
- [ui/src/components/IssuesList.test.tsx](ui/src/components/IssuesList.test.tsx)
- [ui/src/components/IssuesList.tsx](ui/src/components/IssuesList.tsx)
- [ui/src/components/MarkdownBody.test.tsx](ui/src/components/MarkdownBody.test.tsx)
- [ui/src/components/MarkdownBody.tsx](ui/src/components/MarkdownBody.tsx)
- [ui/src/components/MarkdownEditor.test.tsx](ui/src/components/MarkdownEditor.test.tsx)
- [ui/src/components/MarkdownEditor.tsx](ui/src/components/MarkdownEditor.tsx)
- [ui/src/components/MarkdownExternalLink.test.tsx](ui/src/components/MarkdownExternalLink.test.tsx)
- [ui/src/components/NewIssueDialog.test.tsx](ui/src/components/NewIssueDialog.test.tsx)
- [ui/src/components/NewIssueDialog.tsx](ui/src/components/NewIssueDialog.tsx)
- [ui/src/components/PageTabBar.tsx](ui/src/components/PageTabBar.tsx)
- [ui/src/components/RoutineResponsibleUser.test.tsx](ui/src/components/RoutineResponsibleUser.test.tsx)
- [ui/src/components/Sidebar.production.tsx](ui/src/components/Sidebar.production.tsx)
- [ui/src/components/SwipeToArchive.test.tsx](ui/src/components/SwipeToArchive.test.tsx)
- [ui/src/components/SwipeToArchive.tsx](ui/src/components/SwipeToArchive.tsx)
- [ui/src/components/environment-variables-editor/SecretPicker.tsx](ui/src/components/environment-variables-editor/SecretPicker.tsx)
- [ui/src/components/issue-properties/IssueProperties.tsx](ui/src/components/issue-properties/IssueProperties.tsx)
- [ui/src/components/issue-properties/relation-controls.tsx](ui/src/components/issue-properties/relation-controls.tsx)
- [ui/src/components/task-chat/QuestionForm.tsx](ui/src/components/task-chat/QuestionForm.tsx)
- [ui/src/components/task-chat/RichWorkProductCard.tsx](ui/src/components/task-chat/RichWorkProductCard.tsx)
- [ui/src/components/task-chat/TaskChatBubble.test.tsx](ui/src/components/task-chat/TaskChatBubble.test.tsx)
- [ui/src/components/task-chat/TaskChatBubble.tsx](ui/src/components/task-chat/TaskChatBubble.tsx)
- [ui/src/components/task-chat/TaskChatDescriptionBubble.test.tsx](ui/src/components/task-chat/TaskChatDescriptionBubble.test.tsx)
- [ui/src/components/task-chat/TaskChatDescriptionBubble.tsx](ui/src/components/task-chat/TaskChatDescriptionBubble.tsx)
- [ui/src/components/task-chat/TaskChatProtocolCard.test.tsx](ui/src/components/task-chat/TaskChatProtocolCard.test.tsx)
- [ui/src/components/task-chat/TaskChatStatusPill.test.tsx](ui/src/components/task-chat/TaskChatStatusPill.test.tsx)
- [ui/src/components/task-chat/TaskChatStatusPill.tsx](ui/src/components/task-chat/TaskChatStatusPill.tsx)
- [ui/src/components/task-chat/TaskChatTurn.test.tsx](ui/src/components/task-chat/TaskChatTurn.test.tsx)
- [ui/src/components/task-chat/TaskChatTurn.tsx](ui/src/components/task-chat/TaskChatTurn.tsx)
- [ui/src/components/task-chat/motion-tokens.ts](ui/src/components/task-chat/motion-tokens.ts)
- [ui/src/components/task-chat/task-chat-adapter.test.ts](ui/src/components/task-chat/task-chat-adapter.test.ts)
- [ui/src/components/task-chat/task-chat-adapter.ts](ui/src/components/task-chat/task-chat-adapter.ts)
- [ui/src/context/BreadcrumbContext.test.tsx](ui/src/context/BreadcrumbContext.test.tsx)
- [ui/src/context/BreadcrumbContext.tsx](ui/src/context/BreadcrumbContext.tsx)
- [ui/src/hooks/useInboxBadge.ts](ui/src/hooks/useInboxBadge.ts)
- [ui/src/hooks/useInboxDismissals.test.tsx](ui/src/hooks/useInboxDismissals.test.tsx)
- [ui/src/index.css](ui/src/index.css)
- [ui/src/lib/equals-markdown.test.ts](ui/src/lib/equals-markdown.test.ts)
- [ui/src/lib/equals-markdown.ts](ui/src/lib/equals-markdown.ts)
- [ui/src/lib/inbox-mine-reveal-sources.test.ts](ui/src/lib/inbox-mine-reveal-sources.test.ts)
- [ui/src/lib/inbox-mine-reveal-sources.ts](ui/src/lib/inbox-mine-reveal-sources.ts)
- [ui/src/lib/inbox.test.ts](ui/src/lib/inbox.test.ts)
- [ui/src/lib/inbox.ts](ui/src/lib/inbox.ts)
- [ui/src/lib/issue-reference.test.ts](ui/src/lib/issue-reference.test.ts)
- [ui/src/lib/issue-reference.ts](ui/src/lib/issue-reference.ts)
- [ui/src/lib/issue-tree.test.ts](ui/src/lib/issue-tree.test.ts)
- [ui/src/lib/issue-tree.ts](ui/src/lib/issue-tree.ts)
- [ui/src/lib/mention-chips.ts](ui/src/lib/mention-chips.ts)
- [ui/src/lib/normalize-markdown.test.ts](ui/src/lib/normalize-markdown.test.ts)
- [ui/src/lib/normalize-markdown.ts](ui/src/lib/normalize-markdown.ts)
- [ui/src/lib/optimistic-issue-comments.test.ts](ui/src/lib/optimistic-issue-comments.test.ts)
- [ui/src/lib/optimistic-issue-comments.ts](ui/src/lib/optimistic-issue-comments.ts)
- [ui/src/lib/paste-normalization.ts](ui/src/lib/paste-normalization.ts)
- [ui/src/lib/persisted-query-cache.test.ts](ui/src/lib/persisted-query-cache.test.ts)
- [ui/src/lib/persisted-query-cache.ts](ui/src/lib/persisted-query-cache.ts)
- [ui/src/lib/query-cancellation.test.ts](ui/src/lib/query-cancellation.test.ts)
- [ui/src/lib/router.company-task-link.test.tsx](ui/src/lib/router.company-task-link.test.tsx)
- [ui/src/lib/underscore-markdown.test.ts](ui/src/lib/underscore-markdown.test.ts)
- [ui/src/lib/underscore-markdown.ts](ui/src/lib/underscore-markdown.ts)
- [ui/src/pages/AgentDetail.progress.test.ts](ui/src/pages/AgentDetail.progress.test.ts)
- [ui/src/pages/Dashboard.tsx](ui/src/pages/Dashboard.tsx)
- [ui/src/pages/Inbox.test.tsx](ui/src/pages/Inbox.test.tsx)
- [ui/src/pages/Inbox.tsx](ui/src/pages/Inbox.tsx)
- [ui/src/pages/Issues.tsx](ui/src/pages/Issues.tsx)
- [ui/src/plugins/launchers.tsx](ui/src/plugins/launchers.tsx)
- [ui/src/plugins/outlet-errors.test.tsx](ui/src/plugins/outlet-errors.test.tsx)
- [ui/storybook/stories/task-coordination/task-breadcrumbs.stories.tsx](ui/storybook/stories/task-coordination/task-breadcrumbs.stories.tsx)

</details>



This page traces the board surfaces outside the primary task thread: inbox aggregation and tabs, issue lists and kanban boards, task trees, the command palette, the persisted query cache, and the markdown editor, mention, and comment authoring stack (`ui/src/` modules).

---

## 1. Problem and Mental Model

Paperclip’s frontend UI acts as a rich control plane client for operators, developers, and autonomous agents. Outside the individual task detail thread, users navigate large graphs of issues, inspect aggregated alerts, execute swift searches, and author markdown content with cross-entity mentions.

The frontend solves several core distribution and state challenges:
1. **Inbox Aggregation**: Merging disparate entities (issues, pending approvals, failed heartbeat runs, and team join requests) into tabbed and filterable streams (`Inbox.tsx`, `inbox.ts`).
2. **Collection Flexibility**: Switching seamlessly between flat issue tables, grouping views, nested task trees, and Kanban columns (`IssuesList.tsx`, `KanbanBoard.tsx`).
3. **Rapid Global Navigation**: Instant access via keyboard shortcuts and command palette overlays (`CommandPalette.tsx`).
4. **Rich Text Authoring**: A robust markdown-to-rich-text editing stack leveraging `@mdxeditor/editor`, custom mention chip plugins, and slash-command completion (`MarkdownEditor.tsx`, `CommentThread.tsx`).

---

## 2. Inbox Aggregation, Tabs, and Caching

The inbox surfaces items needing attention through tabbed views (`mine`, `recent`, `unread`, `blocked`, `all`) and categorical filters (`everything`, `issues_i_touched`, `join_requests`, `approvals`, `failed_runs`, `alerts`) [ui/src/pages/Inbox.tsx:1-173, ui/src/lib/inbox.ts:28-37].

### Inbox Data Pipeline

```
+-----------------------------------------------------------------+
| Server API Endpoints (/api/issues, /api/approvals, /api/hearts) |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
| Shared Polling & Query Hooks (useSharedPolling, TanStack Query) |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
| Inbox Aggregation & Work Item Normalization (ui/src/lib/inbox.ts)|
+-----------------------------------------------------------------+
                                 |
        +------------------------+------------------------+
        |                                                 |
        v                                                 v
+-------------------------------+               +---------------------------------+
| Tab / Category Filtering      |               | Grouping / Collapsed State Sync |
| (mine, recent, unread, etc.)  |               | (localStorage cache & trees)    |
+-------------------------------+               +---------------------------------+
        |                                                 |
        +------------------------+------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
| Inbox.tsx / IssueRow.tsx Rendering Layer                        |
+-----------------------------------------------------------------+
```

Sources: [ui/src/pages/Inbox.tsx:1-173](), [ui/src/lib/inbox.ts:1-1256]()

---

## 3. Issue Lists, Kanban, and Task Trees

The collection layout supports three modes governed by user preferences and URL query parameters:
* **Table / List View**: Renders customizable column selections (`status`, `id`, `assignee`, `kickedOffBy`, `project`, `workspace`, `parent`, `labels`, `updated`) with virtualized batch rendering (`IssuesList.tsx`) [ui/src/components/IssuesList.tsx:1-146].
* **Kanban Board**: Groups issues by display status or custom criteria, featuring column pagination and high-volume threshold management (`KanbanBoard.tsx`) [ui/src/components/IssuesList.tsx:88-95].
* **Task Trees**: Builds hierarchical parent-child relationships using `buildIssueTree` and subtree live counters [ui/src/components/IssuesList.tsx:96-98].

### Collection Layout Data Flow

```mermaid
graph TD
    "QueryState" [("TanStack Query Cache")] -->|"Issues & Filters"| "ApplyFilters" ["applyIssueFilters()"]
    "ApplyFilters" --> "ModeSelector" {"View Mode?"}
    
    "ModeSelector" -->|"list"| "IssuesList" ["IssuesList.tsx Virtualized Table"]
    "ModeSelector" -->|"kanban"| "KanbanBoard" ["KanbanBoard.tsx Status Columns"]
    "ModeSelector" -->|"tree"| "IssueTree" ["buildIssueTree() Hierarchical View"]

    subgraph "Legend"
      P["Persistence / Data Store"]
      F["Functional Transform"]
      U["UI Surface"]
    end

    classDef store fill:#f9f9f9,stroke:#333,stroke-width:2px;
    classDef function fill:#fefefe,stroke:#666,stroke-width:1px;
    classDef ui fill:#f5f5f5,stroke:#000,stroke-width:1px;
    class QueryState store;
    class ApplyFilters,buildIssueTree function;
    class IssuesList,KanbanBoard ui;
```

Sources: [ui/src/components/IssuesList.tsx:1-146](), [ui/src/lib/issue-tree.ts](), [ui/src/lib/issue-filters.ts]()

---

## 4. Command Palette and Persisted Query Cache

### Command Palette (`CommandPalette.tsx`)
Provides modal search and navigation across tasks, projects, agents, and settings. It listens for global keydown events (e.g., `Cmd+K` or `Ctrl+K`), filters entries using fuzzy matching, and handles keyboard selection indices.

### Persisted Query Cache (`persisted-query-cache.ts`)
Caches collection queries, filter settings, and UI preferences to `localStorage` ensuring that navigating away and back preserves filter state, column visibility, and scroll positions without incurring full round-trip layout shift.

Sources: [ui/src/components/CommandPalette.tsx](), [ui/src/lib/persisted-query-cache.ts]()

---

## 5. Markdown Editor, Mentions, and Comment Authoring Stack

The markdown editing and comment authoring stack combines `@mdxeditor/editor`, custom remark plugins, and mention chips (`MarkdownEditor.tsx`, `CommentThread.tsx`) [ui/src/components/MarkdownEditor.tsx:1-118, ui/src/components/CommentThread.tsx:1-142].

### Mention & Authoring Architecture

```mermaid
graph TD
    "UserInput" ["User Input (@, /, markdown)"] --> "MarkdownEditor" ["MarkdownEditor.tsx (MDXEditor wrapper)"]
    
    "MarkdownEditor" --> "Plugins" ["remarkGfm, mentionPlugin, pasteNormalizationPlugin"]
    
    "Plugins" --> "Mentions" ["Parse @agent, @user, @project, @issue"]
    "Plugins" --> "SlashCommands" ["EditorAutocompleteContext / Action Commands"]
    
    "Mentions" --> "Renderer" ["MarkdownBody.tsx React-Markdown Pipeline"]
    "Renderer" --> "Sanitizer" ["Angle bracket escaper & workspace link resolver"]

    subgraph "Legend"
      P["Process Component"]
      U["UI Surface"]
    end

    classDef process fill:#fefefe,stroke:#333,stroke-width:1px;
    classDef ui fill:#f5f5f5,stroke:#000,stroke-width:1px;
    class MarkdownEditor,Plugins,Mentions,SlashCommands,Sanitizer process;
    class UserInput,Renderer ui;
```

Sources: [ui/src/components/MarkdownEditor.tsx:1-118](), [ui/src/components/CommentThread.tsx:1-142](), [ui/src/components/MarkdownBody.tsx:1-60]()

---

## 6. Where to Change It

| Responsibility | Owning Source File(s) | Key Functions / Classes | Regression Tests |
| :--- | :--- | :--- | :--- |
| **Inbox Aggregation & Filtering** | `ui/src/lib/inbox.ts`, `ui/src/pages/Inbox.tsx` | `getInboxWorkItems()`, `Inbox` | `ui/src/lib/inbox.test.ts`, `ui/src/pages/Inbox.test.tsx` |
| **Issue Lists & Virtualization** | `ui/src/components/IssuesList.tsx` | `IssuesList`, `findIssuesScrollContainer()` | `ui/src/components/IssuesList.test.tsx` |
| **Markdown Editing & Mentions** | `ui/src/components/MarkdownEditor.tsx`, `ui/src/lib/mention-chips.ts` | `MarkdownEditor`, `parseMentionChipHref()` | `ui/src/components/MarkdownEditor.test.tsx` |
| **Comment Thread & Reassignment** | `ui/src/components/CommentThread.tsx` | `CommentThread`, `parseReassignment()` | `ui/src/components/CommentThread.test.tsx` |

Sources: [ui/src/lib/inbox.ts:1-25](), [ui/src/components/IssuesList.tsx:1-100](), [ui/src/components/MarkdownEditor.tsx:1-85](), [ui/src/components/CommentThread.tsx:1-112]()

---

