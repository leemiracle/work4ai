<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/ai · page 6 Examples and Getting Started · fetched 2026-11-19 -->

# Examples and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/cookbook/00-guides/04-natural-language-postgres.mdx](content/cookbook/00-guides/04-natural-language-postgres.mdx)
- [content/docs/02-getting-started/00-choosing-a-provider.mdx](content/docs/02-getting-started/00-choosing-a-provider.mdx)
- [content/docs/02-getting-started/02-nextjs-app-router.mdx](content/docs/02-getting-started/02-nextjs-app-router.mdx)
- [content/docs/02-getting-started/04-svelte.mdx](content/docs/02-getting-started/04-svelte.mdx)
- [content/docs/02-getting-started/05-nuxt.mdx](content/docs/02-getting-started/05-nuxt.mdx)
- [content/docs/02-getting-started/06-nodejs.mdx](content/docs/02-getting-started/06-nodejs.mdx)
- [content/docs/02-getting-started/07-expo.mdx](content/docs/02-getting-started/07-expo.mdx)
- [content/docs/02-getting-started/08-tanstack-start.mdx](content/docs/02-getting-started/08-tanstack-start.mdx)
- [content/docs/06-advanced/06-rate-limiting.mdx](content/docs/06-advanced/06-rate-limiting.mdx)
- [content/docs/06-advanced/07-rendering-ui-with-language-models.mdx](content/docs/06-advanced/07-rendering-ui-with-language-models.mdx)
- [content/docs/06-advanced/08-model-as-router.mdx](content/docs/06-advanced/08-model-as-router.mdx)
- [content/docs/06-advanced/09-multistep-interfaces.mdx](content/docs/06-advanced/09-multistep-interfaces.mdx)
- [content/providers/05-community-providers/index.mdx](content/providers/05-community-providers/index.mdx)
- [examples/express/package.json](examples/express/package.json)
- [examples/fastify/package.json](examples/fastify/package.json)
- [examples/hono/package.json](examples/hono/package.json)
- [examples/nest/package.json](examples/nest/package.json)
- [examples/next-fastapi/package.json](examples/next-fastapi/package.json)
- [examples/next-langchain/package.json](examples/next-langchain/package.json)
- [examples/next-openai-kasada-bot-protection/package.json](examples/next-openai-kasada-bot-protection/package.json)
- [examples/next-openai-pages/package.json](examples/next-openai-pages/package.json)
- [examples/next-openai-telemetry-sentry/package.json](examples/next-openai-telemetry-sentry/package.json)
- [examples/next-openai-telemetry/package.json](examples/next-openai-telemetry/package.json)
- [examples/next-openai-upstash-rate-limits/package.json](examples/next-openai-upstash-rate-limits/package.json)
- [examples/node-http-server/package.json](examples/node-http-server/package.json)
- [examples/nuxt-openai/package.json](examples/nuxt-openai/package.json)
- [examples/sveltekit-openai/package.json](examples/sveltekit-openai/package.json)

</details>



This page provides a high-level overview of over 50 runnable example applications and getting-started guides within the `vercel/ai` repository. It categorizes them by framework, backend architecture, and production features, linking to detailed child pages for each domain.

For core SDK APIs like `streamText` and `generateText`, see page [2. Core SDK Functionality](). For provider setups, see page [3. Provider Ecosystem](). For frontend integrations, see page [4. UI Framework Integrations]().

---

## Structure Overview

The repository organizes learning materials into quickstart guides for rapid setup and self-contained runnable examples in the workspace `examples/` directory [examples/sveltekit-openai/package.json:1-4](). 

| Type | Location | Purpose |
|---|---|---|
| Quickstart Guides | `content/docs/02-getting-started/` | Step-by-step instructions for initial setup |
| Runnable Examples | `examples/` | Fully wired applications spanning frameworks and features |

Sources: [examples/sveltekit-openai/package.json:1-4]()

---

## Quickstart Guides and Execution Flow

Quickstart guides demonstrate minimal patterns using route handlers, core functions like `streamText`, and UI hooks from packages such as `@ai-sdk/react` [examples/next-openai-pages/package.json:11-14](). 

Diagram: Quickstart Data Flow (Code Entities)

```mermaid
flowchart LR
    subgraph "Browser / Client"
        UC["useChat"]
        IN["handleSubmit"]
    end

    subgraph "Server Route"
        ST["streamText"]
        CM["convertToModelMessages"]
        RES["toUIMessageStreamResponse"]
    end

    subgraph "Provider Integration"
        GW["openai"]
    end

    IN -->|"POST /api/chat"| CM
    CM -->|"ModelMessage[]"| ST
    GW --> ST
    ST --> RES
    RES -->|"UI message stream"| UC
```

Sources: [examples/next-openai-pages/package.json:11-19]()

---

## Next.js Examples

Next.js examples form the largest category in the repository, supporting both App Router and Pages Router patterns. They illustrate basic chat interfaces, multi-step agent execution, tool calling, file attachments, and advanced integrations like LangChain [examples/next-langchain/package.json:13-27]().

For detailed cataloging and implementation patterns, see [Next.js Examples](#6.1).

Sources: [examples/next-langchain/package.json:13-27](), [examples/next-openai-pages/package.json:11-19]()

---

## SvelteKit, Nuxt, and Other Frontend Examples

The AI SDK provides first-class framework packages for non-React ecosystems, including `@ai-sdk/svelte` for SvelteKit and `@ai-sdk/vue` for Nuxt [examples/sveltekit-openai/package.json:16-18](), [examples/nuxt-openai/package.json:13-14](). These examples demonstrate framework-specific reactivity, routing, and state management.

For framework-specific details, see [SvelteKit, Nuxt, and Other Frontend Examples](#6.2).

Sources: [examples/sveltekit-openai/package.json:16-18](), [examples/nuxt-openai/package.json:13-14]()

---

## Server Framework Examples (Express, Fastify, Hono, NestJS)

For backend-only architectures without React or frontend bindings, the repository provides server framework examples using Express, Fastify, Hono, and NestJS [examples/express/package.json:10-15](), [examples/fastify/package.json:5-10](), [examples/hono/package.json:5-11](), [examples/nest/package.json:15-23](). These illustrate API route patterns and streaming responses over standard Node.js HTTP servers.

For comprehensive examples and setup guides, see [Server Framework Examples (Express, Fastify, Hono, NestJS)](#6.3).

Sources: [examples/express/package.json:10-15](), [examples/fastify/package.json:5-10](), [examples/hono/package.json:5-11](), [examples/nest/package.json:15-23]()

---

## Production Feature Examples

Production feature examples layer enterprise concerns such as rate limiting, bot protection, and distributed tracing onto AI applications.

Diagram: Production Integration Flow

```mermaid
flowchart TD
    REQ["IncomingRequest"] --> RL["Ratelimit\n(@upstash/ratelimit)"]
    RL --> KB["BotProtection\n(@vercel/functions)"]
    KB --> ST["streamText\n(ai core)"]
    
    subgraph "Observability Layer"
        OTEL["otel\n(@vercel/otel)"]
        SENTRY["sentry\n(@sentry/nextjs)"]
        ST -.->|"TelemetryEvents"| OTEL
        OTEL -.-> SENTRY
    end
    
    ST --> RES["toUIMessageStreamResponse"]
```

For detailed guides on telemetry, rate limiting, and security integrations, see [Production Feature Examples](#6.4).

Sources: [examples/next-openai-upstash-rate-limits/package.json:11-21](), [examples/next-openai-kasada-bot-protection/package.json:11-20](), [examples/next-openai-telemetry/package.json:11-22](), [examples/next-openai-telemetry-sentry/package.json:11-25]()

---

## Sub-pages

| Page | Content |
|---|---|
| [Next.js Examples](#6.1) | App Router, Pages Router, tools, agents, file attachments, and test applications |
| [SvelteKit, Nuxt, and Other Frontend Examples](#6.2) | Framework-specific patterns for SvelteKit, Nuxt, and Angular |
| [Server Framework Examples (Express, Fastify, Hono, NestJS)](#6.3) | Backend API route implementations using Express, Fastify, Hono, and NestJS |
| [Production Feature Examples](#6.4) | Telemetry, rate limiting, bot protection, and MCP client demonstrations |

---

