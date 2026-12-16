<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/eve · page 4 Framework Integrations & Deployment · fetched 2026-11-13 -->

# Framework Integrations & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frameworks/README.md](apps/frameworks/README.md)
- [apps/frameworks/next-multi-agent/README.md](apps/frameworks/next-multi-agent/README.md)
- [apps/frameworks/next-multi-agent/next.config.ts](apps/frameworks/next-multi-agent/next.config.ts)
- [apps/frameworks/next/README.md](apps/frameworks/next/README.md)
- [docs/guides/deployment/vercel.mdx](docs/guides/deployment/vercel.mdx)
- [docs/guides/frontend/nextjs.mdx](docs/guides/frontend/nextjs.mdx)
- [packages/eve/src/internal/vercel-agent-summary.ts](packages/eve/src/internal/vercel-agent-summary.ts)
- [packages/eve/src/internal/vercel/build-agent-workspace.integration.test.ts](packages/eve/src/internal/vercel/build-agent-workspace.integration.test.ts)
- [packages/eve/src/internal/vercel/build-agent-workspace.ts](packages/eve/src/internal/vercel/build-agent-workspace.ts)
- [packages/eve/src/internal/vercel/eve-service-contribution.ts](packages/eve/src/internal/vercel/eve-service-contribution.ts)
- [packages/eve/src/internal/vercel/vercel-services-config.test.ts](packages/eve/src/internal/vercel/vercel-services-config.test.ts)
- [packages/eve/src/internal/vercel/vercel-services-config.ts](packages/eve/src/internal/vercel/vercel-services-config.ts)
- [packages/eve/src/public/next/index.integration.test.ts](packages/eve/src/public/next/index.integration.test.ts)
- [packages/eve/src/public/next/index.test.ts](packages/eve/src/public/next/index.test.ts)
- [packages/eve/src/public/next/index.ts](packages/eve/src/public/next/index.ts)
- [packages/eve/src/public/next/server.integration.test.ts](packages/eve/src/public/next/server.integration.test.ts)
- [packages/eve/src/public/next/server.ts](packages/eve/src/public/next/server.ts)
- [packages/eve/src/public/next/vercel-output-config.ts](packages/eve/src/public/next/vercel-output-config.ts)
- [packages/eve/src/public/vercel/index.integration.test.ts](packages/eve/src/public/vercel/index.integration.test.ts)
- [packages/eve/src/public/vercel/index.ts](packages/eve/src/public/vercel/index.ts)
- [packages/eve/src/shared/vercel-services.integration.test.ts](packages/eve/src/shared/vercel-services.integration.test.ts)
- [packages/eve/src/shared/vercel-services.test.ts](packages/eve/src/shared/vercel-services.test.ts)
- [packages/eve/src/shared/vercel-services.ts](packages/eve/src/shared/vercel-services.ts)

</details>



Eve is designed to be framework-agnostic at its core but provides deep, first-class integrations for modern web frameworks and deployment platforms [docs/guides/frontend/nextjs.mdx:6-7](). These integrations allow developers to embed AI agent capabilities directly into frontend applications, share state between the UI and the agent, and deploy both as a unified unit on platforms like Vercel [docs/guides/deployment/vercel.mdx:6-7]().

The integration and deployment layer focuses on three core areas:
1.  **Frontend Framework Bindings**: Wiring the Eve compiler and runtime into frameworks like Next.js, Nuxt, and SvelteKit via `withEve()` [packages/eve/src/public/next/index.ts:44-64]() and Vite plugins.
2.  **Client-Side Reactivity**: Providing hooks and stores like `useEveAgent()` to interact with durable agent sessions from the UI [docs/guides/frontend/nextjs.mdx:6-7]().
3.  **Deployment Primitives**: Handling the specialized requirements of hosting multi-agent workspaces and custom service graphs via Vercel's Build Output API and `eve deploy` [docs/guides/deployment/vercel.mdx:6-7]().

### Unified Integration Architecture

The following diagram illustrates how framework integrations bridge filesystem-based agent definitions to code entities and runtime structures.

**Figure 1: Framework to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Authoring)"
        A["agent/instructions.md"]
        B["agent/skills/*.md"]
    end

    subgraph "Framework Integration Space"
        C["useEveAgent()"]
        D["Local Dev Proxy"]
        E["withEve()"]
    end

    subgraph "Code Entity Space (Internal)"
        F["AgentRuntime"]
        G["Harness"]
        H["Compiled Manifest"]
        I["Nitro / Rolldown Bundle"]
    end

    A -->|Discovered by| E
    B -->|Compiled to| H
    E -->|Configures| D
    C -->|Communicates via| D
    D -->|Proxies to| F
    F -->|Executes| G
    G -->|Reads| H
    E -->|Triggers| I
```
Sources: [docs/guides/frontend/nextjs.mdx:6-23](), [packages/eve/src/public/next/index.ts:44-64]()

---

## Next.js Integration

Next.js serves as a primary target for Eve integrations. The `eve/next` module provides the `withEve()` higher-order function to wrap `next.config.ts`, managing local dev proxy rewrites and automatically generating Vercel Build Output configurations for single or multi-agent projects [docs/guides/frontend/nextjs.mdx:6-23](). Client-side components consume these mounted routes seamlessly using `useEveAgent()`, eliminating CORS configuration overhead [docs/guides/frontend/nextjs.mdx:6-7]().

For details, see [Next.js Integration](#4.1).

Sources: [docs/guides/frontend/nextjs.mdx:6-23](), [packages/eve/src/public/next/index.ts:44-64]()

---

## Nuxt & SvelteKit Integrations

For Vue and Svelte ecosystems, Eve provides dedicated modules (`eve/nuxt` and the `eve/sveltekit` Vite plugin) that wire the Eve development server directly into the framework's Vite build pipeline [apps/frameworks/sveltekit/package.json:5-17](). These plugins ensure concurrent execution during local development and leverage framework presets for unified builds [packages/eve/src/setup/scaffold/update/channels.ts:186-193]().

For details, see [Nuxt & SvelteKit Integrations](#4.2).

Sources: [apps/frameworks/sveltekit/package.json:5-17](), [packages/eve/src/setup/scaffold/update/channels.ts:186-193]()

---

## Vercel Build & Deployment

When deploying to Vercel, Eve compiles agent workspaces into isolated Vercel services using the Build Output API [docs/guides/deployment/vercel.mdx:6-7](). The `eve deploy` command links projects, provisions environment variables, and configures multi-agent routing [docs/guides/deployment/vercel.mdx:10-22](). Advanced configurations allow composing agents alongside other services (such as Next.js frontends) via programmatically defined configuration graphs [docs/guides/deployment/vercel.mdx:74-95]().

For details, see [Vercel Build & Deployment](#4.3).

Sources: [docs/guides/deployment/vercel.mdx:6-22](), [docs/guides/deployment/vercel.mdx:74-95]()

---

## Integration Communication Flow

The integration layer coordinates HTTP and streaming communication between client UI hooks and the Eve runtime backend.

**Figure 2: Runtime Integration Flow**
```mermaid
sequenceDiagram
    participant UI as "AgentChat"
    participant Hook as "useEveAgent()"
    participant Next as "Next.js Proxy"
    participant Runtime as "AgentRuntime"

    UI->>Hook: "agent.send(text)"
    Hook->>Next: "POST /eve/v1/session"
    Note over Next, Runtime: Rewrites to localhost:4274 in Dev
    Next->>Runtime: "Forwarded Request"
    Runtime-->>Next: "MessageStreamEvent"
    Next-->>Hook: "Proxied Stream"
    Hook-->>UI: "Reactive Messages"
```
Sources: [packages/eve/src/setup/scaffold/create/web-template.ts:84-90](), [docs/guides/frontend/nextjs.mdx:104-113]()

### Key Integration Components

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Config Wrapper** | Injects rewrites and manages dev lifecycle | `withEve()` [packages/eve/src/public/next/index.ts:44-44]() |
| **Vercel Config** | Configures Vercel Build Output API | `EnsureVercelOutputConfigAgentInput` [packages/eve/src/public/next/vercel-output-config.ts:33-40]() |
| **React Hook** | Manages session state and streaming | `useEveAgent()` [docs/guides/frontend/nextjs.mdx:6-7]() |
| **Service Builder** | Assembles multi-agent workspace output | `buildAgentWorkspace` [packages/internal/vercel/build-agent-workspace.ts:37-37]() |
| **Service Compiler** | Compiles individual Vercel services | `compileEveVercelService` [packages/internal/vercel/eve-service-contribution.ts:133-133]() |

Sources: [packages/eve/src/public/next/index.ts:44-64](), [packages/eve/src/public/next/vercel-output-config.ts:33-40](), [packages/eve/src/internal/vercel/build-agent-workspace.ts:37-37](), [packages/eve/src/internal/vercel/eve-service-contribution.ts:133-133]()

---

