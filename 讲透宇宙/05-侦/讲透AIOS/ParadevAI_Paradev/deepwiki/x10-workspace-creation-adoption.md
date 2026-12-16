<!-- source: DeepWiki mcp.deepwiki.com · repo ParadevAI/Paradev · extra page Workspace Creation & Adoption · fetched 2026-11-16 -->

# Workspace Creation & Adoption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/api/integrations/slack/constants.ts](apps/api/src/app/api/integrations/slack/constants.ts)
- [apps/desktop/src/main/lib/terminal/daemon/daemon-manager.test.ts](apps/desktop/src/main/lib/terminal/daemon/daemon-manager.test.ts)
- [apps/desktop/src/main/lib/terminal/index.test.ts](apps/desktop/src/main/lib/terminal/index.test.ts)
- [apps/desktop/src/main/lib/workspace-runtime/local.ts](apps/desktop/src/main/lib/workspace-runtime/local.ts)
- [apps/desktop/src/main/lib/workspace-runtime/types.ts](apps/desktop/src/main/lib/workspace-runtime/types.ts)
- [apps/desktop/src/renderer/commandPalette/ui/RemoveFromSidebarMount/RemoveFromSidebarMount.tsx](apps/desktop/src/renderer/commandPalette/ui/RemoveFromSidebarMount/RemoveFromSidebarMount.tsx)
- [apps/desktop/src/renderer/react-query/workspaces/index.ts](apps/desktop/src/renderer/react-query/workspaces/index.ts)
- [apps/desktop/src/renderer/react-query/workspaces/useCreateFromPr.ts](apps/desktop/src/renderer/react-query/workspaces/useCreateFromPr.ts)
- [apps/desktop/src/renderer/react-query/workspaces/useCreateWorkspace.ts](apps/desktop/src/renderer/react-query/workspaces/useCreateWorkspace.ts)
- [apps/desktop/src/renderer/react-query/workspaces/useOpenExternalWorktree.ts](apps/desktop/src/renderer/react-query/workspaces/useOpenExternalWorktree.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/tasks/components/TasksView/hooks/useHybridSearch/useHybridSearch.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/tasks/components/TasksView/hooks/useHybridSearch/useHybridSearch.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/V2PresetsBar/V2PresetsBar.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/components/V2PresetsBar/V2PresetsBar.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/TerminalPane/components/TerminalSessionDropdown/TerminalSessionDropdown.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/TerminalPane/components/TerminalSessionDropdown/TerminalSessionDropdown.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/components/WorkspaceCreateErrorState/WorkspaceCreateErrorState.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/components/WorkspaceCreateErrorState/WorkspaceCreateErrorState.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/BoardColumnIcon/BoardColumnIcon.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/BoardColumnIcon/BoardColumnIcon.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspacesBoard/V2WorkspacesBoard.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspacesBoard/V2WorkspacesBoard.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspacesBoard/components/V2WorkspacesBoardCard/V2WorkspacesBoardCard.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspacesBoard/components/V2WorkspacesBoardCard/V2WorkspacesBoardCard.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspacesBoard/components/V2WorkspacesBoardColumn/V2WorkspacesBoardColumn.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspacesBoard/components/V2WorkspacesBoardColumn/V2WorkspacesBoardColumn.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspacesBoard/utils/getVisibleBoardColumns/getVisibleBoardColumns.test.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspacesBoard/utils/getVisibleBoardColumns/getVisibleBoardColumns.test.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspacesBoard/utils/getVisibleBoardColumns/getVisibleBoardColumns.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspacesBoard/utils/getVisibleBoardColumns/getVisibleBoardColumns.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspacesBoard/utils/getVisibleBoardColumns/index.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspacesBoard/utils/getVisibleBoardColumns/index.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspacesHeader/V2WorkspacesHeader.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspacesHeader/V2WorkspacesHeader.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspacesList/V2WorkspacesList.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspacesList/V2WorkspacesList.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspacesList/components/V2WorkspaceRow/V2WorkspaceRow.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/V2WorkspacesList/components/V2WorkspaceRow/V2WorkspaceRow.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/WorkspaceChecksDot/WorkspaceChecksDot.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/WorkspaceChecksDot/WorkspaceChecksDot.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/WorkspaceStateGlyph/WorkspaceStateGlyph.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/WorkspaceStateGlyph/WorkspaceStateGlyph.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/WorkspaceStateGlyph/index.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/components/WorkspaceStateGlyph/index.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/hooks/useAccessibleV2Workspaces/index.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/hooks/useAccessibleV2Workspaces/index.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/hooks/useAccessibleV2Workspaces/useAccessibleV2Workspaces.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/hooks/useAccessibleV2Workspaces/useAccessibleV2Workspaces.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/page.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/page.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/stores/v2WorkspacesFilterStore/index.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/stores/v2WorkspacesFilterStore/index.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/stores/v2WorkspacesFilterStore/v2WorkspacesFilterStore.test.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/stores/v2WorkspacesFilterStore/v2WorkspacesFilterStore.test.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/stores/v2WorkspacesFilterStore/v2WorkspacesFilterStore.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/stores/v2WorkspacesFilterStore/v2WorkspacesFilterStore.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/utils/hasLiveWorkspaceState/hasLiveWorkspaceState.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/utils/hasLiveWorkspaceState/hasLiveWorkspaceState.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/utils/sortWorkspaces/sortWorkspaces.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspaces/utils/sortWorkspaces/sortWorkspaces.ts)
- [apps/desktop/src/renderer/routes/_authenticated/components/AgentHooks/AgentHooks.tsx](apps/desktop/src/renderer/routes/_authenticated/components/AgentHooks/AgentHooks.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/components/DashboardNewWorkspaceModal/components/DashboardNewWorkspaceForm/PromptGroup/hooks/useSubmitWorkspace/useSubmitWorkspace.ts](apps/desktop/src/renderer/routes/_authenticated/components/DashboardNewWorkspaceModal/components/DashboardNewWorkspaceForm/PromptGroup/hooks/useSubmitWorkspace/useSubmitWorkspace.ts)
- [apps/desktop/src/renderer/routes/_authenticated/components/DashboardNewWorkspaceModal/components/NewWorkspaceScreen/NewWorkspaceScreen.tsx](apps/desktop/src/renderer/routes/_authenticated/components/DashboardNewWorkspaceModal/components/NewWorkspaceScreen/NewWorkspaceScreen.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/components/DashboardNewWorkspaceModal/components/NewWorkspaceScreen/components/SamplePrompts/SamplePrompts.tsx](apps/desktop/src/renderer/routes/_authenticated/components/DashboardNewWorkspaceModal/components/NewWorkspaceScreen/components/SamplePrompts/SamplePrompts.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/components/DashboardNewWorkspaceModal/components/NewWorkspaceScreen/components/SamplePrompts/constants.ts](apps/desktop/src/renderer/routes/_authenticated/components/DashboardNewWorkspaceModal/components/NewWorkspaceScreen/components/SamplePrompts/constants.ts)
- [apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/index.ts](apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/index.ts)
- [apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/tabOrder.ts](apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/tabOrder.ts)
- [apps/desktop/src/renderer/routes/_authenticated/settings/usage/components/UsageDrilldownPage/UsageDrilldownPage.tsx](apps/desktop/src/renderer/routes/_authenticated/settings/usage/components/UsageDrilldownPage/UsageDrilldownPage.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/settings/usage/components/UsageHistorySection/components/UsageModelTable/UsageModelTable.tsx](apps/desktop/src/renderer/routes/_authenticated/settings/usage/components/UsageHistorySection/components/UsageModelTable/UsageModelTable.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/settings/usage/components/UsageHistorySection/constants.ts](apps/desktop/src/renderer/routes/_authenticated/settings/usage/components/UsageHistorySection/constants.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceInitEffects.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceInitEffects.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/KeypadLoader/KeypadLoader.css](apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/KeypadLoader/KeypadLoader.css)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/KeypadLoader/KeypadLoader.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/KeypadLoader/KeypadLoader.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/KeypadLoader/index.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/KeypadLoader/index.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/StepProgress/StepProgress.css](apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/StepProgress/StepProgress.css)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/StepProgress/StepProgress.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/StepProgress/StepProgress.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/StepProgress/index.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/StepProgress/index.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/WorkspaceInitializingView.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/WorkspaceInitializingView.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/assets/click.mp3](apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/assets/click.mp3)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/assets/key-single.png](apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/assets/key-single.png)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/assets/keypad-base.png](apps/desktop/src/renderer/screens/main/components/WorkspaceView/WorkspaceInitializingView/assets/keypad-base.png)
- [apps/desktop/src/renderer/screens/main/components/WorkspacesListView/utils.ts](apps/desktop/src/renderer/screens/main/components/WorkspacesListView/utils.ts)
- [apps/desktop/src/renderer/stores/remove-workspace-from-sidebar-intent.ts](apps/desktop/src/renderer/stores/remove-workspace-from-sidebar-intent.ts)
- [apps/desktop/src/renderer/stores/v2-workspace-create-defaults.ts](apps/desktop/src/renderer/stores/v2-workspace-create-defaults.ts)
- [apps/desktop/src/renderer/stores/workspace-creates/index.ts](apps/desktop/src/renderer/stores/workspace-creates/index.ts)
- [apps/desktop/src/renderer/stores/workspace-creates/useWorkspaceCreates.ts](apps/desktop/src/renderer/stores/workspace-creates/useWorkspaceCreates.ts)
- [apps/desktop/src/renderer/stores/workspace-init.ts](apps/desktop/src/renderer/stores/workspace-init.ts)
- [docs/agent-model-catalog.md](docs/agent-model-catalog.md)
- [packages/host-service/src/trpc/router/agents/agents.test.ts](packages/host-service/src/trpc/router/agents/agents.test.ts)
- [packages/host-service/src/trpc/router/agents/agents.ts](packages/host-service/src/trpc/router/agents/agents.ts)
- [packages/host-service/src/trpc/router/agents/index.ts](packages/host-service/src/trpc/router/agents/index.ts)
- [packages/host-service/src/trpc/router/usage/history/entries.ts](packages/host-service/src/trpc/router/usage/history/entries.ts)
- [packages/host-service/src/trpc/router/usage/history/hermes-homes.test.ts](packages/host-service/src/trpc/router/usage/history/hermes-homes.test.ts)
- [packages/host-service/src/trpc/router/usage/history/hermes-homes.ts](packages/host-service/src/trpc/router/usage/history/hermes-homes.ts)
- [packages/host-service/src/trpc/router/usage/history/hermes-rows.test.ts](packages/host-service/src/trpc/router/usage/history/hermes-rows.test.ts)
- [packages/host-service/src/trpc/router/usage/history/hermes-rows.ts](packages/host-service/src/trpc/router/usage/history/hermes-rows.ts)
- [packages/host-service/src/trpc/router/usage/history/hermes.ts](packages/host-service/src/trpc/router/usage/history/hermes.ts)
- [packages/host-service/src/trpc/router/usage/history/model-provider.test.ts](packages/host-service/src/trpc/router/usage/history/model-provider.test.ts)
- [packages/host-service/src/trpc/router/usage/history/model-provider.ts](packages/host-service/src/trpc/router/usage/history/model-provider.ts)
- [packages/host-service/src/trpc/router/usage/history/opencode.test.ts](packages/host-service/src/trpc/router/usage/history/opencode.test.ts)
- [packages/host-service/src/trpc/router/usage/history/opencode.ts](packages/host-service/src/trpc/router/usage/history/opencode.ts)
- [packages/host-service/src/trpc/router/usage/history/pricing.test.ts](packages/host-service/src/trpc/router/usage/history/pricing.test.ts)
- [packages/host-service/src/trpc/router/usage/history/pricing.ts](packages/host-service/src/trpc/router/usage/history/pricing.ts)
- [packages/host-service/src/trpc/router/usage/types.ts](packages/host-service/src/trpc/router/usage/types.ts)
- [packages/host-service/src/trpc/router/workspace-creation/shared/adopt-existing-worktree.ts](packages/host-service/src/trpc/router/workspace-creation/shared/adopt-existing-worktree.ts)
- [packages/host-service/src/trpc/router/workspaces/workspaces.ts](packages/host-service/src/trpc/router/workspaces/workspaces.ts)
- [packages/host-service/test/integration/workspace-create-delete.integration.test.ts](packages/host-service/test/integration/workspace-create-delete.integration.test.ts)
- [packages/host-service/test/integration/workspace-create-enqueued.integration.test.ts](packages/host-service/test/integration/workspace-create-enqueued.integration.test.ts)
- [packages/panes/src/react/components/Workspace/components/Tab/components/Pane/components/PaneHeader/components/DefaultHeaderContent/DefaultHeaderContent.tsx](packages/panes/src/react/components/Workspace/components/Tab/components/Pane/components/PaneHeader/components/DefaultHeaderContent/DefaultHeaderContent.tsx)
- [packages/shared/src/agent-models.test.ts](packages/shared/src/agent-models.test.ts)
- [packages/shared/src/agent-models.ts](packages/shared/src/agent-models.ts)
- [packages/trpc/src/router/cloud-workspace/cloud-workspace.ts](packages/trpc/src/router/cloud-workspace/cloud-workspace.ts)

</details>



This page details the implementation of workspace creation, worktree adoption, enqueue/settle network flows, idempotency guarantees, setup scripts, and error handling across both the Electron desktop renderer and the local `host-service` daemon.

---

## 1. Client-Side Submission & Enqueue Architecture

When a user submits a new workspace configuration through the UI (such as in `NewWorkspaceScreen.tsx`), creation requests are managed by the `useWorkspaceCreates` hook [apps/desktop/src/renderer/stores/workspace-creates/useWorkspaceCreates.ts:34-52](). 

Because spinning up a git worktree on large monorepos can exceed standard IPC timeout windows or saturate HTTP socket pools, the system uses an asynchronous **enqueue-and-settle** pattern (`createViaEnqueue`) rather than waiting on a long-held synchronous tRPC request [apps/desktop/src/renderer/stores/workspace-creates/useWorkspaceCreates.ts:148-180]().

```mermaid
graph TD
  A["NewWorkspaceScreen.tsx"] -->|calls submit| B["useWorkspaceCreates.ts (useWorkspaceCreates)"]
  B -->|evaluates payload| C["createViaEnqueue"]
  C -->|subscribes to eventBus| D["getHostEventBus(hostUrl)"]
  C -->|mutates| E["client.workspaces.createEnqueued"]
  E -->|resolves synchronously| F["Enqueue Complete"]
  D -->|listens to workspace:create-settled| G["WorkspaceSettled Event"]
  G -->|resolves Promise| H["SubmitHandle Completed"]
  C -.->|fallback on missing procedure| I["client.workspaces.create.mutate"]

  classDef default font-family:monospace;
```
*Sources: `apps/desktop/src/renderer/stores/workspace-creates/useWorkspaceCreates.ts:148-180`*

### Key Functions & Mechanisms
- `useWorkspace()`: Exposes the `submit` handle taking a `SubmitArgs` object containing `hostId` and `snapshot` inputs [apps/desktop/src/renderer/stores/workspace-creates/useWorkspaceCreates.ts:35-52]().
- `createViaEnqueue`: Subscribes to the host event bus for the `workspace:create-settled` topic before invoking `client.workspaces.createEnqueued` [apps/desktop/src/renderer/stores/workspace-creates/useWorkspaceCreates.ts:154-174](). If the host service is running an older binary lacking the enqueued procedure, it automatically falls back to `client.workspaces.create.mutate` [apps/desktop/src/renderer/stores/workspace-creates/useWorkspaceCreates.ts:176-180]().
- `probeWorkspaceRowWithRetries`: A backstop mechanism that polls `client.workspace.get` if a WebSocket settle event is lost due to a host restart or connection drop [apps/desktop/src/renderer/stores/workspace-creates/useWorkspaceCreates.ts:123-139]().

---

## 2. Host-Service Workspace Creation Pipeline (`workspaces.ts`)

On the host daemon side, incoming creation payloads are processed by `packages/host-service/src/trpc/router/workspaces/workspaces.ts` [packages/host-service/src/trpc/router/workspaces/workspaces.ts:107-160](). The router validates inputs via `createInputSchema`, ensuring mutual exclusivity between branch-based and PR-based checkouts, or pre-existing `worktreePath` values [packages/host-service/src/trpc/router/workspaces/workspaces.ts:107-158]().

```mermaid
graph TD
  A["createEnqueued Route"] -->|validates schema| B["createInputSchema"]
  B -->|routes checkout type| C{"Checkout Mode"}
  C -->|worktree| D["addBranchWorktree / addWorktreeWithSparseCheckout"]
  C -->|local| E["createLocalWorkspace"]
  C -->|adopt| F["adoptExistingWorktree"]
  D -->|triggers| G["startSetupTerminalIfPresent"]
  G -->|spawns agent| H["dispatchSugarAgents"]

  classDef default font-family:monospace;
```
*Sources: `packages/host-service/src/trpc/router/workspaces/workspaces.ts:107-158`*

### Input Schema & Validation Rules
- `projectId`: References the local project repository.
- `checkout`: Enum determining whether to create an isolated `worktree` or share a `local` primary checkout [packages/host-service/src/trpc/router/workspaces/workspaces.ts:110-115]().
- `branch` & `pr`: Optional target pointers. Validated such that `branch` and `pr` cannot both be set, nor can `worktreePath` and `pr` simultaneously [packages/host-service/src/trpc/router/workspaces/workspaces.ts:151-156]().
- `worktreePath`: Allows importing or adopting an existing git worktree from disk rather than generating a new branch reference [packages/host-service/src/trpc/router/workspaces/workspaces.ts:143-145]().

---

## 3. Worktree Adoption & Idempotency

When users attach an existing directory or recover from stale states, the host service executes worktree adoption logic defined in `packages/host-service/src/trpc/router/workspace-creation/shared/adopt-existing-worktree.ts`.

### Idempotency & Conflict Resolution
- **Path Verification**: `adoptExistingWorktree` validates that the target path contains a valid `.git` file/directory pointing back to the project repository.
- **Record Reconciliation**: If a local workspace record with the designated `id` or matching `worktreePath` already exists in the host's SQLite database (`local-workspace-store.ts`), the operation returns the existing row rather than duplicating entries, guaranteeing creation idempotency.
- **Branch Normalization**: If the adopted path is on a detached HEAD or an arbitrary branch name, the system queries git status to capture the exact active branch reference without forcing destructive renames.

---

## 4. Setup Scripts & Agent Dispatch

Once the git worktree or local checkout is provisioned, the host service checks for project-level setup configurations and automated agent launches.

### Setup Terminal Execution
- `startSetupTerminalIfPresent`: Inspects project settings for custom initialization scripts (e.g., dependency installation or environment setup) and spawns an interactive PTY session [packages/host-service/src/trpc/router/workspace-creation/shared/setup-terminal.ts]().
- `waitForSetupBeforeAgents`: When enabled in user preferences, this flag defers agent startup until setup commands exit successfully, chaining them as `setup && agent` inside the terminal daemon [packages/host-service/src/trpc/router/workspaces/workspaces.ts:133-137]().
- `dispatchSugarAgents`: Converts high-level agent selections (such as Claude, Codex, or custom terminal agents) into shell execution strings via `buildAgentCommandString` [packages/host-service/src/trpc/router/agents/agents.ts:72-114]() and binds them to the newly minted workspace session.

---

## 5. Error States & Recovery

When worktree creation fails due to missing base branches, network drops during fetching, or disk permission errors, the UI transitions to a dedicated error management view (`WorkspaceCreateErrorState.tsx`).

### Error Handling Flow
- **Timeout Aborts**: Handled by `isTimeoutAbort`, distinguishing between slow host transports and hard network unreachability [apps/desktop/src/renderer/stores/workspace-creates/useWorkspaceCreates.ts:88-96]().
- **Rollback & Cleanup**: If worktree creation fails halfway through disk operations, background cleanup workers (`workspace-cleanup`) purge partial directories and release locks.
- **User Action Surface**: `WorkspaceCreateErrorState` exposes diagnostic output and options to retry submission with adjusted parameters or modified base branches.

---
*Sources: `apps/desktop/src/renderer/stores/workspace-creates/useWorkspaceCreates.ts`, `packages/host-service/src/trpc/router/workspaces/workspaces.ts`, `packages/host-service/src/trpc/router/agents/agents.ts`*

---

