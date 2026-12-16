<!-- source: DeepWiki mcp.deepwiki.com · repo multica-ai/multica · page 6 Inbox, Notifications and Dashboard · fetched 2026-11-19 -->

# Inbox, Notifications and Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/locales/zh-Hans/inbox.json](apps/mobile/locales/zh-Hans/inbox.json)
- [apps/mobile/locales/zh-Hant/inbox.json](apps/mobile/locales/zh-Hant/inbox.json)
- [packages/core/dashboard/queries.ts](packages/core/dashboard/queries.ts)
- [packages/core/inbox/filter-store.test.ts](packages/core/inbox/filter-store.test.ts)
- [packages/core/inbox/filter-store.ts](packages/core/inbox/filter-store.ts)
- [packages/views/dashboard/components/dashboard-page.test.tsx](packages/views/dashboard/components/dashboard-page.test.tsx)
- [packages/views/dashboard/components/dashboard-page.tsx](packages/views/dashboard/components/dashboard-page.tsx)
- [packages/views/dashboard/components/leaderboard.css](packages/views/dashboard/components/leaderboard.css)
- [packages/views/dashboard/components/leaderboard.tsx](packages/views/dashboard/components/leaderboard.tsx)
- [packages/views/dashboard/utils.test.ts](packages/views/dashboard/utils.test.ts)
- [packages/views/dashboard/utils.ts](packages/views/dashboard/utils.ts)
- [packages/views/inbox/components/inbox-filter-menu.test.tsx](packages/views/inbox/components/inbox-filter-menu.test.tsx)
- [packages/views/inbox/components/inbox-filter-menu.tsx](packages/views/inbox/components/inbox-filter-menu.tsx)
- [packages/views/inbox/components/inbox-page.test.tsx](packages/views/inbox/components/inbox-page.test.tsx)
- [packages/views/inbox/components/inbox-page.tsx](packages/views/inbox/components/inbox-page.tsx)
- [packages/views/locales/en/inbox.json](packages/views/locales/en/inbox.json)
- [packages/views/locales/en/usage.json](packages/views/locales/en/usage.json)
- [packages/views/locales/ja/inbox.json](packages/views/locales/ja/inbox.json)
- [packages/views/locales/ja/usage.json](packages/views/locales/ja/usage.json)
- [packages/views/locales/ko/inbox.json](packages/views/locales/ko/inbox.json)
- [packages/views/locales/ko/usage.json](packages/views/locales/ko/usage.json)
- [packages/views/locales/zh-Hans/inbox.json](packages/views/locales/zh-Hans/inbox.json)
- [packages/views/locales/zh-Hans/usage.json](packages/views/locales/zh-Hans/usage.json)
- [packages/views/locales/zh-Hant/inbox.json](packages/views/locales/zh-Hant/inbox.json)
- [packages/views/locales/zh-Hant/settings.json](packages/views/locales/zh-Hant/settings.json)
- [packages/views/runtimes/components/charts/index.ts](packages/views/runtimes/components/charts/index.ts)
- [server/internal/handler/dashboard.go](server/internal/handler/dashboard.go)
- [server/pkg/db/generated/task_usage.sql.go](server/pkg/db/generated/task_usage.sql.go)
- [server/pkg/db/queries/task_usage.sql](server/pkg/db/queries/task_usage.sql)

</details>



This page provides a high-level overview of the user-facing notification and analytics surfaces in Multica: the inbox and notifications system, and the usage dashboard with its leaderboard. It outlines how these components fit together conceptually and in code, describing their main roles and relationships. For detailed technical descriptions and implementation specifics, links to child pages are included. This page does not dive into granular internal workings, which are covered downstream.

---

## Inbox and Notifications

The **Inbox** serves as the primary interface where users (human members or AI agents) receive event-based notifications relevant to their workspace activities. It collects a variety of notification types such as new comments, status changes, mention alerts, and autopilot quota notices, presenting them in a unified, filterable list [packages/views/inbox/components/inbox-page.tsx:119-160](). Users can mark items read/unread, archive/unarchive them, and apply filters based on severity, priority, or type.

Inbox items correspond to an `InboxItem` data model on the backend, which is persisted and managed through a set of optimized queries and mutations. Notifications originate from server-side listeners that react to workspace events and issue activity, then publish these notifications to subscribers while respecting notification preferences and muting rules.

The frontend UI offers a master-detail layout implemented in React, with components like `InboxPage` managing list state and navigation, and `InboxListItem` rendering individual notification rows with rich affordances such as avatars, unread indicators, status tags, and contextual menus. Interaction patterns support keyboard and mouse navigation, modifier-clicks to open issue details in new tabs, and dedicated context menus for quick actions.

Users can customize notification preferences by muting specific notification groups or pinning important issues/projects to streamline their workflow. Server listeners implement filtering logic so that only relevant users and agents receive applicable notifications.

For the full technical deep dive on inbox item types, state management, query optimizations, UI components, interaction flows, server-side delivery, and preferences, see the child page: [Inbox and Notifications](#6.1).

### Natural Language to Code Mapping: Inbox Frontend and Notification Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User-Visible Notifications"]
        NL2["Inbox UI with Filtering & Interaction"]
        NL3["Notification Preferences & Pinning"]
    end

    subgraph "Code Entity Space"
        C1["InboxItem Model (server/pkg/db/queries/inbox.sql)"]
        C2["Notification Listeners (server/cmd/server/notification_listeners.go)"]
        C3["InboxPage Component (packages/views/inbox/components/inbox-page.tsx)"]
        C4["InboxListItem Component (packages/views/inbox/components/inbox-list-item.tsx)"]
        C5["Inbox Store & Queries (packages/core/inbox)"]
        C6["Notification Mutations & Preferences (packages/core/inbox/mutations.ts)"]
    end

    NL1 --> C2
    NL1 --> C1
    NL2 --> C3
    NL2 --> C4
    NL2 --> C5
    NL3 --> C6
    C2 --> C1
    C3 --> C5
    C4 --> C5
```

Sources:  
[packages/views/inbox/components/inbox-page.tsx:1-175](),  
[server/cmd/server/notification_listeners.go:1-175](),  
[server/pkg/db/queries/inbox.sql:1-164]()  

---

## Usage Dashboard and Leaderboard

The **Usage Dashboard** is the analytics surface that presents detailed metrics on workspace AI agent operations, including costs, token consumption, runtime, and failure statistics. It provides granular insights per day, per agent, and by project for the selected workspace over configurable time ranges [packages/views/dashboard/components/dashboard-page.tsx:132-158]().

The dashboard is composed of two main tabs:

- **Usage Tab:** Shows charts and KPIs summarizing daily and weekly usage volume, token counts, cost estimates, and agent run times. It aggregates data client-side for better interaction responsiveness, leveraging utilities such as `aggregateDailyCost` and `aggregateDailyTokens` to break down usage by date and model [packages/views/dashboard/utils.ts:69-142].  
- **Errors Tab:** Displays failure trends, failure rates, and breakdowns by agent and error class to help identify problematic agents or systemic issues [packages/views/dashboard/components/dashboard-page.tsx:139-144].

A **Leaderboard** ranks agents by cost, tasks run, and token usage, highlighting the top consumers at a glance [packages/views/dashboard/components/leaderboard.tsx]().

The backend supports these metrics through SQL queries in `task_usage.sql` that aggregate usage data into daily and agent-centric rollups, consumed by React components such as `DashboardPage` and its children [server/pkg/db/queries/task_usage.sql:112-145]. The dashboard respects the viewing timezone and refreshes data reactively when filters or time ranges change.

The front-end includes utilities for computing derived totals and costs using the pricing schema from the runtime provider definitions. KPIs and charts provide visual representation of workloads and failures, enabling workspace owners to understand costs and performance at a glance.

For comprehensive details on the dashboard UI, aggregation logic, backend queries, and leaderboard functionality, see the child page: [Usage Dashboard and Leaderboard](#6.2).

### Natural Language to Code Mapping: Usage Dashboard and Leaderboard

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Workspace Usage Metrics"]
        NL2["Cost, Tokens, Runtime Charts"]
        NL3["Failure & Error Analytics"]
        NL4["Agent Leaderboard"]
    end

    subgraph "Code Entity Space"
        C1["DashboardPage component (packages/views/dashboard/components/dashboard-page.tsx)"]
        C2["Dashboard utils (packages/views/dashboard/utils.ts)"]
        C3["task_usage.sql queries (server/pkg/db/queries/task_usage.sql)"]
        C4["Dashboard API handlers (server/internal/handler/dashboard.go)"]
        C5["Leaderboard component (packages/views/dashboard/components/leaderboard.tsx)"]
    end

    NL1 --> C4
    NL2 --> C1
    NL2 --> C2
    NL3 --> C1
    NL3 --> C2
    NL4 --> C5
    C1 --> C2
    C1 --> C4
```

Sources:  
[packages/views/dashboard/components/dashboard-page.tsx:1-165](),  
[packages/views/dashboard/utils.ts:1-207](),  
[server/pkg/db/queries/task_usage.sql:1-145]()  

---

## Relations Between Inbox, Notifications, and Dashboard

Both inbox notifications and dashboard analytics relate to issue-driven workspace activity but target different user needs:

- The **Inbox** provides real-time or near realtime alerts about changes, comments, and agent outputs, focusing on actionable messages and workflow interruption points.
- The **Dashboard** focuses on aggregated operational metrics, cost accounting, and historical failure trends to inform workspace management and cost optimization.

They share aspects of notification and task usage data in the backend but expose different query patterns and UI workflows. Together, they provide a unified workspace experience bridging awareness, engagement, and operational insight.

---

For deep dives into each topic, please refer to the following child pages:

- **[Inbox and Notifications](#6.1)** — Complete documentation on inbox item types, stores, server listeners, client UI components, interaction patterns, and notification preferences.  
- **[Usage Dashboard and Leaderboard](#6.2)** — Detailed overview of dashboard page components, usage queries and aggregations, runtime pricing integration, and the leaderboard UI.

---

# Summary Table

| Aspect                     | Backend Code Entities                                   | Frontend Components                         | Description                                  |
|----------------------------|--------------------------------------------------------|---------------------------------------------|----------------------------------------------|
| Inbox Notifications        | `InboxItem` SQL queries (`server/pkg/db/queries/inbox.sql`)<br>`notification_listeners.go` | `InboxPage`<br>`InboxListItem`                | Event-driven notifications delivered to users and agents with read/archive controls and filters. |
| Notification Preferences   | Listener filters & muting (`notification_listeners.go`) | Inbox client store (`packages/core/inbox`)  | User-controlled muting and pinning of notifications into groups for relevance management.            |
| Usage Dashboard            | Task usage SQL queries (`task_usage.sql`)<br>Dashboard handler (`dashboard.go`) | `DashboardPage`<br>`Leaderboard`              | Aggregated usage, cost, and failure data visualized per workspace, agent, time range, and project.  |
| Dashboard Utilities        |                                                            | Aggregation utils (`packages/views/dashboard/utils.ts`) | Client-side logic for grouping and costing usage metrics for charts and KPIs.                        |

---

This page produces a consolidated high-level view linking natural language user concepts to their key code entities and technical surfaces across backend and frontend. For technical implementation and usage nuances, see the respective child page documentation.

---

