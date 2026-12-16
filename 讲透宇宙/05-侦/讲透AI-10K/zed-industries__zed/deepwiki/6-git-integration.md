<!-- source: DeepWiki mcp.deepwiki.com · repo zed-industries/zed · page 6 Git Integration · fetched 2026-11-19 -->

# Git Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/collab/src/rpc.rs](crates/collab/src/rpc.rs)
- [crates/collab/tests/integration/git_tests.rs](crates/collab/tests/integration/git_tests.rs)
- [crates/collab/tests/integration/remote_editing_collaboration_tests.rs](crates/collab/tests/integration/remote_editing_collaboration_tests.rs)
- [crates/fs/src/fake_git_repo.rs](crates/fs/src/fake_git_repo.rs)
- [crates/git/src/git.rs](crates/git/src/git.rs)
- [crates/git/src/repository.rs](crates/git/src/repository.rs)
- [crates/git_ui/src/commit_context_menu.rs](crates/git_ui/src/commit_context_menu.rs)
- [crates/git_ui/src/commit_modal.rs](crates/git_ui/src/commit_modal.rs)
- [crates/git_ui/src/git_graph.rs](crates/git_ui/src/git_graph.rs)
- [crates/git_ui/src/git_panel.rs](crates/git_ui/src/git_panel.rs)
- [crates/git_ui/src/git_ui.rs](crates/git_ui/src/git_ui.rs)
- [crates/project/src/git_store.rs](crates/project/src/git_store.rs)
- [crates/project/tests/integration/git_store.rs](crates/project/tests/integration/git_store.rs)
- [crates/proto/proto/git.proto](crates/proto/proto/git.proto)
- [crates/proto/proto/zed.proto](crates/proto/proto/zed.proto)
- [crates/proto/src/proto.rs](crates/proto/src/proto.rs)
- [crates/remote_server/src/remote_editing_tests.rs](crates/remote_server/src/remote_editing_tests.rs)
- [docs/src/ai/edit-prediction.md](docs/src/ai/edit-prediction.md)
- [docs/src/ai/parallel-agents.md](docs/src/ai/parallel-agents.md)
- [docs/src/finding-navigating.md](docs/src/finding-navigating.md)
- [docs/src/getting-started.md](docs/src/getting-started.md)
- [docs/src/git.md](docs/src/git.md)
- [docs/src/globs.md](docs/src/globs.md)
- [docs/src/key-bindings.md](docs/src/key-bindings.md)
- [docs/src/languages/json.md](docs/src/languages/json.md)
- [docs/src/languages/yaml.md](docs/src/languages/yaml.md)
- [docs/src/reference/cli.md](docs/src/reference/cli.md)
- [docs/src/repl.md](docs/src/repl.md)
- [docs/src/vim.md](docs/src/vim.md)
- [docs/src/windows-and-projects.md](docs/src/windows-and-projects.md)

</details>



This page provides a high-level overview of Zed's version control and Git integration features, outlining how the UI components, project service layers, and repository abstraction crates interact.

Zed’s version control architecture is divided into specialized sub-systems covering panel UIs, store management, diff rendering, staging pipelines, and commit history. For deep technical details, refer to the child pages:
- [Git Panel and UI](#6.1) — GitPanel, commit workflow, staging, branch/stash pickers, commit modal, view modes.
- [Git Store Architecture](#6.2) — GitStore, Repository entity, GitRepository trait, hosting providers, askpass, RPC sync.
- [Diff System and Staging](#6.3) — BufferDiff, BufferGitState, hunk staging, index text, project diff view, git graph.
- [Blame and Commit History](#6.4) — Gutter blame, blame UI, commit tooltips, commit view, branch diff review.

---

## Overview and Crate Layers

Zed's Git integration is organized across multiple architectural layers, decoupling GPU-accelerated UI presentation components from repository operations and protocol synchronization:

| Layer | Crate | Primary Types & Responsibilities |
|-------|-------|----------------------------------|
| **UI** | `crates/git_ui` | `GitPanel`, `ProjectDiff`, `CommitModal`, `CommitView`, `BranchList` [crates/git_ui/src/git_ui.rs:39-61]() |
| **Project Service** | `crates/project` | `GitStore`, `Repository`, `BufferGitState`, `ConflictSet` [crates/project/src/git_store.rs:103-122]() |
| **Repository Abstraction** | `crates/git` | `GitRepository` trait, `Oid`, `Branch`, `CommitData`, `FileStatus` [crates/git/src/repository.rs:100-114]() |
| **Filesystem / Testing** | `crates/fs` | `FakeGitRepository`, `FakeGitRepositoryState` [crates/fs/src/fake_git_repo.rs:35-84]() |
| **Protocol** | `crates/proto` | Protobuf messages like `UpdateRepository`, `UpdateDiffBases`, `GitBranchesResponse` [crates/proto/proto/git.proto:7-149]() |

The `git` crate defines fundamental Git-related data types and the core `GitRepository` trait that abstracts repository operations. The `project` crate provides a higher-level management entity, `GitStore`, which maintains Git repositories and their state within a user project. The `git_ui` crate builds on these layers by rendering interactive Git panels, commit dialogs, and branch pickers.

Sources: [crates/git_ui/src/git_ui.rs:39-61](), [crates/project/src/git_store.rs:103-122](), [crates/git/src/repository.rs:100-114](), [crates/fs/src/fake_git_repo.rs:35-84](), [crates/proto/proto/git.proto:7-149]()

---

## System Architecture

This diagram bridges natural language concepts in Git integration to concrete code entities, showing the main components and their relationships:

**Diagram: "GitIntegrationEntityArchitecture"**

```mermaid
graph TD
    subgraph git_ui_crate ["crates/git_ui"]
        GitPanel["git_panel::GitPanel"]
        ProjectDiff["project_diff::ProjectDiff"]
        BranchList["branch_picker::BranchList"]
        CommitModal["commit_modal::CommitModal"]
    end

    subgraph project_crate ["crates/project"]
        GitStore["git_store::GitStore"]
        Repository["git_store::Repository"]
        BufferGitState["git_store::BufferGitState"]
        ConflictSet["conflict_set::ConflictSet"]
    end

    subgraph git_core_crate ["crates/git"]
        GitRepositoryTrait["repository::GitRepository"]
        FileStatus["status::FileStatus"]
        Branch["repository::Branch"]
        CommitData["repository::CommitData"]
    end

    subgraph fs_crate ["crates/fs"]
        FakeGitRepository["fake_git_repo::FakeGitRepository"]
    end

    GitPanel --> GitStore
    GitPanel --> Repository
    ProjectDiff --> Repository
    CommitModal --> GitPanel
    BranchList --> Repository

    GitStore --> Repository
    Repository --> GitRepositoryTrait
    GitStore --> BufferGitState
    BufferGitState --> ConflictSet

    FakeGitRepository -- "implements" --> GitRepositoryTrait
```

Sources: [crates/project/src/git_store.rs:103-122](), [crates/git/src/repository.rs:100-114](), [crates/fs/src/fake_git_repo.rs:35-44]()

---

## Core Sub-Systems and Child Pages

### 6.1 Git Panel and UI
The `GitPanel` is the primary user interface for version control tasks. It manages staged and unstaged changes, branch and stash pickers, commit dialogs, and displays changes in tree or flat modes. For comprehensive UI mechanics, action handling, commit workflows, and keyboard navigation, see the child page: [Git Panel and UI](#6.1).

Sources: [crates/git_ui/src/git_panel.rs:127-172]()

### 6.2 Git Store Architecture
`GitStore` in the project crate manages multiple Git repositories within a project. It tracks repository states, handles buffered Git operations, coordinates credential requests via `AskPassDelegate`, manages worktrees, and integrates with remote synchronization protocols. Refer to [Git Store Architecture](#6.2) for detailed repository lifecycle and RPC integration.

Sources: [crates/project/src/git_store.rs:103-122]()

### 6.3 Diff System and Staging
Zed provides granular diffing and staging via `BufferDiff` and `BufferGitState`, enabling line and hunk-level staging inside editor buffers. This system includes generation of diffs against HEAD and index versions, management of index text, and visualization of project-wide changes. For complete design details and staging UI integration, see [Diff System and Staging](#6.3).

Sources: [crates/project/src/git_store.rs:155-183]()

### 6.4 Blame and Commit History
Blame decoration and commit history features tightly integrate with editors, including gutter blame annotations showing authorship details, commit tooltips on hover, detailed commit views, and interactive branch diff reviews. See [Blame and Commit History](#6.4) for full explanation of the blame system and history navigation UI.

Sources: [crates/git_ui/src/git_ui.rs:63-65]()

---

## Data Flow Example: Hunk Staging Execution Flow

Here is a sequence illustrating how user actions in the editor propagate through Git state management and repository operations:

**Diagram: "HunkStagingExecutionFlow"**

```mermaid
sequenceDiagram
    participant User as "User"
    participant Editor as "editor::Editor"
    participant GS as "project::git_store::GitStore"
    participant BGS as "git_store::BufferGitState"
    participant Repo as "git_store::Repository"
    participant Backend as "repository::GitRepository"

    User->>Editor: "ToggleStaged action"
    Editor->>GS: "Request index update"
    GS->>BGS: "Increment hunk_staging_operation_count"
    Note over BGS: "Tracks pending writes to disk"
    GS->>Repo: "Update BufferDiff staging state"
    Repo->>Backend: "Invoke git index text write"
    Backend-->>Repo: "Confirm index write success"
```

Sources: [crates/project/src/git_store.rs:172-178](), [crates/fs/src/fake_git_repo.rs:35-44]()

---

## Remote Synchronization and Collaboration

Zed's Git integration supports remote collaboration and synchronization by exchanging protobuf messages defined in `crates/proto/proto/git.proto` [crates/proto/proto/git.proto:1-192](). Key protocol messages include:
- `UpdateRepository`: Shares comprehensive repository status, branch info, stash entries, and merge conflicts [crates/proto/proto/git.proto:127-150]().
- `UpdateDiffBases`: Synchronizes staged and committed base text states between collaborators [crates/proto/proto/git.proto:12-38]().
- `OpenUnstagedDiff`: Requests unstaged diff text for a given buffer [crates/proto/proto/git.proto:40-48]().
- `GitGetBranches`: Commands to fetch branch lists from the remote repository [crates/proto/proto/git.proto:188-192]().

Sources: [crates/proto/proto/git.proto:12-192]()

---

# Summary

Zed’s Git integration is architected as layered systems:
- The `git` crate provides core repository abstractions and primitives.
- The `project` crate hosts the `GitStore` entity managing repositories and diffs.
- The `git_ui` crate renders rich interactive Git UIs including staging, branches, commits, and history.
- Protocol buffers enable remote Git state synchronization for collaboration.
- Filesystem abstractions support both local and fake Git repos for testing.

For further details, explore the child pages listed at the top of this document.

Sources:
[crates/git_ui/src/git_ui.rs:39-61](),
[crates/project/src/git_store.rs:103-122](),
[crates/git/src/repository.rs:100-114](),
[crates/fs/src/fake_git_repo.rs:35-84](),
[crates/proto/proto/git.proto:7-149](),
[crates/git_ui/src/git_panel.rs:127-172]()

---

