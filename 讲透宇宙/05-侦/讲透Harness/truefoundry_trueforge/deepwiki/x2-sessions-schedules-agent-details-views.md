<!-- source: DeepWiki mcp.deepwiki.com · repo truefoundry/trueforge · extra page Sessions, Schedules & Agent Details Views · fetched 2026-11-13 -->

# Sessions, Schedules & Agent Details Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/move-metrics-filter.md](.changeset/move-metrics-filter.md)
- [packages/trueforge-ui/src/atoms/MessageTimestamp.tsx](packages/trueforge-ui/src/atoms/MessageTimestamp.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentDetailsPage.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentDetailsPage.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentDetailsTabs.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentDetailsTabs.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentMetricCard.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentMetricCard.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentMetricsView.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentMetricsView.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentSessionEventTimeline.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentSessionEventTimeline.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentSessionEventTimelineChart.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentSessionEventTimelineChart.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentSessionMetricsStrip.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentSessionMetricsStrip.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentSessionTimelineTooltip.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentSessionTimelineTooltip.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentSessions.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentSessions.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentSessionsFilters.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentSessionsFilters.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/types.ts](packages/trueforge-ui/src/atoms/agent-details/types.ts)
- [packages/trueforge-ui/src/atoms/draft/AgentCustomParametersEditor.tsx](packages/trueforge-ui/src/atoms/draft/AgentCustomParametersEditor.tsx)
- [packages/trueforge-ui/src/atoms/draft/AgentModelConfigModal.tsx](packages/trueforge-ui/src/atoms/draft/AgentModelConfigModal.tsx)
- [packages/trueforge-ui/src/atoms/draft/AgentModelEditorContent.tsx](packages/trueforge-ui/src/atoms/draft/AgentModelEditorContent.tsx)
- [packages/trueforge-ui/src/atoms/draft/AgentModelSettingsContent.tsx](packages/trueforge-ui/src/atoms/draft/AgentModelSettingsContent.tsx)
- [packages/trueforge-ui/src/atoms/draft/DraftComposerSections.tsx](packages/trueforge-ui/src/atoms/draft/DraftComposerSections.tsx)
- [packages/trueforge-ui/src/atoms/draft/DraftModelCatalogPanel.tsx](packages/trueforge-ui/src/atoms/draft/DraftModelCatalogPanel.tsx)
- [packages/trueforge-ui/src/atoms/draft/modelSearch.ts](packages/trueforge-ui/src/atoms/draft/modelSearch.ts)
- [packages/trueforge-ui/src/atoms/lib/selectClasses.ts](packages/trueforge-ui/src/atoms/lib/selectClasses.ts)
- [packages/trueforge-ui/src/atoms/primitives/DropdownMenu.tsx](packages/trueforge-ui/src/atoms/primitives/DropdownMenu.tsx)
- [packages/trueforge-ui/src/atoms/primitives/IconButton.tsx](packages/trueforge-ui/src/atoms/primitives/IconButton.tsx)
- [packages/trueforge-ui/src/containers/AgentMetricsContainer.tsx](packages/trueforge-ui/src/containers/AgentMetricsContainer.tsx)
- [packages/trueforge-ui/src/containers/ToolApprovalContainer.tsx](packages/trueforge-ui/src/containers/ToolApprovalContainer.tsx)
- [packages/trueforge-ui/src/containers/ToolCallContainer.tsx](packages/trueforge-ui/src/containers/ToolCallContainer.tsx)
- [packages/trueforge-ui/src/icons/IconRegistry.tsx](packages/trueforge-ui/src/icons/IconRegistry.tsx)
- [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/schedules/scheduleServer.ts](packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/schedules/scheduleServer.ts)
- [packages/trueforge-ui/src/server/types.ts](packages/trueforge-ui/src/server/types.ts)
- [packages/trueforge-ui/src/utils/buildSessionTimelineSegments.ts](packages/trueforge-ui/src/utils/buildSessionTimelineSegments.ts)
- [packages/trueforge-ui/src/utils/sessionDisplayFormat.ts](packages/trueforge-ui/src/utils/sessionDisplayFormat.ts)
- [packages/trueforge-ui/src/utils/sessionEventTimeline.ts](packages/trueforge-ui/src/utils/sessionEventTimeline.ts)
- [packages/trueforge-ui/src/utils/sessionEventTimelineChart.ts](packages/trueforge-ui/src/utils/sessionEventTimelineChart.ts)
- [packages/trueforge-ui/src/utils/sessionShareUrl.ts](packages/trueforge-ui/src/utils/sessionShareUrl.ts)
- [packages/trueforge-ui/test/atoms/AgentDetailsPage.test.tsx](packages/trueforge-ui/test/atoms/AgentDetailsPage.test.tsx)
- [packages/trueforge-ui/test/atoms/AgentMetricsContainer.test.tsx](packages/trueforge-ui/test/atoms/AgentMetricsContainer.test.tsx)
- [packages/trueforge-ui/test/atoms/AgentSessionEventTimelineChart.test.tsx](packages/trueforge-ui/test/atoms/AgentSessionEventTimelineChart.test.tsx)
- [packages/trueforge-ui/test/atoms/AgentSessionMetricsStrip.test.tsx](packages/trueforge-ui/test/atoms/AgentSessionMetricsStrip.test.tsx)
- [packages/trueforge-ui/test/atoms/draft/AgentModelEditorContent.test.tsx](packages/trueforge-ui/test/atoms/draft/AgentModelEditorContent.test.tsx)
- [packages/trueforge-ui/test/atoms/draft/DraftComposerSections.test.tsx](packages/trueforge-ui/test/atoms/draft/DraftComposerSections.test.tsx)
- [packages/trueforge-ui/test/atoms/primitives/DropdownMenu.test.tsx](packages/trueforge-ui/test/atoms/primitives/DropdownMenu.test.tsx)
- [packages/trueforge-ui/test/containers/ToolApprovalContainer.test.tsx](packages/trueforge-ui/test/containers/ToolApprovalContainer.test.tsx)
- [packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/scheduleServer.test.ts](packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/scheduleServer.test.ts)
- [packages/trueforge-ui/test/utils/sessionAgentDetails.test.ts](packages/trueforge-ui/test/utils/sessionAgentDetails.test.ts)
- [packages/trueforge-ui/test/utils/sessionEventTimeline.test.ts](packages/trueforge-ui/test/utils/sessionEventTimeline.test.ts)

</details>



This page covers the implementation and architecture of the sessions browser, agent details views, schedule management systems, tool approval and tool call containers, and shared UI primitives within the `trueforge-ui` package.

---

## 1. Sessions Browser & Timeline Subsystem

The sessions browser provides a dual-pane or single-pane list view of agent sessions and historical executions. It interacts with the session server endpoints via `useAgentSessionsServer()` to list, paginate, and inspect session event timelines `[packages/trueforge-ui/src/atoms/agent-details/AgentSessions.tsx:34-36]()`.

### Session State Synchronization & Routing

The component relies on URL state synchronization via `useSessionShareSearch()` and `writeSessionShareSearch()` to preserve active session IDs, filters, and timestamps across page reloads `[packages/trueforge-ui/src/utils/sessionShareUrl.ts:93-112]()`. When an agent ID constraint is provided (`agentId?: string`), the session list locks to that specific agent; otherwise, it operates as a global session browser `[packages/trueforge-ui/src/atoms/agent-details/types.ts:14-21]()`.

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["GlobalSessionsBrowser"] --> B["SelectSessionEntry"]
    C["AgentSpecificSessions"] --> B
  end

  subgraph "Code Entity Space"
    B --> D["updateShareSearch() packages/trueforge-ui/src/atoms/agent-details/AgentSessions.tsx:156"]
    D --> E["sessionsServer.listSessions() packages/trueforge-ui/src/atoms/agent-details/AgentSessions.tsx:74"]
    E --> F["drainListPages() packages/trueforge-ui/src/atoms/agent-details/AgentSessions.tsx:127"]
    F --> G["setDetailEvents() packages/trueforge-ui/src/atoms/agent-details/AgentSessions.tsx:139"]
  end
```

Sources:
- `packages/trueforge-ui/src/atoms/agent-details/AgentSessions.tsx`: [34-168]()
- `packages/trueforge-ui/src/utils/sessionShareUrl.ts`: [93-144]()
- `packages/trueforge-ui/src/atoms/agent-details/types.ts`: [14-21]()

---

## 2. Agent Details Tabs, Overview & Metrics Views

An agent's detail view aggregates configurations, performance metrics, code snippets, and execution histories into tabbed navigation via `AgentDetailsTabs` `[packages/trueforge-ui/src/atoms/agent-details/AgentDetailsTabs.tsx:15-50]()`.

### Key Components & Data Flow

- **`AgentDetailsHeader`**: Renders breadcrumbs, the active agent name, and quick actions including session resumption and spec editing `[packages/trueforge-ui/src/atoms/agent-details/types.ts:37-55]()`.
- **`AgentMetricsView`**: Renders feature metric cards (`AgentMetricCard`), aggregate statistics (`AgentMetricStatistics`), and performance charts filtered by configurable time ranges (`SessionTimeRange`) `[packages/trueforge-ui/src/atoms/agent-details/AgentMetricsView.tsx:34-138]()`.

| Component / Type | Role | Key File Pointer |
| :--- | :--- | :--- |
| `AgentDetailsPageProps` | Defines top-level props binding the view to an `agentId`. | `packages/trueforge-ui/src/atoms/agent-details/types.ts:86-88` |
| `AgentMetricsViewProps` | Manages meters, error states, and time range selection for metrics. | `packages/trueforge-ui/src/atoms/agent-details/types.ts:124-133` |
| `AgentDetailsTabsProps` | Controls tab activation (`overview`, `sessions`, `schedules`, `code`, `metrics`). | `packages/trueforge-ui/src/atoms/agent-details/types.ts:96-102` |

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["AgentDetailsPageContainer"] --> B["SelectMetricsTab"]
    B --> C["AgentMetricsContainer"]
  end

  subgraph "Code Entity Space"
    C --> D["AgentMetricsView packages/trueforge-ui/src/atoms/agent-details/AgentMetricsView.tsx:110"]
    D --> E["AgentMetricStatistics packages/trueforge-ui/src/atoms/agent-details/AgentMetricsView.tsx:34"]
    D --> F["AgentMetricCard packages/trueforge-ui/src/atoms/agent-details/AgentMetricsView.tsx:167"]
    D --> G["AgentMetricsTimeRangeFilter packages/trueforge-ui/src/atoms/agent-details/AgentMetricsView.tsx:137"]
  end
```

Sources:
- `packages/trueforge-ui/src/atoms/agent-details/AgentMetricsView.tsx`: [34-173]()
- `packages/trueforge-ui/src/atoms/agent-details/AgentDetailsTabs.tsx`: [15-50]()
- `packages/trueforge-ui/src/atoms/agent-details/types.ts`: [86-157]()

---

## 3. Schedules & Cadence Editor

The schedules subsystem permits recurring execution of agents based on cron expressions or calendar cadences. 

### Cadence & Form Validation

The schedule form fields and cadence utilities parse user inputs into valid server-consumable schedule objects. When rendered within the agent details page via `SchedulesPage`, schedule management binds directly to the active `agentId` `[packages/trueforge-ui/src/atoms/agent-details/AgentDetailsPage.tsx:130-130]()`.

Sources:
- `packages/trueforge-ui/src/atoms/agent-details/AgentDetailsPage.tsx`: [129-131]()

---

## 4. Tool Approval & Tool Call Containers

When agents invoke sensitive tools (e.g., shell execution, filesystem writes, or MCP tools), the UI halts execution and presents an interactive prompt via `ToolApprovalContainer` and `ToolCallContainer`.

### Tool Call Processing Pipeline

`ToolApprovalContainer` and `ToolCallContainer` handle validating user selections, parsing arguments, and submitting asynchronous user decisions back to the agent session thread.

```typescript
const onReasonSubmit = useCallback(() => {
  const reason = denialReason.trim();
  if (!reason) {
    setShowReasonError(true);
    return;
  }
  if (selectedDenyOptionId) {
    onSelectOption(selectedDenyOptionId, reason);
    onDenyOptionChange(null);
  }
}, [denialReason, onDenyOptionChange, onSelectOption, selectedDenyOptionId]);
```
*(Cited from `packages/trueforge-ui/src/containers/ToolApprovalContainer.tsx:73-83`)*

Sources:
- `packages/trueforge-ui/src/containers/ToolApprovalContainer.tsx`: [28-99]()
- `packages/trueforge-ui/src/containers/ToolCallContainer.tsx`: [61-110]()
- `packages/trueforge-ui/test/containers/ToolApprovalContainer.test.tsx`: [101-161]()

---

## 5. Shared UI Primitives & Renderers

The UI package includes robust primitives for dropdown menus, icons, and structural scaffolding.

### Dropdown Menu Primitive (`DropdownMenu.tsx`)
`DropdownMenu` implements portals (`themePortalRoot`), keyboard navigation (`ArrowDown`, `ArrowUp`, `Escape`, `Home`, `End`), and outside-click dismissal for popover menus `[packages/trueforge-ui/src/atoms/primitives/DropdownMenu.tsx:21-185]()`.

### Icon Registry (`IconRegistry.tsx`)
Icons are dynamically resolved through a centralized registry supporting Lucide icons alongside custom SVG registrations `[packages/trueforge-ui/src/icons/IconRegistry.tsx:100-212]()`.

Sources:
- `packages/trueforge-ui/src/atoms/primitives/DropdownMenu.tsx`: [21-185]()
- `packages/trueforge-ui/src/icons/IconRegistry.tsx`: [100-212]()

---

