<!-- source: DeepWiki mcp.deepwiki.com · repo openchamber/openchamber · extra page Git Worktree Integration · fetched 2026-11-19 -->

# Git Worktree Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/apps/ElectronMiniChatApp.tsx](packages/ui/src/apps/ElectronMiniChatApp.tsx)
- [packages/ui/src/components/projects/SharedTrustConfirmDialog.choices.test.tsx](packages/ui/src/components/projects/SharedTrustConfirmDialog.choices.test.tsx)
- [packages/ui/src/components/projects/SharedTrustConfirmDialog.test.tsx](packages/ui/src/components/projects/SharedTrustConfirmDialog.test.tsx)
- [packages/ui/src/components/projects/SharedTrustConfirmDialog.tsx](packages/ui/src/components/projects/SharedTrustConfirmDialog.tsx)
- [packages/ui/src/components/session/NewWorktreeDialog.behavior.test.tsx](packages/ui/src/components/session/NewWorktreeDialog.behavior.test.tsx)
- [packages/ui/src/components/session/NewWorktreeDialog.tsx](packages/ui/src/components/session/NewWorktreeDialog.tsx)
- [packages/ui/src/components/session/project-context/useProjectTodoSend.ts](packages/ui/src/components/session/project-context/useProjectTodoSend.ts)
- [packages/ui/src/components/session/sidebar/sessionWorktreeMenu.test.ts](packages/ui/src/components/session/sidebar/sessionWorktreeMenu.test.ts)
- [packages/ui/src/components/session/sidebar/sessionWorktreeMenu.ts](packages/ui/src/components/session/sidebar/sessionWorktreeMenu.ts)
- [packages/ui/src/components/session/worktreeCreateKeyboard.ts](packages/ui/src/components/session/worktreeCreateKeyboard.ts)
- [packages/ui/src/components/views/git/BranchIntegrationSection.tsx](packages/ui/src/components/views/git/BranchIntegrationSection.tsx)
- [packages/ui/src/components/views/git/BranchSelector.tsx](packages/ui/src/components/views/git/BranchSelector.tsx)
- [packages/ui/src/components/views/git/ConflictDialog.tsx](packages/ui/src/components/views/git/ConflictDialog.tsx)
- [packages/ui/src/components/views/git/HistoryCommitRow.tsx](packages/ui/src/components/views/git/HistoryCommitRow.tsx)
- [packages/ui/src/components/views/git/HistorySection.tsx](packages/ui/src/components/views/git/HistorySection.tsx)
- [packages/ui/src/components/views/git/IntegrateCommitsSection.tsx](packages/ui/src/components/views/git/IntegrateCommitsSection.tsx)
- [packages/ui/src/hooks/useDetectedWorktreeRoot.ts](packages/ui/src/hooks/useDetectedWorktreeRoot.ts)
- [packages/ui/src/hooks/useWorktreeBootstrapPending.ts](packages/ui/src/hooks/useWorktreeBootstrapPending.ts)
- [packages/ui/src/lib/git/integrateWorktreeCommits.ts](packages/ui/src/lib/git/integrateWorktreeCommits.ts)
- [packages/ui/src/lib/sharedTrustConfirmation.test.ts](packages/ui/src/lib/sharedTrustConfirmation.test.ts)
- [packages/ui/src/lib/sharedTrustConfirmation.ts](packages/ui/src/lib/sharedTrustConfirmation.ts)
- [packages/ui/src/lib/worktreeSessionCreator.test.ts](packages/ui/src/lib/worktreeSessionCreator.test.ts)
- [packages/ui/src/lib/worktrees/sessionWorktreeMove.test.ts](packages/ui/src/lib/worktrees/sessionWorktreeMove.test.ts)
- [packages/ui/src/lib/worktrees/sessionWorktreeMove.ts](packages/ui/src/lib/worktrees/sessionWorktreeMove.ts)
- [packages/ui/src/lib/worktrees/worktreeBootstrap.test.ts](packages/ui/src/lib/worktrees/worktreeBootstrap.test.ts)
- [packages/ui/src/lib/worktrees/worktreeBootstrap.ts](packages/ui/src/lib/worktrees/worktreeBootstrap.ts)
- [packages/ui/src/lib/worktrees/worktreeManager.test.ts](packages/ui/src/lib/worktrees/worktreeManager.test.ts)
- [packages/ui/src/lib/worktrees/worktreeManager.ts](packages/ui/src/lib/worktrees/worktreeManager.ts)
- [packages/ui/src/lib/worktrees/worktreeSourceBranchPreference.test.ts](packages/ui/src/lib/worktrees/worktreeSourceBranchPreference.test.ts)
- [packages/ui/src/lib/worktrees/worktreeSourceBranchPreference.ts](packages/ui/src/lib/worktrees/worktreeSourceBranchPreference.ts)
- [packages/ui/src/lib/worktrees/worktreeStatus.test.ts](packages/ui/src/lib/worktrees/worktreeStatus.test.ts)
- [packages/ui/src/lib/worktrees/worktreeStatus.ts](packages/ui/src/lib/worktrees/worktreeStatus.ts)
- [packages/ui/src/sync/session-worktree-contract.test.js](packages/ui/src/sync/session-worktree-contract.test.js)
- [packages/ui/src/sync/session-worktree-contract.ts](packages/ui/src/sync/session-worktree-contract.ts)
- [packages/ui/src/types/worktree.ts](packages/ui/src/types/worktree.ts)

</details>



## Purpose and Scope

This page documents the Git worktree subsystem within the OpenChamber Shared UI Library (`packages/ui`). It details the implementation, data flow, and components responsible for managing Git worktrees—multiple checkout directories tied to Git branches—focusing on their lifecycle, session bindings, user interactions for worktree creation, movement, and integration with GitHub and Linear issue tracking.

It covers the core modules: `worktreeManager`, `worktreeBootstrap`, `worktreeStatus`, the session worktree move flow (`sessionWorktreeMove`), main UI dialogs (`NewWorktreeDialog`, `BranchSelector`), GitHub and Linear issue pickers, the `openchamberConfig` setup commands, and the `WorktreeSectionContent` settings panel.

---

## `worktreeManager` Module

Located in `packages/ui/src/lib/worktrees/worktreeManager.ts`, `worktreeManager` is the centerpiece that orchestrates all git worktree operations and metadata state management.

### Key Responsibilities
- Interfaces with the lower-level git APIs to create, validate, list, and remove worktrees `[packages/ui/src/lib/worktrees/worktreeManager.ts:7-24]()`.
- Maintains synchronized worktree metadata in the global session UI store (`useSessionUIStore`) to enable consistent UI representation `[packages/ui/src/lib/worktrees/worktreeManager.ts:25-27]()`.
- Tracks worktree lifecycle states such as `ready`, `missing`, and `pending` `[packages/ui/src/lib/worktrees/worktreeManager.ts:46-60]`.
- Exposes utility functions for worktree path normalization, name slugification, and branch name normalization `[packages/ui/src/lib/worktrees/worktreeManager.ts:61-104]()`.
- Provides state mutation helpers like `setStoredWorktreeStatus` to update worktree readiness across the store and to session attachments `[packages/ui/src/lib/worktrees/worktreeManager.ts:105-188]()`.

### Important Functions and Types

- `createWorktree(project: ProjectRef, args): Promise<WorktreeMetadata>`  
  Creates a new git worktree for a project according to specified arguments including branch name and worktree name.

- `removeProjectWorktree(project: ProjectRef, worktree: WorktreeMetadata, options): Promise<void>`  
  Removes a worktree directory and optionally deletes associated local and remote branches.

- `getLatestWorktreeMetadata(metadata: WorktreeMetadata): WorktreeMetadata`  
  Returns the freshest stored metadata for a given worktree path by matching normalized paths `[packages/ui/src/lib/worktrees/worktreeManager.ts:70-80]()`.

- `setStoredWorktreeStatus(directory: string, status: WorktreeMetadata['worktreeStatus']): void`  
  Updates the worktree status across the session UI store and session attachments to keep UI and session metadata consistent `[packages/ui/src/lib/worktrees/worktreeManager.ts:105-188]()`.

- Helper constants and type:
  - `ProjectRef` — Object holding project `id` and `path` `[packages/ui/src/lib/worktrees/worktreeManager.ts:62]()`.
  - `WorktreeMetadata` — Shared type describing worktree properties like path, branch, status, head state, etc `[packages/ui/src/types/worktree.ts]()`.

### Data Flow and Dependencies

`worktreeManager` depends on `gitApi` for Git operations, `worktreeBootstrap` for asynchronous worktree readiness tracking, `worktreeStatus` for project root and status resolution, and `openchamberConfig` for configuration parameters. It interacts heavily with session UI stores and session worktree stores for state synchronization.

Title: "Worktree Manager Dependencies and Data Flow"
```mermaid
graph TD
    WM["worktreeManager.ts"]
    GA["gitApi.ts"]
    WB["worktreeBootstrap.ts"]
    WS["worktreeStatus.ts"]
    OC["openchamberConfig.ts"]
    WSC["worktreeSessionCreator.ts"]
    WCR["worktreeCreate.ts"]
    NWD["NewWorktreeDialog.tsx"]
    WSCONT["WorktreeSectionContent.tsx"]

    WM --> GA
    WM --> WB
    WM --> WS
    WM --> OC
    WSC --> WM
    WSC --> WCR
    WCR --> WM
    NWD --> WM
    NWD --> WB
    NWD --> OC
    WSCONT --> WM
    WSCONT --> OC
```

Sources:  
[packages/ui/src/lib/worktrees/worktreeManager.ts:1-194](),  
[packages/ui/src/lib/worktrees/worktreeStatus.ts:1-50](),  
[packages/ui/src/lib/worktrees/worktreeBootstrap.ts:1-20]()

---

## `worktreeBootstrap` and `worktreeStatus` Subsystems

### `worktreeBootstrap`

Located in `packages/ui/src/lib/worktrees/worktreeBootstrap.ts`, this subsystem manages asynchronous tracking of worktree bootstrapping—monitoring when a newly created worktree is ready for use.

- Provides functions such as `waitForWorktreeBootstrap(directory)` that listen for backend signals indicating worktree readiness.
- Manages state transitions for worktree bootstraps (e.g., `pending`, `ready`, `error`).
- The `worktreeManager` leverages this to delay certain UI or session initialization until the worktree is fully operational.

### `worktreeStatus`

Located in `packages/ui/src/lib/worktrees/worktreeStatus.ts`, this module provides utilities for:

- Resolving the canonical project root directory associated with a worktree or session directory `[packages/ui/src/lib/worktrees/worktreeStatus.ts:88-127]()`.
- Determining the root branch for a repository (commonly `main` or `master`) used as a base for new branches or worktrees `[packages/ui/src/lib/worktrees/worktreeStatus.ts:129-156]()`.
- Providing cached resolution and invalidation APIs to keep project and branch data up-to-date `[packages/ui/src/lib/worktrees/worktreeStatus.ts:28-86]()`.

These utilities assist the creation and status reporting of worktrees to ensure consistency and correctness.

Sources:  
[packages/ui/src/lib/worktrees/worktreeStatus.ts:1-50](),  
[packages/ui/src/lib/worktrees/worktreeBootstrap.ts:1-20](),  
[packages/ui/src/lib/worktrees/worktreeManager.ts:10-15]()

---

## `sessionWorktreeMove` Subsystem

The `sessionWorktreeMove` flow facilitates relocating chat sessions between worktrees, an advanced operation ensuring sessions stay correctly bound across directories.

### Implementation Details

- Defined in `packages/ui/src/lib/worktrees/sessionWorktreeMove.ts`.
- Maintains Zustand store state with `pendingSessionIds` and `requestingSessionIds` tracking moves in progress.
- Validates that sessions are idle and the source is clean before allowing move.
- Moves sessions either to existing worktrees or creates new quick worktrees on demand.
- Implements robust rollback strategy to revert partial moves on failure.
- Displays user feedback through toast notifications on success/failure.
- Exports constants for standardized user messages such as `MOVE_SUCCESS` and `MOVE_FAILURE`.

### High-Level Flow

Title: "Session Worktree Move Sequence"
```mermaid
sequenceDiagram
    participant UI as "User Interaction"
    participant SWM as "sessionWorktreeMove.ts"
    participant WTM as "worktreeManager.ts"
    participant GS as "Git & Session Store"
    participant TS as "Toast System"

    UI->>SWM: Request session move for session S
    SWM->>GS: Validate session S is idle and directory is clean
    SWM->>WTM: Create or select quick worktree if needed
    SWM->>GS: Update session directory binding to new worktree
    SWM->>TS: Show success or failure toast notification
```

Sources:  
[packages/ui/src/lib/worktrees/sessionWorktreeMove.ts:1-159](),  
[packages/ui/src/lib/worktrees/sessionWorktreeMove.test.ts:1-172]()

---

## `openchamberConfig` Module

`openchamberConfig` (`packages/ui/src/lib/openchamberConfig.ts`) manages per-project configuration aspects relevant to worktrees.

### Features

- Stores and retrieves `setup-worktree` shell commands configured to run on a worktree during creation.
- Records whether to wait for setup command completion (`waitForWorktreeSetup`).
- Provides functions to get and save these commands from a project's configuration.
- Performs runtime variable substitution for these shell commands (e.g., environment variables) before execution.

The config values are integral to automating environment setup and ensuring that users' extensions or tooling are bootstrapped when worktrees are initialized.

Sources:  
[packages/ui/src/lib/openchamberConfig.ts:1-100](),  
[packages/ui/src/lib/worktrees/worktreeManager.ts:1-2]()

---

## Session Creation Flows: `worktreeSessionCreator`

This module (`packages/ui/src/lib/worktreeSessionCreator.ts`) offers higher-level utilities to create worktrees and open sessions bound to them.

### Responsibilities

- `createQuickWorktree(project, options)` creates a worktree with sensible defaults, including generating branched names and applying setup commands.
- Waits for the worktree to become ready before initializing the session state.
- Sets up initial agent/model selections for new sessions.
- Prevents concurrent conflicting creations by internal locking.

### Creation Sequence (Simplified)

Title: "Worktree Session Creator Lifecycle"
```mermaid
sequenceDiagram
    participant NewWD as "NewWorktreeDialog.tsx"
    participant WSC as "worktreeSessionCreator.ts"
    participant OCC as "openchamberConfig.ts"
    participant WM as "worktreeManager.ts"
    participant WB as "worktreeBootstrap.ts"
    participant SS as "useSessionUIStore"

    NewWD->>WSC: Start createWorktreeSessionForNewBranch()
    WSC->>OCC: Fetch setup-worktree commands
    WSC->>WM: Create worktree (async)
    WM-->>WSC: Returns pending WorktreeMetadata
    WSC->>WB: waitForWorktreeBootstrap(worktreePath)
    WB-->>WSC: Bootstrap ready signal
    WSC->>SS: Initialize new session metadata and runtime state
```

This flow is often triggered from UI dialogs when a user creates a new worktree and starts sessions bound to it.

Sources:  
[packages/ui/src/lib/worktreeSessionCreator.ts:28-172](),  
[packages/ui/src/components/session/NewWorktreeDialog.tsx:35-37](),  
[packages/ui/src/lib/worktrees/worktreeCreate.ts:1-50]()

---

## UI Components and Dialogs

### `NewWorktreeDialog` Component

- Path: `packages/ui/src/components/session/NewWorktreeDialog.tsx`
- React dialog component enabling users to create new worktrees bound to branches `[packages/ui/src/components/session/NewWorktreeDialog.tsx:126-131]()`.
- Supports two main modes:
  - Creating a new branch and worktree.
  - Selecting an existing branch to bind a new worktree.
- Includes complex features:
  - Linking GitHub Issues or Pull Requests to the worktree, adding rich session context.
  - Integration with Linear issue picker `[packages/ui/src/components/session/NewWorktreeDialog.tsx:139-140]()`.
  - Branch name normalization and sanitization `[packages/ui/src/components/session/NewWorktreeDialog.tsx:94-115]()`.
  - Validation logic for branch names and worktree names.
  - Coordinating with runtime API hooks, store state (projects, GitHub auth, etc) `[packages/ui/src/components/session/NewWorktreeDialog.tsx:133-149]()`.
  - Automatically awaiting worktree bootstrap before enabling session creation.
  - Optionally including pull request diffs during setup.
- Also uses custom keyboard handling from `worktreeCreateKeyboard` `[packages/ui/src/components/session/NewWorktreeDialog.tsx:33]()`.

### Dialog Component Dependency Graph

Title: "New Worktree Dialog Dependencies"
```mermaid
graph LR
    NWD["NewWorktreeDialog.tsx"]
    GID["GitHubIntegrationDialog.tsx"]
    LIP["LinearIssuePickerDialog.tsx"]
    WSC["worktreeSessionCreator.ts"]
    WM["worktreeManager.ts"]

    NWD --> GID
    NWD --> LIP
    NWD --> WSC
    WSC --> WM
```

Sources:  
[packages/ui/src/components/session/NewWorktreeDialog.tsx:1-878](),  
[packages/ui/src/lib/worktreeSessionCreator.ts:1-182]()

---

### `BranchSelector`

- `BranchSelector` (`packages/ui/src/components/views/git/BranchSelector.tsx`) provides a searchable picker UI for selecting source branches during new worktree creation and branch switching.
- Implements fuzzy branch ranking via `rankByQuery`.
- Supports listing local and remote branches with filtering and instant search.

Sources:  
[packages/ui/src/components/views/git/BranchSelector.tsx:1-200]()

---

### GitHub and Linear Issue Pickers

Integration dialogs and components allow linking issues and PRs to worktrees to provide rich context.

- **GitHubIntegrationDialog**: Main dialog for picking GitHub issues or PRs to attach to sessions.
- **GitHubIssuePickerDialog** (`packages/ui/src/components/session/GitHubIssuePickerDialog.tsx`):
  - Allows searching, selecting, and parsing issue numbers/URLs.
  - Fetches contextual JSON data representing issue and comments.
  - Can trigger creation of new sessions bound to GitHub issues.

- **GitHubPrPickerDialog**:
  - Similar to issue picker, but focused on PR selection.
  - Supports PR-specific data like diffs and branch upstream info.

- **LinearIssuePickerDialog**:
  - Provides Linear issue search and selection.
  - Builds linked issue metadata and triggers backend notifications on session creation.

These picker dialogs enrich sessions with issue tracking context, enhancing project traceability.

Sources:  
[packages/ui/src/components/session/GitHubIntegrationDialog.tsx:1-179](),  
[packages/ui/src/components/session/GitHubIssuePickerDialog.tsx:1-178](),  
[packages/ui/src/components/session/GitHubPrPickerDialog.tsx:1-186]()

---

## `WorktreeSectionContent` Settings Panel

- Located at `packages/ui/src/components/sections/openchamber/WorktreeSectionContent.tsx`.
- Provides a project-level UI panel to configure worktree settings:
  - Editable text area for shell commands under `setup-worktree`.
  - Toggle to enable/disable waiting for setup command completion.
  - Displays current worktrees for the active project.
- Reads and writes project config using `openchamberConfig` APIs.
- Uses `listProjectWorktrees` from `worktreeManager` to list existing worktrees.

This panel allows advanced users to customize environment setup per project.

Sources:  
[packages/ui/src/components/sections/openchamber/WorktreeSectionContent.tsx:1-212]()

---

## Worktree Deletion Flow

Deletion of worktrees is managed primarily in the session dialogs:

- `SessionDialogs.tsx` handles user confirmation dialogs for deleting either sessions or entire worktrees.
- Before removal:
  - Checks if the worktree is dirty or has uncommitted changes.
  - Options to delete local Git branch and remote branches.
- Calls `removeProjectWorktree` in `worktreeManager`, which:
  - Invokes `gitApi.git.worktree.remove` `[packages/ui/src/lib/worktrees/worktreeManager.ts:115-118]()`.
  - Optionally calls `deleteRemoteBranch` for remote cleanup `[packages/ui/src/lib/worktrees/worktreeManager.ts:8]()`.
- Updates UI stores and shows feedback toast notifications.

Title: "Worktree Deletion Sequence"
```mermaid
sequenceDiagram
    participant SD as "SessionDialogs.tsx"
    participant WM as "worktreeManager.ts"
    participant GA as "gitApi.ts"

    SD->>SD: Confirm delete worktree (check dirty)
    SD->>WM: Call removeProjectWorktree(...)
    WM->>GA: Delete remote branch if requested
    WM->>GA: Remove git worktree directory
    SD->>User: Toast success or failure message
```

Sources:  
[packages/ui/src/components/session/SessionDialogs.tsx:51-150](),  
[packages/ui/src/lib/worktrees/worktreeManager.ts:10-25]()

---

## Multi-Run Integration with Worktrees

- The `useMultiRunStore` manages orchestration of parallel AI model runs.
- Each parallel run gets a dedicated Git worktree and branch to isolate workspace state.
- Uses `createQuickWorktree` from `worktreeSessionCreator` for provisioning.
- Enforces naming conventions via branch slugification.
- Setup commands are executed for each worktree as configured per project.
- The Agent Manager UI allows users to configure and launch multi-run workflows with visual status.

Sources:  
[packages/ui/src/stores/useMultiRunStore.ts:1-220](),  
[packages/ui/src/components/multirun/MultiRunLauncher.tsx:85-184]()

---

## Summary: Code Entity Map

The following diagrams bridge natural language concepts to the key code entities handling Git worktree integration.

Title: "Natural Language to Code Entity Map for Worktrees"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NW_DIALOG["Worktree Creation UI"]
        WT_MANAGER["Worktree Logic / Manager"]
        CONFIG_STORE["Project Configuration"]
        SESS_DLG["Session Deletion & Cleanup"]
        MULTI_RUN["Parallel Execution (Multi-Run)"]
    end

    subgraph "CodeEntitySpace"
        NW_DIALOG --- NWD["NewWorktreeDialog.tsx"]
        NW_DIALOG --- BS["BranchSelector.tsx"]
        WT_MANAGER --- WM["worktreeManager.ts"]
        WT_MANAGER --- WS["worktreeStatus.ts"]
        CONFIG_STORE --- OCFG["openchamberConfig.ts"]
        SESS_DLG --- SD["SessionDialogs.tsx"]
        MULTI_RUN --- MRS["useMultiRunStore.ts"]
    end

    NWD --> WM
    WM --> GA["gitApi.ts"]
    WM --> USI["useSessionUIStore"]
    SD --> WM
    MRS --> WCR["worktreeCreate.ts"]
```

Title: "Worktree Lifecycle Code Architecture"
```mermaid
graph TD
    subgraph "Initialization and Setup"
        A[NewWorktreeDialog.tsx] --> B[worktreeSessionCreator.ts]
        B --> C[worktreeManager.ts]
        C --> D[worktreeBootstrap.ts]
    end
    subgraph "Configuration and Status"
        E[WorktreeSectionContent.tsx] --> F[openchamberConfig.ts]
        C --> G[worktreeStatus.ts]
    end
```

Sources:  
[packages/ui/src/lib/worktrees/worktreeManager.ts:1-194](),  
[packages/ui/src/lib/worktrees/worktreeBootstrap.ts:1-20](),  
[packages/ui/src/lib/worktrees/worktreeStatus.ts:1-50](),  
[packages/ui/src/lib/worktrees/sessionWorktreeMove.ts:1-159](),  
[packages/ui/src/lib/worktreeSessionCreator.ts:1-182](),  
[packages/ui/src/lib/openchamberConfig.ts:1-100](),  
[packages/ui/src/components/session/NewWorktreeDialog.tsx:1-878](),  
[packages/ui/src/components/sections/openchamber/WorktreeSectionContent.tsx:1-212]()

---

## References

| Topic                          | File/Path and Description                                                    |
|-------------------------------|-----------------------------------------------------------------------------|
| Worktree metadata type          | [`packages/ui/src/types/worktree.ts`]()                                     |
| Core worktree manager           | [`packages/ui/src/lib/worktrees/worktreeManager.ts`]()                      |
| Worktree bootstrap/readiness   | [`packages/ui/src/lib/worktrees/worktreeBootstrap.ts`]()                    |
| Worktree root and branch status| [`packages/ui/src/lib/worktrees/worktreeStatus.ts`]()                       |
| Session move flow               | [`packages/ui/src/lib/worktrees/sessionWorktreeMove.ts`]()                  |
| Worktree session creator        | [`packages/ui/src/lib/worktreeSessionCreator.ts`]()                         |
| Project config for setup cmds   | [`packages/ui/src/lib/openchamberConfig.ts`]()                             |
| Worktree creation dialog UI     | [`packages/ui/src/components/session/NewWorktreeDialog.tsx`]()              |
| Branch selector UI              | [`packages/ui/src/components/views/git/BranchSelector.tsx`]()               |
| GitHub issue and PR pickers     | [`packages/ui/src/components/session/GitHubIssuePickerDialog.tsx`](), [`packages/ui/src/components/session/GitHubPrPickerDialog.tsx`]() |
| Worktree settings panel         | [`packages/ui/src/components/sections/openchamber/WorktreeSectionContent.tsx`]() |
| Worktree deletion dialogs       | [`packages/ui/src/components/session/SessionDialogs.tsx`]()                 |
| MultiRun store and orchestration| [`packages/ui/src/stores/useMultiRunStore.ts`]()                           |

Sources:  
[packages/ui/src/lib/worktrees/worktreeManager.ts:1-194](),  
[packages/ui/src/lib/worktrees/worktreeBootstrap.ts:1-20](),  
[packages/ui/src/lib/worktrees/worktreeStatus.ts:1-50](),  
[packages/ui/src/lib/worktrees/sessionWorktreeMove.ts:1-159](),  
[packages/ui/src/lib/worktreeSessionCreator.ts:1-182](),  
[packages/ui/src/lib/openchamberConfig.ts:1-100](),  
[packages/ui/src/components/session/NewWorktreeDialog.tsx:1-878](),  
[packages/ui/src/components/session/GitHubIssuePickerDialog.tsx:1-178](),  
[packages/ui/src/components/session/GitHubPrPickerDialog.tsx:1-186](),  
[packages/ui/src/components/sections/openchamber/WorktreeSectionContent.tsx:1-212](),  
[packages/ui/src/components/session/SessionDialogs.tsx:1-150](),  
[packages/ui/src/stores/useMultiRunStore.ts:1-220]()

---

