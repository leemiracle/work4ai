<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/chatbot · page 8 Deployment and Operations · fetched 2026-11-19 -->

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [app/(auth)/auth.config.ts](app/(auth)/auth.config.ts)
- [app/(chat)/opengraph-image.png](app/(chat)/opengraph-image.png)
- [artifacts/code/server.ts](artifacts/code/server.ts)
- [artifacts/sheet/server.ts](artifacts/sheet/server.ts)
- [artifacts/text/server.ts](artifacts/text/server.ts)
- [instrumentation-client.ts](instrumentation-client.ts)
- [instrumentation.ts](instrumentation.ts)
- [lib/ai/entitlements.ts](lib/ai/entitlements.ts)
- [lib/ratelimit.ts](lib/ratelimit.ts)
- [next.config.ts](next.config.ts)
- [vercel-template.json](vercel-template.json)
- [vercel.json](vercel.json)

</details>



## Purpose and Scope

This document provides guidance for deploying the chatbot application to production environments and managing operational concerns. It covers production deployment to Vercel, environment configuration via `.env.example`, observability setup using OpenTelemetry via `instrumentation.ts`, botid protection for API routes, and specialized configurations like Demo Mode.

For initial local development setup, see [Getting Started](). For authentication system details, see [Authentication and Authorization](). For database schema and queries, see [Database Layer]().

---

## Deployment Architecture

The application is optimized for the Vercel platform, leveraging Next.js App Router features and Vercel-specific infrastructure like AI Gateway and Blob storage.

### System Topology: Request Flow to AI Providers

The following diagram bridges the natural language request flow to the specific code entities handling deployment-critical paths.

```mermaid
graph TD
    subgraph "Client Space"
        User["User Browser"]
        ClientCore["botid/client/core<br/>initBotId()"]
    end

    subgraph "Vercel Edge / Serverless"
        Instrumentation["instrumentation.ts<br/>registerOTel()"]
        ChatAPI["app/(chat)/api/chat/route.ts<br/>POST Handler"]
        Config["next.config.ts<br/>withBotId()"]
    end

    subgraph "Infrastructure & Persistence"
        Redis["Redis (REDIS_URL)<br/>lib/ratelimit.ts"]
        Postgres["Postgres (POSTGRES_URL)<br/>Drizzle ORM"]
        Blob["Vercel Blob<br/>BLOB_READ_WRITE_TOKEN"]
    end

    subgraph "AI Layer"
        AIGateway["Vercel AI Gateway<br/>OIDC Auth"]
        ModelRegistry["lib/ai/providers.ts<br/>getLanguageModel()"]
    end

    User -->|Protected POST| ChatAPI
    Config -->|Wraps Config| ChatAPI
    ClientCore -->|Intercepts| ChatAPI
    ChatAPI -->|checkIpRateLimit| Redis
    ChatAPI -->|Save Chat| Postgres
    ChatAPI -->|Fetch Model| ModelRegistry
    ModelRegistry -->|Proxy| AIGateway
    Instrumentation -->|Trace| ChatAPI
```

**Sources:** [next.config.ts:1-54](), [instrumentation.ts:1-8](), [instrumentation-client.ts:1-10](), [lib/ratelimit.ts:1-48](), [vercel.json:1-3]()

---

## Environment Configuration

### Required Environment Variables

The application requires several environment variables for production. Sensitive values must be managed through Vercel's environment variable system or equivalent secret management.

| Variable | Purpose | Source | Required For |
|----------|---------|--------|--------------|
| `AUTH_SECRET` | NextAuth.js session encryption | `openssl rand -base64 32` | All deployments [app/(auth)/auth.config.ts:2]() |
| `POSTGRES_URL` | Database connection string | Neon/PostgreSQL | All deployments [.env.example:12]() |
| `BLOB_READ_WRITE_TOKEN` | File storage access | Vercel Blob | File uploads [.env.example:9]() |
| `REDIS_URL` | Rate limiting & stream cache | Upstash/Redis | Production rate limiting [lib/ratelimit.ts:12]() |
| `AI_GATEWAY_API_KEY` | AI Gateway authentication | Vercel AI Gateway | Non-Vercel deployments [.env.example:6]() |
| `NEXT_PUBLIC_BASE_PATH` | Base path for routing | Set via `IS_DEMO` | Multi-tenant/Demo pathing [next.config.ts:24]() |

**Sources:** [next.config.ts:4-25](), [app/(auth)/auth.config.ts:1-14](), [.env.example:1-16](), [lib/ratelimit.ts:12-13]()

---

## BotId Protection and Security

The application utilizes `botid` for protecting sensitive API routes from automated abuse and ensuring requests originate from valid clients.

### Server-Side Configuration
The `next.config.ts` file wraps the standard Next.js configuration with `withBotId` to inject necessary headers and security checks at the infrastructure level.

[next.config.ts:54-54]()

### Client-Side Initialization
The client-side protection is initialized in `instrumentation-client.ts`, specifically targeting the chat endpoint to prevent unauthorized automated message submissions.

[instrumentation-client.ts:1-10]()

```mermaid
sequenceDiagram
    participant Client as Client Browser
    participant BotId as botid/client/core
    participant API as /api/chat (POST)

    Note over Client: initBotId({ protect: ["/api/chat"] })
    Client->>BotId: Request security context
    Client->>API: Send Message POST
    BotId->>API: Inject Security Headers
    API->>API: Validate via withBotId (next.config.ts)
    Note over API: If invalid, return 403 Forbidden
```

**Sources:** [next.config.ts:54](), [instrumentation-client.ts:1-10]()

---

## Rate Limiting and Entitlements

Production environments enforce rate limits to prevent resource exhaustion and manage costs associated with LLM usage.

### Rate Limit Logic
The `checkIpRateLimit` function in `lib/ratelimit.ts` is only active when `isProductionEnvironment` is true. It uses a sliding window pattern implemented via Redis `multi()` commands (`incr` and `expire`).

[lib/ratelimit.ts:22-48]()

- **Max Messages:** 10 per window [lib/ratelimit.ts:6]()
- **TTL:** 1 hour (3600 seconds) [lib/ratelimit.ts:7]()
- **Error:** Throws `ChatbotError("rate_limit:chat")` when exceeded [lib/ratelimit.ts:40-42]()

### User Entitlements
Entitlements define the maximum message capacity allowed for different user tiers.

[lib/ai/entitlements.ts:7-14]()

| User Type | maxMessagesPerHour |
|-----------|--------------------|
| `guest`   | 10                 |
| `regular` | 10                 |

**Sources:** [lib/ratelimit.ts:1-48](), [lib/ai/entitlements.ts:1-14]()

---

## Observability

### OpenTelemetry (OTel)
The application uses `@vercel/otel` for distributed tracing. This is configured in the root `instrumentation.ts` file, which is the standard Next.js entry point for server-side instrumentation.

[instrumentation.ts:1-8]()

### Logging and Performance
- **Powered By Header:** Disabled (`poweredByHeader: false`) to reduce information disclosure [next.config.ts:50]().
- **Fetch Logging:** Configured to hide full URLs in logs to prevent leaking sensitive query parameters [next.config.ts:44-47]().
- **React Compiler:** Enabled (`reactCompiler: true`) for optimized component rendering [next.config.ts:51]().
- **Cache Management:** Component caching is enabled for performance [next.config.ts:21]().

**Sources:** [instrumentation.ts:1-8](), [next.config.ts:21-51]()

---

## Specialized Modes

### Demo Mode
The application supports a "Demo Mode" triggered by the `IS_DEMO` environment variable. This allows the application to be hosted on a subpath (e.g., for portfolio sites).

- **Base Path:** When `IS_DEMO=1`, the application is served under `/demo` [next.config.ts:4-5]().
- **Asset Prefix:** Assets are served from `/demo-assets` to avoid collision with other apps on the same domain [next.config.ts:9]().
- **Redirects:** A redirect is added to move users from the root `/` to the `/demo` base path [next.config.ts:11-18]().
- **Auth Compatibility:** The `authConfig` respects the `NEXT_PUBLIC_BASE_PATH` for redirects to login and new user pages [app/(auth)/auth.config.ts:3-11]().

### Document Generation Operations
The deployment handles document creation through specialized handlers that stream content back to the user via the `dataStream`.

[artifacts/text/server.ts:6-55]()
[artifacts/code/server.ts:13-59]()
[artifacts/sheet/server.ts:6-52]()

These handlers use `streamText` from the AI SDK and write transient deltas to the stream (e.g., `data-textDelta`, `data-codeDelta`) to provide a real-time preview of the document being generated [artifacts/text/server.ts:22-26]().

**Sources:** [next.config.ts:4-25](), [app/(auth)/auth.config.ts:1-14](), [artifacts/text/server.ts:1-55](), [artifacts/code/server.ts:1-59](), [artifacts/sheet/server.ts:1-52]()

---

