<!-- source: DeepWiki mcp.deepwiki.com · repo Kilo-Org/kilocode · page 8 Project and Workspace Management · fetched 2026-11-13 -->

# Project and Workspace Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/fs-util.ts](packages/core/src/fs-util.ts)
- [packages/core/src/git.ts](packages/core/src/git.ts)
- [packages/core/src/instruction-context.ts](packages/core/src/instruction-context.ts)
- [packages/core/src/models-dev.ts](packages/core/src/models-dev.ts)
- [packages/core/src/project.ts](packages/core/src/project.ts)
- [packages/core/src/project/copy-strategies.ts](packages/core/src/project/copy-strategies.ts)
- [packages/core/src/project/copy.ts](packages/core/src/project/copy.ts)
- [packages/core/test/filesystem/filesystem.test.ts](packages/core/test/filesystem/filesystem.test.ts)
- [packages/core/test/git.test.ts](packages/core/test/git.test.ts)
- [packages/core/test/kilocode/models-dev-logger.test.ts](packages/core/test/kilocode/models-dev-logger.test.ts)
- [packages/core/test/models.test.ts](packages/core/test/models.test.ts)
- [packages/core/test/project-copy.test.ts](packages/core/test/project-copy.test.ts)
- [packages/core/test/project.test.ts](packages/core/test/project.test.ts)
- [packages/opencode/src/project/project.ts](packages/opencode/src/project/project.ts)
- [packages/opencode/src/server/routes/instance/httpapi/groups/project-copy.ts](packages/opencode/src/server/routes/instance/httpapi/groups/project-copy.ts)
- [packages/opencode/src/server/routes/instance/httpapi/handlers/project-copy.ts](packages/opencode/src/server/routes/instance/httpapi/handlers/project-copy.ts)
- [packages/opencode/src/worktree/index.ts](packages/opencode/src/worktree/index.ts)
- [packages/opencode/test/effect/instance-state.test.ts](packages/opencode/test/effect/instance-state.test.ts)
- [packages/opencode/test/fixture/fixture.test.ts](packages/opencode/test/fixture/fixture.test.ts)
- [packages/opencode/test/fixture/fixture.ts](packages/opencode/test/fixture/fixture.ts)
- [packages/opencode/test/preload.ts](packages/opencode/test/preload.ts)
- [packages/opencode/test/project/migrate-global.test.ts](packages/opencode/test/project/migrate-global.test.ts)
- [packages/opencode/test/project/project.test.ts](packages/opencode/test/project/project.test.ts)
- [packages/opencode/test/project/worktree-remove.test.ts](packages/opencode/test/project/worktree-remove.test.ts)
- [packages/opencode/test/project/worktree.test.ts](packages/opencode/test/project/worktree.test.ts)
- [packages/opencode/test/server/httpapi-mcp.test.ts](packages/opencode/test/server/httpapi-mcp.test.ts)
- [packages/opencode/test/server/httpapi-provider.test.ts](packages/opencode/test/server/httpapi-provider.test.ts)
- [packages/opencode/test/server/project-copy.test.ts](packages/opencode/test/server/project-copy.test.ts)
- [packages/tui/src/context/project.tsx](packages/tui/src/context/project.tsx)

</details>



This page summarizes how project identity, instance context, git worktrees, snapshots, and workspace coordination fit together. It stays at the architectural level; implementation details are covered in the child pages.

---

## Overview

The backend resolves a working directory into project metadata and uses that context to scope project-related operations. The `Project` service exposes directory resolution, project lookup and updates, and sandbox-directory management; `Worktree` exposes worktree creation, listing, removal, and reset operations. [packages/opencode/src/project/project.ts:84-103](), [packages/opencode/src/worktree/index.ts:121-130]()

Snapshots and the control-plane workspace abstraction are related parts of the broader management model. Their detailed behavior is intentionally deferred to the child pages. For details, see [File System Snapshots](#8.3) and [Workspaces and Control Plane](#8.4).

**Project and worktree concepts mapped to code entities**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Directory["Project directory"]
        ParallelWork["Isolated parallel work"]
        ProjectData["Project metadata"]
    end

    subgraph "Code Entity Space"
        FromDirectory["Project.fromDirectory"]
        ProjectInfo["Project.Info"]
        ProjectService["Project.Service"]
        WorktreeCreate["Worktree.Service.create"]
        WorktreeInfo["Worktree.Info"]
        InstanceContext["InstanceState.context"]
    end

    Directory --> FromDirectory
    FromDirectory --> ProjectInfo
    ProjectInfo --> ProjectService
    ParallelWork --> WorktreeCreate
    WorktreeCreate --> WorktreeInfo
    WorktreeCreate --> InstanceContext
```

Sources: [packages/opencode/src/project/project.ts:27-32](), [packages/opencode/src/project/project.ts:84-103](), [packages/opencode/src/worktree/index.ts:25-30](), [packages/opencode/src/worktree/index.ts:121-130](), [packages/opencode/src/worktree/index.ts:180-186]()

---

## Project Detection and Metadata

`Project.Service` provides `fromDirectory`, `discover`, `list`, `get`, `update`, and `initGit` operations. The project metadata schema includes an ID, worktree path, optional VCS and name, icon and command metadata, timestamps, and sandbox directories. [packages/opencode/src/project/project.ts:27-58](), [packages/opencode/src/project/project.ts:84-100]()

The supplied tests show that project resolution distinguishes non-git directories from git repositories, uses a global ID in some cases, and derives stable IDs from a normalized origin remote when available or from the root commit otherwise. They also cover migration of matching legacy sessions from the global project. For details, see [Project Detection and Metadata](#8.1). [packages/core/test/project.test.ts:41-109](), [packages/opencode/test/project/project.test.ts:109-174](), [packages/opencode/test/project/migrate-global.test.ts:61-119]()

**Directory resolution mapped to project identity**

```mermaid
flowchart TD
    Directory["Input directory"]
    Resolve["ProjectV2.Service.resolve"]
    GitRepo{"Git repository?"}
    Identity["Project ID"]
    Metadata["Project.Info"]
    Persist["Project service and database"]
    Legacy["Matching legacy sessions"]

    Directory --> Resolve
    Resolve --> GitRepo
    GitRepo -->|"No"| Identity
    GitRepo -->|"Yes"| Identity
    Identity --> Metadata
    Metadata --> Persist
    Metadata -.-> Legacy
```

Sources: [packages/core/test/project.test.ts:41-109](), [packages/opencode/src/project/project.ts:27-58](), [packages/opencode/src/project/project.ts:84-100](), [packages/opencode/test/project/migrate-global.test.ts:61-119]()

---

## Instance Context and Scoping

Instance state is associated with a directory: tests verify that state is cached for repeated access to the same directory, isolated across directories, and invalidated on reload. The project and worktree services also depend on instance-related context or storage, connecting directory scope to project operations. For details on project context and routing, see [Project Detection and Metadata](#8.1) and [Workspaces and Control Plane](#8.4). [packages/opencode/test/effect/instance-state.test.ts:27-79](), [packages/opencode/src/project/project.ts:10-14](), [packages/opencode/src/worktree/index.ts:4-5]()

Sources: [packages/opencode/test/effect/instance-state.test.ts:27-79](), [packages/opencode/src/project/project.ts:10-14](), [packages/opencode/src/worktree/index.ts:4-5]()

---

## Git Worktrees and Sandboxes

The `Worktree` service defines a worktree as a name, optional branch, and directory, and exposes create, list, remove, and reset operations. Its implementation uses git operations; worktree metadata generation can form branches under the `opencode/` prefix, and can omit the branch for detached worktree information. For the lifecycle, primary-worktree behavior, pooling, events, and `kilo-sandbox` integration, see [Git Worktrees and Sandboxes](#8.2). [packages/opencode/src/worktree/index.ts:25-48](), [packages/opencode/src/worktree/index.ts:121-130](), [packages/opencode/src/worktree/index.ts:156-174](), [packages/opencode/src/worktree/index.ts:176-187]()

**Worktree operations mapped to code entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Create["Create isolated worktree"]
        Inspect["Inspect worktrees"]
        Remove["Remove worktree"]
        Reset["Reset worktree"]
    end

    subgraph "Code Entity Space"
        CreateMethod["Worktree.Service.create"]
        ListMethod["Worktree.Service.list"]
        RemoveMethod["Worktree.Service.remove"]
        ResetMethod["Worktree.Service.reset"]
        GitService["Git.Service"]
        WorktreeEvent["WorktreeEvent"]
    end

    Create --> CreateMethod
    Inspect --> ListMethod
    Remove --> RemoveMethod
    Reset --> ResetMethod
    CreateMethod --> GitService
    ListMethod --> GitService
    RemoveMethod --> GitService
    ResetMethod --> GitService
    CreateMethod -.-> WorktreeEvent
```

Sources: [packages/opencode/src/worktree/index.ts:21-23](), [packages/opencode/src/worktree/index.ts:121-130](), [packages/opencode/src/worktree/index.ts:146-174]()

---

## File System Snapshots for Change Tracking

File-system snapshots are part of the project and workspace management area, alongside git worktrees and project identity. Their tracking, patching, diffing, materialization, and relationship to session revert and checkpoints are covered in [File System Snapshots](#8.3).

Sources: [packages/opencode/src/project/project.ts:84-100]()

---

## Workspaces and the Control Plane

The project service imports the control-plane `WorkspaceTable`, establishing a connection between project management and workspace persistence. Workspace routing, proxying between instances, and multi-workspace synchronization are covered in [Workspaces and Control Plane](#8.4). [packages/opencode/src/project/project.ts:3-8]()

Sources: [packages/opencode/src/project/project.ts:3-8]()

---

## Summary Table of Key Components

| Concept | Responsibility at this level | Code entity |
|---|---|---|
| Project metadata | Resolve and manage project information | `Project.Info`, `Project.Service` |
| Instance context | Scope state by directory | `InstanceState.context` |
| Git worktrees | Create and manage worktree directories | `Worktree.Service` |
| Snapshots | Track file changes for session workflows | See [File System Snapshots](#8.3) |
| Control-plane workspaces | Coordinate workspace-level behavior | `WorkspaceTable`; see [Workspaces and Control Plane](#8.4) |

Sources: [packages/opencode/src/project/project.ts:27-32](), [packages/opencode/src/project/project.ts:84-103](), [packages/opencode/src/worktree/index.ts:25-30](), [packages/opencode/src/worktree/index.ts:121-130](), [packages/opencode/test/effect/instance-state.test.ts:27-79]()

---

## Related Child Pages

- [Project Detection and Metadata](#8.1) — Directory resolution, project IDs, metadata, bootstrap, VCS detection, instance scoping, and global migration.
- [Git Worktrees and Sandboxes](#8.2) — Worktree lifecycle, primary-worktree handling, pooling, branch naming, events, and isolated execution.
- [File System Snapshots](#8.3) — Git-based tracking, patches, diffs, reverts, and snapshot lifecycle.
- [Workspaces and Control Plane](#8.4) — Workspace abstraction, routing, instance proxying, and multi-workspace synchronization.

Sources: [packages/opencode/src/project/project.ts:84-100](), [packages/opencode/src/worktree/index.ts:121-130]()

---

# End of Section 8

---

