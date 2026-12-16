<!-- source: DeepWiki mcp.deepwiki.com · repo Kilo-Org/kilocode · page 13 SDK and API Clients · fetched 2026-11-13 -->

# SDK and API Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/opencode/src/cli/error.ts](packages/opencode/src/cli/error.ts)
- [packages/opencode/src/config/config.ts](packages/opencode/src/config/config.ts)
- [packages/opencode/src/kilocode/server/httpapi/groups/kilocode.ts](packages/opencode/src/kilocode/server/httpapi/groups/kilocode.ts)
- [packages/opencode/src/kilocode/server/httpapi/handlers/kilocode.ts](packages/opencode/src/kilocode/server/httpapi/handlers/kilocode.ts)
- [packages/opencode/src/provider/provider.ts](packages/opencode/src/provider/provider.ts)
- [packages/opencode/src/provider/transform.ts](packages/opencode/src/provider/transform.ts)
- [packages/opencode/src/server/server.ts](packages/opencode/src/server/server.ts)
- [packages/opencode/src/session/llm.ts](packages/opencode/src/session/llm.ts)
- [packages/opencode/src/util/error.ts](packages/opencode/src/util/error.ts)
- [packages/opencode/test/cli/error.test.ts](packages/opencode/test/cli/error.test.ts)
- [packages/opencode/test/config/config.test.ts](packages/opencode/test/config/config.test.ts)
- [packages/opencode/test/kilocode/server/httpapi-exercise-scenarios.ts](packages/opencode/test/kilocode/server/httpapi-exercise-scenarios.ts)
- [packages/opencode/test/kilocode/server/httpapi-public.test.ts](packages/opencode/test/kilocode/server/httpapi-public.test.ts)
- [packages/opencode/test/provider/amazon-bedrock.test.ts](packages/opencode/test/provider/amazon-bedrock.test.ts)
- [packages/opencode/test/provider/gitlab-duo.test.ts](packages/opencode/test/provider/gitlab-duo.test.ts)
- [packages/opencode/test/provider/provider.test.ts](packages/opencode/test/provider/provider.test.ts)
- [packages/opencode/test/provider/transform.test.ts](packages/opencode/test/provider/transform.test.ts)
- [packages/opencode/test/session/llm.test.ts](packages/opencode/test/session/llm.test.ts)
- [packages/opencode/test/util/error.test.ts](packages/opencode/test/util/error.test.ts)
- [packages/sdk/js/src/client.ts](packages/sdk/js/src/client.ts)
- [packages/sdk/js/src/gen/client.gen.ts](packages/sdk/js/src/gen/client.gen.ts)
- [packages/sdk/js/src/gen/client/client.gen.ts](packages/sdk/js/src/gen/client/client.gen.ts)
- [packages/sdk/js/src/gen/client/index.ts](packages/sdk/js/src/gen/client/index.ts)
- [packages/sdk/js/src/gen/client/types.gen.ts](packages/sdk/js/src/gen/client/types.gen.ts)
- [packages/sdk/js/src/gen/client/utils.gen.ts](packages/sdk/js/src/gen/client/utils.gen.ts)
- [packages/sdk/js/src/gen/core/bodySerializer.gen.ts](packages/sdk/js/src/gen/core/bodySerializer.gen.ts)
- [packages/sdk/js/src/gen/core/pathSerializer.gen.ts](packages/sdk/js/src/gen/core/pathSerializer.gen.ts)
- [packages/sdk/js/src/gen/core/serverSentEvents.gen.ts](packages/sdk/js/src/gen/core/serverSentEvents.gen.ts)
- [packages/sdk/js/src/gen/core/types.gen.ts](packages/sdk/js/src/gen/core/types.gen.ts)
- [packages/sdk/js/src/gen/core/utils.gen.ts](packages/sdk/js/src/gen/core/utils.gen.ts)
- [packages/sdk/js/src/gen/sdk.gen.ts](packages/sdk/js/src/gen/sdk.gen.ts)
- [packages/sdk/js/src/gen/types.gen.ts](packages/sdk/js/src/gen/types.gen.ts)
- [packages/sdk/js/src/index.ts](packages/sdk/js/src/index.ts)
- [packages/sdk/js/src/server.ts](packages/sdk/js/src/server.ts)
- [packages/sdk/js/src/v2/client.ts](packages/sdk/js/src/v2/client.ts)
- [packages/sdk/js/src/v2/gen/sdk.gen.ts](packages/sdk/js/src/v2/gen/sdk.gen.ts)
- [packages/sdk/js/src/v2/gen/types.gen.ts](packages/sdk/js/src/v2/gen/types.gen.ts)
- [packages/sdk/js/src/v2/index.ts](packages/sdk/js/src/v2/index.ts)
- [packages/sdk/js/src/v2/server.ts](packages/sdk/js/src/v2/server.ts)
- [packages/sdk/js/test/server.test.ts](packages/sdk/js/test/server.test.ts)
- [packages/sdk/openapi.json](packages/sdk/openapi.json)
- [perf/test-suite.md](perf/test-suite.md)

</details>



This page provides a high-level overview of the external integration surfaces, JavaScript SDKs, generated clients, and external protocols exposed by the backend platform. The system is architected around a client-server model where the core backend exposes typed HTTP REST endpoints, Server-Sent Events (SSE) streams, and protocol bindings that frontends, SDKs, and editors utilize.

For deep technical details, request/response schemas, and configuration specifics, refer to the child pages:

- [HTTP API Reference](#13.1) — Document the REST endpoints, request/response schemas, auth, error handling, and SSE stream format; referencing `openapi.json`, the `httpapi-codegen` package, and the `specs/v2` design documents.
- [JavaScript SDK and Client Packages](#13.2) — Document `@kilocode/sdk` (v1/v2 exports, generated types and `sdk.gen.ts`), `sdk-next`, and `packages/client` (contract, Effect bindings, generated clients) and how to connect to a server.
- [ACP Protocol and Zed Extension](#13.3) — Document the Agent Client Protocol implementation (`acp agent/session`, `acp` CLI command) and the Zed editor extension (`extension.toml`, platform binaries, agent server setup).

---

## Integration Architecture Overview

The backend CLI (`packages/opencode`) runs an HTTP server that acts as the single source of truth for all client frontends, SDK bindings, and editor integrations. This server exposes REST endpoints and SSE streams to enable UI frontends and SDK clients to query and subscribe to live server state and sessions [packages/opencode/src/server/server.ts:67-80]().

The JavaScript SDKs wrap these HTTP and SSE interfaces with generated type-safe clients, enabling programmatic control and observability. The Agent Client Protocol (ACP) provides an alternative communication layer using JSON-RPC over stdio streams, which is utilized by the Zed editor extension and CLI `acp` command.

**Diagram: System Name to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Frontend Clients & Protocols"
        SDK["@kilocode/sdk\npackages/sdk/js/src/client.ts"]
        ACP["ACP CLI Command\npackages/opencode/src/cli/cmd/acp.ts"]
        Zed["Zed Editor Extension\nextensions/zed"]
    end

    subgraph "Backend Engine"
        HttpServer["NodeHttpServer\npackages/opencode/src/server/server.ts"]
        HttpApiApp["HttpApiApp\npackages/opencode/src/server/routes/instance/httpapi/server.ts"]
        OpenApi["OpenAPI Spec\npackages/sdk/openapi.json"]
        HttpServer --> HttpApiApp
        HttpApiApp --> OpenApi
    end

    SDK -->|"HTTP / SSE"| HttpServer
    Zed --> ACP
    ACP -->|"JSON-RPC"| HttpServer
```

Sources:  
[packages/opencode/src/server/server.ts:67-80](), [packages/sdk/js/src/client.ts:1-66](), [packages/sdk/openapi.json:1-236]()

---

## 13.1. HTTP API Reference

The core backend exposes a comprehensive REST API and SSE stream framework defined using Effect's HTTP API infrastructure. The API is fully specified in the OpenAPI 3.1 document located at `packages/sdk/openapi.json` which describes all available routes, request and response schemas, authentication, error types, and streaming events [packages/sdk/openapi.json:1-236]().

The HTTP API supports functions such as managing authentication credentials, controlling instances and workspaces, running agent sessions, issuing commands, and streaming real-time session events to clients. The SSE stream format is carefully specified to enable reactive user interfaces.

For detailed documentation on the REST endpoints, schema specifications, error handling conventions, and SSE event formats, refer to the child page:  
[HTTP API Reference](#13.1)

Sources:  
[packages/sdk/openapi.json:1-236](), [packages/opencode/src/server/server.ts:67-80]()

---

## 13.2. JavaScript SDK and Client Packages

The Kilocode workspace provides multiple JavaScript/TypeScript client packages that wrap the HTTP API and SSE protocols, generating fully typed client bindings for easy consumption:

- `@kilocode/sdk`: The primary SDK package exposing v1 and v2 exports, includes generated types employing OpenAPI definitions, and `sdk.gen.ts` generated clients which wrap HTTP endpoints with type safety, request helpers, and error handling [packages/sdk/js/src/v2/gen/sdk.gen.ts:1-214]().
- `sdk-next`: The next-generation SDK builds on latest Effect patterns and provides cleaner API and composable hooks, targeting modern frameworks.
- `packages/client`: Internal client package providing low-level contracts, Effect bindings for reactive programming, and generated clients for interaction with the backend.

These SDKs enable programmatic connections to a running Kilocode backend, handling connection lifecycle, authentication, request orchestration, and SSE event subscription.

For comprehensive details on client package exports, generated types, client factories (`createKiloClient`), Effect integration, and network configuration, see:  
[JavaScript SDK and Client Packages](#13.2)

Sources:  
[packages/sdk/js/src/client.ts:1-66](), [packages/sdk/js/src/v2/gen/types.gen.ts:7-217](), [packages/sdk/js/src/v2/gen/sdk.gen.ts:1-214]()

---

## 13.3. ACP Protocol and Zed Extension

To facilitate richer editor integrations beyond HTTP, the system implements the Agent Client Protocol (ACP), a JSON-RPC based protocol designed for fine-grained agent interaction over standard input/output streams.

The `kilo acp` CLI command manages ACP sessions, providing a server process to which editors can connect for bidirectional RPC commands and events. The ACP layer decouples communication from HTTP, specifically targeting editor extensions' needs.

The Zed editor extension leverages ACP by bundling platform-specific binaries and a manifest file (`extension.toml`) to initiate and manage an ACP agent server. This setup enables the extension to interact symbiotically with the backend session system, receive events, and run assistant agents.

For detailed information on the ACP protocol, CLI command implementation, and Zed extension integration specifics, refer to:  
[ACP Protocol and Zed Extension](#13.3)

Sources:  
[packages/opencode/src/server/server.ts:67-80]()

---

# Summary Diagram: Natural Language to Code Entity Mapping for SDKs and API Clients

```mermaid
graph LR
    NL_NaturalLanguage["Natural Language: API Interaction"]
    NL_NaturalLanguage --> JavaScriptSDK["JavaScript SDKs (@kilocode/sdk, sdk-next)"]
    NL_NaturalLanguage --> ACPProtocol["Agent Client Protocol (ACP) for Editors"]
    NL_NaturalLanguage --> HTTPApi["HTTP / SSE API"]

    JavaScriptSDK --> ClientFactories["createKiloClient() factory\npackages/sdk/js/src/client.ts"]
    JavaScriptSDK --> GeneratedTypes["Generated Types\npackages/sdk/js/src/v2/gen/types.gen.ts"]
    JavaScriptSDK --> GeneratedClients["Generated Clients\npackages/sdk/js/src/v2/gen/sdk.gen.ts"]

    HTTPApi --> OpenAPISpec["OpenAPI Specification\npackages/sdk/openapi.json"]
    HTTPApi --> ServerAPI["Backend HTTP Server\npackages/opencode/src/server/server.ts"]

    ACPProtocol --> AcpCLI["ACP CLI Command\npackages/opencode/src/cli/cmd/acp.ts"]
    ACPProtocol --> ZedExtension["Zed Editor Extension\nextensions/zed"]

    ServerAPI --> OpenAPISpec
    ServerAPI --> HttpApiApp["HttpApiApp Routes\npackages/opencode/src/server/routes/instance/httpapi/server.ts"]
```

Sources:  
[packages/opencode/src/server/server.ts:67-80](), [packages/sdk/js/src/client.ts:1-66](), [packages/sdk/js/src/v2/gen/types.gen.ts:7-217](), [packages/sdk/js/src/v2/gen/sdk.gen.ts:1-214](), [packages/sdk/openapi.json:1-236]()

---

This parent page contextualizes the SDKs, generated client code, RESTful API, event streaming, and external protocols such as ACP. For deep technical details, see the dedicated child pages in this section.

---

