<!-- source: DeepWiki mcp.deepwiki.com · repo simstudioai/sim · page 2 Architecture · fetched 2026-11-13 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/companion-pr-check.yml](.github/workflows/companion-pr-check.yml)
- [.github/workflows/docs-embeddings.yml](.github/workflows/docs-embeddings.yml)
- [.github/workflows/migrations.yml](.github/workflows/migrations.yml)
- [.github/workflows/publish-cli.yml](.github/workflows/publish-cli.yml)
- [.github/workflows/publish-python-sdk.yml](.github/workflows/publish-python-sdk.yml)
- [.github/workflows/publish-ts-sdk.yml](.github/workflows/publish-ts-sdk.yml)
- [.github/workflows/test-build.yml](.github/workflows/test-build.yml)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/sim/app/api/workflows/[id]/execute/route.test.ts](apps/sim/app/api/workflows/[id]/execute/route.test.ts)
- [apps/sim/app/api/workflows/[id]/log/route.ts](apps/sim/app/api/workflows/[id]/log/route.ts)
- [apps/sim/app/oauth-error/page.tsx](apps/sim/app/oauth-error/page.tsx)
- [apps/sim/lib/auth/auth.ts](apps/sim/lib/auth/auth.ts)
- [apps/sim/lib/auth/connectors/providers.ts](apps/sim/lib/auth/connectors/providers.ts)
- [apps/sim/lib/auth/constants.test.ts](apps/sim/lib/auth/constants.test.ts)
- [apps/sim/lib/auth/constants.ts](apps/sim/lib/auth/constants.ts)
- [apps/sim/lib/logs/execution/completion-ledger-order.integration.ts](apps/sim/lib/logs/execution/completion-ledger-order.integration.ts)
- [apps/sim/lib/logs/execution/logger.test.ts](apps/sim/lib/logs/execution/logger.test.ts)
- [apps/sim/lib/logs/execution/logger.ts](apps/sim/lib/logs/execution/logger.ts)
- [apps/sim/lib/logs/execution/logging-session.test.ts](apps/sim/lib/logs/execution/logging-session.test.ts)
- [apps/sim/lib/logs/execution/logging-session.ts](apps/sim/lib/logs/execution/logging-session.ts)
- [apps/sim/lib/logs/types.ts](apps/sim/lib/logs/types.ts)
- [apps/sim/lib/oauth/microsoft.test.ts](apps/sim/lib/oauth/microsoft.test.ts)
- [apps/sim/lib/oauth/microsoft.ts](apps/sim/lib/oauth/microsoft.ts)
- [apps/sim/lib/oauth/oauth.test.ts](apps/sim/lib/oauth/oauth.test.ts)
- [apps/sim/lib/oauth/oauth.ts](apps/sim/lib/oauth/oauth.ts)
- [apps/sim/lib/oauth/types.ts](apps/sim/lib/oauth/types.ts)
- [apps/sim/lib/oauth/utils.ts](apps/sim/lib/oauth/utils.ts)
- [apps/sim/next.config.ts](apps/sim/next.config.ts)
- [apps/sim/package.json](apps/sim/package.json)
- [bun.lock](bun.lock)
- [bunfig.toml](bunfig.toml)
- [docker/app.Dockerfile](docker/app.Dockerfile)
- [docker/db.Dockerfile](docker/db.Dockerfile)
- [docker/realtime.Dockerfile](docker/realtime.Dockerfile)
- [package.json](package.json)
- [packages/db/migrations/meta/_journal.json](packages/db/migrations/meta/_journal.json)
- [packages/db/schema.ts](packages/db/schema.ts)
- [packages/emcn/package.json](packages/emcn/package.json)
- [packages/logger/package.json](packages/logger/package.json)
- [packages/sim-setup/package.json](packages/sim-setup/package.json)
- [packages/testing/package.json](packages/testing/package.json)
- [packages/testing/src/mocks/schema.mock.ts](packages/testing/src/mocks/schema.mock.ts)
- [scripts/check-api-validation-contracts.ts](scripts/check-api-validation-contracts.ts)
- [scripts/check-native-typecheck.ts](scripts/check-native-typecheck.ts)

</details>



This page provides a comprehensive high-level overview of the Sim platform architecture, detailing how major system components interact across the monorepo, data, state, real-time, API, authentication, and security layers. 

As a PARENT page, this document summarizes high-level boundaries and control flows. For deep technical specifications, refer to the child pages:
- [Monorepo Structure](#2.1) — Bun workspace structure, apps vs packages organization, and shared dependencies.
- [Database Schema](#2.2) — PostgreSQL schema using Drizzle ORM, key tables, and migration metadata.
- [Real-time Collaboration System](#2.3) — Socket.io-based collaboration architecture, operation queue pattern, and conflict resolution.
- [State Management Architecture](#2.4) — Zustand-based multi-store architecture: `WorkflowRegistry`, `WorkflowStore`, `SubBlockStore`, and operation queues.
- [API Layer](#2.5) — Overview of Next.js API route structure, contracts, validation, and request/response handling.
- [Authentication & Authorization](#2.6) — Better Auth integration, session management, workspace permissions, and role-based access control.
- [Security & CSP Configuration](#2.7) — CSP setup, SSRF protection, pinned fetch, input validation, and security best practices.

---

## 2.1 Monorepo Structure

The Sim codebase is organized as a Turborepo-managed monorepo utilizing Bun workspaces [`package.json:7-10`]() and `apps/sim/package.json:1-10`. The repository separates standalone applications under `apps/` (such as the main Next.js web application `@sim/app` [`apps/sim/package.json:1-3`]() and the Socket.io collaboration server `@sim/realtime`) from shared functional packages under `packages/` (such as database definitions `@sim/db` and security utilities `@sim/security`).

Diagram: Monorepo and Package Organization
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Monorepo & Package Organization"]
        RootWorkspace["Workspace Root Configuration"]
        MainApp["Main Web Application (@sim/app)"]
        RealtimeServer["Realtime Collaboration Server (@sim/realtime)"]
        DatabasePackage["Database Schema Package (@sim/db)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RootPkgJson["package.json"]
        SimPkgJson["apps/sim/package.json"]
        RealtimePkgDir["apps/realtime/"]
        DbPackageDir["packages/db/"]
    end

    RootWorkspace --> RootPkgJson
    MainApp --> SimPkgJson
    RealtimeServer --> RealtimePkgDir
    DatabasePackage --> DbPackageDir
```

The codebase also includes other apps such as the Electron desktop app under `apps/desktop` and docs site under `apps/docs`. Shared utility and feature-specific packages, like `@sim/logger`, `@sim/workflow-renderer`, and `@sim/security`, are maintained in the `packages/` directory and imported across apps.

For detailed workspace topology, script orchestration, and dependency rules, see [Monorepo Structure](#2.1).

Sources: `package.json:7-10`, `apps/sim/package.json:1-10`

---

## 2.2 Database Schema

Sim relies on PostgreSQL enhanced with `pgvector` for vector embedding storage and full-text search capabilities [.github/workflows/test-build.yml:32-37](). The data layer is defined primarily using Drizzle ORM [`packages/db/schema.ts:1-27`]() and tracked through sequential migration metadata [`packages/db/migrations/meta/_journal.json:1-11`]. Core relational entities encompass users, sessions, accounts, organizations, workflows, and execution logs [`packages/db/schema.ts:71-153`].

Diagram: Data Layer Components and Code Artifacts
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Data Layer Components"]
        ORMDefinitions["Drizzle ORM Schema Definitions"]
        MigrationMetadata["Migration Metadata Journal"]
        PostgreSQLDatabase["PostgreSQL with pgvector extension"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SchemaTs["packages/db/schema.ts"]
        JournalJson["packages/db/migrations/meta/_journal.json"]
        WorkflowTable["workflow, user, session, account tables defined in schema.ts"]
        CIWorkflow[".github/workflows/test-build.yml"]
    end

    ORMDefinitions --> SchemaTs
    MigrationMetadata --> JournalJson
    PostgreSQLDatabase --> CIWorkflow
    SchemaTs --> WorkflowTable
```

The Drizzle schema uses typed PostgreSQL columns with extensions for vector and full-text search types. Migration journals track applied schema versions ensuring reliable schema evolution and version control.

For complete table definitions, relations, and migration execution strategies, see [Database Schema](#2.2).

Sources: `packages/db/schema.ts:1-27`, `packages/db/migrations/meta/_journal.json:1-11`, `.github/workflows/test-build.yml:32-37`, `packages/db/schema.ts:71-153`

---

## 2.3 Real-time Collaboration System

Real-time multi-user collaboration is provided by an independent Socket.io server implemented in `apps/realtime` [`apps/sim/package.json:130-160`]. This server manages live collaborative editing through an operation queue pattern, handling user edits, cursor states, and broadcasting state changes efficiently. It uses Redis as an adapter to enable horizontal scaling and session management.

Diagram: Real-time Collaboration Server and Integration
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Real-time Collaboration Features"]
        SocketIoServer["Socket.io Server"]
        OperationQueue["Operation Queue Pattern"]
        RedisAdapter["Redis Adapter for scaling"]
        EventSync["Workspace Event Sync"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RealtimeApp["apps/realtime/"]
        SocketIoLib["socket.io"]
        RedisLib["redis"]
        YjsProtocols["yjs and y-protocols for CRDTs"]
        OperationQueueImpl["Operation queue implementation in RealtimeApp"]
    end

    SocketIoServer --> RealtimeApp
    OperationQueue --> OperationQueueImpl
    RedisAdapter --> RedisLib
    EventSync --> SocketIoLib
    EventSync --> YjsProtocols
```

This system interfaces with the frontend clients and state management layer to propagate collaborative changes and maintain consistency across user sessions.

For deeper architectural details regarding the operation queue pattern and conflict resolution, see [Real-time Collaboration System](#2.3).

Sources: `apps/sim/package.json:130-160`

---

## 2.4 State Management Architecture

The frontend application manages client-side state using a multi-store Zustand architecture defined within the main app `apps/sim` [`apps/sim/package.json:1-12`]. State is divided into specialized stores to isolate concerns and optimize UI rendering:

- `WorkflowRegistry` manages metadata and keeps track of active workflows within the workspace.
- `WorkflowStore` holds the directed graph (nodes and edges) representing workflows.
- `SubBlockStore` manages subcomponent state within workflow blocks.
- An operation queue processes state mutations serially and consistently.

Diagram: Client-side State Management Stores
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Client-side State Components"]
        WorkflowMetadata["WorkflowRegistry Store"]
        WorkflowGraph["WorkflowStore (nodes & edges)"]
        SubBlockDetails["SubBlockStore"]
        OperationQueue["Operation Queue for actions"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ZustandStores["Zustand-based stores"]
        WorkflowRegistryTs["apps/sim/lib/state/workflow-registry.ts"]
        WorkflowStoreTs["apps/sim/lib/state/workflow-store.ts"]
        SubBlockStoreTs["apps/sim/lib/state/sub-block-store.ts"]
        OperationQueueImpl["Operation queue implementation"]
    end

    WorkflowMetadata --> WorkflowRegistryTs
    WorkflowGraph --> WorkflowStoreTs
    SubBlockDetails --> SubBlockStoreTs
    OperationQueue --> OperationQueueImpl
```

This architecture enables reactive updates, fine-grained subscription to changes, and smooth collaboration with the real-time system.

For complete store specifications and operation lifecycles, see [State Management Architecture](#2.4).

Sources: `apps/sim/package.json:1-12`

---

## 2.5 API Layer

Sim's API layer is implemented using Next.js App Router's route handlers under `apps/sim/app/api/` with strict contract validation enforced by custom middleware [`scripts/check-api-validation-contracts.ts:5-7`]. The API routes parse incoming requests, validate inputs against schemas, and handle errors consistently before invoking business logic services.

Diagram: API Layer Contract and Components
```mermaid
graph TB
    subgraph NaturalLanguageSpace["API Layer"]
        NextApiRoutes["Next.js API app router"]
        RequestValidation["Validation & Parsing Middleware"]
        ErrorHandling["API Error Handling & Response"]
        BusinessLogic["Domain Logic & Service Layer"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ApiRouters["apps/sim/app/api/..."]
        ValidationScripts["scripts/check-api-validation-contracts.ts"]
        Middleware["Middleware layers for validation & errors"]
        ServiceCalls["packages/ and apps/sim/lib/"]
    end

    NextApiRoutes --> ApiRouters
    RequestValidation --> Middleware
    ErrorHandling --> Middleware
    BusinessLogic --> ServiceCalls
    ApiRouters --> Middleware
    ApiRouters --> ServiceCalls
```

This layered design ensures robust APIs with clear request/response contracts and error semantics.

For detailed endpoint contracts, request validation policies, and response formats, see [API Layer](#2.5).

Sources: `scripts/check-api-validation-contracts.ts:5-7`

---

## 2.6 Authentication & Authorization

Authentication and authorization are integrated via the Better Auth framework in the Next.js app [`apps/sim/lib/auth/auth.ts:1-27`]. This layer supports identity verification, OAuth flows, session lifecycle handling, and organization-level role-based access control (RBAC). It manages user sessions, cookies, authentication middleware, and permissions enforcement according to workspace membership and roles.

Diagram: Authentication & Authorization Subsystem
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Authentication Subsystem"]
        BetterAuthCore["Better Auth core configuration & plugins"]
        SessionMgmt["Session management & cookies"]
        OAuthFlows["OAuth provider integration & callback"]
        OrganizationRBAC["Organization membership & role-based access control"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        AuthModule["apps/sim/lib/auth/auth.ts"]
        UserTable["packages/db/schema.ts"]
        SessionTable["packages/db/schema.ts"]
        OAuthProviders["OAuth configuration & client code"]
    end

    BetterAuthCore --> AuthModule
    SessionMgmt --> SessionTable
    OAuthFlows --> OAuthProviders
    OrganizationRBAC --> UserTable
```

This subsystem also integrates with billing rules, enterprise SSO (Better Auth's SSO plugin), token issuance, and permission guards to secure all access points.

For session expiration rules, credential handling, and permission enforcement, see [Authentication & Authorization](#2.6).

Sources: `apps/sim/lib/auth/auth.ts:1-27`, `packages/db/schema.ts:71-153`

---

## 2.7 Security & CSP Configuration

Sim adopts a comprehensive security model including runtime-generated Content Security Policy (CSP) headers, SSRF protections, pinned fetch tokens, and rigorous validation of all external inputs [`apps/sim/next.config.ts:5-9`]. The Next.js configuration controls allowed image domains, CSP policy generation, and external package whitelisting to mitigate injection risks and supply chain threats.

Diagram: Security Configuration Overview
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Security and CSP Enforcement"]
        CSPConfiguration["Dynamic CSP header generation"]
        SSRFProtection["Server-Side Request Forgery protections"]
        InputValidation["Input sanitation & validation"]
        SecureHeaders["Secure HTTP headers & Content Policies"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        NextConfigTs["apps/sim/next.config.ts"]
        CSPPolicyFunctions["apps/sim/lib/core/security/csp.ts"]
        EnvFlags["apps/sim/lib/core/config/env-flags.ts"]
        InputValidators["apps/sim/lib/core/security/input-validation.ts"]
    end

    CSPConfiguration --> CSPPolicyFunctions
    SSRFProtection --> NextConfigTs
    InputValidation --> InputValidators
    SecureHeaders --> NextConfigTs
```

These measures help isolate untrusted content, restrict resource access, and enforce best practices to secure the runtime environment.

For configuration values, CSP rule definitions, and security compliance guidelines, see [Security & CSP Configuration](#2.7).

Sources: `apps/sim/next.config.ts:5-9`

---

