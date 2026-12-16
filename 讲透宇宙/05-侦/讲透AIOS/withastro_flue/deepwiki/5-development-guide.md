<!-- source: DeepWiki mcp.deepwiki.com · repo withastro/flue · page 5 Development Guide · fetched 2026-11-16 -->

# Development Guide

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

</details>



This page provides a practical guide for developers authoring Flue agents. It covers workspace layout, file structures, and the v2.0 execution model. Flue is an agent harness framework where an **Agent = Function + Hooks + Harness**. [apps/docs/src/content/docs/guide/building-agents.md:11-13]()

## Purpose and Scope

This guide focuses on the high-level development workflow for creating agents within a Flue project. Following the v2.0 redesign, Flue utilizes a Vite-centric build system where agents are plain TypeScript functions marked with a `'use agent'` directive. [apps/docs/src/content/docs/guide/building-agents.md:81-85]()

For detailed step-by-step instructions on writing these, see [Writing Agents & Routing](#5.1). To learn about extending agents with specialized logic, see [Skills & Roles](#5.2) and [Tools & MCP](#5.3).

Sources: [apps/docs/src/content/docs/guide/building-agents.md:11-13](), [apps/docs/src/content/docs/guide/building-agents.md:81-85]()

---

## Workspace Layout

Flue projects center around a `vite.config.ts` file using the `flue()` plugin. [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:28-40](). While the layout is flexible, a standard structure facilitates discovery and deployment.

| File/Directory | Role | Target |
| :--- | :--- | :--- |
| `src/app.ts` | **Required.** The route map and HTTP entrypoint. [apps/docs/src/content/docs/guide/routing.md:9-13]() | Both |
| `src/agents/` | Recommended directory for `'use agent'` modules. [apps/docs/src/content/docs/guide/building-agents.md:85-87]() | Both |
| `src/db.ts` | Optional. Configures the `PersistenceAdapter`. [apps/docs/src/content/docs/ecosystem/deploy/node.md:11-12]() | Node.js |
| `src/cloudflare.ts` | Optional. Extra exports for Cloudflare (Crons, etc.). [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:7-9]() | Cloudflare |
| `vite.config.ts` | Configures the `flue()` plugin and build targets. [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:28-40]() | Both |
| `flue.config.ts` | Optional. Global configuration via `defineConfig`. [apps/docs/src/content/docs/guide/models.md:45-49]() | Both |

Sources: [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:7-40](), [apps/docs/src/content/docs/guide/routing.md:9-13](), [apps/docs/src/content/docs/ecosystem/deploy/node.md:11-12](), [apps/docs/src/content/docs/guide/models.md:45-49]()

---

## Code Entity Space: The Agent Model

In Flue v2.0, the "Agent" is a capitalized exported function. It re-renders on every turn, allowing hooks to dynamically define the harness. [apps/docs/src/content/docs/guide/building-agents.md:36-47]()

### Agent Function & Routing
The following diagram bridges the intent of building an agent to the specific code entities in the Flue v2.0 architecture.

Title: Agent Execution and Routing Model
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        USER_REQ[""I need a support agent at /api/support""]
    end

    subgraph "Code_Entity_Space"
        subgraph "Agent_Module_[src/agents/support.ts]"
            DIR[""use agent""]
            FUNC["export function Support()"]
            HOOKS["useModel, useTool, useSandbox"]
            STATIC["Support.agentName = 'support'"]
        end

        subgraph "Entrypoint_[src/app.ts]"
            HONO["new Hono()"]
            ROUTER["createAgentRouter(Support)"]
            MOUNT["app.route('/api/support', ...)"]
        end

        subgraph "Runtime_Core"
            DISPATCH["dispatch(Support, { id, message })"]
            INIT["init(Support, { id })"]
            START["start({ agents, db })"]
        end
    end

    USER_REQ --> MOUNT
    MOUNT --> ROUTER
    ROUTER --> FUNC
    DIR -.-> FUNC
    FUNC --> HOOKS
    FUNC -.-> STATIC
    DISPATCH --> FUNC
    INIT --> FUNC
    START --> FUNC
```
Sources: [apps/docs/src/content/docs/guide/building-agents.md:81-109](), [apps/docs/src/content/docs/guide/routing.md:13-23](), [apps/docs/src/content/docs/guide/workflows.md:65-85]()

---

## Core Development Concepts

### The Hook-Based Harness
Agents compose their environment using hooks. These must be called synchronously during the agent function render. [apps/docs/src/content/docs/guide/building-agents.md:49-62]()

*   **`useModel`**: **Required.** Sets the LLM (e.g., `anthropic/claude-sonnet-4-6`). [apps/docs/src/content/docs/guide/models.md:13-21]()
*   **`useSandbox`**: Attaches a filesystem. Use `local()` for Node host access or `cloudflareSandbox()` for Workers. [apps/docs/src/content/docs/guide/building-agents.md:65-72]()
*   **`usePersistentState`**: Manages custom data that survives across turns. [apps/docs/src/content/docs/guide/building-agents.md:61-61]()

### Tools, Skills, and MCP
*   **Tools**: Defined via `defineTool` with Valibot schemas. Use `harness: true` to give the tool access to the agent's own sandbox/model. [apps/docs/src/content/docs/guide/tools.md:13-29]()
*   **Skills**: Reusable expertise in `SKILL.md` format, loaded via `useSkill`. [apps/docs/src/content/docs/guide/skills.md:64-76]()
*   **MCP**: Integration via `useMcpConnection` for external tool servers. [apps/docs/src/content/docs/guide/building-agents.md:58-58]()
*   **Subagents**: Delegation via `useSubagent` and the `task` tool. [apps/docs/src/content/docs/guide/building-agents.md:167-185]()

Title: Capability Composition Space
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        T_REQ[""Call my API and run tests""]
        S_REQ[""Follow this review manual and checklist""]
    end

    subgraph "Code_Entity_Space"
        direction TB
        DTOOL["defineTool()"]
        UTOOL["useTool()"]
        DSKILL["defineSkill()"]
        USKILL["useSkill()"]
        MCP["useMcpConnection()"]
        SUB["useSubagent()"]
    end

    T_REQ --> DTOOL
    DTOOL --> UTOOL
    S_REQ --> DSKILL
    DSKILL --> USKILL
    UTOOL --> MCP
    UTOOL --> SUB
```
Sources: [apps/docs/src/content/docs/guide/building-agents.md:51-62]()

---

## Deployment & Execution

Flue v2.0 supports two primary targets:
1.  **Node.js**: `vite build` produces `dist/server.mjs`. Uses `sqlite()` or `@flue/postgres` for persistence via `db.ts`. [apps/docs/src/content/docs/ecosystem/deploy/node.md:126-132]()
2.  **Cloudflare Workers**: `flue()` + `@cloudflare/vite-plugin`. Generates one Durable Object class per agent (e.g., `FlueTranslatorAgent`). [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-13](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:103-105]()

For details, see [Provider & Model Configuration](#5.4) and [Durability & Submission Lifecycle](#5.5).

Sources: [apps/docs/src/content/docs/ecosystem/deploy/node.md:126-132](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-13](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:103-105]()

---

## Child Pages

- [Writing Agents & Routing](#5.1) — Step-by-step guide: project layout (`src/app.ts` required, `src/db.ts`, `src/cloudflare.ts`, `vite.config.ts`, `flue.config.ts`), agent module structure, `app.ts` as route map (`createAgentRouter`, `createChannelRouter`, Hono, Fetchable), `dispatch()` for in-process delivery, `init()` handles (`dispatch` → `DispatchReceipt`, `read` → `AgentReply`, `abort`), `start()` for standalone scripts, dispatch-only agents, `DeliveredMessage` wire body, `idempotencyKey`, and agent props (`id`, `uid`, `initialData`).
- [Skills & Roles](#5.2) — How to define and use skills: `SKILL.md` files and frontmatter parsing (`parseSkillMarkdown`), `defineSkill()`, `useSkill()`, lazy loading and progressive disclosure via the `activate_skill` tool, packaged skills virtual root, imported skills, and the `.agents/skills/` directory layout. Also covers role markdown files and model override precedence.
- [Tools & MCP](#5.3) — How to extend agents with custom tools: `defineTool` (`ToolDefinition`, Valibot schemas, `durable: true`, `harness: true`), `useTool()`, tool scoping, builtin tool names, input/output validation, tool deadlines and abort handling. Cover `useMcpConnection()` / `defineMcpConnection()` (streamable-http and SSE transports, `mcp__<server>__<tool>` namespacing, paginated listings, connection cache) and subagents/task delegation.
- [Provider & Model Configuration](#5.4) — How to configure LLM providers: `setProvider()` registering Pi Provider objects, `resolveModel` and dynamic zero-metadata model synthesis, `registerBuiltinProviderModule`, the providers config in `flue()` for tree-shaking, `cloudflareBindingProvider()` for Workers AI. Cover `useModel()` options (model specifier, `CompactionConfig`, `ThinkingLevel`, affinity) and compaction model configuration.
- [Durability & Submission Lifecycle](#5.5) — Flue's durability guarantees: the accepted-work contract, submission states, the admission pipeline (`admitInstanceContact`, `ensureInstanceIdentity`, `materializeSubmissionConversation`, idempotency-key derived submission ids), leases and heartbeats, `reconcileInterruptedSubmission` and recovery, the join protocol for dispatch-while-busy, the settlement outbox two-phase pattern, `DurabilityConfig`, and `enforce_deadline`/force-settlement.
- [Observability & Evals](#5.6) — Guide for observing agent activity: the two event surfaces (runtime event stream via `observe()`/`instrument()` vs conversation stream via SDK `observe()`/`history()`), `FlueEvent` types, `FlueObservation`, `FlueExecutionContext`, model-request-info, `instrument()` interceptors. Cover `@flue/opentelemetry`, Sentry and Braintrust integrations, and Vitest-based eval suites.
- [React UI Integration](#5.7) — Building React frontends with `@flue/react`: `useFlueAgent` for conversation UI, rendering `FlueConversationPart` types, SSR considerations, handling `failedSends` for optimistic UI, and `createFlueClient` for custom auth. Cover the demo/ standalone React chat client and `examples/react-chat` as reference implementations.
- [Scheduling & Background Work](#5.8) — How to run agents on a schedule or in the background: Node.js in-process cron in `app.ts` calling `dispatch()`, Cloudflare Cron Triggers via `src/cloudflare.ts`, one-shot execution with `flue run` in CI, and signal-kind `DeliveredMessages` for machine-initiated turns.

---

