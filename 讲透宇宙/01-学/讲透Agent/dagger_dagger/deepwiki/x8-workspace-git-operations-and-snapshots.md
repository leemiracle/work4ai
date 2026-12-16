<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · extra page Workspace Git Operations and Snapshots · fetched 2026-11-13 -->

# Workspace Git Operations and Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/unreleased/Added-20260905-200000.yaml](.changes/unreleased/Added-20260905-200000.yaml)
- [.changes/unreleased/Fixed-20260907-201921.yaml](.changes/unreleased/Fixed-20260907-201921.yaml)
- [.changes/unreleased/Fixed-20260912-180000.yaml](.changes/unreleased/Fixed-20260912-180000.yaml)
- [core/changeset_merge_phases.go](core/changeset_merge_phases.go)
- [core/changeset_native.go](core/changeset_native.go)
- [core/changeset_native_test.go](core/changeset_native_test.go)
- [core/changeset_onto.go](core/changeset_onto.go)
- [core/changeset_onto_test.go](core/changeset_onto_test.go)
- [core/git_commit_create.go](core/git_commit_create.go)
- [core/git_commit_create_test.go](core/git_commit_create_test.go)
- [core/git_commit_test.go](core/git_commit_test.go)
- [core/git_host_history.go](core/git_host_history.go)
- [core/git_host_history_test.go](core/git_host_history_test.go)
- [core/git_local_checkout_tree.go](core/git_local_checkout_tree.go)
- [core/git_local_checkout_tree_test.go](core/git_local_checkout_tree_test.go)
- [core/git_local_cow.go](core/git_local_cow.go)
- [core/git_local_cow_test.go](core/git_local_cow_test.go)
- [core/git_local_incremental.go](core/git_local_incremental.go)
- [core/git_local_incremental_test.go](core/git_local_incremental_test.go)
- [core/git_local_validate.go](core/git_local_validate.go)
- [core/git_source_tree.go](core/git_source_tree.go)
- [core/integration/git_commit_test.go](core/integration/git_commit_test.go)
- [core/integration/testdata/modules/go/workspace-export-sandbox/main.go](core/integration/testdata/modules/go/workspace-export-sandbox/main.go)
- [core/integration/workspace_api_test.go](core/integration/workspace_api_test.go)
- [core/integration/workspace_checkpoint_test.go](core/integration/workspace_checkpoint_test.go)
- [core/integration/workspace_commit_test.go](core/integration/workspace_commit_test.go)
- [core/integration/workspace_export_test.go](core/integration/workspace_export_test.go)
- [core/integration/workspace_git_directory_test.go](core/integration/workspace_git_directory_test.go)
- [core/integration/workspace_git_legacy_test.go](core/integration/workspace_git_legacy_test.go)
- [core/integration/workspace_pull_test.go](core/integration/workspace_pull_test.go)
- [core/integration/workspace_synthetic_test.go](core/integration/workspace_synthetic_test.go)
- [core/schema/git_commit_create.go](core/schema/git_commit_create.go)
- [core/schema/lazy_resolver_cleanup_test.go](core/schema/lazy_resolver_cleanup_test.go)
- [core/schema/workspace.go](core/schema/workspace.go)
- [core/schema/workspace_checkpoint.go](core/schema/workspace_checkpoint.go)
- [core/schema/workspace_checkpoint_prompt_test.go](core/schema/workspace_checkpoint_prompt_test.go)
- [core/schema/workspace_commit.go](core/schema/workspace_commit.go)
- [core/schema/workspace_export.go](core/schema/workspace_export.go)
- [core/schema/workspace_overlay_search_test.go](core/schema/workspace_overlay_search_test.go)
- [core/schema/workspace_pull.go](core/schema/workspace_pull.go)
- [core/schema/workspace_targets.go](core/schema/workspace_targets.go)
- [core/schema/workspace_test.go](core/schema/workspace_test.go)
- [core/workspace.go](core/workspace.go)
- [core/workspace_client_context.go](core/workspace_client_context.go)
- [core/workspace_context.go](core/workspace_context.go)
- [core/workspace_export.go](core/workspace_export.go)
- [core/workspace_identity.go](core/workspace_identity.go)
- [core/workspace_identity_test.go](core/workspace_identity_test.go)
- [core/workspace_persistence_test.go](core/workspace_persistence_test.go)
- [core/workspace_pull.go](core/workspace_pull.go)
- [core/workspace_pull_refresh_test.go](core/workspace_pull_refresh_test.go)
- [core/workspace_pull_test.go](core/workspace_pull_test.go)
- [engine/session/git/git_apply.go](engine/session/git/git_apply.go)
- [engine/session/git/git_apply_integration.go](engine/session/git/git_apply_integration.go)
- [engine/session/git/git_apply_integration_test.go](engine/session/git/git_apply_integration_test.go)
- [engine/session/git/git_apply_test.go](engine/session/git/git_apply_test.go)
- [engine/session/git/git_capture.go](engine/session/git/git_capture.go)
- [engine/session/git/git_capture_test.go](engine/session/git/git_capture_test.go)
- [internal-docs/git-native-workspace-commits.md](internal-docs/git-native-workspace-commits.md)

</details>



## Purpose and Scope
This document details the architecture and implementation of Dagger's workspace Git operations, snapshots, checkpointing, native commits, changeset integration, and host history management. These subsystems allow Dagger to bridge local host development environments and in-engine containerized DAG execution by performing Git operations directly over cached object databases, avoiding costly full-checkout materializations.

Sources: `internal-docs/git-native-workspace-commits.md:1-57` [internal-docs/git-native-workspace-commits.md:1-57](), `core/schema/workspace.go:1-103` [core/schema/workspace.go:1-103]()

---

## 1. Workspace Overlays and Architecture

A workspace in Dagger represents a detected or injected project boundary containing configuration (`dagger.toml`), source code, uncommitted changes, and active mounts. The core Go type `Workspace` encapsulates a private backing source (`WorkspaceSource`) and state overlays [core/workspace.go:95-159]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    WS["core.Workspace"] -->|holds| WSS["core.WorkspaceSource"]
    WSS --> WSSCL["core.WorkspaceSourceClientLocal"]
    WSS --> WSSO["core.WorkspaceSourceOverlay"]
    WSS --> WSSGR["core.WorkspaceSourceGitRef"]
    WS -->|manages| Mounts["core.Directory (mounts)"]
    WS -->|tracks| Uncommitted["core.Changeset"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 1: Workspace Object Architecture mapping schema objects to code entities.*

Sources: `core/workspace.go:95-159` [core/workspace.go:95-159](), `core/schema/workspace.go:58-103` [core/schema/workspace.go:58-103]()

---

## 2. Checkpoint and Snapshot via Git Capture

Workspace snapshotting converts a live host client checkout into a portable, host-independent workspace value within the Dagger engine. This process is orchestrated by `workspaceSchema.snapshot` and `workspaceSchema.freeze` [core/schema/workspace_checkpoint.go:30-100]().

```mermaid
sequenceDiagram
    participant User as "Client API"
    participant WS as "workspaceSchema.snapshot"
    participant Freeze as "workspaceSchema.freeze"
    participant Engine as "bk.CaptureGit"

    User->>WS: "Snapshot()"
    WS->>Freeze: "freeze(ctx, parent)"
    Freeze->>Engine: "bk.CaptureGit(clientCtx, ws.HostPath(), policy, chunkCb)"
    Note over Engine: "Captures Git commits, staged, & untracked files"
    Engine-->Freeze: "CaptureGitMetadata & Objects"
    Freeze-->WS: "Frozen Workspace Object"
    WS-->User: "Immutable Snapshot ID"
```
*Figure 2: Data flow during workspace checkpointing and Git capture.*

When `Workspace.snapshot` is invoked, the engine verifies client metadata matching and calls `CaptureGit` on the BuildKit client provider [core/schema/workspace_checkpoint.go:140-176](). Untracked files and modifications are evaluated against active policies and interactively approved if necessary.

Sources: `core/schema/workspace_checkpoint.go:30-187` [core/schema/workspace_checkpoint.go:30-187]()

---

## 3. Native Commit Construction

To avoid rebuilding repositories from filesystems when recording edits, Dagger implements **native commit construction** (`GitCommitChangesetNative` and `GitCommitChangesetNativeBase`) [core/git_commit_create.go:56-147](). Instead of materializing a full worktree with `.git` and running standard CLI routines, Dagger works directly on the underlying Git object database.

```mermaid
graph TD
    subcode["Code Entity Space"]
    Root["workspaceSchema.withCommit"] -->|calls| NativeBase["core.GitCommitChangesetNativeBase"]
    NativeBase -->|checks| ParentCheck["Verify SHA-1 & Ref Kinds"]
    ParentCheck -->|eligible| RunNative["core.GitCommitChangesetNative"]
    ParentCheck -->|ineligible| Fallback["core.GitCommitChangeset (Merge Path)"]
    RunNative -->|scratch repo| ReadTree["git read-tree & update-index"]
    ReadTree --> WriteTree["git write-tree"]
    WriteTree --> CommitTree["git commit-tree"]
    CommitTree --> Publish["core.publishNativeCommit"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 3: Native commit dispatch logic and fallback paths.*

### Eligibility Checks
Native commits require strict provenance verification. Operations fail or fall back if any of the following apply:
* Non-SHA-1 object formats or reftable ref storage [internal-docs/git-native-workspace-commits.md:40-51]()
* Storage not fully owned by the snapshot (e.g., linked worktrees, shallow histories without valid anchors) [internal-docs/git-native-workspace-commits.md:42-45]()
* Changes to `.gitmodules` or gitlinks (submodules) [internal-docs/git-native-workspace-commits.md:46-56]()

Sources: `core/git_commit_create.go:56-194` [core/git_commit_create.go:56-147](), `internal-docs/git-native-workspace-commits.md:1-57` [internal-docs/git-native-workspace-commits.md:1-57]()

---

## 4. Changeset Integration and Native Workspace Merges

When multiple edits or concurrent incoming source changes must be merged into a workspace, `TryNativeWorkspaceMerge` reconciles same-base Git changes without restaging the entire baseline directory [core/changeset_native.go:31-139]().

The procedure creates a Copy-on-Write (CoW) child of the `Before` snapshot, runs sparse indexing and delta validation against declared paths (`ChangesetPaths`), and applies the merge directly within a temporary bare Git instance [core/changeset_native.go:87-122]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Merge["core.TryNativeWorkspaceMerge"] -->|validates| BaseCheck["gitCommitChangesetNativeBaseReason"]
    BaseCheck -->|valid| RepoMount["LocalGitRepository.mount"]
    RepoMount -->|executes| GitMerge["core.nativeWorkspaceMerge"]
    GitMerge -->|resolves conflicts| ResultDir["*core.Directory (COW Child)"]
    BaseCheck -->|invalid| FallbackMerge["Standard Three-Way Merge"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 4: Changeset reconciliation and native merge pipeline.*

Sources: `core/changeset_native.go:31-139` [core/changeset_native.go:31-139]()

---

## 5. Pull, Export, and Host History Donors

Workspaces support pulling commits from source repositories via `compareCommitsFrom` and `withCommitsFrom` [core/schema/workspace.go:80-98](). 

### Pull Operations and Planning
* **Fast-Forward**: Applied when selected commits include all new ancestors of their tip [core/schema/workspace.go:89-95]().
* **Cherry-Pick**: Executed oldest-first when histories diverge, preserving original author metadata and setting reproducible committer dates [core/schema/workspace.go:92-95]().
* **Conflict Handling**: Any file-level conflict fails the operation immediately, preventing silent data loss [core/schema/workspace.go:93]().

Sources: `core/schema/workspace.go:80-103` [core/schema/workspace.go:80-103](), `core/integration/workspace_pull_test.go:28-73` [core/integration/workspace_pull_test.go:28-73]()

---

