<!-- source: DeepWiki mcp.deepwiki.com · repo stablyai/orca · page 4 Sidebar · fetched 2026-11-16 -->

# Sidebar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/scripts/session-search-file-id-e2e/README.md](config/scripts/session-search-file-id-e2e/README.md)
- [config/scripts/session-search-file-id-e2e/client.cjs](config/scripts/session-search-file-id-e2e/client.cjs)
- [config/scripts/session-search-file-id-e2e/host.cjs](config/scripts/session-search-file-id-e2e/host.cjs)
- [config/scripts/session-search-file-id-e2e/run.ts](config/scripts/session-search-file-id-e2e/run.ts)
- [config/scripts/session-search-file-id-e2e/verify.cjs](config/scripts/session-search-file-id-e2e/verify.cjs)
- [docs/audits/session-search-write-fences/README.md](docs/audits/session-search-write-fences/README.md)
- [docs/audits/session-search-write-fences/reproduce.mjs](docs/audits/session-search-write-fences/reproduce.mjs)
- [docs/audits/session-search-write-fences/results.json](docs/audits/session-search-write-fences/results.json)
- [src/main/ai-vault-search/session-search-dependent-transcripts.test.ts](src/main/ai-vault-search/session-search-dependent-transcripts.test.ts)
- [src/main/ai-vault-search/session-search-file-id.test.ts](src/main/ai-vault-search/session-search-file-id.test.ts)
- [src/main/ai-vault-search/session-search-file-write.test.ts](src/main/ai-vault-search/session-search-file-write.test.ts)
- [src/main/ai-vault-search/session-search-index-consumer.test.ts](src/main/ai-vault-search/session-search-index-consumer.test.ts)
- [src/main/ai-vault-search/session-search-index-consumer.ts](src/main/ai-vault-search/session-search-index-consumer.ts)
- [src/main/ai-vault-search/session-search-index-pass.test.ts](src/main/ai-vault-search/session-search-index-pass.test.ts)
- [src/main/ai-vault-search/session-search-index-pass.ts](src/main/ai-vault-search/session-search-index-pass.ts)
- [src/main/ai-vault-search/session-search-index-writer.test.ts](src/main/ai-vault-search/session-search-index-writer.test.ts)
- [src/main/ai-vault-search/session-search-index-writer.ts](src/main/ai-vault-search/session-search-index-writer.ts)
- [src/main/ai-vault-search/session-search-indexer.test.ts](src/main/ai-vault-search/session-search-indexer.test.ts)
- [src/main/ai-vault-search/session-search-indexer.ts](src/main/ai-vault-search/session-search-indexer.ts)
- [src/main/ai-vault-search/session-search-list-reparse.test.ts](src/main/ai-vault-search/session-search-list-reparse.test.ts)
- [src/main/ai-vault-search/session-search-live-transcript.test.ts](src/main/ai-vault-search/session-search-live-transcript.test.ts)
- [src/main/ai-vault-search/session-search-pass.ts](src/main/ai-vault-search/session-search-pass.ts)
- [src/main/ai-vault-search/session-search-schema.ts](src/main/ai-vault-search/session-search-schema.ts)
- [src/main/ai-vault-search/session-search-service.test.ts](src/main/ai-vault-search/session-search-service.test.ts)
- [src/main/ai-vault-search/session-search-store.ts](src/main/ai-vault-search/session-search-store.ts)
- [src/main/ai-vault-search/session-search-write-lifetime.test.ts](src/main/ai-vault-search/session-search-write-lifetime.test.ts)
- [src/main/daemon/degraded-daemon-fresh-spawn-routing.ts](src/main/daemon/degraded-daemon-fresh-spawn-routing.ts)
- [src/main/ipc/pty-management.test.ts](src/main/ipc/pty-management.test.ts)
- [src/main/ipc/pty-management.ts](src/main/ipc/pty-management.ts)
- [src/preload/api/pty-bridge-stream-and-serialization.ts](src/preload/api/pty-bridge-stream-and-serialization.ts)
- [src/preload/api/pty-management-api.ts](src/preload/api/pty-management-api.ts)
- [src/renderer/src/components/right-sidebar/use-ai-vault-search-focus-request.test.tsx](src/renderer/src/components/right-sidebar/use-ai-vault-search-focus-request.test.tsx)
- [src/renderer/src/components/right-sidebar/use-ai-vault-search-focus-request.ts](src/renderer/src/components/right-sidebar/use-ai-vault-search-focus-request.ts)
- [src/renderer/src/components/settings/SessionHistoryComputerRow.test.tsx](src/renderer/src/components/settings/SessionHistoryComputerRow.test.tsx)
- [src/renderer/src/components/settings/SessionHistoryComputerRow.tsx](src/renderer/src/components/settings/SessionHistoryComputerRow.tsx)
- [src/renderer/src/components/sidebar/Sidebar.test.tsx](src/renderer/src/components/sidebar/Sidebar.test.tsx)
- [src/renderer/src/components/sidebar/index.tsx](src/renderer/src/components/sidebar/index.tsx)
- [src/renderer/src/web/preload-api/web-terminal-api.ts](src/renderer/src/web/preload-api/web-terminal-api.ts)

</details>



The Sidebar is the primary navigation surface for Orca, providing a centralized interface to manage repositories and git worktrees. It serves as the entry point for switching contexts between different feature branches, monitoring AI agent activity, and organizing work via a virtualized list or a Kanban-style board.

For detailed information on the inner workings of individual worktrees, see [Worktree List & Cards](#4.1). For controls, filters, grouping/sorting, and toolbar functions, see [Sidebar Controls & Toolbar](#4.2).

## Overview & Architecture

The sidebar component (`Sidebar`) is composed of several functional layers that interact with the global Zustand store (`useAppStore`) to provide real-time updates on PR status, terminal activity, and worktree metadata [src/renderer/src/components/sidebar/index.tsx:1-51](). It handles responsive width adjustments, layout caching, and asynchronous project loading.

### Core Components

- **SidebarNav**: Provides top-level navigation buttons for switching between main views including the workspace list, Automations, Agents (Activity), and the Orca Mobile companion app [src/renderer/src/components/sidebar/index.tsx:6]().
- **SidebarHeader**: Contains primary actions for creating new workspaces and provides a menu for the Workspace Board (Kanban) [src/renderer/src/components/sidebar/index.tsx:5](), [src/renderer/src/components/sidebar/index.tsx:118]().
- **WorktreeList**: A virtualized scrolling container managing efficient rendering of worktree rows, filtering, and grouping [src/renderer/src/components/sidebar/index.tsx:8](). For details, see [Worktree List & Cards](#4.1).
- **SidebarToolbar**: Fixed at the bottom, providing profile switching, settings menus, and toggles [src/renderer/src/components/sidebar/index.tsx:9](). For details, see [Sidebar Controls & Toolbar](#4.2).
- **WorkspaceKanbanDrawer**: A slide-out drawer displaying worktrees organized by status lanes, managed via `useWorkspaceBoardPanel` [src/renderer/src/components/sidebar/index.tsx:10](), [src/renderer/src/components/sidebar/index.tsx:100-111]().

Sources:
[src/renderer/src/components/sidebar/index.tsx:1-127]()

## Data Flow & Store Interaction

The Sidebar leverages `useAppStore` to react to state modifications across the application. During startup, it guards against premature repository scans by verifying `startupWorktreeRefreshCompleted` before triggering `fetchAllWorktrees` when repository counts change [src/renderer/src/components/sidebar/index.tsx:56](), [src/renderer/src/components/sidebar/index.tsx:119-126]().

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
[src/renderer/src/components/sidebar/index.tsx:48-126](),
[src/renderer/src/components/sidebar/Sidebar.test.tsx:184-206]()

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
[src/renderer/src/components/sidebar/index.tsx:98-111](),
[src/renderer/src/components/sidebar/index.tsx:140-146]()

---

## Related Child Pages

- [Worktree List & Cards](#4.1)
- [Sidebar Controls & Toolbar](#4.2)

---

