<!-- source: DeepWiki mcp.deepwiki.com · repo coleam00/Archon · page 5 Isolation System · fetched 2026-11-19 -->

# Isolation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/isolation.test.ts](packages/cli/src/commands/isolation.test.ts)
- [packages/cli/src/commands/isolation.ts](packages/cli/src/commands/isolation.ts)
- [packages/core/src/db/isolation-environments.live-run.integration.test.ts](packages/core/src/db/isolation-environments.live-run.integration.test.ts)
- [packages/core/src/db/isolation-environments.live-run.postgres.integration.test.ts](packages/core/src/db/isolation-environments.live-run.postgres.integration.test.ts)
- [packages/core/src/db/isolation-environments.test.ts](packages/core/src/db/isolation-environments.test.ts)
- [packages/core/src/db/isolation-environments.ts](packages/core/src/db/isolation-environments.ts)
- [packages/core/src/operations/isolation-operations.test.ts](packages/core/src/operations/isolation-operations.test.ts)
- [packages/core/src/operations/isolation-operations.ts](packages/core/src/operations/isolation-operations.ts)
- [packages/core/src/services/cleanup-service.test.ts](packages/core/src/services/cleanup-service.test.ts)
- [packages/core/src/services/cleanup-service.ts](packages/core/src/services/cleanup-service.ts)
- [packages/docs-web/src/content/docs/contributing/cli-internals.md](packages/docs-web/src/content/docs/contributing/cli-internals.md)
- [packages/isolation/src/index.ts](packages/isolation/src/index.ts)
- [packages/isolation/src/providers/worktree.ts](packages/isolation/src/providers/worktree.ts)
- [packages/isolation/src/resolver.test.ts](packages/isolation/src/resolver.test.ts)
- [packages/isolation/src/resolver.ts](packages/isolation/src/resolver.ts)
- [packages/isolation/src/types.ts](packages/isolation/src/types.ts)

</details>



The **Isolation System** is a core architectural component of Archon that ensures every workflow run operates in a clean, dedicated, and safe environment. By supporting multiple backends—including Git worktree copies, in-place folders, and containerized environments—Archon provides safe filesystem and runtime isolation that allows multiple agents or workflows to run concurrently on the same codebase without interfering with each other's files, build artifacts, or git state [packages/isolation/src/types.ts:1-7]().

For details on specific subsystems, see the child pages:
- [IsolationResolver and WorktreeProvider](#5.1) — Document the resolution cascade (existing env, folder short-circuit, workflow reuse, issue/PR adoption, new creation), WorktreeProvider.create pipeline, ownership guards, destroy and healthCheck.
- [Git Utilities (@archon/git)](#5.2) — Document syncWorkspace, getCanonicalRepoPath, worktree base layouts, findWorktreeByBranch, clone/sync with credential helpers, ref-lock retries, checkout observation, and branded types.
- [Worktree Lifecycle and Cleanup](#5.3) — Full lifecycle: creation, worktree-setup hooks, adoption, stale/orphan detection, CleanupService, isolation-operations, and the `archon isolation` CLI commands.
- [Container Isolation Backend](#5.4) — Document the container backend: backend routing for folder/repo projects, overlay scripts, runner.Dockerfile, docker-exec, and exec context plumbing into provider turns.

Sources: [packages/isolation/src/types.ts:1-7]()

---

## High-Level Overview

Archon treats isolation as a prerequisite for execution. When a workflow is triggered, the system resolves an environment before any code is executed. This process involves identifying the target codebase, determining if an existing environment can be reused, selecting the appropriate backend (e.g., worktree vs. folder vs. container), or creating a new isolated instance via `WorktreeProvider` or container runtimes [packages/isolation/src/resolver.ts:193-204](), [packages/isolation/src/types.ts:24-28]().

### System Architecture

The following diagram illustrates how the Isolation System bridges the gap between high-level workflow requests and low-level code entities.

**Diagram: "Isolation System Entity Mapping"**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        WorkflowRun["WorkflowRun"] --> IsolationRequest["IsolationRequest"]
        IssuePrTask["Issue_PR_Task"] --> IsolationRequest["IsolationRequest"]
    end

    subgraph "CodeEntitySpace"
        IsolationResolver["IsolationResolver"]
        WorktreeProvider["WorktreeProvider"]
        IIsolationStore["IIsolationStore"]
        classifyIsolationError["classifyIsolationError"]
    end

    subgraph "GitUtilitySpace"
        syncWorkspace["syncWorkspace"]
        listWorktrees["listWorktrees"]
        getCanonicalRepoPath["getCanonicalRepoPath"]
        execFileAsync["execFileAsync"]
        toRepoPath["toRepoPath"]
        toBranchName["toBranchName"]
        toWorktreePath["toWorktreePath"]
    end

    IsolationRequest --> IsolationResolver
    IsolationResolver -->|Consults| IIsolationStore
    IsolationResolver -->|DelegatesCreation| WorktreeProvider
    WorktreeProvider -->|PreparesSource| syncWorkspace
    WorktreeProvider -->|ExecutesGitAdd| execFileAsync
    IsolationResolver -->|HandlesGitFailures| classifyIsolationError
    listWorktrees -.->|Discovers| WorktreeProvider
    getCanonicalRepoPath -.->|Verifies| IsolationResolver
    toRepoPath -.->|Branded Type| IsolationResolver
    toBranchName -.->|Branded Type| IsolationResolver
    toWorktreePath -.->|Branded Type| IsolationResolver
```
Sources: [packages/isolation/src/types.ts:33-130](), [packages/isolation/src/resolver.ts:73-111](), [packages/git/src/types.ts:1-20](), [packages/git/src/index.ts:1-50]()

---

## Key Components

### IsolationResolver
The `IsolationResolver` determines which isolation environment to use via a structured resolution cascade (existing environment, folder short-circuit, workflow reuse, issue/PR adoption, or new creation) [packages/isolation/src/resolver.ts:193-204](). It returns rich discriminated union results that guide subsequent execution [packages/isolation/src/types.ts:124-130]().
For details, see [IsolationResolver and WorktreeProvider](#5.1).

### WorktreeProvider
The `WorktreeProvider` implements the `IIsolationProvider` interface using Git worktrees [packages/isolation/src/providers/worktree.ts:38-44](). It manages worktree creation pipelines, branch naming strategies, ownership guards, health checks, and destruction.
For details, see [IsolationResolver and WorktreeProvider](#5.1).

### Git Utilities (`@archon/git`)
The `@archon/git` package provides repository synchronization, canonical path resolution, worktree base layouts, credential helpers, and ref-lock retry mechanisms [packages/git/src/index.ts:1-50](). It also defines branded types like `RepoPath`, `BranchName`, and `WorktreePath` for type-level safety [packages/git/src/types.ts:1-20]().
For details, see [Git Utilities (@archon/git)](#5.2).

### Worktree Lifecycle and Cleanup
Manages full environment lifecycles, creation worktree-setup hooks, adoption, stale/orphan detection, CleanupService sweeps, and management via the `archon isolation` CLI commands [packages/cli/src/commands/isolation.ts:48-81](), [packages/core/src/services/cleanup-service.ts:166-179]().
For details, see [Worktree Lifecycle and Cleanup](#5.3).

### Container Isolation Backend
Routes projects between folder and container backends, manages overlay scripts and runner definitions (`runner.Dockerfile`), executes docker commands via `dockerCli`, and plumbs execution contexts into provider turns [packages/isolation/src/index.ts:59-68]().
For details, see [Container Isolation Backend](#5.4).

Sources: [packages/isolation/src/resolver.ts:193-204](), [packages/isolation/src/providers/worktree.ts:38-44](), [packages/git/src/index.ts:1-50](), [packages/git/src/types.ts:1-20](), [packages/cli/src/commands/isolation.ts:48-81](), [packages/core/src/services/cleanup-service.ts:166-179](), [packages/isolation/src/index.ts:59-68]()

---

## Workflow-to-Code Mapping

The following table describes how different workflow types map to specific isolation behaviors and code entities.

| Workflow Type | Branch Naming Convention | Adoption Logic | Code Reference |
| :--- | :--- | :--- | :--- |
| **Issue** | `archon/issue-{identifier}` | Reuses active worktree for same issue ID | [packages/isolation/src/types.ts:85-88]() |
| **PR** | `{prBranch}` or `pr-{identifier}-review` | Adopts same-repo PR branches or creates review branch | [packages/isolation/src/types.ts:90-99](), [packages/isolation/src/providers/worktree.ts:187-190]() |
| **Review** | `archon/review-{identifier}` | Specifically for review workflows | [packages/isolation/src/types.ts:101-104]() |
| **Thread** | `archon/thread-{identifier}` | Unique per conversation thread identifier | [packages/isolation/src/types.ts:106-110]() |
| **Task** | slugified task or existing branch | Creates new branch or uses existing one based on `TaskBranchSelection` | [packages/isolation/src/types.ts:112-122]() |

Sources: [packages/isolation/src/types.ts:85-122](), [packages/isolation/src/providers/worktree.ts:187-190]()

---

## Error Handling and Safety

Archon implements several safety checks to prevent data loss and infrastructure failure:
*   **Uncommitted Changes:** The system refuses to destroy or overwrite a worktree if it detects uncommitted changes [packages/git/src/branch.ts:180-195]().
*   **Base Branch Validation:** When reusing an environment, verification ensures the worktree's branch remains valid relative to target base branches [packages/isolation/src/resolver.ts:193-204]().
*   **Fail-Fast Config:** Malformed settings throw immediately during environment creation, such as strict path validations [packages/isolation/src/providers/worktree.ts:51-56]().
*   **Ownership Verification:** Worktrees are verified against expected repository roots to prevent cross-clone contamination [packages/isolation/src/resolver.ts:19-22]().
*   **Classified Errors:** Known isolation errors are classified and presented to the user with actionable messages, preventing crashes for common infrastructure issues [packages/isolation/src/errors.ts:75-83]().

**Diagram: "Creation Pipeline"**
```mermaid
sequenceDiagram
    participant R as "IsolationResolver"
    participant P as "WorktreeProvider"
    participant G as "@archon/git"
    participant FS as "Filesystem"

    R->>P: "create(request)"
    P->>G: "syncWorkspace(canonicalPath)"
    G-->>P: "Synced"
    P->>G: "exec(git worktree add)"
    G->>FS: "CreateDirectoryAndGitFile"
    P->>FS: "copyWorktreeFiles"
    P-->>R: "WorktreeEnvironment"
```
Sources: [packages/isolation/src/resolver.ts:193-204](), [packages/git/src/branch.ts:180-195](), [packages/isolation/src/providers/worktree.ts:51-56](), [packages/isolation/src/errors.ts:75-83]()

---

## Child Pages

- [IsolationResolver and WorktreeProvider](#5.1) — Document the resolution cascade (existing env, folder short-circuit, workflow reuse, issue/PR adoption, new creation), WorktreeProvider.create pipeline, ownership guards, destroy and healthCheck.
- [Git Utilities (@archon/git)](#5.2) — Document syncWorkspace, getCanonicalRepoPath, worktree base layouts, findWorktreeByBranch, clone/sync with credential helpers, ref-lock retries, checkout observation, and branded types.
- [Worktree Lifecycle and Cleanup](#5.3) — Full lifecycle: creation, worktree-setup hooks, adoption, stale/orphan detection, CleanupService, isolation-operations, and the `archon isolation` CLI commands.
- [Container Isolation Backend](#5.4) — Document the container backend: backend routing for folder/repo projects, overlay scripts, runner.Dockerfile, docker-exec, and exec context plumbing into provider turns.

---

