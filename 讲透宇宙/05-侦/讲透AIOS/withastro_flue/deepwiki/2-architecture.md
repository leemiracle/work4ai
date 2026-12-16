<!-- source: DeepWiki mcp.deepwiki.com · repo withastro/flue · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md](apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md)
- [apps/docs/src/content/docs/ecosystem/deploy/node.md](apps/docs/src/content/docs/ecosystem/deploy/node.md)
- [apps/docs/src/content/docs/guide/building-agents.md](apps/docs/src/content/docs/guide/building-agents.md)
- [apps/docs/src/content/docs/guide/models.md](apps/docs/src/content/docs/guide/models.md)
- [apps/docs/src/content/docs/guide/project-layout.md](apps/docs/src/content/docs/guide/project-layout.md)
- [apps/docs/src/content/docs/guide/routing.md](apps/docs/src/content/docs/guide/routing.md)
- [apps/docs/src/content/docs/guide/workflows.md](apps/docs/src/content/docs/guide/workflows.md)
- [apps/docs/src/lib/docs-navigation.ts](apps/docs/src/lib/docs-navigation.ts)
- [packages/runtime/src/client.ts](packages/runtime/src/client.ts)
- [packages/runtime/src/errors.ts](packages/runtime/src/errors.ts)
- [packages/runtime/src/harness.ts](packages/runtime/src/harness.ts)
- [packages/runtime/src/index.ts](packages/runtime/src/index.ts)
- [packages/runtime/src/internal.ts](packages/runtime/src/internal.ts)
- [packages/runtime/src/runtime/flue-app.ts](packages/runtime/src/runtime/flue-app.ts)
- [packages/runtime/src/runtime/handle-agent.ts](packages/runtime/src/runtime/handle-agent.ts)
- [packages/runtime/src/runtime/schemas.ts](packages/runtime/src/runtime/schemas.ts)
- [packages/runtime/src/session.ts](packages/runtime/src/session.ts)
- [packages/runtime/src/types.ts](packages/runtime/src/types.ts)

</details>



## Purpose and Scope

This document provides a high-level overview of the overall system architecture of Flue. Following the v2.x model, Flue is built as a **Vite-integrated agent harness** (`@flue/vite`) [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-11](). The core architecture centers on the **Agent Function model**: agents are plain TypeScript functions decorated with the `'use agent'` directive [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:60-60](). The build system scans these directives, derives durable identities, and generates routing and deployment artifacts for either Node.js or Cloudflare Workers targets [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-11]().

As a parent page, this overview covers the high-level system interactions. For deep technical details, see the child pages:
- [Core Concepts](#2.1) — Detailed breakdown of agent functions, hooks, `FlueHarness` [packages/runtime/src/harness.ts:102-102](), `Session` [packages/runtime/src/session.ts:4-7](), compaction, skills, MCP, and durable submissions.
- [Package Structure](#2.2) — Overview of `@flue/vite`, `@flue/runtime` [packages/runtime/src/index.ts](), `@flue/cli`, `@flue/sdk`, persistence adapters, and channel packages.
- [Deployment Models](#2.3) — Comparison between Node.js (`dist/server.mjs`, `PersistenceAdapter`, `local()`) and Cloudflare Workers (Durable Objects, built-in SQLite).

Sources: [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-60]()

## System Architecture

Flue bridges **Natural Language Space** (LLM reasoning and skill instructions) with **Code Entity Space** (TypeScript execution, hooks, harness, and sandboxes) through an explicit hook-based render cycle.

Title: Flue Agent Runtime Architecture Bridge
```mermaid
graph TD
    subgraph "Natural Language Space"
        MODEL["PromptModel<br/>(packages/runtime/src/types.ts)"]
        SKILLS["SkillReference<br/>(packages/runtime/src/types.ts)"]
    end

    subgraph "Code Entity Space"
        AGENT_FN["AgentFunction<br/>(packages/runtime/src/types.ts)"]
        HOOKS["Agent Hooks<br/>(packages/runtime/src/index.ts)"]
        HARNESS["FlueHarness<br/>(packages/runtime/src/harness.ts)"]
        SESSION["Session<br/>(packages/runtime/src/session.ts)"]
    end

    subgraph "Execution Space"
        SANDBOX["Sandbox<br/>(packages/runtime/src/types.ts)"]
        ADAPTER["PersistenceAdapter<br/>(packages/runtime/src/internal.ts)"]
        DS["ConversationStreamStore<br/>(packages/runtime/src/internal.ts)"]
    end

    AGENT_FN --> HOOKS
    HOOKS --> HARNESS
    HARNESS --> SESSION
    SESSION <--> MODEL
    SESSION --> SKILLS
    SESSION --> SANDBOX
    SESSION <--> ADAPTER
    SESSION --"Events"--> DS
```
Sources: [packages/runtime/src/index.ts:60-75](), [packages/runtime/src/harness.ts:102-120](), [packages/runtime/src/session.ts:4-17](), [packages/runtime/src/types.ts:121-190](), [packages/runtime/src/internal.ts:14-85]()

In this architecture:
- **Agent Function (`AgentFunction`)**: The exported function entry point marked with `'use agent'` [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:60-60]().
- **Agent Hooks (`packages/runtime/src/index.ts`)**: Programmatic functions (`useModel`, `useTool`, `useSandbox`, `useSkill`) called during the render pass to configure the agent's runtime [packages/runtime/src/index.ts:60-75]().
- **Harness & Session (`FlueHarness`, `Session`)**: The internal execution engine managing turns, model interaction, and tool dispatch [packages/runtime/src/harness.ts:102-120](), [packages/runtime/src/session.ts:4-7]().
- **Persistence & Streams**: Durable conversation storage handled by `PersistenceAdapter` and `ConversationStreamStore` [packages/runtime/src/internal.ts:14-85]().

Sources: [packages/runtime/src/index.ts:60-75](), [packages/runtime/src/harness.ts:102-120](), [packages/runtime/src/session.ts:4-7](), [packages/runtime/src/types.ts:121-190](), [packages/runtime/src/internal.ts:14-85](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:60-60]()

## Vite Plugin Build and Explicit Routing System

The build system relies on the `@flue/vite` plugin to scan source directories, parse directives, and generate virtual modules and entry points. Routing is explicit, defined by the developer in `src/app.ts` using `createAgentRouter()` [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:73-86]().

Title: Vite Plugin Build and Routing Pipeline
```mermaid
graph LR
    subgraph "Source Space"
        AGENT_SRC["Agent Module<br/>(src/agents/*.ts)"]
        APP_ROUTE["Route Map<br/>(src/app.ts)"]
    end

    subgraph "Vite Plugin Space (@flue/vite)"
        SCAN["Agent Scan<br/>(scanAgents)"]
        TRANSFORM["Module Transform<br/>(Identity Stamping)"]
        VIRTUAL["Virtual Modules<br/>(virtual:flue/agents)"]
    end

    subgraph "Target Output Space"
        NODE_OUT["Node.js Output<br/>(dist/server.mjs)"]
        CF_OUT["Cloudflare Output<br/>(Durable Object Classes)"]
    end

    AGENT_SRC --> SCAN
    SCAN --> TRANSFORM
    TRANSFORM --> VIRTUAL
    VIRTUAL --> APP_ROUTE
    APP_ROUTE --> NODE_OUT
    APP_ROUTE --> CF_OUT
```
Sources: [packages/runtime/src/index.ts:98-105](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-86]()

- **Directive Scan**: The plugin scans for modules containing `'use agent'` and extracts agent names from exported capitalized functions or `agentName` statics [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:57-60]().
- **Explicit Routing**: `app.ts` acts as the route map, mounting agent routers via `createAgentRouter()` [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:73-86]().
- **Virtual Modules**: Flue exposes virtual modules to link discovered agents into the build output [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-11]().

Sources: [packages/runtime/src/index.ts:98-105](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-86]()

## Execution Flow and Durable Streams

Flue handles messages via a unified input model (`DeliveredMessage`) processed through `dispatch()` or direct HTTP endpoints [packages/runtime/src/types.ts:67-76](), [packages/runtime/src/runtime/flue-app.ts:71-93]().

| Phase | Description | Key Code Symbols |
| :--- | :--- | :--- |
| **Admission** | Validates incoming payloads, assigns `submissionId`, and checks `idempotencyKey` deduplication. | `AgentDispatchRequest`, `DispatchReceipt`, `parseDeliveredInput` [packages/runtime/src/types.ts:86-122](), [packages/runtime/src/runtime/handle-agent.ts:108-118]() |
| **Render** | Executes the agent function to re-render hook bindings and configure tools/models. | `AgentFunction`, `useModel`, `useTool` [packages/runtime/src/index.ts:69-76](), [packages/runtime/src/types.ts:121-121]() |
| **Inference & Action** | Interacts with LLM models and executes tools within the active sandbox environment. | `PromptModel`, `Sandbox`, `Session` [packages/runtime/src/session.ts:4-26](), [packages/runtime/src/types.ts:165-172]() |
| **Settlement & Streams** | Appends records to durable conversation streams and settles submissions. | `ConversationStreamStore`, `ConversationRecord` [packages/runtime/src/internal.ts:36-40](), [packages/runtime/src/internal.ts:81-85]() |

Sources: [packages/runtime/src/index.ts:69-76](), [packages/runtime/src/session.ts:4-26](), [packages/runtime/src/internal.ts:36-85](), [packages/runtime/src/types.ts:67-122](), [packages/runtime/src/runtime/flue-app.ts:71-93](), [packages/runtime/src/runtime/handle-agent.ts:108-118]()

## Package Relationships

The Flue monorepo organizes its packages into distinct responsibilities: `@flue/runtime` provides core execution primitives, `@flue/vite` handles build transformations, `@flue/cli` provides local workflow commands, and `@flue/sdk` and `@flue/react` serve client integrations.

For detailed package breakdowns, see [Package Structure](#2.2). For deployment model specifics, see [Deployment Models](#2.3).

Sources: [packages/runtime/src/index.ts:1-204]()

---

**Child Pages:**
- [Core Concepts](#2.1) — Detailed definition of agent functions, hooks, sessions, sandboxes, MCP, skills, compaction, and durable submission streams.
- [Package Structure](#2.2) — Comprehensive overview of `@flue/vite`, `@flue/runtime`, `@flue/cli`, `@flue/sdk`, `@flue/react`, persistence adapters, and channel packages.
- [Deployment Models](#2.3) — Comparison between Node.js and Cloudflare Workers deployment targets and build configurations.

---

