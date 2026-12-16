<!-- source: DeepWiki mcp.deepwiki.com · repo transitive-bullshit/agentic · page 4 Publishing Tools · fetched 2026-11-19 -->

# Publishing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/api-v1/deployments/create-deployment.ts](apps/api/src/api-v1/deployments/create-deployment.ts)
- [apps/api/src/api-v1/projects/create-project.ts](apps/api/src/api-v1/projects/create-project.ts)
- [apps/api/src/api-v1/projects/update-project.ts](apps/api/src/api-v1/projects/update-project.ts)
- [apps/api/src/lib/deployments/normalize-deployment-version.ts](apps/api/src/lib/deployments/normalize-deployment-version.ts)
- [apps/api/src/lib/deployments/publish-deployment.ts](apps/api/src/lib/deployments/publish-deployment.ts)
- [docs/contact.mdx](docs/contact.mdx)
- [docs/media/example-usage.png](docs/media/example-usage.png)
- [docs/publishing/config/auth.mdx](docs/publishing/config/auth.mdx)
- [docs/publishing/config/caching.mdx](docs/publishing/config/caching.mdx)
- [docs/publishing/config/rate-limits.mdx](docs/publishing/config/rate-limits.mdx)
- [docs/publishing/config/tool-config.mdx](docs/publishing/config/tool-config.mdx)
- [docs/publishing/guides/existing-mcp-server.mdx](docs/publishing/guides/existing-mcp-server.mdx)
- [docs/publishing/guides/existing-openapi-service.mdx](docs/publishing/guides/existing-openapi-service.mdx)
- [docs/publishing/guides/py-fastmcp.mdx](docs/publishing/guides/py-fastmcp.mdx)
- [docs/publishing/guides/ts-fastmcp.mdx](docs/publishing/guides/ts-fastmcp.mdx)
- [docs/publishing/guides/ts-mcp-hono.mdx](docs/publishing/guides/ts-mcp-hono.mdx)
- [docs/publishing/guides/ts-openapi-hono.mdx](docs/publishing/guides/ts-openapi-hono.mdx)
- [docs/publishing/origin/index.mdx](docs/publishing/origin/index.mdx)

</details>



This guide covers the publishing system for deploying and monetizing LLM tools on the Agentic platform. It explains the core architecture, configuration system, and deployment workflow that enables developers to publish MCP servers and OpenAPI services as hosted, metered products.

For step-by-step implementation guides, see [Getting Started](#4.1), [MCP Server Development](#4.3), and [OpenAPI Service Development](#4.4). For billing configuration, see [Pricing and Billing](#4.5). For consuming published tools, see [Consuming Tools](#5).

## Publishing System Overview

The Agentic publishing system transforms standalone MCP servers and OpenAPI services into hosted, monetized products. Publishers use the `@agentic/cli` to deploy their tools, which are then proxied through Agentic's MCP Gateway with automatic billing, rate limiting, caching, and usage tracking.

The system supports two primary origin server types:
- **MCP Servers**: Tools implementing the Model Context Protocol with Streamable HTTP transport
- **OpenAPI Services**: REST APIs with OpenAPI 3.x specifications

## Core Publishing Workflow

```mermaid
sequenceDiagram
    participant P as "Publisher"
    participant CLI as "@agentic/cli"
    participant API as "Hono API Server"
    participant DB as "PostgreSQL"
    participant Gateway as "MCP Gateway"
    participant Consumer as "Tool Consumer"

    Note over P,Consumer: Publishing Phase
    P->>CLI: "agentic login"
    CLI->>API: "POST /auth/login"
    
    P->>CLI: "agentic deploy"
    CLI->>API: "POST /api/v1/deployments"
    API->>API: "resolveAgenticProjectConfig()"
    API->>DB: "Create project & deployment"
    API->>CLI: "Deployment created with hash"
    
    P->>CLI: "agentic publish --version 1.0.0"
    CLI->>API: "PUT /api/v1/deployments/{id}/publish"
    API->>API: "publishDeployment()"
    API->>DB: "Mark deployment as published"
    
    Note over P,Consumer: Consumption Phase
    Consumer->>Gateway: "Tool call via MCP/HTTP"
    Gateway->>API: "Validate consumer & pricing"
    Gateway->>P: "Forward to origin server"
    P->>Gateway: "Tool response"
    Gateway->>Consumer: "Response with usage metadata"
```

Sources: [apps/api/src/api-v1/deployments/create-deployment.ts:1-201](), [apps/api/src/lib/deployments/publish-deployment.ts:1-72](), [docs/publishing/guides/existing-mcp-server.mdx:125-145]()

## Configuration System

Publishers configure their tools using `agentic.config.ts` files with the `defineConfig` function from `@agentic/platform`. The configuration system validates and resolves project settings including origin server details, pricing plans, tool configurations, and gateway behavior.

### Configuration Resolution Flow

```mermaid
graph TD
    Config["agentic.config.ts"] --> Resolve["resolveAgenticProjectConfig()"]
    Resolve --> Validate["Validate origin specs"]
    Validate --> Upload["uploadFileUrlToStorage()"]
    Upload --> Tools["Extract tool definitions"]
    Tools --> Pricing["Apply pricing plans"]
    Pricing --> Store["Store in deployments table"]
    
    Validate --> MCP["MCP Server Validation"]
    Validate --> OpenAPI["OpenAPI Spec Validation"]
    
    MCP --> MCPTools["Extract MCP tools"]
    OpenAPI --> APITools["Extract operationId tools"]
    
    MCPTools --> Tools
    APITools --> Tools
```

Sources: [apps/api/src/api-v1/deployments/create-deployment.ts:148-162](), [docs/publishing/guides/existing-openapi-service.mdx:88-102]()

## Deployment Architecture

The publishing system creates immutable deployments that are proxied through the MCP Gateway. Each deployment receives a unique identifier with format `@namespace/project@hash` and can be promoted to published status with semantic versioning.

### Deployment Entity Relationships

```mermaid
erDiagram
    projects ||--o{ deployments : "has many"
    deployments ||--o| deployments : "lastPublishedDeployment"
    users ||--o{ projects : "owns"
    teams ||--o{ projects : "owns"
    
    projects {
        string identifier "e.g. @username/project"
        string namespace "@username or @team"
        string slug "project-name"
        boolean private "visibility flag"
        string _secret "gateway auth secret"
    }
    
    deployments {
        string identifier "e.g. @username/project@hash"
        string hash "8-char deployment hash"
        boolean published "publication status"
        string version "semver when published"
        json tools "extracted tool definitions"
        json pricingPlans "billing configuration"
    }
```

Sources: [apps/api/src/api-v1/deployments/create-deployment.ts:69-130](), [apps/api/src/api-v1/projects/create-project.ts:55-87]()

## Publishing vs Deployment

The system distinguishes between **deployments** (immutable previews) and **published products** (versioned releases):

- **`agentic deploy`**: Creates immutable preview deployments for testing via `createDeploymentQuerySchema`
- **`agentic publish`**: Promotes deployments to published status with semantic versioning via `publishDeployment()`

The `normalizeDeploymentVersion()` function enforces semantic versioning constraints, ensuring new versions are greater than the current published version.

### Version Management

```mermaid
stateDiagram-v2
    [*] --> Draft : "agentic deploy"
    Draft --> Published : "agentic publish --version X.Y.Z"
    Published --> Draft : "agentic deploy (new hash)"
    Draft --> Draft : "agentic deploy (same config)"
    
    state Draft {
        [*] --> Testing
        Testing --> Ready
    }
    
    state Published {
        [*] --> Live
        Live --> Monetized
    }
```

Sources: [apps/api/src/lib/deployments/publish-deployment.ts:28-37](), [apps/api/src/lib/deployments/normalize-deployment-version.ts:6-32]()

## Origin Server Integration

The publishing system supports two origin server types through adapter configurations:

### MCP Server Origins
- Must support Streamable HTTP transport
- Require `https` URLs for production
- Tools extracted from MCP server capabilities
- Example: `{ type: 'mcp', url: 'https://example.com/mcp' }`

### OpenAPI Service Origins  
- Must provide OpenAPI 3.x specifications
- Tools extracted from `operationId` fields
- Support both local specs and remote URLs
- Example: `{ type: 'openapi', url: 'https://api.example.com', spec: './openapi.json' }`

The `resolveAgenticProjectConfig()` function handles validation and tool extraction for both origin types, creating normalized tool definitions for the MCP Gateway.

Sources: [docs/publishing/guides/existing-mcp-server.mdx:88-101](), [docs/publishing/guides/existing-openapi-service.mdx:90-102](), [docs/publishing/origin/index.mdx:20-59]()

## Gateway Integration

Published tools are automatically deployed to the MCP Gateway at predictable URLs:
- **MCP Endpoint**: `https://gateway.agentic.so/@namespace/project@hash/mcp`  
- **HTTP Endpoint**: `https://gateway.agentic.so/@namespace/project@hash`
- **Admin Dashboard**: `https://agentic.so/app/projects/@namespace/project/deployments/hash`

The gateway handles authentication, rate limiting, caching, usage tracking, and billing integration automatically based on the deployment's configuration.

Sources: [docs/publishing/guides/existing-mcp-server.mdx:291-302](), [apps/api/src/api-v1/deployments/create-deployment.ts:184-200]()

---

