<!-- source: DeepWiki mcp.deepwiki.com · repo LibreChat-AI/LibreChat · page 8 Shared Packages & Data Layer · fetched 2026-11-19 -->

# Shared Packages & Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [Dockerfile](Dockerfile)
- [Dockerfile.multi](Dockerfile.multi)
- [api/package.json](api/package.json)
- [api/server/routes/admin/roles.js](api/server/routes/admin/roles.js)
- [bun.lock](bun.lock)
- [client/jest.config.cjs](client/jest.config.cjs)
- [client/package.json](client/package.json)
- [e2e/jestSetup.js](e2e/jestSetup.js)
- [e2e/specs/mock/scenarios/role-delete-identity.spec.ts](e2e/specs/mock/scenarios/role-delete-identity.spec.ts)
- [helm/librechat/Chart.yaml](helm/librechat/Chart.yaml)
- [librechat.example.yaml](librechat.example.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/api/package.json](packages/api/package.json)
- [packages/api/src/admin/roles.spec.ts](packages/api/src/admin/roles.spec.ts)
- [packages/api/src/admin/roles.ts](packages/api/src/admin/roles.ts)
- [packages/client/package.json](packages/client/package.json)
- [packages/data-provider/package.json](packages/data-provider/package.json)
- [packages/data-provider/src/config.spec.ts](packages/data-provider/src/config.spec.ts)
- [packages/data-provider/src/config.ts](packages/data-provider/src/config.ts)
- [packages/data-schemas/package.json](packages/data-schemas/package.json)
- [packages/data-schemas/src/index.ts](packages/data-schemas/src/index.ts)
- [packages/data-schemas/src/methods/index.ts](packages/data-schemas/src/methods/index.ts)
- [packages/data-schemas/src/methods/role.methods.spec.ts](packages/data-schemas/src/methods/role.methods.spec.ts)
- [packages/data-schemas/src/methods/role.ts](packages/data-schemas/src/methods/role.ts)

</details>



## Purpose and Scope
This page provides a high-level architectural overview of the shared packages and data layer in LibreChat. The monorepo organizes shared logic, type definitions, validation schemas, and database models into distinct packages under `packages/` [package.json:9-13](). 

The core boundaries separate client-side data orchestration and configuration (`librechat-data-provider`) from server-side persistence models and database schemas (`@librechat/data-schemas`) [packages/data-provider/package.json:1-20](). For comprehensive technical details on individual subsystems, refer to the child pages:
- [data-schemas: Mongoose Models & Methods](#8.1)
- [data-provider: Types, Config Schemas & API Client](#8.2)

Sources: [package.json:9-13](), [packages/data-provider/package.json:1-20](), [api/package.json:50-70]()

---

## Package Architecture & Boundaries

LibreChat enforces strict modular boundaries across its monorepo packages to ensure that frontend components, API clients, and backend services share consistent typings, validation rules, and persistence layers.

Title: "Package Dependencies & Data Flow"
```mermaid
graph TD
    UI["Frontend Client (@librechat/frontend)"] -->|Imports hooks & types| DP["Data Provider (librechat-data-provider)"]
    DP -->|HTTP / Axios requests| API["Backend Server (@librechat/backend)"]
    API -->|Validates & persists via| DS["Data Schemas (@librechat/data-schemas)"]
    DS -->|Mongoose ODM| DB["MongoDB Database"]
```

Sources: [package.json:9-13](), [packages/data-provider/package.json:1-20](), [api/package.json:50-70]()

Title: "Data Layer Entity to Code Mapping"
```mermaid
graph LR
    Models["Mongoose Models Factory"] -->|Defined in| CM["createModels() in packages/data-schemas/src/models/index.ts"]
    Schemas["Database Schemas"] -->|Exported via| SI["packages/data-schemas/src/schema/index.ts"]
    Methods["Business Methods Layer"] -->|Created via| MX["createMethods() in packages/data-schemas/src/methods/index.ts"]
    TenantMigrations["Tenant Index Migration"] -->|Executed via| TM["migrateTenantIndexes() in packages/data-schemas/src/migrations/tenantIndexes.ts"]
```

Sources: [packages/data-schemas/src/models/index.ts](), [packages/data-schemas/src/schema/index.ts](), [packages/data-schemas/src/migrations/tenantIndexes.ts]()

Title: "Data Provider Configuration & Client Mapping"
```mermaid
graph LR
    ConfigSchema["Zod Config Validation Schemas"] -->|Implemented in| CFG["config.ts in packages/data-provider/src/config.ts"]
    EndpointDefinitions["Model Endpoints"] -->|Typed via| SCH["schemas.ts in packages/data-provider/src/schemas.ts"]
    ReactQueryService["API Client & Hooks"] -->|Managed in| RQ["react-query-service.ts in packages/data-provider/src/react-query/"]
```

Sources: [packages/data-provider/src/config.ts:1-42](), [packages/data-provider/src/schemas.ts]()

---

## 8.1. data-schemas: Mongoose Models & Methods

The `@librechat/data-schemas` package handles database definition, Mongoose model creation via `createModels()`, schema methods, and search index synchronization [packages/data-schemas/package.json:1-30](). It defines the structural layout for core entities including users, conversations, messages, agents, roles, and shared links [packages/data-schemas/package.json:1-30]().

For detailed documentation on models, methods, plugins, and MeiliSearch index synchronization, see [data-schemas: Mongoose Models & Methods](#8.1).

Sources: [packages/data-schemas/package.json:1-30]()

---

## 8.2. data-provider: Types, Config Schemas & API Client

The `librechat-data-provider` package provides shared TypeScript interfaces, Zod configuration parsing schemas [packages/data-provider/src/config.ts:1-42](), endpoint definitions (`EModelEndpoint`), HTTP request interceptors, and the React Query service layer [packages/data-provider/package.json:1-20]().

For detailed documentation on Zod configuration schemas, endpoint mappings, request interceptors, and React Query hooks, see [data-provider: Types, Config Schemas & API Client](#8.2).

Sources: [packages/data-provider/src/config.ts:1-42](), [packages/data-provider/package.json:1-20]()

---

