<!-- source: DeepWiki mcp.deepwiki.com · repo strukto-ai/mirage · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/icons/SOURCES.md](assets/icons/SOURCES.md)
- [assets/mirage-arch-dark.svg](assets/mirage-arch-dark.svg)
- [assets/mirage-arch-light.svg](assets/mirage-arch-light.svg)
- [docs/home/architecture.mdx](docs/home/architecture.mdx)
- [docs/home/install.mdx](docs/home/install.mdx)
- [docs/images/mirage-arch-dark.svg](docs/images/mirage-arch-dark.svg)
- [docs/images/mirage-arch-light.svg](docs/images/mirage-arch-light.svg)
- [docs/python/agents/openhands.mdx](docs/python/agents/openhands.mdx)
- [docs/python/quickstart.mdx](docs/python/quickstart.mdx)
- [docs/python/resource/new.mdx](docs/python/resource/new.mdx)
- [docs/typescript/quickstart.mdx](docs/typescript/quickstart.mdx)
- [docs/typescript/resource/new.mdx](docs/typescript/resource/new.mdx)
- [examples/python/other/custom_resource.py](examples/python/other/custom_resource.py)
- [examples/typescript/other/custom_resource.ts](examples/typescript/other/custom_resource.ts)
- [integ/truth/custom_resource.json](integ/truth/custom_resource.json)
- [python/README.md](python/README.md)
- [python/mirage/resource/generic.py](python/mirage/resource/generic.py)
- [python/tests/resource/test_generic.py](python/tests/resource/test_generic.py)
- [readme/README.de.md](readme/README.de.md)
- [readme/README.fr.md](readme/README.fr.md)
- [readme/README.vi.md](readme/README.vi.md)
- [readme/README.zh-CN.md](readme/README.zh-CN.md)
- [readme/README.zh-TW.md](readme/README.zh-TW.md)
- [typescript/packages/agents/README.md](typescript/packages/agents/README.md)
- [typescript/packages/browser/README.md](typescript/packages/browser/README.md)
- [typescript/packages/cli/README.md](typescript/packages/cli/README.md)
- [typescript/packages/core/README.md](typescript/packages/core/README.md)
- [typescript/packages/core/src/resource/generic.test.ts](typescript/packages/core/src/resource/generic.test.ts)
- [typescript/packages/core/src/resource/generic.ts](typescript/packages/core/src/resource/generic.ts)
- [typescript/packages/node/README.md](typescript/packages/node/README.md)
- [typescript/packages/server/README.md](typescript/packages/server/README.md)

</details>



Mirage is a **Unified Virtual Filesystem (VFS) for AI Agents** [README.md:35-36](). It delivers broad data context through a single directory tree that mounts diverse services—such as S3, Google Drive, Slack, GitHub, and Redis—side-by-side [README.md:35-36](). This architecture allows AI agents to interact with complex cloud infrastructure and SaaS platforms using familiar Unix-like bash utilities (e.g., `ls`, `grep`, `cp`, `cat`) instead of learning distinct SDKs for every service [README.md:35-36]().

Sources: [README.md:35-43]()

## Key Capabilities

*   **Unified Abstraction**: Every backend speaks the same filesystem semantics, allowing data pipelines to compose across services as naturally as on local disk [README.md:64-65]().
*   **Virtual Command Line Tools (CLIs)**: `git`, `slack`, and `ntn` are answered natively by Mirage via `CLISpec` and `CLIInvocation`, enabling agents to drive services without pre-installed binaries [README.md:81]().
*   **Routed Dynamic Runtimes**: Python, JavaScript, and shell commands are routed to configurable runtimes (`MontyRuntime`, `WasiRuntime`, `LocalRuntime`), decoupling compute from storage [README.md:82]().
*   **Portable Workspaces**: Workspaces serialize into tar archives containing manifests and binary blobs (`Workspace.snapshot` and `Workspace.load`), supporting session cloning and versioning [README.md:66-67](), [python/mirage/resource/generic.py:136-143]().
*   **Agent Framework Integrations**: Native bindings integrate directly into OpenAI Agents, Vercel AI SDK, LangChain, Pydantic AI, CAMEL, Agno, and OpenHands [README.md:68-69](), [python/pyproject.toml:134-168]().
*   **FUSE Integration**: Expose any workspace as a native OS directory on macOS and Linux using `MirageFS` via `mfusepy` or `@zkochan/fuse-native` [python/pyproject.toml:102](), [typescript/packages/node/package.json:69]().

Sources: [README.md:79-87](), [python/mirage/resource/generic.py:120-144]()

## System Architecture

The following diagrams bridge high-level system components to the core classes, methods, and modules implemented in the codebase.

### Logical to Code Entity Mapping
This diagram connects natural language and agent-level concepts to their corresponding Python and TypeScript code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Agent["AI Agent / LLM"]
        Bash["Bash Command String"]
        FileSystem["Virtual File System"]
    end

    subgraph "Code Entity Space"
        WS["Workspace Class (Workspace)"]
        Parser["Shell Parser (tree-sitter-bash)"]
        Disp["OpsRegistry / Dispatcher"]
        Res["BaseResource / GenericResource"]
        
        subgraph "Resource Implementations"
            S3["S3Resource"]
            Slack["SlackResource"]
            RAM["RAMResource"]
            Redis["RedisResource"]
        end
    end

    Agent -->|calls ws.execute| WS
    Bash -->|parsed by| Parser
    Parser -->|dispatched via| WS
    WS -->|routes via| Disp
    Disp -->|invokes accessor| Res
    Res --> S3
    Res --> Slack
    Res --> RAM
    Res --> Redis
```
Sources: [README.md:55-75](), [python/mirage/resource/generic.py:120-135]()

### Data Flow Architecture
This diagram maps abstract architectural tiers directly to execution engines and module boundaries.

```mermaid
graph TD
    subgraph "Layer 1: Interaction & CLI Space"
        Agent["Agent Frameworks (LangChain / OpenAI)"]
        CLI["Typer / CLI Entrypoints"]
    end

    subgraph "Layer 2: Workspace & Shell Space"
        Bash["Mirage Shell (shell/parser.py)"]
        VFS["Workspace VFS (Workspace)"]
        FUSE["MirageFS (FUSE Adapter)"]
    end

    subgraph "Layer 3: Dispatcher & Recall Cache"
        Dispatcher["Ops Dispatcher (ops/registry.py)"]
        Recall["Recall Cache (cache/index.py)"]
    end

    subgraph "Layer 4: Infrastructure Space"
        Remote["Remote Accessors (Accessor/S3/Slack)"]
        Local["Local Accessors (RAM/Disk/Redis)"]
    end

    Agent -->|execute| Bash
    Agent -->|vfs ops| VFS
    CLI -->|commands| VFS
    FUSE -->|system calls| VFS
    Bash -->|interprets| VFS
    VFS -->|resolves path| Dispatcher
    Dispatcher -->|checks cache| Recall
    Recall -->|fetches bytes| Remote
    Recall -->|fetches bytes| Local
```
Sources: [README.md:79-87](), [python/mirage/resource/generic.py:19-25]()

## Monorepo Organization

Mirage is structured as a monorepo containing dual-language SDKs, shared specifications, conformance tests, and integration batteries.

| Directory | Description |
| :--- | :--- |
| `python/` | The `mirage-ai` Python package, containing core logic, accessors, built-in commands, and the Typer-based CLI [python/pyproject.toml:2-63](). |
| `typescript/` | TypeScript monorepo packages including `@struktoai/mirage-core`, `node`, `browser`, `agents`, `cli`, and `server` [typescript/package.json:7-17](). |
| `examples/` | Cross-language usage examples covering individual resources and agent loops [typescript/pnpm-lock.yaml:104-167](). |
| `docs/` | Documentation source files and architecture assets [docs/docs.json:1-55](). |
| `data/` | Sample data fixtures (Parquet, Feather, HDF5, CSV) utilized in testing. |

Sources: [README.md:79-111](), [python/pyproject.toml:1-175](), [typescript/package.json:1-84]()

## Next Steps

For detailed technical guidance on child topics, refer to the following pages:

*   **[Getting Started & Installation](#1.1)**: Step-by-step setup instructions for Python (`uv`/`pip`), TypeScript (`npm`/`pnpm`), and the standalone CLI, including environment configuration and quickstart guides.
*   **[Core Concepts & Mental Model](#1.2)**: Comprehensive explanation of the Eyes/Hands/Arm/Brain metaphor, the VFS abstraction, `PathSpec` specifications, `MountMode`, `ConsistencyPolicy`, and session interaction patterns.

Sources: [README.md:35-111](), [docs/python/resource/new.mdx:1-10]()

---

