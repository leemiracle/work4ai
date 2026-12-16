<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/eve · page 3 Authoring API (Public Surface) · fetched 2026-11-13 -->

# Authoring API (Public Surface)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/components/geistdocs/agent-runtime-diagram.tsx](apps/docs/components/geistdocs/agent-runtime-diagram.tsx)
- [apps/docs/components/geistdocs/mdx-components.tsx](apps/docs/components/geistdocs/mdx-components.tsx)
- [docs/concepts/execution-model-and-durability.mdx](docs/concepts/execution-model-and-durability.mdx)
- [docs/concepts/security-model.md](docs/concepts/security-model.md)
- [docs/reference/typescript-api.md](docs/reference/typescript-api.md)
- [docs/schedules.mdx](docs/schedules.mdx)
- [docs/tools/human-in-the-loop.md](docs/tools/human-in-the-loop.md)
- [docs/tools/overview.mdx](docs/tools/overview.mdx)
- [packages/eve/src/execution/model-call-batching.ts](packages/eve/src/execution/model-call-batching.ts)
- [packages/eve/src/internal/authored-definition/schema-backed.test.ts](packages/eve/src/internal/authored-definition/schema-backed.test.ts)
- [packages/eve/src/internal/authored-definition/schema-backed.ts](packages/eve/src/internal/authored-definition/schema-backed.ts)
- [packages/eve/src/public/models/openai/chatgpt/codex-app-server.test.ts](packages/eve/src/public/models/openai/chatgpt/codex-app-server.test.ts)
- [packages/eve/src/public/models/openai/chatgpt/codex-app-server.ts](packages/eve/src/public/models/openai/chatgpt/codex-app-server.ts)
- [packages/eve/src/public/models/openai/chatgpt/credential-store.scenario.test.ts](packages/eve/src/public/models/openai/chatgpt/credential-store.scenario.test.ts)
- [packages/eve/src/public/models/openai/chatgpt/credential-store.ts](packages/eve/src/public/models/openai/chatgpt/credential-store.ts)
- [packages/eve/src/public/models/openai/chatgpt/model.integration.test.ts](packages/eve/src/public/models/openai/chatgpt/model.integration.test.ts)
- [packages/eve/src/public/models/openai/chatgpt/model.test.ts](packages/eve/src/public/models/openai/chatgpt/model.test.ts)
- [packages/eve/src/public/models/openai/chatgpt/model.ts](packages/eve/src/public/models/openai/chatgpt/model.ts)
- [packages/eve/src/public/models/openai/chatgpt/token-broker.test.ts](packages/eve/src/public/models/openai/chatgpt/token-broker.test.ts)
- [packages/eve/src/public/models/openai/chatgpt/token-broker.ts](packages/eve/src/public/models/openai/chatgpt/token-broker.ts)
- [packages/eve/src/public/models/openai/chatgpt/transport.test.ts](packages/eve/src/public/models/openai/chatgpt/transport.test.ts)
- [packages/eve/src/public/models/openai/chatgpt/transport.ts](packages/eve/src/public/models/openai/chatgpt/transport.ts)
- [packages/eve/src/public/models/openai/index.ts](packages/eve/src/public/models/openai/index.ts)
- [packages/eve/src/public/tools/index.ts](packages/eve/src/public/tools/index.ts)
- [packages/eve/src/runtime/resolve-tool.ts](packages/eve/src/runtime/resolve-tool.ts)
- [packages/eve/src/setup/flows/chatgpt-auth.scenario.test.ts](packages/eve/src/setup/flows/chatgpt-auth.scenario.test.ts)
- [packages/eve/src/setup/flows/chatgpt-auth.test.ts](packages/eve/src/setup/flows/chatgpt-auth.test.ts)
- [packages/eve/src/setup/flows/chatgpt-auth.ts](packages/eve/src/setup/flows/chatgpt-auth.ts)

</details>



The Eve Authoring API is a collection of high-level `define*` helpers exported from the `eve` package and its subpaths. These helpers provide a type-safe, declarative way to define agent capabilities within the `agent/` directory. Eve follows a filesystem-first philosophy where the identity of a code entity—its name or ID—is derived from its location and filename slug rather than an explicit field within the code [docs/reference/typescript-api.md:8-16]().

Sources: [docs/reference/typescript-api.md:1-16]()

## Overview of Definition Helpers

The framework uses these helpers to normalize authored code into a compiled manifest that the runtime can execute. Each helper is designed to wrap specific protocols (e.g., MCP, OpenAPI) or behaviors (e.g., tools, channels) while providing a consistent `SessionContext` to execution handlers [docs/reference/typescript-api.md:6-30]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how natural language concepts used in agent design map to specific Eve code entities and their corresponding `define*` functions.

**Concept to Code Entity Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "AgentPersona"
        "Capabilities"
        "Communication"
        "Automation"
        "ExternalSystems"
        "Observability"
    end

    subgraph "CodeEntitySpace"
        "AgentPersona" --> D_AGENT["defineAgent()"]
        "AgentPersona" --> D_INST["defineInstructions()"]
        
        "Capabilities" --> D_TOOL["defineTool()"]
        "Capabilities" --> D_SKILL["defineSkill()"]
        "Capabilities" --> D_DYN["defineDynamic()"]
        
        "Communication" --> D_CHAN["defineChannel()"]
        
        "Automation" --> D_SCHED["defineSchedule()"]
        
        "ExternalSystems" --> D_MCP["defineMcpClientConnection()"]
        "ExternalSystems" --> D_OAPI["defineOpenAPIConnection()"]

        "Observability" --> D_HOOK["defineHook()"]
        "Observability" --> D_INST_CAP["defineInstrumentation()"]
    end
```
Sources: [docs/reference/typescript-api.md:33-55]()

## Core Authoring Capabilities

### Tools
Tools are typed functions that the model can invoke. Defined using `defineTool` from `eve/tools`, they require an input schema (typically Zod) and an execution handler [docs/reference/typescript-api.md:18-29](). Tools support advanced features like human-in-the-loop approvals (`needsApproval`), background execution, workflow tools (`defineWorkflowTool`), and dynamic tool sets (`defineDynamic`) [docs/reference/typescript-api.md:36-39]().
For details, see [Tools](#3.1).

Sources: [docs/reference/typescript-api.md:36-38]()

### Channels
Channels define how the agent communicates with the outside world. The `defineChannel` API allows authors to create HTTP routes, handle WebSocket upgrades, and interface with platform adapters like Slack, GitHub, Linear, and Discord [docs/reference/typescript-api.md:42-43]().
For details, see [Channels](#3.2).

Sources: [docs/reference/typescript-api.md:42-43]()

### Skills, Instructions & Hooks
Skills defined via `defineSkill` provide specialized procedures and knowledge, while instructions defined via `defineInstructions` manage system prompt composition [docs/reference/typescript-api.md:44-45](). Hooks defined via `defineHook` allow authors to observe and react to runtime lifecycle and stream events [docs/reference/typescript-api.md:47]().
For details, see [Skills, Instructions & Hooks](#3.3).

Sources: [docs/reference/typescript-api.md:44-47]()

### Connections, Subagents & Schedules
Eve allows agents to connect to external services via MCP and OpenAPI connection helpers (`defineMcpClientConnection`, `defineOpenAPIConnection`) [docs/reference/typescript-api.md:40-41](). Agents can delegate work to local or remote subagents (`defineRemoteAgent`) and perform background tasks using cron-based schedules via `defineSchedule` [docs/reference/typescript-api.md:48]().
For details, see [Connections, Subagents & Schedules](#3.4).

Sources: [docs/reference/typescript-api.md:40-48]()

### Sandbox
The sandbox provides a secure, isolated environment for tool execution. Defined via `defineSandbox` from `eve/sandbox`, it configures workspace seeding, network policy, and execution backends [docs/reference/typescript-api.md:50]().
For details, see [Sandbox](#3.5).

Sources: [docs/reference/typescript-api.md:50]()

### Memory Providers
First-class memory is configured via `defineMemory` and `defineMemoryProvider` from `eve/memory`, establishing memory scopes, backing stores like file or Vercel Blob, and memory integration registries [docs/reference/typescript-api.md:46]().
For details, see [Memory Providers](#3.6).

Sources: [docs/reference/typescript-api.md:46]()

### Models & Provider Integration
Models are configured via `defineAgent` or resolved through model defaults, supporting Anthropic, OpenAI, and ChatGPT/Codex subscription models with token brokers and credential stores [docs/reference/typescript-api.md:35]().
For details, see [Models & Provider Integration](#3.7).

Sources: [docs/reference/typescript-api.md:35]()

### Extensions & Self-Modification
Extensions package reusable capabilities with compatibility contracts, while the `@eve/self-modification` extension allows agents to edit, install, and repair their own capabilities.
For details, see [Extensions & Self-Modification](#3.8).

Sources: [docs/reference/typescript-api.md:33-55]()

## API Surface Relationship

The relationship between the Authoring API and the Runtime is bridged by the filesystem and the compiled manifest. The runtime resolves these authored definitions into executable structures used by the AI SDK and instrumentation providers.

**API Surface to Runtime Bridge**
```mermaid
graph LR
    subgraph "AuthoringSurface"
        T["tools/*.ts"] -- "defineTool()" --> MANIFEST["CompiledManifest"]
        C["channels/*.ts"] -- "defineChannel()" --> MANIFEST
        H["hooks/*.ts"] -- "defineHook()" --> MANIFEST
    end

    subgraph "EveRuntimeAndHarness"
        MANIFEST --> RESOLVE["RuntimeResolver"]
        RESOLVE --> BRIDGE["AISDKBridge"]
        BRIDGE --> OTEL["OTELInstrumentation"]
    end
```
Sources: [docs/reference/typescript-api.md:33-55]()

| Helper | Purpose | Primary File Location |
| :--- | :--- | :--- |
| `defineAgent` | Configures model, limits, and runtime settings | `agent/agent.ts` [docs/reference/typescript-api.md:35]() |
| `defineTool` | Defines an executable function with schema | `agent/tools/<name>.ts` [docs/reference/typescript-api.md:36]() |
| `defineChannel` | Manages external communication interfaces | `agent/channels/<name>.ts` [docs/reference/typescript-api.md:42]() |
| `defineSkill` | Provides procedures or specialized knowledge | `agent/skills/<name>.ts` [docs/reference/typescript-api.md:44]() |
| `defineSchedule` | Sets up recurring cron-based tasks | `agent/schedules/<name>.ts` [docs/reference/typescript-api.md:48]() |
| `defineHook` | Reacts to lifecycle and stream events | `agent/hooks/<slug>.ts` [docs/reference/typescript-api.md:47]() |
| `defineSandbox` | Configures the isolated execution environment | `agent/sandbox.ts` [docs/reference/typescript-api.md:50]() |
| `defineInstrumentation` | Custom OpenTelemetry spans and metadata | `agent/instrumentation.ts` [docs/reference/typescript-api.md:51]() |

Sources: [docs/reference/typescript-api.md:33-55]()

---

