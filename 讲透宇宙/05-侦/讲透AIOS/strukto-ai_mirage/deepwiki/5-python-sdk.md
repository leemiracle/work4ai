<!-- source: DeepWiki mcp.deepwiki.com · repo strukto-ai/mirage · page 5 Python SDK · fetched 2026-11-16 -->

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/typescript/agents/dsh.mdx](docs/typescript/agents/dsh.mdx)
- [examples/typescript/package.json](examples/typescript/package.json)
- [integ/package.json](integ/package.json)
- [integ/runtime/cli.sh](integ/runtime/cli.sh)
- [integ/runtime/local.json](integ/runtime/local.json)
- [integ/runtime/monty.json](integ/runtime/monty.json)
- [integ/runtime/pyodide.json](integ/runtime/pyodide.json)
- [integ/runtime/quickjs.json](integ/runtime/quickjs.json)
- [integ/runtime/run.py](integ/runtime/run.py)
- [integ/runtime/run.ts](integ/runtime/run.ts)
- [integ/runtime/wasi.json](integ/runtime/wasi.json)
- [python/mirage/__init__.py](python/mirage/__init__.py)
- [python/pyproject.toml](python/pyproject.toml)
- [python/uv.lock](python/uv.lock)
- [typescript/package.json](typescript/package.json)
- [typescript/packages/agents/package.json](typescript/packages/agents/package.json)
- [typescript/packages/browser/package.json](typescript/packages/browser/package.json)
- [typescript/packages/cli/package.json](typescript/packages/cli/package.json)
- [typescript/packages/core/package.json](typescript/packages/core/package.json)
- [typescript/packages/core/src/index.ts](typescript/packages/core/src/index.ts)
- [typescript/packages/core/src/runtime/python/pyodide/execution.test.ts](typescript/packages/core/src/runtime/python/pyodide/execution.test.ts)
- [typescript/packages/core/src/runtime/python/pyodide/py/execution.py](typescript/packages/core/src/runtime/python/pyodide/py/execution.py)
- [typescript/packages/dsh/cordis.patch.yml](typescript/packages/dsh/cordis.patch.yml)
- [typescript/packages/dsh/package.json](typescript/packages/dsh/package.json)
- [typescript/packages/dsh/src/fs.test.ts](typescript/packages/dsh/src/fs.test.ts)
- [typescript/packages/dsh/src/fs.ts](typescript/packages/dsh/src/fs.ts)
- [typescript/packages/dsh/src/index.ts](typescript/packages/dsh/src/index.ts)
- [typescript/packages/dsh/src/integration.test.ts](typescript/packages/dsh/src/integration.test.ts)
- [typescript/packages/dsh/src/service.ts](typescript/packages/dsh/src/service.ts)
- [typescript/packages/dsh/src/spill-store.test.ts](typescript/packages/dsh/src/spill-store.test.ts)
- [typescript/packages/dsh/src/spill-store.ts](typescript/packages/dsh/src/spill-store.ts)
- [typescript/packages/dsh/tsup.config.ts](typescript/packages/dsh/tsup.config.ts)
- [typescript/packages/node/package.json](typescript/packages/node/package.json)
- [typescript/packages/node/src/workspace/pyodide_streams.test.ts](typescript/packages/node/src/workspace/pyodide_streams.test.ts)
- [typescript/packages/opencode/package.json](typescript/packages/opencode/package.json)
- [typescript/packages/server/package.json](typescript/packages/server/package.json)
- [typescript/pnpm-lock.yaml](typescript/pnpm-lock.yaml)

</details>



The Mirage Python SDK is a high-performance, asynchronous virtual filesystem (VFS) and agent sandbox framework. It provides the core implementation of the Mirage kernel, including the workspace management logic, shell execution pipeline, and the primary set of resource backends.

The Python implementation serves as the reference for the Mirage architecture, focusing on integration with the Python AI ecosystem (OpenAI, LangChain, Pydantic AI) and providing a robust CLI and daemon for remote workspace management.

### System Overview: Python SDK Architecture

The Python SDK bridges the gap between high-level Agent intents (Natural Language Space) and concrete infrastructure operations (Code Entity Space).

**Mirage Python Layering**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        [Agent_Intent] --> [Shell_Command]
    end

    subgraph "Python_SDK_Code_Entity_Space"
        [Shell_Command] --> "mirage.workspace.workspace.execute:execute_line()"
        "mirage.workspace.workspace.execute:execute_line()" --> "mirage.workspace.Workspace"
        
        subgraph "Dispatch_Layer"
            "mirage.workspace.Workspace" --> "mirage.workspace.dispatcher:Dispatcher"
            "mirage.workspace.dispatcher:Dispatcher" --> "mirage.ops:Ops"
        end

        subgraph "Resource_Layer"
            "mirage.ops:Ops" --> "mirage.resource.BaseResource"
            "mirage.resource.BaseResource" --> "S3Resource"
            "mirage.resource.BaseResource" --> "DiskResource"
            "mirage.resource.BaseResource" --> "GitHubResource"
        end
    end

    "mirage.workspace.Workspace" -.-> "mirage.cache.file.mixin:FileCacheMixin"
    "mirage.ops:Ops" -.-> "mirage.types:PathSpec"
```
Sources: [python/mirage/workspace/workspace/workspace.py:84-115](), [python/mirage/workspace/workspace/execute.py:67-67](), [python/mirage/workspace/dispatcher.py:1-20](), [python/mirage/ops.py:1-40]()

### Package Structure & Configuration
The SDK is organized as a single `mirage-ai` package with extensive optional dependency "extras" defined in `pyproject.toml` [python/pyproject.toml:79-204](). These extras allow the SDK to remain lightweight for basic VFS tasks while supporting heavy integrations like OpenAI Agents, FUSE mounting, or specific database backends.

Key components include:
*   **`mirage.types`**: Defines the fundamental data structures such as `PathSpec` for addressing, `FileStat` for metadata, and policies like `ConsistencyPolicy` and `MountMode` [typescript/packages/core/src/index.ts:91-104]().
*   **`mirage.config`**: Centralized configuration management for environment variables and global settings [python/mirage/config.py:1-50]().
*   **Dependency Management**: Uses `uv` for fast, reproducible installs, with explicit conflict rules to prevent incompatible agent extras (e.g., `camel` vs `openai`) from being installed together [python/uv.lock:1-32]().

For details on installation, dependency extras (openai, camel, redis, fuse), and core types, see [Python Package Structure & Configuration](#5.1).

### Ops & Accessor Layer
The "Ops" layer is the heart of the Python SDK's execution engine. It handles the translation of generic filesystem operations into resource-specific calls.

*   **Ops Dispatch**: The `Dispatcher` routes requests based on the `MountRegistry` [python/mirage/workspace/workspace/workspace.py:116-117]().
*   **Accessors**: Resource-specific implementations of filesystem logic. Every resource implementation defines how to interact with its specific backend (e.g., `aioboto3` for S3 or `asyncpg` for Postgres) [python/pyproject.toml:88-111]().
*   **Permissions & Policies**: The workspace applies `WorkspacePermissions` and `Policy` rules at the registry level to guard operations [python/mirage/workspace/workspace/workspace.py:122-137]().

For details on the dispatch mechanism and the Accessor pattern, see [Python Ops & Accessor Layer](#5.2).

### CLI & Daemon
The Python SDK includes a comprehensive Command Line Interface (CLI) built with `Typer` and a FastAPI-based daemon for remote workspace access.

**CLI to Daemon Communication**

```mermaid
sequenceDiagram
    participant CLI as "mirage CLI (Typer)"
    participant Srv as "mirage daemon (FastAPI)"
    participant WS as "mirage.workspace.Workspace"

    CLI->>Srv: POST /execute
    Note over Srv: mirage.cli.main:main
    Srv->>WS: execute_line()
    WS-->>Srv: IOResult
    Srv-->>CLI: JSON Response
```
Sources: [python/pyproject.toml:62-63](), [python/mirage/workspace/workspace/execute.py:67-67](), [python/mirage/io/types.py:1-20]()

*   **CLI**: The entry point is `mirage` (mapped to `mirage.cli.main:main`) [python/pyproject.toml:62-63](). It provides sub-commands for managing workspaces, sessions, and jobs.
*   **Daemon**: A long-running process that can host workspaces via a REST API, supporting various authentication modes and lifecycle management [python/mirage/workspace/workspace/lifecycle.py:69-72]().

For details on CLI usage and daemon lifecycle, see [Python CLI & Daemon](#5.3).

### Relation to TypeScript SDK
While both SDKs share the same architectural blueprint and `PathSpec` semantics, the Python SDK is the primary environment for agent logic and heavy data processing. 

| Feature | Python SDK | TypeScript SDK |
| :--- | :--- | :--- |
| **Core Role** | Reference Kernel & Agent Sandbox | Browser & Edge Runtime |
| **Primary Use** | Server-side agents, Data Science | Web UIs, VS Code Extensions |
| **FUSE Support** | Native via `mfusepy` [python/pyproject.toml:107-107]() | Native via `@zkochan/fuse-native` [typescript/packages/node/package.json:98-98]() |
| **Integration** | OpenAI, LangChain, Pydantic AI [python/pyproject.toml:145-151]() | Vercel AI SDK, Mastra [typescript/packages/agents/package.json:60-63]() |

The Python SDK is located in the `python/` directory of the monorepo. Developers should use `uv` for dependency management [python/uv.lock:1-20]() and run tests via `pytest` [python/pyproject.toml:276-281]().

Sources: [python/pyproject.toml:1-250](), [python/mirage/__init__.py:1-1](), [typescript/package.json:1-87](), [typescript/packages/core/package.json:1-130](), [typescript/packages/node/package.json:1-151](), [typescript/packages/agents/package.json:1-143]()

---

