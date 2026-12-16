<!-- source: DeepWiki mcp.deepwiki.com · repo windmill-labs/windmill · page 4 Frontend Application · fetched 2026-11-13 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-769074e9bebb76bbfc83aa92269f1acc1cdef2fc394c3f0cafe40518604d727f.json](backend/.sqlx/query-769074e9bebb76bbfc83aa92269f1acc1cdef2fc394c3f0cafe40518604d727f.json)
- [backend/.sqlx/query-9724f8493bba07ffd480c71d65be1b3f5b18fde66d33f33c7c3136452c20d4eb.json](backend/.sqlx/query-9724f8493bba07ffd480c71d65be1b3f5b18fde66d33f33c7c3136452c20d4eb.json)
- [backend/.sqlx/query-cb26dc8e09c0525963c3d9d316e6cf0437c4efcdeae45fba0f240fc1175bf003.json](backend/.sqlx/query-cb26dc8e09c0525963c3d9d316e6cf0437c4efcdeae45fba0f240fc1175bf003.json)
- [backend/.sqlx/query-d61e8523269a26051079b0ee837bf33c1ce2e063aaf80fd155dbbbf99eb2fab3.json](backend/.sqlx/query-d61e8523269a26051079b0ee837bf33c1ce2e063aaf80fd155dbbbf99eb2fab3.json)
- [backend/.sqlx/query-ef57c1622cc57e4485ffe086dd55f62df8b7f510b4c478818ff8ab1a11d7d5ea.json](backend/.sqlx/query-ef57c1622cc57e4485ffe086dd55f62df8b7f510b4c478818ff8ab1a11d7d5ea.json)
- [backend/.sqlx/query-f47cafb6e9a6ec58ccafb06cf5e806e3fe749119214863b9111b58fff0bb9583.json](backend/.sqlx/query-f47cafb6e9a6ec58ccafb06cf5e806e3fe749119214863b9111b58fff0bb9583.json)
- [backend/.sqlx/query-f58e4b99894ae1f68cffbfe8b1fede29fa418a9ca9fda02cc10dec639f042d21.json](backend/.sqlx/query-f58e4b99894ae1f68cffbfe8b1fede29fa418a9ca9fda02cc10dec639f042d21.json)
- [backend/migrations/20260228000000_v2_job_completed_failure_index.down.sql](backend/migrations/20260228000000_v2_job_completed_failure_index.down.sql)
- [backend/migrations/20260228000000_v2_job_completed_failure_index.up.sql](backend/migrations/20260228000000_v2_job_completed_failure_index.up.sql)
- [backend/windmill-api-inputs/src/lib.rs](backend/windmill-api-inputs/src/lib.rs)
- [backend/windmill-api-integration-tests/tests/concurrency_groups.rs](backend/windmill-api-integration-tests/tests/concurrency_groups.rs)
- [backend/windmill-api-integration-tests/tests/inputs.rs](backend/windmill-api-integration-tests/tests/inputs.rs)
- [backend/windmill-api-jobs/src/concurrency_groups.rs](backend/windmill-api-jobs/src/concurrency_groups.rs)
- [backend/windmill-api-jobs/src/query.rs](backend/windmill-api-jobs/src/query.rs)
- [backend/windmill-api-jobs/src/types.rs](backend/windmill-api-jobs/src/types.rs)
- [backend/windmill-common/tests/billing_workspace.rs](backend/windmill-common/tests/billing_workspace.rs)
- [frontend/src/lib/components/BatchLoadProgress.svelte](frontend/src/lib/components/BatchLoadProgress.svelte)
- [frontend/src/lib/components/ConcurrentJobsChart.svelte](frontend/src/lib/components/ConcurrentJobsChart.svelte)
- [frontend/src/lib/components/JobStatus.svelte](frontend/src/lib/components/JobStatus.svelte)
- [frontend/src/lib/components/LightweightResourcePicker.svelte](frontend/src/lib/components/LightweightResourcePicker.svelte)
- [frontend/src/lib/components/RunChart.svelte](frontend/src/lib/components/RunChart.svelte)
- [frontend/src/lib/components/RunsPage.svelte](frontend/src/lib/components/RunsPage.svelte)
- [frontend/src/lib/components/apps/components/display/AppChartJsV2.svelte](frontend/src/lib/components/apps/components/display/AppChartJsV2.svelte)
- [frontend/src/lib/components/apps/components/display/AppRecomputeAll.svelte](frontend/src/lib/components/apps/components/display/AppRecomputeAll.svelte)
- [frontend/src/lib/components/apps/components/display/charts/AppAgCharts.svelte](frontend/src/lib/components/apps/components/display/charts/AppAgCharts.svelte)
- [frontend/src/lib/components/apps/components/display/table/AppAggridInfiniteTableEe.svelte](frontend/src/lib/components/apps/components/display/table/AppAggridInfiniteTableEe.svelte)
- [frontend/src/lib/components/apps/components/display/table/AppAggridTableEe.svelte](frontend/src/lib/components/apps/components/display/table/AppAggridTableEe.svelte)
- [frontend/src/lib/components/apps/components/display/table/SyncColumnDefs.svelte](frontend/src/lib/components/apps/components/display/table/SyncColumnDefs.svelte)
- [frontend/src/lib/components/apps/components/inputs/AppCheckbox.svelte](frontend/src/lib/components/apps/components/inputs/AppCheckbox.svelte)
- [frontend/src/lib/components/apps/components/inputs/AppSelectStep.svelte](frontend/src/lib/components/apps/components/inputs/AppSelectStep.svelte)
- [frontend/src/lib/components/apps/components/inputs/AppUserResource.svelte](frontend/src/lib/components/apps/components/inputs/AppUserResource.svelte)
- [frontend/src/lib/components/apps/editor/componentsPanel/ComponentList.svelte](frontend/src/lib/components/apps/editor/componentsPanel/ComponentList.svelte)
- [frontend/src/lib/components/apps/editor/contextPanel/DebugPanel.svelte](frontend/src/lib/components/apps/editor/contextPanel/DebugPanel.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/ComponentPanelDataSource.svelte](frontend/src/lib/components/apps/editor/settingsPanel/ComponentPanelDataSource.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/EventHandlers.svelte](frontend/src/lib/components/apps/editor/settingsPanel/EventHandlers.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/GridAgChartsLicenseKe.svelte](frontend/src/lib/components/apps/editor/settingsPanel/GridAgChartsLicenseKe.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/inputEditor/EvalV2InputEditor.svelte](frontend/src/lib/components/apps/editor/settingsPanel/inputEditor/EvalV2InputEditor.svelte)
- [frontend/src/lib/components/chartjs-wrappers/timeTicks.test.ts](frontend/src/lib/components/chartjs-wrappers/timeTicks.test.ts)
- [frontend/src/lib/components/chartjs-wrappers/timeTicks.ts](frontend/src/lib/components/chartjs-wrappers/timeTicks.ts)
- [frontend/src/lib/components/copilot/chat/AiChatLayout.svelte](frontend/src/lib/components/copilot/chat/AiChatLayout.svelte)
- [frontend/src/lib/components/copilot/chat/global/gate.ts](frontend/src/lib/components/copilot/chat/global/gate.ts)
- [frontend/src/lib/components/runs/BatchReRunOptionsPane.svelte](frontend/src/lib/components/runs/BatchReRunOptionsPane.svelte)
- [frontend/src/lib/components/runs/JobDetailFieldConfig.ts](frontend/src/lib/components/runs/JobDetailFieldConfig.ts)
- [frontend/src/lib/components/runs/JobDetailHeader.svelte](frontend/src/lib/components/runs/JobDetailHeader.svelte)
- [frontend/src/lib/components/runs/JobRunsPreview.svelte](frontend/src/lib/components/runs/JobRunsPreview.svelte)
- [frontend/src/lib/components/runs/JobStatusIcon.svelte](frontend/src/lib/components/runs/JobStatusIcon.svelte)
- [frontend/src/lib/components/runs/RunRow.svelte](frontend/src/lib/components/runs/RunRow.svelte)
- [frontend/src/lib/components/runs/RunsTable.svelte](frontend/src/lib/components/runs/RunsTable.svelte)
- [frontend/src/lib/components/runs/jobsWindowScan.test.ts](frontend/src/lib/components/runs/jobsWindowScan.test.ts)
- [frontend/src/lib/components/runs/jobsWindowScan.ts](frontend/src/lib/components/runs/jobsWindowScan.ts)
- [frontend/src/lib/components/runs/rerunResolution.svelte.ts](frontend/src/lib/components/runs/rerunResolution.svelte.ts)
- [frontend/src/lib/components/runs/runsFilter.ts](frontend/src/lib/components/runs/runsFilter.ts)
- [frontend/src/lib/components/runs/useJobsLoader.svelte.ts](frontend/src/lib/components/runs/useJobsLoader.svelte.ts)
- [frontend/src/lib/components/sessions/PageListView.svelte](frontend/src/lib/components/sessions/PageListView.svelte)
- [frontend/src/lib/components/sessions/SessionsBetaBanner.svelte](frontend/src/lib/components/sessions/SessionsBetaBanner.svelte)
- [frontend/src/lib/components/settings/PremiumInfo.svelte](frontend/src/lib/components/settings/PremiumInfo.svelte)
- [frontend/src/lib/components/sidebar/MenuButton.svelte](frontend/src/lib/components/sidebar/MenuButton.svelte)
- [frontend/src/lib/components/sidebar/MenuLink.svelte](frontend/src/lib/components/sidebar/MenuLink.svelte)
- [frontend/src/lib/components/sidebar/SidebarContent.svelte](frontend/src/lib/components/sidebar/SidebarContent.svelte)
- [frontend/src/lib/components/sidebar/SidebarUsage.svelte](frontend/src/lib/components/sidebar/SidebarUsage.svelte)
- [frontend/src/lib/components/sidebar/UserMenu.svelte](frontend/src/lib/components/sidebar/UserMenu.svelte)
- [frontend/src/lib/components/sidebar/WorkspaceMenu.svelte](frontend/src/lib/components/sidebar/WorkspaceMenu.svelte)
- [frontend/src/lib/components/sidebar/changelogs.ts](frontend/src/lib/components/sidebar/changelogs.ts)
- [frontend/src/lib/components/splitPanes/AnimatedPane.svelte](frontend/src/lib/components/splitPanes/AnimatedPane.svelte)
- [frontend/src/lib/components/wizards/AgChartWizard.svelte](frontend/src/lib/components/wizards/AgChartWizard.svelte)
- [frontend/src/lib/components/wizards/AgGridWizard.svelte](frontend/src/lib/components/wizards/AgGridWizard.svelte)
- [frontend/src/lib/components/wizards/ChartJSWizard.svelte](frontend/src/lib/components/wizards/ChartJSWizard.svelte)
- [frontend/src/lib/components/wizards/DBExplorerWizard.svelte](frontend/src/lib/components/wizards/DBExplorerWizard.svelte)
- [frontend/src/lib/components/wizards/PlotlyWizard.svelte](frontend/src/lib/components/wizards/PlotlyWizard.svelte)
- [frontend/src/lib/navigation.test.ts](frontend/src/lib/navigation.test.ts)
- [frontend/src/lib/navigation.ts](frontend/src/lib/navigation.ts)
- [frontend/src/lib/stores.ts](frontend/src/lib/stores.ts)
- [frontend/src/lib/svelte5UtilsKit.svelte.ts](frontend/src/lib/svelte5UtilsKit.svelte.ts)
- [frontend/src/lib/utils.test.ts](frontend/src/lib/utils.test.ts)
- [frontend/src/lib/utils.ts](frontend/src/lib/utils.ts)
- [frontend/src/routes/(root)/(logged)/+layout.svelte](frontend/src/routes/(root)/(logged)/+layout.svelte)
- [frontend/src/routes/(root)/(logged)/apps/add/+page.svelte](frontend/src/routes/(root)/(logged)/apps/add/+page.svelte)
- [frontend/src/routes/(root)/(logged)/global_drafts/+page.svelte](frontend/src/routes/(root)/(logged)/global_drafts/+page.svelte)
- [frontend/src/routes/(root)/(logged)/runs/[...path]/+page.svelte](frontend/src/routes/(root)/(logged)/runs/[...path]/+page.svelte)

</details>



## Purpose and Scope

The Frontend Application is Windmill’s web-based user interface, implemented as a SvelteKit application utilizing Svelte 5 runes and modern reactive patterns [frontend/src/routes/(root)/(logged)/+layout.svelte:1-154](). It provides a comprehensive, IDE-like workspace environment for authoring scripts, orchestrating flows, building low-code applications, managing workspace resources, and monitoring execution logs and jobs.

As a parent overview page, this document outlines the high-level architecture, routing structure, layout management, and state handling. For detailed technical specifications on specific subsystems, refer to the following child pages:
- [Script and Flow Builders](#4.1)
- [App Editor](#4.2)
- [Schema and Forms System](#4.3)
- [Job Results and Visualization](#4.4)
- [Design System and Shared UI](#4.5)
- [Settings and Admin UI](#4.6)

Sources: [frontend/src/routes/(root)/(logged)/+layout.svelte:1-154](), [frontend/package.json:1-25]()

---

## Architecture and Routing Structure

The frontend leverages SvelteKit’s file-based routing mechanism inside the `frontend/src/routes/` directory. Authenticated workspaces and core tools operate primarily under the logged-in layout group `(root)/(logged)/`, which provides global context, session management, and persistent chrome [frontend/src/routes/(root)/(logged)/+layout.svelte:1-154]().

Title: Frontend Routing and Layout Architecture

```mermaid
graph TB
    subgraph "SvelteKit Routes"
        ROOT["src/routes/(root)/(logged)/+layout.svelte"]
        RUNSROUTE["src/routes/(root)/(logged)/runs/[...path]/+page.svelte"]
        APPSEG["App / Script / Flow Editor Routes"]
    end

    subgraph "Navigation and Layout"
        SIDEBAR["SidebarContent.svelte"]
        WORKSPACE_MENU["WorkspaceMenu.svelte"]
        NAV_PAGES["navPages.ts"]
    end

    subgraph "Core UI Components"
        RUNS_PAGE["RunsPage.svelte"]
        RUNS_TABLE["RunsTable.svelte"]
        RUN_ROW["RunRow.svelte"]
    end

    ROOT --> SIDEBAR
    SIDEBAR --> WORKSPACE_MENU
    SIDEBAR --> NAV_PAGES
    ROOT --> RUNSROUTE
    RUNSROUTE --> RUNS_PAGE
    RUNS_PAGE --> RUNS_TABLE
    RUNS_TABLE --> RUN_ROW
```

The top-level logged-in layout (`frontend/src/routes/(root)/(logged)/+layout.svelte`) initializes global state resources, usage counters, enterprise licensing flags, and session persistence [frontend/src/routes/(root)/(logged)/+layout.svelte:141-154](). The application sidebar (`frontend/src/lib/components/sidebar/SidebarContent.svelte`) renders navigation items defined in workspace route registries and coordinates native trigger menus [frontend/src/lib/components/sidebar/SidebarContent.svelte:77-100]().

Sources: [frontend/src/routes/(root)/(logged)/+layout.svelte:1-154](), [frontend/src/lib/components/sidebar/SidebarContent.svelte:77-100](), [frontend/src/routes/(root)/(logged)/runs/[...path]/+page.svelte:1-12]()

---

## State Management and Stores

Global state and reactive synchronization across components are handled via Svelte stores defined in `frontend/src/lib/stores.ts` combined with Svelte 5 runes (`$state`, `$derived`, `$effect`) [frontend/src/lib/stores.ts:1-150]().

Title: Store and Reactivity Data Flow

```mermaid
graph LR
    subgraph "Persistence Layer"
        STORAGE["sessionStorage / localStorage"]
    end

    subgraph "Global Svelte Stores"
        WS_STORE["workspaceStore<br/>frontend/src/lib/stores.ts"]
        USER_STORE["userStore<br/>frontend/src/lib/stores.ts"]
        LICENSE["enterpriseLicense<br/>frontend/src/lib/stores.ts"]
    end

    subgraph "Layout and Navigation"
        LAYOUT["+layout.svelte"]
        SIDEBAR["SidebarContent.svelte"]
    end

    STORAGE --> WS_STORE
    WS_STORE --> LAYOUT
    USER_STORE --> LAYOUT
    LICENSE --> SIDEBAR
    LAYOUT --> SIDEBAR
```

Key reactive stores include:
- `workspaceStore`: Tracks the active workspace identifier and persists selection to session or local storage [frontend/src/lib/stores.ts:56-90]().
- `userStore`: Manages authenticated user details, roles (`is_admin`, `is_super_admin`), group permissions, and workspace memberships [frontend/src/lib/stores.ts:19-41,87]().
- `enterpriseLicense`: Evaluates enterprise feature entitlements and triggers whitelabel name resolution [frontend/src/lib/stores.ts:73-79]().

Sources: [frontend/src/lib/stores.ts:1-150](), [frontend/src/routes/(root)/(logged)/+layout.svelte:34-58]()

---

## Component Organization and Subsystems

The frontend codebase is partitioned into feature-focused component modules under `frontend/src/lib/components/`. Below is a high-level overview of the major subsystems. For deep dives, follow the linked child pages.

### Script and Flow Builders
For creating and editing code-based scripts and visual graphs. 
- For details, see [Script and Flow Builders](#4.1).
- Cites component wrappers such as `frontend/src/lib/components/ScriptBuilder.svelte` and `frontend/src/lib/components/FlowBuilder.svelte`.

### App Editor
For visual low-code application design using grid layouts and component palettes.
- For details, see [App Editor](#4.2).

### Schema and Forms System
For dynamic argument rendering, validation, type narrowing, and resource picking.
- For details, see [Schema and Forms System](#4.3).

### Job Results and Visualization
For job monitoring, log streaming, and run timeline inspection. The runs view is structured around `RunsPage.svelte`, `RunsTable.svelte`, and `RunRow.svelte` [frontend/src/lib/components/RunsPage.svelte:1-79](), [frontend/src/lib/components/runs/RunsTable.svelte:1-62](), [frontend/src/lib/components/runs/RunRow.svelte:1-53]().
- For details, see [Job Results and Visualization](#4.4).

### Design System and Shared UI
For Tailwind design tokens, primitive components (Buttons, Modals, Drawers, Selects), and breadcrumbs.
- For details, see [Design System and Shared UI](#4.5).

### Settings and Admin UI
For instance-level configurations, superadmin controls, user workspace settings, billing info (e.g., `PremiumInfo.svelte`), and git sync options [frontend/src/lib/components/settings/PremiumInfo.svelte:1-90]().
- For details, see [Settings and Admin UI](#4.6).

Sources: [frontend/src/lib/components/RunsPage.svelte:1-79](), [frontend/src/lib/components/runs/RunsTable.svelte:1-62](), [frontend/src/lib/components/runs/RunRow.svelte:1-53](), [frontend/src/lib/components/settings/PremiumInfo.svelte:1-90]()

---

