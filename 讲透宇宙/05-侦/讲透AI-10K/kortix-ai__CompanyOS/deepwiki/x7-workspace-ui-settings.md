<!-- source: DeepWiki mcp.deepwiki.com · repo kortix-ai/CompanyOS · extra page Workspace UI & Settings · fetched 2026-11-19 -->

# Workspace UI & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-staging.yml](.github/workflows/build-staging.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/db-drift.yml](.github/workflows/db-drift.yml)
- [.github/workflows/db-migrations.yml](.github/workflows/db-migrations.yml)
- [.github/workflows/deploy-dev.yml](.github/workflows/deploy-dev.yml)
- [.github/workflows/deploy-prod.yml](.github/workflows/deploy-prod.yml)
- [.github/workflows/deploy-staging.yml](.github/workflows/deploy-staging.yml)
- [.github/workflows/desktop.yml](.github/workflows/desktop.yml)
- [.github/workflows/promote.yml](.github/workflows/promote.yml)
- [apps/desktop-electron/README.md](apps/desktop-electron/README.md)
- [apps/desktop-electron/build/background.png](apps/desktop-electron/build/background.png)
- [apps/desktop-electron/build/background@2x.png](apps/desktop-electron/build/background@2x.png)
- [apps/desktop-electron/electron-builder.yml](apps/desktop-electron/electron-builder.yml)
- [apps/desktop-electron/package.json](apps/desktop-electron/package.json)
- [apps/desktop-electron/scripts/sign-windows-azure.js](apps/desktop-electron/scripts/sign-windows-azure.js)
- [apps/desktop-electron/src/app-menu.js](apps/desktop-electron/src/app-menu.js)
- [apps/desktop-electron/src/app-menu.test.js](apps/desktop-electron/src/app-menu.test.js)
- [apps/desktop-electron/src/desktop-hardening.test.js](apps/desktop-electron/src/desktop-hardening.test.js)
- [apps/desktop-electron/src/main.js](apps/desktop-electron/src/main.js)
- [apps/desktop-electron/src/menu-state.js](apps/desktop-electron/src/menu-state.js)
- [apps/desktop-electron/src/preload.js](apps/desktop-electron/src/preload.js)
- [apps/desktop-electron/src/update-channel.js](apps/desktop-electron/src/update-channel.js)
- [apps/desktop-electron/src/update-channel.test.js](apps/desktop-electron/src/update-channel.test.js)
- [apps/desktop-electron/src/window-chrome.js](apps/desktop-electron/src/window-chrome.js)
- [apps/desktop-electron/src/window-chrome.test.js](apps/desktop-electron/src/window-chrome.test.js)
- [apps/web/src/app/[locale]/(app)/inbox/page.tsx](apps/web/src/app/[locale]/(app)/inbox/page.tsx)
- [apps/web/src/app/globals.css](apps/web/src/app/globals.css)
- [apps/web/src/components/common/error-boundary.tsx](apps/web/src/components/common/error-boundary.tsx)
- [apps/web/src/components/desktop/desktop-chrome.tsx](apps/web/src/components/desktop/desktop-chrome.tsx)
- [apps/web/src/features/apps/app-preview.test.tsx](apps/web/src/features/apps/app-preview.test.tsx)
- [apps/web/src/features/apps/apps-feature-gate.test.ts](apps/web/src/features/apps/apps-feature-gate.test.ts)
- [apps/web/src/features/apps/apps-view.tsx](apps/web/src/features/apps/apps-view.tsx)
- [apps/web/src/features/workspace/account-top-bar.test.tsx](apps/web/src/features/workspace/account-top-bar.test.tsx)
- [apps/web/src/features/workspace/account-top-bar.tsx](apps/web/src/features/workspace/account-top-bar.tsx)
- [apps/web/src/features/workspace/new/new-workspace-page.name-input.test.tsx](apps/web/src/features/workspace/new/new-workspace-page.name-input.test.tsx)
- [apps/web/src/features/workspace/new/new-workspace-page.tsx](apps/web/src/features/workspace/new/new-workspace-page.tsx)
- [apps/web/src/features/workspace/project-layout/desktop-titlebar.test.ts](apps/web/src/features/workspace/project-layout/desktop-titlebar.test.ts)
- [apps/web/src/features/workspace/project-layout/project-shell.tsx](apps/web/src/features/workspace/project-layout/project-shell.tsx)
- [apps/web/src/features/workspace/project-selector/project-selector.test.tsx](apps/web/src/features/workspace/project-selector/project-selector.test.tsx)
- [apps/web/src/features/workspace/project-selector/project-selector.tsx](apps/web/src/features/workspace/project-selector/project-selector.tsx)
- [apps/web/src/hooks/projects/use-project-shell-shortcuts.ts](apps/web/src/hooks/projects/use-project-shell-shortcuts.ts)
- [packages/ui/src/workspace/new/workspace-name.test.ts](packages/ui/src/workspace/new/workspace-name.test.ts)
- [packages/ui/src/workspace/new/workspace-name.ts](packages/ui/src/workspace/new/workspace-name.ts)
- [tests/e2e/specs/27-desktop-parity.spec.ts](tests/e2e/specs/27-desktop-parity.spec.ts)
- [tests/e2e/specs/39-profile-avatar-user-menu.spec.ts](tests/e2e/specs/39-profile-avatar-user-menu.spec.ts)

</details>



This section details the frontend implementation of the workspace environment in `apps/web` (`apps/web/src/features/workspace/project-layout/project-shell.tsx` [apps/web/src/features/workspace/project-layout/project-shell.tsx:1-139]()), workspace creation flows, settings navigation panels, and project application management views (`AppsView`) [apps/web/src/features/apps/apps-view.tsx:89-101](). It covers runtime state orchestration, TanStack Query integration, access boundaries, and design system integration (`apps/web/src/app/globals.css`) [apps/web/src/app/globals.css:1-155]().

---

## 1. Project Shell Architecture (`ProjectShell`)

The project shell acts as the primary layout wrapper for an active project session. It manages core UI contexts, data prefetching, command palette shortcuts, and sidebar state persistence.

```mermaid
graph TD
    subgraph "Natural Language Space: Project Shell Initialization"
        A["Load Workspace Route"] --> B["Read Sidebar Cookie"]
        B --> C["Fetch Project Summary & Detail"]
        C --> D["Synchronize Gateway Catalog"]
        D --> E["Render ProjectShell Container"]
    end

    subgraph "Code Entity Space: Shell Components"
        E --> F["ProjectShell() in project-shell.tsx"]
        F --> G["useQuery(qk.project.detail)"]
        F --> H["useQuery(qk.project.summary)"]
        F --> I["useGatewayCatalogSync()"]
        F --> J["ProjectSidebar & WorkspaceSwitcher"]
    end
```
*Sources: [apps/web/src/features/workspace/project-layout/project-shell.tsx:94-118]()*

The `ProjectShell` component initializes client-side data hooks, validates user authentication scopes, and manages the sidebar state via persistent cookies. 

- **Query Management**: It mounts data fetching for project details via `useQuery` using query keys (`qk.project.detail` and `qk.project.summary`) [apps/web/src/features/workspace/project-layout/project-shell.tsx:101-115]() to fetch account associations and git metadata asynchronously.
- **Side Effects**: It invokes `useGatewayCatalogSync` [apps/web/src/features/workspace/project-layout/project-shell.tsx:118]() and pre-fetches customization preferences (`useCustomizePrefetch`) [apps/web/src/features/workspace/project-layout/project-shell.tsx:121]() to remove latency when navigating between workspace tabs.
- **State Persistence**: The sidebar's open/collapsed state is parsed from the `sidebar_state` cookie using `readSidebarOpenCookie()` [apps/web/src/features/workspace/project-layout/project-shell.tsx:89-95](), ensuring zero hydration mismatch during server-side rendering phases.

Sources: [apps/web/src/features/workspace/project-layout/project-shell.tsx:83-139]()

---

## 2. Workspace Creation Flow

Workspace creation provisions new isolated project entities within CompanyOS. The flow manages workspace naming constraints, slug generation, and initial account bindings.

- **Form Validation**: Inputs are validated against project name conventions and reserved slug lists via helper utilities (`packages/ui/src/workspace/new/workspace-name.ts`).
- **API Integration**: Submissions invoke workspace creation endpoints through the SDK client, triggering backend database insertions in `packages/db` and generating the initial `kortix.yaml` manifest framework for the project repository.

Sources: [packages/ui/src/workspace/new/workspace-name.ts](), [apps/web/src/features/workspace/new/new-workspace-page.tsx]()

---

## 3. Settings Tabs & Administration

The settings panel architecture (`SettingsPanel` in `apps/web/src/features/workspace/settings/settings-panel.tsx`) segments administrative capabilities across distinct resource boundaries.

- **Tab Routing**: Settings tabs categorize operations into account management, IAM permissions, API keys, billing configurations, and integration connectors.
- **Graduated Sections**: Complex configuration segments leverage `isAccountGraduatedSection` and `legacySectionRedirect` helpers to handle deprecated navigation routes gracefully and forward users to updated settings panes.

Sources: [apps/web/src/features/workspace/project-layout/project-shell.tsx:30-34]()

---

## 4. Project Apps View (`AppsView`)

The Apps view (`AppsView`) renders deployed applications, internal preview surfaces, and background service runners associated with a workspace.

```mermaid
graph TD
    subgraph "Natural Language Space: Project Apps Rendering"
        K["Navigate to /apps Route"] --> L["Fetch Project Apps"]
        L --> M["Evaluate User Permissions"]
        M --> N{"Determine Surface Scope"}
        N -->|Global Scope| O["Render Grid & Background Lists"]
        N -->|Agent Scope| P["Render Agent Resource Grants & Tabs"]
    end

    subgraph "Code Entity Space: Apps Implementation"
        L --> Q["useProjectApps() SDK Hook"]
        M --> R["useProjectCan() Permission Check"]
        O --> S["gridApps() & hiddenApps()"]
        P --> T["GrantModeTabs & agentGrantRows()"]
        S --> U["AppView & AppPreview Components"]
    end
```
*Sources: [apps/web/src/features/apps/apps-view.tsx:89-136]()*

### Implementation Details

- **Dual-Mode Operation**: `AppsView` supports two distinct scopes via its `surface` property (`ResourceScope`) [apps/web/src/features/apps/apps-view.tsx:89-96]()]:
  1. `global`: Renders the project-wide `/apps` dashboard displaying all active and background applications [apps/web/src/features/apps/apps-view.tsx:82]().
  2. `agent`: Integrates inside the agent editor pane to manage resource grants (`agents.<name>.apps`), utilizing `GrantModeTabs` and `agentGrantRows()` to control app access permissions [apps/web/src/features/apps/apps-view.tsx:10-17, 82-88]().
- **Density & Layout**: Grid density is managed via `useAppGridColumns()` [apps/web/src/features/apps/apps-view.tsx:47, 133](), persisting column layout preferences in local storage (`APP_GRID_COLUMNS_STORAGE_KEY`) [apps/web/src/features/apps/apps-view.tsx:53]().
- **Background Applications**: Applications running without an active tile interface are filtered via `hiddenApps()` and displayed in an expandable background processes list [apps/web/src/features/apps/apps-view.tsx:50, 136]().

Sources: [apps/web/src/features/apps/apps-view.tsx:1-145]()

---

## 5. Access Boundaries & Security

Project interfaces enforce granular access control boundaries using evaluation hooks before rendering action buttons or mutating workspace resources.

- **Action Probes**: Components call `useProjectCan(projectId, action)` to verify permissions against specific policy rules [apps/web/src/features/apps/apps-view.tsx:113-116]() (e.g., `PROJECT_ACTIONS.PROJECT_APP_WRITE`, `PROJECT_APP_DEPLOY`, `PROJECT_APP_ADMIN`).
- **Graceful Degradation**: When permissions are absent, control elements drop write operations and render read-only projections, preventing unauthorized state mutations at the UI layer.

Sources: [apps/web/src/features/apps/apps-view.tsx:108-116]()

---

