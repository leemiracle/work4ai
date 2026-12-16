<!-- source: DeepWiki mcp.deepwiki.com · repo stablyai/orca · page 4 Sidebar · fetched 2026-11-19 -->

# Sidebar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/persistence/applying-settings/ui-state-read.ts](src/main/persistence/applying-settings/ui-state-read.ts)
- [src/renderer/src/app-shell/use-persisted-ui-writer.ts](src/renderer/src/app-shell/use-persisted-ui-writer.ts)
- [src/renderer/src/components/sidebar/index.tsx](src/renderer/src/components/sidebar/index.tsx)
- [src/renderer/src/store/slices/ui/persisted-ui-write-baseline.ts](src/renderer/src/store/slices/ui/persisted-ui-write-baseline.ts)
- [src/renderer/src/store/slices/ui/ui-slice-contract-contextual.ts](src/renderer/src/store/slices/ui/ui-slice-contract-contextual.ts)
- [src/renderer/src/store/slices/ui/ui-slice-contract-preferences.ts](src/renderer/src/store/slices/ui/ui-slice-contract-preferences.ts)
- [src/renderer/src/store/slices/ui/ui-slice-hydration-actions.ts](src/renderer/src/store/slices/ui/ui-slice-hydration-actions.ts)
- [src/renderer/src/store/slices/ui/ui-slice-hydration-sanitizers.ts](src/renderer/src/store/slices/ui/ui-slice-hydration-sanitizers.ts)
- [src/renderer/src/store/slices/ui/ui-slice-preference-actions.ts](src/renderer/src/store/slices/ui/ui-slice-preference-actions.ts)
- [src/renderer/src/store/slices/ui/ui-slice-trust-actions.ts](src/renderer/src/store/slices/ui/ui-slice-trust-actions.ts)
- [src/renderer/src/web/preload-api/web-preference-normalization.ts](src/renderer/src/web/preload-api/web-preference-normalization.ts)
- [src/shared/constants.ts](src/shared/constants.ts)
- [src/shared/persisted-ui-state-types.ts](src/shared/persisted-ui-state-types.ts)
- [src/shared/rpc-contract/client-ui/client-ui-params.ts](src/shared/rpc-contract/client-ui/client-ui-params.ts)
- [src/shared/wsl-move/wsl-move-ui-dispositions.ts](src/shared/wsl-move/wsl-move-ui-dispositions.ts)
- [tests/e2e/tab-sidebar-closed-overlap.spec.ts](tests/e2e/tab-sidebar-closed-overlap.spec.ts)

</details>



The Sidebar is the primary navigation surface for Orca, providing a centralized interface to manage repositories and git worktrees. It serves as the entry point for switching contexts between different feature branches, monitoring AI agent activity, and organizing work via a virtualized list or a Kanban-style board.

For detailed information on the inner workings of individual worktrees, see [Worktree List & Cards](#4.1). For controls, filters, grouping/sorting, and toolbar functions, see [Sidebar Controls & Toolbar](#4.2).

## Overview & Architecture

The sidebar component (`Sidebar`) is composed of several functional layers that interact with the global Zustand store (`useAppStore`) to provide real-time updates on PR status, terminal activity, and worktree metadata [src/renderer/src/components/sidebar/index.tsx:1-51](). It handles responsive width adjustments, layout caching, and asynchronous project loading.

### Core Components

- **SidebarNav**: Provides top-level navigation buttons for switching between main views including the workspace list, Automations, Agents (Activity), and the Orca Mobile companion app [src/renderer/src/components/sidebar/index.tsx:6]().
- **SidebarHeader**: Contains primary actions for creating new workspaces and provides a menu for the Workspace Board (Kanban) [src/renderer/src/components/sidebar/index.tsx:5](), [src/renderer/src/components/sidebar/index.tsx:13]().
- **WorktreeList**: A virtualized scrolling container managing efficient rendering of worktree rows, filtering, and grouping [src/renderer/src/components/sidebar/index.tsx:9](). For details, see [Worktree List & Cards](#4.1).
- **SidebarToolbar**: Fixed at the bottom, providing profile switching, settings menus, and toggles [src/renderer/src/components/sidebar/index.tsx:12](). For details, see [Sidebar Controls & Toolbar](#4.2).
- **WorkspaceKanbanDrawer**: A slide-out drawer displaying worktrees organized by status lanes, managed via `useWorkspaceBoardPanel` [src/renderer/src/components/sidebar/index.tsx:13](), [src/renderer/src/components/sidebar/index.tsx:19]().

Sources:
[src/renderer/src/components/sidebar/index.tsx:1-51](),
[src/renderer/src/components/sidebar/index.tsx:5-19]()

## Data Flow & Store Interaction

The Sidebar leverages `useAppStore` to react to state modifications across the application. During startup, it guards against premature repository scans by verifying `startupWorktreeRefreshCompleted` before triggering `fetchAllWorktrees` when repository counts change [src/renderer/src/components/sidebar/index.tsx:72](), [src/renderer/src/components/sidebar/index.tsx:130-137]().

```mermaid
graph TD
    subgraph "Renderer UI Surface"
        SB["Sidebar"] --> SN["SidebarNav"]
        SB --> SH["SidebarHeader"]
        SB --> WL["WorktreeList"]
        SB --> STB["SidebarToolbar"]
        SB --> WKD["WorkspaceKanbanDrawer"]
    end

    subgraph "Zustand Store"
        REPOS["repos"]
        SETTINGS["settings"]
        STATE["sidebarOpen, sidebarWidth"]
        STARTUP["startupWorktreeRefreshCompleted"]
        
        SB -- "reads" --> REPOS
        SB -- "reads" --> SETTINGS
        SB -- "reads/writes" --> STATE
        SB -- "checks" --> STARTUP
    end

    subgraph "Main Process Services"
        GIT["Git Worktree Service"]
        REPOS -- "IPC Sync" --> GIT
    end
```
Sources:
[src/renderer/src/components/sidebar/index.tsx:68-76](),
[src/renderer/src/components/sidebar/index.tsx:130-137]()

## Mapping Natural Language Features to Code Entities

The following diagram bridges natural language feature requests in the sidebar to their implementing hooks and store actions (`useSidebarResize`, `useSidebarProjectDrop`, `useWorkspaceBoardPanel`).

```mermaid
graph LR
    User["User Action"] -->|Resize Sidebar| ResizeHook["useSidebarResize"]
    User -->|Drop Folder| DropHook["useSidebarProjectDrop"]
    User -->|Toggle Kanban| BoardHook["useWorkspaceBoardPanel"]
    User -->|Create Workspace| Composer["openModal('worktree-palette')"]

    ResizeHook -->|Updates| StoreWidth["Store: sidebarWidth"]
    DropHook -->|Triggers| IPC_AddRepo["IPC: repos:add"]
    BoardHook -->|Updates| StoreBoard["Store: workspaceBoardOpen"]
    Composer -->|Triggers| WorktreeModal["Modal: worktree-palette"]

    subgraph "Sidebar Hooks"
        ResizeHook
        DropHook
        BoardHook
    end
```
Sources:
[src/renderer/src/components/sidebar/index.tsx:4]() [src/renderer/src/components/sidebar/index.tsx:18]() [src/renderer/src/components/sidebar/index.tsx:19]()

---

## Related Child Pages

- [Worktree List & Cards](#4.1)
- [Sidebar Controls & Toolbar](#4.2)

---

