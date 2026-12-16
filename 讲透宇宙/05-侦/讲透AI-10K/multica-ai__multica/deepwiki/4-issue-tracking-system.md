<!-- source: DeepWiki mcp.deepwiki.com · repo multica-ai/multica · page 4 Issue Tracking System · fetched 2026-11-19 -->

# Issue Tracking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/issues/cache-coordinator.test.ts](packages/core/issues/cache-coordinator.test.ts)
- [packages/core/issues/cache-coordinator.ts](packages/core/issues/cache-coordinator.ts)
- [packages/core/issues/delete-cache.ts](packages/core/issues/delete-cache.ts)
- [packages/core/issues/mutations.test.tsx](packages/core/issues/mutations.test.tsx)
- [packages/core/issues/mutations.ts](packages/core/issues/mutations.ts)
- [packages/core/issues/queries.test.ts](packages/core/issues/queries.test.ts)
- [packages/core/issues/queries.ts](packages/core/issues/queries.ts)
- [packages/core/issues/revision-realtime.test.ts](packages/core/issues/revision-realtime.test.ts)
- [packages/core/issues/ws-updaters.test.ts](packages/core/issues/ws-updaters.test.ts)
- [packages/core/issues/ws-updaters.ts](packages/core/issues/ws-updaters.ts)
- [packages/core/realtime/use-realtime-sync-comment.test.tsx](packages/core/realtime/use-realtime-sync-comment.test.tsx)
- [packages/core/types/api.ts](packages/core/types/api.ts)
- [packages/views/issues/hooks/use-issue-timeline.test.tsx](packages/views/issues/hooks/use-issue-timeline.test.tsx)
- [packages/views/issues/hooks/use-issue-timeline.ts](packages/views/issues/hooks/use-issue-timeline.ts)
- [server/internal/handler/issue.go](server/internal/handler/issue.go)
- [server/pkg/db/generated/issue.sql.go](server/pkg/db/generated/issue.sql.go)
- [server/pkg/db/queries/issue.sql](server/pkg/db/queries/issue.sql)

</details>



The Issue Tracking System is the core functional module of Multica, providing a robust workflow for managing tasks across human members and AI agents. It delivers a rich experience with performant issue list views, a detailed issue editor, and real-time synchronization between the Go backend and the Next.js frontend.

Sources: [server/internal/handler/issue.go:37-112](), [packages/core/issues/queries.ts:46-108]()

## Core Issue Entity

The `Issue` is the primary unit of work within a `Workspace`. Each issue is uniquely identified by a workspace-scoped number combined with a prefix forming a user-friendly identifier such as `MUL-123` [server/internal/handler/issue.go:37-44]().

### Key Properties

- **Status**: Represents the workflow state. Multica supports both built-in canonical statuses (e.g., `todo`, `in_progress`, `done`) and custom workspace-specific statuses [server/internal/handler/issue.go:47-65]().
- **Priority**: Indicates urgency level: `urgent`, `high`, `medium`, `low`, or `none` [server/internal/handler/issue.go:66-66]().
- **Assignee**: Polymorphic field specifying the assigned entity, which can be a human `member`, an AI `agent`, or a `squad` [server/internal/handler/issue.go:67-68]().
- **Identifier**: A composite string combining the workspace prefix and issue number [server/internal/handler/issue.go:43-44]().
- **Position**: A floating-point value supporting arbitrary insertion order for drag-and-drop reordering [server/internal/handler/issue.go:78-78]().
- **Stage**: Groups sub-issues under the same parent into ordered barrier groups to gate parent wake-up logic [server/internal/handler/issue.go:79-82]().
- **Metadata**: JSONB key-value storage for extensible per-issue state [server/internal/handler/issue.go:91-94]().
- **Properties**: Custom property value bag keyed by property definition UUIDs [server/internal/handler/issue.go:95-97]().
- **DuplicateOf**: Reference to the original issue when the issue is marked as a duplicate, tied with business logic to cancel the duplicate issue [server/internal/handler/issue.go:72-76]().

### Issue Creation Flow Overview

The following diagram visualizes the lifecycle of issue creation, bridging from natural language system components to exact code entities managing the flow:

```mermaid
graph TD
    subgraph "Frontend(Next.jsSpace)"
        IssuesPage["IssuesPage Component"]
        useCreateIssue["useCreateIssue Hook"]
        apiCreateIssue["api.createIssue()"]
        IssuesPage --> useCreateIssue
        useCreateIssue --> apiCreateIssue
    end

    subgraph "Backend(GoSpace)"
        ChiRouter["Chi Router (/api/issues)"]
        CreateHandler["handler.CreateIssue"]
        QueriesCreate["db.Queries.CreateIssue()"]
        apiCreateIssue -->|HTTP POST /api/issues| ChiRouter
        ChiRouter --> CreateHandler
        CreateHandler --> QueriesCreate
    end

    subgraph "Persistence(PostgreSQL)"
        IssueTable["Table: issue"]
        QueriesCreate -->|INSERT INTO issue| IssueTable
    end
```

Sources: [server/internal/handler/issue.go:37-112](), [server/pkg/db/queries/issue.sql:1-64](), [packages/core/issues/mutations.ts:138-172]()

## Status and Priority Workflow

Issues progress through a defined lifecycle managed by the `status` field.

- **Status Validation and Custom Statuses**: The backend validates issue statuses against a workspace-specific catalog that includes built-in canonical statuses and custom statuses created by users. All status keys resolve to categories (`unstarted`, `in_progress`, `done`, etc.) for compatibility with views and lifecycle logic [server/internal/handler/issue.go:126-132]().
- **Priority Enforcement**: Priorities are validated early in write operations against the allowed set `urgent`, `high`, `medium`, `low`, and `none` [server/internal/handler/issue.go:126-126]().
- **Involvement Logic**: SQL queries incorporate an `involves_user_id` filter that extends an assignee filter to surface issues for users indirectly responsible through owned agents or squad memberships [server/pkg/db/queries/issue.sql:2-61]().
- **Sub-issue Progress Calculation**: Parent issues track progress by aggregating the status of their children using queries like `ChildIssueProgress`, which counts total and done children according to terminal statuses [server/pkg/db/generated/issue.sql.go:14-33]().
- **Duplicate Issue Handling**: The system supports marking issues as duplicates of originals, applying business rules that automatically cancel duplicates and adjust display accordingly [server/pkg/db/generated/issue.sql.go:55-125]().

Sources: [server/internal/handler/issue.go:126-132](), [server/pkg/db/queries/issue.sql:2-61](), [server/pkg/db/generated/issue.sql.go:14-33]()

## Frontend and Backend Collaboration

The communication and synchronization between the Go backend and the Next.js frontend are central to the issue system's responsiveness.

### Client-Side Data Layer

The frontend uses TanStack Query for caching and fetching issue data. Key query keys are defined by `issueKeys` functions organizing queries for lists, details, tables, timelines, duplicates, children, and other groupings [packages/core/issues/queries.ts:46-167](). Optimistic updates are implemented in mutations for a smooth user experience during writes [packages/core/issues/mutations.ts:73-80]().

### Real-time Synchronization and Event Handling

The backend's WebSocket events communicate issue changes live:
- The Go backend emits `issue:updated`, `issue:created`, `issue:deleted`, and related events through `realtime.Hub`.
- The frontend's `WSClient` listens for these events and dispatches them to updater helpers in `ws-updaters.ts`.
- These updaters reconcile incoming patches against cached issue snapshots, respecting revisions to prevent out-of-order overwrites [packages/core/issues/ws-updaters.ts:80-126]().

The interaction is summarized here:

```mermaid
graph LR
    subgraph "Backend(GoHub)"
        UpdateHandler["UpdateIssue Handler"]
        EventBus["events.Bus"]
        RealtimeHub["realtime.Hub"]
        UpdateHandler --> EventBus --> RealtimeHub
    end

    subgraph "Frontend(CacheReconciler)"
        WSClient["WSClient"]
        Updater["ws-updaters.ts"]
        CacheCoord["cache-coordinator.ts"]
        TanStackCache["TanStack Query Cache"]
        RealtimeHub -->|"issue:updated"--> WSClient
        WSClient --> Updater --> CacheCoord --> TanStackCache
    end
```

Sources: [packages/core/issues/ws-updaters.ts:80-230](), [packages/core/issues/queries.ts:46-167](), [packages/core/issues/mutations.ts:73-80]()

## Child Pages Overview

For more detailed technical documentation on specific sub-systems, refer to the following child pages:

### <a name="4.1"></a>4.1 Issue Views (Board, List, Swimlane, Table)  
Covers `IssuesPage`, `BoardView`, `ListView`, `SwimlaneView`, `TableView`, and the issue-surface controller. Explains filters, grouping, issue table query endpoints, view-store persistence, `MyIssuesPage`, search commands, and quick create modals.  
For details, see [Issue Views (Board, List, Swimlane, Table)](#4.1).

### <a name="4.2"></a>4.2 Issue Detail and Property Pickers  
Explores the `IssueDetail` two-pane layout, virtualized timelines, title/description editors, property sidebars, the Picker pattern, optimistic updates, the batch action toolbar, issue action menus, and mention/hover cards.  
For details, see [Issue Detail and Property Pickers](#4.2).

### <a name="4.3"></a>4.3 Comments, Timeline and Triggers  
Details comment creation/editing, threads and resolution, comment-runs projection of agent tasks, trigger chips and preview logic, `on_comment`/`on_mention` trigger execution, mention expansion, loop suppression, issue timeline hooks, and activity feeds.  
For details, see [Comments, Timeline and Triggers](#4.3).

### <a name="4.4"></a>4.4 Projects and Sub-issues  
Describes the Projects feature (entity, `ProjectsPage`, `ProjectDetail`, local directory resources, project pickers), project-issue linking, sub-issue hierarchies, child-done stage propagation, and the backend project handler/search endpoints.  
For details, see [Projects and Sub-issues](#4.4).

Sources:
- [server/internal/handler/issue.go:37-112]()
- [server/pkg/db/queries/issue.sql:2-61]()
- [packages/core/issues/queries.ts:46-167]()
- [packages/core/issues/mutations.ts:73-80]()
- [packages/core/issues/ws-updaters.ts:80-230]()

---

