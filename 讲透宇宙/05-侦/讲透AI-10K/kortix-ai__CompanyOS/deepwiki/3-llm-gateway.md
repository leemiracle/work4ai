<!-- source: DeepWiki mcp.deepwiki.com · repo kortix-ai/CompanyOS · page 3 LLM Gateway · fetched 2026-11-19 -->

# LLM Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/billing/services/billing-gate.test.ts](apps/api/src/billing/services/billing-gate.test.ts)
- [apps/api/src/billing/services/billing-gate.ts](apps/api/src/billing/services/billing-gate.ts)
- [apps/api/src/llm-gateway/admit.ts](apps/api/src/llm-gateway/admit.ts)
- [apps/api/src/llm-gateway/hooks.test.ts](apps/api/src/llm-gateway/hooks.test.ts)
- [apps/api/src/llm-gateway/hooks.ts](apps/api/src/llm-gateway/hooks.ts)
- [apps/api/src/llm-gateway/internal-routes.test.ts](apps/api/src/llm-gateway/internal-routes.test.ts)
- [apps/api/src/llm-gateway/internal-routes.ts](apps/api/src/llm-gateway/internal-routes.ts)
- [apps/api/src/llm-gateway/wire.ts](apps/api/src/llm-gateway/wire.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/pi-model-limits.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/pi-model-limits.test.ts)
- [apps/kortix-sandbox-agent-server/src/harness/pi/config.ts](apps/kortix-sandbox-agent-server/src/harness/pi/config.ts)
- [apps/kortix-sandbox-agent-server/src/harness/pi/diagnostics.ts](apps/kortix-sandbox-agent-server/src/harness/pi/diagnostics.ts)
- [apps/kortix-sandbox-agent-server/src/harness/pi/extensions/host.ts](apps/kortix-sandbox-agent-server/src/harness/pi/extensions/host.ts)
- [apps/kortix-sandbox-agent-server/src/harness/pi/model.ts](apps/kortix-sandbox-agent-server/src/harness/pi/model.ts)
- [apps/kortix-sandbox-agent-server/src/harness/shared/reasoning-variants.ts](apps/kortix-sandbox-agent-server/src/harness/shared/reasoning-variants.ts)
- [apps/llm-gateway/src/clients/api-client.test.ts](apps/llm-gateway/src/clients/api-client.test.ts)
- [apps/llm-gateway/src/clients/api-client.ts](apps/llm-gateway/src/clients/api-client.ts)
- [apps/llm-gateway/src/config.ts](apps/llm-gateway/src/config.ts)
- [apps/llm-gateway/src/server.test.ts](apps/llm-gateway/src/server.test.ts)
- [apps/llm-gateway/src/server.ts](apps/llm-gateway/src/server.ts)
- [packages/llm-gateway/src/create-gateway.test.ts](packages/llm-gateway/src/create-gateway.test.ts)
- [packages/llm-gateway/src/create-gateway.ts](packages/llm-gateway/src/create-gateway.ts)
- [packages/llm-gateway/src/domain/config.ts](packages/llm-gateway/src/domain/config.ts)
- [packages/llm-gateway/src/domain/hooks.ts](packages/llm-gateway/src/domain/hooks.ts)
- [packages/llm-gateway/src/domain/index.ts](packages/llm-gateway/src/domain/index.ts)
- [packages/llm-gateway/src/index.ts](packages/llm-gateway/src/index.ts)
- [packages/llm-gateway/src/pipeline/dispatch.test.ts](packages/llm-gateway/src/pipeline/dispatch.test.ts)
- [packages/llm-gateway/src/pipeline/dispatch.ts](packages/llm-gateway/src/pipeline/dispatch.ts)
- [packages/llm-gateway/src/pipeline/error-response.ts](packages/llm-gateway/src/pipeline/error-response.ts)
- [packages/llm-gateway/src/pipeline/index.ts](packages/llm-gateway/src/pipeline/index.ts)
- [packages/llm-gateway/src/pipeline/simple-handler.test.ts](packages/llm-gateway/src/pipeline/simple-handler.test.ts)
- [packages/llm-gateway/src/pipeline/simple-handler.ts](packages/llm-gateway/src/pipeline/simple-handler.ts)
- [packages/llm-gateway/src/pipeline/streaming.test.ts](packages/llm-gateway/src/pipeline/streaming.test.ts)
- [packages/llm-gateway/src/pipeline/streaming.ts](packages/llm-gateway/src/pipeline/streaming.ts)
- [packages/llm-gateway/src/usage/index.ts](packages/llm-gateway/src/usage/index.ts)
- [packages/ui/src/session/composer/context-ring.test.ts](packages/ui/src/session/composer/context-ring.test.ts)
- [packages/ui/src/session/composer/context-usage.ts](packages/ui/src/session/composer/context-usage.ts)
- [packages/ui/src/session/composer/token-progress.test.ts](packages/ui/src/session/composer/token-progress.test.ts)
- [packages/ui/src/session/composer/token-progress.tsx](packages/ui/src/session/composer/token-progress.tsx)
- [tests/src/flows/billing-reads.flow.ts](tests/src/flows/billing-reads.flow.ts)
- [tests/src/flows/llm-gateway.flow.ts](tests/src/flows/llm-gateway.flow.ts)
- [tests/src/flows/projects-misc.flow.ts](tests/src/flows/projects-misc.flow.ts)
- [tests/src/flows/sandboxes.flow.ts](tests/src/flows/sandboxes.flow.ts)

</details>



## Purpose and scope

The LLM Gateway provides compatibility-facing model inference with routing between model candidates and upstream providers. Its service is split between the reusable `packages/llm-gateway` pipeline and API-owned control-plane logic in `apps/api/src/llm-gateway`; the standalone gateway service connects to that control plane over authenticated HTTP. [packages/llm-gateway/src/index.ts:1-122]() [apps/api/src/llm-gateway/internal-routes.ts:34-37]()

This page summarizes the components and their relationship. For request handling, streaming, transports, ingress formats, and related limits and errors, see [Gateway Pipeline & Transports](#3.1). For the model catalog, candidate resolution, defaults, and provider credentials, see [Model Catalog & Credential Resolution](#3.2).

Sources: [packages/llm-gateway/src/index.ts:1-122]() [apps/api/src/llm-gateway/internal-routes.ts:34-37]()

## Architecture at a glance

The package defines the gateway-facing contracts and reusable inference behavior. The standalone service builds a gateway using `createGateway` and an `ApiClient`; the API exposes internal routes that call shared API hooks for authentication, authorization, route and upstream resolution, billing admission, usage, and traces. The API describes its internal routes as wrappers over the same hooks used by the in-process gateway mount. [apps/llm-gateway/src/index.ts:1-122]() [apps/llm-gateway/src/clients/api-client.ts:56-79]() [apps/llm-gateway/src/server.ts:40-52]() [apps/api/src/llm-gateway/internal-routes.ts:34-37]()

**Diagram: Gateway components mapped to code entities**

```mermaid
flowchart LR
  Caller["Inference caller"] --> Service["apps/llm-gateway"]
  Service --> Server["buildServer"]
  Server --> Gateway["createGateway"]
  Gateway --> Handler["handleChatCompletions"]
  Gateway --> Client["createApiClient"]
  Client --> Routes["createInternalGatewayRoutes"]
  Routes --> Hooks["authenticatePrincipal / authorizeRequest"]
  Routes --> Resolve["resolveGatewayRoute / resolveCandidates"]
  Handler --> Upstream["dispatch / relayStream"]
```

Sources: [apps/llm-gateway/src/server.ts:40-52]() [apps/llm-gateway/src/clients/api-client.ts:56-79]() [packages/llm-gateway/src/index.ts:1-122]() [packages/llm-gateway/src/pipeline/simple-handler.ts:1-59]() [apps/api/src/llm-gateway/internal-routes.ts:11-37]()

### Service boundaries

| Area | Role |
|---|---|
| `packages/llm-gateway` | Shared gateway contracts, ingress converters, routing utilities, error handling, and usage helpers exported by the package. [packages/llm-gateway/src/index.ts:1-122]() |
| `apps/llm-gateway` | Standalone Hono service that constructs the gateway, API client, rate-limit and traffic components, and observability integrations. [apps/llm-gateway/src/server.ts:40-52]() [apps/llm-gateway/src/server.ts:103-140]() |
| `apps/api/src/llm-gateway` | Control-plane hooks and internal HTTP routes for caller identity, authorization, resolution, and recording gateway usage and traces. [apps/api/src/llm-gateway/hooks.ts:41-53]() [apps/api/src/llm-gateway/internal-routes.ts:11-37]() |

Sources: [packages/llm-gateway/src/index.ts:1-122]() [apps/llm-gateway/src/server.ts:40-52]() [apps/llm-gateway/src/server.ts:103-140]() [apps/api/src/llm-gateway/hooks.ts:41-53]() [apps/api/src/llm-gateway/internal-routes.ts:11-37]()

**Diagram: A request’s control-plane and inference path**

```mermaid
sequenceDiagram
  participant Caller as "Inference caller"
  participant Gateway as "createGateway"
  participant APIClient as "createApiClient"
  participant API as "createInternalGatewayRoutes"
  participant Hooks as "hooks.ts"
  participant Provider as "Upstream provider"

  Caller->>Gateway: "chat completion request"
  Gateway->>APIClient: "authenticate / authorize / resolve"
  APIClient->>API: "/authenticate, /authorize, /resolve-route, /resolve-upstream"
  API->>Hooks: "authenticatePrincipal / authorizeRequest"
  API-->>APIClient: "principal, decision, route, candidates"
  APIClient-->>Gateway: "gateway control-plane results"
  Gateway->>Provider: "dispatch"
  Provider-->>Gateway: "response or stream"
  Gateway-->>Caller: "compatibility response"
```

Sources: [apps/llm-gateway/src/clients/api-client.ts:56-79]() [apps/api/src/llm-gateway/internal-routes.ts:41-95]() [apps/api/src/llm-gateway/hooks.ts:41-53]() [packages/llm-gateway/src/pipeline/simple-handler.ts:27-59]()

## Request routing and control plane

At a high level, a request is authenticated and authorized, then model-routing and upstream-candidate decisions are obtained through gateway hooks. The API’s `authenticatePrincipal` resolves supported token types into a principal, while `createInternalGatewayRoutes` exposes internal endpoints such as `/authenticate`, `/authorize`, and `/resolve-upstream`. [apps/api/src/llm-gateway/hooks.ts:46-53]() [apps/api/src/llm-gateway/hooks.ts:69-103]() [apps/api/src/llm-gateway/internal-routes.ts:61-103]()

The pipeline consumes route plans and upstream descriptors to dispatch requests. Its handler imports dispatch, fallback, circuit-breaker, streaming, tracing, and usage components; the precise request stages and transport behavior are covered in [Gateway Pipeline & Transports](#3.1). [packages/llm-gateway/src/pipeline/simple-handler.ts:27-59]()

Sources: [apps/api/src/llm-gateway/hooks.ts:46-53]() [apps/api/src/llm-gateway/hooks.ts:69-103]() [apps/api/src/llm-gateway/internal-routes.ts:61-103]() [packages/llm-gateway/src/pipeline/simple-handler.ts:27-59]()

## Model resolution, billing, and observability

The API control plane provides the gateway’s account-aware decisions. It attaches billing tier information to principals during authentication, and the internal routes connect gateway requests to authorization, route resolution, and upstream-candidate resolution. [apps/api/src/llm-gateway/hooks.ts:150-159]() [apps/api/src/llm-gateway/internal-routes.ts:11-25]()

The gateway also records usage and traces through API-backed hooks; the standalone service configures tracing when Langfuse credentials are present and initializes traffic and rate-limit components. Details on catalog visibility, candidate selection, defaults, and credentials are in [Model Catalog & Credential Resolution](#3.2). [apps/api/src/llm-gateway/internal-routes.ts:14-18]() [apps/llm-gateway/src/server.ts:119-140]()

Sources: [apps/api/src/llm-gateway/hooks.ts:150-159]() [apps/api/src/llm-gateway/internal-routes.ts:11-25]() [apps/api/src/llm-gateway/internal-routes.ts:14-18]() [apps/llm-gateway/src/server.ts:119-140]()

## Public surfaces and health

The API registers OpenAI-compatible inference routes and documents chat-completion requests, streaming responses, and supported error statuses. Its route documentation notes that inference requires project context and accepts gateway keys or Kortix account tokens, rather than a raw Supabase user JWT. [apps/api/src/llm-gateway/wire.ts:29-38]() [apps/api/src/llm-gateway/wire.ts:108-125]()

The deployed gateway exposes a public health endpoint, and the API also provides a health bridge to the standalone service. The deployed flow tests require these health responses to expose only a serving status. [tests/src/flows/llm-gateway.flow.ts:7-30]()

Sources: [apps/api/src/llm-gateway/wire.ts:29-38]() [apps/api/src/llm-gateway/wire.ts:108-125]() [tests/src/flows/llm-gateway.flow.ts:7-30]()

## Child pages

- [Gateway Pipeline & Transports](#3.1) — Request handling, streaming, transports, ingress formats, errors, and rate limits.
- [Model Catalog & Credential Resolution](#3.2) — Model catalog, candidate resolution, default model, provider credentials, and pooling.

Sources: [packages/llm-gateway/src/pipeline/simple-handler.ts:27-59]() [apps/api/src/llm-gateway/internal-routes.ts:21-25]()

---

