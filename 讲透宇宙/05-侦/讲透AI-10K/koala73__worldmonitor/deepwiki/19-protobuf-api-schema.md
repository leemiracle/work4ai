<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 19 Protobuf & API Schema · fetched 2026-11-19 -->

# Protobuf & API Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/EconomicService.openapi.json](docs/api/EconomicService.openapi.json)
- [docs/api/EconomicService.openapi.yaml](docs/api/EconomicService.openapi.yaml)
- [docs/api/IntelligenceService.openapi.json](docs/api/IntelligenceService.openapi.json)
- [docs/api/IntelligenceService.openapi.yaml](docs/api/IntelligenceService.openapi.yaml)
- [docs/api/ResilienceService.openapi.json](docs/api/ResilienceService.openapi.json)
- [docs/api/ResilienceService.openapi.yaml](docs/api/ResilienceService.openapi.yaml)
- [proto/worldmonitor/economic/v1/service.proto](proto/worldmonitor/economic/v1/service.proto)
- [proto/worldmonitor/intelligence/v1/compute_energy_shock.proto](proto/worldmonitor/intelligence/v1/compute_energy_shock.proto)
- [proto/worldmonitor/intelligence/v1/intelligence.proto](proto/worldmonitor/intelligence/v1/intelligence.proto)
- [proto/worldmonitor/intelligence/v1/service.proto](proto/worldmonitor/intelligence/v1/service.proto)
- [proto/worldmonitor/resilience/v1/get_resilience_score.proto](proto/worldmonitor/resilience/v1/get_resilience_score.proto)
- [proto/worldmonitor/resilience/v1/resilience.proto](proto/worldmonitor/resilience/v1/resilience.proto)
- [server/gateway.ts](server/gateway.ts)
- [server/worldmonitor/economic/v1/handler.ts](server/worldmonitor/economic/v1/handler.ts)
- [server/worldmonitor/intelligence/v1/_shock-compute.ts](server/worldmonitor/intelligence/v1/_shock-compute.ts)
- [server/worldmonitor/intelligence/v1/compute-energy-shock.ts](server/worldmonitor/intelligence/v1/compute-energy-shock.ts)
- [server/worldmonitor/intelligence/v1/handler.ts](server/worldmonitor/intelligence/v1/handler.ts)
- [src/generated/client/worldmonitor/economic/v1/service_client.ts](src/generated/client/worldmonitor/economic/v1/service_client.ts)
- [src/generated/client/worldmonitor/intelligence/v1/service_client.ts](src/generated/client/worldmonitor/intelligence/v1/service_client.ts)
- [src/generated/client/worldmonitor/resilience/v1/service_client.ts](src/generated/client/worldmonitor/resilience/v1/service_client.ts)
- [src/generated/server/worldmonitor/economic/v1/service_server.ts](src/generated/server/worldmonitor/economic/v1/service_server.ts)
- [src/generated/server/worldmonitor/intelligence/v1/service_server.ts](src/generated/server/worldmonitor/intelligence/v1/service_server.ts)
- [src/generated/server/worldmonitor/resilience/v1/service_server.ts](src/generated/server/worldmonitor/resilience/v1/service_server.ts)
- [tests/energy-shock-seed.test.mts](tests/energy-shock-seed.test.mts)
- [tests/energy-shock-v2.test.mjs](tests/energy-shock-v2.test.mjs)

</details>



World Monitor employs a **protobuf-first** architecture for its entire API surface. This design ensures strict type safety across the boundary between the TypeScript/Rust clients and the Vercel Edge/Railway backend services. The schema acts as the single source of truth for over 30 domain-specific services, ranging from military intelligence to economic indicators.

### System Schema Flow

The diagram below illustrates how a single `.proto` definition propagates through the system to generate server interfaces, client SDKs, and public documentation.

**API Entity Propagation**
```mermaid
graph TD
    Proto["service.proto (Protobuf Definition)"] -- "sebuf-gen" --> SrvStub["service_server.ts (Server Interfaces)"]
    Proto -- "sebuf-gen" --> CliStub["service_client.ts (Client SDK)"]
    Proto -- "sebuf-gen" --> OpenAPI["OpenAPI YAML/JSON"]
    
    SrvStub --> Gateway["createDomainGateway() in gateway.ts"]
    CliStub --> DataLoader["DataLoaderManager.ts"]
    OpenAPI --> Mintlify["Mintlify Dev Portal"]
    
    subgraph "Code Entity Space"
        Gateway
        SrvStub
        CliStub
    end
```
Sources: [server/gateway.ts:1-23](), [src/generated/server/worldmonitor/economic/v1/service_server.ts:1-40](), [server/gateway.ts:4-10]()

---

## Service Definitions & Code Generation

The system uses `sebuf`, a custom Protobuf plugin, to generate idiomatic TypeScript code for both clients and servers. Unlike standard gRPC, this implementation focuses on JSON-over-HTTP, making it compatible with Vercel Edge Functions while maintaining the benefits of Protobuf's structured messaging.

### Key Characteristics:
*   **Domain Isolation**: Services are grouped by domain (e.g., `economic`, `intelligence`, `resilience`) to minimize bundle sizes in edge environments [server/gateway.ts:8-10]().
*   **Dual Generation**: Every `.proto` file produces a `service_server.ts` for the backend to implement (e.g., `ResilienceServiceHandler`) [src/generated/server/worldmonitor/resilience/v1/service_server.ts:177-181]() and a `service_client.ts` for the frontend to consume [src/generated/client/worldmonitor/economic/v1/service_client.ts:1-3]().
*   **HTTP Annotations**: The generation process maps Protobuf RPCs to specific HTTP methods and paths, such as mapping `getResilienceScore` to `GET /api/resilience/v1/get-resilience-score` [src/generated/server/worldmonitor/resilience/v1/service_server.ts:189-191]().

For details on the build pipeline and directory structure, see [Service Definitions & Code Generation](#19.1).

---

## OpenAPI & Documentation

The Protobuf definitions are also used to generate comprehensive OpenAPI 3.1.0 specifications. These specs power the World Monitor Developer Portal, providing interactive documentation for external integrations and internal reference.

### Documentation Stack:
*   **OpenAPI Specs**: Detailed specifications are maintained in YAML and JSON formats for every service, including `IntelligenceService` and `EconomicService` [docs/api/IntelligenceService.openapi.yaml:1-10](), [docs/api/EconomicService.openapi.json:1-10]().
*   **Automatic Sync**: Changes in `.proto` files update the OpenAPI files which include detailed schema definitions for complex objects like `CiiScore` or `ResilienceDomain` [docs/api/IntelligenceService.openapi.json:44-55](), [docs/api/ResilienceService.openapi.json:172-177]().
*   **JMESPath Support**: Most GET endpoints support a `jmespath` parameter for server-side response projection, documented directly in the OpenAPI spec [docs/api/IntelligenceService.openapi.yaml:26-33](), [server/gateway.ts:29-29]().

For details on the developer portal and public API keys, see [OpenAPI Documentation & Developer Portal](#19.2).

---

## Global API Configuration

API behavior, including CORS, caching, and rate limiting, is centralized in the `gateway.ts` logic via `createDomainGateway`. This ensures that all 30+ services adhere to the same security and performance standards.

### Cache Tiers
The system defines standard `CacheTier` levels that map to specific `Cache-Control` and `CDN-Cache-Control` headers to optimize performance across the browser, Cloudflare edge, and Vercel CDN [server/gateway.ts:126-159]().

| Tier | TTL (s-maxage) | Use Case |
| :--- | :--- | :--- |
| `fast` | 300s | Rapidly changing signals [server/gateway.ts:137]() |
| `medium` | 600s | Standard intelligence feeds [server/gateway.ts:138]() |
| `slow` | 1800s | Strategic assessments [server/gateway.ts:139]() |
| `live` | 60s | High-precision tracking (e.g. Tankers) [server/gateway.ts:144]() |
| `daily` | 14400s | Economic indicators and static data [server/gateway.ts:142]() |

### Security & Rate Limiting
Access is managed through a multi-layered approach:
*   **API Key Validation**: Handled via `validateApiKey` [server/gateway.ts:16-16]().
*   **Entitlement Checks**: PRO-gated endpoints (like `ResilienceService`) verify subscription tiers [server/gateway.ts:31-31](), [docs/api/ResilienceService.openapi.yaml:16-17]().
*   **Rate Limiting**: Implements burst protection and daily quotas [server/gateway.ts:54-64]().

**Request Lifecycle Diagram**
```mermaid
sequenceDiagram
    participant C as Client (TS SDK)
    participant G as Gateway (server/gateway.ts)
    participant H as Handler (e.g. ResilienceServiceHandler)
    
    C->>G: GET /api/resilience/v1/...
    G->>G: resolveClerkSession()
    G->>G: checkEntitlementDetailed()
    G->>G: checkRateLimit()
    G->>H: Invoke handler.getResilienceScore()
    H-->>G: GetResilienceScoreResponse
    G->>G: projectJsonResponse (JMESPath)
    G-->>C: JSON + TIER_HEADERS
```
Sources: [server/gateway.ts:31-32](), [server/gateway.ts:22-29](), [src/generated/server/worldmonitor/resilience/v1/service_server.ts:177-181]()

---

## Child Pages
*   [Service Definitions & Code Generation](#19.1) — Protobuf structure, sebuf HTTP annotations, and TypeScript stub generation.
*   [OpenAPI Documentation & Developer Portal](#19.2) — Mintlify-based docs, OpenAPI specs, and public API key management.
*   [SDKs & CLI](#19.3) — Official language SDKs, CLI tools, and MCP (Model Context Protocol) integration patterns.

---

