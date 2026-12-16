<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-gateway · page 2 Getting Started · fetched 2026-11-25 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [deploy/example.config.ts](deploy/example.config.ts)
- [deploy/test.config.ts](deploy/test.config.ts)
- [deploy/test/index.spec.ts](deploy/test/index.spec.ts)
- [gateway/src/auth.ts](gateway/src/auth.ts)
- [gateway/src/index.ts](gateway/src/index.ts)
- [gateway/src/providers/google/auth.ts](gateway/src/providers/google/auth.ts)
- [gateway/src/utils.ts](gateway/src/utils.ts)
- [gateway/test/auth.spec.ts](gateway/test/auth.spec.ts)

</details>



This page guides you through setting up and deploying your first Pydantic AI Gateway instance. You'll learn how to install dependencies, create a basic configuration file, deploy to Cloudflare Workers, and make your first API call through the gateway.

For detailed configuration options, see [Configuration Reference](#3). For information about the provider abstraction system, see [Provider System](#5). For development and testing workflows, see [Testing and Development](#9).

---

## Overview

The Pydantic AI Gateway is deployed as a Cloudflare Worker that proxies AI API requests to multiple providers while providing cost tracking, spending limits, and observability. The setup process involves:

1. Installing dependencies and generating TypeScript types
2. Creating a configuration file that defines projects, users, API keys, and providers
3. Deploying the worker to Cloudflare with D1 database and KV store
4. Connecting AI client SDKs to your gateway endpoint

---

## Prerequisites

Before starting, ensure you have:

| Requirement | Purpose |
|------------|---------|
| **Cloudflare Account** | Free account at cloudflare.com for Workers, D1, and KV |
| **Node.js 18+** | Runtime for TypeScript development and build tools |
| **npm** | Package manager (included with Node.js) |
| **Wrangler CLI** | Cloudflare's Workers deployment tool |
| **AI Provider API Keys** | At least one provider key (OpenAI, Anthropic, Google, etc.) |

Sources: [CLAUDE.md:1-64]()

---

## Installation Steps

### 1. Clone and Install Dependencies

```bash
git clone https://github.com/pydantic/pydantic-ai-gateway
cd pydantic-ai-gateway
make install
```

The `make install` command installs npm dependencies for both the `gateway` and `deploy` workspaces, sets up Python dependencies for the VCR proxy tool, and configures pre-commit hooks.

### 2. Generate TypeScript Types

```bash
npm run typegen
```

This generates TypeScript type definitions from your Cloudflare bindings (D1, KV) defined in `wrangler.toml`. The types are written to `.wrangler/types/env.d.ts` and enable proper type checking for your configuration.

Sources: [CLAUDE.md:24-27]()

---

## Repository Structure

The gateway is organized as a monorepo with specialized workspaces:

```mermaid
graph TB
    Root["pydantic-ai-gateway<br/>(Repository Root)"]
    
    Gateway["gateway/<br/>@pydantic/ai-gateway<br/>(Core Library)"]
    GatewaySrc["gateway/src/<br/>gatewayFetch, apiKeyAuth,<br/>DefaultProviderProxy"]
    GatewayTest["gateway/test/<br/>Unit Tests"]
    
    Deploy["deploy/<br/>Cloudflare Workers<br/>(Deployment)"]
    DeployConfig["deploy/config.ts<br/>Config&lt;ProviderKeys&gt;"]
    DeployIndex["deploy/src/index.ts<br/>Worker Entry Point"]
    DeployWrangler["deploy/wrangler.toml<br/>D1, KV, Environment"]
    
    Examples["examples/<br/>Python Usage Examples"]
    ProxyVCR["proxy-vcr/<br/>Test Recording Proxy"]
    
    Root --> Gateway
    Root --> Deploy
    Root --> Examples
    Root --> ProxyVCR
    
    Gateway --> GatewaySrc
    Gateway --> GatewayTest
    
    Deploy --> DeployConfig
    Deploy --> DeployIndex
    Deploy --> DeployWrangler
```

**Workspace Roles:**

- **`gateway/`**: Core library that can be imported independently. Contains the `gatewayFetch` entry point, authentication logic, provider implementations, and database abstractions.
- **`deploy/`**: Cloudflare Workers wrapper that instantiates the gateway with your configuration, D1 database, and KV store.
- **`examples/`**: Python scripts demonstrating how to connect various AI SDKs to the gateway.
- **`proxy-vcr/`**: HTTP recording proxy used for deterministic integration tests.

Sources: [CLAUDE.md:11-21](), [deploy/example.config.ts:1-106](), [gateway/src/index.ts:1-95]()

---

## Configuration Architecture

The configuration system defines the organizational hierarchy and provider mappings at build time:

```mermaid
graph LR
    subgraph "Configuration File (deploy/config.ts)"
        Config["Config&lt;ProviderKeys&gt;"]
        Projects["projects: Record&lt;number, Project&gt;"]
        Providers["providers: Record&lt;ProviderKeys, ProviderConfig&gt;"]
        RoutingGroups["routingGroups?: Record&lt;string, RouteSpec[]&gt;"]
        ApiKeys["apiKeys: Record&lt;string, ApiKeyConfig&gt;"]
    end
    
    subgraph "Runtime Components"
        GatewayFetch["gatewayFetch()"]
        ApiKeyAuth["apiKeyAuth()"]
        KeysDbD1["KeysDbD1"]
        LimitDbD1["LimitDbD1"]
        ProviderProxy["DefaultProviderProxy"]
    end
    
    subgraph "Cloudflare Infrastructure"
        D1["D1 Database<br/>(limitsDB)"]
        KV["KV Store<br/>(KV)"]
    end
    
    Config --> Projects
    Config --> Providers
    Config --> RoutingGroups
    Config --> ApiKeys
    
    Projects --> ApiKeys
    ApiKeys --> Providers
    Providers --> RoutingGroups
    
    Config -.->|"build time"| GatewayFetch
    GatewayFetch --> ApiKeyAuth
    ApiKeyAuth --> KeysDbD1
    ApiKeyAuth --> LimitDbD1
    GatewayFetch --> ProviderProxy
    
    KeysDbD1 --> D1
    LimitDbD1 --> D1
    ApiKeyAuth --> KV
```

The configuration uses a three-tier hierarchy:
1. **Projects** - Top-level organizational unit with OpenTelemetry settings and spending limits
2. **Users** - Members of a project with their own spending limits
3. **API Keys** - Authentication credentials tied to a user/project with provider access control

Sources: [deploy/example.config.ts:14-106](), [gateway/src/index.ts:32-44]()

---

## Creating Your First Configuration

### 1. Generate an API Key Hash

The gateway uses `paig_` prefixed API keys. Generate your first key:

```bash
npm run generate-api-key
```

This outputs a hashed key string like `paig_1a2b3c4d5e6f...`. Copy this value - you'll use it in your config file.

### 2. Create Configuration File

Create `deploy/config.ts` with this minimal configuration:

```typescript
import { env } from 'cloudflare:workers'
import type { Config } from '@deploy/types'

type ProviderKeys = 'openai' | 'anthropic'

export const config: Config<ProviderKeys> = {
  projects: {
    1: {
      name: 'my-project',
      otel: {
        writeToken: env.LOGFIRE_TOKEN, // Optional: for observability
      },
      users: {
        2: {
          name: 'default-user',
          spendingLimitMonthly: 100, // $100/month limit
        },
      },
      spendingLimitMonthly: 500, // $500/month project limit
    },
  },
  providers: {
    openai: {
      providerId: 'openai',
      baseUrl: 'https://api.openai.com/v1',
      injectCost: true,
      credentials: env.OPENAI_API_KEY,
    },
    anthropic: {
      providerId: 'anthropic',
      baseUrl: 'https://api.anthropic.com',
      injectCost: true,
      credentials: env.ANTHROPIC_API_KEY,
    },
  },
  apiKeys: {
    'paig_1a2b3c4d5e6f...': { // Replace with your generated key
      id: 3,
      project: 1,
      user: 2,
      providers: ['openai', 'anthropic'],
      spendingLimitMonthly: 50, // $50/month key limit
    },
  },
}
```

**Configuration Elements:**

| Element | Description | Required |
|---------|-------------|----------|
| `projects` | Organizational units with OTel config and limits | Yes |
| `users` | Project members with individual spending limits | No |
| `providers` | AI provider configurations (baseUrl, credentials) | Yes |
| `apiKeys` | Authentication keys with provider access control | Yes |
| `routingGroups` | Load balancing and fallback groups | No |

Sources: [deploy/example.config.ts:14-106](), [deploy/test.config.ts:6-76]()

---

## Environment Variables

Set up your environment secrets in `deploy/.dev.vars` (local) and via Wrangler secrets (production):

```bash
# deploy/.dev.vars
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
LOGFIRE_TOKEN=pylf_...
```

For production deployment:

```bash
npx wrangler secret put OPENAI_API_KEY
npx wrangler secret put ANTHROPIC_API_KEY
npx wrangler secret put LOGFIRE_TOKEN
```

Sources: [deploy/example.config.ts:49-69]()

---

## Local Development

Run the gateway locally with Wrangler's development server:

```bash
cd deploy
npx wrangler dev
```

This starts a local server at `http://localhost:8787` with:
- Hot module reloading on code changes
- Local D1 database (SQLite)
- Local KV store simulation
- Full access to Cloudflare Workers APIs

**Testing the Local Gateway:**

```bash
curl http://localhost:8787/
# Returns ASCII art banner and gateway info

curl http://localhost:8787/openai/chat/completions \
  -H "Authorization: paig_1a2b3c4d5e6f..." \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4",
    "messages": [{"role": "user", "content": "Hello"}]
  }'
```

Sources: [gateway/src/index.ts:71-94](), [deploy/test/index.spec.ts:69-99]()

---

## Deploying to Production

### 1. Create Cloudflare Resources

Set up D1 database and KV namespace:

```bash
cd deploy

# Create D1 database
npx wrangler d1 create pydantic-ai-gateway-limits

# Create KV namespace
npx wrangler kv namespace create pydantic-ai-gateway-kv

# Apply database schema
npx wrangler d1 execute pydantic-ai-gateway-limits --file=../gateway/limits-schema.sql
```

### 2. Update wrangler.toml

Update `deploy/wrangler.toml` with your resource IDs:

```toml
[[d1_databases]]
binding = "limitsDB"
database_name = "pydantic-ai-gateway-limits"
database_id = "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"

[[kv_namespaces]]
binding = "KV"
id = "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

### 3. Deploy Worker

```bash
npx wrangler deploy
```

Your gateway is now live at `https://your-worker.your-subdomain.workers.dev`.

Sources: [deploy/test/index.spec.ts:1-100](), [gateway/src/index.ts:32-44]()

---

## Making Your First Request

### Request Flow Through Gateway

```mermaid
sequenceDiagram
    participant Client as "AI Client SDK<br/>(OpenAI, Anthropic)"
    participant Worker as "gatewayFetch()<br/>Cloudflare Worker"
    participant Auth as "apiKeyAuth()<br/>Authentication"
    participant KV as "KV Store<br/>Cache"
    participant D1 as "D1 Database<br/>Limits & Keys"
    participant Proxy as "DefaultProviderProxy<br/>Provider Logic"
    participant Provider as "AI Provider API<br/>(OpenAI, etc.)"
    
    Client->>Worker: "POST /openai/chat/completions<br/>Authorization: paig_xxx"
    Worker->>Auth: "Validate API key"
    Auth->>KV: "Check cache"
    
    alt "Cache hit"
        KV-->>Auth: "ApiKeyInfo"
    else "Cache miss"
        Auth->>D1: "Query keyStatus table"
        D1-->>Auth: "ApiKeyInfo"
        Auth->>KV: "Cache for 30 days"
    end
    
    Auth->>D1: "Check spending limits<br/>(key/user/project)"
    
    alt "Within limits"
        D1-->>Worker: "Authorized"
        Worker->>Proxy: "dispatch(request)"
        Proxy->>Provider: "Forward with provider credentials"
        Provider-->>Proxy: "Response + token usage"
        Proxy->>D1: "Record spend"
        Proxy-->>Client: "Response with cost estimate"
    else "Limit exceeded"
        D1-->>Worker: "403 Forbidden"
        Worker-->>Client: "Spending limit exceeded"
    end
```

Sources: [gateway/src/index.ts:46-69](), [gateway/src/auth.ts:8-60]()

---

## Example: OpenAI SDK Integration

### Python with OpenAI SDK

```python
from openai import OpenAI

client = OpenAI(
    api_key="paig_1a2b3c4d5e6f...",  # Your gateway API key
    base_url="https://your-worker.workers.dev/openai"
)

response = client.chat.completions.create(
    model="gpt-4",
    messages=[
        {"role": "user", "content": "What is 2+2?"}
    ]
)

print(response.choices[0].message.content)
# Cost estimate injected in response.usage if injectCost=true
print(response.usage)
```

### TypeScript with OpenAI SDK

```typescript
import OpenAI from 'openai';

const client = new OpenAI({
  apiKey: 'paig_1a2b3c4d5e6f...',
  baseURL: 'https://your-worker.workers.dev/openai'
});

const completion = await client.chat.completions.create({
  model: 'gpt-4',
  messages: [
    { role: 'user', content: 'What is 2+2?' }
  ]
});

console.log(completion.choices[0].message.content);
console.log(completion.usage); // Includes cost estimate
```

Sources: [deploy/test/index.spec.ts:69-99](), [deploy/example.config.ts:40-49]()

---

## Example: cURL Request

For testing or debugging, use cURL directly:

```bash
curl https://your-worker.workers.dev/openai/chat/completions \
  -H "Authorization: paig_1a2b3c4d5e6f..." \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4",
    "messages": [
      {"role": "user", "content": "Hello, world!"}
    ]
  }'
```

The response includes:
- Standard OpenAI API response format
- Token usage counts (input, output, cached)
- Cost estimate in USD (if `injectCost: true`)

Sources: [gateway/src/index.ts:71-94]()

---

## URL Path Structure

The gateway routes requests based on the URL path:

| Path Pattern | Provider | Example |
|--------------|----------|---------|
| `/openai/*` | Maps to `providers.openai` | `/openai/chat/completions` |
| `/anthropic/*` | Maps to `providers.anthropic` | `/anthropic/v1/messages` |
| `/google-vertex/*` | Maps to `providers.google-vertex` | `/google-vertex/models` |
| `/groq/*` | Maps to `providers.groq` | `/groq/openai/v1/chat/completions` |
| `/bedrock/*` | Maps to `providers.bedrock` | `/bedrock/model/anthropic.claude-3` |

The first path segment (e.g., `openai`) must match a key in your `config.providers` object. The gateway extracts this, looks up the provider configuration, and forwards the remaining path to the provider's `baseUrl`.

Sources: [deploy/example.config.ts:39-70](), [deploy/test.config.ts:24-61]()

---

## Verifying Your Setup

### 1. Check Gateway Health

```bash
curl https://your-worker.workers.dev/
```

Should return ASCII art banner with git SHA and GitHub link.

### 2. Test Authentication

```bash
# Valid key should proxy to provider
curl https://your-worker.workers.dev/openai/models \
  -H "Authorization: paig_1a2b3c4d5e6f..."

# Invalid key should return 401
curl https://your-worker.workers.dev/openai/models \
  -H "Authorization: invalid-key"
```

### 3. Verify Spending Tracking

Make a few requests, then check the D1 database:

```bash
npx wrangler d1 execute pydantic-ai-gateway-limits --command \
  "SELECT * FROM spend WHERE entityType='key' ORDER BY scopeInterval DESC LIMIT 5"
```

You should see spend records for your API key with different time scopes (daily, weekly, monthly, total).

Sources: [gateway/src/index.ts:71-94](), [deploy/test/index.spec.ts:54-99]()

---

## Next Steps

Now that your gateway is running:

1. **Add more providers** - See [Provider Configuration](#3.3) for OpenAI, Anthropic, Google Vertex, Groq, and Bedrock setup
2. **Configure routing groups** - See [Routing Groups](#3.4) for load balancing and failover
3. **Set up observability** - See [OpenTelemetry Integration](#7.1) for Logfire or other OTel backends
4. **Understand spending limits** - See [Rate Limiting and Spending Limits](#4.3) for multi-level limit enforcement
5. **Run tests** - See [Testing and Development](#9) for running the test suite and VCR proxy

Sources: [deploy/example.config.ts:1-106]()

---

## Troubleshooting

### "Unauthorized - Key not found"

- Verify your API key is correctly copied to `config.apiKeys`
- Ensure the key starts with `paig_`
- Check that `wrangler deploy` completed successfully

### "Unauthorized - Invalid provider"

- Verify the URL path matches a key in `config.providers`
- Check that your API key's `providers` array includes the provider you're trying to access
- Example: If calling `/openai/...`, ensure `'openai'` is in the key's `providers` list

### "403 Forbidden - Spending limit exceeded"

- Check your spending limits at key, user, and project levels
- Query the D1 database to see current spend: `SELECT * FROM spend WHERE entityId=<your-key-id>`
- Spending limits reset automatically based on the scope (daily at midnight, weekly on Monday, monthly on 1st)

### Provider Request Fails

- Verify your provider credentials are set correctly in environment variables
- Check the provider's `baseUrl` in your config matches the actual API endpoint
- Review Cloudflare Workers logs: `npx wrangler tail`

Sources: [gateway/src/auth.ts:8-128](), [deploy/test/index.spec.ts:54-67]()

---

