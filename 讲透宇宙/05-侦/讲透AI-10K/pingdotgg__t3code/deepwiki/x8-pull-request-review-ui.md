<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · extra page Pull Request Review UI · fetched 2026-11-19 -->

# Pull Request Review UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/src/features/pull-requests/pullRequestList.test.ts](apps/mobile/src/features/pull-requests/pullRequestList.test.ts)
- [apps/mobile/src/features/pull-requests/pullRequestList.ts](apps/mobile/src/features/pull-requests/pullRequestList.ts)
- [apps/mobile/src/features/pull-requests/usePullRequestList.ts](apps/mobile/src/features/pull-requests/usePullRequestList.ts)
- [apps/mobile/src/features/threads/useLinkedPullRequestActions.ts](apps/mobile/src/features/threads/useLinkedPullRequestActions.ts)
- [apps/mobile/src/state/pull-requests.ts](apps/mobile/src/state/pull-requests.ts)
- [apps/web/src/components/RelativeTime.tsx](apps/web/src/components/RelativeTime.tsx)
- [apps/web/src/components/chat/ThreadDetailsControl.tsx](apps/web/src/components/chat/ThreadDetailsControl.tsx)
- [apps/web/src/components/chat/ThreadDetailsPanel.browser.test.tsx](apps/web/src/components/chat/ThreadDetailsPanel.browser.test.tsx)
- [apps/web/src/components/chat/ThreadDetailsPrRow.browser.test.tsx](apps/web/src/components/chat/ThreadDetailsPrRow.browser.test.tsx)
- [apps/web/src/components/chat/ThreadDetailsPrRow.tsx](apps/web/src/components/chat/ThreadDetailsPrRow.tsx)
- [apps/web/src/components/chat/threadDetailsPanelStyles.ts](apps/web/src/components/chat/threadDetailsPanelStyles.ts)
- [apps/web/src/components/pullRequest/PullRequestChecksPopover.tsx](apps/web/src/components/pullRequest/PullRequestChecksPopover.tsx)
- [apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx](apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx)
- [apps/web/src/components/pullRequest/PullRequestGhosts.tsx](apps/web/src/components/pullRequest/PullRequestGhosts.tsx)
- [apps/web/src/components/pullRequest/PullRequestLabelPicker.tsx](apps/web/src/components/pullRequest/PullRequestLabelPicker.tsx)
- [apps/web/src/components/pullRequest/PullRequestListGroups.tsx](apps/web/src/components/pullRequest/PullRequestListGroups.tsx)
- [apps/web/src/components/pullRequest/PullRequestListRow.tsx](apps/web/src/components/pullRequest/PullRequestListRow.tsx)
- [apps/web/src/components/pullRequest/PullRequestReviewerPicker.tsx](apps/web/src/components/pullRequest/PullRequestReviewerPicker.tsx)
- [apps/web/src/components/pullRequest/PullRequestRow.tsx](apps/web/src/components/pullRequest/PullRequestRow.tsx)
- [apps/web/src/components/pullRequest/PullRequestSpeedActions.tsx](apps/web/src/components/pullRequest/PullRequestSpeedActions.tsx)
- [apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx](apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx)
- [apps/web/src/components/pullRequest/PullRequestTimelineTab.browser.test.tsx](apps/web/src/components/pullRequest/PullRequestTimelineTab.browser.test.tsx)
- [apps/web/src/components/pullRequest/PullRequestTimelineTab.tsx](apps/web/src/components/pullRequest/PullRequestTimelineTab.tsx)
- [apps/web/src/components/pullRequest/PullRequestTitleEditor.tsx](apps/web/src/components/pullRequest/PullRequestTitleEditor.tsx)
- [apps/web/src/components/pullRequest/PullRequestsPage.tsx](apps/web/src/components/pullRequest/PullRequestsPage.tsx)
- [apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx](apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx)
- [apps/web/src/components/pullRequest/pullRequestDetail.logic.test.ts](apps/web/src/components/pullRequest/pullRequestDetail.logic.test.ts)
- [apps/web/src/components/pullRequest/pullRequestDetail.logic.ts](apps/web/src/components/pullRequest/pullRequestDetail.logic.ts)
- [apps/web/src/components/pullRequest/pullRequestList.logic.test.ts](apps/web/src/components/pullRequest/pullRequestList.logic.test.ts)
- [apps/web/src/components/pullRequest/pullRequestList.logic.ts](apps/web/src/components/pullRequest/pullRequestList.logic.ts)
- [apps/web/src/components/pullRequest/pullRequestListGroups.logic.ts](apps/web/src/components/pullRequest/pullRequestListGroups.logic.ts)
- [apps/web/src/components/pullRequest/pullRequestListPreferences.ts](apps/web/src/components/pullRequest/pullRequestListPreferences.ts)
- [apps/web/src/components/pullRequest/pullRequestPresentation.tsx](apps/web/src/components/pullRequest/pullRequestPresentation.tsx)
- [apps/web/src/components/pullRequest/pullRequestProjectAssignment.logic.test.ts](apps/web/src/components/pullRequest/pullRequestProjectAssignment.logic.test.ts)
- [apps/web/src/components/pullRequest/pullRequestProjectAssignment.logic.ts](apps/web/src/components/pullRequest/pullRequestProjectAssignment.logic.ts)
- [apps/web/src/components/pullRequest/pullRequestProjectFilter.logic.test.ts](apps/web/src/components/pullRequest/pullRequestProjectFilter.logic.test.ts)
- [apps/web/src/components/pullRequest/pullRequestsRouteSearch.test.ts](apps/web/src/components/pullRequest/pullRequestsRouteSearch.test.ts)
- [apps/web/src/components/pullRequest/usePullRequestActions.browser.test.tsx](apps/web/src/components/pullRequest/usePullRequestActions.browser.test.tsx)
- [apps/web/src/components/pullRequest/usePullRequestActions.ts](apps/web/src/components/pullRequest/usePullRequestActions.ts)
- [apps/web/src/components/pullRequest/usePullRequestDetail.ts](apps/web/src/components/pullRequest/usePullRequestDetail.ts)
- [apps/web/src/components/pullRequest/usePullRequestListView.ts](apps/web/src/components/pullRequest/usePullRequestListView.ts)
- [apps/web/src/components/ui/button.tsx](apps/web/src/components/ui/button.tsx)
- [apps/web/src/components/ui/middle-truncate.browser.test.tsx](apps/web/src/components/ui/middle-truncate.browser.test.tsx)
- [apps/web/src/components/ui/middle-truncate.tsx](apps/web/src/components/ui/middle-truncate.tsx)
- [apps/web/src/routes/_chat.pull-requests.tsx](apps/web/src/routes/_chat.pull-requests.tsx)
- [apps/web/src/state/pullRequests.test.ts](apps/web/src/state/pullRequests.test.ts)
- [apps/web/src/state/pullRequests.ts](apps/web/src/state/pullRequests.ts)
- [packages/client-runtime/src/pullRequestProjectFilter.ts](packages/client-runtime/src/pullRequestProjectFilter.ts)
- [packages/client-runtime/src/threadPullRequestCompatibility.test.ts](packages/client-runtime/src/threadPullRequestCompatibility.test.ts)
- [packages/client-runtime/src/threadPullRequestCompatibility.ts](packages/client-runtime/src/threadPullRequestCompatibility.ts)

</details>



This page provides a comprehensive technical overview of the Pull Request (PR) Review User Interface (UI) within the T3Code system. It details how the pull request list and detail panels are implemented, the routing of PR-related pages, the presentation logic of the UI components, the markdown editor for PR content, PR link previews, and how these components bind to backend pull request services. This UI enables users to browse, review, comment, and interact with pull requests directly inside the T3Code client (`apps/web`), tightly coupled with backend VCS services.

---

## 1. Purpose and Scope

The Pull Request Review UI surfaces git pull request data and actions within the T3Code frontend application. Its core subsystems include:

- **PR List Panel & Filtering:** A filterable list of pull requests fetched across multiple git hosts (`apps/web/src/routes/_chat.pull-requests.tsx`, `apps/web/src/components/pullRequest/pullRequestList.logic.ts`) [apps/web/src/routes/_chat.pull-requests.tsx:30-79]().
- **PR Detail Panel & Tabs:** Comprehensive views (`PullRequestDetailPanel.tsx`) hosting summary, timeline, and code review tabs (`PullRequestSummaryTab.tsx`, `PullRequestTimelineTab.tsx`) [apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx:1-105](), [apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx:1-104]().
- **Thread Link Panels:** Contextual linkage between active agent threads and relevant pull requests (`ThreadPullRequestsPanel.tsx`, `ThreadDetailsPrRow.tsx`) [apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx:1-134](), [apps/web/src/components/chat/ThreadDetailsPrRow.tsx:1-179]().
- **Presentation Logic:** UI mappers representing PR states, merge statuses, check states, review decisions, and labels (`pullRequestPresentation.tsx`) [apps/web/src/components/pullRequest/pullRequestPresentation.tsx:1-222]().
- **Link Previews & Navigation:** Autolinks and link handlers bridging change request URLs to local project environments.
- **Backend Binding:** Reactive data synchronization via Effect-based RPC and atom state management tied to backend pull request environments (`apps/web/src/state/pullRequests.ts`).

Sources:
- `apps/web/src/routes/_chat.pull-requests.tsx:30-79` ()
- `apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx:1-105` ()
- `apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx:1-104` ()
- `apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx:1-134` ()
- `apps/web/src/components/chat/ThreadDetailsPrRow.tsx:1-179` ()
- `apps/web/src/components/pullRequest/pullRequestPresentation.tsx:1-222` ()

---

## 2. Pull Request UI Components and Panels

### 2.1 Pull Request List Panel

The PR list is implemented via the TanStack Router route component `apps/web/src/routes/_chat.pull-requests.tsx` alongside supporting list logic and row definitions (`apps/web/src/components/pullRequest/PullRequestsPage.tsx`, `apps/web/src/components/pullRequest/pullRequestList.logic.ts`) [apps/web/src/routes/_chat.pull-requests.tsx:30-79](), [apps/web/src/components/pullRequest/pullRequestList.logic.ts:1-194]().

- **`PullRequestRow` (`apps/web/src/components/pullRequest/PullRequestRow.tsx`):** Renders individual PR entries with state glyphs, issue numbers, titles, labels, checks popovers, and author information. It includes virtualized list rendering optimizations using legend lists and CSS `content-visibility`.
- **Filtering & Faceting:** The list layer groups pull requests by involvement (authored, review-requested, others), filters by search queries (`q`, `author`, `labels`, `checks`, `review`, `state`), and evaluates multi-environment query targets [apps/web/src/routes/_chat.pull-requests.tsx:30-79](), [apps/web/src/components/pullRequest/pullRequestList.logic.ts:80-126]().

Sources:
- `apps/web/src/routes/_chat.pull-requests.tsx:30-79` ()
- `apps/web/src/components/pullRequest/pullRequestList.logic.ts:80-126` ()

### 2.2 Pull Request Detail Panel & Code Review Tab

The detail panel (`apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx`) presents metadata, tabs, and interactive tools for a selected pull request [apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx:1-167]().

- **Multi-Tab Layout:** Switches between the Summary tab (`PullRequestSummaryTab.tsx`) [apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx:1-104](), Timeline tab (`PullRequestTimelineTab.tsx`) [apps/web/src/components/pullRequest/PullRequestTimelineTab.tsx:1-87](), and Code review tabs.
- **Markdown Editing:** `PullRequestMarkdownEditor` supports inline editing of description bodies and review comments with preview toggles [apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx:94-100]() and task lists [apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx:90-91]().
- **Thread Link Integration:** `ThreadPullRequestsPanel.tsx` and `ThreadDetailsPrRow.tsx` embed PR summaries directly into chat thread sidebars, allowing quick drag-and-drop actions (`COMPOSER_PULL_REQUEST_DRAG_TYPE`) and action runners (`usePullRequestActionRunner`) [apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx:1-134](), [apps/web/src/components/chat/ThreadDetailsPrRow.tsx:1-179]().

Sources:
- `apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx:1-167` ()
- `apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx:1-104` ()
- `apps/web/src/components/pullRequest/PullRequestTimelineTab.tsx:1-87` ()
- `apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx:1-134` ()
- `apps/web/src/components/chat/ThreadDetailsPrRow.tsx:1-179` ()

---

## 3. Presentation Logic and UI Primitives

### 3.1 Status and State Presentation

State mappers convert raw backend enums into semantic UI presentation elements (`apps/web/src/components/pullRequest/pullRequestPresentation.tsx`) [apps/web/src/components/pullRequest/pullRequestPresentation.tsx:1-222]():
- **`resolvePullRequestState`:** Resolves open, draft, merged, or closed states into standardized icons and tone classes [apps/web/src/components/pullRequest/pullRequestPresentation.tsx:116-122]().
- **`PullRequestReviewDecisionGlyph`:** Renders review verdicts (`approved`, `changes-requested`, `review-required`) with dedicated styling [apps/web/src/components/pullRequest/pullRequestPresentation.tsx:76-113]().
- **`PullRequestLabelChip`:** Renders dynamic repository labels with custom hex color washes and description tooltips [apps/web/src/components/pullRequest/pullRequestPresentation.tsx:40-74]().

Sources:
- `apps/web/src/components/pullRequest/pullRequestPresentation.tsx:40-122` ()

### 3.2 Actions, Checkout Commands, and Logic

- **`resolvePullRequestPrimaryControl` (`apps/web/src/components/pullRequest/pullRequestDetail.logic.ts`):** Determines the primary action control to render in the header (e.g., `"merge"`, `"resolve"`, `"ready"`, `"enable-auto-merge"`, `"auto-merge-armed"`) based on mergeability, checks state, and draft flags [apps/web/src/components/pullRequest/pullRequestDetail.logic.ts:94-120]().
- **`pullRequestCheckoutCommand`:** Generates host-specific CLI commands (e.g., `gh pr checkout`, `glab mr checkout`) for terminal execution, properly escaping shell metacharacters [apps/web/src/components/pullRequest/pullRequestDetail.logic.ts:122-132]().

Sources:
- `apps/web/src/components/pullRequest/pullRequestDetail.logic.ts:94-132` ()

---

## 4. Backend Integration and State Management

The UI communicates with backend services through Effect-based query atoms and reactive hooks (`apps/web/src/state/pullRequests.ts`):
- **Queries & Mutations:** List queries (`usePullRequestHostList`), PR detail views (`usePullRequestDetail`), and review comments are synchronized via reactive environment query hooks [apps/web/src/components/chat/ThreadDetailsPrRow.tsx:128-146]().
- **Live Refreshes:** Subscription atoms and `useLiveRefresh` hooks poll or listen for VCS events to keep check statuses, timelines, and diff metrics up-to-date [apps/web/src/components/chat/ThreadDetailsPrRow.tsx:154-167]().
- **Service Layering:** Actions execute through `usePullRequestActionRunner` which dispatches commands down through environment RPC boundaries to backend git workflow and provider services.

Sources:
- `apps/web/src/components/chat/ThreadDetailsPrRow.tsx:128-177` ()

---

## 5. Diagrams

### 5.1 Natural Language to Code Entity Mapping: Pull Request UI Architecture

Title: "PullRequestReviewUI Architecture and Code Mapping"

```mermaid
graph TD;
  "PullRequestReviewUI" -->|"Route Handler"| Route["_chat.pull-requests.tsx"]
  Route -->|"Page Component"| Page["PullRequestsPage.tsx"]
  Page -->|"List Logic"| ListLogic["pullRequestList.logic.ts"]
  Page -->|"Detail Container"| DetailPanel["PullRequestDetailPanel.tsx"]
  DetailPanel -->|"Summary Tab"| SummaryTab["PullRequestSummaryTab.tsx"]
  DetailPanel -->|"Timeline Tab"| TimelineTab["PullRequestTimelineTab.tsx"]
  DetailPanel -->|"Thread Link Panel"| ThreadPanel["ThreadPullRequestsPanel.tsx"]
  DetailPanel -->|"Detail Logic"| DetailLogic["pullRequestDetail.logic.ts"]
  DetailPanel -->|"Presentation Mappers"| Presentation["pullRequestPresentation.tsx"]

  classDef default stroke:#000,stroke-width:1px,fill:none;
  class Route,Page,ListLogic,DetailPanel,SummaryTab,TimelineTab,ThreadPanel,DetailLogic,Presentation default;
```

Sources:
- `apps/web/src/routes/_chat.pull-requests.tsx:30-79` ()
- `apps/web/src/components/pullRequest/PullRequestsPage.tsx:1-120` ()
- `apps/web/src/components/pullRequest/pullRequestList.logic.ts:1-194` ()
- `apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx:1-105` ()
- `apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx:1-104` ()
- `apps/web/src/components/pullRequest/PullRequestTimelineTab.tsx:1-87` ()
- `apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx:1-134` ()
- `apps/web/src/components/pullRequest/pullRequestDetail.logic.ts:94-132` ()
- `apps/web/src/components/pullRequest/pullRequestPresentation.tsx:40-122` ()

### 5.2 Data Flow and RPC Interaction for PR Actions

Title: "PullRequestAction Data Flow Sequence"

```mermaid
sequenceDiagram
  participant User as "User"
  participant UI as "PullRequestDetailPanel.tsx"
  participant Logic as "pullRequestDetail.logic.ts"
  participant Runner as "usePullRequestActionRunner"
  participant Query as "useEnvironmentQuerySelector"

  User->>UI: "Click Primary Action Button"
  UI->>Logic: "resolvePullRequestPrimaryControl()"
  Logic->>Runner: "Perform Action Mutation"
  Runner->>Query: "Refresh Checks & Detail Atoms"
  Query-->>UI: "Invalidate Query & Update View"

  classDef default stroke:#000,stroke-width:1px,fill:none;
  class UI,Logic,Runner,Query default;
```

Sources:
- `apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx:1-167` ()
- `apps/web/src/components/pullRequest/pullRequestDetail.logic.ts:94-120` ()
- `apps/web/src/components/chat/ThreadDetailsPrRow.tsx:128-177` ()

---

## 6. Summary Table of Key Files and Components

| File / Component Path | Responsibilities | Key Functions & Classes |
|-----------------------|------------------|-------------------------|
| `apps/web/src/routes/_chat.pull-requests.tsx` [apps/web/src/routes/_chat.pull-requests.tsx:30-79]() | PR list route validation and search parameter parsing | `Route`, `pullRequestSearchLabels` |
| `apps/web/src/components/pullRequest/PullRequestsPage.tsx` [apps/web/src/components/pullRequest/PullRequestsPage.tsx:1-120]() | Main PR page container, filtering, and stats refreshing | `PullRequestsPage` |
| `apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx` [apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx:1-105]() | Main container for PR details, tabs, and header controls | `PullRequestDetailPanel` |
| `apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx` [apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx:1-104]() | Summary tab rendering conversation items, comments, and description editors | `PullRequestSummaryTab`, `CommentIdentity` |
| `apps/web/src/components/pullRequest/PullRequestTimelineTab.tsx` [apps/web/src/components/pullRequest/PullRequestTimelineTab.tsx:1-87]() | Chronological event timeline tab for PR activities and commits | `PullRequestTimelineTab` |
| `apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx` [apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx:1-134]() | Thread sidebar panel displaying linked pull requests and drag-and-drop contexts | `ThreadPullRequestsPanel`, `LinkRowImpl` |
| `apps/web/src/components/pullRequest/pullRequestDetail.logic.ts` [apps/web/src/components/pullRequest/pullRequestDetail.logic.ts:94-132]() | Pure domain logic for primary controls, merge methods, and checkout commands | `resolvePullRequestPrimaryControl`, `pullRequestCheckoutCommand` |
| `apps/web/src/components/pullRequest/pullRequestPresentation.tsx` [apps/web/src/components/pullRequest/pullRequestPresentation.tsx:1-222]() | State mappers, labels, and review decision presentation helpers | `resolvePullRequestState`, `PullRequestLabelChip` |

Sources:
- `apps/web/src/routes/_chat.pull-requests.tsx:30-79` ()
- `apps/web/src/components/pullRequest/PullRequestsPage.tsx:1-120` ()
- `apps/web/src/components/pullRequest/PullRequestDetailPanel.tsx:1-105` ()
- `apps/web/src/components/pullRequest/PullRequestSummaryTab.tsx:1-104` ()
- `apps/web/src/components/pullRequest/PullRequestTimelineTab.tsx:1-87` ()
- `apps/web/src/components/pullRequest/ThreadPullRequestsPanel.tsx:1-134` ()
- `apps/web/src/components/pullRequest/pullRequestDetail.logic.ts:94-132` ()
- `apps/web/src/components/pullRequest/pullRequestPresentation.tsx:1-222` ()

---

