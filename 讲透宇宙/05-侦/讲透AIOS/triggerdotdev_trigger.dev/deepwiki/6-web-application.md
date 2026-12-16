<!-- source: DeepWiki mcp.deepwiki.com · repo triggerdotdev/trigger.dev · page 6 Web Application · fetched 2026-11-16 -->

# Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.claude/rules/server-apps.md](.claude/rules/server-apps.md)
- [.server-changes/README.md](.server-changes/README.md)
- [CHANGESETS.md](CHANGESETS.md)
- [apps/webapp/app/components/StaleAssetRecovery.test.ts](apps/webapp/app/components/StaleAssetRecovery.test.ts)
- [apps/webapp/app/components/StaleAssetRecovery.tsx](apps/webapp/app/components/StaleAssetRecovery.tsx)
- [apps/webapp/app/components/navigation/AccountSideMenu.tsx](apps/webapp/app/components/navigation/AccountSideMenu.tsx)
- [apps/webapp/app/components/navigation/HelpAndFeedbackPopover.tsx](apps/webapp/app/components/navigation/HelpAndFeedbackPopover.tsx)
- [apps/webapp/app/components/navigation/SideMenuHeader.tsx](apps/webapp/app/components/navigation/SideMenuHeader.tsx)
- [apps/webapp/app/components/queues/QueueMetricCards.tsx](apps/webapp/app/components/queues/QueueMetricCards.tsx)
- [apps/webapp/app/entry.server.tsx](apps/webapp/app/entry.server.tsx)
- [apps/webapp/app/hooks/useAutoRevalidate.ts](apps/webapp/app/hooks/useAutoRevalidate.ts)
- [apps/webapp/app/hooks/useInterval.test.ts](apps/webapp/app/hooks/useInterval.test.ts)
- [apps/webapp/app/hooks/useInterval.ts](apps/webapp/app/hooks/useInterval.ts)
- [apps/webapp/app/hooks/useMetricResourceQuery.ts](apps/webapp/app/hooks/useMetricResourceQuery.ts)
- [apps/webapp/app/root.tsx](apps/webapp/app/root.tsx)
- [apps/webapp/app/routes/_app.orgs.$organizationSlug.projects.$projectParam.env.$envParam.runs._index/useRunsLiveReload.ts](apps/webapp/app/routes/_app.orgs.$organizationSlug.projects.$projectParam.env.$envParam.runs._index/useRunsLiveReload.ts)
- [apps/webapp/app/routes/_app.orgs.$organizationSlug.projects.$projectParam.env.$envParam.webhooks.deliveries.$deliveryParam/route.tsx](apps/webapp/app/routes/_app.orgs.$organizationSlug.projects.$projectParam.env.$envParam.webhooks.deliveries.$deliveryParam/route.tsx)
- [apps/webapp/app/routes/api.v1.errors.$errorId.ignore.ts](apps/webapp/app/routes/api.v1.errors.$errorId.ignore.ts)
- [apps/webapp/app/routes/api.v1.errors.$errorId.resolve.ts](apps/webapp/app/routes/api.v1.errors.$errorId.resolve.ts)
- [apps/webapp/app/routes/api.v1.errors.$errorId.unresolve.ts](apps/webapp/app/routes/api.v1.errors.$errorId.unresolve.ts)
- [apps/webapp/app/routes/resources.incidents.tsx](apps/webapp/app/routes/resources.incidents.tsx)
- [apps/webapp/app/routes/resources.platform-changelogs.tsx](apps/webapp/app/routes/resources.platform-changelogs.tsx)
- [apps/webapp/app/routes/resources.platform-notifications.tsx](apps/webapp/app/routes/resources.platform-notifications.tsx)
- [apps/webapp/app/services/betterstack/betterstack.server.ts](apps/webapp/app/services/betterstack/betterstack.server.ts)
- [apps/webapp/app/v3/services/verifyDeploymentImage.server.ts](apps/webapp/app/v3/services/verifyDeploymentImage.server.ts)
- [apps/webapp/package.json](apps/webapp/package.json)
- [apps/webapp/server.ts](apps/webapp/server.ts)
- [apps/webapp/test/verifyDeploymentImage.test.ts](apps/webapp/test/verifyDeploymentImage.test.ts)
- [apps/webapp/vite.config.ts](apps/webapp/vite.config.ts)
- [package.json](package.json)
- [patches/@changesets__assemble-release-plan@5.2.4.patch](patches/@changesets__assemble-release-plan@5.2.4.patch)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



## Purpose and scope

The web application in `apps/webapp` serves as the primary control plane, dashboard, and API server for the Trigger.dev platform [apps/webapp/package.json:1-18](). It is built as a Remix application hosted within an Express server, combining browser-facing views, HTTP APIs, and background services [apps/webapp/server.ts:3-16](). This parent page outlines the top-level architecture and links to specialized child pages for deep technical details.

Sources: [apps/webapp/package.json:1-18](), [apps/webapp/server.ts:3-16]()

## Application at a glance

| Area | Role in the application | Code Entities / Files |
|---|---|---|
| HTTP & Remix Runtime | Sets up Express, middleware, and request handlers | `apps/webapp/server.ts` [apps/webapp/server.ts:3-16]() |
| Browser Shell & Root | Global layout, theme synchronization, and loader context | `apps/webapp/app/root.tsx` [apps/webapp/app/root.tsx:1-24]() |
| Server Boot & Workers | Initializes background workers, subscriptions, and replication | `apps/webapp/app/entry.server.tsx` [apps/webapp/app/entry.server.tsx:10-33]() |
| Platform Services | Integrates run engine, event repositories, and storage | `apps/webapp/package.json:61-76]()` |

Sources: [apps/webapp/server.ts:3-16](), [apps/webapp/app/root.tsx:1-24](), [apps/webapp/app/entry.server.tsx:10-33](), [apps/webapp/package.json:61-76]()

## Request and application flow

When requests enter the application, Express processes compression, morgan logging, and static asset middleware before handing off to Remix via `createRequestHandler` [apps/webapp/server.ts:115-190](). Server-side initialization hooks up replication slots, telemetry, and background workers [apps/webapp/app/entry.server.tsx:10-64]().

### Diagram: HTTP request path mapped to code entities

```mermaid
flowchart LR
    Browser["Browser Request"] --> ExpressApp["express() apps/webapp/server.ts"]
    ExpressApp --> MorganLogger["morgan() apps/webapp/server.ts"]
    ExpressApp --> ViteMiddleware["viteDevServer apps/webapp/server.ts"]
    ExpressApp --> RemixHandler["createRequestHandler apps/webapp/server.ts"]
    RemixHandler --> EntryServer["handleRequest apps/webapp/app/entry.server.tsx"]
    EntryServer --> BotReq["handleBotRequest apps/webapp/app/entry.server.tsx"]
    EntryServer --> BrowserReq["handleBrowserRequest apps/webapp/app/entry.server.tsx"]
    BotReq --> RemixRenderer["RemixServer apps/webapp/app/root.tsx"]
    BrowserReq --> RemixRenderer["RemixServer apps/webapp/app/root.tsx"]
```

Sources: [apps/webapp/server.ts:3-7](), [apps/webapp/server.ts:115-168](), [apps/webapp/app/entry.server.tsx:91-147]()

### Diagram: Root loader data mapped to dashboard concerns

```mermaid
flowchart LR
    Request["Remix Request"] --> RootLoader["loader apps/webapp/app/root.tsx"]
    RootLoader --> SessionCheck["getSession() apps/webapp/app/root.tsx"]
    RootLoader --> UserAuth["getUser() apps/webapp/app/root.tsx"]
    RootLoader --> FeatureFlags["featuresForRequest() apps/webapp/app/root.tsx"]
    RootLoader --> TimezonePref["getTimezonePreference() apps/webapp/app/root.tsx"]
    UserAuth --> ThemeRes["dashboardPreferences apps/webapp/app/root.tsx"]
    RootLoader --> TypedJson["typedjson() apps/webapp/app/root.tsx"]
    TypedJson --> RootDocument["Outlet apps/webapp/app/root.tsx"]
```

Sources: [apps/webapp/app/root.tsx:76-157]()

## 6.1. Application Architecture

The core server is initialized in `apps/webapp/server.ts`, which manages Node.js clustering (`cluster.fork()`), Keep-Alive timeouts (`HTTP_KEEPALIVE_TIMEOUT_MS`), compression, and graceful shutdown signal propagation [apps/webapp/server.ts:21-83](). `apps/webapp/app/entry.server.tsx` boots singletons such as the sessions replicator, webhook engines, and event workers [apps/webapp/app/entry.server.tsx:35-64]().

For details, see [Application Architecture](#6.1).

Sources: [apps/webapp/server.ts:21-83](), [apps/webapp/app/entry.server.tsx:35-64]()

## 6.2. Navigation and Routing

Remix organizes the UI into file-based routes within `apps/webapp/app/routes/`. The application layout incorporates `SideMenu` components, breadcrumbs, dynamic path builders (`pathBuilder`), and organization-level setting submenus. 

For details, see [Navigation and Routing](#6.2).

Sources: [apps/webapp/package.json:112-115](), [apps/webapp/app/root.tsx:1-5]()

## 6.3. UI Components and Primitives

The dashboard utilizes a robust design system built on top of Tailwind CSS, Ariakit, Radix primitives, and custom React components. Code editing features are powered by CodeMirror integrations (`@uiw/react-codemirror`) [apps/webapp/package.json:46-54](), [apps/webapp/package.json:139]().

For details, see [UI Components and Primitives](#6.3).

Sources: [apps/webapp/package.json:46-54](), [apps/webapp/package.json:139]()

## 6.4. Run Monitoring and Visualization

Runs and execution traces are rendered using `RunPresenter` and `SpanPresenter` abstractions. Users can inspect distributed execution graphs through `TreeView`, filter runs by status, and initiate replay or test flows.

For details, see [Run Monitoring and Visualization](#6.4).

Sources: [apps/webapp/package.json:68-72]()

## 6.5. Organization and Project Management

Multi-tenancy is structured around Organizations, Projects, and Environments. The web application supplies interfaces for member invitations, role-based access control, billing tiers, and integrations.

For details, see [Organization and Project Management](#6.5).

Sources: [apps/webapp/app/root.tsx:76-85]()

## 6.6. Environment Management

Environments govern staging, production, and development boundaries. The control plane supports branch environments, dynamic environment variable injection, feature flags, and webhook notification settings.

For details, see [Environment Management](#6.6).

Sources: [apps/webapp/app/root.tsx:76-82]()

## 6.7. Realtime Updates

Realtime updates leverage Server-Sent Events (SSE), Electric SQL sync streams, Redis realtime event channels, and S2 Streamstore bidirectional streaming to push updates to the dashboard instantly.

For details, see [Realtime Updates](#6.7).

Sources: [apps/webapp/app/entry.server.tsx:30-33](), [apps/webapp/package.json:117-120]()

## 6.8. Authentication and Authorization

Authentication supports magic links, GitHub OAuth, SSO, and Personal Access Tokens (PATs). Authorization is managed through session cookies and a granular RBAC scope system defined in `@trigger.dev/rbac`.

For details, see [Authentication and Authorization](#6.8).

Sources: [apps/webapp/app/root.tsx:76-85](), [apps/webapp/package.json:135]()

## 6.9. Server-Side Services

Background server operations include alerting engines, email dispatchers, telemetry analytics pipelines, and deployment processing services initialized directly during server startup [apps/webapp/app/entry.server.tsx:10-33]().

For details, see [Server-Side Services](#6.9).

Sources: [apps/webapp/app/entry.server.tsx:10-33]()

## 6.10. User Preference Persistence

User preferences (such as collapsed `SideMenu` states, timezone selections, and theme preferences) are debounced and persisted to user records in PostgreSQL via Prisma models (`User.dashboardPreferences`) [internal-packages/database/prisma/schema.prisma:31-33]().

For details, see [User Preference Persistence](#6.10).

Sources: [internal-packages/database/prisma/schema.prisma:31-33](), [apps/webapp/app/root.tsx:39-40]()

## 6.11. Sessions, Playground, and Dashboard Agent UI

The control plane integrates AI agent sessions, live trace tabs, an interactive realtime playground, and an in-dashboard AI agent panel powered by `@internal/dashboard-agent` [apps/webapp/package.json:63]().

For details, see [Sessions, Playground, and Dashboard Agent UI](#6.11).

Sources: [apps/webapp/package.json:63]()

## Further reading

Explore the child pages linked above for comprehensive architectural specifications, code patterns, and implementation guides across all web application subsystems.

Sources: [apps/webapp/server.ts:1-16](), [apps/webapp/app/root.tsx:1-24](), [apps/webapp/app/entry.server.tsx:10-33]()

---

