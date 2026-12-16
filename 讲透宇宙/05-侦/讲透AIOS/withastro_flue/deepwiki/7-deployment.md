<!-- source: DeepWiki mcp.deepwiki.com · repo withastro/flue · page 7 Deployment · fetched 2026-11-16 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/ecosystem/deploy/aws.md](apps/docs/src/content/docs/ecosystem/deploy/aws.md)
- [apps/docs/src/content/docs/ecosystem/deploy/docker.md](apps/docs/src/content/docs/ecosystem/deploy/docker.md)
- [apps/docs/src/content/docs/ecosystem/deploy/fly.md](apps/docs/src/content/docs/ecosystem/deploy/fly.md)
- [apps/docs/src/content/docs/ecosystem/deploy/railway.md](apps/docs/src/content/docs/ecosystem/deploy/railway.md)
- [apps/docs/src/content/docs/ecosystem/deploy/render.md](apps/docs/src/content/docs/ecosystem/deploy/render.md)
- [apps/docs/src/content/docs/ecosystem/deploy/sst.md](apps/docs/src/content/docs/ecosystem/deploy/sst.md)

</details>



This page provides a high-level overview of deployment options for Flue agents. It covers the primary deployment models (Node.js/containers and Cloudflare Workers), environment configuration, and credential management. Flue is designed to be target-agnostic, allowing the same agent logic to run in local development, CI/CD pipelines, or serverless edge environments.

**Note:** In Flue v2.0, all builds use `vite build` (which consumes the `flue()` plugin). The previous `flue build` command has been removed [apps/docs/src/content/docs/ecosystem/deploy/node.md:11-12]().

Sources: [apps/docs/src/content/docs/ecosystem/deploy/node.md:11-12]()

## Deployment Models

Flue agents can be deployed in two fundamentally different runtime environments. The runtime uses the Durable Streams (DS) protocol for event consumption, and agent instances are managed as continuing, message-driven entities [apps/docs/src/content/docs/guide/routing.md:108-110](). Containerized platforms (Docker, Render, Fly.io, Railway, AWS, SST) build upon the Node.js target (`dist/server.mjs`) [apps/docs/src/content/docs/ecosystem/deploy/node.md:7-8]().

| Aspect | Node.js & Containers | Cloudflare Workers Deployment |
|--------|----------------------|------------------------------|
| **Execution Environment** | VPS, Docker, Render, Fly.io, Railway, AWS, SST [apps/docs/src/content/docs/ecosystem/deploy/node.md:7-8](), [apps/docs/src/content/docs/ecosystem/deploy/render.md:7-9](), [apps/docs/src/content/docs/ecosystem/deploy/fly.md:7-8]() | Cloudflare Workers + Durable Objects [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:7-11]() |
| **Build Tool** | `vite build` → `dist/server.mjs` [apps/docs/src/content/docs/ecosystem/deploy/node.md:124-130]() | `vite build` → `wrangler deploy` [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:46-49]() |
| **Sandbox Technology** | `local()` factory or virtual (`just-bash`) [apps/docs/src/content/docs/ecosystem/deploy/node.md:62-62]() | `cloudflareSandbox()` or virtual [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:26-26]() |
| **Persistence** | `PersistenceAdapter` (`src/db.ts` / Postgres) [apps/docs/src/content/docs/ecosystem/deploy/node.md:120-120]() | Durable Object SQLite (built-in) [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:106-109]() |
| **Routing** | Explicit via `src/app.ts` [apps/docs/src/content/docs/ecosystem/deploy/node.md:64-78]() | Explicit via `src/app.ts` [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:71-86]() |
| **Recovery** | `db.ts` reconciliation [apps/docs/src/content/docs/ecosystem/deploy/node.md:120-120]() | Native Fiber recovery (Agents SDK) [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:26-26]() |

Sources: [apps/docs/src/content/docs/ecosystem/deploy/node.md:7-132](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:7-109](), [apps/docs/src/content/docs/guide/routing.md:108-110](), [apps/docs/src/content/docs/ecosystem/deploy/render.md:7-9](), [apps/docs/src/content/docs/ecosystem/deploy/fly.md:7-8]()

## Deployment Architecture

The following diagram illustrates how the Vite build system bridges "Natural Language Space" (instructions and skills) to "Code Entity Space" (the generated server and runtime entities).

### Deployment Logic Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        AM[""use agent" Modules"]
        SKILLS["SKILL.md Files"]
        ROLES["roles/*.md"]
    end
    
    subgraph "Code Entity Space (Build Time)"
        VITE["Vite + @flue/vite plugin"]
        SCAN["scanAgents()"]
        TARGET_NODE["Node Target (default)"]
        TARGET_CF["Cloudflare Target (auto-detected)"]
    end

    subgraph "Code Entity Space (Runtime)"
        SERVER_MJS["dist/server.mjs (Node/Hono)"]
        APP_MJS["dist/app.mjs (Library Chunk)"]
        WRANGLER["Wrangler (Cloudflare Worker)"]
        DO_CLASS["FluePascalNameAgent (Durable Object)"]
        SDK["@flue/sdk (Conversation Client)"]
    end
    
    AM --> SCAN
    SKILLS --> VITE
    ROLES --> VITE
    
    SCAN --> VITE
    VITE --> TARGET_NODE
    VITE --> TARGET_CF
    
    TARGET_NODE --> SERVER_MJS
    TARGET_NODE --> APP_MJS
    TARGET_CF --> WRANGLER
    
    WRANGLER --> DO_CLASS
    SERVER_MJS --> SDK
    WRANGLER --> SDK
```

Sources: [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-12](), [apps/docs/src/content/docs/ecosystem/deploy/node.md:124-132](), [apps/docs/src/content/docs/guide/building-agents.md:83-95]()

## Prerequisites

### LLM Provider Credentials

At least one LLM provider API key is required. Flue looks for standard environment variables based on the provider requested in `useModel()` [apps/docs/src/content/docs/guide/models.md:23-23]().

| Provider | Environment Variable |
|----------|---------------------|
| Anthropic | `ANTHROPIC_API_KEY` [apps/docs/src/content/docs/ecosystem/deploy/render.md:43-43]() |
| OpenAI | `OPENAI_API_KEY` [apps/docs/src/content/docs/ecosystem/deploy/node.md:89-89]() |
| Google | `GOOGLE_API_KEY` |
| Cloudflare | (No key needed for Workers AI via `cloudflare/` models) [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:53-53]() |

Sources: [apps/docs/src/content/docs/guide/models.md:32-53](), [apps/docs/src/content/docs/ecosystem/deploy/node.md:83-95](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:53-53]()

### Project Layout

Flue follows a strict waterfall resolution for the source directory: `.flue/`, then `src/`, then the project root [apps/docs/src/content/docs/guide/project-layout.md:61-67]().

```mermaid
graph LR
    APP["src/app.ts (Required)"]
    DB["src/db.ts (Optional Node DB)"]
    CF["src/cloudflare.ts (Optional CF)"]
    AGENTS["src/agents/*.ts ('use agent')"]

    APP --> AGENTS
    DB -.-> APP
    CF -.-> APP
```

Sources: [apps/docs/src/content/docs/guide/project-layout.md:9-25](), [apps/docs/src/content/docs/guide/routing.md:9-11]()

## Sandbox Selection

The `useSandbox()` hook determines the execution environment [apps/docs/src/content/docs/guide/building-agents.md:56-56]().

### Sandbox-to-Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        INST["Agent Instructions"]
    end

    subgraph "Code Entity Space"
        UA["'use agent' Function"]
        S_VIRT["Virtual (just-bash)"]
        S_LOCAL["local() (@flue/runtime/node)"]
        S_SHELL["cloudflareSandbox() (@flue/runtime/cloudflare)"]
    end

    INST --> UA
    UA -- "useSandbox(local())" --> S_LOCAL
    UA -- "useSandbox(cloudflareSandbox())" --> S_SHELL
    UA -- "(omit)" --> S_VIRT
```

| Sandbox Type | Configuration | Behavior |
|--------------|---------------|----------|
| **Virtual** | `omit useSandbox()` | Default. In-memory filesystem via `just-bash` [apps/docs/src/content/docs/ecosystem/deploy/node.md:62-62](). |
| **Local** | `useSandbox(local())` | Binds to host FS/Shell. Node.js only [apps/docs/src/content/docs/guide/building-agents.md:72-72](). |
| **Cloudflare**| `useSandbox(cloudflareSandbox())`| Durable Object shell with R2 persistence [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:26-26](). |

Sources: [apps/docs/src/content/docs/guide/building-agents.md:64-77](), [apps/docs/src/content/docs/ecosystem/deploy/node.md:62-62](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:26-26]()

## Environment Variables and Secrets

### Node.js & Containers
`vite dev` and `flue run` load `.env` values automatically [apps/docs/src/content/docs/ecosystem/deploy/node.md:99-99](). In production (Docker, Render, Fly.io, Railway, AWS, SST), `dist/server.mjs` reads the environment supplied at startup and does not load `.env` files directly [apps/docs/src/content/docs/ecosystem/deploy/node.md:132-132](), [apps/docs/src/content/docs/ecosystem/deploy/render.md:37-39](), [apps/docs/src/content/docs/ecosystem/deploy/fly.md:51-51]().

### Cloudflare Workers
Secrets are managed via `wrangler secret put` or `.dev.vars` for local development [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:111-121](). Durable Object classes are generated per agent, and migrations must be declared in `wrangler.jsonc` [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:91-101]().

Sources: [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:91-121](), [apps/docs/src/content/docs/ecosystem/deploy/node.md:99-132](), [apps/docs/src/content/docs/ecosystem/deploy/render.md:37-39](), [apps/docs/src/content/docs/ecosystem/deploy/fly.md:51-51]()

## Next Steps

This is a parent page. For detailed implementation guides, refer to the following child pages:

- **[Node.js Deployment](#7.1)**: Using `vite build` for VPS, Docker, Render, Fly.io, Railway, AWS, or SST. Covers `dist/server.mjs`, the `/health` endpoint, and `PersistenceAdapter` configuration in `db.ts` [apps/docs/src/content/docs/ecosystem/deploy/node.md:7-11]() [apps/docs/src/content/docs/ecosystem/deploy/render.md:7-9]() [apps/docs/src/content/docs/ecosystem/deploy/fly.md:7-8]().
- **[Cloudflare Workers Deployment](#7.2)**: Deploying with Durable Objects and the Cloudflare Agents SDK. Covers `wrangler.jsonc` migrations, `cloudflareBindingProvider()`, and `extend()` for Sentry [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:3-12]().
- **[CI/CD & Other Deployments](#7.3)**: Running one-shot agents in GitHub Actions/GitLab CI using `flue run`. Covers automated dispatch patterns and pipeline integration [apps/docs/src/content/docs/guide/workflows.md:24-37]().

Sources: [apps/docs/src/content/docs/ecosystem/deploy/node.md:7-11](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:3-12](), [apps/docs/src/content/docs/guide/workflows.md:24-37](), [apps/docs/src/content/docs/ecosystem/deploy/render.md:7-9](), [apps/docs/src/content/docs/ecosystem/deploy/fly.md:7-8]()

---

