<!-- source: DeepWiki mcp.deepwiki.com · repo strukto-ai/mirage · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/permissions.mdx](docs/home/permissions.mdx)
- [integ/crossmount/version/basic.json](integ/crossmount/version/basic.json)
- [integ/runtime/policy.json](integ/runtime/policy.json)
- [integ/unix/version/basic.json](integ/unix/version/basic.json)
- [python/mirage/cache/manager.py](python/mirage/cache/manager.py)
- [python/mirage/commands/config.py](python/mirage/commands/config.py)
- [python/mirage/io/types.py](python/mirage/io/types.py)
- [python/mirage/policy/decisions.py](python/mirage/policy/decisions.py)
- [python/mirage/policy/types.py](python/mirage/policy/types.py)
- [python/mirage/types.py](python/mirage/types.py)
- [python/mirage/workspace/executor/command/run.py](python/mirage/workspace/executor/command/run.py)
- [python/mirage/workspace/executor/statement.py](python/mirage/workspace/executor/statement.py)
- [python/mirage/workspace/mount/mount.py](python/mirage/workspace/mount/mount.py)
- [python/mirage/workspace/node/admission.py](python/mirage/workspace/node/admission.py)
- [python/mirage/workspace/node/explain.py](python/mirage/workspace/node/explain.py)
- [python/mirage/workspace/workspace/execute.py](python/mirage/workspace/workspace/execute.py)
- [python/mirage/workspace/workspace/mounts.py](python/mirage/workspace/workspace/mounts.py)
- [python/mirage/workspace/workspace/workspace.py](python/mirage/workspace/workspace/workspace.py)
- [python/tests/commands/test_config.py](python/tests/commands/test_config.py)
- [python/tests/policy/test_decisions.py](python/tests/policy/test_decisions.py)
- [python/tests/workspace/executor/command/test_run.py](python/tests/workspace/executor/command/test_run.py)
- [python/tests/workspace/executor/test_statement.py](python/tests/workspace/executor/test_statement.py)
- [python/tests/workspace/mount/test_mount.py](python/tests/workspace/mount/test_mount.py)
- [python/tests/workspace/node/test_explain.py](python/tests/workspace/node/test_explain.py)
- [python/tests/workspace/test_execute_options.py](python/tests/workspace/test_execute_options.py)
- [python/tests/workspace/workspace/test_lifecycle.py](python/tests/workspace/workspace/test_lifecycle.py)
- [typescript/packages/core/src/cache/manager.ts](typescript/packages/core/src/cache/manager.ts)
- [typescript/packages/core/src/commands/config.ts](typescript/packages/core/src/commands/config.ts)
- [typescript/packages/core/src/io/types.ts](typescript/packages/core/src/io/types.ts)
- [typescript/packages/core/src/policy/decisions.test.ts](typescript/packages/core/src/policy/decisions.test.ts)
- [typescript/packages/core/src/policy/decisions.ts](typescript/packages/core/src/policy/decisions.ts)
- [typescript/packages/core/src/policy/types.ts](typescript/packages/core/src/policy/types.ts)
- [typescript/packages/core/src/types.ts](typescript/packages/core/src/types.ts)
- [typescript/packages/core/src/workspace/abort.test.ts](typescript/packages/core/src/workspace/abort.test.ts)
- [typescript/packages/core/src/workspace/abort.ts](typescript/packages/core/src/workspace/abort.ts)
- [typescript/packages/core/src/workspace/abort_fallback.test.ts](typescript/packages/core/src/workspace/abort_fallback.test.ts)
- [typescript/packages/core/src/workspace/close_drains_runtimes.test.ts](typescript/packages/core/src/workspace/close_drains_runtimes.test.ts)
- [typescript/packages/core/src/workspace/execute_options.test.ts](typescript/packages/core/src/workspace/execute_options.test.ts)
- [typescript/packages/core/src/workspace/executor/command/run.test.ts](typescript/packages/core/src/workspace/executor/command/run.test.ts)
- [typescript/packages/core/src/workspace/executor/command/run.ts](typescript/packages/core/src/workspace/executor/command/run.ts)
- [typescript/packages/core/src/workspace/executor/statement.test.ts](typescript/packages/core/src/workspace/executor/statement.test.ts)
- [typescript/packages/core/src/workspace/executor/statement.ts](typescript/packages/core/src/workspace/executor/statement.ts)
- [typescript/packages/core/src/workspace/mount/mount.test.ts](typescript/packages/core/src/workspace/mount/mount.test.ts)
- [typescript/packages/core/src/workspace/mount/mount.ts](typescript/packages/core/src/workspace/mount/mount.ts)
- [typescript/packages/core/src/workspace/node/admission.ts](typescript/packages/core/src/workspace/node/admission.ts)
- [typescript/packages/core/src/workspace/node/explain.test.ts](typescript/packages/core/src/workspace/node/explain.test.ts)
- [typescript/packages/core/src/workspace/node/explain.ts](typescript/packages/core/src/workspace/node/explain.ts)
- [typescript/packages/core/src/workspace/workspace.test.ts](typescript/packages/core/src/workspace/workspace.test.ts)
- [typescript/packages/core/src/workspace/workspace/execute.ts](typescript/packages/core/src/workspace/workspace/execute.ts)
- [typescript/packages/core/src/workspace/workspace/lifecycle.test.ts](typescript/packages/core/src/workspace/workspace/lifecycle.test.ts)
- [typescript/packages/core/src/workspace/workspace/mounts.ts](typescript/packages/core/src/workspace/workspace/mounts.ts)
- [typescript/packages/core/src/workspace/workspace/workspace.ts](typescript/packages/core/src/workspace/workspace/workspace.ts)

</details>



Mirage implements a four-layer architecture designed to bridge the gap between high-level AI Agent reasoning and disparate low-level infrastructure. By abstracting diverse services into a unified virtual filesystem (VFS) and a bash-compatible execution environment, Mirage allows agents to interact with cloud storage, databases, and APIs using a single, consistent vocabulary.

### High-Level Architecture Overview

Mirage stacks these layers to provide a seamless interface for both Python and TypeScript environments.

```mermaid
graph TD
    subgraph Layer1 ["1. AI Agent & Application"]
        Agent["Agent / LLM"]
        App["Host Application"]
    end

    subgraph Layer2 ["2. Mirage Bash & VFS"]
        Shell["Mirage Shell"]
        VFS["Workspace"]
        FUSE["MirageFS"]
    end

    subgraph Layer3 ["3. Dispatcher & Cache"]
        Disp["Ops Dispatcher"]
        Cache["Recall Cache"]
    end

    subgraph Layer4 ["4. Infrastructure & Remote"]
        Local["RAMResource / DiskResource"]
        Cloud["S3Resource / GCSResource"]
        SaaS["SlackResource / GitHubResource"]
        DB["PostgresResource / MongoDBResource"]
    end

    Agent --> Shell
    App --> VFS
    Shell --> VFS
    VFS --> Disp
    Disp --> Cache
    Cache --> Local
    Cache --> Cloud
    Cache --> SaaS
    Cache --> DB
    FUSE -.-> VFS
```
Sources: [typescript/packages/core/src/workspace/workspace/workspace.ts:115-133](), [python/mirage/workspace/workspace/workspace.py:103-138]()

---

## 2.1. Workspace & Session Management
The `Workspace` serves as the shared kernel of Mirage, maintaining the `MountRegistry` [typescript/packages/core/src/workspace/mount/registry.ts:1-50](), job tables, session lifecycles, and observer streams [python/mirage/workspace/workspace/workspace.py:103-138](). Sessions manage current working directories, environment variables, and execution history across both Python and TypeScript runtimes.

For details, see [Workspace & Session Management](#2.1).

Sources: [python/mirage/workspace/workspace/workspace.py:103-138](), [typescript/packages/core/src/workspace/workspace/workspace.ts:115-133]()

---

## 2.2. Shell Execution Pipeline
Mirage parses bash inputs using **tree-sitter**, walking the AST to expand variables, globs, heredocs, and redirects while resolving `PathSpecs` [python/mirage/workspace/workspace/execute.py:30-53](). It dispatches commands through a lazy streaming pipeline supporting pipes, control flow, and background jobs [typescript/packages/core/src/workspace/workspace/execute.ts:81-106]().

### Execution Flow: Natural Language to Code Entity

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant WS as "Workspace"
    participant Parser as "ShellParser"
    participant Node as "execute_node"
    participant Disp as "MountEntry"
    participant Res as "BaseResource"

    Agent->>WS: "cat /ram/file.txt"
    WS->>Parser: parse("cat /ram/file.txt")
    Parser-->>WS: AST Node
    WS->>Node: runCommandTree(AST)
    Node->>Disp: dispatch("read", PathSpec)
    Disp->>Res: read(accessor, PathSpec)
    Res-->>WS: IOResult
    WS-->>Agent: ByteStream
```
Sources: [python/mirage/workspace/workspace/execute.py:30-53](), [typescript/packages/core/src/workspace/workspace/execute.ts:81-106]()

For details, see [Shell Execution Pipeline](#2.2).

---

## 2.3. Command Registry & Built-in Commands
Commands are registered handlers operating directly on the VFS through a three-tier resolution order (filetype-specific → resource-specific → general fallback) [python/mirage/workspace/mount/mount.py:137-148](). Mirage includes a rich surface of Unix-like builtins, an independent Git implementation, and a CLI framework for bundled provider tools [typescript/packages/core/src/workspace/mount/mount.ts:114-125]().

For details, see [Command Registry & Built-in Commands](#2.3).

Sources: [python/mirage/workspace/mount/mount.py:137-148](), [typescript/packages/core/src/workspace/mount/mount.ts:114-125]()

---

## 2.4. Caching Layer (Recall)
The **Recall** subsystem provides a two-layer caching architecture comprising the Index Cache (listings and metadata) and the File Cache (object bytes). It supports RAM and Redis backends, TTL-based expiration, and pluggable consistency policies (`ConsistencyPolicy`) [python/mirage/types.ts:53-55]().

For details, see [Caching Layer (Recall)](#2.4).

Sources: [python/mirage/types.ts:53-55]()

---

## 2.5. Snapshot, State & Portability
Mirage serializes workspace state into structured tar archives (manifests and blobs), enabling session and resource state round-trips with secret redaction, drift tracking, and deep-copy semantics [python/mirage/workspace/snapshot/__init__.py:1-50]().

For details, see [Snapshot, State & Portability](#2.5).

Sources: [python/mirage/workspace/snapshot/__init__.py:1-50]()

---

##. 2.6. FUSE Integration
The FUSE integration exposes a virtual `Workspace` as a native OS directory on macOS and Linux via `MirageFS`, allowing standard system tools and coding agents to interact with mounts transparently [python/mirage/fuse/mount.py:31-45]().

For details, see [FUSE Integration](#2.6).

Sources: [python/mirage/fuse/mount.py:31-45]()

---

## 2.7. Observer, Watch & History
Command history and file-change observation are managed via the `Observer` subsystem (supporting RAM, disk, and Redis stores) alongside the `Watch` system, which streams real-time file change events and triggers cache invalidations [python/mirage/observe/observer.ts:1-30]().

For details, see [Observer, Watch & History](#2.7).

Sources: [python/mirage/observe/observer.ts:1-30]()

---

## 2.8. Policy, Permissions & Decisions
The policy engine evaluates commands and VFS operations against profiles, returning `ALLOW`, `ASK`, or `DENY` outcomes. The `Decisions` ledger tracks pending questions, user grants, revocations, and dry-run explanations (`explain()`) [python/mirage/policy/decisions.py:174-180]().

For details, see [Policy, Permissions & Decisions](#2.8).

Sources: [python/mirage/policy/decisions.py:174-180](), [typescript/packages/core/src/policy/decisions.ts:167-180]()

---

## 2.9. Secrets, Config & Provisioning
Secret resolution sources (environment variables, `.env` files, 1Password, AWS) and workspace configuration files (`workspace.yaml`) govern credential provisioning, mount initialization, and secure node injections [python/mirage/secrets/registry.py:1-40]().

For details, see [Secrets, Config & Provisioning](#2.9).

Sources: [python/mirage/secrets/registry.py:1-40]()

---

