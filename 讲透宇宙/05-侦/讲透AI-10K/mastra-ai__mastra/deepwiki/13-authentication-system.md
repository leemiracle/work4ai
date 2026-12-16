<!-- source: DeepWiki mcp.deepwiki.com · repo mastra-ai/mastra · page 13 Authentication System · fetched 2026-11-19 -->

# Authentication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auth/studio/src/index.test.ts](auth/studio/src/index.test.ts)
- [auth/studio/src/index.ts](auth/studio/src/index.ts)
- [auth/studio/src/session-cookie-scope.test.ts](auth/studio/src/session-cookie-scope.test.ts)
- [docs/src/content/en/reference/server/register-api-route.mdx](docs/src/content/en/reference/server/register-api-route.mdx)
- [mastracode/factory-ui/src/ui/domains/auth/services/auth.ts](mastracode/factory-ui/src/ui/domains/auth/services/auth.ts)
- [mastracode/factory/src/auth-seam.test.ts](mastracode/factory/src/auth-seam.test.ts)
- [mastracode/factory/src/auth.test.ts](mastracode/factory/src/auth.test.ts)
- [mastracode/factory/src/auth.ts](mastracode/factory/src/auth.ts)
- [packages/_internals/auth/src/provider/index.ts](packages/_internals/auth/src/provider/index.ts)
- [packages/_internals/auth/src/session/index.ts](packages/_internals/auth/src/session/index.ts)
- [packages/core/src/server/auth.test.ts](packages/core/src/server/auth.test.ts)
- [packages/core/src/server/auth.ts](packages/core/src/server/auth.ts)
- [packages/core/src/server/composite-auth.ts](packages/core/src/server/composite-auth.ts)
- [packages/core/src/server/index.ts](packages/core/src/server/index.ts)
- [packages/core/src/server/server.test-d.ts](packages/core/src/server/server.test-d.ts)
- [packages/core/src/server/server.test.ts](packages/core/src/server/server.test.ts)
- [packages/core/src/server/types.ts](packages/core/src/server/types.ts)
- [packages/server/scripts/permission-generator.ts](packages/server/scripts/permission-generator.ts)
- [packages/server/src/server/auth/helpers.test.ts](packages/server/src/server/auth/helpers.test.ts)
- [packages/server/src/server/auth/helpers.ts](packages/server/src/server/auth/helpers.ts)
- [packages/server/src/server/handlers/auth.test.ts](packages/server/src/server/handlers/auth.test.ts)
- [packages/server/src/server/handlers/auth.ts](packages/server/src/server/handlers/auth.ts)
- [packages/server/src/server/handlers/get-public-origin.test.ts](packages/server/src/server/handlers/get-public-origin.test.ts)
- [server-adapters/express/src/__tests__/auth-middleware.test.ts](server-adapters/express/src/__tests__/auth-middleware.test.ts)
- [server-adapters/express/src/auth-middleware.ts](server-adapters/express/src/auth-middleware.ts)
- [server-adapters/fastify/src/__tests__/auth-middleware.test.ts](server-adapters/fastify/src/__tests__/auth-middleware.test.ts)
- [server-adapters/fastify/src/auth-middleware.ts](server-adapters/fastify/src/auth-middleware.ts)
- [server-adapters/hono/src/__tests__/auth-middleware.test.ts](server-adapters/hono/src/__tests__/auth-middleware.test.ts)
- [server-adapters/hono/src/auth-middleware.ts](server-adapters/hono/src/auth-middleware.ts)
- [server-adapters/koa/src/__tests__/auth-middleware.test.ts](server-adapters/koa/src/__tests__/auth-middleware.test.ts)
- [server-adapters/koa/src/auth-middleware.ts](server-adapters/koa/src/auth-middleware.ts)

</details>



The Mastra authentication system provides a comprehensive framework for securing AI agents, workflows, and API endpoints. It supports diverse authentication methods including token and credential-based auth, session management, Single Sign-On (SSO), and Role-Based Access Control (RBAC). Additionally, it enables fine-grained authorization with resource-level permission checks, facilitating safe multi-tenant operations for memory, threads, and execution contexts.

Authentication integrates deeply with the Mastra server middleware, providing customizable protection and authorization on specific API routes. A core component of this system is the `RequestContext`, which propagates security identities (like `resourceId` and `threadId`) throughout the agent and tool execution pipeline [docs/src/content/en/docs/server/request-context.mdx:10-16]().

This page serves as a high-level overview of Mastra's authentication concepts, architecture, and integrations. For detailed technical documentation, see the child pages:

- [Auth Provider Architecture](#13.1) — Details the base classes, interfaces, RBAC/FGA models, and server middleware integration.
- [Auth Provider Integrations](#13.2) — Documents supported auth provider packages (Auth0, Better Auth, Clerk, Supabase, WorkOS, Studio/Cloud auth, etc.), configuration patterns, and environment variables.

---

## Core Architecture

Mastra abstracts authentication through the `IMastraAuthProvider` interface [packages/_internals/auth/src/provider/index.ts:1](). The system leverages `RequestContext` to ensure that security-sensitive identifiers are protected from client-side hijacking by giving precedence to server-derived values.

### Authentication Flow Overview
1. **Request Interception**: The server middleware inspects incoming API requests.
2. **Token Verification**: The configured auth provider validates tokens or credentials using `authenticateToken` [packages/server/src/server/handlers/auth.test.ts:34](). The raw token can be stored in the context using reserved keys for downstream forwarding.
3. **Identity Injection**: On successful authentication, the server sets reserved keys in the `RequestContext`. Specifically, `resourceId` and `threadId` are used to lock execution to a specific tenant or conversation.
4. **Effective ID Resolution**: Handlers resolve the final ID, ensuring the server-set context value always overrides any client-provided body parameters [packages/server/src/server/auth/helpers.ts:18-22]().
5. **Ownership Validation**: The system validates that requested resources belong to the authenticated `resourceId`.

### Code Entity Mapping: Authentication & Context

```mermaid
graph TD
  subgraph "Natural Language Space"
    Auth_Provider["Auth Provider"]
    Security_Context["Security Context"]
    Identity_Locking["Identity Locking"]
    Resource_Ownership["Resource Ownership"]
  end

  subgraph "Code Entity Space"
    MastraAuthProvider["MastraAuthProvider"]
    RequestContext["RequestContext"]
    IMastraAuthProvider["IMastraAuthProvider"]
    CompositeAuth["CompositeAuth"]
    MASTRA_USER_KEY["MASTRA_USER_KEY"]
    MASTRA_RESOURCE_ID_KEY["MASTRA_RESOURCE_ID_KEY"]
    coreAuthMiddleware["coreAuthMiddleware"]
    registerApiRoute["registerApiRoute"]
  end

  Auth_Provider --> MastraAuthProvider
  Auth_Provider --> IMastraAuthProvider
  Auth_Provider --> CompositeAuth
  Security_Context --> RequestContext
  Security_Context --> MASTRA_USER_KEY
  Identity_Locking --> MASTRA_RESOURCE_ID_KEY
  Resource_Ownership --> coreAuthMiddleware
  Resource_Ownership --> registerApiRoute

  MastraAuthProvider -- "implements" --> IMastraAuthProvider
  CompositeAuth -- "aggregates" --> IMastraAuthProvider
  coreAuthMiddleware -- "sets" --> RequestContext
  registerApiRoute -- "uses" --> coreAuthMiddleware
```
**Sources:** [packages/_internals/auth/src/provider/index.ts:1](), [packages/core/src/server/composite-auth.ts:1](), [packages/server/src/server/auth/helpers.ts:18-22](), [packages/server/src/server/index.ts:136-151]()

---

## Server Integration & Security Utilities

Authentication enforcement is handled by the Mastra server layer, which uses specialized utilities to ensure that agentic operations remain within their authorized boundaries.

| Utility / Component | Package | Implementation Role |
| :--- | :--- | :--- |
| **`MastraAuthProvider`** | `@mastra/core` | Base class for all authentication providers [packages/_internals/auth/src/provider/index.ts:1](). |
| **`IMastraAuthProvider`** | `@mastra/core` | Interface defining the contract for authentication providers [packages/_internals/auth/src/provider/index.ts:1](). |
| **`CompositeAuth`** | `@mastra/core` | Aggregates multiple `IMastraAuthProvider` instances, allowing a request to be authenticated by any configured provider [packages/core/src/server/composite-auth.ts:1](). |
| **`RequestContext`** | `@mastra/core` | Type-safe registry for auth data propagated to Agents and Tools [docs/src/content/en/docs/server/request-context.mdx:10-16](). |
| **`Auth Handlers`** | `@mastra/server` | Hono-based endpoints for login, callback, and session management [packages/server/src/server/handlers/auth.ts:10-17](). |
| **`Auth Helpers`** | `@mastra/server` | Utilities for token parsing and session validation, including `isProtectedPath` and `canAccessPublicly` [packages/server/src/server/auth/helpers.ts:183-191](). |
| **`registerApiRoute`** | `@mastra/core` | Function to define custom API routes, including `requiresAuth` and `requiresPermission` options for RBAC/FGA [packages/core/src/server/index.ts:136-151](). |

### Security Validation Flow

```mermaid
sequenceDiagram
  participant Client
  participant Middleware as "Auth Middleware (coreAuthMiddleware)"
  participant RequestContext as "RequestContext"
  participant AuthProvider as "IMastraAuthProvider"
  participant RBACProvider as "IRBACProvider"
  participant FGAPROVIDER as "IFGAProvider"
  participant Handler as "Server Handler"

  Client->>Middleware: HTTP Request
  Middleware->>Middleware: Check if path is public (canAccessPublicly)
  alt Path is public
    Middleware->>Handler: Proceed (no auth needed)
  else Path is protected (isProtectedPath)
    Middleware->>Middleware: Extract Auth Token
    Middleware->>AuthProvider: authenticateToken(token, request)
    AuthProvider-->>Middleware: User Object (TUser) or null
    alt User authenticated
      Middleware->>RequestContext: set(MASTRA_USER_KEY, user)
      Middleware->>RequestContext: set(MASTRA_RESOURCE_ID_KEY, mapUserToResourceId(user))
      Middleware->>Middleware: Check route-specific permissions (requiresPermission)
      alt Route requires RBAC permission
        Middleware->>RBACProvider: checkPermission(user, permission)
        RBACProvider-->>Middleware: true/false
      end
      alt Route requires FGA check
        Middleware->>FGAPROVIDER: check(user, object, relation)
        FGAPROVIDER-->>Middleware: true/false
      end
      Middleware->>Handler: Proceed to Agent/Workflow
      Handler->>RequestContext: get(MASTRA_USER_KEY), get(MASTRA_RESOURCE_ID_KEY)
      Note over Handler: Context values used for DB queries and resource scoping
      Handler-->>Client: Authorized Response
    else User not authenticated or not authorized
      Middleware-->>Client: 401 Unauthorized / 403 Forbidden
    end
  end
```
**Sources:** [packages/server/src/server/auth/helpers.ts:183-191](), [packages/server/src/server/handlers/auth.ts:10-17](), [packages/core/src/server/composite-auth.ts:1](), [packages/_internals/auth/src/provider/index.ts:1]()

---

## Subsystems and Details

### Auth Provider Architecture
The Mastra authentication framework centers on the `MastraAuthProvider` base class [packages/_internals/auth/src/provider/index.ts:1](). This abstract class provides the foundational methods for `authenticateToken` and `authorizeUser`. The system supports multi-tenant isolation by requiring a resolvable resource ID for memory operations via the `mapUserToResourceId` method. It also supports fine-grained access control (FGA) and RBAC through the `RequestContext` propagation into tools and agents. The `ISessionProvider` interface defines methods for session management, including `getSessionIdFromRequest`, `getSessionHeaders`, and `getClearSessionHeaders`.

For detailed coverage, see the child page [Auth Provider Architecture](#13.1).

### Auth Provider Integrations
Mastra supports a rich ecosystem of authentication providers, including self-hosted options like Better Auth. The `MastraAuthStudio` provider is specifically designed for Mastra Studio deployed instances, proxying authentication through the shared API and handling session cookies with host-only scoping for enhanced security [auth/studio/src/index.ts:161-162]().

Available integrations include:
- **Better Auth**: Self-hosted auth with Kysely support.
- **SaaS Providers**: Auth0, Clerk, Firebase, Google, Okta, Supabase, and WorkOS.
- **Neon**: Database-backed auth states.
- **Cloud/Studio**: Native authentication for Mastra Cloud and Studio.

Details on configuration patterns and environment variables for each provider are documented in the child page [Auth Provider Integrations](#13.2).

---

## RequestContext and Security
The `RequestContext` class is the primary vehicle for security context propagation [docs/src/content/en/docs/server/request-context.mdx:10-16](). When defining agents or tools, the schema allows for strict typing of the authentication and tenant data available during execution. This ensures that an agent cannot access memory threads or files belonging to a different `resourceId` unless explicitly permitted by the security policy.

**Sources:** [docs/src/content/en/docs/server/request-context.mdx:10-16](), [auth/studio/src/index.ts:161-162](), [packages/_internals/auth/src/provider/index.ts:1]()

---

