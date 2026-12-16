<!-- source: DeepWiki mcp.deepwiki.com · repo strukto-ai/mirage · extra page Built-in Git CLI · fetched 2026-11-16 -->

# Built-in Git CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python/cli/git.mdx](docs/python/cli/git.mdx)
- [docs/typescript/cli/git.mdx](docs/typescript/cli/git.mdx)
- [integ/cli/git.json](integ/cli/git.json)
- [python/mirage/commands/cli/builtin/git/checkout.py](python/mirage/commands/cli/builtin/git/checkout.py)
- [python/mirage/commands/cli/builtin/git/errors.py](python/mirage/commands/cli/builtin/git/errors.py)
- [python/mirage/commands/cli/builtin/git/io.py](python/mirage/commands/cli/builtin/git/io.py)
- [python/mirage/commands/cli/builtin/git/mv.py](python/mirage/commands/cli/builtin/git/mv.py)
- [python/mirage/commands/cli/builtin/git/restore.py](python/mirage/commands/cli/builtin/git/restore.py)
- [python/mirage/commands/cli/builtin/git/revparse.py](python/mirage/commands/cli/builtin/git/revparse.py)
- [python/mirage/commands/cli/builtin/git/rm.py](python/mirage/commands/cli/builtin/git/rm.py)
- [python/mirage/commands/cli/builtin/git/switch.py](python/mirage/commands/cli/builtin/git/switch.py)
- [python/tests/commands/cli/builtin/git/test_checkout.py](python/tests/commands/cli/builtin/git/test_checkout.py)
- [python/tests/commands/cli/builtin/git/test_mv.py](python/tests/commands/cli/builtin/git/test_mv.py)
- [python/tests/commands/cli/builtin/git/test_restore.py](python/tests/commands/cli/builtin/git/test_restore.py)
- [python/tests/commands/cli/builtin/git/test_revparse.py](python/tests/commands/cli/builtin/git/test_revparse.py)
- [python/tests/commands/cli/builtin/git/test_switch.py](python/tests/commands/cli/builtin/git/test_switch.py)
- [typescript/packages/core/src/commands/cli/builtin/git/checkout.ts](typescript/packages/core/src/commands/cli/builtin/git/checkout.ts)
- [typescript/packages/core/src/commands/cli/builtin/git/errors.ts](typescript/packages/core/src/commands/cli/builtin/git/errors.ts)
- [typescript/packages/core/src/commands/cli/builtin/git/io.ts](typescript/packages/core/src/commands/cli/builtin/git/io.ts)
- [typescript/packages/core/src/commands/cli/builtin/git/mutate.test.ts](typescript/packages/core/src/commands/cli/builtin/git/mutate.test.ts)
- [typescript/packages/core/src/commands/cli/builtin/git/mv.ts](typescript/packages/core/src/commands/cli/builtin/git/mv.ts)
- [typescript/packages/core/src/commands/cli/builtin/git/restore.ts](typescript/packages/core/src/commands/cli/builtin/git/restore.ts)
- [typescript/packages/core/src/commands/cli/builtin/git/revparse.ts](typescript/packages/core/src/commands/cli/builtin/git/revparse.ts)
- [typescript/packages/core/src/commands/cli/builtin/git/rm.ts](typescript/packages/core/src/commands/cli/builtin/git/rm.ts)
- [typescript/packages/core/src/commands/cli/builtin/git/switch.ts](typescript/packages/core/src/commands/cli/builtin/git/switch.ts)
- [typescript/packages/core/src/commands/cli/builtin/git/tag.ts](typescript/packages/core/src/commands/cli/builtin/git/tag.ts)

</details>



Mirage features a fully independent, native Git command-line implementation (`GIT`) that operates directly over the Workspace Virtual File System (VFS) [docs/python/cli/git.mdx:7-11](). It requires no external git binary, relies on zero host filesystem states, needs no authentication credentials, and consumes no config files [docs/python/cli/git.mdx:9-11](). Both Python and TypeScript SDKs provide full feature parity, allowing AI agents to inspect, stage, commit, branch, switch, restore, merge-check, and manage git repositories stored on RAM, disk, or cloud object mounts.

---

## 1. Architectural Overview & VFS Execution Pipeline

The built-in git CLI is registered into the workspace command registry and receives execution requests via shell parsing (`git -C <path> <verb> ...`) [docs/python/cli/git.mdx:25-28](). Instead of invoking system processes, Mirage intercepts git commands and routes their data-plane and namespace-plane operations through the workspace dispatcher (`dispatch`) and doors (`CLIDoors`) [python/mirage/commands/cli/builtin/git/restore.py:151-155]().

```mermaid
graph TD
    User["User/Agent Execution"] --> Workspace["Workspace.execute()"]
    Workspace --> Parser["ShellParser AST"]
    Parser --> Dispatcher["CommandRegistry / GIT"]
    Dispatcher --> CLIInv["CLIInvocation & CLIDoors"]
    CLIInv --> Verbs["Git Verbs (restore, checkout, switch, mv, rm, log)"]
    Verbs --> VFS["DispatchFn / Workspace Ops"]
    VFS --> Storage["RAM / Disk / Object Store Backends"]

    sub-code["Code Entity Space"]
    Workspace --> WSClass["Workspace [typescript/packages/core/src/workspace/workspace/workspace.ts]"]
    CLIInv --> InvStruct["CLIInvocation [python/mirage/commands/cli/types.py]"]
    Verbs --> RestoreFn["restore() [python/mirage/commands/cli/builtin/git/restore.py:133-150]"]
    VFS --> DispatchType["DispatchFn [python/mirage/commands/cli/builtin/git/io.py:21-36]"]
    end
```
*Figure 1: Natural Language to Code Entity Space mapping for Git CLI execution.*

Sources: [docs/python/cli/git.mdx:7-28](), [python/mirage/commands/cli/builtin/git/restore.py:133-155](), [typescript/packages/core/src/workspace/workspace/workspace.ts:1-1]().

---

## 2. Core Subsystems & Data Structures

The Mirage Git implementation manages four core git data domains entirely through VFS abstractions:

1. **Object Store**: Loose objects and packfiles are read and written using standard VFS read/write operations. Functions like `sourceTree` [python/mirage/commands/cli/builtin/git/restore.py:98-131]() and `flat_tree` [python/mirage/commands/cli/builtin/git/checkout.py:91-104]() traverse trees and parse objects using internal libraries (such as Dulwich in Python and `isomorphic-git` in TypeScript).
2. **Index (Staging Area)**: Managed via `read_index` and `update_index` / `write_index` [python/mirage/commands/cli/builtin/git/restore.py:33-33](), tracking entries, stages, and conflict records.
3. **References (Refs)**: Refs under `refs/heads/`, `refs/tags/`, and `HEAD` are manipulated safely with locking mechanisms (`blocking_ref`, `set_head`, `write_ref`) [python/mirage/commands/cli/builtin/git/checkout.py:44-46]() to prevent race conditions across parallel agent executions.
4. **Working Tree Materialization**: Maps tree entries back to actual VFS files/directories using `restoreEntry` and `keepGitlink` [python/mirage/commands/cli/builtin/git/io.py:62-152]().

```mermaid
graph TD
    RepoDir["/repo (Mount Boundary)"] --> GitDir[".git/"]
    GitDir --> ObjStore["objects/ (Loose & Packed)"]
    GitDir --> IndexFile["index (Staged Entries & Conflicts)"]
    GitDir --> RefsDir["refs/ (heads, tags, remotes)"]
    GitDir --> HeadFile["HEAD File"]
    
    RepoDir --> WorkingTree["Working Tree Files & Submodules"]
    
    sub-code["Code Entity Space"]
    IndexFile --> ReadIndex["read_index() [python/mirage/commands/cli/builtin/git/index.py]"]
    RefsDir --> WriteRef["write_ref() [python/mirage/commands/cli/builtin/git/refs.py]"]
    WorkingTree --> RestoreEntry["restoreEntry() [python/mirage/commands/cli/builtin/git/io.py:62-118]"]
    end
```
*Figure 2: Git repository structure mapped across VFS operations.*

Sources: [python/mirage/commands/cli/builtin/git/restore.py:33-131](), [python/mirage/commands/cli/builtin/git/io.py:62-152](), [python/mirage/commands/cli/builtin/git/checkout.py:44-46]().

---

## 3. Command Verbs Implementation

Mirage implements a broad subset of upstream Git verbs, adhering strictly to git status codes, error messages, and flag semantics.

| Verb | Scope & Key Behaviors | Cited Implementation |
| :--- | :--- | :--- |
| `add` | Stages paths (`-A`, `-u`, `-f` for ignored paths). | [docs/python/cli/git.mdx:91-93]() |
| `commit` | Records commits with required `-m` and optional `--author`. Defaults to `mirage <mirage@localhost>`. | [docs/python/cli/git.mdx:96](), [docs/python/cli/git.mdx:128-129]() |
| `checkout` / `switch` | Moves `HEAD`, checks for uncommitted dirty file conflicts using `_conflicts`, handles detached `HEAD` state, and supports `-c` branch creation and `--detach`. | [python/mirage/commands/cli/builtin/git/checkout.py:131-154](), [typescript/packages/core/src/commands/cli/builtin/git/checkout.ts:109-121]() |
| `restore` | Restores worktree (`--worktree`), index (`--staged`), or both (`-SW`) from a `--source` tree-ish or commit-ish. | [python/mirage/commands/cli/builtin/git/restore.py:133-150](), [typescript/packages/core/src/commands/cli/builtin/git/restore.ts:123-152]() |
| `rm` / `mv` | Removes or moves files/directories, enforcing mount-boundary safety and refusing uncommitted changes unless forced. | [docs/python/cli/git.mdx:107-109]() |
| `tag` | Lists, creates (lightweight or annotated `-a`/`-m`), and deletes tags atomically. | [docs/python/cli/git.mdx:110-112]() |
| `log` / `show` | Renders commit logs and object diffs supporting `--oneline`, `--reverse`, `-S` (pickaxe), and custom `--pretty`/`--format` placeholders. | [docs/python/cli/git.mdx:54-69]() |
| `rev-parse` | Resolves revisions, trees, and object references. | [python/mirage/commands/cli/builtin/git/revparse.py:1-45]() |

Sources: [docs/python/cli/git.mdx:88-127](), [python/mirage/commands/cli/builtin/git/checkout.py:131-154](), [python/mirage/commands/cli/builtin/git/restore.py:133-150]().

---

## 4. Gitlinks, Unmerged Paths & Mount-Boundary Safety

### Gitlinks (Submodules)
Submodule entries (`160000`) do not store file blobs in the parent repository. Mirage's `keepGitlink` and `dropGitlink` functions ensure that working-tree directories are appropriately structured without attempting to read non-existent local objects [python/mirage/commands/cli/builtin/git/io.py:120-152](), [typescript/packages/core/src/commands/cli/builtin/git/io.ts:122-150]().

### Unmerged Paths & Conflicts
When restoring or switching branches, Mirage detects index conflict stages. If a path remains unmerged, verbs like `restore` include the conflict stages explicitly rather than failing silently, allowing agents to inspect and resolve merge collisions [python/mirage/commands/cli/builtin/git/restore.py:153-162](), [typescript/packages/core/src/commands/cli/builtin/git/restore.ts:157-164]().

### Mount-Boundary Safety
Operations such as `mv` and `rm` enforce strict mount-boundary checks. If a file move or git mutation would cross resource mount boundaries (e.g., moving a file from a RAM mount to a Disk mount or object store directly via internal file pointer moves), Mirage refuses the operation rather than executing a partial or inconsistent state migration [docs/python/cli/git.mdx:121]().

Sources: [python/mirage/commands/cli/builtin/git/io.py:120-152](), [python/mirage/commands/cli/builtin/git/restore.py:153-162](), [docs/python/cli/git.mdx:121]().

---

