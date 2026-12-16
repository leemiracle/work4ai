<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/chatbot · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [app/(auth)/auth.config.ts](app/(auth)/auth.config.ts)
- [app/(chat)/opengraph-image.png](app/(chat)/opengraph-image.png)
- [drizzle.config.ts](drizzle.config.ts)
- [instrumentation-client.ts](instrumentation-client.ts)
- [lib/ai/entitlements.ts](lib/ai/entitlements.ts)
- [lib/db/migrate.ts](lib/db/migrate.ts)
- [lib/ratelimit.ts](lib/ratelimit.ts)
- [next.config.ts](next.config.ts)
- [vercel.json](vercel.json)

</details>



This page provides step-by-step instructions for setting up and running the Chatbot application locally and deploying it to production. It covers environment configuration, database migration, local development server setup, and deployment to Vercel.

---

## Prerequisites

Before beginning setup, ensure you have the following:

| Requirement | Version/Details |
|-------------|-----------------|
| **Node.js** | v18 or higher |
| **Package Manager** | pnpm (recommended) |
| **Vercel Account** | Required for deployment and AI Gateway access |
| **Database** | Neon Serverless Postgres (created automatically via Vercel) |
| **Storage** | Vercel Blob (created automatically via Vercel) |

**Sources:** [README.md:55-72]()

---

## Environment Variables

The application requires several environment variables to connect to external services. These are defined in `.env.example` and should be configured before running the application [ .env.example:1-16]().

### Environment Configuration Architecture

```mermaid
graph TB
    subgraph "Application"
        App["Next.js Application"]
    end
    
    subgraph "Environment Variables"
        AuthSecret["AUTH_SECRET"]
        AIGatewayKey["AI_GATEWAY_API_KEY"]
        BlobToken["BLOB_READ_WRITE_TOKEN"]
        PostgresURL["POSTGRES_URL"]
        RedisURL["REDIS_URL"]
    end
    
    subgraph "External Services"
        NextAuth["NextAuth.js Authentication"]
        AIGateway["Vercel AI Gateway"]
        BlobStorage["Vercel Blob Storage"]
        PostgresDB["Neon Serverless Postgres"]
        RedisCache["Redis (KV)"]
    end
    
    App --> AuthSecret
    App --> AIGatewayKey
    App --> BlobToken
    App --> PostgresURL
    App --> RedisURL
    
    AuthSecret --> NextAuth
    AIGatewayKey --> AIGateway
    BlobToken --> BlobStorage
    PostgresURL --> PostgresDB
    RedisURL --> RedisCache
```

**Sources:** [.env.example:1-16](), [README.md:31-47]()

### Required Environment Variables

| Variable | Purpose | Generation Method |
|----------|---------|-------------------|
| `AUTH_SECRET` | Secures Auth.js session encryption | `openssl rand -base64 32` |
| `AI_GATEWAY_API_KEY` | Authenticates with Vercel AI Gateway (non-Vercel only) | [Vercel AI Gateway Dashboard](https://vercel.com/ai-gateway) |
| `BLOB_READ_WRITE_TOKEN` | Access token for Vercel Blob storage | [Vercel Blob Docs](https://vercel.com/docs/vercel-blob) |
| `POSTGRES_URL` | Connection string for PostgreSQL database | [Vercel Postgres Docs](https://vercel.com/docs/postgres) |
| `REDIS_URL` | Connection string for Redis rate limiting | [Vercel Redis Docs](https://vercel.com/docs/redis) |

**Note:** For Vercel deployments, `AI_GATEWAY_API_KEY` is not required as authentication is handled automatically via OIDC tokens [README.md:41-45](). Redis is utilized by `lib/ratelimit.ts` to enforce message limits based on IP addresses in production environments [lib/ratelimit.ts:22-48]().

**Sources:** [.env.example:1-16](), [README.md:41-47](), [lib/ratelimit.ts:1-48]()

---

## Local Development Setup

### Setup Workflow

```mermaid
flowchart TD
    Start["Start"] --> Clone["Clone Repository"]
    Clone --> InstallCLI["Install Vercel CLI<br/>'npm i -g vercel'"]
    InstallCLI --> Link["Link Project<br/>'vercel link'"]
    Link --> PullEnv["Pull Env Vars<br/>'vercel env pull'"]
    PullEnv --> InstallDeps["Install Dependencies<br/>'pnpm install'"]
    InstallDeps --> MigrateDB["Migrate Database<br/>'pnpm db:migrate'"]
    MigrateDB --> RunDev["Start Dev Server<br/>'pnpm dev'"]
    RunDev --> Running["http://localhost:3000"]
```

**Sources:** [README.md:55-72]()

### Step 1: Clone and Install

```bash
git clone https://github.com/vercel/chatbot.git
cd chatbot
pnpm install
```

### Step 2: Configure Environment

The recommended way to manage environment variables is via the Vercel CLI, which syncs with your Vercel project settings:

```bash
npm i -g vercel
vercel link
vercel env pull
```

This creates a `.env.local` file containing the necessary secrets [README.md:61-63]().

### Step 3: Database Migration

The project uses **Drizzle ORM** for database management. The migration script `lib/db/migrate.ts` connects to the database using `POSTGRES_URL` and applies changes from the `./lib/db/migrations` folder [lib/db/migrate.ts:10-23]().

```bash
pnpm db:migrate
```

Configuration for migrations is handled in `drizzle.config.ts`, which points to the schema in `./lib/db/schema.ts` and outputs migrations to `./lib/db/migrations` [drizzle.config.ts:8-15]().

### Step 4: Start Development Server

```bash
pnpm dev
```

The application will be accessible at `http://localhost:3000`. Note that the application uses `botid` for protection on specific routes like `/api/chat`, initialized in `instrumentation-client.ts` [instrumentation-client.ts:1-11]().

**Sources:** [README.md:65-71](), [lib/db/migrate.ts:1-34](), [drizzle.config.ts:1-16](), [instrumentation-client.ts:1-11]()

---

## AI Model Integration

The application interfaces with multiple AI models through the Vercel AI Gateway [README.md:37-39]().

### Model Provisioning

Models are configured with specific capabilities and provider routing. The `entitlementsByUserType` configuration in `lib/ai/entitlements.ts` defines usage limits, such as a maximum of 10 messages per hour for both guest and regular users [lib/ai/entitlements.ts:7-14]().

```mermaid
graph LR
    subgraph "lib/ai/entitlements.ts"
        Entitlements["entitlementsByUserType"]
    end

    subgraph "lib/ratelimit.ts"
        CheckLimit["checkIpRateLimit(ip)"]
        Redis["Redis Client"]
    end

    subgraph "External"
        VAG["Vercel AI Gateway"]
    end

    Entitlements -->|"Defines Limits"| CheckLimit
    CheckLimit -->|"Increments Key"| Redis
    CheckLimit -.->|"Unified Interface"| VAG
```

**Sources:** [lib/ai/entitlements.ts:1-14](), [lib/ratelimit.ts:22-48](), [README.md:37-40]()

---

## Deployment to Vercel

### One-Click Deployment

You can deploy your own version of the Chatbot to Vercel with one click using the button in the README [README.md:49-53](). This will:
1. Fork the repository.
2. Provision a Neon Postgres instance.
3. Provision Vercel Blob storage.
4. Set up the required environment variables automatically.

### Manual Deployment

For manual deployments, ensure `vercel.json` is present to identify the Next.js framework [vercel.json:1-3]().

```bash
vercel --prod
```

### Demo Mode Configuration
If deploying a demo instance, the `IS_DEMO` environment variable can be set to `"1"`. This triggers specific routing logic in `next.config.ts`, setting the `basePath` to `/demo` and prefixing assets with `/demo-assets` [next.config.ts:4-20]().

**Sources:** [README.md:49-54](), [vercel.json:1-3](), [next.config.ts:4-20]()

---

## Service Integration Map

This diagram maps internal code entities and configuration files to the external services and environment variables they consume.

```mermaid
graph LR
    subgraph "Code & Tooling"
        migrate["'pnpm db:migrate'<br/>lib/db/migrate.ts"]
        drizzleConfig["drizzle.config.ts"]
        auth["authConfig<br/>app/(auth)/auth.config.ts"]
        ratelimit["checkIpRateLimit<br/>lib/ratelimit.ts"]
    end
    
    subgraph "Environment Variables"
        PG_URL["POSTGRES_URL"]
        AUTH_SEC["AUTH_SECRET"]
        REDIS_URL["REDIS_URL"]
    end
    
    subgraph "Infrastructure"
        Neon["Neon Postgres"]
        NextAuth["Auth.js / NextAuth"]
        Redis["Vercel Redis"]
    end
    
    migrate --> PG_URL
    drizzleConfig --> PG_URL
    PG_URL --> Neon
    
    auth --> AUTH_SEC
    AUTH_SEC --> NextAuth
    
    ratelimit --> REDIS_URL
    REDIS_URL --> Redis
```

**Sources:** [lib/db/migrate.ts:16-22](), [drizzle.config.ts:12-14](), [app/(auth)/auth.config.ts:5-14](), [lib/ratelimit.ts:11-20](), [.env.example:2-16]()

---

