<!-- source: DeepWiki mcp.deepwiki.com · repo withastro/flue · page 8 Reference · fetched 2026-11-16 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/reference/configuration.md](apps/docs/src/content/docs/reference/configuration.md)

</details>



This page provides high-level reference documentation for Flue's core APIs, configuration formats, and the updated v2.0 execution model. It serves as a directory for detailed technical specifications across the runtime, SDK, and build system.

For step-by-step guides on building agents, see [Development Guide](#5). For deployment configurations, see [Deployment](#7). For detailed package internals, see [Core Packages](#3).

## System Architecture Mapping

The following diagrams bridge the gap between Natural Language concepts and the specific Code Entities defined in the `@flue/runtime`, `@flue/vite`, and `@flue/sdk` packages.

### Agent Ingress and Execution Model
This diagram shows how the `'use agent'` directive and explicit routing via `createAgentRouter` in `app.ts` relate to the underlying session management and durable ingress path.

```mermaid
graph TB
    subgraph "Natural Language Space"
        AgentDef["Agent Function"]
        UserMsg["User Message"]
        Signal["Webhook/Signal"]
        Storage["Persistence"]
        Deadline["Deadline Enforcement"]
    end

    subgraph "Code Entity Space"
        Directive["'use agent' [@flue/vite/agent-scan.ts]"]
        AppRouter["createAgentRouter() [@flue/runtime/routing]"]
        Dispatch["dispatch() [@flue/runtime]"]
        Session["Session [@flue/runtime]"]
        DeliveredMessage["DeliveredMessage [@flue/runtime]"]
        PersistenceAdapter["PersistenceAdapter [@flue/runtime/adapter]"]
        EnforceDeadline["enforce_deadline [@flue/runtime/FlueEvent]"]
        
        Directive --> |"Identifies"| AgentDef
        AppRouter --> |"Mounts"| AgentDef
        Dispatch --> |"Delivers"| DeliveredMessage
        DeliveredMessage --> |"Triggers"| Session
        Session --> |"Persists via"| PersistenceAdapter
        DeliveredMessage --> |"kind: 'user'"| UserMsg
        DeliveredMessage --> |"kind: 'signal'"| Signal
        EnforceDeadline --> |"Force Settles"| Session
    end

    AgentDef -.-> Directive
    Storage -.-> PersistenceAdapter
    Deadline -.-> EnforceDeadline
```
Sources: [README.md:6-31](), [packages/runtime/package.json:21-24]()

### SDK and Client Interaction
This diagram shows how the `@flue/sdk` and `@flue/react` packages materialize conversation state from the Durable Streams protocol for use in frontends.

```mermaid
graph LR
    subgraph "Natural Language Space"
        ChatHistory["Chat History"]
        LiveStream["Live Updates"]
        UIState["React State"]
    end

    subgraph "Code Entity Space"
        FlueClient["FlueClient [@flue/sdk:14-14]"]
        Snapshot["FlueConversationSnapshot [@flue/sdk:25-27]"]
        Observation["AgentConversationObservation [@flue/sdk:34-37]"]
        UseAgent["useFlueAgent() [@flue/react]"]
        Chunk["ConversationStreamChunk [@flue/sdk:32-32]"]
        
        FlueClient --> |"history()"| Snapshot
        FlueClient --> |"observe()"| Observation
        Observation --> |"Streams"| Chunk
        UseAgent --> |"Wraps"| FlueClient
        UseAgent --> |"Exposes"| UIState
    end

    ChatHistory -.-> Snapshot
    LiveStream -.-> Observation
```
Sources: [packages/sdk/package.json:12-19](), [packages/sdk/src/client.ts:57-98](), [packages/sdk/src/index.ts:25-27]()

## Core Reference Modules

### Example Agents
Flue provides a suite of reference implementations in the `examples/` directory. These demonstrate the v2.0 pattern of plain TypeScript functions with the `'use agent'` directive, routing via `app.ts`, and integration with various platforms.

For details, see [Example Agents](#8.1).
Sources: [README.md:5-32]()

### Configuration Reference
Flue uses a combination of configuration files and environment variables to define the runtime environment, including `flue.config.ts`, `vite.config.ts`, `db.ts`, and `wrangler.jsonc`.

For details, see [Configuration Reference](#8.2).
Sources: [apps/docs/src/content/docs/reference/configuration.md:19-21]()

### Type Definitions
Complete TypeScript type reference across `@flue/runtime`, persistence adapters, `@flue/sdk`, `@flue/react`, and `@flue/vite`.

For details, see [Type Definitions](#8.3).
Sources: [packages/sdk/src/client.ts:47-56]()

### HTTP API & Streaming Protocol
Documentation of the HTTP wire protocol served by `createAgentRouter()`, including durable stream offsets, replay sentinels, and chunk types.

For details, see [HTTP API & Streaming Protocol](#8.4).
Sources: [CHANGELOG.md:18-18]()

## Child Pages

- [Example Agents](#8.1) — Annotated walkthrough of examples/ and the demo/ standalone React chat client.
- [Configuration Reference](#8.2) — Reference for flue.config.ts, vite.config.ts, package.json layout, wrangler.jsonc, .env precedence, db.ts, src/cloudflare.ts, and resolution by consumer.
- [Type Definitions](#8.3) — Complete TypeScript type reference across @flue/runtime, /adapter, @flue/sdk, @flue/react, and @flue/vite.
- [HTTP API & Streaming Protocol](#8.4) — The HTTP wire protocol served by createAgentRouter(), durable stream offsets, replay sentinel, and ConversationStreamChunk types.

---

