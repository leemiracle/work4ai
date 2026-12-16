<!-- source: DeepWiki mcp.deepwiki.com · repo mem0ai/mem0 · page 8 Client SDKs · fetched 2026-11-13 -->

# Client SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/python/tests/test_platform_backend_paths.py](cli/python/tests/test_platform_backend_paths.py)
- [docs/openapi.json](docs/openapi.json)
- [docs/platform/quickstart.mdx](docs/platform/quickstart.mdx)
- [mem0-ts/package.json](mem0-ts/package.json)
- [mem0-ts/pnpm-lock.yaml](mem0-ts/pnpm-lock.yaml)
- [mem0-ts/src/client/mem0.ts](mem0-ts/src/client/mem0.ts)
- [mem0-ts/src/client/mem0.types.ts](mem0-ts/src/client/mem0.types.ts)
- [mem0-ts/src/client/telemetry.ts](mem0-ts/src/client/telemetry.ts)
- [mem0-ts/src/client/tests/memoryClient.users.test.ts](mem0-ts/src/client/tests/memoryClient.users.test.ts)
- [mem0-ts/src/oss/package.json](mem0-ts/src/oss/package.json)
- [mem0-ts/src/oss/src/config/manager.ts](mem0-ts/src/oss/src/config/manager.ts)
- [mem0-ts/src/oss/src/index.ts](mem0-ts/src/oss/src/index.ts)
- [mem0-ts/src/oss/src/types/index.ts](mem0-ts/src/oss/src/types/index.ts)
- [mem0-ts/src/oss/src/utils/factory.ts](mem0-ts/src/oss/src/utils/factory.ts)
- [mem0-ts/src/oss/tests/config-manager.test.ts](mem0-ts/src/oss/tests/config-manager.test.ts)
- [mem0-ts/src/oss/tests/factory.unit.test.ts](mem0-ts/src/oss/tests/factory.unit.test.ts)
- [mem0-ts/src/oss/tests/vector-stores-compat.test.ts](mem0-ts/src/oss/tests/vector-stores-compat.test.ts)
- [mem0-ts/tsup.config.ts](mem0-ts/tsup.config.ts)
- [mem0/client/main.py](mem0/client/main.py)

</details>



This page provides an overview of the Mem0 client SDKs available for Python and TypeScript/JavaScript. It covers installation, package structure, deployment modes, and core usage patterns. As a parent page, it summarizes high-level concepts and links to detailed child pages for complete API references and advanced configuration.

For in-depth documentation, see:
- [Python SDK](#8.1) — Comprehensive Python SDK documentation: `MemoryClient`, `AsyncMemoryClient`, `Memory`, `AsyncMemory`, and typed option models.
- [TypeScript/JavaScript SDK](#8.2) — TypeScript SDK documentation: `mem0ai` package, client and OSS modes, build/tsup entrypoints, and type definitions [mem0-ts/package.json:1-32](), [mem0-ts/tsup.config.ts:54-72]().
- [Vercel AI SDK Provider](#8.3) — Integration documentation for `@mem0/vercel-ai-provider`, `createMem0`, and memory-enhanced LLM calls.
- [SDK Testing and Release Process](#8.4) — Documentation for the TypeScript SDK Jest/integration test harness, CI workflows, and release cadences.

Sources: [mem0-ts/package.json:1-32](), [mem0-ts/tsup.config.ts:54-72]()

---

## Installation and Package Structure

Both SDKs are distributed via standard package managers and support distinct entrypoints for hosted Platform mode and self-hosted Open Source (OSS) mode.

### Python SDK
- **Package**: `mem0ai`
- **Requirements**: Python 3.10 or higher [cli/python/pyproject.toml:11-11]().
- **Installation**:
  ```bash
  pip install mem0ai
  ```

### TypeScript/JavaScript SDK
- **Package**: `mem0ai`
- **Requirements**: Node.js 18 or higher [cli/node/package.json:18-20]().
- **Installation**:
  ```bash
  npm install mem0ai
  ```
- **Build Configuration**: Configured via `tsup` with dual entrypoints for the managed client (`src/client/index.ts`) and OSS mode (`src/oss/src/index.ts`) [mem0-ts/tsup.config.ts:54-72]().

### Diagram: SDK Architecture and Code Entity Mapping

```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        PlatformSvc["Hosted Mem0 Platform Service"]
        LocalEngine["Self-Hosted Memory Engine"]
    end

    subgraph CodeSpace["Code Entity Space"]
        PyClient["MemoryClient class<br/>mem0/client/main.py"]
        PyMemory["Memory class<br/>mem0/memory/main.py"]
        TSClient["MemoryClient class<br/>mem0-ts/src/client/mem0.ts"]
        TSMemory["Memory class<br/>mem0-ts/src/oss/src/memory/index.ts"]
        Factory["EmbedderFactory / LLMFactory<br/>mem0-ts/src/oss/src/utils/factory.ts"]
    end

    PlatformSvc -->|"REST API"| PyClient
    PlatformSvc -->|"REST API"| TSClient
    LocalEngine -->|"In-Process"| PyMemory
    LocalEngine -->|"In-Process"| TSMemory
    TSMemory --> Factory
```
Sources: [mem0/client/main.py:1-40](), [mem0-ts/src/client/mem0.ts:196-219](), [mem0-ts/src/oss/src/utils/factory.ts:76-154](), [mem0-ts/tsup.config.ts:54-72]()

---

## Deployment Modes

The SDKs support two primary usage modes depending on your architecture:

1. **Platform Mode**: Connects to the hosted Mem0 Platform REST API via `MemoryClient` using an API key for authentication [docs/platform/quickstart.mdx:47-69](). This offloads extraction pipelines, vector indexing, and graph memory management to the managed service.
2. **OSS Mode**: Runs the complete memory system locally using the `Memory` or `AsyncMemory` classes, driven by local configuration (`MemoryConfig`) mapping to specific LLM, embedder, and vector store providers [mem0-ts/src/oss/src/types/index.ts:133-156]().

### Mode Comparison Table

| Feature | Platform Mode | OSS Mode |
|:---|:---|:---|
| **Authentication** | Managed API Key | Local Provider Credentials / Keys |
| **Initialization** | `MemoryClient({ apiKey: "..." })` [docs/platform/quickstart.mdx:47-69]() | `Memory(config: MemoryConfig)` [mem0-ts/src/oss/src/types/index.ts:133-156]() |
| **Component Control** | Managed by Hosted Service | Explicit Factory & Config Injection [mem0-ts/src/oss/src/utils/factory.ts:76-154]() |
| **Identity Scoping** | `userId`, `agentId`, `appId`, `runId` [mem0-ts/src/client/mem0.types.ts:2-7]() | `user_id`, `agent_id`, `run_id` [mem0-ts/src/oss/src/types/index.ts:170-175]() |

Sources: [docs/platform/quickstart.mdx:47-69](), [mem0-ts/src/oss/src/types/index.ts:133-156](), [mem0-ts/src/oss/src/utils/factory.ts:76-154](), [mem0-ts/src/client/mem0.types.ts:2-7]()

### Diagram: Build and Entrypoint Flow

```mermaid
graph LR
    subgraph Sources["Source Code Space"]
        SrcClient["src/client/index.ts"]
        SrcOSS["src/oss/src/index.ts"]
    end

    subgraph Build["Build System"]
        Tsup["tsup bundler<br/>mem0-ts/tsup.config.ts"]
    end

    subgraph Artifacts["Distribution Artifacts"]
        DistMain["dist/index.js / mjs"]
        DistOSS["dist/oss/index.js / mjs"]
    end

    SrcClient --> Tsup
    SrcOSS --> Tsup
    Tsup --> DistMain
    Tsup --> DistOSS
```
Sources: [mem0-ts/tsup.config.ts:54-72](), [mem0-ts/package.json:18-29]()

---

## Core API Consistency

Both SDKs expose unified methods for interacting with memory across both deployment modes:

- `add(messages, options)`: Extracts and records durable facts from message history [docs/platform/quickstart.mdx:71-118]().
- `search(query, options)`: Performs semantic, keyword, or hybrid retrieval over stored memories [docs/platform/quickstart.mdx:120-183]().
- `get(memoryId)`: Retrieves a specific memory record by its unique identifier.
- `getAll(options)`: Lists memories with optional pagination and filtering [mem0-ts/src/client/mem0.types.ts:38-47]().
- `update(memoryId, text, options)`: Updates an existing memory's content or metadata [mem0-ts/src/client/mem0.types.ts:153-156]().
- `delete(memoryId, options)`: Removes a single memory item [mem0-ts/src/client/mem0.types.ts:51-58]().
- `history(memoryId)`: Accesses audit trails and revision history for a memory record [mem0-ts/src/client/mem0.types.ts:140-151]().

For complete typed option models, asynchronous wrappers (`AsyncMemoryClient`, `AsyncMemory`), and language-specific design patterns, refer to the child documentation pages.

Sources: [docs/platform/quickstart.mdx:71-183](), [mem0-ts/src/client/mem0.types.ts:38-156]()

---

