<!-- source: DeepWiki mcp.deepwiki.com · repo ParadevAI/Paradev · extra page Workspace Teardown & Cleanup · fetched 2026-11-19 -->

# Workspace Teardown & Cleanup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/docs/WORKSPACE_DELETE_LIFECYCLE.md](apps/desktop/docs/WORKSPACE_DELETE_LIFECYCLE.md)
- [apps/desktop/src/lib/trpc/routers/projects/projects.ts](apps/desktop/src/lib/trpc/routers/projects/projects.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/procedures/create.ts](apps/desktop/src/lib/trpc/routers/workspaces/procedures/create.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/procedures/delete.ts](apps/desktop/src/lib/trpc/routers/workspaces/procedures/delete.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/procedures/external-worktree-import.test.ts](apps/desktop/src/lib/trpc/routers/workspaces/procedures/external-worktree-import.test.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/procedures/git-status.ts](apps/desktop/src/lib/trpc/routers/workspaces/procedures/git-status.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/procedures/init.ts](apps/desktop/src/lib/trpc/routers/workspaces/procedures/init.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/procedures/query.ts](apps/desktop/src/lib/trpc/routers/workspaces/procedures/query.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/procedures/status.ts](apps/desktop/src/lib/trpc/routers/workspaces/procedures/status.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/db-helpers.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/db-helpers.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/git-errors.test.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/git-errors.test.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/git-errors.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/git-errors.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/git.test.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/git.test.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/git.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/git.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/setup.test.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/setup.test.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/setup.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/setup.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/shell-env.test.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/shell-env.test.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/shell-env.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/shell-env.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/teardown.test.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/teardown.test.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/teardown.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/teardown.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/workspace-creation.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/workspace-creation.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/workspaces.ts](apps/desktop/src/lib/trpc/routers/workspaces/workspaces.ts)
- [apps/desktop/src/no-main-process-blocking.test.ts](apps/desktop/src/no-main-process-blocking.test.ts)
- [apps/desktop/src/renderer/lib/dispose-host-sessions.ts](apps/desktop/src/renderer/lib/dispose-host-sessions.ts)
- [apps/desktop/src/renderer/react-query/workspaces/useCloseWorkspace.ts](apps/desktop/src/renderer/react-query/workspaces/useCloseWorkspace.ts)
- [apps/desktop/src/renderer/react-query/workspaces/useDeleteWorkspace.ts](apps/desktop/src/renderer/react-query/workspaces/useDeleteWorkspace.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarBulkDeleteDialog/DashboardSidebarBulkDeleteDialog.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarBulkDeleteDialog/DashboardSidebarBulkDeleteDialog.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarBulkDeleteDialog/hooks/useBulkWorkspaceDelete/bulkWorkspaceDelete.test.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarBulkDeleteDialog/hooks/useBulkWorkspaceDelete/bulkWorkspaceDelete.test.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarBulkDeleteDialog/hooks/useBulkWorkspaceDelete/bulkWorkspaceDelete.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarBulkDeleteDialog/hooks/useBulkWorkspaceDelete/bulkWorkspaceDelete.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarBulkDeleteDialog/hooks/useBulkWorkspaceDelete/useBulkWorkspaceDelete.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarBulkDeleteDialog/hooks/useBulkWorkspaceDelete/useBulkWorkspaceDelete.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/stores/deletingWorkspacesStore/deletingWorkspacesStore.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/stores/deletingWorkspacesStore/deletingWorkspacesStore.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/WorkspaceMissingWorktreeState/WorkspaceMissingWorktreeState.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/WorkspaceMissingWorktreeState/WorkspaceMissingWorktreeState.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspaceContextMenu/V2WorkspaceContextMenu.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspaceContextMenu/V2WorkspaceContextMenu.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/components/TeardownLogsDialog/TeardownLogsDialog.tsx](apps/desktop/src/renderer/routes/_authenticated/components/TeardownLogsDialog/TeardownLogsDialog.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/components/TeardownLogsDialog/index.ts](apps/desktop/src/renderer/routes/_authenticated/components/TeardownLogsDialog/index.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/components/DeleteWorkspaceDialog/DeleteWorkspaceDialog.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/components/DeleteWorkspaceDialog/DeleteWorkspaceDialog.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspacesListView/WorkspaceRow/DeleteWorktreeDialog.tsx](apps/desktop/src/renderer/screens/main/components/WorkspacesListView/WorkspaceRow/DeleteWorktreeDialog.tsx)
- [apps/desktop/src/renderer/screens/main/hooks/useWorkspaceRename/useWorkspaceRename.ts](apps/desktop/src/renderer/screens/main/hooks/useWorkspaceRename/useWorkspaceRename.ts)
- [packages/host-service/drizzle/0010_reflective_cerebro.sql](packages/host-service/drizzle/0010_reflective_cerebro.sql)
- [packages/host-service/drizzle/meta/0010_snapshot.json](packages/host-service/drizzle/meta/0010_snapshot.json)
- [packages/host-service/src/no-main-loop-blocking.test.ts](packages/host-service/src/no-main-loop-blocking.test.ts)
- [packages/host-service/src/trpc/error-formatter.test.ts](packages/host-service/src/trpc/error-formatter.test.ts)
- [packages/host-service/src/trpc/error-types.ts](packages/host-service/src/trpc/error-types.ts)
- [packages/host-service/src/trpc/index.ts](packages/host-service/src/trpc/index.ts)
- [packages/host-service/src/trpc/router/workspace-cleanup/git-ops.ts](packages/host-service/src/trpc/router/workspace-cleanup/git-ops.ts)
- [packages/host-service/src/trpc/router/workspace-cleanup/remove-directory-tree.ts](packages/host-service/src/trpc/router/workspace-cleanup/remove-directory-tree.ts)
- [packages/host-service/src/trpc/router/workspace-cleanup/workspace-cleanup.ts](packages/host-service/src/trpc/router/workspace-cleanup/workspace-cleanup.ts)
- [packages/host-service/src/trpc/router/workspace-creation/shared/worktree-paths.test.ts](packages/host-service/src/trpc/router/workspace-creation/shared/worktree-paths.test.ts)
- [packages/host-service/src/trpc/router/workspace-creation/shared/worktree-paths.ts](packages/host-service/src/trpc/router/workspace-creation/shared/worktree-paths.ts)
- [packages/host-service/src/workers/tasks/git.ts](packages/host-service/src/workers/tasks/git.ts)
- [packages/host-service/test/helpers/seed.ts](packages/host-service/test/helpers/seed.ts)
- [packages/host-service/test/integration/workspace-cleanup.integration.test.ts](packages/host-service/test/integration/workspace-cleanup.integration.test.ts)
- [packages/host-service/test/remove-directory-tree.test.ts](packages/host-service/test/remove-directory-tree.test.ts)
- [packages/host-service/test/workspace-cleanup.test.ts](packages/host-service/test/workspace-cleanup.test.ts)
- [plans/off-loop-git-reads.md](plans/off-loop-git-reads.md)
- [plans/optimistic-workspace-delete.md](plans/optimistic-workspace-delete.md)

</details>



## Purpose and Scope
This section details the workspace teardown, cleanup, and deletion lifecycle within Paradev. It covers preflight safety validation (`canDelete`), phase-based workspace destruction sagas, custom teardown script execution, worktree removal from disk, and off-loop git background workers designed to prevent main thread and event loop blocking.

---

## 1. Preflight Safety Checks (`canDelete`)

Before a workspace is destroyed or removed, the system runs preflight inspection routines to verify whether the workspace is safe to delete or if warnings (such as uncommitted modifications or unpushed commits) should be presented to the user.

In the desktop application's workspace router, the `canDelete` query inspects active terminal sessions, local worktree existence, and git status (`apps/desktop/src/lib/trpc/routers/workspaces/procedures/delete.ts:42-162`). Similarly, the host service provides an `inspect` procedure within the `workspace-cleanup` router that performs off-loop status evaluation via git background workers (`packages/host-service/src/trpc/router/workspace-cleanup/workspace-cleanup.ts:128-176`).

```mermaid
graph TD
    A["User Request Delete"] --> B["canDelete Procedure"]
    B --> C["Check Active Terminals"]
    B --> D["Check Worktree Path Existence"]
    D --> E["Inspect Git State (hasChanges / hasUnpushed)"]
    C --> F["Return InspectResult"]
    E --> F
```
*Sources: `apps/desktop/src/lib/trpc/routers/workspaces/procedures/delete.ts:42-162`, `packages/host-service/src/trpc/router/workspace-cleanup/workspace-cleanup.ts:128-176`*

---

## 2. Workspace Cleanup Router & Lifecycle Sagas

The host service `workspaceCleanupRouter` coordinates workspace destruction through an idempotent, multi-phase saga (`packages/host-service/src/trpc/router/workspace-cleanup/workspace-cleanup.ts:114-767`). 

To prevent concurrent modifications, a process-local guard (`destroysInFlight`) tracks active workspace destructions (`packages/host-service/src/trpc/router/workspace-cleanup/workspace-cleanup.ts:47-50`).

### Deletion Phases
1. **Archive (Step 0)**: Tombstones the workspace record in the local database (`archivedAt`/`archiveReason`) so it immediately vanishes from active lists before slow file operations execute (`packages/host-service/src/trpc/router/workspace-cleanup/workspace-cleanup.ts`).
2. **Preflight**: Evaluates working tree cleanliness unless overridden by `force: true`.
3. **Teardown**: Executes custom repository teardown scripts.
4. **Worktree Removal**: Invokes git worktree removal and directory tree purging.
5. **Branch Cleanup**: Optionally deletes the local git branch.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        S1["Workspace Deletion Saga"]
        S2["Archive Phase"]
        S3["Preflight Check"]
        S4["Teardown Script"]
        S5["Worktree Disk Removal"]
    end
    subgraph "CodeEntitySpace"
        C1["workspaceCleanupRouter"] --> C2["archiveLocalWorkspace"]
        C2 --> C3["cleanupGitOps.readWorktreeState"]
        C3 --> C4["cleanupTeardownOps.runTeardown"]
        C4 --> C5["removeDirectoryTree"]
    end
    S1 --- C1
    S2 --- C2
    S3 --- C3
    S4 --- C4
    S5 --- C5
```
*Sources: `packages/host-service/src/trpc/router/workspace-cleanup/workspace-cleanup.ts:114-185`, `packages/host-service/src/trpc/router/workspace-cleanup/git-ops.ts:1-100`*

---

## 3. Teardown Scripts Execution (`runTeardown`)

Custom teardown commands defined in project setup configurations are executed during the teardown phase (`apps/desktop/src/lib/trpc/routers/workspaces/utils/teardown.ts:20-138`). 

The `runTeardown` utility performs the following operations:
- Loads the workspace setup configuration via `loadSetupConfig` (`apps/desktop/src/lib/trpc/routers/workspaces/utils/teardown.ts:31`).
- Concatenates configured teardown commands with `&&` (`apps/desktop/src/lib/trop/routers/workspaces/utils/teardown.ts:40`).
- Spawns a detached shell process within the `worktreePath` with a strict execution timeout (`TEARDOWN_TIMEOUT_MS = 60_000`) (`apps/desktop/src/lib/trpc/routers/workspaces/utils/teardown.ts:42-123`).
- Streams standard output and error descriptors while enforcing cleanup handles (`apps/desktop/src/lib/trpc/routers/workspaces/utils/teardown.ts:72-86`).

```mermaid
graph TD
    A["runTeardown"] --> B["loadSetupConfig"]
    B --> C["Spawn Shell Process in worktreePath"]
    C --> D["Monitor stdout/stderr Streams"]
    C --> E["Enforce 60s Timeout"]
    D --> F["Return TeardownResult"]
    E --> F
```
*Sources: `apps/desktop/src/lib/trpc/routers/workspaces/utils/teardown.ts:20-138`*

---

## 4. Worktree Removal & Off-Loop Git Workers

Removing a worktree involves unregistering it from git metadata and purging its directory tree from disk. To prevent blocking the main event loop during heavy disk I/O or git locking operations, git state evaluations and worktree removals are delegated to off-loop background workers (`packages/host-service/src/trpc/router/workspace-cleanup/git-ops.ts`, `plans/off-loop-git-reads.md`).

When `removeWorktreeFromDisk` is called, it wraps git worktree removal with robust error handling for already-missing paths (`apps/desktop/src/lib/trpc/routers/workspaces/utils/teardown.ts:140-164`):

```typescript
// Example error resilience in worktree removal
if (msg.includes("is not a working tree") || msg.includes("No such file or directory")) {
    return { success: true };
}
```

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["Off-Loop Git Worker"]
        N2["Worktree Disk Pruning"]
    end
    subgraph "CodeEntitySpace"
        E1["gitWorktreeStateTask"] --> E2["removeWorktreeFromDisk"]
        E2 --> E3["removeDirectoryTree"]
    end
    N1 --- E1
    N2 --- E2
```
*Sources: `apps/desktop/src/lib/trpc/routers/workspaces/utils/teardown.ts:140-164`, `packages/host-service/src/trpc/router/workspace-cleanup/remove-directory-tree.ts:1-50`*

---

