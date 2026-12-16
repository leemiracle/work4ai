<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/composio · page 3 TypeScript SDK · fetched 2026-11-19 -->

# TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/README.md](python/README.md)
- [python/composio/core/models/_telemetry.py](python/composio/core/models/_telemetry.py)
- [python/composio/core/models/base.py](python/composio/core/models/base.py)
- [python/composio/sdk.py](python/composio/sdk.py)
- [python/config/mypy.ini](python/config/mypy.ini)
- [python/examples/tools.py](python/examples/tools.py)
- [python/providers/langchain/README.md](python/providers/langchain/README.md)
- [python/tests/test_sdk.py](python/tests/test_sdk.py)
- [ts/packages/cli/src/services/client-provenance.ts](ts/packages/cli/src/services/client-provenance.ts)
- [ts/packages/core/CHANGELOG.md](ts/packages/core/CHANGELOG.md)
- [ts/packages/core/package.json](ts/packages/core/package.json)
- [ts/packages/core/src/composio.ts](ts/packages/core/src/composio.ts)
- [ts/packages/core/src/utils/session.ts](ts/packages/core/src/utils/session.ts)
- [ts/packages/core/test/core/session.test.ts](ts/packages/core/test/core/session.test.ts)
- [ts/packages/providers/anthropic/CHANGELOG.md](ts/packages/providers/anthropic/CHANGELOG.md)
- [ts/packages/providers/anthropic/package.json](ts/packages/providers/anthropic/package.json)
- [ts/packages/providers/cloudflare/CHANGELOG.md](ts/packages/providers/cloudflare/CHANGELOG.md)
- [ts/packages/providers/cloudflare/package.json](ts/packages/providers/cloudflare/package.json)
- [ts/packages/providers/google/CHANGELOG.md](ts/packages/providers/google/CHANGELOG.md)
- [ts/packages/providers/google/package.json](ts/packages/providers/google/package.json)
- [ts/packages/providers/langchain/CHANGELOG.md](ts/packages/providers/langchain/CHANGELOG.md)
- [ts/packages/providers/langchain/package.json](ts/packages/providers/langchain/package.json)
- [ts/packages/providers/mastra/CHANGELOG.md](ts/packages/providers/mastra/CHANGELOG.md)
- [ts/packages/providers/mastra/package.json](ts/packages/providers/mastra/package.json)
- [ts/packages/providers/openai-agents/CHANGELOG.md](ts/packages/providers/openai-agents/CHANGELOG.md)
- [ts/packages/providers/openai-agents/package.json](ts/packages/providers/openai-agents/package.json)
- [ts/packages/providers/openai/CHANGELOG.md](ts/packages/providers/openai/CHANGELOG.md)
- [ts/packages/providers/openai/package.json](ts/packages/providers/openai/package.json)
- [ts/packages/providers/vercel/CHANGELOG.md](ts/packages/providers/vercel/CHANGELOG.md)
- [ts/packages/providers/vercel/package.json](ts/packages/providers/vercel/package.json)

</details>



The TypeScript SDK provides the primary interface for integrating Composio's tool execution platform with TypeScript and JavaScript applications. It consists of the `@composio/core` package managing authentication, tool management, triggers, and API communication, alongside specialized provider packages that integrate with AI frameworks like OpenAI, Anthropic, LangChain, Vercel AI SDK, Mastra, and Cloudflare Workers.

As of version 0.28.0, the SDK packages are published as ESM-only modules requiring Node.js `>=22.22.3` [ts/packages/core/package.json:3-6](). They rely on conditional exports maps and TypeScript subpath imports to support both Node.js and Edge runtimes (`workerd`), maintaining clean peer dependency boundaries with upstream framework SDKs.

This page provides a high-level overview of the TypeScript SDK architecture. For detailed information on specific components, see:
- **Core Package**: [Core Package (@composio/core)](#3.1) — Deep dive into `@composio/core` structure, `Composio` client class, platform-specific exports (`node`/`workerd`), and telemetry.
- **Provider Packages**: [Provider Packages](#3.2) — Document each TypeScript provider package (`openai`, `anthropic`, `vercel`, `langchain`, `mastra`, `openai-agents`, `cloudflare`, `google`), peer dependencies, and framework integrations.
- **Tools Management & Execution**: [Tools Management & Execution](#3.3) — TypeScript Tools API, tool retrieval with filters, execution flow, error handling, and `BaseProvider`.
- **Sessions & Authentication**: [Sessions & Authentication](#3.4) — TypeScript session creation, `ToolRouterSession`, authentication flows, Connect Link generation, and connected account management.
- **Schema Conversion Packages**: [Schema Conversion Packages](#3.5) — `json-schema-to-zod`, `json-schema-to-effect-schema`, `ts-builders`, strict JSON schema transformation, and dereferencing.
- **Build Configuration & Distribution**: [Build Configuration & Distribution](#3.6) — `tsdown` build process, ESM output, conditional exports map, slim/experimental packages, and Turborepo integration.

## SDK Architecture Overview

The TypeScript SDK architecture bridges high-level AI application requirements with low-level execution primitives through structured layers: the application layer, the core SDK module layer, provider abstraction adapters, and underlying transport clients.

### Diagram: SDK Architecture and Code Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserApp["UserAgentApplication"]
    end
    
    subgraph "CodeEntitySpace"
        ComposioClass["ComposioClass<br/>ts/packages/core/src/composio.ts"]
        CorePkg["CorePackage<br/>@composio/core"]
        ClientRes["ComposioClient<br/>@composio/client"]
        OpenAIProvider["OpenAIProvider<br/>@composio/openai"]
        VercelProvider["VercelProvider<br/>@composio/vercel"]
        MastraProvider["MastraProvider<br/>@composio/mastra"]
    end
    
    UserApp -->|init| ComposioClass
    ComposioClass -->|instantiates| CorePkg
    CorePkg -->|requests| ClientRes
    OpenAIProvider -.->|peerDependency| CorePkg
    VercelProvider -.->|peerDependency| CorePkg
    MastraProvider -.->|peerDependency| CorePkg
```
Sources: [ts/packages/core/src/composio.ts:1-270](), [ts/packages/core/package.json:1-162](), [ts/packages/providers/openai/package.json:1-54]()

## Core Package (@composio/core)

The core package `@composio/core` establishes the foundation for all SDK operations. It exposes the main `Composio` client class [ts/packages/core/src/composio.ts:121-270](), manages underlying API communication through `@composio/client` [ts/packages/core/package.json:141](), and provides runtime utilities for file handling, SSRF guards, and platform-specific exports.

For details, see [Core Package (@composio/core)](#3.1).

Sources: [ts/packages/core/package.json:1-162](), [ts/packages/core/src/composio.ts:121-270]()

## Provider Packages

Provider packages adapt Composio's tool catalog and execution layer into native primitives for major AI frameworks. Packages such as `@composio/openai` [ts/packages/providers/openai/package.json:2](), `@composio/anthropic` [ts/packages/providers/anthropic/package.json:2](), `@composio/vercel` [ts/packages/providers/vercel/package.json:2](), `@composio/langchain` [ts/packages/providers/langchain/package.json:2](), `@composio/mastra` [ts/packages/providers/mastra/package.json:2](), and `@composio/cloudflare` [ts/packages/providers/cloudflare/package.json:2]() maintain strict peer dependency models to avoid bundle bloat and version conflicts.

For details, see [Provider Packages](#3.2).

Sources: [ts/packages/providers/openai/package.json:1-54](), [ts/packages/providers/vercel/package.json:1-55](), [ts/packages/providers/mastra/package.json:1-64]()

### Diagram: Provider Integration Flow
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AIBot["AIModelOrAgent"]
    end
    
    subgraph "CodeEntitySpace"
        ProviderAdapter["ProviderAdapter<br/>@composio/provider"]
        BaseTools["ToolsManager<br/>ts/packages/core/src/models/Tools.ts"]
        ExecEngine["ExecutionEngine<br/>session.execute()"]
    end
    
    AIBot -->|toolCall| ProviderAdapter
    ProviderAdapter -->|normalizeArgs| BaseTools
    BaseTools -->|executeTool| ExecEngine
```
Sources: [ts/packages/core/src/models/Tools.ts:72-127](), [ts/packages/providers/mastra/CHANGELOG.md:63-76]()

## Tools Management & Execution

The Tools API provides methods for searching, filtering, retrieving, and executing tools across more than 1,000 integrations. It handles JSON schema parsing, dereferencing (`dereferenceJsonSchema`), strict mode transformations (`toStrictJsonSchema`), and robust argument normalization (`normalizeToolArguments`).

For details, see [Tools Management & Execution](#3.3).

Sources: [ts/packages/core/src/models/Tools.ts:1-150](), [ts/packages/providers/mastra/CHANGELOG.md:57-76]()

## Sessions & Authentication

Sessions manage user-scoped isolated contexts, Tool Router sessions (`ToolRouterSession`), execution hooks (`before_execute`), Connect Link generation, and connected account authorizations. The SDK supports robust error handling and typed responses for completed versus blocked executions.

For details, see [Sessions & Authentication](#3.4).

Sources: [ts/packages/core/CHANGELOG.md:7-56]()

## Schema Conversion Packages

Composio includes specialized utilities and packages for converting OpenAPI/JSON schemas into runtime validation libraries like Zod (`@composio/json-schema-to-zod`) and Effect schemas, alongside TypeScript type builders (`tsbuilders`) for robust type safety and sanitization.

For details, see [Schema Conversion Packages](#3.5).

Sources: [ts/packages/core/package.json:142]()

## Build Configuration & Distribution

All TypeScript packages in the monorepo are built using `tsdown` [ts/packages/core/package.json:111](), targeting ESM-only outputs with conditional export maps for Node.js and Workerd runtimes [ts/packages/core/package.json:15-101](). Turborepo manages the build pipeline and caching across the workspace.

For details, see [Build Configuration & Distribution](#3.6).

Sources: [ts/packages/core/package.json:1-162](), [ts/packages/providers/mastra/CHANGELOG.md:47-48]()

---

