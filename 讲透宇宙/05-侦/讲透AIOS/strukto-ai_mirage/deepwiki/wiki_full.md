# Page: Overview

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

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/architecture.mdx](docs/home/architecture.mdx)
- [docs/home/install.mdx](docs/home/install.mdx)
- [docs/python/agents/openhands.mdx](docs/python/agents/openhands.mdx)
- [docs/python/quickstart.mdx](docs/python/quickstart.mdx)
- [docs/python/resource/new.mdx](docs/python/resource/new.mdx)
- [docs/typescript/agents/dsh.mdx](docs/typescript/agents/dsh.mdx)
- [docs/typescript/quickstart.mdx](docs/typescript/quickstart.mdx)
- [docs/typescript/resource/new.mdx](docs/typescript/resource/new.mdx)
- [examples/python/other/custom_resource.py](examples/python/other/custom_resource.py)
- [examples/typescript/other/custom_resource.ts](examples/typescript/other/custom_resource.ts)
- [examples/typescript/package.json](examples/typescript/package.json)
- [integ/package.json](integ/package.json)
- [integ/truth/custom_resource.json](integ/truth/custom_resource.json)
- [python/mirage/resource/generic.py](python/mirage/resource/generic.py)
- [python/pyproject.toml](python/pyproject.toml)
- [python/tests/resource/test_generic.py](python/tests/resource/test_generic.py)
- [python/uv.lock](python/uv.lock)
- [typescript/package.json](typescript/package.json)
- [typescript/packages/agents/package.json](typescript/packages/agents/package.json)
- [typescript/packages/browser/package.json](typescript/packages/browser/package.json)
- [typescript/packages/cli/package.json](typescript/packages/cli/package.json)
- [typescript/packages/core/package.json](typescript/packages/core/package.json)
- [typescript/packages/core/src/resource/generic.test.ts](typescript/packages/core/src/resource/generic.test.ts)
- [typescript/packages/core/src/resource/generic.ts](typescript/packages/core/src/resource/generic.ts)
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
- [typescript/packages/opencode/package.json](typescript/packages/opencode/package.json)
- [typescript/packages/server/package.json](typescript/packages/server/package.json)
- [typescript/pnpm-lock.yaml](typescript/pnpm-lock.yaml)

</details>



This page provides a comprehensive step-by-step setup guide for configuring and installing Mirage across different environments, including Python (`uv`/`pip`), TypeScript (`npm`/`pnpm`), and the standalone CLI. It covers prerequisites, platform-specific FUSE mounting, environment configuration, internal data flow, and first-run quickstart examples.

Sources: [python/pyproject.toml:1-55](), [typescript/package.json:1-17]()

---

## Prerequisites

Before installing Mirage, ensure your environment meets the following baseline requirements:

*   **Python**: Version `3.11` or higher is required for the `mirage-ai` package and core dispatchers [python/pyproject.toml:8-8]().
*   **Node.js**: Version `20.10.0` or higher (or `>=20.18.1`) for the TypeScript SDK and monorepo packages [typescript/packages/core/package.json:35-35](), [typescript/packages/server/package.json:35-35]().
*   **Operating System**: macOS and Linux are fully supported. FUSE-based native mounting requires platform-specific kernel extensions [python/pyproject.toml:27-28](), [python/pyproject.toml:107-107]().

### Platform-Specific FUSE Setup

FUSE (Filesystem in Userspace) exposes a Mirage `Workspace` directly as a native host OS directory, allowing external non-Mirage tools to interact with virtual resources through standard file operations [python/pyproject.toml:107-107](), [typescript/packages/node/package.json:77-77]().

#### macOS
macOS requires the `macFUSE` kernel extension:
1. Install via Homebrew: `brew install --cask macfuse`.
2. Navigate to `System Settings -> Privacy & Security` and approve the developer extension.
3. On Apple Silicon systems, recovery mode configuration may be required to enable reduced security for kernel extensions.

#### Linux
1. Install package dependencies: `fuse3` and `libfuse3-dev`.
2. Configure permissions in `/etc/fuse.conf` by enabling `user_allow_other` to permit non-root mount exposure.

Sources: [python/pyproject.toml:27-28](), [typescript/packages/node/package.json:98-100]()

---

## Python Installation

The Python SDK is distributed as `mirage-ai`, containing core virtual filesystem logic, agent integrations, and the Typer-based CLI script (`mirage`) [python/pyproject.toml:2-4](), [python/pyproject.toml:63-63]().

### Using `uv` (Recommended)
```bash
uv add mirage-ai
```
Sources: [python/pyproject.toml:37-54]()

### Using `pip`
```bash
pip install mirage-ai
```
Sources: [python/pyproject.toml:37-54]()

### Optional Extras
Mirage uses optional dependency extras to manage resource backends and runtimes without bloating the core install [python/pyproject.toml:79-245]():
*   `mirage-ai[monty]`: Installs sandboxed Python execution via `pydantic-monty` [python/pyproject.toml:84-84]().
*   `mirage-ai[openai]`: Installs OpenAI Agents SDK bindings [python/pyproject.toml:145-145]().
*   `mirage-ai[redis]`: Installs Redis caching and connection drivers [python/pyproject.toml:119-119]().
*   `mirage-ai[fuse]`: Installs `mfusepy` for native FUSE mounts [python/pyproject.toml:107-107]().
*   `mirage-ai[all]`: Installs the full suite of resource and framework adapters [python/pyproject.toml:185-217]().

Sources: [python/pyproject.toml:79-245]()

---

## TypeScript Installation

The TypeScript SDK is structured as a pnpm monorepo under `typescript/packages/` [typescript/package.json:1-17](). Choose packages based on your deployment target:

| Package | Purpose & Scope |
| :--- | :--- |
| `@struktoai/mirage-core` | Shared runtime-agnostic primitives, `PathSpec`, `Workspace`, shell parser, and `web-tree-sitter` bindings [typescript/packages/core/package.json:2-97]() |
| `@struktoai/mirage-node` | Node.js target with full filesystem resources, Redis integration, and FUSE drivers [typescript/packages/node/package.json:2-87]() |
| `@struktoai/mirage-browser` | Browser-safe subset supporting OPFS and HTTP client operations [typescript/packages/browser/package.json:2-79]() |
| `@struktoai/mirage-agents` | Framework integrations for Vercel AI SDK, LangChain, OpenAI, and Mastra [typescript/packages/agents/package.json:2-143]() |
| `@struktoai/mirage-cli` | Standalone CLI tool mirroring the Python command surface [typescript/packages/cli/package.json:2-67]() |

### Example Installation
```bash
npm install @struktoai/mirage-node @struktoai/mirage-agents
```
Sources: [typescript/packages/node/package.json:1-128](), [typescript/packages/agents/package.json:1-143]()

---

## Standalone CLI

The standalone CLI manages workspace orchestration, session forks, and daemon execution. It is exposed via entry points in both languages [python/pyproject.toml:62-63](), [typescript/packages/cli/package.json:42-44]().

*   **Global Node.js**: `npm install -g @struktoai/mirage-cli` [typescript/packages/cli/package.json:42-44]()
*   **Python via `uvx`**: `uvx mirage-ai` [python/pyproject.toml:62-63]()
*   **Node.js via `npx`**: `npx @struktoai/mirage-cli` [typescript/packages/cli/package.json:42-44]()

Sources: [python/pyproject.toml:62-63](), [typescript/packages/cli/package.json:42-44]()

---

## Environment Configuration

Mirage relies on environment variables for credential resolution and daemon parameters.

| Environment Variable | Description |
| :--- | :--- |
| `MIRAGE_AUTH_MODE` | Authentication mode for the daemon server (`local`, `token`, `jwt`) |
| `MIRAGE_REDIS_URL` | Connection string for Redis-backed caching or remote object spill stores |

Sources: [python/pyproject.toml:119-119](), [typescript/packages/server/package.json:58-67]()

---

## Implementation & Data Flow

The following diagrams illustrate how user commands traverse the execution pipeline and how abstract architecture maps to concrete code entities in both languages.

### Command Execution Architecture
```mermaid
graph TD
    User["User/Agent"] -- "ws.execute('cat /s3/data.txt')" --> Workspace["Workspace"]
    Workspace --> ShellParser["ShellParser (tree-sitter-bash)"]
    ShellParser -- "AST Node" --> Dispatcher["OpsDispatcher"]
    Dispatcher -- "Path Lookup /s3" --> MountRegistry["MountRegistry"]
    MountRegistry -- "Target Resource" --> S3Res["S3Resource"]
    S3Res -- "aioboto3" --> Cloud["Cloud Backend API"]
```
Sources: [python/pyproject.toml:45-46](), [python/mirage/resource/generic.py:1-50]()

### Multi-Language Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        VFS["Virtual Filesystem"]
        Resource["Cloud/API Backend"]
        Agent["AI Assistant Integration"]
    end

    subgraph "Code Entity Space (Python)"
        VFS_PY["mirage.workspace.Workspace"]
        Res_PY["mirage.resource.base.BaseResource"]
        Agent_PY["mirage.integrations.openai.MirageSandboxClient"]
    end

    subgraph "Code Entity Space (TypeScript)"
        VFS_TS["@struktoai/mirage-core/Workspace"]
        Res_TS["@struktoai/mirage-core/Resource"]
        Agent_TS["@struktoai/mirage-agents/mirageTools"]
    end

    VFS --- VFS_PY
    VFS --- VFS_TS
    Resource --- Res_PY
    Resource --- Res_TS
    Agent --- Agent_PY
    Agent --- Agent_TS
```
Sources: [python/pyproject.toml:37-54](), [typescript/packages/core/package.json:2-61](), [typescript/packages/agents/package.json:39-75]()

---

## Quickstart Examples

### Python Quickstart
```python
import asyncio
from mirage import Workspace
from mirage.resource.ram import RAMResource
from mirage.resource.s3 import S3Config, S3Resource

async def main():
    # 1. Initialize Workspace with mounts
    ws = Workspace({
        "/data": RAMResource(),
        "/s3":   S3Resource(S3Config(bucket="my-bucket")),
    })
    
    # 2. Execute a command across mounts
    await ws.execute("cp /s3/report.csv /data/report.csv")
    
    # 3. Run complex shell pipelines
    result = await ws.execute("grep alert /s3/data/log.jsonl | wc -l")
    print(f"Count: {result.stdout}")

if __name__ == "__main__":
    asyncio.run(main())
```
Sources: [python/pyproject.toml:37-54](), [python/mirage/resource/generic.py:1-30]()

### TypeScript Quickstart
```typescript
import { Workspace, RAMResource, S3Resource } from '@struktoai/mirage-node'

const ws = new Workspace({
  '/data': new RAMResource(),
  '/s3':   new S3Resource({ bucket: 'my-bucket' }),
})

// Execute cross-backend commands
await ws.execute('cp /s3/report.csv /data/report.csv')
const result = await ws.execute('grep alert /s3/data/log.jsonl | wc -l')

// Snapshot the workspace state to a portable tar archive
await ws.snapshot('demo.tar')
```
Sources: [typescript/packages/core/package.json:2-61](), [typescript/packages/node/package.json:2-87]()

---

# Page: Core Concepts & Mental Model

# Core Concepts & Mental Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integ/crossmount/version/basic.json](integ/crossmount/version/basic.json)
- [integ/runtime/cli.sh](integ/runtime/cli.sh)
- [integ/runtime/local.json](integ/runtime/local.json)
- [integ/runtime/monty.json](integ/runtime/monty.json)
- [integ/runtime/policy.json](integ/runtime/policy.json)
- [integ/runtime/pyodide.json](integ/runtime/pyodide.json)
- [integ/runtime/quickjs.json](integ/runtime/quickjs.json)
- [integ/runtime/run.py](integ/runtime/run.py)
- [integ/runtime/run.ts](integ/runtime/run.ts)
- [integ/runtime/wasi.json](integ/runtime/wasi.json)
- [integ/unix/version/basic.json](integ/unix/version/basic.json)
- [python/mirage/__init__.py](python/mirage/__init__.py)
- [python/mirage/cache/manager.py](python/mirage/cache/manager.py)
- [python/mirage/commands/config.py](python/mirage/commands/config.py)
- [python/mirage/io/types.py](python/mirage/io/types.py)
- [python/mirage/types.py](python/mirage/types.py)
- [python/mirage/workspace/executor/command/run.py](python/mirage/workspace/executor/command/run.py)
- [python/mirage/workspace/mount/mount.py](python/mirage/workspace/mount/mount.py)
- [python/mirage/workspace/workspace/mounts.py](python/mirage/workspace/workspace/mounts.py)
- [python/tests/commands/test_config.py](python/tests/commands/test_config.py)
- [python/tests/workspace/executor/command/test_run.py](python/tests/workspace/executor/command/test_run.py)
- [python/tests/workspace/mount/test_mount.py](python/tests/workspace/mount/test_mount.py)
- [python/tests/workspace/workspace/test_lifecycle.py](python/tests/workspace/workspace/test_lifecycle.py)
- [typescript/packages/core/src/cache/manager.ts](typescript/packages/core/src/cache/manager.ts)
- [typescript/packages/core/src/commands/config.ts](typescript/packages/core/src/commands/config.ts)
- [typescript/packages/core/src/index.ts](typescript/packages/core/src/index.ts)
- [typescript/packages/core/src/io/types.ts](typescript/packages/core/src/io/types.ts)
- [typescript/packages/core/src/runtime/python/pyodide/execution.test.ts](typescript/packages/core/src/runtime/python/pyodide/execution.test.ts)
- [typescript/packages/core/src/runtime/python/pyodide/py/execution.py](typescript/packages/core/src/runtime/python/pyodide/py/execution.py)
- [typescript/packages/core/src/types.ts](typescript/packages/core/src/types.ts)
- [typescript/packages/core/src/workspace/executor/command/run.test.ts](typescript/packages/core/src/workspace/executor/command/run.test.ts)
- [typescript/packages/core/src/workspace/executor/command/run.ts](typescript/packages/core/src/workspace/executor/command/run.ts)
- [typescript/packages/core/src/workspace/mount/mount.test.ts](typescript/packages/core/src/workspace/mount/mount.test.ts)
- [typescript/packages/core/src/workspace/mount/mount.ts](typescript/packages/core/src/workspace/mount/mount.ts)
- [typescript/packages/core/src/workspace/workspace.test.ts](typescript/packages/core/src/workspace/workspace.test.ts)
- [typescript/packages/core/src/workspace/workspace/lifecycle.test.ts](typescript/packages/core/src/workspace/workspace/lifecycle.test.ts)
- [typescript/packages/core/src/workspace/workspace/mounts.ts](typescript/packages/core/src/workspace/workspace/mounts.ts)
- [typescript/packages/node/src/workspace/pyodide_streams.test.ts](typescript/packages/node/src/workspace/pyodide_streams.test.ts)

</details>



The purpose of this page is to define the architectural metaphors and technical abstractions that govern Mirage. It explains how Mirage bridges the gap between high-level agent reasoning ("Natural Language Space") and low-level resource interactions ("Code Entity Space") through a unified Virtual Filesystem (VFS).

Sources: `[python/mirage/__init__.py:30-36]()`, `[typescript/packages/core/src/index.ts:15-18]()`

---

## The Mirage Mental Model

Mirage uses an anatomical metaphor to describe the relationship between an AI Agent and external systems. This model ensures that agents have a consistent way to perceive and act upon data regardless of whether it resides in S3, GitHub, Slack, or a local disk.

| Component | Metaphor | Role in Codebase |
| :--- | :--- | :--- |
| **Brain** | The Agent | The LLM or orchestrator that decides which tools to use. |
| **Eyes** | VFS View | Mounted resources that expose external systems as legible paths. |
| **Hands** | Actions | Commands (`cat`, `grep`, `cp`) that manipulate byte streams. |
| **Arm** | Reach | The `Workspace` and `Session` that connect the Brain to the world [python/mirage/__init__.py:23-27](). |
| **Fingers** | Primitives | Low-level VFS operations (`read`, `write`, `stat`) registered in the `OpsRegistry` [typescript/packages/core/src/index.ts:50-50](). |
| **Recall** | Cache | The `IndexCacheStore` and `FileCache` that remember previous interactions `[typescript/packages/core/src/cache/index/store.ts:1-1]()`. |

### From Natural Language to Code Entities
The following diagram maps the mental model concepts to the specific classes and modules implemented in the codebase.

**Mental Model to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent Perception)"
        A["Look at files in S3"]
        B["Copy doc to GitHub"]
    end

    subgraph "Mirage Abstraction (The Arm)"
        C["Eyes Perception"]
        D["Hands Action"]
        E["Fingers Primitives"]
    end

    subgraph "Code Entity Space Implementation"
        F["PathSpec"]
        G["Workspace"]
        H["BaseResource Accessor"]
        I["RegisteredCommand"]
        J["OpsRegistry"]
    end

    A -.-> C
    B -.-> D
    C --> F
    C --> G
    G --> H
    D --> I
    I --> J
    J --> E
    E --> H
```
Sources: `[python/mirage/types.py:80-148]`, `[typescript/packages/core/src/types.ts:35-104]`, `[python/mirage/__init__.py:23-27]()`

---

## The Workspace and Arm

The **Arm** represents Mirage's reach. While "Arm" is the design metaphor, the `Workspace` is the concrete implementation.

*   **Workspace**: The shared kernel owning the mount registry, cache configurations, and session stores `[python/mirage/workspace/workspace/workspace.py:91-115]()`. It coordinates the lifecycle of jobs and manages execution history.
*   **Sessions**: Mutable execution contexts holding the `cwd` (current working directory), environment variables, and shell-local state `[python/mirage/workspace/workspace/workspace.py:50-51]()`.

**Arm Architecture & Data Flow**
```mermaid
sequenceDiagram
    participant B as Brain Agent
    participant S as Session
    participant W as Workspace
    participant O as Ops VFS
    participant R as Resource S3 GitHub

    B->>S: Execute "ls /s3/data"
    S->>W: execute_line("ls /s3/data")
    W->>O: handleCommand(parts, session)
    O->>R: dispatch("readdir", PathSpec)
    R-->>O: raw results FileStat
    O-->>W: IOResult
    W-->>S: Result
    S-->>B: "file1.csv, file2.txt"
```
Sources: `[python/mirage/__init__.py:23-27]`, `[python/mirage/types.py:133-148]`, `[typescript/packages/core/src/types.ts:101-104]()`

---

## VFS Abstractions: PathSpec, MountMode, & ConsistencyPolicy

### PathSpec
The `PathSpec` is the fundamental type used to pass paths through Mirage. It tracks the original virtual path, the directory, and whether the path has been resolved against a mount `[typescript/packages/core/src/types.ts:102-102]()`. It is mirrored in both Python and TypeScript `[python/mirage/types.py:73-74]()`.

### MountMode & ConsistencyPolicy
When a resource is attached to the VFS, it is configured with specific execution boundaries:
*   **MountMode**: Defines permissions (`READ`, `WRITE`, `EXEC`) `[typescript/packages/core/src/types.ts:35-41]()`. Modes follow a strict lattice rank where `EXEC` implies `WRITE`, which implies `READ` `[typescript/packages/core/src/types.ts:73-82]()`.
*   **ConsistencyPolicy**: Governs how the cache layer (`Recall`) behaves. `LAZY` relies on TTLs and cache invalidation, while stricter policies enforce remote validation `[typescript/packages/core/src/types.ts:91-104]()`.

### Fingers: The Primitive Ops
Resources do not implement complex commands directly. They implement "Fingers"—atomic VFS operations registered in the `OpsRegistry` `[typescript/packages/core/src/index.ts:50-50]()`.

| Operation | Description | Implementation Binding |
| :--- | :--- | :--- |
| `read` | Pull bytes from a path | `RegisteredOp` `[python/mirage/__init__.py:136-136]()` |
| `write` | Put bytes at a path | `RegisteredOp` `[python/mirage/__init__.py:136-136]()` |
| `readdir` | List children | `IndexCacheStore` `[python/mirage/__init__.py:37-37]()` |
| `stat` | Get metadata | `FileStat` `[python/mirage/__init__.py:89-89]()` |

Sources: `[typescript/packages/core/src/types.ts:35-104]`, `[python/mirage/types.py:133-148]`, `[python/mirage/__init__.py:37-136]()`

---

## Gestures, Handshakes, and Cache Management

### Gestures (Commands)
A **Gesture** is a named command (like `cat` or `grep`) composed of primitive Finger operations. Gestures are resolved through a three-tier hierarchy: filetype-specific -> resource-specific -> general fallback `[python/mirage/workspace/mount/mount.py:144-148]()`.

### Cache Coherence via CacheManager
The **Recall** system prevents redundant network calls via the `CacheManager` `[typescript/packages/core/src/cache/manager.ts:34-47]()`. It coordinates two caches:
*   **Index Cache**: Caches directory listings and node metadata (`IndexCacheStore`) `[typescript/packages/core/src/cache/index/store.ts:1-1]()`.
*   **File Cache**: Caches actual file byte content (`FileCache`) `[typescript/packages/core/src/cache/file/mixin.ts:1-1]()`.

**Command Dispatch & Cache Layer**
```mermaid
graph TD
    subgraph "Command Layer Gestures"
        CMD_CAT["cat Command"]
        CMD_GREP["grep Command"]
    end

    subgraph "Mount Table Resolution"
        REG_RESOLVE["MountEntry command dispatch"]
    end

    subgraph "Recall Cache Manager"
        CM["CacheManager"]
        IC["IndexCacheStore"]
        FC["FileCache"]
    end

    CMD_CAT --> REG_RESOLVE
    CMD_GREP --> REG_RESOLVE
    REG_RESOLVE --> CM
    CM --> IC
    CM --> FC
```
Sources: `[typescript/packages/core/src/cache/manager.ts:34-71]`, `[python/mirage/workspace/mount/mount.py:137-148]`, `[typescript/packages/core/src/workspace/mount/mount.ts:112-118]()`

---

# Page: Architecture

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

# Page: Workspace & Session Management

# Workspace & Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/mirage/cli/session.py](python/mirage/cli/session.py)
- [python/mirage/ops/ops.py](python/mirage/ops/ops.py)
- [python/mirage/server/routers/sessions.py](python/mirage/server/routers/sessions.py)
- [python/mirage/shell/job_table/table.py](python/mirage/shell/job_table/table.py)
- [python/mirage/workspace/executor/jobs.py](python/mirage/workspace/executor/jobs.py)
- [python/mirage/workspace/mount/registry.py](python/mirage/workspace/mount/registry.py)
- [python/mirage/workspace/node/execute_node.py](python/mirage/workspace/node/execute_node.py)
- [python/mirage/workspace/session/__init__.py](python/mirage/workspace/session/__init__.py)
- [python/mirage/workspace/session/constants.py](python/mirage/workspace/session/constants.py)
- [python/mirage/workspace/session/session.py](python/mirage/workspace/session/session.py)
- [python/tests/cli/test_session_cli.py](python/tests/cli/test_session_cli.py)
- [python/tests/commands/builtin/postgres/test_rg.py](python/tests/commands/builtin/postgres/test_rg.py)
- [python/tests/ops/test_ops.py](python/tests/ops/test_ops.py)
- [python/tests/server/test_sessions_router.py](python/tests/server/test_sessions_router.py)
- [python/tests/shell/job_table/test_table.py](python/tests/shell/job_table/test_table.py)
- [python/tests/workspace/executor/test_jobs.py](python/tests/workspace/executor/test_jobs.py)
- [python/tests/workspace/mount/test_registry.py](python/tests/workspace/mount/test_registry.py)
- [python/tests/workspace/node/test_run_tree.py](python/tests/workspace/node/test_run_tree.py)
- [python/tests/workspace/session/test_session.py](python/tests/workspace/session/test_session.py)
- [python/tests/workspace/test_cache_mount.py](python/tests/workspace/test_cache_mount.py)
- [python/tests/workspace/test_session_capability.py](python/tests/workspace/test_session_capability.py)
- [typescript/packages/core/src/shell/job_table/table.test.ts](typescript/packages/core/src/shell/job_table/table.test.ts)
- [typescript/packages/core/src/shell/job_table/table.ts](typescript/packages/core/src/shell/job_table/table.ts)
- [typescript/packages/core/src/workspace/executor/jobs.test.ts](typescript/packages/core/src/workspace/executor/jobs.test.ts)
- [typescript/packages/core/src/workspace/executor/jobs.ts](typescript/packages/core/src/workspace/executor/jobs.ts)
- [typescript/packages/core/src/workspace/mount/registry.test.ts](typescript/packages/core/src/workspace/mount/registry.test.ts)
- [typescript/packages/core/src/workspace/mount/registry.ts](typescript/packages/core/src/workspace/mount/registry.ts)
- [typescript/packages/core/src/workspace/node/execute_node.ts](typescript/packages/core/src/workspace/node/execute_node.ts)
- [typescript/packages/core/src/workspace/session/session.test.ts](typescript/packages/core/src/workspace/session/session.test.ts)
- [typescript/packages/core/src/workspace/session/session.ts](typescript/packages/core/src/workspace/session/session.ts)
- [typescript/packages/core/src/workspace/session_modes.test.ts](typescript/packages/core/src/workspace/session_modes.test.ts)

</details>



The `Workspace` class serves as the shared kernel of the Mirage system, acting as the central coordination point for all subsystems. It manages the lifecycle of sessions, maintains the virtual filesystem (VFS) mount table, tracks background jobs, and preserves execution history. Both the Python implementation and the TypeScript implementation (`@struktoai/mirage-core`) maintain architectural and functional parity, providing a unified interface for agents to interact with disparate resources as if they were a local Unix-like environment.

### Workspace as a Shared Kernel
The `Workspace` is analogous to a Unix kernel, providing the infrastructure required for shell execution, storage routing, and resource management.

| Unix Kernel Component | Mirage Workspace Equivalent | Code Pointers |
| :--- | :--- | :--- |
| **VFS Mount Table** | `MountRegistry` | `[python/mirage/workspace/mount/registry.py:65-126]()`, `[typescript/packages/core/src/workspace/mount/registry.ts:66-104]()` |
| **Page / File Cache** | `FileCacheMixin` / `CacheManager` | `[python/mirage/workspace/mount/registry.py:127-137]()`, `[typescript/packages/core/src/workspace/mount/registry.ts:124-137]()` |
| **Process Table** | `JobTable` | `[python/mirage/shell/job_table/table.py:1-50]()`, `[typescript/packages/core/src/shell/job_table/table.ts:1-50]()` |
| **System Call Dispatch** | `Dispatcher` / `Ops` facade | `[python/mirage/ops/ops.py:29-62]()` |
| **Shell Host & State** | `Session` & `SessionManager` | `[python/mirage/workspace/session/session.py:43-167]()`, `[typescript/packages/core/src/workspace/session/session.ts:46-74]()` |

**Sources:** `[python/mirage/workspace/mount/registry.py:65-137]()`, `[typescript/packages/core/src/workspace/mount/registry.ts:66-137]()`, `[python/mirage/ops/ops.py:29-62]()`

---

## Session Lifecycle, Fork, & State Isolation

A `Session` represents the mutable execution context for an agent within a `Workspace` `[python/mirage/workspace/session/session.py:43-167]()`, `[typescript/packages/core/src/workspace/session/session.ts:46-74]()`. While the `Workspace` owns the global machinery, the `Session` tracks state specific to a particular terminal, shell invocation, or agent instance.

### State Representation & Sanitization
Sessions maintain environment variables, variable attributes (`var_attrs`), shell options, functions, positional arguments, and mount mode caps `[python/mirage/workspace/session/session.py:81-146]`, `[typescript/packages/core/src/workspace/session/session.ts:115-169]()`. 
*   **Variable Seeding & Dictionaries**: Functions like `vars_from_entries` and `vars_from_env` translate plain environment maps or workspace declaration blocks into internal `ShellVar` instances `[python/mirage/workspace/session/session.py:62-146]()`.
*   **Prototype Pollution Guards (TypeScript)**: TypeScript records use `ownRecord` (null-prototype dictionaries) and explicit entry guards (`sessionEntry`, `setSessionEntry`) to securely handle script-controlled keys like `__proto__` or `toString` `[typescript/packages/core/src/workspace/session/session.ts:77-113]()`.
*   **Deep Copying (`copy_state`)**: When a session forks or spawns child shells, `copy_state` ensures that associative arrays, nested dictionaries, and mutable values are deeply copied so child contexts cannot mutate parent variables `[python/mirage/workspace/session/session.py:43-60]()`.

### Child Shells & Isolation
Subshells `( ... )`, pipelines, and nested shell invocations adhere to strict isolation boundaries defined by `CHILD_SHELL_FIELDS` and `TRANSIENT_FIELDS` `[python/mirage/workspace/session/constants.py:25-126]()`. While working directories, variables, and positional arguments are copied into child shells, transient states (such as `source_depth`, local function frames, and internal stdin buffers) remain isolated to the executing statement `[python/mirage/workspace/session/constants.py:65-88]()`.

**Sources:** `[python/mirage/workspace/session/session.py:43-167]()`, `[typescript/packages/core/src/workspace/session/session.ts:46-113]()`, `[python/mirage/workspace/session/constants.py:25-126]()`

---

## Mount Registry & VFS Routing

The `MountRegistry` acts as a longest-prefix-match router for all virtual filesystem operations `[python/mirage/workspace/mount/registry.py:65-71]()`, `[typescript/packages/core/src/workspace/mount/registry.ts:66-70]()`.

### Implementation & Routing Mechanics
When given a virtual path like `/s3-prod/data/file.json`, the registry matches the longest prefix (e.g., `/s3-prod/`) and routes the operation to the corresponding `MountEntry` and its underlying `BaseResource` `[python/mirage/workspace/mount/registry.py:65-71]()`.
*   **Cache Management**: The registry attaches a workspace-level file cache through `attachFileCache()`, generating per-mount `CacheManager` instances to coordinate index clearings and read-through caching `[python/mirage/workspace/mount/registry.py:128-151]()`, `[typescript/packages/core/src/workspace/mount/registry.ts:124-137]()`.
*   **External Invalidation**: `invalidateAfterExternal()` clears file cache layers and resets resource index states after native or out-of-band updates `[python/mirage/workspace/mount/registry.py:127-137]()`, `[typescript/packages/core/src/workspace/mount/registry.ts:106-112]()`.
*   **Backend Support Checks**: If a backend lacks support for an operation, it raises `MountCommandUnsupported`, formatting errors in the GNU coreutils style (`<cmd>: <operand>: Operation not supported`) `[python/mirage/mount/registry.py:50-63]()`, `[typescript/packages/core/src/workspace/mount/registry.ts:46-58]()`.

**Sources:** `[python/mirage/workspace/mount/registry.py:65-151]()`, `[typescript/packages/core/src/workspace/mount/registry.ts:66-137]()`

---

## Job Table, Background Tasks, & Observer Stream

Background execution and asynchronous jobs are managed via the `JobTable` and background runners `[python/mirage/workspace/executor/jobs.py:64-146]()`, `[typescript/packages/core/src/workspace/executor/jobs.ts:77-160]()`.

### Background Execution & Streaming
When a command is executed with `&`, `handleBackground()` forks the active session, instantiates a background controller (`AbortController`), and splits the policy hand-off (`HandOff`) using the decisions ledger `[python/mirage/workspace/executor/jobs.py:64-95]()`, `[typescript/packages/core/src/workspace/executor/jobs.ts:77-104]()`.
*   **Pumping Output**: The `pump()` function streams output chunks asynchronously to a `JobConsole` channel (`STDOUT` or `STDERR`), enabling real-time observation of running background processes without materializing entire streams in memory `[python/mirage/workspace/executor/jobs.py:39-62]()`, `[typescript/packages/core/src/workspace/executor/jobs.ts:62-75]()`.
*   **Observer Logging**: The `Ops` facade records network and file operations (`OpRecord`), pushing telemetry to the workspace observer stream asynchronously `[python/mirage/ops/ops.py:29-151]()`.

**Sources:** `[python/mirage/workspace/executor/jobs.py:39-146]()`, `[typescript/packages/core/src/workspace/executor/jobs.ts:62-160]`, `[python/mirage/ops/ops.py:29-151]()`

---

## Architecture & Data Flow

The following diagrams bridge natural language intent and workspace operations to concrete code entities in the codebase.

### Command Execution Pipeline

Title: "Command Execution Pipeline"
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["AgentIntent('Read my S3 logs')"]
  end

  subgraph "Code Entity Space (Workspace Kernel)"
    B["WorkspaceExecute[python/mirage/workspace/workspace/workspace.py:84-170]"]
    C["executeNode[typescript/packages/core/src/workspace/node/execute_node.ts:117-150]"]
    D["MountRegistry[python/mirage/workspace/mount/registry.py:65-71]"]
    E["OpsFacade[python/mirage/ops/ops.py:29-46]"]
    F["CacheManager[typescript/packages/core/src/cache/manager.ts:1-30]"]
    G["BaseResource[python/mirage/resource/base.py:1-40]"]
    H["Session[python/mirage/workspace/session/session.py:43-167]"]
  end

  A -->|commandString| B
  B -->|lookupSession| H
  B -->|parseBashAST| C
  C -->|resolvePathSpec| D
  C -->|dispatchOp| E
  E -->|checkCache| F
  E -->|invokeAccessor| G
  G -->|bytesAndStats| E
  E -->|recordHistory| B
  C -->|updateLastExitCode| H
```

**Sources:** `[python/mirage/workspace/workspace/workspace.py:84-170]()`, `[typescript/packages/core/src/workspace/node/execute_node.ts:117-150]()`, `[python/mirage/workspace/mount/registry.py:65-71]()`, `[python/mirage/ops/ops.py:29-46]()`, `[python/mirage/workspace/session/session.py:43-167]()`

---

### Python and TypeScript Parity Mapping

Title: "Workspace Class Mapping Parity"
```mermaid
graph LR
  subgraph "TypeScript Core Package"
    TSW["Workspace[typescript/packages/core/src/workspace/workspace/workspace.ts:1-50]"]
    TSS["Session[typescript/packages/core/src/workspace/session/session.ts:46-74]"]
    TSD["Dispatcher[typescript/packages/core/src/workspace/dispatcher.ts:1-30]"]
    TSM["MountRegistry[typescript/packages/core/src/workspace/mount/registry.ts:66-70]"]
  end

  subgraph "Python mirage-ai Package"
    PYW["Workspace[python/mirage/workspace/workspace/workspace.py:1-60]"]
    PYS["Session[python/mirage/workspace/session/session.py:43-167]"]
    PYD["Dispatcher[python/mirage/workspace/dispatcher.py:1-30]"]
    PYM["MountRegistry[python/mirage/workspace/mount/registry.py:65-71]"]
  end

  TSW <---"API Parity"---> PYW
  TSS <---"API Parity"---> PYS
  TSD <---"API Parity"---> PYD
  TSM <---"API Parity"---> PYM
```

**Sources:** `[python/mirage/workspace/workspace/workspace.py:1-60]`, `[typescript/packages/core/src/workspace/workspace/workspace.ts:1-50]`, `[python/mirage/workspace/session/session.py:43-167]`, `[typescript/packages/core/src/workspace/session/session.ts:46-74]`, `[python/mirage/workspace/mount/registry.py:65-71]`, `[typescript/packages/core/src/workspace/mount/registry.ts:66-70]`

---

# Page: Shell Execution Pipeline

# Shell Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python/runtime/python.mdx](docs/python/runtime/python.mdx)
- [docs/python/runtime/sandbox.mdx](docs/python/runtime/sandbox.mdx)
- [docs/typescript/runtime/sandbox.mdx](docs/typescript/runtime/sandbox.mdx)
- [integ/bash/assign/export_attr.json](integ/bash/assign/export_attr.json)
- [integ/bash/exec/descriptors.json](integ/bash/exec/descriptors.json)
- [integ/bash/exec/redirect.json](integ/bash/exec/redirect.json)
- [integ/bash/glob/bare.json](integ/bash/glob/bare.json)
- [integ/bash/glob/trailing_slash.json](integ/bash/glob/trailing_slash.json)
- [integ/bash/heredoc/heredoc.json](integ/bash/heredoc/heredoc.json)
- [integ/bash/heredoc/list.json](integ/bash/heredoc/list.json)
- [integ/bash/redirect/descriptors.json](integ/bash/redirect/descriptors.json)
- [integ/bash/setopt/noclobber.json](integ/bash/setopt/noclobber.json)
- [integ/bash/setopt/verbose.json](integ/bash/setopt/verbose.json)
- [integ/runtime/lines.json](integ/runtime/lines.json)
- [python/mirage/shell/helpers.py](python/mirage/shell/helpers.py)
- [python/mirage/shell/parse/heredoc/__init__.py](python/mirage/shell/parse/heredoc/__init__.py)
- [python/mirage/shell/parse/heredoc/body.py](python/mirage/shell/parse/heredoc/body.py)
- [python/mirage/shell/parse/heredoc/delimiter.py](python/mirage/shell/parse/heredoc/delimiter.py)
- [python/mirage/shell/parse/heredoc/shield.py](python/mirage/shell/parse/heredoc/shield.py)
- [python/mirage/shell/parse/parse.py](python/mirage/shell/parse/parse.py)
- [python/mirage/shell/types.py](python/mirage/shell/types.py)
- [python/mirage/utils/glob_walk.py](python/mirage/utils/glob_walk.py)
- [python/mirage/utils/path.py](python/mirage/utils/path.py)
- [python/mirage/workspace/executor/builtins/__init__.py](python/mirage/workspace/executor/builtins/__init__.py)
- [python/mirage/workspace/executor/builtins/exec/constants.py](python/mirage/workspace/executor/builtins/exec/constants.py)
- [python/mirage/workspace/executor/builtins/exec/exec.py](python/mirage/workspace/executor/builtins/exec/exec.py)
- [python/mirage/workspace/executor/command/external.py](python/mirage/workspace/executor/command/external.py)
- [python/mirage/workspace/executor/control.py](python/mirage/workspace/executor/control.py)
- [python/mirage/workspace/executor/pipes.py](python/mirage/workspace/executor/pipes.py)
- [python/mirage/workspace/executor/redirect.py](python/mirage/workspace/executor/redirect.py)
- [python/mirage/workspace/expand/argv.py](python/mirage/workspace/expand/argv.py)
- [python/mirage/workspace/expand/globs.py](python/mirage/workspace/expand/globs.py)
- [python/mirage/workspace/expand/node.py](python/mirage/workspace/expand/node.py)
- [python/mirage/workspace/expand/parts.py](python/mirage/workspace/expand/parts.py)
- [python/mirage/workspace/expand/redirects.py](python/mirage/workspace/expand/redirects.py)
- [python/mirage/workspace/lookup/constants.py](python/mirage/workspace/lookup/constants.py)
- [python/mirage/workspace/lookup/lookup.py](python/mirage/workspace/lookup/lookup.py)
- [python/mirage/workspace/node/command_dispatch.py](python/mirage/workspace/node/command_dispatch.py)
- [python/mirage/workspace/node/program.py](python/mirage/workspace/node/program.py)
- [python/tests/shell/parse/heredoc/test_body.py](python/tests/shell/parse/heredoc/test_body.py)
- [python/tests/shell/parse/heredoc/test_delimiter.py](python/tests/shell/parse/heredoc/test_delimiter.py)
- [python/tests/shell/parse/heredoc/test_shield.py](python/tests/shell/parse/heredoc/test_shield.py)
- [python/tests/shell/parse/test_parse.py](python/tests/shell/parse/test_parse.py)
- [python/tests/shell/test_export_attribute.py](python/tests/shell/test_export_attribute.py)
- [python/tests/shell/test_helpers.py](python/tests/shell/test_helpers.py)
- [python/tests/shell/test_quoting_coverage.py](python/tests/shell/test_quoting_coverage.py)
- [python/tests/shell/test_set_noclobber.py](python/tests/shell/test_set_noclobber.py)
- [python/tests/shell/test_set_noexec_verbose.py](python/tests/shell/test_set_noexec_verbose.py)
- [python/tests/utils/test_glob_walk.py](python/tests/utils/test_glob_walk.py)
- [python/tests/utils/test_path.py](python/tests/utils/test_path.py)
- [python/tests/workspace/executor/builtins/exec/test_exec.py](python/tests/workspace/executor/builtins/exec/test_exec.py)
- [python/tests/workspace/executor/command/test_external.py](python/tests/workspace/executor/command/test_external.py)
- [python/tests/workspace/executor/test_descriptor_refusal.py](python/tests/workspace/executor/test_descriptor_refusal.py)
- [python/tests/workspace/expand/test_globs.py](python/tests/workspace/expand/test_globs.py)
- [python/tests/workspace/expand/test_redirects.py](python/tests/workspace/expand/test_redirects.py)
- [python/tests/workspace/node/test_execute_node.py](python/tests/workspace/node/test_execute_node.py)
- [typescript/packages/core/src/shell/helpers.test.ts](typescript/packages/core/src/shell/helpers.test.ts)
- [typescript/packages/core/src/shell/helpers.ts](typescript/packages/core/src/shell/helpers.ts)
- [typescript/packages/core/src/shell/parse/heredoc/body.test.ts](typescript/packages/core/src/shell/parse/heredoc/body.test.ts)
- [typescript/packages/core/src/shell/parse/heredoc/delimiter.test.ts](typescript/packages/core/src/shell/parse/heredoc/delimiter.test.ts)
- [typescript/packages/core/src/shell/parse/heredoc/delimiter.ts](typescript/packages/core/src/shell/parse/heredoc/delimiter.ts)
- [typescript/packages/core/src/shell/parse/heredoc/index.ts](typescript/packages/core/src/shell/parse/heredoc/index.ts)
- [typescript/packages/core/src/shell/parse/heredoc/shield.test.ts](typescript/packages/core/src/shell/parse/heredoc/shield.test.ts)
- [typescript/packages/core/src/shell/parse/heredoc/shield.ts](typescript/packages/core/src/shell/parse/heredoc/shield.ts)
- [typescript/packages/core/src/shell/parse/parse.test.ts](typescript/packages/core/src/shell/parse/parse.test.ts)
- [typescript/packages/core/src/shell/parse/parse.ts](typescript/packages/core/src/shell/parse/parse.ts)
- [typescript/packages/core/src/shell/quoting_coverage.test.ts](typescript/packages/core/src/shell/quoting_coverage.test.ts)
- [typescript/packages/core/src/shell/types.ts](typescript/packages/core/src/shell/types.ts)
- [typescript/packages/core/src/utils/glob_walk.test.ts](typescript/packages/core/src/utils/glob_walk.test.ts)
- [typescript/packages/core/src/utils/glob_walk.ts](typescript/packages/core/src/utils/glob_walk.ts)
- [typescript/packages/core/src/utils/path.test.ts](typescript/packages/core/src/utils/path.test.ts)
- [typescript/packages/core/src/utils/path.ts](typescript/packages/core/src/utils/path.ts)
- [typescript/packages/core/src/workspace/executor/builtins/exec/constants.ts](typescript/packages/core/src/workspace/executor/builtins/exec/constants.ts)
- [typescript/packages/core/src/workspace/executor/builtins/exec/exec.ts](typescript/packages/core/src/workspace/executor/builtins/exec/exec.ts)
- [typescript/packages/core/src/workspace/executor/builtins/index.ts](typescript/packages/core/src/workspace/executor/builtins/index.ts)
- [typescript/packages/core/src/workspace/executor/command/external.test.ts](typescript/packages/core/src/workspace/executor/command/external.test.ts)
- [typescript/packages/core/src/workspace/executor/command/external.ts](typescript/packages/core/src/workspace/executor/command/external.ts)
- [typescript/packages/core/src/workspace/executor/control.ts](typescript/packages/core/src/workspace/executor/control.ts)
- [typescript/packages/core/src/workspace/executor/pipes.ts](typescript/packages/core/src/workspace/executor/pipes.ts)
- [typescript/packages/core/src/workspace/executor/redirect.test.ts](typescript/packages/core/src/workspace/executor/redirect.test.ts)
- [typescript/packages/core/src/workspace/executor/redirect.ts](typescript/packages/core/src/workspace/executor/redirect.ts)
- [typescript/packages/core/src/workspace/expand/argv.ts](typescript/packages/core/src/workspace/expand/argv.ts)
- [typescript/packages/core/src/workspace/expand/glob_namespace.test.ts](typescript/packages/core/src/workspace/expand/glob_namespace.test.ts)
- [typescript/packages/core/src/workspace/expand/globs.test.ts](typescript/packages/core/src/workspace/expand/globs.test.ts)
- [typescript/packages/core/src/workspace/expand/globs.ts](typescript/packages/core/src/workspace/expand/globs.ts)
- [typescript/packages/core/src/workspace/expand/node.ts](typescript/packages/core/src/workspace/expand/node.ts)
- [typescript/packages/core/src/workspace/expand/parts.ts](typescript/packages/core/src/workspace/expand/parts.ts)
- [typescript/packages/core/src/workspace/expand/redirects.ts](typescript/packages/core/src/workspace/expand/redirects.ts)
- [typescript/packages/core/src/workspace/export_attribute.test.ts](typescript/packages/core/src/workspace/export_attribute.test.ts)
- [typescript/packages/core/src/workspace/lookup/constants.ts](typescript/packages/core/src/workspace/lookup/constants.ts)
- [typescript/packages/core/src/workspace/lookup/lookup.ts](typescript/packages/core/src/workspace/lookup/lookup.ts)
- [typescript/packages/core/src/workspace/node/command_dispatch.ts](typescript/packages/core/src/workspace/node/command_dispatch.ts)
- [typescript/packages/core/src/workspace/node/program.ts](typescript/packages/core/src/workspace/node/program.ts)
- [typescript/packages/core/src/workspace/set_noclobber.test.ts](typescript/packages/core/src/workspace/set_noclobber.test.ts)
- [typescript/packages/core/src/workspace/set_noexec_verbose.test.ts](typescript/packages/core/src/workspace/set_noexec_verbose.test.ts)
- [typescript/packages/core/src/workspace/shell_bash_builtins.test.ts](typescript/packages/core/src/workspace/shell_bash_builtins.test.ts)
- [typescript/packages/core/src/workspace/workspace_parity_heredoc.test.ts](typescript/packages/core/src/workspace/workspace_parity_heredoc.test.ts)
- [typescript/packages/node/src/runtime/sandbox/e2b/runtime.test.ts](typescript/packages/node/src/runtime/sandbox/e2b/runtime.test.ts)

</details>



The Shell Execution Pipeline is the internal engine that transforms natural language-style bash commands into coordinated operations across disparate storage backends. It handles the transition from raw text to an Abstract Syntax Tree (AST) via tree-sitter, performs variable and glob expansion, resolves virtual paths into `PathSpec` objects, and dispatches execution to specialized command handlers, pipes, control flow blocks, and jobs.

---

## High-Level Execution Flow

When a user or agent invokes `Workspace.execute(command)` (or the equivalent python/typescript workspace runner), the system parses the input string into a tree-sitter AST, walks the nodes recursively via `executeNode`, expands words and redirections, and dispatches them through the mount and command registries.

### Pipeline Diagram: Text to Execution
This diagram bridges Natural Language Space to Code Entity Space, linking high-level concepts to their corresponding functions and classes in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input[""User Bash Command String""]
    end

    subgraph "Code Entity Space: Parsing & Expansion"
        Parser["parse() / tree-sitter"]
        AST["TSNodeLike AST Node"]
        ExecNode["executeNode() / execute_command()"]
        Expander["expandNode() / expandWords()"]
    end

    subgraph "Code Entity Space: Resolution"
        PathSpecObj["PathSpec Type / Object"]
        Registry["MountRegistry / Namespace"]
        Resolver["resolveGlobs() / glob_pattern()"]
    end

    subgraph "Execution Space"
        Handler["handleCommand() / handle_command()"]
        Builtin["BUILTINS / handleExecPath()"]
        Accessor["Resource Accessor / DispatchFn"]
    end

    Input --> Parser
    Parser --> AST
    AST --> ExecNode
    ExecNode --> Expander
    Expander --> Resolver
    Resolver --> PathSpecObj
    PathSpecObj --> Handler
    ExecNode --> Builtin
    Handler --> Accessor
```
**Sources:** [typescript/packages/core/src/workspace/node/command_dispatch.ts:91-120](), [python/mirage/workspace/node/command_dispatch.py:65-82](), [python/mirage/shell/helpers.py:30-33]()

---

## The Execution Core: `executeNode` & `executeCommand`

The execution core is split between structural AST traversal (`executeNode`) and command invocation (`executeCommand`). The walker manages compound statements, pipelines, logical lists (`&&`, `||`, `;`), subshells, and redirections.

### Supported Constructs
*   **Pipes and Connections:** Standard pipes (`|`), error pipes (`|&`), and condition lists (`&&`, `||`, `;`) coordinate data flow between separate execution nodes.
*   **Redirects & Heredocs:** File redirects (`>`, `>>`, `<`, `>&`), heredocs (`<<`, `<<-`), and herestrings (`<<<`) are parsed and bound to execution contexts. Heredocs support tab-stripping (`<<-`) and full variable/command/arithmetic expansion unless the delimiter is quoted (e.g., `<<'END'`) [integ/bash/heredoc/heredoc.json:1-250]().
*   **Control Flow:** Native AST walkers process `if`, `for`, `while`, `until`, `case`, and `select` control structures. C-style `for ((i=0; i<10; i++))` loops evaluate arithmetic expressions safely.
*   **Subshells:** Parenthesized blocks `( )` clone the current session view to isolate environmental modifications and side effects.

**Sources:** [python/mirage/shell/parse/heredoc/__init__.py:15-30](), [typescript/packages/core/src/shell/parse/heredoc/index.ts:15-34](), [typescript/packages/core/src/workspace/node/command_dispatch.ts:91-165]()

---

## Expansion & Word Splitting

Before a command runs, its parts undergo structured multi-stage expansion.

### Expansion Sequence
1.  **Brace Expansion:** Transforms expressions like `{a,b}c` into individual words (`ac bc`) [python/mirage/shell/helpers.py:108-124]().
2.  **Tilde Expansion:** Expands leading unquoted `~` tokens using the session's home directory settings [python/mirage/shell/helpers.py:127-152]().
3.  **Parameter & Variable Expansion:** Resolves `${VAR}`, substring slices, and default values.
4.  **Command Substitution:** Executes inner subcommands (`$(cmd)` or backticks) and captures output.
5.  **Word Splitting & Globbing:** Splits expanded text according to `IFS` and resolves pathname globbing against virtual storage mounts via `resolveGlobs` / `glob_pattern` [python/mirage/workspace/expand/argv.py:91-134]().

### Diagram: Expansion & Argument Classification Flow
This diagram maps text tokens to classified `Argv` structures.

```mermaid
graph LR
    subgraph "Natural Language Space"
        RawTokens["Raw AST Word Nodes"]
    end

    subgraph "Code Entity Space: Expansion"
        ExpandWords["expandWords() / expand_words()"]
        GlobResolve["resolveGlobs() / resolve_globs()"]
    end

    subgraph "Code Entity Space: Classification"
        ArgvClass["Argv Dataclass / Argv Struct"]
        Classify["classifyParts() / classify_parts()"]
    end

    RawTokens --> ExpandWords
    ExpandWords --> GlobResolve
    GlobResolve --> Classify
    Classify --> ArgvClass
```
**Sources:** [python/mirage/workspace/expand/argv.py:43-90](), [python/mirage/shell/helpers.py:127-156]()

---

## PathSpec Resolution & Argument Classification

Once words are expanded, `expand_argv` / `expandArgv` produces an `Argv` container holding both string views for builtins and classified `PathSpec` operands for mount backends [python/mirage/workspace/expand/argv.py:43-90]().

### Argument Categories
1.  **Paths:** Arguments referring to virtual filesystem locations (used by `cat`, `ls`, `ln`).
2.  **Texts:** Literal strings that are not interpreted as paths (such as search patterns for `grep` or `rg`).
3.  **Flags:** Command switches (`-l`, `--recursive`, `--help`).

**Sources:** [python/mirage/workspace/expand/argv.py:43-68](), [typescript/packages/core/src/workspace/expand/argv.ts:1-40]()

---

## Policy, Permissions & Security Gates

The pipeline enforces strict security and policy checks during execution:
*   **Pre-Session Gate:** Intercepts environmental variable exports and assignments before they mutate the active session [typescript/packages/core/src/workspace/node/command_dispatch.ts:80-120]().
*   **Variable & Path Visibility:** Functions like `ensureVarVisible` and `ensure_var_visible` evaluate session permissions to prevent unauthorized access to restricted variables and sensitive paths [python/mirage/workspace/session/state.py:45-52](), [typescript/packages/core/src/workspace/node/command_dispatch.ts:80-90]().
*   **Admission Control:** Commands pass through `runWithAdmission` or `admit` to evaluate policy rules and output capture limits before dispatching to external runtimes or builtins [typescript/packages/core/src/workspace/node/command_dispatch.ts:19-25]().

**Sources:** [python/mirage/workspace/node/command_dispatch.py:65-115](), [typescript/packages/core/src/workspace/node/command_dispatch.ts:15-55]()

---

# Page: Command Registry & Built-in Commands

# Command Registry & Built-in Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python/cli/custom.mdx](docs/python/cli/custom.mdx)
- [docs/typescript/cli/custom.mdx](docs/typescript/cli/custom.mdx)
- [integ/cli/gh.json](integ/cli/gh.json)
- [integ/resources/http/curl_options.json](integ/resources/http/curl_options.json)
- [python/mirage/commands/builtin/general/curl.py](python/mirage/commands/builtin/general/curl.py)
- [python/mirage/commands/spec/builtin_specs/search.py](python/mirage/commands/spec/builtin_specs/search.py)
- [python/mirage/commands/spec/parser.py](python/mirage/commands/spec/parser.py)
- [python/mirage/commands/spec/types.py](python/mirage/commands/spec/types.py)
- [python/mirage/workspace/executor/command/cli.py](python/mirage/workspace/executor/command/cli.py)
- [python/mirage/workspace/executor/command/command.py](python/mirage/workspace/executor/command/command.py)
- [python/mirage/workspace/executor/command/flags.py](python/mirage/workspace/executor/command/flags.py)
- [python/tests/commands/builtin/ram/test_grep.py](python/tests/commands/builtin/ram/test_grep.py)
- [python/tests/commands/native/test_curl.py](python/tests/commands/native/test_curl.py)
- [python/tests/commands/spec/test_parser.py](python/tests/commands/spec/test_parser.py)
- [python/tests/workspace/executor/command/test_cli.py](python/tests/workspace/executor/command/test_cli.py)
- [typescript/packages/core/src/commands/builtin/general/curl.test.ts](typescript/packages/core/src/commands/builtin/general/curl.test.ts)
- [typescript/packages/core/src/commands/builtin/general/curl.ts](typescript/packages/core/src/commands/builtin/general/curl.ts)
- [typescript/packages/core/src/commands/spec/builtins.ts](typescript/packages/core/src/commands/spec/builtins.ts)
- [typescript/packages/core/src/commands/spec/parser.test.ts](typescript/packages/core/src/commands/spec/parser.test.ts)
- [typescript/packages/core/src/commands/spec/parser.ts](typescript/packages/core/src/commands/spec/parser.ts)
- [typescript/packages/core/src/commands/spec/types.ts](typescript/packages/core/src/commands/spec/types.ts)
- [typescript/packages/core/src/workspace/executor/command.ts](typescript/packages/core/src/workspace/executor/command.ts)
- [typescript/packages/core/src/workspace/executor/command/cli.test.ts](typescript/packages/core/src/workspace/executor/command/cli.test.ts)
- [typescript/packages/core/src/workspace/executor/command/cli.ts](typescript/packages/core/src/workspace/executor/command/cli.ts)
- [typescript/packages/core/src/workspace/executor/command/flags.ts](typescript/packages/core/src/workspace/executor/command/flags.ts)
- [typescript/packages/core/src/workspace/grep_dash_e_pattern.test.ts](typescript/packages/core/src/workspace/grep_dash_e_pattern.test.ts)

</details>



Mirage treats its command catalog as a **Gesture** layer built on top of **Fingers** (primitive operations like `read`, `write`, and `readdir`). By decoupling commands from backend implementations, any command registered in the registry automatically works across all mounted resources without requiring resource-specific code.

## Purpose & Scope
This page provides a high-level architectural overview of Mirage's command registry, resolution pipelines, and specification grammars. 

For implementation details on specific command surfaces, refer to the following child pages:
- [Unix Builtins & Generic Binding](#2.3.1) — The generic/generic_bind adapter+factory pattern, per-resource command overrides, and implementations of core utilities (`cat`, `ls`, `tail`, `grep`, `rg`, `find`, `stat`, `awk`, `sed`, `diff`, `cp`, `mv`), formatting utilities, and cross-mount routing.
- [Built-in Git CLI](#2.3.2) — Mirage's independent git implementation over the VFS: object store, index, refs, verbs (`add`, `commit`, `checkout`, `switch`, `restore`, `rm`, `mv`, `tag`, `log`, `rev-parse`), gitlinks, unmerged paths, and mount-boundary safety.
- [CLI Framework & Bundled CLIs (gws, hf, gh, ntn, himalaya, slack)](#2.3.3) — The `CLISpec`/`CLIInvocation` grammar, `handleCli` dispatch, CLI doors, script-backed CLIs and runtimes, cache-drop semantics, and bundled provider CLIs.

Sources: [typescript/packages/core/src/workspace/executor/command.ts:145-170](), [typescript/packages/core/src/workspace/executor/command/cli.ts:15-35]()

---

## Command Dispatch & Resolution

When a command is executed via the Shell, it undergoes a multi-stage resolution process. The `handleCommand` function (TS) or `handle_command` (Python) acts as the entry point, resolving shell tokens into resolved `PathSpec` objects and dispatching them to the appropriate handler [typescript/packages/core/src/workspace/executor/command.ts:145-165](), [python/mirage/workspace/executor/command/command.py:146-153]().

### The Three-Tier Resolution Order
The `MountEntry` class maintains lookup tables for commands. For every command, the registry attempts to find a handler using the following priority:
1.  **Filetype-specific**: Handlers matched by file extension (e.g., a specialized `cat` for `.parquet` or `.json` files) [typescript/packages/core/src/workspace/mount/mount.ts:143-146]().
2.  **Resource-specific**: Handlers matched by the resource name (e.g., a `cat` optimized specifically for `S3Resource`) [typescript/packages/core/src/workspace/mount/mount.ts:147-148]().
3.  **General**: Resource-agnostic fallbacks that work across all resources by using standard "Finger" operations [typescript/packages/core/src/workspace/mount/mount.ts:149-150]().

### Multi-Resource (Cross-Mount) Dispatch
If a command involves paths from multiple different mounts (e.g., `cp /s3/file.txt /local/`), the system invokes cross-mount logic. The `handleCrossMount` function detects these boundaries and resolves the optimal transfer strategy [typescript/packages/core/src/workspace/executor/command.ts:39-40](), [python/mirage/commands/builtin/generic/crossmount/__init__.py:1-18]().

**Diagram: Command Execution Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLInput[""cat /s3/data/*.csv""]
    end

    subgraph "CodeEntitySpace"
        Parser["ShellParser"]
        HandleCmd["handleCommand() [typescript/packages/core/src/workspace/executor/command.ts:145-165]()"]
        Expand["resolveGlobs() [typescript/packages/core/src/workspace/expand/globs.ts:38-38]()"]
        PathSpec["PathSpec [typescript/packages/core/src/types.ts]"]
        Registry["MountRegistry [typescript/packages/core/src/workspace/mount/registry.ts]"]
    end

    NLInput --> Parser
    Parser --> HandleCmd
    HandleCmd --> Expand
    Expand --> PathSpec
    PathSpec --> Registry
```
Sources: [typescript/packages/core/src/workspace/executor/command.ts:145-170](), [typescript/packages/core/src/workspace/expand/globs.ts:38-38]()

---

## Command Specification (The "Grip")

A `CommandSpec` defines what a gesture is allowed to hold—its flags, options, and positional arguments. This specification is used by `parseCommand` to validate and type-cast shell arguments [python/mirage/commands/spec/parser.py:153-158](), [typescript/packages/core/src/commands/spec/parser.ts:120-126]().

### Specification Primitives
*   **`Option`**: Models CLI flags (e.g., `-v`, `-n 10`). Supports boolean, integer, string, and path values [python/mirage/commands/spec/types.py:109-148](), [typescript/packages/core/src/commands/spec/types.ts:119-150]().
*   **`Operand`**: Models positional arguments (`positional` for fixed targets, `rest` for variadic targets) [python/mirage/commands/spec/types.py:1-468](), [typescript/packages/core/src/commands/spec/types.ts:1-621]().
*   **`ValueType`**: Determines if a value is a raw string (`str`), a virtual path (`path`), or numeric [python/mirage/commands/spec/types.py:84-91](), [typescript/packages/core/src/commands/spec/types.ts:42-49]().

**Diagram: CLI / Builtin Parsing and Routing**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLIInput[""grep -n -e pat /a.txt""]
    end

    subgraph "CodeEntitySpace"
        ParseCommand["parseCommand() [typescript/packages/core/src/commands/spec/parser.ts:120-126]()"]
        CompiledSpec["CompiledSpec [typescript/packages/core/src/commands/spec/compile.ts]"]
        FlagView["FlagValue / FlagView [typescript/packages/core/src/commands/spec/types.ts]"]
    end

    CLIInput --> ParseCommand
    ParseCommand --> CompiledSpec
    CompiledSpec --> FlagView
```
Sources: [python/mirage/commands/spec/parser.py:153-158](), [typescript/packages/core/src/commands/spec/parser.ts:120-126]()

---

## Built-in Command Set & Child Pages

For deep dives into the command implementations, check out the specialized child pages:
1. [Unix Builtins & Generic Binding](#2.3.1)
2. [Built-in Git CLI](#2.3.2)
3. [CLI Framework & Bundled CLIs (gws, hf, gh, ntn, himalaya, slack)](#2.3.3)

Sources: [typescript/packages/core/src/workspace/executor/command.ts:1-170]()

---

# Page: Unix Builtins & Generic Binding

# Unix Builtins & Generic Binding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conformance/cases/grep.json](conformance/cases/grep.json)
- [integ/cross_commands.py](integ/cross_commands.py)
- [integ/cross_commands.ts](integ/cross_commands.ts)
- [integ/crossmount/pr/readfail.json](integ/crossmount/pr/readfail.json)
- [integ/unix/awk/match.json](integ/unix/awk/match.json)
- [integ/unix/date/d.json](integ/unix/date/d.json)
- [integ/unix/find/empty.json](integ/unix/find/empty.json)
- [integ/unix/find/roots.json](integ/unix/find/roots.json)
- [integ/unix/find/start.json](integ/unix/find/start.json)
- [integ/unix/grep/binary.json](integ/unix/grep/binary.json)
- [integ/unix/ln/flags.json](integ/unix/ln/flags.json)
- [integ/unix/ls/flags.json](integ/unix/ls/flags.json)
- [integ/unix/readfail/dir.json](integ/unix/readfail/dir.json)
- [integ/unix/rg/I.upper.json](integ/unix/rg/I.upper.json)
- [integ/unix/sym/ls.json](integ/unix/sym/ls.json)
- [integ/unix/sym/surface.json](integ/unix/sym/surface.json)
- [integ/unix/tail/f.json](integ/unix/tail/f.json)
- [python/mirage/agents/langchain/backend.py](python/mirage/agents/langchain/backend.py)
- [python/mirage/commands/builtin/discord/grep.py](python/mirage/commands/builtin/discord/grep.py)
- [python/mirage/commands/builtin/discord/head.py](python/mirage/commands/builtin/discord/head.py)
- [python/mirage/commands/builtin/find_parse.py](python/mirage/commands/builtin/find_parse.py)
- [python/mirage/commands/builtin/generic/awk.py](python/mirage/commands/builtin/generic/awk.py)
- [python/mirage/commands/builtin/generic/cp.py](python/mirage/commands/builtin/generic/cp.py)
- [python/mirage/commands/builtin/generic/crossmount/constants.py](python/mirage/commands/builtin/generic/crossmount/constants.py)
- [python/mirage/commands/builtin/generic/crossmount/detect.py](python/mirage/commands/builtin/generic/crossmount/detect.py)
- [python/mirage/commands/builtin/generic/crossmount/relay/mv.py](python/mirage/commands/builtin/generic/crossmount/relay/mv.py)
- [python/mirage/commands/builtin/generic/crossmount/relay/relay.py](python/mirage/commands/builtin/generic/crossmount/relay/relay.py)
- [python/mirage/commands/builtin/generic/crossmount/route.py](python/mirage/commands/builtin/generic/crossmount/route.py)
- [python/mirage/commands/builtin/generic/crossmount/stream/stream.py](python/mirage/commands/builtin/generic/crossmount/stream/stream.py)
- [python/mirage/commands/builtin/generic/crossmount/types.py](python/mirage/commands/builtin/generic/crossmount/types.py)
- [python/mirage/commands/builtin/generic/diff.py](python/mirage/commands/builtin/generic/diff.py)
- [python/mirage/commands/builtin/generic/file.py](python/mirage/commands/builtin/generic/file.py)
- [python/mirage/commands/builtin/generic/find.py](python/mirage/commands/builtin/generic/find.py)
- [python/mirage/commands/builtin/generic/grep.py](python/mirage/commands/builtin/generic/grep.py)
- [python/mirage/commands/builtin/generic/ls.py](python/mirage/commands/builtin/generic/ls.py)
- [python/mirage/commands/builtin/generic/mv.py](python/mirage/commands/builtin/generic/mv.py)
- [python/mirage/commands/builtin/generic/rg.py](python/mirage/commands/builtin/generic/rg.py)
- [python/mirage/commands/builtin/generic/stat.py](python/mirage/commands/builtin/generic/stat.py)
- [python/mirage/commands/builtin/generic/tail.py](python/mirage/commands/builtin/generic/tail.py)
- [python/mirage/commands/builtin/generic/tree.py](python/mirage/commands/builtin/generic/tree.py)
- [python/mirage/commands/builtin/generic/zgrep.py](python/mirage/commands/builtin/generic/zgrep.py)
- [python/mirage/commands/builtin/generic_bind/adapter.py](python/mirage/commands/builtin/generic_bind/adapter.py)
- [python/mirage/commands/builtin/generic_bind/builders/awk.py](python/mirage/commands/builtin/generic_bind/builders/awk.py)
- [python/mirage/commands/builtin/generic_bind/builders/find.py](python/mirage/commands/builtin/generic_bind/builders/find.py)
- [python/mirage/commands/builtin/generic_bind/builders/head.py](python/mirage/commands/builtin/generic_bind/builders/head.py)
- [python/mirage/commands/builtin/generic_bind/builders/sed.py](python/mirage/commands/builtin/generic_bind/builders/sed.py)
- [python/mirage/commands/builtin/generic_bind/builders/tail.py](python/mirage/commands/builtin/generic_bind/builders/tail.py)
- [python/mirage/commands/builtin/generic_bind/builders/wc.py](python/mirage/commands/builtin/generic_bind/builders/wc.py)
- [python/mirage/commands/builtin/generic_bind/factory.py](python/mirage/commands/builtin/generic_bind/factory.py)
- [python/mirage/commands/builtin/gmail/grep.py](python/mirage/commands/builtin/gmail/grep.py)
- [python/mirage/commands/builtin/grep_binary.py](python/mirage/commands/builtin/grep_binary.py)
- [python/mirage/commands/builtin/history/head.py](python/mirage/commands/builtin/history/head.py)
- [python/mirage/commands/builtin/lancedb/__init__.py](python/mirage/commands/builtin/lancedb/__init__.py)
- [python/mirage/commands/builtin/langfuse/grep.py](python/mirage/commands/builtin/langfuse/grep.py)
- [python/mirage/commands/builtin/mongodb/__init__.py](python/mirage/commands/builtin/mongodb/__init__.py)
- [python/mirage/commands/builtin/mongodb/grep.py](python/mirage/commands/builtin/mongodb/grep.py)
- [python/mirage/commands/builtin/mongodb/tail.py](python/mirage/commands/builtin/mongodb/tail.py)
- [python/mirage/commands/builtin/mongodb/wc.py](python/mirage/commands/builtin/mongodb/wc.py)
- [python/mirage/commands/builtin/postgres/__init__.py](python/mirage/commands/builtin/postgres/__init__.py)
- [python/mirage/commands/builtin/postgres/grep.py](python/mirage/commands/builtin/postgres/grep.py)
- [python/mirage/commands/builtin/postgres/head.py](python/mirage/commands/builtin/postgres/head.py)
- [python/mirage/commands/builtin/postgres/tail.py](python/mirage/commands/builtin/postgres/tail.py)
- [python/mirage/commands/builtin/postgres/wc.py](python/mirage/commands/builtin/postgres/wc.py)
- [python/mirage/commands/builtin/qdrant/__init__.py](python/mirage/commands/builtin/qdrant/__init__.py)
- [python/mirage/commands/builtin/slack/grep.py](python/mirage/commands/builtin/slack/grep.py)
- [python/mirage/commands/builtin/utils/formatting.py](python/mirage/commands/builtin/utils/formatting.py)
- [python/mirage/commands/builtin/utils/http.py](python/mirage/commands/builtin/utils/http.py)
- [python/mirage/commands/builtin/utils/operands.py](python/mirage/commands/builtin/utils/operands.py)
- [python/mirage/commands/builtin/utils/paths.py](python/mirage/commands/builtin/utils/paths.py)
- [python/mirage/commands/builtin/utils/strftime.py](python/mirage/commands/builtin/utils/strftime.py)
- [python/mirage/commands/builtin/utils/wrap.py](python/mirage/commands/builtin/utils/wrap.py)
- [python/mirage/commands/spec/builtin_specs/viewing.py](python/mirage/commands/spec/builtin_specs/viewing.py)
- [python/mirage/core/generic/__init__.py](python/mirage/core/generic/__init__.py)
- [python/mirage/core/generic/find.py](python/mirage/core/generic/find.py)
- [python/mirage/utils/errors.py](python/mirage/utils/errors.py)
- [python/mirage/workspace/dispatcher/dispatcher.py](python/mirage/workspace/dispatcher/dispatcher.py)
- [python/mirage/workspace/executor/builtins/links/ln.py](python/mirage/workspace/executor/builtins/links/ln.py)
- [python/mirage/workspace/executor/fanout.py](python/mirage/workspace/executor/fanout.py)
- [python/mirage/workspace/session/manager.py](python/mirage/workspace/session/manager.py)
- [python/tests/agents/langchain/test_backend.py](python/tests/agents/langchain/test_backend.py)
- [python/tests/commands/builtin/discord/test_grep_pushdown.py](python/tests/commands/builtin/discord/test_grep_pushdown.py)
- [python/tests/commands/builtin/gdrive/test_sed.py](python/tests/commands/builtin/gdrive/test_sed.py)
- [python/tests/commands/builtin/generic/test_awk.py](python/tests/commands/builtin/generic/test_awk.py)
- [python/tests/commands/builtin/generic/test_cp.py](python/tests/commands/builtin/generic/test_cp.py)
- [python/tests/commands/builtin/generic/test_find.py](python/tests/commands/builtin/generic/test_find.py)
- [python/tests/commands/builtin/generic/test_grep.py](python/tests/commands/builtin/generic/test_grep.py)
- [python/tests/commands/builtin/generic/test_ls.py](python/tests/commands/builtin/generic/test_ls.py)
- [python/tests/commands/builtin/generic/test_rg.py](python/tests/commands/builtin/generic/test_rg.py)
- [python/tests/commands/builtin/generic/test_stat.py](python/tests/commands/builtin/generic/test_stat.py)
- [python/tests/commands/builtin/generic/test_tail_multi.py](python/tests/commands/builtin/generic/test_tail_multi.py)
- [python/tests/commands/builtin/generic_bind/builders/test_find.py](python/tests/commands/builtin/generic_bind/builders/test_find.py)
- [python/tests/commands/builtin/generic_bind/test_adapter.py](python/tests/commands/builtin/generic_bind/test_adapter.py)
- [python/tests/commands/builtin/postgres/test_pushdown_glob.py](python/tests/commands/builtin/postgres/test_pushdown_glob.py)
- [python/tests/commands/builtin/test_find_parse.py](python/tests/commands/builtin/test_find_parse.py)
- [python/tests/commands/builtin/test_grep_binary.py](python/tests/commands/builtin/test_grep_binary.py)
- [python/tests/commands/builtin/test_net.py](python/tests/commands/builtin/test_net.py)
- [python/tests/commands/builtin/test_read_failure_exit.py](python/tests/commands/builtin/test_read_failure_exit.py)
- [python/tests/commands/builtin/utils/test_formatting.py](python/tests/commands/builtin/utils/test_formatting.py)
- [python/tests/commands/builtin/utils/test_http.py](python/tests/commands/builtin/utils/test_http.py)
- [python/tests/commands/builtin/utils/test_paths.py](python/tests/commands/builtin/utils/test_paths.py)
- [python/tests/commands/builtin/utils/test_strftime.py](python/tests/commands/builtin/utils/test_strftime.py)
- [python/tests/commands/builtin/utils/test_wrap.py](python/tests/commands/builtin/utils/test_wrap.py)
- [python/tests/commands/native/test_diff.py](python/tests/commands/native/test_diff.py)
- [python/tests/core/generic/test_find.py](python/tests/core/generic/test_find.py)
- [python/tests/utils/test_bre.py](python/tests/utils/test_bre.py)
- [python/tests/utils/test_errors.py](python/tests/utils/test_errors.py)
- [python/tests/workspace/dispatcher/test_dispatcher.py](python/tests/workspace/dispatcher/test_dispatcher.py)
- [python/tests/workspace/executor/builtins/links/test_links.py](python/tests/workspace/executor/builtins/links/test_links.py)
- [python/tests/workspace/executor/command/test_flags.py](python/tests/workspace/executor/command/test_flags.py)
- [python/tests/workspace/executor/test_fanout.py](python/tests/workspace/executor/test_fanout.py)
- [python/tests/workspace/session/test_manager.py](python/tests/workspace/session/test_manager.py)
- [python/tests/workspace/test_cross_mount_errors.py](python/tests/workspace/test_cross_mount_errors.py)
- [python/tests/workspace/test_path_axis.py](python/tests/workspace/test_path_axis.py)
- [spec/python/general/curl.json](spec/python/general/curl.json)
- [spec/typescript/browser/general/curl.json](spec/typescript/browser/general/curl.json)
- [spec/typescript/node/general/curl.json](spec/typescript/node/general/curl.json)
- [typescript/packages/agents/src/langchain/backend.ts](typescript/packages/agents/src/langchain/backend.ts)
- [typescript/packages/core/src/cache/context.test.ts](typescript/packages/core/src/cache/context.test.ts)
- [typescript/packages/core/src/commands/builtin/discord/grep.ts](typescript/packages/core/src/commands/builtin/discord/grep.ts)
- [typescript/packages/core/src/commands/builtin/discord/rg.ts](typescript/packages/core/src/commands/builtin/discord/rg.ts)
- [typescript/packages/core/src/commands/builtin/find_parse.ts](typescript/packages/core/src/commands/builtin/find_parse.ts)
- [typescript/packages/core/src/commands/builtin/gdrive/cut.test.ts](typescript/packages/core/src/commands/builtin/gdrive/cut.test.ts)
- [typescript/packages/core/src/commands/builtin/gdrive/sed.test.ts](typescript/packages/core/src/commands/builtin/gdrive/sed.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/awk.test.ts](typescript/packages/core/src/commands/builtin/generic/awk.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/awk.ts](typescript/packages/core/src/commands/builtin/generic/awk.ts)
- [typescript/packages/core/src/commands/builtin/generic/cp.test.ts](typescript/packages/core/src/commands/builtin/generic/cp.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/cp.ts](typescript/packages/core/src/commands/builtin/generic/cp.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/constants.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/constants.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/detect.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/detect.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/relay/mv.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/relay/mv.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/relay/relay.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/relay/relay.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/route.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/route.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/stream/stream.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/stream/stream.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/types.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/types.ts)
- [typescript/packages/core/src/commands/builtin/generic/diff.ts](typescript/packages/core/src/commands/builtin/generic/diff.ts)
- [typescript/packages/core/src/commands/builtin/generic/file.ts](typescript/packages/core/src/commands/builtin/generic/file.ts)
- [typescript/packages/core/src/commands/builtin/generic/find.test.ts](typescript/packages/core/src/commands/builtin/generic/find.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/find.ts](typescript/packages/core/src/commands/builtin/generic/find.ts)
- [typescript/packages/core/src/commands/builtin/generic/grep.ts](typescript/packages/core/src/commands/builtin/generic/grep.ts)
- [typescript/packages/core/src/commands/builtin/generic/grep_count.test.ts](typescript/packages/core/src/commands/builtin/generic/grep_count.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/grep_warnings.test.ts](typescript/packages/core/src/commands/builtin/generic/grep_warnings.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/ls.test.ts](typescript/packages/core/src/commands/builtin/generic/ls.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/ls.ts](typescript/packages/core/src/commands/builtin/generic/ls.ts)
- [typescript/packages/core/src/commands/builtin/generic/mv.test.ts](typescript/packages/core/src/commands/builtin/generic/mv.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/mv.ts](typescript/packages/core/src/commands/builtin/generic/mv.ts)
- [typescript/packages/core/src/commands/builtin/generic/rg.ts](typescript/packages/core/src/commands/builtin/generic/rg.ts)
- [typescript/packages/core/src/commands/builtin/generic/rg_multipath.test.ts](typescript/packages/core/src/commands/builtin/generic/rg_multipath.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/stat.test.ts](typescript/packages/core/src/commands/builtin/generic/stat.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/stat.ts](typescript/packages/core/src/commands/builtin/generic/stat.ts)
- [typescript/packages/core/src/commands/builtin/generic/tail.test.ts](typescript/packages/core/src/commands/builtin/generic/tail.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/tail.ts](typescript/packages/core/src/commands/builtin/generic/tail.ts)
- [typescript/packages/core/src/commands/builtin/generic/tree.test.ts](typescript/packages/core/src/commands/builtin/generic/tree.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/tree.ts](typescript/packages/core/src/commands/builtin/generic/tree.ts)
- [typescript/packages/core/src/commands/builtin/generic/zgrep.ts](typescript/packages/core/src/commands/builtin/generic/zgrep.ts)
- [typescript/packages/core/src/commands/builtin/generic_bind/adapter.test.ts](typescript/packages/core/src/commands/builtin/generic_bind/adapter.test.ts)
- [typescript/packages/core/src/commands/builtin/generic_bind/adapter.ts](typescript/packages/core/src/commands/builtin/generic_bind/adapter.ts)
- [typescript/packages/core/src/commands/builtin/generic_bind/builders/find.ts](typescript/packages/core/src/commands/builtin/generic_bind/builders/find.ts)
- [typescript/packages/core/src/commands/builtin/generic_bind/factory.ts](typescript/packages/core/src/commands/builtin/generic_bind/factory.ts)
- [typescript/packages/core/src/commands/builtin/gmail/grep.ts](typescript/packages/core/src/commands/builtin/gmail/grep.ts)
- [typescript/packages/core/src/commands/builtin/gmail/rg.ts](typescript/packages/core/src/commands/builtin/gmail/rg.ts)
- [typescript/packages/core/src/commands/builtin/grep_binary.test.ts](typescript/packages/core/src/commands/builtin/grep_binary.test.ts)
- [typescript/packages/core/src/commands/builtin/grep_binary.ts](typescript/packages/core/src/commands/builtin/grep_binary.ts)
- [typescript/packages/core/src/commands/builtin/langfuse/grep.ts](typescript/packages/core/src/commands/builtin/langfuse/grep.ts)
- [typescript/packages/core/src/commands/builtin/mongodb/grep.ts](typescript/packages/core/src/commands/builtin/mongodb/grep.ts)
- [typescript/packages/core/src/commands/builtin/mongodb/tail.test.ts](typescript/packages/core/src/commands/builtin/mongodb/tail.test.ts)
- [typescript/packages/core/src/commands/builtin/mongodb/tail.ts](typescript/packages/core/src/commands/builtin/mongodb/tail.ts)
- [typescript/packages/core/src/commands/builtin/postgres/grep.ts](typescript/packages/core/src/commands/builtin/postgres/grep.ts)
- [typescript/packages/core/src/commands/builtin/postgres/tail.test.ts](typescript/packages/core/src/commands/builtin/postgres/tail.test.ts)
- [typescript/packages/core/src/commands/builtin/postgres/tail.ts](typescript/packages/core/src/commands/builtin/postgres/tail.ts)
- [typescript/packages/core/src/commands/builtin/ram/ls.test.ts](typescript/packages/core/src/commands/builtin/ram/ls.test.ts)
- [typescript/packages/core/src/commands/builtin/ram/rg.test.ts](typescript/packages/core/src/commands/builtin/ram/rg.test.ts)
- [typescript/packages/core/src/commands/builtin/read_failure_exit.test.ts](typescript/packages/core/src/commands/builtin/read_failure_exit.test.ts)
- [typescript/packages/core/src/commands/builtin/slack/grep.ts](typescript/packages/core/src/commands/builtin/slack/grep.ts)
- [typescript/packages/core/src/commands/builtin/slack/rg.ts](typescript/packages/core/src/commands/builtin/slack/rg.ts)
- [typescript/packages/core/src/commands/builtin/slack/search_pushdown_fallback.test.ts](typescript/packages/core/src/commands/builtin/slack/search_pushdown_fallback.test.ts)
- [typescript/packages/core/src/commands/builtin/utils/copy.ts](typescript/packages/core/src/commands/builtin/utils/copy.ts)
- [typescript/packages/core/src/commands/builtin/utils/formatting.ts](typescript/packages/core/src/commands/builtin/utils/formatting.ts)
- [typescript/packages/core/src/commands/builtin/utils/http.test.ts](typescript/packages/core/src/commands/builtin/utils/http.test.ts)
- [typescript/packages/core/src/commands/builtin/utils/http.ts](typescript/packages/core/src/commands/builtin/utils/http.ts)
- [typescript/packages/core/src/commands/builtin/utils/operands.test.ts](typescript/packages/core/src/commands/builtin/utils/operands.test.ts)
- [typescript/packages/core/src/commands/builtin/utils/operands.ts](typescript/packages/core/src/commands/builtin/utils/operands.ts)
- [typescript/packages/core/src/commands/builtin/utils/strftime.test.ts](typescript/packages/core/src/commands/builtin/utils/strftime.test.ts)
- [typescript/packages/core/src/commands/builtin/utils/strftime.ts](typescript/packages/core/src/commands/builtin/utils/strftime.ts)
- [typescript/packages/core/src/core/generic/find.test.ts](typescript/packages/core/src/core/generic/find.test.ts)
- [typescript/packages/core/src/core/generic/find.ts](typescript/packages/core/src/core/generic/find.ts)
- [typescript/packages/core/src/core/lancedb/find.test.ts](typescript/packages/core/src/core/lancedb/find.test.ts)
- [typescript/packages/core/src/utils/bre.test.ts](typescript/packages/core/src/utils/bre.test.ts)
- [typescript/packages/core/src/utils/bre.ts](typescript/packages/core/src/utils/bre.ts)
- [typescript/packages/core/src/utils/errors.test.ts](typescript/packages/core/src/utils/errors.test.ts)
- [typescript/packages/core/src/utils/errors.ts](typescript/packages/core/src/utils/errors.ts)
- [typescript/packages/core/src/workspace/dispatcher/dispatcher.test.ts](typescript/packages/core/src/workspace/dispatcher/dispatcher.test.ts)
- [typescript/packages/core/src/workspace/dispatcher/dispatcher.ts](typescript/packages/core/src/workspace/dispatcher/dispatcher.ts)
- [typescript/packages/core/src/workspace/executor/builtins/links/links.test.ts](typescript/packages/core/src/workspace/executor/builtins/links/links.test.ts)
- [typescript/packages/core/src/workspace/executor/builtins/links/ln.ts](typescript/packages/core/src/workspace/executor/builtins/links/ln.ts)
- [typescript/packages/core/src/workspace/executor/command/flags.test.ts](typescript/packages/core/src/workspace/executor/command/flags.test.ts)
- [typescript/packages/core/src/workspace/executor/cross_mount.test.ts](typescript/packages/core/src/workspace/executor/cross_mount.test.ts)
- [typescript/packages/core/src/workspace/executor/cross_mount.ts](typescript/packages/core/src/workspace/executor/cross_mount.ts)
- [typescript/packages/core/src/workspace/executor/fanout.test.ts](typescript/packages/core/src/workspace/executor/fanout.test.ts)
- [typescript/packages/core/src/workspace/executor/fanout.ts](typescript/packages/core/src/workspace/executor/fanout.ts)
- [typescript/packages/core/src/workspace/path_axis.test.ts](typescript/packages/core/src/workspace/path_axis.test.ts)
- [typescript/packages/core/src/workspace/session/manager.test.ts](typescript/packages/core/src/workspace/session/manager.test.ts)
- [typescript/packages/core/src/workspace/session/manager.ts](typescript/packages/core/src/workspace/session/manager.ts)
- [typescript/packages/node/src/commands/builtin/email/rg.ts](typescript/packages/node/src/commands/builtin/email/rg.ts)
- [typescript/packages/node/src/commands/native_diff.test.ts](typescript/packages/node/src/commands/native_diff.test.ts)

</details>



### Purpose & Scope
This page details Mirage's implementation of standard Unix-like built-in commands (`cat`, `ls`, `tail`, `grep`, `rg`, `find`, `stat`, `awk`, `sed`, `diff`, `cp`, `mv`) and the architectural mechanisms that bind them to heterogeneous backend resources. It covers the generic/generic-bind adapter and factory pattern, per-resource overrides, cross-mount routing, GNU formatting utilities, and error-handling compatibility layers.

---

## 1. The Generic/Generic-Bind Architecture (Adapter & Factory Pattern)

Mirage decouples Unix command execution logic from resource-specific storage mechanics through an adapter-and-factory pattern. Commands are written as pure functions operating over a standardized command input/output interface (`CommandIO`), while resource backends supply bound adapters implementing these operations.

The adapter layer wraps low-level storage primitives with uniform filesystem semantic guards:
- **Directory Guards (`withDirGuard`)**: Intercepts directory reads/writes on file-only slots and raises appropriate POSIX errors like `EISDIR` (`[typescript/packages/core/src/commands/builtin/generic_bind/adapter.ts:22-32]`, `[python/mirage/commands/builtin/generic_bind/adapter.py:16-40]`).
- **Hidden-Path Guards (`withHiddenGuard`)**: Filters out paths flagged as hidden or restricted by session policies.
- **Abort Guards (`withAbortGuard`)**: Connects operations to workspace abort signals (`[typescript/packages/core/src/commands/builtin/generic_bind/adapter.ts:28]()`).
- **Policy Guards (`withPolicyGuard`)**: Enforces pre- and post-op admission control policies before dispatching bytes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["Agent Shell Command"]
    end

    subgraph "Code Entity Space"
        UserCmd --> Reg["CommandRegistry"]
        Reg --> Factory["makeGenericCommand (factory.ts)"]
        Factory --> Adapter["CommandIO Adapter (adapter.ts)"]
        Adapter --> Guards["withDirGuard / withHiddenGuard / withPolicyGuard"]
        Guards --> Acc["Accessor / BaseResource"]
    end
```
*Sources: `[typescript/packages/core/src/commands/builtin/generic_bind/adapter.ts:15-188]`, `[python/mirage/commands/builtin/generic_bind/adapter.py:55-205]`*

### Command IO Interface
The `CommandIO` interface defines the structural contract expected by generic command builders:

| Field / Operation | Type / Signature | Description |
| :--- | :--- | :--- |
| `readdir` | `ReaddirOp<A>` | Lists directory contents. |
| `readBytes` | `ReadBytesOp<A>` | Reads full object payload into memory. |
| `readRange` | `(accessor, path, index, offset, size) => Promise<Uint8Array>` | Optional byte window reader (falls back to whole file slice). |
| `readStream` | `ReadStreamOp<A>` | Streams object content asynchronously. |
| `stat` | `StatOp<A>` | Retrieves `FileStat` metadata for a path. |
| `write` / `append` | `WriteOp<A>` | Modifies or appends data to files. |

*Sources: `[typescript/packages/core/src/commands/builtin/generic_bind/adapter.ts:148-186]`, `[python/mirage/commands/builtin/generic_bind/adapter.py:55-205]`*

---

## 2. Per-Resource Command Overrides & Cross-Mount Routing

While the generic binding system provides fallbacks for any resource via basic VFS primitives (`readdir`, `readStream`, `stat`), specific resources can override command implementations for performance or API push-down (e.g., executing server-side searches or native bulk operations).

When executing cross-mount commands, Mirage coordinates resolution via glob expanders and namespace traversal:
- **Glob Resolution (`makeResolveGlob`)**: Resolves wildcards across mount boundaries using resource-specific directory listings and owed child mount definitions (`[typescript/packages/core/src/commands/builtin/generic_bind/adapter.ts:127-136]`).
- **Fan-out Execution**: Commands like `grep` and `find` collect targets from multiple mounts, invoking the appropriate adapter per path segment while preserving uniform `IOResult` exit codes and output channels.

```mermaid
graph TD
    subgraph "Natural Language Space"
        CrossQuery["Cross-Mount Search / Glob"]
    end

    subgraph "Code Entity Space"
        CrossQuery --> Glob["makeResolveGlob (adapter.ts)"]
        Glob --> Readdir["ReaddirOp"]
        Glob --> ChildMounts["ChildMounts Registry"]
        ChildMounts --> Dispatcher["Dispatcher (dispatcher.ts)"]
        Dispatcher --> TargetResource["Resource Accessor"]
    end
```
*Sources: `[typescript/packages/core/src/commands/builtin/generic_bind/adapter.ts:127-136]`, `[typescript/packages/core/src/workspace/dispatcher/dispatcher.ts:153-175]`*

---

## 3. Implementations of Core Unix Builtins

Mirage provides feature-complete implementations of standard coreutils. Each builtin mimics GNU option parsing, exit codes, and error messages.

### Grep & Ripgrep (`grep`, `rg`)
The generic grep engine handles pattern compilation (`compilePattern`), flag processing (`parseFlags`), binary file handling (`binaryMode`), and context line collection (`-A`, `-B`, `-C`).
- **Flag Parsing**: Processes options such as `-i`, `-v`, `-n`, `-c`, `-w`, `-F`, `-E`, and `-m` (`[typescript/packages/core/src/commands/builtin/generic/grep.ts:92-128]`, `[python/mirage/commands/builtin/grep.py:95-137]`).
- **Stream Guarding**: Wraps file streams with cache-aware bound readers (`cacheAwareStream`) to optimize repeated searches (`[typescript/packages/core/src/commands/builtin/generic/grep.ts:148-149]`, `[python/mirage/commands/builtin/generic/grep.py:151-153]`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        GrepCmd["grep -rn pattern /path"]
    end

    subgraph "Code Entity Space"
        GrepCmd --> GrepGeneric["grepGeneric (grep.ts)"]
        GrepGeneric --> ParseFlags["parseFlags (FlagView)"]
        GrepGeneric --> ResolvePat["resolvePattern / compilePattern"]
        GrepGeneric --> CacheStream["cacheAwareStream"]
        CacheStream --> IORes["IOResult (exitCode / stderr)"]
    end
```
*Sources: `[typescript/packages/core/src/commands/builtin/generic/grep.ts:39-181]`, `[python/mirage/commands/builtin/grep.py:32-167]`*

### Tail (`tail`)
Supports line/byte counts (`-n`, `-c`), multi-file headers, and follow mode (`-f`, `-F`, `--retry`) with configurable sleep intervals (`-s`).
- **Follow & CatchUp**: Polls remote files via `stat` and reads incremental byte ranges using `readRange` or full-stream fallback (`[typescript/packages/core/src/commands/builtin/generic/tail.ts:116-139]`, `[python/mirage/commands/builtin/generic/tail.py:61-122]`).

### Listing (`ls`)
Implements recursive walks (`-R`), long-format attributes (`-l`), sorting (`-t`, `-S`), class suffixes (`-F`), and hyperlinks (`--hyperlink`) (`[typescript/packages/core/src/commands/builtin/generic/ls.ts:57-89]`, `[python/mirage/commands/builtin/generic/ls.py]`).

### Other Builtins
- **`cat` / `stat` / `awk` / `sed` / `diff`**: Stream-oriented file processors utilizing memory-mapped buffers and cache-through iterators.
- **`cp` / `mv`**: High-performance copy and rename operations supporting directory trees, metadata preservation, and inter-mount transfers.
- **`find`**: Filter-based traversal engine supporting `-name`, `-type`, `-size`, and custom execution callbacks.

*Sources: `[typescript/packages/core/src/commands/builtin/generic/tail.ts:42-169]`, `[typescript/packages/core/src/commands/builtin/generic/ls.ts:57-952]`, `[python/mirage/commands/builtin/generic/tail.py:28-122]`*

---

## 4. Formatting Utilities & GNU Parity

To ensure agent outputs match standard expectations, Mirage includes robust formatting modules:
- **`strftime`**: Implements GNU `date` and `ls` format directives, including extensions like `%q` (quarter) and `%N` (nanoseconds) with precise flag, width, and timezone padding rules (`[typescript/packages/core/src/commands/builtin/utils/strftime.ts:62-195]`).
- **Error Translation**: Translates VFS and access errors into GNU-compatible error strings (`fsStrerror`, `gnuStrerror`) (`[typescript/packages/core/src/commands/builtin/generic/grep.ts:88-90]`, `[typescript/packages/core/src/commands/builtin/generic/ls.ts:102-107]`).

| Utility Module | Key Functions / Classes | Purpose |
| :--- | :--- | :--- |
| `strftime.ts` | `strftime()`, `isoWeekParts()` | GNU-compliant date/time formatting. |
| `formatting.ts` | `formatLsLong()`, `parseBlockSize()` | Column layout and human-readable size rendering. |
| `identity.ts` | `identityOf()` | User/Group ID resolution for `ls -l`. |

*Sources: `[typescript/packages/core/src/commands/builtin/utils/strftime.ts:62-195]`, `[typescript/packages/core/src/commands/builtin/generic/ls.ts:22-30]`*

---

# Page: Built-in Git CLI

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

# Page: CLI Framework & Bundled CLIs (gws, hf, gh, ntn, himalaya, slack)

# CLI Framework & Bundled CLIs (gws, hf, gh, ntn, himalaya, slack)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/setup/cli/discord.mdx](docs/home/setup/cli/discord.mdx)
- [docs/home/setup/cli/gh.mdx](docs/home/setup/cli/gh.mdx)
- [docs/home/setup/cli/git.mdx](docs/home/setup/cli/git.mdx)
- [docs/home/setup/cli/gws.mdx](docs/home/setup/cli/gws.mdx)
- [docs/home/setup/cli/hf.mdx](docs/home/setup/cli/hf.mdx)
- [docs/home/setup/cli/himalaya.mdx](docs/home/setup/cli/himalaya.mdx)
- [docs/home/setup/cli/linear.mdx](docs/home/setup/cli/linear.mdx)
- [docs/home/setup/cli/ntn.mdx](docs/home/setup/cli/ntn.mdx)
- [docs/home/setup/cli/slack.mdx](docs/home/setup/cli/slack.mdx)
- [docs/home/setup/clis.mdx](docs/home/setup/clis.mdx)
- [docs/home/setup/resources.mdx](docs/home/setup/resources.mdx)
- [docs/home/setup/runtime/python.mdx](docs/home/setup/runtime/python.mdx)
- [docs/home/setup/runtime/sandbox/ssh.mdx](docs/home/setup/runtime/sandbox/ssh.mdx)
- [docs/python/cli/gws.mdx](docs/python/cli/gws.mdx)
- [docs/python/cli/hf.mdx](docs/python/cli/hf.mdx)
- [docs/python/cli/index.mdx](docs/python/cli/index.mdx)
- [docs/typescript/cli/gws.mdx](docs/typescript/cli/gws.mdx)
- [docs/typescript/cli/hf.mdx](docs/typescript/cli/hf.mdx)
- [docs/typescript/cli/index.mdx](docs/typescript/cli/index.mdx)
- [docs/typescript/setup/hf_datasets.mdx](docs/typescript/setup/hf_datasets.mdx)
- [docs/typescript/setup/hf_models.mdx](docs/typescript/setup/hf_models.mdx)
- [docs/typescript/setup/hf_spaces.mdx](docs/typescript/setup/hf_spaces.mdx)
- [examples/python/cli/pager.py](examples/python/cli/pager.py)
- [examples/typescript/cli/pager.ts](examples/typescript/cli/pager.ts)
- [integ/cli/gws.json](integ/cli/gws.json)
- [integ/cli/himalaya.json](integ/cli/himalaya.json)
- [integ/fixtures/hf-cards/data-a/README.md](integ/fixtures/hf-cards/data-a/README.md)
- [integ/fixtures/hf-cards/data-a/rows.csv](integ/fixtures/hf-cards/data-a/rows.csv)
- [integ/fixtures/hf-cards/data-b/README.md](integ/fixtures/hf-cards/data-b/README.md)
- [integ/fixtures/hf-cards/data-b/rows.csv](integ/fixtures/hf-cards/data-b/rows.csv)
- [integ/fixtures/hf-cards/model-a/README.md](integ/fixtures/hf-cards/model-a/README.md)
- [integ/fixtures/hf-cards/model-a/config.json](integ/fixtures/hf-cards/model-a/config.json)
- [integ/fixtures/hf-hub/v1.json](integ/fixtures/hf-hub/v1.json)
- [integ/fixtures/hf-mcp/README.md](integ/fixtures/hf-mcp/README.md)
- [integ/fixtures/hf-mcp/tools.json](integ/fixtures/hf-mcp/tools.json)
- [integ/prisma/hf_hub.prisma](integ/prisma/hf_hub.prisma)
- [integ/resources/email/basic.json](integ/resources/email/basic.json)
- [integ/resources/hf_hub/repo.json](integ/resources/hf_hub/repo.json)
- [integ/server/gws/calendar/event.ts](integ/server/gws/calendar/event.ts)
- [integ/server/gws/calendar/routes.ts](integ/server/gws/calendar/routes.ts)
- [integ/server/gws/calendar/zone.ts](integ/server/gws/calendar/zone.ts)
- [integ/server/gws/docs/body.ts](integ/server/gws/docs/body.ts)
- [integ/server/gws/seed.ts](integ/server/gws/seed.ts)
- [integ/server/gws/selftest.ts](integ/server/gws/selftest.ts)
- [integ/server/gws/wire/reply.ts](integ/server/gws/wire/reply.ts)
- [integ/server/hf_hub/capture.ts](integ/server/hf_hub/capture.ts)
- [integ/server/hf_hub/card.ts](integ/server/hf_hub/card.ts)
- [integ/server/hf_hub/fake.ts](integ/server/hf_hub/fake.ts)
- [integ/server/hf_hub/mcp.ts](integ/server/hf_hub/mcp.ts)
- [integ/server/hf_hub/render.ts](integ/server/hf_hub/render.ts)
- [integ/server/hf_hub/routes.ts](integ/server/hf_hub/routes.ts)
- [integ/server/hf_hub/selftest.ts](integ/server/hf_hub/selftest.ts)
- [integ/server/hf_hub/store.ts](integ/server/hf_hub/store.ts)
- [integ/server/hf_hub/wire.ts](integ/server/hf_hub/wire.ts)
- [integ/truth/custom_cli.json](integ/truth/custom_cli.json)
- [python/mirage/commands/builtin/email/grep.py](python/mirage/commands/builtin/email/grep.py)
- [python/mirage/commands/builtin/grep_pushdown.py](python/mirage/commands/builtin/grep_pushdown.py)
- [python/mirage/commands/cli/__init__.py](python/mirage/commands/cli/__init__.py)
- [python/mirage/commands/cli/builtin/discord/__init__.py](python/mirage/commands/cli/builtin/discord/__init__.py)
- [python/mirage/commands/cli/builtin/git/diff.py](python/mirage/commands/cli/builtin/git/diff.py)
- [python/mirage/commands/cli/builtin/git/log.py](python/mirage/commands/cli/builtin/git/log.py)
- [python/mirage/commands/cli/builtin/git/show.py](python/mirage/commands/cli/builtin/git/show.py)
- [python/mirage/commands/cli/builtin/gws/__init__.py](python/mirage/commands/cli/builtin/gws/__init__.py)
- [python/mirage/commands/cli/builtin/gws/docs/write.py](python/mirage/commands/cli/builtin/gws/docs/write.py)
- [python/mirage/commands/cli/builtin/himalaya/__init__.py](python/mirage/commands/cli/builtin/himalaya/__init__.py)
- [python/mirage/commands/cli/builtin/himalaya/util.py](python/mirage/commands/cli/builtin/himalaya/util.py)
- [python/mirage/commands/cli/builtin/linear/__init__.py](python/mirage/commands/cli/builtin/linear/__init__.py)
- [python/mirage/commands/cli/builtin/ntn/__init__.py](python/mirage/commands/cli/builtin/ntn/__init__.py)
- [python/mirage/commands/cli/builtin/slack/__init__.py](python/mirage/commands/cli/builtin/slack/__init__.py)
- [python/mirage/commands/cli/compile.py](python/mirage/commands/cli/compile.py)
- [python/mirage/commands/cli/types.py](python/mirage/commands/cli/types.py)
- [python/mirage/commands/spec/compile.py](python/mirage/commands/spec/compile.py)
- [python/mirage/core/gdocs/read.py](python/mirage/core/gdocs/read.py)
- [python/mirage/core/gdocs/write.py](python/mirage/core/gdocs/write.py)
- [python/mirage/ops/types.py](python/mirage/ops/types.py)
- [python/mirage/resource/gdocs/prompt.py](python/mirage/resource/gdocs/prompt.py)
- [python/mirage/workspace/cli/registry.py](python/mirage/workspace/cli/registry.py)
- [python/tests/commands/builtin/email/test_grep.py](python/tests/commands/builtin/email/test_grep.py)
- [python/tests/commands/builtin/test_grep_pushdown.py](python/tests/commands/builtin/test_grep_pushdown.py)
- [python/tests/commands/cli/builtin/discord/test_tree.py](python/tests/commands/cli/builtin/discord/test_tree.py)
- [python/tests/commands/cli/builtin/gws/test_tree.py](python/tests/commands/cli/builtin/gws/test_tree.py)
- [python/tests/commands/cli/builtin/himalaya/test_tree.py](python/tests/commands/cli/builtin/himalaya/test_tree.py)
- [python/tests/commands/cli/builtin/linear/test_tree.py](python/tests/commands/cli/builtin/linear/test_tree.py)
- [python/tests/commands/cli/builtin/ntn/test_tree.py](python/tests/commands/cli/builtin/ntn/test_tree.py)
- [python/tests/commands/cli/test_compile.py](python/tests/commands/cli/test_compile.py)
- [python/tests/commands/spec/test_compile.py](python/tests/commands/spec/test_compile.py)
- [python/tests/core/gdocs/test_read.py](python/tests/core/gdocs/test_read.py)
- [python/tests/core/gdocs/test_write.py](python/tests/core/gdocs/test_write.py)
- [python/tests/resource/gdocs/test_prompt.py](python/tests/resource/gdocs/test_prompt.py)
- [scripts/check_docs_frontmatter.py](scripts/check_docs_frontmatter.py)
- [typescript/packages/core/src/commands/builtin/grep_pushdown.test.ts](typescript/packages/core/src/commands/builtin/grep_pushdown.test.ts)
- [typescript/packages/core/src/commands/builtin/grep_pushdown.ts](typescript/packages/core/src/commands/builtin/grep_pushdown.ts)
- [typescript/packages/core/src/commands/cli/builtin/gws/docs/write.ts](typescript/packages/core/src/commands/cli/builtin/gws/docs/write.ts)
- [typescript/packages/core/src/commands/cli/builtin/gws/gws.test.ts](typescript/packages/core/src/commands/cli/builtin/gws/gws.test.ts)
- [typescript/packages/core/src/commands/cli/builtin/gws/index.ts](typescript/packages/core/src/commands/cli/builtin/gws/index.ts)
- [typescript/packages/core/src/commands/cli/builtin/ntn/index.ts](typescript/packages/core/src/commands/cli/builtin/ntn/index.ts)
- [typescript/packages/core/src/commands/cli/types.test.ts](typescript/packages/core/src/commands/cli/types.test.ts)
- [typescript/packages/core/src/commands/cli/types.ts](typescript/packages/core/src/commands/cli/types.ts)
- [typescript/packages/core/src/commands/spec/compile.test.ts](typescript/packages/core/src/commands/spec/compile.test.ts)
- [typescript/packages/core/src/commands/spec/compile.ts](typescript/packages/core/src/commands/spec/compile.ts)
- [typescript/packages/core/src/commands/spec/types.test.ts](typescript/packages/core/src/commands/spec/types.test.ts)
- [typescript/packages/core/src/core/gdocs/read.test.ts](typescript/packages/core/src/core/gdocs/read.test.ts)
- [typescript/packages/core/src/core/gdocs/read.ts](typescript/packages/core/src/core/gdocs/read.ts)
- [typescript/packages/core/src/ops/types.ts](typescript/packages/core/src/ops/types.ts)
- [typescript/packages/core/src/resource/gdocs/prompt.ts](typescript/packages/core/src/resource/gdocs/prompt.ts)
- [typescript/packages/core/src/workspace/cli/registry.ts](typescript/packages/core/src/workspace/cli/registry.ts)
- [typescript/packages/node/src/commands/builtin/email/grep.test.ts](typescript/packages/node/src/commands/builtin/email/grep.test.ts)
- [typescript/packages/node/src/commands/builtin/email/grep.ts](typescript/packages/node/src/commands/builtin/email/grep.ts)
- [typescript/packages/node/src/commands/cli/builtin/himalaya/himalaya.test.ts](typescript/packages/node/src/commands/cli/builtin/himalaya/himalaya.test.ts)
- [typescript/packages/node/src/commands/cli/builtin/himalaya/index.ts](typescript/packages/node/src/commands/cli/builtin/himalaya/index.ts)
- [typescript/packages/node/src/commands/cli/builtin/himalaya/util.ts](typescript/packages/node/src/commands/cli/builtin/himalaya/util.ts)

</details>



## Purpose and Scope

This section documents Mirage's CLI framework, covering the `CLISpec` and `CLIInvocation` grammar, command resolution and dispatch via `handleCli`, execution runtimes, cache-drop semantics, and the suite of bundled provider CLIs (`gws`, `hf`, `gh`, `ntn`, `himalaya`, and `slack`). It also explains how to register custom tool CLIs within a `Workspace`.

---

## 1. The `CLISpec` and `CLIInvocation` Grammar

The Mirage CLI framework models hierarchical command-line interfaces as declarative specification trees using `CLISpec`, while runtime executions are encapsulated in `CLIInvocation` objects.

* `CLISpec` defines a command or subcommand node, including its name, description, associated configuration validation schema (`configModel`), positional operands (`Operand`), option flags (`Option`), subcommands, write-mutating flags (`write`), and execution callback (`fn`) [examples/typescript/cli/pager.ts:17-127]().
* `CLIInvocation` provides the parsed runtime context passed to command handlers, carrying validated configuration (`inv.config`), positional arguments (`inv.texts`), path operands (`inv.paths`), parsed flags (`inv.flags`), environment variables (`inv.env`), and standard input streams (`inv.stdin`) [examples/typescript/cli/pager.ts:51-55]().

```mermaid
graph TD
    A["Workspace"] -->|"registerCli()"| B["CLISpec (Root: e.g., pager)"]
    B --> C["CLISpec (Subcommand: list)"]
    B --> D["CLISpec (Subcommand: ack)"]
    D --> E["Operand: INCIDENT_ID"]
    D --> F["Option: --by"]
    
    classDef default stroke:#000,fill:none;
```
*Title: CLI Specification Hierarchy*

**Sources:** `examples/typescript/cli/pager.ts:17-127`, `typescript/packages/core/src/commands/cli/types.ts:1-50` [typescript/packages/core/src/commands/cli/types.ts:1-50]()

---

## 2. Execution, Dispatch (`handleCli`), and CLI Doors

When a user or agent executes a command in the shell shell pipeline, the workspace consults its registered CLI registry. 

1. **Resolution**: The head word of the command line matches a registered CLI spec (e.g., `pager-eng`, `gws`) [examples/typescript/cli/pager.ts:142-143]().
2. **Parsing & Validation**: Arguments are parsed against the subcommand's `CLISpec` definition (checking required `Operand` rules and `Option` types). Configuration schemas (such as Zod models in TypeScript or Pydantic models in Python) validate installed credentials or tenant properties [examples/typescript/cli/pager.ts:29-30]().
3. **Dispatch**: `handleCli` invokes the leaf handler function (`fn`), passing the `CLIInvocation` structure [examples/typescript/cli/pager.ts:51-77]().
4. **Cache-Drop Semantics**: If a CLI verb performs a mutation (indicated by `write: true` on the `CLISpec`), downstream resource caches or VFS directory listings associated with mounted providers are automatically invalidated or marked for refresh, ensuring consistency between tool-driven API modifications and virtual filesystem views.

```mermaid
graph TD
    A["Workspace Execute"] --> B["Shell Parser"]
    B --> C["handleCli Dispatcher"]
    C --> D["CLISpec Tree Walk"]
    D --> E["Config Validation"]
    E --> F["Handler Execution (fn)"]
    F --> G{{"Write Mutating?"}}
    G -->|Yes| H["Trigger Cache-Drop / Invalidation"]
    G -->|No| I["Return IOResult"]
    H --> I

    classDef default stroke:#000,fill:none;
```
*Title: CLI Dispatch and Execution Pipeline*

**Sources:** `examples/typescript/cli/pager.ts:51-127`, `typescript/packages/core/src/commands/cli/types.ts:10-80` [typescript/packages/core/src/commands/cli/types.ts:10-80]()

---

## 3. Script-Backed CLIs and Runtimes

Beyond pure native handler functions, Mirage supports script-backed and external runtime CLIs. These allow sandboxed interpreters or subprocess boundaries to execute external command-line binaries while securely injecting workspace-scoped environment variables, credentials, and virtual filesystem bindings.

**Sources:** `examples/typescript/cli/pager.ts:37-40` [examples/typescript/cli/pager.ts:37-40]()

---

## 4. Bundled Provider CLIs

Mirage bundles several standard provider CLIs that mirror upstream API conventions while integrating directly into the VFS and workspace runner.

### Google Workspace (`gws`)
The `gws` CLI mirrors the command surface of `googleworkspace/cli`, providing Discovery-based API passthroughs and ergonomic helpers for Google Drive, Sheets, Docs, Slides, Gmail, Calendar, and Forms [docs/typescript/cli/gws.mdx:7-10]().
* **Passthroughs**: Execute direct API requests via `<service> <resource> <method> --params JSON --json JSON` [docs/typescript/cli/gws.mdx:37]().
* **Helpers**: Streamlined shorthand verbs like `gws gmail send`, `gws sheets read`, `gws sheets append`, and `gws docs write` [docs/typescript/cli/gws.mdx:147-159]().
* **Folder Scoping**: Config options supporting `folderId` ensure newly created remote files land inside mounted VFS directory scopes [docs/typescript/cli/gws.mdx:76-80]().

### Hugging Face Hub (`hf`)
The `hf` CLI provides repository creation, commit pushing, model/dataset searching, and file downloads matching Hugging Face Hub workflows [integ/server/hf_hub/mcp.ts:73-89]().

### GitHub (`gh`), Notion (`ntn`), Himalaya (`himalaya`), and Slack (`slack`)
* `gh`: GitHub API operations for pull requests, issues, and repository inspections.
* `ntn`: Notion workspace search, page reads, and database queries.
* `himalaya`: Command-line interface for IMAP email management, supporting search, read, and message delivery.
* `slack`: Channel posting, message retrieval, and user lookup operations.

```mermaid
graph TD
    sub5["Natural Language Space"]
    sub5 --> NL1["User requests email triage or spreadsheet batch update"]
    
    sub6["Code Entity Space"]
    NL1 --> C1["Workspace.register_cli() / registerCli()"]
    C1 --> C2["CLISpec Tree (gws, hf, gh, ntn, himalaya, slack)"]
    C2 --> C3["CLIInvocation Context"]
    C3 --> C4["handleCli() Execution Engine"]
    C4 --> C5["Resource Accessors & API Clients"]

    classDef default stroke:#000,fill:none;
```
*Title: Natural Language Space to Code Entity Space: Bundled CLI Integration*

**Sources:** `docs/typescript/cli/gws.mdx:7-163`, `integ/server/hf_hub/mcp.ts:73-89`, `integ/cli/gws.json:1-54` [integ/cli/gws.json:1-54]()

---

## 5. Registering Custom CLIs

Custom CLIs are registered to a `Workspace` instance by supplying a unique head-word, a `CLISpec` tree, and configuration parameters [examples/typescript/cli/pager.ts:137-144](). Multiple installations of the same CLI spec with distinct configurations allow agents to operate across multiple accounts or tenants simultaneously [examples/typescript/cli/pager.ts:141-144]().

```typescript
// Example custom CLI registration in TypeScript
const ws = new Workspace({ '/workspace': new RAMResource() })
ws.registerCli('pager-eng', PAGER, { account: 'engineering' })
ws.registerCli('pager-support', PAGER, { account: 'support' })
```
*[examples/typescript/cli/pager.ts:137-144]*

**Sources:** `examples/typescript/cli/pager.ts:137-158`, `typescript/packages/core/src/commands/cli/types.ts:20-60` [typescript/packages/core/src/commands/cli/types.ts:20-60]()

---

# Page: Caching Layer (Recall)

# Caching Layer (Recall)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/cache.mdx](docs/home/cache.mdx)
- [python/mirage/cache/file/io.py](python/mirage/cache/file/io.py)
- [python/mirage/cache/file/mixin.py](python/mirage/cache/file/mixin.py)
- [python/mirage/cache/file/ram.py](python/mirage/cache/file/ram.py)
- [python/mirage/cache/file/redis.py](python/mirage/cache/file/redis.py)
- [python/mirage/cache/index/constants.py](python/mirage/cache/index/constants.py)
- [python/mirage/cache/index/redis.py](python/mirage/cache/index/redis.py)
- [python/mirage/io/async_line_iterator.py](python/mirage/io/async_line_iterator.py)
- [python/mirage/io/cachable_iterator.py](python/mirage/io/cachable_iterator.py)
- [python/mirage/io/cooperative.py](python/mirage/io/cooperative.py)
- [python/mirage/workspace/executor/builtins/read/read.py](python/mirage/workspace/executor/builtins/read/read.py)
- [python/tests/cache/file/test_io.py](python/tests/cache/file/test_io.py)
- [python/tests/cache/file/test_mixin.py](python/tests/cache/file/test_mixin.py)
- [python/tests/cache/file/test_ram.py](python/tests/cache/file/test_ram.py)
- [python/tests/cache/file/test_redis_cache.py](python/tests/cache/file/test_redis_cache.py)
- [python/tests/cache/index/test_config.py](python/tests/cache/index/test_config.py)
- [python/tests/cache/index/test_redis.py](python/tests/cache/index/test_redis.py)
- [python/tests/cache/index/test_redis_client.py](python/tests/cache/index/test_redis_client.py)
- [python/tests/cache/index/test_store.py](python/tests/cache/index/test_store.py)
- [python/tests/io/test_cachable_iterator.py](python/tests/io/test_cachable_iterator.py)
- [python/tests/io/test_cooperative.py](python/tests/io/test_cooperative.py)
- [python/tests/workspace/test_index_config.py](python/tests/workspace/test_index_config.py)
- [python/tests/workspace/workspace/test_mounts.py](python/tests/workspace/workspace/test_mounts.py)
- [typescript/packages/core/src/cache/file/io.test.ts](typescript/packages/core/src/cache/file/io.test.ts)
- [typescript/packages/core/src/cache/file/io.ts](typescript/packages/core/src/cache/file/io.ts)
- [typescript/packages/core/src/cache/file/mixin.test.ts](typescript/packages/core/src/cache/file/mixin.test.ts)
- [typescript/packages/core/src/cache/file/mixin.ts](typescript/packages/core/src/cache/file/mixin.ts)
- [typescript/packages/core/src/cache/file/ram.test.ts](typescript/packages/core/src/cache/file/ram.test.ts)
- [typescript/packages/core/src/cache/file/ram.ts](typescript/packages/core/src/cache/file/ram.ts)
- [typescript/packages/core/src/cache/index/config.test.ts](typescript/packages/core/src/cache/index/config.test.ts)
- [typescript/packages/core/src/cache/index/config.ts](typescript/packages/core/src/cache/index/config.ts)
- [typescript/packages/core/src/cache/index/constants.ts](typescript/packages/core/src/cache/index/constants.ts)
- [typescript/packages/core/src/cache/index/redis.test.ts](typescript/packages/core/src/cache/index/redis.test.ts)
- [typescript/packages/core/src/cache/index/redis.ts](typescript/packages/core/src/cache/index/redis.ts)
- [typescript/packages/core/src/io/async_line_iterator.test.ts](typescript/packages/core/src/io/async_line_iterator.test.ts)
- [typescript/packages/core/src/io/async_line_iterator.ts](typescript/packages/core/src/io/async_line_iterator.ts)
- [typescript/packages/core/src/io/cachable_iterator.test.ts](typescript/packages/core/src/io/cachable_iterator.test.ts)
- [typescript/packages/core/src/io/cachable_iterator.ts](typescript/packages/core/src/io/cachable_iterator.ts)
- [typescript/packages/core/src/io/cooperative.test.ts](typescript/packages/core/src/io/cooperative.test.ts)
- [typescript/packages/core/src/io/cooperative.ts](typescript/packages/core/src/io/cooperative.ts)
- [typescript/packages/core/src/utils/hash.ts](typescript/packages/core/src/utils/hash.ts)
- [typescript/packages/core/src/workspace/executor/builtins/mapfile/mapfile.ts](typescript/packages/core/src/workspace/executor/builtins/mapfile/mapfile.ts)
- [typescript/packages/core/src/workspace/executor/builtins/read/read.ts](typescript/packages/core/src/workspace/executor/builtins/read/read.ts)
- [typescript/packages/node/src/cache/file/redis.test.ts](typescript/packages/node/src/cache/file/redis.test.ts)
- [typescript/packages/node/src/cache/file/redis.ts](typescript/packages/node/src/cache/file/redis.ts)
- [typescript/packages/node/src/cache/file/utils.ts](typescript/packages/node/src/cache/file/utils.ts)

</details>



## Purpose and Scope

The Caching Layer, internally referred to as **Recall**, provides a high-performance two-layer cache designed to eliminate redundant network I/O, format decoding, and agent token overhead across Mirage workspaces. It splits data management into an **Index Cache** (governing listings, paths, and metadata file stats via TTLs) and a **File Cache** (governing raw object bytes via fingerprint verification). This page details the implementation of RAM and Redis storage backends, consistency enforcement policies, metadata index contracts, and cooperative I/O iterators.

---

## Architecture Overview

Recall organizes caching into two distinct subsystems coordinated by resource accessors and mount registries:

| Store Tier | Governed Data | Staleness Strategy | Primary Role |
| :--- | :--- | :--- | :--- |
| **Index Store** | Directory listings & `FileStat` metadata | TTL-based expiration & Generation Tokens | Accelerates `ls`, `stat`, and glob-based file location walks [docs/home/cache.mdx:11-11](). |
| **File Store** | Raw object byte streams | Fingerprint verification (`LAZY` vs `ALWAYS`) | Accelerates file reads, pipelines, and search operations (`cat`, `grep`) [docs/home/cache.mdx:12-14](). |

### Recall Request Lifecycle

The following diagram illustrates how workspace execution flows through the index and file caches, bridging natural language intent to concrete store lookups.

**Figure 1: Recall Request Lifecycle**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        INTENT["AgentIntentReadData"]
    end

    subgraph "CodeEntitySpace"
        WS[Workspace]
        OPS[WithReadCacheWrapper]
        CM[CacheManagerCachedBytes]
        IDX[IndexCacheStore]
        FILE_C[FileCacheMixinRAMOrRedis]
        RES[BaseResourceS3OrDisk]

        INTENT --> WS
        WS --> OPS
        OPS --> CM
        CM --> IDX
        CM --> FILE_C
        FILE_C -- "CacheMiss" --> RES
        RES --> FILE_C
        FILE_C --> OPS
    end
```
Sources: [docs/home/cache.mdx:7-16](), [python/mirage/cache/manager.py:21-32]()

---

## Index Cache (Listings & Metadata)

The index cache manages directory listings and file stat entries to prevent recursive listing bottlenecks or API rate limits.

### TTL and Lookup States
Index entries utilize lookup states including `NOT_FOUND`, `EXPIRED`, and valid listings [docs/home/cache.mdx:110-113](). Expired entries retain their metadata while forcing a refreshing walk on subsequent directory traversals [docs/home/cache.mdx:112-114]().

### Redis and RAM Index Stores
* **RAM Index Store**: In-process memory map storing `IndexEntry` and directory relationships with a default 10-minute TTL [docs/home/cache.mdx:22-22]().
* **Redis Index Store**: Serializes entries as JSON under keyspaced prefixes `mirage:idx:entry:` and directory listings under `mirage:idx:directory:` [docs/home/cache.mdx:136-138](). It tracks generation tokens (`mirage:idx:generation`) to instantly invalidate subtrees or entire mounts without scanning keys [docs/home/cache.mdx:142-147]().

Sources: [docs/home/cache.mdx:110-147](), [python/mirage/cache/index/redis.py:57-80]()

---

## File Cache (Object Bytes)

The file cache stores raw byte content associated with virtual paths. 

### Eviction and Backend Backends
* **RAM Store (`RAMFileCacheStore`)**: Implements a Least-Recently-Used (LRU) policy bound by `cache_limit` (defaulting to 512 MB) [docs/home/cache.mdx:22-22](), [python/mirage/cache/file/ram.py:37-46]().
* **Redis Store (`RedisFileCacheStore`)**: Uses Redis server `maxmemory` rules alongside a Lua script (`add.lua`) to guarantee atomic insert-only writes and prevent race conditions during concurrent cache population [python/mirage/cache/file/redis.py:30-36](), [python/mirage/cache/file/redis.py:103-113]().

### Consistency Policies
Mirage evaluates cache hits under two primary consistency policies:
1. **`LAZY` (Default)**: Immediately serves cached bytes if present, relying on TTLs or explicit invalidation [docs/home/cache.mdx:14]().
2. **`ALWAYS`**: Validates the cached entry's fingerprint against the remote source (`is_fresh`) prior to serving [docs/home/cache.mdx:14]().

Sources: [docs/home/cache.mdx:14](), [python/mirage/cache/file/ram.py:37-46](), [python/mirage/cache/file/redis.py:30-54]()

---

## Cooperative IO & Stream Caching

To prevent large data streams from blocking event loops or consuming unbounded memory, Mirage implements cooperative iterators and yield budgeting.

* **`CachableAsyncIterator`**: Buffers chunks as they are consumed from a stream, allowing background cache draining while preserving early-exit capabilities [python/mirage/io/cachable_iterator.py:23-38]().
* **Bounded Drains (`drain_bounded`)**: Limits speculative caching by discarding buffers and closing streams if file sizes exceed `max_drain_bytes` [python/mirage/io/cachable_iterator.py:102-128]().
* **`AsyncLineIterator`**: Implements line-delimited streaming with periodic yield checks (`YieldBudget`) to keep the main thread responsive during intensive file parsing [typescript/packages/core/src/io/async_line_iterator.ts:22-64]().

### Caching Layer Component Hierarchy

**Figure 2: Caching Subsystem Class Structure**
```mermaid
classDiagram
    class FileCacheMixin {
        <<interface>>
        +get(key)
        +set(key, data, fingerprint, ttl)
        +add(key, data, fingerprint, ttl)
        +remove(key)
        +is_fresh(key, fingerprint)
    }
    class RAMFileCacheStore {
        -OrderedDict _entries
        -int _cache_size
        +evict()
    }
    class RedisFileCacheStore {
        -Redis _cache_client
        -Script _add
    }
    class CachableAsyncIterator {
        -AsyncIterator source
        -list buffer
        +drain()
        +drain_bounded(max_bytes)
        +discard()
    }

    FileCacheMixin <|-- RAMFileCacheStore
    FileCacheMixin <|-- RedisFileCacheStore
```
Sources: [python/mirage/cache/file/mixin.py:30-84](), [python/mirage/cache/file/ram.py:29-52](), [python/mirage/cache/file/redis.py:30-55](), [python/mirage/io/cachable_iterator.py:23-38]()

---

# Page: Snapshot, State & Portability

# Snapshot, State & Portability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [examples/typescript/s3/s3_write.ts](examples/typescript/s3/s3_write.ts)
- [python/mirage/observe/context.py](python/mirage/observe/context.py)
- [python/mirage/observe/record.py](python/mirage/observe/record.py)
- [python/mirage/resource/secrets.py](python/mirage/resource/secrets.py)
- [python/mirage/server/version/api.py](python/mirage/server/version/api.py)
- [python/mirage/server/version/restore.py](python/mirage/server/version/restore.py)
- [python/mirage/server/version/state_tree.py](python/mirage/server/version/state_tree.py)
- [python/mirage/workspace/session/state.py](python/mirage/workspace/session/state.py)
- [python/mirage/workspace/snapshot/drift.py](python/mirage/workspace/snapshot/drift.py)
- [python/mirage/workspace/snapshot/state.py](python/mirage/workspace/snapshot/state.py)
- [python/tests/observe/test_context.py](python/tests/observe/test_context.py)
- [python/tests/resource/test_secrets.py](python/tests/resource/test_secrets.py)
- [python/tests/resource/test_state_round_trip.py](python/tests/resource/test_state_round_trip.py)
- [python/tests/server/version/test_api.py](python/tests/server/version/test_api.py)
- [python/tests/server/version/test_restore.py](python/tests/server/version/test_restore.py)
- [python/tests/server/version/test_state_tree.py](python/tests/server/version/test_state_tree.py)
- [python/tests/workspace/session/test_state.py](python/tests/workspace/session/test_state.py)
- [python/tests/workspace/snapshot/test_state.py](python/tests/workspace/snapshot/test_state.py)
- [python/tests/workspace/test_snapshot_drift.py](python/tests/workspace/test_snapshot_drift.py)
- [typescript/packages/browser/src/resource/mongodb/mongodb.ts](typescript/packages/browser/src/resource/mongodb/mongodb.ts)
- [typescript/packages/browser/src/resource/postgres/postgres.ts](typescript/packages/browser/src/resource/postgres/postgres.ts)
- [typescript/packages/browser/src/resource/s3/s3.ts](typescript/packages/browser/src/resource/s3/s3.ts)
- [typescript/packages/core/src/commands/builtin/discord/head.ts](typescript/packages/core/src/commands/builtin/discord/head.ts)
- [typescript/packages/core/src/commands/builtin/discord/wc.test.ts](typescript/packages/core/src/commands/builtin/discord/wc.test.ts)
- [typescript/packages/core/src/commands/builtin/slack/tree.test.ts](typescript/packages/core/src/commands/builtin/slack/tree.test.ts)
- [typescript/packages/core/src/commands/builtin/slack/wc.test.ts](typescript/packages/core/src/commands/builtin/slack/wc.test.ts)
- [typescript/packages/core/src/core/s3/read.ts](typescript/packages/core/src/core/s3/read.ts)
- [typescript/packages/core/src/core/s3/stat.ts](typescript/packages/core/src/core/s3/stat.ts)
- [typescript/packages/core/src/core/s3/stream.ts](typescript/packages/core/src/core/s3/stream.ts)
- [typescript/packages/core/src/observe/context.test.ts](typescript/packages/core/src/observe/context.test.ts)
- [typescript/packages/core/src/observe/context.ts](typescript/packages/core/src/observe/context.ts)
- [typescript/packages/core/src/observe/record.ts](typescript/packages/core/src/observe/record.ts)
- [typescript/packages/core/src/resource/base.ts](typescript/packages/core/src/resource/base.ts)
- [typescript/packages/core/src/resource/chroma/chroma.ts](typescript/packages/core/src/resource/chroma/chroma.ts)
- [typescript/packages/core/src/resource/dify/dify.ts](typescript/packages/core/src/resource/dify/dify.ts)
- [typescript/packages/core/src/resource/lancedb/config.ts](typescript/packages/core/src/resource/lancedb/config.ts)
- [typescript/packages/core/src/resource/qdrant/config.ts](typescript/packages/core/src/resource/qdrant/config.ts)
- [typescript/packages/core/src/resource/qdrant/qdrant.ts](typescript/packages/core/src/resource/qdrant/qdrant.ts)
- [typescript/packages/core/src/resource/secrets.ts](typescript/packages/core/src/resource/secrets.ts)
- [typescript/packages/core/src/workspace/session/state.test.ts](typescript/packages/core/src/workspace/session/state.test.ts)
- [typescript/packages/core/src/workspace/session/state.ts](typescript/packages/core/src/workspace/session/state.ts)
- [typescript/packages/core/src/workspace/snapshot.test.ts](typescript/packages/core/src/workspace/snapshot.test.ts)
- [typescript/packages/core/src/workspace/snapshot/config.ts](typescript/packages/core/src/workspace/snapshot/config.ts)
- [typescript/packages/core/src/workspace/snapshot/drift.test.ts](typescript/packages/core/src/workspace/snapshot/drift.test.ts)
- [typescript/packages/core/src/workspace/snapshot/drift.ts](typescript/packages/core/src/workspace/snapshot/drift.ts)
- [typescript/packages/core/src/workspace/snapshot/state.ts](typescript/packages/core/src/workspace/snapshot/state.ts)
- [typescript/packages/core/src/workspace/snapshot/types.ts](typescript/packages/core/src/workspace/snapshot/types.ts)
- [typescript/packages/core/src/workspace/snapshot_drift.test.ts](typescript/packages/core/src/workspace/snapshot_drift.test.ts)
- [typescript/packages/node/src/resource/lancedb/lancedb.ts](typescript/packages/node/src/resource/lancedb/lancedb.ts)
- [typescript/packages/node/src/resource/mongodb/mongodb.ts](typescript/packages/node/src/resource/mongodb/mongodb.ts)
- [typescript/packages/node/src/resource/postgres/postgres.ts](typescript/packages/node/src/resource/postgres/postgres.ts)
- [typescript/packages/node/src/resource/s3/s3.ts](typescript/packages/node/src/resource/s3/s3.ts)
- [typescript/packages/node/src/resource/s3/s3_complex.test.ts](typescript/packages/node/src/resource/s3/s3_complex.test.ts)
- [typescript/packages/server/src/version/api.test.ts](typescript/packages/server/src/version/api.test.ts)
- [typescript/packages/server/src/version/api.ts](typescript/packages/server/src/version/api.ts)
- [typescript/packages/server/src/version/restore.ts](typescript/packages/server/src/version/restore.ts)
- [typescript/packages/server/src/version/stateDiff.test.ts](typescript/packages/server/src/version/stateDiff.test.ts)
- [typescript/packages/server/src/version/stateTree.test.ts](typescript/packages/server/src/version/stateTree.test.ts)
- [typescript/packages/server/src/version/stateTree.ts](typescript/packages/server/src/version/stateTree.ts)

</details>



The Mirage `Workspace` provides serialization mechanisms capturing the entire state of a virtual filesystem, execution history, session metadata, and cache layers into portable archives (`WorkspaceStateDict`). This supports process-to-process migration, state persistence for AI agents, and speculative execution via in-process deep copying and drift detection.

## Overview & Scope

The portability subsystem bridges in-memory execution state and durable storage. Key capabilities include:
- **Serialization**: Capturing `Workspace` state via `to_state_dict` [python/mirage/workspace/snapshot/state.py:152]() and `toStateDict` [typescript/packages/core/src/workspace/snapshot/state.ts:79]().
- **Secret Redaction**: Safeguarding schema-declared secrets during config dumps using `redacted_config_dump` [python/mirage/workspace/snapshot/state.py:67]() and `redactConfigWithSchema` [typescript/packages/core/src/resource/secrets.ts:44]().
- **Drift Tracking**: Validating remote resource consistency against recorded read fingerprints using `captureFingerprints` [python/mirage/workspace/snapshot/drift.py:125]() and `ContentDriftError` [python/mirage/workspace/snapshot/drift.py:32]().
- **Versioning**: Extending snapshot trees for branch and commit workflows in server runtimes.

Sources: [python/mirage/workspace/snapshot/state.py:152-160](), [typescript/packages/core/src/workspace/snapshot/state.ts:79-110](), [python/mirage/workspace/snapshot/drift.py:32-70]().

---

## Snapshot Architecture & Data Flow

The serialization process traverses the `Workspace` kernel components—the `MountRegistry`, `SessionManager`, `JobTable`, and `FileCache`—to aggregate data into a structured dictionary or tar archive.

### System Mapping: Natural Language to Code Entities

The following diagram maps high-level portability concepts to their corresponding code implementations across Python and TypeScript packages.

**Diagram: Snapshot State Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["WorkspaceSnapshot"]
        B["MountRegistryState"]
        C["CommandHistory"]
        D["FileCacheStore"]
        E["DriftFingerprints"]
    end

    subgraph "CodeEntitySpace"
        F["toStateDict / to_state_dict [python/mirage/workspace/snapshot/state.py:152]"]
        G["MountRegistry [python/mirage/workspace/mount/registry.py:28]"]
        H["Observer [python/mirage/observe/observer.py:34]"]
        I["RAMFileCacheStore [typescript/packages/core/src/cache/file/ram.ts:16]"]
        J["captureFingerprints [python/mirage/workspace/snapshot/drift.py:125]"]
    end

    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```
Sources: [python/mirage/workspace/snapshot/state.py:152-200](), [typescript/packages/core/src/workspace/snapshot/state.ts:79-120](), [python/mirage/workspace/snapshot/drift.py:125-171]().

---

## The Tar Format, Manifest & Blobs

Mirage uses a JSON manifest combined with binary blobs stored inside a standard tar archive to achieve cross-language portability.

### Manifest Structure

| Field | Type | Description |
| :--- | :--- | :--- |
| `version` | `number` | `FORMAT_VERSION` schema version tag [python/mirage/workspace/snapshot/utils.py:18]() |
| `mounts` | `MountSnapshot[]` | Serialized resource configurations and internal states [typescript/packages/core/src/workspace/snapshot/types.ts:22-29]() |
| `cache` | `CacheSnapshot` | Cached byte entries and metadata fingerprints [typescript/packages/core/src/workspace/snapshot/types.ts:40-44]() |
| `history` | `EventDict[]` | Top-level command history event logs [python/mirage/observe/log_entry.py:22-24]() |
| `jobs` | `JobSnapshot[]` | Completed job executions with captured output streams [typescript/packages/core/src/workspace/snapshot/types.ts:54-65]() |
| `env` | `RestoredEnv` | Session environment variables and managed secrets pointers [python/mirage/workspace/snapshot/state.py:64]() |

Sources: [python/mirage/workspace/snapshot/state.py:135-225](), [typescript/packages/core/src/workspace/snapshot/state.ts:75-140]().

---

## Secret Redaction & Config Round-Trips

When serializing workspace state, resource configurations containing sensitive credentials must be redacted to prevent token leakage in snapshots.

### Redaction Mechanics
- `cli_config_dump` handles config serialization, calling `redacted_config_dump` for model-backed configurations [python/mirage/workspace/snapshot/state.py:67-91]().
- Secret fields are replaced with `REDACTED_SECRET` sentinels [python/mirage/resource/secrets.py:19]().
- During restoration (`Workspace.fromState` / `Workspace.load`), a presence check (`has_redacted_secret`) detects redacted fields [python/mirage/resource/secrets.py:29](), requiring callers to supply valid resource overrides if credentials cannot be automatically decrypted.

Sources: [python/mirage/workspace/snapshot/state.py:67-121](), [python/mirage/resource/secrets.py:19-35]().

---

## Content Drift & Version Pinning

Mirage tracks remote resource drift by capturing file read fingerprints during agent execution sessions.

### System Mapping: Drift Verification Flow

The following diagram maps the logical drift validation flow during workspace restoration to its underlying code functions.

**Diagram: Drift Verification Flow**
```mermaid
sequenceDiagram
    participant A as AgentCaller
    participant W as WorkspaceLoad
    participant D as DriftQueue
    participant R as ResourceAccessor

    A->>W: Workspace.load(path)
    W->>D: installFingerprints()
    Note over D: Queue unpinned read fingerprints
    W->>A: execute() / dispatch()
    D->>R: drain() -> check_drift()
    R->>R: stat(path) -> live fingerprint
    alt Fingerprint Mismatch
        R-->>W: ContentDriftError
        W-->>A: Raise ContentDriftError [python/mirage/workspace/snapshot/drift.py:32]
    else Match
        R-->>W: Ok
    end
```
Sources: [python/mirage/workspace/snapshot/drift.py:32-123](), [typescript/packages/core/src/workspace/snapshot/drift.ts:29-70]().

---

## Version Control & State Tree Integration

The server package (`mirage-server`) builds upon core snapshots to provide Git-like versioning capabilities.

- **State Trees**: Workspace history, sessions, and namespace nodes are organized hierarchically under reserved prefixes like `.mirage/` [python/mirage/server/version/state_tree.py:31]().
- **Commit & Branching**: `commitState` stores snapshot diffs into a version store, while `createBranch` allows divergent state timelines [python/mirage/server/version/api.py:49-110]().

Sources: [python/mirage/server/version/state_tree.py:25-50](), [python/mirage/server/version/api.py:49-130]().

---

# Page: FUSE Integration

# FUSE Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/setup/fuse.mdx](docs/home/setup/fuse.mdx)
- [docs/home/setup/windows.mdx](docs/home/setup/windows.mdx)
- [docs/python/setup/fuse.mdx](docs/python/setup/fuse.mdx)
- [docs/typescript/agents/codex.mdx](docs/typescript/agents/codex.mdx)
- [docs/typescript/agents/grok-build.mdx](docs/typescript/agents/grok-build.mdx)
- [docs/typescript/setup/fuse.mdx](docs/typescript/setup/fuse.mdx)
- [examples/python/claude/claude-sdk.py](examples/python/claude/claude-sdk.py)
- [examples/python/discord/discord_fuse.py](examples/python/discord/discord_fuse.py)
- [examples/python/linear/linear_fuse.py](examples/python/linear/linear_fuse.py)
- [examples/python/ram/ram_fuse_readonly.py](examples/python/ram/ram_fuse_readonly.py)
- [examples/python/slack/slack_fuse.py](examples/python/slack/slack_fuse.py)
- [examples/typescript/fuse/ram_fuse_readonly.ts](examples/typescript/fuse/ram_fuse_readonly.ts)
- [integ/fuse/fuse.py](integ/fuse/fuse.py)
- [integ/fuse/fuse.ts](integ/fuse/fuse.ts)
- [integ/fuse/truth_fuse.json](integ/fuse/truth_fuse.json)
- [python/mirage/fuse/README.md](python/mirage/fuse/README.md)
- [python/mirage/fuse/core.py](python/mirage/fuse/core.py)
- [python/mirage/fuse/darwin.py](python/mirage/fuse/darwin.py)
- [python/mirage/fuse/fs.py](python/mirage/fuse/fs.py)
- [python/mirage/fuse/mount.py](python/mirage/fuse/mount.py)
- [python/mirage/workspace/fuse.py](python/mirage/workspace/fuse.py)
- [python/tests/fuse/test_core.py](python/tests/fuse/test_core.py)
- [python/tests/fuse/test_darwin.py](python/tests/fuse/test_darwin.py)
- [python/tests/fuse/test_fs.py](python/tests/fuse/test_fs.py)
- [python/tests/fuse/test_mount.py](python/tests/fuse/test_mount.py)
- [python/tests/workspace/test_fuse.py](python/tests/workspace/test_fuse.py)
- [typescript/packages/core/src/utils/optional_peer.test.ts](typescript/packages/core/src/utils/optional_peer.test.ts)
- [typescript/packages/core/src/utils/optional_peer.ts](typescript/packages/core/src/utils/optional_peer.ts)
- [typescript/packages/core/src/version.ts](typescript/packages/core/src/version.ts)
- [typescript/packages/node/src/fuse/core.test.ts](typescript/packages/node/src/fuse/core.test.ts)
- [typescript/packages/node/src/fuse/core.ts](typescript/packages/node/src/fuse/core.ts)
- [typescript/packages/node/src/fuse/fs.test.ts](typescript/packages/node/src/fuse/fs.test.ts)
- [typescript/packages/node/src/fuse/fs.ts](typescript/packages/node/src/fuse/fs.ts)
- [typescript/packages/node/src/fuse/mount.test.ts](typescript/packages/node/src/fuse/mount.test.ts)
- [typescript/packages/node/src/fuse/mount.ts](typescript/packages/node/src/fuse/mount.ts)
- [typescript/packages/node/src/workspace/fuse.test.ts](typescript/packages/node/src/workspace/fuse.test.ts)
- [typescript/packages/node/src/workspace/fuse.ts](typescript/packages/node/src/workspace/fuse.ts)

</details>



### Purpose and Scope
The FUSE (Filesystem in Userspace) integration exposes a Mirage `Workspace` as a native operating system directory across macOS, Linux, and experimentally Windows [python/mirage/fuse/mount.py:121-152](), [typescript/packages/node/src/fuse/mount.ts:162-180](). By mounting a workspace, external host processes, text editors (such as VS Code), and coding agents interact with virtualized resources—such as cloud object stores, databases, or SaaS APIs—via standard POSIX system calls.

---

### Architectural Overview & Data Flow
Mirage decouples protocol-neutral filesystem logic from kernel-specific bindings. The architecture is split into two primary layers: `MountCore`, which handles path resolution, handles, and operation semantics independently of any kernel driver [python/mirage/fuse/core.py:54-73](), [typescript/packages/node/src/fuse/core.ts:68-84](), and `MirageFS`, which adapts these operations to `mfusepy` (Python) or `@zkochan/fuse-native` (Node.js) [python/mirage/fuse/fs.py:30-42](), [typescript/packages/node/src/fuse/fs.ts:38-44]().

**FUSE Request Pipeline: Natural Language to Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ExternalProcess(e.g.,cat,grep,Editor)"]
        B["KernelFUSEModule(macFUSE/libfuse/WinFsp)"]
    end

    subgraph "CodeEntitySpace"
        C["MirageFS([python/mirage/fuse/fs.py:30](),[typescript/packages/node/src/fuse/fs.ts:45]())"]
        D["MountCore([python/mirage/fuse/core.py:54](),[typescript/packages/node/src/fuse/core.ts:85]())"]
        E["FileTable([python/mirage/fuse/core.py:83](),[typescript/packages/node/src/fuse/core.ts:90]())"]
        F["Ops([python/mirage/ops/ops.py:1](),[typescript/packages/node/src/index.ts:1]())"]
        G["BaseResource([python/mirage/resource/base.py:1]())"]
    end

    A -- "POSIX Syscall" --> B
    B -- "VFS Request" --> C
    C -- "translate & _call()" --> D
    D -- "manage handles" --> E
    D -- "dispatch(op, path)" --> F
    F -- "accessor" --> G
```
Sources: [python/mirage/fuse/fs.py:30-77](), [typescript/packages/node/src/fuse/fs.ts:38-50](), [python/mirage/fuse/core.py:54-114](), [typescript/packages/node/src/fuse/core.ts:68-116]()

---

### MountCore & Protocol-Neutral Logic
The `MountCore` class encapsulates all filesystem data structures and behaviors without importing driver-specific dependencies [python/mirage/fuse/core.py:54-60](), [typescript/packages/node/src/fuse/core.ts:68-78](). 

*   **File Handles (`FileTable`)**: Tracks open file descriptors using `FileTable[Handle]` in Python and `FileTable<Handle>` in TypeScript [python/mirage/fuse/core.py:83](), [typescript/packages/node/src/fuse/core.ts:90](). Each `Handle` retains its path, resolution key, raw data bytes, and a `write_buf` / `writeBuf` array for uncommitted writes [python/mirage/fuse/core.py:45-53](), [typescript/packages/node/src/fuse/core.ts:41-47]().
*   **Session Binding**: `_bind_session` or `session` execution options ensure every kernel-originated operation executes under the bound session's mount grants and path visibility rules [python/mirage/fuse/core.py:121-139](), [typescript/packages/node/src/fuse/core.ts:58-64]().
*   **Prefetch & Caching**: Manages size-unknown files using a temporary prefetch cache (`_prefetch` / `prefetchCache`) with a standard TTL (`PREFETCH_TTL = 30.0` seconds) to prevent redundant refetches during rapid `stat`/`read` bursts [python/mirage/fuse/core.py:35-38](), [typescript/packages/node/src/fuse/core.ts:49-55]().

Sources: [python/mirage/fuse/core.py:54-139](), [typescript/packages/node/src/fuse/core.ts:68-116]()

---

### MirageFS & Driver Adapters
The `MirageFS` adapter sits directly above `MountCore`, translating internal exceptions into standard POSIX error codes (or negative error numbers in Node.js) [python/mirage/fuse/fs.py:30-77](), [typescript/packages/node/src/fuse/fs.ts:38-44]().

#### Supported Operations
| FUSE Operation | Underlying Method / Op | Description |
| :--- | :--- | :--- |
| `getattr` / `fgetattr` | `core.getattr` / `core.fgetattr` | Retrieves file metadata (modes, sizes, timestamps) [python/mirage/fuse/fs.py:81-82](), [typescript/packages/node/src/fuse/fs.ts:106-126]() |
| `readdir` | `core.readdir` | Enumerates directory contents including `.` and `..` [python/mirage/fuse/fs.py:84-85](), [typescript/packages/node/src/fuse/fs.ts:128-137]() |
| `read` | `core.read` | Reads sliced binary data from a file descriptor [python/mirage/fuse/fs.py:87-88](), [typescript/packages/node/src/fuse/fs.ts:139-164]() |
| `write` | `core.write` | Buffers or commits written byte payloads [python/mirage/fuse/fs.py:90-91](), [typescript/packages/node/src/fuse/fs.ts:166-189]() |
| `create` / `mkdir` | `core.create` / `core.mkdir` | Initializes new files or virtual directories [python/mirage/fuse/fs.py:93-97](), [typescript/packages/node/src/fuse/fs.ts:191-211]() |
| `unlink` / `rmdir` | `core.unlink` / `core.rmdir` | Removes entries or empty directories [python/mirage/fuse/fs.py:105-150]() |
| `rename` / `renamex` | `core.rename` | Relocates paths and validates overwrite flags [python/mirage/fuse/fs.py:108-125]() |
| `setattr_x` / `fsetattr_x` | `core.truncate` / metadata updates | Handles compound attribute updates (macFUSE-specific) [python/mirage/fuse/fs.py:127-147]() |

Sources: [python/mirage/fuse/fs.py:81-174](), [typescript/packages/node/src/fuse/fs.ts:60-104]()

---

### Platform Setup and Backends
Mirage supports multiple kernel interfaces managed via `prepare_backend` and backend enums (`MountBackend`) [python/mirage/fuse/backend.py](), [python/mirage/fuse/mount.py:23-26](), [typescript/packages/node/src/fuse/mount.ts:24-62]().

1.  **FUSE (`MountBackend.FUSE`)**: Standard `libfuse3` on Linux or macFUSE kernel extensions on macOS [python/mirage/fuse/mount.py:41-43](), [typescript/packages/node/src/fuse/mount.ts:120-127](). Forces critical mount options:
    *   **`direct_io`**: Bypasses kernel page cache buffering for size-unknown API resources so tools like `cat` read until EOF [python/mirage/fuse/mount.py:63-65](), [typescript/packages/node/src/fuse/mount.ts:102-110]().
    *   **`attr_timeout=0`**: Disables attribute caching, forcing post-open `fgetattr` queries to avoid stale zero sizes [python/mirage/fuse/mount.py:66-69]().
2.  **FSKit (`MountBackend.FSKIT`)**: Non-kernel user space file provider interface on macOS 15.4+. Mounts under `/Volumes` with `volname` parameters while omitting `direct_io` [python/mirage/fuse/mount.py:75-82](), [typescript/packages/node/src/fuse/mount.ts:55-61]().
3.  **WinFsp (`win32`)**: Experimental Windows support via `mfusepy` using `uid=-1/gid=-1` to map file ownership correctly onto Windows security contexts [python/mirage/fuse/mount.py:70-73]().

**Platform Backends & Lifecycle Code Entities**
```mermaid
graph TD
    subgraph "LifecycleManagement"
        A["Workspace.mount()"] --> B["FuseManager([python/mirage/workspace/fuse.py:20](),[typescript/packages/node/src/workspace/fuse.ts:1]())"]
        B --> C["mount_background([python/mirage/fuse/mount.py:121]())"]
    end

    subgraph "PlatformBackends"
        C --> D["prepare_backend([python/mirage/fuse/backend.py:1]())"]
        D --> E["MountBackend.FUSE ([python/mirage/fuse/mount.py:85]())"]
        D --> F["MountBackend.FSKIT ([python/mirage/fuse/mount.py:75]())"]
        D --> G["WinFsp (uid=-1, gid=-1) ([python/mirage/fuse/mount.py:73]())"]
    end
```
Sources: [python/mirage/fuse/mount.py:62-152](), [typescript/packages/node/src/fuse/mount.ts:162-180](), [python/mirage/workspace/fuse.py:20-35]()

---

### Use with Coding Agents
Exposing a workspace via FUSE allows external coding agents (such as Claude Code, Codex, or custom CLI harnesses) to manipulate remote resources using native filesystem tools.

*   **Dispatcher Safety**: Every kernel I/O operation routes through `ws.fs` and the core dispatcher, maintaining strict adherence to `ConsistencyPolicy` and access control rules [typescript/packages/node/src/fuse/core.ts:79-84]().
*   **Observation Streams**: Kernel read/write interactions are logged to the `Workspace` record stream when an observer is active, ensuring agent audit logs capture out-of-process filesystem calls [typescript/packages/node/src/fuse/core.ts:79-84]().
*   **Cleanup & Graceful Shutdown**: `FuseManager` tracks generated temporary directories and ensures proper unmounting (`fusermount -u` or `diskutil unmount force`) upon session termination [python/mirage/workspace/fuse.py:36-70](), [typescript/packages/node/src/workspace/fuse.ts:28-122]().

Sources: [python/mirage/fuse/fs.py:30-50](), [python/mirage/workspace/fuse.py:29-122](), [typescript/packages/node/src/fuse/core.ts:68-84](), [typescript/packages/node/src/workspace/fuse.ts:28-122]()

---

# Page: Observer, Watch & History

# Observer, Watch & History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python/watch-matrix.mdx](docs/python/watch-matrix.mdx)
- [docs/python/watch.mdx](docs/python/watch.mdx)
- [docs/typescript/watch-matrix.mdx](docs/typescript/watch-matrix.mdx)
- [docs/typescript/watch.mdx](docs/typescript/watch.mdx)
- [integ/prisma/dropbox.prisma](integ/prisma/dropbox.prisma)
- [integ/server/dropbox/routes.ts](integ/server/dropbox/routes.ts)
- [integ/server/dropbox/store.ts](integ/server/dropbox/store.ts)
- [integ/server/dropbox/wire.ts](integ/server/dropbox/wire.ts)
- [integ/watch/events.json](integ/watch/events.json)
- [integ/watch/nextcloud.json](integ/watch/nextcloud.json)
- [integ/watch/run.py](integ/watch/run.py)
- [integ/watch/webhook_server.py](integ/watch/webhook_server.py)
- [python/mirage/commands/builtin/history/history.py](python/mirage/commands/builtin/history/history.py)
- [python/mirage/core/dropbox/api.py](python/mirage/core/dropbox/api.py)
- [python/mirage/core/dropbox/watch.py](python/mirage/core/dropbox/watch.py)
- [python/mirage/core/history/render.py](python/mirage/core/history/render.py)
- [python/mirage/observe/disk_store.py](python/mirage/observe/disk_store.py)
- [python/mirage/observe/log_entry.py](python/mirage/observe/log_entry.py)
- [python/mirage/observe/observer.py](python/mirage/observe/observer.py)
- [python/mirage/observe/redis_store.py](python/mirage/observe/redis_store.py)
- [python/mirage/observe/store.py](python/mirage/observe/store.py)
- [python/mirage/resource/base.py](python/mirage/resource/base.py)
- [python/mirage/watch/__init__.py](python/mirage/watch/__init__.py)
- [python/mirage/watch/base.py](python/mirage/watch/base.py)
- [python/mirage/watch/queue/base.py](python/mirage/watch/queue/base.py)
- [python/mirage/watch/queue/ram.py](python/mirage/watch/queue/ram.py)
- [python/mirage/watch/watcher.py](python/mirage/watch/watcher.py)
- [python/tests/core/dropbox/test_api.py](python/tests/core/dropbox/test_api.py)
- [python/tests/core/dropbox/test_watch.py](python/tests/core/dropbox/test_watch.py)
- [python/tests/observe/test_disk_store.py](python/tests/observe/test_disk_store.py)
- [python/tests/observe/test_observer.py](python/tests/observe/test_observer.py)
- [python/tests/observe/test_store.py](python/tests/observe/test_store.py)
- [python/tests/watch/queue/test_ram.py](python/tests/watch/queue/test_ram.py)
- [python/tests/watch/test_attach.py](python/tests/watch/test_attach.py)
- [python/tests/watch/test_watcher.py](python/tests/watch/test_watcher.py)
- [python/tests/workspace/test_history_view.py](python/tests/workspace/test_history_view.py)
- [typescript/packages/core/src/commands/builtin/cache_uniform.test.ts](typescript/packages/core/src/commands/builtin/cache_uniform.test.ts)
- [typescript/packages/core/src/commands/builtin/history/index.ts](typescript/packages/core/src/commands/builtin/history/index.ts)
- [typescript/packages/core/src/core/dropbox/api.test.ts](typescript/packages/core/src/core/dropbox/api.test.ts)
- [typescript/packages/core/src/core/dropbox/api.ts](typescript/packages/core/src/core/dropbox/api.ts)
- [typescript/packages/core/src/core/dropbox/watch.test.ts](typescript/packages/core/src/core/dropbox/watch.test.ts)
- [typescript/packages/core/src/core/dropbox/watch.ts](typescript/packages/core/src/core/dropbox/watch.ts)
- [typescript/packages/core/src/watch/base.ts](typescript/packages/core/src/watch/base.ts)
- [typescript/packages/core/src/watch/index.ts](typescript/packages/core/src/watch/index.ts)
- [typescript/packages/core/src/watch/watcher.test.ts](typescript/packages/core/src/watch/watcher.test.ts)
- [typescript/packages/core/src/watch/watcher.ts](typescript/packages/core/src/watch/watcher.ts)
- [typescript/packages/core/src/workspace/history_view.test.ts](typescript/packages/core/src/workspace/history_view.test.ts)

</details>



## Purpose and Scope

This page covers three core sub-systems in Mirage: the **Observer** command-history recorder with its pluggable storage backends (RAM, Disk, and Redis), the virtual **History View** and command surface, and the real-time **Watch** system for handling external file-change event streams paired with automated cache invalidation.

---

## 1. The Observer Command-History Recorder

The `Observer` class records operational records (`OpRecord`) and shell executions (`LogEntry`) across workspace sessions [python/mirage/observe/observer.py:1-50](), [python/mirage/observe/log_entry.py:1-40](). It provides an immutable audit trail used for session replay, debugging, and agent introspection.

### Storage Backends
The observer delegates persistence to an `ObserverStore` implementation [python/mirage/observe/store.py:1-60]() supporting three backends:
- **`RAMObserverStore`**: Volatile, in-memory dictionary store used for testing and ephemeral sessions [python/mirage/observe/store.py:20-50]().
- **`DiskObserverStore`**: Appends records to JSONL files partitioned by date and session identifier on the local filesystem [python/mirage/observe/disk_store.py:1-75]().
- **`RedisObserverStore`**: Distributed Redis list-backed store for multi-node deployments and shared state tracking [python/mirage/observe/redis_store.py:1-80]().

### Diagram: Observer Recording Flow
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Execution["Agent Command Execution"] --> Notify["Observer Log Dispatch"]
    end

    subgraph "Code Entity Space"
        Notify --> O["Observer.log_execution()"]
        O --> LE["LogEntry"]
        LE --> S{Choose Store}
        S --> ROS["RAMObserverStore"]
        S --> DOS["DiskObserverStore"]
        S --> RedisOS["RedisObserverStore"]
    end
```
Sources: [python/mirage/observe/observer.py:1-50](), [python/mirage/observe/store.py:20-50](), [python/mirage/observe/disk_store.py:1-75](), [python/mirage/observe/redis_store.py:1-80]()

---

## 2. History View and Commands

Mirage exposes the recorded command history as a virtual filesystem mount via `HistoryViewResource` [python/mirage/resource/history.py:1-50](). This allows agents and users to interact with history logs using standard Unix builtins (`cat`, `ls`, `grep`) [python/mirage/commands/builtin/history/history.py:1-30]().

- **Virtual Structure**: History entries appear under `/.mirage/history/` organized by session IDs and dates [python/mirage/observe/observer.py:20-45]().
- **Management Operations**: Supports log clearing (`log_clear`) and deletion with negative offsets (`log_delete`), mirroring shell history management paradigms [python/tests/observe/test_observer.py:99-198]().

Sources: [python/mirage/resource/history.py:1-50](), [python/mirage/commands/builtin/history/history.py:1-30](), [python/tests/observe/test_observer.py:99-198]()

---

## 3. The Watch System & Event Streams

The Watch system provides unified consumption of file change events across local disks, cloud object stores, and SaaS resources [python/mirage/watch/watcher.py:1-60](), [docs/python/watch.mdx:7-30](). 

### Detection Mechanics
Watching relies on two operational patterns [docs/python/watch-matrix.mdx:7-20]():
1. **Pull (Delta Hooks)**: `DeltaHook` implementations (such as `ListingDeltaHook` or backend-specific wrappers like `DropboxDeltaHook`) periodically poll or walk backends, comparing fingerprints to emit `FileEvent` records [python/mirage/watch/base.py:1-88](), [python/mirage/core/dropbox/watch.py:36-60]().
2. **Push (Signals)**: External webhook or event receivers inject notifications directly into the workspace via `ws.notify(FileEvent)` [docs/python/watch.mdx:62-80]().

Sources: [python/mirage/watch/watcher.py:1-60](), [python/mirage/watch/base.py:1-88](), [python/mirage/core/dropbox/watch.py:36-60](), [docs/python/watch-matrix.mdx:7-20]()

---

## 4. Cache Invalidation Architecture

When `Watcher` receives or detects a `FileEvent`, it immediately triggers cache invalidation to guarantee that subsequent read operations fetch fresh state [python/mirage/watch/watcher.py:40-90](), [docs/python/watch.mdx:82-90]().

### Diagram: Watch Event and Cache Invalidation Flow
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        ExternalChange["External File Modification"] --> Notification["Workspace Notification"]
    end

    subgraph "Code Entity Space"
        Notification --> W["Watcher.notify()"]
        W --> CI["CacheInvalidator.invalidate_after_write()"]
        CI --> ICS["IndexCacheStore.evict()"]
        CI --> FC["FileCache.evict()"]
        W --> Stream["AsyncIterator[FileEvent]"]
        Stream --> Agent["Agent Event Loop"]
    end
```
Sources: [python/mirage/watch/watcher.py:40-90](), [python/mirage/watch/base.py:22-39](), [docs/python/watch.mdx:31-40]()

---

# Page: Policy, Permissions & Decisions

# Policy, Permissions & Decisions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/permissions.mdx](docs/home/permissions.mdx)
- [docs/typescript/limitations.mdx](docs/typescript/limitations.mdx)
- [docs/typescript/python.mdx](docs/typescript/python.mdx)
- [docs/typescript/runtime/python.mdx](docs/typescript/runtime/python.mdx)
- [examples/typescript/dsh/dsh.ts](examples/typescript/dsh/dsh.ts)
- [integ/session/commands/script.json](integ/session/commands/script.json)
- [python/mirage/agents/io_text.py](python/mirage/agents/io_text.py)
- [python/mirage/commands/builtin/object_store/__init__.py](python/mirage/commands/builtin/object_store/__init__.py)
- [python/mirage/context/__init__.py](python/mirage/context/__init__.py)
- [python/mirage/context/session_context.py](python/mirage/context/session_context.py)
- [python/mirage/policy/__init__.py](python/mirage/policy/__init__.py)
- [python/mirage/policy/base.py](python/mirage/policy/base.py)
- [python/mirage/policy/decisions.py](python/mirage/policy/decisions.py)
- [python/mirage/policy/policies.py](python/mirage/policy/policies.py)
- [python/mirage/policy/types.py](python/mirage/policy/types.py)
- [python/mirage/workspace/abort.py](python/mirage/workspace/abort.py)
- [python/mirage/workspace/executor/statement.py](python/mirage/workspace/executor/statement.py)
- [python/mirage/workspace/node/admission.py](python/mirage/workspace/node/admission.py)
- [python/mirage/workspace/node/explain.py](python/mirage/workspace/node/explain.py)
- [python/mirage/workspace/workspace/execute.py](python/mirage/workspace/workspace/execute.py)
- [python/mirage/workspace/workspace/types.py](python/mirage/workspace/workspace/types.py)
- [python/mirage/workspace/workspace/workspace.py](python/mirage/workspace/workspace/workspace.py)
- [python/tests/agents/test_io_text.py](python/tests/agents/test_io_text.py)
- [python/tests/context/test_session_context.py](python/tests/context/test_session_context.py)
- [python/tests/policy/test_decisions.py](python/tests/policy/test_decisions.py)
- [python/tests/policy/test_policies.py](python/tests/policy/test_policies.py)
- [python/tests/policy/test_profile.py](python/tests/policy/test_profile.py)
- [python/tests/workspace/executor/test_statement.py](python/tests/workspace/executor/test_statement.py)
- [python/tests/workspace/node/test_explain.py](python/tests/workspace/node/test_explain.py)
- [python/tests/workspace/test_abort.py](python/tests/workspace/test_abort.py)
- [python/tests/workspace/test_command_timeout.py](python/tests/workspace/test_command_timeout.py)
- [python/tests/workspace/test_execute_options.py](python/tests/workspace/test_execute_options.py)
- [python/tests/workspace/workspace/test_execute.py](python/tests/workspace/workspace/test_execute.py)
- [python/tests/workspace/workspace/test_policies.py](python/tests/workspace/workspace/test_policies.py)
- [typescript/packages/agents/src/io-text.test.ts](typescript/packages/agents/src/io-text.test.ts)
- [typescript/packages/agents/src/io-text.ts](typescript/packages/agents/src/io-text.ts)
- [typescript/packages/core/src/commands/builtin/object_store/index.ts](typescript/packages/core/src/commands/builtin/object_store/index.ts)
- [typescript/packages/core/src/context/session_context.test.ts](typescript/packages/core/src/context/session_context.test.ts)
- [typescript/packages/core/src/context/session_context.ts](typescript/packages/core/src/context/session_context.ts)
- [typescript/packages/core/src/policy/base.ts](typescript/packages/core/src/policy/base.ts)
- [typescript/packages/core/src/policy/decisions.test.ts](typescript/packages/core/src/policy/decisions.test.ts)
- [typescript/packages/core/src/policy/decisions.ts](typescript/packages/core/src/policy/decisions.ts)
- [typescript/packages/core/src/policy/index.ts](typescript/packages/core/src/policy/index.ts)
- [typescript/packages/core/src/policy/policies.test.ts](typescript/packages/core/src/policy/policies.test.ts)
- [typescript/packages/core/src/policy/policies.ts](typescript/packages/core/src/policy/policies.ts)
- [typescript/packages/core/src/policy/types.ts](typescript/packages/core/src/policy/types.ts)
- [typescript/packages/core/src/workspace/abort.test.ts](typescript/packages/core/src/workspace/abort.test.ts)
- [typescript/packages/core/src/workspace/abort.ts](typescript/packages/core/src/workspace/abort.ts)
- [typescript/packages/core/src/workspace/abort_fallback.test.ts](typescript/packages/core/src/workspace/abort_fallback.test.ts)
- [typescript/packages/core/src/workspace/close_drains_runtimes.test.ts](typescript/packages/core/src/workspace/close_drains_runtimes.test.ts)
- [typescript/packages/core/src/workspace/command_timeout.test.ts](typescript/packages/core/src/workspace/command_timeout.test.ts)
- [typescript/packages/core/src/workspace/execute_options.test.ts](typescript/packages/core/src/workspace/execute_options.test.ts)
- [typescript/packages/core/src/workspace/executor/statement.test.ts](typescript/packages/core/src/workspace/executor/statement.test.ts)
- [typescript/packages/core/src/workspace/executor/statement.ts](typescript/packages/core/src/workspace/executor/statement.ts)
- [typescript/packages/core/src/workspace/node/admission.ts](typescript/packages/core/src/workspace/node/admission.ts)
- [typescript/packages/core/src/workspace/node/explain.test.ts](typescript/packages/core/src/workspace/node/explain.test.ts)
- [typescript/packages/core/src/workspace/node/explain.ts](typescript/packages/core/src/workspace/node/explain.ts)
- [typescript/packages/core/src/workspace/state_doors.test.ts](typescript/packages/core/src/workspace/state_doors.test.ts)
- [typescript/packages/core/src/workspace/workspace/execute.test.ts](typescript/packages/core/src/workspace/workspace/execute.test.ts)
- [typescript/packages/core/src/workspace/workspace/execute.ts](typescript/packages/core/src/workspace/workspace/execute.ts)
- [typescript/packages/core/src/workspace/workspace/workspace.ts](typescript/packages/core/src/workspace/workspace/workspace.ts)
- [typescript/packages/dsh/src/approval.test.ts](typescript/packages/dsh/src/approval.test.ts)
- [typescript/packages/dsh/src/approval.ts](typescript/packages/dsh/src/approval.ts)
- [typescript/packages/dsh/src/errors.test.ts](typescript/packages/dsh/src/errors.test.ts)
- [typescript/packages/dsh/src/errors.ts](typescript/packages/dsh/src/errors.ts)
- [typescript/packages/dsh/src/service.test.ts](typescript/packages/dsh/src/service.test.ts)
- [typescript/packages/dsh/src/shell.test.ts](typescript/packages/dsh/src/shell.test.ts)
- [typescript/packages/dsh/src/shell.ts](typescript/packages/dsh/src/shell.ts)
- [typescript/packages/dsh/src/spill.test.ts](typescript/packages/dsh/src/spill.test.ts)
- [typescript/packages/dsh/src/spill.ts](typescript/packages/dsh/src/spill.ts)

</details>



This page documents the implementation and architecture of Mirage's policy engine and permission model that governs what commands can run, under what conditions, and how to handle permission decisions including ALLOW, ASK, and DENY outcomes. It covers the admission gate enforced on command execution, the ledger of permission decisions (pending, granted, revoked), the HandOff and Claimant scoping model, session profiles, dry-run explain functionality, abort and cancellation semantics, and the state doors that manage policy state visibility.

---

## Purpose and Scope

Mirage enforces authorization policies via a pluggable, programmable policy engine layered under the workspace's command execution pipeline. Policies determine if a command line or individual operand is allowed (ALLOW), requires approval (ASK), or is denied (DENY). These permission outcomes guard critical operations on mounted resources and ensure sessions and agents adhere to configured restrictions.

Decisions that require approval emit pending "ASK" requests and await host answers, recorded in a decision ledger with durable storage and scoped visibility. The admission gate operates on multiple levels — from entire commands, to individual operands, to nested command substitutions — and scopes decisions to allow safe delegation, crediting of grants, and revocation.

Dry-run explain() queries reveal what a line would do permission-wise without side effects, while abort and cancellation signals interact with permission checks to ensure responsive halting.

---

## 1. Outcome Model: ALLOW, ASK, DENY

The policy engine's outcomes classify the permission question on a command or resource operation. These are provided by rules in session profiles or inline coded policies.

- **ALLOW**: The command is permitted without restriction.
- **ASK**: The command is conditionally permitted pending approval; a question is raised to the host to grant or deny interactively.
- **DENY**: The command or operand is denied outright, causing immediate refusal with failure exit codes.

The policy rule evaluation runs before commands execute, as an admission gate, ensuring that denied commands never run and asked commands await interactive consent.

---

## 2. Admission Gate and Decisions Ledger

The core of permission enforcement is the **Decisions** ledger class, implemented both in Python (`mirage.policy.decisions.Decisions`) and TypeScript (`packages/core/src/policy/decisions.ts`). It maintains the current state of permission decisions, both pending and answered, across sessions.

### Pending, Answer, Grant, and Revoke

- When a command line matches an `ask` policy, the ledger records a **Pending** decision with a unique decision ID derived from the session, current directory, and command arguments.
- Hosts answering an ask either **Grant** (ALLOW) or **Revoke** (DENY) the decision, which then applies with a persistent scope (`ONCE` or `SESSION`).
- Decisions can scope answers to a session or a single command execution.
- The ledger stores and deduplicates questions by their ID to avoid repeated asks for the same command.

### Key Functions and Concepts

- `decision_id(session_id, cwd, argv) -> str`  
  Computes a stable 12-character digest identifying the command in context, ensuring retry consistency.
  
- `ask_rule(ctx, ask) -> CommandRule`  
  Produces a key rule object summarizing the ask to link answers to questions.

- `covers(record, rule, argv, cwd) -> bool`  
  Checks if a stored decision record applies to a given command line's ask.

- `lineage(handed: HandOff | None) -> tuple[HandOff, ...]`  
  Returns the chain of hand-offs (scopes) a command inherits permissions from, enabling delegation and scoping.

- `encloses(scope: Occurrence, occurrence: Occurrence) -> bool`  
  Checks if a command occurrence lies within a larger scoped execution, important for associating decisions to layered commands.

- `Decisions.resolve(ctx, ask)`  
  Returns the existing decision outcome or a Pending question.

- `Decisions.answer(id, outcome, note?, scope?)`  
  Records answer to a pending question, setting outcome and scope.

- `Decisions.pending()`  
  Lists all pending (unanswered) permission asks.

The ledger is non-blocking and integrates with asynchronous permission hosts that may prompt human approval.

---

## 3. HandOff and Claimant Scoping

The execution engine associates permissions with commands through **HandOff** and **Claimant** objects that model the "ownership" of operations during evaluation.

- **HandOff**  
  Captures the passing of command execution context (scope, session, agent) from one execution frame to another, such as a nested command substitution or background job. HandOff objects form a linked structure representing nested execution layers.

- **Claimant**  
  Represents the authorization context for one command occurrence inside the line's AST. Claims correspond to specifics of occurrence, such as operand index or AST span, allowing granular permission checks.

Permissions raised during execution carry their hand-off scope so that nested commands' permission asks/denies are mapped correctly to the invoking session and user.

---

## 4. Session Profiles

Profiles configure the permission policies per session and workspace, defining allowed commands, commands that require ask approval, commands and paths denied, paths hidden, and environment variable visibility.

- Profiles are declared on the workspace and bound to sessions on creation.
- A profile contains rules listing commands by name and patterns, with reasons for denies and asks.
- Profiles support `allow`, `ask`, and `deny` command axes, with finer path and variable restrictions.
- Profiles may also embed coded policies (scripts) for programmatic policy decisions.

Profiles shape the policy engine's rule set that contributes to decision outcomes.

---

## 5. explain(): Dry-run Permission Checks

The workspace provides an `explain()` API that simulates execution of a command line without side effects or state changes. This is used for:

- Producing detailed permission decisions for each command in a command line, including allow/ask/deny outcomes.
- Ensuring no asks are recorded or spent during dry-run.
- Confirming the behavior matches what an actual execution would produce.

The explain implementation walks the AST, runs admission gate logic on each command, operands, and nested substitutions, but omits actual command execution.

---

## 6. Policy Engine Integration into Execution Pipeline

The admission gate is tightly integrated into the command execution pipeline. During execution:

1. The line is parsed and split into commands and operands.
2. For each command, the admission gate checks permission by calling into the decisions ledger, profiles, and policies.
3. If the decision is **DENY**, execution aborts immediately with an appropriate refusal message and code.
4. If the decision is **ASK**, execution awaits a grant. If no grant is available, a pending refusal is produced.
5. If the decision is **ALLOW**, execution proceeds normally.
6. Nested command substitutions and expansions carry their own `HandOff`, and reuse/propagate permission grants accordingly.
7. The permission outcomes are recorded in the observer and session history stream.

This logic is implemented and orchestrated in files such as:

- Python: `python/mirage/workspace/workspace/execute.py` with key classes `NestedRefusal`, the `recurse` executor for nested permission scoping and gate checks.
- TypeScript: `typescript/packages/core/src/workspace/workspace/execute.ts` with the `deniedResult()` and admission calls integrating with policies and decisions.

---

## 7. Abort and Cancellation Semantics

Permission decisions and line execution both respect abort and cancellation signals for prompt halting:

- The line execution context carries an abort signal and a `StatusWriter` that handles concurrent decision recording and session status.
- Pending permission asks can be abandoned if the line run is aborted (Python's Decisions.answered, TypeScript's `answered` function).
- Commands pending asks block on the host's answer, but the host is informed of cancellation signals to dismiss prompts.
- The abort mechanism ensures that no resource is locked indefinitely and permits clean exit.

Abort handling is defined in:

- TS: `typescript/packages/core/src/workspace/abort.ts`
- Python: `python/mirage/workspace/abort.py`

---

## 8. State Doors and Permission Visibility

Mirage implements "state doors" that gate access to mutable session and permission state from concurrent runs and nested calls to prevent leakage and maintain isolation.

- Each line's permission claims and grants are scoped and isolated using async context locals (TypeScript's `lineAbortContext`, Python's contextvars).
- Sessions track their last permission stamps, and aborted lines do not overwrite newer statuses.
- Nested command evaluations inherit permissions by scoped hand-offs without leaking grant ownership.
- The `Decisions` ledger and `Session` objects hold per-session permission records scoped to line runs.

---

## 9. Mermaid Diagrams

### Diagram 1: Natural Language Space → Code Entities for Policy Decision Flow

```mermaid
flowchart TD
  NLPolicy["Natural Language Policy (profile YAML, scripts)"] -->|Compiles| PolicyEngine["PermissionsPolicy (mirage.policy)"]
  PolicyEngine --> DecisionsLedger["Decisions (python & ts)"]
  DecisionsLedger -->|Queries| AdmissionGate["Admission Gate (workspace execute)"]
  AdmissionGate -->|Denies| DenyResult["deniedResult() (execute.ts)"]
  AdmissionGate -->|Asks| AskPending["Pending Ask records"]
  AskPending --> |Host Answers| DecisionAnswers["Decisions.answer()"]
  AdmissionGate -->|Allows| RunCommand["runCommand() (node executes)"]
  
  subgraph CodeCore["Code Entities"]
    PolicyEngine
    DecisionsLedger
    AdmissionGate
    DenyResult
    AskPending
    DecisionAnswers
    RunCommand
  end

  NLPolicy -.->|Profiles parsed on Workspace init| Workspace["Workspace (loaded profiles)"]
  Workspace -.->|Session profile chosen| Session["Session (active profile)"]
  Session --> PolicyEngine
```

### Diagram 2: HandOff and Claimant Scoping in Execution

```mermaid
flowchart TD
  TypedLine["Typed Line Execution"]
  TypedLine -->|creates| HandOffFrame["HandOff (line scope)"]
  HandOffFrame -->|originates| Claimant0["Claimant(cmd occurrence 0)"]
  HandOffFrame -->|originates| Claimant1["Claimant(cmd occurrence 1)"]
  Claimant0 --> PermissionGate["Permission Admission Gate"]
  Claimant1 --> PermissionGate
  PermissionGate --> DecisionsLedger["Decisions Ledger"]
  DecisionsLedger --> PermissionOutcome["ALLOW / ASK / DENY"]
  PermissionOutcome --> ExecutionPath["Execute or Reject"]

  subgraph Execution["Command Execution Pipeline"]
    TypedLine
    HandOffFrame
    Claimant0
    Claimant1
    PermissionGate
    PermissionOutcome
    ExecutionPath
  end
```

---

## 10. Summary of Key Classes and Files

| Concept | Python File (Lines) | TypeScript File (Lines) | Key Classes / Functions |
|---------|---------------------|------------------------|------------------------|
| Decision Ledger | `python/mirage/policy/decisions.py:14-188` | `typescript/packages/core/src/policy/decisions.ts:15-190` | `class Decisions`, `decision_id()`, `covers()` |
| Admission Gate | `python/mirage/workspace/workspace/execute.py:74-149` | `typescript/packages/core/src/workspace/workspace/execute.ts:130-165` | `NestedRefusal`, `recurse()`, `deniedResult()`, `admitLine()` |
| HandOff / Claimant | `python/mirage/policy/types.py` (not shown fully) | `typescript/packages/core/src/policy/types.ts` | Data models linking execution context to permissions |
| Session Profiles | `docs/home/permissions.mdx` (YAML depiction) | `python/mirage/workspace/workspace/workspace.py:67-137` | Workspace constructor loads profiles |
| explain() dry-run | `python/mirage/workspace/workspace/execute.py:65-90` | `typescript/packages/core/src/workspace/node/explain.ts` (not shown) | Dry-run permission check |
| Abort & Cancellation | `typescript/packages/core/src/workspace/abort.ts:14-160` | `python/mirage/workspace/abort.py` (not shown fully) | `runWithLineAbort()`, `makeAbortError()` |

---

## 11. Data Flow Summary

1. Workspace loads mounts and session profiles on startup.
2. Sessions are created, binding a profile and maintaining a decisions ledger.
3. On command execution (`ws.execute()`):
   - The engine runs the admission gate before dispatch.
   - The gate consults profiles, policies, and the decisions ledger.
   - Outcome is DENY → immediate refusal, ASK → pending query with await, ALLOW → continue.
4. Nested commands inherit permissions via HandOff and Claimants.
5. Pending asks are exposed to hosts, who answer asynchronously.
6. Answers update the ledger and unblock permission checks.
7. Execution results record refusals and decisions in observer logs.
8. Abort signals propagate alongside permission waits to cancel promptly.

---

# References

- `python/mirage/policy/decisions.py:1-188`  
- `typescript/packages/core/src/policy/decisions.ts:1-190`  
- `python/mirage/workspace/workspace/execute.py:74-149`  
- `typescript/packages/core/src/workspace/workspace/execute.ts:121-165`  
- `docs/home/permissions.mdx:1-173`  
- `typescript/packages/core/src/workspace/abort.ts:1-160`  
- `python/mirage/workspace/workspace/workspace.py:67-137`  
- `python/tests/policy/test_decisions.py:20-172`  
- `python/tests/workspace/node/test_explain.py:110-190`  

---

This forms the foundational layer for Mirage's secure multi-agent operation and command governance, providing detailed tracking and interactive approval of sensitive or scoped operations.

---

# Page: Secrets, Config & Provisioning

# Secrets, Config & Provisioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/python/secrets/secrets_app.py](examples/python/secrets/secrets_app.py)
- [examples/python/secrets/workspace.yaml](examples/python/secrets/workspace.yaml)
- [examples/typescript/secrets/secrets_app.ts](examples/typescript/secrets/secrets_app.ts)
- [integ/runners/python/adapters/secrets.py](integ/runners/python/adapters/secrets.py)
- [integ/runners/typescript/adapters/secrets.ts](integ/runners/typescript/adapters/secrets.ts)
- [integ/secrets/env.json](integ/secrets/env.json)
- [python/mirage/commands/builtin/generic_bind/provision.py](python/mirage/commands/builtin/generic_bind/provision.py)
- [python/mirage/config.py](python/mirage/config.py)
- [python/mirage/secrets/__init__.py](python/mirage/secrets/__init__.py)
- [python/mirage/secrets/config.py](python/mirage/secrets/config.py)
- [python/mirage/secrets/sources.py](python/mirage/secrets/sources.py)
- [python/mirage/server/schemas/versions.py](python/mirage/server/schemas/versions.py)
- [python/mirage/workspace/node/provision_node.py](python/mirage/workspace/node/provision_node.py)
- [python/mirage/workspace/workspace/fill.py](python/mirage/workspace/workspace/fill.py)
- [python/tests/commands/builtin/generic_bind/test_provision.py](python/tests/commands/builtin/generic_bind/test_provision.py)
- [python/tests/config/test_loader.py](python/tests/config/test_loader.py)
- [python/tests/secrets/test_config.py](python/tests/secrets/test_config.py)
- [python/tests/secrets/test_sources.py](python/tests/secrets/test_sources.py)
- [python/tests/workspace/executor/test_redirect.py](python/tests/workspace/executor/test_redirect.py)
- [python/tests/workspace/provision/test_node_coverage.py](python/tests/workspace/provision/test_node_coverage.py)
- [python/tests/workspace/workspace/test_fill.py](python/tests/workspace/workspace/test_fill.py)
- [python/tests/workspace/workspace/test_mount_secrets.py](python/tests/workspace/workspace/test_mount_secrets.py)
- [typescript/packages/core/src/commands/builtin/generic_bind/provision.test.ts](typescript/packages/core/src/commands/builtin/generic_bind/provision.test.ts)
- [typescript/packages/core/src/commands/builtin/generic_bind/provision.ts](typescript/packages/core/src/commands/builtin/generic_bind/provision.ts)
- [typescript/packages/core/src/secrets/config.test.ts](typescript/packages/core/src/secrets/config.test.ts)
- [typescript/packages/core/src/secrets/config.ts](typescript/packages/core/src/secrets/config.ts)
- [typescript/packages/core/src/secrets/registry.test.ts](typescript/packages/core/src/secrets/registry.test.ts)
- [typescript/packages/core/src/secrets/registry.ts](typescript/packages/core/src/secrets/registry.ts)
- [typescript/packages/core/src/secrets/sources.test.ts](typescript/packages/core/src/secrets/sources.test.ts)
- [typescript/packages/core/src/secrets/sources.ts](typescript/packages/core/src/secrets/sources.ts)
- [typescript/packages/core/src/workspace/node/provision_node.ts](typescript/packages/core/src/workspace/node/provision_node.ts)
- [typescript/packages/core/src/workspace/provision/node_coverage.test.ts](typescript/packages/core/src/workspace/provision/node_coverage.test.ts)
- [typescript/packages/core/src/workspace/workspace/fill.test.ts](typescript/packages/core/src/workspace/workspace/fill.test.ts)
- [typescript/packages/core/src/workspace/workspace/fill.ts](typescript/packages/core/src/workspace/workspace/fill.ts)
- [typescript/packages/core/src/workspace/workspace/types.ts](typescript/packages/core/src/workspace/workspace/types.ts)
- [typescript/packages/node/src/config.test.ts](typescript/packages/node/src/config.test.ts)
- [typescript/packages/node/src/config.ts](typescript/packages/node/src/config.ts)
- [typescript/packages/node/src/secrets/aws.test.ts](typescript/packages/node/src/secrets/aws.test.ts)
- [typescript/packages/node/src/secrets/config.test.ts](typescript/packages/node/src/secrets/config.test.ts)
- [typescript/packages/node/src/secrets/config.ts](typescript/packages/node/src/secrets/config.ts)
- [typescript/packages/node/src/secrets/constants.test.ts](typescript/packages/node/src/secrets/constants.test.ts)
- [typescript/packages/node/src/secrets/constants.ts](typescript/packages/node/src/secrets/constants.ts)
- [typescript/packages/node/src/secrets/dotenv.test.ts](typescript/packages/node/src/secrets/dotenv.test.ts)
- [typescript/packages/node/src/secrets/env.test.ts](typescript/packages/node/src/secrets/env.test.ts)
- [typescript/packages/node/src/secrets/onepassword.test.ts](typescript/packages/node/src/secrets/onepassword.test.ts)

</details>



## Purpose & Scope

This leaf page details the secrets subsystem, workspace configuration loading, environment interpolation, and shell node provisioning within Mirage. It covers secret provider registration (`env`, `dotenv`, `1Password`, `AWS`), managed reference resolution, session-level environment binding, YAML configuration parsing, and the static code analysis/planning phases used during command execution.

---

## 1. Secret Sources & Registry

Mirage provides a modular secrets registry capable of fetching confidential parameters from multiple backends (such as environment variables, `.env` files, 1Password, and AWS Secrets Manager/Parameter Store). 

Secret pointers in configuration files or session environments are defined using a structured dictionary containing a source name, reference key, and optional field path [python/mirage/secrets/sources.py:27-45](), [typescript/packages/core/src/secrets/sources.ts:49-55]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Secret Declaration"] --> B["Pointer Detection"]
        B --> C["Secret Registry"]
        C --> D["Backend Fetcher"]
    end

    subgraph "Code Entity Space"
        A2["SecretRefSchema"] --> B2["isConfigPointer"]
        B2 --> C2["fetch_secret / resolveSourcesFor"]
        C2 --> D2["config_وانی / configValue"]
    end

    A -.-> A2
    B -.-> B2
    C -.-> C2
    D -.-> D2
```
**Figure 1**: Secret Resolution Bridge from Config Pointers to Code Entities.

Sources are registered via the registry module. When a configuration or environment block declares a pointer (`{from: "provider", ref: "key"}`), the system checks if it is a pointer using `isConfigPointer` [typescript/packages/core/src/secrets/sources.ts:116-120]() and retrieves the secret through `config_value` [python/mirage/secrets/sources.py:27-32]() or `configValue` [typescript/packages/core/src/secrets/sources.ts:49-54](). 

Cached secret values are stored in a per-resolution mapping (`fetched`) to ensure that multiple fields fetched from the same underlying secret record result in a single fetch invocation [python/mirage/secrets/sources.py:36-39](), [typescript/packages/core/src/secrets/sources.ts:55-66]().

Sources:
- `python/mirage/secrets/sources.py:27-147`
- `typescript/packages/core/src/secrets/sources.ts:49-162`
- `python/tests/config/test_loader.py:47-81`

---

## 2. Managed References in Sessions

Session environment variables can hold static strings or managed secret references. Mirage defers secret retrieval until the variable is actively referenced in a shell command, implementing lazy loading by default [python/tests/workspace/workspace/test_fill.py:81-96](), [typescript/packages/core/src/workspace/workspace/fill.test.ts:135-149]().

```mermaid
graph TD
    subgraph "Execution Flow"
        EE["Execute Command"] --> WA["lineNodes / parse"]
        WA --> LK["Variable Lookups"]
        LK --> LF{"Fetched Cache Hit?"}
        LF -- No --> FS["fetch_secret"]
        LF -- Yes --> Ret["Return Cached Value"]
        FS --> Ret
    end

    subgraph "Code Entities"
        EE -.-> WExec["Workspace.execute"]
        WA -.-> LN["line_nodes / lineNodes"]
        LK -.-> GV["Session.vars"]
        FS -.-> FSAPI["fetch_secret / config_value"]
    end
```
**Figure 2**: Lazy Secret Resolution Pipeline during Workspace Execution.

As shown in session tests, a variable marked with a secret source remains unfetched during initial setup (`echo hi`), and is resolved on-demand when evaluated via variable expansion (`echo $TOKEN`) [python/tests/workspace/workspace/test_fill.py:81-96](). Eager fetching can be explicitly requested via configuration (`fetch: eager`) [python/tests/workspace/workspace/test_fill.py:114-136]().

Sources:
- `python/tests/workspace/workspace/test_fill.py:81-204`
- `typescript/packages/core/src/workspace/workspace/fill.test.ts:135-195`

---

## 3. Workspace Configuration & Environment Interpolation

Workspace configuration files (`workspace.yaml`) support environment variable interpolation. The `_EnvInterpolator` class walks scalar values, dictionaries, and lists, substituting `${VAR}` patterns with values from the environment mapping [python/mirage/config.py:85-127]().

```mermaid
graph TD
    subgraph "Interpolation Pipeline"
        YAML["workspace.yaml File"] --> Load["load_config / loadWorkspaceConfigFile"]
        Load --> Interp["_EnvInterpolator.apply"]
        Interp --> Check["Verify Missing Variables"]
        Check --> Valid["Validated WorkspaceConfig"]
    end

    subgraph "Code Entities"
        Load -.-> LCF["load_config"]
        Interp -.-> EI["_EnvInterpolator"]
        Check -.-> EX["ValueError (Missing Vars)"]
    end
```
**Figure 3**: Configuration Loading and Environment Interpolation Flow.

If any referenced variable is missing from the provided environment dictionary, `_EnvInterpolator` collects all missing names and raises a `ValueError` detailing the exact set of missing variables [python/mirage/config.py:121-127](). In TypeScript, `interpolateEnv` performs equivalent validation and recursive traversal [typescript/packages/node/src/config.test.ts:44-57]().

Sources:
- `python/mirage/config.py:85-127`
- `python/tests/config/test_loader.py:47-81`
- `typescript/packages/node/src/config.test.ts:44-57`

---

## 4. Node & Mount Provisioning

Before executing shell commands, Mirage builds an execution plan by analyzing syntax trees and predicting resource requirements. This is handled by the provisioning and node classification subsystems [python/mirage/workspace/node/provision_node.py:84-120](), [typescript/packages/core/src/workspace/node/provision_node.ts:118-150]().

`line_nodes` collects the parsed AST nodes along with any function bodies and alias expansions referenced by command words [python/mirage/workspace/workspace/fill.py:73-117](), [typescript/packages/core/src/workspace/workspace/fill.ts:99-131](). `guest_bound` determines whether command execution targets a guest runtime (such as Python or WASI interpreters) that receives the entire environment block as a snapshot [python/mirage/workspace/workspace/fill.py:120-150](), [typescript/packages/core/src/workspace/workspace/fill.ts:145-160]().

Admission gates (`gateCommand`) evaluate permissions and policy rules prior to command planning, ensuring unauthorized or restricted commands fail early as an honest `UNKNOWN` or `DENY` decision [python/mirage/workspace/node/provision_node.py:107-162](), [typescript/packages/core/src/workspace/node/provision_node.ts:150-185]().

Sources:
- `python/mirage/workspace/workspace/fill.py:73-151`
- `typescript/packages/core/src/workspace/workspace/fill.ts:99-160`
- `python/mirage/workspace/node/provision_node.py:84-162`
- `typescript/packages/core/src/workspace/node/provision_node.ts:118-185`

---

# Page: Resources & Backends

# Resources & Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs.json](docs/docs.json)
- [docs/home/resource-matrix.mdx](docs/home/resource-matrix.mdx)
- [docs/python/resource/databricks_volume.mdx](docs/python/resource/databricks_volume.mdx)
- [docs/python/resource/dropbox.mdx](docs/python/resource/dropbox.mdx)
- [docs/python/resource/gridfs.mdx](docs/python/resource/gridfs.mdx)
- [docs/python/resource/index.mdx](docs/python/resource/index.mdx)
- [docs/typescript/box.mdx](docs/typescript/box.mdx)
- [docs/typescript/dropbox.mdx](docs/typescript/dropbox.mdx)
- [docs/typescript/setup/databricks_volume.mdx](docs/typescript/setup/databricks_volume.mdx)
- [integ/bash/printf/basic.json](integ/bash/printf/basic.json)
- [integ/server/notion/mcp.ts](integ/server/notion/mcp.ts)
- [python/mirage/accessor/pool.py](python/mirage/accessor/pool.py)
- [python/mirage/accessor/s3.py](python/mirage/accessor/s3.py)
- [python/mirage/core/s3/client.py](python/mirage/core/s3/client.py)
- [python/mirage/core/s3/driver.py](python/mirage/core/s3/driver.py)
- [python/mirage/core/s3/read.py](python/mirage/core/s3/read.py)
- [python/mirage/core/s3/stream.py](python/mirage/core/s3/stream.py)
- [python/mirage/core/s3/watch.py](python/mirage/core/s3/watch.py)
- [python/mirage/resource/qdrant/qdrant.py](python/mirage/resource/qdrant/qdrant.py)
- [python/mirage/resource/registry.py](python/mirage/resource/registry.py)
- [python/tests/accessor/test_pool.py](python/tests/accessor/test_pool.py)
- [python/tests/core/redis/conftest.py](python/tests/core/redis/conftest.py)
- [python/tests/resource/test_registry.py](python/tests/resource/test_registry.py)
- [python/tests/resource/test_state_round_trip.py](python/tests/resource/test_state_round_trip.py)
- [typescript/packages/browser/src/resource/mongodb/mongodb.ts](typescript/packages/browser/src/resource/mongodb/mongodb.ts)
- [typescript/packages/browser/src/resource/postgres/postgres.ts](typescript/packages/browser/src/resource/postgres/postgres.ts)
- [typescript/packages/browser/src/resource/registry.ts](typescript/packages/browser/src/resource/registry.ts)
- [typescript/packages/core/src/resource/base.ts](typescript/packages/core/src/resource/base.ts)
- [typescript/packages/core/src/resource/chroma/chroma.ts](typescript/packages/core/src/resource/chroma/chroma.ts)
- [typescript/packages/core/src/resource/dify/dify.ts](typescript/packages/core/src/resource/dify/dify.ts)
- [typescript/packages/core/src/resource/lancedb/config.ts](typescript/packages/core/src/resource/lancedb/config.ts)
- [typescript/packages/core/src/resource/qdrant/config.ts](typescript/packages/core/src/resource/qdrant/config.ts)
- [typescript/packages/core/src/resource/qdrant/qdrant.ts](typescript/packages/core/src/resource/qdrant/qdrant.ts)
- [typescript/packages/core/src/resource/secrets.ts](typescript/packages/core/src/resource/secrets.ts)
- [typescript/packages/core/src/workspace/snapshot/config.ts](typescript/packages/core/src/workspace/snapshot/config.ts)
- [typescript/packages/core/src/workspace/snapshot/types.ts](typescript/packages/core/src/workspace/snapshot/types.ts)
- [typescript/packages/node/src/accessor/ssh.ts](typescript/packages/node/src/accessor/ssh.ts)
- [typescript/packages/node/src/resource/lancedb/lancedb.ts](typescript/packages/node/src/resource/lancedb/lancedb.ts)
- [typescript/packages/node/src/resource/mongodb/mongodb.ts](typescript/packages/node/src/resource/mongodb/mongodb.ts)
- [typescript/packages/node/src/resource/postgres/postgres.ts](typescript/packages/node/src/resource/postgres/postgres.ts)
- [typescript/packages/node/src/resource/registry.test.ts](typescript/packages/node/src/resource/registry.test.ts)
- [typescript/packages/node/src/resource/registry.ts](typescript/packages/node/src/resource/registry.ts)

</details>



Resources are the fundamental drivers in Mirage that bridge the gap between the unified Virtual Filesystem (VFS) and external data providers. This page provides a high-level overview of the resource architecture, the mounting mechanism, registry patterns, configuration normalization, and the matrix of supported backends.

## The BaseResource Interface & Accessor Pattern

In Mirage, a **Resource** is an object that encapsulates the logic for interacting with a specific external system (e.g., S3, Slack, or a local disk). Every resource implements a base interface that allows the `Workspace` to dispatch filesystem-like operations to it.

*   **BaseResource / Resource Interface**: The abstract base defining the contract for all backends. It handles metadata, connection lifecycle, and the registration of supported operations. [python/mirage/resource/base.py:35-68](), [typescript/packages/core/src/resource/base.ts:71-152]()
*   **Capabilities**: Resources define their behavior via flags like `caches_reads`, `supports_snapshot`, and `sizes_always_known`. These decide if data can be cached locally or if a file's size can be determined without fetching its entire content. [python/mirage/resource/base.py:38-68](), [typescript/packages/core/src/resource/base.ts:75-109]()
*   **Accessor Pattern**: Resources use an `Accessor` to perform the actual I/O. This separation allows the same resource logic to be reused across different runtimes (Python, Node.js, Browser) by swapping the underlying transport or client library, supported by connection and loop client pooling. [python/mirage/accessor/base.py:19-25](), [python/mirage/accessor/s3.py:41-70](), [typescript/packages/core/src/resource/base.ts:111-135]()

**Diagram: Resource Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["External System (AWS S3)"]
        B["Mount Point (/s3/)"]
        C["Access Policy"]
    end

    subgraph "Code Entity Space"
        A --- D["BaseResource [python/mirage/resource/base.py:35-68]()"]
        D --- E["S3Resource [spec/python/resources.json:253-260]()"]
        B --- F["build_resource [python/mirage/resource/registry.py:23]()"]
        C --- G["MountMode [python/mirage/types.py:102]()"]
    end

    E --> H["S3Accessor [python/mirage/accessor/s3.py:41-70]()"]
    F --> I["REGISTRY [python/mirage/resource/registry.py:35-163]()"]
```
Sources: [python/mirage/resource/base.py:35-68](), [python/mirage/resource/registry.py:35-163](), [typescript/packages/core/src/resource/base.ts:71-152](), [python/mirage/accessor/s3.py:41-70]()

## Registry and `build_resource`

Resources are instantiated dynamically through a central registry (`REGISTRY`) and a factory builder (`build_resource`). This decouples workspace provisioning from concrete backend class implementations and allows lazy-loading of heavy optional peer dependencies (such as `@aws-sdk/client-s3` or `redis`).

*   **Python Registry**: Maps registry string keys to `ResourceEntry` tuples containing resource and config module paths. [python/mirage/resource/registry.py:30-35]()
*   **TypeScript Registry**: Lazy-imports backend modules upon request using async factories. [typescript/packages/node/src/resource/registry.ts:38-44]()

Sources: [python/mirage/resource/registry.py:30-163](), [typescript/packages/node/src/resource/registry.ts:38-60]()

## Configuration Normalization

To ensure cross-language parity, configuration payloads are normalized between Python-style `snake_case` (used in YAML configuration files and the Python SDK) and TypeScript-idiomatic `camelCase`. 

*   Config inputs are validated against schema definitions (`S3Config`, `RedisConfig`, etc.) before resource construction.
*   Invalid configuration schemas are rejected at the door with precise error fields and codes. [typescript/packages/node/src/resource/registry.test.ts:88-108]()

Sources: [typescript/packages/node/src/resource/registry.ts:35-38](), [typescript/packages/node/src/resource/registry.test.ts:88-108]()

## Prefix Routing & Mount Modes

Mirage uses **longest-prefix match** to resolve paths to their respective resources. A mount binds a resource instance to a path prefix within a `Workspace` under a specific `MountMode`:

| Mode | Description |
| :--- | :--- |
| `READ` | Read-only access. Write operations are blocked at the VFS layer. |
| `WRITE` | Full read/write access. |
| `EXEC` | Allows execution of binaries from this mount (typically used for `Disk` or `RAM`). |

Sources: [docs/home/resource-matrix.mdx:11](), [python/mirage/resource/base.py:38-43]()

**Diagram: VFS Dispatch Flow**
```mermaid
sequenceDiagram
    participant A as Agent (Bash)
    participant W as Workspace [typescript/packages/core/src/workspace/workspace.ts]()
    participant R as MountRegistry [python/mirage/resource/registry.py]()
    participant S as S3Resource [spec/python/resources.json]()

    A->>W: cat /s3/logs/app.log
    W->>R: build_resource("s3", config)
    R-->>W: <S3Resource Instance>
    W->>S: readFile("logs/app.log")
    S-->>W: <Uint8Array>
    W-->>A: file content
```
Sources: [python/mirage/resource/registry.py:30-55](), [typescript/packages/core/src/resource/base.ts:125-130](), [python/mirage/resource/base.py:170-178]()

## Resource Matrix

The following table summarizes primary resource categories and their capabilities across runtimes.

| Category | Resources | Key Support |
| :--- | :--- | :--- |
| **Infrastructure** | RAM, Disk, Redis, SSH | `read`, `write`, `exec` |
| **Object Storage** | S3, R2, GCS, OCI, Supabase, MinIO | `read`, `write`, `snapshot` |
| **Google Workspace** | GDrive, GDocs, GSheets, Gmail, GCal | `read`, `actions` |
| **Collaboration** | GitHub, Slack, Notion, Discord, Linear | `read`, `write` (varies) |
| **Database & Analytics** | Postgres, MongoDB, Qdrant, LanceDB | `read` (query-as-path) |

Sources: [docs/home/resource-matrix.mdx:15-75](), [spec/python/resources.json:2-300]()

## Sub-Pages and Categories

For detailed configuration, credential setup, and specific command support for each backend, refer to the following sub-pages:

*   [Infrastructure Resources (RAM, Disk, Redis, SSH)](#3.1) — Covers local and core infrastructure tiers like `RAMResource`, `DiskResource`, `RedisResource`, and `SSHResource`.
*   [Object Storage Resources (S3 & compatible, R2, GCS, OCI, Supabase)](#3.2) — Deep dive into cloud-native object stores, S3-compatible aliases, credentials, and filetype-aware operations.
*   [Google Workspace Resources (GDrive, GDocs, GSheets, GSlides, Gmail, GCal)](#3.3) — Details the Google ecosystem integration, OAuth2 flows, document-to-markdown conversion, and the `gws` CLI surface.
*   [Collaboration & Productivity Resources (GitHub, Linear, Notion, Trello, Slack, Discord, Email)](#3.4) — Explains hierarchical filesystem mappings for issues, pages, messages, and channels.
*   [Database, Vector & Analytics Resources (MongoDB, Postgres, Qdrant, LanceDB, Chroma, Langfuse, W&B)](#3.5) — Covers the "Query-as-Path" pattern and observability data bindings.
*   [Cloud Storage Extras (Box, Dropbox, OneDrive, SharePoint, Nextcloud, HuggingFace, Databricks)](#3.6) — Covers additional cloud file stores, Microsoft Graph integrations, HuggingFace hub repos, and `DatabricksVolumeResource`.
*   [Writing a Custom Resource](#3.7) — Guide to using `GenericResource`, resource registration APIs (`register_resource`), entry-point plugins, and config schemas.

---

# Page: Infrastructure Resources (RAM, Disk, Redis, SSH)

# Infrastructure Resources (RAM, Disk, Redis, SSH)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/mirage/agents/pydantic_ai/backend.py](python/mirage/agents/pydantic_ai/backend.py)
- [python/mirage/cache/index/ram.py](python/mirage/cache/index/ram.py)
- [python/mirage/commands/builtin/find_eval.py](python/mirage/commands/builtin/find_eval.py)
- [python/mirage/commands/builtin/github/du.py](python/mirage/commands/builtin/github/du.py)
- [python/mirage/core/chroma/find.py](python/mirage/core/chroma/find.py)
- [python/mirage/core/dify/find.py](python/mirage/core/dify/find.py)
- [python/mirage/core/disk/find.py](python/mirage/core/disk/find.py)
- [python/mirage/core/github/find.py](python/mirage/core/github/find.py)
- [python/mirage/core/hf_buckets/find.py](python/mirage/core/hf_buckets/find.py)
- [python/mirage/core/nextcloud/find.py](python/mirage/core/nextcloud/find.py)
- [python/mirage/core/notion/find.py](python/mirage/core/notion/find.py)
- [python/mirage/core/onedrive/find.py](python/mirage/core/onedrive/find.py)
- [python/mirage/core/ram/find.py](python/mirage/core/ram/find.py)
- [python/mirage/core/redis/find.py](python/mirage/core/redis/find.py)
- [python/mirage/core/s3/find.py](python/mirage/core/s3/find.py)
- [python/mirage/core/sharepoint/find.py](python/mirage/core/sharepoint/find.py)
- [python/mirage/core/ssh/find.py](python/mirage/core/ssh/find.py)
- [python/mirage/resource/redis/redis.py](python/mirage/resource/redis/redis.py)
- [python/mirage/resource/redis/store.py](python/mirage/resource/redis/store.py)
- [python/tests/core/chroma/test_find.py](python/tests/core/chroma/test_find.py)
- [python/tests/core/dify/test_find.py](python/tests/core/dify/test_find.py)
- [python/tests/core/github/test_find.py](python/tests/core/github/test_find.py)
- [python/tests/core/hf_buckets/test_find.py](python/tests/core/hf_buckets/test_find.py)
- [python/tests/core/notion/test_find.py](python/tests/core/notion/test_find.py)
- [python/tests/core/redis/test_read.py](python/tests/core/redis/test_read.py)
- [python/tests/core/redis/test_write.py](python/tests/core/redis/test_write.py)
- [python/tests/core/sharepoint/test_find.py](python/tests/core/sharepoint/test_find.py)
- [python/tests/resource/redis/test_escape_glob.py](python/tests/resource/redis/test_escape_glob.py)
- [python/tests/resource/redis/test_redis_provider.py](python/tests/resource/redis/test_redis_provider.py)
- [python/tests/resource/redis/test_redis_store.py](python/tests/resource/redis/test_redis_store.py)
- [typescript/packages/browser/src/core/opfs/find.ts](typescript/packages/browser/src/core/opfs/find.ts)
- [typescript/packages/browser/src/resource/redis/redis_live.test.ts](typescript/packages/browser/src/resource/redis/redis_live.test.ts)
- [typescript/packages/browser/src/resource/redis/store.test.ts](typescript/packages/browser/src/resource/redis/store.test.ts)
- [typescript/packages/browser/src/resource/redis/store.ts](typescript/packages/browser/src/resource/redis/store.ts)
- [typescript/packages/core/src/core/ram/find.ts](typescript/packages/core/src/core/ram/find.ts)
- [typescript/packages/core/src/core/s3/find.ts](typescript/packages/core/src/core/s3/find.ts)
- [typescript/packages/node/src/core/disk/find.ts](typescript/packages/node/src/core/disk/find.ts)
- [typescript/packages/node/src/core/ssh/find.test.ts](typescript/packages/node/src/core/ssh/find.test.ts)
- [typescript/packages/node/src/core/ssh/find.ts](typescript/packages/node/src/core/ssh/find.ts)
- [typescript/packages/node/src/resource/redis/store.test.ts](typescript/packages/node/src/resource/redis/store.test.ts)
- [typescript/packages/node/src/resource/redis/store.ts](typescript/packages/node/src/resource/redis/store.ts)

</details>



Infrastructure resources represent the baseline storage and execution backends for a Mirage workspace. Unlike high-level SaaS integrations, these resources provide the raw block or file-level primitives required for temporary scratchpads, local development, persistent networked state, and remote server management.

## Resource Capability Matrix

Infrastructure resources are unique in their support for the `exec` mount mode in certain environments, which allows the Mirage shell to execute binaries directly from the resource.

| Resource | Class Name | Mount Modes | Implementation |
| :--- | :--- | :--- | :--- |
| **RAM** | `RAMResource` | `read`, `write`, `exec` | In-process volatile `Map`/`dict` |
| **Disk** | `DiskResource` | `read`, `write`, `exec` | Local filesystem (Node.js `fs` / Python `os`) |
| **Redis** | `RedisResource` | `read`, `write` | Networked Key-Value store (Hash/Sets) |
| **SSH** | `SSHResource` | `read`, `write` | Remote server via SFTP |

Sources: [typescript/packages/core/src/resource/ram/ram.ts:55-56](), [python/mirage/resource/redis/store.py:32-46](), [integ/cross.yaml:15-29]()

---

## RAMResource (Volatile In-Process Store)

The `RAMResource` is the default scratchpad for Mirage workspaces. It stores all data in a volatile, in-memory structure. It is primarily used for temporary file operations, piping command outputs, and as a high-speed buffer for agentic workflows.

### Implementation Details
- **Storage:** Data is held in a `RAMStore` object [typescript/packages/core/src/resource/ram/ram.ts:61-62]().
- **State Management:** Supports full serialization of the in-memory filesystem (files, directories, attributes, and modification times) via `getState()` and `loadState()` [typescript/packages/core/src/resource/ram/ram.ts:178-200]().
- **Caching:** Uses `indexTtl: 0` because the memory state is always considered fresh and does not require external invalidation [typescript/packages/core/src/resource/ram/ram.ts:60-60]().

### Code Entity Mapping: RAM Flow
The following diagram illustrates how a command interacts with the `RAMResource` via the `Workspace` and `Accessor` layer, bridging natural language intent to code entities.

**RAM Resource Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User/Agent Shell Command"]
    end

    subgraph "Code Entity Space"
        Cmd["echo 'hello' > /ram/f.txt"]
        WS["Workspace (typescript/packages/core/src/core/workspace.ts)"]
        Ops["RAM_OPS (typescript/packages/core/src/ops/ram/index.ts)"]
        Resource["RAMResource (typescript/packages/core/src/resource/ram/ram.ts)"]
        Store["RAMStore (typescript/packages/core/src/resource/ram/store.ts)"]

        User --> Cmd
        Cmd -->|execute()| WS
        WS -->|dispatch| Ops
        Ops -->|writeBytes| Resource
        Resource -->|accessor.write| Store
    end
```
Sources: [typescript/packages/core/src/resource/ram/ram.ts:37-43](), [typescript/packages/core/src/resource/ram/ram.ts:64-83](), [integ/cross.sh:40-40]()

---

## DiskResource (Local Filesystem Bridge)

`DiskResource` provides a bridge between the Mirage VFS and the host operating system's filesystem. It allows agents to interact with real files on the machine running the Mirage SDK.

### Implementation & Safety
- **Root Sandboxing:** A `root` path is required to define the boundary. Operations are typically resolved via a `resolveSafe` utility to prevent directory traversal attacks [typescript/packages/node/src/core/disk/find.ts:27-27]().
- **Native Interop:** In Node.js, it utilizes `node:fs/promises` for operations like `readdir` and `stat` [typescript/packages/node/src/core/disk/find.ts:16-16]().

### Find Operation Logic
The `find` implementation for `DiskResource` performs a recursive walk of the host directory, applying predicates for size, type, and modification time [typescript/packages/node/src/core/disk/find.ts:55-135]().

Sources: [typescript/packages/node/src/core/disk/find.ts:1-53](), [integ/cross.yaml:19-22]()

---

## RedisResource

Mirage uses Redis as a persistent networked store. It is frequently used for sharing state between a local CLI and a remote execution environment.

### Redis Storage Layout
The `RedisStore` maps filesystem concepts to Redis primitives:
- **Files:** Stored as standard keys with a `file:` prefix [python/mirage/resource/redis/store.py:76-77]() and over Upstash REST in browser packages [typescript/packages/browser/src/resource/redis/store.ts:148-161]().
- **Directories:** Stored in a Redis `SET` under a `dir` key [python/mirage/resource/redis/store.py:79-80]().
- **Attributes:** Stored in Redis `HASH` structures [python/mirage/resource/redis/store.py:85-86]().
- **Efficiency:** Uses `GETRANGE` for partial file reads, allowing efficient access to large files without transferring the whole blob [python/mirage/resource/redis/store.py:108-138]().

### Shared Infrastructure Pattern
Mirage supports bidirectional cross-language interop (Python and TypeScript) over Redis mounts, ensuring that a snapshot taken by one can be loaded and read by the other [integ/cross.sh:2-4]().

Sources: [python/mirage/resource/redis/store.py:71-140](), [typescript/packages/browser/src/resource/redis/store.ts:148-168](), [integ/cross.sh:122-123](), [integ/cross.yaml:24-29]()

---

## SSHResource (Remote Filesystem)

`SSHResource` enables the Mirage VFS to span across network boundaries, mounting a remote server's filesystem via SFTP.

### Implementation Details
- **SFTP Client:** Built on the `ssh2` library in TypeScript [typescript/packages/node/src/core/ssh/find.ts:15-15]() and `asyncssh` in Python [python/mirage/core/ssh/find.py:15-25]().
- **Remote Traversal:** The `find` operation is implemented by recursively calling `sftp.readdir` and `sftp.stat` on the remote host [typescript/packages/node/src/core/ssh/find.ts:92-134]().
- **Path Resolution:** Remote paths are joined relative to a configured `root` on the target server [typescript/packages/node/src/core/ssh/find.ts:136-140]().

### Code Entity Mapping: SSH Find Flow
The following diagram connects user shell intent to concrete classes and functions in the SSH subsystem.

**SSH Find Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["Agent: find /remote/logs -name '*.log'"]
    end

    subgraph "Code Entity Space"
        Find["find() (typescript/packages/node/src/core/ssh/find.ts:155-200)"]
        SSHR["SSHResource"]
        SSHA["SSHAccessor"]
        SFTP["sftp.readdir / stat (typescript/packages/node/src/core/ssh/find.ts:96-134)"]

        NL --> Find
        Find --> SSHR
        SSHR --> SSHA
        SSHA --> SFTP
    end
```
Sources: [typescript/packages/node/src/core/ssh/find.ts:96-200](), [python/mirage/core/ssh/find.py:28-83]()

---

## Configuration & Usage Patterns

Infrastructure resources are configured in `workspace.yaml` (or `cross.yaml` in integration tests). They support `command_limits` to restrict specific tools, such as capping `cat` output length on a per-mount basis [integ/cross.yaml:39-44]().

### Example Configuration (`cross.yaml`)
```yaml
mounts:
  /ram:
    resource: ram
  /disk:
    resource: disk
    config:
      root: ${CROSS_DISK_ROOT}
  /redis:
    resource: redis
    config:
      url: ${REDIS_URL}
      key_prefix: ${CROSS_REDIS_PREFIX}
```
Sources: [integ/cross.yaml:15-29](), [integ/cross.sh:8-20]()

---

# Page: Object Storage Resources (S3 & compatible, R2, GCS, OCI, Supabase)

# Object Storage Resources (S3 & compatible, R2, GCS, OCI, Supabase)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/typescript/s3/s3_write.ts](examples/typescript/s3/s3_write.ts)
- [integ/server/notion/mcp.ts](integ/server/notion/mcp.ts)
- [python/mirage/accessor/pool.py](python/mirage/accessor/pool.py)
- [python/mirage/accessor/s3.py](python/mirage/accessor/s3.py)
- [python/mirage/core/object_store/readdir.py](python/mirage/core/object_store/readdir.py)
- [python/mirage/core/object_store/stat.py](python/mirage/core/object_store/stat.py)
- [python/mirage/core/s3/client.py](python/mirage/core/s3/client.py)
- [python/mirage/core/s3/driver.py](python/mirage/core/s3/driver.py)
- [python/mirage/core/s3/read.py](python/mirage/core/s3/read.py)
- [python/mirage/core/s3/stream.py](python/mirage/core/s3/stream.py)
- [python/mirage/core/s3/watch.py](python/mirage/core/s3/watch.py)
- [python/mirage/observe/context.py](python/mirage/observe/context.py)
- [python/mirage/observe/record.py](python/mirage/observe/record.py)
- [python/mirage/resource/qdrant/qdrant.py](python/mirage/resource/qdrant/qdrant.py)
- [python/mirage/workspace/snapshot/drift.py](python/mirage/workspace/snapshot/drift.py)
- [python/tests/accessor/test_pool.py](python/tests/accessor/test_pool.py)
- [python/tests/core/object_store/test_du.py](python/tests/core/object_store/test_du.py)
- [python/tests/core/object_store/test_stat.py](python/tests/core/object_store/test_stat.py)
- [python/tests/e2e/test_s3_request_counts.py](python/tests/e2e/test_s3_request_counts.py)
- [python/tests/observe/test_context.py](python/tests/observe/test_context.py)
- [python/tests/workspace/test_snapshot_drift.py](python/tests/workspace/test_snapshot_drift.py)
- [typescript/packages/browser/src/resource/s3/s3.ts](typescript/packages/browser/src/resource/s3/s3.ts)
- [typescript/packages/core/src/commands/builtin/discord/head.ts](typescript/packages/core/src/commands/builtin/discord/head.ts)
- [typescript/packages/core/src/commands/builtin/discord/wc.test.ts](typescript/packages/core/src/commands/builtin/discord/wc.test.ts)
- [typescript/packages/core/src/commands/builtin/generic_bind/builders/jq.ts](typescript/packages/core/src/commands/builtin/generic_bind/builders/jq.ts)
- [typescript/packages/core/src/commands/builtin/generic_bind/factory.test.ts](typescript/packages/core/src/commands/builtin/generic_bind/factory.test.ts)
- [typescript/packages/core/src/commands/builtin/slack/tree.test.ts](typescript/packages/core/src/commands/builtin/slack/tree.test.ts)
- [typescript/packages/core/src/commands/builtin/slack/wc.test.ts](typescript/packages/core/src/commands/builtin/slack/wc.test.ts)
- [typescript/packages/core/src/core/object_store/du.test.ts](typescript/packages/core/src/core/object_store/du.test.ts)
- [typescript/packages/core/src/core/object_store/readdir.ts](typescript/packages/core/src/core/object_store/readdir.ts)
- [typescript/packages/core/src/core/object_store/stat.test.ts](typescript/packages/core/src/core/object_store/stat.test.ts)
- [typescript/packages/core/src/core/object_store/stat.ts](typescript/packages/core/src/core/object_store/stat.ts)
- [typescript/packages/core/src/core/s3/read.ts](typescript/packages/core/src/core/s3/read.ts)
- [typescript/packages/core/src/core/s3/stat.ts](typescript/packages/core/src/core/s3/stat.ts)
- [typescript/packages/core/src/core/s3/stream.ts](typescript/packages/core/src/core/s3/stream.ts)
- [typescript/packages/core/src/observe/context.test.ts](typescript/packages/core/src/observe/context.test.ts)
- [typescript/packages/core/src/observe/context.ts](typescript/packages/core/src/observe/context.ts)
- [typescript/packages/core/src/observe/record.ts](typescript/packages/core/src/observe/record.ts)
- [typescript/packages/core/src/workspace/snapshot/drift.test.ts](typescript/packages/core/src/workspace/snapshot/drift.test.ts)
- [typescript/packages/core/src/workspace/snapshot/drift.ts](typescript/packages/core/src/workspace/snapshot/drift.ts)
- [typescript/packages/core/src/workspace/snapshot_drift.test.ts](typescript/packages/core/src/workspace/snapshot_drift.test.ts)
- [typescript/packages/node/src/accessor/ssh.ts](typescript/packages/node/src/accessor/ssh.ts)
- [typescript/packages/node/src/resource/s3/s3.ts](typescript/packages/node/src/resource/s3/s3.ts)
- [typescript/packages/node/src/resource/s3/s3_complex.test.ts](typescript/packages/node/src/resource/s3/s3_complex.test.ts)

</details>



This section covers the cloud object storage backends supported by Mirage. These resources allow agents to interact with cloud buckets (AWS S3, Cloudflare R2, Google Cloud Storage, Oracle Cloud Infrastructure, and Supabase Storage) as if they were local directories. All these resources leverage S3-compatible APIs for standardized access patterns while providing advanced features like content drift detection and version pinning.

## Architecture Overview

Mirage provides specialized resource classes for each cloud provider. While they all ultimately use the S3 protocol, the specific `Resource` implementations handle provider-specific endpoint construction, authentication schemes (HMAC vs. IAM), and regional configurations.

### Code Entity Mapping: Natural Language to Code

The following diagram maps the cloud providers to their corresponding implementation classes and the core accessor that drives them.

**Cloud Storage Resource Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        S3["AWS S3"]
        R2["Cloudflare R2"]
        GCS["Google Cloud Storage"]
        OCI["Oracle Cloud (OCI)"]
        SUPA["Supabase Storage"]
    end

    subgraph "Code Entity Space (TypeScript/Python)"
        S3R["S3Resource"]
        R2R["R2Resource"]
        GCSR["GCSResource"]
        OCIR["OCIResource"]
        SUPAR["SupabaseResource"]
        S3A["S3Accessor"]
        OSD["ObjectStoreDriver"]
    end

    subgraph "Implementation Files"
        S3_TS["typescript/packages/node/src/resource/s3/s3.ts"]
        S3_PY["python/mirage/core/s3/driver.py"]
        ACC_TS["typescript/packages/core/src/accessor/s3.ts"]
        ACC_PY["python/mirage/accessor/s3.py"]
        OSD_PY["python/mirage/core/object_store/driver.py"]
    end

    S3 --> S3R
    R2 --> R2R
    GCS --> GCSR
    OCI --> OCIR
    SUPA --> SUPAR

    S3R & R2R & GCSR & OCIR & SUPAR --> S3A
    S3A --> OSD
    S3R -.-> S3_TS
    S3_PY -.-> OSD
    OSD -.-> OSD_PY
    S3A -.-> ACC_TS
    S3A -.-> ACC_PY
```
Sources: [typescript/packages/node/src/resource/s3/s3.ts:17-31](), [python/mirage/accessor/s3.py:42-45](), [python/mirage/core/object_store/driver.py:17-40](), [python/mirage/core/s3/driver.py:16-18]()

---

## Supported Resources & Configuration

### AWS S3 (`S3Resource`)
The standard S3 resource supports both explicit credential passing and local AWS profile resolution. It is defined in both Python and TypeScript, using `S3Config` for initialization.

| Variable | Description |
| :--- | :--- |
| `bucket` | The name of the S3 bucket to mount. |
| `region` | The AWS region (e.g., `us-east-1`). |
| `aws_access_key_id` | IAM User Access Key. |
| `aws_secret_access_key` | IAM User Secret Key. |
| `path_style` | Whether to force path-style addressing (default `false`). |
| `endpoint_url` | Custom endpoint URL for S3-compatible services. |
| `key_prefix` | Optional key prefix to restrict access within the bucket. |

Sources: [python/mirage/accessor/s3.py:25-34](), [typescript/packages/node/src/resource/s3/s3.ts:33-42]()

### Cloudflare R2, GCS, OCI, and Supabase
These providers are supported via the `S3Resource` (or specialized subclasses) by configuring the `endpoint_url` and specific S3-compatibility settings:

*   **Cloudflare R2**: Requires an endpoint URL in the format `https://<account_id>.r2.cloudflarestorage.com`.
*   **GCS**: Accessed via the Interoperability layer using HMAC keys.
*   **Supabase**: Requires `path_style: true` and a project-specific endpoint.

---

## Implementation Details

### Data Flow: Command Execution to Object Storage
When an agent runs a command like `cat` on a file residing in an S3-mounted path, the request is dispatched through the `S3Accessor`.

**Object Storage Read Pipeline**
```mermaid
sequenceDiagram
    participant A as Agent (Shell)
    participant V as Workspace (VFS)
    participant S as S3Resource::readFile
    participant C as S3::read_stream
    participant SDK as aioboto3 (GetObject)

    A->>V: execute("cat /s3/data.txt")
    V->>S: readFile(PathSpec)
    S->>C: read_stream(accessor, PathSpec)
    C->>C: revision_for(virtualPath)
    C->>SDK: get_object(Bucket, Key, VersionId?)
    SDK-->>C: Response (Body, ETag, VersionId)
    C->>C: record_stream("read", virtualPath, fingerprint, revision)
    C-->>S: AsyncIterator[bytes]
    S-->>V: AsyncIterator[bytes]
    V-->>A: stdout
```
Sources: [python/mirage/core/s3/stream.py:35-87](), [python/mirage/resource/s3.py:100-102](), [python/mirage/observe/context.py:190-208]()

### Directory Operations and Deletion Logic
Object storage backends use the `ObjectStoreDriver` to implement POSIX-like filesystem semantics over flat key-value stores.

*   **Unlink**: `make_unlink` performs a single-key deletion. It also calls `invalidate_ancestors` because deleting the last key under a prefix makes implied parent directories disappear [python/mirage/core/object_store/remove.py:23-41](), [typescript/packages/core/src/core/object_store/remove.ts:27-42]().
*   **Recursive Removal**: `make_remove_prefix` handles `rm -r` by deleting all keys matching a prefix and invalidating the entire cached subtree [python/mirage/core/object_store/remove.py:44-68](), [typescript/packages/core/src/core/object_store/remove.ts:51-70]().
*   **Rmdir**: `make_rmdir` enforces POSIX `rmdir(2)` semantics by refusing to delete a prefix if it contains any children other than the directory marker [python/mirage/core/object_store/remove.py:71-129](), [typescript/packages/core/src/core/object_store/remove.ts:95-124]().

### Filetype-Aware Search (`find`)
Object storage resources use `make_find` to generate a resource-specific `find` implementation. This leverages `FindEntry` metadata and a `PredNode` tree to filter results by name, type, size, and emptiness [python/mirage/core/object_store/find.py:15-18](), [python/mirage/commands/builtin/find_eval.py:40-93]().

**Search Predicate Evaluation**
```mermaid
graph TD
    subgraph "find Command Logic"
        FE["FindEntry (key, name, kind, depth)"]
        PT["PredNode (And/Or/Not/Name/Path/Type)"]
    end

    subgraph "Evaluation Pipeline"
        EP["eval_predicate(node, entry)"]
        KP["keep(entry, tree, min_depth)"]
        ES["emit_start_path(...)"]
    end

    FE --> KP
    PT --> EP
    KP --> EP
    EP --> ES
```
Sources: [python/mirage/commands/builtin/find_eval.py:136-156](), [python/mirage/commands/builtin/find_eval.py:196-199](), [python/mirage/commands/builtin/find_eval.py:202-216]()

### Snapshotting and Drift Detection
Object storage resources in Mirage support sophisticated state management:

1.  **Fingerprinting**: During a `read` operation, Mirage captures the `ETag` (fingerprint) and `VersionId` (revision) from the S3 response [python/mirage/core/s3/stream.py:72-74]().
2.  **Revision Pinning**: When a Workspace is loaded from a snapshot, Mirage uses `push_revisions` to install a map of paths to specific `VersionId`s [python/mirage/observe/context.py:220-225](). Subsequent reads consult `revision_for(path)` and inject the `VersionId` into the S3 request [python/mirage/core/s3/stream.py:63-64]().
3.  **Drift Detection**: If a bucket does not support versioning, Mirage compares the `ETag` at reload time. If the upstream content has changed, it can raise a `ContentDriftError` depending on the `DriftPolicy`. The `DriftQueue` manages these checks, draining them on the first async operation [python/mirage/workspace/snapshot/drift.py:59-123]().
    *   `ContentDriftError` is raised when a live fingerprint differs from the recorded one [python/mirage/workspace/snapshot/drift.py:32-57]().
    *   `install_fingerprints` handles the logic of pinning revisions and queuing drift checks based on the `DriftPolicy` [python/mirage/workspace/snapshot/drift.py:174-273]().
    *   Tests for drift detection are found in [python/tests/workspace/test_snapshot_drift.py:71-108]() and [typescript/packages/core/src/workspace/snapshot_drift.test.ts:50-71]().

### Optimized Operations
*   **Stat Fast-Path**: The `stat` implementation first checks the `IndexCacheStore` populated by `readdir`. If the parent directory was already listed and the child is missing, it throws `ENOENT` immediately, avoiding a network round-trip [python/mirage/core/object_store/stat.py:55-83]().
*   **Streaming**: Large files are handled via `read_stream` (Python) or `readStream` (TS), which yield chunks and update the `OpRecord` byte count incrementally [python/mirage/core/s3/stream.py:35-87](), [typescript/packages/core/src/core/s3/stream.ts:23-77]().
*   **Range Reads**: Commands like `tail` or filetype-aware headers (Parquet) use `range_read` to fetch specific byte offsets [python/mirage/core/s3/stream.py:89-102](), [typescript/packages/core/src/core/s3/stream.ts:79-88]().

### Directory Emulation
Since S3 is a flat key-value store, Mirage emulates directories by:
1.  Appending a trailing slash to prefixes [python/mirage/core/object_store/stat.py:47-47]().
2.  Using `ListObjectsV2` with a `Delimiter: '/'` to probe for "CommonPrefixes" [python/mirage/core/s3/driver.py:105-110]().

Sources: [python/mirage/core/object_store/stat.py:47-47](), [python/mirage/core/object_store/remove.py:105-110](), [typescript/packages/core/src/core/object_store/remove.ts:102-109]()

---

# Page: Google Workspace Resources (GDrive, GDocs, GSheets, GSlides, Gmail, GCal)

# Google Workspace Resources (GDrive, GDocs, GSheets, GSlides, Gmail, GCal)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python/cli/gws.mdx](docs/python/cli/gws.mdx)
- [docs/python/resource/gdrive.mdx](docs/python/resource/gdrive.mdx)
- [docs/typescript/cli/gws.mdx](docs/typescript/cli/gws.mdx)
- [integ/fixtures/gdocs-tabs/v1.json](integ/fixtures/gdocs-tabs/v1.json)
- [integ/prisma/gws.prisma](integ/prisma/gws.prisma)
- [integ/resources/google/g.json](integ/resources/google/g.json)
- [integ/resources/google/gapp.json](integ/resources/google/gapp.json)
- [integ/resources/google/gapp_tabs.json](integ/resources/google/gapp_tabs.json)
- [integ/runners/python/adapters/__init__.py](integ/runners/python/adapters/__init__.py)
- [integ/runners/typescript/adapters/index.ts](integ/runners/typescript/adapters/index.ts)
- [integ/server/gws/docs/batch.ts](integ/server/gws/docs/batch.ts)
- [integ/server/gws/docs/body.ts](integ/server/gws/docs/body.ts)
- [integ/server/gws/docs/routes.ts](integ/server/gws/docs/routes.ts)
- [python/mirage/commands/cli/builtin/gws/docs/write.py](python/mirage/commands/cli/builtin/gws/docs/write.py)
- [python/mirage/core/gdocs/read.py](python/mirage/core/gdocs/read.py)
- [python/mirage/core/gdocs/readdir.py](python/mirage/core/gdocs/readdir.py)
- [python/mirage/core/gdocs/write.py](python/mirage/core/gdocs/write.py)
- [python/mirage/core/gdrive/__init__.py](python/mirage/core/gdrive/__init__.py)
- [python/mirage/core/gdrive/read.py](python/mirage/core/gdrive/read.py)
- [python/mirage/core/gdrive/readdir.py](python/mirage/core/gdrive/readdir.py)
- [python/mirage/core/gmail/readdir.py](python/mirage/core/gmail/readdir.py)
- [python/mirage/core/google/drive.py](python/mirage/core/google/drive.py)
- [python/mirage/core/gsheets/readdir.py](python/mirage/core/gsheets/readdir.py)
- [python/mirage/core/gslides/readdir.py](python/mirage/core/gslides/readdir.py)
- [python/mirage/resource/gdocs/prompt.py](python/mirage/resource/gdocs/prompt.py)
- [python/tests/core/gdocs/test_read.py](python/tests/core/gdocs/test_read.py)
- [python/tests/core/gdocs/test_write.py](python/tests/core/gdocs/test_write.py)
- [python/tests/core/gdrive/test_read.py](python/tests/core/gdrive/test_read.py)
- [python/tests/core/gdrive/test_readdir.py](python/tests/core/gdrive/test_readdir.py)
- [python/tests/core/gdrive/test_stat.py](python/tests/core/gdrive/test_stat.py)
- [python/tests/core/google/test_drive.py](python/tests/core/google/test_drive.py)
- [python/tests/resource/gdocs/test_prompt.py](python/tests/resource/gdocs/test_prompt.py)
- [scripts/check_docs_frontmatter.py](scripts/check_docs_frontmatter.py)
- [typescript/packages/core/src/commands/cli/builtin/gws/docs/write.ts](typescript/packages/core/src/commands/cli/builtin/gws/docs/write.ts)
- [typescript/packages/core/src/core/gdocs/read.test.ts](typescript/packages/core/src/core/gdocs/read.test.ts)
- [typescript/packages/core/src/core/gdocs/read.ts](typescript/packages/core/src/core/gdocs/read.ts)
- [typescript/packages/core/src/core/gdrive/read.test.ts](typescript/packages/core/src/core/gdrive/read.test.ts)
- [typescript/packages/core/src/core/gdrive/read.ts](typescript/packages/core/src/core/gdrive/read.ts)
- [typescript/packages/core/src/core/gdrive/readdir.test.ts](typescript/packages/core/src/core/gdrive/readdir.test.ts)
- [typescript/packages/core/src/core/gdrive/readdir.ts](typescript/packages/core/src/core/gdrive/readdir.ts)
- [typescript/packages/core/src/core/gdrive/stat.test.ts](typescript/packages/core/src/core/gdrive/stat.test.ts)
- [typescript/packages/core/src/core/google/drive.test.ts](typescript/packages/core/src/core/google/drive.test.ts)
- [typescript/packages/core/src/core/google/drive.ts](typescript/packages/core/src/core/google/drive.ts)
- [typescript/packages/core/src/resource/gdocs/prompt.ts](typescript/packages/core/src/resource/gdocs/prompt.ts)
- [typescript/packages/core/src/resource/gdrive/prompt.ts](typescript/packages/core/src/resource/gdrive/prompt.ts)

</details>



This page details the implementation and configuration of Google ecosystem resources within Mirage. These resources allow agents to interact with Google Workspace as a virtual filesystem, enabling operations like reading documents, listing drive contents, and managing spreadsheets through standard shell commands.

## Overview

The Google Workspace resources leverage the **OAuth2** protocol with refresh tokens to maintain persistent access. The system is designed around a unified token management strategy that handles the exchange of refresh tokens for short-lived access tokens transparently via a `TokenManager` [python/mirage/core/google/client.py:20-27]().

The following resources are supported:
*   **GDriveResource**: Interfaces with the Google Drive API v3 for file listing and metadata management [python/mirage/core/google/drive.py:129-130]().
*   **GDocsResource**: Interfaces with the Google Docs API v1 for reading and exporting document content [python/mirage/core/gdrive/read.py:122-123]().
*   **GSheetsResource**: Interfaces with the Google Sheets API for spreadsheet manipulation and JSON rendering [python/mirage/core/gdrive/read.py:124-125]().
*   **GSlidesResource**: Interfaces with the Google Slides API for presentation content access [python/mirage/core/gdrive/read.py:126-127]().
*   **GmailResource**: Interfaces with the Gmail API for email management, including label-based navigation and native search push-down [python/mirage/commands/builtin/gmail/rg.py:38-40]().
*   **GCalResource**: Interfaces with the Google Calendar API for calendar event management [integ/runners/python/adapters/__init__.py:65-66]().

## OAuth2 Authentication Flow

Mirage uses a "Desktop App" OAuth flow. This requires a `client_id`, `client_secret`, and a `refresh_token` provided via environment variables.

### Token Acquisition Process
The flow from natural language setup to code-ready credentials follows this path:

1.  **Project Creation**: Create a Google Cloud Project and enable relevant APIs (Drive, Docs, etc.).
2.  **Consent & Scopes**: Configure the OAuth consent screen with necessary scopes.
3.  **Authorization**: Generate an authorization code using a browser-based URL with `access_type=offline` to ensure a refresh token is issued.
4.  **Exchange**: Use a script or CLI to exchange the authorization code for the `refresh_token`.

### Data Flow: Authentication to Resource Access

The following diagram bridges the environment configuration to the internal resource initialization and command execution.

**Mirage Google Auth and Command Dispatch**
```mermaid
graph TD
    subgraph "Natural Language Space (Env)"
        ENV_ID["GOOGLE_CLIENT_ID"]
        ENV_SEC["GOOGLE_CLIENT_SECRET"]
        ENV_REF["GOOGLE_REFRESH_TOKEN"]
    end

    subgraph "Code Entity Space (Python SDK)"
        GA["GmailAccessor"]
        GDA["GDriveAccessor"]
        TM["TokenManager (mirage.core.google.client.TokenManager)"]
        RG_CMD["rg (ripgrep) handler"]
        READ_FUNC["read() function (mirage.core.gdrive.read.read)"]
    end

    ENV_ID --> TM
    ENV_SEC --> TM
    ENV_REF --> TM
    
    TM --> GA
    TM --> GDA
    
    GA -- "provides context to" --> RG_CMD
    GDA -- "provides context to" --> READ_FUNC
    
    RG_CMD -- "calls native search" --> GAPI
    READ_FUNC -- "calls" --> GAPI
    
    subgraph "Infrastructure Space"
        GAPI["Google Workspace APIs"]
    end
```
Sources: [python/mirage/core/google/client.py:20-24](), [python/mirage/commands/builtin/gmail/rg.py:15-31](), [python/mirage/core/gdrive/read.py:19-32]()

## Resource Implementation Details

### Google Drive (GDriveResource)
The Drive resource acts as the primary entry point for navigating the Google Workspace hierarchy. It maps Google Drive's folder structure to a virtual directory tree.

*   **Readdir and Shared Drives**: `readdir` enumerates both My Drive and Shared Drives. Shared Drive names are deduplicated using `unique_shared_drive_name` [python/mirage/core/gdrive/readdir.py:30-38]().
*   **Virtual Extensions**: Google-native files are assigned virtual extensions to distinguish them from binary files: `.gdoc.json`, `.gsheet.json`, and `.gslide.json` [python/mirage/core/google/drive.py:28-34]().
*   **Versioned Reads**: Mirage supports pinned snapshot reads via `read_file_versioned`, which captures fingerprints and revisions for consistency [python/mirage/core/gdrive/read.py:45-85]().

### Google Sheets, Docs, and Slides
These resources render their native Google content into a structured JSON format upon reading.
*   **Rendering**: The `read` function detects the resource type (e.g., `gdrive/gdoc`) and calls specific renderers like `read_doc` or `read_spreadsheet` [python/mirage/core/gdrive/read.py:122-127]().
*   **Byte Ranges**: For rendered JSON files, byte-range offsets are applied to the resulting string rather than the remote API call [python/mirage/core/gdrive/read.py:95-100]().
*   **Document Tabs**: For Google Docs, `read_doc` [python/mirage/core/gdocs/read.py:30-51]() fetches the full document JSON, including all tabs, by setting `includeTabsContent=true`. This ensures that multi-tab documents are not truncated and all content is available. The `.gdoc.json` representation always uses this tab-aware shape [docs/python/cli/gws.mdx:128-129]().
    *   When writing to Google Docs, the `gws docs write` helper can target specific tabs using the `--tab` flag. If no tab is specified, it defaults to the first tab [docs/python/cli/gws.mdx:140-141]().
    *   The `PROMPT` for `GDocsResource` [python/mirage/resource/gdocs/prompt.py:15-90]() details the `.gdoc.json` structure, including how tabs are represented and useful `jq` paths for extracting information.

### Gmail (GmailResource)
Exposes the Gmail inbox as a directory structure (Labels -> Dates -> Messages).
*   **Native Search Push-down**: The `rg` (ripgrep) command for Gmail attempts to push the search query to the Gmail API using `search_messages` for performance [python/mirage/commands/builtin/gmail/rg.py:47-63]().
*   **Scope Detection**: The system detects the search scope (e.g., specific label or date) to refine the native API query [python/mirage/commands/builtin/gmail/rg.py:49-50]().

## Resource Command Pattern

Google resources implement standard Unix-like commands. The implementation follows a pattern where an `Accessor` provides the necessary API client configuration, and a core `readdir` or `stat` function handles the specific Google API calls.

**Google Resource Command Execution Flow**
```mermaid
sequenceDiagram
    participant W as "Workspace"
    participant C as "rg command handler"
    participant A as "GmailAccessor"
    participant S as "search_messages (mirage.core.gmail.search.search_messages)"
    participant G as "Gmail API"

    W->>C: "execute('rg \"invoice\" /gmail/INBOX')"
    C->>A: "get_token_manager()"
    alt "Native Search Eligible"
        C->>S: "search_messages(pattern, label='INBOX')"
        S->>G: "GET /gmail/v1/users/me/messages?q=..."
        G-->>S: "message list"
        S-->>C: "formatted records"
    else "Generic Fallback"
        C->>G: "readdir / read loop"
        G-->>C: "file bytes"
    end
    C-->>W: "command output"
```
Sources: [python/mirage/commands/builtin/gmail/rg.py:47-75](), [python/mirage/core/gdrive/readdir.py:41-85]()

## GWS CLI Surface

Mirage provides a built-in `gws` CLI that mirrors the upstream `googleworkspace/cli` project, offering both direct API passthroughs and ergonomic helpers [docs/python/cli/gws.mdx:7-10]().

### Installation
The `gws` CLI can be registered with a `Workspace` instance, associating it with a `GoogleConfig` [docs/python/cli/gws.mdx:19-28]().
```python
from mirage import Workspace
from mirage.commands.cli.builtin.gws import GWS
from mirage.core.google.config import GoogleConfig
from mirage.resource.gmail import GmailResource

config = GoogleConfig(client_id="...", client_secret="...", refresh_token="...")
ws = Workspace({"/mail": GmailResource(config)})
ws.register_cli("gws", GWS, config.model_dump())
```
Sources: [docs/python/cli/gws.mdx:19-28](), [docs/typescript/cli/gws.mdx:20-25]()

### Verbs
The `gws` CLI supports various services like `drive`, `sheets`, `docs`, `slides`, and `gmail`. The command structure allows for API passthrough or helper functions [docs/python/cli/gws.mdx:37-43]().
```bash
gws <service> <resource> <method> [--params JSON] [--json JSON]   # API passthrough
gws <service> <helper> [flags]                                    # ergonomic helper
```
Sources: [docs/python/cli/gws.mdx:37-43](), [docs/typescript/cli/gws.mdx:37-43]()

#### API Passthrough
Directly calls corresponding API methods. `--params` fills URL parameters, `--json` provides the request body, and output is compact JSON [docs/python/cli/gws.mdx:51-58]().
```bash
# List Drive files
gws drive files list --params '{"q": "name contains \'report\'"}'

# Read a Gmail message raw
gws gmail users messages get --params '{"userId": "me", "id": "msg123"}'

# Batch-update a spreadsheet
gws sheets spreadsheets batchUpdate \
  --params '{"spreadsheetId": "SHEET_ID"}' \
  --json '{"requests": [...]}'
```
Sources: [docs/python/cli/gws.mdx:61-75](), [docs/typescript/cli/gws.mdx:59-74]()

#### Folder Scope
A `folder_id` in the configuration scopes what the CLI creates, ensuring new files land in the specified folder [docs/python/cli/gws.mdx:80-82](). Reads are not scoped; `gws drive files list` still sees the entire account [docs/python/cli/gws.mdx:105-106]().

#### Document Tabs
The `gws` CLI handles document tabs for Google Docs.
*   `gws docs documents get` with `includeTabsContent: true` retrieves all tabs, matching the `.gdoc.json` format served by mounts [docs/python/cli/gws.mdx:134-135]().
*   `gws docs write` without `--tab` appends to the first tab. With `--tab <tab-id>`, it targets a specific tab [docs/python/cli/gws.mdx:140-141]().
*   An unknown `tabId` will result in an error and a non-zero exit code, and the document will remain unchanged [integ/resources/google/gapp_tabs.json:117-141]().

#### Helpers
Mirage provides ergonomic helpers for common tasks, such as sending emails or reading/writing spreadsheet ranges [docs/python/cli/gws.mdx:148-160]().
```bash
gws gmail send --to "user@example.com" --subject "Hello" --body "Hi there"
gws sheets read --spreadsheet SHEET_ID --range "Sheet1!A1:C10"
```
Sources: [docs/python/cli/gws.mdx:148-160](), [docs/typescript/cli/gws.mdx:147-160]()

## Scopes and Permissions

The level of access is determined by the scopes configured during the OAuth setup.

| Scope | Purpose |
| :--- | :--- |
| `https://www.googleapis.com/auth/drive` | Full access to Drive (list, create, delete) [python/mirage/core/google/drive.py:129-130]() |
| `https://www.googleapis.com/auth/spreadsheets` | Read and write Google Sheets [python/mirage/core/gdrive/read.py:124-125]() |
| `https://www.googleapis.com/auth/gmail.readonly` | Read-only access to Gmail messages [python/mirage/commands/builtin/gmail/rg.py:53-59]() |
| `https://www.googleapis.com/auth/documents` | Read and write Google Docs [python/mirage/core/gdrive/read.py:122-123]() |
| `https://www.googleapis.com/auth/calendar` | Read and write Google Calendar events [integ/runners/python/adapters/__init__.py:65-66]() |

## Setup and Persistence

1.  **Environment Variables**: Resources are initialized using config objects that consume environment variables (e.g., `GOOGLE_CLIENT_ID`).
2.  **Caching**: All Google resources utilize an `IndexCacheStore` to minimize API rate limiting. `readdir` will populate the cache for future lookups [python/mirage/core/gdrive/readdir.py:52-57]().
3.  **Shared Drive Enumeration**: Shared Drive enumeration is performed best-effort; if the account lacks permissions, it falls back to My Drive content [python/mirage/core/gdrive/readdir.py:131-141]().

Sources: [python/mirage/core/gdrive/readdir.py:1-160](), [python/mirage/core/gdrive/read.py:1-131](), [python/mirage/commands/builtin/gmail/rg.py:1-75](), [docs/python/cli/gws.mdx:1-164](), [docs/typescript/cli/gws.mdx:1-163](), [python/mirage/core/gdocs/read.py:1-62](), [typescript/packages/core/src/core/gdocs/read.ts:1-56](), [python/mirage/resource/gdocs/prompt.py:1-112](), [typescript/packages/core/src/resource/gdocs/prompt.ts:1-110](), [integ/resources/google/gapp_tabs.json:1-213]()

---

# Page: Collaboration & Productivity Resources (GitHub, Linear, Notion, Trello, Slack, Discord, Email)

# Collaboration & Productivity Resources (GitHub, Linear, Notion, Trello, Slack, Discord, Email)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python/resource/notion.mdx](docs/python/resource/notion.mdx)
- [docs/typescript/setup/notion.mdx](docs/typescript/setup/notion.mdx)
- [examples/typescript/notion/notion.ts](examples/typescript/notion/notion.ts)
- [integ/fixtures/github/cli.json](integ/fixtures/github/cli.json)
- [integ/fixtures/github/v1.json](integ/fixtures/github/v1.json)
- [integ/fixtures/selftest/alt.json](integ/fixtures/selftest/alt.json)
- [integ/prisma/github.prisma](integ/prisma/github.prisma)
- [integ/server/databricks/store.ts](integ/server/databricks/store.ts)
- [integ/server/gcs/routes.ts](integ/server/gcs/routes.ts)
- [integ/server/gcs/selftest.ts](integ/server/gcs/selftest.ts)
- [integ/server/gcs/store.ts](integ/server/gcs/store.ts)
- [integ/server/github/actions.ts](integ/server/github/actions.ts)
- [integ/server/github/compare.ts](integ/server/github/compare.ts)
- [integ/server/github/config.ts](integ/server/github/config.ts)
- [integ/server/github/contents.ts](integ/server/github/contents.ts)
- [integ/server/github/fake.ts](integ/server/github/fake.ts)
- [integ/server/github/git.ts](integ/server/github/git.ts)
- [integ/server/github/http.ts](integ/server/github/http.ts)
- [integ/server/github/issues.ts](integ/server/github/issues.ts)
- [integ/server/github/main.ts](integ/server/github/main.ts)
- [integ/server/github/pulls.ts](integ/server/github/pulls.ts)
- [integ/server/github/repos.ts](integ/server/github/repos.ts)
- [integ/server/github/search.ts](integ/server/github/search.ts)
- [integ/server/github/seed.ts](integ/server/github/seed.ts)
- [integ/server/github/selftest.ts](integ/server/github/selftest.ts)
- [integ/server/github/store.ts](integ/server/github/store.ts)
- [integ/server/github/wire.ts](integ/server/github/wire.ts)
- [integ/server/kit/typescript/port.ts](integ/server/kit/typescript/port.ts)
- [integ/server/kit/typescript/serve.ts](integ/server/kit/typescript/serve.ts)
- [integ/server/mail/imap.ts](integ/server/mail/imap.ts)
- [integ/server/mail/queue.ts](integ/server/mail/queue.ts)
- [integ/server/mail/search.ts](integ/server/mail/search.ts)
- [integ/server/mail/selftest.ts](integ/server/mail/selftest.ts)
- [integ/server/mail/smtp.ts](integ/server/mail/smtp.ts)
- [integ/server/mail/store.ts](integ/server/mail/store.ts)
- [integ/tsconfig.check.json](integ/tsconfig.check.json)
- [python/mirage/commands/builtin/discord/grep.py](python/mirage/commands/builtin/discord/grep.py)
- [python/mirage/commands/builtin/gmail/grep.py](python/mirage/commands/builtin/gmail/grep.py)
- [python/mirage/commands/builtin/langfuse/grep.py](python/mirage/commands/builtin/langfuse/grep.py)
- [python/mirage/commands/builtin/mongodb/grep.py](python/mirage/commands/builtin/mongodb/grep.py)
- [python/mirage/commands/builtin/postgres/grep.py](python/mirage/commands/builtin/postgres/grep.py)
- [python/mirage/commands/builtin/slack/grep.py](python/mirage/commands/builtin/slack/grep.py)
- [python/mirage/resource/notion/prompt.py](python/mirage/resource/notion/prompt.py)
- [python/mirage/resource/trello/prompt.py](python/mirage/resource/trello/prompt.py)
- [python/tests/commands/builtin/discord/test_grep_pushdown.py](python/tests/commands/builtin/discord/test_grep_pushdown.py)
- [typescript/packages/core/src/commands/builtin/discord/grep.ts](typescript/packages/core/src/commands/builtin/discord/grep.ts)
- [typescript/packages/core/src/commands/builtin/discord/rg.ts](typescript/packages/core/src/commands/builtin/discord/rg.ts)
- [typescript/packages/core/src/commands/builtin/gmail/grep.ts](typescript/packages/core/src/commands/builtin/gmail/grep.ts)
- [typescript/packages/core/src/commands/builtin/gmail/rg.ts](typescript/packages/core/src/commands/builtin/gmail/rg.ts)
- [typescript/packages/core/src/commands/builtin/langfuse/grep.ts](typescript/packages/core/src/commands/builtin/langfuse/grep.ts)
- [typescript/packages/core/src/commands/builtin/mongodb/grep.ts](typescript/packages/core/src/commands/builtin/mongodb/grep.ts)
- [typescript/packages/core/src/commands/builtin/notion/index.ts](typescript/packages/core/src/commands/builtin/notion/index.ts)
- [typescript/packages/core/src/commands/builtin/postgres/grep.ts](typescript/packages/core/src/commands/builtin/postgres/grep.ts)
- [typescript/packages/core/src/commands/builtin/slack/grep.ts](typescript/packages/core/src/commands/builtin/slack/grep.ts)
- [typescript/packages/core/src/commands/builtin/slack/rg.ts](typescript/packages/core/src/commands/builtin/slack/rg.ts)
- [typescript/packages/core/src/commands/builtin/slack/search_pushdown_fallback.test.ts](typescript/packages/core/src/commands/builtin/slack/search_pushdown_fallback.test.ts)
- [typescript/packages/core/src/core/notion/normalize.test.ts](typescript/packages/core/src/core/notion/normalize.test.ts)
- [typescript/packages/core/src/core/notion/normalize.ts](typescript/packages/core/src/core/notion/normalize.ts)
- [typescript/packages/core/src/core/notion/pages.test.ts](typescript/packages/core/src/core/notion/pages.test.ts)
- [typescript/packages/core/src/core/notion/pages.ts](typescript/packages/core/src/core/notion/pages.ts)
- [typescript/packages/core/src/core/notion/read.test.ts](typescript/packages/core/src/core/notion/read.test.ts)
- [typescript/packages/core/src/core/notion/readdir.test.ts](typescript/packages/core/src/core/notion/readdir.test.ts)
- [typescript/packages/core/src/core/notion/render.test.ts](typescript/packages/core/src/core/notion/render.test.ts)
- [typescript/packages/core/src/core/notion/render.ts](typescript/packages/core/src/core/notion/render.ts)
- [typescript/packages/core/src/core/notion/stat.test.ts](typescript/packages/core/src/core/notion/stat.test.ts)
- [typescript/packages/core/src/resource/notion/prompt.ts](typescript/packages/core/src/resource/notion/prompt.ts)
- [typescript/packages/core/src/resource/trello/prompt.ts](typescript/packages/core/src/resource/trello/prompt.ts)
- [typescript/packages/node/src/commands/builtin/email/rg.ts](typescript/packages/node/src/commands/builtin/email/rg.ts)

</details>



This page details the integration of collaboration and productivity platforms into the Mirage Virtual File System (VFS). These resources allow agents to interact with issue trackers, messaging platforms, documentation wikis, and email systems through a unified filesystem interface.

## Resource Architecture & Data Flow

Mirage maps hierarchical or relational data from these platforms into a directory-like structure. Each resource implements the `BaseResource` interface and provides an `Accessor` to handle specific API calls.

### Entity Mapping: Natural Language to Code Space

The following diagram illustrates how high-level collaboration concepts are resolved into specific code entities within the Mirage architecture.

**Diagram: Collaboration Resource Resolution**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserMsg["'Read the latest Slack messages'"]
        UserAction["'Create a GitHub Issue'"]
    end

    subgraph "MirageDispatchLayer"
        VFS["WorkspaceVFS"]
        PathSpec["PathSpec (e.g., /mnt/slack/channels/general/...)"]
        Ops["Ops Layer (ops.py)"]
    end

    subgraph "CodeEntitySpace"
        SlackRes["SlackResource"]
        GHRes["GitHubResource"]
        SlackAcc["SlackAccessor"]
        GHAcc["GitHubAccessor"]
        SlackRead["slack_read (readdir.py)"]
    end

    UserMsg --> VFS
    UserAction --> VFS
    VFS --> PathSpec
    PathSpec --> Ops
    Ops -- "ResourceName == 'slack'" --> SlackRes
    Ops -- "ResourceName == 'github'" --> GHRes
    SlackRes --> SlackAcc
    SlackAcc --> SlackRead
    GHRes --> GHAcc
```
Sources: [python/mirage/types.py:1-50](), [typescript/packages/core/src/types.ts:31-31](), [python/mirage/resource/github/github.py:31-34]()

---

## Issue Tracking & Project Management

### GitHub Resource
The `GitHubResource` provides access to repository contents, issues, and pull requests. It primarily uses the GitHub REST API.

*   **Setup**: Requires a Personal Access Token (classic or fine-grained) with `repo` scopes.
*   **Lazy Hydration**: The resource hydrates its tree and default branch on first use to avoid blocking the event loop during construction [python/mirage/resource/github/github.py:56-66]().
*   **Caching**: Uses an index TTL of 86,400 seconds (1 day) to minimize API round trips [python/mirage/resource/github/github.py:43-43]().
*   **Path Convention**:
    *   `/mnt/github/owner/repo/contents/...` (Filesystem access)
    *   `/mnt/github/owner/repo/issues.jsonl` (Issue list)

The GitHub resource is backed by a mock server for integration testing, which handles various API routes for repositories, branches, commits, and issues [integ/server/github/repos.ts:84-181](), [integ/server/github/git.ts:15-152](), [integ/server/github/issues.ts:15-15](). The mock server uses a Prisma schema to store repository data, including branches, files, commits, and issues [integ/prisma/github.prisma:31-172]().

Sources: [python/mirage/resource/github/github.py:31-44](), [integ/server/github/repos.ts:84-181](), [integ/server/github/git.ts:15-152](), [integ/server/github/issues.ts:15-15](), [integ/prisma/github.prisma:31-172]()

### Notion Resource
The `NotionResource` maps the Notion page hierarchy into a multi-level directory structure.

*   **Filesystem Layout**:
    *   `pages/`: Hierarchical page tree mirroring Notion's UI [typescript/packages/core/src/resource/notion/prompt.ts:16-20]().
    *   `databases/`: A two-level structure where databases contain "data sources", which in turn contain row pages [python/mirage/resource/notion/prompt.py:22-28]().
*   **Content Types**:
    *   `page.json`: Contains metadata, Markdown rendering of blocks, and raw Notion blocks [typescript/packages/core/src/core/notion/normalize.ts:170-194]().
    *   `database.json`: Container identity and data source stubs [python/mirage/resource/notion/prompt.py:24-25]().
    *   `data_source.json`: The typed column schema (properties) for a database [python/mirage/resource/notion/prompt.py:26-27]().
*   **Write Operations**: Performed via the `ntn` CLI helper, supporting `pages create`, `edit`, and `trash` [typescript/packages/core/src/resource/notion/prompt.ts:40-48]().

Sources: [typescript/packages/core/src/resource/notion/prompt.ts:16-48](), [python/mirage/resource/notion/prompt.py:15-52](), [typescript/packages/core/src/core/notion/normalize.ts:170-194]()

### Trello Resource
The `TrelloResource` maps Trello Boards, Lists, and Cards to a directory structure.

*   **Setup**: Requires an API Key and an OAuth token.
*   **Prompting**: Guides agents to navigate via boards and lists [typescript/packages/core/src/resource/trello/prompt.ts:1-20]().

Sources: [typescript/packages/core/src/resource/trello/prompt.ts:1-20](), [python/mirage/resource/trello/prompt.py:1-20]()

---

## Messaging & Communication

Messaging resources typically expose channels as directories and message histories as `.jsonl`, `.txt`, or date-partitioned files.

### Slack Resource
The Slack implementation features a virtual root containing `channels`, `dms`, and `users`.

*   **Search Optimization**: The `grep` and `rg` commands for Slack implement "native search push-down" [typescript/packages/core/src/commands/builtin/slack/grep.ts:79-82](). If `SLACK_USER_TOKEN` (xoxp-) is provided with `search:read` scope, Mirage uses Slack's native search API [typescript/packages/core/src/commands/builtin/slack/grep.ts:100-104]().
*   **Search Limits**: Native search is capped at `SEARCH_MAX_RESULTS` (default 100) [typescript/packages/core/src/commands/builtin/slack/grep.ts:57-57]().
*   **Fallback**: If native search fails or permissions are missing, it falls back to a per-file scan [typescript/packages/core/src/commands/builtin/slack/rg.ts:95-99]().

Sources: [typescript/packages/core/src/commands/builtin/slack/grep.ts:57-104](), [typescript/packages/core/src/commands/builtin/slack/rg.ts:95-99]()

### Discord Resource
*   **Native Search**: Similar to Slack, Discord supports native search push-down for `grep` and `rg` when searching guild message history [python/mirage/commands/builtin/discord/grep.py:57-68]().
*   **Permissions**: Requires `READ_MESSAGE_HISTORY` and the `MESSAGE CONTENT` privileged intent [python/mirage/commands/builtin/discord/grep.py:87-89]().
*   **Formatting**: Search results are formatted to include channel names resolved via a guild channel map [typescript/packages/core/src/commands/builtin/discord/rg.ts:79-84]().

**Diagram: Search Push-down Logic**
```mermaid
flowchart TD
    Start["Command: rg 'pattern' /mnt/slack/..."] --> PushdownCheck{"Is 'w' flag set & single operand?"}
    PushdownCheck -- "Yes" --> NativeSearch["Call searchMessages() API"]
    PushdownCheck -- "No" --> GenericScan["Generic VFS Scan (readdir + read)"]
    
    NativeSearch -- "Success" --> FormatResults["Format Native JSON to Grep Lines"]
    NativeSearch -- "Failure (403/Missing Scope)" --> Warn["Emit pushdown_warnings"]
    Warn --> GenericScan
    
    FormatResults --> Output["Return Stdout"]
    GenericScan --> Output
```
Sources: [typescript/packages/core/src/commands/builtin/slack/rg.ts:69-107](), [python/mirage/commands/builtin/discord/grep.py:57-93]()

---

## Email Resources

### Gmail & Email Resource
Mirage provides both a dedicated `GmailResource` and a generic `EmailResource` (IMAP/SMTP).

*   **Gmail Search**: Supports native push-down for `rg` using the Gmail API's search capabilities, filtering by labels and dates [typescript/packages/core/src/commands/builtin/gmail/rg.ts:63-79]().
*   **Generic Email (IMAP)**: The `rg` command attempts to push down text searches to the IMAP server if the scope is a specific folder [typescript/packages/node/src/commands/builtin/email/rg.ts:62-70](). The IMAP server implementation handles commands like `LIST`, `SELECT`, `SEARCH`, `FETCH`, `APPEND`, and `STORE` [integ/server/mail/imap.ts:141-171](). It also manages session state, including authentication and selected mailboxes [integ/server/mail/imap.ts:48-60]().
*   **Rendering**: Email messages are rendered as JSON text for grepping, including headers and body content [typescript/packages/node/src/commands/builtin/email/rg.ts:78-81]().

Sources: [typescript/packages/core/src/commands/builtin/gmail/rg.ts:63-79](), [typescript/packages/node/src/commands/builtin/email/rg.ts:62-81](), [integ/server/mail/imap.ts:48-171]()

---

## Filesystem Path Conventions

| Resource | Path Example | Resulting Data |
| :--- | :--- | :--- |
| **GitHub** | `/mnt/gh/owner/repo/contents/README.md` | Raw file content from Git blob |
| **Slack** | `/mnt/slack/channels/general/2024-01-01.json` | Chat history for specific day |
| **Notion** | `/mnt/notion/pages/Title__id/page.json` | Metadata + Markdown + Blocks [python/mirage/resource/notion/prompt.py:20-21]() |
| **Discord** | `/mnt/discord/guild/channel/chat.jsonl` | Stream of message objects |
| **Gmail** | `/mnt/gmail/INBOX/2024-01-01/msg__id.json` | Email content and headers |

Sources: [python/mirage/resource/notion/prompt.py:20-21](), [typescript/packages/core/src/resource/notion/prompt.ts:15-28](), [python/mirage/resource/github/github.py:31-44]()

---

# Page: Database, Vector & Analytics Resources (MongoDB, Postgres, Qdrant, LanceDB, Chroma, Langfuse, W&B)

# Database, Vector & Analytics Resources (MongoDB, Postgres, Qdrant, LanceDB, Chroma, Langfuse, W&B)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python/resource/lancedb.mdx](docs/python/resource/lancedb.mdx)
- [docs/python/resource/qdrant.mdx](docs/python/resource/qdrant.mdx)
- [docs/typescript/setup/lancedb.mdx](docs/typescript/setup/lancedb.mdx)
- [docs/typescript/setup/qdrant.mdx](docs/typescript/setup/qdrant.mdx)
- [examples/python/qdrant/build_collection.py](examples/python/qdrant/build_collection.py)
- [integ/server/launcher/main.ts](integ/server/launcher/main.ts)
- [integ/server/launcher/selftest.ts](integ/server/launcher/selftest.ts)
- [integ/server/wandb/fake.ts](integ/server/wandb/fake.ts)
- [integ/server/wandb/main.ts](integ/server/wandb/main.ts)
- [integ/server/wandb/selftest.ts](integ/server/wandb/selftest.ts)
- [integ/server/wandb/store.ts](integ/server/wandb/store.ts)
- [integ/wandb/contract.md](integ/wandb/contract.md)
- [python/mirage/commands/builtin/discord/head.py](python/mirage/commands/builtin/discord/head.py)
- [python/mirage/commands/builtin/generic_bind/builders/head.py](python/mirage/commands/builtin/generic_bind/builders/head.py)
- [python/mirage/commands/builtin/generic_bind/builders/tail.py](python/mirage/commands/builtin/generic_bind/builders/tail.py)
- [python/mirage/commands/builtin/generic_bind/builders/wc.py](python/mirage/commands/builtin/generic_bind/builders/wc.py)
- [python/mirage/commands/builtin/history/head.py](python/mirage/commands/builtin/history/head.py)
- [python/mirage/commands/builtin/lancedb/__init__.py](python/mirage/commands/builtin/lancedb/__init__.py)
- [python/mirage/commands/builtin/mongodb/__init__.py](python/mirage/commands/builtin/mongodb/__init__.py)
- [python/mirage/commands/builtin/mongodb/tail.py](python/mirage/commands/builtin/mongodb/tail.py)
- [python/mirage/commands/builtin/mongodb/wc.py](python/mirage/commands/builtin/mongodb/wc.py)
- [python/mirage/commands/builtin/postgres/__init__.py](python/mirage/commands/builtin/postgres/__init__.py)
- [python/mirage/commands/builtin/postgres/head.py](python/mirage/commands/builtin/postgres/head.py)
- [python/mirage/commands/builtin/postgres/tail.py](python/mirage/commands/builtin/postgres/tail.py)
- [python/mirage/commands/builtin/postgres/wc.py](python/mirage/commands/builtin/postgres/wc.py)
- [python/mirage/commands/builtin/qdrant/__init__.py](python/mirage/commands/builtin/qdrant/__init__.py)
- [python/mirage/commands/spec/builtin_specs/viewing.py](python/mirage/commands/spec/builtin_specs/viewing.py)
- [python/mirage/core/lancedb/query.py](python/mirage/core/lancedb/query.py)
- [python/mirage/core/lancedb/readdir.py](python/mirage/core/lancedb/readdir.py)
- [python/mirage/core/lancedb/search.py](python/mirage/core/lancedb/search.py)
- [python/mirage/core/qdrant/query.py](python/mirage/core/qdrant/query.py)
- [python/mirage/core/qdrant/readdir.py](python/mirage/core/qdrant/readdir.py)
- [python/mirage/utils/sanitize.py](python/mirage/utils/sanitize.py)
- [python/tests/commands/builtin/postgres/test_pushdown_glob.py](python/tests/commands/builtin/postgres/test_pushdown_glob.py)
- [python/tests/core/lancedb/conftest.py](python/tests/core/lancedb/conftest.py)
- [python/tests/core/lancedb/test_query.py](python/tests/core/lancedb/test_query.py)
- [python/tests/core/lancedb/test_readdir.py](python/tests/core/lancedb/test_readdir.py)
- [python/tests/core/lancedb/test_search.py](python/tests/core/lancedb/test_search.py)
- [python/tests/core/qdrant/conftest.py](python/tests/core/qdrant/conftest.py)
- [python/tests/core/qdrant/test_query.py](python/tests/core/qdrant/test_query.py)
- [python/tests/core/qdrant/test_readdir.py](python/tests/core/qdrant/test_readdir.py)
- [python/tests/utils/test_sanitize.py](python/tests/utils/test_sanitize.py)
- [typescript/packages/core/src/accessor/qdrant.test.ts](typescript/packages/core/src/accessor/qdrant.test.ts)
- [typescript/packages/core/src/accessor/qdrant.ts](typescript/packages/core/src/accessor/qdrant.ts)
- [typescript/packages/core/src/commands/builtin/mongodb/tail.test.ts](typescript/packages/core/src/commands/builtin/mongodb/tail.test.ts)
- [typescript/packages/core/src/commands/builtin/mongodb/tail.ts](typescript/packages/core/src/commands/builtin/mongodb/tail.ts)
- [typescript/packages/core/src/commands/builtin/postgres/tail.test.ts](typescript/packages/core/src/commands/builtin/postgres/tail.test.ts)
- [typescript/packages/core/src/commands/builtin/postgres/tail.ts](typescript/packages/core/src/commands/builtin/postgres/tail.ts)
- [typescript/packages/core/src/core/lancedb/_driver.ts](typescript/packages/core/src/core/lancedb/_driver.ts)
- [typescript/packages/core/src/core/lancedb/readdir.test.ts](typescript/packages/core/src/core/lancedb/readdir.test.ts)
- [typescript/packages/core/src/core/lancedb/readdir.ts](typescript/packages/core/src/core/lancedb/readdir.ts)
- [typescript/packages/core/src/core/lancedb/scope.test.ts](typescript/packages/core/src/core/lancedb/scope.test.ts)
- [typescript/packages/core/src/core/lancedb/scope.ts](typescript/packages/core/src/core/lancedb/scope.ts)
- [typescript/packages/core/src/core/lancedb/search.ts](typescript/packages/core/src/core/lancedb/search.ts)
- [typescript/packages/core/src/core/qdrant/client.test.ts](typescript/packages/core/src/core/qdrant/client.test.ts)
- [typescript/packages/core/src/core/qdrant/client.ts](typescript/packages/core/src/core/qdrant/client.ts)
- [typescript/packages/core/src/core/qdrant/readdir.test.ts](typescript/packages/core/src/core/qdrant/readdir.test.ts)
- [typescript/packages/core/src/core/qdrant/readdir.ts](typescript/packages/core/src/core/qdrant/readdir.ts)
- [typescript/packages/core/src/core/wandb/client.ts](typescript/packages/core/src/core/wandb/client.ts)
- [typescript/packages/core/src/types.test.ts](typescript/packages/core/src/types.test.ts)
- [typescript/packages/core/src/utils/sanitize.test.ts](typescript/packages/core/src/utils/sanitize.test.ts)
- [typescript/packages/core/src/utils/sanitize.ts](typescript/packages/core/src/utils/sanitize.ts)
- [typescript/packages/node/src/resource/lancedb/store.test.ts](typescript/packages/node/src/resource/lancedb/store.test.ts)
- [typescript/packages/node/src/resource/lancedb/store.ts](typescript/packages/node/src/resource/lancedb/store.ts)

</details>



This section covers the integration of structured and semi-structured data stores, vector databases, and analytics platforms into the Mirage virtual filesystem. These resources—`MongoDBResource`, `PostgresResource`, `QdrantResource`, `LanceDBResource`, `ChromaResource`, `LangfuseResource`, and `WandBResource`—allow agents to interact with these systems using standard file operations (`ls`, `cat`, `grep`, `search`).

## Overview of Database Resources

Mirage abstracts database connections into a hierarchical directory structure. Instead of writing SQL or NoSQL queries directly, agents navigate schemas, tables, and collections as directories, and execute queries by reading virtual "query paths." Vector stores expose collections as directories, with points/records as files, and offer a `search` command for semantic queries.

### Data Flow and Query-as-Path

The following diagram illustrates how a natural language request is translated into a database or vector store operation through the Mirage resource layer.

**Natural Language to Data Resource Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'List all users in the production DB'"]
        B["'Search for papers about LLMs'"]
        C["'Find similar documents in the Qdrant collection'"]
    end

    subgraph "Mirage Code Entity Space"
        MWE["Workspace.execute()"]
        PS1["PathSpec ('/db/public/users')"]
        PS2["PathSpec ('/scholar/search/LLM')"]
        PS3["PathSpec ('/qdrant/collection_name')"]
        PGR["PostgresResource (Accessor)"]
        SSR["SScholarResource (Accessor)"]
        QDR["QdrantResource (Accessor)"]
        SC["search command"]
    end

    subgraph "Infrastructure Space"
        PGDB[("PostgreSQL Instance")]
        SSAPI["Semantic Scholar API"]
        QDB[("Qdrant Vector DB")]
    end

    A --> MWE
    MWE --> PS1
    PS1 --> PGR
    PGR --> PGDB

    B --> MWE
    MWE --> PS2
    PS2 --> SSR
    SSR --> SSAPI

    C --> MWE
    MWE --> SC
    SC --> PS3
    PS3 --> QDR
    QDR --> QDB
```

Sources: `docs/python/resource/qdrant.mdx:1-11`(), `docs/typescript/setup/qdrant.mdx:1-11`()

---

## MongoDB Resource

The `MongoDBResource` exposes MongoDB clusters as a filesystem where databases are top-level directories and collections are sub-directories [docs/python/resource/mongodb.mdx:6-7](). It utilizes the `AsyncMongoClient` from `pymongo` for asynchronous I/O [python/mirage/accessor/mongodb.py:20-20]().

### Configuration
The resource is configured via `MongoDBConfig` [python/mirage/resource/mongodb/config.py:1-24]().

| Field | Required | Default | Description |
| :--- | :--- | :--- | :--- |
| `uri` | Yes | - | MongoDB connection URI [docs/python/resource/mongodb.mdx:32-32]() |
| `databases` | No | All | List of database names to mount [docs/python/resource/mongodb.mdx:33-33]() |
| `default_doc_limit` | No | 1000 | Default cap for one-shot reads [docs/python/resource/mongodb.mdx:34-34]() |
| `elide_fields` | No | `{}` | Map of `<db>.<coll>` to list of fields to hide (e.g., embeddings) [docs/python/resource/mongodb.mdx:37-37]() |

### Filesystem Layout
The mount mirrors the `cluster → database → collection / view` model [docs/python/resource/mongodb.mdx:41-43]().

```text
/mongodb/
  <database>/
    database.json          # Metadata: collections + views + counts
    collections/
      <collection>/
        schema.json        # Sampled types + indexes
        documents.jsonl    # Streamed BSON Relaxed Extended JSON
    views/
      <view>/
        schema.json
        documents.jsonl
```
Sources: `docs/python/resource/mongodb.mdx:46-57`()

### Command Behavior
- **`cat`**: Streams the collection as JSONL using `iter_documents` which wraps a `find()` cursor [python/tests/core/mongodb/test_client.py:53-63]().
- **`grep`**: Optimized based on scope. At collection level or higher, it uses server-side `$text`, `$search` (Atlas), or `$regex` instead of local filtering [docs/python/resource/mongodb.mdx:152-177]().
- **`tail -f`**: Opens a MongoDB change stream via `iter_inserts` to yield new documents in real-time [python/tests/core/mongodb/test_client.py:19-21](), [docs/python/resource/mongodb.mdx:143-143](). The `tailCommand` in TypeScript also supports this, using `watchStream` for live updates [typescript/packages/core/src/commands/builtin/mongodb/tail.ts:88-94](). For non-follow mode, it can push down the `lines` limit to the server for efficiency [typescript/packages/core/src/commands/builtin/mongodb/tail.ts:40-68]().
- **`wc -l`**: Executes `countDocuments()` server-side for zero-download counting [docs/python/resource/mongodb.mdx:147-147]().

Sources: `docs/python/resource/mongodb.mdx:139-149`(), `python/mirage/accessor/mongodb.py:27-73`(), `typescript/packages/core/src/commands/builtin/mongodb/tail.ts:40-68`(), `typescript/packages/core/src/commands/builtin/mongodb/tail.ts:88-94`()

---

## PostgreSQL Resource

The `PostgresResource` provides read-only access to PostgreSQL databases, mapping schemas to directories and tables to files.

### Security and Permissions
The resource is strictly **read-only** by design. It is recommended to create a specific `mirage_reader` role [docs/python/resource/postgres.mdx:20-25]().

### Safety Limits
To prevent resource exhaustion, the following limits are enforced via `PostgresConfig`:

| Limit | Default Value | Description |
| :--- | :--- | :--- |
| `default_row_limit` | 1,000 | Default `LIMIT` for ad-hoc reads. |
| `max_read_rows` | 10,000 | Hard ceiling per read operation. |
| `max_read_bytes` | 10 MiB | Hard ceiling for the total payload size. |

Sources: `docs/python/resource/postgres.mdx:11-40`()

### Command Behavior
- **`tail`**: The `tailCommand` for PostgreSQL can push down the `lines` limit to the server for efficiency, similar to MongoDB. It sorts by `ctid` (a physical row identifier) in descending order and limits the results [typescript/packages/core/src/commands/builtin/postgres/tail.ts:40-68]().
- **`wc -l`**: The `wc` command for PostgreSQL uses `COUNT(*)` for zero-download row counting [python/mirage/commands/builtin/postgres/wc.py:39-40]().

Sources: `typescript/packages/core/src/commands/builtin/postgres/tail.ts:40-68`(), `python/mirage/commands/builtin/postgres/wc.py:39-40`()

---

## Qdrant Resource

The `QdrantResource` exposes a Qdrant collection as a read-only filesystem. Payload fields configured with `groupBy` become nested folders, each point is represented by a `.json` payload file (plus an optional `.txt` text file and a blob file), and semantic search is available via the `search` command [docs/typescript/setup/qdrant.mdx:6-9]().

### Configuration
The `QdrantConfig` defines how the Qdrant collection is mapped to the VFS [docs/typescript/setup/qdrant.mdx:25-35]().

| Field | Required | Default | Description |
| :--- | :--- | :--- | :--- |
| `url` | Yes | - | Qdrant instance URL |
| `apiKey` | No | - | API key for authentication |
| `collection` | Yes | - | Name of the Qdrant collection |
| `groupBy` | No | `[]` | List of payload fields to use as directory levels |
| `idField` | Yes | - | Field containing the unique point ID |
| `textField` | No | - | Field containing the main text content |
| `blobField` | No | - | Field containing base64-encoded blob data |
| `blobExt` | No | `bin` | File extension for blob files |
| `searchLimit` | No | 5 | Default limit for `search` results |
| `maxRows` | No | 1000 | Maximum points scanned per folder listing |
| `basenameFields` | No | `[]` | Fields whose values should be stripped of URL/path parents for basename generation |
| `nameField` | No | - | Field to use for the leaf filename stem (before `__<id>`) |
| `embed` | No | - | Function `(text: string) => Promise<number[]>` for in-process query vectorization |

Sources: `docs/typescript/setup/qdrant.mdx:25-35`(), `docs/typescript/setup/qdrant.mdx:53-57`(), `docs/typescript/setup/qdrant.mdx:94-102`()

### Filesystem Layout
The VFS structure reflects the `groupBy` configuration [docs/typescript/setup/qdrant.mdx:81-85]().

```text
/qdrant/<collection>/<groupBy1>/<groupBy2>/.../<id>.json  # full payload
/qdrant/<collection>/<groupBy1>/<groupBy2>/.../<id>.txt   # embedded source text
/qdrant/<collection>/<groupBy1>/<groupBy2>/.../<id>.<blobExt> # raw blob bytes
```
If `nameField` is used, leaf stems become `<name>__<id>` [docs/typescript/setup/qdrant.mdx:87-88]().

### Path Sanitization and Encoding
Mirage employs robust sanitization for path segments derived from Qdrant payload values.
- `SAFE_SLASH` (`∕`, U+2215) replaces `/` in values to prevent directory boundary collisions [typescript/packages/core/src/utils/sanitize.ts:25-26]().
- `ESCAPE_LEAD` (`⁄`, U+2044) prefixes dot-led names (e.g., `.env`) to ensure they are not hidden by the VFS hierarchy [typescript/packages/core/src/utils/sanitize.ts:28-31]().
- `sanitizeLabel` and `pathSafeName` handle truncation and character replacement to ensure POSIX filename compatibility while preserving readability [typescript/packages/core/src/utils/sanitize.ts:134-154](), [python/mirage/utils/sanitize.py:15-17]().
- Basenames longer than `NAME_MAX_BYTES` (255 bytes) are truncated and suffixed with an MD5 hash to maintain uniqueness [docs/typescript/setup/qdrant.mdx:70-73](), [typescript/packages/core/src/utils/sanitize.ts:21-21]().
- A basename collision (two distinct points rendering to the same path) is refused rather than hidden [python/tests/core/qdrant/test_readdir.py:154-163]().

Sources: `docs/typescript/setup/qdrant.mdx:61-77`(), `typescript/packages/core/src/utils/sanitize.ts:21-31`(), `typescript/packages/core/src/utils/sanitize.ts:134-154`(), `python/mirage/utils/sanitize.py:15-17`(), `python/tests/core/qdrant/test_readdir.py:154-163`()

### Query-as-Path Semantics
- **`ls`**: Directory listings are generated by querying Qdrant for distinct values of the next `groupBy` field. If a glob pattern is provided, the accessor performs a targeted scroll, potentially paging past `maxRows` to find matches [python/mirage/core/qdrant/query.py:179-190](), [typescript/packages/core/src/accessor/qdrant.test.ts:164-173]().
- **`cat`**: Reads the content of `.json`, `.txt`, or blob files for a specific point ID.
- **`search`**: This is the semantic search command. It takes a query string and returns ranked paths (e.g., `<id>.txt` or `<id>.json`) annotated with similarity scores [docs/typescript/setup/qdrant.mdx:88-90]().
    - **Embedding**: If `embed` is configured, the query is vectorized in-process. Otherwise, the query text is sent to the Qdrant server, requiring server-side inference capabilities [docs/typescript/setup/qdrant.mdx:94-102]().
- **Index Auto-creation**: The `QdrantAccessor` automatically creates payload indexes if Qdrant returns an "index required" error during a filtered scroll, then retries the query [typescript/packages/core/src/accessor/qdrant.test.ts:89-97]().

Sources: `docs/typescript/setup/qdrant.mdx:88-90`(), `docs/typescript/setup/qdrant.mdx:94-102`(), `python/mirage/core/qdrant/query.py:179-190`(), `typescript/packages/core/src/accessor/qdrant.test.ts:89-97`(), `typescript/packages/core/src/accessor/qdrant.test.ts:164-173`()

### Qdrant Query Logic
The `_condition` function in Python and `condition` in TypeScript determine how a VFS path segment (representing a group value) translates into a Qdrant filter. It attempts to match both the string representation and, if applicable, the JSON scalar (boolean, int, float) representation of the value, using `MatchValue` or `Range` filters [python/mirage/core/qdrant/query.py:56-83](), [typescript/packages/core/src/core/qdrant/client.ts:57-66]().

Sources: `python/mirage/core/qdrant/query.py:56-83`(), `typescript/packages/core/src/core/qdrant/client.ts:57-66`()

---

## LanceDB Resource

The `LanceDBResource` provides access to LanceDB vector databases, supporting both local and remote (S3/Cloud) URIs [python/tests/resource/lancedb/test_resource.py:27-36]().

### Scoping and Stat
The resource uses `detectScope` to determine if a path refers to the root, a group directory, a table, or a specific row/blob [python/mirage/core/lancedb/scope.py:1-50](), [typescript/packages/core/src/core/lancedb/scope.ts:1-50](). `stat` operations return `FileType.DIRECTORY` for tables and `FileType.TEXT` (or image types for blobs) for data entries [typescript/packages/core/src/core/lancedb/stat.ts:51-55]().

Sources: `python/mirage/accessor/lancedb.py:1-40`(), `typescript/packages/core/src/core/lancedb/stat.ts:35-66`(), `python/mirage/core/lancedb/scope.py:1-50`(), `typescript/packages/core/src/core/lancedb/scope.ts:1-50`()

### Filesystem Layout
LanceDB resources expose tables and their rows as files.
```text
/lancedb/
  <table_name>/
    <groupBy1>/
      <groupBy2>/
        <row_id>.md       # Rendered markdown card of the row
        <row_id>.<blobExt> # Raw blob bytes (if blobColumn is configured)
```
Sources: `docs/python/resource/lancedb.mdx:41-45`(), `docs/typescript/setup/lancedb.mdx:41-45`()

### Readdir Semantics
The `readdirFor` function handles directory listings.
- For group directories, it queries for distinct values of the next `groupBy` column, applying prefix filtering if a glob is present [typescript/packages/core/src/core/lancedb/readdir.ts:95-109]().
- For leaf directories (representing a specific group combination), it fetches rows matching the current filters, projecting only non-vector/blob columns for efficiency [typescript/packages/core/src/core/lancedb/readdir.ts:122-133]().
- `rowEntries` creates `IndexEntry` objects for `.md` (rendered card) and blob files, including their sizes where known [typescript/packages/core/src/core/lancedb/readdir.ts:37-67]().

Sources: `typescript/packages/core/src/core/lancedb/readdir.ts:37-67`(), `typescript/packages/core/src/core/lancedb/readdir.ts:95-109`(), `typescript/packages/core/src/core/lancedb/readdir.ts:122-133`()

### Search Command
The `search` command for LanceDB performs vector similarity search.
- It takes a query string and an optional `vector_field` [python/mirage/core/lancedb/search.py:30-31]().
- The query is embedded using a configured embedding function (`embed_fn`) [python/mirage/core/lancedb/search.py:40-41]().
- It then performs a similarity search on the LanceDB table, returning ranked results [python/mirage/core/lancedb/search.py:42-43]().

Sources: `python/mirage/core/lancedb/search.py:30-31`(), `python/mirage/core/lancedb/search.py:40-43`()

---

## Chroma Resource

The `ChromaResource` integrates with Chroma vector databases. It allows browsing collections and performing similarity searches.

### Filesystem Layout
```text
/chroma/
  <collection_name>/
    <document_id>.json # Document metadata and content
```
Sources: `docs/python/resource/chroma.mdx:30-32`()

### Search Command
The `search` command for Chroma performs similarity search on a collection.
- It takes a query string and optional parameters like `n_results` and `where` filters [docs/python/resource/chroma.mdx:40-42]().
- The query is embedded using the collection's embedding function [docs/python/resource/chroma.mdx:43-43]().
- Results are returned as a list of document paths with their distances [docs/python/resource/chroma.mdx:44-44]().

Sources: `docs/python/resource/chroma.mdx:40-44`()

---

## Langfuse Resource

The `LangfuseResource` allows agents to inspect LLM traces, sessions, prompts, and datasets stored in Langfuse [python/mirage/commands/builtin/langfuse/grep.py:32-33]().

### Search Optimization (Push-down)
Both `grep` and `rg` implement a "push-down" optimization for Langfuse. When searching at the container level (e.g., `/traces/` or `/sessions/`), the resource fetches listing summaries from the API and filters them locally, avoiding a full file read for every individual trace [python/mirage/commands/builtin/langfuse/grep.py:140-142](), [python/mirage/commands/builtin/langfuse/rg.py:38]().

If shaping flags like `-c` (count) or `-l` (files with matches) are used, the command defers to a generic recursive scan to ensure POSIX compliance [python/mirage/commands/builtin/langfuse/grep.py:158](), [python/tests/commands/builtin/langfuse/test_grep.py:80-91]().

### Credentials
Setup requires both a Public and Secret key [python/mirage/resource/langfuse/config.py:1-27]().

```bash
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_HOST=https://cloud.langfuse.com
```

Sources: `python/mirage/commands/builtin/langfuse/grep.py:43-112`(), `typescript/packages/core/src/commands/builtin/langfuse/grep.ts:46-107`()

---

## Weights & Biases (W&B) Resource

The `WandBResource` integrates with Weights & Biases, providing access to projects, runs, and artifacts.

### Filesystem Layout
```text
/wandb/
  <entity>/
    <project>/
      <run_id>/
        config.json
        summary.json
        files/
          <artifact_path>
```
Sources: `docs/python/resource/wandb.mdx:30-36`()

### Command Behavior
- **`ls`**: Lists entities, projects, runs, and files within runs.
- **`cat`**: Reads `config.json`, `summary.json`, or artifact files.
- **`grep`**: Can search within run configurations or summaries.

Sources: `docs/python/resource/wandb.mdx:38-42`()

---

# Page: Cloud Storage Extras (Box, Dropbox, OneDrive, SharePoint, Nextcloud, HuggingFace, Databricks)

# Cloud Storage Extras (Box, Dropbox, OneDrive, SharePoint, Nextcloud, HuggingFace, Databricks)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/setup/cli/hf.mdx](docs/home/setup/cli/hf.mdx)
- [docs/python/cli/hf.mdx](docs/python/cli/hf.mdx)
- [docs/python/watch-matrix.mdx](docs/python/watch-matrix.mdx)
- [docs/typescript/cli/hf.mdx](docs/typescript/cli/hf.mdx)
- [docs/typescript/setup/hf_datasets.mdx](docs/typescript/setup/hf_datasets.mdx)
- [docs/typescript/setup/hf_models.mdx](docs/typescript/setup/hf_models.mdx)
- [docs/typescript/setup/hf_spaces.mdx](docs/typescript/setup/hf_spaces.mdx)
- [docs/typescript/watch-matrix.mdx](docs/typescript/watch-matrix.mdx)
- [examples/python/hf_models/hf_models.py](examples/python/hf_models/hf_models.py)
- [examples/python/onedrive/onedrive.py](examples/python/onedrive/onedrive.py)
- [examples/python/sharepoint/sharepoint.py](examples/python/sharepoint/sharepoint.py)
- [examples/python/sharepoint/sharepoint_vfs.py](examples/python/sharepoint/sharepoint_vfs.py)
- [examples/typescript/box/box.ts](examples/typescript/box/box.ts)
- [examples/typescript/dropbox/dropbox.ts](examples/typescript/dropbox/dropbox.ts)
- [examples/typescript/hf_models/hf_models.ts](examples/typescript/hf_models/hf_models.ts)
- [integ/fixtures/hf-cards/data-a/README.md](integ/fixtures/hf-cards/data-a/README.md)
- [integ/fixtures/hf-cards/data-a/rows.csv](integ/fixtures/hf-cards/data-a/rows.csv)
- [integ/fixtures/hf-cards/data-b/README.md](integ/fixtures/hf-cards/data-b/README.md)
- [integ/fixtures/hf-cards/data-b/rows.csv](integ/fixtures/hf-cards/data-b/rows.csv)
- [integ/fixtures/hf-cards/model-a/README.md](integ/fixtures/hf-cards/model-a/README.md)
- [integ/fixtures/hf-cards/model-a/config.json](integ/fixtures/hf-cards/model-a/config.json)
- [integ/fixtures/hf-hub/v1.json](integ/fixtures/hf-hub/v1.json)
- [integ/fixtures/hf-mcp/README.md](integ/fixtures/hf-mcp/README.md)
- [integ/fixtures/hf-mcp/tools.json](integ/fixtures/hf-mcp/tools.json)
- [integ/prisma/dropbox.prisma](integ/prisma/dropbox.prisma)
- [integ/prisma/hf_hub.prisma](integ/prisma/hf_hub.prisma)
- [integ/resources/hf_hub/repo.json](integ/resources/hf_hub/repo.json)
- [integ/server/dropbox/routes.ts](integ/server/dropbox/routes.ts)
- [integ/server/dropbox/store.ts](integ/server/dropbox/store.ts)
- [integ/server/dropbox/wire.ts](integ/server/dropbox/wire.ts)
- [integ/server/hf_hub/capture.ts](integ/server/hf_hub/capture.ts)
- [integ/server/hf_hub/card.ts](integ/server/hf_hub/card.ts)
- [integ/server/hf_hub/fake.ts](integ/server/hf_hub/fake.ts)
- [integ/server/hf_hub/mcp.ts](integ/server/hf_hub/mcp.ts)
- [integ/server/hf_hub/render.ts](integ/server/hf_hub/render.ts)
- [integ/server/hf_hub/routes.ts](integ/server/hf_hub/routes.ts)
- [integ/server/hf_hub/selftest.ts](integ/server/hf_hub/selftest.ts)
- [integ/server/hf_hub/store.ts](integ/server/hf_hub/store.ts)
- [integ/server/hf_hub/wire.ts](integ/server/hf_hub/wire.ts)
- [python/mirage/accessor/onedrive.py](python/mirage/accessor/onedrive.py)
- [python/mirage/core/databricks_volume/readdir.py](python/mirage/core/databricks_volume/readdir.py)
- [python/mirage/core/databricks_volume/stat.py](python/mirage/core/databricks_volume/stat.py)
- [python/mirage/core/dropbox/api.py](python/mirage/core/dropbox/api.py)
- [python/mirage/core/dropbox/watch.py](python/mirage/core/dropbox/watch.py)
- [python/mirage/core/onedrive/copy.py](python/mirage/core/onedrive/copy.py)
- [python/mirage/core/onedrive/mkdir.py](python/mirage/core/onedrive/mkdir.py)
- [python/mirage/core/onedrive/read.py](python/mirage/core/onedrive/read.py)
- [python/mirage/core/onedrive/readdir.py](python/mirage/core/onedrive/readdir.py)
- [python/mirage/core/onedrive/rename.py](python/mirage/core/onedrive/rename.py)
- [python/mirage/core/onedrive/stat.py](python/mirage/core/onedrive/stat.py)
- [python/mirage/core/onedrive/stream.py](python/mirage/core/onedrive/stream.py)
- [python/mirage/core/onedrive/unlink.py](python/mirage/core/onedrive/unlink.py)
- [python/mirage/core/onedrive/versions.py](python/mirage/core/onedrive/versions.py)
- [python/mirage/core/onedrive/write.py](python/mirage/core/onedrive/write.py)
- [python/mirage/core/sharepoint/copy.py](python/mirage/core/sharepoint/copy.py)
- [python/mirage/core/sharepoint/mkdir.py](python/mirage/core/sharepoint/mkdir.py)
- [python/mirage/core/sharepoint/readdir.py](python/mirage/core/sharepoint/readdir.py)
- [python/mirage/core/sharepoint/rename.py](python/mirage/core/sharepoint/rename.py)
- [python/mirage/core/sharepoint/write.py](python/mirage/core/sharepoint/write.py)
- [python/tests/commands/builtin/databricks_volume/conftest.py](python/tests/commands/builtin/databricks_volume/conftest.py)
- [python/tests/commands/builtin/databricks_volume/test_call_counts.py](python/tests/commands/builtin/databricks_volume/test_call_counts.py)
- [python/tests/core/databricks_volume/conftest.py](python/tests/core/databricks_volume/conftest.py)
- [python/tests/core/databricks_volume/test_read.py](python/tests/core/databricks_volume/test_read.py)
- [python/tests/core/databricks_volume/test_readdir.py](python/tests/core/databricks_volume/test_readdir.py)
- [python/tests/core/databricks_volume/test_stat.py](python/tests/core/databricks_volume/test_stat.py)
- [python/tests/core/databricks_volume/test_write_ops.py](python/tests/core/databricks_volume/test_write_ops.py)
- [python/tests/core/dropbox/test_api.py](python/tests/core/dropbox/test_api.py)
- [python/tests/core/dropbox/test_watch.py](python/tests/core/dropbox/test_watch.py)
- [python/tests/core/onedrive/test_client.py](python/tests/core/onedrive/test_client.py)
- [python/tests/core/onedrive/test_copy_truncate.py](python/tests/core/onedrive/test_copy_truncate.py)
- [python/tests/core/onedrive/test_read.py](python/tests/core/onedrive/test_read.py)
- [python/tests/core/onedrive/test_readdir.py](python/tests/core/onedrive/test_readdir.py)
- [python/tests/core/onedrive/test_stat.py](python/tests/core/onedrive/test_stat.py)
- [python/tests/core/onedrive/test_stream.py](python/tests/core/onedrive/test_stream.py)
- [python/tests/core/onedrive/test_write.py](python/tests/core/onedrive/test_write.py)
- [python/tests/core/sharepoint/test_write.py](python/tests/core/sharepoint/test_write.py)
- [python/tests/resource/databricks_volume/test_databricks_volume.py](python/tests/resource/databricks_volume/test_databricks_volume.py)
- [typescript/packages/core/src/commands/builtin/databricks_volume/listing_calls.test.ts](typescript/packages/core/src/commands/builtin/databricks_volume/listing_calls.test.ts)
- [typescript/packages/core/src/core/databricks_volume/readdir.test.ts](typescript/packages/core/src/core/databricks_volume/readdir.test.ts)
- [typescript/packages/core/src/core/databricks_volume/readdir.ts](typescript/packages/core/src/core/databricks_volume/readdir.ts)
- [typescript/packages/core/src/core/databricks_volume/stat.test.ts](typescript/packages/core/src/core/databricks_volume/stat.test.ts)
- [typescript/packages/core/src/core/databricks_volume/stat.ts](typescript/packages/core/src/core/databricks_volume/stat.ts)
- [typescript/packages/core/src/core/dropbox/api.test.ts](typescript/packages/core/src/core/dropbox/api.test.ts)
- [typescript/packages/core/src/core/dropbox/api.ts](typescript/packages/core/src/core/dropbox/api.ts)
- [typescript/packages/core/src/core/dropbox/watch.test.ts](typescript/packages/core/src/core/dropbox/watch.test.ts)
- [typescript/packages/core/src/core/dropbox/watch.ts](typescript/packages/core/src/core/dropbox/watch.ts)

</details>



This section covers specialized cloud storage resources that extend Mirage's unified filesystem to enterprise storage (Box, Dropbox, Microsoft Graph), ML hubs (HuggingFace), and data lakehouse volumes (Databricks). These resources implement complex OAuth2 refresh flows, Microsoft Graph API navigation, and specialized ML dataset/model structures.

## Box & Dropbox Resources

Both `BoxResource` and `DropboxResource` provide unified filesystem access to their respective cloud APIs.

### Box Resource
The `BoxResource` integrates with the Box v2 API. Unlike traditional filesystems, Box uses numeric IDs for files and folders. Mirage abstracts this by maintaining a path-to-ID mapping in the index cache [python/mirage/cache/index.py:19-20]().

*   **Authentication**: Supports Developer Tokens, OAuth2 Code Flow (with `client_secret`), and PKCE Flow for browser environments.
*   **Token Rotation**: Implements strict refresh token rotation via the `BoxTokenManager`.

### Dropbox Resource
The `DropboxResource` provides access via the Dropbox v2 HTTP API [typescript/packages/core/src/core/dropbox/api.ts:1-10]().
*   **Implementation**: Uses `FakeDropboxRpc` for testing transport fakes [typescript/packages/core/src/core/dropbox/_test_util.ts:1-10]().
*   **Operations**: Implements standard VFS operations like `rename` [typescript/packages/core/src/core/dropbox/rename.test.ts:1-10]() and `rmdir` [python/tests/core/dropbox/test_rmdir.py:1-10]().
*   **Watch Support**: Dropbox supports native delta-based watching via `DropboxDeltaHook` [python/mirage/core/dropbox/watch.py:36-36](), which uses `list_folder/continue` for efficient change detection. If the cursor is invalidated, it falls back to a full `DropboxWalk` [python/mirage/core/dropbox/watch.py:48-52](). The `DropboxWalk` handles case-insensitive paths by stripping the root path correctly while preserving casing below it [python/mirage/core/dropbox/watch.py:96-100]().

Sources: [python/mirage/cache/index.py:19-20](), [typescript/packages/core/src/core/dropbox/api.ts:1-10](), [typescript/packages/core/src/core/dropbox/_test_util.ts:1-10](), [python/mirage/core/dropbox/watch.py:36-36](), [python/mirage/core/dropbox/watch.py:48-52](), [python/mirage/core/dropbox/watch.py:96-100](), [python/tests/core/dropbox/test_watch.py:45-59](), [typescript/packages/core/src/core/dropbox/watch.test.ts:47-65]()

---

## Microsoft Graph (OneDrive & SharePoint)

Mirage uses the Microsoft Graph API to bridge OneDrive and SharePoint. Both resources share a common logic layer in `mirage.core.msgraph` for drive-level operations.

### OneDrive Resource
`OneDriveResource` targets a user's personal or business drive. It supports advanced features like range-reads and version pinning.

*   **Read Flow**: Uses `read_bytes` [python/mirage/core/onedrive/read.py:7-7]() which can handle range headers (`Range: bytes=start-end`) [python/tests/core/onedrive/test_read.py:46-60]().
*   **Streaming**: The `read_stream` function yields chunks (default 8KB) via `stream_item` [python/mirage/core/onedrive/stream.py:25-36]().
*   **Write Flow**: Small files are uploaded via PUT; files exceeding `SIMPLE_UPLOAD_MAX` trigger an `uploadSession` with chunked concurrency [python/tests/core/onedrive/test_write.py:59-84]().

### SharePoint Resource
`SharePointResource` allows navigation of SharePoint Sites and Document Libraries. Paths follow the convention `/sp/[SiteName]/[LibraryName]/[Path]`.

*   **Resolution**: Paths are resolved to `drive_id` and `item_path` using internal caches for site and drive GUIDs [python/mirage/core/sharepoint/rename.py:12-16]().
*   **Operations**: Supports `rename_replace` [python/mirage/core/sharepoint/rename.py:20-22]() and chunked writes identical to OneDrive [python/tests/core/sharepoint/test_write.py:59-84]().

**Microsoft Graph Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Query["'cat /od/Docs/plan.pdf'"]
    end

    subgraph "CodeEntitySpace"
        Accessor["OneDriveAccessor"]
        Read["onedrive/read.py:read_bytes"]
        DriveOps["msgraph/drive_ops.py:stream_item"]
        Cache["IndexCacheStore"]
        
        Query -.-> Read
        Read -->|split_path| Accessor
        Read -->|calls| DriveOps
        Read -->|invalidate| Cache
    end
```
Sources: [python/mirage/core/onedrive/read.py:7-7](), [python/mirage/core/onedrive/stream.py:25-36](), [python/mirage/core/sharepoint/rename.py:10-24](), [python/tests/core/onedrive/test_read.py:46-60](), [python/tests/core/onedrive/test_write.py:59-84](), [python/tests/core/sharepoint/test_write.py:59-84]()

---

## HuggingFace Resources

HuggingFace resources (Models, Datasets, Spaces) are exposed via the `hf` (TypeScript) or `hf_buckets` (Python) backend [spec/layout_exceptions.json:14-16]().

*   **Virtual Directory Logic**: HuggingFace backends often do not hold "empty" directory markers. A directory exists only if it contains keys [integ/target_exceptions.json:10-11]().
*   **Implementation**: Python uses `hf_buckets` [python/mirage/core/hf_buckets/readdir.py:1-5](), while TypeScript uses the `hf` alias [typescript/packages/node/src/core/hf/readdir.ts:1-10]().
*   **Search**: Implements `find` for recursive metadata traversal across repositories [typescript/packages/node/src/core/hf/find.ts:1-10]().
*   **MCP Integration**: The `hf_hub` fake server includes an MCP (Model Context Protocol) arm [integ/server/hf_hub/mcp.ts:144-163]() that replays captured tool documents and markdown responses from the live Hugging Face server. This ensures that agents interacting with the `hf` CLI experience the same tool surface as they would with the real service. The tool document is captured, not authored, to avoid introducing Mirage-specific biases into agent evaluations [integ/server/hf_hub/mcp.ts:73-79]().

**HuggingFace Hub MCP Data Flow**
```mermaid
graph TD
    Agent["AI Agent"]
    MirageHFCLI["Mirage 'hf' CLI"]
    MCPClient["@modelcontextprotocol/sdk/client"]
    HFMCPServer["integ/server/hf_hub/mcp.ts:startHfMcpServer"]
    HFHubRoutes["integ/server/hf_hub/routes.ts:hfHubRoutes"]
    ToolDoc["integ/fixtures/hf-hub/tools.json"]
    READMEFixture["integ/fixtures/hf-hub/README.md"]

    Agent -- "Calls 'hf' CLI" --> MirageHFCLI
    MirageHFCLI -- "Dispatches to MCP" --> MCPClient
    MCPClient -- "Connects to" --> HFMCPServer
    HFMCPServer -- "Loads" --> ToolDoc
    HFMCPServer -- "Loads" --> READMEFixture
    HFMCPServer -- "Dispatches calls via" --> HFHubRoutes
    HFHubRoutes -- "Interacts with" --> HFHubStore[("integ/server/hf_hub/store.ts")]
    HFHubRoutes -- "Renders markdown via" --> HFHubRender[("integ/server/hf_hub/render.ts")]
```
Sources: [spec/layout_exceptions.json:14-16](), [integ/target_exceptions.json:10-11](), [python/mirage/core/hf_buckets/readdir.py:1-5](), [typescript/packages/node/src/core/hf/readdir.ts:1-10](), [typescript/packages/node/src/core/hf/find.ts:1-10](), [integ/server/hf_hub/mcp.ts:73-79](), [integ/server/hf_hub/mcp.ts:144-163]()

---

## Databricks Volume Resource

The `DatabricksVolumeResource` provides access to Unity Catalog Volumes. It bridges the Databricks Files API.

### Key Implementation Detail: Non-Atomic Operations
The Databricks Files API lacks a native atomic `rename`. Mirage implements `rename` as a `copy` followed by a `delete` [typescript/packages/core/src/core/databricks_volume/rename.ts:32-34](). This requires careful handling to prevent data loss:
1.  **Same-path Guard**: If source and destination are identical, the operation returns early to avoid self-deletion [typescript/packages/core/src/core/databricks_volume/rename.ts:39-44]().
2.  **Subtree Guard**: Prevents moving a directory into itself, which would trigger infinite recursion [typescript/packages/core/src/core/databricks_volume/rename.ts:46-51]().

### Data Flow for Databricks
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        DV_ACC["DatabricksVolumeAccessor"]
        DV_RN["databricks_volume/rename.ts"]
        DV_CP["databricks_volume/copy.ts"]
        DV_RM["databricks_volume/rm.ts"]
        API["Databricks Files API"]
    end

    DV_RN -->|1. check same path| DV_ACC
    DV_RN -->|2. copy| DV_CP
    DV_CP -->|PUT /fs/files| API
    DV_RN -->|3. delete source| DV_RM
    DV_RM -->|DELETE /fs/files| API
```
Sources: [typescript/packages/core/src/core/databricks_volume/rename.ts:26-60](), [typescript/packages/core/src/core/databricks_volume/copy.ts:18-20](), [python/tests/core/databricks_volume/conftest.py:53-78]()

---

## Nextcloud Resource

The `NextcloudResource` provides access to Nextcloud instances via WebDAV.

*   **Watch Support**: Nextcloud supports watch via recursive PROPFIND and WebDAV ETags for fingerprinting [docs/python/watch-matrix.mdx:22-22](). The `webhook_listeners` app (Nextcloud 30+) can provide push signals.

Sources: [docs/python/watch-matrix.mdx:22-22]()

---

## Watch Support Matrix

Mirage's watch system is designed with two components: **Delivery** (handled by `ws.watch()` and `ws.notify()`, which works for all mounts) and **Detection** (backend-specific). The table below summarizes detection support for cloud storage resources.

| Resource | Pull (`delta_hook`) | Fingerprint | Push signal (provider-side) |
| :--- | :--- | :--- | :--- |
| **Nextcloud** | ✓ recursive PROPFIND | WebDAV ETag | `webhook_listeners` app (Nextcloud 30+) |
| **Dropbox** | ✓ `list_folder/continue` (walk is reset) | `content_hash` | Dropbox webhooks + cursor delta |
| **Hugging Face** | ✓ recursive tree listing | Hub ETag | — |
| **Google Drive** | ✓ per-folder descent | `modifiedTime` | `changes.watch` push channels |
| **OneDrive / SharePoint** | ✓ per-folder descent | `cTag` | Graph change notifications + delta API |
| **Box** | ✓ per-folder descent | content `sha1` | Box `/events` long poll |

**Key Details on Watch Detection:**

*   **Pull Mechanisms**: Some resources (e.g., Nextcloud, Hugging Face) can perform a full recursive listing in a single request. Others (e.g., Google Drive, OneDrive, Box) require descending folder by folder due to API limitations [docs/python/watch-matrix.mdx:52-55]().
*   **Native Cursors**: Providers like Dropbox, Microsoft Graph, and Google Drive offer native cursors for faster delta pulls. Mirage uses these as the primary pull mechanism, with a full walk as a fallback for cursor invalidation [docs/python/watch-matrix.mdx:57-60]().
*   **Fingerprinting**: The `Fingerprint` column indicates what the backend uses to determine if a file's content has changed. Content-addressed fingerprints (e.g., `content_hash` for Dropbox, `sha1` for Box) ensure that only actual content changes trigger an `UPDATE` event.

Sources: [docs/python/watch-matrix.mdx:1-130](), [python/mirage/core/dropbox/watch.py:36-36]()

---

## Resource Comparison Matrix

| Resource | Backend Alias (PY/TS) | Auth Mechanism | Directory Markers | Watch Support |
| :--- | :--- | :--- | :--- | :--- |
| **Box** | `box` / `box` | OAuth2 (Strict Rotation) | Persistent IDs | ✓ Pull (per-folder descent) |
| **Dropbox** | `dropbox` / `dropbox` | OAuth2 (Refresh Token) | Path-based | ✓ Pull (`list_folder/continue`) |
| **OneDrive** | `onedrive` / `onedrive` | MSAL / Graph Token | Item IDs | ✓ Pull (per-folder descent) |
| **SharePoint** | `sharepoint` / `sharepoint` | MSAL / Graph Token | Site/Drive IDs | ✓ Pull (per-folder descent) |
| **Nextcloud** | `nextcloud` / `nextcloud` | WebDAV Basic/Digest | Path-based | ✓ Pull (recursive PROPFIND) |
| **HuggingFace**| `hf_buckets` / `hf` | HF Token | Key-driven (Implicit) | ✓ Pull (recursive tree listing) |
| **Databricks** | `databricks` / `databricks` | PAT / OAuth2 | Explicit (`mkdir`) | — |

Sources: [spec/layout_exceptions.json:14-30](), [integ/target_exceptions.json:10-20](), [python/mirage/core/sharepoint/rename.py:10-24](), [docs/python/watch-matrix.mdx:1-130]()

---

# Page: Writing a Custom Resource

# Writing a Custom Resource

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs.json](docs/docs.json)
- [docs/home/architecture.mdx](docs/home/architecture.mdx)
- [docs/home/install.mdx](docs/home/install.mdx)
- [docs/home/resource-matrix.mdx](docs/home/resource-matrix.mdx)
- [docs/python/agents/openhands.mdx](docs/python/agents/openhands.mdx)
- [docs/python/quickstart.mdx](docs/python/quickstart.mdx)
- [docs/python/resource/databricks_volume.mdx](docs/python/resource/databricks_volume.mdx)
- [docs/python/resource/dropbox.mdx](docs/python/resource/dropbox.mdx)
- [docs/python/resource/gridfs.mdx](docs/python/resource/gridfs.mdx)
- [docs/python/resource/index.mdx](docs/python/resource/index.mdx)
- [docs/python/resource/new.mdx](docs/python/resource/new.mdx)
- [docs/typescript/box.mdx](docs/typescript/box.mdx)
- [docs/typescript/dropbox.mdx](docs/typescript/dropbox.mdx)
- [docs/typescript/quickstart.mdx](docs/typescript/quickstart.mdx)
- [docs/typescript/resource/new.mdx](docs/typescript/resource/new.mdx)
- [docs/typescript/setup/databricks_volume.mdx](docs/typescript/setup/databricks_volume.mdx)
- [examples/python/other/custom_resource.py](examples/python/other/custom_resource.py)
- [examples/typescript/other/custom_resource.ts](examples/typescript/other/custom_resource.ts)
- [integ/bash/printf/basic.json](integ/bash/printf/basic.json)
- [integ/truth/custom_resource.json](integ/truth/custom_resource.json)
- [python/mirage/resource/generic.py](python/mirage/resource/generic.py)
- [python/mirage/resource/registry.py](python/mirage/resource/registry.py)
- [python/tests/core/redis/conftest.py](python/tests/core/redis/conftest.py)
- [python/tests/resource/test_generic.py](python/tests/resource/test_generic.py)
- [python/tests/resource/test_registry.py](python/tests/resource/test_registry.py)
- [typescript/packages/browser/src/resource/registry.ts](typescript/packages/browser/src/resource/registry.ts)
- [typescript/packages/core/src/resource/generic.test.ts](typescript/packages/core/src/resource/generic.test.ts)
- [typescript/packages/core/src/resource/generic.ts](typescript/packages/core/src/resource/generic.ts)
- [typescript/packages/node/src/resource/registry.test.ts](typescript/packages/node/src/resource/registry.test.ts)
- [typescript/packages/node/src/resource/registry.ts](typescript/packages/node/src/resource/registry.ts)

</details>



This page details how to extend Mirage by writing custom resources. It covers the use of the `GenericResource` helper, the resource registration APIs (`register_resource` in Python and `register` in TypeScript), entry-point plugins for automatic discovery, defining configuration schemas, and the requirements for state round-trips during snapshotting.

## Shipping Your Own Backend

Mirage allows you to integrate external systems as virtual filesystems or services by creating custom resources. You can develop these resources as standalone Python or TypeScript files within your own project, without modifying the Mirage codebase directly. The core `mirage` package exports all necessary components for this purpose.

The primary tool for creating custom resources is the `GenericResource` class [python/mirage/resource/generic.py:120-121](). This class simplifies the process by wiring up a full set of generic shell commands (like `ls`, `cat`, `grep`, `find`, etc.) and glob resolution based on a few core I/O functions you provide.

### Core Components of a Custom Resource

A custom resource typically involves the following components:

1.  **Configuration Schema**: A Pydantic `BaseModel` (Python) or Zod schema (TypeScript) to define the resource's configuration parameters. This ensures type safety and validation. Secrets should be wrapped in `SecretStr` [docs/python/resource/new.mdx:26-27]().
2.  **Accessor**: A class that encapsulates the client or transport logic for interacting with the external system. It holds the authenticated client instance.
3.  **CommandIO Table**: A collection of asynchronous functions that implement the fundamental VFS operations (e.g., `readdir`, `read_bytes`, `stat`). These functions receive the `Accessor` instance and a `PathSpec` [python/mirage/resource/generic.py:19-26]().
4.  **GenericResource Instance**: An instance of `GenericResource` that ties together the accessor, CommandIO table, and other resource-specific configurations.

Here's a Python example demonstrating these components:

```python
from functools import partial

from pydantic import BaseModel, SecretStr

from mirage import (Accessor, CommandIO, FileStat, GenericResource,
                    stream_from_bytes)


class JiraConfig(BaseModel):
    site: str
    token: SecretStr


class JiraAccessor(Accessor):
    def __init__(self, config: JiraConfig) -> None:
        self.client = make_client(config)


async def readdir(accessor, path, index=None) -> list[str]: ...
async def read_bytes(accessor, path, index=None) -> bytes: ...
async def stat(accessor, path, index=None) -> FileStat: ...


class JiraResource(GenericResource):
    CONFIG_CLS = JiraConfig

    def __init__(self, config: JiraConfig) -> None:
        super().__init__(
            name="jira",
            accessor=JiraAccessor(config),
            io=CommandIO(
                readdir=readdir,
                read_bytes=read_bytes,
                read_stream=partial(stream_from_bytes, read_bytes),
                stat=stat,
                is_mounted=lambda a: True,
                local=False,
            ),
            prompt="Issues rendered as .json files.",
        )
```
Sources: [docs/python/resource/new.mdx:17-57]()

### `GenericResource` Capabilities

The `GenericResource` class automatically provides a rich set of functionalities:

*   **Generic Commands**: By implementing `readdir`, `read_bytes`, and `stat` in your `CommandIO` table, you automatically get support for commands like `ls`, `cat`, `grep`, `find`, `head`, `wc`, etc. [python/mirage/resource/generic.py:120-132]().
*   **VFS/FUSE Operations**: The same `CommandIO` table is used to derive VFS/FUSE operations, enabling your resource to be exposed as a native OS directory [docs/python/resource/new.mdx:62-64]().
*   **Optional Operations**: You can enable more advanced operations by providing additional functions in your `CommandIO` table, such as `write` for byte-mutation commands or `find` for native fast paths [python/mirage/resource/generic.py:127-129]().
*   **Command Overrides**: If your resource needs to implement a generic command differently, you can suppress the default implementation using the `overrides` parameter and provide your own via `commands` [python/mirage/resource/generic.py:153-156]().
*   **Custom Commands**: You can add bespoke commands specific to your resource using the `commands` parameter [python/mirage/resource/generic.py:155-156]().

### Resource Registration

To make your custom resource discoverable by name (e.g., for use in workspace YAML, snapshots, or the daemon), you need to register it.

#### Python Registration

In Python, you can register a resource programmatically using `register_resource`:

```python
from mirage import register_resource

register_resource("jira", JiraResource, JiraConfig)
```
Sources: [docs/python/resource/new.mdx:70-72]()

Alternatively, you can ship your resource as a Python package with an entry point. Mirage will automatically discover resources defined this way:

```toml
[project.entry-points."mirage.resources"]
jira = "mypackage.backends:JiraResource"
```
Sources: [docs/python/resource/new.mdx:77-79]()

The entry point should point to the resource class. If your resource's constructor takes a typed configuration, declare a `CONFIG_CLS` class attribute on your resource class [docs/python/resource/new.mdx:81-82]().

#### TypeScript Registration

In TypeScript, you register resources using the `register` function:

```typescript
import { register } from '@struktoai/mirage-core/resource/registry'
import { MyResource } from './my_resource'
import { MyConfig } from './my_config'

register('my_resource', async (config) => new MyResource(MyConfig.parse(config)))
```
Sources: [typescript/packages/node/src/resource/registry.ts:29-39]() (conceptual, actual `register` is in `mirage-core`)

The `register` function takes the resource name and an asynchronous factory function that creates an instance of your resource from a configuration object.

### Configuration Schemas and State Round-Trip

Mirage uses configuration schemas (Pydantic `BaseModel` in Python, Zod in TypeScript) to validate resource configurations. This ensures that mount configurations are correct at the time of creation, rather than failing later during an API call [typescript/packages/node/src/resource/registry.test.ts:88-91]().

When a resource is snapshotted, its state is serialized. For custom resources, you need to consider how their state is handled:

*   **Mirage-owned state**: If your resource holds in-memory content (e.g., a RAM-backed store), you should override `get_state` and `load_state` to serialize and deserialize this content. This allows a snapshot to fully restore the resource with its content [python/mirage/resource/generic.py:135-139]().
*   **Observed remote state**: If your resource primarily observes content in a remote service, you can keep the default state (which indicates `needs_override`). In this case, you should set `supports_snapshot=True` and ensure `FileStat.fingerprint` is populated with a stable version marker. When loading a snapshot, Mirage will request the live resource back, potentially requiring fresh credentials [python/mirage/resource/generic.py:140-144]().

Secrets in configuration (e.g., `SecretStr` fields) are automatically redacted when the resource state is serialized for snapshots [typescript/packages/node/src/resource/registry.test.ts:117-135]().

### Mounting Custom Resources

Once registered, your custom resource can be mounted in a `Workspace` like any built-in resource.

```python
from mirage import MountMode, Workspace

# Assuming JiraResource and JiraConfig are defined and registered
# Or, if not registered, you can pass the class directly:
# ws = Workspace({"/jira/": JiraResource(JiraConfig(site="example.com", token="secret"))})

ws = Workspace({"/jira/": JiraResource(JiraConfig(site="example.com", token="secret"))},
               mode=MountMode.READ)
```
Sources: [docs/python/resource/new.mdx:59-60]()

You can also reference custom resources directly in workspace YAML files using a colon-separated path to the class:

```yaml
mounts:
  /jira:
    resource: ./jira.py:JiraResource
  /wiki:
    resource: mypackage.backends:WikiResource
```
Sources: [docs/python/resource/new.mdx:87-91]()

A relative path resolves against the config file's directory. A registry name always takes precedence over a direct reference [docs/python/resource/new.mdx:93-94]().

### Diagram: Custom Resource Integration

```mermaid
graph TD
    subgraph "User Code"
        A[CustomResourceClass] --> B{register_resource / register};
        C[Workspace Config (YAML/Code)] --> D{Mount Point};
    end

    subgraph "Mirage Core"
        B --> E[Resource Registry];
        D --> F[Resource Factory];
        E -- "Lookup by name" --> F;
        F -- "Instantiate" --> G[CustomResource Instance];
        G -- "Implements" --> H[BaseResource Interface];
        H -- "Uses" --> I[CommandIO Table];
        H -- "Uses" --> J[Accessor];
        I -- "Provides core VFS ops" --> K[Generic Command Bindings];
        J -- "Interacts with" --> L[External System API];
        K -- "Exposes" --> M[Shell Commands (ls, cat, etc.)];
        H -- "Exposes" --> N[VFS/FUSE Operations];
    end

    subgraph "External System"
        L -- "Data/Services" --> O[External System];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style O fill:#f9f,stroke:#333,stroke-width:2px
```
Title: "Custom Resource Integration Flow"
Sources:
- [docs/python/resource/new.mdx:17-57]()
- [docs/python/resource/new.mdx:70-72]()
- [docs/python/resource/new.mdx:77-79]()
- [docs/python/resource/new.mdx:87-91]()
- [python/mirage/resource/generic.py:120-121]()
- [python/mirage/resource/generic.py:19-26]()
- [python/mirage/resource/generic.py:127-129]()
- [python/mirage/resource/generic.py:153-156]()

## Contributing a Built-in Resource

For resources that are intended to be part of the Mirage distribution, follow the internal four-layer layout within the Mirage repository. This structure ensures consistency and maintainability, often mirroring the design in both Python and TypeScript.

### File Structure for Built-in Resources

```text
python/mirage/
  resource/<name>/
    __init__.py
    config.py
    prompt.py
    <name>.py
  accessor/<name>.py
  core/<name>/
    read.py
    readdir.py
    stat.py
  ops/<name>/
    __init__.py          # OPS derived from the CommandIO table
  commands/builtin/<name>/
    __init__.py
    io.py                # the CommandIO table
    <resource-specific commands>.py
```
Sources: [docs/python/resource/new.mdx:107-124]()

### Key Considerations for Built-ins

*   **PathSpec**: Always use `PathSpec` values for paths within the VFS, not raw strings [docs/python/resource/new.mdx:104]().
*   **Configuration**: Define a Pydantic `BaseModel` for the resource's configuration in `config.py`.
*   **Accessor**: Create an `Accessor` class in `accessor/<name>.py` to manage the client connection to the external service.
*   **Registry Entry**: Add a lazy `ResourceEntry` to `mirage/resource/registry.py` [docs/python/resource/new.mdx:140-141](). This is crucial for the resource to be discoverable by name for YAML configurations, snapshots, and the daemon.
*   **Core VFS Operations**: Implement the fundamental VFS operations (`read`, `readdir`, `stat`) in `core/<name>/`.
*   **CommandIO Table**: Define the `CommandIO` table in `commands/builtin/<name>/io.py`. This table maps the core VFS operations to the generic command set.
*   **Resource-Specific Commands**: Implement any unique commands for your resource in `commands/builtin/<name>/`.
*   **Tests**: Add corresponding tests under `python/tests/` to ensure functionality and parity.

### Diagram: Built-in Resource Structure

```mermaid
graph TD
    subgraph "Python Mirage Monorepo"
        A[python/mirage/resource/<name>/__init__.py] --> B[python/mirage/resource/<name>/config.py];
        A --> C[python/mirage/resource/<name>/<name>.py];
        C -- "Uses" --> D[python/mirage/accessor/<name>.py];
        C -- "Uses" --> E[python/mirage/commands/builtin/<name>/io.py];
        E -- "Implements" --> F[Core VFS Operations (read, readdir, stat)];
        F -- "Defined in" --> G[python/mirage/core/<name>/];
        C -- "Registers" --> H[python/mirage/resource/registry.py];
        C -- "Provides" --> I[python/mirage/ops/<name>/__init__.py];
        C -- "Includes" --> J[python/mirage/commands/builtin/<name>/<resource-specific commands>.py];
    end

    subgraph "Mirage Core"
        H -- "Populates" --> K[REGISTRY];
        K -- "Used by" --> L[build_resource];
        L -- "Creates" --> M[Resource Instance];
    end

    subgraph "External System"
        D -- "Interacts with" --> N[External System API];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
```
Title: "Built-in Resource File Structure and Data Flow"
Sources:
- [docs/python/resource/new.mdx:107-124]()
- [docs/python/resource/new.mdx:140-141]()
- [docs/python/resource/new.mdx:104]()
- [python/mirage/resource/registry.py:35-163]()
- [python/mirage/resource/registry.py:24-25]()

## Resource Matrix and Capabilities

The `Resource Matrix` [docs/home/resource-matrix.mdx:1-5]() provides a comprehensive overview of all available resources, their access modes (`read`, `write`, `exec`, `actions`), and supported runtimes (Python, Node.js, Browser). Each resource's capabilities, such as `index_ttl`, `caches_reads`, `supports_snapshot`, and `sizes_always_known`, are tracked and validated against a committed specification manifest [python/tests/resource/test_registry.py:47-76](). This ensures consistency across Python and TypeScript implementations.

These capabilities determine how a resource behaves regarding caching, snapshotting, and size reporting. For instance, `caches_reads` indicates whether repeated reads are served from the file cache [typescript/packages/core/src/resource/generic.ts:72](), and `supports_snapshot` dictates if a resource's state can be captured and restored [typescript/packages/core/src/resource/generic.ts:83-85]().

Sources:
- [docs/home/resource-matrix.mdx:1-5]()
- [python/tests/resource/test_registry.py:47-76]()
- [typescript/packages/core/src/resource/generic.ts:72]()
- [typescript/packages/core/src/resource/generic.ts:83-85]()

---

# Page: Agent Framework Integrations

# Agent Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integ/runtime/cli.sh](integ/runtime/cli.sh)
- [integ/runtime/local.json](integ/runtime/local.json)
- [integ/runtime/monty.json](integ/runtime/monty.json)
- [integ/runtime/pyodide.json](integ/runtime/pyodide.json)
- [integ/runtime/quickjs.json](integ/runtime/quickjs.json)
- [integ/runtime/run.py](integ/runtime/run.py)
- [integ/runtime/run.ts](integ/runtime/run.ts)
- [integ/runtime/wasi.json](integ/runtime/wasi.json)
- [python/mirage/__init__.py](python/mirage/__init__.py)
- [typescript/packages/core/src/index.ts](typescript/packages/core/src/index.ts)
- [typescript/packages/core/src/runtime/python/pyodide/execution.test.ts](typescript/packages/core/src/runtime/python/pyodide/execution.test.ts)
- [typescript/packages/core/src/runtime/python/pyodide/py/execution.py](typescript/packages/core/src/runtime/python/pyodide/py/execution.py)
- [typescript/packages/node/src/workspace/pyodide_streams.test.ts](typescript/packages/node/src/workspace/pyodide_streams.test.ts)

</details>



The purpose of Mirage's integration layer is to bridge the gap between AI agent reasoning and heterogeneous data sources. By providing a unified Virtual Filesystem (VFS) and a POSIX-like toolset, Mirage allows agents to interact with cloud storage, databases, and productivity tools using standard bash commands like `ls`, `grep`, and `cat`.

Mirage provides native adapters for the most popular AI frameworks in both Python and TypeScript, ensuring that agents can use the `Workspace` as a sandbox or a tool layer with minimal configuration.

### Framework Compatibility Matrix

| Framework | Language | Integration Type | Dependency Extra / Package |
| :--- | :--- | :--- | :--- |
| **OpenAI Agents SDK** | Python | Sandbox / Tool | `mirage-ai[openai]` [python/pyproject.toml:134-135]() |
| **LangChain** | Python / TS | Toolset | `mirage-ai[deepagents]` [python/pyproject.toml:143-146]() |
| **Vercel AI SDK** | TypeScript | Toolset | `ai` [typescript/packages/agents/package.json:97]() |
| **Pydantic AI** | Python | Toolset | `mirage-ai[pydantic-ai]` [python/pyproject.toml:137-141]() |
| **Mastra** | TypeScript | Toolset | `@mastra/core` [typescript/packages/agents/package.json:94]() |
| **Agno** | Python | Toolkit | `mirage-ai[agno]` [python/pyproject.toml:154-157]() |
| **OpenHands** | Python | Sandbox | `mirage-ai[openhands]` [python/pyproject.toml:148-152]() |
| **CAMEL** | Python | Toolkit | `mirage-ai[camel]` [python/pyproject.toml:164-168]() |

### Bridging Natural Language to Code Entity Space

The following diagram illustrates how an agent's natural language intent (e.g., "Find the latest invoice in S3") is translated through framework-specific adapters into Mirage code entities.

**Agent to VFS Execution Flow**
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["Agent Intent"]
  end

  subgraph "FrameworkAdapterLayer"
    B1["MirageRunner (Python)"]
    B2["mirageTools (TypeScript)"]
  end

  subgraph "CodeEntitySpace (mirage-core)"
    C["WorkspaceRunner"]
    D["ShellParser"]
    E["CommandRegistry"]
    F["Workspace"]
  end

  A --> B1
  A --> B2
  B1 --> C
  B2 --> C
  C --> D
  D --> E
  E --> F
```
Sources: [typescript/packages/core/src/index.ts:113](), [python/mirage/__init__.py:23]()

---

## Python Agent Integrations

The Python implementation of Mirage focuses on deep integration with the OpenAI ecosystem and heavy-duty agentic frameworks like LangChain, Pydantic AI, and OpenHands. It supports complex tool-calling patterns through specialized adapters.

### Key Components
*   **`WorkspaceRunner`**: The primary orchestrator that wraps a `Workspace` to provide high-level execution methods suitable for tool-calling [python/mirage/__init__.py:23]().
*   **Framework Adapters**: Specific implementations for `agno` [python/pyproject.toml:154-157](), `camel-ai` [python/pyproject.toml:164-168](), and `pydantic-ai` [python/pyproject.toml:137-141]().
*   **System Prompt Helpers**: Standardized instructions that inform the LLM how to use the Mirage VFS, including resource-specific prompts.

For details, see [Python Agent Integrations](#4.1).

**Sources:** [python/pyproject.toml:134-168](), [python/mirage/__init__.py:23]()

---

## TypeScript Agent Integrations

The TypeScript integrations are primarily housed in the `@struktoai/mirage-agents` package. They are designed to be runtime-agnostic, supporting Node.js, Edge functions, and Browser environments.

### Key Components
*   **Vercel AI SDK**: Provides `mirageTools()` helper functions to generate a compatible toolset for the `ai` package.
*   **Mastra**: An adapter that maps Mirage commands to Mastra's tool definition format.
*   **OpenAI Agents**: Integration with `@openai/agents` for TypeScript-based agent workflows.
*   **Pi Coding Agent**: Specialized extension for `@earendil-works/pi-coding-agent`.

For details, see [TypeScript Agent Integrations](#4.2).

**Sources:** [typescript/packages/core/src/index.ts:113]()

---

## MCP & Coding Agent Plugins

Mirage implements the **Model Context Protocol (MCP)** to allow any MCP-compatible client (like Claude Desktop or Cursor) to access the virtual filesystem. It also provides native plugins for coding-specific agents.

### Key Components
*   **MCP Server**: Built using the `@modelcontextprotocol/sdk`, exposing Mirage as a set of tools and resources.
*   **DeepSeek Harness (DSH)**: A specialized plugin architecture (`@struktoai/mirage-dsh`) that integrates `MirageFileSystem` and `MirageShellExecutor` directly into the Cordis-based DSH environment.
*   **OpenCode**: Native plugin support for the OpenCode AI ecosystem.

For details, see [MCP & Coding Agent Plugins (Codex, Claude Code, DSH)](#4.3).

**Sources:** [typescript/packages/core/src/index.ts:113]()

---

## Unified Execution Model

Regardless of the framework used, Mirage follows a consistent execution pipeline. The framework adapter passes a command string to the `WorkspaceRunner`, which handles the lifecycle of the command within the `Workspace`.

**Internal Dispatch Mapping**
```mermaid
graph LR
  subgraph "FrameworkToolCall"
    TC["SystemPrompt / ToolSpec"]
  end

  subgraph "mirage-core Dispatcher"
    WR[WorkspaceRunner]
    SP[ShellParser]
    CR[CommandRegistry]
  end

  subgraph "FilesystemOps"
    VFS[Workspace]
  end

  TC --> WR
  WR --> SP
  SP --> CR
  CR --> VFS
```

### Usage Pattern
1.  **Provision**: Define a `Workspace` with various mounts (e.g., S3, GitHub, Slack) [typescript/packages/core/src/index.ts:113-114]().
2.  **Bind**: Attach the `Workspace` to an agent framework using the appropriate adapter.
3.  **Prompt**: Include framework-specific prompts to teach the agent about available filesystem paths and enhanced command capabilities.
4.  **Execute**: The agent calls tools, which Mirage executes against the virtualized resources via `OpsRegistry` [typescript/packages/core/src/index.ts:50]().

**Sources:** [typescript/packages/core/src/index.ts:50-114](), [python/mirage/__init__.py:23-25]()

---

# Page: Python Agent Integrations

# Python Agent Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conformance/cases/grep.json](conformance/cases/grep.json)
- [integ/unix/grep/binary.json](integ/unix/grep/binary.json)
- [integ/unix/rg/I.upper.json](integ/unix/rg/I.upper.json)
- [python/mirage/agents/langchain/backend.py](python/mirage/agents/langchain/backend.py)
- [python/mirage/agents/pydantic_ai/backend.py](python/mirage/agents/pydantic_ai/backend.py)
- [python/mirage/cache/index/ram.py](python/mirage/cache/index/ram.py)
- [python/mirage/commands/builtin/generic/grep.py](python/mirage/commands/builtin/generic/grep.py)
- [python/mirage/commands/builtin/generic/rg.py](python/mirage/commands/builtin/generic/rg.py)
- [python/mirage/commands/builtin/generic/zgrep.py](python/mirage/commands/builtin/generic/zgrep.py)
- [python/mirage/commands/builtin/github/du.py](python/mirage/commands/builtin/github/du.py)
- [python/mirage/commands/builtin/grep_binary.py](python/mirage/commands/builtin/grep_binary.py)
- [python/mirage/resource/redis/redis.py](python/mirage/resource/redis/redis.py)
- [python/mirage/resource/redis/store.py](python/mirage/resource/redis/store.py)
- [python/tests/agents/langchain/test_backend.py](python/tests/agents/langchain/test_backend.py)
- [python/tests/commands/builtin/generic/test_grep.py](python/tests/commands/builtin/generic/test_grep.py)
- [python/tests/commands/builtin/generic/test_rg.py](python/tests/commands/builtin/generic/test_rg.py)
- [python/tests/commands/builtin/test_grep_binary.py](python/tests/commands/builtin/test_grep_binary.py)
- [python/tests/core/redis/test_read.py](python/tests/core/redis/test_read.py)
- [python/tests/core/redis/test_write.py](python/tests/core/redis/test_write.py)
- [python/tests/resource/redis/test_escape_glob.py](python/tests/resource/redis/test_escape_glob.py)
- [python/tests/resource/redis/test_redis_provider.py](python/tests/resource/redis/test_redis_provider.py)
- [python/tests/resource/redis/test_redis_store.py](python/tests/resource/redis/test_redis_store.py)
- [python/tests/utils/test_bre.py](python/tests/utils/test_bre.py)
- [typescript/packages/agents/src/langchain/backend.ts](typescript/packages/agents/src/langchain/backend.ts)
- [typescript/packages/browser/src/resource/redis/redis_live.test.ts](typescript/packages/browser/src/resource/redis/redis_live.test.ts)
- [typescript/packages/browser/src/resource/redis/store.test.ts](typescript/packages/browser/src/resource/redis/store.test.ts)
- [typescript/packages/browser/src/resource/redis/store.ts](typescript/packages/browser/src/resource/redis/store.ts)
- [typescript/packages/core/src/commands/builtin/generic/grep.ts](typescript/packages/core/src/commands/builtin/generic/grep.ts)
- [typescript/packages/core/src/commands/builtin/generic/grep_count.test.ts](typescript/packages/core/src/commands/builtin/generic/grep_count.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/grep_warnings.test.ts](typescript/packages/core/src/commands/builtin/generic/grep_warnings.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/rg.ts](typescript/packages/core/src/commands/builtin/generic/rg.ts)
- [typescript/packages/core/src/commands/builtin/generic/rg_multipath.test.ts](typescript/packages/core/src/commands/builtin/generic/rg_multipath.test.ts)
- [typescript/packages/core/src/commands/builtin/generic/zgrep.ts](typescript/packages/core/src/commands/builtin/generic/zgrep.ts)
- [typescript/packages/core/src/commands/builtin/grep_binary.test.ts](typescript/packages/core/src/commands/builtin/grep_binary.test.ts)
- [typescript/packages/core/src/commands/builtin/grep_binary.ts](typescript/packages/core/src/commands/builtin/grep_binary.ts)
- [typescript/packages/core/src/commands/builtin/ram/rg.test.ts](typescript/packages/core/src/commands/builtin/ram/rg.test.ts)
- [typescript/packages/core/src/utils/bre.test.ts](typescript/packages/core/src/utils/bre.test.ts)
- [typescript/packages/core/src/utils/bre.ts](typescript/packages/core/src/utils/bre.ts)
- [typescript/packages/node/src/resource/redis/store.test.ts](typescript/packages/node/src/resource/redis/store.test.ts)
- [typescript/packages/node/src/resource/redis/store.ts](typescript/packages/node/src/resource/redis/store.ts)

</details>



This page details the Python-side agent adapters that bridge the Mirage Virtual Filesystem (VFS) and command execution pipeline with popular AI agent frameworks. These integrations allow agents to interact with disparate data sources (S3, Slack, GitHub, etc.) through a unified bash-like interface or specialized tool calls.

## Overview of Python Adapters

Mirage provides a set of adapters that translate agent-specific tool call formats into Mirage operations. The core of these integrations lies in providing the agent with a "sandbox" environment where it can execute commands, manage files, and maintain state across turns. Most integrations are provided as optional extras to keep the core package lightweight.

### Key Integration Components

| Component | Description |
| :--- | :--- |
| `MirageToolOperations` | The shared logic layer that implements standard agent actions like `read`, `write`, `ls`, and `execute` against a `Workspace`. |
| `MirageSandboxClient` | A specialized client for the OpenAI Agents SDK that manages workspace lifecycle and tool dispatching. |
| `MirageRunner` | A high-level utility to execute bash commands within a workspace and return structured results to an agent. |
| `MirageShellTool` | The Haystack-specific tool that gives an agent bash access to the workspace. |
| `MirageToolkit` | The Agno-specific integration wrapper for the Mirage filesystem. |

Sources: [python/mirage/agents/claude_agent_sdk/server.py:28-30](), [docs/python/agents/index.mdx:7-17](), [docs/python/agents/haystack.mdx:27-31]()

## Claude Agent SDK & MCP Integration

Mirage supports the `claude-agent-sdk` via an in-process Model Context Protocol (MCP) server. The `MirageServer` function creates an SDK-compatible server that exposes the Mirage VFS as a set of tools [python/mirage/agents/claude_agent_sdk/server.py:82-94]().

### Tool Definitions
The SDK server exposes several primary tools, each mapped to a `MirageToolOperations` method:
- `execute_command`: Runs arbitrary bash strings [python/mirage/agents/claude_agent_sdk/server.py:100-101]().
- `read`: Reads file content with optional `offset` and `limit` to handle large files [python/mirage/agents/claude_agent_sdk/server.py:102-105]().
- `write`: Creates or overwrites files [python/mirage/agents/claude_agent_sdk/server.py:106-109]().
- `edit`: Performs string replacement (search and replace) within a file [python/mirage/agents/claude_agent_sdk/server.py:110-114]().
- `ls` and `grep`: Directory listing and pattern searching [python/mirage/agents/claude_agent_sdk/server.py:115-125]().

**Claude SDK to Mirage Tool Mapping**
```mermaid
sequenceDiagram
    participant A as ["Claude Agent"]
    participant S as ["MirageServer (python/mirage/agents/claude_agent_sdk/server.py)"]
    participant O as ["MirageToolOperations (python/mirage/agents/tool_operations.py)"]
    participant W as ["Workspace (python/mirage/workspace/workspace.py)"]

    A->>S: call_tool("read", {"path": "/s3/data.csv"})
    S->>O: read("/s3/data.csv", offset, limit)
    O->>W: ops.read("/s3/data.csv")
    W-->>O: return bytes
    O-->>S: return ToolResult
    S-->>A: return {"content": [{"type": "text", "text": "..."}]}
```
Sources: [python/mirage/agents/claude_agent_sdk/server.py:59-80](), [python/mirage/agents/claude_agent_sdk/server.py:95-127]()

## Haystack Integration

The Haystack integration is maintained by deepset and resides in the `mirage-haystack` package. It allows a Haystack `Agent` to use a `MirageShellTool` to interact with a `MirageWorkspace`.

### Configuration and Security
- **Mounts**: Users define a `MirageWorkspace` containing multiple `MirageMount` objects (e.g., S3, RAM).
- **Allowed Commands**: The `allowed_commands` list restricts which bash utilities the agent can invoke.
- **Read Only**: Individual mounts can be set to `read_only=True` to prevent the agent from modifying underlying resources.

Sources: [docs/python/agents/haystack.mdx:23-50](), [docs/python/agents/haystack.mdx:55-63]()

## Framework-Specific Extras

Mirage uses Python "extras" to manage its broad set of dependencies. This ensures that users only install the libraries required for their specific agent framework.

| Extra | Purpose | Code Reference |
| :--- | :--- | :--- |
| `openai` | OpenAI Agents SDK support | `[python/pyproject.toml:112-113]()` |
| `deepagents` | LangChain deepagents support | `[python/pyproject.toml:114]()` |
| `pydantic-ai` | Pydantic AI integration | `[python/pyproject.toml:115-120]()` |
| `openhands` | OpenHands sandbox support | `[python/pyproject.toml:125-126]()` |
| `camel` | CAMEL-AI ChatAgent support | `[python/pyproject.toml:128-129]()` |
| `agno` | Agno Agent support | `[python/pyproject.toml:130]()` |

### Implementation Mapping: Intent to Entity

The following diagram maps the high-level intent of an agent to the specific Mirage Python entities that handle the execution.

**Mirage Agent Integration Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent Intent)"
        I1["'Query the Databricks Volume for reports'"]
        I2["'Sync files from S3 to Google Drive'"]
    end

    subgraph "Code Entity Space (Python Implementation)"
        MTO["MirageToolOperations (python/mirage/agents/tool_operations.py)"]
        WS["Workspace (python/mirage/workspace/workspace.py)"]
        
        subgraph "Resource Accessors"
            DBX["DatabricksVolumeResource (python/mirage/resource/databricks_volume.py)"]
            S3R["S3Resource (python/mirage/resource/s3/)"]
            GDR["GDriveResource (python/mirage/resource/google/)"]
        end
    end

    I1 --> MTO
    I2 --> MTO
    MTO --> WS
    WS --> DBX
    WS --> S3R
    WS --> GDR
```
Sources: [python/mirage/agents/claude_agent_sdk/server.py:57-58](), [docs/python/resource/databricks_volume.mdx:17-29](), [docs/python/agents/haystack.mdx:33-37]()

## Data Persistence: Redis Integration

For agents requiring persistent state across restarts or distributed environments, Mirage provides a `RedisStore` that can back the workspace VFS [python/mirage/resource/redis/store.py:32-46]().

- **File Storage**: Files are stored as Redis keys with a configurable prefix (default: `mirage:fs:file:`) [python/mirage/resource/redis/store.py:76-77]().
- **Metadata**: Directory structures and file attributes (modified times, permissions) are stored in Redis Sets and Hashes [python/mirage/resource/redis/store.py:79-86]().
- **Efficient Reads**: The `get_file_range` method uses Redis `GETRANGE` to fetch specific byte windows, minimizing network overhead for large files [python/mirage/resource/redis/store.py:92-119]().

Sources: [python/mirage/resource/redis/store.py:32-86](), [python/mirage/resource/redis/store.py:92-120]()

---

# Page: TypeScript Agent Integrations

# TypeScript Agent Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/setup/runtime/sandbox/e2b.mdx](docs/home/setup/runtime/sandbox/e2b.mdx)
- [docs/images/daytona-logo.svg](docs/images/daytona-logo.svg)
- [docs/images/docker-logo.svg](docs/images/docker-logo.svg)
- [docs/images/e2b-logo.svg](docs/images/e2b-logo.svg)
- [docs/python/runtime/sandbox/daytona.mdx](docs/python/runtime/sandbox/daytona.mdx)
- [docs/python/runtime/sandbox/docker.mdx](docs/python/runtime/sandbox/docker.mdx)
- [docs/python/runtime/sandbox/e2b.mdx](docs/python/runtime/sandbox/e2b.mdx)
- [docs/python/runtime/sandbox/sandlock.mdx](docs/python/runtime/sandbox/sandlock.mdx)
- [docs/python/runtime/sandbox/smolvm.mdx](docs/python/runtime/sandbox/smolvm.mdx)
- [docs/typescript/agents/dsh.mdx](docs/typescript/agents/dsh.mdx)
- [docs/typescript/runtime/sandbox/e2b.mdx](docs/typescript/runtime/sandbox/e2b.mdx)
- [examples/typescript/package.json](examples/typescript/package.json)
- [integ/fixtures/runtime/e2b_browser.ts](integ/fixtures/runtime/e2b_browser.ts)
- [integ/package.json](integ/package.json)
- [integ/runtime/e2b.ts](integ/runtime/e2b.ts)
- [python/pyproject.toml](python/pyproject.toml)
- [python/uv.lock](python/uv.lock)
- [typescript/package.json](typescript/package.json)
- [typescript/packages/agents/package.json](typescript/packages/agents/package.json)
- [typescript/packages/browser/package.json](typescript/packages/browser/package.json)
- [typescript/packages/browser/src/index.test.ts](typescript/packages/browser/src/index.test.ts)
- [typescript/packages/browser/src/index.ts](typescript/packages/browser/src/index.ts)
- [typescript/packages/cli/package.json](typescript/packages/cli/package.json)
- [typescript/packages/core/package.json](typescript/packages/core/package.json)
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
- [typescript/packages/node/src/index.ts](typescript/packages/node/src/index.ts)
- [typescript/packages/opencode/package.json](typescript/packages/opencode/package.json)
- [typescript/packages/server/package.json](typescript/packages/server/package.json)
- [typescript/pnpm-lock.yaml](typescript/pnpm-lock.yaml)

</details>



The `@struktoai/mirage-agents` package provides high-level adapters that bridge the Mirage Virtual Filesystem (VFS) with popular TypeScript AI agent frameworks. These integrations allow agents to interact with any mounted resource (S3, GitHub, Slack, etc.) using standard tool-calling patterns. The package is designed for both Node.js and Browser environments, enabling consistent agent behavior across different runtimes.

## Core Integration Architecture

The TypeScript integrations follow a "Tool Set" pattern. Instead of the agent knowing about the underlying resources, it is provided with a set of tools (e.g., `ls`, `cat`, `write`, `grep`) that operate on the `Workspace` instance.

### Data Flow: Agent to VFS

The following diagram illustrates how a natural language request is transformed into a filesystem operation through the agent adapters.

**Diagram: Agent Integration Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt: 'List files in s3'"]
        Agent["AI Agent (Vercel AI / LangChain / Mastra)"]
    end

    subgraph "Code Entity Space (@struktoai/mirage-agents)"
        Tools["MirageToolOperations"]
        Prompt["getSystemPrompt()"]
    end

    subgraph "Mirage Core (@struktoai/mirage-core)"
        WS["Workspace Instance"]
        Runner["WorkspaceRunner.run()"]
        Shell["Shell Parser (Tree-Sitter)"]
    end

    User --> Agent
    Prompt -.->|"Contextual Instructions"| Agent
    Agent -->|"Invoke Tool"| Tools
    Tools -->|"Execute Bash"| WS
    WS -->|"run()"| Runner
    Runner --> Shell
    Shell -->|"Dispatch Ops"| WS
```
Sources: [typescript/packages/agents/package.json:85-89](), [typescript/packages/core/package.json:86-97]()

---

## Vercel AI SDK Integration

The Vercel AI SDK integration is provided via the `mirageTools()` function. This function transforms a Mirage `Workspace` into a collection of tools compatible with the `ai` package's `tools` parameter.

### Implementation Details
The integration wraps `MirageToolOperations` and exposes the standard Unix-like command set as individual tool definitions. When the LLM decides to call a tool like `ls`, the adapter invokes the `execute` method which routes through the workspace's shell.

| Tool Name | Purpose | Implementation |
| :--- | :--- | :--- |
| `ls` | List directory contents | `MirageToolOperations.ls(path)` |
| `read` | Read file content | `MirageToolOperations.read(path, offset, limit)` |
| `write` | Create/Overwrite files | `MirageToolOperations.write(path, content)` |
| `edit` | String replacement | `MirageToolOperations.edit(path, old, new)` |
| `grep` | Search text in files | `MirageToolOperations.grep(pattern, path)` |

Sources: [typescript/packages/agents/package.json:97-97](), [typescript/packages/agents/package.json:116-118]()

---

## Claude Agent SDK & Pi Integration

Mirage provides a native `MirageServer` implementation for the Anthropic Claude Agent SDK. This creates an in-process MCP (Model Context Protocol) server that agents can use to manipulate the filesystem. The `@earendil-works/pi-coding-agent` also integrates with this MCP server.

### MCP Tool Mapping
The `MirageServer` uses `createSdkMcpServer` to register tools with specific Zod schemas for argument validation. This is the primary integration for "Pi" and other Anthropic-based coding agents.

**Diagram: MCP Server Mapping**
```mermaid
classDiagram
    class MirageServer {
        +workspace: Workspace
        +options: MirageToolOperationsOptions
    }
    class MirageToolOperations {
        +execute(command: string)
        +read(path: string, offset?: number, limit?: number)
        +write(path: string, content: string)
        +edit(path: string, old: string, new: string)
        +grep(pattern: string, path: string)
    }
    class createSdkMcpServer {
        <<external>>
    }

    MirageServer --> MirageToolOperations : "instantiates"
    MirageServer ..> createSdkMcpServer : "calls with tools"
```
Sources: [typescript/packages/agents/package.json:92-93](), [typescript/packages/agents/package.json:101-106](), [typescript/packages/agents/package.json:124-126]()

---

## LangChain & OpenCode Integration

For LangChain and OpenCode users, the package provides adapters that implement the standard tool interface. The LangChain adapter utilizes the `OpsRegistry` from `@struktoai/mirage-core` to ensure that paths passed by the LLM are correctly resolved into `PathSpec` objects. The `@opencode-ai/plugin` is also supported.

### Stale-Write Protection
A key feature in the `MirageToolOperations` used by these adapters is `stale_write_protection`. When enabled, the agent cannot overwrite a file if it has been modified since the agent last read it, preventing race conditions in multi-agent environments.

Sources: [typescript/packages/agents/package.json:95-96](), [typescript/packages/agents/package.json:110-112](), [typescript/packages/agents/package.json:131-132]()

---

## OpenAI System Prompt Builder

To ensure the LLM understands how to use the filesystem effectively, the package includes prompt utilities. These generate specialized system instructions that explain:
1. **The VFS Structure**: How different resources are mounted (e.g., `/s3`, `/github`).
2. **PathSpec Syntax**: The requirement for absolute paths and how to handle special characters.
3. **Tool Semantics**: Specific instructions on when to use `ls` vs `grep` or how to handle large files using `offset` and `limit`.

### Prompt Components
- **Mount Registry Context**: Dynamically includes the current list of mounted resources.
- **Resource Prompts**: Specific instructions for resources like `DISK_PROMPT`, `S3_BROWSER_PROMPT`, or `REDIS_PROMPT`.

Sources: [typescript/packages/node/src/index.ts:23-23](), [typescript/packages/node/src/index.ts:51-51]()

---

## Browser and Node.js Compatibility

The agent adapters are isomorphic, relying on the appropriate environment package:

- **Node.js**: Relies on `@struktoai/mirage-node`. It supports full resource sets including local `DiskResource`, `RedisResource`, and cloud storage via `S3Resource`.
- **Browser**: Relies on `@struktoai/mirage-browser`. It uses a browser-safe subset, primarily `OPFSResource` (Origin Private File System) and S3-compatible stores using `fetch`.

| Feature | Node.js Support | Browser Support |
| :--- | :--- | :--- |
| `DiskResource` | Yes | No |
| `OPFSResource` | No | Yes |
| `S3Resource` | Yes | Yes |
| `DatabricksVolumeResource` | Yes | No |
| FUSE Mount | Yes | No |

Sources: [typescript/packages/node/src/index.ts:15-16](), [typescript/packages/node/src/index.ts:19-22](), [typescript/packages/node/src/index.ts:48-51](), [typescript/packages/node/src/index.ts:83-83](), [typescript/packages/node/src/index.ts:92-94](), [typescript/packages/node/src/index.ts:95-96](), [typescript/packages/browser/package.json:37-37](), [typescript/packages/browser/src/index.ts:23-27]()

---

# Page: MCP & Coding Agent Plugins (Codex, Claude Code, DSH)

# MCP & Coding Agent Plugins (Codex, Claude Code, DSH)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/setup/cli/hf.mdx](docs/home/setup/cli/hf.mdx)
- [docs/python/cli/hf.mdx](docs/python/cli/hf.mdx)
- [docs/typescript/agents/dsh.mdx](docs/typescript/agents/dsh.mdx)
- [docs/typescript/cli/hf.mdx](docs/typescript/cli/hf.mdx)
- [docs/typescript/setup/hf_datasets.mdx](docs/typescript/setup/hf_datasets.mdx)
- [docs/typescript/setup/hf_models.mdx](docs/typescript/setup/hf_models.mdx)
- [docs/typescript/setup/hf_spaces.mdx](docs/typescript/setup/hf_spaces.mdx)
- [examples/typescript/dsh/dsh.ts](examples/typescript/dsh/dsh.ts)
- [examples/typescript/package.json](examples/typescript/package.json)
- [integ/fixtures/hf-cards/data-a/README.md](integ/fixtures/hf-cards/data-a/README.md)
- [integ/fixtures/hf-cards/data-a/rows.csv](integ/fixtures/hf-cards/data-a/rows.csv)
- [integ/fixtures/hf-cards/data-b/README.md](integ/fixtures/hf-cards/data-b/README.md)
- [integ/fixtures/hf-cards/data-b/rows.csv](integ/fixtures/hf-cards/data-b/rows.csv)
- [integ/fixtures/hf-cards/model-a/README.md](integ/fixtures/hf-cards/model-a/README.md)
- [integ/fixtures/hf-cards/model-a/config.json](integ/fixtures/hf-cards/model-a/config.json)
- [integ/fixtures/hf-hub/v1.json](integ/fixtures/hf-hub/v1.json)
- [integ/fixtures/hf-mcp/README.md](integ/fixtures/hf-mcp/README.md)
- [integ/fixtures/hf-mcp/tools.json](integ/fixtures/hf-mcp/tools.json)
- [integ/package.json](integ/package.json)
- [integ/prisma/hf_hub.prisma](integ/prisma/hf_hub.prisma)
- [integ/resources/hf_hub/repo.json](integ/resources/hf_hub/repo.json)
- [integ/server/hf_hub/capture.ts](integ/server/hf_hub/capture.ts)
- [integ/server/hf_hub/card.ts](integ/server/hf_hub/card.ts)
- [integ/server/hf_hub/fake.ts](integ/server/hf_hub/fake.ts)
- [integ/server/hf_hub/mcp.ts](integ/server/hf_hub/mcp.ts)
- [integ/server/hf_hub/render.ts](integ/server/hf_hub/render.ts)
- [integ/server/hf_hub/routes.ts](integ/server/hf_hub/routes.ts)
- [integ/server/hf_hub/selftest.ts](integ/server/hf_hub/selftest.ts)
- [integ/server/hf_hub/store.ts](integ/server/hf_hub/store.ts)
- [integ/server/hf_hub/wire.ts](integ/server/hf_hub/wire.ts)
- [integ/session/commands/script.json](integ/session/commands/script.json)
- [python/pyproject.toml](python/pyproject.toml)
- [python/tests/policy/test_profile.py](python/tests/policy/test_profile.py)
- [python/uv.lock](python/uv.lock)
- [typescript/package.json](typescript/package.json)
- [typescript/packages/agents/package.json](typescript/packages/agents/package.json)
- [typescript/packages/browser/package.json](typescript/packages/browser/package.json)
- [typescript/packages/cli/package.json](typescript/packages/cli/package.json)
- [typescript/packages/core/package.json](typescript/packages/core/package.json)
- [typescript/packages/dsh/cordis.patch.yml](typescript/packages/dsh/cordis.patch.yml)
- [typescript/packages/dsh/package.json](typescript/packages/dsh/package.json)
- [typescript/packages/dsh/src/approval.test.ts](typescript/packages/dsh/src/approval.test.ts)
- [typescript/packages/dsh/src/approval.ts](typescript/packages/dsh/src/approval.ts)
- [typescript/packages/dsh/src/errors.test.ts](typescript/packages/dsh/src/errors.test.ts)
- [typescript/packages/dsh/src/errors.ts](typescript/packages/dsh/src/errors.ts)
- [typescript/packages/dsh/src/fs.test.ts](typescript/packages/dsh/src/fs.test.ts)
- [typescript/packages/dsh/src/fs.ts](typescript/packages/dsh/src/fs.ts)
- [typescript/packages/dsh/src/index.ts](typescript/packages/dsh/src/index.ts)
- [typescript/packages/dsh/src/integration.test.ts](typescript/packages/dsh/src/integration.test.ts)
- [typescript/packages/dsh/src/service.test.ts](typescript/packages/dsh/src/service.test.ts)
- [typescript/packages/dsh/src/service.ts](typescript/packages/dsh/src/service.ts)
- [typescript/packages/dsh/src/shell.test.ts](typescript/packages/dsh/src/shell.test.ts)
- [typescript/packages/dsh/src/shell.ts](typescript/packages/dsh/src/shell.ts)
- [typescript/packages/dsh/src/spill-store.test.ts](typescript/packages/dsh/src/spill-store.test.ts)
- [typescript/packages/dsh/src/spill-store.ts](typescript/packages/dsh/src/spill-store.ts)
- [typescript/packages/dsh/src/spill.test.ts](typescript/packages/dsh/src/spill.test.ts)
- [typescript/packages/dsh/src/spill.ts](typescript/packages/dsh/src/spill.ts)
- [typescript/packages/dsh/tsup.config.ts](typescript/packages/dsh/tsup.config.ts)
- [typescript/packages/node/package.json](typescript/packages/node/package.json)
- [typescript/packages/opencode/package.json](typescript/packages/opencode/package.json)
- [typescript/packages/server/package.json](typescript/packages/server/package.json)
- [typescript/pnpm-lock.yaml](typescript/pnpm-lock.yaml)

</details>



This page details the implementation of Model Context Protocol (MCP) servers and specialized coding-agent plugin integrations. Mirage acts as a high-fidelity bridge between coding agents and heterogeneous data sources by providing a unified VFS that these agents can consume via standard protocols or native shims.

## Model Context Protocol (MCP) Support

Mirage provides an MCP server implementation that allows any MCP-compatible agent (such as Claude Desktop or Grok Build) to interact with a Mirage Workspace. The `mcp` dependency is listed in `python/pyproject.toml` [python/pyproject.toml:53]().

### Implementation Patterns
The MCP bridge translates MCP `resources/read`, `tools/call`, and `prompts/get` requests into Mirage Workspace operations.
*   **Resources**: Exposed via the VFS; file paths in the workspace map to MCP resource URIs.
*   **Tools**: The `mirage-shell` tool allows agents to execute arbitrary bash commands within the sandboxed workspace.
*   **Stale-Write Protection**: Implemented via the `ConsistencyPolicy` in the `Ops` layer to prevent agents from overwriting files that have drifted since the last read [typescript/packages/core/src/types.ts:78-79]().

### Configuration (.mcp.json)
MCP servers are typically configured via a `.mcp.json` file which defines the command to launch the Mirage MCP bridge (usually `mirage daemon mcp`) and the environment variables for resource authentication.

Sources: [python/pyproject.toml:53]()

---

## Coding Agent Plugin Integrations

### 1. OpenAI Codex / GPTs
Integrates Mirage as a remote backend for coding assistants.
*   **Marketplace Install**: The plugin can be provisioned via a `plugin.json` manifest.
*   **workspace.yaml**: Configures the initial mount points (e.g., S3, GitHub) that the agent should see upon session initialization.

### 2. Hugging Face Hub MCP Server
The Hugging Face Hub integration includes an MCP server that replays a captured tool document rather than authoring one. This ensures that the agent under measurement interacts with the same tool surface as the live server. The tool document is captured from `https://huggingface.co/mcp` [integ/server/hf_hub/mcp.ts:78-78]().

The MCP server dispatches tool calls through the same REST routes used by the Mirage mount, ensuring consistency between the MCP client and the Mirage VFS [integ/server/hf_hub/mcp.ts:114-119]().

**Hugging Face Hub MCP Server Architecture**
```mermaid
graph TD
    A[HuggingFace Hub MCP Client] --> B{Mirage MCP Server};
    B --> C[loadToolDoc()];
    C --> D[TOOLS_FIXTURE];
    B --> E[startHfMcpServer()];
    E --> F[StreamableHTTPServerTransport];
    F --> G[McpServer];
    G --> H[callRoute(Dispatch, method, path, query)];
    H --> I[hfHubRoutes()];
    I --> J[Router];
    J --> K[hfHubFake()];
    K --> L[Database];

    style D fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [integ/server/hf_hub/mcp.ts:145](), [integ/server/hf_hub/mcp.ts:114-119](), [integ/server/hf_hub/mcp.ts:78-78](), [integ/server/hf_hub/mcp.ts:111](), [integ/server/hf_hub/mcp.ts:120-121](), [integ/server/hf_hub/mcp.ts:145-158](), [integ/server/hf_hub/mcp.ts:120-121](), [integ/server/hf_hub/mcp.ts:145-158]()

### 3. Claude Code (FUSE-based)
Claude Code interacts with the local OS filesystem. Mirage supports this via native FUSE mounting [python/mirage/fuse/mount.py:121-151]().

**Data Flow: Claude Code → MirageFS**
1.  Mirage mounts a workspace to a local directory (e.g., `/tmp/mirage`).
2.  Claude Code performs standard POSIX calls (e.g., `readdir`, `read`, `write`) on that directory.
3.  The kernel routes these to the `MirageFS` adapter [python/mirage/fuse/fs.py:30-42]().
4.  `MirageFS` delegates to `MountCore` which uses the `Ops` facade to dispatch to specific resources [python/mirage/fuse/fs.py:50-51]().

**FUSE System Integration Diagram**
```mermaid
graph TD
    subgraph "OS_Kernel_Space"
        K["VFS_Kernel_Interface"]
    end
    subgraph "Mirage_Process"
        MFS["MirageFS_Class"]
        MC["MountCore_Class"]
        OPS["Ops_Facade"]
        RES["Resource_Accessors"]
    end

    K -- "FUSE_Request" --> MFS
    MFS -- "classify_error" --> K
    MFS -- "delegate" --> MC
    MC -- "dispatch" --> OPS
    OPS -- "execute" --> RES
```
Sources: [python/mirage/fuse/fs.py:30-77](), [python/mirage/fuse/mount.py:121-151](), [python/mirage/ops/ops.py:29-46]()

---

## DeepSeek Harness (DSH) Integration

The `@struktoai/mirage-dsh` package provides a [Cordis](https://github.com/coordjs/cordis) plugin to register Mirage as the primary filesystem and shell for the DeepSeek Harness [docs/typescript/agents/dsh.mdx:7-13](). This package is listed as a dependency in `typescript/pnpm-lock.yaml` [typescript/pnpm-lock.yaml:118-123]() and `typescript/package.json` [typescript/package.json:54-67]().

### Key Components
*   **MirageService**: Owns the lifecycle of the `Workspace` instance [typescript/packages/dsh/src/service.ts:113-121](). It can accept either a pre-built `Workspace` or a `mounts` configuration to construct one [docs/typescript/agents/dsh.mdx:37-38]().
*   **MirageFileSystem (`ctx.fs`)**: Implements the DSH filesystem interface over the Mirage VFS [docs/typescript/agents/dsh.mdx:23-24]().
*   **MirageShellExecutor (`ctx.shell`)**: Implements the DSH shell executor interface, allowing bash commands to run inside the workspace [typescript/packages/dsh/src/shell.ts:80-127]().
*   **MirageSpillStore**: Handles oversized tool results by spilling them to a workspace path (defaulting to `/tmp/dsh-spill`) [docs/typescript/agents/dsh.mdx:43-46]().

### Session Binding and Persistence
DSH commands are stateless by default. However, Mirage can bind a `MirageShellExecutor` to a specific `sessionId` [typescript/packages/dsh/src/shell.ts:114-115](). This ensures that environment variables, current working directories (`cwd`), and shell functions persist across multiple tool calls from the agent [docs/typescript/agents/dsh.mdx:48-54]().

### Spill Handling
For background or long-running commands that produce large volumes of output, `MirageShellExecutor` uses a `SpillSink`. If output exceeds the `stdoutMaxBytes` budget, it "spills" the remaining data into a file within the workspace (e.g., `/tmp/spills/...`) so the agent can read it later via the VFS instead of crashing the process [typescript/packages/dsh/src/shell.ts:129-132]().

**DSH Command Execution Flow**
```mermaid
sequenceDiagram
    participant DSH as "DSH_Agent"
    participant SHELL as "MirageShellExecutor"
    participant WS as "Workspace"
    participant SESS as "Session_State"
    participant OPS as "Ops_Dispatcher"

    DSH->>SHELL: resolve(command, dshEnv)
    SHELL->>SESS: applyManagedEnv(dshEnv)
    DSH->>SHELL: run(spec)
    SHELL->>WS: execute(command, ExecuteOptions)
    WS->>OPS: dispatch_ops()
    OPS-->>WS: OpResult
    WS-->>SHELL: ExecuteResult
    SHELL->>DSH: ShellRunResult
```
Sources: [typescript/packages/dsh/src/shell.ts:134-152](), [typescript/packages/dsh/src/service.ts:113-121](), [docs/typescript/agents/dsh.mdx:39-54]()

### Sandbox Policies
Mirage honors DSH `sandboxPolicy` settings (e.g., `read-only`). When a `read-only` policy is active:
1.  The executor forks a sub-session where all mount grants are narrowed to `READ` [docs/typescript/agents/dsh.mdx:109-115]().
2.  The `Ops` layer refuses any write/create/delete requests with `EACCES` or `Permission denied` signatures [typescript/packages/dsh/src/shell.ts:71-77]().

### DSH Profile Integration
The `@struktoai/mirage-dsh` package can be installed as a DSH bundle, which includes a `cordis.patch.yml` manifest. This patch layer swaps DSH's default filesystem, bash, and spill providers for the Mirage ones, and disables host-subprocess surfaces not contained within the workspace (e.g., PowerShell, ripgrep) [docs/typescript/agents/dsh.mdx:90-97](). This allows stock DSH, including its web app, to run on mounted data.

Sources: [docs/typescript/agents/dsh.mdx:7-13](), [typescript/pnpm-lock.yaml:118-123](), [typescript/package.json:54-67](), [typescript/packages/dsh/src/service.ts:113-121](), [docs/typescript/agents/dsh.mdx:37-38](), [docs/typescript/agents/dsh.mdx:23-24](), [typescript/packages/dsh/src/shell.ts:80-127](), [docs/typescript/agents/dsh.mdx:43-46](), [typescript/packages/dsh/src/shell.ts:114-115](), [docs/typescript/agents/dsh.mdx:48-54](), [typescript/packages/dsh/src/shell.ts:129-132](), [typescript/packages/dsh/src/shell.ts:134-152](), [typescript/packages/dsh/src/service.ts:113-121](), [docs/typescript/agents/dsh.mdx:39-54](), [docs/typescript/agents/dsh.mdx:109-115](), [typescript/packages/dsh/src/shell.ts:71-77](), [docs/typescript/agents/dsh.mdx:90-97]()

---

## Technical Reference

### Core Classes and Functions

| Entity | Role | Source |
| :--- | :--- | :--- |
| `MirageFS` | Adapter for libfuse/mfusepy. Translates POSIX to VFS ops. | [python/mirage/fuse/fs.py:30]() |
| `MirageService` | Cordis service managing workspace lifecycle in DSH. | [typescript/packages/dsh/src/service.ts:113]() |
| `MirageShellExecutor` | DSH-compliant shell implementation. | [typescript/packages/dsh/src/shell.ts:80]() |
| `mount_background` | Utility to launch FUSE thread and await liveness. | [python/mirage/fuse/mount.py:121]() |
| `classify_error` | Maps Mirage/Python exceptions to `errno` codes for FUSE. | [python/mirage/fuse/fs.py:70-76]() |
| `loadToolDoc` | Loads the captured MCP tool document for Hugging Face Hub. | [integ/server/hf_hub/mcp.ts:111]() |
| `hfHubRoutes` | Defines the REST routes for the Hugging Face Hub fake server. | [integ/server/hf_hub/routes.ts:120]() |

### Plugin Metadata
*   **plugin.json**: Defines MCP tool schemas and API endpoints.
*   **cordis.patch.yml**: Used in DSH to declaratively override default filesystem providers with Mirage [docs/typescript/agents/dsh.mdx:90-103]().

Sources: [python/mirage/fuse/fs.py:15-110](), [typescript/packages/dsh/src/shell.ts:15-127](), [typescript/packages/dsh/src/service.ts:15-115](), [docs/typescript/agents/dsh.mdx:1-121](), [integ/server/hf_hub/mcp.ts:111](), [integ/server/hf_hub/routes.ts:120]()

---

# Page: Python SDK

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

# Page: Python Package Structure & Configuration

# Python Package Structure & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integ/crossmount/version/basic.json](integ/crossmount/version/basic.json)
- [integ/runtime/cli.sh](integ/runtime/cli.sh)
- [integ/runtime/local.json](integ/runtime/local.json)
- [integ/runtime/monty.json](integ/runtime/monty.json)
- [integ/runtime/policy.json](integ/runtime/policy.json)
- [integ/runtime/pyodide.json](integ/runtime/pyodide.json)
- [integ/runtime/quickjs.json](integ/runtime/quickjs.json)
- [integ/runtime/run.py](integ/runtime/run.py)
- [integ/runtime/run.ts](integ/runtime/run.ts)
- [integ/runtime/wasi.json](integ/runtime/wasi.json)
- [integ/unix/version/basic.json](integ/unix/version/basic.json)
- [python/mirage/__init__.py](python/mirage/__init__.py)
- [python/mirage/cache/manager.py](python/mirage/cache/manager.py)
- [python/mirage/commands/config.py](python/mirage/commands/config.py)
- [python/mirage/config.py](python/mirage/config.py)
- [python/mirage/io/types.py](python/mirage/io/types.py)
- [python/mirage/types.py](python/mirage/types.py)
- [python/mirage/workspace/executor/command/run.py](python/mirage/workspace/executor/command/run.py)
- [python/mirage/workspace/mount/mount.py](python/mirage/workspace/mount/mount.py)
- [python/mirage/workspace/workspace/mounts.py](python/mirage/workspace/workspace/mounts.py)
- [python/tests/commands/test_config.py](python/tests/commands/test_config.py)
- [python/tests/config/test_loader.py](python/tests/config/test_loader.py)
- [python/tests/workspace/executor/command/test_run.py](python/tests/workspace/executor/command/test_run.py)
- [python/tests/workspace/mount/test_mount.py](python/tests/workspace/mount/test_mount.py)
- [python/tests/workspace/workspace/test_lifecycle.py](python/tests/workspace/workspace/test_lifecycle.py)
- [typescript/packages/core/src/cache/manager.ts](typescript/packages/core/src/cache/manager.ts)
- [typescript/packages/core/src/commands/config.ts](typescript/packages/core/src/commands/config.ts)
- [typescript/packages/core/src/index.ts](typescript/packages/core/src/index.ts)
- [typescript/packages/core/src/io/types.ts](typescript/packages/core/src/io/types.ts)
- [typescript/packages/core/src/runtime/python/pyodide/execution.test.ts](typescript/packages/core/src/runtime/python/pyodide/execution.test.ts)
- [typescript/packages/core/src/runtime/python/pyodide/py/execution.py](typescript/packages/core/src/runtime/python/pyodide/py/execution.py)
- [typescript/packages/core/src/types.ts](typescript/packages/core/src/types.ts)
- [typescript/packages/core/src/workspace/executor/command/run.test.ts](typescript/packages/core/src/workspace/executor/command/run.test.ts)
- [typescript/packages/core/src/workspace/executor/command/run.ts](typescript/packages/core/src/workspace/executor/command/run.ts)
- [typescript/packages/core/src/workspace/mount/mount.test.ts](typescript/packages/core/src/workspace/mount/mount.test.ts)
- [typescript/packages/core/src/workspace/mount/mount.ts](typescript/packages/core/src/workspace/mount/mount.ts)
- [typescript/packages/core/src/workspace/workspace.test.ts](typescript/packages/core/src/workspace/workspace.test.ts)
- [typescript/packages/core/src/workspace/workspace/lifecycle.test.ts](typescript/packages/core/src/workspace/workspace/lifecycle.test.ts)
- [typescript/packages/core/src/workspace/workspace/mounts.ts](typescript/packages/core/src/workspace/workspace/mounts.ts)
- [typescript/packages/core/src/workspace/workspace/types.ts](typescript/packages/core/src/workspace/workspace/types.ts)
- [typescript/packages/node/src/config.test.ts](typescript/packages/node/src/config.test.ts)
- [typescript/packages/node/src/config.ts](typescript/packages/node/src/config.ts)
- [typescript/packages/node/src/workspace/pyodide_streams.test.ts](typescript/packages/node/src/workspace/pyodide_streams.test.ts)

</details>



This page details the internal organization of the `mirage-ai` Python package, its dependency management via `pyproject.toml` extras, the public API surface, and the core type system that facilitates the Virtual Filesystem (VFS) abstraction.

---

## Package Layout

The Python implementation resides in the `python/` directory of the monorepo. Core logic lives inside the `mirage/` subdirectory, organized to cleanly separate the kernel (Workspace), the command execution engine (Shell), and the resource backends.

### Directory Structure Summary

| Path                      | Purpose                                                                                                   |
|---------------------------|-----------------------------------------------------------------------------------------------------------|
| `python/mirage/`          | Core Python package source code.                                                                           |
| `python/mirage/workspace/`| The "Kernel" layer: manages the `Workspace` [python/mirage/workspace/workspace/workspace.py:84-90](), mount registry, and session lifecycle. |
| `python/mirage/shell/`    | The execution layer: Bash parsing, job table, and interactive console features.                           |
| `python/mirage/resource/` | Resource implementations and the `BaseResource` interface.                                               |
| `python/mirage/ops/`      | The dispatch layer for VFS operations.                                                                   |
| `python/mirage/cli/`      | Typer-based CLI commands for managing Mirage workspaces and sessions.                                   |
| `python/mirage/cache/`    | Cache system for metadata and file contents, supporting RAM and Redis backends.                          |

This layout supports the layered architecture of Mirage—from abstraction of mounted resources in the kernel workspace, down to command executions and resource-specific behavior.

**Sources:**  
- `python/mirage/workspace/workspace/workspace.py:84-115`  
- `python/pyproject.toml:63-70`

---

## Dependency Configuration (`pyproject.toml`)

Mirage uses modular dependencies via `optional-dependencies` to keep the base install lightweight while allowing users to select needed backend or agent framework support.

### Key Extras Overview

| Extra      | Purpose                                  | Important Dependencies                  |
|------------|------------------------------------------|---------------------------------------|
| `openai`   | OpenAI Agents SDK integration            | `openai`, `openai-agents`             |
| `camel`    | CAMEL-AI agent framework support         | `camel-ai`, `markitdown`               |
| `redis`    | Distributed metadata and file caching    | `redis[hiredis]`                      |
| `fuse`     | Enables mounting Workspace locally (FUSE) | `mfusepy`                            |
| `postgres` | PostgreSQL accessor                      | `asyncpg`                            |
| `all`      | Aggregates all resource and framework extras | See combined list                    |

The `camel` extra conflicts explicitly with `openai`, `openhands`, and `pydantic-ai` to avoid dependency collisions.

**Sources:**  
- `python/pyproject.toml:79-252`  
- `python/uv.lock:1-33`

---

## Public API (`mirage.__init__`)

The `mirage` package root's `__init__.py` file presents the main public API, exposing key classes, types, commands, and utilities to consumers.

### Primary Exported Components

- **Workspace Constructs**:  
  `Workspace`, `WorkspaceRunner`, `ExecutionNode` [python/mirage/workspace/workspace/workspace.py:84-115]()

- **Resource Types**:  
  `RAMResource`, `DiskResource`, and `GenericResource`

- **Core Types & Enums**:  
  `PathSpec`, `FileStat`, `MountMode`, `ConsistencyPolicy`, `ResourceName` [python/mirage/types.py]()

- **Command & CLI Infrastructure**:  
  `command` decorator, `CLISpec`, `CLIInvocation`, and CLI registration

- **Policy & Security**:  
  `Policy`, `Action`, `Deny`, `SessionContext`, `Scope`

- **Runtime & Execution**:  
  `Runtime`, `RuntimeConfig`, `build_runtime`, and exceptions like `UnsupportedExecutionError`

- **Other Supporting Utilities**:  
  Resource registration methods, secret sources, stream wrappers, ID generators (`uuid7`, `new_session_id`)

### Natural Language to Code Entity Mapping

This diagram maps conceptual metaphors from Mirage documentation to their respective Python code entities. It helps bridge understanding from system design to implementation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'The Kernel' (Workspace management)"]
        B["'The Sandbox' (Runtime & Execution)"]
        C["'The VFS Dispatcher' (Command and Ops routing)"]
        D["'The Resource Store' (Resources & Accessors)"]
    end

    subgraph "Code Entity Space (python/mirage/)"
        A1["class Workspace"]
        B1["class WorkspaceRunner"]
        C1["class Dispatcher"]
        D1["class BaseResource"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1

    style A1 stroke-width:2px
    style B1 stroke-width:2px
    style C1 stroke-width:2px
    style D1 stroke-width:2px
```

**Sources:**  
- `python/mirage/__init__.py:15-176`  
- `python/mirage/workspace/workspace/workspace.py:84-115`  
- `python/mirage/resource/base.py` (BaseResource)  
- `python/mirage/workspace/dispatcher.py`

---

## Core Type System (`types.py`)

The `mirage/types.py` file defines foundational types essential for describing filesystem abstractions and mount behaviors.

### Key Data Structures & Enums

| Type / Enum          | Description                                                                                   |
|---------------------|-----------------------------------------------------------------------------------------------|
| `PathSpec`          | The principal addressing unit in Mirage’s VFS. Contains virtual path, directory, resource path, and pattern info. Allows path resolution across mounts. |
| `FileStat`          | POSIX-independent representation of file metadata: name, size, type (file/dir/link), and optional fingerprints or revisions for caches. |
| `MountMode`         | Enum describing access level to mounted resource: `READ`, `WRITE`, or `EXEC`.                |
| `ConsistencyPolicy` | Enum for caching consistency guarantees. E.g., `LAZY` vs `ALWAYS` cache invalidation policies. |

These types are necessary for uniformity of commands and resource implementations across heterogeneous backends.

**Sources:**  
- `python/mirage/types.py:1-70`  
- `python/mirage/__init__.py:21,26,73-74`  

---

## Configuration Management (`config.py`)

The Python package's configuration mechanism enables declarative setup of Mirage workspaces, mounts, caching, runtime selection, secrets resolution, and CLI behavior.

### Configuration Flow Diagram

The diagram below illustrates how environment variables and YAML/dict configs are processed into structured workspace configurations.

```mermaid
graph LR
    ENV["Environment Variables (.env, shell env)"] --> INTERP["_interpolate_env(value, env)"]
    INTERP --> WCONFIG["WorkspaceConfig (Pydantic model)"]
    WCONFIG --> BUILD["to_workspace_kwargs() (converts to runtime args)"]
    
    subgraph "Workspace Initialization"
        BUILD --> RES["Mounts (Resource, Mode, Consistency, CLI)"]
        BUILD --> WS["Instantiate Workspace using resolved mounts and config"]
    end
```

### Key Highlights

- **Environment Interpolation**:  
  The `_interpolate_env` function recursively replaces `${VAR}` placeholders with provided environment values, throwing errors for missing variables [python/mirage/config.py:82-127]().

- **Configuration Blocks**:  
  Models for cache blocks (`RamCacheBlock`, `RedisCacheBlock`), index cache, console stores, and workspace state backends (RAM, Disk, Redis, S3) are defined using pydantic-style classes [python/mirage/config.py:130-220]().

- **WorkspaceConfig Model**:  
  Aggregates mounts (`Mount`), cache, index, session and command profiles, policy specifications, CLI definitions, and secrets [python/mirage/config.py:300-450]().

- **Conversion to Workspace**:  
  The `to_workspace_kwargs` method translates the configuration into concrete Python `Workspace` constructor args, including mount instantiation with mode and consistency policies applied [python/mirage/config.py:400-460]().

- **Validation**:  
  The loader strictly forbids unknown or misspelled keys (e.g., detects `consistancy` or `limitt`), enforcing configuration correctness before runtime instantiation [integ/fixtures/config/rejected.json](), [python/tests/config/test_loader.py]().

**Sources:**  
- `python/mirage/config.py:80-220`  
- `python/mirage/config.py:300-460`  
- `python/tests/config/test_loader.py`  
- `integ/fixtures/config/rejected.json`

---

## Summary of the Python Package Structure & Configuration

| Aspect                   | Description                                                                                   |
|--------------------------|-----------------------------------------------------------------------------------------------|
| Source code location      | `python/mirage/` contains core implementation subdivided by kernel, shell, resource, etc.     |
| Dependency management     | Optional extras in `pyproject.toml` allow platform-specific and optional resource/agent support.|
| Public API               | Exposed via `mirage/__init__.py`, encapsulating workspace, commands, resources, and types.    |
| Core types               | `PathSpec`, `FileStat`, `MountMode`, and `ConsistencyPolicy` provide abstraction primitives.  |
| Configuration system     | Pydantic-like models in `config.py` support YAML config loading with validation and env var interpolation. |

This structure promotes modularity, extensibility, and clear boundaries between layers responsible for workspace management, command dispatch, resource abstractions, and runtime integration.

---

## Additional Diagrams Bridging Natural Language to Code Entities

### Mirage System Concepts to Python Package Modules

```mermaid
graph TD
    subgraph "High-Level Concepts"
        K["Kernel - Workspace Manager"]
        S["Shell - Command Execution"]
        R["Resources - Backends & Accessors"]
        C["Configuration & Policy"]
    end

    subgraph "Python Package Modules (mirage/)"
        WK["mirage.workspace"]
        SH["mirage.shell"]
        RS["mirage.resource"]
        CF["mirage.config, mirage.policy"]
    end

    K --> WK
    S --> SH
    R --> RS
    C --> CF

    WK -->|Manages mount table, sessions| "Workspace, MountEntry"
    SH -->|Parses bash, runs jobs| "ShellExecutor, JobTable"
    RS -->|Extends resources, defines ops| "BaseResource, Accessors"
    CF -->|Loads config, policy rules| "WorkspaceConfig, SessionProfile"
```

### Public API Symbols Mapped to Module Files

```mermaid
graph LR
    MIR["mirage package root (`__init__.py`)"]

    MIR --> WS["Workspace (workspace/workspace.py)"]
    MIR --> WR["WorkspaceRunner (workspace/workspace.py)"]
    MIR --> RR["RAMResource, DiskResource (resource/ram.py, resource/disk.py)"]
    MIR --> CL["CLISpec, CLIInvocation, command decorator (commands/cli, commands/registry)"]
    MIR --> TY["PathSpec, FileStat, MountMode, ConsistencyPolicy (types.py)"]
    MIR --> CF["WorkspaceConfig (config.py)"]

    style MIR stroke-width:2px
```

---

# End of "5.1 Python Package Structure & Configuration"

**Sources (all sections):**  
- `python/mirage/__init__.py`  
- `python/mirage/config.py`  
- `python/mirage/types.py`  
- `python/mirage/workspace/workspace/workspace.py:84-115`  
- `python/mirage/workspace/mount/mount.py:1-163`  
- `python/pyproject.toml:63-252`  
- `python/tests/config/test_loader.py`  
- `integ/fixtures/config/rejected.json`

---

# Page: Python Ops & Accessor Layer

# Python Ops & Accessor Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integ/server/notion/mcp.ts](integ/server/notion/mcp.ts)
- [python/mirage/accessor/pool.py](python/mirage/accessor/pool.py)
- [python/mirage/accessor/s3.py](python/mirage/accessor/s3.py)
- [python/mirage/cli/session.py](python/mirage/cli/session.py)
- [python/mirage/commands/builtin/find_eval.py](python/mirage/commands/builtin/find_eval.py)
- [python/mirage/core/chroma/find.py](python/mirage/core/chroma/find.py)
- [python/mirage/core/dify/find.py](python/mirage/core/dify/find.py)
- [python/mirage/core/disk/find.py](python/mirage/core/disk/find.py)
- [python/mirage/core/github/find.py](python/mirage/core/github/find.py)
- [python/mirage/core/hf_buckets/find.py](python/mirage/core/hf_buckets/find.py)
- [python/mirage/core/nextcloud/find.py](python/mirage/core/nextcloud/find.py)
- [python/mirage/core/notion/find.py](python/mirage/core/notion/find.py)
- [python/mirage/core/onedrive/find.py](python/mirage/core/onedrive/find.py)
- [python/mirage/core/ram/find.py](python/mirage/core/ram/find.py)
- [python/mirage/core/redis/find.py](python/mirage/core/redis/find.py)
- [python/mirage/core/s3/client.py](python/mirage/core/s3/client.py)
- [python/mirage/core/s3/driver.py](python/mirage/core/s3/driver.py)
- [python/mirage/core/s3/find.py](python/mirage/core/s3/find.py)
- [python/mirage/core/s3/read.py](python/mirage/core/s3/read.py)
- [python/mirage/core/s3/stream.py](python/mirage/core/s3/stream.py)
- [python/mirage/core/s3/watch.py](python/mirage/core/s3/watch.py)
- [python/mirage/core/sharepoint/find.py](python/mirage/core/sharepoint/find.py)
- [python/mirage/core/ssh/find.py](python/mirage/core/ssh/find.py)
- [python/mirage/ops/ops.py](python/mirage/ops/ops.py)
- [python/mirage/resource/qdrant/qdrant.py](python/mirage/resource/qdrant/qdrant.py)
- [python/mirage/server/routers/sessions.py](python/mirage/server/routers/sessions.py)
- [python/mirage/workspace/session/__init__.py](python/mirage/workspace/session/__init__.py)
- [python/tests/accessor/test_pool.py](python/tests/accessor/test_pool.py)
- [python/tests/cli/test_session_cli.py](python/tests/cli/test_session_cli.py)
- [python/tests/core/chroma/test_find.py](python/tests/core/chroma/test_find.py)
- [python/tests/core/dify/test_find.py](python/tests/core/dify/test_find.py)
- [python/tests/core/github/test_find.py](python/tests/core/github/test_find.py)
- [python/tests/core/hf_buckets/test_find.py](python/tests/core/hf_buckets/test_find.py)
- [python/tests/core/notion/test_find.py](python/tests/core/notion/test_find.py)
- [python/tests/core/sharepoint/test_find.py](python/tests/core/sharepoint/test_find.py)
- [python/tests/ops/test_ops.py](python/tests/ops/test_ops.py)
- [python/tests/server/test_sessions_router.py](python/tests/server/test_sessions_router.py)
- [python/tests/workspace/test_session_capability.py](python/tests/workspace/test_session_capability.py)
- [typescript/packages/core/src/workspace/session_modes.test.ts](typescript/packages/core/src/workspace/session_modes.test.ts)
- [typescript/packages/node/src/accessor/ssh.ts](typescript/packages/node/src/accessor/ssh.ts)

</details>



The Python Ops & Accessor layer forms the core of Mirage’s resource-agnostic operation dispatching. It manages the workspace's mount table, resolves request paths to specific mounted backends, coordinates asynchronous concurrency with per-path locks, and provides a uniform interface (the "Accessor" pattern) to a wide variety of backend resources. This layer essentially unifies the diverse resource mounts like S3 buckets, GitHub repos, local disk, or Slack channels into a single virtual filesystem accessed by whichever frontend (shell, FUSE, or API) is in use.

---

## Dispatch Architecture and Mount Table

The central class of the Ops layer is the `Ops` facade, declared in `python/mirage/ops/ops.py` [29-175](). This class acts as a typed interface used by FUSE and programmatic clients. It delegates all file operations through a dispatcher function that walks the mount table to select the appropriate resource for the requested path.

### Core Responsibilities of `Ops`

- **Mount Table Management:**  Maintains a sorted list of `OpsMount` instances, each describing a mounted resource with a path prefix, resource type, mount mode (e.g., read/write), and additional metadata.
- **Longest Prefix Resolution:** Finds the mount that owns a given path by matching the longest prefix (the deepest nested mount).
- **Operation Dispatch:** Every op (`read`, `write`, `stat`, `readdir`, etc.) is routed through the mount's resource via the dispatcher function.
- **Operation Recording:** Usable for audit trails and observability, `Ops` captures `OpRecord` entries containing information like operation type, path, bytes transferred, and timings.
- **Observer Integration:** Optionally sends operation records to a log observer asynchronously.

### Mount Table & Resource Matching

Mounts are kept sorted by descending prefix length to ensure that nested mounts (e.g., `/s3/` vs `/s3/special/`) resolve correctly in a most-specific-first manner:

```python
def set_mounts(self, mounts: list[OpsMount]) -> None:
    self._mounts = sorted(mounts,
                          key=lambda m: len(m.prefix),
                          reverse=True)
```

The `_owner(path)` method uses this sorted mount list and the `owner_prefix()` utility to find the mount with the longest matching prefix:

```python
def _owner(self, path: str) -> OpsMount | None:
    owner = owner_prefix((m.prefix for m in self._mounts), path)
    if owner is None:
        return None
    return next(m for m in self._mounts if m.prefix == owner)
```

---

### Data Flow: Virtual Path to Backend Dispatch

The diagram below explains the resolution and dispatch flow from a high-level string path requested by a user or program, through the Python `Ops` class, to the underlying resource mounted.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["User/Agent Request: 'read /s3/photos/image.jpg'"]
    end

    subgraph "Python Ops Dispatch Layer"
      B["Ops.read('/s3/photos/image.jpg')"]
      C["_owner('/s3/photos/image.jpg') -> OpsMount('/s3')"]
      D["OpsMount(prefix='/s3', resource_type='s3')"]
      E["_dispatch('read', path, kwargs)"]
    end

    subgraph "Resource Accessors"
      F["S3Accessor -> AWS S3 Client Pool"]
      G["DiskAccessor"]
      H["GitHubAccessor"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

---

## The Primitive Finger Set (Ops)

The Mirage Ops layer exposes a minimal set of primitive filesystem operations ("fingers") that resource backends must implement for unified operation:

| Finger    | Gesture                   | `Ops` Method                                                        |
|-----------|---------------------------|--------------------------------------------------------------------|
| `read`    | Read bytes from a file    | `Ops.read(path, size, offset)` [ops.py:192-208]()                  |
| `write`   | Write bytes to a file     | `Ops.write(path, data, offset)` [ops.py:209-226]()                 |
| `stat`    | Get metadata (size, type) | `Ops.stat(path)` [ops.py:236-244]()                                |
| `readdir` | List directory contents   | `Ops.readdir(path)` [ops.py:246-255]()                             |
| `unlink`  | Delete a file             | `Ops.unlink(path)` [ops.py:257-264]()                              |
| `mkdir`   | Create a directory        | `Ops.mkdir(path)` [ops.py:266-274]()                               |
| `rename`  | Move or rename a path     | `Ops.rename(old, new)` [ops.py:276-284]()                          |

These primitive ops form the basis for higher-level shell commands and functionality.

---

## Accessor Pattern and Connection Pooling

The **Accessor** pattern is a key design abstraction that bridges Mirage Ops to external services. An `Accessor` instance encapsulates API client configuration and connection pooling for a backend resource. Implements async operations tailored to the backend service's API.

### Example: The S3 Accessor

The `S3Accessor` class exemplifies connection pooling and client caching to optimize S3 operations efficiently:

- Holds immutable `S3Config` with credentials and bucket details.
- Maintains a per-asyncio event loop `LoopClientCache` of opened client connections to amortize the expensive client-creation cost (~50ms) [accessor/s3.py:41-71]().

```python
class S3Accessor(Accessor):
    def __init__(self, config: S3Config) -> None:
        self.config = config
        self._clients = LoopClientCache("s3")

    async def cached_client(self, factory: ClientFactory) -> Any:
        return await self._clients.get(factory)

    async def close(self) -> None:
        await self._clients.close()
```

The accessor exposes asynchronous methods that Mirage ops use to perform resource-specific API calls asynchronously. Client creation and lifetime management is delegated to `LoopClientCache` which ensures that at most one open client exists per asyncio event loop.

---

## Per-Resource Op Registration and Dispatch

Each mount is represented by an `OpsMount` data structure linking a prefix to its resource backend, resource type, and mount mode (read, write, exec).

The `Ops` dispatches calls by resolving the appropriate mount via `_owner(path)`, retrieving its resource handler, and forwarding the op. This allows Mirage to support multi-mount heterogeneous filesystems transparently.

---

## High-Level Data Flow Diagram: Natural Language Requests to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space (User Interactions)"
      User["User or AI Agent"]
      Cmd["Shell or CLI Command"]
    end

    subgraph "Python Ops Layer"
      OpsCall["Ops.read(path) or Ops.write(path, data)"]
      MountTable["Ops._mounts (list of OpsMount)"]
      OwnerLookup["Ops._owner(path)"]
      Dispatch["Ops._dispatch(op, path, kwargs)"]
    end

    subgraph "Resource Accessors"
      AccessorS3["S3Accessor + aioboto3 Client Pool"]
      AccessorGitHub["GitHubAccessor + API Client"]
      AccessorDisk["DiskAccessor"]
    end

    User --> Cmd
    Cmd --> OpsCall
    OpsCall --> OwnerLookup
    OwnerLookup --> MountTable
    OwnerLookup --> Dispatch
    Dispatch --> AccessorS3
    Dispatch --> AccessorGitHub
    Dispatch --> AccessorDisk
```

---

## Summary

- The Python Ops layer is Mirage’s unifying dispatch surface for VFS-like operations across heterogeneous mounted resources.
- The mount table, sorted by descending prefix length, enables efficient longest prefix path resolution.
- The `Ops` class routes primitive filesystem gestures ("fingers") to the resource Accessors, supporting asynchronous concurrency.
- Accessors encapsulate backend-specific API clients and implement connection pooling strategies to optimize service interactions.
- Operation recording and observer integrations enable observability and audit capabilities for all dispatched ops.

This design pattern allows Mirage to unify diverse resources behind a consistent, extensible filesystem-like API.

---

Sources:  
- python/mirage/ops/ops.py:1-175()  
- python/mirage/accessor/s3.py:15-71()  
- python/mirage/fuse/fs.py:30-79()  
- python/mirage/core/api/client.py:36-60(), 78-94(), 169-177()

---

# Page: Python CLI & Daemon

# Python CLI & Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/auth.mdx](docs/home/auth.mdx)
- [docs/home/cli.mdx](docs/home/cli.mdx)
- [docs/typescript/server-and-cli.mdx](docs/typescript/server-and-cli.mdx)
- [integ/execute_stdin.py](integ/execute_stdin.py)
- [python/mirage/cli/README.md](python/mirage/cli/README.md)
- [python/mirage/cli/client.py](python/mirage/cli/client.py)
- [python/mirage/cli/env.py](python/mirage/cli/env.py)
- [python/mirage/cli/execute.py](python/mirage/cli/execute.py)
- [python/mirage/cli/job.py](python/mirage/cli/job.py)
- [python/mirage/cli/output.py](python/mirage/cli/output.py)
- [python/mirage/cli/workspace.py](python/mirage/cli/workspace.py)
- [python/mirage/server/app.py](python/mirage/server/app.py)
- [python/mirage/server/auth/config.py](python/mirage/server/auth/config.py)
- [python/mirage/server/clone.py](python/mirage/server/clone.py)
- [python/mirage/server/daemon.py](python/mirage/server/daemon.py)
- [python/mirage/server/env.py](python/mirage/server/env.py)
- [python/mirage/server/host_validation.py](python/mirage/server/host_validation.py)
- [python/mirage/server/host_validation_constants.py](python/mirage/server/host_validation_constants.py)
- [python/mirage/server/routers/asks.py](python/mirage/server/routers/asks.py)
- [python/mirage/server/routers/execute.py](python/mirage/server/routers/execute.py)
- [python/mirage/server/routers/versions.py](python/mirage/server/routers/versions.py)
- [python/mirage/server/routers/workspaces.py](python/mirage/server/routers/workspaces.py)
- [python/tests/cli/conftest.py](python/tests/cli/conftest.py)
- [python/tests/cli/test_cli_end_to_end.py](python/tests/cli/test_cli_end_to_end.py)
- [python/tests/cli/test_output.py](python/tests/cli/test_output.py)
- [python/tests/server/conftest.py](python/tests/server/conftest.py)
- [python/tests/server/test_asks.py](python/tests/server/test_asks.py)
- [python/tests/server/test_clone.py](python/tests/server/test_clone.py)
- [python/tests/server/test_execute_router.py](python/tests/server/test_execute_router.py)
- [python/tests/server/test_host_validation.py](python/tests/server/test_host_validation.py)
- [python/tests/server/test_versions_router.py](python/tests/server/test_versions_router.py)
- [python/tests/server/test_workspaces_router.py](python/tests/server/test_workspaces_router.py)
- [typescript/packages/cli/src/client.ts](typescript/packages/cli/src/client.ts)
- [typescript/packages/cli/src/e2e.test.ts](typescript/packages/cli/src/e2e.test.ts)
- [typescript/packages/cli/src/execute.ts](typescript/packages/cli/src/execute.ts)
- [typescript/packages/cli/src/job.ts](typescript/packages/cli/src/job.ts)
- [typescript/packages/cli/src/main.test.ts](typescript/packages/cli/src/main.test.ts)
- [typescript/packages/cli/src/output.test.ts](typescript/packages/cli/src/output.test.ts)
- [typescript/packages/cli/src/output.ts](typescript/packages/cli/src/output.ts)
- [typescript/packages/cli/src/workspace.ts](typescript/packages/cli/src/workspace.ts)
- [typescript/packages/server/src/app.ts](typescript/packages/server/src/app.ts)
- [typescript/packages/server/src/auth/config.ts](typescript/packages/server/src/auth/config.ts)
- [typescript/packages/server/src/bin/daemon.ts](typescript/packages/server/src/bin/daemon.ts)
- [typescript/packages/server/src/clone.test.ts](typescript/packages/server/src/clone.test.ts)
- [typescript/packages/server/src/clone.ts](typescript/packages/server/src/clone.ts)
- [typescript/packages/server/src/env.ts](typescript/packages/server/src/env.ts)
- [typescript/packages/server/src/host_validation.test.ts](typescript/packages/server/src/host_validation.test.ts)
- [typescript/packages/server/src/host_validation.ts](typescript/packages/server/src/host_validation.ts)
- [typescript/packages/server/src/host_validation_constants.ts](typescript/packages/server/src/host_validation_constants.ts)
- [typescript/packages/server/src/index.ts](typescript/packages/server/src/index.ts)
- [typescript/packages/server/src/routers/asks.test.ts](typescript/packages/server/src/routers/asks.test.ts)
- [typescript/packages/server/src/routers/asks.ts](typescript/packages/server/src/routers/asks.ts)
- [typescript/packages/server/src/routers/execute.test.ts](typescript/packages/server/src/routers/execute.test.ts)
- [typescript/packages/server/src/routers/execute.ts](typescript/packages/server/src/routers/execute.ts)
- [typescript/packages/server/src/routers/versions.test.ts](typescript/packages/server/src/routers/versions.test.ts)
- [typescript/packages/server/src/routers/versions.ts](typescript/packages/server/src/routers/versions.ts)
- [typescript/packages/server/src/routers/workspaces.test.ts](typescript/packages/server/src/routers/workspaces.test.ts)
- [typescript/packages/server/src/routers/workspaces.ts](typescript/packages/server/src/routers/workspaces.ts)

</details>



The Mirage **Python CLI** and **Daemon** together provide a robust, centralized system to manage Mirage workspaces, sessions, and command execution. The CLI is implemented using **Typer**, providing a familiar, user-friendly command-line interface. Behind the scenes, the Daemon runs a persistent **FastAPI** server that manages workspace lifecycles, sessions, and executes commands in an isolated and scalable manner. This design allows local or remote clients to interact with a shared Mirage environment via REST API, enabling rich operations such as workspaces provisioning, command execution (foreground and background jobs), snapshotting, and cloning.

---

## 1. CLI Architecture & Features

The Mirage CLI acts primarily as a **thin HTTP client** to the daemon's REST API. It uses `httpx` internally and provides a set of structured JSON outputs on all commands, facilitating scripting and integration.

### 1.1 Typer-Based CLI Command Structure

The CLI is structured into several top-level command groups, each grouping related functionality:

| Command | Description | Key Arguments/Options |
|---------|-------------|----------------------|
| `workspace` | Create, list, get, delete, clone, snapshot, and load workspaces | `create <config.yaml>`, `list`, `get <id>`, `delete <id>` |
| `session` | Manage per-workspace sessions (execution contexts) | `create <ws_id> --id <session_id>`, `list <ws_id>`, `delete <ws_id> <session_id>` |
| `execute` | Run commands inside a workspace/session, with stdin/stdout handling | `--workspace_id`, `--command`, `--background`, `--stdin` |
| `job` | Manage background jobs started by `execute` | `list`, `get <job_id>`, `wait <job_id>`, `cancel <job_id>` |
| `provision` | Dry-run commands to estimate resource usage and cost | `--workspace_id`, `--command` |
| `daemon` | Control the daemon’s lifecycle manually | `start`, `stop`, `status` |

The CLI auto-spawns the daemon on first `workspace create`, and the daemon auto-exits after a configurable idle timeout (~30 seconds) when no workspaces persist.

### 1.2 Command Output

All CLI commands output structured JSON to stdout. This design supports direct consumption by tools like `jq` or integration into other programs.

---

## 2. Daemon Implementation & Core Components

The Daemon runs a **FastAPI** server as the core orchestration engine for Mirage. It holds the active workspace instances, dispatches execution requests, and manages sessions and jobs.

### 2.1 FastAPI Application

- The daemon application is instantiated via a `build_app()` factory function.
- It exposes several route groups, e.g., `/v1/workspaces`, `/v1/sessions`, `/v1/execute`, and `/v1/jobs`.
- The app’s `state` maintains the singleton `WorkspaceRegistry` instance and shares configuration like snapshot root directories and idle grace periods.

### 2.2 WorkspaceRegistry

- This in-memory store tracks active `Workspace` instances keyed by workspace ID.
- It ensures unique workspace identities, lifecycle management (creation, closing), and efficient lookup during request dispatch.
- When creating a workspace, resources and mounts are initialized from the workspace config.
- Cloning creates a new Workspace with the source’s mounts and optional override.

### 2.3 Request Routing & Handlers

- Requests to workspace routes (`/v1/workspaces`) allow creation, list, retrieval (detail), deletion, clone, snapshot, and load of workspaces.
- Execution routes (`/v1/workspaces/:wsId/execute`) parse incoming commands (including multipart stdin), dispatch the command to the workspace runner asynchronously or in background, and return IO results or job IDs.
- Background jobs are tracked centrally (`JobTable`) with endpoints to query state and wait for completion.

---

## 3. Authentication and Security

Mirage daemon supports multiple authentication modes, configurable via environment variables:

| AuthMode | Description | Implementation Details |
|----------|-------------|------------------------|
| `local`  | Local token verified against a file on disk (e.g., `~/.mirage/auth_token`) | Uses constant-time comparison to avoid timing attacks |
| `bearer` | Bearer token expected in the HTTP Authorization header matching the configured secret | Simple exact string comparison |
| `jwt`    | JWT tokens signed with RS256, verified against public keys and claims | Uses `verifyJwt()` with configurable issuer, audience, clock skew |

Beyond authentication, middleware enforces:

- Host validation (allowed hosts).
- Rate limiting on authentication to prevent brute-force.

---

## 4. Data Flow: CLI to Daemon

The following mermaid diagram illustrates the complete data flow from user CLI invocation through the daemon and finally reaching the Workspace runtime for execution.

```mermaid
graph TD
  subgraph "CLI (Typer-based)"
    CLIExec["mirage execute --command ..."]
    CLIClient["mirage.client.DaemonClient"]
  end

  subgraph "Daemon (FastAPI)"
    AuthMW["Authentication Middleware (`registerAuth`)"]
    RouteExec["POST /v1/workspaces/:wsId/execute"]
    Registry["WorkspaceRegistry"]
    JobTable["JobTable (Background jobs)"]
  end

  subgraph "Workspace Runtime"
    Runner["WorkspaceRunner"]
    Workspace["Workspace"]
    ShellParser["Shell command parsing & dispatch"]
  end

  CLIExec --> CLIClient
  CLIClient --> AuthMW
  AuthMW --> RouteExec
  RouteExec --> Registry
  Registry --> JobTable
  JobTable --> Runner
  Runner --> Workspace
  Workspace --> ShellParser
```

- The CLI uses `DaemonClient` to send requests to the daemon.
- Middleware authenticates and validates the requests.
- Routes forward requests to `WorkspaceRunner` via `WorkspaceRegistry`.
- Execution is dispatched and results streamed back.

**Sources:**  
- [python/mirage/cli/execute.py:1-20]()  
- [python/mirage/server/app.py:15-60]()  
- [python/mirage/server/routers/workspaces.py:34-150]()  
- [typescript/packages/server/src/auth/middleware.ts:15-101]()  

---

## 5. Workspace & Session API Details

### 5.1 Workspace Routes

Implemented in `python/mirage/server/routers/workspaces.py`, these provide endpoints:

- `POST /v1/workspaces`: Create workspace from config, resolving secrets and validating mounts.
- `GET /v1/workspaces`: List all active workspaces briefly.
- `GET /v1/workspaces/{id}`: Get full detail of a workspace, optionally verbose.
- `DELETE /v1/workspaces/{id}`: Remove and close the workspace.
- `POST /v1/workspaces/{id}/clone`: Clone workspace, optionally overriding config.
- `POST /v1/workspaces/{id}/snapshot`: Save snapshot archive to disk.
- `POST /v1/workspaces/load`: Load workspace from a snapshot plus new YAML config.

The routes handle error cases gracefully, such as existing IDs, path confinement on snapshotting, and secret resolution errors.

### 5.2 Session Routes

Sessions are isolated execution contexts in a workspace (e.g., individual agent runs).

- `POST /v1/workspaces/{wsId}/sessions`: Create session with optional explicit ID.
- `GET /v1/workspaces/{wsId}/sessions`: List sessions.
- `DELETE /v1/workspaces/{wsId}/sessions/{sessionId}`: Delete session.

These manage mode overrides on mounts and allow session-level capabilities.

---

## 6. Command Execution: Foreground & Background

### 6.1 Execute Route (`/v1/workspaces/:wsId/execute`)

- Parses JSON or multipart requests, supporting command string, sessionId, stdin (as base64 or binary multipart).
- Supports flags like `background` for asynchronous jobs.
- Submits commands to `JobTable`; synchronous calls wait for completion before returning.
- Returns structured **IOResult** JSON with stdout, stderr, exit code or job info for background.

### 6.2 Job Management

- `JobTable` tracks running jobs, manages cancellation and status retrieval.
- Jobs run via the workspace's `execute()` method supporting session options, cwd, agentId.
- Client commands like `mirage job wait` poll this table to block until completion.

---

## 7. Daemon Lifecycle & Configuration

### 7.1 Idle Grace Timeout

Daemon watches inactivity (no active workspaces) and exits after configured grace seconds (default ~30) to conserve resources.

### 7.2 Workspace State Persistence

- Default `DiskWorkspaceStateStore` used to persist workspace state to disk.
- Allows daemon restart without losing workspace context.
- Supports snapshot and load commands to export/import complete workspace state as tarball archives.

---

## 8. End-to-End Testing & Quality

The Python tests (`python/tests/cli/test_cli_end_to_end.py`, `python/tests/server/test_workspaces_router.py`) extensively cover:

- Workspace lifecycle via the CLI (create, list, get, delete).
- Command execution both foreground and background.
- Snapshot and load of workspace state archives.
- Sessions management.
- Explicit ID usage and collision detection.
- Multipart stdin handling for commands.
- Verbose workspace state and cache introspection.

Similarly, TypeScript server tests verify the REST API compliance and error handling.

---

## Technical Mapping Diagram

This diagram bridges the natural language CLI concepts to their primary Python & TypeScript code entities.

```mermaid
graph LR
  subgraph "CLI Commands"
    CLI_WS["mirage workspace"]
    CLI_SESS["mirage session"]
    CLI_EXEC["mirage execute"]
    CLI_JOB["mirage job"]
    CLI_DAEMON["mirage daemon"]
  end

  subgraph "Daemon Code"
    ROUTERS_WS["workspaces.py (FastAPI Router)"]
    ROUTERS_SESS["sessions.py (FastAPI Router)"]
    ROUTERS_EXEC["execute.py (FastAPI Router)"]
    ROUTERS_JOB["jobs.py (FastAPI Router)"]
    RUNNABLE["WorkspaceRunner"]
    REGISTRY["WorkspaceRegistry"]
    JOB_TABLE["JobTable"]
  end

  subgraph "Core Classes"
    WS["Workspace (python/mirage)"]
    SESSION["Session"]
    CMD_EXECUTOR["execute() method"]
  end

  CLI_WS --> ROUTERS_WS
  CLI_SESS --> ROUTERS_SESS
  CLI_EXEC --> ROUTERS_EXEC
  CLI_JOB --> ROUTERS_JOB

  ROUTERS_WS --> REGISTRY
  ROUTERS_SESS --> REGISTRY
  ROUTERS_EXEC --> REGISTRY
  ROUTERS_EXEC --> JOB_TABLE
  ROUTERS_JOB --> JOB_TABLE

  REGISTRY --> RUNNABLE
  JOB_TABLE --> RUNNABLE
  RUNNABLE --> WS
  WS --> SESSION
  RUNNABLE --> CMD_EXECUTOR
```

---

## Summary

The Mirage Python CLI and Daemon provide a flexible, secure, and scalable interface for managing dynamic workspaces backed by diverse resources. The layered design delineates CLI user interaction, fast REST API dispatch, runtime workspace orchestration, and sandboxed command execution. This system supports interactive use cases as well as automation in large distributed environments.

---

**Sources:**  
- [python/mirage/cli/main.py:1-52]()  
- [python/mirage/cli/workspace.py:1-80]()  
- [python/mirage/cli/session.py:20-95]()  
- [python/mirage/cli/execute.py:1-60]()  
- [python/mirage/server/app.py:15-70]()  
- [python/mirage/server/routers/workspaces.py:10-150]()  
- [python/mirage/server/routers/execute.py:5-130]()  
- [python/mirage/server/registry.py:20-60]()  
- [python/mirage/server/daemon.py:10-22]()  
- [python/tests/cli/test_cli_end_to_end.py:30-180]()  
- [python/tests/server/test_workspaces_router.py:40-180]()  
- [typescript/packages/server/src/auth/middleware.ts:10-101]()  
- [typescript/packages/server/src/routers/workspaces.ts:20-166]()  
- [typescript/packages/server/src/routers/execute.ts:10-120]()  
- [typescript/packages/cli/src/workspace.ts:50-70]()

---

# Page: TypeScript SDK

# TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/setup/runtime/sandbox/e2b.mdx](docs/home/setup/runtime/sandbox/e2b.mdx)
- [docs/images/daytona-logo.svg](docs/images/daytona-logo.svg)
- [docs/images/docker-logo.svg](docs/images/docker-logo.svg)
- [docs/images/e2b-logo.svg](docs/images/e2b-logo.svg)
- [docs/python/runtime/sandbox/daytona.mdx](docs/python/runtime/sandbox/daytona.mdx)
- [docs/python/runtime/sandbox/docker.mdx](docs/python/runtime/sandbox/docker.mdx)
- [docs/python/runtime/sandbox/e2b.mdx](docs/python/runtime/sandbox/e2b.mdx)
- [docs/python/runtime/sandbox/sandlock.mdx](docs/python/runtime/sandbox/sandlock.mdx)
- [docs/python/runtime/sandbox/smolvm.mdx](docs/python/runtime/sandbox/smolvm.mdx)
- [docs/typescript/agents/dsh.mdx](docs/typescript/agents/dsh.mdx)
- [docs/typescript/runtime/sandbox/e2b.mdx](docs/typescript/runtime/sandbox/e2b.mdx)
- [examples/typescript/package.json](examples/typescript/package.json)
- [integ/fixtures/runtime/e2b_browser.ts](integ/fixtures/runtime/e2b_browser.ts)
- [integ/package.json](integ/package.json)
- [integ/runtime/e2b.ts](integ/runtime/e2b.ts)
- [python/pyproject.toml](python/pyproject.toml)
- [python/uv.lock](python/uv.lock)
- [typescript/package.json](typescript/package.json)
- [typescript/packages/agents/package.json](typescript/packages/agents/package.json)
- [typescript/packages/browser/package.json](typescript/packages/browser/package.json)
- [typescript/packages/browser/src/index.test.ts](typescript/packages/browser/src/index.test.ts)
- [typescript/packages/browser/src/index.ts](typescript/packages/browser/src/index.ts)
- [typescript/packages/cli/package.json](typescript/packages/cli/package.json)
- [typescript/packages/core/package.json](typescript/packages/core/package.json)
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
- [typescript/packages/node/src/index.ts](typescript/packages/node/src/index.ts)
- [typescript/packages/opencode/package.json](typescript/packages/opencode/package.json)
- [typescript/packages/server/package.json](typescript/packages/server/package.json)
- [typescript/pnpm-lock.yaml](typescript/pnpm-lock.yaml)

</details>



The Mirage TypeScript SDK is a monorepo-based collection of packages crafted to enable a unified virtual filesystem (VFS) and comprehensive toolset for AI agents and applications in the JavaScript/TypeScript ecosystem. This SDK parallels the Python implementation in core concepts but tailors specific runtime environments, agent integrations, and tooling to JavaScript targets such as Node.js and Browser.

The entire TypeScript SDK resides under the `typescript/` directory in the repository and is managed using `pnpm` to orchestrate multiple interdependent packages [typescript/package.json:5-5](), [typescript/pnpm-lock.yaml:1-7]().

---

## Monorepo Package Overview

The SDK composes multiple specialized packages located under `typescript/packages/`, each with a focused scope and deployment environment:

| Package                                 | Purpose                                           | Target Environment |
|----------------------------------------|-------------------------------------------------|--------------------|
| `@struktoai/mirage-core`               | Runtime-agnostic core VFS logic, shell parsing, command registry, types, and workspace kernel primitives. | Universal (Isomorphic) [typescript/packages/core/package.json:2-4]()   |
| `@struktoai/mirage-node`               | Node.js-specific bindings and resources including Disk, Redis, FUSE integration, and native Fs monkey patching. | Node.js [typescript/packages/node/package.json:2-4]()                |
| `@struktoai/mirage-browser`            | Browser- and WebWorker-safe resource implementations and generated API clients for remote server access. | Browsers/WebWorkers [typescript/packages/browser/package.json:2-4]()   |
| `@struktoai/mirage-agents`             | Agent framework adapters for Vercel AI SDK, LangChain, Mastra, OpenAI, Pi, OpenCode, and Claude Agent SDKs. | Universal [typescript/packages/agents/package.json:2-4]()             |
| `@struktoai/mirage-cli`                | Command-line interface implementing Mirage workspace management commands, mirroring Python CLI for a Node.js environment. | Node.js CLI [typescript/packages/cli/package.json:2-4]()              |
| `@struktoai/mirage-server`             | Fastify-based REST API server offering a remote HTTP-accessible Mirage workspace interface. | Node.js (server) [typescript/packages/server/package.json:2-4]()     |
| `@struktoai/mirage-dsh`                | DeepSeek Harness Cordis plugin exposing MirageFileSystem and MirageShellExecutor to the DSH context. | Node.js / DSH [typescript/packages/dsh/package.json:2-4]()            |

---

## Natural Language Space to Code Entity Space Mapping

To better understand how user intentions in natural language link to the code entities in the SDK, the following diagrams illustrate key workflows and package responsibilities.

### Diagram 1: User Intent to Core Execution in Mirage Core and Node

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["List files in a mounted resource (e.g., S3)"]
        B["Run a bash script inside a workspace"]
        C["Query workspace state or snapshot"]
    end

    subgraph "Code Entity Space"
        A --> D["Workspace.execute('ls command')"]
        B --> E["WorkspaceRunner.run()"]
        C --> F["Workspace.get_state()"]
        D --> G["ShellParser (web-tree-sitter)"]
        G --> H["OpsRegistry.dispatch()"]
    end

    subgraph "@struktoai/mirage-node Integration"
        H --> I["S3Resource (resource implementation)"]
        H --> J["DiskResource (local FS)"]
        I --> K["@aws-sdk/client-s3 (S3 SDK)"]
    end
```

### Diagram 2: Agent Frameworks Integration to Mirage Providers

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Use Mirage tools in Vercel AI SDK"]
        B["Integrate Mirage as filesystem in DeepSeek Harness (DSH)"]
    end

    subgraph "Code Entity Space (Adapters & Plugins)"
        A --> C["@struktoai/mirage-agents/vercel"]
        B --> D["@struktoai/mirage-dsh (MirageService)"]
        C --> E["mirageTools() - expose Mirage workspace commands"]
        D --> F["MirageFileSystem (ctx.fs) and MirageShellExecutor (ctx.shell)"]
    end

    subgraph "Core Kernel"
        E --> G["@struktoai/mirage-core (Workspace)"]
        F --> G
    end
```

Sources:  
[typescript/packages/core/package.json:2-4](), [typescript/packages/node/src/index.ts:19-22](), [typescript/packages/agents/package.json:2-4](), [typescript/packages/dsh/package.json:2-4]()

---

## Package Selection Guide

Choosing the right package depends on your deployment environment, integration needs, and development goals:

- **For Core Development and Customization:**  
  Use `@struktoai/mirage-core` to build new resources, extend the runtime-agnostic shell and VFS kernel without Node or browser environment constraints. [typescript/packages/core/src/index.ts:15-18]()

- **For Node.js Backend or Desktop Applications:**  
  Use `@struktoai/mirage-node` to leverage full platform features including local disk mounts, Redis cache, FUSE integration, and external cloud storage resource implementations. [typescript/packages/node/src/index.ts:19-22](), [typescript/packages/node/src/index.ts:62-63]()

- **For Frontend or Browser-based Applications:**  
  Choose `@struktoai/mirage-browser` for in-browser runtime-safe mounts like OPFS, along with generated API clients for server-based Mirage interactions. [typescript/packages/browser/src/index.ts:1-20]()

- **For Agent Framework Integrations:**  
  Use `@struktoai/mirage-agents` to quickly marshal Mirage workspaces as tools accessible from Vercel AI SDK, LangChain, Mastra, OpenAI, Pi, or OpenCode. [typescript/packages/agents/package.json:44-75]()

- **For Command-line and Server Management:**  
  Use `@struktoai/mirage-cli` for local CLI tooling to manage, snapshot, and execute in workspaces, and `@struktoai/mirage-server` to run Mirage as a RESTful remote service. [typescript/packages/cli/package.json:2-4](), [typescript/packages/server/package.json:2-4]()

- **For DeepSeek Harness Plugin Users:**  
  Use `@struktoai/mirage-dsh` to integrate Mirage as the filesystem and shell executor within DSH Cordis plugins for advanced agent orchestration. [typescript/packages/dsh/package.json:2-4]()

---

## Core Primitives: `@struktoai/mirage-core` {#6.1}

The `mirage-core` package forms the universal backbone of all Mirage SDK implementations. It contains runtime-independent primitives essential for the virtual filesystem and shell runtime logic:

- **Workspace Class:** Manages mount points, resource lifecycles, shells, command dispatch, and session state [typescript/packages/core/src/index.ts:98-98]().
- **Resource Base Classes:** The base `Resource` interface, concrete `RAMResource` implementations, and the `OpsRegistry` command dispatch mechanism [typescript/packages/core/src/index.ts:45-64]().
- **Shell Parsing:** Uses WASM-based `web-tree-sitter` for parsing bash commands, AST walking, and expansions [typescript/packages/core/package.json:77-80]().
- **Standard Types:** Core types for `PathSpec` (describing file or directory locations), `FileStat` (metadata), `MountMode` (read/write/exec semantics), and `ConsistencyPolicy` for cache coherence [typescript/packages/core/src/index.ts:78-90]().
- **Command Registry:** Command registration and override mechanisms enabling Unix-like commands as well as resource-specific ones.

This package maintains no dependencies on Node.js built-ins, making it suitable for usage in any JavaScript environment.

For comprehensive details, see [@struktoai/mirage-core](#6.1).

---

## Environment-specific Runtime Packages: Node & Browser {#6.2}

The `mirage-core` package defines the conceptual runtime, but the actual environment-dependent bindings reside in the `mirage-node` and `mirage-browser` packages:

### @struktoai/mirage-node

Targeted for Node.js environments, this package provides:

- **Complete Resource Set:** Local disk resources (`DiskResource`), Redis-backed caches, S3 and various cloud storage resources, Databricks volumes, and more [typescript/packages/node/src/index.ts:19-94]().
- **FUSE Support:** A native FUSE filesystem (`MirageFS`) and `FuseManager` to expose Mirage workspaces as native filesystems on macOS/Linux [typescript/packages/node/src/index.ts:62-63]().
- **fs_monkey Shim:** Patches native Node fs calls to redirect transparently to Mirage FS [typescript/packages/node/src/index.ts:46-46]().

This package requires Node.js versions `>=20.18.1` and is typically used in standalone backend services, CLI tools, or agent servers.

### @struktoai/mirage-browser

Optimized for browser and WebWorker environments, it offers:

- **Browser-safe Resources:** Implementations compatible with browser capabilities such as OPFS or serverless Neon [typescript/packages/browser/src/index.ts:1-20]().
- **API Clients:** Generated strongly-typed clients to communicate with remote Mirage servers, enabling hybrid local-remote interactions.

Use this package when embedding Mirage capabilities into front-end applications or browser-based agent runtimes.

For detailed information, see [@struktoai/mirage-node & @struktoai/mirage-browser](#6.2).

---

## CLI & Server Tools {#6.3}

The TypeScript SDK also includes full-featured command-line and server packages:

- **`@struktoai/mirage-cli`**: A Node-based CLI implementing workspace commands such as mounting, snapshotting, session management, and execution. It mirrors functionality from the Python CLI, runnable via `pnpm mirage` [typescript/packages/cli/package.json:2-4](), [typescript/package.json:16-16]().
- **`@struktoai/mirage-server`**: A REST API server built with Fastify exposing workspace state, managing sessions, and controlling versioned asks remotely. Provides authentication middleware and lifecycle control [typescript/packages/server/package.json:2-4]().

These packages enable CLI tooling workflows and remote agent coordination scenarios.

For usage and details, see [@struktoai/mirage-cli & @struktoai/mirage-server](#6.3).

---

## Agent & Plugin Integrations {#6.4}

Mirage supports first-class integration with modern AI agent frameworks and extensions:

- **`@struktoai/mirage-agents`** exposes adapters to Vercel AI SDK, LangChain tools, Mastra runtime, OpenAI prompt generator, Pi coding agent, OpenCode plugin, and the Claude AI SDK. This package enables seamless injection of Mirage commands and VFS tooling into agent conversations or pipelines [typescript/packages/agents/package.json:2-4]().
- **`@struktoai/mirage-dsh`** integrates Mirage as a Cordis plugin for [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness). It exposes `MirageService` (workspace owner), `MirageFileSystem` (file operation layer bound to dsh's `ctx.fs`), `MirageShellExecutor` (bash shell interface as `ctx.shell`), and the `MirageSpillStore` for artifact spillover persistence [typescript/packages/dsh/package.json:2-4]().

This enables advanced, sandboxed execution environments where multiple tools share a consistent Mirage workspace.

For in-depth discussion, see [@struktoai/mirage-dsh (DeepSeek Harness)](#6.4).

---

## Shared Abstractions and Architectural Relationships

The SDK enforces uniform architectural patterns and strict types across packages, facilitating consistent development and runtime behavior.

### SDK Package Dependency and Interaction Diagram

```mermaid
graph LR
    subgraph "User Application Layer"
        App["Agent or Application Code"]
    end

    subgraph "SDK Layer"
        Agents["@struktoai/mirage-agents"]
        DSH["@struktoai/mirage-dsh"]
        Node["@struktoai/mirage-node"]
        Browser["@struktoai/mirage-browser"]
        Core["@struktoai/mirage-core"]
    end

    App --> Agents
    App --> DSH
    Agents --> Core
    DSH --> Core
    App --> Node
    App --> Browser
    Node --> Core
    Browser --> Core
    
    subgraph "Infrastructure"
        FS["Local Filesystem (Node)"]
        DB["Databases (Postgres, MongoDB)"]
        S3["Cloud Object Storage (S3, R2, etc)"]
    end
    
    Node --> FS
    Node --> DB
    Browser --> DB
    Core --> S3
```

### Architectural Principles

| Principle              | Description |
|------------------------|-------------|
| Dependency Flow        | Specialized runtime packages (`node`, `browser`) and agent adapter packages depend on the core package only, ensuring clear layering and code reuse. |
| Environment Isolation  | The `core` package avoids all Node-specific or browser-specific dependencies, making it universally portable. |
| Unified CLI and Server | CLI tooling depends on `mirage-server` for remote workspace management and exposes interfaces consistent with Python tooling. |
| Type Safety            | All packages heavily use TypeScript typings and schemas (e.g., `zod`) for configuration and API correctness. |

Sources:  
[typescript/packages/core/package.json:1-111](),  
[typescript/packages/node/package.json:1-140](),  
[typescript/packages/agents/package.json:1-143](),  
[typescript/packages/cli/package.json:1-67](),  
[typescript/packages/server/package.json:1-74](),  
[typescript/packages/dsh/package.json:1-20]()

---

This page provides a high-level overview of the TypeScript SDK layout, key packages, and their roles. For detailed technical documentation on each package, refer to the linked child pages:

- [@struktoai/mirage-core](#6.1) — Core runtime-agnostic primitives and types.
- [@struktoai/mirage-node & @struktoai/mirage-browser](#6.2) — Environment-specific implementations.
- [@struktoai/mirage-cli & @struktoai/mirage-server](#6.3) — CLI and server tooling.
- [@struktoai/mirage-dsh (DeepSeek Harness)](#6.4) — Integration plugin for the DeepSeek Harness agent.

This modular structure enables flexible integration of Mirage's unified VFS and shell across different runtime environments and AI agent ecosystems.

---

# Page: @struktoai/mirage-core

# @struktoai/mirage-core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integ/runtime/cli.sh](integ/runtime/cli.sh)
- [integ/runtime/local.json](integ/runtime/local.json)
- [integ/runtime/monty.json](integ/runtime/monty.json)
- [integ/runtime/pyodide.json](integ/runtime/pyodide.json)
- [integ/runtime/quickjs.json](integ/runtime/quickjs.json)
- [integ/runtime/run.py](integ/runtime/run.py)
- [integ/runtime/run.ts](integ/runtime/run.ts)
- [integ/runtime/wasi.json](integ/runtime/wasi.json)
- [python/mirage/__init__.py](python/mirage/__init__.py)
- [python/mirage/accessor/jaeger.py](python/mirage/accessor/jaeger.py)
- [python/mirage/core/api/client.py](python/mirage/core/api/client.py)
- [python/mirage/core/api/oauth.py](python/mirage/core/api/oauth.py)
- [python/mirage/core/box/client.py](python/mirage/core/box/client.py)
- [python/mirage/core/box/constants.py](python/mirage/core/box/constants.py)
- [python/mirage/core/dify/client.py](python/mirage/core/dify/client.py)
- [python/mirage/core/discord/client.py](python/mirage/core/discord/client.py)
- [python/mirage/core/dropbox/client.py](python/mirage/core/dropbox/client.py)
- [python/mirage/core/github/client.py](python/mirage/core/github/client.py)
- [python/tests/core/api/test_client.py](python/tests/core/api/test_client.py)
- [python/tests/resource/test_state_round_trip.py](python/tests/resource/test_state_round_trip.py)
- [scripts/check_layout_parity.py](scripts/check_layout_parity.py)
- [spec/layout_exceptions.json](spec/layout_exceptions.json)
- [typescript/packages/browser/src/resource/mongodb/mongodb.ts](typescript/packages/browser/src/resource/mongodb/mongodb.ts)
- [typescript/packages/browser/src/resource/postgres/postgres.ts](typescript/packages/browser/src/resource/postgres/postgres.ts)
- [typescript/packages/core/src/context/session_context_fallback.test.ts](typescript/packages/core/src/context/session_context_fallback.test.ts)
- [typescript/packages/core/src/core/api/client.test.ts](typescript/packages/core/src/core/api/client.test.ts)
- [typescript/packages/core/src/core/api/client.ts](typescript/packages/core/src/core/api/client.ts)
- [typescript/packages/core/src/core/api/oauth.ts](typescript/packages/core/src/core/api/oauth.ts)
- [typescript/packages/core/src/core/discord/client.test.ts](typescript/packages/core/src/core/discord/client.test.ts)
- [typescript/packages/core/src/core/notion/_oauth.test.ts](typescript/packages/core/src/core/notion/_oauth.test.ts)
- [typescript/packages/core/src/index.ts](typescript/packages/core/src/index.ts)
- [typescript/packages/core/src/resource/base.ts](typescript/packages/core/src/resource/base.ts)
- [typescript/packages/core/src/resource/chroma/chroma.ts](typescript/packages/core/src/resource/chroma/chroma.ts)
- [typescript/packages/core/src/resource/dify/dify.ts](typescript/packages/core/src/resource/dify/dify.ts)
- [typescript/packages/core/src/resource/lancedb/config.ts](typescript/packages/core/src/resource/lancedb/config.ts)
- [typescript/packages/core/src/resource/qdrant/config.ts](typescript/packages/core/src/resource/qdrant/config.ts)
- [typescript/packages/core/src/resource/qdrant/qdrant.ts](typescript/packages/core/src/resource/qdrant/qdrant.ts)
- [typescript/packages/core/src/resource/secrets.ts](typescript/packages/core/src/resource/secrets.ts)
- [typescript/packages/core/src/runtime/python/monty/tree.test.ts](typescript/packages/core/src/runtime/python/monty/tree.test.ts)
- [typescript/packages/core/src/runtime/python/monty/tree.ts](typescript/packages/core/src/runtime/python/monty/tree.ts)
- [typescript/packages/core/src/runtime/python/pyodide/execution.test.ts](typescript/packages/core/src/runtime/python/pyodide/execution.test.ts)
- [typescript/packages/core/src/runtime/python/pyodide/py/execution.py](typescript/packages/core/src/runtime/python/pyodide/py/execution.py)
- [typescript/packages/core/src/workspace/dispatcher/lineage.test.ts](typescript/packages/core/src/workspace/dispatcher/lineage.test.ts)
- [typescript/packages/core/src/workspace/snapshot/config.ts](typescript/packages/core/src/workspace/snapshot/config.ts)
- [typescript/packages/core/src/workspace/snapshot/types.ts](typescript/packages/core/src/workspace/snapshot/types.ts)
- [typescript/packages/node/src/resource/lancedb/lancedb.ts](typescript/packages/node/src/resource/lancedb/lancedb.ts)
- [typescript/packages/node/src/resource/mongodb/mongodb.ts](typescript/packages/node/src/resource/mongodb/mongodb.ts)
- [typescript/packages/node/src/resource/postgres/postgres.ts](typescript/packages/node/src/resource/postgres/postgres.ts)
- [typescript/packages/node/src/workspace/pyodide_streams.test.ts](typescript/packages/node/src/workspace/pyodide_streams.test.ts)

</details>



The `@struktoai/mirage-core` package provides the runtime-agnostic primitives that form the backbone of the Mirage virtual filesystem and execution engine. It is designed to function uniformly across different JavaScript environments (Node.js, Browser, Bun) by abstracting and decoupling platform specifics via injectable adapters and resources [typescript/packages/core/src/index.ts:1-114](), [typescript/packages/core/src/index.ts:113-114]().

---

## Core Architecture & The Workspace Kernel

### Workspace Class: The Central Kernel

The `Workspace` class is the core of the Mirage system [typescript/packages/core/src/workspace/workspace/workspace.ts:84-236](). It acts as a shared kernel owning the mount registry, cache, and session lifecycle. Responsibilities include coordinating resource mounts, managing sessions and jobs, dispatching operations, and interfacing with command registries.

Key design points:

- It holds the mount table defining prefix-based resource resolution.
- Manages session state (e.g., per-user CWD and environment variables).
- Routes shell commands through parsing and dispatch to appropriate resources.
- Coordinates caching layers and snapshotting of state to support portability.
- Interfaces with `OpsRegistry` to forward filesystem operations to backends.

---

### Overall Workspace Coordination Flow

```mermaid
graph TD
    subgraph "Execution Layer"
        Agent[/"Agent or CLI"/] --> |"execute()"| WS[Workspace]
        WS --> |"parse"| SP[ShellParser]
        SP --> |"AST node execution"| EN[executeNode]
    end

    subgraph "Kernel Layer"
        EN --> |"resolve PathSpec"| MR[MountRegistry]
        EN --> |"command lookup"| CR[CommandRegistry]
        EN --> |"dispatch ops"| OR[OpsRegistry]
    end

    subgraph "Storage Layer"
        OR --> |"call backend"| RES[Resource Implementations]
        RES --> RAM[RAMResource]
        RES --> DEV[DevResource]
    end

    WS -.-> |"manages"| SM[SessionStore]
    WS -.-> |"manages"| JT[JobTable]
    WS -.-> |"manages"| EH[Execution History]
```

This diagram shows the layers within the Mirage runtime. An executing agent or CLI invokes `Workspace.execute()`. The workspace’s shell parser produces an AST, which is executed node-by-node. Path resolution and command lookup occur alongside dispatching operations to resources, with session and job lifecycles managed inside the workspace kernel.

Sources: [typescript/packages/core/src/workspace/workspace/workspace.ts:84-236](), [typescript/packages/core/src/index.ts:113-114](), [typescript/packages/core/src/ops/registry.ts:20-50]()

---

### OpsRegistry: Dispatching File Operations

The `OpsRegistry` manages dispatching of low-level filesystem operations (e.g., `stat`, `read`, `write`) to specific resources based on resolved `PathSpec` instances. It acts as a facade that decouples resource implementations from higher layers, enforcing routing and execution policies. This registry knows about all registered ops and responsible resource instances.

Sources: [typescript/packages/core/src/ops/registry.ts:15-65](), [typescript/packages/core/src/index.ts:46-51]()

---

## Virtual Filesystem (VFS) & Path Resolution

Mirage uses a prefix-based mounting and path resolution system. Paths like `/s3/data/logs.txt` are parsed into a structured `PathSpec`, which carries both virtual and resource-relative components, enabling the system to route commands and file operations accordingly.

### PathSpec: Virtual and Physical Path Encapsulation

`PathSpec` is a fundamental type representing paths in Mirage’s VFS [typescript/packages/core/src/types.ts:182-200]():

- `virtual`: The full virtual absolute path seen by code or users.
- `directory`: Directory portion of the virtual path.
- `resourcePath`: Path relative to the mounted resource root.
- This allows operations to preserve both global virtual addressing and backend-relative addressing for precise routing.

---

### Path Resolution and Dispatch Flow

```mermaid
sequenceDiagram
    participant WS as Workspace
    participant MR as MountRegistry
    participant OPS as OpsRegistry
    participant RES as ResourceBackend

    WS->>MR: resolve("/s3/data/file.txt") → PathSpec
    MR-->>WS: PathSpec{virtual:"/s3/data/file.txt", resourcePath:"data/file.txt"}
    WS->>OPS: dispatch("read", PathSpec)
    OPS->>RES: readFile(resourcePath)
    RES-->>OPS: IOResult (file contents)
    OPS-->>WS: IOResult
```

This sequence illustrates how a virtual path is first resolved to a `PathSpec` by the mount registry, then dispatched via the ops registry to the correct resource backend which performs file operations.

Sources: [typescript/packages/core/src/types.ts:88-100](), [typescript/packages/core/src/ops/registry.ts:10-60](), [typescript/packages/core/src/workspace/workspace/workspace.ts:84-236]()

---

## Resource Primitives & Base Interface

The core package defines resource abstractions and key implementations.

### Resource Interface

`Resource` defines the interface all resource backends must implement [typescript/packages/core/src/resource/base.ts:60-150]():

- Lifecycle: `open()`, `close()`
- State management: `getState()`, `loadState()`
- File operations: `readFile()`, `writeFile()`, `appendFile()`, `stat()`, `readdir()`, `exists()`, `mkdir()`, `unlink()`, `rename()`
- Support for snapshot metadata like fingerprints for drift detection.
- Optional caching flags (`cachesReads`) and size knowledge (`sizesAlwaysKnown`).

This interface guarantees consistent operation and integration of varied backends like RAM, S3, or databases.

---

### RAMResource: In-Memory Store

`RAMResource` is a core backend implementing an ephemeral in-memory virtual filesystem [typescript/packages/core/src/resource/ram/ram.ts:50-150]().

- Supports full POSIX-like operations asynchronously.
- Designed for fast in-memory operations, ideal for ephemeral or fast caches.
- Used in many tests and as default resource for demos.

---

### DevResource: Development & Synthetic Device

`DevResource` exposes internal system or synthetic state useful during development and debugging [typescript/packages/core/src/resource/dev/dev.ts:22-56]().

It can respond to special virtual files like `/dev/xxx` with dynamic content, enabling introspection and test hooks.

Sources: [typescript/packages/core/src/resource/base.ts:60-150](), [typescript/packages/core/src/index.ts:63-66]()

---

## Command Registry & Shell Parsing

Mirage supports extensive shell parsing and command management.

### Shell Parsing

Mirage leverages `tree-sitter-bash` bindings and defines rich TypeScript AST node types in `shell/types.ts` [typescript/packages/core/src/shell/types.ts:57-162]().

- Node types include command, pipeline, variable assignment, control constructs (`if`, `case`), expansions, and more.
- These types unify parsing representations for shell commands across the system.

### Command Registry

- Commands and CLIs are registered declaratively via `command` specs and `registerCliSpec`.
- Commands can bind generically or per resource with override layers.
- CLI spec parsing understands operands, options, and flags with rich metadata [typescript/packages/core/src/commands/spec/index.ts:18]().

Sources: [typescript/packages/core/src/shell/types.ts:57-162](), [typescript/packages/core/src/commands/spec/index.ts:10-18](), [typescript/packages/core/src/index.ts:40-48]()

---

## Cache & Snapshot Infrastructure

### Snapshot and Drift Management

Mirage's snapshot functionality serializes the entire workspace state, including mounted resources and session states. It tracks fingerprints and revisions to detect drift in remote backends [typescript/packages/core/src/workspace/snapshot/state.ts:10-80]().

- `ContentDriftError` signals when snapshot versus live state diverges unexpectedly.
- `ConsistencyPolicy` governs cache update semantics: `LAZY` vs `ALWAYS` [typescript/packages/core/src/types.ts:120-160]().

### Cache Layers

Two cache layers exist:

- **Index Cache:** Caches directory listings and metadata, pluggable with RAM or Redis backends.
- **File Cache:** Caches file content bytes, often used with remote stores like S3.

Sources: [typescript/packages/core/src/workspace/snapshot/state.ts:10-80](), [typescript/packages/core/src/types.ts:120-160](), [typescript/packages/core/src/cache/index/ram.ts:10-95]()

---

## API Client Utilities

The package includes an HTTP client with robust retry, error handling, and backoff logic for integration with remote APIs [typescript/packages/core/src/core/api/client.ts:10-175]().

Key features:

- Typed retry policies with max retry counts and delay sources (`header` or `body`).
- Supports byte-range requests with trimming logic.
- Async errors are normalized using a customizable error mapping function.
- Convenient abstractions for JSON, text, bytes, or raw response modes.

This client underpins higher-level API integrations in other Mirage packages.

Sources: [typescript/packages/core/src/core/api/client.ts:10-175]()

---

## Summary Table of Key Classes and Types

| Name               | Description                                              | Location                                         |
| ------------------ | -------------------------------------------------------- | ------------------------------------------------|
| `Workspace`        | Central kernel for mounts, session, cache, jobs.         | `workspace/workspace/workspace.ts` [84-236]()   |
| `Resource`         | Base resource interface with snapshot and ops methods.   | `resource/base.ts` [60-150]()                     |
| `RAMResource`      | In-memory filesystem resource implementation.             | `resource/ram/ram.ts` [50-150]()                  |
| `DevResource`      | Development device resource with synthetic files.         | `resource/dev/dev.ts` [22-78]()                   |
| `OpsRegistry`      | Dispatches filesystem ops to correct resource.            | `ops/registry.ts` [15-65]()                        |
| `ShellParser`      | Parser for bash shell scripts using tree-sitter.          | `shell/types.ts` [57-162]()                        |
| `CommandSpec`      | Typed command specification and CLI parsing support.      | `commands/spec/index.ts` [10-130]()               |
| `PathSpec`         | Container for virtual and resource-relative paths.        | `types.ts` [182-200]()                             |
| `ContentDriftError`| Error for snapshot drift detection.                        | `workspace/snapshot/drift.ts` [10-95]()           |
| `apiRequest`       | Robust fetch API client with retries and error mapping.   | `core/api/client.ts` [10-175]()                    |
| `ConsistencyPolicy`| Enum controlling caching behavior (e.g., LAZY/ALWAYS).    | `types.ts` [120-160]()                             |

---

## Bridging Natural Language Concepts to Code Entities

### Diagram 1: Concept of Mirage Core Components to Code Entities

```mermaid
graph TD
    NL1["Workspace (shared kernel)"] --> TS1["class Workspace (workspace/workspace/workspace.ts)"]
    NL2["Resource (VFS backend)"] --> TS2["interface Resource (resource/base.ts)"]
    NL3["In-memory store"] --> TS3["class RAMResource (resource/ram/ram.ts)"]
    NL4["Operation dispatch"] --> TS4["class OpsRegistry (ops/registry.ts)"]
    NL5["Shell parsing"] --> TS5["NodeType enum (shell/types.ts)"]
    NL6["Command registry"] --> TS6["command specs (commands/spec/index.ts)"]
    NL7["Session state"] --> TS7["SessionStore (workspace/session/store.ts)"]
```

### Diagram 2: Command Execution Data Flow from Natural Language to Code

```mermaid
sequenceDiagram
    participant Agent as "Agent / CLI"
    participant WS as "Workspace (Workspace.ts)"
    participant SP as "ShellParser (shell/parser)"
    participant MR as "MountRegistry (workspace/workspace)"
    participant OR as "OpsRegistry (ops/registry.ts)"
    participant RES as "Resource (RAMResource, DevResource, etc.)"

    Agent->>WS: "execute(command string)"
    WS->>SP: "parse"
    SP-->>WS: "AST"
    WS->>MR: "resolve PathSpec"
    WS->>OR: "dispatch ops"
    OR->>RES: "backend operations (stat, read, write)"
    RES-->>OR: "results"
    OR-->>WS: "op results"
    WS-->>Agent: "command results"
```

---

## Summary

The `@struktoai/mirage-core` package provides essential building blocks enabling Mirage’s flexible, runtime-agnostic virtual filesystem and execution environment. It includes the core `Workspace` kernel that manages mounts, sessions, and command dispatch. Resource interfaces and reference implementations (such as `RAMResource`) define backend capabilities. The ops registry directs file operations in a consistent manner using `PathSpec`-based resolution. Shell parsing and command registries handle user interaction layers. Snapshot and caching subsystems ensure state portability and efficiency. Finally, the built-in API client supports integration with external services.

This foundation supports both the Python and TypeScript layers of Mirage, allowing seamless parity and extensibility across multiple runtime environments.

---

## Sources

- [typescript/packages/core/src/index.ts:13-114]()
- [typescript/packages/core/src/workspace/workspace/workspace.ts:84-236]()
- [typescript/packages/core/src/ops/registry.ts:15-65]()
- [typescript/packages/core/src/resource/base.ts:60-150]()
- [typescript/packages/core/src/resource/ram/ram.ts:50-150]()
- [typescript/packages/core/src/resource/dev/dev.ts:20-56]()
- [typescript/packages/core/src/types.ts:180-200]()
- [typescript/packages/core/src/shell/types.ts:57-162]()
- [typescript/packages/core/src/commands/spec/index.ts:10-18]()
- [typescript/packages/core/src/workspace/snapshot/drift.ts:10-95]()
- [typescript/packages/core/src/core/api/client.ts:10-175]()

---

# Page: @struktoai/mirage-node & @struktoai/mirage-browser

# @struktoai/mirage-node & @struktoai/mirage-browser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/setup/runtime/sandbox/e2b.mdx](docs/home/setup/runtime/sandbox/e2b.mdx)
- [docs/images/daytona-logo.svg](docs/images/daytona-logo.svg)
- [docs/images/docker-logo.svg](docs/images/docker-logo.svg)
- [docs/images/e2b-logo.svg](docs/images/e2b-logo.svg)
- [docs/python/runtime/sandbox/daytona.mdx](docs/python/runtime/sandbox/daytona.mdx)
- [docs/python/runtime/sandbox/docker.mdx](docs/python/runtime/sandbox/docker.mdx)
- [docs/python/runtime/sandbox/e2b.mdx](docs/python/runtime/sandbox/e2b.mdx)
- [docs/python/runtime/sandbox/sandlock.mdx](docs/python/runtime/sandbox/sandlock.mdx)
- [docs/python/runtime/sandbox/smolvm.mdx](docs/python/runtime/sandbox/smolvm.mdx)
- [docs/typescript/runtime/sandbox/e2b.mdx](docs/typescript/runtime/sandbox/e2b.mdx)
- [integ/fixtures/runtime/e2b_browser.ts](integ/fixtures/runtime/e2b_browser.ts)
- [integ/runtime/e2b.ts](integ/runtime/e2b.ts)
- [python/mirage/workspace/fuse.py](python/mirage/workspace/fuse.py)
- [python/tests/workspace/test_fuse.py](python/tests/workspace/test_fuse.py)
- [typescript/packages/browser/src/core/opfs/find.ts](typescript/packages/browser/src/core/opfs/find.ts)
- [typescript/packages/browser/src/index.test.ts](typescript/packages/browser/src/index.test.ts)
- [typescript/packages/browser/src/index.ts](typescript/packages/browser/src/index.ts)
- [typescript/packages/core/src/core/ram/find.ts](typescript/packages/core/src/core/ram/find.ts)
- [typescript/packages/core/src/core/s3/find.ts](typescript/packages/core/src/core/s3/find.ts)
- [typescript/packages/core/src/utils/optional_peer.test.ts](typescript/packages/core/src/utils/optional_peer.test.ts)
- [typescript/packages/core/src/utils/optional_peer.ts](typescript/packages/core/src/utils/optional_peer.ts)
- [typescript/packages/node/src/core/disk/find.ts](typescript/packages/node/src/core/disk/find.ts)
- [typescript/packages/node/src/core/ssh/find.test.ts](typescript/packages/node/src/core/ssh/find.test.ts)
- [typescript/packages/node/src/core/ssh/find.ts](typescript/packages/node/src/core/ssh/find.ts)
- [typescript/packages/node/src/fuse/mount.test.ts](typescript/packages/node/src/fuse/mount.test.ts)
- [typescript/packages/node/src/fuse/mount.ts](typescript/packages/node/src/fuse/mount.ts)
- [typescript/packages/node/src/index.ts](typescript/packages/node/src/index.ts)
- [typescript/packages/node/src/workspace/fuse.test.ts](typescript/packages/node/src/workspace/fuse.test.ts)
- [typescript/packages/node/src/workspace/fuse.ts](typescript/packages/node/src/workspace/fuse.ts)

</details>



This section documents the implementation and runtime specifics of the TypeScript Mirage SDK platform packages: `@struktoai/mirage-node` and `@struktoai/mirage-browser`. These packages extend the `@struktoai/mirage-core` primitives with environment-specific resources, filesystem integration, caching strategies, and runtime bindings to enable Mirage's unified virtual filesystem across Node.js and browser environments.

---

## @struktoai/mirage-node

The Node.js package is the full-featured Mirage environment designed for server-side, CLI, and desktop use cases. It builds on `mirage-core` by integrating native OS resources and providing bridge layers such as FUSE for native filesystem access and seamless tooling integration.

### Key Features and Components

- **Full Resource Set**  
  Provides native resource implementations including:
  - `DiskResource`: native filesystem access on the host machine  
  - `RedisResource`: Redis-backed remote filesystem and cache  
  - Cloud and storage backends: S3, GCS, R2, OCI, Supabase, HuggingFace, Databricks, and more  
  All are imported and re-exported extensively, enabling rich composability out of the box [typescript/packages/node/src/index.ts:18-170]().
  
- **FUSE Integration**  
  Exposes Mirage virtual filesystems as OS-native mounts via [`FuseManager`](typescript/packages/node/src/workspace/fuse.ts) and supporting modules. Uses the `@zkochan/fuse-native` native binding (optional peer dependency) to implement FUSE operations. This enables standard OS tooling (`ls`, `cat`, editors, IDEs) to directly operate on Mirage workspaces [typescript/packages/node/src/fuse/mount.ts:129-147](), [typescript/packages/node/src/workspace/fuse.ts:29-123]().

- **fs_monkey Shim**  
  Provides a native shim patch `patchNodeFs` that monkey-patches Node’s `fs` module to redirect `fs` calls into virtual Mirage workspaces. This allows existing Node.js code expecting local filesystems to transparently operate on Mirage [typescript/packages/node/src/index.ts:46-46]().

- **Redis Cache & Session Stores**  
  Implements Redis-based persistent indexed caches, file byte caches, and session stores to support multi-process cache coherence and workspace durability [typescript/packages/node/src/index.ts:26-45]().

- **Workspace and Mount Enhancements**  
  Augments workspace with Node.js-specific options (`NodeWorkspaceOptions`) and enhances mount specifications for complex backend routing including session scoping and mountpoint management [typescript/packages/node/src/index.ts:15-17]().

---

### FUSE Data Flow in Node.js

```mermaid
graph TD
    subgraph "Host_OS"
        OS_Process["OS Process (e.g. 'ls', 'cat')"]
        Kernel_FUSE["FUSE Kernel Module"]
    end

    subgraph "Node.js_Runtime (@struktoai/mirage-node)"
        MirageFS["MirageFS (FUSE Filesystem Interface)"]
        WorkspaceCore["Workspace (core mounting, dispatch)"]
        OpsRegistry["OpsRegistry (operation dispatch)"]
    end

    subgraph "Resource_Backends"
        DiskRes["DiskResource"]
        RedisRes["RedisResource"]
        S3Res["S3Resource"]
        OtherRes["Other (GCS, HF, etc.)"]
    end

    OS_Process -->|syscall| Kernel_FUSE
    Kernel_FUSE -->|FUSE Requests| MirageFS
    MirageFS -->|calls| WorkspaceCore
    WorkspaceCore -->|dispatch| OpsRegistry
    OpsRegistry -->|filesystem IO| DiskRes & RedisRes & S3Res & OtherRes
```

This diagram traces how native OS processes interact with Mirage resources through the FUSE interface, enabling transparent access to complex virtualized resources in Node.js.

---

### Core Classes and Exports

| Entity | Description |
|---------|-------------|
| `Workspace` | Node.js workspace implementation with mounting and session integration [src/index.ts:16]() |
| `DiskResource` | Host local disk resource allowing native file operations [src/index.ts:19-22]() |
| `FuseManager` | Manages live FUSE mounts and lifecycle [src/workspace/fuse.ts:29-123]() |
| `patchNodeFs` | Patches Node’s native `fs` with Mirage hooks [src/index.ts:46]() |
| `RedisResource` | Redis backend resource [src/index.ts:47-51]() |
| `RedisFileCacheStore` | Redis byte cache support [src/index.ts:62-62]() |
| `RedisSessionStore` | Redis provider for session state [src/index.ts:35-35]() |

---

### Lifecycle and Mount Management

The Node.js `FuseManager` class handles FUSE mounting and cleanup robustly:

- If a custom permanent mountpoint is provided, `FuseManager` mounts there and will unmount but not delete the directory on shutdown.  
- If no mountpoint is provided, it creates a temporary directory for the mount and cleans it up on unmount.  
- It supports multiple kernel backends, e.g., FUSE and macOS FSKit, including platform-specific considerations for mountpoint creation and teardown.  
- Force unmount is triggered on signals like `SIGINT` to prevent stale mount errors.  
- The implementation aligns closely with the Python FUSE manager, ensuring cross-language parity [typescript/packages/node/src/workspace/fuse.ts:29-123](), [typescript/packages/node/src/fuse/mount.ts:150-160]().

---

### Natural Language to Code Entity Mapping (@struktoai/mirage-node)

```mermaid
graph LR
    NL1["'Local Disk Access'"]
    NL2["'Persistent Redis Cache'"]
    NL3["'Native Filesystem Mount'"]
    NL4["'Filesystem Shim (fs_monkey)'"]

    CE1[DiskResource]
    CE2[RedisFileCacheStore]
    CE3[FuseManager]
    CE4[patchNodeFs]

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```
This mapping connects natural concepts to concrete Node.js code entities.

---

## @struktoai/mirage-browser

The Mirage browser package tailors the Mirage SDK for secure and sandboxed web environments, focusing on browser-compatible persistent storage and cloud-bound resources without native Node.js features like FUSE or Redis.

### Key Features and Components

- **OPFSResource: Origin Private File System**  
  Implements persistent browser storage using new web platform APIs (File System Access API via OPFS). This resource enables Mirage workspaces to have durable storage within browser contexts [typescript/packages/browser/src/index.ts:23-30]().
  
- **Browser-Safe Cloud Resources**  
  Provides resources for S3, GCS, R2, OCI, Supabase, MinIO, SeaweedFS, Ceph, Wasabi, Backblaze, DigitalOcean, Tencent, Aliyun, Scaleway, QingStor, Slack, Discord, and more—all designed to work safely within the browser's network and security boundaries [typescript/packages/browser/src/index.ts:32-175]().
  
- **Database Drivers with HTTP/WebSocket Backends**  
  Includes browser-tailored database access layers like Neon Postgres (`NeonPgDriver`) and HTTP-driven MongoDB (`HttpMongoDriver`) allowing remote queries without native bindings [typescript/packages/browser/src/index.ts:178-181]().

- **API Clients Generation & Prompts**  
  The browser package includes typed API clients auto-generated for specific cloud resources, along with prompts and command helpers adapted for browser contexts.

- **Workspace**  
  The Workspace implementation coordinates mounting of browser-safe resources and manages browser runtime limits, including Origin-bound storage and run configuration [typescript/packages/browser/src/index.ts:22]().

---

### Browser Find Implementation (Example)

Search operations like `find()` are implemented using async iteration over `FileSystemDirectoryHandle` and perform filters on name, type, size, and modification time within the OPFS sandbox. This ensures compliance with the browser's sandbox while mimicking UNIX-like find semantics. The logic walks directories recursively, applying predicates, and respects the OPFS directory handles and their asynchronous enumeration [typescript/packages/browser/src/core/opfs/find.ts:50-198]().

---

### Natural Language to Code Entity Mapping (@struktoai/mirage-browser)

```mermaid
graph LR
    NL1["'Browser Persistent Storage'"]
    NL2["'Cloud File Storage'"]
    NL3["'Browser-compatible DB Clients'"]

    CE1[OPFSResource]
    CE2[S3Resource (Browser)]
    CE3[NeonPgDriver & HttpMongoDriver]
    
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```
This diagram maps high-level browser concepts to package API components.

---

## Resource Availability and Feature Matrix

| Feature / Resource       | `@struktoai/mirage-node`                           | `@struktoai/mirage-browser`                   |
|-------------------------|---------------------------------------------------|-----------------------------------------------|
| Disk Access             | Native with `DiskResource`                         | Browser sandbox OPFS via `OPFSResource`       |
| FUSE Integration        | Yes, via `FuseManager` using `@zkochan/fuse-native` | No                                            |
| Redis Backends          | Full support with `RedisResource` & caches        | No                                            |
| Object Storage Support  | Full (S3, GCS, R2, OCI, Supabase, HuggingFace, etc.) | Select suite optimized for browser network    |
| Database Support        | Native Postgres (`pg`), MongoDB (native drivers)  | Browser Postgres (`NeonPgDriver`), HTTP Mongo |
| `fs` Shim               | Yes, `patchNodeFs` monkey-patching Node `fs`      | No                                            |
| API Client Generation   | Comprehensive, server-side                          | Browser-safe and generated for cloud services |
| Command Runtimes        | Fully supported with Node.js native integration    | Limited; no native OS integration              |

---

## System Lifecycle and Mountpoint Management (Node.js)

The Node package provides lifecycle utilities ensuring clean mount creation and teardown:

- When using Mirage-created temporary mountpoints, the `FuseManager` removes the directory after unmount.  
- If a caller-supplied mountpoint is used, `FuseManager` only unmounts but does not delete the directory.  
- On abnormal termination (e.g., `SIGINT`), `forceUnmount` runs platform-specific commands (`diskutil` on macOS and `fusermount` on Linux) to forcibly release mounts and avoid stale mount errors.  
- These mechanisms mirror the Python package's FUSE management closely for consistent behavior across implementations [typescript/packages/node/src/workspace/fuse.ts:94-120](), [typescript/packages/node/src/fuse/mount.ts:150-160]().

---

## Summary

Both packages extend the Mirage core's architecture by providing environment-specific resource implementations and tools:

- `@struktoai/mirage-node` offers the broadest feature set, with native disk, Redis, FUSE, full caching layers, and backend resource support using Node.js capabilities and native bindings.  
- `@struktoai/mirage-browser` is a secure, sandbox-compliant package tuned for browser origin private persistent storage, cloud resource access, and generated API clients.

This layered architecture empowers Mirage to unify access to resources whether running in Node, a browser sandbox, or hybrid distributed setups.

---

# Appendix: Package Entry Points and Exports

```typescript
// From typescript/packages/node/src/index.ts
export * from '@struktoai/mirage-core'
export { Workspace, type NodeWorkspaceOptions } from './workspace.ts'
export { DiskResource, type DiskResourceOptions, type DiskResourceState } from './resource/disk/disk.ts'
export { patchNodeFs } from './fs_monkey.ts'
export { RedisResource, type RedisResourceOptions, type RedisResourceState } from './resource/redis/redis.ts'
export { FuseManager } from './workspace/fuse.ts'
// ... (plus extensive cloud and database resources)
```

```typescript
// From typescript/packages/browser/src/index.ts
export * from '@struktoai/mirage-core'
export { Workspace } from './workspace.ts'
export { OPFSResource, type OPFSResourceOptions, type OPFSResourceState } from './resource/opfs/opfs.ts'
export { S3Resource, S3_BROWSER_PROMPT, type S3ResourceState } from './resource/s3/s3.ts'
// ... (browser-tailored cloud resources, database drivers)
```

---

**Sources:**  
- [typescript/packages/node/src/index.ts:1-170]()  
- [typescript/packages/node/src/workspace/fuse.ts:29-123]()  
- [typescript/packages/node/src/fuse/mount.ts:129-160]()  
- [typescript/packages/browser/src/index.ts:1-181]()  
- [typescript/packages/browser/src/core/opfs/find.ts:50-198]()

---

# Page: @struktoai/mirage-cli & @struktoai/mirage-server

# @struktoai/mirage-cli & @struktoai/mirage-server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/auth.mdx](docs/home/auth.mdx)
- [docs/home/cli.mdx](docs/home/cli.mdx)
- [docs/typescript/server-and-cli.mdx](docs/typescript/server-and-cli.mdx)
- [integ/execute_stdin.py](integ/execute_stdin.py)
- [python/mirage/cli/README.md](python/mirage/cli/README.md)
- [python/mirage/cli/client.py](python/mirage/cli/client.py)
- [python/mirage/cli/env.py](python/mirage/cli/env.py)
- [python/mirage/cli/execute.py](python/mirage/cli/execute.py)
- [python/mirage/cli/job.py](python/mirage/cli/job.py)
- [python/mirage/cli/output.py](python/mirage/cli/output.py)
- [python/mirage/cli/workspace.py](python/mirage/cli/workspace.py)
- [python/mirage/server/app.py](python/mirage/server/app.py)
- [python/mirage/server/auth/config.py](python/mirage/server/auth/config.py)
- [python/mirage/server/clone.py](python/mirage/server/clone.py)
- [python/mirage/server/daemon.py](python/mirage/server/daemon.py)
- [python/mirage/server/env.py](python/mirage/server/env.py)
- [python/mirage/server/host_validation.py](python/mirage/server/host_validation.py)
- [python/mirage/server/host_validation_constants.py](python/mirage/server/host_validation_constants.py)
- [python/mirage/server/routers/asks.py](python/mirage/server/routers/asks.py)
- [python/mirage/server/routers/execute.py](python/mirage/server/routers/execute.py)
- [python/mirage/server/routers/versions.py](python/mirage/server/routers/versions.py)
- [python/mirage/server/routers/workspaces.py](python/mirage/server/routers/workspaces.py)
- [python/tests/cli/conftest.py](python/tests/cli/conftest.py)
- [python/tests/cli/test_cli_end_to_end.py](python/tests/cli/test_cli_end_to_end.py)
- [python/tests/cli/test_output.py](python/tests/cli/test_output.py)
- [python/tests/server/conftest.py](python/tests/server/conftest.py)
- [python/tests/server/test_asks.py](python/tests/server/test_asks.py)
- [python/tests/server/test_clone.py](python/tests/server/test_clone.py)
- [python/tests/server/test_execute_router.py](python/tests/server/test_execute_router.py)
- [python/tests/server/test_host_validation.py](python/tests/server/test_host_validation.py)
- [python/tests/server/test_versions_router.py](python/tests/server/test_versions_router.py)
- [python/tests/server/test_workspaces_router.py](python/tests/server/test_workspaces_router.py)
- [typescript/packages/cli/src/client.ts](typescript/packages/cli/src/client.ts)
- [typescript/packages/cli/src/e2e.test.ts](typescript/packages/cli/src/e2e.test.ts)
- [typescript/packages/cli/src/execute.ts](typescript/packages/cli/src/execute.ts)
- [typescript/packages/cli/src/job.ts](typescript/packages/cli/src/job.ts)
- [typescript/packages/cli/src/main.test.ts](typescript/packages/cli/src/main.test.ts)
- [typescript/packages/cli/src/output.test.ts](typescript/packages/cli/src/output.test.ts)
- [typescript/packages/cli/src/output.ts](typescript/packages/cli/src/output.ts)
- [typescript/packages/cli/src/workspace.ts](typescript/packages/cli/src/workspace.ts)
- [typescript/packages/server/src/app.ts](typescript/packages/server/src/app.ts)
- [typescript/packages/server/src/auth/config.ts](typescript/packages/server/src/auth/config.ts)
- [typescript/packages/server/src/bin/daemon.ts](typescript/packages/server/src/bin/daemon.ts)
- [typescript/packages/server/src/clone.test.ts](typescript/packages/server/src/clone.test.ts)
- [typescript/packages/server/src/clone.ts](typescript/packages/server/src/clone.ts)
- [typescript/packages/server/src/env.ts](typescript/packages/server/src/env.ts)
- [typescript/packages/server/src/host_validation.test.ts](typescript/packages/server/src/host_validation.test.ts)
- [typescript/packages/server/src/host_validation.ts](typescript/packages/server/src/host_validation.ts)
- [typescript/packages/server/src/host_validation_constants.ts](typescript/packages/server/src/host_validation_constants.ts)
- [typescript/packages/server/src/index.ts](typescript/packages/server/src/index.ts)
- [typescript/packages/server/src/routers/asks.test.ts](typescript/packages/server/src/routers/asks.test.ts)
- [typescript/packages/server/src/routers/asks.ts](typescript/packages/server/src/routers/asks.ts)
- [typescript/packages/server/src/routers/execute.test.ts](typescript/packages/server/src/routers/execute.test.ts)
- [typescript/packages/server/src/routers/execute.ts](typescript/packages/server/src/routers/execute.ts)
- [typescript/packages/server/src/routers/versions.test.ts](typescript/packages/server/src/routers/versions.test.ts)
- [typescript/packages/server/src/routers/versions.ts](typescript/packages/server/src/routers/versions.ts)
- [typescript/packages/server/src/routers/workspaces.test.ts](typescript/packages/server/src/routers/workspaces.test.ts)
- [typescript/packages/server/src/routers/workspaces.ts](typescript/packages/server/src/routers/workspaces.ts)

</details>



The `@struktoai/mirage-cli` and `@struktoai/mirage-server` packages are standalone components facilitating remote and local interaction with Mirage workspaces. The CLI package implements terminal commands that mirror the Python CLI, while the server package exposes a comprehensive REST API to manage Mirage workspaces remotely, handle versioning, command execution, and authentication.

---

## @struktoai/mirage-cli

The CLI is a user-facing package designed to provide command-line access to create, manage, execute commands inside Mirage workspaces, snapshot their state, and interact with background jobs and versioning features. It functions primarily as an HTTP client for the Mirage daemon (server), abstracting REST API calls via commands.

### Implementation and Data Flow

- The CLI uses the `makeClient` utility to build a client interface to the Mirage daemon. This client translates high-level CLI commands into HTTP requests.
- It auto-spawns the Mirage daemon on the first `workspace create` command if the daemon is not already running.
- The daemon auto-exits after an idle timeout following the deletion of the last workspace.

The CLI supports key operations including workspace lifecycle management (`create`, `list`, `get`, `delete`), command execution (`execute` with support for inline `stdin` and `--background` mode), job management (`wait`, `list`), snapshotting, restoring from snapshots, and interacting with versioning (branches, commits, diffs).

### Configuration and Authentication

- CLI settings are loaded from several sources, prioritizing environment variables over files:
  - `MIRAGE_DAEMON_URL` - base URL of the Mirage daemon.
  - `MIRAGE_TOKEN` - an authentication token for secure daemon access.
- If no token is specified explicitly, the CLI attempts to read a token from a local token file using `readTokenFile`.
- Settings are resolved in the `loadDaemonSettings` function, providing a consistent way of retrieving connection and authentication data for the CLI client.

### Key Commands and Related Files

| Command Group | Description | File References |
|---------------|-------------|-----------------|
| Workspace | Create, list, get, delete, clone, snapshot, and load Mirage workspaces. | `typescript/packages/cli/src/workspace.ts:150-280` |
| Execute | Run shell commands inside the workspace, optionally with stdin piping or in background jobs. | `typescript/packages/cli/src/execute.ts:30-58` |
| Job | Manage background jobs created by the execute command (list, wait, status). | `typescript/packages/cli/src/job.ts:25-73` |
| Version | Branching, committing, diffing workspace state versions. | `typescript/packages/cli/src/workspace.ts:225-280` |
| Settings | Load daemon-related configuration and tokens from env or files. | `typescript/packages/cli/src/settings.ts:70-94` |

---

## @struktoai/mirage-server

The server package provides the REST API backend that manages Mirage workspaces, runs commands, manages versioning state, and handles authentication for remote clients (including the CLI). The server maintains a registry of active workspace instances and exposes a set of route handlers for remote operations.

### Architecture and Components

- **Workspace Registry**: A central in-memory registry holds active workspace instances by id, allowing concurrent client requests to operate against these workspaces.
- **Fastify (TypeScript) / FastAPI (Python)** server implementation exposes HTTP endpoints under `/v1/...`.
- **Workspace State Store**: Persist workspace state typically on disk (`DiskWorkspaceStateStore`) allowing restart and snapshot/load functionality to survive daemon restarts.
- **Versioning Backend**: Implements a Git-like version store (`VersionStore`) enabling commits, branches, diffs, and checkouts of workspace states.
- **Authentication Middleware**: Supports various authentication modes (`LOCAL`, `TOKEN`, `JWT`) and integrates middleware that verifies request tokens before granting access.

### Workspace Routes & Data Flow

Requests involving workspace lifecycle (create, list, get, delete, clone, load, snapshot) are handled in routes registered by `registerWorkspacesRoutes` (TypeScript) and `workspaces.py` (Python).

Key points in request handling flow for workspace creation:

1. **POST /v1/workspaces**:  
   - Validates the incoming config (must be a mapping).  
   - Checks for existing workspace id to prevent duplicates.  
   - Loads the raw workspace configuration (`loadWorkspaceConfig`), which parses YAML and validates contents.  
   - Converts config to workspace arguments including resource instances and options (`configToWorkspaceArgs`).  
   - Constructs a new `Workspace` instance with resource mounts and options including command limits.  
   - Adds FUSE mounts where needed and registers the workspace in the registry.  

2. **GET /v1/workspaces**:  
   - Returns a list of brief workspace summaries.

3. **GET /v1/workspaces/:id**:  
   - Returns detailed info on a workspace instance, optionally including internals for verbose mode.

4. **DELETE /v1/workspaces/:id**:  
   - Removes a workspace instance from the registry and closes resources.

5. **POST /v1/workspaces/:id/clone**:  
   - Creates a deep clone of an existing workspace, optionally with override resource configs.

6. **POST /v1/workspaces/load**:  
   - Loads a workspace snapshot (tarball) from disk and creates a running instance from the state and configuration file.

7. **POST /v1/workspaces/:id/snapshot**:  
   - Snapshots the workspace state to a tarball with redacted secrets, storing it on disk.

### Command Execution Routes

- The `/v1/workspaces/:wsId/execute` endpoint processes requests to run shell commands inside the workspace:
  - Supports synchronous and asynchronous (background) execution.
  - Accepts command line, optional session id, agent id, working directory, runtime override, base64 or multipart stdin input.
  - Returns structured JSON I/O results with stdout/stderr, exit codes, or job identifiers.
  - Submits jobs to an internal `JobTable`, which manages asynchronous command execution and completion.

### Versioning Routes

Via `/v1/workspaces/:id/commit`, `/branch`, `/diff`, `/checkout`, and `/clone` routes, the server exposes a Git-like versioning interface on workspaces:

- Commits the current workspace state to a version store with messages and branches.
- Lists versions (commit logs) and branches.
- Creates new branches or checks out existing versions.
- Produces diffs between versions or between live workspace and a specific version.

### Authentication Middleware

- Configured via environment variables or explicit options exposing `AuthMode` enumerations.
- Supports local, token-based, or JWT-based auth.
- Validates incoming requests for a proper bearer token.
- JWT verification errors are wrapped in `JWTVerificationError`.
- Middleware setup is done via `registerAuth`.

---

## Data Flow Diagrams

### CLI to Server Request Flow
```mermaid
graph TD
  subgraph CLI
    CLI_Workspace[workspace.ts commands]
    CLI_Execute[execute.ts command]
    CLI_Job[job.ts command]
    CLI_Version[workspace.ts versioning commands]
  end

  subgraph Server
    Server_HTTP[Fastify/FastAPI HTTP Server]
    WorkspaceRegistry["WorkspaceRegistry"]
    WorkspaceInstance["Workspace Instance (Workspace)"]
    VersionStore["VersionStore (git-like)"]
    JobTable["JobTable (async commands)"]
    AuthMiddleware["Auth Middleware"]
  end

  CLI_Workspace -->|REST: POST /v1/workspaces, GET, DELETE| Server_HTTP
  CLI_Execute -->|REST: POST /v1/workspaces/:wsId/execute| Server_HTTP
  CLI_Job -->|REST: GET /v1/jobs| Server_HTTP
  CLI_Version -->|REST: POST /v1/workspaces/:id/commit etc.| Server_HTTP

  Server_HTTP --> WorkspaceRegistry
  WorkspaceRegistry --> WorkspaceInstance
  WorkspaceInstance --> VersionStore
  WorkspaceInstance --> JobTable

  Server_HTTP --> AuthMiddleware
```

### Natural Language Commands to Code Entities Bridging

```mermaid
graph TB
  NL_Space[/"Natural Language Space"/]
  CE_Space[/"Code Entity Space"/]

  NL_Space -->|create workspace| TS_WS_CREATE["typescript/packages/server/src/routers/workspaces.ts:73-147"]
  NL_Space -->|execute command| TS_EXECUTE["typescript/packages/server/src/routers/execute.ts:75-123"]
  NL_Space -->|commit version| TS_VERSIONS["typescript/packages/server/src/routers/versions.ts:86-184"]

  TS_WS_CREATE --> WorkspaceClass["Workspace class (@struktoai/mirage-node)"]
  TS_EXECUTE --> JobTableClass["JobTable (job management)"]
  TS_VERSIONS --> VersionStoreClass["VersionStore (version backend)"]

  WorkspaceClass --> ResourceMounts["Mounts and Resources"]
  JobTableClass --> AsyncJobExecution["Asynchronous jobs management"]
  VersionStoreClass --> GitLikeVersioning["Git-like workspace version store"]
```

**Sources:**
- [typescript/packages/cli/src/workspace.ts:150-280]()
- [typescript/packages/cli/src/execute.ts:30-58]()
- [typescript/packages/cli/src/settings.ts:70-94]()
- [typescript/packages/server/src/routers/workspaces.ts:1-166]()
- [typescript/packages/server/src/routers/execute.ts:1-123]()
- [typescript/packages/server/src/routers/versions.ts:1-184]()
- [python/mirage/server/routers/workspaces.py:1-150]()
- [python/mirage/server/routers/versions.py:1-158]()

---

## Snapshot and Restore Workflow

Mirage workspaces maintain complex state including mounts, sessions, histories, and node metadata, which can be serialized into a `WorkspaceStateDict`. This state can be saved into tarball snapshots or committed to the versioning backend. The server routes expose snapshotting and restore operations.

- Snapshotting (`/v1/workspaces/:id/snapshot`) serializes workspace state to disk, redacting secrets.
- Loading (`/v1/workspaces/load`) restores a workspace from a snapshot tarball and configuration file.
- Internally, state includes mounts (with resource classpaths and internal state), sessions (cwd, env, mount overrides), history, and VFS node metadata.

---

## Testing and Validation

Extensive end-to-end and integration tests cover the CLI and server interaction:

- CLI end-to-end tests invoke the CLI binary to:
  - Create/list/get/delete workspaces.
  - Create/execute commands with stdin piping and background jobs.
  - Snapshot and restore workspace state.
  - Clone workspaces and handle explicit IDs.
- Server tests use Fastify inject or FastAPI test clients to verify workspace lifecycle, command execution, versioning, and error cases including secret resolution errors and rate limiting.

---

This combination of CLI and server packages forms the interactive and automation layer of Mirage for managing complex virtual filesystems and AI-driven workspace automation.

---

**Additional Sources:**

- [typescript/packages/cli/src/e2e.test.ts:1-130]()
- [python/tests/cli/test_cli_end_to_end.py:1-204]()
- [python/tests/server/test_workspaces_router.py:1-191]()
- [typescript/packages/server/src/routers/workspaces.test.ts:1-188]()
- [typescript/packages/server/src/routers/execute.test.ts:1-173]()

---

# Page: @struktoai/mirage-dsh (DeepSeek Harness)

# @struktoai/mirage-dsh (DeepSeek Harness)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/typescript/agents/dsh.mdx](docs/typescript/agents/dsh.mdx)
- [examples/typescript/dsh/dsh.ts](examples/typescript/dsh/dsh.ts)
- [examples/typescript/package.json](examples/typescript/package.json)
- [integ/package.json](integ/package.json)
- [integ/session/commands/script.json](integ/session/commands/script.json)
- [python/pyproject.toml](python/pyproject.toml)
- [python/tests/policy/test_profile.py](python/tests/policy/test_profile.py)
- [python/uv.lock](python/uv.lock)
- [typescript/package.json](typescript/package.json)
- [typescript/packages/agents/package.json](typescript/packages/agents/package.json)
- [typescript/packages/browser/package.json](typescript/packages/browser/package.json)
- [typescript/packages/cli/package.json](typescript/packages/cli/package.json)
- [typescript/packages/core/package.json](typescript/packages/core/package.json)
- [typescript/packages/dsh/cordis.patch.yml](typescript/packages/dsh/cordis.patch.yml)
- [typescript/packages/dsh/package.json](typescript/packages/dsh/package.json)
- [typescript/packages/dsh/src/approval.test.ts](typescript/packages/dsh/src/approval.test.ts)
- [typescript/packages/dsh/src/approval.ts](typescript/packages/dsh/src/approval.ts)
- [typescript/packages/dsh/src/errors.test.ts](typescript/packages/dsh/src/errors.test.ts)
- [typescript/packages/dsh/src/errors.ts](typescript/packages/dsh/src/errors.ts)
- [typescript/packages/dsh/src/fs.test.ts](typescript/packages/dsh/src/fs.test.ts)
- [typescript/packages/dsh/src/fs.ts](typescript/packages/dsh/src/fs.ts)
- [typescript/packages/dsh/src/index.ts](typescript/packages/dsh/src/index.ts)
- [typescript/packages/dsh/src/integration.test.ts](typescript/packages/dsh/src/integration.test.ts)
- [typescript/packages/dsh/src/service.test.ts](typescript/packages/dsh/src/service.test.ts)
- [typescript/packages/dsh/src/service.ts](typescript/packages/dsh/src/service.ts)
- [typescript/packages/dsh/src/shell.test.ts](typescript/packages/dsh/src/shell.test.ts)
- [typescript/packages/dsh/src/shell.ts](typescript/packages/dsh/src/shell.ts)
- [typescript/packages/dsh/src/spill-store.test.ts](typescript/packages/dsh/src/spill-store.test.ts)
- [typescript/packages/dsh/src/spill-store.ts](typescript/packages/dsh/src/spill-store.ts)
- [typescript/packages/dsh/src/spill.test.ts](typescript/packages/dsh/src/spill.test.ts)
- [typescript/packages/dsh/src/spill.ts](typescript/packages/dsh/src/spill.ts)
- [typescript/packages/dsh/tsup.config.ts](typescript/packages/dsh/tsup.config.ts)
- [typescript/packages/node/package.json](typescript/packages/node/package.json)
- [typescript/packages/opencode/package.json](typescript/packages/opencode/package.json)
- [typescript/packages/server/package.json](typescript/packages/server/package.json)
- [typescript/pnpm-lock.yaml](typescript/pnpm-lock.yaml)

</details>



The `@struktoai/mirage-dsh` package provides a plugin integration for DeepSeek Harness (`dsh`) using the Cordis framework. It exposes Mirage as both the filesystem (`ctx.fs`) and shell execution environment (`ctx.shell`) within the harness, enabling arbitrary Mirage-mounted resources such as S3, Slack, Redis, GitHub, and others to be manipulated through dsh’s unified file and bash tool interfaces. This integration supports robust sandboxing, approvals, and streaming spill handling to manage large outputs consistently within the Mirage workspace.

---

## System Architecture & Cordis Integration

Mirage-dsh consists of four primary Cordis plugins that collectively bridge Mirage’s `Workspace` abstraction to the DeepSeek Harness capability seams:

- **MirageService:** Owns and manages the Mirage `Workspace` lifecycle, either wrapping an existing instance or constructing a new one declaratively from Cordis config.
- **MirageFileSystem:** Implements dsh’s `FileSystem` interface, mapping filesystem operations to Mirage’s `Ops`.
- **MirageShellExecutor:** Implements dsh’s `ShellExecutor` interface, translating dsh bash tool requests into Mirage workspace command executions, with support for session binding and sandbox policies.
- **MirageSpillStore:** Captures large command output spills and persists them into the Mirage workspace for recoverability by the harness or agent.

These plugins together unify Mirage’s virtual filesystem and execution model into the dsh agent harness environment, ensuring smooth and secure tooling over multi-mount data worlds.

### Plugin Relationship Diagram: Mirage-Dsh Cordis Context

```mermaid
graph TD
    subgraph "Cordis Context (ctx)"
        MS["MirageService<br/>(ctx.mirage)"]
        MFS["MirageFileSystem<br/>(ctx.fs)"]
        MSE["MirageShellExecutor<br/>(ctx.shell)"]
        MSS["MirageSpillStore<br/>(ctx.spill)"]
    end

    subgraph "Mirage Core / Node"
        WS["Workspace"]
        OPS["Ops Facade"]
        EXE["WorkspaceRunner"]
    end

    subgraph "DeepSeek Harness"
        DFS["@deepseek-ai/dsh-fs"]
        DSHS["@deepseek-ai/dsh-shell"]
        DS["@deepseek-ai/dsh-spill"]
    end

    MS -- "owns & manages" --> WS
    MFS -- "implements" --> DFS
    MFS -- "calls" --> OPS
    MSE -- "implements" --> DSHS
    MSE -- "calls" --> EXE
    MSS -- "implements" --> DS
    MSS -- "calls" --> WS

    MFS -- "injects" --> MS
    MSE -- "injects" --> MS
    MSS -- "injects" --> MS
```

**Explanation:**  
- `MirageService` owns the centralized workspace.  
- `MirageFileSystem` connects dsh's filesystem API to Mirage ops.  
- `MirageShellExecutor` handles bash shell execution routed to Mirage.  
- `MirageSpillStore` manages large result spill persistence into Mirage’s VFS.  

Sources:  
[typescript/packages/dsh/src/service.ts:113-115](),  
[typescript/packages/dsh/src/fs.ts:112-130](),  
[typescript/packages/dsh/src/shell.ts:200-220](),  
[typescript/packages/dsh/src/spill.ts:70-140](),  
[docs/typescript/agents/dsh.mdx:15-50]()

---

## MirageService

`MirageService` is the Cordis plugin responsible for managing the lifecycle and configuration of a Mirage `Workspace` instance, which serves as the core virtual filesystem and command execution environment.

### Key Features

- **Workspace Construction:**  
  If Cordis config supplies a `mounts` object (mapping paths to `[Resource, MountMode]` tuples), `MirageService` will create a new `Workspace` instance internally [typescript/packages/dsh/src/service.ts:28-44]().  
  It also accepts an existing `workspace` instance to adopt and expose.

- **Declarative Mount Configuration:**  
  Supports a YAML-friendly declarative object type `MirageMountBlock` to register resources by string name (e.g., `ram`, `s3`, etc.) and associated mounting modes, enabling easy embedment in Cordis profiles `cordis.patch.yml` [typescript/packages/dsh/src/service.ts:25-50]().

- **Lifecycle Management:**  
  When instantiated with mounts, the service will also gracefully close the workspace when the plugin unloads, preventing resource leaks [typescript/packages/dsh/src/service.ts:140-145]().

- **Sandbox Confinement Detection:**  
  The `vfsOnly` boolean getter detects if all registered runtimes in the workspace are confined to Mirage’s virtual filesystem (`reach === 'vfs'`). This is used to advertise the `workspace-write` sandbox capability to DeepSeek Harness, allowing dsh to compose permission presets effectively [typescript/packages/dsh/src/service.ts:187-198]().

---

### MirageService Component Diagram

```mermaid
graph LR
    MS["MirageService"]
    WS["Workspace"]
    Mounts["Mounts Config"]
    Resources["Resources"]
    Runtimes["Runtimes"]
    Lifecycle["Manage Lifecycle"]

    Mounts --> MS
    MS -- "instantiates" --> WS
    Resources --> Mounts
    Runtimes --> MS
    MS --> Lifecycle
    Lifecycle --> WS
```

Sources:  
[typescript/packages/dsh/src/service.ts:20-90, 130-150, 180-200](),  
[typescript/packages/dsh/cordis.patch.yml:59-70]()

---

## MirageFileSystem (ctx.fs)

`MirageFileSystem` implements the `FileSystem` interface required by `@deepseek-ai/dsh-fs`. It translates dsh filesystem abstraction calls (`readFile`, `writeFile`, `stat`, `readDir`, `editText`, etc.) into Mirage filesystem operations via the Mirages Ops API.

### Core Responsibilities

- **Path Resolution (`resolve(target)`):**  
  Resolves dsh paths and namespace symlinks to canonical Mirage `FsTargetKey` handles, using the configured `cwd` as the base for relative paths [typescript/packages/dsh/src/fs.ts:220-240]().

- **Version Token Generation (`versionOf(target)`):**  
  Computes stable `FsVersion` markers used for stale-write detection and optimistic concurrency control. The implementation considers file fingerprints (checksum), revision IDs, or fallback to modification time plus file size [typescript/packages/dsh/src/fs.ts:55-80]().

- **Strict Text Encoding (`decodeStrictText(bytes)`):**  
  Implements DSH-specific semantics by refusing any file content containing NUL bytes or invalid UTF-8 sequences, returning `FS_NOT_TEXT` to indicate non-text content [typescript/packages/dsh/src/text.ts:20-90]().

- **Atomic Concurrent Editing (`editText(target, edit)`):**  
  Uses a per-target locking mechanism to serialize read-guard-write cycles, ensuring that multiple concurrent edits to the same file do not conflict or produce race conditions [typescript/packages/dsh/src/fs.ts:390-420]().

- **Additional Features:**  
  Supports `createReadStream` and `createWriteStream` via Mirage ops, integration for directory listing, removal, renaming, and symlink resolution.

---

### Data Flow in MirageFileSystem

```mermaid
sequenceDiagram
    participant DSH_FS as dsh FileSystem
    participant MFS as MirageFileSystem
    participant OPS as Mirage Ops Facade
    participant WS as Workspace VFS

    DSH_FS->>MFS: readFile(target)
    MFS->>OPS: readFile(resolve(target))
    OPS->>WS: access VFS file bytes
    WS-->>OPS: bytes
    OPS-->>MFS: bytes
    MFS-->>DSH_FS: bytes or FS_NOT_TEXT

    DSH_FS->>MFS: editText(target, edit)
    MFS->>MFS: Lock(target)
    MFS->>OPS: readFile(resolve(target))
    OPS-->>MFS: current bytes
    MFS->>MFS: applyTextEdit(edit)
    MFS->>OPS: writeFile(new bytes)
    MFS->>MFS: Release Lock
    MFS-->>DSH_FS: new version token
```

Sources:  
[typescript/packages/dsh/src/fs.ts:50-130, 350-420](),  
[typescript/packages/dsh/src/text.ts:20-90]()

---

## MirageShellExecutor (ctx.shell)

`MirageShellExecutor` provides the `ShellExecutor` interface implementation for dsh’s bash execution model. It converts dsh shell execution requests into sandboxed Mirage workspace command runs.

### Detailed Functionality

- **One-shot vs Persistent Sessions:**  
  By default, each dsh bash call is a one-shot invocation with clean environment and state.  
  When constructed with a `sessionId`, `MirageShellExecutor` binds to a Mirage workspace session that preserves the working directory, environment variables, exported functions, and command state across calls [typescript/packages/dsh/src/shell.ts:80-120]().

- **Workspace Command Execution:**  
  Uses the `WorkspaceRunner` to execute shell commands inside Mirage’s VFS.  
  Supports environment variable injection (`DSH_*`), working directory normalization ignoring host-local paths, and command dispatch with cancellation and timeouts [typescript/packages/dsh/src/shell.ts:210-260]().

- **Sandbox Policy Enforcement:**  
  Evaluates and enforces the sandbox `SandboxPolicy` configured per exec request.  
  Under read-only policies, forks a temporary session with mount grants trimmed to read-only, excluding special `/dev` sinks like `/dev/null`. This prevents write operations leaking outside allowed mounts from within the shell [typescript/packages/dsh/src/shell.ts:50-80,180-210]().

- **Output Streaming & Spill Handling:**  
  Manages the streaming output (`stdout` and `stderr`) with a `TailBuffer` to collect deltas.  
  If output surpasses the configured delta budget, triggers a `SpillSink` that captures the full output into workspace-mounted spill files (e.g., `/tmp/dsh-spill/job.stdout`) ensuring large results remain accessible [typescript/packages/dsh/src/shell.ts:270-320](), [typescript/packages/dsh/src/spill.ts:70-140]().

---

### Shell Execution Data Flow

```mermaid
sequenceDiagram
    participant DSH as dsh Harness
    participant MSE as MirageShellExecutor
    participant WS as Mirage Workspace
    participant SS as SpillSink (MirageSpillStore)

    DSH->>MSE: run(ShellExecSpec)
    MSE->>MSE: injectManagedEnv(DSH_*)
    MSE->>MSE: resolve workdir (ignore host paths)
    MSE->>WS: execute(command, options)
    WS-->>MSE: stream(ConsoleChunks)
    loop HandleStream
        MSE->>MSE: TailBuffer.collect(chunk)
        alt OutputExceedsDeltaBudget
            MSE->>SS: spillStart()
            SS->>WS: spillWrite(.stdout / .stderr)
        end
    end
    WS-->>MSE: ExecuteResult
    MSE->>DSH: ShellRunResult with sandbox info & spill references
```

Sources:  
[typescript/packages/dsh/src/shell.ts:200-300,410-460](),  
[typescript/packages/dsh/src/spill.ts:60-140]()

---

## MirageSpillStore

`MirageSpillStore` is responsible for managing large output spills originating from shell executions or file operations. It provides the capability to persist oversized tool outputs transparently into the virtual filesystem, enhancing recoverability.

- **Spill Location:**  
  Defaults to `/tmp/dsh-spill` inside the Mirage workspace; configurable via `spillDir` option [docs/typescript/agents/dsh.mdx:43-46](), [typescript/packages/dsh/src/spill.ts:10-50]().

- **API:**  
  Supports starting a spill write session and writing chunked streams into spill files referenced by paths within the workspace.

- **Integration:**  
  `MirageShellExecutor` invokes SpillStore when command output size exceeds predefined `stdoutMaxBytes` threshold, replacing inline output with a locator path accessible inside the Mirage VFS [typescript/packages/dsh/src/shell.ts:270-320]().

Sources:  
[typescript/packages/dsh/src/spill.ts:40-140](),  
[docs/typescript/agents/dsh.mdx:42-50]()

---

## Approvals and Sandbox Policies

`@struktoai/mirage-dsh` supports fine-grained sandbox policy enforcement and approval flows to restrict or permit certain command executions and resource accesses based on user or system policies.

- Implements DSH `SandboxPolicy` interfaces within `MirageShellExecutor`, including read/write access de-escalation, session scoping, and layered permission gates.

- Works alongside DeepSeek Harness permission presets to ensure that only approved commands and filesystem mutations occur, preventing unintended side effects.

- Sandbox policy scoping tightly integrates with Mirage sessions, allowing the creation of ephemeral forked sessions with restricted grants dynamically for safe command evaluation [typescript/packages/dsh/src/shell.ts:50-100,180-201]().

---

## Configuration and Defaults

| Option        | Default    | Description                                                            |
| ------------- | ---------- | ---------------------------------------------------------------------- |
| `workdir`     | `/`        | Default working directory within the Mirage VFS for command execution. |
| `sessionId`   | `undefined`| If set, binds the shell executor to a persistent Mirage session.       |
| `spillDir`    | `/tmp/dsh-spill` or `undefined` | Path inside workspace for spill data persistence.                 |
| `defaultTimeoutMs` | `120000` (2 mins) | Timeout for foreground command execution.                          |
| `stdoutMaxBytes`   | `200000` (200 KB)   | Maximum delta output size before triggering spill.                 |

Sources:  
[typescript/packages/dsh/src/shell.ts:50-130](),  
[typescript/packages/dsh/src/fs.ts:55-65](),  
[docs/typescript/agents/dsh.mdx:35-75]()

---

# Summary

The `@struktoai/mirage-dsh` package tightly integrates Mirage’s unified virtual filesystem and shell execution into DeepSeek Harness’ plugin architecture.  
By provision of the `MirageService`, `MirageFileSystem`, `MirageShellExecutor`, and `MirageSpillStore` plugins, the system enables agents running in `dsh` to interact with distributed data sources as local file trees, execute bash commands over this VFS, persist and retrieve large command outputs, and maintain strict sandbox policies and session-persistent environments.  
This synergy transforms Mirage into a powerful capability layer and execution sandbox within the DeepSeek agent ecosystem.

---

Sources:  
- [typescript/packages/dsh/src/service.ts:10-200]()  
- [typescript/packages/dsh/src/fs.ts:40-430]()  
- [typescript/packages/dsh/src/shell.ts:30-550]()  
- [typescript/packages/dsh/src/spill.ts:10-150]()  
- [docs/typescript/agents/dsh.mdx:1-116]()  
- [typescript/packages/dsh/cordis.patch.yml:10-70]()

---

# Page: Examples & Data Fixtures

# Examples & Data Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/setup/cli/discord.mdx](docs/home/setup/cli/discord.mdx)
- [docs/home/setup/cli/gh.mdx](docs/home/setup/cli/gh.mdx)
- [docs/home/setup/cli/git.mdx](docs/home/setup/cli/git.mdx)
- [docs/home/setup/cli/gws.mdx](docs/home/setup/cli/gws.mdx)
- [docs/home/setup/cli/himalaya.mdx](docs/home/setup/cli/himalaya.mdx)
- [docs/home/setup/cli/linear.mdx](docs/home/setup/cli/linear.mdx)
- [docs/home/setup/cli/ntn.mdx](docs/home/setup/cli/ntn.mdx)
- [docs/home/setup/cli/slack.mdx](docs/home/setup/cli/slack.mdx)
- [docs/home/setup/clis.mdx](docs/home/setup/clis.mdx)
- [docs/home/setup/resources.mdx](docs/home/setup/resources.mdx)
- [docs/home/setup/runtime/python.mdx](docs/home/setup/runtime/python.mdx)
- [docs/home/setup/runtime/sandbox/ssh.mdx](docs/home/setup/runtime/sandbox/ssh.mdx)
- [docs/python/cli/index.mdx](docs/python/cli/index.mdx)
- [docs/typescript/cli/index.mdx](docs/typescript/cli/index.mdx)
- [examples/python/cli/pager.py](examples/python/cli/pager.py)
- [examples/python/demo/design_feedback.py](examples/python/demo/design_feedback.py)
- [examples/python/discord/discord.py](examples/python/discord/discord.py)
- [examples/python/email/example_email.py](examples/python/email/example_email.py)
- [examples/python/github/github.py](examples/python/github/github.py)
- [examples/python/google/sheets.py](examples/python/google/sheets.py)
- [examples/python/gsheets/gsheets.py](examples/python/gsheets/gsheets.py)
- [examples/python/langfuse/demo.py](examples/python/langfuse/demo.py)
- [examples/python/linear/linear.py](examples/python/linear/linear.py)
- [examples/python/slack/slack.py](examples/python/slack/slack.py)
- [examples/python/trello/trello.py](examples/python/trello/trello.py)
- [examples/typescript/cli/pager.ts](examples/typescript/cli/pager.ts)
- [examples/typescript/discord/discord.ts](examples/typescript/discord/discord.ts)
- [examples/typescript/email/email.ts](examples/typescript/email/email.ts)
- [examples/typescript/github/github.ts](examples/typescript/github/github.ts)
- [examples/typescript/gsheets/gsheets.ts](examples/typescript/gsheets/gsheets.ts)
- [examples/typescript/gslides/gslides.ts](examples/typescript/gslides/gslides.ts)
- [examples/typescript/langfuse/langfuse.ts](examples/typescript/langfuse/langfuse.ts)
- [examples/typescript/linear/linear.ts](examples/typescript/linear/linear.ts)
- [examples/typescript/slack/slack.ts](examples/typescript/slack/slack.ts)
- [examples/typescript/trello/trello.ts](examples/typescript/trello/trello.ts)
- [integ/truth/custom_cli.json](integ/truth/custom_cli.json)
- [python/mirage/core/github/search.py](python/mirage/core/github/search.py)
- [python/mirage/core/slack/readdir.py](python/mirage/core/slack/readdir.py)
- [python/tests/commands/builtin/github/test_rg_search.py](python/tests/commands/builtin/github/test_rg_search.py)

</details>



This section provides an overview of the practical resources available within the Mirage repository to assist with onboarding, testing, and integration. The codebase includes a comprehensive set of per-resource examples in both Python and TypeScript, alongside a rich library of data fixtures for validating filesystem operations across diverse file formats.

## 1. Directory Structure

The repository maintains a clear separation between executable examples and static data fixtures.

| Directory           | Purpose                                      | Languages/Formats                              |
|---------------------|----------------------------------------------|-----------------------------------------------|
| `examples/python/`  | Example scripts for Python SDK and Agent integrations. | Python (`.py`)                                |
| `examples/typescript/` | Examples for Node.js, Browser, and Agent frameworks.  | TypeScript (`.ts`)                            |
| `data/`              | Sample files for testing `cat`, `grep`, and data processing. | Parquet, Feather, HDF5, JSON, PDF, Audio, etc. |

## 2. Examples Overview

Mirage provides end-to-end examples for every supported resource backend. These examples demonstrate how to initialize a `Workspace`, mount resources (e.g., S3, Slack, GitHub, Notion, Linear), and perform VFS operations.

### Python Examples

The Python examples focus on data engineering pipelines and integration with Python-based AI frameworks. They leverage the `mirage-ai` package and often utilize `uv` for dependency management.

- **Resource Demos:** Individual scripts illustrate usage of resources such as `GitHubResource` via setting up a workspace mount and running standard Unix-like commands on GitHub repository data [examples/python/github/github.py:37-42, 54-80, 82-94]().
- **Agent Integrations:** Showcases how Mirage integrates with AI frameworks and agent patterns.
- **Command Parity:** Demonstrations include using commands like `ls`, `cat`, `grep`, `find`, and `du` over virtual mounts backed by cloud APIs.
- **Metadata Overlays:** Showcases use of `chmod`, `chown`, and `touch` metadata changes applied virtually and maintained in the workspace overlay rather than hitting the backend API [examples/python/github/github.py:82-94]().
- **Custom CLI Examples:** Includes an example `pager` CLI demonstrating task-specific incident management with typed configuration and subcommands implemented in Python [examples/python/cli/pager.py:26-114]().

For complete details, see [Python Examples](#7.1).

### TypeScript Examples

The TypeScript examples cover Node.js server-side usage, browser-based VFS implementations, and integrations with Model Context Protocol (MCP) or Vercel AI SDK.

- **Resource Clients:** Examples illustrate usage of resource mounts such as `GitHubResource` [examples/typescript/github/github.ts:76-133](), `LinearResource` [examples/typescript/linear/linear.ts:51-56, 58-166](), and `SlackResource` [examples/typescript/slack/slack.ts:45-153]().
- **Node.js Specifics:** Showcase using the TypeScript SDK with local filesystem access, including environment variable loading and OAuth setup.
- **CLI Programs:** Several examples display how to register and run typed CLIs, including a task-specific incident CLI (`pager`) implemented as a multi-command typed CLI [examples/typescript/cli/pager.ts:26-127]() that closely parallels the Python version.
- **Integration Tests:** These include recursive directory listings, `grep` searches, and metadata handling across mounted paths, verifying interoperability of file and API backend commands.
- **Browser and Agent Demos:** Some examples demonstrate browser runtime setups with Pyodide or JavaScript bridges, as well as runtime demos for the DSH harness.

For complete details, see [TypeScript Examples](#7.2).

## 3. Data Fixtures (`data/`)

The `data/` directory contains binary and text fixtures used across the test suite and demos. These files allow developers to verify that commands like `cat` correctly handle complex formats, ranging from tabular data to PDFs and audio files.

### File Format Matrix

| Format     | Purpose                               | Sample File               |
|------------|-------------------------------------|---------------------------|
| **Tabular**      | Testing data-aware `cat` and `jq`   | `data/example.parquet`, `data/example.feather` |
| **Hierarchical** | Large-scale scientific data testing | `data/example.h5` (HDF5)   |
| **Structured**   | Testing `grep`, `jq`, and JSON parsing | `data/example.json`, `data/example.jsonl`  |
| **Documents**    | Testing text extraction/OCR paths    | `data/example.pdf`, `data/example.xlsx`    |
| **Media**        | Testing binary streaming and metadata | `data/example.mp3`, `data/example.wav`      |

### Code-to-Data Relationship

This diagram illustrates how the `Workspace` and its `CommandRegistry` process commands interacting with the data fixtures.

```mermaid
%% Title: Command Execution on Data Fixtures %% 
graph TD

  subgraph "Natural Language Space"
    User["User request: 'Summarize the Parquet file'"]
  end

  subgraph "Code Entity Space"
    Agent["Agent / LLM"]
    Exec["Workspace.execute()"]
    Cmd["Command (cat, jq, grep, etc.)"]
    Fixture["data/example.parquet"]
    
    Agent -- "calls" --> Exec
    Exec -- "dispatches" --> Cmd
    Cmd -- "reads" --> Fixture
  end

  User -.-> Agent
```

## 4. Environment Setup for Examples

Most examples require external API credentials. The repository uses a `.env.development` file pattern to manage sensitive keys, following the `.env.example` template. Environment variables are loaded via `dotenv` in both Python and TypeScript examples.

### Credential Flow for Examples

```mermaid
%% Title: Credential Flow for Examples %%
graph LR

  subgraph "Local Environment"
    EnvFile[".env.development"]
    ExampleScript["examples/typescript/linear/linear.ts"]
  end

  subgraph "Code Entity Space"
    Config["LinearConfig"]
    Res["LinearResource"]
    WS["Workspace"]
  end

  subgraph "Cloud Infrastructure"
    LinearAPI["Linear GraphQL API"]
  end

  EnvFile -- "dotenv.config()" --> Config
  Config -- "instantiates" --> Res
  ExampleScript -- "mounts" --> WS
  WS -- "contains" --> Res
  Res -- "fetches from" --> LinearAPI
```

### Key Files for Configuration and Execution

- `.env.example`: Lists environment variables required for resource authentication (GitHub, Slack, Linear, Trello, Langfuse, etc.).
- `examples/python/github/github.py`: Loads GitHub token from `.env.development`, mounts `GitHubResource`, and executes file operations showcasing API-backed virtual filesystem [examples/python/github/github.py:15-131]().
- `examples/typescript/github/github.ts`: Parallel TypeScript example initializing `GitHubResource` with environment token [examples/typescript/github/github.ts:15-133]().

---

# Bridging "Natural Language Space" to "Code Entity Space": Resource Examples and CLI Integrations

To assist in understanding how natural language agent requests map into executable code and commands in the Mirage system, the following diagrams illustrate mappings from resource or service names to specific code entities in the Python and TypeScript examples.

```mermaid
%% Title: Python Example Mapping: Natural Language to Code Entities %%
graph TD

  User["User requests GitHub repository info"]
  Agent["Python Agent / LLM"]
  Exec["Workspace.execute()"]
  MountGitHub["/github mount → GitHubResource"]
  CLI_Pager["CLI 'pager' (incident management)"]
  PyExampleGitHub["examples/python/github/github.py"]
  PyExamplePager["examples/python/cli/pager.py"]

  User --> Agent
  Agent --> Exec
  Exec --> MountGitHub
  Exec --> CLI_Pager
  PyExampleGitHub -.-> MountGitHub
  PyExamplePager -.-> CLI_Pager
```

```mermaid
%% Title: TypeScript Example Mapping: Natural Language to Code Entities %%
graph TD

  User["User requests Slack channel data"]
  Agent["TypeScript Agent / Browser LLM"]
  Exec["Workspace.execute()"]
  MountSlack["/slack mount → SlackResource"]
  CLI_PagerTS["CLI 'pager' (incident management)"]
  TSExampleSlack["examples/typescript/slack/slack.ts"]
  TSExamplePager["examples/typescript/cli/pager.ts"]

  User --> Agent
  Agent --> Exec
  Exec --> MountSlack
  Exec --> CLI_PagerTS
  TSExampleSlack -.-> MountSlack
  TSExamplePager -.-> CLI_PagerTS
```

---

## 5. Summary

Mirage's examples and data fixtures provide essential reference implementations and test inputs that demonstrate the monorepo's multi-language resource mounting system, CLI registration, and command execution over cloud and local backends. These artifacts assist developers in both understanding and verifying Mirage's features end-to-end.

For detailed walkthroughs and usages, consult the child pages:

- [Python Examples](#7.1) — In-depth descriptions of Python resource scripts, CLI example implementations, agent integrations, permissions demonstrations, environment configuration, and cross-mount pipeline demos.
- [TypeScript Examples](#7.2) — Detailed exposés of TypeScript resource examples, browser and runtime demos, PKCE OAuth flows, DSH integration examples, and instructions for running examples via `pnpm run`.

---

**Sources:**

- `examples/python/github/github.py` [examples/python/github/github.py:15-131, 36-176]()
- `examples/typescript/github/github.ts` [examples/typescript/github/github.ts:15-185]()
- `examples/python/cli/pager.py` [examples/python/cli/pager.py:26-152]()
- `examples/typescript/cli/pager.ts` [examples/typescript/cli/pager.ts:26-161]()
- `examples/typescript/linear/linear.ts` [examples/typescript/linear/linear.ts:15-166]()
- `examples/typescript/slack/slack.ts` [examples/typescript/slack/slack.ts:15-153]()
- `examples/python/trello/trello.py` [examples/python/trello/trello.py:15-176]()
- `examples/typescript/trello/trello.ts` [examples/typescript/trello/trello.ts:15-171]()
- `examples/typescript/langfuse/langfuse.ts` [examples/typescript/langfuse/langfuse.ts:15-161]()
- `docs/python/cli/index.mdx` [docs/python/cli/index.mdx:7-70]()
- `docs/typescript/cli/index.mdx` [docs/typescript/cli/index.mdx:7-69]()

---

# Page: Python Examples

# Python Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/python/demo/design_feedback.py](examples/python/demo/design_feedback.py)
- [examples/python/discord/discord.py](examples/python/discord/discord.py)
- [examples/python/email/example_email.py](examples/python/email/example_email.py)
- [examples/python/github/github.py](examples/python/github/github.py)
- [examples/python/google/sheets.py](examples/python/google/sheets.py)
- [examples/python/gsheets/gsheets.py](examples/python/gsheets/gsheets.py)
- [examples/python/langfuse/demo.py](examples/python/langfuse/demo.py)
- [examples/python/linear/linear.py](examples/python/linear/linear.py)
- [examples/python/sharepoint/sharepoint.py](examples/python/sharepoint/sharepoint.py)
- [examples/python/sharepoint/sharepoint_vfs.py](examples/python/sharepoint/sharepoint_vfs.py)
- [examples/python/slack/slack.py](examples/python/slack/slack.py)
- [examples/python/trello/trello.py](examples/python/trello/trello.py)
- [examples/typescript/discord/discord.ts](examples/typescript/discord/discord.ts)
- [examples/typescript/email/email.ts](examples/typescript/email/email.ts)
- [examples/typescript/github/github.ts](examples/typescript/github/github.ts)
- [examples/typescript/gsheets/gsheets.ts](examples/typescript/gsheets/gsheets.ts)
- [examples/typescript/gslides/gslides.ts](examples/typescript/gslides/gslides.ts)
- [examples/typescript/langfuse/langfuse.ts](examples/typescript/langfuse/langfuse.ts)
- [examples/typescript/linear/linear.ts](examples/typescript/linear/linear.ts)
- [examples/typescript/slack/slack.ts](examples/typescript/slack/slack.ts)
- [examples/typescript/trello/trello.ts](examples/typescript/trello/trello.ts)
- [python/mirage/accessor/onedrive.py](python/mirage/accessor/onedrive.py)
- [python/mirage/core/github/search.py](python/mirage/core/github/search.py)
- [python/mirage/core/onedrive/copy.py](python/mirage/core/onedrive/copy.py)
- [python/mirage/core/onedrive/mkdir.py](python/mirage/core/onedrive/mkdir.py)
- [python/mirage/core/onedrive/rename.py](python/mirage/core/onedrive/rename.py)
- [python/mirage/core/onedrive/write.py](python/mirage/core/onedrive/write.py)
- [python/mirage/core/sharepoint/copy.py](python/mirage/core/sharepoint/copy.py)
- [python/mirage/core/sharepoint/mkdir.py](python/mirage/core/sharepoint/mkdir.py)
- [python/mirage/core/sharepoint/rename.py](python/mirage/core/sharepoint/rename.py)
- [python/mirage/core/sharepoint/write.py](python/mirage/core/sharepoint/write.py)
- [python/mirage/core/slack/readdir.py](python/mirage/core/slack/readdir.py)
- [python/tests/commands/builtin/github/test_rg_search.py](python/tests/commands/builtin/github/test_rg_search.py)
- [python/tests/core/onedrive/test_write.py](python/tests/core/onedrive/test_write.py)
- [python/tests/core/sharepoint/test_write.py](python/tests/core/sharepoint/test_write.py)

</details>



The `examples/python/` directory provides hands-on demonstrations of Mirage's capabilities in Python. It illustrates practical usage of the Mirage VFS system to mount and interact with various cloud resources and services using unified filesystem semantics. This includes per-resource example scripts, integration with AI agent frameworks, and demos showing advanced features like permissions, runtime behaviors, cross-mount pipelines, and environment configuration from `.env.development`.

---

## Purpose and Scope

This page explains the organization and implementation details of Python example scripts under `examples/python/`. It covers:

- Individual resource demos showing mounting and filesystem operations.
- Agent framework usage examples with Mirage workspaces.
- Demonstrations of permissions and runtime integration.
- Usage patterns for cross-mount pipelines that operate on multiple resources seamlessly.
- How the `.env.development` file is leveraged for config and secrets.

The goal is to provide a technical walkthrough conveying how Mirage can be used programmatically and interactively in Python.

---

## Setup and Environment Configuration

Python examples require setting environment variables that configure credentials and parameters for various mounted resources. These variables are loaded from a `.env.development` file, typically placed at the repo root.

- The `.env.development` file follows the structure of `.env.example`.
- Environment keys correspond to the cloud resource drivers, e.g. `GITHUB_TOKEN` for GitHub, `TRELLO_API_KEY` and `TRELLO_API_TOKEN` for Trello, etc.
- `dotenv.load_dotenv()` is called early in example scripts to populate `os.environ`.

This design decouples secrets from code and configures long-lived credentials for Mirage resources.

| Resource       | Environment Variables                                                   |
| -------------- | --------------------------------------------------------------------- |
| AWS S3         | `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_DEFAULT_REGION`, `AWS_S3_BUCKET` [/.env.example:7-10]() |
| Cloudflare R2  | `R2_ACCOUNT_ID`, `R2_BUCKET`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` [/.env.example:1-4]() |
| OpenAI Agents  | `OPENAI_API_KEY`, `OPENAI_MODEL` [/.env.example:12-13]()              |
| GitHub         | `GITHUB_TOKEN` [examples/python/github/github.py:25-27]()            |
| Productivity   | `NOTION_API_KEY`, `TRELLO_API_KEY`, `TRELLO_API_TOKEN`, `TELEGRAM_BOT_TOKEN` [/.env.example:15-20]() |
| Storage Extras | `DROPBOX_APP_KEY`, `DROPBOX_REFRESH_TOKEN`, `BOX_CLIENT_ID`, `BOX_DEVELOPER_TOKEN` [/.env.example:27-34]() |
| Daytona        | `DAYTONA_API_KEY` [/.env.example:36]()                               |

Users should populate this file before running any example scripts.

**Sources:**
- [/.env.example:1-37]()
- [examples/python/github/github.py:25-27]()

---

## Per-Resource Example Scripts

### General Structure

Each resource example script:

1. Loads `.env.development` secrets.
2. Creates a resource config object with credentials.
3. Instantiates the resource (e.g., `GitHubResource`, `TrelloResource`).
4. Mounts it in a `Workspace` at a specific mount path.
5. Invokes shell-like commands (`ls`, `cat`, `grep`, `stat`, etc.) on resource file paths.
6. Prints results or demonstrates resource-specific features.
7. Optionally registers CLI commands (like the Linear example).

This pattern illustrates the Mirage principle that "everything is a file," exposing complex cloud APIs via filesystem operations executed through `Workspace.execute()`.

### Data Flow and Key Entities

```mermaid
graph TD
    subgraph "User Script (examples/python/github/github.py)"
        Script["GitHub example script"]
        Env[".env.development (GITHUB_TOKEN)"]
    end

    subgraph "Mirage Core Python Code"
        WS["Workspace (python/mirage/workspace.py)"]
        Runner["WorkspaceRunner (python/mirage/runner.py)"]
        Ops["OpsRegistry (python/mirage/ops.py)"]
        GitHubRes["GitHubResource (mirage/resource/github.py)"]
    end

    Script -- "reads token" --> Env
    Script -- "creates GitHubConfig + GitHubResource" --> GitHubRes
    Script -- "mounts '/github': GitHubResource" --> WS
    Script -- "calls ws.execute(cmd)" --> Runner
    Runner -- "dispatches commands" --> Ops
    Ops -- "calls GitHubResource methods" --> GitHubRes
    GitHubRes -- "calls GitHub APIs (REST/GraphQL)" --> GitHubAPI[(GitHub Code and Content APIs)]
```

This flow shows how the example initiates a workspace, mounts a resource, and executes shell-like commands asynchronously leveraging Mirage's dispatch and resource abstraction layers.

### Notable Examples

#### GitHub Example

- Demonstrates deep repository exploration via `ls`, `cat`, `grep`, `rg`, `find`, and `stat` commands on the mounted GitHub repo.
- Shows handling of not-found errors displaying virtual paths.
- Implements metadata overlay via `chmod`, `chown`, and `touch` commands applied on read-only GitHub content, which remain only in workspace namespace.
- Utilizes GitHub’s native code search API for narrowing large recursive grep/fallbacks, improving performance on large repos.

Commands like `grep -r BaseResource /github/python/mirage/` get optimized using GitHub's search.code endpoint instead of locally reading each file [examples/python/github/github.py:132-176]().

#### Trello Example

- Maps Trello workspace, boards, lists, and cards into a filesystem hierarchy.
- Runs shell commands to explore and summarize Trello entities.
- Demonstrates globbing, metadata overlays, and typical file utilities.
- Highlights multi-level resource navigation and workspace namespace attributes [examples/python/trello/trello.py:34-176]().

#### Linear Example

- Mounts Linear teams/issues/projects.
- Registers and uses the `linear` CLI plugin integrated into the workspace context.
- Explores team metadata, issues, comments, and project details.
- Demonstrates overlay attributes, glob expansion and fallback semantics, and streaming commands [examples/python/linear/linear.py:32-174]().

**Sources:**
- [examples/python/github/github.py:25-176]()
- [examples/python/trello/trello.py:34-176]()
- [examples/python/linear/linear.py:32-174]()

---

## Agent Framework Examples

Mirage can be integrated into AI agent frameworks to enable LLMs or agents to interact with cloud resources as if via a remote filesystem.

### OpenAI Agents MirageSandboxClient

- The `MirageSandboxClient` adapter exposes a Mirage workspace as a client tool for OpenAI agents.
- Agents can execute Mirage commands in the virtual filesystem.
- The communication abstracts the natural language prompts into tool calls which invoke Mirage commands asynchronously in the Python workspace.

**Agent to Mirage VFS Interaction**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Prompt["User Prompt: 'Find the PDF in S3 and summarize it'"]
    end

    subgraph "Agentic System Space"
        Agent["OpenAI Agent"]
        MirageClient["MirageSandboxClient (python/mirage/agents/openai.py)"]
        WS["Workspace (python/mirage/workspace.py)"]
        CmdCat["cat_command (python/mirage/commands/builtin/cat.py)"]
    end

    Prompt --> Agent
    Agent -- "call_tool('execute', {cmd: 'cat ...'})" --> MirageClient
    MirageClient -- "runs execute(cmd)" --> WS
    WS -- "invokes 'cat' command" --> CmdCat
    CmdCat -- "streams file data" --> MirageClient
```

This setup allows agents to seamlessly "see" and "touch" remote files stored in any Mirage-mounted resource.

---

## Cross-Mount Pipeline Demos

One advanced feature showcased in examples is cross-mount shell pipelines, where Unix-style pipe and redirection syntax operate across multiple mounted resources.

**Typical cross-mount command:**

```bash
cat /s3/data/example.jsonl | grep "mirage" > /ram/summary.txt
```

This involves:

1. `cat` reads from an S3-mounted resource.
2. `grep` filters the data in-memory.
3. The redirection `>` writes the output to a mounted RAM resource.

All steps use Mirage's unified async dispatch layer, enabling complex multi-cloud workflows in shell scripts.

**Cross-Mount Data Flow**

```mermaid
graph TD
    CatCmd["cat /s3/data/example.jsonl"] --> OpsCat["Read operation"]
    OpsCat --> S3Res["S3Resource (mounted at /s3)"]
    DataStream[/"Filtered data stream"/] --> GrepCmd["grep 'mirage'"]
    GrepCmd --> OpsGrep["Filter operation in RAM"]
    DataStream --> GrepCmd
    GrepOut --> WriteCmd["redirect > /ram/summary.txt"]
    WriteCmd --> RAMRes["RAMResource (mounted at /ram)"]
```

This pipeline illustrates Mirage's transparent resource coordination, allowing shell semantics to merge with remote services.

**Sources:**
- [examples/python/daytona/remote/vfs.py:31-43]()
- [examples/python/slack/slack_vfs.py:34-93]()

---

## Permissions and Runtime Demos

Python examples also showcase permission overlays and runtime behaviors such as metadata attributes and snapshot capture.

- Operations like `chmod`, `chown`, and `touch` on read-only resources actually affect only the workspace's in-memory namespace.
- These metadata overlays persist across workspace snapshots without contacting backend APIs.
- This enables simulating Unix permission semantics on cloud resources without permission API support.

Example usage of metadata overlays on GitHub resource `/github/python/mirage/types.py`:

```bash
chmod 640 /github/python/mirage/types.py && chown 500:dev /github/python/mirage/types.py && touch -t 202601021530 /github/python/mirage/types.py
```

Afterward, the `stat` command reflects the modified attributes from the workspace cache [examples/python/github/github.py:82-94]().

Sandbox runtime environment demos in `examples/python/daytona/` illustrate:

- Running Mirage in isolated remote containers.
- Using FUSE mounts to expose Mirage workspaces as native filesystem mount points inside sandboxes.
- Configuring images and environments with pre-installed Mirage packages for sandbox execution.

---

## Usage of .env.development

- Each example script loads secrets and config from `.env.development` at startup using `load_dotenv()`.
- This ensures that sensitive API tokens are never hardcoded.
- Environment variables are mapped to resource configuration classes (e.g., `GitHubConfig`, `TrelloConfig`) which are passed to resource constructors.
- This pattern keeps usage secure and flexible across diverse resource providers.

Example snippet from `examples/python/github/github.py`:

```python
from dotenv import load_dotenv
import os

load_dotenv(".env.development")
config = GitHubConfig(token=os.environ["GITHUB_TOKEN"])

resource = GitHubResource(config=config, owner="strukto-ai", repo="mirage", ref="main")
ws = Workspace({"/github": resource}, mode=MountMode.READ)
```

---

## Running the Python Examples

Example scripts are intended to be run with `uv`, which manages dependencies and environment.

Example run commands:

```bash
uv run examples/python/github/github.py
uv run examples/python/trello/trello.py
uv run examples/python/daytona/daytona_vfs.py
```

Key supporting files include:

- `remote_env.py`: Defines sandbox images, env vars, and pre-installed Mirage packages for remote sandbox execution [examples/python/daytona/remote_env.py:1-48]().
- `os_patch.py`: Provides monkeypatching for Python's `os` module to integrate with Mirage's VFS [python/mirage/ops/os_patch.py:1-94]().

---

# Summary

The `examples/python/` suite demonstrates the versatility and integration depth of Mirage's Python SDK and runtime. Through per-resource scripts, agent framework adapters, sandbox demos, cross-mount pipelines, and environment-based configuration, the examples present a comprehensive picture of how Mirage enables a Unix-like, shell-centric experience on top of cloud resources, AI agents, and sandboxed runtimes.

---

**Sources:**

- [examples/python/github/github.py:1-176]()
- [examples/python/trello/trello.py:1-176]()
- [examples/python/linear/linear.py:1-174]()
- [examples/python/sharepoint/sharepoint.py:1-168]()
- [examples/python/slack/slack.py:1-177]()
- [examples/python/daytona/remote_env.py:1-48]()
- [examples/python/daytona/remote/vfs.py:31-43]()
- [python/mirage/ops/os_patch.py:1-94]()

---

# Page: TypeScript Examples

# TypeScript Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/integ-battery-setup/action.yml](.github/actions/integ-battery-setup/action.yml)
- [docs/home/setup/cli/discord.mdx](docs/home/setup/cli/discord.mdx)
- [docs/home/setup/cli/gh.mdx](docs/home/setup/cli/gh.mdx)
- [docs/home/setup/cli/git.mdx](docs/home/setup/cli/git.mdx)
- [docs/home/setup/cli/gws.mdx](docs/home/setup/cli/gws.mdx)
- [docs/home/setup/cli/himalaya.mdx](docs/home/setup/cli/himalaya.mdx)
- [docs/home/setup/cli/linear.mdx](docs/home/setup/cli/linear.mdx)
- [docs/home/setup/cli/ntn.mdx](docs/home/setup/cli/ntn.mdx)
- [docs/home/setup/cli/slack.mdx](docs/home/setup/cli/slack.mdx)
- [docs/home/setup/clis.mdx](docs/home/setup/clis.mdx)
- [docs/home/setup/resources.mdx](docs/home/setup/resources.mdx)
- [docs/home/setup/runtime/python.mdx](docs/home/setup/runtime/python.mdx)
- [docs/home/setup/runtime/sandbox/e2b.mdx](docs/home/setup/runtime/sandbox/e2b.mdx)
- [docs/home/setup/runtime/sandbox/ssh.mdx](docs/home/setup/runtime/sandbox/ssh.mdx)
- [docs/images/daytona-logo.svg](docs/images/daytona-logo.svg)
- [docs/images/docker-logo.svg](docs/images/docker-logo.svg)
- [docs/images/e2b-logo.svg](docs/images/e2b-logo.svg)
- [docs/python/cli/index.mdx](docs/python/cli/index.mdx)
- [docs/python/runtime/sandbox/daytona.mdx](docs/python/runtime/sandbox/daytona.mdx)
- [docs/python/runtime/sandbox/docker.mdx](docs/python/runtime/sandbox/docker.mdx)
- [docs/python/runtime/sandbox/e2b.mdx](docs/python/runtime/sandbox/e2b.mdx)
- [docs/python/runtime/sandbox/sandlock.mdx](docs/python/runtime/sandbox/sandlock.mdx)
- [docs/python/runtime/sandbox/smolvm.mdx](docs/python/runtime/sandbox/smolvm.mdx)
- [docs/typescript/cli/index.mdx](docs/typescript/cli/index.mdx)
- [docs/typescript/runtime/sandbox/e2b.mdx](docs/typescript/runtime/sandbox/e2b.mdx)
- [examples/python/cli/pager.py](examples/python/cli/pager.py)
- [examples/typescript/browser/src/box_pkce.ts](examples/typescript/browser/src/box_pkce.ts)
- [examples/typescript/browser/src/dropbox_pkce.ts](examples/typescript/browser/src/dropbox_pkce.ts)
- [examples/typescript/browser/src/gdocs_pkce.ts](examples/typescript/browser/src/gdocs_pkce.ts)
- [examples/typescript/browser/src/gdrive_pkce.ts](examples/typescript/browser/src/gdrive_pkce.ts)
- [examples/typescript/browser/src/html.ts](examples/typescript/browser/src/html.ts)
- [examples/typescript/cli/pager.ts](examples/typescript/cli/pager.ts)
- [examples/typescript/discord/discord_browser/server.ts](examples/typescript/discord/discord_browser/server.ts)
- [examples/typescript/slack/slack_browser/server.ts](examples/typescript/slack/slack_browser/server.ts)
- [integ/fixtures/github/empty.json](integ/fixtures/github/empty.json)
- [integ/fixtures/runtime/e2b_browser.ts](integ/fixtures/runtime/e2b_browser.ts)
- [integ/root.py](integ/root.py)
- [integ/runtime/e2b.ts](integ/runtime/e2b.ts)
- [integ/truth/custom_cli.json](integ/truth/custom_cli.json)
- [integ/watch/backends.py](integ/watch/backends.py)
- [python/mirage/cli/settings.py](python/mirage/cli/settings.py)
- [python/mirage/server/paths.py](python/mirage/server/paths.py)
- [python/tests/cli/test_settings.py](python/tests/cli/test_settings.py)
- [python/tests/server/test_app.py](python/tests/server/test_app.py)
- [python/tests/server/test_paths.py](python/tests/server/test_paths.py)
- [typescript/packages/browser/src/index.test.ts](typescript/packages/browser/src/index.test.ts)
- [typescript/packages/browser/src/index.ts](typescript/packages/browser/src/index.ts)
- [typescript/packages/cli/src/config.ts](typescript/packages/cli/src/config.ts)
- [typescript/packages/cli/src/settings.test.ts](typescript/packages/cli/src/settings.test.ts)
- [typescript/packages/cli/src/settings.ts](typescript/packages/cli/src/settings.ts)
- [typescript/packages/node/src/index.ts](typescript/packages/node/src/index.ts)
- [typescript/packages/server/src/app.test.ts](typescript/packages/server/src/app.test.ts)
- [typescript/packages/server/src/paths.test.ts](typescript/packages/server/src/paths.test.ts)
- [typescript/packages/server/src/paths.ts](typescript/packages/server/src/paths.ts)

</details>



This page provides a detailed walkthrough of the TypeScript examples located in the `examples/typescript/` directory. These examples demonstrate how to utilize the Mirage SDK in Node.js and browser environments, covering per-resource usage, browser-based OAuth PKCE demos, Pyodide and runtime integration examples, DSH (DeepSeek Harness) integration, and instructions for running these examples with `pnpm`.

---

## Overview and Execution

The TypeScript examples are primarily designed to be run using `pnpm`. They leverage `tsx` to enable direct execution of TypeScript files without requiring a separate compilation step.

### Running Examples

To run the examples, perform the following steps in the `typescript` directory:

1. **Install dependencies**

   ```bash
   pnpm install
   ```

2. **Build core packages**

   ```bash
   pnpm -r build
   ```

3. **Execute a specific example**

   ```bash
   pnpm -C examples/typescript exec tsx <path_to_example.ts>
   ```

This approach allows rapid exploration and testing of the Mirage SDK features with minimal manual setup. The `examples/typescript/package.json` outlines dependencies including cloud SDKs (`@aws-sdk/client-s3`), db drivers (`mongodb`), and agent frameworks (`@openai/agents`, `ai`, `@mastra/core`) needed for various examples [examples/typescript/package.json:1-40]().

### Resource Coverage

The examples cover a broad range of Mirage capabilities:

- **Infrastructure Resources**: RAM-backed virtual filesystem, disk resource, Redis resource [examples/typescript/pyodide/vfs.ts:15-28]().

- **Cloud Storage Resources**: AWS S3, Google Docs [examples/typescript/pyodide/vfs.ts:63-72]().

- **Collaboration Platforms**: Slack, Linear, Trello, Discord demonstrated with path conventions and CLI interactions [examples/typescript/slack/slack.ts:20-24](), [examples/typescript/linear/linear.ts:20-25](), [examples/typescript/trello/trello.ts:20-24]().

- **Observability**: Langfuse integration example [examples/typescript/langfuse/langfuse.ts:18-18]().

- **Advanced Concepts**: FUSE backend mounting, Pyodide WASM integration, and DeepSeek Harness (DSH) plugin examples.

---

## DeepSeek Harness (DSH) Integration with Mirage

The DeepSeek Harness (`dsh`) agent framework can use Mirage as its underlying filesystem and shell executor through the `@struktoai/mirage-dsh` package.

### Core Components

The DSH integration comprises several core Cordis plugins bridging natural language agent commands to Mirage:

- **MirageService** manages the lifecycle of `Workspace` instances, serving as the core Mirage backend [typescript/packages/dsh/src/service.ts:113-140]().

- **MirageFileSystem** implements the `dsh-fs` interface, forwarding filesystem calls (`ctx.fs`) to the Mirage VFS layer, enabling agents to manipulate files transparently [docs/typescript/agents/dsh.mdx:7-7]().

- **MirageShellExecutor** implements the `dsh-shell` interface for executing bash commands via the Mirage `Workspace.execute()` mechanism. This executor supports binding to a persistent session, allowing shell state like current directory and environment variables to persist between calls [typescript/packages/dsh/src/shell.ts:80-127](), [docs/typescript/agents/dsh.mdx:48-54]().

### Session and Sandbox Behavior

- Persistent sessions enable stateful command execution, unlike typical one-shot shells [typescript/packages/dsh/src/shell.ts:95-114]().

- Enforces sandbox policies, such as read-only mode by creating a temporary "twin session" with mounts filtered to read-only access to prevent accidental mutations [typescript/packages/dsh/src/shell.ts:146-165](), [docs/typescript/agents/dsh.mdx:109-120]().

### Architecture Diagram for DSH Integration

```mermaid
graph TD
    subgraph "Cordis Plugins"
        SVC["MirageService"]
        FS["MirageFileSystem (ctx.fs)"]
        SH["MirageShellExecutor (ctx.shell)"]
    end

    subgraph "Mirage Core"
        WS["Workspace"]
        VFS["Virtual File System"]
        SHELL["Shell Parser / Executor"]
    end

    SVC -- "contains / manages" --> WS
    FS -- "forwards fs operations" --> VFS
    SH -- "executes commands via" --> SHELL
    SHELL -- "manipulates" --> VFS

    subgraph "Resources (per resource instances)"
        S3["S3Resource"]
        SLACK["SlackResource"]
        GITHUB["GitHubResource"]
        LIN["LinearResource"]
    end

    VFS -- "dispatches calls to" --> S3
    VFS -- "dispatches calls to" --> SLACK
    VFS -- "dispatches calls to" --> GITHUB
    VFS -- "dispatches calls to" --> LIN
```

Sources: [typescript/packages/dsh/src/service.ts:113-140](), [typescript/packages/dsh/src/shell.ts:80-165](), [docs/typescript/agents/dsh.mdx:7-120]()

---

## Collaboration Resource Examples

These examples demonstrate concrete Mirage resource implementations for popular collaboration tools, showing how cloud APIs are represented as virtual filesystems accessible via shell commands.

### Common Implementation Patterns

- **Metadata Overlay**: Modifying external resource metadata (e.g. messages, channels) uses local Mirage metadata namespaces rather than direct external API calls for efficiency and caching [examples/typescript/slack/slack.ts:140-153](), [examples/typescript/linear/linear.ts:124-136]().

- **ID mapping via path segments**: Resource IDs are encoded as path segments separated by double underscores (`__`), allowing the CLI and workspace to parse parameters from filenames easily [examples/typescript/linear/linear.ts:67-67](), [examples/typescript/trello/trello.ts:114-114]().

- **Native tooling compatibility**: Examples show how common Unix tools (`jq`, `grep`, `rg`) work seamlessly on JSON files exposed by these resources, enabling full CLI workflows [examples/typescript/trello/trello.ts:126-127](), [examples/typescript/linear/linear.ts:97-98]().

### Detailed Example Summaries

| Resource | Filesystem Layout                                   | Key Operations Demonstrated                                          |
| -------- | ------------------------------------------------- | -------------------------------------------------------------------- |
| **Slack** | `/slack/channels/[channel_name]/[date]/chat.jsonl` | Reading chat history files, `stat` for user presence/profile metadata [examples/typescript/slack/slack.ts:70-115]() |
| **Linear** | `/linear/teams/[team_key]/issues/[issue_key].json` | Full text search over issues, `linear team list` CLI command [examples/typescript/linear/linear.ts:58-93]() |
| **Trello** | `/trello/workspaces/[workspace_name]/boards/[board_name]` | Creating and listing cards, complex `find` usage [examples/typescript/trello/trello.ts:60-162]() |
| **GitHub** | `/github/[owner]/[repo]/[file_path]`              | Recursive `grep`/`rg` code search and repository browsing [examples/typescript/github/github.ts:84-133]() |

These examples illustrate Mirage’s approach of combining typed resource layering with standard POSIX-style file and shell abstractions for cloud collaboration APIs.

Sources: [examples/typescript/slack/slack.ts:70-153](), [examples/typescript/linear/linear.ts:58-136](), [examples/typescript/trello/trello.ts:60-162](), [examples/typescript/github/github.ts:84-133]()

---

## Python-FS Shim – Pyodide and WASM Runtime Integration

The `examples/typescript/pyodide/` directory demonstrates Mirage’s runtime-agnostic features by integrating the Python WASM interpreter (Pyodide) with the Mirage VFS Layer.

### Technical Architecture

- **Synchronous filesystem bridging**: Pyodide expects synchronous FS calls; Mirage provides an asynchronous bridge that fulfills these calls transparently on the Mirage `Workspace` backend [examples/typescript/pyodide/vfs.ts:79-89]().

- **Environment propagation**: Python environment variables (`os.environ`) are populated from Mirage session environment variables using a shared environment passthrough [examples/typescript/pyodide/env.ts:22-26]().

- **Read/Write routing**: Python code running in Pyodide accesses external collaboration and cloud resources mounted in Mirage virtual filesystems (e.g., reading Google Docs files or S3 objects) as normal files.

### Pyodide VFS Bridge Sequence

```mermaid
sequenceDiagram
    participant PY as Python Code (Pyodide)
    participant FS as Mirage VFS Bridge (sync-to-async)
    participant WS as Mirage Workspace (JS runtime)
    participant RES as External Resource (e.g., LinearResource REST API)

    PY->>FS: open("/linear/teams/T1/team.json")
    FS->>WS: fs.readFile("/linear/teams/T1/team.json") [async]
    WS->>RES: GET /api/v1/teams/T1
    RES-->>WS: JSON object with team metadata
    WS-->>FS: Uint8Array (file data)
    FS-->>PY: file descriptor
```

This bridging enables seamless hybrid workflows combining the interactive Python environment with Mirage's asynchronous resource framework.

Sources: [examples/typescript/pyodide/vfs.ts:1-188](), [examples/typescript/pyodide/env.ts:1-60]()

---

## Browser Examples & PKCE OAuth Demos

The `examples/typescript/browser/` directory contains examples showing Mirage use in browser environments including:

- **PKCE OAuth authentication flows** for services like Google Drive, Dropbox, and Box, enabling authenticated API access without server-side secrets [examples/typescript/browser/src/gdrive_pkce.ts](), [examples/typescript/browser/src/dropbox_pkce.ts](), [examples/typescript/browser/src/box_pkce.ts]().

- **Virtual filesystem use** using the browser-safe `OPFSResource` and Mirage runtime [typescript/packages/browser/src/index.ts:14-176]().

- These leverage the browser-compatible Mirage package (`@struktoai/mirage-browser`) which excludes Node-specific resources but supports cloud and browser-local resources [typescript/packages/browser/src/index.ts:14-176]().

Sources: [examples/typescript/browser/src/gdrive_pkce.ts](), [examples/typescript/browser/src/dropbox_pkce.ts](), [examples/typescript/browser/src/box_pkce.ts](), [typescript/packages/browser/src/index.ts:14-176]()

---

## DeepSeek Harness (DSH) Runtime & Examples

The DSH runtime example in `examples/typescript/dsh/` shows how Mirage’s `Workspace` and `shell.execute()` can be embedded as Cordis plugins for complex agent orchestration use cases.

- Supports session state, sandbox policies, and interception of shell commands.

- Designed to serve as the delegated executor for agent skills running shell commands in a Mirage-backed environment.

This enables a tight integration of AI-shell interaction with Mirage’s resource and policy framework.

Sources: [typescript/packages/dsh/src/service.ts:113-140](), [typescript/packages/dsh/src/shell.ts:80-165](), [docs/typescript/agents/dsh.mdx:7-120]()

---

## Running the Examples with pnpm

The general recommended process to run the TypeScript examples is:

```bash
cd typescript
pnpm install
pnpm -r build
pnpm -C examples/typescript exec tsx <example_relative_path.ts>
```

Or in one-shot with a shell script, targeting e.g. the Slack example:

```bash
pnpm -C examples/typescript exec tsx slack/slack.ts
```

This setup takes care of dependency installation, symbol linking, and transpilation so you only need the SDK sources and your code.

---

## Incident CLI Example (Pager)

To illustrate a complete, custom-CLI example in TypeScript, see the `examples/typescript/cli/pager.ts` which implements a minimal incident tracking CLI with commands `list` and `ack` (acknowledge).

- Uses Mirage's `Workspace` and CLI framework (`CLISpec`, `Operand`, `Option`) to register and execute typed commands.

- Demonstrates per-account independent CLI registrations and configuration validation using `zod` schemas [examples/typescript/cli/pager.ts:14-161]().

- The example defines in-memory incident data and updates state on acknowledge calls, returning typed outputs or error exit codes as appropriate.

- The CLI is executed in an example `main()` function by running Mirage Workspace commands and printing results.

### Pager CLI Quick Overview Diagram

```mermaid
graph TD
    subgraph "Pager CLI Example"
        WS["Workspace (/workspace ↔ RAMResource)"]
        PAGER["PAGER CLISpec"]
        INV["CLIInvocation (@struktoai/mirage-node)"]

        WS -- "registerCli('pager-eng', PAGER, {account:'engineering'})" --> PAGER
        WS -- "registerCli('pager-support', PAGER, {account:'support'})" --> PAGER
        INV -- "executes CLI commands" --> PAGER
        PAGER -- "calls handler functions" --> LIST["listIncidents()"]
        PAGER -- "calls handler functions" --> ACK["acknowledge()"]
    end
```

Sources: [examples/typescript/cli/pager.ts:14-161]()

---

## Configuration and Credentials

Most examples expect credentials and API keys to be supplied via environment variables loaded from a `.env.development` file. 

- A `.env.example` template is provided in the root, showing variables for major integrations:

  - Cloud: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`

  - Collaboration: `GITHUB_TOKEN`, `SLACK_BOT_TOKEN`, `LINEAR_API_KEY`, `TRELLO_API_KEY`

  - Observability: `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`

- Proper setting of these variables is necessary to run authenticated examples against live services.

Sources: [.env.example:1-37](), [examples/typescript/langfuse/langfuse.ts:23-31]()

---

# Summary

The TypeScript examples in Mirage provide comprehensive practical demonstrations covering:

- Basic resource usage with RAM, Disk, Redis, S3, and Google Docs.

- CLI creation with typed commands and configurations.

- Browser-side Mirage usage with PKCE OAuth demos.

- WASM-based Python runtime integration using Pyodide.

- Advanced agent integration with DSH and sandboxed shell execution.

- Collaboration platform APIs exposed as virtual filesystems and CLI commands.

- Running with `pnpm` and `tsx` for quick iteration without manual build steps.

Users can leverage these examples to understand Mirage’s architecture, usage patterns, and extensibility in TypeScript environments both in Node.js and browsers.

---

# References to Source Files

- `examples/typescript/cli/pager.ts:14-162`
- `examples/typescript/pyodide/vfs.ts:1-188`
- `examples/typescript/pyodide/env.ts:1-60`
- `examples/typescript/slack/slack.ts:70-153`
- `examples/typescript/linear/linear.ts:58-136`
- `examples/typescript/trello/trello.ts:60-162`
- `examples/typescript/github/github.ts:84-133`
- `typescript/packages/dsh/src/service.ts:113-140`
- `typescript/packages/dsh/src/shell.ts:80-165`
- `docs/typescript/agents/dsh.mdx:7-120`
- `examples/typescript/browser/src/gdrive_pkce.ts`
- `examples/typescript/browser/src/dropbox_pkce.ts`
- `examples/typescript/browser/src/box_pkce.ts`
- `typescript/packages/browser/src/index.ts:14-176`
- `examples/typescript/langfuse/langfuse.ts:18-31`
- `.env.example:1-37`
- `examples/typescript/package.json:1-40`

Sources: All above files

---

# Page: Development & Contributing

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/test_cli.yml](.github/workflows/test_cli.yml)
- [.github/workflows/test_install.yml](.github/workflows/test_install.yml)
- [.github/workflows/test_integ.yml](.github/workflows/test_integ.yml)
- [.github/workflows/test_python.yml](.github/workflows/test_python.yml)
- [.github/workflows/test_typescript.yml](.github/workflows/test_typescript.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [integ/fixtures/wc/width.json](integ/fixtures/wc/width.json)
- [integ/runners/tools/check_case_targets.py](integ/runners/tools/check_case_targets.py)
- [integ/runners/tools/gate_selftest.py](integ/runners/tools/gate_selftest.py)
- [integ/server/langfuse_compose.yml](integ/server/langfuse_compose.yml)
- [integ/unix/wc/geometry.json](integ/unix/wc/geometry.json)
- [python/mirage/commands/builtin/generic/head.py](python/mirage/commands/builtin/generic/head.py)
- [python/mirage/commands/builtin/generic/wc.py](python/mirage/commands/builtin/generic/wc.py)
- [python/mirage/utils/generated/__init__.py](python/mirage/utils/generated/__init__.py)
- [python/mirage/utils/generated/width_data.py](python/mirage/utils/generated/width_data.py)
- [python/mirage/utils/width.py](python/mirage/utils/width.py)
- [python/tests/commands/builtin/databricks_volume/test_wc.py](python/tests/commands/builtin/databricks_volume/test_wc.py)
- [python/tests/commands/builtin/disk/test_wc.py](python/tests/commands/builtin/disk/test_wc.py)
- [python/tests/commands/builtin/generic/test_wc.py](python/tests/commands/builtin/generic/test_wc.py)
- [python/tests/runtime/python/monty/test_execution.py](python/tests/runtime/python/monty/test_execution.py)
- [python/tests/runtime/python/monty/test_runtime.py](python/tests/runtime/python/monty/test_runtime.py)
- [python/tests/utils/test_width.py](python/tests/utils/test_width.py)
- [ruff.toml](ruff.toml)
- [scripts/check_normalize_renames.py](scripts/check_normalize_renames.py)
- [scripts/gen_width_table.py](scripts/gen_width_table.py)
- [typescript/packages/browser/src/resource/registry.test.ts](typescript/packages/browser/src/resource/registry.test.ts)
- [typescript/packages/browser/src/resource/s3/config.ts](typescript/packages/browser/src/resource/s3/config.ts)
- [typescript/packages/core/src/commands/builtin/generic/head.ts](typescript/packages/core/src/commands/builtin/generic/head.ts)
- [typescript/packages/core/src/commands/builtin/generic/wc.ts](typescript/packages/core/src/commands/builtin/generic/wc.ts)
- [typescript/packages/node/src/resource/s3_aliases.test.ts](typescript/packages/node/src/resource/s3_aliases.test.ts)
- [typescript/packages/node/src/resource/state_round_trip.test.ts](typescript/packages/node/src/resource/state_round_trip.test.ts)

</details>



This section provides a high-level overview of how to set up the development environment, run tests and the integration battery, utilize pre-commit hooks, and contribute across both Python and TypeScript sides of the Mirage monorepo.

---

### Development Lifecycle Overview

Mirage is a multi-language monorepo containing both Python and TypeScript implementations of the virtual filesystem. Developers manage dependencies using `uv` for Python and `pnpm` for TypeScript. The development process revolves around maintaining parity between these implementations through consistent testing, linting, and specification validation.

The core components interact as follows:

```mermaid
graph LR
    subgraph "Python Space"
        PY_CLI["mirage.cli.main:main"]
        PY_SRV["mirage.server.daemon:app"]
        PY_WREG["mirage.server.daemon:WorkspaceRegistry"]
    end

    subgraph "TypeScript Space"
        TS_CORE["@struktoai/mirage-core"]
        TS_CLI["@struktoai/mirage-cli"]
        TS_NODE["@struktoai/mirage-node"]
    end

    subgraph "External Dependencies"
        REDIS["Redis 7 (Sidecar)"]
        MONGO["MongoDB 8"]
    end

    PY_CLI -- "FastAPI/HTTP" --> PY_SRV
    PY_SRV -- "Registry" --> PY_WREG
    TS_NODE -- "Cache/Index" --> REDIS
    PY_SRV -- "Persistence" --> MONGO
```

This mapping emphasizes the separation yet interaction of Python and TypeScript SDKs and their dependencies on shared infrastructure services such as Redis and MongoDB for caching and persistence.

**Sources:** [[python/pyproject.toml:62-63]](), [[python/mirage/server/daemon.py:1-50]](), [[.github/workflows/test_python.yml:47-66]](), [[typescript/package.json:70-78]]()

---

### Repository Layout & Tooling

The repository’s structure supports independent development of Python and TypeScript SDKs while sharing common resources like examples and documentation:

| Component          | Path         | Tooling                          |
|--------------------|--------------|---------------------------------|
| **Python SDK**     | `python/`     | `uv`, `pytest`, `mypy`, `ruff`  |
| **TypeScript SDK** | `typescript/` | `pnpm`, `vitest`, `eslint`, `prettier` |
| **Examples**       | `examples/`   | Environment-aware `.env` loading |
| **Data Fixtures**  | `data/`       | Shared binary/text files for tests |
| **Conformance**    | `conformance/`| JSON specs for command behavior |

Each SDK directory contains its own dependency and build configuration files allowing isolated environment management.

For a comprehensive overview of the monorepo structure, toolchains (uv, pnpm), workflow setups, and lint configurations, see the detailed [Repository Layout & Tooling](#8.1) page.

**Sources:** [[python/pyproject.toml:254-268]](), [[typescript/package.json:6-17]](), [[.github/workflows/pre-commit.yml:62-82]]()

---

### CI/CD & Code Quality

Code quality is maintained via extensive GitHub Actions workflows coupled with pre-commit hooks enforcing style and correctness across both language ecosystems:

- **Pre-commit Hooks:** The pre-commit CI job runs all hooks using the `uv` environment, covering Python formatting (YAPF), import sorting (isort), linting (ruff), YAML/JSON checks, and TypeScript formatting and linting scripts [[.github/workflows/pre-commit.yml:23-90]]().

- **Parity and Drift Checks:** Scripts generate and compare width tables, spec files, and layout parity to ensure Python and TypeScript implementations remain aligned [[.github/workflows/pre-commit.yml:83-112]]().

- **CLI Exit Code Propagation Tests:** Specialized smoke tests validate shell behavior, `pipefail`, job background wait, and exit code consistency via the Mirage CLI [[.github/workflows/test_cli.yml:116-180]]().

- **Command Limits Validation:** CI verifies configured per-mount command limits such as maximum lines and truncation behaviors to ensure resource constraints are respected [[.github/workflows/test_cli.yml:197-214]]().

Overall, the workflows handle installation, testing, linting, and coverage across Python and TypeScript, relying on Redis and MongoDB test services.

For complete details on GitHub workflows, reusable actions, caching strategies, and gate scripts, see [CI/CD & Code Quality](#8.2).

**Sources:** [[.github/workflows/pre-commit.yml:1-101]](), [[.github/workflows/test_cli.yml:1-220]]()

---

### Testing Strategy

Testing ensures functional parity and correctness between language implementations. The CI runs:

```mermaid
graph TD
    subgraph "Verification Pipeline"
        direction TB
        V1["uv sync --all-extras"] --> V2["pnpm install && build"]
        V2 --> V3["pytest (python/tests)"]
        V2 --> V4["pnpm test (typescript/packages)"]
        V3 --> V5["check_example.py (Python Truth)"]
        V4 --> V6["check_example.py (TypeScript Truth)"]
    end

    subgraph "Services"
        S1["redis:7"]
        S2["mongo:8"]
    end

    V3 -.-> S1
    V3 -.-> S2
    V4 -.-> S1
```

- **Unit Tests:** Cover individual components, utilities, and resources [[typescript/packages/node/package.json:50-50]]().

- **Golden-file Integration Tests:** Output from tests is compared against committed "truth" files in `integ/truth` for both Python and TypeScript variants [[.github/workflows/test_python.yml:108-136]](), [[.github/workflows/test_typescript.yml:99-140]]().

- **Python-FS Shim Tests:** Specific tests validate the WASM-bridged Python filesystem in the TypeScript environment [[.github/workflows/test_typescript.yml:143-171]]().

- **Import Isolation:** Tests confirm agent-related optional dependencies do not cause unwanted transitive imports, enforcing strict dependency boundaries [[.github/workflows/test_python.yml:130-188]]().

Run targeted test suites or individual tests for efficient iteration and debugging.

For additional information on test layout, suite composition, the tests-mirror-sources rule, and executing targeted runs, see [Testing Strategy](#8.3).

**Sources:** [[.github/workflows/test_python.yml:135-190]](), [[.github/workflows/test_typescript.yml:126-160]]()

---

### Integration Battery (integ/)

The integration battery is a key cross-language test corpus defined declaratively in JSON. It exercises Mirage’s shell, resources, sessions, and runtime facets, running across Python and TypeScript implementations to ensure end-to-end consistency.

- **Cross-language Suites:** Structured bash/unix/crossmount tests exercise resource layers, mounts, and session runtimes [[.github/workflows/test_integ.yml:6-130]]().

- **Mock Provider Servers:** The battery includes mock SaaS and API servers simulating GitHub, Google Workspace, Slack, Notion, Dropbox, and others, with Prisma schemas and fixtures for state [[integ/server/langfuse_compose.yml:1-128]]().

- **Spec & Conformance Gates:** Strict checks enforce command and resource spec parity, detect drift, and validate alignment with GNU tool behaviors [[integ/runners/tools/gate_selftest.py:10-201]]().

Both Python and TypeScript runners operate the battery, validating the shared JSON targets and exception files, ensuring parity at behavioral and API contract levels.

For a thorough guide to the integration battery, mock servers, and parity gates, see [Integration Battery (integ/)](#8.4).

**Sources:** [[.github/workflows/test_integ.yml:1-130]](), [[integ/server/langfuse_compose.yml:1-128]](), [[integ/runners/tools/gate_selftest.py:1-201]]()

---

### Pre-commit Hooks Usage

Pre-commit hooks automate code style checks, linting, formatting, and spec validation, helping maintain consistent hygiene across the Python and TypeScript environments.

- The project uses `.pre-commit-config.yaml` to configure hooks including Python YAPF, isort, ruff, mypy checks, and hooks for managing TypeScript formatting and linting in `typescript/scripts/precommit-run.sh` [[.pre-commit-config.yaml:1-172]]().

- The hooks also check for code and spec drift and execute parity checks between language implementations.

- Developers should run `pre-commit run --all-files` manually or automatically before commits.

Comprehensive pre-commit configuration and CI integration reinforce quality gates in the development cycle.

---

### Contributing Code

Contributions require managing both sides of the monorepo:

- **Python Development:** Use `uv` to manage Python virtual environments and dependencies; tests and builds are done within the `python/` folder [[.github/workflows/test_python.yml:70-135]]().

- **TypeScript Development:** Use `pnpm` to install dependencies, run builds, tests, and generate Prisma clients for integration testing [[.github/workflows/test_typescript.yml:60-110]]().

- **Parity:** Ensure new built-in commands, resources, or CLI features have implementations tested and passing in both Python and TypeScript via the integration battery.

- **Change Management:** For TypeScript packages, use `@changesets/cli` to manage versions and changelogs [[typescript/package.json:14-15]]().

- **Extras & Optional Dependencies:** When adding optional dependencies on new providers or features, update Python extras in `pyproject.toml` and TypeScript peerDependencies accordingly [[python/pyproject.toml:79-174]](), [[typescript/packages/node/package.json:66-79]]().

For in-depth workflow, SDK contribution standards, and command/resource implementation guidance, see the related child pages.

---

### Bridging Natural Language Space and Code Entities

Below diagrams illustrate how system components and concepts from the natural language domain relate to code entities within the Mirage codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NL_User["User / Developer"]
        NL_Testing["Testing & Validation"]
        NL_Integration["Integration Battery"]
        NL_CLI["Command Line Interface"]
    end

    subgraph "Code Entity Space — Python"
        PY_CLI["python/mirage/cli/main.py"]
        PY_SERVER["python/mirage/server/daemon.py"]
        PY_TESTS["python/tests/"]
        PY_RUNNERS["integ/runners/python/main.py"]
    end

    subgraph "Code Entity Space — TypeScript"
        TS_CORE["typescript/packages/core/src/"]
        TS_CLI["typescript/packages/cli/src/"]
        TS_TESTS["typescript/tests/"]
        TS_RUNNERS["integ/runners/node/main.ts"]
    end

    NL_User --> PY_CLI
    NL_User --> TS_CLI
    NL_Testing --> PY_TESTS
    NL_Testing --> TS_TESTS
    NL_Integration --> PY_RUNNERS
    NL_Integration --> TS_RUNNERS
    NL_CLI --> PY_SERVER
    NL_CLI --> TS_CLI
```

```mermaid
flowchart LR
    subgraph "Monorepo SDKs"
        PY_SDK["python/ — Mirage Python SDK"]
        TS_SDK["typescript/packages/core — Mirage TypeScript Core"]
        TS_NODE["typescript/packages/node — Node-specific resources"]
        TS_AGENT["typescript/packages/agents — Agent integrations"]
    end

    subgraph "Tooling & Infrastructure"
        UV["uv (Python environment)"]
        PNPM["pnpm (TypeScript environment)"]
        REDIS["Redis Service (Cache)"]
        MONGO["MongoDB Service (Persistence)"]
    end

    PY_SDK -- "Dependency & Runtime" --> UV
    TS_SDK -- "Dependency & Build" --> PNPM
    TS_NODE -- "Cache Client" --> REDIS
    PY_SDK -- "Cache Client" --> REDIS
    PY_SDK -- "DB Persistence" --> MONGO
```

---

### Summary

Mirage development involves coordinated efforts across Python and TypeScript SDKs using respective environment managers (`uv` and `pnpm`). The repository structure supports clean separation with shared fixtures, examples, and specs.

High code quality is enforced through:

- Pre-commit hooks,
- Rigorous CI with unit, integration, and parity tests,
- Cross-language integration battery with mock servers,
- Automated spec and layout drift validation.

Contributions should maintain the cross-language parity and pass all gates before merging. For detailed instructions on each aspect, please refer to the corresponding child pages:

- [Repository Layout & Tooling](#8.1)
- [CI/CD & Code Quality](#8.2)
- [Testing Strategy](#8.3)
- [Integration Battery (integ/)](#8.4)

**Sources:**  
[[.github/workflows/pre-commit.yml:1-101]](), [[.github/workflows/test_cli.yml:1-220]](), [[.github/workflows/test_python.yml:1-190]](), [[.github/workflows/test_typescript.yml:1-185]](), [[.github/workflows/test_integ.yml:1-130]](), [[integ/runners/tools/gate_selftest.py:1-201]](), [[integ/server/langfuse_compose.yml:1-128]](), [[python/pyproject.toml:79-174]](), [[typescript/package.json:14-15]](), [[typescript/packages/node/package.json:66-79]]()

---

# Page: Repository Layout & Tooling

# Repository Layout & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/typescript/agents/dsh.mdx](docs/typescript/agents/dsh.mdx)
- [examples/typescript/package.json](examples/typescript/package.json)
- [integ/fixtures/wc/width.json](integ/fixtures/wc/width.json)
- [integ/package.json](integ/package.json)
- [integ/unix/wc/geometry.json](integ/unix/wc/geometry.json)
- [python/mirage/accessor/jaeger.py](python/mirage/accessor/jaeger.py)
- [python/mirage/commands/builtin/generic/head.py](python/mirage/commands/builtin/generic/head.py)
- [python/mirage/commands/builtin/generic/wc.py](python/mirage/commands/builtin/generic/wc.py)
- [python/mirage/core/api/client.py](python/mirage/core/api/client.py)
- [python/mirage/core/api/oauth.py](python/mirage/core/api/oauth.py)
- [python/mirage/core/box/client.py](python/mirage/core/box/client.py)
- [python/mirage/core/box/constants.py](python/mirage/core/box/constants.py)
- [python/mirage/core/dify/client.py](python/mirage/core/dify/client.py)
- [python/mirage/core/discord/client.py](python/mirage/core/discord/client.py)
- [python/mirage/core/dropbox/client.py](python/mirage/core/dropbox/client.py)
- [python/mirage/core/github/client.py](python/mirage/core/github/client.py)
- [python/mirage/utils/generated/__init__.py](python/mirage/utils/generated/__init__.py)
- [python/mirage/utils/generated/width_data.py](python/mirage/utils/generated/width_data.py)
- [python/mirage/utils/width.py](python/mirage/utils/width.py)
- [python/pyproject.toml](python/pyproject.toml)
- [python/tests/commands/builtin/databricks_volume/test_wc.py](python/tests/commands/builtin/databricks_volume/test_wc.py)
- [python/tests/commands/builtin/disk/test_wc.py](python/tests/commands/builtin/disk/test_wc.py)
- [python/tests/commands/builtin/generic/test_wc.py](python/tests/commands/builtin/generic/test_wc.py)
- [python/tests/core/api/test_client.py](python/tests/core/api/test_client.py)
- [python/tests/utils/test_width.py](python/tests/utils/test_width.py)
- [python/uv.lock](python/uv.lock)
- [ruff.toml](ruff.toml)
- [scripts/check_layout_parity.py](scripts/check_layout_parity.py)
- [scripts/gen_width_table.py](scripts/gen_width_table.py)
- [spec/layout_exceptions.json](spec/layout_exceptions.json)
- [typescript/package.json](typescript/package.json)
- [typescript/packages/agents/package.json](typescript/packages/agents/package.json)
- [typescript/packages/browser/package.json](typescript/packages/browser/package.json)
- [typescript/packages/cli/package.json](typescript/packages/cli/package.json)
- [typescript/packages/core/package.json](typescript/packages/core/package.json)
- [typescript/packages/core/src/commands/builtin/generic/head.ts](typescript/packages/core/src/commands/builtin/generic/head.ts)
- [typescript/packages/core/src/commands/builtin/generic/wc.ts](typescript/packages/core/src/commands/builtin/generic/wc.ts)
- [typescript/packages/core/src/context/session_context_fallback.test.ts](typescript/packages/core/src/context/session_context_fallback.test.ts)
- [typescript/packages/core/src/core/api/client.test.ts](typescript/packages/core/src/core/api/client.test.ts)
- [typescript/packages/core/src/core/api/client.ts](typescript/packages/core/src/core/api/client.ts)
- [typescript/packages/core/src/core/api/oauth.ts](typescript/packages/core/src/core/api/oauth.ts)
- [typescript/packages/core/src/core/discord/client.test.ts](typescript/packages/core/src/core/discord/client.test.ts)
- [typescript/packages/core/src/core/notion/_oauth.test.ts](typescript/packages/core/src/core/notion/_oauth.test.ts)
- [typescript/packages/core/src/runtime/python/monty/tree.test.ts](typescript/packages/core/src/runtime/python/monty/tree.test.ts)
- [typescript/packages/core/src/runtime/python/monty/tree.ts](typescript/packages/core/src/runtime/python/monty/tree.ts)
- [typescript/packages/core/src/workspace/dispatcher/lineage.test.ts](typescript/packages/core/src/workspace/dispatcher/lineage.test.ts)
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
- [typescript/packages/opencode/package.json](typescript/packages/opencode/package.json)
- [typescript/packages/server/package.json](typescript/packages/server/package.json)
- [typescript/pnpm-lock.yaml](typescript/pnpm-lock.yaml)

</details>



This page details the structural organization and developer tooling of the Mirage monorepo. Mirage is a unified virtual filesystem project designed to bridge multiple AI tools and resources behind a consistent interface. It supports parallel Python and TypeScript SDKs and CLI tools with a concerted effort to maintain parity and cross-language extensibility.

---

## Monorepo Structure

Mirage adopts a language- and functionality-oriented directory layout to cleanly separate concerns between the Python and TypeScript implementations and their shared assets.

### Directory Map

| Directory      | Purpose                                                                                     | Tooling                               |
| -------------- | ------------------------------------------------------------------------------------------- | ----------------------------------- |
| `python/`      | Core Python package implementation including the CLI and FastAPI-based daemon server.       | `uv`, `pytest`, `ruff`, `pre-commit` |
| `typescript/`  | TypeScript monorepo covering core runtime, resources, CLI, server, agents, and browser code.| `pnpm`, `vitest`, `eslint`, `tsup` |
| `integ/`       | Cross-language integration tests, mock API servers, and conformance runners.                | `tsx`, `prisma`                     |
| `examples/`    | Usage examples showcasing the Python and TypeScript SDKs in action for various resources.   | —                                   |
| `docs/`        | Documentation source documents and markdown content.                                       | —                                   |
| `data/`        | Static test and demo fixtures (e.g., parquet files, PDFs, audio samples).                    | —                                   |
| `spec/`        | Specification data and configuration files related to layout and parity checks.             | —                                   |
| `conformance/` | Test corpus comparing Mirage builtins to GNU utilities for conformance assurance.           | —                                   |
| `plugins/`     | Extension point plugins including the DeepSeek Harness integration.                          | —                                   |
| `scripts/`     | Utilities for parity checks, code generation, and general repository maintenance.           | Python scripts                      |

This partitioning ensures clear boundaries between major technology choices with shared components, promoting coherent evolution and parallelism.

### Data Flow Diagram

```mermaid
graph TD
    subgraph "Root Context"
        ENV[".env.development"]
        DATA["data/ fixtures"]
    end

    subgraph "Python Workspace"
        PY_SRC["python/mirage/"]
        PY_TEST["python/tests/"]
        UV["uv sync --all-extras"]
    end

    subgraph "TypeScript Workspace"
        TS_CORE["typescript/packages/core/"]
        TS_NODE["typescript/packages/node/"]
        PNPM["pnpm install/build"]
    end

    subgraph "Examples"
        EX_PY["examples/python/"]
        EX_TS["examples/typescript/"]
    end

    ENV -.-> EX_PY
    ENV -.-> EX_TS
    DATA -.-> PY_TEST
    DATA -.-> EX_PY
    DATA -.-> EX_TS
    PY_SRC --> EX_PY
    TS_CORE --> TS_NODE
    TS_NODE --> EX_TS
```

**Sources:** `[python/pyproject.toml:1-63]()`, `[typescript/package.json:6-16]()`

---

## Python Tooling & Configuration

The Python SDK and CLI reside in the `python/` directory. This side uses the `uv` tool for fast environment management and dependency resolution.

### Dependency Management

Dependencies are declared primarily in `python/pyproject.toml` following PEP 621, with `uv.lock` providing a reproducible lockfile format.

- Core runtime dependencies include:
  - `tree-sitter`, `fastapi`, `uvicorn` for server and parsing.
  - `httpx`, `aiofiles` for HTTP and file IO.
  - `mcp` for model compatibility processing.  
- The dependency tree is modularized by optional extras for resource backends (e.g., `s3`, `redis`, `postgres`) and agent frameworks (e.g., `openai`, `pydantic-ai`, `agno`).
- Conflicts are declared in `uv.lock` to avoid incompatible combos such as `camel` vs. `openai` [python/uv.lock:1-45](), [python/pyproject.toml:37-252]().

### CLI Entrypoint

The `mirage` CLI command maps to `mirage.cli.main:main` as declared in the project scripts section:

```toml
[project.scripts]
mirage = "mirage.cli.main:main"
```

### Linting and Testing

- Code quality checks use `ruff` alongside `flake8`, configured to ignore generated files such as gRPC stubs.
- Tests run with `pytest` using `asyncio` support and coverage reporting for the Mirage package subtree.
- Pre-commit hooks are configured to enforce linting and formatting.

**Sources:** `[python/pyproject.toml:1-63]()`, `[python/uv.lock:1-45]()`

---

## TypeScript Tooling & Configuration

The TypeScript SDK and related tools live under `typescript/` organized as a workspace monorepo managed by `pnpm`.

### Package Architecture

Key packages under `typescript/packages/` include:

| Package                      | Responsibility                                          | 
| ---------------------------- | ------------------------------------------------------ | 
| `@struktoai/mirage-core`     | Core runtime, VFS kernel, shell parsing, command registry [typescript/packages/core/package.json]() |
| `@struktoai/mirage-node`     | Node-specific resource implementations, FUSE mounts, `fs-monkey` shims [typescript/packages/node/package.json]() |
| `@struktoai/mirage-browser`  | Browser safe resources and Pyodide WASM Python runtime [typescript/packages/browser/package.json]() |
| `@struktoai/mirage-agents`   | Agent framework adapters: LangChain, Vercel AI SDK, OpenAI [typescript/packages/agents/package.json]() |
| `@struktoai/mirage-cli`      | CLI executable package, mirage command entrypoint [typescript/packages/cli/package.json]() |
| `@struktoai/mirage-server`   | Fastify-based daemon for remote workspace management [typescript/packages/server/package.json]() |

### Build & Workspace Scripts

The root `typescript/package.json` scripts orchestrate the workspace:

- `pnpm -r --filter './packages/*' build` compiles all packages.
- `pnpm -r --filter './packages/*' test` runs tests across packages.
- `pnpm mirage` runs the CLI binary.

Overrides and version lock guarantees are managed via `pnpm-lock.yaml`. 

**Sources:** `[typescript/package.json:6-16]()`, `[typescript/pnpm-lock.yaml:1-54]()`

---

## Layout Parity Checks

Mirage maintains strict parity between the Python and TypeScript sides by checking filesystem layout and module correspondence.

- The `scripts/check_layout_parity.py` script scans both code bases to detect discrepancies.
- Exceptions for deliberate splits (e.g., certain Python-only runtime modules, TypeScript-only browser code) are declared in `spec/layout_exceptions.json`.
- Parity ensures functionality can be symmetrically developed, tested, and maintained, reducing divergence risk.

---

## Lint Configuration

- TypeScript uses ESLint configured with recommended rules (`@eslint/js`), `eslint-config-prettier`, and TypeScript-specific linting via `typescript-eslint`.
- Prettier handles code formatting consistency.
- The Python side uses `ruff` and `flake8` with configured ignores for generated and external files.
- Both sides use pre-commit hooks to enforce standards before commit.

---

## Summary Diagram: Repository & Workflow Bridges

```mermaid
graph LR
  subgraph NL["Natural Language Space"]
    A["Python SDK & CLI"]
    B["TypeScript SDK & CLI (monorepo)"]
    C["Examples & Data Fixtures"]
    D["Integration Battery & Conformance"]
  end
  
  subgraph Code["Code Entity Space"]
    P_PY["python/mirage/"]
    P_CLI["mirage.cli.main:main"]
    P_PYPROJ["python/pyproject.toml + uv.lock"]
    T_CORE["typescript/packages/core/"]
    T_NODE["typescript/packages/node/"]
    T_AGENTS["typescript/packages/agents/"]
    T_CLI["typescript/packages/cli/"]
    T_SERVER["typescript/packages/server/"]
    T_PKGJSON["typescript/package.json + pnpm-lock.yaml"]
    EX_PY["examples/python/"]
    EX_TS["examples/typescript/"]
    INTEG["integ/ battery and servers"]
  end

  A --> P_PY
  A --> P_CLI
  A --> P_PYPROJ

  B --> T_CORE
  B --> T_NODE
  B --> T_AGENTS
  B --> T_CLI
  B --> T_SERVER
  B --> T_PKGJSON

  C --> EX_PY
  C --> EX_TS
  D --> INTEG

  P_PYPROJ --> UV["uv tooling"]
  T_PKGJSON --> PNPM["pnpm tooling"]
```

---

## Build and Environment Setup

### Python Setup

1. Install the `uv` tool (https://github.com/uv/uv).
2. From the `python/` directory, run:

   ```
   uv sync --all-extras
   ```

   This installs all core and optional dependencies and sets up the virtual environment.

3. The `mirage` CLI becomes available within the environment.

### TypeScript Setup

1. Install `pnpm` (https://pnpm.io/).
2. From the `typescript/` directory, run:

   ```
   pnpm install
   ```

3. Build all packages:

   ```
   pnpm build
   ```

4. To run the CLI:

   ```
   pnpm mirage
   ```

---

**Sources:**  
`[python/pyproject.toml:1-252]()`,  
`[python/uv.lock:1-45]()`,  
`[typescript/package.json:1-84]()`,  
`[typescript/pnpm-lock.yaml:1-54]()`,  
`[typescript/packages/core/package.json:1-130]()`,  
`[typescript/packages/node/package.json:1-151]()`,  
`[typescript/packages/cli/package.json:1-67]()`,  
`[integ/package.json:1-93]()`,  
`[spec/layout_exceptions.json:1-83]()`,  
`scripts/check_layout_parity.py`

---

# Page: CI/CD & Code Quality

# CI/CD & Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/integ-battery-setup/action.yml](.github/actions/integ-battery-setup/action.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/test_cli.yml](.github/workflows/test_cli.yml)
- [.github/workflows/test_install.yml](.github/workflows/test_install.yml)
- [.github/workflows/test_integ.yml](.github/workflows/test_integ.yml)
- [.github/workflows/test_python.yml](.github/workflows/test_python.yml)
- [.github/workflows/test_typescript.yml](.github/workflows/test_typescript.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [examples/typescript/browser/src/box_pkce.ts](examples/typescript/browser/src/box_pkce.ts)
- [examples/typescript/browser/src/dropbox_pkce.ts](examples/typescript/browser/src/dropbox_pkce.ts)
- [examples/typescript/browser/src/gdocs_pkce.ts](examples/typescript/browser/src/gdocs_pkce.ts)
- [examples/typescript/browser/src/gdrive_pkce.ts](examples/typescript/browser/src/gdrive_pkce.ts)
- [examples/typescript/browser/src/html.ts](examples/typescript/browser/src/html.ts)
- [examples/typescript/discord/discord_browser/server.ts](examples/typescript/discord/discord_browser/server.ts)
- [examples/typescript/slack/slack_browser/server.ts](examples/typescript/slack/slack_browser/server.ts)
- [integ/fixtures/github/empty.json](integ/fixtures/github/empty.json)
- [integ/fixtures/wc/width.json](integ/fixtures/wc/width.json)
- [integ/root.py](integ/root.py)
- [integ/runners/tools/check_case_targets.py](integ/runners/tools/check_case_targets.py)
- [integ/runners/tools/gate_selftest.py](integ/runners/tools/gate_selftest.py)
- [integ/server/langfuse_compose.yml](integ/server/langfuse_compose.yml)
- [integ/unix/wc/geometry.json](integ/unix/wc/geometry.json)
- [integ/watch/backends.py](integ/watch/backends.py)
- [python/mirage/cli/settings.py](python/mirage/cli/settings.py)
- [python/mirage/commands/builtin/generic/head.py](python/mirage/commands/builtin/generic/head.py)
- [python/mirage/commands/builtin/generic/wc.py](python/mirage/commands/builtin/generic/wc.py)
- [python/mirage/server/paths.py](python/mirage/server/paths.py)
- [python/mirage/utils/generated/__init__.py](python/mirage/utils/generated/__init__.py)
- [python/mirage/utils/generated/width_data.py](python/mirage/utils/generated/width_data.py)
- [python/mirage/utils/width.py](python/mirage/utils/width.py)
- [python/tests/cli/test_settings.py](python/tests/cli/test_settings.py)
- [python/tests/commands/builtin/databricks_volume/test_wc.py](python/tests/commands/builtin/databricks_volume/test_wc.py)
- [python/tests/commands/builtin/disk/test_wc.py](python/tests/commands/builtin/disk/test_wc.py)
- [python/tests/commands/builtin/generic/test_wc.py](python/tests/commands/builtin/generic/test_wc.py)
- [python/tests/runtime/python/monty/test_execution.py](python/tests/runtime/python/monty/test_execution.py)
- [python/tests/runtime/python/monty/test_runtime.py](python/tests/runtime/python/monty/test_runtime.py)
- [python/tests/server/test_app.py](python/tests/server/test_app.py)
- [python/tests/server/test_paths.py](python/tests/server/test_paths.py)
- [python/tests/utils/test_width.py](python/tests/utils/test_width.py)
- [ruff.toml](ruff.toml)
- [scripts/check_normalize_renames.py](scripts/check_normalize_renames.py)
- [scripts/gen_width_table.py](scripts/gen_width_table.py)
- [typescript/packages/browser/src/resource/registry.test.ts](typescript/packages/browser/src/resource/registry.test.ts)
- [typescript/packages/browser/src/resource/s3/config.ts](typescript/packages/browser/src/resource/s3/config.ts)
- [typescript/packages/cli/src/config.ts](typescript/packages/cli/src/config.ts)
- [typescript/packages/cli/src/settings.test.ts](typescript/packages/cli/src/settings.test.ts)
- [typescript/packages/cli/src/settings.ts](typescript/packages/cli/src/settings.ts)
- [typescript/packages/core/src/commands/builtin/generic/head.ts](typescript/packages/core/src/commands/builtin/generic/head.ts)
- [typescript/packages/core/src/commands/builtin/generic/wc.ts](typescript/packages/core/src/commands/builtin/generic/wc.ts)
- [typescript/packages/node/src/resource/s3_aliases.test.ts](typescript/packages/node/src/resource/s3_aliases.test.ts)
- [typescript/packages/node/src/resource/state_round_trip.test.ts](typescript/packages/node/src/resource/state_round_trip.test.ts)
- [typescript/packages/server/src/app.test.ts](typescript/packages/server/src/app.test.ts)
- [typescript/packages/server/src/paths.test.ts](typescript/packages/server/src/paths.test.ts)
- [typescript/packages/server/src/paths.ts](typescript/packages/server/src/paths.ts)

</details>



This page details the automated quality assurance pipelines and local linting configurations used in the Mirage monorepo. Mirage employs a multi-stage CI/CD strategy to ensure consistency across its Python and TypeScript implementations, utilizing GitHub Actions for integration testing and `pre-commit` for code style enforcement and code quality gates.

## GitHub Actions Workflows

Mirage uses several primary workflows to validate code changes, each serving distinct roles in the test and quality lifecycle:

- `test_python.yml` — Runs Python unit tests, type checks, examples, and runtime tests.
- `test_typescript.yml` — Runs TypeScript build, type checking, tests, and examples.
- `test_cli.yml` — Performs CLI-level exit code validation and smoke tests.
- `test_integ.yml` — Runs complex integration battery scenarios involving multiple backends and services.
- `test_install.yml` — Tests installation of core and extras for Python and TypeScript packages.
- `pre-commit.yml` — Runs pre-commit hooks for linting, formatting, type checks, and parity gating.

All workflows are triggered on pushes and pull requests targeting the `main` branch and support manual dispatch [.github/workflows/test_python.yml:6-16](), [.github/workflows/test_typescript.yml:6-16](), [.github/workflows/test_integ.yml:6-17]().

### Python Test Suite (`test_python.yml`)

The Python test workflow orchestrates the core validation of all Python code under `python/` and examples under `examples/python/`.

- **Environment Setup**: Uses the `uv` tool to install dependencies with `uv sync --all-extras --no-extra camel` to skip the slow "camel" extra initially [.github/workflows/test_python.yml:82-89]().

- **Unit and Integration Tests**: Runs `pytest` in parallel with selective ignores to speed up tests (e.g., agent camel code) [.github/workflows/test_python.yml:108-137]().

- **Example Output Validation**: Executes example scripts checking their outputs against committed truth files in `integ/truth/python/` ensuring behavioral parity and regression protection [.github/workflows/test_python.yml:138-182]().

- **Extras Isolation Tests**: Verifies that each optional package group can be installed and imported independently to catch accidental dependency leaks [.github/workflows/test_python.yml:183-189]().

- **Runtime Tests**: Downloads and caches external runtime environments like CPython WASI and QuickJS to validate sandboxed Python execution [.github/workflows/test_python.yml:190-230]().

- **Caching**: Uses GitHub Actions cache for Python build artifacts and mypy incremental caches, speeding up repeated runs [.github/workflows/test_python.yml:95-102]().

### TypeScript Test Suite (`test_typescript.yml`)

Mirage's TypeScript workflow targets the code under `typescript/packages/` and the `examples/typescript/` directory.

- **Build Step**: Runs `pnpm -r build` on all packages necessary for tests including `@struktoai/mirage-core`, `node`, and `browser` [.github/workflows/test_typescript.yml:80-86]().

- **Type Checking**: Executes `pnpm -r typecheck` to perform a full TypeScript type analysis post-build to maintain strict types [.github/workflows/test_typescript.yml:93-95]().

- **Tests**: Runs `pnpm test` against the built packages with environment variables like `REDIS_URL` supplied for integration [.github/workflows/test_typescript.yml:98-101]().

- **Example Output Validation**: Similarly to Python, runs outputs against the truth files under `integ/truth/typescript/` [.github/workflows/test_typescript.yml:108-140]().

- **Python Filesystem Bridge**: Runs example `pyodide_vfs.json` which demonstrates interaction between TypeScript and Python code bases via the virtual filesystem interface [.github/workflows/test_typescript.yml:143-170]().

- **Caching**: Utilizes node and pnpm caching strategies, including caching of node_modules and build artifacts, to speed up CI runs.

### Integration Battery (`test_integ.yml`)

This workflow runs a sophisticated integration battery that spans backend resources, external service fakes, and cross-language test scenarios.

- **Service Containers**: Spins up Redis and MongoDB sidecar containers for integration tests requiring those services [.github/workflows/test_integ.yml:164-174]().

- **Change Detection and Matrix Runs**: Uses `dorny/paths-filter@v4` to detect relevant changed paths and conditionally runs jobs based on which portions of the repo were affected [.github/workflows/test_integ.yml:32-129]().

- **Build and Artifact Upload**: Builds the TypeScript packages if needed and uploads the artifact for downstream jobs to download, reducing duplicate builds [.github/workflows/test_integ.yml:130-159]().

- **Integ Test Execution**: Runs the main integration battery, mainly Python-based, validating a wide array of scenarios including those involving LanceDB, HTTP APIs, and cache persistence [.github/workflows/test_integ.yml:160-180]().

- **Fake Server Setup**: Leverages a shared fake-server fleet implemented in TypeScript under `integ/server/` to mock SaaS providers and other external dependencies [.github/actions/integ-battery-setup/action.yml:1-139]().

- **Redis and MongoDB Rehydration**: Tests run with fully populated services ensuring data correctness and integration fidelity.

### CLI Exit Code Smoke Tests (`test_cli.yml`)

This workflow validates Mirage CLI behavior, focusing on exit code propagation, shell command semantics, and job management.

- **Setup**: Builds and installs Python and TypeScript components as prerequisites [.github/workflows/test_cli.yml:50-90]().

- **Exit Code Verification**: Runs command invocations through the CLI, e.g., `false`, `echo`, pipes, and verifies the observed exit codes match expected Unix semantics [.github/workflows/test_cli.yml:115-170]().

- **Background Jobs**: Submits CLI jobs with background flags and waits for their completion ensuring the CLI job system correctly manages job states [.github/workflows/test_cli.yml:174-179]().

- **Shell Composition**: Tests POSIX shell operators like `&&` and `||` work correctly through the Mirage CLI invocation [.github/workflows/test_cli.yml:180-194]().

- **Command Limits**: Validates per-mount command runtime limits and on-exceed behavior, such as truncation or error, configured via workspace manifests [.github/workflows/test_cli.yml:195-213]().

### Installation Validation (`test_install.yml`)

Testing installation workflows validate that all Python extras and TypeScript packages can be installed correctly with isolated environments.

- **Python Install Tests**: For each Python extra, a new virtual environment is created and the extra is installed in isolation, with imports checked to prevent unwanted implicit dependencies [.github/workflows/test_install.yml:41-139]().

- **TypeScript Install Tests**: Packs core TypeScript packages and installs them into a minimal bare project verifying no optional peer deps leak into the minimal install [.github/workflows/test_install.yml:140-185]().

### Pre-commit Hooks (`pre-commit.yml`)

Mirage uses the `pre-commit` framework to enforce code style, linting, and parity checks with a comprehensive hook suite.

- **Cache Usage**: Key pre-commit environments are cached based on the `.pre-commit-config.yaml` hash to speed up subsequent runs [.github/workflows/pre-commit.yml:38-51]().

- **Python and TypeScript Builds**: TypeScript packages are fully built to ensure linting and type checks run on up-to-date artifacts [.github/workflows/pre-commit.yml:67-85]().

- **PR Gate Enforcement**: Runs the full suite of pre-commit hooks including code formatting with `yapf`, linting with `ruff`, import sorting with `isort`, YAML and TOML checks, Markdown formatting, ESLint, and TypeScript checks [.github/workflows/pre-commit.yml:78-79]().

- **Parity Validation**: Checks for spec drift, spec parity (Python vs TypeScript), layout parity, and width table drift across the monorepo to ensure consistency and catch accidental divergence [.github/workflows/pre-commit.yml:82-111]().

- **Additional Checks**: Includes validation for redundant configuration rename mappings and docs frontmatter correctness to avoid CI deployment failures [.github/workflows/pre-commit.yml:120-144]().

## Reusable GitHub Actions

A reusable action, `integ-battery-setup`, centralizes the setup steps shared by the Python- and TypeScript-hosted integration battery runs:

- Installs Python (`actions/setup-python`) and `uv` package manager.
- Installs Python dependencies with `uv sync`.
- Installs Node.js and `pnpm`, and runs `pnpm install`.
- Generates Prisma clients for TypeScript fake servers.
- Builds core Mirage TypeScript packages if needed.
- Launches supporting mock servers like `moto` for S3 and sftp for SSH.
- Starts Jaeger tracing service and seeds initial traces.
- Starts the fake servers as a single process managing multiple mocks [.github/actions/integ-battery-setup/action.yml:1-139]().

This composite action allows for transactional consistency across integration test setups and avoids duplication in multiple workflow files.

## Caching Strategy

Mirage leverages caching extensively in CI to optimize runtime:

- Python `.mypy_cache` for incremental type checking (.github/workflows/test_python.yml:95-102).
- Node.js and `pnpm` caches are enabled for dependencies (.github/workflows/test_typescript.yml).
- `uv` cache for Python environment and dependencies via `astral-sh/setup-uv` (.github/workflows/pre-commit.yml, test_python.yml, test_cli.yml).
- Pre-commit hook environments cached under user's `.cache/pre-commit` directory keyed by `.pre-commit-config.yaml` to speed up hook installation (.github/workflows/pre-commit.yml).

## Pre-commit Hook & Gate Scripts

The `.pre-commit-config.yaml` configuration governs various automated pre-push and pre-commit hooks — these run locally and in CI:

- Basic hygiene: remove trailing whitespace, fix line endings, ensure final newline.
- Syntax and style checks: `yapf` for Python formatting, `ruff` for linting and code quality.
- Upgrade checks: `pyupgrade` for modernizing Python syntax.
- Sort imports with `isort`.
- YAML and TOML format validators (`yamllint`, `check-toml`).
- Markdown formatting with `mdformat`.
- TypeScript and JavaScript: Prettier formatting and ESLint linting helpers wrapped in `integ` and `typescript` local hooks.
- Dead code removal checks with `knip` in TypeScript.
- Custom hooks for integration suite typechecks and test pathspec enforcement to enforce test path discipline.
- Parity and drift checks are integrated into CI runs calling scripts like `gen_specs.py`, `check_spec_parity.py`, and `check_layout_parity.py` to assert code and generated data consistency [.pre-commit-config.yaml:1-171]().

## CI/CD to Code Entity Mapping

The following diagram maps the natural language concepts of the CI/CD workflows to specific code entities and files they invoke:

```mermaid
graph TD
    subgraph "GitHub Actions Workflows"
        t_integ["test_integ.yml"]
        t_cli["test_cli.yml"]
        t_python["test_python.yml"]
        t_ts["test_typescript.yml"]
        pre_commit["pre-commit.yml"]
    end

    subgraph "Code Entities & Artifacts"
        check_example["integ/check_example.py"]
        gate_selftest["integ/runners/tools/gate_selftest.py"]
        gen_specs["scripts/gen_specs.py"]
        check_spec_parity["scripts/check_spec_parity.py"]
        redis_cache["Redis Service (sidecar)"]
        mongo_db["MongoDB Service (sidecar)"]
        python_tests["python/tests/"]
        typescript_tests["typescript/packages/**/test"]
        fake_servers["integ/server/launcher/main.ts"]
        cli["mirage CLI executable"]
    end

    t_integ -->|Runs tests using| fake_servers
    t_integ -->|Runs python tests| python_tests
    t_integ -->|Runs with Redis| redis_cache
    t_integ -->|Runs with MongoDB| mongo_db
    t_cli -->|Invokes CLI smoke tests| cli
    t_cli -->|Uses check_example| check_example
    t_python -->|Runs unit and example tests| python_tests
    t_python -->|Runs parity check| check_spec_parity
    t_ts -->|Runs TypeScript tests and examples| typescript_tests
    pre_commit -->|Runs parity checks| gen_specs
    pre_commit -->|Runs parity checks| check_spec_parity
    pre_commit -->|Runs gate selftests| gate_selftest
```

## Truth-Based Testing Flow

Mirage's integration and example tests rely heavily on "truth files," JSON manifests that capture expected output, exit codes, and error lines of commands run against various resource mounts. This generates a powerful cross-language parity validation system.

The flow:

```mermaid
sequenceDiagram
    participant CI as GitHub Action Runner
    participant ExampleChecker as integ/check_example.py
    participant ExampleScript as Example (in examples)
    participant TruthFile as integ/truth/<lang>/<name>.json

    CI ->> ExampleChecker: Run against truth file
    ExampleChecker ->> TruthFile: Load expected commands & outputs
    ExampleChecker ->> ExampleScript: Execute
    ExampleScript -->> ExampleChecker: Outputs and exit status
    ExampleChecker ->> ExampleChecker: Compare output line-by-line with truth
    alt Output matches truth
        ExampleChecker -->> CI: Success (0)
    else
        ExampleChecker -->> CI: Failure (non-zero)
    end
```

This strategy ensures changes in one language's implementation do not diverge undetected from the other, preserving library behavior and correctness under continuous integration.

## Summary of CI Commands

| Task                         | Command/Script                                  | Directory       |
| ---------------------------- | ---------------------------------------------- | --------------- |
| Python dependencies install   | `uv sync --all-extras`                         | `python/`       |
| Python unit and integration tests | `uv run pytest -n 4 --dist worksteal`     | `python/`       |
| Python example output checks  | `python3 integ/check_example.py <truthfile>`  | root            |
| Python extras install & import check | custom matrix loop in `test_python.yml`   | `python/`       |
| TypeScript build & test       | `pnpm -r build`, `pnpm -r typecheck`, `pnpm test` | `typescript/`  |
| TypeScript example output check| `python3 integ/check_example.py <truthfile> --variant typescript` | root |
| Integration battery           | `python integ/runners/python/main.py --target=<name>` | root        |
| CLI exit code smoke tests     | Bash scripts invoking `mirage execute`, `mirage job wait` | root        |
| Pre-commit hook run           | `pre-commit run --all-files`                   | root            |
| Spec generation               | `python scripts/gen_specs.py`                   | root            |
| Spec parity check             | `python scripts/check_spec_parity.py`           | root            |
| Layout parity check           | `python scripts/check_layout_parity.py --strict`| root            |
| Width table generation        | `python scripts/gen_width_table.py`              | root           |

---

Sources:  
- [.github/workflows/test_python.yml:6-230]()  
- [.github/workflows/test_typescript.yml:6-185]()  
- [.github/workflows/test_integ.yml:1-181]()  
- [.github/workflows/test_cli.yml:1-214]()  
- [.github/workflows/test_install.yml:1-185]()  
- [.github/workflows/pre-commit.yml:1-144]()  
- [.github/actions/integ-battery-setup/action.yml:1-139]()  
- [.pre-commit-config.yaml:1-171]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integ/bash/glob/bare.json](integ/bash/glob/bare.json)
- [integ/bash/glob/trailing_slash.json](integ/bash/glob/trailing_slash.json)
- [integ/bash/heredoc/reader.json](integ/bash/heredoc/reader.json)
- [python/mirage/shell/parse/heredoc/constants.py](python/mirage/shell/parse/heredoc/constants.py)
- [python/mirage/shell/parse/heredoc/line.py](python/mirage/shell/parse/heredoc/line.py)
- [python/mirage/shell/parse/heredoc/reader.py](python/mirage/shell/parse/heredoc/reader.py)
- [python/mirage/utils/glob_walk.py](python/mirage/utils/glob_walk.py)
- [python/mirage/workspace/expand/constants.py](python/mirage/workspace/expand/constants.py)
- [python/mirage/workspace/expand/globs.py](python/mirage/workspace/expand/globs.py)
- [python/tests/shell/parse/heredoc/test_line.py](python/tests/shell/parse/heredoc/test_line.py)
- [python/tests/shell/parse/heredoc/test_reader.py](python/tests/shell/parse/heredoc/test_reader.py)
- [python/tests/test_tests_mirror_sources.py](python/tests/test_tests_mirror_sources.py)
- [python/tests/utils/test_glob_walk.py](python/tests/utils/test_glob_walk.py)
- [python/tests/workspace/expand/test_globs.py](python/tests/workspace/expand/test_globs.py)
- [python/tests/workspace/test_symlinks.py](python/tests/workspace/test_symlinks.py)
- [typescript/packages/core/src/shell/parse/heredoc/constants.ts](typescript/packages/core/src/shell/parse/heredoc/constants.ts)
- [typescript/packages/core/src/shell/parse/heredoc/line.test.ts](typescript/packages/core/src/shell/parse/heredoc/line.test.ts)
- [typescript/packages/core/src/shell/parse/heredoc/line.ts](typescript/packages/core/src/shell/parse/heredoc/line.ts)
- [typescript/packages/core/src/shell/parse/heredoc/reader.test.ts](typescript/packages/core/src/shell/parse/heredoc/reader.test.ts)
- [typescript/packages/core/src/shell/parse/heredoc/reader.ts](typescript/packages/core/src/shell/parse/heredoc/reader.ts)
- [typescript/packages/core/src/utils/glob_walk.test.ts](typescript/packages/core/src/utils/glob_walk.test.ts)
- [typescript/packages/core/src/utils/glob_walk.ts](typescript/packages/core/src/utils/glob_walk.ts)
- [typescript/packages/core/src/workspace/expand/constants.ts](typescript/packages/core/src/workspace/expand/constants.ts)
- [typescript/packages/core/src/workspace/expand/glob_namespace.test.ts](typescript/packages/core/src/workspace/expand/glob_namespace.test.ts)
- [typescript/packages/core/src/workspace/expand/globs.test.ts](typescript/packages/core/src/workspace/expand/globs.test.ts)
- [typescript/packages/core/src/workspace/expand/globs.ts](typescript/packages/core/src/workspace/expand/globs.ts)
- [typescript/packages/core/src/workspace/symlinks.test.ts](typescript/packages/core/src/workspace/symlinks.test.ts)

</details>



The Mirage testing strategy ensures functional parity and reliability across its dual-language implementation (Python and TypeScript). The suite covers unit tests of core subsystems, integration tests of the Virtual Filesystem (VFS), and strict conformance testing to ensure that agent behavior remains consistent regardless of the SDK used.

Mirage enforces a rigorous mirror rule on test layout to maintain clarity and coverage: every test directory under `python/tests/` mirrors a corresponding package or directory in the `mirage/` source tree, unless specifically exempted. This enforces intuitive navigation from source to tests and helps track untested code modules.

TypeScript tests are distributed across multiple packages under `typescript/packages/`, with dedicated suites for core abstractions, node/browser parity, resource implementations, and conformance checks that mirror the Python tests.

## Test Layout and the tests-mirror-sources Rule

The Python test layout under `python/tests/` follows a strict naming and directory structure mirror of the source code under `python/mirage/`. This ensures that finding tests for a given source file is trivial: for example, `python/mirage/workspace/expand/globs.py` corresponds to tests in `python/tests/workspace/expand/test_globs.py`.

- The `tests/` directory is a namespace tree without `__init__.py` files (enforced by `test_tests_declare_no_packages()`), allowing pytest to discover test files with colliding basenames without error.  
- The mirror rule is enforced by `test_every_test_directory_mirrors_a_source_package()`, which checks each test directory has a sibling source directory in `mirage/`. A fixed set of exemption directories exist (`UNMIRRORED_DIRS`), documented with reasons.  
- Module mirror coverage is ratcheted by `test_module_mirror_coverage_holds_the_baseline()`, which counts source modules lacking a test file of the same basename prefixed with `test_`. This count is kept stable or improved, preventing silent coverage loss.

This rule drives a stable and predictable test layout and ensures new source modules have corresponding test coverage declared in an obvious location.  
Python test runners use `pytest` and respect this layout for test discovery and execution.

In the TypeScript side, tests are colocated with packages under `typescript/packages/`. Each package exposes its own test suite, commonly run with `vitest` or `jest` configured via pnpm scripts. Parity tests and conformance tests mirror functionality tested on the Python side, like resource behavior and shell parsing.

### tests-mirror-sources Key Checks Example

```python
def test_every_test_directory_mirrors_a_source_package():
    """Each test directory maps to a `mirage/` package, or is exempt above."""
    missing = [
        rel for rel in (str(d.relative_to(TESTS)) for d in _test_dirs())
        if not (SOURCE / rel).is_dir() and rel not in UNMIRRORED_DIRS
    ]
    assert not missing, (
        "these test directories mirror no mirage/ package -- move them onto "
        "the source layout, or add them to UNMIRRORED_DIRS with a reason:\n" +
        "\n".join(f"  tests/{rel}" for rel in sorted(missing)))
```

Sources: [python/tests/test_tests_mirror_sources.py:14-135]()

## Unit, Integration, and Parity Tests

### Unit Tests

Unit tests cover the smallest, most isolated code entities in both Python and TypeScript:

- **Python**:  
  Tests under `python/tests/` exercise individual modules, utility functions, and classes, e.g., glob expansion, symlink semantics, shell parsing, and resource logic ([python/tests/workspace/expand/test_globs.py](), [python/tests/workspace/test_symlinks.py]()).  
- **TypeScript**:  
  Unit tests are part of package-level suites such as `typescript/packages/core/src/workspace/expand/globs.test.ts` and resource tests, focusing on the same layered components for parity ([typescript/packages/core/src/workspace/symlinks.test.ts]()).

### Integration Tests

Integration ("integ") tests exercise cross-cutting functionality involving multiple subsystems, mounted resources, shell execution workflows, agent frameworks, and actual infrastructure backends (real or emulated).

- Organized under `integ/`, these suites drive real resource interactions (S3, Redis, databases) and simulate multi-language command execution scenarios.  
- In Python, `integ/runners/python/` contains integration runners and adapters that spawn mock services and verify behavior end-to-end.  
- In TypeScript, `integ/runners/typescript/` provides comparable runners and shadow workspace factories for state syncing and consistency testing.

Integration tests focus on "batteries" of cases from JSON spec files, covering extensive command, resource, and policy interactions.

### Parity Tests

Parity tests ensure that the Python and TypeScript implementations behave identically:

- Command output, exit codes, and side effects must match precisely.  
- Parity gates detect any divergence, even if both implementations fail in the same way, ensuring bugs are not masked by shared defects.  
- This execution uses the same test corpus and expected output files for both language runtimes.

### Diagram: Test Hierarchy and Data Flow

```mermaid
graph TD
    subgraph "Source Code"
        PY_SRC["python/mirage/"]
        TS_SRC["typescript/packages/"]
    end

    subgraph "Test Suites"
        PY_TESTS["python/tests/"]
        TS_TESTS["typescript/packages/**/tests/"]
        INTEG["integ/"]
    end

    subgraph "Test Runners"
        PY_PYTEST["pytest (Python)"]
        TS_VITEST["vitest / jest (TypeScript)"]
        INTEG_RUNNERS["integ/runners/"]
    end

    PY_SRC --> PY_TESTS
    TS_SRC --> TS_TESTS
    PY_TESTS --> PY_PYTEST
    TS_TESTS --> TS_VITEST
    INTEG --> INTEG_RUNNERS

    PY_PYTEST -->|"Executes" | PY_TESTS
    TS_VITEST -->|"Executes" | TS_TESTS
    INTEG_RUNNERS -->|"Executes cases on Workspace" | PY_SRC
    INTEG_RUNNERS -->|"Executes cases on Workspace" | TS_SRC
```

Sources: [python/tests/workspace/expand/test_globs.py:1-197](), [python/tests/workspace/test_symlinks.py:1-160](), [typescript/packages/core/src/workspace/symlinks.test.ts:1-160](), [python/tests/test_tests_mirror_sources.py:14-135]()

## Running Targeted Suites

Mirage supports fine-grained execution of tests to target subsets for quicker iteration and debugging:

- **Python tests**: Use `pytest` with path/file filters, markers, or keyword search, e.g., `pytest python/tests/workspace/expand/test_globs.py` or `pytest -m slow`.  
- **TypeScript tests**: Use `pnpm test` with test file or package filters, or the native vitest/jest CLI options to run specific tests.  
- **Integration battery**: Run targeted resource tests or the full battery via runners in `integ/` and supply parameters for the target backend or command set.

The tests-mirror-sources rule ensures that targeting tests by location maps naturally back to source packages.

## Summary

- Test directories under `python/tests/` mirror source packages under `python/mirage/` strictly for coverage and navigation.  
- Separate Python (`pytest`) and TypeScript (`vitest`) runners maintain language parity.  
- Integration tests use a JSON-driven battery exercised by language-specific runners against mock and real resources.  
- Parity gates detect divergence in expected behavior across language runtimes.  
- Targeted execution and markers enable efficient test runs and debugging.

This strategy supports continuous integration workflows that gate quality and conformance, ensuring feature stability and consistent agent tooling.

---

# Supplementary Diagram: Natural Language and Code Entity Bridge for Test Structure

```mermaid
graph TD
    A["Natural Language: 'Run Python Unit Tests'"] --> B[Function: pytest.main()]
    B --> C[Directory: python/tests/]
    C --> D[File: test_symlinks.py]
    C --> E[File: test_globs.py]

    F["Natural Language: 'Run TypeScript Core Tests'"] --> G[Command: pnpm test --filter core]
    G --> H[Package: typescript/packages/core]
    H --> I[File: symlinks.test.ts]
    H --> J[File: expand/globs.test.ts]

    K["Natural Language: 'Enforce Test Layout Mirror Rule'"] --> L[Test: test_every_test_directory_mirrors_a_source_package()]
    L --> M[File: python/tests/test_tests_mirror_sources.py]

    N["Natural Language: 'Run Integration Battery'"] --> O[Runner: integ/runners/python/main.py]
    N --> P[Runner: integ/runners/typescript/main.ts]
    O --> Q[Cases: integ/bash/glob/*.json]
    P --> Q
```

Sources: [python/tests/test_tests_mirror_sources.py:14-135](), [typescript/packages/core/src/workspace/symlinks.test.ts:1-160](), [python/tests/workspace/expand/test_globs.py:1-197]()

---

# Supplementary Diagram: Test Execution Flow Example for Glob Expansion

```mermaid
sequenceDiagram
    participant Test as test_globs.py (pytest)
    participant Reg as MountRegistry Mock
    participant WS as Workspace
    participant Resource as RAMResource Mock
    participant Glob as resolve_globs()

    Test->>Reg: Setup mock resolve_glob returns matches
    Test->>Glob: resolve_globs(["cat", PathSpec with *.txt])
    Glob->>Reg: Call resolve_glob with glob specs
    Reg-->>Glob: Return matched PathSpecs
    Glob-->>Test: Expanded classified arguments with matches
    Test->>WS: Execute command with expanded paths
    WS->>Resource: Dispatch operations
    Resource-->>WS: Return file data
    WS-->>Test: Return command result
```

Sources: [python/tests/workspace/expand/test_globs.py:1-197]()

# References

- [Test layout mirror rules and enforcement](python/tests/test_tests_mirror_sources.py:14-136)  
- [Python glob expansion tests](python/tests/workspace/expand/test_globs.py:1-197)  
- [Python symlink handling tests](python/tests/workspace/test_symlinks.py:1-160)  
- [TypeScript symlink parity tests](typescript/packages/core/src/workspace/symlinks.test.ts:1-160)

---

# Page: Integration Battery (integ/)

# Integration Battery (integ/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/test_cli.yml](.github/workflows/test_cli.yml)
- [.github/workflows/test_install.yml](.github/workflows/test_install.yml)
- [.github/workflows/test_integ.yml](.github/workflows/test_integ.yml)
- [.github/workflows/test_python.yml](.github/workflows/test_python.yml)
- [.github/workflows/test_typescript.yml](.github/workflows/test_typescript.yml)
- [integ/bash/control/scope.json](integ/bash/control/scope.json)
- [integ/bash/history/blank.json](integ/bash/history/blank.json)
- [integ/cross.sh](integ/cross.sh)
- [integ/cross.yaml](integ/cross.yaml)
- [integ/cross_cache.yaml](integ/cross_cache.yaml)
- [integ/cross_commands.py](integ/cross_commands.py)
- [integ/cross_commands.ts](integ/cross_commands.ts)
- [integ/crossmount/nested/basic.json](integ/crossmount/nested/basic.json)
- [integ/fixtures/google-apps/v1.json](integ/fixtures/google-apps/v1.json)
- [integ/lifecycle/cases.json](integ/lifecycle/cases.json)
- [integ/lifecycle/run.py](integ/lifecycle/run.py)
- [integ/lifecycle/run.ts](integ/lifecycle/run.ts)
- [integ/resources/ssh/hidden.json](integ/resources/ssh/hidden.json)
- [integ/runners/parity.py](integ/runners/parity.py)
- [integ/runners/python/harness.py](integ/runners/python/harness.py)
- [integ/runners/python/main.py](integ/runners/python/main.py)
- [integ/runners/tools/check_case_targets.py](integ/runners/tools/check_case_targets.py)
- [integ/runners/tools/gate_selftest.py](integ/runners/tools/gate_selftest.py)
- [integ/runners/typescript/harness.ts](integ/runners/typescript/harness.ts)
- [integ/runners/typescript/main.ts](integ/runners/typescript/main.ts)
- [integ/server/langfuse_compose.yml](integ/server/langfuse_compose.yml)
- [integ/session/commands/hidden.json](integ/session/commands/hidden.json)
- [integ/session/commands/profile.json](integ/session/commands/profile.json)
- [integ/session/commands/rules.json](integ/session/commands/rules.json)
- [integ/session/commands/subtree.json](integ/session/commands/subtree.json)
- [integ/session/commands/visibility.json](integ/session/commands/visibility.json)
- [integ/target_exceptions.json](integ/target_exceptions.json)
- [integ/targets.json](integ/targets.json)
- [integ/unix/meta_overlay/stat.json](integ/unix/meta_overlay/stat.json)
- [integ/unix/stat/c.json](integ/unix/stat/c.json)
- [python/mirage/commands/builtin/generic/crossmount/constants.py](python/mirage/commands/builtin/generic/crossmount/constants.py)
- [python/mirage/commands/builtin/generic/crossmount/detect.py](python/mirage/commands/builtin/generic/crossmount/detect.py)
- [python/mirage/commands/builtin/generic/crossmount/relay/relay.py](python/mirage/commands/builtin/generic/crossmount/relay/relay.py)
- [python/mirage/commands/builtin/generic/crossmount/route.py](python/mirage/commands/builtin/generic/crossmount/route.py)
- [python/mirage/commands/builtin/generic/crossmount/stream/stream.py](python/mirage/commands/builtin/generic/crossmount/stream/stream.py)
- [python/mirage/commands/builtin/generic/crossmount/types.py](python/mirage/commands/builtin/generic/crossmount/types.py)
- [python/mirage/commands/builtin/generic_bind/builders/rmdir.py](python/mirage/commands/builtin/generic_bind/builders/rmdir.py)
- [python/mirage/core/timeutil.py](python/mirage/core/timeutil.py)
- [python/mirage/utils/errors.py](python/mirage/utils/errors.py)
- [python/tests/commands/native/test_ls.py](python/tests/commands/native/test_ls.py)
- [python/tests/core/test_timeutil.py](python/tests/core/test_timeutil.py)
- [python/tests/runtime/python/monty/test_execution.py](python/tests/runtime/python/monty/test_execution.py)
- [python/tests/runtime/python/monty/test_runtime.py](python/tests/runtime/python/monty/test_runtime.py)
- [python/tests/utils/test_errors.py](python/tests/utils/test_errors.py)
- [python/tests/workspace/test_cross_mount_errors.py](python/tests/workspace/test_cross_mount_errors.py)
- [scripts/check_normalize_renames.py](scripts/check_normalize_renames.py)
- [typescript/packages/browser/src/resource/registry.test.ts](typescript/packages/browser/src/resource/registry.test.ts)
- [typescript/packages/browser/src/resource/s3/config.ts](typescript/packages/browser/src/resource/s3/config.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/constants.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/constants.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/detect.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/detect.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/relay/relay.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/relay/relay.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/route.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/route.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/stream/stream.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/stream/stream.ts)
- [typescript/packages/core/src/commands/builtin/generic/crossmount/types.ts](typescript/packages/core/src/commands/builtin/generic/crossmount/types.ts)
- [typescript/packages/core/src/commands/builtin/generic_bind/builders/rmdir.ts](typescript/packages/core/src/commands/builtin/generic_bind/builders/rmdir.ts)
- [typescript/packages/core/src/resource/base.test.ts](typescript/packages/core/src/resource/base.test.ts)
- [typescript/packages/core/src/resource/ram/ram.ts](typescript/packages/core/src/resource/ram/ram.ts)
- [typescript/packages/core/src/utils/errors.test.ts](typescript/packages/core/src/utils/errors.test.ts)
- [typescript/packages/core/src/utils/errors.ts](typescript/packages/core/src/utils/errors.ts)
- [typescript/packages/core/src/workspace/executor/cross_mount.test.ts](typescript/packages/core/src/workspace/executor/cross_mount.test.ts)
- [typescript/packages/core/src/workspace/executor/cross_mount.ts](typescript/packages/core/src/workspace/executor/cross_mount.ts)
- [typescript/packages/node/src/resource/discord/discord.ts](typescript/packages/node/src/resource/discord/discord.ts)
- [typescript/packages/node/src/resource/email/email.ts](typescript/packages/node/src/resource/email/email.ts)
- [typescript/packages/node/src/resource/s3_aliases.test.ts](typescript/packages/node/src/resource/s3_aliases.test.ts)
- [typescript/packages/node/src/resource/state_round_trip.test.ts](typescript/packages/node/src/resource/state_round_trip.test.ts)

</details>



The **Integration Battery** located in the `integ/` directory is the comprehensive cross-language integration test corpus for Mirage. Its primary purpose is to verify the correctness, consistency, and interoperability of Mirage's core subsystems and language SDKs—including Python and TypeScript—when interacting with diverse backends, sessions, resources, commands, and runtime scenarios.

This battery is JSON-driven, serving as a declarative suite of test cases and scenarios exercised by both Python and TypeScript runners. It covers key areas such as shell command execution, Unix behavior simulation, cross-mount operations, resource backends, session management, runtime behaviors, and CLI command integrations to ensure the Mirage platform functions reliably and uniformly across supported languages and environments.

---

## Scope and High-Level Components

The integration battery contains several broad components and resources:

### 1. JSON-Driven Cross-Language Test Corpus

- Test cases are authored in JSON format.
- It includes suites for:
  - Bash and Unix behaviors (`integ/unix/` and `integ/bash/`)
  - Cross-mount resource restrictions and behaviors (`integ/crossmount/`)
  - Resource-level operations, sessions, and runtime verification.
- Cases specify commands, flags, sessions, expected output, exit codes, and file system state checks.
- These JSON cases are executed by harnesses implemented in Python and TypeScript, validating that both language SDKs interpret and fulfill specs identically.

### 2. Bash / Unix / Crossmount / Resources / Session / Runtime Suite

- Behavioral test scenarios span:
  - Shell command correctness, pipeline behavior, file IO, and exit codes.
  - Cross-resource file copying, directory manipulation, and permissions.
  - Session scoping and consistency policies.
  - Runtime integration (e.g., Python runtime Monty, QuickJS).
- Tests are organized by domain, facilitating targeted validation.

### 3. Python and TypeScript Runners and Harnesses

- Runners in both languages load the JSON cases, set up vicinities of mount points, resources, and sessions, then execute commands as specified.
- They capture outputs and verify expected outcomes, including edge conditions like permission denials and partial file presence.
- Runners are implemented under `integ/runners/python/` and `integ/runners/typescript/` with shared test definitions ([integ/runners/typescript/harness.ts:1-199](), [integ/runners/python/main.py]()).

### 4. Targets Definition (`targets.json`)

- `integ/targets.json` details which resource backends are exercised per target.
- Lists service environment variables for Python and TypeScript.
- Defines mount points, backend types, sessions with permission modes.
- Enables the battery to instantiate test environments with correct backend references and credentials, mirroring realistic deployments ([integ/targets.json:1-334]()).

### 5. Exception Files for Conformance Gates

- `integ/target_exceptions.json` records known, reviewed divergences and omissions in target coverage or features.
- Helps the gating system distinguish acceptable limitations from regressions.
- This mechanism ensures the battery maintains strict quality without false positives due to intentional backend limitations ([integ/target_exceptions.json:1-16]()).

### 6. Conformance and Parity Gates (Child Page)

- A dedicated subsystem validates Mirage’s command and resource conformance against GNU tools and requires parity between Python and TypeScript implementations.
- Uses generated command and resource manifests along with exception files to assert correctness.
- For full details, please see the child page [Spec & Conformance Parity Gates](#8.4.2).

---

## How the Components Relate

The integration battery orchestrates multi-layered interactions involving:

- **Commands**: orchestrated shell and CLI commands execute across cross-mounted resource backends.
- **Resources**: each mount point targets a backend (e.g., RAM, S3, Redis), configured with a mode and optional fixtures.
- **Sessions**: scoped permission profiles controlling mount accessibility.
- **Runners**: language-specific harness implementations drive execution and validation.
- **Targets**: collections of mounts and sessions representing test envs configured with service credentials.
- **Exceptions and Gates**: govern the compliance and coverage fences for known gaps.

This layered design permits exhaustive system testing across boundaries of language execution, resource type, and shell semantics, ensuring Mirage's robustness and parity.

---

## Diagram: Natural Language Components to Code Entities

```mermaid
flowchart TD
    NL1["Natural Language: Test Case Suite (Bash, Unix, Sessions, Runtime)"]
    NL2["Python & TypeScript Runners & Harnesses"]
    NL3["Targets Definition & Environment Config"]
    NL4["Conformance & Parity Gates"]
    NL5["Exception Files (Divergences & Omissions)"]

    CE1["Code: integ/truth/*.json and integ/**/*.json"]
    CE2["Code: integ/runners/python/main.py\ninteg/runners/typescript/harness.ts"]
    CE3["Code: integ/targets.json"]
    CE4["Code: scripts/check_spec_parity.py\nscripts/check_layout_parity.py"]
    CE5["Code: integ/target_exceptions.json"]

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    NL5 --> CE5

    CE1 --> CE2
    CE3 --> CE2
    CE3 --> CE4
    CE5 --> CE4
```

Sources: [integ/targets.json:1-334](), [integ/target_exceptions.json:1-16](), [integ/runners/typescript/harness.ts:1-199](), [integ/runners/python/main.py](), [scripts/check_spec_parity.py](), [scripts/check_layout_parity.py]()

---

## Integration Battery in CI/CD

- The integration battery is integral to GitHub Actions workflows:
  - `test_integ.yml` runs the integration tests across Python and TypeScript environments, including Redis service dependencies.
  - Selective runs occur on PRs affecting relevant code or data; caching and concurrency controls optimize CI time.
  - Runners produce artifacts, logs, and metrics on test coverage and conformance.
- This ensures pull requests are continuously validated for cross-language and backend interoperability ([.github/workflows/test_integ.yml:1-181]() and related YAML files).

---

## Related Child Pages

For a deeper understanding of the subcomponents referenced here, please consult:

- **Fake Provider Servers (integ/server & Prisma fixtures)** — Details on the mock SaaS/API servers supporting the battery, including GitHub, HuggingFace Hub, Google Workspace, Slack, Notion, Dropbox, Box, OneDrive, GCS, mail, Linear, Trello, W&B, Databricks. Includes server kits, Prisma schema and fixture management, and capture/selftest tooling.
- **Spec & Conformance Parity Gates** — Deep dive into spec-driven command and resource manifest generation, parity exception and layout exception files, and scripts for spec parity validation and normalization. Also covers the conformance corpus that compares Mirage's builtin Unix command implementations against real GNU tools for correctness.

---

## Summary

The **Integration Battery (integ/)** is the backbone of Mirage's end-to-end validation strategy. It employs a declarative JSON corpus exercised by language-specific runners that cross-check and validate the entire platform’s shell command handling, resource management, session permissions, and runtime behaviors. Its targets and exception files define realistic test backends and record acceptable divergences, all orchestrated via automated CI workflows. 

Together, these components ensure Mirage maintains high-quality, cross-language, and cross-backend interoperability in a complex, multifaceted environment.

---

# Glossary of Key Terms

| Term            | Meaning                                                                                                           |
|-----------------|-------------------------------------------------------------------------------------------------------------------|
| Test Case       | JSON document specifying a command scenario, expected output, sessions, and backends to run against.              |
| Runner          | Python or TypeScript implementation that executes JSON test cases and verifies outcomes.                         |
| Target          | Environment profile listing mounts/resources, sessions, env vars, and service connection info for case execution.|
| Session         | Permission and mount access profile scoped during a test.                                                        |
| Mount           | A path-resource binding in a target describing backend, access mode, and fixtures.                               |
| Exception File  | JSON data recording known test omissions or divergences used by gating logic.                                    |
| Parity Gate     | Mechanism verifying behavioral and API compatibility between Python and TypeScript implementations.              |

---

End of section 8.4.

Sources:  
- integ/targets.json:1-334  
- integ/target_exceptions.json:1-16  
- integ/runners/typescript/harness.ts:1-199  
- integ/runners/python/main.py  
- .github/workflows/test_integ.yml:1-181

---

# Page: Fake Provider Servers (integ/server & Prisma fixtures)

# Fake Provider Servers (integ/server & Prisma fixtures)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/setup/cli/hf.mdx](docs/home/setup/cli/hf.mdx)
- [docs/python/cli/hf.mdx](docs/python/cli/hf.mdx)
- [docs/typescript/cli/hf.mdx](docs/typescript/cli/hf.mdx)
- [docs/typescript/setup/hf_datasets.mdx](docs/typescript/setup/hf_datasets.mdx)
- [docs/typescript/setup/hf_models.mdx](docs/typescript/setup/hf_models.mdx)
- [docs/typescript/setup/hf_spaces.mdx](docs/typescript/setup/hf_spaces.mdx)
- [integ/cli/gws.json](integ/cli/gws.json)
- [integ/fixtures/github/cli.json](integ/fixtures/github/cli.json)
- [integ/fixtures/github/v1.json](integ/fixtures/github/v1.json)
- [integ/fixtures/hf-cards/data-a/README.md](integ/fixtures/hf-cards/data-a/README.md)
- [integ/fixtures/hf-cards/data-a/rows.csv](integ/fixtures/hf-cards/data-a/rows.csv)
- [integ/fixtures/hf-cards/data-b/README.md](integ/fixtures/hf-cards/data-b/README.md)
- [integ/fixtures/hf-cards/data-b/rows.csv](integ/fixtures/hf-cards/data-b/rows.csv)
- [integ/fixtures/hf-cards/model-a/README.md](integ/fixtures/hf-cards/model-a/README.md)
- [integ/fixtures/hf-cards/model-a/config.json](integ/fixtures/hf-cards/model-a/config.json)
- [integ/fixtures/hf-hub/v1.json](integ/fixtures/hf-hub/v1.json)
- [integ/fixtures/hf-mcp/README.md](integ/fixtures/hf-mcp/README.md)
- [integ/fixtures/hf-mcp/tools.json](integ/fixtures/hf-mcp/tools.json)
- [integ/fixtures/selftest/alt.json](integ/fixtures/selftest/alt.json)
- [integ/prisma/github.prisma](integ/prisma/github.prisma)
- [integ/prisma/hf_hub.prisma](integ/prisma/hf_hub.prisma)
- [integ/resources/email/basic.json](integ/resources/email/basic.json)
- [integ/resources/hf_hub/repo.json](integ/resources/hf_hub/repo.json)
- [integ/server/databricks/store.ts](integ/server/databricks/store.ts)
- [integ/server/discord/wire.ts](integ/server/discord/wire.ts)
- [integ/server/gcs/routes.ts](integ/server/gcs/routes.ts)
- [integ/server/gcs/selftest.ts](integ/server/gcs/selftest.ts)
- [integ/server/gcs/store.ts](integ/server/gcs/store.ts)
- [integ/server/github/actions.ts](integ/server/github/actions.ts)
- [integ/server/github/compare.ts](integ/server/github/compare.ts)
- [integ/server/github/config.ts](integ/server/github/config.ts)
- [integ/server/github/contents.ts](integ/server/github/contents.ts)
- [integ/server/github/fake.ts](integ/server/github/fake.ts)
- [integ/server/github/git.ts](integ/server/github/git.ts)
- [integ/server/github/http.ts](integ/server/github/http.ts)
- [integ/server/github/issues.ts](integ/server/github/issues.ts)
- [integ/server/github/main.ts](integ/server/github/main.ts)
- [integ/server/github/pulls.ts](integ/server/github/pulls.ts)
- [integ/server/github/repos.ts](integ/server/github/repos.ts)
- [integ/server/github/search.ts](integ/server/github/search.ts)
- [integ/server/github/seed.ts](integ/server/github/seed.ts)
- [integ/server/github/selftest.ts](integ/server/github/selftest.ts)
- [integ/server/github/store.ts](integ/server/github/store.ts)
- [integ/server/github/wire.ts](integ/server/github/wire.ts)
- [integ/server/gws/calendar/event.ts](integ/server/gws/calendar/event.ts)
- [integ/server/gws/calendar/routes.ts](integ/server/gws/calendar/routes.ts)
- [integ/server/gws/calendar/zone.ts](integ/server/gws/calendar/zone.ts)
- [integ/server/gws/seed.ts](integ/server/gws/seed.ts)
- [integ/server/gws/selftest.ts](integ/server/gws/selftest.ts)
- [integ/server/gws/wire/reply.ts](integ/server/gws/wire/reply.ts)
- [integ/server/hf_hub/capture.ts](integ/server/hf_hub/capture.ts)
- [integ/server/hf_hub/card.ts](integ/server/hf_hub/card.ts)
- [integ/server/hf_hub/fake.ts](integ/server/hf_hub/fake.ts)
- [integ/server/hf_hub/mcp.ts](integ/server/hf_hub/mcp.ts)
- [integ/server/hf_hub/render.ts](integ/server/hf_hub/render.ts)
- [integ/server/hf_hub/routes.ts](integ/server/hf_hub/routes.ts)
- [integ/server/hf_hub/selftest.ts](integ/server/hf_hub/selftest.ts)
- [integ/server/hf_hub/store.ts](integ/server/hf_hub/store.ts)
- [integ/server/hf_hub/wire.ts](integ/server/hf_hub/wire.ts)
- [integ/server/kit/selftest/fake.ts](integ/server/kit/selftest/fake.ts)
- [integ/server/kit/selftest/run.ts](integ/server/kit/selftest/run.ts)
- [integ/server/kit/typescript/announce.ts](integ/server/kit/typescript/announce.ts)
- [integ/server/kit/typescript/base.ts](integ/server/kit/typescript/base.ts)
- [integ/server/kit/typescript/bind.ts](integ/server/kit/typescript/bind.ts)
- [integ/server/kit/typescript/db.ts](integ/server/kit/typescript/db.ts)
- [integ/server/kit/typescript/http.ts](integ/server/kit/typescript/http.ts)
- [integ/server/kit/typescript/index.ts](integ/server/kit/typescript/index.ts)
- [integ/server/kit/typescript/port.ts](integ/server/kit/typescript/port.ts)
- [integ/server/kit/typescript/reset.ts](integ/server/kit/typescript/reset.ts)
- [integ/server/kit/typescript/route.ts](integ/server/kit/typescript/route.ts)
- [integ/server/kit/typescript/serve.ts](integ/server/kit/typescript/serve.ts)
- [integ/server/kit/typescript/tenant.ts](integ/server/kit/typescript/tenant.ts)
- [integ/server/kit/typescript/types.ts](integ/server/kit/typescript/types.ts)
- [integ/server/mail/imap.ts](integ/server/mail/imap.ts)
- [integ/server/mail/queue.ts](integ/server/mail/queue.ts)
- [integ/server/mail/search.ts](integ/server/mail/search.ts)
- [integ/server/mail/selftest.ts](integ/server/mail/selftest.ts)
- [integ/server/mail/smtp.ts](integ/server/mail/smtp.ts)
- [integ/server/mail/store.ts](integ/server/mail/store.ts)
- [integ/server/notion/fake.ts](integ/server/notion/fake.ts)
- [integ/tsconfig.check.json](integ/tsconfig.check.json)
- [python/mirage/commands/builtin/email/grep.py](python/mirage/commands/builtin/email/grep.py)
- [python/mirage/commands/builtin/grep_pushdown.py](python/mirage/commands/builtin/grep_pushdown.py)
- [python/tests/commands/builtin/email/test_grep.py](python/tests/commands/builtin/email/test_grep.py)
- [python/tests/commands/builtin/test_grep_pushdown.py](python/tests/commands/builtin/test_grep_pushdown.py)
- [typescript/packages/core/src/commands/builtin/grep_pushdown.test.ts](typescript/packages/core/src/commands/builtin/grep_pushdown.test.ts)
- [typescript/packages/core/src/commands/builtin/grep_pushdown.ts](typescript/packages/core/src/commands/builtin/grep_pushdown.ts)
- [typescript/packages/node/src/commands/builtin/email/grep.test.ts](typescript/packages/node/src/commands/builtin/email/grep.test.ts)
- [typescript/packages/node/src/commands/builtin/email/grep.ts](typescript/packages/node/src/commands/builtin/email/grep.ts)

</details>



This page documents the architecture, implementation, and data flow of the **Fake Provider Servers** used in Mirage's integration test battery. These fakes simulate real-world SaaS and API providers such as GitHub, Hugging Face Hub (HF Hub + MCP), Google Workspace (GWS), Slack, Notion, Dropbox, Box, OneDrive, Google Cloud Storage (GCS), email services, Linear, Trello, W&B, and Databricks. Their implementations rely on shared server kits, Prisma ORM schemas, fixtures, and specialized tooling for capturing real server responses or enabling advanced self-tests.

---

## Purpose and Scope

- These fake servers provide a **controlled, reproducible, and performant environment** to simulate external providers for integration tests.
- By reproducing provider APIs and state semantics, they allow Mirage's battery to exercise comprehensive use cases **without network dependency or cost**.
- They expose server endpoints that mirror real providers' REST or protocol interfaces, backed by **Prisma-powered in-memory or SQLite databases** seeded with realistic fixture data.
- The shared **server kit utilities** standardize routing, request parsing, tenant isolation, reset/fixture logic, and lifecycle management.
- The fake servers cooperate with **capture tooling for selftests**, enabling collection and replay of real server responses or MCP tool documents.
- Each provider’s fake is thoroughly exercised by dedicated selftest scripts to ensure fidelity and stable API coverage.

---

## 1. Overall Architecture and Data Flow

Each fake provider server is compiled from these key parts:

### 1.1 Server Kit Core

- Common HTTP server runtime and routing infra live under `integ/server/kit/typescript/`.
- `Runtime` is a main abstraction wrapping a `Fake`, which itself defines Prisma `client` and configuration.
- The kit implements:

  - Request routing via `Router` and route handlers (`KitRoute`) with authentication and parameter parsing layers.
  - Support for multi-tenant and multi-run isolation (`tenant` and `run` headers).
  - Reset mechanisms (`/reset` endpoint) for resetting server state to a named fixture or cleared.
  - Standardized health check endpoints (`/_kit/health`).
  - Error wrapping and response Envelope guarantees.
  - Keep-Alive, connection lifecycle, and concurrency pooling.
  
- These utilities serve as the foundation for the provider fakes. [integ/server/kit/typescript/http.ts:1-151]()

### 1.2 Prisma ORM and Fixtures

- Prisma schemas for each provider (e.g., `integ/prisma/github.prisma`, `hf_hub.prisma`) define the database structure.
- Fixture data populates the Prisma-backed DB with realistic initial state.
- Prisma clients are configured and attached in each fake under `integ/server/[provider]/fake.ts`.
- Prisma enables transactional integrity and schema-enforced state replication, allowing consistent resets and reliable queries.

### 1.3 Provider-Specific Implementations

- Each provider has its own folder with submodules implementing:

  - Routes (handlers and routing tables)
  - Wire format serialization (e.g., JSON shapes, headers)
  - Domain-specific store access and mutations atop Prisma
  - Selftest scripts launching the fake, running queries and asserting correctness
  - Capture tooling to record real server responses for MCP replay

- For example, GitHub fake is implemented in `integ/server/github/` with rich commit-tree abstractions and REST mappings.
- The hf_hub fake includes MCP support for model context protocol tool interactions.

### 1.4 Integration Test Battery Usage

- Selftest modules (e.g., `integ/server/github/selftest.ts`, `hf_hub/selftest.ts`) automate:

  - Starting a fresh fake in a child process dynamically assigned a free port.
  - Resetting the server into a fixture state.
  - Executing a suite of HTTP requests against the API.
  - Validating responses exactly match expectations in structure and content.
  - Exercising complex scenarios (e.g., commit creation, branching, search filters).
  - Verifying client behavioral expectations such as handling dangling commits or ordered card lists.

---

## 2. Key Classes and Functions

### 2.1 Launching and Managing a Fake

- `launch(): Promise<Fake>` — Spawns the provider server as a child process using `tsx` to run the main server file with a dynamically assigned port.
- The child process outputs an announce line of the form `http://127.0.0.1:PORT` matched by `ANNOUNCE_RE`.
- The `Fake` object aggregates the child process handle and the resolved endpoint URL.
- For example, `launch()` is implemented in `integ/server/github/selftest.ts` and similarly in other fakes. [integ/server/github/selftest.ts:50-80](), [integ/server/hf_hub/selftest.ts:69-99]()

### 2.2 Route Definition and Dispatching

- Route handlers are declared as functions taking a typed `Ctx` context, including database client (`db`), tenant info, minter, and request parameters.
- Routing tables (`KitRoute[]`) are created using the kit's `route()` function, specifying HTTP methods, paths, auth requirements, and handler functions.
- Each provider defines routes reflecting its real REST API paths (e.g., `/repos/:owner/:repo` for GitHub).
- The kit's `Router` instance manages dispatching requests matched to routes.
- Request bodies are parsed as JSON and wrapped for error-enforced processing.
- For example, GitHub routes are declared in `integ/server/github/repos.ts` and `contents.ts`. [integ/server/github/repos.ts:83-181](), [integ/server/github/contents.ts:40-205]()

### 2.3 Prisma Accessor and Business Logic

- Business logic interacts with Prisma models generated from provider schemas.
- For example, GitHub commit creation involves `recordCommit()` which computes SHA, manages commit metadata, and updates branch heads atomically.
- Board and card management in the selftest "selftestFake" uses ordered queries and explicit seeding.
- The strategy includes faithful mirroring of API semantics, such as commit author/committer defaults, dangling commits, and repository metadata.
- Example function: `recordCommit(db, tenant, repo, message, paths, branch, tree, people, parent, advance)` [integ/server/github/contents.ts:111-171]()

### 2.4 Reset and Fixture Application

- The `/reset` endpoint accepts a JSON body instructing to reset particular tenants or runs to a named fixture.
- Fixture data is loaded from JSON files under `integ/fixtures/` and injected into the Prisma DB.
- Reset logic is housed in `integ/server/kit/typescript/reset.ts` and called from runtime on demand.
- Multiple tenants and runs allow parallel isolated test scenarios.
- Fixture application replaces in-memory or SQLite DB contents atomically, ensuring deterministic states.
- The approach is verified by selftests calling `/reset` and validating read endpoints react accordingly.
- Example from `integ/server/kit/selftest/run.ts`. [integ/server/kit/typescript/reset.ts:20-80](), [integ/server/kit/selftest/run.ts:148-174]()

### 2.5 Selftest Pattern

- Selftests launch the fake server, reset to a fixture, then perform HTTP requests asserting status codes and response JWT, JSON keys, or structure.
- Utilities `check()` and `eq()` annotate success or throw verbose errors.
- Tests cover small features (write-then-read commits, cards creation, multi-run isolation).
- This pattern is consistent across providers, making the battery automated and uniform.
- For example, the GitHub selftest [integ/server/github/selftest.ts] and HF Hub selftest [integ/server/hf_hub/selftest.ts].

### 2.6 Capture and Replay Tooling (HF Hub MCP)

- The HF Hub fake supports the Model Context Protocol (MCP), which dynamically exposes API tools as part of the test surface.
- Tools are pinned as JSON documents captured verbatim from the live service (`tools.json`) and replayed without modification.
- The MCP server launches alongside the REST arm and proxies requests internally through router dispatch.
- This ensures the agent under measurement sees identical document shapes regardless of which arm serves the request.
- Capture scripts (`hf_mcp:capture`) rebuild fixtures from live data.
- Main MCP server use is in `integ/server/hf_hub/mcp.ts`, with routing and rendering helpers in `routes.ts` and `render.ts`. [integ/server/hf_hub/mcp.ts]()

---

## 3. Mermaid Diagrams

### 3.1 Natural Language to Code Entity Mapping

```mermaid
graph TD
  GitHub["GitHub Server (fake)"] -->|REST API routes| GitHub_Routes["integ/server/github/repos.ts & contents.ts"]
  GitHub_Routes --> |DB Operations| Prisma_GitHub["Prisma DB / Client"]
  GitHub_Routes --> |HTTP Server| Kit_Router["Server Kit Router (integ/server/kit/typescript/route.ts)"]
  
  HF_Hub["HF Hub Server (fake)"] --> |MCP & REST| HF_Hub_Routes["integ/server/hf_hub/routes.ts"]
  HF_Hub_Routes --> |DB Operations| Prisma_HF_Hub["Prisma DB / Client (HF Hub)"]
  HF_Hub_Routes --> |Uses| MCP_Server["MCP Server (integ/server/hf_hub/mcp.ts)"]
  MCP_Server --> |Tool Documents| Tools_Fixture["Captured tool docs (tools.json)"]
  
  Server_Kit["Common Server Kit"] -.-> |Handles| Kit_Router
  Server_Kit -.-> |Handles| HF_Hub_Routes
  
  Battery["Integration Battery"] --> |Runs| GitHub
  Battery --> |Runs| HF_Hub
  Battery --> |Resets| Fixtures["Prisma Fixtures (integ/fixtures/)"]
  
  style GitHub fill:#ddd,stroke:#000,stroke-width:1px
  style HF_Hub fill:#ddd,stroke:#000,stroke-width:1px
  style Server_Kit fill:#eee,stroke:#000,stroke-width:1px,stroke-dasharray: 5 5
```

### 3.2 Data Flow in a Fake Server Lifecycle

```mermaid
sequenceDiagram
  participant Battery as Integration Test Battery
  participant Fake as Fake Server Process
  participant Router as Kit Router
  participant DB as Prisma DB
  participant Fixture as Fixture Loader
  
  Battery->>Fake: Spawn via tsx, get announce endpoint
  Battery->>Fake: POST /reset with fixture name
  Fake->>Fixture: Load fixture JSON and apply to DB
  Fixture-->>DB: Write seed data
  Fake->>Router: Start listening on assigned port
  Battery->>Fake: Send HTTP requests (GET, POST, etc.)
  Router->>DB: Query and mutate data per route handler
  DB-->>Router: Return results
  Router-->>Battery: Respond JSON, status codes
  Battery->>Battery: Assertions on responses
```

---

## 4. Implementation Details

### 4.1 Shared Server Kit (`integ/server/kit/typescript/`)

- **`makeRuntime()`** creates a runtime wrapping a `Fake` with:

  - Connection pooling (`makePool(fake)`),
  - Run and tenant state tracking,
  - Reset logic applying fixture state to the DB.
  
- **`send()`** formats HTTP responses with appropriate headers for JSON/buffer bodies.
- **`parseResetBody()`** and **`applyReset()`** read reset requests, enforce schema, load fixtures, and seed the DB.
- **`Router`** is a minimal HTTP routing engine matching method+path to handler specs.

### 4.2 GitHub Fake Highlights

- Implements GitHub’s core REST API subset.
- Supports commits, trees, branches, repos, users with repository metadata.
- `createTree()`, `createCommit()` handle staged file trees and commit ancestry with SHA computation to mimic git.
- Data is stored in Prisma models (repositories, commits, files).
- Routes guarded by `authedRoute()` which checks Bearer token authorization.
- Commit mutations advance branch heads or create dangling commits.
- See `integ/server/github/git.ts` for commit and tree manipulations.

### 4.3 HF Hub & MCP Fake Highlights

- MCP implementation leverages the MCP Node SDK server, exposing MCP methods over `/mcp` endpoint.
- MCP tool document is loaded from a captured JSON fixture and served verbatim.
- REST routes mirror HF Hub endpoints, tied to a Prisma-backed DB.
- Requests internally dispatch through MCP for tool calls, ensuring API parity.
- The HFHub fake thus acts as a double-arm system: REST arm + MCP arm answering the same state.
- Rendering for Markdown and API responses matches upstream closely to ensure test fidelity.
- See `integ/server/hf_hub/mcp.ts`, `routes.ts`, and render.ts for deep details.

### 4.4 Selftest Scripts

- Script modules launch their respective fakes via `tsx` with `--port 0` for automatic port picking.
- They await the announce line from stdout, parse the endpoint, and perform scripted requests.
- Responses are checked with deep equality or field assertions.
- Tests include reset to fixture v1, write-read loops, and state stability validation.
- Errors trigger exceptions causing CI failure.
- The test pattern is uniform for all providers. Examples: GitHub selftest [integ/server/github/selftest.ts], and HF Hub selftest [integ/server/hf_hub/selftest.ts].

---

## 5. Summary Table of Core Files per Provider

| Provider    | Main Fake Entry Point           | Routes                         | Selftest                     | Prisma Schema Location          |
|-------------|--------------------------------|--------------------------------|------------------------------|--------------------------------|
| GitHub      | `integ/server/github/fake.ts`  | `integ/server/github/repos.ts` & `contents.ts` | `integ/server/github/selftest.ts` | `integ/prisma/github.prisma`    |
| HF Hub      | `integ/server/hf_hub/fake.ts`  | `integ/server/hf_hub/routes.ts` | `integ/server/hf_hub/selftest.ts` | `integ/prisma/hf_hub.prisma`    |
| Kit Shared  | `integ/server/kit/typescript/` | Core infra, reset, runtime     | `integ/server/kit/selftest/run.ts` | Shared in server kit            |
| Selftest Base | `integ/server/kit/selftest/fake.ts` | Test fake for generic selftest | `integ/server/kit/selftest/run.ts` | Selftest DB schema               |

---

# Conclusion

The fake provider servers in Mirage's integration environment provide a **robust and faithful simulation** of many popular SaaS and API services through:

- **Prisma database-backed implementations with rich domain logic**
- **A common server kit enabling consistent routing, state management, and fixture resets**
- **Selftests and capture tooling ensuring high fidelity and continuous correctness**
- **Parallel tenancy and run isolation supporting complex multi-tenant scenarios and concurrent tests**

This design allows Mirage’s battery to confidently verify behaviors across a comprehensive set of providers and client capabilities under fully reproducible conditions, avoiding network flakiness and external dependencies.

---

## Sources

- `integ/server/hf_hub/selftest.ts:1-163`  
- `integ/server/github/selftest.ts:1-169`  
- `integ/server/hf_hub/mcp.ts:1-190`  
- `integ/server/github/git.ts:1-160`  
- `integ/server/kit/selftest/run.ts:1-174`  
- `integ/server/hf_hub/routes.ts:1-180`  
- `integ/server/github/contents.ts:1-205`  
- `integ/server/hf_hub/render.ts:1-182`  
- `integ/server/kit/typescript/http.ts:1-151`  
- `integ/server/kit/selftest/fake.ts:1-196`

---

# Page: Spec & Conformance Parity Gates

# Spec & Conformance Parity Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conformance/README.md](conformance/README.md)
- [conformance/cases/cat.json](conformance/cases/cat.json)
- [conformance/cases/cmp.json](conformance/cases/cmp.json)
- [conformance/cases/du.json](conformance/cases/du.json)
- [conformance/cases/file.json](conformance/cases/file.json)
- [conformance/cases/find.json](conformance/cases/find.json)
- [conformance/cases/head.json](conformance/cases/head.json)
- [conformance/cases/ls.json](conformance/cases/ls.json)
- [conformance/cases/md5.json](conformance/cases/md5.json)
- [conformance/cases/stat.json](conformance/cases/stat.json)
- [conformance/cases/wc.json](conformance/cases/wc.json)
- [integ/resources/gmail/basic.json](integ/resources/gmail/basic.json)
- [integ/unix/tr/escapes.json](integ/unix/tr/escapes.json)
- [python/mirage/accessor/jaeger.py](python/mirage/accessor/jaeger.py)
- [python/mirage/commands/builtin/github/io.py](python/mirage/commands/builtin/github/io.py)
- [python/mirage/commands/builtin/utils/escapes.py](python/mirage/commands/builtin/utils/escapes.py)
- [python/mirage/core/api/client.py](python/mirage/core/api/client.py)
- [python/mirage/core/api/oauth.py](python/mirage/core/api/oauth.py)
- [python/mirage/core/box/client.py](python/mirage/core/box/client.py)
- [python/mirage/core/box/constants.py](python/mirage/core/box/constants.py)
- [python/mirage/core/dify/client.py](python/mirage/core/dify/client.py)
- [python/mirage/core/discord/client.py](python/mirage/core/discord/client.py)
- [python/mirage/core/dropbox/client.py](python/mirage/core/dropbox/client.py)
- [python/mirage/core/github/client.py](python/mirage/core/github/client.py)
- [python/mirage/runtime/js/base.py](python/mirage/runtime/js/base.py)
- [python/mirage/runtime/language.py](python/mirage/runtime/language.py)
- [python/mirage/runtime/python/monty/osaccess.py](python/mirage/runtime/python/monty/osaccess.py)
- [python/mirage/runtime/python/monty/runtime.py](python/mirage/runtime/python/monty/runtime.py)
- [python/mirage/runtime/vfs.py](python/mirage/runtime/vfs.py)
- [python/mirage/runtime/wasm/vfs.py](python/mirage/runtime/wasm/vfs.py)
- [python/tests/commands/builtin/test_formatting.py](python/tests/commands/builtin/test_formatting.py)
- [python/tests/commands/builtin/utils/test_escapes.py](python/tests/commands/builtin/utils/test_escapes.py)
- [python/tests/conformance/test_conformance.py](python/tests/conformance/test_conformance.py)
- [python/tests/core/api/test_client.py](python/tests/core/api/test_client.py)
- [python/tests/runtime/python/monty/test_osaccess.py](python/tests/runtime/python/monty/test_osaccess.py)
- [python/tests/runtime/python/monty/test_vfs.py](python/tests/runtime/python/monty/test_vfs.py)
- [python/tests/runtime/test_binding.py](python/tests/runtime/test_binding.py)
- [python/tests/runtime/test_conformance.py](python/tests/runtime/test_conformance.py)
- [python/tests/runtime/test_language.py](python/tests/runtime/test_language.py)
- [python/tests/runtime/test_vfs.py](python/tests/runtime/test_vfs.py)
- [python/tests/runtime/wasm/test_vfs.py](python/tests/runtime/wasm/test_vfs.py)
- [scripts/check_layout_parity.py](scripts/check_layout_parity.py)
- [scripts/check_spec_parity.py](scripts/check_spec_parity.py)
- [scripts/gen_specs.py](scripts/gen_specs.py)
- [spec/README.md](spec/README.md)
- [spec/layout_exceptions.json](spec/layout_exceptions.json)
- [spec/parity_exceptions.json](spec/parity_exceptions.json)
- [spec/python/resources.json](spec/python/resources.json)
- [spec/typescript/browser/resources.json](spec/typescript/browser/resources.json)
- [spec/typescript/node/resources.json](spec/typescript/node/resources.json)
- [typescript/packages/core/src/commands/builtin/databricks_volume/io.ts](typescript/packages/core/src/commands/builtin/databricks_volume/io.ts)
- [typescript/packages/core/src/commands/builtin/generic_bind/builders/du.test.ts](typescript/packages/core/src/commands/builtin/generic_bind/builders/du.test.ts)
- [typescript/packages/core/src/commands/builtin/github/index.ts](typescript/packages/core/src/commands/builtin/github/index.ts)
- [typescript/packages/core/src/commands/builtin/gmail/index.ts](typescript/packages/core/src/commands/builtin/gmail/index.ts)
- [typescript/packages/core/src/commands/builtin/s3/io.ts](typescript/packages/core/src/commands/builtin/s3/io.ts)
- [typescript/packages/core/src/commands/builtin/utils/escapes.test.ts](typescript/packages/core/src/commands/builtin/utils/escapes.test.ts)
- [typescript/packages/core/src/commands/builtin/utils/escapes.ts](typescript/packages/core/src/commands/builtin/utils/escapes.ts)
- [typescript/packages/core/src/commands/builtin/utils/utils.test.ts](typescript/packages/core/src/commands/builtin/utils/utils.test.ts)
- [typescript/packages/core/src/context/session_context_fallback.test.ts](typescript/packages/core/src/context/session_context_fallback.test.ts)
- [typescript/packages/core/src/core/api/client.test.ts](typescript/packages/core/src/core/api/client.test.ts)
- [typescript/packages/core/src/core/api/client.ts](typescript/packages/core/src/core/api/client.ts)
- [typescript/packages/core/src/core/api/oauth.ts](typescript/packages/core/src/core/api/oauth.ts)
- [typescript/packages/core/src/core/discord/client.test.ts](typescript/packages/core/src/core/discord/client.test.ts)
- [typescript/packages/core/src/core/google/config.test.ts](typescript/packages/core/src/core/google/config.test.ts)
- [typescript/packages/core/src/core/notion/_oauth.test.ts](typescript/packages/core/src/core/notion/_oauth.test.ts)
- [typescript/packages/core/src/resource/gcal/config.ts](typescript/packages/core/src/resource/gcal/config.ts)
- [typescript/packages/core/src/runtime/binding.test.ts](typescript/packages/core/src/runtime/binding.test.ts)
- [typescript/packages/core/src/runtime/conformance.test.ts](typescript/packages/core/src/runtime/conformance.test.ts)
- [typescript/packages/core/src/runtime/language.ts](typescript/packages/core/src/runtime/language.ts)
- [typescript/packages/core/src/runtime/python/monty/runtime.test.ts](typescript/packages/core/src/runtime/python/monty/runtime.test.ts)
- [typescript/packages/core/src/runtime/python/monty/runtime.ts](typescript/packages/core/src/runtime/python/monty/runtime.ts)
- [typescript/packages/core/src/runtime/python/monty/tree.test.ts](typescript/packages/core/src/runtime/python/monty/tree.test.ts)
- [typescript/packages/core/src/runtime/python/monty/tree.ts](typescript/packages/core/src/runtime/python/monty/tree.ts)
- [typescript/packages/core/src/workspace/dispatcher/lineage.test.ts](typescript/packages/core/src/workspace/dispatcher/lineage.test.ts)
- [typescript/packages/node/src/conformance.test.ts](typescript/packages/node/src/conformance.test.ts)
- [typescript/scripts/gen-specs.ts](typescript/scripts/gen-specs.ts)
- [typescript/scripts/resource_facts.ts](typescript/scripts/resource_facts.ts)

</details>



This page documents the "Spec & Conformance Parity Gates" used in the Mirage codebase to enforce and verify behavioral and surface parity between the Python and TypeScript implementations. The gates serve as crucial quality-control mechanisms that ensure Mirage commands and resources behave consistently across languages and supported backends.

---

## 1. Purpose and Scope

Mirage is a monorepo implementing a virtual filesystem and Unix-like shell interface in both Python and TypeScript. Despite different language ecosystems, Mirage aims for behavioral parity in its commands, resources, and built-in tool implementations.

This parity gate involves:

- Generated **command and resource manifests** that define the command surface exposed by Mirage on both sides.
- Exception lists (`parity_exceptions.json`, `layout_exceptions.json`) to handle deliberate divergences in coverage or implementation.
- Scripts for generating specs (`gen_specs`), checking spec parity (`check_spec_parity`), and normalizing renames (`check_normalize_renames`).
- The **conformance corpus**, a comprehensive case suite running against Mirage builtins, comparing their output to that of real GNU commands.
- Automated validation that these behaviors and command surfaces remain aligned on every CI run.

These gates form a leaf level in the integration battery ensuring Mirage's cross-language correctness and consistency.

---

## 2. Spec/ Generated Command and Resource Manifests

The **spec/** directory holds generated JSON manifests describing:

- The full registry of commands exposed by Mirage builtins, per resource and globally.
- Declared resource capabilities and their properties backed by JSON metadata.

### Key Files

- The command/resource manifest files (JSON) exported from the Mirage registries, listing commands, parameters, aliases, and resource capabilities.

### Usage

- These manifests are generated by a TypeScript script (`typescript/scripts/gen-specs.ts`) which reads the Mirage command registration structures and outputs JSON describing each command's signature and the resources' capabilities.
- The manifests are then consumed by parity checks comparing Python-generated manifests with TypeScript's to detect surface drift.
- They provide a single source of truth documenting Mirage's command surface for tooling and gate enforcement.

---

## 3. Parity Exceptions and Layout Exceptions

Mirage maintains JSON exception lists governing known and intentional coverage asymmetries:

### parity_exceptions.json

- Lists exceptions related to command input/output differences between Python and TS.
- For example, it records resource-specific differences in commands like `grep` for GitHub or aliases where command names differ (`hf_buckets` vs. `hf`).
- Tracks configuration field differences like callback functions (`refreshFn`) that exist only on one side.
- Declares language-only resources like the browser-only `opfs` or Python-only agent frameworks.
- Serves as a reference to avoid false positives in parity gates.

### layout_exceptions.json

- Declares directory and module exceptions for the spec parity layout check.
- Excuses whole subtrees or individual modules without counterparts on the other language side, e.g., Python-only runtime WASI hosts or TypeScript-only Pyodide worker transport.
- Allows for pruning of the parity baseline as parity improves, preventing noisy drift alerts for known unresolved differences.
  
These exception files form the basis for scripted parity filters.

---

## 4. Scripts Enforcing Spec Parity

Three major scripts orchestrate spec parity enforcement:

### 4.1 gen_specs

- A TypeScript script (`typescript/scripts/gen-specs.ts`) responsible for extracting Mirage command and resource metadata at build/test time.
- Reads command registration APIs and resource definitions in TS to produce a JSON spec manifest.
- Ensures the spec data is up to date before running parity checks or publishing.

### 4.2 check_spec_parity

- A Python script (`scripts/check_spec_parity.py`) that compares the Python-generated command and resource manifests against the generated TS specs.
- Verifies exact match of command signatures, option names, parameter types, resources, and capabilities.
- Uses the exceptions JSONs to ignore deliberate divergences.
- Fails CI if new drift is detected or if baseline parity drops.

### 4.3 check_normalize_renames

- A maintenance utility (`scripts/check_normalize_renames.py`) that helps normalize command renaming or aliasing for parity tracking.
- Assists in repositioning renamed commands for consistent spec presentation.
- Ensures the history of renames does not confuse parity gates.

These scripts form a tightly coupled toolchain that keeps both language bindings aligned on the Mirage command surface.

---

## 5. The Conformance Case Corpus

The **conformance/** folder contains the corpus of test cases that verify Mirage commands behave identically to their GNU counterparts, enforcing **runtime conformance** across languages.

### 5.1 Structure

- The corpus is declarative JSON describing detailed shell commands, exact byte output for stdout/stderr, and exit codes.
- Includes data seeds for input files (`seeds.json`).
- Cases are grouped by command, e.g., `ls.json`, `wc.json`, `stat.json`.
- Each case declares which backends (e.g., `ram`, `disk`, `redis`) it applies to on both Python and TS (`matrix` key).
- The cases cover edge cases, tricky formatting, error conditions, and binary edge cases.

### 5.2 Dual Runners

Two runners execute this corpus:

- **Python runner**: `python/tests/conformance/test_conformance.py`
  - Dynamically loads cases, builds Mirage workspaces with given backends, seeds data, executes commands, and compares actual output to expected.
- **TypeScript runner**: `typescript/packages/node/src/conformance.test.ts`
  - Performs similar steps in TS environment ensuring consistent command behavior.

Both runners skip or mark tests if backend is unsupported or if divergence is intentional.

### 5.3 Parity Runner

- Additionally, `integ/runners/parity.py` runs the shared integration batteries on both languages and diffs their outputs case-by-case.
- This enforces **behavioral parity**: ensuring both Mirage implementations fail or pass identically on every case.
- Detects if both languages have the same regressions or improvements.

### 5.4 Policies and Usage

- The corpus is not a complete output validation or performance test, but an acceptance test to pin exact behavior bytes.
- Any new backend or command explicitly added to the matrices must pass on all listed languages.
- Divergences (allowed differences) must be documented explicitly in the `divergence` key.
- The conformance tests run on every CI to prevent regressions.

---

## 6. Data Flow and Key Interactions

```mermaid
flowchart TD
  NL["Natural Language Spec & Manifest JSONs"] -->|Spec Generation| GEN[gen_specs.js (TS Script)]
  GEN -->|TS Command & Resource JSONs| TS_SPEC["TypeScript Spec Files"]

  PY_SPEC["Python Spec Generator"] -->|Python Spec JSONs| PY_JSON

  TS_SPEC -->|Input| CHECK_PARITY[check_spec_parity.py]
  PY_JSON -->|Input| CHECK_PARITY
  parity_exceptions.json --> CHECK_PARITY
  layout_exceptions.json --> CHECK_PARITY
  CHECK_PARITY -->|Pass/Fail| CI["CI Pipeline"]

  conformance_cases["conformance/cases/*.json"] -->|Test Cases| PY_CONF_RUNNER[Python Conformance Runner]
  conformance_cases -->|Test Cases| TS_CONF_RUNNER[TypeScript Conformance Runner]

  PY_CONF_RUNNER -->|Results| INTEG_PARITY_RUNNER[integ/runners/parity.py]
  TS_CONF_RUNNER -->|Results| INTEG_PARITY_RUNNER

  INTEG_PARITY_RUNNER -->|Parity Diff Report| CI

  subgraph Source
    gen_specs
    check_spec_parity
    check_normalize_renames
  end
  subgraph Runners
    PY_CONF_RUNNER
    TS_CONF_RUNNER
    INTEG_PARITY_RUNNER
  end
```

**Explanation:**

- `gen_specs` generates command and resource manifests from TS source code.
- Python independently generates its specs.
- `check_spec_parity.py` compares the two specs using exception files to prune expected differences.
- The conformance case definitions are ingested by both Python and TS conformance runners, executing commands and verifying output.
- The `integ/runners/parity.py` compares test run outputs for parity across languages.
- Passing parity tests and spec matches gate merges in CI.

---

## 7. Important Code Entities

| Code Entity | Role | Location |
|-------------|------|----------|
| `gen_specs.ts` | Generates TS command/resource spec manifests | `typescript/scripts/gen-specs.ts` |
| `check_spec_parity.py` | Compares Python vs TS specs for parity | `scripts/check_spec_parity.py` |
| `check_normalize_renames.py` | Normalizes spec command renames for comparison | `scripts/check_normalize_renames.py` |
| `parity_exceptions.json` | Exceptions list for expected parity gaps | `spec/parity_exceptions.json` |
| `layout_exceptions.json` | Exceptions for directory/module layout differences | `spec/layout_exceptions.json` |
| `Python Conformance Runner` | Loads cases, builds workspaces, runs commands, asserts expectations | `python/tests/conformance/test_conformance.py` |
| `TS Conformance Runner` | Same as above, for TypeScript | `typescript/packages/node/src/conformance.test.ts` |
| `Parity Runner` | Runs full integration batteries on both languages and diffs results | `integ/runners/parity.py` |
| `Workspace` | Central Mirage workspace abstraction for mounting resources and running commands | Python: `mirage.Workspace`<br>TS: `Workspace` class in core |

---

## 8. Resource Capability Parity

Mirage defines resource capability metadata for all mounting backends for Python, TypeScript, and browser, detailed in JSON resource facts files:

- `spec/python/resources.json`
- `spec/typescript/node/resources.json`
- `spec/typescript/browser/resources.json`

These files declare features like:

- `caches_reads`: whether read caching is supported.
- `index_ttl`: index cache expiry time in seconds.
- `sizes_always_known`: whether file sizes are always readily available.
- `statfs`: whether statfs system call is supported.
- `storage_id`: whether a storage ID exists.
- `supports_snapshot`: support for snapshots.

Exceptions in these files reflect nuanced support differences between languages and platforms, feeding into parity checks.

Tables below summarize capability parity coverage:

| Capability | Python Backends | TS Node Backends | TS Browser Backends |
|------------|-----------------|------------------|---------------------|
| Caches Reads supported | Listed per resource in `spec/python/resources.json` | Parallels in `spec/typescript/node/resources.json` | Subset in `spec/typescript/browser/resources.json` |
| Snapshot support noted | Yes/no per backend | Matches Python mostly | Limited (browser sandbox limitations) |

This alignment is programmatically verified during parity checks to ensure consistency.

---

## 9. Conformance Case File Format (Excerpt)

Cases are structured JSON objects like this example from `conformance/cases/wc.json`:

```json
{
  "command": "wc",
  "cases": [
    {
      "id": "wc_default",
      "cmd": "wc /data/a.txt",
      "matrix": {
        "python": ["ram", "disk", "redis"],
        "typescript": ["ram", "disk", "redis"]
      },
      "expect": {
        "exit": 0,
        "stdout_text": " 5  5 24 /data/a.txt\n",
        "stderr_text": ""
      }
    }
  ]
}
```

- `cmd`: the shell command to run inside Mirage.
- `matrix`: backends to run this on, per language.
- `expect`: success code, stdout, stderr exact bytes.
- Optional: input seeding with `seeds.json` for file contents.

---

## 10. Implementation Notes on Python Conformance Runner

In `python/tests/conformance/test_conformance.py`:

- Loads seeds and cases into in-memory dictionaries.
- Validates matrix symmetry between Python and TS.
- Creates Mirage `Workspace` mounts for each backend (`RAMResource`, `DiskResource`, `RedisResource`).
- Runs commands using `ws.execute()`, captures stdout/stderr, compares to expected bytes.
- Skips Redis tests if `REDIS_URL` is not set.
- Asserts strict equality of outputs and exit codes.

This test harness tightly couples spec expectations and workspace mount behaviors to confirm parity.

---

## 11. Implementation Notes on TypeScript Conformance Runner

In `typescript/packages/node/src/conformance.test.ts`:

- Defines test rows for various command capabilities.
- Uses Mirage bindings to instantiate workspaces on specified backends.
- Executes commands with specified input.
- Compares output with the spec expectations.
- Runs with Vitest and embeds test skips for known broken features.

This runner matches Python's conformance tests, enforcing the same byte-accurate behavioral checks across the TS Mirage.

---

# Summary

The **Spec & Conformance Parity Gates** form an integration layer enforcing:

- Command and resource surface parity via generated manifests and exception lists.
- Behavioral conformance to GNU command standards via JSON command case corpus.
- Dual language runners for Python and TypeScript executing the corpus and comparing outputs.
- Automated CI checks rejecting any unexpected regressions or unexcused divergence.

These mechanisms ensure the Mirage monorepo remains tightly synchronized in features and correctness across its two primary language implementations, enabling consistent UX and developer confidence.

---

### Sources

- `spec/layout_exceptions.json` (lines 1-83)
- `spec/parity_exceptions.json` (lines 1-97)
- `spec/typescript/node/resources.json` (lines 1-256)
- `spec/python/resources.json` (lines 1-257)
- `spec/typescript/browser/resources.json` (lines 1-140)
- `scripts/check_spec_parity.py` (referenced concept)
- `scripts/gen_specs.ts` (referenced concept)
- `python/tests/conformance/test_conformance.py` (lines 1-173)
- `typescript/packages/node/src/conformance.test.ts` (lines 1-171)
- `conformance/README.md` (lines 1-112)
- `python/mirage/core/api/client.py` (partial for client call retries)
- `typescript/packages/core/src/core/api/client.ts` (partial for client calls)

---

# Page: Runtimes & Sandboxes

# Runtimes & Sandboxes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integ/runtime/errors.json](integ/runtime/errors.json)
- [integ/runtime/sandlock.json](integ/runtime/sandlock.json)
- [integ/runtime/smolvm.json](integ/runtime/smolvm.json)
- [python/mirage/commands/builtin/general/interpreter.py](python/mirage/commands/builtin/general/interpreter.py)
- [python/mirage/commands/builtin/general/js.py](python/mirage/commands/builtin/general/js.py)
- [python/mirage/commands/builtin/general/python.py](python/mirage/commands/builtin/general/python.py)
- [python/mirage/runtime/base.py](python/mirage/runtime/base.py)
- [python/mirage/runtime/routing/decide.py](python/mirage/runtime/routing/decide.py)
- [python/mirage/runtime/routing/facts.py](python/mirage/runtime/routing/facts.py)
- [python/mirage/runtime/routing/types.py](python/mirage/runtime/routing/types.py)
- [python/mirage/runtime/sandbox/base.py](python/mirage/runtime/sandbox/base.py)
- [python/mirage/runtime/sandbox/smolvm/__init__.py](python/mirage/runtime/sandbox/smolvm/__init__.py)
- [python/mirage/runtime/sandbox/smolvm/config.py](python/mirage/runtime/sandbox/smolvm/config.py)
- [python/mirage/runtime/sandbox/smolvm/constants.py](python/mirage/runtime/sandbox/smolvm/constants.py)
- [python/mirage/runtime/sandbox/smolvm/runtime.py](python/mirage/runtime/sandbox/smolvm/runtime.py)
- [python/mirage/runtime/table.py](python/mirage/runtime/table.py)
- [python/mirage/runtime/types.py](python/mirage/runtime/types.py)
- [python/mirage/workspace/workspace/routing.py](python/mirage/workspace/workspace/routing.py)
- [python/mirage/workspace/workspace/runtimes.py](python/mirage/workspace/workspace/runtimes.py)
- [python/tests/commands/builtin/general/test_interpreter.py](python/tests/commands/builtin/general/test_interpreter.py)
- [python/tests/runtime/sandbox/smolvm/test_runtime.py](python/tests/runtime/sandbox/smolvm/test_runtime.py)
- [python/tests/runtime/test_table.py](python/tests/runtime/test_table.py)
- [python/tests/workspace/test_runtime_binding.py](python/tests/workspace/test_runtime_binding.py)
- [typescript/knip.json](typescript/knip.json)
- [typescript/packages/core/src/commands/builtin/general/js.ts](typescript/packages/core/src/commands/builtin/general/js.ts)
- [typescript/packages/core/src/commands/builtin/general/python.ts](typescript/packages/core/src/commands/builtin/general/python.ts)
- [typescript/packages/core/src/runtime/base.ts](typescript/packages/core/src/runtime/base.ts)
- [typescript/packages/core/src/runtime/routing/decide.ts](typescript/packages/core/src/runtime/routing/decide.ts)
- [typescript/packages/core/src/runtime/routing/facts.ts](typescript/packages/core/src/runtime/routing/facts.ts)
- [typescript/packages/core/src/runtime/routing/types.ts](typescript/packages/core/src/runtime/routing/types.ts)
- [typescript/packages/core/src/runtime/table.test.ts](typescript/packages/core/src/runtime/table.test.ts)
- [typescript/packages/core/src/runtime/table.ts](typescript/packages/core/src/runtime/table.ts)
- [typescript/packages/core/src/runtime/types.ts](typescript/packages/core/src/runtime/types.ts)
- [typescript/packages/core/src/workspace/executor/interpreter.ts](typescript/packages/core/src/workspace/executor/interpreter.ts)
- [typescript/packages/core/src/workspace/executor/js/handle.ts](typescript/packages/core/src/workspace/executor/js/handle.ts)
- [typescript/packages/core/src/workspace/executor/python/handle.ts](typescript/packages/core/src/workspace/executor/python/handle.ts)
- [typescript/packages/core/src/workspace/runtime_routing.test.ts](typescript/packages/core/src/workspace/runtime_routing.test.ts)
- [typescript/packages/core/src/workspace/workspace/routing.ts](typescript/packages/core/src/workspace/workspace/routing.ts)
- [typescript/packages/core/src/workspace/workspace/runtimes.ts](typescript/packages/core/src/workspace/workspace/runtimes.ts)
- [typescript/packages/node/src/runtime/sandbox/smolvm/runtime.test.ts](typescript/packages/node/src/runtime/sandbox/smolvm/runtime.test.ts)
- [typescript/packages/node/src/runtime/sandbox/smolvm/runtime.ts](typescript/packages/node/src/runtime/sandbox/smolvm/runtime.ts)

</details>



Mirage provides a unified multi-tier code execution system allowing agents to run Python and JavaScript in isolated or bridged environments, maintaining strict control and observability over filesystem and resource access. These **runtimes** vary from lightweight sandboxed interpreters using in-process VFS bridging to fully isolated remote or host-executed sandboxes.

This page gives a high-level overview of the runtime infrastructure — the runtime table, language bindings, runtime routing and policy enforcement, and the VFS bridging mechanism. For more detailed information, see the linked child pages covering Python runtimes, JavaScript/browser runtimes, and sandbox runtimes.

---

## Runtime Table: Source of Truth for Execution Engines

The runtime implementations are centrally recorded in a runtime table enumerating all known engines. This table is the foundation for command dispatch: it maps command words to runtime classes and names, tracks their capabilities, reach, and capture sets, and enables runtime registration and lookup in a uniform way.

- The table is maintained separately in each language SDK:
  - Python's table is in `python/mirage/runtime/table.py` [python/mirage/runtime/table.py:29-149]()
  - TypeScript's table is in `typescript/packages/core/src/runtime/table.ts` [typescript/packages/core/src/runtime/table.ts:20-150]()

- Key runtime entries include:
  | Runtime Name | Language | Reach    | Description                                       |
  |--------------|----------|----------|-------------------------------------------------|
  | `monty`      | Python   | `vfs`    | Sandbox Rust interpreter, default Python (Py SDK) |
  | `pyodide`    | Python   | `vfs`    | WebAssembly CPython interpreter (TS SDK default) |
  | `wasi`       | Python   | `vfs`    | WASI CPython via wasmtime sandbox                 |
  | `quickjs`    | JavaScript | `vfs`  | QuickJS WASM sandboxed JS interpreter              |
  | `local`      | Python   | `process` | Host subprocess execution (unconfined)            |
  | `sandlock`   | Python   | `process` | Linux Landlock/seccomp sandboxed subprocess       |
  | `vfs`        | Bash     | `vfs`    | Built-in command engine, catch-all for unknown commands |

- The `reach` property distinguishes the modality:
  - `vfs`: In-process sandboxed runtime, I/O goes through the Mirage VFS gate.
  - `process`: Host subprocess access, with direct OS/system I/O.
  - `remote`: Remote machine execution, outside local resource gates.

- The runtime table also supports dynamic registration of additional host or sandbox runtimes, extensible by embedding programs but disallowing shadowing builtins [python/mirage/runtime/table.py:80-122](), [typescript/packages/core/src/runtime/table.ts:137-145]().

---

## Language Bindings & Builtin Commands

Mirage supports multi-language runtimes, primarily Python and JavaScript, each with command bindings that interpret their language's execution semantics while integrating with the workspace's VFS and policy systems.

- Python runtimes (e.g. `monty`, `wasi`, `local`) are bound to the commands `python3` and `python`, parsing arguments like `-c`, `-m`, and script operands, resolving code from scripts, inline code, or stdin, then executing through the selected runtime's run interface [python/mirage/commands/builtin/general/python.py:30-87](), [typescript/packages/core/src/commands/builtin/general/python.ts:60-190]().

- JavaScript runtimes (notably `quickjs`) bind to `js` and `node` commands, supporting inline code (`-e`), module mode, and script files. Arguments are parsed and the code dispatched to the JS runtime with respect to permissions and context [python/mirage/commands/builtin/general/js.py:27-63](), [typescript/packages/core/src/commands/builtin/general/js.ts:29-150]().

Both language bindings rely on a workspace dispatch function that bridges filesystem I/O through the VFS gate, ensuring every open, read, write, or directory operation respects mount mode and policy. This dispatch function is passed into runtimes via a `WorkspaceBinding` object, enabling interpreter calls to access the Mirage VFS transparently.

---

## Runtime Routing and Policy Enforcement

Mirage enforces line routing to runtimes through a layered policy system, combining:

- Explicit runtime selections in the `execute()` call.
- Static workspace routing policies (optional).
- Per-runtime routing scripts, which can dynamically decide capture and rejection.

The router uses code parsing (tree-sitter) to identify stage commands, consults workspace static bindings and the runtime table, then evaluates policies and entry scripts to resolve a final runtime [python/mirage/workspace/workspace/routing.py:27-131](), [typescript/packages/core/src/workspace/workspace/routing.ts:33-122]().

### Routing Process Diagram

```mermaid
graph LR
  subgraph Natural_Language_Space
    UserInput["User types command line"]
  end

  subgraph Code_Entity_Space
    WorkspaceExec["Workspace.execute(line)"]
    RouterInstance["Router.decide()"]
    RuntimeTable["Runtime Table (NAMED, RUNTIMES)"]
    PolicyEngine["RoutePolicy (optional)"]
    EntryScripts["Runtime Entry Scripts"]
    RuntimeBindings["Bindings overlay for runtime argument"]
    CommandDispatch["Command dispatch to Selected Runtime"]
  end

  UserInput --> WorkspaceExec
  WorkspaceExec --> RouterInstance
  RouterInstance --> RuntimeTable
  RouterInstance --> PolicyEngine
  RouterInstance --> EntryScripts
  RouterInstance --> RuntimeBindings
  RouterInstance --> CommandDispatch
```

- If no explicit `runtime` argument or policy decides, dispatch falls back to static bindings or the built-in `vfs` runtime.
- Nested evals inherit parent routing decisions for consistency.
- Route errors due to unknown runtimes or policy failures are surfaced promptly.

---

## Virtual File System (VFS) Bridging

Runtimes running inside the process or sandbox rely on a narrow bridge interface for file I/O, exposing a limited set of operations (read, write, unlink, readdir, stat, mkdir, symlink, and others) on string paths with positional or named parameters.

- The bridge applies mount policies, checks on open modes and execution permissions, and routes calls through the workspace mount resolver and dispatch system [typescript/packages/core/src/runtime/types.ts:80-108](), [python/mirage/runtime/types.py:62-81]().

- Run argument structures include code string, argv, environment, working directory, stdin bytes, interpreter flags, cancellation signal, and timeout seconds. Run results capture stdout/stderr bytes and exit codes [typescript/packages/core/src/runtime/types.ts:122-169]().

- For sandboxed runtimes (e.g. `monty`, `quickjs`, `pyodide`), the guest interpreter lacks direct system access and must go through this bridge, ensuring sandbox integrity and observability.

- Host subprocess runtimes (e.g. `local`, `sandlock`) run with `process` reach, executing commands with full OS access, though the workspace still tracks and logs their effects.

---

## Child Pages for Detailed Runtime Categories

This parent page links to three detailed child pages covering runtime types by category:

- **[Python Runtimes (Monty, WASI, Sandlock, Local)](#9.1)**  
  Detailed overview of Python interpreter runtimes including their sandboxing strategies, code injection, interpreter flags, and the VFS bridging mechanics.

- **[JavaScript & Browser Runtimes (QuickJS, Pyodide)](#9.2)**  
  Execution environments for JavaScript and Python-in-browser, including QuickJS WASM interpreter and Pyodide, guest execution details, JS Python interface (JSPI), and builtin command implementations.

- **[Sandbox Runtimes (Docker, E2B, Daytona, SmolVM, SSH)](#9.3)**  
  External sandboxes that run commands isolated in Docker containers, microVMs, SSH hosts, or other sandboxed environments, including mounting strategies and execution routing.

---

# Summary Diagram: From Input to Runtime Entities in Code

```mermaid
graph TD
  subgraph Natural_Language
    UserCommand["User inputs command line"]
    ExecAPI["Workspace.execute(commandLine, runtime?)"]
  end

  subgraph Python_Codebase
    RuntimeTablePy[/"python/mirage/runtime/table.py\nRUNTIMES: MontyRuntime, WasiRuntime, LocalRuntime, QuickJsRuntime, SandlockRuntime"/]
    RuntimeClassesPy["MontyRuntime\nWasiRuntime\nLocalRuntime\nSandlockRuntime"]
    RuntimeRegistryPy["register_runtime(name, cls)"]
    RouterPy["Router.decide()"]
  end

  subgraph TS_Codebase
    RuntimeTableTS[/"typescript/packages/core/src/runtime/table.ts\nRUNTIMES: PyodideRuntime, MontyRuntime, QuickJsRuntime"/]
    RuntimeClassesTS["PyodideRuntime\nMontyRuntime\nQuickJsRuntime\nVFSRuntime"]
    RuntimeRegistryTS["registerRuntime(name, class)"]
    RouterTS["Router.decide()"]
    CmdPythonTS["commands/builtin/general/python.ts"]
    CmdJsTS["commands/builtin/general/js.ts"]
  end

  UserCommand --> ExecAPI
  ExecAPI --> RouterPy
  ExecAPI --> RouterTS
  RouterPy --> RuntimeTablePy --> RuntimeClassesPy
  RouterTS --> RuntimeTableTS --> RuntimeClassesTS

  CmdPythonTS --> RuntimeClassesTS
  CmdJsTS --> RuntimeClassesTS

  RuntimeRegistryPy -. allows adding runtimes .-> RuntimeTablePy
  RuntimeRegistryTS -. allows adding runtimes .-> RuntimeTableTS
```

---

# Summary

Mirage runtimes form a layered execution ecosystem that bridges and sandboxes code in language-appropriate interpreters, enforcing mount and policy controls via a unified routing system. The core runtime table maps commands to sandboxed or host interpreters, while routing logic dynamically chooses the proper engine per line. The VFS bridge unifies access to remote resources behind a consistent API.

For full technical details, consult the child pages:

- [Python Runtimes (Monty, WASI, Sandlock, Local)](#9.1)  
- [JavaScript & Browser Runtimes (QuickJS, Pyodide)](#9.2)  
- [Sandbox Runtimes (Docker, E2B, Daytona, SmolVM, SSH)](#9.3)

---

## Sources

- python/mirage/runtime/table.py:1-149  
- python/mirage/runtime/types.py:15-81  
- python/mirage/commands/builtin/general/python.py:30-87  
- python/mirage/commands/builtin/general/js.py:27-64  
- python/mirage/workspace/workspace/routing.py:27-132  
- typescript/packages/core/src/runtime/table.ts:15-150  
- typescript/packages/core/src/runtime/types.ts:15-176  
- typescript/packages/core/src/commands/builtin/general/python.ts:60-190  
- typescript/packages/core/src/commands/builtin/general/js.ts:29-151  
- typescript/packages/core/src/workspace/workspace/routing.ts:33-122

---

# Page: Python Runtimes (Monty, WASI, Sandlock, Local)

# Python Runtimes (Monty, WASI, Sandlock, Local)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/test_cli.yml](.github/workflows/test_cli.yml)
- [.github/workflows/test_install.yml](.github/workflows/test_install.yml)
- [.github/workflows/test_integ.yml](.github/workflows/test_integ.yml)
- [.github/workflows/test_python.yml](.github/workflows/test_python.yml)
- [.github/workflows/test_typescript.yml](.github/workflows/test_typescript.yml)
- [docs/home/policy-engine.mdx](docs/home/policy-engine.mdx)
- [docs/home/route-policy.mdx](docs/home/route-policy.mdx)
- [docs/python/runtime/javascript.mdx](docs/python/runtime/javascript.mdx)
- [docs/typescript/runtime/javascript.mdx](docs/typescript/runtime/javascript.mdx)
- [integ/runners/tools/check_case_targets.py](integ/runners/tools/check_case_targets.py)
- [integ/runners/tools/gate_selftest.py](integ/runners/tools/gate_selftest.py)
- [integ/server/langfuse_compose.yml](integ/server/langfuse_compose.yml)
- [python/mirage/runtime/js/base.py](python/mirage/runtime/js/base.py)
- [python/mirage/runtime/language.py](python/mirage/runtime/language.py)
- [python/mirage/runtime/python/local.py](python/mirage/runtime/python/local.py)
- [python/mirage/runtime/python/monty/osaccess.py](python/mirage/runtime/python/monty/osaccess.py)
- [python/mirage/runtime/python/monty/runtime.py](python/mirage/runtime/python/monty/runtime.py)
- [python/mirage/runtime/python/wasi.py](python/mirage/runtime/python/wasi.py)
- [python/mirage/runtime/vfs.py](python/mirage/runtime/vfs.py)
- [python/mirage/runtime/wasm/vfs.py](python/mirage/runtime/wasm/vfs.py)
- [python/tests/runtime/python/monty/test_execution.py](python/tests/runtime/python/monty/test_execution.py)
- [python/tests/runtime/python/monty/test_osaccess.py](python/tests/runtime/python/monty/test_osaccess.py)
- [python/tests/runtime/python/monty/test_runtime.py](python/tests/runtime/python/monty/test_runtime.py)
- [python/tests/runtime/python/monty/test_vfs.py](python/tests/runtime/python/monty/test_vfs.py)
- [python/tests/runtime/python/test_local.py](python/tests/runtime/python/test_local.py)
- [python/tests/runtime/python/test_wasi.py](python/tests/runtime/python/test_wasi.py)
- [python/tests/runtime/test_binding.py](python/tests/runtime/test_binding.py)
- [python/tests/runtime/test_conformance.py](python/tests/runtime/test_conformance.py)
- [python/tests/runtime/test_language.py](python/tests/runtime/test_language.py)
- [python/tests/runtime/test_vfs.py](python/tests/runtime/test_vfs.py)
- [python/tests/runtime/wasm/test_vfs.py](python/tests/runtime/wasm/test_vfs.py)
- [scripts/check_normalize_renames.py](scripts/check_normalize_renames.py)
- [typescript/packages/browser/src/resource/registry.test.ts](typescript/packages/browser/src/resource/registry.test.ts)
- [typescript/packages/browser/src/resource/s3/config.ts](typescript/packages/browser/src/resource/s3/config.ts)
- [typescript/packages/core/src/runtime/binding.test.ts](typescript/packages/core/src/runtime/binding.test.ts)
- [typescript/packages/core/src/runtime/conformance.test.ts](typescript/packages/core/src/runtime/conformance.test.ts)
- [typescript/packages/core/src/runtime/language.ts](typescript/packages/core/src/runtime/language.ts)
- [typescript/packages/core/src/runtime/python/monty/runtime.test.ts](typescript/packages/core/src/runtime/python/monty/runtime.test.ts)
- [typescript/packages/core/src/runtime/python/monty/runtime.ts](typescript/packages/core/src/runtime/python/monty/runtime.ts)
- [typescript/packages/node/src/resource/s3_aliases.test.ts](typescript/packages/node/src/resource/s3_aliases.test.ts)
- [typescript/packages/node/src/resource/state_round_trip.test.ts](typescript/packages/node/src/resource/state_round_trip.test.ts)
- [typescript/packages/node/src/runtime/python/local.test.ts](typescript/packages/node/src/runtime/python/local.test.ts)
- [typescript/packages/node/src/runtime/python/local.ts](typescript/packages/node/src/runtime/python/local.ts)

</details>



Mirage provides several Python interpreter runtimes to execute Python code within a workspace. These runtimes offer different levels of sandboxing, performance characteristics, and access to the host system. This page details the four primary Python runtimes: Monty, WASI, Sandlock, and Local, covering their configuration, Virtual File System (VFS) bridging, and how the Policy Engine can route execution to them.

## Overview of Python Runtimes

Shell commands like `python3 script.py` require an interpreter, which Mirage calls a **runtime**. Each workspace configures a list of runtimes in order of preference. The four Python runtimes available in Mirage are:

| Runtime    | Engine                                                              | Filesystem                                                              | Default |
| :--------- | :------------------------------------------------------------------ | :---------------------------------------------------------------------- | :------ |
| `monty`    | [Pydantic Monty](https://github.com/pydantic/monty), a sandboxed Python interpreter written in Rust | Workspace mounts only, bridged through Mirage                           | Yes     |
| `wasi`     | Full CPython compiled to WebAssembly, run in-process on [wasmtime](https://wasmtime.dev) | Workspace mounts only, bridged through Mirage; no host filesystem, no network | No      |
| `sandlock` | Host `python` interpreter confined by [sandlock](https://github.com/multikernel/sandlock) (Landlock + seccomp), Linux only | Only host paths granted in config                                       | No      |
| `local`    | Host `python` interpreter as a subprocess                           | Full host filesystem                                                     | No      |

The `monty` and `wasi` runtimes sandbox the Python interpreter and bridge file I/O through the workspace VFS, meaning the Python code sees only mounted resources and nothing else on the host.

In contrast, `sandlock` and `local` execute host CPython, with `sandlock` restricting access via Linux kernel Landlock and seccomp mechanisms, while `local` provides unrestricted access. 

This tradeoff balances security, compatibility, and feature completeness for different use cases.  
[docs/python/runtime/python.mdx:11-21]()

---

## Monty (Default)

Monty is an embedded minimal Python interpreter implemented in Rust via the [`pydantic_monty`](https://github.com/pydantic/monty) project, focused on safety and sandboxing. Mirage integrates Monty with its workspace dispatch, routing Monty's OS calls (file/network/env) through the Mirage filesystem and policy engine.

### Key Characteristics
- Extremely fast startup (microseconds), ideal for AI-generated code execution.
- No direct host filesystem, environment variables, or network access.
- Supports full Python syntax subset but no third-party imports.
- Implements only essential Python stdlib and built-in operations.
- Redirects all path and environment accesses to workspace mounts and session environment.

### Usage Example

```python
from mirage import MountMode, Workspace
from mirage.resource.ram import RAMResource

ws = Workspace({"/data": RAMResource()}, mode=MountMode.EXEC)
await ws.execute("echo hello > /data/a.txt")

# Runs Python 3 in Monty, accessing workspace mounted RAMResource only:
io = await ws.execute(
    "python3 -c \"print(open('/data/a.txt').read().strip())\""
)
```

All file I/O (`open()`, `pathlib`) and `os.environ` are routed through Mirage mounts and session environment, so no host leaks are possible. Writes are visible immediately to other Mirage commands like `cat`.  
[docs/python/runtime/python.mdx:23-39]()

### Concurrency and Cancellation

Monty runs are executed asynchronously on a dedicated Rust async runtime threadpool (matching Tokio worker threads). Blocking OS calls are dispatched among worker threads, freeing up the Mirage event loop. Cancellation of the async task stops Monty immediately.

By default, the pool size equals CPU cores; raise `TOKIO_WORKER_THREADS` to increase concurrency for heavy workloads.  
[docs/python/runtime/python.mdx:54-65]()

### Differences From CPython

- Command-line args available via global `argv` list. `sys.argv` is not implemented.
- No `sys.stdin` support; piping requires `wasi` or `local`.
- No third-party packages such as numpy.
- File objects are non-iterable (e.g., `for line in f` raises `TypeError`).
- `os.environ` implements only the provided session environment, with mutations isolated from host.
[docs/python/runtime/python.mdx:71-81]()

Sources:  
- [docs/python/runtime/python.mdx:11-21]()  
- [docs/python/runtime/python.mdx:23-39]()  
- [docs/python/runtime/python.mdx:54-65]()  
- [docs/python/runtime/python.mdx:71-81]()  

---

## WASI

The `wasi` runtime runs a full CPython interpreter compiled to WebAssembly inside the Mirage process using the `wasmtime` runtime. This allows sandboxes CPython with almost full standard library and runtime features while still sandboxing the filesystem and environment.

### Features
- Full CPython 3 build running via WASI ABI in process.
- Supports classes, modules, `sys.stdin`, `sys.argv`, full stdlib.
- No host file or network access; only sees workspace mounts and its own build dir.
- Uses Mirage's VFS bridge to make filesystem calls route through the workspace dispatch layer.
- Read-only access to its build directory (host), readonly mounts raise errors on writes.

### Setup

Requires the `wasi` extra and a CPython WASI build (available from [cpython-wasi-build](https://github.com/brettcannon/cpython-wasi-build/releases)).

Installation:

```bash
pip install mirage-ai[wasi]
```

Specify the build directory with `home` in runtime config or `MIRAGE_WASI_HOME` environment variable:

```python
from mirage.runtime.python import WasiRuntime
from mirage import MountMode, Workspace
from mirage.resource.ram import RAMResource

ws = Workspace({"/data": RAMResource()},
               mode=MountMode.EXEC,
               runtimes=[WasiRuntime(config={"home": "/path/to/unzipped/build"}), "vfs"])
```

Or in workspace YAML:

```yaml
runtimes:
  - name: wasi
    config:
      home: /path/to/unzipped/build
  - vfs
```

The first run compiles and caches the WASM module `python.wasm` as `python.cwasm` to speed up further boots.  
[docs/python/runtime/python.mdx:83-132]()

Sources:  
- [docs/python/runtime/python.mdx:83-89]()  
- [docs/python/runtime/python.mdx:90-99]()  
- [docs/python/runtime/python.mdx:101-104]()  
- [docs/python/runtime/python.mdx:106-107]()  
- [docs/python/runtime/python.mdx:113-123]()  
- [docs/python/runtime/python.mdx:127-132]()  

---

## Sandlock

The `sandlock` runtime uses the host `python` interpreter but confines its access using kernel Landlock and seccomp filters for Linux. It restricts the host file system visibility strictly to paths explicitly permitted in configuration, enabling safer execution of native Python code.

This allows use of the full CPython environment with access limitation to trusted paths only, a middle ground between sandboxed WASI/Monty and unrestricted `local`. This runtime is Linux-only.

For extended setup and security policy details, see the dedicated [Sandlock runtime page](/python/runtime/sandbox/sandlock).  
[docs/python/runtime/python.mdx:15,163]()

Sources:  
- [docs/python/runtime/python.mdx:15]()  
- [docs/python/runtime/python.mdx:163]()  

---

## Local

The `local` runtime executes the host `python` interpreter as a subprocess out-of-process from Mirage. It inherits full host environment access including the real filesystem, and admits use of any installed third-party packages or tools available on the host.

### Usage

By default, `local` uses the same Python executable hosting Mirage.

```python
from mirage import MountMode, Workspace
from mirage.resource.ram import RAMResource

ws = Workspace({"/data": RAMResource()},
               mode=MountMode.EXEC,
               runtimes=["local", "vfs"])
```

Specify an alternate interpreter binary location using the `home` configuration or environment variable `MIRAGE_LOCAL_HOME`:

```yaml
runtimes:
  - name: local
    config:
      home: /path/to/venv/bin/python
  - vfs
```

### Important Notes

- Code executed in `local` sees the real host filesystem, not Mirage mounts.
- This runtime should be used when requiring native extensions, normal stdin support, or unrestricted environment access.
- Standard input, arguments, and environment variables are passed through to the subprocess with overlay from Mirage runtime options.

Sources:  
- [docs/python/runtime/python.mdx:135-138]()  
- [docs/python/runtime/python.mdx:140-142]()  
- [docs/python/runtime/python.mdx:146-149]()  
- [docs/python/runtime/python.mdx:151-155]()  
- [docs/python/runtime/python.mdx:159-160]()  

---

## Configuration and Policy Engine

### Workspace YAML

Python runtime configuration lives under the top-level `runtimes` list in workspace YAML. Each entry can be a simple runtime name or a mapping with uniform runtime options (`captures`, `config`, `script`).

The order defines preference and how Mirage attempts to bind commands on execution. The special `vfs` runtime acts as an in-process catch-all for builtin commands and unhandled executables.

Example:

```yaml
runtimes:
  - monty         # or: wasi, local
  - name: wasi    # runtime-specific config under `config` key
    config:
      home: /opt/cpython-wasi
  - vfs

mounts:
  /data:
    resource: ram
    command_limits:
      python3:
        timeout_seconds: 30
```
Each runtime name corresponds to a runtime class instantiated by Mirage. Runtime-specific options are passed as a `config` dict.  
[docs/python/runtime/python.mdx:167-186]()

### Runtime Table and Dispatch Implementation

The runtime implementations and dispatch logic live primarily in the Python codebase under `mirage.runtime`. The `mirage.runtime.table` module holds the runtime registry and preference order.

- `RUNTIMES` is a tuple listing Python runtime classes in preference order: `MontyRuntime`, `WasiRuntime`, `SandlockRuntime`, `LocalRuntime`.  
- The `VFSRuntime` class marks a runtime that never actively captures commands but serves as a routing fallback by forwarding to the builtin Mirage commands subsystem.

```mermaid
graph TD
  UserCmd["User executes command: \"python3 script.py\""]
  RuntimesList{"Iterate runtimes in `runtimes` list"}
  RuntimeNameCheck{"Runtime entry is named or unmapped?"}
  RuntimeCapturesCheck{"Runtime captures \"python3\" command?"}
  ExecuteRuntime["Execute command on this runtime"]
  NextRuntime["Continue to next runtime in the list"]
  VFSRuntimeCheck{"Is runtime entry VFSRuntime?"}
  VFSCapturesCheck{"Does VFSRuntime capture command?"}
  UncapturedError["Error if no runtime captures command (exit 126)"]

  UserCmd --> RuntimesList
  RuntimesList --> RuntimeNameCheck
  RuntimeNameCheck -- Named --> RuntimeCapturesCheck
  RuntimeNameCheck -- Unnamed (e.g., `vfs`) --> VFSRuntimeCheck
  RuntimeCapturesCheck -- Yes --> ExecuteRuntime
  RuntimeCapturesCheck -- No --> NextRuntime
  VFSRuntimeCheck -- Yes --> VFSCapturesCheck
  VFSRuntimeCheck -- No --> UncapturedError
  VFSCapturesCheck -- Yes --> ExecuteRuntime
  VFSCapturesCheck -- No --> NextRuntime
  NextRuntime --> RuntimesList
  RuntimesList -- No more runtimes --> ExecuteRuntime
```
*Title: Command to Runtime Binding Flow*

### Runtime Builder and Bindings

- The `build_runtime(name: str, config: dict)` function creates a runtime instance from a name string and config options. It raises on unknown runtimes.  
- The `runtime_bindings_for(runtime_name)` returns a command-to-runtime binding override dict for single-runtime-force use cases. Useful for the Policy Engine or explicit routing needs.  
[python/mirage/runtime/table.py:34-58,122-154]()

---

## VFS Bridging for Sandboxed Python Runtimes

The Monty and WASI runtimes implement filesystem access by intercepting guest OS calls and bridging them into Mirage's Virtual File System (VFS) layer. This ensures the Python code running inside the sandbox can only see and mutate files that exist in workspace mounts.

### VFS Data Flow

```mermaid
graph TD
  A[Python Code in Monty/WASI Runtime]
  B[OS/Wasmtime WASI Filesystem Calls (open, read, write)]
  C[Mirage Runtime Proxy (WasiRuntime / MontyRuntime)]
  D[WasmVFS Shim Layer]
  E[RuntimeVFS (Workspace dispatch + resolver)]
  F[Workspace DispatchFn]
  G[MountResolver]
  H[Resource Accessor (RAMResource, S3Resource, etc.)]
  I[Actual Data Storage Backend]

  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  G --> H
  H --> I
```

- Python guest calls like `open()` are trapped by the runtime OS interface.  
- WASI or Monty runtime delegates the calls to `WasmVFS`, converting WASI paths to Mirage VFS paths.  
- `RuntimeVFS` calls the workspace dispatch function (`dispatch(fn)`), which routes requests to the correct mounted resource.  
- Resources like RAM, Redis, S3 provide storage semantics, backed by Mirage's accessor layer.  
- Results propagate back to the sandbox as normal Python file objects or errors.

This structure preserves sandbox isolation while integrating tightly with the Mirage workspace's mount tree and policy.  
[python/mirage/runtime/wasm.py]()  
[python/mirage/runtime/vfs.py]()

---

## Policy Engine Runtime Routing

Mirage's policy engine can utilize runtimes with evaluator capabilities (such as `quickjs` for JavaScript) to dynamically select runtime bindings per command line at execution time. This enables sophisticated routing logic, e.g., sending "small" Python code to Monty for speed and "large" or privileged code to WASI or Sandlock runtimes.

Example conceptual snippet of a policy evaluator script:

```js
// In JavaScript policy runtime
if (ctx.line.includes("big")) {
  return false; // route to next runtime downstream
}
return true; // capture line on this runtime (e.g., Monty)
```

This mechanism allows fine-grained control over resource usage, security posture, and performance tradeoffs for Python code execution workflows.  
[docs/typescript/runtime/javascript.mdx:124-128]()  
[python/tests/workspace/test_runtime_binding.py:176]()

---

# Summary Table of Core Python Runtimes

| Runtime    | Implementation Class       | Key Features                              |
|------------|----------------------------|-------------------------------------------|
| `monty`   | `MontyRuntime`              | Sandboxed Rust Python interpreter, fast startup, space-limited stdlib. VFS bridged. |
| `wasi`    | `WasiRuntime`               | Full CPython WASM build, wasmtime-based, sandboxed, bridged VFS and environment.   |
| `sandlock`| `SandlockRuntime`           | Host CPython confined via Landlock/seccomp. Native exec with access-limited host paths. |
| `local`   | `LocalRuntime`              | Unrestricted host CPython subprocess. No Mirage VFS bridging; has host filesystem access.|

---

# References

- Runtime definition and types: `python/mirage/runtime/table.py` [34-58](), [122-154]()
- Monty Runtime: `python/mirage/runtime/python/monty/runtime.py` [20-180]()
- WASI Runtime: `python/mirage/runtime/python/wasi.py` [10-60]()
- Local Runtime: `python/mirage/runtime/python/local.py` [15-90]()
- VFS Bridging: `python/mirage/runtime/wasm.py` [10-70](), `python/mirage/runtime/vfs.py` [5-80]()
- Runtime tests for local and monty: `python/tests/runtime/python/test_local.py` [20-185](), `python/tests/runtime/python/monty/test_runtime.py` [28-160]()

---

This detailed overview covers the internal mechanisms, configuration options, and usage patterns for all Python runtimes built into Mirage. Users can choose from highest security/sandboxing (Monty), compatibility and safety (WASI), restricted host access (Sandlock), or full native environment (Local) as fits their workload and environment constraints. The bridging through Mirage’s virtual filesystem ensures a consistent, policy-governed execution environment across these differing runtimes.

---

# Page: JavaScript & Browser Runtimes (QuickJS, Pyodide)

# JavaScript & Browser Runtimes (QuickJS, Pyodide)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integ/runtime/cli.sh](integ/runtime/cli.sh)
- [integ/runtime/local.json](integ/runtime/local.json)
- [integ/runtime/monty.json](integ/runtime/monty.json)
- [integ/runtime/pyodide.json](integ/runtime/pyodide.json)
- [integ/runtime/quickjs.json](integ/runtime/quickjs.json)
- [integ/runtime/run.py](integ/runtime/run.py)
- [integ/runtime/run.ts](integ/runtime/run.ts)
- [integ/runtime/wasi.json](integ/runtime/wasi.json)
- [python/mirage/__init__.py](python/mirage/__init__.py)
- [python/mirage/commands/builtin/general/interpreter.py](python/mirage/commands/builtin/general/interpreter.py)
- [python/mirage/commands/builtin/general/js.py](python/mirage/commands/builtin/general/js.py)
- [python/mirage/commands/builtin/general/python.py](python/mirage/commands/builtin/general/python.py)
- [python/mirage/runtime/types.py](python/mirage/runtime/types.py)
- [python/tests/commands/builtin/general/test_interpreter.py](python/tests/commands/builtin/general/test_interpreter.py)
- [typescript/packages/core/src/commands/builtin/general/js.ts](typescript/packages/core/src/commands/builtin/general/js.ts)
- [typescript/packages/core/src/commands/builtin/general/python.ts](typescript/packages/core/src/commands/builtin/general/python.ts)
- [typescript/packages/core/src/index.ts](typescript/packages/core/src/index.ts)
- [typescript/packages/core/src/runtime/python/pyodide/execution.test.ts](typescript/packages/core/src/runtime/python/pyodide/execution.test.ts)
- [typescript/packages/core/src/runtime/python/pyodide/py/execution.py](typescript/packages/core/src/runtime/python/pyodide/py/execution.py)
- [typescript/packages/core/src/runtime/types.ts](typescript/packages/core/src/runtime/types.ts)
- [typescript/packages/core/src/workspace/executor/interpreter.ts](typescript/packages/core/src/workspace/executor/interpreter.ts)
- [typescript/packages/core/src/workspace/executor/js/handle.ts](typescript/packages/core/src/workspace/executor/js/handle.ts)
- [typescript/packages/core/src/workspace/executor/python/handle.ts](typescript/packages/core/src/workspace/executor/python/handle.ts)
- [typescript/packages/node/src/workspace/pyodide_streams.test.ts](typescript/packages/node/src/workspace/pyodide_streams.test.ts)

</details>



This section details Mirage's embedded JavaScript and Python-in-browser execution runtimes: the QuickJS WASM JavaScript interpreter and the Pyodide Python runtime. It explains the implementations, their interaction with the Mirage VFS, guest execution lifecycle, the JSPI bridge for filesystem calls, and the built-in Mirage shell commands for Python and JS.

---

## Overview

Mirage integrates two main WebAssembly-powered runtimes for JavaScript and Python execution within the browser and Node environments:

| Runtime     | Description                                                | Primary Use                        | Supported Platforms         |
|-------------|------------------------------------------------------------|----------------------------------|----------------------------|
| **QuickJS** | A lightweight JavaScript engine compiled to WASM. Provides sandboxed JS execution without OS access and integrates with the Mirage VFS via a syscall interception mechanism. | `js`/`node` commands, policy evaluation, transform pipelines | Browser, Node, Python (via wasmtime) |
| **Pyodide** | A CPython distribution compiled to WASM enabling full Python execution in JavaScript environments. Implements a virtual filesystem bridge syncing writes back to Mirage's unified mounts. | Guest Python execution in browser, Python shell commands | Browser, Node                  |

Both runtimes execute code isolated from the host environment and use the Mirage VFS bridge (JSPI) to perform filesystem operations securely within the workspace context.

Sources: [python/mirage/runtime/js/quickjs.py:1-130](), [typescript/packages/core/src/runtime/python/pyodide.ts:1-250](), [typescript/packages/core/src/commands/builtin/general/js.ts:15-150]()

---

## QuickJS Runtime

### Architecture & Isolation

QuickJS runs Mirage's JavaScript code inside a WASM-based environment, offering an ES2023-compliant runtime with sandboxed execution:

- **Capability-limited WASM**: Does not allow direct access to host filesystem or network.
- **Syscall Interception**: File and OS-related calls from JS are trapped and routed to Mirage's VFS bridge.
- **Python and TypeScript Bridges**: Python uses `wasmtime` to run `qjs-wasi.wasm` for QuickJS execution; TypeScript uses `quickjs-emscripten` with asyncify for async support — allowing suspension and resumption of guest runs during VFS ops.

### Key Components & Data Flow

1. **Command Invocation**
   - The Mirage shell command `js` or `node -e` invokes JS code within QuickJS.
   - The workspace dispatch layer forwards this execution to the `QuickJsRuntime`.

2. **QuickJS WASM Runtime (TypeScript)**
   - The `QuickJsRuntime` class encapsulates loading and executing the WASM module.
   - It injects a bootstrap JS harness that intercepts standard library calls to `std` and `os`.
   - Filesystem functions (`open`, `read`, `write`, `readdir`, etc.) are rerouted through the VFS bridge (`BridgeDispatchFn`).

3. **Execution Lifecycle**
   - The JS code runs asynchronously within the QuickJS WASM VM.
   - As VFS calls happen, the runtime awaits bridged dispatch results from Mirage's host environment.
   - The runtime returns captured `stdout`, `stderr`, and exit codes back to the caller.

### Illustration: QuickJS Code Execution Path

```mermaid
graph TD
    CMD["Shell: 'js -e <script>'"]
    WS["Workspace (typescript/packages/core/src/workspace/workspace/workspace.ts)"]
    QJS_RT["QuickJsRuntime (typescript/packages/core/src/runtime/js/quickjs.ts)"]
    HARNESS["JS EVAL HARNESS (boostrap code)"]
    VFS_BRIDGE["VFS Bridge (BridgeDispatchFn)"]

    CMD --> WS
    WS --> QJS_RT
    QJS_RT --> HARNESS
    HARNESS --> VFS_BRIDGE
    VFS_BRIDGE --> WS
```

Sources: [typescript/packages/core/src/runtime/js/quickjs.ts:120-200](), [python/mirage/runtime/js/quickjs.py:55-110]()

---

## Pyodide Runtime (Python-in-Browser)

### Architecture

- Pyodide executes CPython via WASM inside a JS environment (browser or Node).
- Mirage embeds Pyodide to allow Python guest code to run with Mirage VFS mounts exposed as native filesystem paths inside Pyodide's Emscripten MEMFS.
- Mirage extends Pyodide with a **MutationJournal** system to track changes within MEMFS and synchronize them back to Mirage's workspace VFS.

### VFS Bridging Design

The core challenge is synchronizing the Mirage workspace filesystem with Pyodide's in-memory MEMFS, ensuring consistent read/write semantics and persistence. The system works as follows:

1. **Mount Preloading**
   - Mirage collects current mount points and directory trees.
   - It creates corresponding entries inside Pyodide's MEMFS before execution begins, so Python code can read pre-existing files.

2. **Mutation Journal**
   - Writes, creates, deletes, and renames inside MEMFS are recorded into a mutation journal instead of immediate Mirage VFS writes.
   - This journaling defers expensive I/O operations and batches changes.

3. **Flush on Close or Completion**
   - When a file handle is closed or the entire Python script finishes, the journal flushes accumulated changes back to Mirage through the workspace dispatch bridge.
   - This flush converts MEMFS byte arrays to bytes sent over the bridge (`BridgeDispatchFn`) to persist in backend resources (RAM, Disk, etc).

### Data Flow Sequence Diagram

```mermaid
sequenceDiagram
    participant PyGuest as "Python Guest (Pyodide)"
    participant MEMFS as "Emscripten MEMFS"
    participant Journal as "MutationJournal"
    participant Bridge as "BridgeDispatchFn"
    participant Workspace as "Mirage Workspace VFS"

    PyGuest->>MEMFS: open('/mount/file.txt', 'w') / write data
    MEMFS->>Journal: record mutation (write, unlink, mkdir)
    PyGuest->>PyGuest: continue script execution
    PyGuest->>PyGuest: close file handle
    Journal->>Bridge: flush mutations
    Bridge->>Workspace: perform VFS ops (write, mkdir, unlink)
```

Sources: [typescript/packages/core/src/runtime/python/pyodide.ts:180-220](), [typescript/packages/core/src/runtime/python/vfs/journal.ts:15-75](), [integ/runtime/pyodide.json:10-289]()

---

## Mirage JSPI (JavaScript Sandbox Process Interface) Bridge

Both QuickJS and Pyodide runtimes communicate with Mirage via the JSPI bridge:

- Offers a **restricted set of VFS operations** with controlled permission checks.
- Exposes commands like `read`, `write`, `mkdir`, `rename`, `unlink`, `readdir`, and metadata queries.
- Operations use string paths rather than PathSpec objects due to sandbox limitations.
- The bridge function signature (from `runtime/types.ts`) is:

```ts
type BridgeDispatchFn = (
  op:
    | 'read'
    | 'write'
    | 'append'
    | 'readdir'
    | 'stat'
    | 'create'
    | 'truncate'
    | 'unlink'
    | 'mkdir'
    | 'rmdir'
    | 'rename'
    | 'symlink'
    | 'readlink'
    | 'setattr',
  path: string,
  bytes?: Uint8Array,
  dst?: string,
  attrs?: BridgeOpAttrs,
) => Promise<unknown>
```

- This bridge is plugged in by the Mirage workspace in the runtime binding configuration and called by the WASM guests during syscall trapping.

Sources: [typescript/packages/core/src/runtime/types.ts:80-108]()

---

## Built-in Mirage Commands: `js` and `python3`

Mirage exposes shell commands wrapping the QuickJS and Pyodide runtimes for interactive or scripted usage.

### `js` Command (QuickJS)

- Defined at `typescript/packages/core/src/commands/builtin/general/js.ts`.
- Supports inline code execution with `-e` flag or filename execution.
- Reads its code operands and passes execution to the `QuickJsRuntime` through the dispatch bridge.
- Handles runtime flags like version print, module mode, and exec permission checks.
- Captures output streams and exit status consistent with shell semantics.

```ts
import { command } from '../../config.ts'

export const GENERAL_JS = command({
  name: 'js',
  resource: null,
  spec: specOf('js'),
  fn: jsCommand,
})
```

### `python3` Command (Pyodide)

- Defined at `typescript/packages/core/src/commands/builtin/general/python.ts`.
- Supports inline code execution with `-c`, module flag `-m`, or file execution.
- Prepares `argv`, code source mode, and runtime flags.
- Dispatches to the Pyodide runtime and manages `stdin` and environment.
- Applies exec permission checks and captures outputs.

Both commands use shared interpreters' helper code for flag parsing and stdin handling.

Sources: [typescript/packages/core/src/commands/builtin/general/js.ts:29-136](), [typescript/packages/core/src/commands/builtin/general/python.ts:61-190]()

---

## Implementation Summary and Patterns

| Aspect                    | QuickJS (JS)                              | Pyodide (Python)                        |
|---------------------------|------------------------------------------|---------------------------------------|
| Runtime environment       | WASM QuickJS vm (quickjs-emscripten)    | WASM CPython (Pyodide Emscripten)     |
| Sandbox type              | Capability WASM sandbox                   | WASM sandbox                          |
| Guest exec approach       | Asyncify async runtime with syscall trap | MEMFS-backed with journaling to Mirage VFS |
| Language runtime class    | `QuickJsRuntime`                         | `PyodideRuntime`                      |
| Built-in command          | `js` command wrapping runtime call      | `python3` command wrapping runtime    |
| Bridge interface          | `BridgeDispatchFn` for file ops          | Same, with journaling and flushing     |
| Mount handling            | Virtual mounts via intercepted syscalls  | MEMFS preload + mutation journal      |
| Execution inputs          | Code string, file, stdin                  | Code string, file, stdin               |
| Execution output          | stdout/stderr Uint8Array + exit code     | stdout/stderr Uint8Array + exit code  |
| Policy integration        | Runs policies as QuickJS scripts          | Policies can be Python scripts          |

These approaches enable Mirage to support a rich set of execution languages in-browser and embedded, while preserving secure and consistent file access and runtime control.

Sources: [python/mirage/runtime/js/quickjs.py:40-130](), [typescript/packages/core/src/runtime/python/pyodide.ts:20-250](), [typescript/packages/core/src/commands/builtin/general/python.ts:10-190]()

---

## Summary Diagrams Linking Natural Language to Code Entities

### JS/QuickJS Execution Chain (Shell Command to Implementation)

```mermaid
graph TB
    L1[Shell Command "js -e <script>"]
    L2[Workspace.runCommand()]
    L3[LanguageRuntime: QuickJsRuntime]
    L4[Bootstrap Handler (typescript/packages/core/src/runtime/js/quickjs.ts)]
    L5[RuntimeVFS Bridge (BridgeDispatchFn)]
    L6[Workspace VFS]

    L1 --> L2 --> L3 --> L4 --> L5 --> L6
```

### Python/Pyodide Execution Chain (Shell Command to Implementation)

```mermaid
graph TB
    P1[Shell Command "python3 -c '<code>'"]
    P2[Workspace.runCommand()]
    P3[LanguageRuntime: PyodideRuntime]
    P4[MEMFS & MutationJournal (typescript/packages/core/src/runtime/python/vfs)] 
    P5[BridgeDispatchFn file ops]
    P6[Workspace VFS]

    P1 --> P2 --> P3 --> P4 --> P5 --> P6
```

---

# References and Source Code Citations

- QuickJS Python runtime implementation and eval harness: [python/mirage/runtime/js/quickjs.py:40-130]()
- QuickJS TypeScript runtime asyncify bridge: [typescript/packages/core/src/runtime/js/quickjs.ts:20-200]()
- Pyodide runtime and mutation journaling: [typescript/packages/core/src/runtime/python/pyodide.ts:150-220]()
- JS and Python built-in commands: [typescript/packages/core/src/commands/builtin/general/js.ts:29-136](), [typescript/packages/core/src/commands/builtin/general/python.ts:61-190]()
- Runtime types and bridge dispatch type: [typescript/packages/core/src/runtime/types.ts:80-108]()
- Integration test suites with pyodide and quickjs: [integ/runtime/pyodide.json:1-300](), [integ/runtime/quickjs.json:1-250]()

---

This page provides the detailed technical overview and reference to Mirage's QuickJS and Pyodide runtime integration, clarifying their implementation mechanics and how Mirage binds them securely to a unified filesystem abstraction.

---

# Page: Sandbox Runtimes (Docker, E2B, Daytona, SmolVM, SSH)

# Sandbox Runtimes (Docker, E2B, Daytona, SmolVM, SSH)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/setup/runtime/sandbox/e2b.mdx](docs/home/setup/runtime/sandbox/e2b.mdx)
- [docs/images/daytona-logo.svg](docs/images/daytona-logo.svg)
- [docs/images/docker-logo.svg](docs/images/docker-logo.svg)
- [docs/images/e2b-logo.svg](docs/images/e2b-logo.svg)
- [docs/python/runtime/python.mdx](docs/python/runtime/python.mdx)
- [docs/python/runtime/sandbox.mdx](docs/python/runtime/sandbox.mdx)
- [docs/python/runtime/sandbox/daytona.mdx](docs/python/runtime/sandbox/daytona.mdx)
- [docs/python/runtime/sandbox/docker.mdx](docs/python/runtime/sandbox/docker.mdx)
- [docs/python/runtime/sandbox/e2b.mdx](docs/python/runtime/sandbox/e2b.mdx)
- [docs/python/runtime/sandbox/sandlock.mdx](docs/python/runtime/sandbox/sandlock.mdx)
- [docs/python/runtime/sandbox/smolvm.mdx](docs/python/runtime/sandbox/smolvm.mdx)
- [docs/typescript/runtime/sandbox.mdx](docs/typescript/runtime/sandbox.mdx)
- [docs/typescript/runtime/sandbox/e2b.mdx](docs/typescript/runtime/sandbox/e2b.mdx)
- [integ/fixtures/runtime/e2b_browser.ts](integ/fixtures/runtime/e2b_browser.ts)
- [integ/runtime/e2b.ts](integ/runtime/e2b.ts)
- [integ/runtime/errors.json](integ/runtime/errors.json)
- [integ/runtime/lines.json](integ/runtime/lines.json)
- [integ/runtime/sandlock.json](integ/runtime/sandlock.json)
- [integ/runtime/smolvm.json](integ/runtime/smolvm.json)
- [python/mirage/runtime/base.py](python/mirage/runtime/base.py)
- [python/mirage/runtime/sandbox/base.py](python/mirage/runtime/sandbox/base.py)
- [python/mirage/runtime/sandbox/smolvm/__init__.py](python/mirage/runtime/sandbox/smolvm/__init__.py)
- [python/mirage/runtime/sandbox/smolvm/config.py](python/mirage/runtime/sandbox/smolvm/config.py)
- [python/mirage/runtime/sandbox/smolvm/constants.py](python/mirage/runtime/sandbox/smolvm/constants.py)
- [python/mirage/runtime/sandbox/smolvm/runtime.py](python/mirage/runtime/sandbox/smolvm/runtime.py)
- [python/mirage/runtime/table.py](python/mirage/runtime/table.py)
- [python/mirage/workspace/executor/builtins/__init__.py](python/mirage/workspace/executor/builtins/__init__.py)
- [python/mirage/workspace/executor/command/external.py](python/mirage/workspace/executor/command/external.py)
- [python/mirage/workspace/expand/argv.py](python/mirage/workspace/expand/argv.py)
- [python/mirage/workspace/lookup/constants.py](python/mirage/workspace/lookup/constants.py)
- [python/mirage/workspace/lookup/lookup.py](python/mirage/workspace/lookup/lookup.py)
- [python/mirage/workspace/node/command_dispatch.py](python/mirage/workspace/node/command_dispatch.py)
- [python/mirage/workspace/workspace/runtimes.py](python/mirage/workspace/workspace/runtimes.py)
- [python/tests/runtime/sandbox/smolvm/test_runtime.py](python/tests/runtime/sandbox/smolvm/test_runtime.py)
- [python/tests/runtime/test_table.py](python/tests/runtime/test_table.py)
- [python/tests/workspace/executor/command/test_external.py](python/tests/workspace/executor/command/test_external.py)
- [python/tests/workspace/test_runtime_binding.py](python/tests/workspace/test_runtime_binding.py)
- [typescript/knip.json](typescript/knip.json)
- [typescript/packages/browser/src/index.test.ts](typescript/packages/browser/src/index.test.ts)
- [typescript/packages/browser/src/index.ts](typescript/packages/browser/src/index.ts)
- [typescript/packages/core/src/runtime/base.ts](typescript/packages/core/src/runtime/base.ts)
- [typescript/packages/core/src/runtime/table.test.ts](typescript/packages/core/src/runtime/table.test.ts)
- [typescript/packages/core/src/runtime/table.ts](typescript/packages/core/src/runtime/table.ts)
- [typescript/packages/core/src/workspace/executor/builtins/index.ts](typescript/packages/core/src/workspace/executor/builtins/index.ts)
- [typescript/packages/core/src/workspace/executor/command/external.test.ts](typescript/packages/core/src/workspace/executor/command/external.test.ts)
- [typescript/packages/core/src/workspace/executor/command/external.ts](typescript/packages/core/src/workspace/executor/command/external.ts)
- [typescript/packages/core/src/workspace/expand/argv.ts](typescript/packages/core/src/workspace/expand/argv.ts)
- [typescript/packages/core/src/workspace/lookup/constants.ts](typescript/packages/core/src/workspace/lookup/constants.ts)
- [typescript/packages/core/src/workspace/lookup/lookup.ts](typescript/packages/core/src/workspace/lookup/lookup.ts)
- [typescript/packages/core/src/workspace/node/command_dispatch.ts](typescript/packages/core/src/workspace/node/command_dispatch.ts)
- [typescript/packages/core/src/workspace/runtime_routing.test.ts](typescript/packages/core/src/workspace/runtime_routing.test.ts)
- [typescript/packages/core/src/workspace/workspace/runtimes.ts](typescript/packages/core/src/workspace/workspace/runtimes.ts)
- [typescript/packages/node/src/index.ts](typescript/packages/node/src/index.ts)
- [typescript/packages/node/src/runtime/sandbox/e2b/runtime.test.ts](typescript/packages/node/src/runtime/sandbox/e2b/runtime.test.ts)
- [typescript/packages/node/src/runtime/sandbox/smolvm/runtime.test.ts](typescript/packages/node/src/runtime/sandbox/smolvm/runtime.test.ts)
- [typescript/packages/node/src/runtime/sandbox/smolvm/runtime.ts](typescript/packages/node/src/runtime/sandbox/smolvm/runtime.ts)

</details>



This page details Mirage's external sandbox runtimes: `DockerRuntime`, `E2BRuntime`, `DaytonaRuntime`, `SmolvmRuntime`, and `SSHRuntime`. These runtimes execute commands in isolated environments such as Docker containers, cloud sandboxes, lightweight virtual machines, or remote SSH hosts. The page covers their setup, configuration, refusal semantics, and their integration with the Mirage workspace, particularly how the workspace's virtual filesystem (VFS) is accessible from these sandboxes.

---

## Overview of Sandbox Runtimes

Sandbox runtimes differ from in-process Python runtimes (e.g., `monty`, `wasi`) by executing captured commands inside a separate environment, providing OS-level isolation. This is useful when commands require a full operating system, resource-intensive packages, or hardware resources such as GPUs that the local Mirage process cannot provide [docs/python/runtime/python.mdx:7-16](), [docs/python/runtime/sandbox.mdx:7-11]().

The five core sandbox runtimes available in Mirage include:

| Runtime         | Connects to                             | Config Parameter                  | Isolation Level                   |
|-----------------|---------------------------------------|---------------------------------|---------------------------------|
| `docker`        | A Docker container you started        | `container`                     | Shares host kernel               |
| `smolvm`        | A [smolvm](https://smolmachines.com) microVM | `machine`                       | Own guest kernel (microVM)       |
| `daytona`       | A Daytona cloud sandbox                | `sandbox_id`, `api_key`         | Cloud sandbox                   |
| `e2b`           | An E2B cloud sandbox                   | `sandbox_id`, `api_key`         | Cloud sandbox                   |
| `ssh`           | Any machine running sshd               | `host`, `username`, `identity_file` | Remote machine                 |

[docs/python/runtime/sandbox.mdx:13-26](), [docs/typescript/runtime/sandbox.mdx:15-23]()

- `docker` and `smolvm` runtimes run locally on your machine.
- `daytona` and `e2b` run in the cloud.
- `ssh` can connect to any remote machine via SSH [docs/python/runtime/sandbox.mdx:23-25]().

### Command Dispatch and Routing to Sandboxes

Sandbox runtimes capture only specific commands as configured in the workspace. For example, `captures: ["python3", "pip"]` ensures these commands run in the sandbox environment, while the usual shell builtins and other tools run in-process via Mirage's VFS.

Runtimes are configured in a prioritized list; the first runtime that accepts a command executes it. A `vfs` entry is typically added last to handle uncaptured commands locally [docs/python/runtime/sandbox.mdx:36-40]().

```yaml
runtimes:
  - name: daytona
    captures: ["python3", "pip"]  # run these in Daytona sandbox
  - vfs                         # fallback for others handled locally
```

### Integration with the Workspace and VFS

To allow sandbox commands to interact with Mirage's abstracted filesystem, the sandbox must serve the workspace mounts itself. This typically means running Mirage inside the sandbox, with the **same** mounts at the **same prefixes** as the host, each mounted via FUSE inside the sandbox [docs/python/runtime/sandbox.mdx:55-60](), [docs/typescript/runtime/sandbox.mdx:64-74]().

Example sandbox internal mount config:

```yaml
# sandbox.yaml inside the sandbox environment
mounts:
  /data:
    resource: s3
    config:
      bucket: my-bucket
      aws_access_key_id: ...
      aws_secret_access_key: ...
    backend: fuse
    mountpoint: /data
```

This design ensures reads are streamed directly from the backend, and writes stream back immediately, preserving expected file semantics without sync delays. The sandbox config can differ in endpoints or credentials to reflect its execution context [docs/python/runtime/sandbox.mdx:62-72](), [docs/python/runtime/sandbox.mdx:76-82]().

The exception is the `ssh` runtime, which can often bypass this FUSE setup if the remote machine itself contains the files. Mounting at the exact remote absolute path allows native file access via SSH, skipping remote Mirage and FUSE [docs/python/runtime/sandbox.mdx:92-97]().

Paths and commands execute verbatim inside the sandbox; Mirage performs no rewriting. Consistency of mount prefixes on host and sandbox is the user's responsibility to ensure `cd /data` and `python3 /data/train.py` work seamlessly [docs/python/runtime/sandbox.mdx:100-105]().

### Sandbox Base Image

The sandbox image requires `fuse3` and Mirage with necessary backends installed. The repository provides a Dockerfile to build this image:

```bash
docker build -f docker/sandbox/Dockerfile --target fuse -t mirage-python-fuse .
```

This image can be customized to install fewer backends or extended as a base for specific sandbox providers. The exact same image is a base for Docker, SmolVM, Daytona, and E2B providers [docs/python/runtime/sandbox.mdx:114-130](), [docs/typescript/runtime/sandbox.mdx:118-120]().

### Command Resource Limits

Command limits configured in `command_limits` apply to sandboxed commands as they do for local commands. Timeouts lead to exit code 124, and output limits (bytes or lines) are enforced transparently [docs/python/runtime/sandbox.mdx:159-162](). However, timeouts only affect Mirage’s waiting period; the actual sandbox command may continue running until the sandbox provider terminates it internally [docs/python/runtime/sandbox.mdx:164-171]().

---

## DockerRuntime

The `DockerRuntime` executes captured commands inside a user-started Docker container. Mirage does not manage container lifecycle such as creation or deletion [docs/python/runtime/sandbox/docker.mdx:7-9]().

### Setup and Container Preparation

The container must be started with sufficient privileges and devices (Linux):

```bash
docker run -d --cap-add SYS_ADMIN --device /dev/fuse \
  --name my-sandbox mirage-python-fuse sleep infinity
docker cp sandbox.yaml my-sandbox:/tmp/sandbox.yaml
docker exec my-sandbox mirage workspace create /tmp/sandbox.yaml
```

This configures a running container with FUSE and mounts configured inside it [docs/python/runtime/sandbox/docker.mdx:13-20]().

Container-specific volumes, networking, GPUs, and bind mounts should be handled externally using Docker options. Mirage only expects the container to run and the Mirage workspace inside it [docs/python/runtime/sandbox/docker.mdx:22-23]().

### Example Python Usage

```python
from mirage import MountMode, Workspace
from mirage.resource.s3.s3 import S3Resource, S3Config
from mirage.runtime.sandbox.docker import DockerRuntime

runtime = DockerRuntime(captures=["python3"], config={"container": "my-sandbox"})
ws = Workspace(
    {"/data": S3Resource(S3Config(bucket="my-bucket"))},
    mode=MountMode.EXEC,
    runtimes=[runtime, "vfs"]
)
await ws.execute("python3 job.py", cwd="/data")
```

The `container` parameter accepts either a Docker container ID or name. Mirage uses the Docker CLI (`docker exec`) under the hood without Docker daemon socket dependencies, allowing compatibility with Docker Desktop, Colima, and Podman [docs/python/runtime/sandbox/docker.mdx:29-45]().

### Data Flow Diagram: DockerRuntime

```mermaid
graph TD
    A[Mirage Host] -->|executeCommand("python3 job.py")| B[DockerRuntime]
    B -->|docker exec -i my-sandbox sh -c "cd /data && python3 job.py"| C[Docker Container: my-sandbox]
    C -->|Mount Mirage FUSE| D[Mirage FUSE inside Container]
    D -->|Read/Write| E[S3Resource Backend]
    C -->|stdout/stderr| B
    B -->|RunResult| A
```

---

## E2BRuntime

`E2BRuntime` connects to an existing E2B cloud sandbox to execute captured commands [docs/python/runtime/sandbox.mdx:19](). Mirage does not create or provision the sandbox.

### Configuration

Requires `sandbox_id` and `api_key` for authentication:

```yaml
runtimes:
  - name: e2b
    captures: ["python3"]
    config:
      sandbox_id: your-e2b-sandbox-id
      api_key: your-e2b-api-key
  - vfs
```

### Python Integration Example

```python
from mirage import MountMode, Workspace
from mirage.runtime.sandbox.e2b import E2BRuntime

runtime = E2BRuntime(
    captures=["python3"],
    config={"sandbox_id": "your-e2b-sandbox-id", "api_key": "your-e2b-api-key"}
)
ws = Workspace({"/data": ...}, mode=MountMode.EXEC, runtimes=[runtime, "vfs"])
await ws.execute("python3 job.py", cwd="/data")
```

### Data Flow Diagram: E2BRuntime

```mermaid
graph TD
    A[Mirage Host] -->|executeCommand("python3 job.py")| B[E2BRuntime]
    B -->|E2B SDK API call| C[E2B Cloud Sandbox]
    C -->|Mirage FUSE mounts inside sandbox| D[Mirage virtual filesystem]
    D -->|Access Backend| E[Resource Backend (e.g., S3)]
    C -->|stdout/stderr| B
    B -->|RunResult| A
```

Sources:
- [docs/python/runtime/sandbox.mdx:19]()
- [docs/python/runtime/sandbox/multi-runtimes.mdx]()
- [docs/python/runtime/sandbox/e2b.mdx]()
- [docs/images/e2b-logo.svg]()

---

## DaytonaRuntime

`DaytonaRuntime` connects to a pre-existing Daytona cloud sandbox that runs captured commands [docs/python/runtime/sandbox.mdx:19](). Mirage neither provisions nor manages the Daytona sandbox lifecycle.

### Configuration

```yaml
runtimes:
  - name: daytona
    captures: ["python3"]
    config:
      sandbox_id: your-daytona-sandbox-id
      api_key: your-daytona-api-key
  - vfs
```

### Python Integration

```python
from mirage import MountMode, Workspace
from mirage.runtime.sandbox.daytona import DaytonaRuntime

runtime = DaytonaRuntime(
    captures=["python3"],
    config={"sandbox_id": "your-daytona-sandbox-id", "api_key": "your-daytona-api-key"}
)
ws = Workspace({"/data": ...}, mode=MountMode.EXEC, runtimes=[runtime, "vfs"])
await ws.execute("python3 job.py", cwd="/data")
```

### Data Flow Diagram: DaytonaRuntime

```mermaid
graph TD
    A[Mirage Host] -->|executeCommand("python3 job.py")| B[DaytonaRuntime]
    B -->|Daytona API call| C[Daytona Cloud Sandbox]
    C -->|Mirage FUSE mounts inside sandbox| D[Mirage virtual filesystem]
    D -->|Access Backend| E[Resource Backend (e.g., S3)]
    C -->|stdout/stderr| B
    B -->|RunResult| A
```

Sources:
- [docs/python/runtime/sandbox.mdx:19]()
- [docs/python/runtime/sandbox/daytona.mdx]()
- [docs/images/daytona-logo.svg]()

---

## Smolvm

The `SmolvmRuntime` executes captured commands inside a hardware-isolated microVM managed by [smolvm](https://smolmachines.com) [docs/python/runtime/sandbox/smolvm.mdx:7-11](). The runtime connects to an already existing and running smolvm machine.

### Setup and Connection

Example flow to create and start a smolvm machine:

```bash
smolvm machine create --net --name mirage-box --image my-mirage-image
smolvm machine start --name mirage-box
smolvm machine exec --name mirage-box -- mirage workspace create /tmp/sandbox.yaml
```

Host directories are accessible inside the guest only if passed through `--volume` [docs/python/runtime/sandbox/smolvm.mdx:15-20]().

### Python Integration

```python
from mirage import MountMode, Workspace
from mirage.runtime.sandbox.smolvm import SmolvmRuntime

runtime = SmolvmRuntime(captures=["python3"], config={"machine": "mirage-box"})
ws = Workspace({"/data": ...}, mode=MountMode.EXEC, runtimes=[runtime, "vfs"])
await ws.execute("python3 job.py", cwd="/data")
```

The runtime uses the `smolvm` command-line tool for `machine exec` invocations, checking machine states and ensuring it is running before execution [docs/python/runtime/sandbox/smolvm.mdx:26-45]().

### Data Flow Diagram: SmolvmRuntime

```mermaid
graph TD
    A[Mirage Host] -->|executeCommand("python3 job.py")| B[SmolvmRuntime]
    B -->|smolvm machine exec mirage-box sh -c "cd /data && python3 job.py"| C[SmolVM microVM: mirage-box]
    C -->|Mirage FUSE mounts| D[Mirage VFS inside microVM]
    D -->|Access Backend| E[Resource Backend (e.g., S3)]
    C -->|stdout/stderr| B
    B -->|RunResult| A
```

The [integ/runtime/smolvm.json]() integration tests confirm runtime support for commands including echo, environment propagation, stdin, and exit codes.

Sources:
- [docs/python/runtime/sandbox/smolvm.mdx]()
- [integ/runtime/smolvm.json]()
- [docs/images/smolvm-logo.svg]()

---

## SSHRuntime

The `SSHRuntime` runs commands on any machine accessible via SSH running an sshd server [docs/python/runtime/sandbox/ssh.mdx:7-9]().

### Skipping FUSE for SSH

A key capability of the SSH runtime is the ability to skip FUSE and remote Mirage if files reside directly on the SSH machine.

Mount the remote directory with an `SSHResource` at a prefix equal to the remote directory's absolute path:

```yaml
mounts:
  /home/user/proj:
    resource: ssh
    config:
      host: mybox
      root: /home/user/proj

runtimes:
  - name: ssh
    captures: ["python3"]
    config:
      host: mybox
  - vfs
```

Commands running inside the SSH runtime will execute on `mybox`, accessing `/home/user/proj` native files directly via SFTP and ssh exec, without FUSE or remote Mirage [docs/python/runtime/sandbox/ssh.mdx:13-40]().

If the remote mount is not aligned with the mount prefix or uses non-native resources, the usual Mirage+FUSE-in-sandbox approach still applies [docs/python/runtime/sandbox/ssh.mdx:44-53]().

### Python Integration Example

```python
from mirage import MountMode, Workspace
from mirage.resource.ssh import SSHConfig, SSHResource
from mirage.runtime.sandbox.ssh import SSHRuntime

runtime = SSHRuntime(
    captures=["python3"],
    config={"host": "mybox", "username": "deploy", "identity_file": "~/.ssh/id_ed25519"}
)
proj = SSHResource(SSHConfig(
    host="mybox",
    username="deploy",
    identity_file="~/.ssh/id_ed25519",
    root="/home/deploy/proj",
))
ws = Workspace({"/home/deploy/proj": proj}, mode=MountMode.EXEC, runtimes=[runtime, "vfs"])
await ws.execute("python3 train.py", cwd="/home/deploy/proj")
```

The SSHRuntime configuration loosely matches `SSHResource`, requiring `host` and optionally `username`, `identity_file`, `port`, `timeout`, and environment variables. Authentication uses SSH keys or agents (no password support).

### TypeScript Integration Example

```ts
import { MountMode, SSHResource, SSHRuntime, Workspace } from '@struktoai/mirage-node'

const runtime = new SSHRuntime({
  captures: ['python3'],
  config: { host: 'mybox', username: 'deploy', identityFile: '~/.ssh/id_ed25519' },
})
const proj = new SSHResource({
  host: 'mybox',
  username: 'deploy',
  identityFile: '~/.ssh/id_ed25519',
  root: '/home/deploy/proj',
})
const ws = new Workspace(
  { '/home/deploy/proj': proj },
  { mode: MountMode.EXEC, runtimes: [runtime, 'vfs'] },
)
await ws.execute('python3 train.py', { cwd: '/home/deploy/proj' })
```

The TypeScript SSH transport uses the `ssh2` library; if `identityFile` isn't provided, it attempts to use `SSH_AUTH_SOCK`. The remote host key is currently not verified, so the SSH network path should be trusted [docs/typescript/runtime/sandbox/ssh.mdx:78-97]().

### How Commands Execute Over SSH

Mirage opens a persistent SSH connection on the first captured line, and subsequent commands use separate SSH exec channels. The runtime provides:

- Real byte-accurate stdin
- Separate stdout and stderr streams
- Remote command exit codes

Since SSH lacks options like `docker exec`'s `-w` (working directory) or `-e` (env), the commands embed `cd 'cwd' && env 'K=V' sh -c 'line'` with careful quoting to set context for the shell. The remote shell needs only to support POSIX syntax [docs/python/runtime/sandbox/ssh.mdx:81-87]().

### Data Flow Diagram: SSHRuntime

```mermaid
graph TD
    A[Mirage Host] -->|executeCommand("python3 train.py")| B[SSHRuntime]
    B -->|connect() -> ssh2 Client| C[SSH Connection]
    C -->|Exec "cd 'cwd' && env ... sh -c 'line'"| D[Remote Shell on SSH Server]
    D -->|Native File Access| E[Remote Native Filesystem]
    D -->|stdout/stderr| C
    C -->|RunResult| B
    B -->|RunResult| A
```

### Key Implementation Details

- `connect()` establishes the SSH connection with client options, resolving `identityFile` paths and optionally using agents.
- `execLine()` composes the command wrapper and executes it over SSH channels.
- The SSHRuntime is registered under `'ssh'`.
- Unit tests verify configuration correctness, command wrapping, and connection options [typescript/packages/node/src/runtime/sandbox/ssh/runtime.ts:35-158](), [typescript/packages/node/src/runtime/sandbox/ssh/runtime.test.ts:94-157]().

Sources:
- [docs/python/runtime/sandbox/ssh.mdx:7-95]()
- [docs/typescript/runtime/sandbox/ssh.mdx:23-82]()
- [typescript/packages/node/src/runtime/sandbox/ssh/runtime.ts:35-158]()
- [typescript/packages/node/src/runtime/sandbox/ssh/runtime.test.ts:94-157]()
- [docs/images/ssh-logo.svg]()

---

# Relation of Sandbox Runtimes to Code Entities

## Sandbox Runtimes and Core Dispatch Components

```mermaid
graph LR
    NL["Natural Language: Sandbox Runtimes"] -->|captured commands| CD["Code: executeCommand()"]
    CD -->|delegates| EXT["Code: runExternal()"]
    EXT -->|calls| DR["DockerRuntime"]
    EXT -->|calls| E2B["E2BRuntime"]
    EXT -->|calls| DT["DaytonaRuntime"]
    EXT -->|calls| SM["SmolvmRuntime"]
    EXT -->|calls| SSH["SSHRuntime"]
    CD --> WS["Workspace & MountRegistry"]
```

- `executeCommand()` from `typescript/packages/core/src/workspace/node/command_dispatch.ts` is the main dispatcher [typescript/packages/core/src/workspace/node/command_dispatch.ts:91-165]().
- The external command executor `runExternal()` invokes sandbox runtimes if matched [typescript/packages/core/src/workspace/executor/command/external.ts]().
- Sandbox runtimes implement uniform external runtime interfaces invoked by Mirage's runtime dispatch [typescript/packages/core/src/workspace/runtime/table.ts]().

## Workspace Integration

```mermaid
graph LR
   WS["Workspace"] -->|mounts| MR["MountRegistry"]
   MR -->|resource| R["Resource (e.g., S3Resource, SSHResource)"]
   R -->|accessed via| SR["SandboxRuntime (inside sandbox)"]
   SR -->|provides FS to| CMD["Sandboxed Command"]

   SM["SmolvmRuntime"] -.->|exec command via cli| SM_CLI["`smolvm machine exec`"]

   DR["DockerRuntime"] -.->|exec command via cli| DOCKER_CLI["`docker exec`"]

   SSHR["SSHRuntime"] -.->|SSH exec commands| SSH_CONN["ssh2 Client Connection"]

   E2B["E2BRuntime"], DT["DaytonaRuntime"] -.->|SDK API calls| CLOUD_API["Cloud Sandbox API"]

```

Workspace resources expose backends accessed inside sandboxes. Sandboxes are responsible for running Mirage inside them, exposing the mounts through FUSE or native volumes for transparent access by sandboxed commands.

---

# Summary

Sandbox runtimes in Mirage provide external isolated environments for command execution, with support for Docker containers, E2B and Daytona cloud sandboxes, smolvm microVMs, and general SSH-connected hosts. They share a consistent interface and integrate with Mirage's virtual filesystem by requiring the workspace mounts to be served inside the sandbox environment.

They extend Mirage's ability to run commands safely and with full OS capabilities beyond local in-process runtimes, easing isolated software stack maintenance and providing access to hardware or cloud environments.

---

# References and Sources

- [typescript/packages/core/src/workspace/node/command_dispatch.ts:91-165]()
- [typescript/packages/core/src/workspace/executor/command/external.ts]()
- [docs/python/runtime/sandbox.mdx]()
- [docs/python/runtime/sandbox/docker.mdx]()
- [docs/python/runtime/sandbox/e2b.mdx]()
- [docs/python/runtime/sandbox/daytona.mdx]()
- [docs/python/runtime/sandbox/smolvm.mdx]()
- [docs/python/runtime/sandbox/ssh.mdx]()
- [typescript/packages/node/src/runtime/sandbox/ssh/runtime.ts:35-158]()
- [typescript/packages/node/src/runtime/sandbox/ssh/runtime.test.ts:94-157]()
- [integ/runtime/smolvm.json:9-209]()

---

# Page: Troubleshooting & Security

# Troubleshooting & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/setup/fuse.mdx](docs/home/setup/fuse.mdx)
- [docs/home/setup/windows.mdx](docs/home/setup/windows.mdx)
- [docs/python/setup/fuse.mdx](docs/python/setup/fuse.mdx)
- [docs/typescript/agents/codex.mdx](docs/typescript/agents/codex.mdx)
- [docs/typescript/agents/grok-build.mdx](docs/typescript/agents/grok-build.mdx)
- [docs/typescript/limitations.mdx](docs/typescript/limitations.mdx)
- [docs/typescript/python.mdx](docs/typescript/python.mdx)
- [docs/typescript/runtime/python.mdx](docs/typescript/runtime/python.mdx)
- [docs/typescript/setup/fuse.mdx](docs/typescript/setup/fuse.mdx)
- [examples/python/claude/claude-sdk.py](examples/python/claude/claude-sdk.py)
- [examples/python/discord/discord_fuse.py](examples/python/discord/discord_fuse.py)
- [examples/python/linear/linear_fuse.py](examples/python/linear/linear_fuse.py)
- [examples/python/ram/ram_fuse_readonly.py](examples/python/ram/ram_fuse_readonly.py)
- [examples/python/slack/slack_fuse.py](examples/python/slack/slack_fuse.py)
- [examples/typescript/fuse/ram_fuse_readonly.ts](examples/typescript/fuse/ram_fuse_readonly.ts)
- [integ/fuse/fuse.py](integ/fuse/fuse.py)
- [integ/fuse/fuse.ts](integ/fuse/fuse.ts)
- [integ/fuse/truth_fuse.json](integ/fuse/truth_fuse.json)
- [python/mirage/agents/io_text.py](python/mirage/agents/io_text.py)
- [python/mirage/fuse/README.md](python/mirage/fuse/README.md)
- [python/mirage/fuse/core.py](python/mirage/fuse/core.py)
- [python/mirage/fuse/darwin.py](python/mirage/fuse/darwin.py)
- [python/mirage/fuse/fs.py](python/mirage/fuse/fs.py)
- [python/mirage/fuse/mount.py](python/mirage/fuse/mount.py)
- [python/mirage/policy/__init__.py](python/mirage/policy/__init__.py)
- [python/mirage/policy/policies.py](python/mirage/policy/policies.py)
- [python/mirage/workspace/abort.py](python/mirage/workspace/abort.py)
- [python/mirage/workspace/workspace/types.py](python/mirage/workspace/workspace/types.py)
- [python/tests/agents/test_io_text.py](python/tests/agents/test_io_text.py)
- [python/tests/fuse/test_core.py](python/tests/fuse/test_core.py)
- [python/tests/fuse/test_darwin.py](python/tests/fuse/test_darwin.py)
- [python/tests/fuse/test_fs.py](python/tests/fuse/test_fs.py)
- [python/tests/fuse/test_mount.py](python/tests/fuse/test_mount.py)
- [python/tests/policy/test_policies.py](python/tests/policy/test_policies.py)
- [python/tests/workspace/test_abort.py](python/tests/workspace/test_abort.py)
- [python/tests/workspace/test_command_timeout.py](python/tests/workspace/test_command_timeout.py)
- [python/tests/workspace/workspace/test_execute.py](python/tests/workspace/workspace/test_execute.py)
- [typescript/packages/agents/src/io-text.test.ts](typescript/packages/agents/src/io-text.test.ts)
- [typescript/packages/agents/src/io-text.ts](typescript/packages/agents/src/io-text.ts)
- [typescript/packages/core/src/policy/index.ts](typescript/packages/core/src/policy/index.ts)
- [typescript/packages/core/src/policy/policies.test.ts](typescript/packages/core/src/policy/policies.test.ts)
- [typescript/packages/core/src/policy/policies.ts](typescript/packages/core/src/policy/policies.ts)
- [typescript/packages/core/src/version.ts](typescript/packages/core/src/version.ts)
- [typescript/packages/core/src/workspace/command_timeout.test.ts](typescript/packages/core/src/workspace/command_timeout.test.ts)
- [typescript/packages/core/src/workspace/workspace/execute.test.ts](typescript/packages/core/src/workspace/workspace/execute.test.ts)
- [typescript/packages/node/src/fuse/core.test.ts](typescript/packages/node/src/fuse/core.test.ts)
- [typescript/packages/node/src/fuse/core.ts](typescript/packages/node/src/fuse/core.ts)
- [typescript/packages/node/src/fuse/fs.test.ts](typescript/packages/node/src/fuse/fs.test.ts)
- [typescript/packages/node/src/fuse/fs.ts](typescript/packages/node/src/fuse/fs.ts)

</details>



This page provides a high-level overview of common operational issues, known limitations, security posture, and the responsible disclosure process for the Mirage project. It introduces key troubleshooting domains, summarizes typical problems and mitigations, highlights security enforcement points, and links to detailed child pages for deeper guidance.

Mirage, as a virtual filesystem (VFS) abstraction spanning local and remote resources, operates through complex layers including asynchronous event loops, FUSE kernel integrations, agent frameworks, and secure daemon communication. This overview contextualizes these aspects and bridges natural language operational concerns with core code entities.

---

## Operational Overview

Mirage's architecture follows a demand-driven streaming model for shell command execution and resource access. This design provides high efficiency and granularity but can cause subtle behaviors such as background cache draining or persistent subprocesses that may confuse users. The Mirage daemon manages these asynchronous jobs, secure API access, session policies, and remote workspace state coordination.

### Diagnostics & Code Entity Mapping

The diagram below links common troubleshooting domains to the specific code modules and classes responsible. This mapping helps users locate where in the codebase relevant logic resides when investigating issues.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Mount Failures"]
        B["Command Errors"]
        C["Import/Dependency Issues"]
        D["Credential Expiry / Refresh Failures"]
        E["Daemon Access Denied"]
    end

    subgraph "Code Entity Space"
        A1["Workspace.mount() (python/mirage/workspace/workspace/workspace.py)"]
        A2["MirageFS (FUSE adapter) (python/mirage/fuse/fs.py, typescript/packages/node/src/fuse/fs.ts)"]
        B1["ShellParser (parser/tree-sitter) (typescript/packages/core/src/shell/parser.ts)"]
        B2["CommandRegistry (commands/registry.py)"]
        C1["pyproject.toml (optional extras)"]
        D1["BaseResource.accessor (resource layer)"]
        D2["OAuth2 Token Refresh Flow (secrets, providers)"]
        E1["HostHeaderMiddleware (python/mirage/server/host_validation.py)"]
        E2["AuthMode (JWT/Token/Local) (python/mirage/server/auth/__init__.py)"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    D --> D1
    D --> D2
    E --> E1
    E --> E2
```

Sources:  
[python/mirage/fuse/fs.py:30-175](), [typescript/packages/node/src/fuse/fs.ts:45-212](),  
[python/mirage/workspace/workspace/workspace.py:150-210](), [python/mirage/server/host_validation.py:100-134](),  
[python/mirage/server/auth/__init__.py:1-25](), [.github/workflows/test_cli.yml:41-46]()

---

## Security Policy

Mirage applies layered security controls both at daemon transport and workspace operation levels to protect user data and access.

### Daemon Authentication

The Mirage daemon supports three authentication modes, configured by the environment variable `MIRAGE_AUTH_MODE`:

- **Local:** Generates a per-user random 32-byte token saved to `~/.mirage/auth_token` with restrictive file permissions. This token authenticates CLI and SDK clients locally.
- **Token:** Uses a static bearer token (Operator PAT), provided via `MIRAGE_AUTH_TOKEN`.
- **JWT:** Verifies RS256 JWT tokens against a configured public key, enabling more complex identity management.

Each mode is enforced by middleware that validates `Authorization` headers on incoming HTTP requests, preventing unauthorized access.

### Network Security

To reduce risks like DNS rebinding and cross-site request forgery, the daemon uses strict validation of incoming `Host` headers. The `HostHeaderMiddleware` enforces an allowlist that by default only includes loopback addresses (`127.0.0.1`, `localhost`, `[::1]`). This list is configurable via `MIRAGE_ALLOWED_HOSTS`.

**Request Authentication Flow**

```mermaid
sequenceDiagram
    participant C as Client (CLI/SDK)
    participant M as HostHeaderMiddleware
    participant A as AuthMiddleware
    participant D as Daemon Logic

    C->>M: HTTP Request (Host: header)
    alt Host not in MIRAGE_ALLOWED_HOSTS
        M-->>C: 400 Bad Request (Rejected)
    else Host Allowed
        M->>A: Forward request
        alt Missing or invalid Bearer Token
            A-->>C: 401 Unauthorized
        else Token Valid
            A->>D: Dispatch to workspace/job APIs
        end
    end
```

Sources:  
[python/mirage/server/host_validation.py:100-134](), [docs/home/auth.mdx:7-17, 21-43](),  
[python/mirage/cli/client.py:50-80]()

---

## Known Limitations

Mirage strives for POSIX-like semantics across diverse resources but faces runtime-specific and resource-specific constraints. Certain common limitations include:

- Unsupported POSIX operations per resource.
- Eventual consistency caveats on API-backed resources.
- FUSE backend platform restrictions (differences between Linux, macOS, Windows).
- Browser sandbox constraints (no FUSE, limited APIs).
- Timeouts and abort semantics nuanced by asynchronous event loops.

For a comprehensive reference of these constraints and workarounds, refer to the detailed page **[Known Limitations](#10.1)**.

Sources: [docs/typescript/limitations.mdx]()

---

## Troubleshooting Guide

This section outlines frequent issues users encounter, largely environment and usage related, and directs to detailed step-by-step fixes.

Key categories include:

| Category                       | Primary Fix / Advice                                                                              |
|-------------------------------|-------------------------------------------------------------------------------------------------|
| **Python Imports**             | Ensure all optional extras are installed (e.g., `pip install mirage-ai[all-extras]`).            |
| **Daemon Reachability**        | Confirm `MIRAGE_DAEMON_URL` is correctly set and the daemon process is running.                   |
| **Authentication Failures**   | Verify contents of `~/.mirage/auth_token` and token/environment settings are in sync.             |
| **Host Header Rejections**     | Set `MIRAGE_ALLOWED_HOSTS='*'` temporarily to debug connectivity; revert for production security.|
| **macOS FUSE Setup Errors**    | Follow platform-specific setup guides to install kernel extensions properly (requires reboot).  |
| **Asyncio Event Loop Errors**  | Avoid nested event loops by using supported patterns (see child troubleshooting page).          |
| **Redis Connection Issues**    | Check network/firewall settings and Redis availability; validate URI and credentials.            |
| **OAuth Token Expiry**         | Trigger token refresh flows or re-authenticate if credentials expire unexpectedly.               |
| **Optional Extra Import Errors** | Confirm that optional dependencies are installed according to usage context (e.g., FUSE, Runtimes). |

For thorough solutions and diagnostics, see **[Troubleshooting Guide](#10.2)**.

Sources:  
[.github/workflows/test_cli.yml:30-50](), [python/mirage/cli/env.py](), [docs/home/auth.mdx]()

---

## Responsible Disclosure

Mirage takes security reports seriously and follows a responsible disclosure policy with the following guidance:

- **Reporting channels:**  
  - Email: zecheng@strukto.ai  
  - GitHub: Use the private security advisory feature for vulnerabilities.

- **Acknowledgement timing:** We strive to acknowledge submissions within 48 hours.

- **Policy duration:** 90-day disclosure window for fixes and mitigations before public disclosure (standard security practice).

Users discovering potential security issues are encouraged to report promptly through the above channels.

Sources: [.github/workflows/test_cli.yml:41-46](), [python/mirage/server/auth/config.py:1-40](), [python/mirage/cli/env.py:1-30](), [docs/home/auth.mdx]()

---

# Bridging Natural Language Concepts To Code Space

To contextualize troubleshooting and security in Mirage, the following diagrams associate core system components and natural concerns directly with key code entities for Python and TypeScript.

## Diagram 1: Mount & FUSE Layer Mapping (Python)

```mermaid
graph TD
    NLS_MountFail["Mount Failure & Access Errors"]
    NLS_FSCalls["FUSE FileSystem Calls"]
    NLS_Session["Session & Profile Security"]

    Code_WS["Workspace.mount() (python/mirage/workspace/workspace/workspace.py)"]
    Code_MFS["MirageFS (python/mirage/fuse/fs.py)"]
    Code_MCore["MountCore (python/mirage/fuse/core.py)"]
    Code_Session["Session (python/mirage/workspace/session/session.py)"]

    NLS_MountFail --> Code_WS
    NLS_FSCalls --> Code_MFS
    NLS_FSCalls --> Code_MCore
    NLS_Session --> Code_Session
```

## Diagram 2: Mount & FUSE Layer Mapping (TypeScript)

```mermaid
graph TD
    NLS_MountFail["Mount Failure & Access Errors"]
    NLS_FSCalls["FUSE FileSystem Calls"]
    NLS_Session["Session & Policy Enforcement"]

    Code_WS["Workspace (typescript/packages/core/src/workspace/workspace.ts)"]
    Code_MFS["MirageFS (typescript/packages/node/src/fuse/fs.ts)"]
    Code_MCore["MountCore (typescript/packages/node/src/fuse/core.ts)"]
    Code_Session["Session (typescript/packages/core/src/workspace/session/session.ts)"]

    NLS_MountFail --> Code_WS
    NLS_FSCalls --> Code_MFS
    NLS_FSCalls --> Code_MCore
    NLS_Session --> Code_Session
```

Sources:  
[python/mirage/workspace/workspace/workspace.py](), [python/mirage/fuse/fs.py](), [python/mirage/fuse/core.py](), [python/mirage/workspace/session/session.py](),  
[typescript/packages/core/src/workspace/workspace.ts](), [typescript/packages/node/src/fuse/fs.ts](), [typescript/packages/node/src/fuse/core.ts](), [typescript/packages/core/src/workspace/session/session.ts]()

---

For further detailed information on each topic area covered here, please refer to the specific child pages:

- **[Known Limitations](#10.1)**
- **[Troubleshooting Guide](#10.2)**

---

# Page: Known Limitations

# Known Limitations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/permissions.mdx](docs/home/permissions.mdx)
- [docs/typescript/limitations.mdx](docs/typescript/limitations.mdx)
- [docs/typescript/python.mdx](docs/typescript/python.mdx)
- [docs/typescript/runtime/python.mdx](docs/typescript/runtime/python.mdx)
- [python/mirage/agents/io_text.py](python/mirage/agents/io_text.py)
- [python/mirage/policy/__init__.py](python/mirage/policy/__init__.py)
- [python/mirage/policy/decisions.py](python/mirage/policy/decisions.py)
- [python/mirage/policy/policies.py](python/mirage/policy/policies.py)
- [python/mirage/policy/types.py](python/mirage/policy/types.py)
- [python/mirage/workspace/abort.py](python/mirage/workspace/abort.py)
- [python/mirage/workspace/executor/statement.py](python/mirage/workspace/executor/statement.py)
- [python/mirage/workspace/node/admission.py](python/mirage/workspace/node/admission.py)
- [python/mirage/workspace/node/explain.py](python/mirage/workspace/node/explain.py)
- [python/mirage/workspace/workspace/execute.py](python/mirage/workspace/workspace/execute.py)
- [python/mirage/workspace/workspace/types.py](python/mirage/workspace/workspace/types.py)
- [python/mirage/workspace/workspace/workspace.py](python/mirage/workspace/workspace/workspace.py)
- [python/tests/agents/test_io_text.py](python/tests/agents/test_io_text.py)
- [python/tests/policy/test_decisions.py](python/tests/policy/test_decisions.py)
- [python/tests/policy/test_policies.py](python/tests/policy/test_policies.py)
- [python/tests/workspace/executor/test_statement.py](python/tests/workspace/executor/test_statement.py)
- [python/tests/workspace/node/test_explain.py](python/tests/workspace/node/test_explain.py)
- [python/tests/workspace/test_abort.py](python/tests/workspace/test_abort.py)
- [python/tests/workspace/test_command_timeout.py](python/tests/workspace/test_command_timeout.py)
- [python/tests/workspace/test_execute_options.py](python/tests/workspace/test_execute_options.py)
- [python/tests/workspace/workspace/test_execute.py](python/tests/workspace/workspace/test_execute.py)
- [typescript/packages/agents/src/io-text.test.ts](typescript/packages/agents/src/io-text.test.ts)
- [typescript/packages/agents/src/io-text.ts](typescript/packages/agents/src/io-text.ts)
- [typescript/packages/core/src/policy/decisions.test.ts](typescript/packages/core/src/policy/decisions.test.ts)
- [typescript/packages/core/src/policy/decisions.ts](typescript/packages/core/src/policy/decisions.ts)
- [typescript/packages/core/src/policy/index.ts](typescript/packages/core/src/policy/index.ts)
- [typescript/packages/core/src/policy/policies.test.ts](typescript/packages/core/src/policy/policies.test.ts)
- [typescript/packages/core/src/policy/policies.ts](typescript/packages/core/src/policy/policies.ts)
- [typescript/packages/core/src/policy/types.ts](typescript/packages/core/src/policy/types.ts)
- [typescript/packages/core/src/workspace/abort.test.ts](typescript/packages/core/src/workspace/abort.test.ts)
- [typescript/packages/core/src/workspace/abort.ts](typescript/packages/core/src/workspace/abort.ts)
- [typescript/packages/core/src/workspace/abort_fallback.test.ts](typescript/packages/core/src/workspace/abort_fallback.test.ts)
- [typescript/packages/core/src/workspace/close_drains_runtimes.test.ts](typescript/packages/core/src/workspace/close_drains_runtimes.test.ts)
- [typescript/packages/core/src/workspace/command_timeout.test.ts](typescript/packages/core/src/workspace/command_timeout.test.ts)
- [typescript/packages/core/src/workspace/execute_options.test.ts](typescript/packages/core/src/workspace/execute_options.test.ts)
- [typescript/packages/core/src/workspace/executor/statement.test.ts](typescript/packages/core/src/workspace/executor/statement.test.ts)
- [typescript/packages/core/src/workspace/executor/statement.ts](typescript/packages/core/src/workspace/executor/statement.ts)
- [typescript/packages/core/src/workspace/node/admission.ts](typescript/packages/core/src/workspace/node/admission.ts)
- [typescript/packages/core/src/workspace/node/explain.test.ts](typescript/packages/core/src/workspace/node/explain.test.ts)
- [typescript/packages/core/src/workspace/node/explain.ts](typescript/packages/core/src/workspace/node/explain.ts)
- [typescript/packages/core/src/workspace/workspace/execute.test.ts](typescript/packages/core/src/workspace/workspace/execute.test.ts)
- [typescript/packages/core/src/workspace/workspace/execute.ts](typescript/packages/core/src/workspace/workspace/execute.ts)
- [typescript/packages/core/src/workspace/workspace/workspace.ts](typescript/packages/core/src/workspace/workspace/workspace.ts)

</details>



This page details the current technical limitations of the Mirage VFS abstraction, including unsupported POSIX operations, shell syntax constraints, eventual-consistency caveats in the caching layer, and platform-specific restrictions for FUSE and browser environments.

## Shell Syntax & Execution Constraints

The Mirage shell, implemented via a tree-sitter based parser in both Python and TypeScript, supports a subset of POSIX-like syntax optimized for an async streaming architecture. Certain features are intentionally omitted or restricted to maintain the "demand-driven" streaming model.

### Parser & Syntax Limitations

The execution engine in `execute_node.py` explicitly tracks and rejects unsupported shell features to prevent silent failures.

| Feature                  | Limitation                                                                                                           | Workaround                      |
|--------------------------|---------------------------------------------------------------------------------------------------------------------|--------------------------------|
| **Process Substitution (Output)** | `>(cmd)` is not supported and returns exit code 2 [python/tests/shell/test_unsupported_builtins.py:47-56]().  | Use standard pipes: `cmd1 | cmd2`. |
| **Process Substitution (Input)**  | `<(cmd)` is supported for reading [python/tests/shell/test_unsupported_builtins.py:58-62]().                    | N/A                            |
| **Unsupported Builtins**           | `bg`, `disown`, `exec`, `complete`, `compgen`, `ulimit` return a clear error message [python/mirage/workspace/node/execute_node.py:61-68](). | N/A                            |
| **C-Style Loops**                  | `for ((i=0; i<10; i++))` is unsupported.                                                                            | Use `for i in $(seq 0 9)`.     |
| **Signal Handling**                | `trap` is implemented as a shell builtin but lacks real OS signal integration [python/mirage/workspace/executor/builtins.py:59](). | N/A                            |

### Execution & Resource Limits

To prevent infinite loops or excessive resource consumption within the agent sandbox, certain execution constraints are enforced:

- **Iteration Limits:** `while read line` loops are optimized for line-by-line processing by the `handle_read` builtin backed by an `AsyncLineIterator` [python/mirage/workspace/executor/builtins.py:22]().
- **Globbing:** Globs are resolved via `resolve_globs` which translates shell patterns into VFS `ls` calls [python/mirage/workspace/node/execute_node.py:44]().
- **Cancellation:** Long-running commands can be aborted using an `asyncio.Event` signal. When the cancel event is set, `MirageAbortError` is raised and checked at every AST node entrance to interrupt execution gracefully [python/mirage/workspace/abort.py:18-42](), [python/mirage/workspace/node/execute_node.py:99-100]().
- **Timeouts:** Command-level timeout limits can be enforced through `run_with_timeout` utilities ensuring long-running commands terminate predictably [python/mirage/workspace/workspace/execute.py:20-53](), [typescript/packages/core/src/workspace/execute.ts:30-70]().

---

## VFS & Cross-Mount Operations

Mirage abstracts diverse backends into a unified virtual filesystem. However, the lack of a universal "server-side" protocol between providers introduces specific constraints.

### Cross-Resource Operations

- **No Atomic Server-Side Copy:** Copying files between different mounts (for example, across object storage and RAM mounts) is implemented as a staged download followed by upload; no atomic server-side operations exist due to lack of standardization across providers [python/mirage/workspace/executor/cross_mount.py:27-28]().
- **Mount Root Protection:** Destructive operations directly targeting mount roots (e.g., `rm /mountpoint`) are forbidden to prevent accidental unmounting or grave resource damage. The guard mechanism `_check_mount_root_guard_raw` returns appropriate errors such as "Device or resource busy" when this happens [python/mirage/workspace/executor/command.py:42-103]().
- **Fan-out Traversal:** Commands such as `find`, `tree`, and `du` that query paths spanning multiple mounts trigger a fan-out traversal logic that issues parallel queries to each resource, merging results asynchronously. This may lead to non-deterministic result ordering versus a local filesystem [python/mirage/workspace/executor/command.py:110-135]().
  
### Destructive Guard Rails at Mount Roots

Mirage explicitly refuses mount-root-destructive commands with customized error messages:

| Operation | Error Behavior                                       |
|-----------|----------------------------------------------------|
| `rm`      | Returns "Device or resource busy"                   |
| `mv`      | Same as `rm` if moving a mount root                 |
| `mkdir`   | Returns "File exists" unless `-p` is used            |
| `touch`   | Returns "Is a directory"                             |
| `ln`      | Returns "File exists"                                |

---

## Streaming & Consistency Caveats

Mirage's internal execution and streaming model is designed to minimize resource usage with **demand-driven** pipes and eventually consistent caching layers.

### Demand-Driven Streams & Pipe Handling

When a downstream consumer (e.g., `head -n 1`) stops reading from a pipe early, Mirage routes a cancellation to the upstream command (e.g., `cat largefile`), allowing it to cease producing data. This is implemented via the internal `PipeStream` mechanism that listens for consumer backpressure and signals cancellation upstream.

### Cache-Drain Background Tasks

To maintain cache coherence, Mirage uses background "cache-drain" tasks that continue fetching and caching data if a consumer partially reads large files. This enables future reads to hit the cache without latency, albeit subject to the configured `ConsistencyPolicy` (e.g., `LAZY`, `STRICT`). 

### Lack of Follow Mode

Commands like `tail -f` or true filesystem event streaming are not natively supported due to the eventual-consistency model and polling-based file event sources (e.g., S3, Trello, Slack). Instead, Mirage relies on polling intervals and explicit watch mechanisms. This leads to potential staleness in rapidly changing API-backed or networked resources.

---

### Diagram: AST Execution and Abort Flow

This diagram illustrates the execution flow of shell commands with abort checking to handle long-running or cancelled operations:

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["User input: 'ls /data && sleep 10'"]
    end

    subgraph "Code Entity Space"
        ExecNode["execute_node()"]
        CallStack["CallStack (frame push/pop)"]
        AbortErr["MirageAbortError"]
        HandleSleep["handle_sleep()"]
        CancellableSleep["cancellable_sleep()"]
    end

    UserCmd --> ExecNode
    ExecNode -- "Check cancel.is_set()" --> AbortErr
    ExecNode -- "Push Frame to CallStack" --> CallStack
    ExecNode -- "On NT.COMMAND node" --> HandleSleep
    HandleSleep -- "Await cancellable_sleep()" --> CancellableSleep
    CancellableSleep -- "asyncio.wait(sleep, cancel)" --> AbortErr
```

**Sources:** [python/mirage/workspace/node/execute_node.py:71-112](), [python/mirage/workspace/abort.py:24-42]()

---

## Platform & Sandbox Constraints

### FUSE Platform Restrictions

Mirage exposes workspaces as native OS filesystems via FUSE on macOS and Linux. However, platform-specific kernel-level restrictions and backend differences affect behavior:

- **macOS**: Requires macFUSE, with `mfusepy` providing the bindings. Some Darwin-only callbacks like `renamex` and `setattr_x` enable atomic renames and attribute modifications but are limited in availability [python/mirage/fuse/darwin.py:112-114](), [python/mirage/fuse/fs.py:112-148]().  
  FSKit backend on macOS 15.4+ requires options like `backend=fskit` and does not support the `direct_io` mount option to enable correct file size semantics [python/mirage/fuse/mount.py:75-83](), [python/tests/fuse/test_mount.py:110-120]().

- **Linux**: Requires `libfuse3` (usually from `fuse3` package). Mirage uses `@zkochan/fuse-native` bindings to implement the mount [typescript/packages/node/src/fuse/mount.ts:122]().

- **Windows**: Python Mirage supports Windows FUSE experimentally via the `WinFsp` package which creates the mountpoint itself and requires it to be non-existent before mounting [python/mirage/fuse/mount.py:48-56](), [python/tests/fuse/test_mount.py:68-74](). The TypeScript FUSE integration currently does not support Windows mounts [typescript/packages/node/src/fuse/mount.ts:125-126]().

- **POSIX Operation Support**: Commands like `chmod`, `chown`, `utimens` and `access` do not change underlying resource permissions but only verify path existence or simulate success/failure. Mirage shell builtins `handle_readonly`, `handle_export` mutate session environment variables without affecting resource attributes [python/mirage/workspace/executor/builtins.py:51-124](), [python/mirage/fuse/fs.py:154-166](), [typescript/packages/node/src/fuse/fs.test.ts:116-140]().

- **`direct_io` Mount Option**: Essential for API-backed resources with unknown sizes until open (e.g., Trello, Slack, MongoDB). It forces the kernel to read to EOF, avoiding zero-length reads on `stat`. Not used with FSKit backend [python/mirage/fuse/mount.py:63-68](), [typescript/packages/node/src/fuse/mount.ts:108-110]().

- **Atomic Rename Limitations**: The `RENAME_SWAP` flag is not supported on Darwin and returns `errno.ENOTSUP` [python/mirage/fuse/darwin.py:97-100]().

### Browser Sandbox Constraints

The browser SDK runs entirely inside the page context without real OS or kernel integration:

- No FUSE or shim (like Node's `fs-monkey`) is available.
- Network access is restricted to `fetch` or XHR primitives, preventing direct TCP or SSH connections without proxying.
- Larger native dependencies like `tree-sitter` are replaced by WASM variants for compatibility.

### Workspace Session Isolation

Session state is isolated per `Session` object within the `Workspace`. Shell builtin commands that modify state—like `cd` or `export`—only affect session-local variables and do not mutate `BaseResource` mounts or the workspace's global state.

```mermaid
graph LR
    subgraph "Session State"
        CWD["session.cwd"]
        ENV["session.env"]
        RO["session.readonly_vars"]
    end

    subgraph "Shell Builtins"
        CD["handle_cd()"]
        EXP["handle_export()"]
        RDO["handle_readonly()"]
    end

    subgraph "VFS Layer"
        DISP["dispatch('stat', path)"]
        RES["BaseResource"]
    end

    CD -- "Update session.cwd" --> CWD
    CD -- "Check path existence via dispatch" --> DISP
    DISP --> RES
    EXP -- "Update session.env" --> ENV
    RDO -- "Update session.readonly_vars" --> RO
```

This session isolation ensures that commands do not leak side effects between parallel runs or across sessions, allowing concurrency and safety in multi-agent environments [python/mirage/workspace/executor/builtins.py:51-106](), [python/mirage/workspace/workspace/workspace.py:110-138]().

---

## Summary Table of Unsupported POSIX Operations and Platform Caveats

| Operation/Feature         | Status                        | Notes / Workarounds                                                   |
|--------------------------|-------------------------------|----------------------------------------------------------------------|
| `chmod`                  | No effect on resource         | Succeeds for existence checks only                                   |
| `chown`                  | No effect on resource         | Succeeds for existence checks only                                   |
| `utimens`                | No effect                    | Validates path existence                                             |
| `access`                 | Validates path existence only | Returns success/failure but no permissions check                     |
| `rename(RENAME_SWAP)`    | Not supported on Darwin       | Returns `ENOTSUP`                                                    |
| Process substitution `>(cmd)` | Unsupported                  | Use pipes                                                          |
| FUSE sync fs calls (Node) | Deadlocks mount              | Use async fs calls or separate process for mounting                 |
| Browser SDK              | No FUSE, no native `fs`       | Use API calls or `ws.execute()`                                     |
| Session state mutation   | Per session only               | Workspace and mounts unchanged                                     |

---

## Additional Diagrams Bridging Natural Language Concepts to Code Entities

### Diagram: Shell Line Execution Context to Code Entities

```mermaid
graph LR
    UserInput["User shell command"] -->|Parsing| Parser["ShellParser (Shell Parser)"]
    Parser -->|Build AST| AST["TSNodeLike AST nodes"]

    subgraph Execution
        ExecuteLine["executeLine() - Workspace Execution"]
        RunTree["runCommandTree() - AST Walker & Command Runner"]
        Admission["admit_line() - Permission Gate"]
        Dispatcher["Dispatcher - Command Dispatch"]
        SessionManager["SessionManager - Session State"]
        Observer["Observer - Audit Logging"]
    end

    AST --> ExecuteLine
    ExecuteLine --> RunTree
    RunTree --> Admission
    Admission --> Dispatcher
    Admission --> SessionManager
    Dispatcher --> Observer
```

This illustrates how a user command flows through parsing, execution, permission checks, dispatching, session state management, and logging [typescript/packages/core/src/workspace/workspace/execute.ts:75-165](), [typescript/packages/core/src/workspace/node/explain.ts:10-70]().

### Diagram: Mount, Resource, and Cache Relations

```mermaid
graph TD
    Workspace["Workspace"]
    MountRegistry["MountRegistry"]
    ResourceRAM["RAMResource"]
    ResourceS3["S3Resource"]
    FileCache["FileCache (Caching Layer)"]
    IndexCache["IndexCache"]

    Workspace --> MountRegistry
    MountRegistry --> ResourceRAM
    MountRegistry --> ResourceS3
    Workspace --> FileCache
    Workspace --> IndexCache
    FileCache -- caches data --> ResourceRAM
    FileCache -- caches data --> ResourceS3
```

This outlines the mounting system bridging the workspace to specific resource backends with caching layers [typescript/packages/core/src/workspace/workspace/workspace.ts:10-130](), [typescript/packages/core/src/cache/file/mixin.ts:5-50]().

---

**Sources:**  
- [python/mirage/workspace/node/execute_node.py:61-112]()  
- [python/mirage/workspace/abort.py:18-86]()  
- [python/mirage/workspace/executor/builtins.py:10-124]()  
- [python/mirage/workspace/executor/command.py:42-135]()  
- [typescript/packages/core/src/workspace/workspace/execute.ts:75-165]()  
- [typescript/packages/core/src/workspace/workspace/workspace.ts:1-130]()  
- [docs/typescript/limitations.mdx:1-123]()  
- [python/mirage/fuse/mount.py:36-83]()  
- [python/mirage/fuse/darwin.py:90-114]()  
- [python/mirage/fuse/fs.py:110-170]()  
- [typescript/packages/node/src/fuse/mount.ts:108-147]()  
- [python/tests/fuse/test_mount.py:60-120]()

---

# Page: Troubleshooting Guide

# Troubleshooting Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/setup/fuse.mdx](docs/home/setup/fuse.mdx)
- [docs/home/setup/windows.mdx](docs/home/setup/windows.mdx)
- [docs/python/setup/fuse.mdx](docs/python/setup/fuse.mdx)
- [docs/typescript/agents/codex.mdx](docs/typescript/agents/codex.mdx)
- [docs/typescript/agents/grok-build.mdx](docs/typescript/agents/grok-build.mdx)
- [docs/typescript/setup/fuse.mdx](docs/typescript/setup/fuse.mdx)
- [examples/python/claude/claude-sdk.py](examples/python/claude/claude-sdk.py)
- [examples/python/discord/discord_fuse.py](examples/python/discord/discord_fuse.py)
- [examples/python/linear/linear_fuse.py](examples/python/linear/linear_fuse.py)
- [examples/python/ram/ram_fuse_readonly.py](examples/python/ram/ram_fuse_readonly.py)
- [examples/python/secrets/secrets_app.py](examples/python/secrets/secrets_app.py)
- [examples/python/secrets/workspace.yaml](examples/python/secrets/workspace.yaml)
- [examples/python/slack/slack_fuse.py](examples/python/slack/slack_fuse.py)
- [examples/typescript/fuse/ram_fuse_readonly.ts](examples/typescript/fuse/ram_fuse_readonly.ts)
- [examples/typescript/secrets/secrets_app.ts](examples/typescript/secrets/secrets_app.ts)
- [integ/fuse/fuse.py](integ/fuse/fuse.py)
- [integ/fuse/fuse.ts](integ/fuse/fuse.ts)
- [integ/fuse/truth_fuse.json](integ/fuse/truth_fuse.json)
- [python/mirage/config.py](python/mirage/config.py)
- [python/mirage/fuse/README.md](python/mirage/fuse/README.md)
- [python/mirage/fuse/core.py](python/mirage/fuse/core.py)
- [python/mirage/fuse/darwin.py](python/mirage/fuse/darwin.py)
- [python/mirage/fuse/fs.py](python/mirage/fuse/fs.py)
- [python/mirage/fuse/mount.py](python/mirage/fuse/mount.py)
- [python/mirage/secrets/__init__.py](python/mirage/secrets/__init__.py)
- [python/mirage/secrets/config.py](python/mirage/secrets/config.py)
- [python/mirage/server/schemas/versions.py](python/mirage/server/schemas/versions.py)
- [python/tests/config/test_loader.py](python/tests/config/test_loader.py)
- [python/tests/fuse/test_core.py](python/tests/fuse/test_core.py)
- [python/tests/fuse/test_darwin.py](python/tests/fuse/test_darwin.py)
- [python/tests/fuse/test_fs.py](python/tests/fuse/test_fs.py)
- [python/tests/fuse/test_mount.py](python/tests/fuse/test_mount.py)
- [python/tests/secrets/test_config.py](python/tests/secrets/test_config.py)
- [python/tests/workspace/workspace/test_mount_secrets.py](python/tests/workspace/workspace/test_mount_secrets.py)
- [typescript/packages/core/src/secrets/config.test.ts](typescript/packages/core/src/secrets/config.test.ts)
- [typescript/packages/core/src/secrets/config.ts](typescript/packages/core/src/secrets/config.ts)
- [typescript/packages/core/src/secrets/registry.test.ts](typescript/packages/core/src/secrets/registry.test.ts)
- [typescript/packages/core/src/secrets/registry.ts](typescript/packages/core/src/secrets/registry.ts)
- [typescript/packages/core/src/version.ts](typescript/packages/core/src/version.ts)
- [typescript/packages/core/src/workspace/workspace/types.ts](typescript/packages/core/src/workspace/workspace/types.ts)
- [typescript/packages/node/src/config.test.ts](typescript/packages/node/src/config.test.ts)
- [typescript/packages/node/src/config.ts](typescript/packages/node/src/config.ts)
- [typescript/packages/node/src/fuse/core.test.ts](typescript/packages/node/src/fuse/core.test.ts)
- [typescript/packages/node/src/fuse/core.ts](typescript/packages/node/src/fuse/core.ts)
- [typescript/packages/node/src/fuse/fs.test.ts](typescript/packages/node/src/fuse/fs.test.ts)
- [typescript/packages/node/src/fuse/fs.ts](typescript/packages/node/src/fuse/fs.ts)
- [typescript/packages/node/src/secrets/aws.test.ts](typescript/packages/node/src/secrets/aws.test.ts)
- [typescript/packages/node/src/secrets/config.test.ts](typescript/packages/node/src/secrets/config.test.ts)
- [typescript/packages/node/src/secrets/config.ts](typescript/packages/node/src/secrets/config.ts)
- [typescript/packages/node/src/secrets/constants.test.ts](typescript/packages/node/src/secrets/constants.test.ts)
- [typescript/packages/node/src/secrets/constants.ts](typescript/packages/node/src/secrets/constants.ts)
- [typescript/packages/node/src/secrets/dotenv.test.ts](typescript/packages/node/src/secrets/dotenv.test.ts)
- [typescript/packages/node/src/secrets/env.test.ts](typescript/packages/node/src/secrets/env.test.ts)
- [typescript/packages/node/src/secrets/onepassword.test.ts](typescript/packages/node/src/secrets/onepassword.test.ts)

</details>



This guide provides detailed, step-by-step instructions for resolving common issues encountered when working with Mirage. It covers macOS FUSE setup issues, Python asyncio event loop conflicts, credential/token expiry problems, Redis connectivity failures, and import errors relating to optional dependency extras in both the Python and TypeScript codebases.

---

## 1. macOS FUSE Security Setup

Mirage leverages FUSE to expose a Mirage `Workspace` as a native OS filesystem. On macOS, mounting through FUSE requires proper system configuration due to Apple's kernel extension (kext) security policies.

### Common Symptoms

- Mount commands hang or fail silently.
- Accessing the mountpoint returns `ENOENT` errors.
- System alerts about blocked kernel extensions ("System Extension Blocked").

### Root Cause

macFUSE requires manual approval of kernel extensions on macOS, especially on Apple Silicon Macs with tighter security policies. Without proper approval, the kernel extension responsible for the FUSE mount does not load, preventing Mirage from mounting the workspace.

### Step-by-Step Fix

1. **Install macFUSE**

   Use Homebrew to install the latest macFUSE release:

   ```bash
   brew install --cask macfuse
   ```

2. **Approve Kernel Extension**

   After installation, open **System Settings > Privacy & Security** and approve software from the macFUSE developer.

3. **Enable Reduced Security on Apple Silicon Macs**

   If you use an M1/M2/M3 Mac, reboot into recovery mode and open Startup Security Utility. Set security to **Reduced Security** and enable **Allow user management of kernel extensions**.

4. **Install Mirage with the FUSE Extra**

   For the Python version, ensure Mirage is installed with the `[fuse]` extra to include FUSE bindings:

   ```bash
   pip install "mirage-ai[fuse]"
   ```

5. **Verify FUSE Driver Availability**

   Mirage's Python FUSE mount uses `mfusepy` for bindings. The import attempt happens in `load_fuse()` which throws a clear error if the macFUSE driver or `mfusepy` is missing or incompatible. This can be seen in the error-handling logic in `python/mirage/fuse/mount.py:31-45`.

6. **Mount Using `mount_background()` or `mount()`**

   These methods invoke the FUSE kernel interface and poll the mountpoint directory to detect when it becomes active, via `_await_ready()`. If mounting never becomes ready, the problem likely remains with kernel extension approval or incorrect mountpoint directory selection (`/Volumes` root is required for FSKit backend on macOS) detailed in `python/mirage/fuse/mount.py:70-118`.

### Notes

- **FSKit backend** is the macOS 15.4+ userspace alternative to kext-based mounts, where mounts must be under `/Volumes`.  
- On Windows, mounting semantics differ (existing mountpoint directory is disallowed) ([python/mirage/fuse/mount.py:48-56]).

---

### Diagram: macOS FUSE Mount Pipeline

```mermaid
flowchart LR
  UserTool["User Command (ls/cat/etc)"] --> Kernel["Kernel VFS"]
  Kernel -->|FUSE Syscalls| FuseKext["macFUSE Kernel Extension (kext)"]
  Kernel -->|FSKit Backend| FSKit["fskitd + FSKit User Daemon"]
  FuseKext --> Libfuse["libfuse Interface"]
  FSKit --> Libfuse
  Libfuse --> MirageFS["MirageFS (Python/TS)"]
  MirageFS --> WorkspaceOps["Workspace Ops Layer (Ops)"]
  WorkspaceOps --> Resources["Mounted Resources"]

  note right of FSKit
    FSKit backend is macOS 15.4+ userspace alternative, no kext needed
  end

  note left of FuseKext
    Traditional kernel extension requires driver approval
  end
```

Sources:  
[python/mirage/fuse/mount.py:31-151](),  
[python/mirage/fuse/darwin.py:172-190](),  
[docs/typescript/setup/fuse.mdx:120-170]().

---

## 2. Asyncio.run() Inside Existing Event Loop

### Symptom

When running Mirage commands in an environment where an asyncio event loop is already active (notably Jupyter notebooks or certain async web frameworks), you encounter the error:

```
RuntimeError: asyncio.run() cannot be called from a running event loop
```

### Root Cause

Mirage's workspace execution API is asynchronous. Some synchronous wrapper methods internally call `asyncio.run()` to execute async I/O. If the Python event loop is already running, this results in the above runtime error.

### Example Context

This happens commonly inside IPython interactive shells or when Mirage is embedded in async applications.

### Fixes

- **Preferred:** Use Mirage's async methods with `await` directly, e.g.:

  ```python
  result = await workspace.execute("bash command")
  ```

- **Synchronous contexts:** patch the event loop using `nest_asyncio`:

  ```python
  import nest_asyncio
  nest_asyncio.apply()
  ```

- Alternatively, run Mirage in a **dedicated thread** with its own event loop to isolate it from host loop conflicts.

### Internals

Mirage's `Ops` dispatch handles async workspace execution to avoid blocking. See `python/mirage/ops/ops.py:172-350` for the async operation implementations.

---

## 3. Credential and Token Expiry Issues

### Symptom

Accessing some backend resources or using agent integrations fails with authorization errors indicating expired credentials or tokens.

### Common Causes

- Cached OAuth2 or JWT tokens expire during runtime and are not refreshed.
- Refresh token flows are misconfigured or failing.
- Mirage daemon authentication tokens configured with `MIRAGE_AUTH_TOKEN` are expired or mismatched.
- JWT token claims missing or invalid (e.g., missing `exp` or incorrect `alg`).

### Troubleshooting Steps

1. **Check Expiry and Refresh Tokens**

   Validate expiry times on tokens stored in cache or config. Refresh as per resource adapter implementations.

2. **Ensure Refresh Flow Enabled**

   Confirm each resource adapter supports and performs token refresh correctly. For example, OAuth2 adapters should auto-refresh expired tokens.

3. **Daemon Token Validation**

   If using the Mirage daemon, ensure that environment variable `MIRAGE_AUTH_TOKEN` matches the token used at startup. Inspect daemon logs for authentication failures.

4. **Validate JWT Tokens**

   Confirm JWT tokens include an expiration claim (`exp`) and that token signing algorithms match with `MIRAGE_JWT_ALG` configuration.

5. **Restart After Renewing**

   After token renewal or configuration updates, restart the Mirage daemon and clients to use valid tokens.

---

## 4. Redis Connection Issues

Redis is often used as a cache backend (e.g., `RedisFileCacheStore`), and connection issues are a common source of errors.

### Symptoms

- Errors or timeouts when performing cache operations.
- Cache misses causing degraded performance.
- Mirage raises exceptions on Redis connection failures.

### Fix Checklist

- Verify the Redis server is running and reachable on the configured host and port.
- Confirm the URL passed matches the Redis instance (default: `"redis://localhost:6379/0"`).
- Check network firewalls or security groups for blocked Redis ports.
- Ensure Redis authentication credentials (password, user) if set, are correct in Mirage config.
- Confirm compatible Redis version per Mirage's Redis client dependency documentation.
- Properly await connection closure during shutdown (`await close()` in Redis clients) to avoid resource leaks.

---

## 5. Import Errors for Optional Extras

Mirage uses optional dependency extras to constrain dependencies per feature, both in Python and TypeScript.

| Feature                    | Python Extra           | TypeScript Package                                                  |
|----------------------------|-----------------------|--------------------------------------------------------------------|
| S3 / AWS                   | `mirage-ai[s3]`       | `@struktoai/mirage-node` (includes S3 support)                     |
| Redis Cache                | `mirage-ai[redis]`    | Peer dep: `redis` npm package                                      |
| FUSE Mount                 | `mirage-ai[fuse]`     | `@struktoai/mirage-node` + peer dep `@zkochan/fuse-native`          |
| OpenAI Agents Integration  | `mirage-ai[openai]`   | `@struktoai/mirage-agents`                                          |

### Common ImportError Example

```
ImportError: No module named 'mfusepy'
```

- **Solution:** Install the Python `[fuse]` extra to bring in `mfusepy` bindings.
- For TypeScript, ensure `@zkochan/fuse-native` is installed, and if using pnpm, allow install scripts according to setup instructions [docs/typescript/setup/fuse.mdx:25-57]().

### Dependency Conflicts: `camel` vs `openai`

- Python environments mixing the `camel-ai` and the official `openai` SDK can experience conflicts.
- To avoid, exclude `camel-ai` if using `openai`, especially in CI or when syncing dependency extras [github workflows/test_cli.yml:41-41]().

---

## Diagrams Bridging Natural Language to Core Code Entities

### Diagram 1: macOS FUSE Setup - Code Entity Overview (Python Side)

```mermaid
graph LR
  UserCmd["User Command (mirage mount CLI)"] --> MountCmd["python/mirage/fuse/mount.py:mount_background()"]
  MountCmd --> LoadFuse["python/mirage/fuse/mount.py:load_fuse()"]
  LoadFuse --> MFS["python/mirage/fuse/fs.py:class MirageFS"]
  MFS --> MountCore["python/mirage/fuse/core.py:class MountCore"]
  MountCore --> Ops["python/mirage/ops/ops.py:Ops"]
  Ops --> Workspace["python/mirage/workspace.py:Workspace"]

  note right of LoadFuse
    Loads mfusepy driver, raises RuntimeError if missing
  end

  note left of MountCore
    Contains POSIX filesystem logic,
    independent of kernel bindings
  end
```

Sources:  
[python/mirage/fuse/mount.py:20-130](),  
[python/mirage/fuse/fs.py:30-175](),  
[python/mirage/fuse/core.py:30-180](),  
[python/mirage/ops/ops.py:170-350](),  
[python/mirage/workspace.py:10-100]().

---

### Diagram 2: Mirage CLI to Daemon Request Authentication Flow (Python)

```mermaid
graph LR
  CLI["mirage CLI (python/ts)"] --> Client["python/mirage/cli/client.py:DaemonClient"]
  Client --> HttpReq["HTTP Request with Bearer Token"]
  HttpReq --> HostVal["python/mirage/server/host_validation.py:HostHeaderMiddleware"]
  HostVal -->|Valid| AuthMid["python/mirage/server/auth/middleware.py:AuthMiddleware"]
  HostVal -->|Invalid| R400["400 Bad Request"]
  AuthMid -->|Authorized| Registry["WorkspaceRegistry (Daemon)"]
  AuthMid -->|Unauthorized| R401["401 Unauthorized"]
```

This shows how CLI requests include tokens that are verified by middleware before allowing workspace management.

Sources:  
[python/mirage/cli/client.py:25-58](),  
[python/mirage/server/host_validation.py:70-135](),  
[python/mirage/server/auth/middleware.py:1-50]().

---

## Summary Table of Common Issues and Fixes

| Problem                         | Symptom / Error Message                      | Common Fix Action                                        |
|--------------------------------|---------------------------------------------|---------------------------------------------------------|
| macOS FUSE mount blocked        | Mount hangs, ENOENT on access                | Approve kext, reboot to reduced security, install `mirage-ai[fuse]` |
| Asyncio event loop conflict     | `RuntimeError: asyncio.run()` in notebook    | Use async `await`; patch loop with `nest_asyncio` or isolate in thread |
| Token expiry or refresh failure | Authorization errors, 401 Unauthorized        | Refresh tokens, confirm env variables, restart daemon   |
| Redis connection failure        | Connection refused, timeout, or errors       | Verify Redis is running, correct URL, credentials, and network config |
| Optional extras import errors   | `ImportError` for modules like `mfusepy`     | Install respective extras; manage dependencies to avoid conflicts |

---

# End of Troubleshooting Guide

Sources:  
[python/mirage/fuse/mount.py:31-151](),  
[python/mirage/fuse/darwin.py:172-190](),  
[docs/typescript/setup/fuse.mdx:1-180](),  
[python/mirage/ops/ops.py:172-350](),  
[python/mirage/cache/file/redis.py:28-165](),  
[python/mirage/server/host_validation.py:70-135](),  
[python/mirage/server/auth/middleware.py:1-50](),  
[python/mirage/cli/client.py:25-58](),  
[github workflows/test_cli.yml:41-41]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs.json](docs/docs.json)
- [docs/home/permissions.mdx](docs/home/permissions.mdx)
- [docs/home/resource-matrix.mdx](docs/home/resource-matrix.mdx)
- [docs/python/resource/databricks_volume.mdx](docs/python/resource/databricks_volume.mdx)
- [docs/python/resource/dropbox.mdx](docs/python/resource/dropbox.mdx)
- [docs/python/resource/gridfs.mdx](docs/python/resource/gridfs.mdx)
- [docs/python/resource/index.mdx](docs/python/resource/index.mdx)
- [docs/python/runtime/python.mdx](docs/python/runtime/python.mdx)
- [docs/python/runtime/sandbox.mdx](docs/python/runtime/sandbox.mdx)
- [docs/typescript/box.mdx](docs/typescript/box.mdx)
- [docs/typescript/dropbox.mdx](docs/typescript/dropbox.mdx)
- [docs/typescript/runtime/sandbox.mdx](docs/typescript/runtime/sandbox.mdx)
- [docs/typescript/setup/databricks_volume.mdx](docs/typescript/setup/databricks_volume.mdx)
- [integ/bash/printf/basic.json](integ/bash/printf/basic.json)
- [integ/fixtures/google-apps/v1.json](integ/fixtures/google-apps/v1.json)
- [integ/resources/ssh/hidden.json](integ/resources/ssh/hidden.json)
- [integ/runners/parity.py](integ/runners/parity.py)
- [integ/runners/python/harness.py](integ/runners/python/harness.py)
- [integ/runners/python/main.py](integ/runners/python/main.py)
- [integ/runners/typescript/harness.ts](integ/runners/typescript/harness.ts)
- [integ/runners/typescript/main.ts](integ/runners/typescript/main.ts)
- [integ/runtime/lines.json](integ/runtime/lines.json)
- [integ/session/commands/hidden.json](integ/session/commands/hidden.json)
- [integ/session/commands/profile.json](integ/session/commands/profile.json)
- [integ/session/commands/rules.json](integ/session/commands/rules.json)
- [integ/session/commands/subtree.json](integ/session/commands/subtree.json)
- [integ/session/commands/visibility.json](integ/session/commands/visibility.json)
- [integ/targets.json](integ/targets.json)
- [python/mirage/commands/builtin/generic_bind/builders/rmdir.py](python/mirage/commands/builtin/generic_bind/builders/rmdir.py)
- [python/mirage/policy/decisions.py](python/mirage/policy/decisions.py)
- [python/mirage/policy/types.py](python/mirage/policy/types.py)
- [python/mirage/resource/registry.py](python/mirage/resource/registry.py)
- [python/mirage/workspace/executor/builtins/__init__.py](python/mirage/workspace/executor/builtins/__init__.py)
- [python/mirage/workspace/executor/command/external.py](python/mirage/workspace/executor/command/external.py)
- [python/mirage/workspace/executor/statement.py](python/mirage/workspace/executor/statement.py)
- [python/mirage/workspace/expand/argv.py](python/mirage/workspace/expand/argv.py)
- [python/mirage/workspace/lookup/constants.py](python/mirage/workspace/lookup/constants.py)
- [python/mirage/workspace/lookup/lookup.py](python/mirage/workspace/lookup/lookup.py)
- [python/mirage/workspace/node/admission.py](python/mirage/workspace/node/admission.py)
- [python/mirage/workspace/node/command_dispatch.py](python/mirage/workspace/node/command_dispatch.py)
- [python/mirage/workspace/node/explain.py](python/mirage/workspace/node/explain.py)
- [python/mirage/workspace/workspace/execute.py](python/mirage/workspace/workspace/execute.py)
- [python/mirage/workspace/workspace/workspace.py](python/mirage/workspace/workspace/workspace.py)
- [python/tests/core/redis/conftest.py](python/tests/core/redis/conftest.py)
- [python/tests/policy/test_decisions.py](python/tests/policy/test_decisions.py)
- [python/tests/resource/test_registry.py](python/tests/resource/test_registry.py)
- [python/tests/workspace/executor/command/test_external.py](python/tests/workspace/executor/command/test_external.py)
- [python/tests/workspace/executor/test_statement.py](python/tests/workspace/executor/test_statement.py)
- [python/tests/workspace/node/test_explain.py](python/tests/workspace/node/test_explain.py)
- [python/tests/workspace/test_execute_options.py](python/tests/workspace/test_execute_options.py)
- [typescript/packages/browser/src/resource/registry.ts](typescript/packages/browser/src/resource/registry.ts)
- [typescript/packages/core/src/commands/builtin/generic_bind/builders/rmdir.ts](typescript/packages/core/src/commands/builtin/generic_bind/builders/rmdir.ts)
- [typescript/packages/core/src/policy/decisions.test.ts](typescript/packages/core/src/policy/decisions.test.ts)
- [typescript/packages/core/src/policy/decisions.ts](typescript/packages/core/src/policy/decisions.ts)
- [typescript/packages/core/src/policy/types.ts](typescript/packages/core/src/policy/types.ts)
- [typescript/packages/core/src/workspace/abort.test.ts](typescript/packages/core/src/workspace/abort.test.ts)
- [typescript/packages/core/src/workspace/abort.ts](typescript/packages/core/src/workspace/abort.ts)
- [typescript/packages/core/src/workspace/abort_fallback.test.ts](typescript/packages/core/src/workspace/abort_fallback.test.ts)
- [typescript/packages/core/src/workspace/close_drains_runtimes.test.ts](typescript/packages/core/src/workspace/close_drains_runtimes.test.ts)
- [typescript/packages/core/src/workspace/execute_options.test.ts](typescript/packages/core/src/workspace/execute_options.test.ts)
- [typescript/packages/core/src/workspace/executor/builtins/index.ts](typescript/packages/core/src/workspace/executor/builtins/index.ts)
- [typescript/packages/core/src/workspace/executor/command/external.test.ts](typescript/packages/core/src/workspace/executor/command/external.test.ts)
- [typescript/packages/core/src/workspace/executor/command/external.ts](typescript/packages/core/src/workspace/executor/command/external.ts)
- [typescript/packages/core/src/workspace/executor/statement.test.ts](typescript/packages/core/src/workspace/executor/statement.test.ts)
- [typescript/packages/core/src/workspace/executor/statement.ts](typescript/packages/core/src/workspace/executor/statement.ts)
- [typescript/packages/core/src/workspace/expand/argv.ts](typescript/packages/core/src/workspace/expand/argv.ts)
- [typescript/packages/core/src/workspace/lookup/constants.ts](typescript/packages/core/src/workspace/lookup/constants.ts)
- [typescript/packages/core/src/workspace/lookup/lookup.ts](typescript/packages/core/src/workspace/lookup/lookup.ts)
- [typescript/packages/core/src/workspace/node/admission.ts](typescript/packages/core/src/workspace/node/admission.ts)
- [typescript/packages/core/src/workspace/node/command_dispatch.ts](typescript/packages/core/src/workspace/node/command_dispatch.ts)
- [typescript/packages/core/src/workspace/node/explain.test.ts](typescript/packages/core/src/workspace/node/explain.test.ts)
- [typescript/packages/core/src/workspace/node/explain.ts](typescript/packages/core/src/workspace/node/explain.ts)
- [typescript/packages/core/src/workspace/workspace/execute.ts](typescript/packages/core/src/workspace/workspace/execute.ts)
- [typescript/packages/core/src/workspace/workspace/workspace.ts](typescript/packages/core/src/workspace/workspace/workspace.ts)
- [typescript/packages/node/src/resource/registry.test.ts](typescript/packages/node/src/resource/registry.test.ts)
- [typescript/packages/node/src/resource/registry.ts](typescript/packages/node/src/resource/registry.ts)
- [typescript/packages/node/src/runtime/sandbox/e2b/runtime.test.ts](typescript/packages/node/src/runtime/sandbox/e2b/runtime.test.ts)

</details>



This glossary defines the core metaphors, architectural components, and technical terms used throughout the Mirage codebase. Mirage is designed around a biological metaphor (Eyes, Hands, Arm, Brain) to describe how an AI agent interacts with a unified virtual filesystem (VFS) spanning multiple disparate backends.

---

## The Mirage Metaphor

Mirage uses a consistent set of metaphors to describe the relationship between the AI agent and the system.

| Term       | Definition                                                                                  | Code Entity / Pointer                                          |
|------------|---------------------------------------------------------------------------------------------|---------------------------------------------------------------|
| **Brain**  | The AI Agent or LLM orchestrating the work.                                                | User of the SDK                                                |
| **Arm**    | Mirage's reach into external systems; the connection between the Brain and the world.      | `Workspace` [python/mirage/workspace/workspace/workspace.py:103-138]() [typescript/packages/core/src/workspace/workspace/workspace.ts:115-133]() |
| **Eyes**   | How the agent sees external systems (discovery and metadata).                             | `readdir`, `stat` ops, `Mount` [typescript/packages/core/src/workspace/mount/mount.ts:103-118]()   |
| **Hands**  | How the agent acts upon data (reading, writing, transforming).                            | Command handlers, `handleCommand` [typescript/packages/core/src/workspace/executor/command.ts:90-103]() |
| **Fingers**| The primitive, atomic filesystem operations (Ops).                                       | `BaseResource` methods [python/mirage/resource/base.py:1-40]()               |
| **Gestures** | Named shell commands built by coordinating "Fingers".                                  | `handleCommand` [typescript/packages/core/src/workspace/executor/command.ts:90-103]() |
| **Recall** | The caching layer that prevents redundant network or compute work.                        | `RAMFileCacheStore`, `RedisFileCacheStore` [python/mirage/workspace/workspace/workspace.py:180-210]() |

**Sources:**  
[python/mirage/workspace/workspace/workspace.py:103-138](), [typescript/packages/core/src/workspace/workspace/workspace.ts:115-133](), [typescript/packages/core/src/workspace/mount/mount.ts:103-118](), [typescript/packages/core/src/workspace/executor/command.ts:90-103](), [python/mirage/resource/base.py:1-40]()  

---

## Core Technical Terms

### Workspace
The central kernel and interface: a unified virtual filesystem that manages mounts (bindings of resources to paths), sessions, caching, and command execution. It exposes a shell-like interface to run commands in a context with environment variables, current working directory, and persistent session state.

- The `Workspace` owns a **Mount Registry**, which maps virtual path prefixes (e.g. `/s3/`, `/ram/`) to `MountEntry` objects.
- It manages active sessions (`SessionManager`), job tables for background jobs, policy enforcement, runtime adapters, and recall cache layers.
- It receives commands as bash lines and executes them with proper layering of expansions, routing, admission controls, and dispatch to resource-specific commands or runtimes.
- Sessions provide mutable context for executing commands: cwd, environment, functions, and last exit code.
- The runtime binding and dispatcher layer translate and route commands to suitable backends for execution.

**Key Classes/Files:**  
`Workspace` class [python/mirage/workspace/workspace/workspace.py:103-138]()  
`Workspace` class [typescript/packages/core/src/workspace/workspace/workspace.ts:115-133]()  
`executeLine`, `recurse` functions [python/mirage/workspace/workspace/execute.py:74-149](), [typescript/packages/core/src/workspace/workspace/execute.ts:75-170]()  

---

### Mount
A mount binds a specific resource (backend) to a **virtual prefix path** within a workspace's unified filesystem namespace.

- The mount defines access mode (read, write, exec) through `MountMode`.
- The mounted resource implements a uniform interface to provide filesystem abstractions like `readdir`, `stat`, `read`, `write`.
- The `MountRegistry` resolves paths by longest prefix matching, enabling resource dispatch per path.
- Mounts may contain per-resource ops or command overrides to customize behavior.

**Key Classes/Files:**  
`MountEntry` class [typescript/packages/core/src/workspace/mount/mount.ts:74-74]()  
`MountRegistry` [typescript/packages/core/src/workspace/mount/registry.ts:10-45]()  
`parseMountMode` [typescript/packages/core/src/types.ts:40-40]()  

---

### PathSpec
`PathSpec` is the fundamental object representing file or directory paths throughout the system. It replaces raw strings to avoid ambiguity and enable rich path metadata.

- Stores the original path string, resolved path details, and other routing-related metadata.
- Ensures consistent path resolution and prefix matching in mounted resources.
- Used extensively for access, dispatch, and caching decisions.

**Key Class/File:**  
`PathSpec` type [typescript/packages/core/src/types.ts:50-50]()  

---

### Argv
The expanded and parsed command argument vector.

- Generated by `expandArgv` by expanding glob patterns, variable substitutions, and subcommands.
- Maintains word and token metadata to track command occurrences for admission and policy decisions.
- Immutable sequences passed into command handlers.

**Key Class/File:**  
`Argv` and `expandArgv` [typescript/packages/core/src/workspace/expand/argv.ts:10-50]()  

---

### Consumer
The consumer abstraction attempts to resolve command names or file paths in the workspace namespace respecting mount boundaries and policies.

- Used during command lookup to find resources or runtimes bound to the path or command.
- Helps enforce mount policies, fallback logic, and determines the correct handler.

**Key Classes/Files:**  
`Consumer`, `lookup` [typescript/packages/core/src/workspace/lookup/index.ts:35]()  

---

### HandOff
A "handle" or token representing the admission rights, grants, and scopes held by a command or line run.

- Used in the policy decision system to track permission boundaries.
- Passed around while executing nested command segments or background jobs.
- Enables revocation or escalation of rights during a session.

**Key Files:**  
`HandOff` [python/mirage/policy/types.py:20-28](), `handed` usage in `execute_command()` [python/mirage/workspace/node/command_dispatch.py:60-80]()  

---

### Claimant
A scope or entity requesting permissions for a specific path or command action in the policy system.

- Used by the permission engine to track and check claims on resources.
- Claimants are bound to session context and execution nodes.

**Key Files:**  
`Claimant` [python/mirage/policy/types.py:20-28]()  

---

### Spill Store
A temporary overflow store for stdout/stderr or intermediate data from commands exceeding in-memory limits.

- Enables large output to be backed by file or Redis stores transparently.
- Supports caching and recall layers interaction.

**Implementation:**  
Details not explicitly shown here; referenced as part of caching and `IOResult` layers.  

---

### Gate
Gates are admission control checkpoints used during execution.

- The gate governs if a command or access may proceed, asking the policy engine if necessary.
- It uses hand-offs and claimants to scope permissions.
- Decisions at gates propagate upwards to manage nested executions and revoke rights if denied.

**Key Files:**  
Gating and admission logic in policy and workspace node execution [python/mirage/workspace/node/admission.py]()  
`denyResult` handling in execute environments [typescript/packages/core/src/workspace/workspace/execute.ts:130-165]()  

---

### Battery
The integration test battery: a comprehensive collection of cross-language tests covering bash scripts, resource mounts, session runtime behavior, and permission policies.

- Ensures Python and TypeScript parity.
- Runs real commands and checks consistency with expected snapshots.

**File/Folder:**  
`integ/` directory, especially runners and targets.json.  

---

### Facet
A facet is a partial view or attribute set of a resource or mount used for policy decisions, routing, or caching.

- Used internally to represent fine-grained traits without exposing full resource state.

**Implementation:**  
Not directly visible here but referenced as part of policy and resource abstractions.  

---

### Drift
The concept of drift represents data changes or divergence detected after snapshotting a workspace state.

- `DriftQueue` tracks changes and enforces consistency based on `DriftPolicy` (STRICT, LAZY, or OFF).
- Changes may trigger admission requests or errors if data has mutated unexpectedly.

**Key Classes:**  
`DriftQueue` [typescript/packages/core/src/workspace/snapshot/drift.ts:10-50]()  
`ContentDriftError` [python/mirage/workspace/workspace/execute.py:40-50]()  

---

### Door
A "door" is the entry point in the execution flow, typically representing the evaluation of a command or line.

- Doors hold hand-offs and gate scopes used for admissions.
- Nested commands or substitutions are executed under specific doors.

---

## Architectural Diagrams

### Intent to Code Entity Mapping

This diagram connects the natural language intent (e.g. shell command) through metaphors into core code entities of Mirage.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["'cat /s3/logs/*.log | grep error'"]
    end

    subgraph "Metaphor Layer"
        Brain["Brain (Agent)"]
        Arm["Arm (Workspace)"]
        Eyes["Eyes (Mount/Accessor)"]
        Hands["Hands (executeCommand / Commands)"]
    end

    subgraph "Code Entities"
        WS["Workspace Class"]
        MNT["MountRegistry & MountEntry"]
        PS["PathSpec"]
        CMD["handleCommand()"]
        REG["OpsRegistry"]
        RES["Resource (S3Resource, RAMResource, etc)"]
        SES["Session & SessionManager"]
        POL["Policy & Gate"]
    end

    NL --> CMD
    CMD --> POL
    CMD --> WS
    WS --> MNT
    MNT --> PS
    PS --> RES
    WS --> SES
    CMD --> REG
    REG --> RES
    POL --> SES
```

---

### Command Dispatch Pipeline

This diagram maps the lifecycle of a command execution from parse through expansion, routing, admission, and dispatch to resource or runtime.

```mermaid
graph TD
    subgraph "Shell Layer"
        INPUT["Command string input"]
        PARSE["Shell Parser (tree-sitter-bash)"]
        EXPAND["expandArgv + glob expansion"]
    end

    subgraph "Workspace Layer"
        MNT_RESOLVE["MountRegistry for path resolution"]
        LOCK["Async Locks & Session Context"]
        POLICY["Admission Gate & Policy"]
        EXEC_NODE["executeNode()"]
        CMD_HANDLE["handleCommand()"]
    end

    subgraph "Resource / Runtime Layer"
        ACCESSOR["Accessor (Resource Adapter)"]
        RUNTIME["Runtime (Monty, Pyodide, External)"]
        RESOURCE["Resource (S3, RAM, Redis, etc)"]
    end

    INPUT --> PARSE
    PARSE --> EXPAND
    EXPAND --> MNT_RESOLVE
    MNT_RESOLVE --> LOCK
    LOCK --> POLICY
    POLICY --> EXEC_NODE
    EXEC_NODE --> CMD_HANDLE
    CMD_HANDLE --> ACCESSOR
    CMD_HANDLE --> RUNTIME
    ACCESSOR --> RESOURCE
    RUNTIME --> RESOURCE
```

---

## System State & Snapshotting

| Term             | Definition                                                                                                         | Implementation Reference                                |
|------------------|--------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------|
| **Snapshot**     | A portable `.tar` archive that captures the entire `Workspace` state including mounts, sessions, and caches.        | `snapshot` method [python/mirage/workspace/workspace.py:200-235]() |
| **Manifest**     | Metadata JSON inside the snapshot describing mount configurations and workspace state details.                      | `to_state_dict` and `apply_state_dict` [python/mirage/workspace/workspace.py:240-270]() |
| **Drift Policy** | Defines how the system checks for changes in resource data after snapshot load (e.g., STRICT or LAZY).              | `ConsistencyPolicy` enum [typescript/packages/core/src/types.ts:40-60]()         |
| **Content Drift**| Data alteration detection when resource content no longer matches snapshot hashes.                                  | `ContentDriftError` [python/mirage/workspace/workspace.py:180-200]()            |

---

## Additional Concepts

| Term           | Explanation                                                                                                         | Key Files / Classes                          |
|----------------|---------------------------------------------------------------------------------------------------------------------|---------------------------------------------|
| **Argv**       | An expanded argument vector for commands, preserving quoting and order after shell expansions and globbing.        | `expandArgv` [typescript/packages/core/src/workspace/expand/argv.ts:10-50]() |
| **Deferral**   | Deferring execution or policy decisions across nested command evaluations; e.g. nested refusals propagating upward. | `NestedRefusal` class [python/mirage/workspace/workspace/execute.py:74-90]()  |
| **LineFrame**  | Represents a single command line execution context with its environment, session, and state snapshot.                | `LineFrame` [typescript/packages/core/src/workspace/workspace/execute.ts:150-170]() |
| **Consumer**   | Resolves commands or paths with compliance to mount and policy constraints.                                         | `Consumer` [typescript/packages/core/src/workspace/lookup/index.ts:35]()   |
| **Gate**       | Permission controller deciding whether a command or access is authorized, interacting with policy system.          | `admit_line` function and policy engine [python/mirage/workspace/node/admission.py]() |
| **Spill Store**| Temporary storage for command output or intermediate data that exceeds memory or cache limits.                      | Not explicitly detailed here, part of cache systems. |

---

## Notes on Sessions and Execution Model

- Commands run inside a session context that tracks environment variables, working directory, shell function definitions, and command history.
- `execute()` calls on Workspace instantiate isolated subsessions when overrides for `cwd` or `env` are passed, to avoid mutating the persistent session state.
- Nested command evaluation (`recurse`) never records history but inherits routing decisions and agent identity from the line, allowing correct admission checks and policy scoping.
- Alias expansion is pre-parsed and re-executed as a fresh command line in the same session and call stack.

---

## Sources

- [typescript/packages/core/src/workspace/workspace/execute.ts:1-170]()  
- [typescript/packages/core/src/workspace/workspace/workspace.ts:1-133]()  
- [python/mirage/workspace/workspace/workspace.py:1-138]()  
- [python/mirage/workspace/workspace/execute.py:74-149]()  
- [typescript/packages/core/src/workspace/node/command_dispatch.ts:50-130]()  
- [python/mirage/workspace/node/command_dispatch.py:60-147]()  
- [typescript/packages/core/src/workspace/mount/mount.ts:74-118]()  
- [typescript/packages/core/src/types.ts:40-60]()  
- [python/mirage/policy/decisions.py:1-175]()  
- [integ/targets.json:1-334]()