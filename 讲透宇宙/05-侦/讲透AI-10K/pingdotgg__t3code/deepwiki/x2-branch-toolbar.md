<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · extra page Branch Toolbar · fetched 2026-11-19 -->

# Branch Toolbar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/components/BranchToolbar.logic.test.ts](apps/web/src/components/BranchToolbar.logic.test.ts)
- [apps/web/src/components/BranchToolbar.logic.ts](apps/web/src/components/BranchToolbar.logic.ts)
- [apps/web/src/components/BranchToolbar.tsx](apps/web/src/components/BranchToolbar.tsx)
- [apps/web/src/components/BranchToolbarBranchSelector.tsx](apps/web/src/components/BranchToolbarBranchSelector.tsx)
- [apps/web/src/components/BranchToolbarEnvModeSelector.tsx](apps/web/src/components/BranchToolbarEnvModeSelector.tsx)
- [apps/web/src/components/BranchToolbarEnvironmentSelector.tsx](apps/web/src/components/BranchToolbarEnvironmentSelector.tsx)
- [apps/web/src/components/ComposerContextPermissions.tsx](apps/web/src/components/ComposerContextPermissions.tsx)
- [apps/web/src/components/ThreadStatusIndicators.test.ts](apps/web/src/components/ThreadStatusIndicators.test.ts)
- [apps/web/src/components/ThreadStatusIndicators.tsx](apps/web/src/components/ThreadStatusIndicators.tsx)
- [apps/web/src/components/chat/CompactComposerControlsMenu.tsx](apps/web/src/components/chat/CompactComposerControlsMenu.tsx)
- [apps/web/src/components/chat/ComposerControl.tsx](apps/web/src/components/chat/ComposerControl.tsx)
- [apps/web/src/components/chat/ComposerPermissionsSection.browser.test.tsx](apps/web/src/components/chat/ComposerPermissionsSection.browser.test.tsx)
- [apps/web/src/components/chat/composerControlsOwnership.test.ts](apps/web/src/components/chat/composerControlsOwnership.test.ts)
- [apps/web/src/components/chat/composerControlsOwnership.ts](apps/web/src/components/chat/composerControlsOwnership.ts)
- [apps/web/src/components/chat/composerEventScope.ts](apps/web/src/components/chat/composerEventScope.ts)
- [apps/web/src/components/chat/runtimeModeConfig.ts](apps/web/src/components/chat/runtimeModeConfig.ts)

</details>



## Purpose and Scope

The Branch Toolbar is a React component within the T3Code frontend that provides a comprehensive Git branch and environment mode selection interface for individual chat threads `[apps/web/src/components/BranchToolbar.tsx:72-112]()`. It integrates deeply with Git workflows and environment management, allowing users to:

- Select or create Git branches for a thread `[apps/web/src/components/BranchToolbarBranchSelector.tsx:104-120]()`.
- Toggle between primary checkout mode (`local`) and isolated Git worktree mode (`worktree`) `[apps/web/src/components/BranchToolbarEnvModeSelector.tsx:40-182]()`.
- Resolve environment mode based on thread and draft context `[apps/web/src/components/BranchToolbar.logic.ts:158-172]()`.
- Manage previous worktree hopping to rapidly switch between most recently used worktrees `[apps/web/src/components/BranchToolbar.logic.ts:121-152]()`.
- Visualize pull request status indicators and support PR checkout `[apps/web/src/components/ThreadStatusIndicators.tsx:120-153]()`.
- Coordinate with the session lifecycle to maintain environment consistency `[apps/web/src/components/BranchToolbarBranchSelector.tsx:124-144]()`.

This toolbar is used in the chat UI to control on which branch and environment an AI-assisted coding thread is operating, supporting both server-thread contexts and local draft threads before persistence `[apps/web/src/components/BranchToolbar.tsx:77-104]()`.

For related concepts and details about Git operations and workflows, see page 3.3.2 (Git Actions Control), and for checkpoint/version management, see 5.4.2 (Checkpoint System).

Sources: `[apps/web/src/components/BranchToolbar.tsx:72-112]`, `[apps/web/src/components/BranchToolbarBranchSelector.tsx:104-120]`, `[apps/web/src/components/BranchToolbar.logic.ts:121-172]`, `[apps/web/src/components/ThreadStatusIndicators.tsx:120-153]`

---

## Environment Modes

The Branch Toolbar handles two core environment modes that dictate how and where thread-related Git operations execute `[apps/web/src/components/BranchToolbar.logic.ts:28-30]()`:

| Mode      | Description                       | Behavior                                                                                                   |
|-----------|---------------------------------|------------------------------------------------------------------------------------------------------------|
| `local`   | Work in the main repository worktree     | The thread operates directly on the checked-out branch in the primary worktree of the project.            |
| `worktree`| Work in an isolated Git worktree | The thread uses a separate isolated Git worktree, usually created at `.t3/worktrees/<branch>`, isolating changes. |

The modes are selectable via the `BranchToolbarEnvModeSelector` component `[apps/web/src/components/BranchToolbarEnvModeSelector.tsx:40-182]()`, and on compact layouts, they adapt to the available width. The mode is inferred based on thread and draft state but can be overridden explicitly.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserSelection["User selects local or worktree mode"]
        ModeLocking["Lock mode based on thread state"]
    end

    subgraph "Code_Entity_Space"
        EnvModeSchema["EnvMode"]
        ResolveEffective["resolveEffectiveEnvMode"]
        ResolveAfterChange["resolveDraftEnvModeAfterBranchChange"]
    end

    UserSelection --> EnvModeSchema
    ModeLocking --> ResolveEffective
    ModeLocking --> ResolveAfterChange

    EnvModeSchema --- "[apps/web/src/components/BranchToolbar.logic.ts:28-30]"
    ResolveEffective --- "[apps/web/src/components/BranchToolbar.logic.ts:158-172]"
    ResolveAfterChange --- "[apps/web/src/components/BranchToolbar.logic.test.ts:20-40]"
```
Sources: `[apps/web/src/components/BranchToolbar.logic.ts:28-30]`, `[apps/web/src/components/BranchToolbar.logic.ts:158-172]`, `[apps/web/src/components/BranchToolbar.logic.test.ts:20-40]`

- `EnvMode` is defined using Effect `Schema.Literals(["local", "worktree"])` `[apps/web/src/components/BranchToolbar.logic.ts:28-30]()`.
- `resolveEffectiveEnvMode` returns the effective environment mode based on whether the thread has a worktree path, server thread status, or draft preference `[apps/web/src/components/BranchToolbar.logic.ts:158-172]()`.
- `resolveDraftEnvModeAfterBranchChange` determines if switching branches causes the environment mode to shift `[apps/web/src/components/BranchToolbar.logic.test.ts:20-40]()`.

Sources: `[apps/web/src/components/BranchToolbar.logic.ts:28-172]`, `[apps/web/src/components/BranchToolbarEnvModeSelector.tsx:40-182]`, `[apps/web/src/components/BranchToolbar.tsx:77-104]`, `[apps/web/src/components/BranchToolbar.logic.test.ts:20-40]`

---

## Component Architecture

The Branch Toolbar component composes several subcomponents for rendering and complex user interactions:

```mermaid
graph LR
    BranchToolbar["BranchToolbar"]
    EnvModeSelector["BranchToolbarEnvModeSelector"]
    EnvSelector["BranchToolbarEnvironmentSelector"]
    BranchSelector["BranchToolbarBranchSelector"]

    BranchToolbar --> EnvModeSelector
    BranchToolbar --> EnvSelector
    BranchToolbar --> BranchSelector

    BranchSelector --> StopSession["threadEnvironment.stopSession"]
    BranchSelector --> UpdateMeta["threadEnvironment.updateMetadata"]
    BranchSelector --> SwitchRefCmd["vcsEnvironment.switchRef"]
    BranchSelector --> CreateRefMutation["vcsEnvironment.createRef"]
```
Sources: `[apps/web/src/components/BranchToolbar.tsx:77-104]`, `[apps/web/src/components/BranchToolbarBranchSelector.tsx:124-144]`, `[apps/web/src/components/BranchToolbarEnvModeSelector.tsx:40-182]`, `[apps/web/src/components/BranchToolbarEnvironmentSelector.tsx:38-173]`

- `BranchToolbar` orchestrates global state and passes props to child selectors `[apps/web/src/components/BranchToolbar.tsx:77-104]()`.
- `BranchToolbarEnvModeSelector` manages environment mode switching with options like `local`, `worktree`, and previous worktrees `[apps/web/src/components/BranchToolbarEnvModeSelector.tsx:40-182]()`.
- `BranchToolbarEnvironmentSelector` allows switching between different runtime environments or auto-balancing `[apps/web/src/components/BranchToolbarEnvironmentSelector.tsx:38-173]()`.
- `BranchToolbarBranchSelector` handles the branch dropdown, pagination, deduplication, and branch checkout mutations `[apps/web/src/components/BranchToolbarBranchSelector.tsx:104-144]()`.
- Event scoping for popups is managed by `useComposerMenuProps` `[apps/web/src/components/chat/composerEventScope.ts:13-32]()`.

Sources: `[apps/web/src/components/BranchToolbar.tsx:77-104]`, `[apps/web/src/components/BranchToolbarBranchSelector.tsx:104-144]`, `[apps/web/src/components/BranchToolbarEnvModeSelector.tsx:40-182]`, `[apps/web/src/components/BranchToolbarEnvironmentSelector.tsx:38-173]`, `[apps/web/src/components/chat/composerEventScope.ts:13-32]`

---

## State Resolution Logic

### Effective Environment Mode

Determining the effective environment mode to display involves considering whether the thread exists on the server or as a draft, and whether there is an associated worktree path `[apps/web/src/components/BranchToolbar.logic.ts:158-172]()`. Implemented via `resolveEffectiveEnvMode`, this function guarantees consistent state projection between local drafts and persisted server threads.

Sources: `[apps/web/src/components/BranchToolbar.logic.ts:158-172]`

---

### Branch Display Value

The current branch name displayed depends on environment and worktree state:

| Mode          | Presence of Worktree Path | Branch Displayed                                   |
|---------------|---------------------------|--------------------------------------------------|
| `worktree`    | No worktree yet           | `activeThreadBranch` or fallback `currentGitBranch` (chosen base branch) `[apps/web/src/components/BranchToolbar.logic.ts:189-198]()` |
| `worktree`    | Worktree exists           | `currentGitBranch` or fallback `activeThreadBranch` (actual checkout) `[apps/web/src/components/BranchToolbar.logic.ts:189-198]()` |
| `local`       | N/A                       | `currentGitBranch` or fallback `activeThreadBranch` (actual checkout) `[apps/web/src/components/BranchToolbar.logic.ts:189-198]()` |

Sources: `[apps/web/src/components/BranchToolbar.logic.ts:189-198]`

---

### Draft Environment Mode After Branch Change

When a user selects a new branch, the draft environment mode updates accordingly via `resolveDraftEnvModeAfterBranchChange` `[apps/web/src/components/BranchToolbar.logic.ts:174-187]()`:
- Selecting a ref attached to an existing worktree switches the mode to `worktree`.
- Returning to the main repo checkout from an isolated worktree resets mode to `local`.
- Selecting a base ref before worktree creation preserves `worktree` mode.

Sources: `[apps/web/src/components/BranchToolbar.logic.ts:174-187]`

---

### Previous Worktree Hopping

The toolbar supports jumping back to the most recently active worktree via `resolvePreviousWorktreeSeed` `[apps/web/src/components/BranchToolbar.logic.ts:121-152]()` and rendered using `PreviousWorktreeItemContent` `[apps/web/src/components/BranchToolbarEnvModeSelector.tsx:174-178]()`.

- Scans non-archived threads with a distinct `worktreePath` `[apps/web/src/components/BranchToolbar.logic.ts:129-136]()`.
- Compares `updatedAt` timestamps `[apps/web/src/components/BranchToolbar.logic.ts:137-147]()`.
- Renders `Previous worktree (branch-name)` in the environment mode select list `[apps/web/src/components/BranchToolbar.logic.ts:154-156]()`.

Sources: `[apps/web/src/components/BranchToolbar.logic.ts:121-156]`, `[apps/web/src/components/BranchToolbarEnvModeSelector.tsx:40-182]`, `[apps/web/src/components/BranchToolbar.logic.test.ts:20-40]`

---

## Branch Selection and Deduplication

### Branch List, Deduplication & Selection

Branches are fetched via paginated queries and filtered to hide redundant remote refs `[apps/web/src/components/BranchToolbarBranchSelector.tsx:34-34]()`.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ViewBranches["View paginated branch list"]
        Deduplicate["Deduplicate shadowed remote refs"]
        SelectBranch["Select target ref for checkout"]
    end

    subgraph "Code_Entity_Space"
        QueryBranches["usePaginatedBranches"]
        DedupeFn["dedupeRemoteBranchesWithLocalMatches"]
        SwitchRefCmd["vcsEnvironment.switchRef"]
        CreateRefCmd["vcsEnvironment.createRef"]
    end

    ViewBranches --> QueryBranches
    QueryBranches --> Deduplicate --> DedupeFn
    SelectBranch --> SwitchRefCmd
    SelectBranch --> CreateRefCmd

    QueryBranches --- "[apps/web/src/components/BranchToolbarBranchSelector.tsx:34-34]"
    DedupeFn --- "[apps/web/src/components/BranchToolbar.logic.ts:14-14]"
    SwitchRefCmd --- "[apps/web/src/components/BranchToolbarBranchSelector.tsx:132-134]"
    CreateRefCmd --- "[apps/web/src/components/BranchToolbarBranchSelector.tsx:141-143]"
```
Sources: `[apps/web/src/components/BranchToolbar.logic.ts:14-14]`, `[apps/web/src/components/BranchToolbarBranchSelector.tsx:34-34]`, `[apps/web/src/components/BranchToolbarBranchSelector.tsx:132-143]`

- `dedupeRemoteBranchesWithLocalMatches` eliminates remote options that match local branch names `[apps/web/src/components/BranchToolbar.logic.ts:14-14]()`.
- Branch checkout is dispatched via `vcsEnvironment.switchRef` atomic command `[apps/web/src/components/BranchToolbarBranchSelector.tsx:132-134]()`.
- New branch creation is handled by `vcsEnvironment.createRef` `[apps/web/src/components/BranchToolbarBranchSelector.tsx:141-143]()`.

Sources: `[apps/web/src/components/BranchToolbar.logic.ts:14-14]`, `[apps/web/src/components/BranchToolbarBranchSelector.tsx:132-143]`

---

### Pull Requests Integration

The branch selector supports parsing and checking out pull requests `[apps/web/src/components/BranchToolbarBranchSelector.tsx:45-68]()`.
- `parsePullRequestReference` extracts PR numbers or branch identifiers from inputs `[apps/web/src/components/BranchToolbarBranchSelector.tsx:45-45]()`.
- PR badges and status indicators are rendered using `prStatusIndicator` and `resolveThreadPullRequestBadge` `[apps/web/src/components/ThreadStatusIndicators.tsx:26-31]()`.
- Requests to checkout trigger `onCheckoutPullRequestRequest` `[apps/web/src/components/BranchToolbarBranchSelector.tsx:94-94]()`.

Sources: `[apps/web/src/components/BranchToolbarBranchSelector.tsx:45-94]`, `[apps/web/src/components/ThreadStatusIndicators.tsx:26-31]`

---

## Session Lifecycle Integration

The Branch Toolbar coordinates with the backend session lifecycle to ensure environment consistency:
- Branch switches check for active sessions and stop them via `threadEnvironment.stopSession` before modifying paths `[apps/web/src/components/BranchToolbarBranchSelector.tsx:124-124]()`.
- Server thread metadata updates are committed using `threadEnvironment.updateMetadata` `[apps/web/src/components/BranchToolbarBranchSelector.tsx:125-128]()`.
- Draft threads update local state via `useComposerDraftStore` `[apps/web/src/components/BranchToolbarBranchSelector.tsx:147-151]()`.

Sources: `[apps/web/src/components/BranchToolbarBranchSelector.tsx:124-151]`

---

# Summary

The Branch Toolbar acts as the primary Git integration and context-control UI for T3Code chats. By bridging local draft states, persisted server threads, workspace mode toggles, and branch selection workflows, it provides a consistent, robust interface for managing isolated environment execution.

Sources:
- `[apps/web/src/components/BranchToolbar.tsx:72-112]`
- `[apps/web/src/components/BranchToolbarBranchSelector.tsx:104-176]`
- `[apps/web/src/components/BranchToolbar.logic.ts:28-198]`
- `[apps/web/src/components/BranchToolbarEnvModeSelector.tsx:40-182]`
- `[apps/web/src/components/BranchToolbarEnvironmentSelector.tsx:38-173]`
- `[apps/web/src/components/BranchToolbar.logic.test.ts:20-40]`
- `[apps/web/src/components/ThreadStatusIndicators.tsx:120-153]`

---

