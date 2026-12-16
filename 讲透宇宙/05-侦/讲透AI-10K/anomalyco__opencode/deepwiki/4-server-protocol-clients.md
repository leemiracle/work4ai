<!-- source: DeepWiki mcp.deepwiki.com · repo anomalyco/opencode · page 4 Server, Protocol & Clients · fetched 2026-11-19 -->

# Server, Protocol & Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app/src/env.d.ts](packages/app/src/env.d.ts)
- [packages/cli/script/app-assets.ts](packages/cli/script/app-assets.ts)
- [packages/cli/script/build-node.ts](packages/cli/script/build-node.ts)
- [packages/cli/script/build.ts](packages/cli/script/build.ts)
- [packages/cli/script/catalog-smoke.ts](packages/cli/script/catalog-smoke.ts)
- [packages/cli/script/service-smoke.ts](packages/cli/script/service-smoke.ts)
- [packages/cli/src/app-archive.ts](packages/cli/src/app-archive.ts)
- [packages/cli/src/app-assets.ts](packages/cli/src/app-assets.ts)
- [packages/cli/src/commands/handlers/pair.ts](packages/cli/src/commands/handlers/pair.ts)
- [packages/cli/src/server-process.ts](packages/cli/src/server-process.ts)
- [packages/cli/src/services/remote-tunnel.ts](packages/cli/src/services/remote-tunnel.ts)
- [packages/cli/src/services/service-config.ts](packages/cli/src/services/service-config.ts)
- [packages/cli/src/services/service-registration.ts](packages/cli/src/services/service-registration.ts)
- [packages/cli/src/services/web-ui.ts](packages/cli/src/services/web-ui.ts)
- [packages/cli/src/virtual.d.ts](packages/cli/src/virtual.d.ts)
- [packages/cli/test/app-archive.test.ts](packages/cli/test/app-archive.test.ts)
- [packages/cli/test/service.test.ts](packages/cli/test/service.test.ts)
- [packages/cli/test/web-ui.test.ts](packages/cli/test/web-ui.test.ts)
- [packages/cli/vite.node.config.ts](packages/cli/vite.node.config.ts)
- [packages/client/src/effect/api/api.ts](packages/client/src/effect/api/api.ts)
- [packages/client/src/effect/generated/client.ts](packages/client/src/effect/generated/client.ts)
- [packages/client/src/promise/generated/client.ts](packages/client/src/promise/generated/client.ts)
- [packages/client/src/promise/generated/types.ts](packages/client/src/promise/generated/types.ts)
- [packages/client/src/solid/data.ts](packages/client/src/solid/data.ts)
- [packages/client/test/effect.test.ts](packages/client/test/effect.test.ts)
- [packages/client/test/promise.test.ts](packages/client/test/promise.test.ts)
- [packages/client/test/solid-data.test.ts](packages/client/test/solid-data.test.ts)
- [packages/client/test/solid-refresh.test.ts](packages/client/test/solid-refresh.test.ts)
- [packages/core/script/models-snapshot.ts](packages/core/script/models-snapshot.ts)
- [packages/core/script/update-models-snapshot.ts](packages/core/script/update-models-snapshot.ts)
- [packages/core/src/filesystem/watcher-binding.ts](packages/core/src/filesystem/watcher-binding.ts)
- [packages/core/src/session.ts](packages/core/src/session.ts)
- [packages/core/src/session/message-updater.ts](packages/core/src/session/message-updater.ts)
- [packages/core/src/session/projector.ts](packages/core/src/session/projector.ts)
- [packages/core/test/session-create.test.ts](packages/core/test/session-create.test.ts)
- [packages/core/test/session-projector.test.ts](packages/core/test/session-projector.test.ts)
- [packages/core/test/session-prompt.test.ts](packages/core/test/session-prompt.test.ts)
- [packages/protocol/openapi.json](packages/protocol/openapi.json)
- [packages/protocol/src/groups/session.ts](packages/protocol/src/groups/session.ts)
- [packages/protocol/test/event.test.ts](packages/protocol/test/event.test.ts)
- [packages/schema/src/event-manifest.ts](packages/schema/src/event-manifest.ts)
- [packages/schema/src/session-event.ts](packages/schema/src/session-event.ts)
- [packages/schema/src/session-message.ts](packages/schema/src/session-message.ts)
- [packages/schema/test/event-manifest.test.ts](packages/schema/test/event-manifest.test.ts)
- [packages/server/src/handlers/session.ts](packages/server/src/handlers/session.ts)
- [packages/server/src/options.ts](packages/server/src/options.ts)
- [packages/server/src/process.ts](packages/server/src/process.ts)
- [packages/server/src/routes.ts](packages/server/src/routes.ts)
- [packages/server/test/options.test.ts](packages/server/test/options.test.ts)
- [packages/server/test/process.test.ts](packages/server/test/process.test.ts)
- [script/native-arch.ts](script/native-arch.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of OpenCode's networking, API contract generation, and client SDK architecture. The server layer (`packages/server`) exposes an Effect-based `HttpApi` surface [packages/server/src/api.ts:1-12](), managing session lifecycles, filesystem operations, projects, plugins, and PTY terminals with Server-Sent Events (SSE) streaming. The protocol layer (`packages/protocol`) defines canonical Effect HTTP API groups and generates OpenAPI specifications (`openapi.json`) [packages/protocol/openapi.json:1-50]() used by code generation tools (`httpapi-codegen`) to produce type-safe client libraries in `packages/client` and public JavaScript SDKs in `packages/sdk`.

As a PARENT page, this document summarizes the top-level architecture. For detailed technical information, refer to the child pages:
- [packages/server](#4.1) — Server process lifecycle, routes and handlers, transport modes, and SSE event streaming.
- [Protocol & OpenAPI Contract](#4.2) — Effect HttpApi groups, openapi.json generation, and schema package canonical types.
- [Client Libraries & SDK](#4.3) — Effect and promise generated clients, solid reactive data stores, and public JavaScript SDKs.

Sources: [packages/server/src/api.ts:1-12](), [packages/protocol/openapi.json:1-50]()

---

## 4.1 packages/server

The `packages/server` package implements the core server process lifecycle, HTTP route handlers, and transport modes. It uses Effect's HTTP server capabilities to bind TCP sockets or provide in-process handlers. Route groups cover sessions, filesystem access, projects, plugins, integrations, and PTY terminals [packages/server/src/api.ts:12](). It also supports real-time event distribution via Server-Sent Events (SSE) [packages/client/src/effect/generated/client.ts:195-197]().

The server can be run in different modes, including `default`, `service`, and `stdio` [packages/cli/src/server-process.ts:23-23](). The `start` function [packages/server/src/process.ts:48-141]() initializes the HTTP server, sets up middleware like compression and CORS [packages/server/src/process.ts:74-76](), and boots the application context using `createRoutes` [packages/server/src/process.ts:99-105](). The `createRoutes` function [packages/server/src/routes.ts:85-97]() configures the server with various options, including database path, PTY settings, and file watcher enablement [packages/server/src/routes.ts:121-144]().

The `ServerOptions` schema [packages/server/src/options.ts:6-48]() defines the configurable parameters for the server, such as `hostname`, `port`, `password`, `cors`, and various feature flags for `database`, `pty`, `models`, `config`, `windows`, and `fs`.

For deep technical details on route handlers, middleware pipelines, and transport options, see [packages/server](#4.1).

Sources: [packages/server/src/api.ts:12](), [packages/client/src/effect/generated/client.ts:195-197](), [packages/cli/src/server-process.ts:23-23](), [packages/server/src/process.ts:48-141](), [packages/server/src/process.ts:74-76](), [packages/server/src/process.ts:99-105](), [packages/server/src/routes.ts:85-97](), [packages/server/src/routes.ts:121-144](), [packages/server/src/options.ts:6-48]()

---

## 4.2 Protocol & OpenAPI Contract

The `packages/protocol` package defines the canonical API surface using Effect `HttpApi` groups [packages/server/src/api.ts:1-12](). It acts as the single source of truth for request/response schemas, bridging the Effect core runtime with external consumers. The protocol definition compiles down to standard OpenAPI v3 specifications (`openapi.json`) [packages/protocol/openapi.json:1-10]() through code generation utilities (`httpapi-codegen`), ensuring strict type alignment across the stack alongside canonical types defined in the `schema` package.

The `openapi.json` file [packages/protocol/openapi.json:1-226]() details all available API endpoints, their parameters, and expected responses, including error types like `InvalidRequestError` and `UnauthorizedError`. For example, the `/api/info` endpoint [packages/protocol/openapi.json:9-49]() provides server identity and status, while `/api/pair` [packages/protocol/openapi.json:51-91]() and `/auth/connect/{code}` [packages/protocol/openapi.json:93-142]() handle client pairing. The `makeSessionGroup` function [packages/protocol/src/groups/session.ts:101-112]() defines the API endpoints related to session management, such as `session.list` [packages/protocol/src/groups/session.ts:103-120]() and `session.create` [packages/protocol/src/groups/session.ts:142-162]().

For details on API group definitions, event manifests, and openapi generation, see [Protocol & OpenAPI Contract](#4.2).

Sources: [packages/server/src/api.ts:1-12](), [packages/protocol/openapi.json:1-10](), [packages/protocol/openapi.json:1-226](), [packages/protocol/openapi.json:9-49](), [packages/protocol/openapi.json:51-91](), [packages/protocol/openapi.json:93-142](), [packages/protocol/src/groups/session.ts:101-112](), [packages/protocol/src/groups/session.ts:103-120](), [packages/protocol/src/groups/session.ts:142-162]()

---

## 4.3 Client Libraries & SDK

The `packages/client` package provides generated Effect-based and Promise-based clients (`packages/client/src/promise/generated/client.ts`, `packages/client/src/effect/generated/client.ts`) [packages/client/src/promise/generated/client.ts:1-252](), as well as reactive data stores for SolidJS frontends. It handles service discovery, connection probing, and automatic reconnection. Additionally, `packages/sdk` exposes public JavaScript SDK bindings for external integrations.

The generated client types, such as `ServerInfo`, `PairingCode`, and `SessionID`, are defined in `packages/client/src/promise/generated/types.ts` [packages/client/src/promise/generated/types.ts:3-43](). The `createData` function in `packages/client/src/solid/data.ts` [packages/client/src/solid/data.ts:64-81]() is responsible for initializing the Solid data layer, connecting to the `OpenCodeClient` and handling server events. This data layer manages the state of sessions, projects, and locations, including message history, pending actions, and permissions [packages/client/src/solid/data.ts:113-134]().

The `ServiceConfig` [packages/cli/src/services/service-config.ts:15-28]() in `packages/cli` manages the configuration for the background service, including `disabled`, `remote` access settings, `hostname`, `port`, `password`, `cors`, and `env` variables. This configuration is used by clients to discover and connect to the server. The `ServerConnection.resolve` function [packages/cli/src/services/server-connection.ts:23-57]() handles resolving the server endpoint, either by connecting to a specified `--server` [packages/cli/src/services/server-connection.ts:30-46]() or by managing a background service [packages/cli/src/services/server-connection.ts:51-56]().

For details on client generation, reactive stores, and SDK usage, see [Client Libraries & SDK](#4.3).

Sources: [packages/client/src/promise/generated/client.ts:1-252](), [packages/client/src/effect/generated/client.ts:1-5](), [packages/client/src/promise/generated/types.ts:3-43](), [packages/client/src/solid/data.ts:64-81](), [packages/client/src/solid/data.ts:113-134](), [packages/cli/src/services/service-config.ts:15-28](), [packages/cli/src/services/server-connection.ts:23-57](), [packages/cli/src/services/server-connection.ts:30-46](), [packages/cli/src/services/server-connection.ts:51-56]()

---

## Architecture and Entity Mapping

To bridge natural language concepts to the underlying codebase entities across the server, protocol, and client tiers, the following diagrams illustrate the relationship between architectural components and their corresponding code symbols.

### Server Protocol and Client Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Server Process & Lifecycle"]
        B["HTTP Route Handlers"]
        C["Protocol & OpenAPI Contract"]
        D["Generated Effect Client"]
        E["Generated Promise Client"]
        F["Solid Reactive Data Store"]
    end

    subgraph "Code Entity Space"
        ServerProcessModule["packages/server/src/process.ts"]
        ServerRoutesModule["packages/server/src/routes.ts"]
        ApiDefinitions["packages/server/src/api.ts"]
        OpenApiSpec["packages/protocol/openapi.json"]
        EffectClientGen["packages/client/src/effect/generated/client.ts"]
        PromiseClientGen["packages/client/src/promise/generated/client.ts"]
        ClientTypes["packages/client/src/promise/generated/types.ts"]
        SolidData["packages/client/src/solid/data.ts"]
    end

    A --> ServerProcessModule
    B --> ServerRoutesModule
    C --> ApiDefinitions
    C --> OpenApiSpec
    D --> EffectClientGen
    E --> PromiseClientGen
    E --> ClientTypes
    F --> SolidData

    ServerProcessModule -- "Uses createRoutes" --> ServerRoutesModule
    ServerRoutesModule -- "Defines" --> ApiDefinitions
    ApiDefinitions -- "Generates" --> OpenApiSpec
    OpenApiSpec -- "Used by httpapi-codegen to generate" --> EffectClientGen
    OpenApiSpec -- "Used by httpapi-codegen to generate" --> PromiseClientGen
    PromiseClientGen -- "Uses" --> ClientTypes
    SolidData -- "Consumes" --> EffectClientGen
    SolidData -- "Consumes" --> PromiseClientGen
```
Sources: [packages/server/src/process.ts:1-244](), [packages/server/src/routes.ts:1-198](), [packages/server/src/api.ts:1-12](), [packages/protocol/openapi.json:1-15](), [packages/client/src/effect/generated/client.ts:1-10](), [packages/client/src/promise/generated/client.ts:1-2345](), [packages/client/src/promise/generated/types.ts:1-4493](), [packages/client/src/solid/data.ts:1-2024]()

### Server Lifecycle and Configuration
```mermaid
graph TD
    subgraph "CLI"
        CliServerProcess["packages/cli/src/server-process.ts"]
        CliServiceConfig["packages/cli/src/services/service-config.ts"]
        CliServerConnection["packages/cli/src/services/server-connection.ts"]
        CliPairHandler["packages/cli/src/commands/handlers/pair.ts"]
    end

    subgraph "Server"
        ServerProcess["packages/server/src/process.ts::start"]
        ServerOptions["packages/server/src/options.ts::ServerOptions"]
        ServerRoutes["packages/server/src/routes.ts::createRoutes"]
        ServerAuth["packages/server/src/auth.ts::ServerAuth"]
    end

    CliServerProcess -- "Calls start with" --> ServerOptions
    CliServerProcess -- "Calls start" --> ServerProcess
    CliServiceConfig -- "Provides" --> ServerOptions
    CliServerConnection -- "Resolves endpoint using" --> CliServiceConfig
    CliServerConnection -- "Manages" --> ServerProcess
    CliPairHandler -- "Uses" --> CliServiceConfig
    CliPairHandler -- "Uses" --> CliServerConnection
    CliPairHandler -- "Interacts with" --> ServerAuth

    ServerProcess -- "Uses" --> ServerRoutes
    ServerRoutes -- "Configures with" --> ServerOptions
    ServerRoutes -- "Uses" --> ServerAuth
```
Sources: [packages/cli/src/server-process.ts:1-246](), [packages/cli/src/services/service-config.ts:1-363](), [packages/cli/src/services/server-connection.ts:1-109](), [packages/cli/src/commands/handlers/pair.ts:1-159](), [packages/server/src/process.ts:1-244](), [packages/server/src/options.ts:1-48](), [packages/server/src/routes.ts:1-198](), [packages/server/src/auth.ts:1-66]()

---

