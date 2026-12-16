<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · extra page Checkpoint System · fetched 2026-11-19 -->

# Checkpoint System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/checkpointing/CheckpointDiffQuery.ts](apps/server/src/checkpointing/CheckpointDiffQuery.ts)
- [apps/server/src/git/GitManager.test.ts](apps/server/src/git/GitManager.test.ts)
- [apps/server/src/git/GitManager.ts](apps/server/src/git/GitManager.ts)
- [apps/server/src/git/GitWorkflowService.ts](apps/server/src/git/GitWorkflowService.ts)
- [apps/server/src/orchestration-v2/RunFinalizationQueue.test.ts](apps/server/src/orchestration-v2/RunFinalizationQueue.test.ts)
- [apps/server/src/orchestration-v2/RunFinalizationService.test.ts](apps/server/src/orchestration-v2/RunFinalizationService.test.ts)
- [apps/server/src/orchestration-v2/RunFinalizationService.ts](apps/server/src/orchestration-v2/RunFinalizationService.ts)
- [apps/server/src/processRunner.test.ts](apps/server/src/processRunner.test.ts)
- [apps/server/src/processRunner.ts](apps/server/src/processRunner.ts)
- [apps/server/src/testUtils/processProbe.ts](apps/server/src/testUtils/processProbe.ts)
- [apps/server/src/vcs/GitVcsDriver.test.ts](apps/server/src/vcs/GitVcsDriver.test.ts)
- [apps/server/src/vcs/GitVcsDriver.ts](apps/server/src/vcs/GitVcsDriver.ts)
- [apps/server/src/vcs/GitVcsDriverCore.test.ts](apps/server/src/vcs/GitVcsDriverCore.test.ts)
- [apps/server/src/vcs/GitVcsDriverCore.ts](apps/server/src/vcs/GitVcsDriverCore.ts)
- [apps/server/src/vcs/VcsProcess.test.ts](apps/server/src/vcs/VcsProcess.test.ts)
- [apps/server/src/vcs/VcsProcess.ts](apps/server/src/vcs/VcsProcess.ts)
- [apps/server/src/vcs/VcsStatusBroadcaster.test.ts](apps/server/src/vcs/VcsStatusBroadcaster.test.ts)
- [apps/server/src/vcs/VcsStatusBroadcaster.ts](apps/server/src/vcs/VcsStatusBroadcaster.ts)
- [apps/server/src/vcs/checkpointUntrackedBlobs.ts](apps/server/src/vcs/checkpointUntrackedBlobs.ts)
- [apps/web/src/clientPersistenceStorage.test.ts](apps/web/src/clientPersistenceStorage.test.ts)
- [apps/web/src/components/DiffPanel.browser.test.tsx](apps/web/src/components/DiffPanel.browser.test.tsx)
- [apps/web/src/components/DiffPanel.tsx](apps/web/src/components/DiffPanel.tsx)
- [apps/web/src/components/diffs/useCodeViewFileReveal.test.ts](apps/web/src/components/diffs/useCodeViewFileReveal.test.ts)
- [apps/web/src/components/diffs/useCodeViewFileReveal.ts](apps/web/src/components/diffs/useCodeViewFileReveal.ts)
- [apps/web/src/components/pullRequest/PullRequestCodeTab.browser.test.tsx](apps/web/src/components/pullRequest/PullRequestCodeTab.browser.test.tsx)
- [apps/web/src/components/pullRequest/PullRequestCodeTab.tsx](apps/web/src/components/pullRequest/PullRequestCodeTab.tsx)
- [apps/web/src/components/pullRequest/PullRequestReviewAnnotation.tsx](apps/web/src/components/pullRequest/PullRequestReviewAnnotation.tsx)
- [apps/web/src/components/pullRequest/pullRequestDiff.logic.test.ts](apps/web/src/components/pullRequest/pullRequestDiff.logic.test.ts)
- [apps/web/src/components/pullRequest/pullRequestDiff.logic.ts](apps/web/src/components/pullRequest/pullRequestDiff.logic.ts)
- [apps/web/src/diffFileActions.test.ts](apps/web/src/diffFileActions.test.ts)
- [apps/web/src/diffFileActions.ts](apps/web/src/diffFileActions.ts)
- [apps/web/src/diffPanelStore.test.ts](apps/web/src/diffPanelStore.test.ts)
- [apps/web/src/diffPanelStore.ts](apps/web/src/diffPanelStore.ts)
- [apps/web/src/lib/openPullRequestLink.browser.test.tsx](apps/web/src/lib/openPullRequestLink.browser.test.tsx)
- [packages/contracts/src/checkpointDiff.ts](packages/contracts/src/checkpointDiff.ts)
- [packages/contracts/src/git.test.ts](packages/contracts/src/git.test.ts)
- [packages/contracts/src/git.ts](packages/contracts/src/git.ts)
- [packages/contracts/src/vcs.ts](packages/contracts/src/vcs.ts)
- [packages/source-control-core/src/server/SourceControlProvider.test.ts](packages/source-control-core/src/server/SourceControlProvider.test.ts)
- [packages/source-control-core/src/server/SourceControlProvider.ts](packages/source-control-core/src/server/SourceControlProvider.ts)
- [packages/source-control-github/src/server/GitHubSourceControlProvider.test.ts](packages/source-control-github/src/server/GitHubSourceControlProvider.test.ts)
- [packages/source-control-github/src/server/GitHubSourceControlProvider.ts](packages/source-control-github/src/server/GitHubSourceControlProvider.ts)

</details>



## Purpose and Scope

The Checkpoint System provides Git-based workspace state snapshots at conversation turn boundaries, enabling diff generation, untracked blob capture, and rollback capabilities. This system captures the filesystem state before and after each turn, generates unified diffs of changes via `CheckpointDiffQuery`, and coordinates filesystem reverts with provider conversation rollback to maintain consistency.

The system bridges asynchronous provider runtime events with the deterministic orchestration event store and Git VCS drivers (`[apps/server/src/vcs/GitVcsDriverCore.ts:1-50]`).

Sources: `[apps/server/src/vcs/GitVcsDriverCore.ts:1-50]()`, `[apps/server/src/vcs/GitVcsDriver.ts:1-53]()`

---

## Architecture Overview

The checkpoint system operates within the event-sourced orchestration architecture. It listens to provider runtime events and orchestration domain events to manage Git-based workspace snapshot refs, perform diff computations, and revert workspace state.

### Diagram: Checkpoint System Code Entity Mapping

```mermaid
graph TB
    subgraph "CodeEntitySpace_Events"
        RuntimeBus["RuntimeReceiptBus"]
        DomainStream["OrchestrationEngineService"]
    end
    
    subgraph "CodeEntitySpace_Reactors"
        Worker["DrainableWorker"]
        EnsureBaseline["ensurePreTurnBaselineFromTurnStart"]
        CaptureCompletion["captureCheckpointFromTurnCompletion"]
        HandleRevert["handleRevertRequested"]
    end
    
    subgraph "CodeEntitySpace_VcsDrivers"
        DriverCore["GitVcsDriverCore.makeGitVcsDriverCore"]
        CaptureCheckpoint["GitVcsDriver.execute"]
        DiffCheckpoints["CheckpointDiffQuery"]
    end
    
    subgraph "GitRepository"
        GitRefs["refs/t3/checkpoints/{threadId}/{turnCount}"]
        WorkingTree["Working Directory"]
    end
    
    RuntimeBus --> Worker
    DomainStream --> Worker
    
    Worker -->|"turn.started"| EnsureBaseline
    Worker -->|"turn.completed"| CaptureCompletion
    Worker -->|"thread.checkpoint-revert-requested"| HandleRevert
    
    EnsureBaseline --> CaptureCheckpoint
    CaptureCompletion --> CaptureCheckpoint
    CaptureCompletion --> DiffCheckpoints
    
    CaptureCheckpoint --> DriverCore
    DriverCore --> GitRefs
    HandleRevert --> WorkingTree
```

Sources: `[apps/server/src/vcs/GitVcsDriverCore.ts:1-50]`, `[apps/server/src/vcs/GitVcsDriver.ts:1-53]`

---

## Checkpoint Reference Format & Untracked Blob Capture

Checkpoints are stored as Git refs with a deterministic naming scheme related to thread IDs and turn counts. This allows representing each checkpoint uniquely in Git’s refs namespace while capturing untracked files alongside tracked modifications.

| Component       | Format                                  | Example                                    |
|-----------------|----------------------------------------|--------------------------------------------|
| Prefix          | `refs/t3/checkpoints/`                  | Fixed prefix                               |
| Thread ID       | `{threadId}`                           | `thread-abc123`                            |
| Turn Count      | `{turnCount}`                         | `0` (baseline), `1`, `2`, etc.             |
| **Full Format** | `refs/t3/checkpoints/{threadId}/{turnCount}` | `refs/t3/checkpoints/thread-abc123/5`           |

Untracked blobs are captured by staging new files temporarily or committing them into the checkpoint snapshot structure without mutating the user's explicit working tree state, utilizing utilities defined in `[apps/server/src/vcs/checkpointUntrackedBlobs.ts]()`.

Sources: `[apps/server/src/vcs/GitVcsDriverCore.ts:1-50]`, `[apps/server/src/vcs/GitVcsDriver.ts:40-53]`

---

## Checkpoint Capture Lifecycle

The system captures snapshots twice per turn: a **pre-turn baseline** and a **post-turn completion** checkpoint.

### Pre-Turn Baseline Capture
Pre-turn baselines are lazily captured when provider runtime events indicating `turn.started` arrive. The system verifies whether the baseline checkpoint ref (`refs/t3/checkpoints/{threadId}/0`) exists before capturing it to avoid redundancy.

### Post-Turn Checkpoint Capture
When the provider emits turn completion events, the system captures an updated checkpoint reflecting the state after the turn:
1. Calculates the next turn count as `currentTurnCount + 1`.
2. Captures a checkpoint Git ref for this turn using `GitVcsDriver` primitives (`[apps/server/src/vcs/GitVcsDriver.ts:1-53]`).
3. Generates unified diffs between previous and current checkpoints.
4. Dispatches diff completion orchestration events containing file statistics and patch previews.

Sources: `[apps/server/src/vcs/GitVcsDriverCore.ts:1-50]`, `[apps/server/src/vcs/GitVcsDriver.ts:1-53]`

---

## Workspace Directory Resolution

To operate on the correct Git repository, the checkpoint system resolves the workspace directory (`cwd`) using a strict precedence order:
1. The active provider session's current working directory (`cwd`) if available.
2. The thread’s dedicated worktree path if assigned.
3. The project's workspace root directory.

Sources: `[apps/server/src/vcs/GitVcsDriverCore.ts:1-128]`, `[apps/server/src/git/GitManager.ts:1-100]`

---

## Checkpoint Revert Functionality

The revert system provides rollback functionality to restore the state of both the filesystem and provider conversation history to a given turn.

### Diagram: Revert Process Sequence

```mermaid
sequenceDiagram
    participant UI as "DiffPanel"
    participant OE as "OrchestrationEngineService"
    participant GW as "GitWorkflowService"
    participant DV as "GitVcsDriver"
    
    UI->>OE: "dispatch(thread.checkpoint-revert-requested)"
    OE->>GW: "runStackedAction / restoreCheckpoint"
    GW->>DV: "execute(git reset --hard && git clean -fd)"
    DV-->>GW: "Success"
    GW-->>OE: "State Restored"
    OE-->>UI: "Broadcast Status Update"
```

Sources: `[apps/server/src/git/GitWorkflowService.ts:1-75]`, `[apps/server/src/vcs/GitVcsDriver.ts:1-53]`

---

## Checkpoint Diff Generation & CheckpointDiffQuery

The diff query system exposes read-only access to unified diffs between arbitrary checkpoint refs. It powers backend diff calculations and UI review components.

### Diagram: Diff Query Data Flow

```mermaid
graph LR
    subgraph "CodeEntitySpace_QueryLayer"
        CDQ["CheckpointDiffQuery"]
        GW_Status["GitWorkflowService.status"]
    end
    
    subgraph "CodeEntitySpace_VcsDriver"
        Driver["GitVcsDriver.execute"]
        Parser["PATCH_RENDER_PREFIX_ARGS"]
    end
    
    subgraph "GitRepository"
        Refs["refs/t3/checkpoints/{threadId}/{turnCount}"]
    end
    
    CDQ -->|"diffCheckpoints"| Driver
    Driver -->|"git diff"| Refs
    Driver --> Parser
    GW_Status --> Driver
```

Sources: `[apps/server/src/vcs/GitVcsDriverCore.ts:100-130]`, `[apps/server/src/vcs/GitVcsDriver.ts:1-53]`

---

## Diff Emission to UI and Frontend Integration

The frontend consumes checkpoint diffs through React components such as `DiffPanel` (`[apps/web/src/components/DiffPanel.tsx:1-50]`) and `PullRequestCodeTab` (`[apps/web/src/components/pullRequest/PullRequestCodeTab.tsx:1-50]`). 

- **Diff Rendering**: Uses `@pierre/diffs` along with helper functions in `diffRendering.ts` to render unified and split view diffs.
- **Live Refresh**: Subscribes to workspace VCS status changes and checkpoint updates via `useLiveRefresh` and query hooks (`[apps/web/src/components/DiffPanel.tsx:39-65]`).
- **Revert Actions**: Provides user controls to inspect turn checkpoints and trigger point-in-time rollbacks.

Sources: `[apps/web/src/components/DiffPanel.tsx:1-110]`, `[apps/web/src/components/pullRequest/PullRequestCodeTab.tsx:1-50]`

---

## Summary

The Checkpoint System in T3Code integrates Git-based snapshots with the orchestration event stream, providing deterministic workspace snapshots per conversation turn, untracked blob capture, efficient diff generation via `CheckpointDiffQuery`, revert capabilities, and clean Git ref naming conventions (`refs/t3/checkpoints/{threadId}/{turnCount}`).

Sources: `[apps/server/src/vcs/GitVcsDriverCore.ts:1-50]`, `[apps/web/src/components/DiffPanel.tsx:1-60]`

---

